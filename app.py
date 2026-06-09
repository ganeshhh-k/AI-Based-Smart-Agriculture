from flask import Flask, render_template, request, redirect, session
from flask_bcrypt import Bcrypt
import joblib
import base64
import numpy as np
import pandas as pd
from openai import OpenAI
import os
import requests
from datetime import datetime, timedelta
import statistics
from config import get_db_connection
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
bcrypt = Bcrypt(app)

# Folders
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Initialize OpenAI Client for AI reasoning
ai_client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.getenv("OPENROUTER_API_KEY"),
)


# Load AI models
crop_model = joblib.load("models/crop_model.pkl")
yield_model = joblib.load("models/yield_model.pkl")

#--------------Additional crop Information with AI Reasoning ------------
def get_crop_info_ai(crop_name, N, P, K, temp, humidity, ph, rainfall, language="English"):
    language_map = {
        "English": "English",
        "Hindi": "Hindi",
        "Telugu": "Telugu (తెలుగు)",
        "Tamil": "Tamil"
    }

    language = language_map.get(language, "English")
    
    try:
        prompt = f"""
        Explain clearly in {language}

            Format like this:

            1. Soil Suitability:
            Start explanation in new paragraph.

            2. Fertilizer Advice:
            Start explanation in new paragraph.

            3. Common Diseases:
            Start explanation in new paragraph.

            4. Expected Yield:
            Start explanation in new paragraph.

            5. Farming Tips:
            Start explanation in new paragraph.

            Crop: {crop_name}

            Soil Nutrients:
            N={N}, P={P}, K={K}

            Climate:
            Temperature={temp}°C
            Humidity={humidity}%
            pH={ph}
            Rainfall={rainfall} mm


            Include these fields briefly with one or two sentences each:
            1. Soil suitability
            2. Fertilizer advice
            3. Common diseases
            4. Expected yield
            5. Farming tips
        """

        response = ai_client.chat.completions.create(
            model = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
            messages = [
                {
                    "role" : "user",
                    "content" : prompt
                }
            ],
            extra_body = {"reasoning" : {"enabled" : True}}
        )

        message = response.choices[0].message
        return message.content


    except Exception as e:
        print("AI Error", e)
        return "AI temporarily unavailable."
    
# ------------ Fertilizer Recommendation ------------

def fertilizer_recommendation(N, P, K):
    advice = []

    if N < 50:
        advice.append("Nitrogen is low. Use Urea or Ammonium Sulphate.")
    if P < 30:
        advice.append("Phosphorus is low. Apply DAP fertilizer.")
    if K < 30:
        advice.append("Potassium is low. Use Muriate of Potash.")

    if not advice:
        advice.append("Soil nutrients are balanced. Maintain current fertilization.")

    return advice
    
# ----------- AI Disease Explanation --------------

def get_disease_explanation_ai(disease_name):
    try:
        prompt = f"""
        Explain clearly about the plant disease: {disease_name}

        Include:
        1. Cause of disease
        2. Symptoms
        3. Chemical treatment
        4. Organic treatment
        5. Prevention methods
        6. Severity level (Low/Medium/High)
        """

        response = ai_client.chat.completions.create(
            model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
            messages=[{"role": "user", "content": prompt}]
        )

        return response.choices[0].message.content

    except Exception as e:
        print("Disease AI Error:", e)
        return "AI explanation temporarily unavailable."
    
# ----------- AI Translation Function -----------


# ----------------- 5days weather forecast-----------------
def get_5day_forecast(city):
    API_KEY = os.getenv("OPENWEATHER_API_KEY")

    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)
    data = response.json()

    forecast_data = []

    if response.status_code != 200:
        print("Forecast API Error:", data)
        return []

    if "list" in data:
        # Take one forecast per day (every 8th entry = 24 hours)
        for i in range(0, len(data["list"]), 8):
            item = data["list"][i]

            forecast_data.append({
                "date": item["dt_txt"].split(" ")[0],
                "temperature": item["main"]["temp"],
                "humidity": item["main"]["humidity"],
                "description": item["weather"][0]["description"]
            })

    return forecast_data

# ----------------- 3 months weather forecast -----------
def get_past_3months_avg(city):
    API_KEY = os.getenv("OPENWEATHER_API_KEY")

    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    data = response.json()

    if response.status_code != 200:
        print("Past Avg Error:", data)
        return None

    temps = []
    humidities = []

    if "list" in data:
        for item in data["list"]:
            temps.append(item["main"]["temp"])
            humidities.append(item["main"]["humidity"])

    if temps and humidities:
        return {
            "avg_temp": round(sum(temps)/len(temps), 2),
            "avg_humidity": round(sum(humidities)/len(humidities), 2)
        }

    return None
# ---------------- LOGIN SYSTEM ----------------

@app.route("/")
def home():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = bcrypt.generate_password_hash(
            request.form["password"]
        ).decode("utf-8")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username,email,password) VALUES (%s,%s,%s)",
            (username, email, password)
        )
        conn.commit()
        conn.close()

        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and bcrypt.check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            return redirect("/dashboard")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    if "language" not in session:
        session["language"] = "English"
    return render_template("dashboard.html")

# ---------------- CROP PREDICTION ----------------

@app.route("/predict", methods=["POST"])
def predict():

    selected_language = request.form.get("language", "English")
    session["language"] = selected_language

    N = float(request.form["N"])
    P = float(request.form["P"])
    K = float(request.form["K"])
    temp = float(request.form["temperature"])
    humidity = float(request.form["humidity"])
    ph = float(request.form["ph"])
    rainfall = float(request.form["rainfall"])

    features = pd.DataFrame([{
        "N": N,
        "P": P,
        "K": K,
        "temperature": temp,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall
    }])
    print("Selected Language:", selected_language)

    prediction = crop_model.predict(features)[0]
    probabilities = crop_model.predict_proba(features)[0]
    confidence = round(max(probabilities) * 100, 2)
    fertilizer_advice = fertilizer_recommendation(N, P, K)

    crop_info = get_crop_info_ai(
        prediction, N, P, K, temp, humidity, ph, rainfall,
        language = selected_language
    )

    return render_template(
        "dashboard.html",
        prediction=prediction,
        confidence=confidence,
        crop_info=crop_info,
        fertilizer=fertilizer_advice
    )

# ---------------- Language Selection Route ----------------
@app.route("/set_language", methods=["POST"])
def set_language():
    selected_lang = request.form.get("language")
    session["language"] = selected_lang
    return redirect("/dashboard")

# ------------ History Route -----------
@app.route("/history")
def history():

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM crop_history WHERE user_id=%s ORDER BY created_at DESC", (session["user_id"],))
    history = cursor.fetchall()
    cursor.close()

    return render_template("history.html", history=history)

# ---------------- WEATHER API ----------------

API_KEY = os.getenv("OPENWEATHER_API_KEY")
@app.route("/weather", methods=["POST"])
def weather():
    city = request.form["city"]

    current_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(current_url)
    data = response.json()

    if response.status_code != 200:
        return render_template("dashboard.html", weather_error="City not found")

    current_weather = {
        "temperature": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": data["weather"][0]["description"]
    }

    forecast = get_5day_forecast(city)
    past_avg = get_past_3months_avg(city)

    return render_template(
        "dashboard.html",
        current=current_weather,
        forecast=forecast,
        past_avg=past_avg,
        city=city
    )

# ---------------- DISEASE DETECTION ----------------
@app.route("/disease", methods=["GET", "POST"])
def disease():

    if request.method == "POST":
        file = request.files["image"]

        if not file:
            return render_template("disease.html")

        # Convert image to base64
        image_bytes = file.read()
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
        selected_language = request.form.get("language", "English")
        session["language"] = selected_language

        language_map = {
            "English": "English",
            "Hindi": "Hindi",
            "Telugu": "Telugu",
            "Tamil": "Tamil"
        }

        selected_language = language_map.get(selected_language, "English")

        try:
            response = ai_client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"""
                                Analyze this plant image and provide the result clearly in {selected_language} Language.
                                
                                Include these fields briefly with one or two sentences each and good headings:
                                Provide:
                                1. Plant Name
                                2. Is it Healthy or Diseased?
                                3. Disease Name (if any)
                                4. Severity Level (Low/Medium/High)
                                5. Causes
                                6. Symptoms
                                7. Chemical Treatment
                                8. Organic Treatment
                                9. Prevention Tips
                                10. Fertilizer Suggestions

                                Format neatly with headings and spacing.
                                """
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ]
            )

            ai_result = response.choices[0].message.content

        except Exception as e:
            print("Vision AI Error:", e)
            ai_result = "AI Vision temporarily unavailable."

        return render_template(
            "result.html",
            ai_result=ai_result
        )

    return render_template("disease.html")

if __name__ == "__main__":
    app.run(debug=True)