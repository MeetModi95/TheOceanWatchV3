import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier, IsolationForest

# --------------------------------------------
# Create controlled synthetic baseline dataset
# --------------------------------------------

def generate_training_data():
    np.random.seed(42)

    n = 2000

    temp = np.random.uniform(15, 34, n)
    water_level = np.random.uniform(0.2, 1.8, n)
    wind = np.random.uniform(2, 20, n)

    # More realistic reef degradation behavior
    health = (
        100
        - (np.maximum(temp - 26, 0) * 6)
        - (wind * 0.5)
        - (water_level * 2)
    )

    bleaching = (temp > 29).astype(int)

    X = pd.DataFrame({
        "temp": temp,
        "water_level": water_level,
        "wind": wind
    })

    return X, health, bleaching


# --------------------------------------------
# Train Once (Not Every Call)
# --------------------------------------------

X, health, bleaching = generate_training_data()

health_model = RandomForestRegressor(n_estimators=100)
health_model.fit(X, health)

bleaching_model = GradientBoostingClassifier()
bleaching_model.fit(X, bleaching)

anomaly_model = IsolationForest(contamination=0.05)
anomaly_model.fit(X)


# --------------------------------------------
# Prediction Function
# --------------------------------------------

def predict_reef_status(temp, water_level=1.0, wind=5.0):

    input_df = pd.DataFrame([{
        "temp": temp,
        "water_level": water_level,
        "wind": wind
    }])

    health_score = health_model.predict(input_df)[0]
    bleaching_risk = bleaching_model.predict(input_df)[0]
    anomaly = anomaly_model.predict(input_df)[0] == -1

    return {
        "health_score": float(max(0, min(100, health_score))),
        "bleaching_risk": bool(bleaching_risk),
        "anomaly": bool(anomaly)
    }