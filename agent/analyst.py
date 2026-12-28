from agent.alert_engine import recommend_action
from agent.pipeline import summarize_entity_activity


def generate_patrol_summary(frames, events, alerts):
    """Generate a deterministic one-sentence summary of the indexed patrol."""
    if not frames:
        return "No patrol frames indexed yet; click 'Process simulated patrol' to generate a summary."

    timestamps = sorted(f["timestamp"] for f in frames if f.get("timestamp"))
    start_hhmm = timestamps[0][11:16] if timestamps else "unknown"
    end_hhmm = timestamps[-1][11:16] if timestamps else "unknown"

    object_types = sorted(
        {
            obj.strip()
            for f in frames
            for obj in str(f.get("objects", "")).split(",")
            if obj.strip()
        }
    )
    locations = sorted({f["location"] for f in frames if f.get("location")})

    entity_summary = summarize_entity_activity(events)
    repeated = [
        f"{row['entity_id']} entered {row['entries']} times"
        for row in entity_summary
        if row.get("repeated_entry")
    ]

    obj_text = ", ".join(object_types) if object_types else "no objects"
    if repeated:
        obj_text = f"{obj_text} ({'; '.join(repeated)})"
    loc_text = ", ".join(locations) if locations else "the monitored property"

    alert_count = len(alerts)
    alert_word = "alert" if alert_count == 1 else "alerts"
    return (
        f"Patrol indexed {len(frames)} frames ({start_hhmm}–{end_hhmm}), observing {obj_text} "
        f"across {loc_text} and triggering {alert_count} {alert_word}."
    )


def answer_question(question, frames, events, alerts):
    """Answer follow-up questions deterministically over indexed frames, events, and alerts."""
    q = (question or "").strip().lower()
    if not q:
        return "Please enter a question about the patrol (for example: 'What objects were in the video?')."

    if not frames:
        return "No patrol data is indexed yet. Click 'Process simulated patrol' first."

    locations = sorted({f["location"] for f in frames if f.get("location")})
    matched_location = next((loc for loc in locations if loc.lower() in q), None)
    if matched_location:
        loc_frames = [f for f in frames if f.get("location", "").lower() == matched_location.lower()]
        details = "; ".join(f"{f['timestamp']} — {f['description']}" for f in loc_frames)
        return f"Activity at {matched_location} ({len(loc_frames)} frames): {details}"

    if any(k in q for k in ("summary", "summarize", "recap", "overview", "what happened")):
        return generate_patrol_summary(frames, events, alerts)

    if any(k in q for k in ("alert", "midnight", "loiter", "altitude", "recommend", "warning", "danger")):
        matching = alerts
        if "midnight" in q or "after-hours" in q or "night" in q:
            matching = [
                a for a in alerts
                if "midnight" in (a.get("message") or "").lower()
                or "after-hours" in (a.get("message") or "").lower()
                or "00:" in (a.get("created_at") or "")
            ]
        elif "loiter" in q:
            matching = [a for a in alerts if "loiter" in (a.get("message") or "").lower()]
        elif "altitude" in q:
            matching = [a for a in alerts if "altitude" in (a.get("message") or "").lower()]

        if not matching:
            return "No matching alerts were found for that query."

        lines = []
        for a in matching:
            rec = a.get("recommendation") or recommend_action(a)
            lines.append(
                f"- [{a['severity']}] {a['created_at']}: {a['message']} ({a['reason']}) "
                f"Recommended: {rec}"
            )
        return "\n".join(lines)

    if any(k in q for k in ("truck", "f150", "ford", "vehicle", "enter", "exit", "twice", "how many times")):
        summary = summarize_entity_activity(events)
        vehicle_rows = [
            r for r in summary
            if r["object_type"] in {"truck", "car", "van", "motorcycle", "vehicle"}
            or "f150" in r["entity_id"].lower()
        ]
        if not vehicle_rows:
            return "No vehicle entries or exits were recorded in the indexed events."
        lines = [
            f"- `{r['entity_id']}` ({r['object_type']}): {r['entries']} entries, {r['exits']} exits, "
            f"{r['total_sightings']} total sightings across {r['locations']} "
            f"({r['first_seen']} to {r['last_seen']})."
            for r in vehicle_rows
        ]
        return "\n".join(lines)

    if any(k in q for k in ("object", "what was", "seen", "detect", "spotted", "who")):
        counts = {}
        for e in events:
            obj = e.get("object_type", "unknown")
            counts[obj] = counts.get(obj, 0) + 1
        if not counts:
            object_list = sorted(
                {
                    obj.strip()
                    for f in frames
                    for obj in str(f.get("objects", "")).split(",")
                    if obj.strip()
                }
            )
            return f"Objects observed in frames: {', '.join(object_list)}."
        parts = [f"{obj} ({count} event{'s' if count != 1 else ''})" for obj, count in sorted(counts.items())]
        return f"Observed objects across {len(frames)} indexed frames: {', '.join(parts)}."

    if any(k in q for k in ("where", "location", "gate", "garage")):
        locations = sorted({f["location"] for f in frames if f.get("location")})
        for loc in locations:
            if loc.lower() in q:
                loc_frames = [f for f in frames if f.get("location", "").lower() == loc.lower()]
                details = "; ".join(f"{f['timestamp']} — {f['description']}" for f in loc_frames)
                return f"Activity at {loc} ({len(loc_frames)} frames): {details}"
        return f"Monitored locations observed in this patrol: {', '.join(locations)}."

    return (
        f"{generate_patrol_summary(frames, events, alerts)} "
        "Try asking about objects observed, Blue Ford F150 entries, midnight alerts, or locations."
    )
