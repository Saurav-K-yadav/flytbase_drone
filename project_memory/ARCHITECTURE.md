# Architecture
Simulated frame + telemetry input → structured observations → context/rule engine → SQLite index → Streamlit dashboard.

Baseline is deterministic. If a free LLM is added later, keep a deterministic fallback and never let an LLM alone trigger critical alerts.
