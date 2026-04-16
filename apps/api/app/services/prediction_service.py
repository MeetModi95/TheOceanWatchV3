def predict_bleaching_risk(noaa_data: dict, allen_data: dict):
    score = 0

    sst_anomaly = noaa_data["sst_anomaly"]
    dhw = noaa_data["dhw"]
    hotspot = noaa_data["hotspot"]

    if sst_anomaly >= 1.5:
        score += 35
    elif sst_anomaly >= 1.0:
        score += 25
    elif sst_anomaly >= 0.5:
        score += 10

    if dhw >= 8:
        score += 35
    elif dhw >= 4:
        score += 25
    elif dhw >= 1:
        score += 10

    if hotspot >= 1.0:
        score += 15
    elif hotspot > 0:
        score += 8

    benthic_class = allen_data.get("benthic_class", "")
    geomorphic_class = allen_data.get("geomorphic_class", "")

    if "Coral" in benthic_class:
        score += 8
    if "Reef" in geomorphic_class or "Slope" in geomorphic_class or "Bank" in geomorphic_class:
        score += 7

    if score >= 75:
        risk_level = "High"
        probability = 0.86
    elif score >= 45:
        risk_level = "Moderate"
        probability = 0.63
    else:
        risk_level = "Low"
        probability = 0.28

    return {
        "reef_region": noaa_data["reef_region"],
        "bleaching_probability": probability,
        "risk_level": risk_level,
        "confidence": 0.84,
        "risk_score": score,
    }