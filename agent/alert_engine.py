from datetime import datetime
from config import (
    LOITERING_MINUTES,
    LOW_ALTITUDE_THRESHOLD_METERS,
    NIGHT_END_HOUR,
    NIGHT_START_HOUR,
)


def _is_after_hours(dt):
    return dt.hour >= NIGHT_START_HOUR or dt.hour < NIGHT_END_HOUR


def recommend_action(alert):
    """Return a deterministic recommended action for a security or safety alert."""
    message = (alert.get("message") or "").lower()
    if "altitude" in message:
        return (
            f"Pause descent, check obstacle clearance, and climb above "
            f"{LOW_ALTITUDE_THRESHOLD_METERS} m."
        )
    if "loitering" in message:
        if "after-hours" in message or "midnight" in message:
            return "Dispatch on-site security to verify the main gate and review patrol footage."
        return "Notify gate security to verify authorization near the main gate."
    return "Review the flagged frame and verify property status."


def evaluate_alerts(frames):
    alerts, people = [], {}
    for frame in frames:
        if "person" in frame["objects"] and frame["location"] == "main gate":
            people.setdefault(frame["entity_id"], []).append(frame)
        if frame["altitude_m"] < LOW_ALTITUDE_THRESHOLD_METERS:
            alert = {
                "severity": "HIGH",
                "message": f"Drone altitude below safe threshold: {frame['altitude_m']} m",
                "reason": f"Altitude is below configured threshold of {LOW_ALTITUDE_THRESHOLD_METERS} m.",
                "created_at": frame["timestamp"],
                "frame_id": frame["frame_id"],
            }
            alert["recommendation"] = recommend_action(alert)
            alerts.append(alert)
    for entity, observations in people.items():
        if len(observations) >= 2:
            start = datetime.fromisoformat(observations[0]["timestamp"])
            end = datetime.fromisoformat(observations[-1]["timestamp"])
            minutes = (end - start).total_seconds() / 60
            if minutes >= LOITERING_MINUTES:
                after_hours = _is_after_hours(start) or _is_after_hours(end)
                message = (
                    "Person loitering near the main gate during after-hours (midnight)"
                    if after_hours
                    else "Person loitering near the main gate"
                )
                reason = (
                    f"Simulated entity {entity} observed at the gate for {minutes:.0f} minutes "
                    f"during after-hours ({start.strftime('%H:%M')}–{end.strftime('%H:%M')})."
                    if after_hours
                    else f"Simulated entity {entity} observed at the gate for {minutes:.0f} minutes."
                )
                alert = {
                    "severity": "HIGH",
                    "message": message,
                    "reason": reason,
                    "created_at": observations[-1]["timestamp"],
                    "frame_id": observations[-1]["frame_id"],
                }
                alert["recommendation"] = recommend_action(alert)
                alerts.append(alert)
    return alerts
