from concurrent.futures import ThreadPoolExecutor
import sqlite3
import pytest
from agent.pipeline import run_demo, summarize_entity_activity
import database.db as db


def test_run_demo_is_idempotent(tmp_path, monkeypatch):
    test_db = tmp_path / "test_drone_security.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    first = run_demo()
    frames_after_first = db.fetch_frames()
    events_after_first = db.fetch_events()
    alerts_after_first = db.fetch_alerts()

    second = run_demo()
    frames_after_second = db.fetch_frames()
    events_after_second = db.fetch_events()
    alerts_after_second = db.fetch_alerts()

    assert first == second
    assert len(frames_after_first) > 0
    assert len(events_after_first) > 0
    assert len(alerts_after_first) > 0
    assert len(frames_after_second) == len(frames_after_first)
    assert len(events_after_second) == len(events_after_first)
    assert len(alerts_after_second) == len(alerts_after_first)


def test_run_demo_preserves_unrelated_historical_records(tmp_path, monkeypatch):
    test_db = tmp_path / "test_drone_security.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    db.initialize_database()
    db.insert_frame(
        {
            "frame_id": "HIST_001",
            "timestamp": "2026-12-28 23:00:00",
            "description": "Historical delivery van at warehouse.",
            "objects": ["van"],
            "location": "warehouse",
            "latitude": 12.97,
            "longitude": 77.59,
            "altitude_m": 25.0,
        }
    )
    db.insert_event(
        {
            "entity_id": "van_01",
            "object_type": "van",
            "activity": "parked",
            "location": "warehouse",
            "timestamp": "2026-12-28 23:00:00",
            "frame_id": "HIST_001",
        }
    )
    db.insert_alert(
        {
            "severity": "MEDIUM",
            "message": "Historical alert",
            "reason": "Prior patrol record.",
            "created_at": "2026-12-28 23:00:00",
            "frame_id": "HIST_001",
        }
    )

    run_demo()
    run_demo()

    frame_ids = {f["frame_id"] for f in db.fetch_frames()}
    event_frames = [e["frame_id"] for e in db.fetch_events()]
    alert_messages = [a["message"] for a in db.fetch_alerts()]

    assert "HIST_001" in frame_ids
    assert event_frames.count("HIST_001") == 1
    assert alert_messages.count("Historical alert") == 1


def test_direct_insert_deduplication_including_null_and_empty_frame_id(tmp_path, monkeypatch):
    test_db = tmp_path / "test_drone_security.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))
    db.initialize_database()

    event = {
        "entity_id": "truck_01",
        "object_type": "truck",
        "activity": "entered",
        "location": "main gate",
        "timestamp": "2026-12-29 00:00:00",
        "frame_id": "F001",
    }
    db.insert_event(event)
    db.insert_event(event)
    assert len(db.fetch_events()) == 1

    alert_none = {
        "severity": "HIGH",
        "message": "After-hours motion",
        "reason": "Patrol summary alert.",
        "created_at": "2026-12-29 00:05:00",
        "frame_id": None,
    }
    alert_empty = {**alert_none, "frame_id": ""}
    db.insert_alert(alert_none)
    db.insert_alert(alert_none)
    db.insert_alert(alert_empty)

    alerts = db.fetch_alerts()
    assert len(alerts) == 1
    assert alerts[0]["frame_id"] is None


def test_initialize_database_rejects_preexisting_duplicates_without_deleting(tmp_path, monkeypatch):
    test_db = tmp_path / "legacy.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    with sqlite3.connect(test_db) as conn:
        conn.executescript(
            """
            CREATE TABLE frames (
                frame_id TEXT PRIMARY KEY, timestamp TEXT NOT NULL, description TEXT NOT NULL,
                objects TEXT NOT NULL, location TEXT NOT NULL, latitude REAL, longitude REAL, altitude_m REAL
            );
            CREATE TABLE events (
                id INTEGER PRIMARY KEY AUTOINCREMENT, entity_id TEXT NOT NULL, object_type TEXT NOT NULL,
                activity TEXT NOT NULL, location TEXT NOT NULL, timestamp TEXT NOT NULL, frame_id TEXT NOT NULL
            );
            CREATE TABLE alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT, severity TEXT NOT NULL, message TEXT NOT NULL,
                reason TEXT NOT NULL, created_at TEXT NOT NULL, frame_id TEXT
            );
            INSERT INTO alerts(severity, message, reason, created_at, frame_id)
            VALUES ('HIGH', 'Dup alert', 'Reason', '2026-12-29 00:00:00', NULL);
            INSERT INTO alerts(severity, message, reason, created_at, frame_id)
            VALUES ('HIGH', 'Dup alert', 'Reason', '2026-12-29 00:00:00', '');
            """
        )

    with pytest.raises(RuntimeError, match="alerts"):
        db.initialize_database()

    assert len(db.fetch_alerts()) == 2


def test_concurrent_run_demo_and_direct_inserts_are_idempotent(tmp_path, monkeypatch):
    test_db = tmp_path / "concurrent.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))
    db.initialize_database()

    extra_event = {
        "entity_id": "worker_01",
        "object_type": "person",
        "activity": "walking",
        "location": "north fence",
        "timestamp": "2026-12-29 01:00:00",
        "frame_id": "CONC_01",
    }
    extra_alert = {
        "severity": "MEDIUM",
        "message": "Concurrent alert",
        "reason": "Concurrency test.",
        "created_at": "2026-12-29 01:00:00",
        "frame_id": None,
    }

    def worker(idx):
        if idx % 2 == 0:
            return run_demo()
        db.insert_event(extra_event)
        db.insert_alert(extra_alert)
        return None

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(worker, range(12)))

    baseline_db = tmp_path / "baseline.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(baseline_db))
    baseline = run_demo()

    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))
    assert len(db.fetch_frames()) == baseline["frames_processed"]
    assert len(db.fetch_events()) == len(
        sqlite3.connect(baseline_db).execute("SELECT * FROM events").fetchall()
    ) + 1
    assert len(db.fetch_alerts()) == baseline["alerts_generated"] + 1


def test_summarize_entity_activity_empty():
    assert summarize_entity_activity([]) == []


def test_repeated_blue_f150_entry_logged_in_demo(tmp_path, monkeypatch):
    test_db = tmp_path / "test_repeated_truck.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    run_demo()
    events = db.fetch_events()
    summary = summarize_entity_activity(events)

    truck_rows = [row for row in summary if row["entity_id"] == "vehicle_blue_f150"]
    assert len(truck_rows) == 1
    truck = truck_rows[0]
    assert truck["object_type"] == "truck"
    assert truck["entries"] == 2
    assert truck["exits"] == 1
    assert truck["total_sightings"] == 4
    assert truck["repeated_entry"] is True
    assert "main gate" in truck["locations"]
    assert "garage" in truck["locations"]


def test_query_frames_by_object_time_and_location(tmp_path, monkeypatch):
    test_db = tmp_path / "test_queries.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    run_demo()

    truck_frames = db.query_frames(object_type="truck")
    assert [f["frame_id"] for f in truck_frames] == ["F001", "F005", "F006", "F007"]

    midnight_frames = db.query_frames(
        start_time="2026-12-29 00:00:00",
        end_time="2026-12-29 00:10:00",
    )
    assert [f["frame_id"] for f in midnight_frames] == ["F001", "F002", "F003", "F004", "F005"]

    noon_garage_trucks = db.query_frames(
        object_type="truck",
        start_time="2026-12-29 12:00:00",
        end_time="2026-12-29 12:10:00",
        location_contains="garage",
        text_contains="F150",
    )
    assert [f["frame_id"] for f in noon_garage_trucks] == ["F006", "F007"]


def test_query_frames_exact_object_token_match(tmp_path, monkeypatch):
    test_db = tmp_path / "test_exact_token.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))
    db.initialize_database()

    db.insert_frame(
        {
            "frame_id": "T_CART",
            "timestamp": "2026-12-29 09:00:00",
            "description": "Utility cart near dock.",
            "objects": ["cart"],
            "location": "dock",
            "latitude": 12.97,
            "longitude": 77.59,
            "altitude_m": 20.0,
        }
    )
    db.insert_frame(
        {
            "frame_id": "T_CAR",
            "timestamp": "2026-12-29 09:05:00",
            "description": "Sedan car near gate.",
            "objects": ["car"],
            "location": "main gate",
            "latitude": 12.97,
            "longitude": 77.59,
            "altitude_m": 20.0,
        }
    )

    car_frames = db.query_frames(object_type="car")
    assert [f["frame_id"] for f in car_frames] == ["T_CAR"]
