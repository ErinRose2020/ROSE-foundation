import datetime
from logic import check_password_rules, dashboard_figures, validate_event

TODAY = datetime.date(2026, 12, 1)


def colour(registered, capacity=100):
    return dashboard_figures(registered, capacity, 0)["colour"]


def test_49_percent_is_red():
    assert colour(49) == "red"

def test_50_percent_is_orange():
    assert colour(50) == "orange"

def test_84_percent_is_orange():
    assert colour(84) == "orange"

def test_85_percent_is_yellow():
    assert colour(85) == "yellow"

def test_99_percent_is_yellow():
    assert colour(99) == "yellow"

def test_100_percent_is_green_and_full():
    figures = dashboard_figures(100, 100, 0)
    assert figures["colour"] == "green"
    assert figures["label"] == "Full Event"

def test_over_capacity_counts_as_full():
    assert colour(105) == "green"

def test_zero_registrations_is_red():
    assert colour(0) == "red"

def test_zero_capacity_does_not_crash():
    assert dashboard_figures(0, 0, 0)["percent"] == 0

def test_percent_and_spaces_left():
    figures = dashboard_figures(42, 60, 0)
    assert figures["percent"] == 70.0
    assert figures["spaces_left"] == 18


def event(**changes):
    values = dict(title="Screening", event_date="2026-12-10", location="Hall", capacity=50)
    values.update(changes)
    return validate_event(**values, today=TODAY)


def test_valid_event_has_no_problems():
    assert event() == []

def test_missing_title_is_rejected():
    assert event(title="") != []

def test_past_date_is_rejected():
    assert event(event_date="2026-11-01") != []

def test_bad_date_format_is_rejected():
    assert event(event_date="10/12/2026") != []

def test_capacity_zero_is_rejected():
    assert event(capacity=0) != []

def test_capacity_text_is_rejected():
    assert event(capacity="abc") != []

def test_capacity_below_registered_is_rejected():
    assert event(capacity=10, registered=20) != []


def test_good_password_is_accepted():
    assert check_password_rules("Correct-Horse-Battery9") == []

def test_13_characters_is_rejected():
    assert check_password_rules("Abcdefgh1!xyz") != []

def test_14_characters_is_accepted():
    assert check_password_rules("Abcdefgh1!xyzw") == []

def test_missing_uppercase_is_rejected():
    assert check_password_rules("correct-horse-battery9") != []

def test_missing_special_character_is_rejected():
    assert check_password_rules("CorrectHorseBattery9") != []

def test_common_password_is_rejected():
    assert check_password_rules("passwordpassword") != []

def test_bad_start_time_is_rejected():
    assert event(start_time="25:99") != []

def test_long_description_is_rejected():
    assert event(description="x" * 501) != []