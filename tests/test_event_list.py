import datetime
from logic import spaces_message, upcoming_events

TODAY = datetime.date(2026, 12, 7)

def ev(event_id, date):
    return {"event_id": event_id, "event_date": date}

def test_spaces_left_message():
    assert spaces_message(4, 10) == "6 spaces left"

def test_one_space_message():
    assert spaces_message(9, 10) == "1 space left"

def test_full_event_message():
    assert spaces_message(10, 10) == "Full"

def test_over_capacity_full():
    assert spaces_message(12, 10) == "Full"

def test_past_events_hidden():
    events = [ev(1, "2026-12-01"), ev(2, "2026-12-10")]
    assert [e["event_id"] for e in upcoming_events(events, TODAY)] == [2]

def test_todays_event():
    assert len(upcoming_events([ev(1, "2026-12-7")], TODAY)) == 1

def test_closest_event():
    events = [ev(1, "2026-12-20"), ev(2, "2026-12-10"), ev(3, "2026-12-15")]
    assert [e["event_id"] for e in upcoming_events(events, TODAY)] == [2, 3, 1]

def test_no_event_empty():
    assert upcoming_events([], TODAY) == []