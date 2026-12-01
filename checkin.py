"""F6 check-in logic. Works on the group's schema.sql as it is."""


def normalise_phone(text):
    """Turn '012-345 6789' or '+60123456789' into '60123456789'."""
    digits = "".join(ch for ch in text if ch.isdigit())
    return "60" + digits[1:] if digits.startswith("0") else digits


def search_registrations(db, text, event_id):
    """Find registrations for one event by name, phone number or registration number."""
    text = text.strip()
    if not text:
        return []
    digits = "".join(ch for ch in text if ch.isdigit())
    sql = ("SELECT r.Registrations_ID, u.Full_Name, u.Phone_Number, r.Status "
           "FROM Registrations r JOIN Users u ON u.User_ID = r.User_ID "
           "WHERE r.Event_ID = ? AND ")
    if text.isdigit() and len(text) < 7:                      # short number = registration number
        return db.execute(sql + "r.Registrations_ID = ?", (event_id, int(text))).fetchall()
    if len(digits) >= 7:                                      # long number = phone number
        return db.execute(sql + "u.Phone_Number IN (?, ?)",
                          (event_id, digits, normalise_phone(text))).fetchall()
    return db.execute(sql + "u.Full_Name LIKE ? ORDER BY u.Full_Name",   # otherwise a name
                      (event_id, f"%{text}%")).fetchall()


def check_in(db, reg_id, event_id):
    """Mark a registration as checked in. Returns a status word for the page to show."""
    reg = db.execute("SELECT Status FROM Registrations WHERE Registrations_ID = ? AND Event_ID = ?",
                     (reg_id, event_id)).fetchone()
    if reg is None:
        return "NOT_FOUND"
    if reg[0] != "registered":
        return "NOT_ALLOWED"
    done = db.execute("SELECT 1 FROM CheckIns WHERE Registrations_ID = ? AND Checked_In = 1",
                      (reg_id,)).fetchone()
    if done:
        return "ALREADY_CHECKED_IN"
    db.execute("INSERT INTO CheckIns (Registrations_ID, Event_ID, Checked_In) VALUES (?, ?, 1)",
               (reg_id, event_id))
    db.commit()
    return "CHECKED_IN"
