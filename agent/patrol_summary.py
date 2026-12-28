VEHICLE_TYPES = {"car", "truck", "van", "motorcycle", "vehicle"}


def summarize_vehicle_events(events):
    """Summarize vehicle sightings from persisted event dictionaries."""
    summaries = {}
    for event in events:
        if event["object_type"] not in VEHICLE_TYPES:
            continue
        entity_id = event["entity_id"]
        summary = summaries.setdefault(
            entity_id,
            {
                "entity_id": entity_id,
                "total_sightings": 0,
                "entered_count": 0,
                "exited_count": 0,
                "first_timestamp": event["timestamp"],
                "last_timestamp": event["timestamp"],
            },
        )
        summary["total_sightings"] += 1
        if event["activity"] == "entered":
            summary["entered_count"] += 1
        elif event["activity"] == "exited":
            summary["exited_count"] += 1
        summary["first_timestamp"] = min(summary["first_timestamp"], event["timestamp"])
        summary["last_timestamp"] = max(summary["last_timestamp"], event["timestamp"])

    return [summaries[entity_id] for entity_id in sorted(summaries)]
