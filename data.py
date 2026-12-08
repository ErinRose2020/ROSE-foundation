import sqlite3

DB_FILE = "rose.db"


def _connect():
    con = sqlite3.connect(DB_FILE)
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con


def get_event_summaries():
    con = _connect()
    rows = con.execute("""
        SELECT e.Event_ID AS event_id, e.Title AS title, e.Event_Date AS event_date,
               e.Location AS location, e.Event_Capacity AS capacity,
               (SELECT COUNT(*) FROM Registrations r
                 WHERE r.Event_ID = e.Event_ID AND r.Status = 'registered') AS registered,
               (SELECT COUNT(*) FROM CheckIns c
                 WHERE c.Event_ID = e.Event_ID AND c.Checked_In = 1) AS checked_in
        FROM Events e
        ORDER BY e.Event_Date
    """).fetchall()
    con.close()
    return rows


def get_registered_count(event_id):
    con = _connect()
    count = con.execute(
        "SELECT COUNT(*) FROM Registrations WHERE Event_ID = ? AND Status = 'registered'",
        (event_id,)).fetchone()[0]
    con.close()
    return count


def add_event(title, event_date, location, capacity):
    con = _connect()
    con.execute(
        "INSERT INTO Events (Title, Event_Date, Location, Event_Capacity) VALUES (?, ?, ?, ?)",
        (title.strip(), event_date, location.strip(), int(capacity)))
    con.commit()
    con.close()


def update_event(event_id, title, event_date, location, capacity):
    con = _connect()
    con.execute(
        "UPDATE Events SET Title = ?, Event_Date = ?, Location = ?, Event_Capacity = ? "
        "WHERE Event_ID = ?",
        (title.strip(), event_date, location.strip(), int(capacity), event_id))
    con.commit()
    con.close()

def count_staff():
    con = _connect()
    count = con.execute("SELECT COUNT(*) FROM Staff").fetchone()[0]
    con.close()
    return count

def get_event_registrations(event_id):
    con = _connect()
    rows = con.execute("""
        SELECT r.Registrations_ID AS reg_id, u.Full_Name AS name, u.Phone_Number AS phone
        FROM Registrations r JOIN Users u ON u.User_ID = r.User_ID
        WHERE r.Event_ID = ? AND r.Status = 'registered'
        ORDER BY u.Full_Name""", (event_id,)).fetchall()
    con.close()
    return rows