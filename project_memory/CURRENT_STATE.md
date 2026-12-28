# Current state
Prototype includes Streamlit dashboard (with KPIs, one-sentence patrol summary, Frame explorer with object/time/location/text search, vehicle & entity summaries, Alerts with recommendations, Ask the Analyst follow-up Q&A tab, and Sidebar Dynamic Rule Sandbox), synthetic patrol data (with repeated Blue Ford F150 entry at main gate and garage), SQLite storage (with DB-enforced unique indexes, pre-index duplicate validation, and atomic `ON CONFLICT DO NOTHING` insertion), deterministic loitering/low-altitude rules, `pytest.ini`, `.streamlit/config.toml`, technical report draft, and unit/pipeline tests.

Verify with `.venv/bin/pytest -q` and `.venv/bin/python -m pytest -q` (21 passed), then run `.venv/bin/streamlit run app.py` for manual UI verification and screenshots.

Remaining user-only tasks: Git commit, public deployment (Streamlit Community Cloud), adding screenshots to the report, and recording the 5–8 minute narrated walkthrough video.
