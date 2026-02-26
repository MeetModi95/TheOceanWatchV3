from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import datetime

app = FastAPI(title="AI Ocean Live API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# NOAA LIVE FETCH (real API)
# --------------------------------------------------
def fetch_noaa_live():
    stations = [
    "8724580",  # Key West
    "8723970",  # Vaca Key
    "8720218",  # Mayport
    "9414290",  # San Francisco
    "9410230",  # La Jolla
    "1612340"   # Honolulu
]  # multiple stations for reliability

    for station in stations:
        try:
            url = (
                "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
                f"?product=water_temperature"
                f"&application=reef_monitor"
                f"&station={station}"
                f"&time_zone=gmt"
                f"&units=metric"
                f"&format=json"
                f"&date=latest"
            )

            r = requests.get(url, timeout=10)

            if r.status_code != 200:
                continue

            data = r.json()

            if "data" in data and len(data["data"]) > 0:
                temp = float(data["data"][0]["v"])
                return {
                    "temperature": temp,
                    "station": station,
                    "source": "NOAA LIVE"
                }

        except:
            continue

    return None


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

    noaa = fetch_noaa_live()
    reef = fetch_allen_reef()

    if not noaa:
        return {"error": "NOAA unavailable"}

    temp = noaa["temperature"]

    # simple health logic
    health = max(0, 100 - temp * 2)
    anomaly = temp > 30

    return {
        "date": datetime.utcnow().isoformat(),
        "latitude": reef["latitude"],
        "longitude": reef["longitude"],
        "sst": temp,
        "dhw": 0,
        "ph": 8.1,
        "health_score": round(health,1),
        "anomaly": anomaly,
        "forecast_ph": 8.08,
        "reef": reef["reef"],
        "source": f'{noaa["source"]} ({noaa["station"]})'
    }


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