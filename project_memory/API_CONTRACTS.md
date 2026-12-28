# Contracts
- `agent.pipeline.run_demo() -> dict`: processes demo and returns frame/alert counts.
- `agent.alert_engine.evaluate_alerts(frames: list[dict]) -> list[dict]`.
- Frame keys: frame_id, timestamp, description, objects, entity_id, activity, location, latitude, longitude, altitude_m.
- Alert keys: severity, message, reason, created_at, frame_id.
Update tests and this document if contracts change.
