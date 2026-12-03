import os
import sqlite3
import pytest
from checkin import check_in, search_registrations

SCHEMA = os.path.join(os.path.dirname(__file__), "..", "schema.sql")


@pytest.fixture
def db():
    db = sqlite3.connect(":memory:")
    db.executescript(open(SCHEMA).read())
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
    INSERT INTO Users VALUES (1, 'Aminah Binti Ali', '60123456789', 'none');
    INSERT INTO Users VALUES (2, 'Siti Lim', '0198765432', 'none');
    INSERT INTO Users VALUES (3, 'Aminah Rahman', '60111111111', 'none');
    INSERT INTO Events VALUES (1, 'Screening', '2026-12-05', 'Kampung Hall', 50);
    INSERT INTO Events VALUES (2, 'Screening 2', '2026-12-12', 'Clinic', 50);
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID) VALUES (1, 1, 1);
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID, Status) VALUES (2, 1, 2, 'cancelled');
    INSERT INTO Registrations (Registrations_ID, Event_ID, User_ID) VALUES (3, 1, 3);
    """)
    return db


def checkin_rows(db, reg_id):
    return db.execute("SELECT COUNT(*) FROM CheckIns WHERE Registrations_ID = ?", (reg_id,)).fetchone()[0]


# F6a / F6b: finding the right person
def test_name_search_finds_registered_person(db):
    assert [r[1] for r in search_registrations(db, "Siti", 1)] == ["Siti Lim"]

def test_name_search_is_not_case_sensitive(db):
    assert len(search_registrations(db, "siti lim", 1)) == 1

def test_shared_name_returns_every_match(db):
    assert len(search_registrations(db, "Aminah", 1)) == 2

def test_unknown_name_returns_nothing(db):
    assert search_registrations(db, "Nobody", 1) == []

def test_phone_search_in_any_format(db):
    assert search_registrations(db, "012-345 6789", 1)[0][1] == "Aminah Binti Ali"
    assert search_registrations(db, "019 876 5432", 1)[0][1] == "Siti Lim"

def test_registration_number_search(db):
    assert search_registrations(db, "3", 1)[0][1] == "Aminah Rahman"

def test_search_only_looks_at_chosen_event(db):
    assert search_registrations(db, "Aminah", 2) == []

# F6a: checking in
def test_registered_person_is_checked_in(db):
    assert check_in(db, 1, 1) == "CHECKED_IN" and checkin_rows(db, 1) == 1

# F6c: invalid check-ins
def test_already_checked_in_is_rejected(db):
    check_in(db, 1, 1)
    assert check_in(db, 1, 1) == "ALREADY_CHECKED_IN" and checkin_rows(db, 1) == 1

def test_cancelled_registration_is_rejected(db):
    assert check_in(db, 2, 1) == "NOT_ALLOWED" and checkin_rows(db, 2) == 0

def test_registration_for_other_event_is_rejected(db):
    assert check_in(db, 1, 2) == "NOT_FOUND"
