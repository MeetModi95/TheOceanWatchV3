def predict_bleaching_risk(noaa_data: dict, allen_data: dict):
    score = 0

    if noaa_data["sst_anomaly"] > 1.0:
        score += 30
    if noaa_data["dhw"] > 4.0:
        score += 30
    if noaa_data["hotspot"] > 1.0:
        score += 20
    if allen_data["turbidity_level"] == "Moderate":
        score += 10

    if score >= 70:
        risk_level = "High"
        probability = 0.84
    elif score >= 40:
        risk_level = "Moderate"
        probability = 0.61
    else:
        risk_level = "Low"
        probability = 0.22

    return {
        "reef_region": noaa_data["reef_region"],
        "bleaching_probability": probability,
        "risk_level": risk_level,
        "confidence": 0.81,
    }