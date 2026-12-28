from agent.patrol_summary import summarize_vehicle_events


def event(entity_id, activity, timestamp, object_type="truck"):
    return {
        "entity_id": entity_id,
        "object_type": object_type,
        "activity": activity,
        "timestamp": timestamp,
    }


def test_empty_events():
    assert summarize_vehicle_events([]) == []


def test_non_vehicle_events_are_excluded():
    assert summarize_vehicle_events([event("person_01", "entered", "2026-12-29 00:01:00", "person")]) == []


def test_one_entry_and_exit():
    events = [
        event("vehicle_01", "entered", "2026-12-29 00:01:00"),
        event("vehicle_01", "exited", "2026-12-29 00:05:00"),
    ]

    assert summarize_vehicle_events(events) == [
        {
            "entity_id": "vehicle_01",
            "total_sightings": 2,
            "entered_count": 1,
            "exited_count": 1,
            "first_timestamp": "2026-12-29 00:01:00",
            "last_timestamp": "2026-12-29 00:05:00",
        }
    ]


def test_multiple_vehicles_are_sorted_by_entity_id():
    events = [
        event("vehicle_b", "exited", "2026-12-29 00:04:00"),
        event("vehicle_a", "entered", "2026-12-29 00:02:00"),
        event("vehicle_b", "entered", "2026-12-29 00:01:00"),
    ]

    summaries = summarize_vehicle_events(events)

    assert [summary["entity_id"] for summary in summaries] == ["vehicle_a", "vehicle_b"]
    assert summaries[1]["total_sightings"] == 2
    assert summaries[1]["entered_count"] == 1
    assert summaries[1]["exited_count"] == 1
    assert summaries[1]["first_timestamp"] == "2026-12-29 00:01:00"
    assert summaries[1]["last_timestamp"] == "2026-12-29 00:04:00"


def test_entry_only_vehicle_has_zero_exits():
    assert summarize_vehicle_events(
        [
            event("vehicle_01", "entered", "2026-12-29 00:01:00"),
            event("vehicle_01", "parked", "2026-12-29 00:03:00"),
        ]
    ) == [
        {
            "entity_id": "vehicle_01",
            "total_sightings": 2,
            "entered_count": 1,
            "exited_count": 0,
            "first_timestamp": "2026-12-29 00:01:00",
            "last_timestamp": "2026-12-29 00:03:00",
        }
    ]
