def generate_prevention_actions(risk_level: str):
    actions = {
        "High": [
            "Restrict tourism pressure in vulnerable reef zones",
            "Increase field monitoring frequency",
            "Issue bleaching early warnings to stakeholders",
            "Limit local pollution and sediment runoff",
        ],
        "Moderate": [
            "Monitor SST and DHW daily",
            "Reduce nearby human disturbance",
            "Prepare rapid response teams",
        ],
        "Low": [
            "Maintain routine monitoring",
            "Track reef health trends weekly",
        ],
    }

    return {
        "risk_level": risk_level,
        "recommended_actions": actions.get(risk_level, ["Maintain observation"]),
    }