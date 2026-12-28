from agent.alert_engine import evaluate_alerts, recommend_action

def frame(fid, time, obj="person", entity="p1", location="main gate", altitude=30):
    return {"frame_id":fid,"timestamp":time,"objects":[obj],"entity_id":entity,"location":location,"altitude_m":altitude}

def test_loitering_after_threshold():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00"),frame("2","2026-12-29 00:06:00")])
    assert any("loitering" in a["message"].lower() for a in alerts)
    assert any("after-hours" in a["message"].lower() for a in alerts)
    assert all(a.get("recommendation") for a in alerts)

def test_daytime_loitering_excludes_after_hours_label():
    alerts = evaluate_alerts([frame("1","2026-12-29 14:00:00"),frame("2","2026-12-29 14:06:00")])
    assert len(alerts) == 1
    assert "loitering" in alerts[0]["message"].lower()
    assert "after-hours" not in alerts[0]["message"].lower()
    assert alerts[0]["recommendation"]

def test_single_person_sighting_not_loitering():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00")])
    assert not any("loitering" in a["message"].lower() for a in alerts)

def test_low_altitude_alert():
    alerts = evaluate_alerts([frame("1","2026-12-29 00:00:00",obj="truck",altitude=5)])
    assert any("altitude" in a["message"].lower() for a in alerts)
    assert all(a.get("recommendation") for a in alerts)

def test_recommend_action_for_persisted_alert():
    rec = recommend_action({"message": "Drone altitude below safe threshold: 8.0 m"})
    assert "climb" in rec.lower()
