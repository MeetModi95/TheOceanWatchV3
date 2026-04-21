import requests
from config import API_BASE_URL, REQUEST_TIMEOUT


def fetch(endpoint):
    try:
        response = requests.get(
            f"{API_BASE_URL}/{endpoint}",
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        return None


def get_overview(days):
    return fetch(f"overview?days={days}")


def get_map(days):
    return fetch(f"map?days={days}")


def get_analytics(days):
    return fetch(f"analytics?days={days}")


def get_anomalies(days):
    return fetch(f"anomalies?days={days}")