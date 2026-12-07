from logic import registration_message

FAILURES = ["ALREADY_REGISTERED", "EVENT_FULL", "NO_CONSENT", "EVENT_NOT_FOUND"]

def test_every_failure_message():
    messages = [registration_message(status) for status in FAILURES]
    assert all(messages) and len(set(messages)) == len(FAILURES)

def test_unknown_status_message():
    assert "try again" in registration_message("SOMETHING_ELSE")

def test_duplicate_message():
    assert "phone number" in registration_message("ALREADY_REGISTERED")

def test_full_message():
    assert "full" in registration_message("EVENT_FULL").lower()