import sqlite3
from pathlib import Path
from config import DATABASE_PATH

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def connect():
    conn = sqlite3.connect(DATABASE_PATH, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def _table_exists(conn, table_name):
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (table_name,),
    ).fetchone()
    return row is not None


def _validate_existing_uniqueness(conn):
    if _table_exists(conn, "events"):
        dup_events = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT 1 FROM events
                GROUP BY entity_id, object_type, activity, location, timestamp, frame_id
                HAVING COUNT(*) > 1
            )
            """
        ).fetchone()[0]
        if dup_events > 0:
            raise RuntimeError(
                f"Cannot enforce unique index on 'events': found {dup_events} duplicate group(s) in existing database."
            )

    if _table_exists(conn, "alerts"):
        dup_alerts = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT 1 FROM alerts
                GROUP BY severity, message, reason, created_at, COALESCE(frame_id, '')
                HAVING COUNT(*) > 1
            )
            """
        ).fetchone()[0]
        if dup_alerts > 0:
            raise RuntimeError(
                f"Cannot enforce unique index on 'alerts': found {dup_alerts} duplicate group(s) in existing database."
            )


def initialize_database():
    with connect() as conn:
        _validate_existing_uniqueness(conn)
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            conn.executescript(f.read())

def insert_frame(x):
    with connect() as conn:
        conn.execute("INSERT OR REPLACE INTO frames VALUES (?,?,?,?,?,?,?,?)",
            (x["frame_id"],x["timestamp"],x["description"],",".join(x["objects"]),x["location"],x["latitude"],x["longitude"],x["altitude_m"]))

def insert_event(x):
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO events(entity_id,object_type,activity,location,timestamp,frame_id)
            VALUES (?,?,?,?,?,?)
            ON CONFLICT DO NOTHING
            """,
            (x["entity_id"], x["object_type"], x["activity"], x["location"], x["timestamp"], x["frame_id"]),
        )

def insert_alert(x):
    frame_id = x.get("frame_id")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO alerts(severity,message,reason,created_at,frame_id)
            VALUES (?,?,?,?,?)
            ON CONFLICT DO NOTHING
            """,
            (x["severity"], x["message"], x["reason"], x["created_at"], frame_id),
        )

FRAME_COLUMNS = [
    "frame_id",
    "timestamp",
    "description",
    "objects",
    "location",
    "latitude",
    "longitude",
    "altitude_m",
]


def _fetch(query, columns, params=()):
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(zip(columns, row)) for row in rows]

def fetch_frames():
    return _fetch(
        "SELECT frame_id,timestamp,description,objects,location,latitude,longitude,altitude_m FROM frames ORDER BY timestamp",
        FRAME_COLUMNS,
    )


def query_frames(
    object_type=None,
    start_time=None,
    end_time=None,
    location_contains=None,
    text_contains=None,
):
    """Query indexed frames in SQLite by object type, time window, location, and description text."""
    clauses = []
    params = []

    if object_type and object_type.strip() and object_type.strip() != "All":
        clauses.append("',' || objects || ',' LIKE ?")
        params.append(f"%,{object_type.strip()},%")
    if start_time and start_time.strip():
        clauses.append("timestamp >= ?")
        params.append(start_time.strip())
    if end_time and end_time.strip():
        clauses.append("timestamp <= ?")
        params.append(end_time.strip())
    if location_contains and location_contains.strip():
        clauses.append("LOWER(location) LIKE ?")
        params.append(f"%{location_contains.strip().lower()}%")
    if text_contains and text_contains.strip():
        clauses.append("LOWER(description) LIKE ?")
        params.append(f"%{text_contains.strip().lower()}%")

    where_sql = f"WHERE {' AND '.join(clauses)} " if clauses else ""
    sql = (
        "SELECT frame_id,timestamp,description,objects,location,latitude,longitude,altitude_m "
        f"FROM frames {where_sql}ORDER BY timestamp"
    )
    return _fetch(sql, FRAME_COLUMNS, tuple(params))

def fetch_events():
    return _fetch("SELECT entity_id,object_type,activity,location,timestamp,frame_id FROM events ORDER BY timestamp",
        ["entity_id","object_type","activity","location","timestamp","frame_id"])

def fetch_alerts():
    return _fetch("SELECT severity,message,reason,created_at,frame_id FROM alerts ORDER BY created_at DESC",
        ["severity","message","reason","created_at","frame_id"])
