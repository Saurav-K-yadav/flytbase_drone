# Changelog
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
