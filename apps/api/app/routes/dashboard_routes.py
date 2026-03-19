from fastapi import APIRouter, Query
from ..services.dashboard_service import get_dashboard_payload

router = APIRouter()


@router.get("/summary")
def summary(station_id: int | None = Query(default=None)):
    return get_dashboard_payload(station_id=station_id)