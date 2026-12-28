from datetime import datetime
from config import LOITERING_MINUTES, LOW_ALTITUDE_THRESHOLD_METERS

def evaluate_alerts(frames):
    alerts, people = [], {}
    for frame in frames:
        if "person" in frame["objects"] and frame["location"] == "main gate":
            people.setdefault(frame["entity_id"], []).append(frame)
        if frame["altitude_m"] < LOW_ALTITUDE_THRESHOLD_METERS:
            alerts.append({"severity":"HIGH",
                "message":f"Drone altitude below safe threshold: {frame['altitude_m']} m",
                "reason":f"Altitude is below configured threshold of {LOW_ALTITUDE_THRESHOLD_METERS} m.",
                "created_at":frame["timestamp"],"frame_id":frame["frame_id"]})
    for entity, observations in people.items():
        if len(observations) >= 2:
            start = datetime.fromisoformat(observations[0]["timestamp"])
            end = datetime.fromisoformat(observations[-1]["timestamp"])
            minutes = (end-start).total_seconds()/60
            if minutes >= LOITERING_MINUTES:
                alerts.append({"severity":"HIGH","message":"Person loitering near the main gate",
                    "reason":f"Simulated entity {entity} observed at the gate for {minutes:.0f} minutes.",
                    "created_at":observations[-1]["timestamp"],"frame_id":observations[-1]["frame_id"]})
    return alerts
