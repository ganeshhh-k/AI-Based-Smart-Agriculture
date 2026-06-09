# Smart Agriculture

An intelligent agriculture system that uses machine learning and AI to predict crop recommendations, detect plant diseases, and provide weather forecasts.

## Features

- 🌾 **Crop Prediction**: ML-based crop recommendation based on soil and climate conditions
- 🦠 **Disease Detection**: AI-powered plant disease identification and treatment suggestions
- 🌤️ **Weather Forecasts**: 5-day weather forecasts and climate analysis
- 💬 **Multilingual Support**: English, Hindi, Telugu, Tamil language support
- 🔐 **User Authentication**: Secure login and registration system

## Prerequisites

- Python 3.8+
- MySQL Server
- Git

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ganeshhh-k/AI-Based-Smart-Agriculture
cd smart-agriculture
```

### 2. Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables

Copy the `.env.example` file to `.env`:

```bash
cp .env.example .env
```

Edit the `.env` file with your configuration:

```env
# Flask Configuration
FLASK_SECRET_KEY=your_secret_key_here_change_this_in_production
FLASK_DEBUG=True

# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_database_password
DB_NAME=smart_agri

# OpenAI/OpenRouter API Configuration
OPENROUTER_API_KEY=your_openrouter_api_key

# Weather API Configuration
OPENWEATHER_API_KEY=your_openweather_api_key
```

### 5. Setup MySQL Database

Create a MySQL database and tables:

```sql
CREATE DATABASE smart_agri;
USE smart_agri;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE crop_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop_name VARCHAR(100),
    prediction_details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 6. Train Models (if needed)

```bash
python train_models.py
```

## Running the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Environment Variables Explained

| Variable | Description | Example |
|----------|-------------|---------|
| `FLASK_SECRET_KEY` | Secret key for Flask sessions (change in production) | `your_secure_key_here` |
| `FLASK_DEBUG` | Enable debug mode (set to False in production) | `True` |
| `DB_HOST` | MySQL database host | `localhost` |
| `DB_USER` | MySQL database user | `root` |
| `DB_PASSWORD` | MySQL database password | `your_password` |
| `DB_NAME` | MySQL database name | `smart_agri` |
| `OPENROUTER_API_KEY` | API key for OpenRouter (AI services) | `sk-...` |
| `OPENWEATHER_API_KEY` | API key for OpenWeather API | `your_api_key` |

## Get API Keys

### OpenRouter API Key
1. Visit [OpenRouter.ai](https://openrouter.ai)
2. Sign up and create an account
3. Go to API Keys section
4. Copy your API key and paste in `.env`

### OpenWeather API Key
1. Visit [OpenWeatherMap](https://openweathermap.org)
2. Sign up for a free account
3. Go to API Keys section
4. Copy your API key and paste in `.env`

## Project Structure

```
smart-agriculture/
├── app.py              # Main Flask application
├── config.py           # Database configuration
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore file
├── models/             # Trained ML models
├── datasets/           # Training datasets
├── static/             # CSS, JavaScript files
├── templates/          # HTML templates
├── uploads/            # User uploaded files
└── train_*.py          # Model training scripts
```

## Pushing to GitHub

### 1. Initialize Git Repository (if not already done)

```bash
git init
```

### 2. Add Remote Repository

```bash
git remote add origin <your-github-repo-url>
```

### 3. Add Files and Create Initial Commit

```bash
git add .
git commit -m "Initial commit: Smart Agriculture project setup"
```

### 4. Push to GitHub

```bash
git branch -M main
git push -u origin main
```

## Important Notes

⚠️ **Security**: 
- Never commit the `.env` file to GitHub (already in `.gitignore`)
- Change `FLASK_SECRET_KEY` to a random secure string in production
- Keep API keys confidential
- Set `FLASK_DEBUG=False` in production

## Troubleshooting

### Database Connection Error
- Ensure MySQL is running
- Check database credentials in `.env`
- Verify database name and user exist

### API Key Errors
- Verify API keys are correct in `.env`
- Check API quotas and rate limits
- Ensure API keys have required permissions

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### Virtual Environment Issues
```bash
# Deactivate current environment
deactivate

# Delete and recreate
rm -rf venv
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## License

This project is open source and available under the MIT License.

## Support

For issues and questions, please open an issue on GitHub.
