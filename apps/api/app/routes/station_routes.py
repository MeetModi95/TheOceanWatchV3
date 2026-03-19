from fastapi import APIRouter
from ..clients.noaa_client import fetch_noaa_stations

router = APIRouter()


@router.get("/")
def list_stations():
    return {"stations": fetch_noaa_stations()}