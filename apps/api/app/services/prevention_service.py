def generate_prevention_actions(risk_level: str):
    actions = {
        "High": [
            "Restrict tourism pressure in vulnerable reef zones",
            "Increase field monitoring frequency to daily checks",
            "Issue bleaching early warnings to local stakeholders",
            "Reduce local runoff, sediment, and pollution exposure",
            "Prioritize rapid-response reef assessment teams",
        ],
        "Moderate": [
            "Monitor SST and DHW every day",
            "Reduce nearby human disturbance where possible",
            "Prepare response teams for potential escalation",
            "Increase visual reef-health inspections",
        ],
        "Low": [
            "Maintain routine monitoring",
            "Track reef health trends weekly",
            "Preserve baseline habitat conditions",
        ],
    }

    rationale = {
        "High": "Thermal stress indicators suggest high bleaching pressure and immediate mitigation is recommended.",
        "Moderate": "Stress indicators show elevated risk and closer monitoring is required.",
        "Low": "Current stress is manageable, but continued monitoring is still important.",
    }

    priority = {
        "High": "Immediate",
        "Moderate": "Near-term",
        "Low": "Routine",
    }

    return {
        "risk_level": risk_level,
        "priority": priority.get(risk_level, "Routine"),
        "rationale": rationale.get(risk_level, "Maintain observation."),
        "recommended_actions": actions.get(risk_level, ["Maintain observation"]),
    }