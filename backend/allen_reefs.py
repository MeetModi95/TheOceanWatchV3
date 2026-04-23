ALLEN_US_REEFS = [
    {
        "name": "Florida Reef Tract",
        "lat_min": 24.0,
        "lat_max": 27.5,
        "lon_min": -83,
        "lon_max": -79
    },
    {
        "name": "Hawaii Coral Reef",
        "lat_min": 18,
        "lat_max": 23,
        "lon_min": -161,
        "lon_max": -154
    },
    {
        "name": "Puerto Rico Reef",
        "lat_min": 17,
        "lat_max": 19,
        "lon_min": -68,
        "lon_max": -64
    }
]
def detect_allen_reef(lat, lon):

    for reef in ALLEN_US_REEFS:
        if (
            reef["lat_min"] <= lat <= reef["lat_max"]
            and reef["lon_min"] <= lon <= reef["lon_max"]
        ):
            return reef["name"]

    return None