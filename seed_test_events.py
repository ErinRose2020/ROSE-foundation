import sqlite3
from datetime import date, timedelta

con = sqlite3.connect("rose.db")
con.execute("PRAGMA foreign_keys = ON")

events = [("Screening A", 10, 4, 1), ("Screening B", 10, 7, 3), ("Screening C", 10, 10, 5)]

for index, (title, capacity, registered, checked_in) in enumerate(events):
    event_date = (date.today() + timedelta(days=7 * (index + 1))).isoformat()
    event_id = con.execute(
        "INSERT INTO Events (Title, Event_Date, Location, Event_Capacity) VALUES (?, ?, ?, ?)",
        (title, event_date, "Test venue", capacity)).lastrowid
    for n in range(registered):
        user_id = con.execute(
            "INSERT INTO Users (Full_Name, Phone_Number, Password_Hash) VALUES (?, ?, ?)",
            (f"Test Person {index}-{n}", f"0700{index}{n:04d}", "none")).lastrowid
        registration_id = con.execute(
            "INSERT INTO Registrations (Event_ID, User_ID, Screened_Before) VALUES (?, ?, 0)",
            (event_id, user_id)).lastrowid
        if n < checked_in:
            con.execute(
                "INSERT INTO CheckIns (Registrations_ID, Event_ID, Checked_In) VALUES (?, ?, 1)",
                (registration_id, event_id))

con.commit()
con.close()