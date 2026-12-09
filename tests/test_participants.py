import os
import sqlite3
import pytest
from participants import event_participants, table_rows, columns_for

SCHEMA = os.path.join(os.path.dirname(__file__), "..", "schema.sql")


@pytest.fixture
def db():
    db = sqlite3.connect(":memory:")
    db.executescript(open(SCHEMA).read())
    db.execute("PRAGMA foreign_keys = ON")
    db.row_factory = sqlite3.Row
    db.executescript("""
    INSERT INTO Events VALUES (1, 'Screening', '2026-12-20', 'Hall', 50);
    INSERT INTO Events VALUES (2, 'Other', '2026-12-27', 'Clinic', 50);
    INSERT INTO Users VALUES (1, 'Aminah Binti Ali', '60123456789', 'none');
    INSERT INTO Users VALUES (2, 'Siti Lim', '60198765432', 'none');
    INSERT INTO Users VALUES (3, 'Mei Tan', '60111111111', 'none');
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID, Age_Range, Screened_Before)
        VALUES (1, 1, 1, '30-39', 1);
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID, Age_Range, Screened_Before, Status)
        VALUES (2, 1, 2, '40-49', 0, 'cancelled');
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID, Age_Range, Screened_Before)
        VALUES (3, 2, 3, '50-59', 0);
    INSERT INTO CheckIns VALUES (1, 1, 1);
    """)
    return db


def names(rows):
    return [r["name"] for r in rows]

def test_only_registered_people_for_the_chosen_event(db):
    assert names(event_participants(db, 1)) == ["Aminah Binti Ali"]

def test_checked_in_shows_yes_or_no(db):
    assert event_participants(db, 1)[0]["checked_in"] == 1
    assert event_participants(db, 2)[0]["checked_in"] == 0

def test_search_by_name_phone_and_registration_number(db):
    assert names(event_participants(db, 1, "aminah")) == ["Aminah Binti Ali"]
    assert names(event_participants(db, 1, "012-345 6789")) == ["Aminah Binti Ali"]
    assert names(event_participants(db, 1, "1")) == ["Aminah Binti Ali"]

def test_unknown_search_returns_nothing(db):
    assert event_participants(db, 1, "Nobody") == []

def test_staff_see_only_name_phone_and_check_in(db):
    rows = table_rows(event_participants(db, 1), "staff")
    assert rows[0] == ["Name", "Phone", "Checked in"]
    assert rows[1] == ["Aminah Binti Ali", "60123456789", "Yes"]

def test_organisers_and_admins_also_see_age_group_and_screened_before(db):
    for role in ("organiser", "admin"):
        rows = table_rows(event_participants(db, 1), role)
        assert "Age group" in rows[0] and "Screened before" in rows[0]
        assert rows[1][-2:] == ["30-39", "Yes"]

def test_unknown_role_gets_the_smallest_view():
    assert columns_for(None) == columns_for("staff")
