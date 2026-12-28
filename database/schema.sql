CREATE TABLE IF NOT EXISTS frames (
 frame_id TEXT PRIMARY KEY, timestamp TEXT NOT NULL, description TEXT NOT NULL,
 objects TEXT NOT NULL, location TEXT NOT NULL, latitude REAL, longitude REAL, altitude_m REAL
);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, entity_id TEXT NOT NULL, object_type TEXT NOT NULL,
 activity TEXT NOT NULL, location TEXT NOT NULL, timestamp TEXT NOT NULL, frame_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS alerts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, severity TEXT NOT NULL, message TEXT NOT NULL,
 reason TEXT NOT NULL, created_at TEXT NOT NULL, frame_id TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_events_unique
ON events(entity_id, object_type, activity, location, timestamp, frame_id);

CREATE UNIQUE INDEX IF NOT EXISTS idx_alerts_unique
ON alerts(severity, message, reason, created_at, COALESCE(frame_id, ''));
