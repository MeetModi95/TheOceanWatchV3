def detect_anomalies(noaa_data: dict):
    anomaly_score = 0
    reasons = []

    if noaa_data["sst_anomaly"] >= 1.5:
        anomaly_score += 40
        reasons.append("High SST anomaly")
    elif noaa_data["sst_anomaly"] >= 1.0:
        anomaly_score += 25
        reasons.append("Elevated SST anomaly")

    if noaa_data["dhw"] >= 8:
        anomaly_score += 35
        reasons.append("Extreme DHW")
    elif noaa_data["dhw"] >= 4:
        anomaly_score += 20
        reasons.append("Elevated DHW")

    if noaa_data["hotspot"] >= 1.0:
        anomaly_score += 15
        reasons.append("Active hotspot")

    anomaly_detected = anomaly_score >= 35

    severity = "Low"
    if anomaly_score >= 70:
        severity = "High"
    elif anomaly_score >= 45:
        severity = "Moderate"

    return {
        "reef_region": noaa_data["reef_region"],
        "anomaly_detected": anomaly_detected,
        "anomaly_score": anomaly_score,
        "severity": severity,
        "reasons": reasons if reasons else ["No significant anomaly"],
    }