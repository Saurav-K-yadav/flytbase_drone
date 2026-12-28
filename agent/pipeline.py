from data.simulated_frames import SIMULATED_FRAMES
from database.db import initialize_database, insert_frame, insert_event, insert_alert
from agent.alert_engine import evaluate_alerts

def run_demo():
    initialize_database()
    for frame in SIMULATED_FRAMES:
        insert_frame(frame)
        for obj in frame["objects"]:
            insert_event({"entity_id":frame["entity_id"],"object_type":obj,"activity":frame["activity"],
                "location":frame["location"],"timestamp":frame["timestamp"],"frame_id":frame["frame_id"]})
    alerts = evaluate_alerts(SIMULATED_FRAMES)
    for alert in alerts:
        insert_alert(alert)
    return {"frames_processed":len(SIMULATED_FRAMES),"alerts_generated":len(alerts)}
