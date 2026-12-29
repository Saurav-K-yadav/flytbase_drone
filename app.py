import streamlit as st
import pandas as pd
from agent.pipeline import run_demo, summarize_entity_activity
from agent.alert_engine import evaluate_alerts, recommend_action
from agent.analyst import answer_question, generate_patrol_summary
from agent.patrol_summary import summarize_vehicle_events
from database.db import initialize_database, fetch_frames, fetch_alerts, fetch_events, query_frames

st.set_page_config(page_title="Drone Security Analyst", page_icon="🚁", layout="wide")
initialize_database()
st.title("🚁 Drone Security Analyst")
st.caption("FlytBase assignment prototype · simulated text-described frames and telemetry")

if st.button("▶ Process simulated patrol", type="primary"):
    result = run_demo()
    st.success(f"Processed {result['frames_processed']} frames; generated {result['alerts_generated']} alerts.")

frames, alerts, events = fetch_frames(), fetch_alerts(), fetch_events()
a, b, c = st.columns(3)
a.metric("Indexed frames", len(frames))
b.metric("Events", len(events))
c.metric("Alerts", len(alerts))
st.info(f"**Patrol summary:** {generate_patrol_summary(frames, events, alerts)}")

with st.sidebar:
    st.header("Dynamic Rule Sandbox")
    st.caption("Test a synthetic frame in-memory without modifying the SQLite index.")
    test_ts = st.text_input("Timestamp", value="2026-12-29 00:12:00")
    test_obj = st.selectbox("Object type", ["person", "truck", "car", "van"])
    test_loc = st.text_input("Location", value="main gate")
    test_alt = st.slider("Drone altitude (m)", min_value=1.0, max_value=60.0, value=7.5, step=0.5)
    if st.button("Test custom frame"):
        sandbox_frame = {
            "frame_id": "SANDBOX_1",
            "timestamp": test_ts,
            "description": f"Sandbox {test_obj} at {test_loc}.",
            "objects": [test_obj],
            "entity_id": f"sandbox_{test_obj}",
            "activity": "observed",
            "location": test_loc,
            "latitude": 12.9716,
            "longitude": 77.5946,
            "altitude_m": test_alt,
        }
        sandbox_alerts = evaluate_alerts([sandbox_frame])
        if sandbox_alerts:
            for sa in sandbox_alerts:
                st.error(f"{sa['severity']}: {sa['message']} — {sa['recommendation']}")
        else:
            st.success("No alert triggered for this single frame.")

t1, t2, t3, t4, t5 = st.tabs(["Overview", "Frame explorer", "Events", "Alerts", "Ask the Analyst"])
with t1:
    st.subheader("Patrol frame index")
    if frames:
        st.dataframe(pd.DataFrame(frames), use_container_width=True, hide_index=True)
    else:
        st.info("Click Process simulated patrol to populate the SQLite index.")
    st.subheader("Vehicle event summary")
    vehicle_summary = summarize_vehicle_events(events)
    if vehicle_summary:
        st.dataframe(pd.DataFrame(vehicle_summary), use_container_width=True, hide_index=True)
    else:
        st.info("No vehicle events yet.")
    st.markdown("**Pipeline:** simulated input → observations → context/rules → SQLite → dashboard")
with t2:
    st.subheader("Search indexed frames")
    objects = sorted({x for row in frames for x in row["objects"].split(",") if x})
    col_obj, col_start, col_end = st.columns(3)
    selected = col_obj.selectbox("Object", ["All"] + objects)
    start_time = col_start.text_input("Start timestamp (e.g. 2026-12-29 00:00:00)")
    end_time = col_end.text_input("End timestamp (e.g. 2026-12-29 00:10:00)")
    col_loc, col_txt = st.columns(2)
    location = col_loc.text_input("Location contains")
    description_text = col_txt.text_input("Description contains")
    filtered = query_frames(
        object_type=selected,
        start_time=start_time,
        end_time=end_time,
        location_contains=location,
        text_contains=description_text,
    )
    if filtered:
        st.dataframe(pd.DataFrame(filtered), use_container_width=True, hide_index=True)
    else:
        st.info("No matching frames.")
with t3:
    st.subheader("Entity entry & exit summary")
    entity_summary = summarize_entity_activity(events)
    if entity_summary:
        for row in entity_summary:
            if row["repeated_entry"]:
                st.info(
                    f"Repeated entry: `{row['entity_id']}` ({row['object_type']}) entered "
                    f"{row['entries']} times (locations: {row['locations']})."
                )
        st.dataframe(pd.DataFrame(entity_summary), use_container_width=True, hide_index=True)
    else:
        st.info("No entity activity yet.")
    st.subheader("Detected events")
    if events:
        st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True)
    else:
        st.info("No events yet.")
with t4:
    st.subheader("Security and safety alerts")
    if alerts:
        for x in alerts:
            rec = x.get("recommendation") or recommend_action(x)
            st.error(f"{x['severity']} · {x['created_at']} · {x['message']} — {x['reason']}")
            st.caption(f"Recommended action: {rec}")
    else:
        st.info("No alerts yet.")
with t5:
    st.subheader("Ask the Analyst")
    st.caption("Ask follow-up questions over the indexed patrol frames, events, and alerts.")
    sample_questions = [
        "What objects were in the video?",
        "How many times did the blue Ford F150 enter?",
        "What alerts happened at midnight?",
        "Summarize the patrol",
    ]
    q_cols = st.columns(len(sample_questions))
    for idx, sample_q in enumerate(sample_questions):
        if q_cols[idx].button(sample_q, key=f"sample_q_{idx}"):
            st.session_state["analyst_question"] = sample_q
    question = st.text_input(
        "Follow-up question",
        key="analyst_question",
        placeholder="e.g. What objects were in the video?",
    )
    if question.strip():
        st.markdown(answer_question(question, frames, events, alerts))
st.divider()
st.caption("Limitations: synthetic descriptions and supplied entity IDs; no live video or real computer-vision inference.")
