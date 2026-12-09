import os
import sqlite3
import pytest
from registration import register_participant
from walkin import register_walk_in, walk_in_message, WALK_IN_MESSAGES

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


def walk_in(db, event_id=2, name="Nur Aisyah", phone="012-345 6789", consent=True):
    return register_walk_in(db, event_id, name, phone, "30-39", 0, consent)


def count(db, table):
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_walk_in_is_registered_and_checked_in(db):
    status, reg_id = walk_in(db)
    assert status == "CHECKED_IN" and reg_id is not None
    assert count(db, "Registrations") == 1 and count(db, "CheckIns") == 1

def test_walk_in_is_marked_as_walk_in(db):
    _, reg_id = walk_in(db)
    assert db.execute("SELECT Assisted FROM Registrations WHERE Registrations_ID = ?",
                      (reg_id,)).fetchone()[0] == "walk-in"

def test_walk_in_counts_towards_capacity(db):
    walk_in(db, event_id=1)
    assert register_participant(db, 1, "Online Person", "0198765432", "30-39", 0, True)[0] == "EVENT_FULL"

def test_full_event_refuses_walk_in(db):
    walk_in(db, event_id=1)
    assert walk_in(db, event_id=1, name="Second", phone="0111111111") == ("EVENT_FULL", None)
    assert count(db, "Registrations") == 1 and count(db, "CheckIns") == 1

def test_already_registered_phone_is_not_registered_twice(db):
    _, online_id = register_participant(db, 2, "Nur Aisyah", "0123456789", "30-39", 0, True)
    assert walk_in(db, phone="+60 12-345 6789") == ("ALREADY_REGISTERED", online_id)
    assert count(db, "Registrations") == 1 and count(db, "CheckIns") == 0

def test_no_consent_saves_nothing(db):
    assert walk_in(db, consent=False) == ("NO_CONSENT", None)
    assert count(db, "Users") == 0 and count(db, "Registrations") == 0

def test_every_result_has_a_clear_message():
    for status in ["CHECKED_IN", "ALREADY_REGISTERED", "EVENT_FULL", "NO_CONSENT"]:
        assert status in WALK_IN_MESSAGES
    assert "42" in walk_in_message("CHECKED_IN", 42)[0]
