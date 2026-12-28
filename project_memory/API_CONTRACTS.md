# Contracts
- `agent.pipeline.run_demo() -> dict`: processes demo and returns frame/alert counts.
- `agent.pipeline.summarize_entity_activity(events: list[dict]) -> list[dict]`: aggregates entry/exit counts, sightings, locations, and timestamps per tracked entity.
- `agent.alert_engine.evaluate_alerts(frames: list[dict]) -> list[dict]`.
- `agent.alert_engine.recommend_action(alert: dict) -> str`: returns deterministic recommended action for an alert.
- `database.db.query_frames(object_type=None, start_time=None, end_time=None, location_contains=None, text_contains=None) -> list[dict]`: queries indexed frames in SQLite.
- `agent.analyst.generate_patrol_summary(frames, events, alerts) -> str`: returns a deterministic one-sentence patrol summary.
- `agent.analyst.answer_question(question, frames, events, alerts) -> str`: answers follow-up questions over indexed patrol records.
- Frame keys: frame_id, timestamp, description, objects, entity_id, activity, location, latitude, longitude, altitude_m.
- Alert keys: severity, message, reason, created_at, frame_id, recommendation.
Update tests and this document if contracts change.
