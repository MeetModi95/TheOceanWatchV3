from datetime import datetime

LAST_REFRESH_TIME = None
from datetime import datetime, timezone

from ..clients.noaa_client import (
    NOAADataError,
    fetch_noaa_stations,
    fetch_noaa_data,
    fetch_noaa_timeseries,
)
from ..clients.allen_client import fetch_allen_data
from ..core.noaa_cache import load_cache, save_cache, utc_now_str
from ..services.prediction_service import predict_bleaching_risk
from ..services.anomaly_service import detect_anomalies
from ..services.reef_health_service import calculate_reef_health
from ..services.forecast_service import forecast_environment
from ..services.prevention_service import generate_prevention_actions


def build_timeseries(noaa_data, health_data, noaa_series):
    temp_lookup = {row["date"]: row["value"] for row in noaa_series["temp_series"]}
    anomaly_lookup = {row["date"]: row["value"] for row in noaa_series["anomaly_series"]}

    rows = []
    for idx, row in enumerate(noaa_series["temp_series"]):
        date_label = row["date"]
        temp = row["value"]
        anomaly_value = anomaly_lookup.get(date_label, 0.0)

        estimated_ph = round(8.1 - min(0.08, anomaly_value * 0.01), 2)
        estimated_health = max(
            0,
            round(health_data["reef_health_score"] - (anomaly_value * 3) + (idx % 2), 1),
        )
        anomaly_flag = 1 if anomaly_value > 1.2 else 0

        rows.append(
            {
                "date": date_label,
                "temp": temp_lookup.get(date_label, temp),
                "ph": estimated_ph,
                "health": estimated_health,
                "anomaly": anomaly_flag,
            }
        )

    return rows


def build_anomaly_rows(stations):
    rows = []

    for station in stations:
        try:
            noaa = fetch_noaa_data(station_id=station["id"])
            allen = fetch_allen_data(station_id=station["id"])
            health = calculate_reef_health(noaa, allen)

            is_anomaly = noaa["sst_anomaly"] > 1.0 or noaa["dhw"] > 4.0
            if is_anomaly:
                rows.append(
                    {
                        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                        "site": station["name"],
                        "region": station["region"],
                        "sst": noaa["sst_celsius"],
                        "dhw": noaa["dhw"],
                        "ph": round(8.1 - min(0.08, noaa["sst_anomaly"] * 0.01), 2),
                        "health": health["reef_health_score"],
                    }
                )
        except Exception:
            continue

    return rows


def build_payload_for_station(station_id=None):
    stations = fetch_noaa_stations()
    noaa = fetch_noaa_data(station_id=station_id)
    noaa_series = fetch_noaa_timeseries(station_id=station_id)
    allen = fetch_allen_data(station_id=station_id)

    prediction = predict_bleaching_risk(noaa, allen)
    anomaly = detect_anomalies(noaa)
    health = calculate_reef_health(noaa, allen)
    forecast = forecast_environment(noaa)
    prevention = generate_prevention_actions(prediction["risk_level"])

    timeseries = build_timeseries(noaa, health, noaa_series)
    anomaly_rows = build_anomaly_rows(stations)

    return {
        "status": "ok",
        "data_source_mode": "scheduled_cached",
        "noaa_data_date": noaa["noaa_data_date"],
        "last_fetched_at": utc_now_str(),
        "last_refresh_status": "success",
        "last_refresh_error": None,
        "updated_at": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
        "overview": {
            "reef_region": noaa["reef_region"],
            "station_name": noaa["station_name"],
            "sst_celsius": noaa["sst_celsius"],
            "ph": 8.09,
            "health_score": health["reef_health_score"],
            "health_status": health["status"],
            "anomaly_count": len(anomaly_rows),
            "bleaching_probability": prediction["bleaching_probability"],
            "risk_level": prediction["risk_level"],
            "confidence": prediction["confidence"],
            "dhw": noaa["dhw"],
            "hotspot": noaa["hotspot"],
            "sst_anomaly": noaa["sst_anomaly"],
        },
        "allen": allen,
        "forecast": forecast,
        "prediction": prediction,
        "health": health,
        "anomaly": anomaly,
        "prevention": prevention,
        "stations": stations,
        "timeseries": timeseries,
        "anomaly_rows": anomaly_rows,
    }


def refresh_all_stations_cache():
    print("🔁 NOAA auto-refresh running...")

    cache = load_cache()
    stations = fetch_noaa_stations()

    refreshed = []
    failed = []

    station_targets = [None] + [station["id"] for station in stations]

    for station_id in station_targets:
        station_key = str(station_id or "default")

        try:
            payload = build_payload_for_station(station_id=station_id)
            payload["last_scheduler_refresh_at"] = datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )
            cache[station_key] = payload
            refreshed.append(station_key)

        except NOAADataError as e:
            failed.append({"station": station_key, "error": str(e)})

            if station_key in cache:
                cache[station_key]["last_refresh_status"] = "failed"
                cache[station_key]["last_refresh_error"] = str(e)
                cache[station_key]["updated_at"] = datetime.now(timezone.utc).strftime(
                    "%H:%M:%S UTC"
                )

    save_cache(cache)
    
    global LAST_REFRESH_TIME
    LAST_REFRESH_TIME = datetime.utcnow().isoformat()
    return {
        "refreshed": refreshed,
        "failed": failed,
    }
