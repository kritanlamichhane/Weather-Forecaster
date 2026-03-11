# app.py - Flask Backend for Weather Forecasting Application
# This serves the frontend and provides a REST API endpoint
# that combines live OpenWeatherMap data with our ML prediction.

import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from model import predict_tomorrow_weather

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Get API key from environment variable
API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
BASE_URL = "http://api.openweathermap.org/data/2.5/"


@app.route("/")
def index():
    """Serve the main HTML page."""
    return render_template("index.html")


@app.route("/weather")
def get_weather():
    """
    REST API endpoint: /weather?city=CityName
    Fetches current weather + 5-day forecast from OpenWeatherMap,
    runs our ML model to predict tomorrow's weather,
    and returns everything as JSON.
    """
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City parameter is required"}), 400

    if not API_KEY or API_KEY == "your_api_key_here":
        return jsonify({"error": "Please add your OpenWeatherMap API key to the .env file"}), 500

    try:
        # --- Fetch current weather ---
        current_url = BASE_URL + "weather?q=" + city + "&appid=" + API_KEY + "&units=metric"
        current_resp = requests.get(current_url, timeout=10)

        if current_resp.status_code != 200:
            error_data = current_resp.json()
            msg = error_data.get("message", "City not found")
            return jsonify({"error": msg}), current_resp.status_code

        current_data = current_resp.json()

        # Extract key values for display and ML input
        temp = current_data["main"]["temp"]
        humidity = current_data["main"]["humidity"]
        wind_speed = current_data["wind"]["speed"]
        pressure = current_data["main"].get("pressure", 1012)
        
        # Calculate dew point approximation
        dew_point = temp - ((100 - humidity) / 5.0)

        # --- Run ML Prediction ---
        ml_results = predict_tomorrow_weather(temp, humidity, wind_speed, pressure, dew_point)

        # --- Fetch 5-day forecast ---
        forecast_url = BASE_URL + "forecast?q=" + city + "&appid=" + API_KEY + "&units=metric"
        forecast_resp = requests.get(forecast_url, timeout=10)
        forecast_data = forecast_resp.json()

        daily_forecasts = []
        if forecast_resp.status_code == 200:
            # Filter to get roughly noon (12:00) readings for each day
            for item in forecast_data.get("list", []):
                if "12:00:00" in item.get("dt_txt", ""):
                    daily_forecasts.append({
                        "date": item["dt_txt"].split(" ")[0],
                        "temp": round(item["main"]["temp"], 1),
                        "description": item["weather"][0]["description"],
                        "icon": item["weather"][0]["icon"],
                    })

        # --- Build JSON response ---
        result = {
            "current": {
                "city": current_data["name"],
                "country": current_data["sys"]["country"],
                "temp": round(temp, 1),
                "humidity": humidity,
                "wind_speed": wind_speed,
                "description": current_data["weather"][0]["description"].title(),
                "icon": current_data["weather"][0]["icon"],
            },
            "ml_prediction": {
                "tomorrow_temp": ml_results["tomorrow_temp"],
                "tomorrow_humidity": ml_results["tomorrow_humidity"],
                "confidence_score": ml_results["confidence_score"],
                "model": "Random Forest",
            },
            "forecast": daily_forecasts,
        }

        return jsonify(result)

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please try again."}), 504
    except Exception as e:
        print("Error:", str(e))
        return jsonify({"error": "An internal server error occurred"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
