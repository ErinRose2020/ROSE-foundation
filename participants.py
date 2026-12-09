"""F12 participant data: who is registered for an event, and what each role may see."""

STAFF_COLUMNS = [("Name", "name"), ("Phone", "phone"), ("Checked in", "checked_in")]
ORGANISER_COLUMNS = [("Name", "name"), ("Phone", "phone"), ("Registration number", "reg_id"),
                     ("Checked in", "checked_in"), ("Age group", "age_range"),
                     ("Screened before", "screened_before")]


def event_participants(db, event_id, search=""):
    """Registered (not cancelled) participants for one event, optionally filtered."""
    sql = """
        SELECT r.Registrations_ID AS reg_id, u.Full_Name AS name, u.Phone_Number AS phone,
               r.Age_Range AS age_range, r.Screened_Before AS screened_before,
               EXISTS (SELECT 1 FROM CheckIns c
                       WHERE c.Registrations_ID = r.Registrations_ID AND c.Checked_In = 1)
                   AS checked_in
        FROM Registrations r JOIN Users u ON u.User_ID = r.User_ID
        WHERE r.Event_ID = ? AND r.Status = 'registered'"""
    values = [event_id]
    search = (search or "").strip()
    if search:
        digits = "".join(ch for ch in search if ch.isdigit())
        sql += " AND (u.Full_Name LIKE ? OR CAST(r.Registrations_ID AS TEXT) = ?"
        values += [f"%{search}%", search]
        if digits:
            sql += " OR u.Phone_Number LIKE ?"
            values.append(f"%{digits.lstrip('0')}%")
        sql += ")"
    sql += " ORDER BY u.Full_Name"
    return db.execute(sql, values).fetchall()


def columns_for(role):
    """Organisers and admins see age group and screened before; staff do not."""
    return ORGANISER_COLUMNS if role in ("organiser", "admin") else STAFF_COLUMNS


def table_rows(participants, role):
    """Header row plus one row per participant, with only the columns this role may see."""
    columns = columns_for(role)
    rows = [[header for header, _ in columns]]
    for p in participants:
        row = []
        for _, key in columns:
            value = p[key]
            if key in ("checked_in", "screened_before"):
                value = {1: "Yes", 0: "No"}.get(value, "Not given")
            row.append("" if value is None else value)
        rows.append(row)
    return rows
