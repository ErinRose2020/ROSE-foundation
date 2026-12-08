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
               d.Start_Time AS start_time, d.Description AS description,
               d.Image_Data AS image_data,
               (SELECT COUNT(*) FROM Registrations r
                 WHERE r.Event_ID = e.Event_ID AND r.Status = 'registered') AS registered,
               (SELECT COUNT(*) FROM CheckIns c
                 WHERE c.Event_ID = e.Event_ID AND c.Checked_In = 1) AS checked_in
        FROM Events e
        LEFT JOIN EventDetails d ON d.Event_ID = e.Event_ID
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


def _save_details(con, event_id, start_time, description, image_data):
    con.execute("""
        INSERT INTO EventDetails (Event_ID, Start_Time, Description, Image_Data)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(Event_ID) DO UPDATE SET
            Start_Time = excluded.Start_Time,
            Description = excluded.Description,
            Image_Data = COALESCE(excluded.Image_Data, EventDetails.Image_Data)
    """, (event_id, start_time or "", (description or "").strip(), image_data))


def add_event(title, event_date, location, capacity,
              start_time="", description="", image_data=None):
    con = _connect()
    event_id = con.execute(
        "INSERT INTO Events (Title, Event_Date, Location, Event_Capacity) VALUES (?, ?, ?, ?)",
        (title.strip(), event_date, location.strip(), int(capacity))).lastrowid
    _save_details(con, event_id, start_time, description, image_data)
    con.commit()
    con.close()


def update_event(event_id, title, event_date, location, capacity,
                 start_time="", description="", image_data=None):
    con = _connect()
    con.execute(
        "UPDATE Events SET Title = ?, Event_Date = ?, Location = ?, Event_Capacity = ? "
        "WHERE Event_ID = ?",
        (title.strip(), event_date, location.strip(), int(capacity), event_id))
    _save_details(con, event_id, start_time, description, image_data)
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