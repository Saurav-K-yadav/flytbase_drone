from agent.analyst import answer_question, generate_patrol_summary
from agent.pipeline import run_demo
import database.db as db


def test_generate_patrol_summary_empty():
    summary = generate_patrol_summary([], [], [])
    assert "no patrol frames" in summary.lower()


def test_generate_patrol_summary_and_qa_with_demo_data(tmp_path, monkeypatch):
    test_db = tmp_path / "test_analyst.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    run_demo()
    frames = db.fetch_frames()
    events = db.fetch_events()
    alerts = db.fetch_alerts()

    summary = generate_patrol_summary(frames, events, alerts)
    assert "7 frames" in summary
    assert "vehicle_blue_f150 entered 2 times" in summary
    assert "2 alerts" in summary

    objects_ans = answer_question("What objects were in the video?", frames, events, alerts)
    assert "truck" in objects_ans.lower()
    assert "person" in objects_ans.lower()

    truck_ans = answer_question("How many times did the blue Ford F150 enter?", frames, events, alerts)
    assert "vehicle_blue_f150" in truck_ans
    assert "2 entries" in truck_ans

    midnight_ans = answer_question("What alerts happened at midnight?", frames, events, alerts)
    assert "loitering" in midnight_ans.lower()
    assert "recommended:" in midnight_ans.lower()

    garage_ans = answer_question("What happened at the garage?", frames, events, alerts)
    assert "garage" in garage_ans.lower()
    assert "F150" in garage_ans
