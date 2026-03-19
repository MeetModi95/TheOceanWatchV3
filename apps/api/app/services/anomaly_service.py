def detect_anomalies(noaa_data: dict):
    anomaly_detected = noaa_data["sst_anomaly"] > 1.2 or noaa_data["dhw"] > 5.0

    return {
        "reef_region": noaa_data["reef_region"],
        "anomaly_detected": anomaly_detected,
        "reason": "Unusual thermal stress pattern" if anomaly_detected else "No significant anomaly",
    }