# Contracts
- `agent.pipeline.run_demo() -> dict`: processes demo and returns frame/alert counts.
- `agent.pipeline.summarize_entity_activity(events: list[dict]) -> list[dict]`: aggregates entry/exit counts, sightings, locations, and timestamps per tracked entity.
- `agent.alert_engine.evaluate_alerts(frames: list[dict]) -> list[dict]`.
- `agent.alert_engine.recommend_action(alert: dict) -> str`: returns deterministic recommended action for an alert.
- Frame keys: frame_id, timestamp, description, objects, entity_id, activity, location, latitude, longitude, altitude_m.
- Alert keys: severity, message, reason, created_at, frame_id, recommendation.
Update tests and this document if contracts change.
