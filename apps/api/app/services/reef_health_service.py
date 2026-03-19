def calculate_reef_health(noaa_data: dict, allen_data: dict):
    score = 100

    score -= int(noaa_data["sst_anomaly"] * 15)
    score -= int(noaa_data["dhw"] * 4)

    if allen_data["turbidity_level"] == "Moderate":
        score -= 8

    score = max(score, 0)

    if score >= 75:
        status = "Healthy"
    elif score >= 50:
        status = "Watch"
    else:
        status = "Critical"

    return {
        "reef_region": noaa_data["reef_region"],
        "reef_health_score": score,
        "status": status,
    }