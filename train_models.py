import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
import joblib
import os

# Create models folder if not exists
os.makedirs("models", exist_ok=True)

# Dummy dataset (replace later with real dataset if needed)
data = {
    "N": [90, 85, 60, 70],
    "P": [42, 58, 55, 35],
    "K": [43, 41, 44, 40],
    "temperature": [20, 25, 30, 28],
    "humidity": [80, 70, 60, 65],
    "ph": [6.5, 6.0, 7.0, 6.8],
    "rainfall": [200, 150, 100, 120],
    "crop": ["Rice", "Wheat", "Maize", "Cotton"],
    "yield": [4.5, 3.2, 2.8, 2.5]
}

df = pd.DataFrame(data)

X = df[["N","P","K","temperature","humidity","ph","rainfall"]]
y_crop = df["crop"]
y_yield = df["yield"]

crop_model = RandomForestClassifier()
crop_model.fit(X, y_crop)

yield_model = RandomForestRegressor()
yield_model.fit(X, y_yield)

joblib.dump(crop_model, "models/crop_model.pkl")
joblib.dump(yield_model, "models/yield_model.pkl")

print("Crop & Yield models trained successfully!")