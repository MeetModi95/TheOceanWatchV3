from __future__ import annotations

import csv
import io
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import requests


ERDDAP_BASE = "https://coastwatch.pfeg.noaa.gov/erddap/griddap"
REQUEST_TIMEOUT = 30

NOAA_STATIONS = [
    {"id": 1, "name": "Florida Keys NOAA Station", "region": "Florida Keys", "lat": 24.55, "lng": -81.78},
    {"id": 2, "name": "Flower Garden Banks NOAA Station", "region": "Flower Garden Banks", "lat": 27.90, "lng": -93.60},
    {"id": 3, "name": "Bahamas NOAA Station", "region": "Bahamas", "lat": 25.04, "lng": -77.35},
    {"id": 4, "name": "Puerto Rico NOAA Station", "region": "Puerto Rico", "lat": 18.22, "lng": -66.48},
]

GRID_START_LAT = -89.975
GRID_START_LON = -179.975
GRID_STEP = 0.05


class NOAADataError(Exception):
    pass


def _safe_float(value: Any) -> float:
    if value in (None, "", "NaN", "nan"):
        raise ValueError("Invalid numeric value")
    return float(value)


def _yesterday_utc() -> datetime:
    now = datetime.now(timezone.utc)
    return (now - timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0)


def _days_ago_utc(days: int) -> datetime:
    return _yesterday_utc() - timedelta(days=days)


def _to_iso_day(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT12:00:00Z")


def _snap_to_grid(value: float, start: float, step: float) -> float:
    index = round((value - start) / step)
    snapped = start + (index * step)
    return round(snapped, 3)


def _snap_lat(lat: float) -> float:
    return _snap_to_grid(lat, GRID_START_LAT, GRID_STEP)


def _snap_lng(lng: float) -> float:
    return _snap_to_grid(lng, GRID_START_LON, GRID_STEP)


def _build_erddap_csv_url(
    dataset_id: str,
    variable: str,
    lat: float,
    lng: float,
    start: datetime,
    end: datetime,
) -> str:
    start_s = _to_iso_day(start)
    end_s = _to_iso_day(end)

    # For a single grid cell, use snapped coordinates and no stride syntax on lat/lon.
    return (
        f"{ERDDAP_BASE}/{dataset_id}.csv?"
        f"{variable}[({start_s}):1:({end_s})]"
        f"[({_snap_lat(lat)})]"
        f"[({_snap_lng(lng)})]"
    )


def _download_csv(url: str) -> list[dict[str, str]]:
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    text = response.text.strip()
    if not text:
        raise NOAADataError(f"Empty NOAA response for URL: {url}")

    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)

    if not rows:
        raise NOAADataError(f"No NOAA rows returned for URL: {url}")

    return rows


def _guess_column(rows: list[dict[str, str]], preferred_names: list[str]) -> Optional[str]:
    if not rows:
        return None

    keys = list(rows[0].keys())
    lower_map = {k.lower(): k for k in keys}

    for preferred in preferred_names:
        if preferred.lower() in lower_map:
            return lower_map[preferred.lower()]

    for key in keys:
        lowered = key.lower()
        if any(name.lower() in lowered for name in preferred_names):
            return key

    return None


def _fetch_last_value(dataset_id: str, variable_names: list[str], lat: float, lng: float, days_back: int = 7) -> float:
    start = _days_ago_utc(days_back)
    end = _yesterday_utc()
    errors = []

    for variable in variable_names:
        url = _build_erddap_csv_url(dataset_id, variable, lat, lng, start, end)

        try:
            rows = _download_csv(url)
            value_col = _guess_column(rows, [variable])

            if not value_col:
                raise NOAADataError(f"Could not find value column for variable '{variable}'")

            values = []
            for row in rows:
                try:
                    values.append(_safe_float(row.get(value_col)))
                except Exception:
                    continue

            if not values:
                raise NOAADataError(f"No valid numeric values found for variable '{variable}'")

            return round(values[-1], 2)

        except Exception as e:
            errors.append(f"{variable}: {str(e)}")

    raise NOAADataError(
        f"Failed NOAA fetch for dataset '{dataset_id}'. "
        f"Tried variables: {variable_names}. Errors: {' | '.join(errors)}"
    )


def _fetch_series(dataset_id: str, variable_names: list[str], lat: float, lng: float, days_back: int = 14) -> list[dict[str, Any]]:
    start = _days_ago_utc(days_back)
    end = _yesterday_utc()
    errors = []

    for variable in variable_names:
        url = _build_erddap_csv_url(dataset_id, variable, lat, lng, start, end)

        try:
            rows = _download_csv(url)

            time_col = _guess_column(rows, ["time"])
            value_col = _guess_column(rows, [variable])

            if not time_col:
                raise NOAADataError(f"Could not find time column for variable '{variable}'")
            if not value_col:
                raise NOAADataError(f"Could not find value column for variable '{variable}'")

            result = []
            for row in rows:
                raw_time = row.get(time_col, "")
                raw_value = row.get(value_col)

                try:
                    value = _safe_float(raw_value)
                except Exception:
                    continue

                label = raw_time[:10]
                try:
                    dt = datetime.fromisoformat(label)
                    label = dt.strftime("%b %d")
                except Exception:
                    pass

                result.append({"date": label, "value": round(value, 2)})

            if not result:
                raise NOAADataError(f"No valid timeseries data found for variable '{variable}'")

            return result

        except Exception as e:
            errors.append(f"{variable}: {str(e)}")

    raise NOAADataError(
        f"Failed NOAA timeseries fetch for dataset '{dataset_id}'. "
        f"Tried variables: {variable_names}. Errors: {' | '.join(errors)}"
    )


def fetch_noaa_stations() -> list[dict[str, Any]]:
    return NOAA_STATIONS


def get_latest_noaa_data_date() -> str:
    return _yesterday_utc().strftime("%Y-%m-%d")


def fetch_noaa_data(station_id: Optional[int] = None) -> dict[str, Any]:
    station = NOAA_STATIONS[0] if station_id is None else next(
        (s for s in NOAA_STATIONS if s["id"] == station_id),
        None,
    )

    if not station:
        raise NOAADataError(f"Unknown NOAA station_id: {station_id}")

    lat = station["lat"]
    lng = station["lng"]

    sst = _fetch_last_value("noaacrwsstDaily", ["analysed_sst"], lat, lng)
    sst_anomaly = _fetch_last_value(
        "noaacrwsstanomalyDaily",
        ["sea_surface_temperature_anomaly"],
        lat,
        lng,
    )
    dhw = _fetch_last_value("noaacrwdhwDaily", ["degree_heating_week"], lat, lng)
    hotspot = _fetch_last_value("noaacrwhotspotDaily", ["hotspot"], lat, lng)

    if dhw >= 8:
        alert_level = "Alert Level 2"
    elif dhw >= 4:
        alert_level = "Alert Level 1"
    elif hotspot > 0:
        alert_level = "Watch"
    else:
        alert_level = "No Stress"

    return {
        "source": "NOAA Coral Reef Watch",
        "station_id": station["id"],
        "reef_region": station["region"],
        "station_name": station["name"],
        "lat": _snap_lat(lat),
        "lng": _snap_lng(lng),
        "sst_celsius": round(sst, 2),
        "sst_anomaly": round(sst_anomaly, 2),
        "dhw": round(dhw, 2),
        "hotspot": round(hotspot, 2),
        "bleaching_alert_area": alert_level,
    }


def fetch_noaa_timeseries(station_id: Optional[int] = None) -> dict[str, list[dict[str, Any]]]:
    station = NOAA_STATIONS[0] if station_id is None else next(
        (s for s in NOAA_STATIONS if s["id"] == station_id),
        None,
    )

    if not station:
        raise NOAADataError(f"Unknown NOAA station_id: {station_id}")

    lat = station["lat"]
    lng = station["lng"]

    temp_series = _fetch_series("noaacrwsstDaily", ["analysed_sst"], lat, lng, days_back=14)
    anomaly_series = _fetch_series(
        "noaacrwsstanomalyDaily",
        ["sea_surface_temperature_anomaly"],
        lat,
        lng,
        days_back=14,
    )
    dhw_series = _fetch_series("noaacrwdhwDaily", ["degree_heating_week"], lat, lng, days_back=14)

    return {
        "temp_series": temp_series,
        "anomaly_series": anomaly_series,
        "dhw_series": dhw_series,
    }