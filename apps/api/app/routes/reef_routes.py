from fastapi import APIRouter

from ..clients.noaa_client import fetch_noaa_data
from ..clients.allen_client import fetch_allen_data
from ..services.forecast_service import forecast_environment
from ..services.prediction_service import predict_bleaching_risk
from ..services.anomaly_service import detect_anomalies
from ..services.reef_health_service import calculate_reef_health
from ..services.prevention_service import generate_prevention_actions

router = APIRouter()


@router.get("/overview")
def overview():
    noaa = fetch_noaa_data()
    allen = fetch_allen_data()

    return {
        "project": "Coral Reef Intelligence Platform",
        "data_sources": ["NOAA", "Allen Coral Atlas"],
        "noaa": noaa,
        "allen": allen,
    }


@router.get("/forecast")
def forecast():
    noaa = fetch_noaa_data()
    result = forecast_environment(noaa)
    return result


@router.get("/prediction")
def prediction():
    noaa = fetch_noaa_data()
    allen = fetch_allen_data()
    result = predict_bleaching_risk(noaa, allen)
    return result


@router.get("/anomaly")
def anomaly():
    noaa = fetch_noaa_data()
    result = detect_anomalies(noaa)
    return result


@router.get("/health-score")
def health_score():
    noaa = fetch_noaa_data()
    allen = fetch_allen_data()
    result = calculate_reef_health(noaa, allen)
    return result


@router.get("/prevention")
def prevention():
    noaa = fetch_noaa_data()
    allen = fetch_allen_data()
    prediction = predict_bleaching_risk(noaa, allen)
    result = generate_prevention_actions(prediction["risk_level"])
    return result