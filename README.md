# AI Weather Forecast

A modern weather forecasting web application built for a 2nd year CSE internship project. It combines **live weather data** from the OpenWeatherMap API with a **Machine Learning prediction** for tomorrow's temperature using scikit-learn's Linear Regression.

---

## Features

- **Live Weather**: Current temperature, humidity, wind speed, and condition icon for any city.
- **ML Prediction**: Predicts tomorrow's temperature using a trained Linear Regression model.
- **5-Day Forecast**: Upcoming weather displayed in daily cards with icons.
- **Modern UI**: Dark glassmorphism design with animated particles, gradient accents, and smooth transitions.
- **Responsive**: Fully mobile-friendly layout.

---

## Tech Stack

| Layer     | Technology                              |
|-----------|-----------------------------------------|
| Frontend  | HTML5, CSS3, Vanilla JavaScript         |
| Backend   | Python, Flask                           |
| ML        | scikit-learn (Linear Regression)        |
| Data      | OpenWeatherMap API (free tier)          |
| Design    | Inter font, FontAwesome icons           |

---

## Project Structure

```
weather_forecasting/
|-- app.py              # Flask backend server
|-- model.py            # ML model (Linear Regression)
|-- requirements.txt    # Python dependencies
|-- .env                # API key (not committed to git)
|-- README.md
|-- templates/
|   |-- index.html      # Main HTML page
|-- static/
|   |-- css/
|   |   |-- style.css   # Glassmorphism styling
|   |-- js/
|       |-- script.js   # Frontend logic
```

---

## How to Run

### 1. Prerequisites
- Python 3.8+
- A free [OpenWeatherMap API key](https://openweathermap.org/api)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Add Your API Key
Open the `.env` file and replace the placeholder:
```
OPENWEATHERMAP_API_KEY=paste_your_actual_key_here
```

### 4. Start the Server
```bash
python app.py
```

### 5. Open in Browser
Go to [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## About the ML Model

The app uses **Linear Regression** from `scikit-learn` to predict tomorrow's temperature.

### How it works (see `model.py`):
1. **Data**: A synthetic dataset of 30 historical weather readings with 3 features:
   - Current Temperature, Humidity, Wind Speed
2. **Training**: `LinearRegression().fit(X, y)` learns the relationship between today's conditions and tomorrow's temperature.
3. **Prediction**: When a user searches a city, the backend feeds live weather data into the trained model to get a prediction.

This demonstrates the core ML workflow: **Data -> Train -> Predict**.
