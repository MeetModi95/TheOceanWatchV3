def calculate_reef_health(noaa_data: dict, allen_data: dict):
    score = 100

    score -= int(noaa_data["sst_anomaly"] * 15)
    score -= int(noaa_data["dhw"] * 4)

    benthic_class = allen_data.get("benthic_class", "")
    geomorphic_class = allen_data.get("geomorphic_class", "")

    if "Coral" in benthic_class:
        score -= 5

    if "Reef" in geomorphic_class:
        score -= 3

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