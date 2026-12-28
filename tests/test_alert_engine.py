from agent.alert_engine import evaluate_alerts

def frame(fid, time, obj="person", entity="p1", location="main gate", altitude=30):
    return {"frame_id":fid,"timestamp":time,"objects":[obj],"entity_id":entity,"location":location,"altitude_m":altitude}

def test_loitering_after_threshold():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00"),frame("2","2026-12-29 00:06:00")])
    assert any("loitering" in a["message"].lower() for a in alerts)

def test_single_person_sighting_not_loitering():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00")])
    assert not any("loitering" in a["message"].lower() for a in alerts)

def test_low_altitude_alert():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00",obj="truck",altitude=5)])
    assert any("altitude" in a["message"].lower() for a in alerts)
