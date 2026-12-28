# FlytBase Drone Security Analyst — Starter Kit

## Linux quick start
```bash
cd flytbase_drone_security_starter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open the localhost URL printed by Streamlit (normally http://localhost:8501).

## Tests
```bash
pytest -q
```

## Git checkpoints
```bash
git init
git add .
git commit -m "Initial FlytBase prototype"
```
After each working feature, inspect `git diff`, run tests, then commit. Do not use `git restore .` unless you intend to discard uncommitted changes.

## Agent workflow
1. Open this folder in Antigravity / VS Code.
2. Ask the agent to read `AGENTS.md` and all files in `project_memory/`.
3. Assign one small task at a time.
4. Ask for a plan before edits; inspect the diff.
5. Run tests and manually launch the dashboard.
6. Commit only verified changes.
7. Use DeepSeek web chat for second opinions; free chat access does not imply free API access.

## Scope and honesty
This prototype uses synthetic text descriptions and simulated telemetry, not actual video inference. Object/entity IDs are supplied by the simulator. Thresholds are illustrative. There is no live drone connection or emergency dispatch.
