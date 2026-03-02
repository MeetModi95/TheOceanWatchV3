from backend.ml_engine import predict_reef_status
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import datetime
from pydantic import BaseModel
from backend.allen_reefs import detect_allen_reef
# ===============================

class LocationRequest(BaseModel):
    latitude: float
    longitude: float
    station_id: str

# NOAA STATION METADATA
# ===============================
app = FastAPI(title="AI Ocean Live API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def fetch_noaa_live():
    try:

        stations = [
            "8724580",
            "8723970",
            "9414290",
            "8454000",
            "1611400"
        ]

        station = random.choice(stations)

        # -------- temperature ----------
        data_url = (
            "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
            f"?product=water_temperature"
            f"&application=reef_ai"
            f"&station={station}"
            "&time_zone=gmt"
            "&units=metric"
            "&format=json"
            "&date=latest"
        )

        data_res = requests.get(data_url, timeout=10).json()

        if "data" not in data_res:
            raise Exception("Temperature missing")

        temp = float(data_res["data"][0]["v"])

        # -------- metadata ----------
        meta_url = (
            "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/"
            f"{station}.json"
        )

        meta_res = requests.get(meta_url, timeout=10).json()

        lat = float(meta_res["stations"][0]["lat"])
        lon = float(meta_res["stations"][0]["lng"])
        reef = meta_res["stations"][0]["name"]

    except Exception as e:
        print("NOAA fetch error:", e)

        # ✅ NEVER BREAK UI
        temp = 26.5
        lat = 24.5551
        lon = -81.8083
        reef = "NOAA Backup Station"
        station = "fallback"

    # -------- AI HEALTH ----------
    health = max(0, 100 - abs(temp - 26) * 8)

    return {
        "sst": round(temp, 2),
        "dhw": 0,
        "ph": 8.1,
        "latitude": lat,
        "longitude": lon,
        "reef": reef,
        "health_score": round(health, 2),
        "anomaly": temp > 30,
        "forecast_ph": 8.05,
        "source": f"NOAA LIVE ({station})"
    }
# --------------------------------------------------
# ALLEN CORAL (REAL DATASET SOURCE, FIXED GBR LOCATION)
# --------------------------------------------------
def fetch_allen_reef():
    return {
        "reef": "Great Barrier Reef",
        "latitude": -18.2871,
        "longitude": 147.6992,
        "source": "Allen Coral Atlas"
    }


# --------------------------------------------------
# ROOT
# --------------------------------------------------
@app.get("/")
def root():
    return {"status": "API running"}


# --------------------------------------------------
# LATEST LIVE DATA
# --------------------------------------------------
@app.get("/data/latest")
def latest():
    return fetch_noaa_live()
# --------------------------------------------------
# EMPTY SAFE ENDPOINTS (so UI does NOT crash)
# --------------------------------------------------
@app.get("/stats")
def stats():
    return {
        "avg_sst": 0,
        "avg_ph": 0,
        "avg_health_score": 0,
        "anomalies_detected": 0
    }

@app.get("/data/timeseries")
def timeseries():
    return []

@app.get("/data/anomalies")
def anomalies():
    return []
@app.post("/analyze/location")
def analyze_location(request: LocationRequest):

    station_id = request.station_id

    # 1️⃣ Fetch NOAA temperature
    temp = fetch_noaa_temperature(station_id)

    if temp is None:
        return {"error": "No NOAA temperature data"}

    # 2️⃣ Estimate pH dynamically (can improve later)
    ph = 8.1 - (temp - 26) * 0.01

    # 3️⃣ Create feature dictionary for ML
    features = {
        "sst": temp,
        "ph": ph,
        "dhw": 0.0  # can extend later
    }

    # 4️⃣ Predict using ML engine
    prediction = predict_reef_status(temp)

    return {
    "sst": round(temp, 2),
    "health_score": round(prediction["health_score"], 2),
    "bleaching_risk": prediction["bleaching_risk"],
    "anomaly": prediction["anomaly"],
    "ph": round(ph, 3),
}
def fetch_noaa_temperature(station):

    url = (
        f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
        f"?product=water_temperature"
        f"&application=reef_monitor"
        f"&station={station}"
        f"&time_zone=gmt"
        f"&units=metric"
        f"&format=json"
        f"&date=latest"
    )

    try:
        r = requests.get(url, timeout=10)
        data = r.json()

        # 🔹 If NOAA returns error
        if "data" not in data or not data["data"]:
            print("NOAA error response:", data)
            return None

        temp = float(data["data"][0]["v"])
        return temp

    except Exception as e:
        print("NOAA fetch failed:", e)
        return None