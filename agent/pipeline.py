from data.simulated_frames import SIMULATED_FRAMES
from database.db import initialize_database, insert_frame, insert_event, insert_alert
from agent.alert_engine import evaluate_alerts


def summarize_entity_activity(events):
    """Aggregate entry/exit counts and sighting windows per tracked entity."""
    grouped = {}
    for event in events:
        entity_id = event.get("entity_id", "unknown")
        object_type = event.get("object_type", "unknown")
        key = (entity_id, object_type)
        bucket = grouped.setdefault(
            key,
            {
                "entity_id": entity_id,
                "object_type": object_type,
                "entries": 0,
                "exits": 0,
                "total_sightings": 0,
                "locations": set(),
                "timestamps": [],
            },
        )
        activity = (event.get("activity") or "").strip().lower()
        if activity == "entered":
            bucket["entries"] += 1
        elif activity == "exited":
            bucket["exits"] += 1
        bucket["total_sightings"] += 1
        if event.get("location"):
            bucket["locations"].add(event["location"])
        if event.get("timestamp"):
            bucket["timestamps"].append(event["timestamp"])

    summary = []
    for bucket in grouped.values():
        timestamps = sorted(bucket["timestamps"])
        summary.append(
            {
                "entity_id": bucket["entity_id"],
                "object_type": bucket["object_type"],
                "entries": bucket["entries"],
                "exits": bucket["exits"],
                "total_sightings": bucket["total_sightings"],
                "repeated_entry": bucket["entries"] >= 2,
                "locations": ", ".join(sorted(bucket["locations"])),
                "first_seen": timestamps[0] if timestamps else "",
                "last_seen": timestamps[-1] if timestamps else "",
            }
        )

    summary.sort(key=lambda row: (-row["entries"], -row["total_sightings"], row["entity_id"]))
    return summary


def run_demo():
    initialize_database()
    for frame in SIMULATED_FRAMES:
        insert_frame(frame)
        for obj in frame["objects"]:
            insert_event({"entity_id":frame["entity_id"],"object_type":obj,"activity":frame["activity"],
                "location":frame["location"],"timestamp":frame["timestamp"],"frame_id":frame["frame_id"]})
    alerts = evaluate_alerts(SIMULATED_FRAMES)
    for alert in alerts:
        insert_alert(alert)
    return {"frames_processed":len(SIMULATED_FRAMES),"alerts_generated":len(alerts)}
