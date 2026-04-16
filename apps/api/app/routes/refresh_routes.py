from fastapi import APIRouter
from ..services.noaa_refresh_service import refresh_all_stations_cache

router = APIRouter()


@router.post("/")
def manual_refresh():
    return refresh_all_stations_cache()