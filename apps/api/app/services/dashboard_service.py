from datetime import datetime, timezone

from ..core.noaa_cache import load_cache


def get_dashboard_payload(station_id=None):
    cache = load_cache()
    station_key = str(station_id or "default")
    cached_station_payload = cache.get(station_key)

    if cached_station_payload:
        cached_station_payload["status"] = "ok"
        cached_station_payload["data_source_mode"] = "cache_only"
        cached_station_payload["updated_at"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        return cached_station_payload

    return {
        "status": "pending",
        "data_source_mode": "cache_only",
        "message": "Awaiting first NOAA sync",
        "details": "No cached NOAA snapshot exists yet. Run the refresh job once.",
        "stations": [],
        "updated_at": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
    }