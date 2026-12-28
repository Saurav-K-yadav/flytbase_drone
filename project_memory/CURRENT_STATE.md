# Current state
Starter includes Streamlit dashboard, synthetic patrol data, SQLite storage (with DB-enforced unique indexes, pre-index duplicate validation, and atomic `ON CONFLICT DO NOTHING` insertion), deterministic loitering/low-altitude rules, `pytest.ini`, and unit/pipeline tests.

Verify with `.venv/bin/pytest -q` or `.venv/bin/python -m pytest -q` (8 passed), then `streamlit run app.py`. Click Process simulated patrol and inspect all tabs.

Limitations: synthetic input and simulator-supplied entity IDs. Note: initial Git commit is still pending user execution outside sandbox.
