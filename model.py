# model.py - Machine Learning Module for Weather Prediction
# This module uses RandomForestRegressor from scikit-learn
# to predict tomorrow's temperature, humidity, and estimate model confidence.

import numpy as np
from sklearn.ensemble import RandomForestRegressor

# =====================================================================
# STEP 1: DATA PREPARATION
# =====================================================================
# Simulating 90 days of local data to match the UI descriptor.
# Features (X): [Current Temp (C), Humidity (%), Wind (m/s), Pressure (hPa), Dew Point (C)]
# Targets (y):  [Next Day Temp (C), Next Day Humidity (%)]
# =====================================================================

np.random.seed(42)  # For reproducible synthetic data

# Generate 90 days of realistic-looking weather data
# Temp: 10 to 35 C, Humidity: 30 to 90%, Wind: 0 to 12 m/s, Pressure: 1000 to 1025 hPa, Dew: 5 to 25 C
current_temps = np.random.uniform(10, 35, 90)
current_humidities = np.random.uniform(30, 90, 90)
current_winds = np.random.uniform(0, 12, 90)
current_pressures = np.random.uniform(1000, 1025, 90)
current_dewpoints = current_temps - ((100 - current_humidities) / 5.0)  # rough approximation

X_train = np.column_stack((
    current_temps,
    current_humidities,
    current_winds,
    current_pressures,
    current_dewpoints
))

# Generate targets with some correlation to today's weather + random noise
next_day_temps = current_temps + np.random.normal(0, 2.5, 90)
next_day_humidities = current_humidities + np.random.normal(0, 5.0, 90)

# Clip humidity to valid 0-100 range
next_day_humidities = np.clip(next_day_humidities, 0, 100)

y_train_temp = next_day_temps
y_train_humidity = next_day_humidities

# =====================================================================
# STEP 2: MODEL INITIALIZATION AND TRAINING (FITTING)
# =====================================================================
# Using 100 trees in out Random Forest
# We train two separate models: one for Temp, one for Humidity
# =====================================================================

model_temp = RandomForestRegressor(n_estimators=100, random_state=42)
model_temp.fit(X_train, y_train_temp)

model_humid = RandomForestRegressor(n_estimators=100, random_state=42)
model_humid.fit(X_train, y_train_humidity)


# =====================================================================
# STEP 3: PREDICTION FUNCTION
# =====================================================================
def predict_tomorrow_weather(current_temp, humidity, wind_speed, pressure=1012, dew_point=None):
    """
    Predict tomorrow's weather using the trained Random Forest models.

    Args:
        current_temp (float): Current temperature in Celsius.
        humidity (float): Current humidity percentage.
        wind_speed (float): Current wind speed in m/s.
        pressure (float): Atmospheric pressure (default 1012 if not provided by basic API).
        dew_point (float): Dew point (calculated if not provided).

    Returns:
        dict: Predicted temp, humidity, and estimated confidence score.
    """
    if dew_point is None:
        # Rough estimation of dew point if not provided directly
        dew_point = current_temp - ((100 - humidity) / 5.0)

    # 1. Reshape input features
    input_features = np.array([[current_temp, humidity, wind_speed, pressure, dew_point]])

    # 2. Predict Temperature
    pred_temp = model_temp.predict(input_features)[0]
    
    # 3. Predict Humidity
    pred_humid = model_humid.predict(input_features)[0]

    # 4. Estimate Model Confidence
    # For a Random Forest, we can estimate confidence by looking at the variance/std dev
    # across all the individual decision trees in the forest.
    tree_predictions = []
    for tree in model_temp.estimators_:
        # predict() expects 2D array, tree model directly takes the array
        tree_pred = tree.predict(input_features)[0]
        tree_predictions.append(tree_pred)
    
    std_dev = np.std(tree_predictions)
    
    # Map standard deviation to a 0-100% confidence score. 
    # Lower std dev = higher agreement among trees = higher confidence.
    # We'll say a std_dev of 0 is 98% confidence, and a std_dev > 5 drops to ~60%
    confidence = max(60, min(98, 98 - (std_dev * 6)))

    return {
        "tomorrow_temp": round(pred_temp, 1),
        "tomorrow_humidity": int(round(pred_humid, 0)),
        "confidence_score": int(round(confidence, 0))
    }

if __name__ == "__main__":
    result = predict_tomorrow_weather(20.0, 50, 3.5, 1015, 12.0)
    print("Test Prediction:")
    print(f"Temp: {result['tomorrow_temp']} C")
    print(f"Humidity: {result['tomorrow_humidity']}%")
    print(f"Confidence: {result['confidence_score']}%")
