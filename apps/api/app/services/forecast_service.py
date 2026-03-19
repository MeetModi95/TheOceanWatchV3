def forecast_environment(noaa_data: dict):
    current_sst = noaa_data["sst_celsius"]
    current_dhw = noaa_data["dhw"]

    return {
        "reef_region": noaa_data["reef_region"],
        "forecast_days": 14,
        "sst_forecast": round(current_sst + 0.6, 2),
        "dhw_forecast": round(current_dhw + 1.2, 2),
        "trend": "warming",
    }