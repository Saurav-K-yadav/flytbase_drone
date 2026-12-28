# Changelog
## P1 & P2 — Patrol summary, Follow-up Q&A, Dynamic Sandbox & Report Draft
- Added `agent/analyst.py` with `generate_patrol_summary()` (one-sentence summary) and `answer_question()` (deterministic follow-up Q&A).
- Added `.streamlit/config.toml` for deployment/theming.
- Updated `app.py` with the top-level patrol summary banner, **Ask the Analyst** tab with sample questions, and Sidebar **Dynamic Rule Sandbox**.
- Added `tests/test_analyst.py` and verified all 21 tests pass.
- Populated `report/REPORT_TEMPLATE.md` with architecture, assumptions, tool choices, verified test results, scale-up plan, and screenshot placeholders.

## P0.4 — Time-range & object search in Frame Explorer
- Added `database.db.query_frames()` with parameterized SQLite filtering by object type (exact comma-delimited token match), start/end timestamp, location, and description text.
- Upgraded the Frame explorer tab in `app.py` with start/end timestamp and description filters backed by `query_frames()`.
- Added unit tests for time-range, object, location/text, and exact-token matching in `tests/test_pipeline.py`.
- Synced `project_memory/TASKS.md` test count (19 passed).

## P0.3 — Alert recommendations & after-hours context
- Added `NIGHT_START_HOUR` and `NIGHT_END_HOUR` constants in `config.py`.
- Added `recommend_action(alert)` and after-hours/midnight loitering context in `agent/alert_engine.py`, attaching `recommendation` to every generated alert.
- Surfaced recommended actions in the Alerts tab of `app.py`.
- Added unit tests for after-hours vs daytime loitering and `recommend_action` in `tests/test_alert_engine.py`.

## P0.2b — Enriched repeated-truck patrol & entity activity summary
- Added frames `F006` and `F007` in `data/simulated_frames.py` for a second Blue Ford F150 entry and parking event at `garage` (`12:00:00`–`12:05:00`).
- Added `agent.pipeline.summarize_entity_activity(events)` and surfaced repeated-entry highlights and the entity summary table in the Events tab of `app.py`.
- Added `test_summarize_entity_activity_empty` and `test_repeated_blue_f150_entry_logged_in_demo` in `tests/test_pipeline.py`.
- Verified with `.venv/bin/pytest -q` and `.venv/bin/python -m pytest -q`: 15 passed.

## P0.2 — Deterministic vehicle event summary
- Added `agent.patrol_summary.summarize_vehicle_events()` to group event dictionaries by `entity_id` and report sightings, entered/exited counts, and first/last timestamps.
- Added the vehicle event summary section to the Streamlit Overview tab.
- Added focused tests for empty events, entry/exit, multiple vehicles, and entry-only vehicles.
- Verified with `./.venv/bin/pytest -q`: 13 passed in 0.90s.

## P0.1-C — Concurrency-safe SQLite idempotency
- Added unique indexes `idx_events_unique` and `idx_alerts_unique` (normalizing `NULL` and `''` `frame_id` via `COALESCE(frame_id, '')`) in `database/schema.sql`.
- Added SQLite connection/busy timeouts, pre-index duplicate validation in `initialize_database()`, and atomic `ON CONFLICT DO NOTHING` inserts in `database/db.py`.
- Added direct duplicate, `NULL`/`""` `frame_id`, pre-existing duplicate validation, and `ThreadPoolExecutor` concurrent-insertion tests in `tests/test_pipeline.py`.

## P0.1 — Baseline test config and idempotent persistence
- Added `pytest.ini` with `pythonpath = .` so `pytest -q` resolves project imports.
- Updated `database/db.py` (`insert_event`, `insert_alert`) to skip inserting duplicate records while preserving unrelated historical rows.
- Added `tests/test_pipeline.py` verifying `run_demo()` idempotency and historical record preservation.

## Starter scaffold
Added Streamlit dashboard, synthetic patrol inputs, SQLite indexing, deterministic alerts and pytest coverage.
