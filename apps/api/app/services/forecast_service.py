def forecast_environment(noaa_data: dict):
    current_sst = noaa_data["sst_celsius"]
    current_dhw = noaa_data["dhw"]
    current_hotspot = noaa_data["hotspot"]
    current_anomaly = noaa_data["sst_anomaly"]

    # simple forward projection from current stress indicators
    sst_forecast_7d = round(current_sst + 0.2, 2)
    sst_forecast_14d = round(current_sst + 0.4, 2)

    dhw_forecast_7d = round(current_dhw + max(current_hotspot * 0.5, 0.2), 2)
    dhw_forecast_14d = round(current_dhw + max(current_hotspot * 1.0, 0.5), 2)

    if current_anomaly >= 1.5 or current_dhw >= 8:
        trend = "critical warming"
    elif current_anomaly >= 1.0 or current_dhw >= 4:
        trend = "warming"
    else:
        trend = "stable"

    return {
        "reef_region": noaa_data["reef_region"],
        "forecast_days": 14,
        "sst_forecast_7d": sst_forecast_7d,
        "sst_forecast_14d": sst_forecast_14d,
        "dhw_forecast_7d": dhw_forecast_7d,
        "dhw_forecast_14d": dhw_forecast_14d,
        "trend": trend,
    }