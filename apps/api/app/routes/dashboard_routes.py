from ..services.noaa_refresh_service import LAST_REFRESH_TIME
from typing import Optional
from fastapi import APIRouter, Query
from ..services.dashboard_service import get_dashboard_payload
from ..core.noaa_cache import load_cache
router = APIRouter()


@router.get("/summary")
def summary(station_id: Optional[int] = Query(default=None)):
    return get_dashboard_payload(station_id=station_id)

@router.get("/last-refresh")
def get_last_refresh():
    cache = load_cache()

    if "default" in cache:
        return {
            "last_refresh": cache["default"].get("last_scheduler_refresh_at")
        }

    return {"last_refresh": None}