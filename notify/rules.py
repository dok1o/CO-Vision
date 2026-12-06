"""The one alert rule, shared by the scheduler, the dashboard button and the CLI."""

MIN_CONFIDENCE = 0.6
DEVICES = ("stove", "open_chamber", "closed_chamber")
LEVELS = ("green", "yellow", "red")


def level_for(index: float) -> str:
    if index >= 60:
        return "red"
    if index >= 35:
        return "yellow"
    return "green"


def should_alert(risk: dict) -> bool:
    """Alert only on a red night that most forecast scenarios agree on."""
    confidence = risk.get("confidence")
    return (not risk.get("weather_expired") and
            risk.get("level") == "red" and confidence is not None and float(confidence) >= MIN_CONFIDENCE)
