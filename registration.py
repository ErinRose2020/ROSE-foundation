from checkin import normalise_phone

def register_participant(db, event_id, name, phone, age_range, screened_before, consent):
    """Register someone for an event. Returns status, registration number"""
    event = db.execute("SELECT Event_Capacity FROM Events WHERE Event_ID = ?",
                       (event_id,)).fetchone()
    if event is None:
        return "EVENT_NOT_FOUND", None
    if not consent:
        return "NO_CONSENT", None

    digits = "".join(ch for ch in phone if ch.isdigit())
    phone = normalise_phone(phone)
    user = db.execute("SELECT User_ID FROM Users WHERE Phone_Number IN (?, ?)",
                      (digits, phone)).fetchone()

    earlier = None
    if user:
        earlier = db.execute(
            "SELECT Registrations_ID, Status FROM Registrations "
            "WHERE Event_ID = ? AND User_ID = ?", (event_id, user[0])).fetchone()
        if earlier and earlier[1] == "registered":
            return "ALREADY_REGISTERED", earlier[0]

    taken = db.execute("SELECT COUNT(*) FROM Registrations "
                       "WHERE Event_ID = ? AND Status = 'registered'", (event_id,)).fetchone()[0]
    if taken >= event[0]:
        return "EVENT_FULL", None

    if user is None:
        user_id = db.execute(
            "INSERT INTO Users (Full_Name, Phone_Number, Password_Hash) VALUES (?, ?, 'none')",
            (name.strip(), phone)).lastrowid
    else:
        user_id = user[0]

    if earlier:
        reg_id = earlier[0]
        db.execute("UPDATE Registrations SET Status = 'registered', Age_Range = ?, "
                   "Screened_Before = ?, Consent_Given = 1, Consent_At = CURRENT_TIMESTAMP "
                   "WHERE Registrations_ID =?", (age_range, screened_before, reg_id))
    else:
        reg_id = db.execute(
            "INSERT INTO Registrations (Event_ID, User_ID, Age_Range, Screened_Before, "
            "Consent_Given, Consent_At) VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP)",
            (event_id, user_id, age_range, screened_before)).lastrowid
    db.commit()
    return "REGISTERED", reg_id