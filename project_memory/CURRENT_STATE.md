# Current state
Starter includes Streamlit dashboard, synthetic patrol data (with repeated Blue Ford F150 entry at main gate and garage), SQLite storage (with DB-enforced unique indexes, pre-index duplicate validation, and atomic `ON CONFLICT DO NOTHING` insertion), deterministic loitering/low-altitude rules, deterministic vehicle & entity event summaries, `pytest.ini`, and unit/pipeline tests.

Verified with `.venv/bin/pytest -q` and `.venv/bin/python -m pytest -q` (15 passed); `streamlit run app.py` remains the manual dashboard check. Click Process simulated patrol and inspect the vehicle and entity summaries in the Overview and Events tabs.

Limitations: synthetic input and simulator-supplied entity IDs. Note: initial Git commit is still pending user execution outside sandbox.
