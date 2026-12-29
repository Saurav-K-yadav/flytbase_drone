# Drone Security Analyst — Technical Report

## 1. Feature Spec
A docked security drone monitors a fixed property daily by ingesting telemetry (timestamp, zone/location, GPS coordinates, altitude) and frame descriptions. Rather than forcing a property owner or security operator to scrub hours of footage manually, the **Drone Security Analyst** turns raw patrol observations into searchable records, cross-frame entity context, and immediate, explainable alerts.

**Key Requirements:**
1. **Frame-by-frame indexing & search:** Persist every patrol frame and detected object in SQLite so operators can query history by object type, time window, location, or description text (e.g., *"show all truck events"*).
2. **Cross-frame context & repeated-entity tracking:** Aggregate sightings across the patrol to detect patterns such as *"Blue Ford F150 entered twice (main gate at 00:00 and garage at 12:00)"*.
3. **Explainable alerts & recommendations:** Trigger deterministic security and safety alerts (e.g., after-hours loitering at the main gate, low-altitude flight below 10 m) with clear reasons and actionable next steps.

---

## 2. Architecture
```text
Simulated Frames & Telemetry (data/simulated_frames.py or UI Sandbox)
        │
        ▼
Ingestion & Event Pipeline (agent/pipeline.py)
  ├─► SQLite Index (database/db.py & schema.sql)
  │     - frames (frame_id PK)
  │     - events (unique index on entity, object, activity, location, timestamp, frame_id)
  │     - alerts (unique index normalizing NULL/'' frame_id via COALESCE)
  ├─► Context & Rule Engine (agent/alert_engine.py, agent/patrol_summary.py)
  │     - Loitering rule (>= 5 min at main gate, with after-hours/midnight context)
  │     - Low-altitude safety rule (< 10 m)
  │     - Actionable recommendations per alert
  │     - Repeated vehicle & entity entry/exit summaries
  ├─► Patrol Summary & Q&A (agent/analyst.py)
  │     - One-sentence patrol summary
  │     - Deterministic follow-up Q&A over indexed records
        │
        ▼
Streamlit Dashboard (app.py)
  - KPIs + One-sentence Patrol Summary
  - Sidebar Dynamic Rule Sandbox (in-memory single-frame tester)
  - Tabs: Overview | Frame explorer | Events | Alerts | Ask the Analyst
```

---

## 3. Assumptions and Scope
- **Simulated inputs:** Frame descriptions, object labels, entity IDs, and telemetry are synthetic (`data/simulated_frames.py`), as permitted by the assignment. This prototype does **not** perform real computer-vision inference or live drone control.
- **Thresholds:** Illustrative defaults in `config.py` (`LOITERING_MINUTES = 5`, `LOW_ALTITUDE_THRESHOLD_METERS = 10`, `NIGHT_START_HOUR = 22`, `NIGHT_END_HOUR = 6`).
- **Hardware & budget constraints:** Built for Linux with 8 GB RAM, integrated graphics, and ₹0 API budget—zero paid APIs or GPU dependencies.

---

## 4. Tool Choices & Engineering Process
- **Python + Streamlit + SQLite + pytest:** Lightweight, fast to iterate.
- **Deterministic rules + SQLite indexing:** Chosen over LLM-only alerting so critical security/safety alerts are 100% reproducible, explainable, and testable. SQLite unique indexes (`ON CONFLICT DO NOTHING`) prevent duplicate events/alerts even under concurrent runs, while pre-index validation protects existing databases without silently deleting historical rows.
- **AI coding tools used:** Google Antigravity (implementation) and Codex (independent architecture/spec review). Every change was planned before editing, reviewed via diffs, and verified with `pytest`.

---

## 5. Testing
All automated tests were executed locally after the final edit using both `.venv/bin/pytest -q` and `.venv/bin/python -m pytest -q`:
- **Result:** **21 passed, 0 failed, 0 skipped**
- **Coverage highlights:**
  - `tests/test_alert_engine.py`: After-hours/midnight loitering, daytime loitering, single-sighting non-loitering, low-altitude safety alert, and `recommend_action`.
  - `tests/test_patrol_summary.py`: Empty events, entry/exit counts, multiple vehicles, entry-only vehicles.
  - `tests/test_pipeline.py`: `run_demo()` idempotency, preservation of unrelated historical rows, direct duplicate & `NULL`/`""` `frame_id` handling, pre-existing duplicate rejection, `ThreadPoolExecutor` concurrent insertion, repeated Blue Ford F150 entry logging, and `query_frames` time/object/location/exact-token filtering.
  - `tests/test_analyst.py`: One-sentence patrol summary (empty & populated) and follow-up Q&A (objects, truck entry count, midnight alerts, garage activity).

---

## 6. Results
The deployed dashboard was populated with the simulated patrol and captured in the following views.

**Live application:** https://flytbasedrone-lacilgkwklgsefqurxqqyq.streamlit.app/

### Overview

![Overview tab with KPIs, patrol summary, and vehicle event summary](screenshots/overview_kpis_summary.png)

### Frame explorer

![Frame Explorer filtered by truck](screenshots/frame_explorer_truck_filter.png)

### Repeated vehicle events

![Events tab showing the repeated Blue Ford F150 entry](screenshots/events_repeated_vehicle.png)

### Alerts and recommendations

![Alerts tab showing loitering and low-altitude recommendations](screenshots/alerts_recommendations.png)

### Ask the Analyst

![Ask the Analyst tab with a follow-up answer](screenshots/ask_the_analyst_answer.png)

---

## 7. Limitations
- Synthetic frame descriptions and simulator-supplied entity IDs (no real object detector or multi-object tracker).
- No live drone telemetry stream, RTSP video ingestion, or real security dispatch integration.
- Rule thresholds are illustrative and not calibrated on field property footage.

---

## 8. Scale-Up Architecture
To move from prototype to production at property/fleet scale:
1. **Video & Telemetry Ingestion:** Ingest RTSP/WebRTC video streams and MAVLink/FlytBase telemetry into a message queue (e.g., Kafka/Redis Streams).
2. **Perception Layer:** Run a lightweight edge/GPU detector + tracker (e.g., YOLO + ByteTrack/BoT-SORT) to emit structured frame observations and persistent entity IDs.
3. **Storage & Indexing:** Replace local SQLite with PostgreSQL + TimescaleDB (time-series telemetry/frames) and optional object storage (S3) for keyframe crops.
4. **Alerting & Escalation:** Route deterministic rule alerts to webhooks, Slack/SMS, or SOC dashboards with deduplication cooldowns and audit logs.
5. **Observability & Access Control:** Add role-based access control, model drift monitoring, and latency/drop-rate metrics.

---

## 9. Next Steps
1. Integrate real sample video frames via a lightweight vision model or VLM captioner while keeping deterministic rule guards.
2. Calibrate loitering and geofence rules per property zone and time of day.
3. Add user authentication and multi-drone patrol filtering for fleet deployments.
