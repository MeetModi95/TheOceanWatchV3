from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
import requests


REQUEST_TIMEOUT = 30

NOAA_STATIONS = [
    {
        "id": 1,
        "name": "Florida Keys NOAA Station",
        "region": "Florida Keys",
        "source_file": "https://coralreefwatch.noaa.gov/product/vs/data/florida_keys.txt",
        "lat": 24.55,
        "lng": -81.78,
    },
    {
        "id": 2,
        "name": "Flower Garden Banks NOAA Station",
        "region": "Flower Garden Banks",
        "source_file": "https://coralreefwatch.noaa.gov/product/vs/data/flower_garden.txt",
        "lat": 27.90,
        "lng": -93.60,
    },
    {
        "id": 3,
        "name": "Northern Bahamas NOAA Station",
        "region": "Northern Bahamas",
        "source_file": "https://coralreefwatch.noaa.gov/product/vs/data/northern_bahamas.txt",
        "lat": 25.04,
        "lng": -77.35,
    },
    {
        "id": 4,
        "name": "Puerto Rico NOAA Station",
        "region": "Puerto Rico",
        "source_file": "https://coralreefwatch.noaa.gov/product/vs/data/puerto_rico.txt",
        "lat": 18.22,
        "lng": -66.48,
    },
]


class NOAADataError(Exception):
    pass


def fetch_noaa_stations() -> list[dict[str, Any]]:
    return NOAA_STATIONS


def _get_station(station_id: Optional[int]) -> dict[str, Any]:
    if station_id is None:
        return NOAA_STATIONS[0]

    station = next((s for s in NOAA_STATIONS if s["id"] == station_id), None)
    if not station:
        raise NOAADataError(f"Unknown NOAA station_id: {station_id}")
    return station


def _download_text(url: str) -> str:
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    if not response.text.strip():
        raise NOAADataError(f"Empty NOAA response from {url}")
    return response.text


def _parse_virtual_station_text(text: str) -> dict[str, Any]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 25:
        raise NOAADataError("Unexpected NOAA virtual-station file format")

    # Header date is embedded in data rows; we read all valid records.
    records = []
    for line in lines:
        parts = line.split()
        if len(parts) < 10:
            continue

        try:
            year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])

            sst_min = float(parts[3])
            sst_max = float(parts[4])
            sst_90th = float(parts[5])
            ssta_90th = float(parts[6])
            hotspot_90th = float(parts[7])
            dhw = float(parts[8])
            alert_value = parts[9]

            records.append(
                {
                    "date": f"{year:04d}-{month:02d}-{day:02d}",
                    "sst_min": sst_min,
                    "sst_max": sst_max,
                    "sst_90th": sst_90th,
                    "ssta_90th": ssta_90th,
                    "hotspot_90th": hotspot_90th,
                    "dhw": dhw,
                    "alert_value": alert_value,
                }
            )
        except Exception:
            continue

    if not records:
        raise NOAADataError("No valid NOAA virtual-station records found")

    latest = records[-1]
    return {
        "latest": latest,
        "records": records,
    }


def _map_alert(alert_value: str) -> str:
    mapping = {
        "0": "No Stress",
        "1": "Watch",
        "2": "Warning",
        "3": "Alert Level 1",
        "4": "Alert Level 2",
        "5": "Alert Level 3",
        "6": "Alert Level 4",
        "7": "Alert Level 5",
    }
    return mapping.get(str(alert_value), str(alert_value))


def get_latest_noaa_data_date() -> str:
    # true source-of-truth comes from the downloaded file in payload;
    # this function is only used for fallback labeling before refresh.
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def fetch_noaa_data(station_id: Optional[int] = None) -> dict[str, Any]:
    station = _get_station(station_id)
    text = _download_text(station["source_file"])
    parsed = _parse_virtual_station_text(text)
    latest = parsed["latest"]

    return {
        "source": "NOAA Coral Reef Watch Regional Virtual Station",
        "station_id": station["id"],
        "reef_region": station["region"],
        "station_name": station["name"],
        "lat": station["lat"],
        "lng": station["lng"],
        "noaa_data_date": latest["date"],
        "sst_celsius": round(latest["sst_90th"], 2),
        "sst_anomaly": round(latest["ssta_90th"], 2),
        "dhw": round(latest["dhw"], 2),
        "hotspot": round(latest["hotspot_90th"], 2),
        "bleaching_alert_area": _map_alert(latest["alert_value"]),
    }


def fetch_noaa_timeseries(station_id: Optional[int] = None) -> dict[str, list[dict[str, Any]]]:
    station = _get_station(station_id)
    text = _download_text(station["source_file"])
    parsed = _parse_virtual_station_text(text)
    records = parsed["records"][-14:]

    temp_series = []
    anomaly_series = []
    dhw_series = []

    for row in records:
        label = row["date"][5:]
        temp_series.append({"date": label, "value": round(row["sst_90th"], 2)})
        anomaly_series.append({"date": label, "value": round(row["ssta_90th"], 2)})
        dhw_series.append({"date": label, "value": round(row["dhw"], 2)})

    return {
        "temp_series": temp_series,
        "anomaly_series": anomaly_series,
        "dhw_series": dhw_series,
    }