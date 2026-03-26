from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from backend.database import SessionLocal, init_db, get_db
from backend.models import OceanMetrics
from datetime import datetime, timedelta
import math

app = FastAPI(
    title="AI Ocean Data API",
    description="Real-time coral reef health monitoring",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def clean_json_values(obj):
    if isinstance(obj, dict):
        return {k: clean_json_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_json_values(v) for v in obj]
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    else:
        return obj


@app.on_event("startup")
def startup_event():
    """Initialize database on startup (skip if no PostgreSQL)"""
    try:
        init_db()
    except Exception as e:
        print(f"WARNING: Database initialization skipped: {type(e).__name__}")
        print("Running in demo mode without persistent storage")
        print("To enable full features, ensure PostgreSQL is running on localhost:5432")


@app.get("/")
async def root():
    return {
        "status": "running",
        "version": "1.0.0",
        "service": "AI Ocean Data API"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/data/latest")
async def get_latest_data(db: Session = Depends(get_db)):
    """Get latest ocean metrics"""
    latest = db.query(OceanMetrics).order_by(OceanMetrics.date.desc()).first()

    if latest:
        result = {
            "date": latest.date.isoformat() if latest.date else None,
            "latitude": latest.latitude,
            "longitude": latest.longitude,
            "sst": latest.sst,
            "dhw": latest.dhw,
            "ph": latest.ph,
            "health_score": latest.health_score,
            "anomaly": latest.anomaly,
            "forecast_ph": latest.forecast_ph
        }
        return jsonable_encoder(clean_json_values(result))

    return {"error": "No data available"}


@app.get("/data/timeseries")
async def get_timeseries(days: int = 30, db: Session = Depends(get_db)):
    """Get time-series data for the last N days"""
    cutoff_date = datetime.now() - timedelta(days=days)
    records = db.query(OceanMetrics).filter(
        OceanMetrics.date >= cutoff_date
    ).order_by(OceanMetrics.date).all()

    result = [
        {
            "date": r.date.isoformat() if r.date else None,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "sst": r.sst,
            "ph": r.ph,
            "health_score": r.health_score,
            "anomaly": r.anomaly
        }
        for r in records
    ]

    return jsonable_encoder(clean_json_values(result))


@app.get("/data/anomalies")
async def get_anomalies(db: Session = Depends(get_db)):
    """Get recent anomalies detected"""
    anomalies = db.query(OceanMetrics).filter(
        OceanMetrics.anomaly == True
    ).order_by(OceanMetrics.date.desc()).limit(50).all()

    result = [
        {
            "date": a.date.isoformat() if a.date else None,
            "latitude": a.latitude,
            "longitude": a.longitude,
            "sst": a.sst,
            "health_score": a.health_score
        }
        for a in anomalies
    ]

    return jsonable_encoder(clean_json_values(result))


@app.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get aggregate statistics"""
    from sqlalchemy import func, case

    stats = db.query(
        func.avg(OceanMetrics.sst).label("avg_sst"),
        func.avg(OceanMetrics.ph).label("avg_ph"),
        func.avg(OceanMetrics.health_score).label("avg_health"),
        func.sum(case((OceanMetrics.anomaly == True, 1), else_=0)).label("anomaly_count")
    ).first()

    result = {
        "avg_sst": float(stats.avg_sst or 0),
        "avg_ph": float(stats.avg_ph or 0),
        "avg_health_score": float(stats.avg_health or 0),
        "anomalies_detected": stats.anomaly_count or 0
    }

    return jsonable_encoder(clean_json_values(result))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)