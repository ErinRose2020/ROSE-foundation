import os
import sqlite3
import pytest
from registration import register_participant

SCHEMA = os.path.join(os.path.dirname(__file__), "..", "schema.sql")

@pytest.fixture
def db():
    db = sqlite3.connect(":memory:")
    db.executescript(open(SCHEMA).read())
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
    INSERT INTO Events VALUES (1, 'Tiny', '2026-12-20', 'Hall', 1);
    INSERT INTO Events VALUES (2, 'Big', '2026-12-27', 'Clinic', 50);
    """)
    return db

def join(db, event_id=2, name="Jane Doe", phone="0-12345-6789",
         age_range="30-39", screened_before=0, consent=True):
    return register_participant(db, event_id, name, phone, age_range, screened_before, consent)

def count(db, table):
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

def test_new_person_registered(db):
    status, reg_id = join(db)
    assert status == "REGISTERED" and reg_id is not None
    assert count(db, "Registrations") == 1 and count(db, "Users") == 1

def test_phone_format(db):
    join(db, phone="01234-56789")
    assert db.execute("SELECT Phone_Number FROM Users").fetchone()[0] == "60123456789"

def test_age_range_screened_before_saved(db):
    join(db, age_range="50-59", screened_before=1)
    assert db.execute("SELECT Age_Range, Screened_Before FROM REgistrations").fetchone() == ("50-59", 1)

def test_consent_recorded_time(db):
    join(db)
    given, when = db.execute("SELECT Consent_Given, Consent_At FROM Registrations").fetchone()
    assert given == 1 and when is not None

def test_no_consent(db):
    assert join(db, consent=False)[0] == "NO_CONSENT"
    assert count(db, "Registrations") == 0 and count(db, "Users") == 0

def test_unknown_event_rejected(db):
    assert join(db, event_id=99)[0] == "EVENT_NOT_FOUND"
    assert count(db, "Users") == 0

def test_full_event_rejected(db):
    assert join(db, event_id=1)[0] == "REGISTERED"
    assert join(db, event_id=1, name="Sarah Doe", phone="039204239")[0] == "EVENT_FULL"
    assert count(db, "Registrations") == 1

def test_duplicate_number_rejected(db):
    join(db, phone="0123-456-789")
    assert join(db, phone="+60 123456789")[0] == "ALREADY_REGISTERED"
    assert count(db, "Registrations") == 1

def test_same_person_event(db):
    join(db, event_id=1)
    assert join(db, event_id=2)[0] == "REGISTERED"
    assert count(db, "Users") == 1 and count(db, "registrations") == 2

def test_cancelled_new_registration(db):
    _, first_id = join(db)
    db.execute("UPDATE Registrations SET Status = 'cancelled'")
    status, second_id = join(db)
    assert status == "REGISTERED" and second_id == first_id
    assert db.execute("SELECT Status FROM Registrations").fetchone()[0] == "registered"

def test_cancelled_place_taken(db):
    join(db, event_id=1)
    db.execute("UPDATE Registrations SET Status = 'cancelled'")
    assert join(db, event_id=1, name="Sarah Doe", phone="0293823992")[0] == "REGISTERED"