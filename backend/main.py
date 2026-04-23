from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from backend.database import SessionLocal, init_db, get_db
from backend.models import OceanMetrics, ReefSite
from datetime import datetime, timedelta
from typing import Optional
import math

app = FastAPI(
    title="AI Ocean Data API",
    description="Real-time coral reef health monitoring — USA reef sites",
    version="2.0.0"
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


def _row_dict(r):
    """Standard serialization for an OceanMetrics row."""
    return {
        "date": r.date.isoformat() if r.date else None,
        "latitude": r.latitude,
        "longitude": r.longitude,
        "location_name": r.location_name,
        "sst": r.sst,
        "dhw": r.dhw,
        "ph": r.ph,
        "health_score": r.health_score,
        "anomaly": r.anomaly,
        "forecast_ph": r.forecast_ph,
        "forecast_sst": r.forecast_sst,
    }


@app.on_event("startup")
def startup_event():
    """Initialize database on startup (skip if no PostgreSQL)"""
    try:
        init_db()
    except Exception as e:
        print(f"WARNING: Database initialization skipped: {type(e).__name__}")
        print("Running in demo mode without persistent storage")
        print("To enable full features, ensure PostgreSQL is running on localhost:5432")


# ──────────────────────────────────────────────────────────────────────────────
# CORE ENDPOINTS (original)
# ──────────────────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "status": "running",
        "version": "2.0.0",
        "service": "AI Ocean Data API",
        "endpoints": [
            "/health", "/stats", "/sites",
            "/data/latest", "/data/timeseries", "/data/anomalies",
            "/data/site/{location_name}", "/data/region/{region}",
            "/data/dhw-alerts", "/data/summary-by-site",
            "/data/heatmap", "/data/forecast-accuracy",
        ]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/data/latest")
async def get_latest_data(db: Session = Depends(get_db)):
    """Get latest ocean metrics."""
    latest = db.query(OceanMetrics).order_by(OceanMetrics.date.desc()).first()
    if latest:
        return jsonable_encoder(clean_json_values(_row_dict(latest)))
    return {"error": "No data available"}


@app.get("/data/timeseries")
async def get_timeseries(days: int = 30, db: Session = Depends(get_db)):
    """Get time-series data for the last N days."""
    cutoff_date = datetime.now() - timedelta(days=days)
    records = db.query(OceanMetrics).filter(
        OceanMetrics.date >= cutoff_date
    ).order_by(OceanMetrics.date).all()
    return jsonable_encoder(clean_json_values([_row_dict(r) for r in records]))


@app.get("/data/anomalies")
async def get_anomalies(db: Session = Depends(get_db)):
    """Get recent anomalies detected."""
    anomalies = db.query(OceanMetrics).filter(
        OceanMetrics.anomaly == True
    ).order_by(OceanMetrics.date.desc()).limit(50).all()
    return jsonable_encoder(clean_json_values([_row_dict(a) for a in anomalies]))


@app.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get aggregate statistics."""
    from sqlalchemy import func, case

    stats = db.query(
        func.avg(OceanMetrics.sst).label("avg_sst"),
        func.avg(OceanMetrics.ph).label("avg_ph"),
        func.avg(OceanMetrics.health_score).label("avg_health"),
        func.avg(OceanMetrics.dhw).label("avg_dhw"),
        func.min(OceanMetrics.health_score).label("min_health"),
        func.max(OceanMetrics.sst).label("max_sst"),
        func.count(OceanMetrics.id).label("total_readings"),
        func.sum(case((OceanMetrics.anomaly == True, 1), else_=0)).label("anomaly_count")
    ).first()

    result = {
        "avg_sst": float(stats.avg_sst or 0),
        "avg_ph": float(stats.avg_ph or 0),
        "avg_health_score": float(stats.avg_health or 0),
        "avg_dhw": float(stats.avg_dhw or 0),
        "min_health_score": float(stats.min_health or 0),
        "max_sst": float(stats.max_sst or 0),
        "total_readings": stats.total_readings or 0,
        "anomalies_detected": stats.anomaly_count or 0,
    }
    return jsonable_encoder(clean_json_values(result))


# ──────────────────────────────────────────────────────────────────────────────
# NEW USA-FOCUSED ENDPOINTS
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/sites")
async def list_reef_sites(db: Session = Depends(get_db)):
    """List all monitored US reef sites with metadata."""
    sites = db.query(ReefSite).order_by(ReefSite.region, ReefSite.name).all()
    result = [
        {
            "name": s.name,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "region": s.region,
            "reef_type": s.reef_type,
            "protection_status": s.protection_status,
            "area_km2": s.area_km2,
            "notes": s.notes,
        }
        for s in sites
    ]
    return jsonable_encoder(clean_json_values(result))


@app.get("/data/site/{location_name}")
async def get_site_data(
    location_name: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get timeseries data for a specific US reef location."""
    cutoff = datetime.now() - timedelta(days=days)
    records = (
        db.query(OceanMetrics)
        .filter(OceanMetrics.location_name == location_name,
                OceanMetrics.date >= cutoff)
        .order_by(OceanMetrics.date)
        .all()
    )
    if not records:
        return {"error": f"No data found for site '{location_name}'",
                "available_sites": [s.name for s in db.query(ReefSite).all()]}
    return jsonable_encoder(clean_json_values([_row_dict(r) for r in records]))


@app.get("/data/region/{region}")
async def get_region_data(
    region: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get data for an entire US region (e.g. 'Florida', 'Hawaii', 'Caribbean', 'Pacific')."""
    # Find all sites in the region
    site_names = [
        s.name for s in
        db.query(ReefSite).filter(ReefSite.region.ilike(f"%{region}%")).all()
    ]
    if not site_names:
        regions = list({s.region for s in db.query(ReefSite).all()})
        return {"error": f"No sites found in region '{region}'",
                "available_regions": sorted(regions)}

    cutoff = datetime.now() - timedelta(days=days)
    records = (
        db.query(OceanMetrics)
        .filter(OceanMetrics.location_name.in_(site_names),
                OceanMetrics.date >= cutoff)
        .order_by(OceanMetrics.date)
        .all()
    )
    return {
        "region": region,
        "sites": site_names,
        "readings": jsonable_encoder(clean_json_values([_row_dict(r) for r in records])),
    }


@app.get("/data/dhw-alerts")
async def get_dhw_alerts(
    threshold: float = Query(4.0, description="DHW threshold for bleaching watch"),
    db: Session = Depends(get_db),
):
    """Return readings where Degree Heating Weeks exceed the threshold (NOAA uses 4 = watch, 8 = alert)."""
    records = (
        db.query(OceanMetrics)
        .filter(OceanMetrics.dhw >= threshold)
        .order_by(OceanMetrics.date.desc())
        .limit(100)
        .all()
    )
    return {
        "dhw_threshold": threshold,
        "alert_count": len(records),
        "alerts": jsonable_encoder(clean_json_values([_row_dict(r) for r in records])),
    }


@app.get("/data/summary-by-site")
async def summary_by_site(db: Session = Depends(get_db)):
    """Aggregated stats per monitoring location — great for dashboards & comparisons."""
    from sqlalchemy import func, case

    rows = (
        db.query(
            OceanMetrics.location_name,
            func.count(OceanMetrics.id).label("readings"),
            func.avg(OceanMetrics.sst).label("avg_sst"),
            func.max(OceanMetrics.sst).label("max_sst"),
            func.avg(OceanMetrics.ph).label("avg_ph"),
            func.min(OceanMetrics.ph).label("min_ph"),
            func.avg(OceanMetrics.dhw).label("avg_dhw"),
            func.max(OceanMetrics.dhw).label("max_dhw"),
            func.avg(OceanMetrics.health_score).label("avg_health"),
            func.min(OceanMetrics.health_score).label("min_health"),
            func.sum(case((OceanMetrics.anomaly == True, 1), else_=0)).label("anomaly_count"),
        )
        .group_by(OceanMetrics.location_name)
        .all()
    )

    result = []
    for r in rows:
        result.append({
            "location_name": r.location_name,
            "readings": r.readings,
            "avg_sst": float(r.avg_sst or 0),
            "max_sst": float(r.max_sst or 0),
            "avg_ph": float(r.avg_ph or 0),
            "min_ph": float(r.min_ph or 0),
            "avg_dhw": float(r.avg_dhw or 0),
            "max_dhw": float(r.max_dhw or 0),
            "avg_health": float(r.avg_health or 0),
            "min_health": float(r.min_health or 0),
            "anomaly_count": r.anomaly_count or 0,
        })
    return jsonable_encoder(clean_json_values(result))


@app.get("/data/heatmap")
async def get_heatmap_data(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Returns the latest reading per location — ideal for map heatmap layers."""
    from sqlalchemy import func

    cutoff = datetime.now() - timedelta(days=days)

    # Sub-query: latest date per location
    sub = (
        db.query(
            OceanMetrics.location_name,
            func.max(OceanMetrics.date).label("max_date"),
        )
        .filter(OceanMetrics.date >= cutoff)
        .group_by(OceanMetrics.location_name)
        .subquery()
    )

    records = (
        db.query(OceanMetrics)
        .join(sub,
              (OceanMetrics.location_name == sub.c.location_name) &
              (OceanMetrics.date == sub.c.max_date))
        .all()
    )
    return jsonable_encoder(clean_json_values([_row_dict(r) for r in records]))


@app.get("/data/forecast-accuracy")
async def forecast_accuracy(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Compare predicted vs actual SST and pH — quantify model accuracy."""
    cutoff = datetime.now() - timedelta(days=days)
    records = (
        db.query(OceanMetrics)
        .filter(OceanMetrics.date >= cutoff,
                OceanMetrics.forecast_sst.isnot(None))
        .order_by(OceanMetrics.date)
        .all()
    )
    if not records:
        return {"error": "No forecast data available in this window"}

    sst_errors, ph_errors = [], []
    rows = []
    for r in records:
        sst_err = abs(r.sst - r.forecast_sst) if r.forecast_sst is not None else None
        ph_err  = abs(r.ph - r.forecast_ph)   if r.forecast_ph is not None and r.ph is not None else None
        if sst_err is not None:
            sst_errors.append(sst_err)
        if ph_err is not None:
            ph_errors.append(ph_err)
        rows.append({
            "date": r.date.isoformat() if r.date else None,
            "location_name": r.location_name,
            "actual_sst": r.sst,
            "forecast_sst": r.forecast_sst,
            "sst_error": round(sst_err, 4) if sst_err is not None else None,
            "actual_ph": r.ph,
            "forecast_ph": r.forecast_ph,
            "ph_error": round(ph_err, 4) if ph_err is not None else None,
        })

    summary = {
        "window_days": days,
        "total_forecasts": len(records),
        "sst_mae": round(sum(sst_errors) / len(sst_errors), 4) if sst_errors else None,
        "ph_mae": round(sum(ph_errors) / len(ph_errors), 4) if ph_errors else None,
    }
    return jsonable_encoder(clean_json_values({"summary": summary, "details": rows}))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)