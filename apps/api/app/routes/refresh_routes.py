from fastapi import APIRouter
from ..services.noaa_refresh_service import refresh_all_stations_cache

router = APIRouter()


@router.post("/")
def manual_refresh():
    try:
        refresh_all_stations_cache()
        return {"status": "NOAA data refreshed successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}