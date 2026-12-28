import streamlit as st
import pandas as pd
from agent.pipeline import run_demo, summarize_entity_activity
from agent.alert_engine import recommend_action
from agent.patrol_summary import summarize_vehicle_events
from database.db import initialize_database, fetch_frames, fetch_alerts, fetch_events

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

t1, t2, t3, t4 = st.tabs(["Overview", "Frame explorer", "Events", "Alerts"])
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
    selected = st.selectbox("Object", ["All"] + objects)
    location = st.text_input("Location contains")
    filtered = frames
    if selected != "All":
        filtered = [r for r in filtered if selected in r["objects"].split(",")]
    if location.strip():
        filtered = [r for r in filtered if location.lower() in r["location"].lower()]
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
    st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True) if events else st.info("No events yet.")
with t4:
    st.subheader("Security and safety alerts")
    if alerts:
        for x in alerts:
            rec = x.get("recommendation") or recommend_action(x)
            st.error(f"{x['severity']} · {x['created_at']} · {x['message']} — {x['reason']}")
            st.caption(f"Recommended action: {rec}")
    else:
        st.info("No alerts yet.")
st.divider()
st.caption("Limitations: synthetic descriptions and supplied entity IDs; no live video or real computer-vision inference.")
