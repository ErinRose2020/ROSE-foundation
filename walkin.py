from registration import register_participant
from checkin import check_in

WALK_IN_MESSAGES = {
    "CHECKED_IN": ("Walk-in registered and checked in. Registration number {reg_id}.", "success"),
    "ALREADY_REGISTERED": ("This phone number is already registered for this event "
                           "(registration number {reg_id}). Check her in below.", "warn"),
    "EVENT_FULL": ("This event is full, so the walk-in cannot be registered.", "error"),
    "NO_CONSENT": ("She must agree to the use of her information before she can be registered.",
                   "error"),
    "EVENT_NOT_FOUND": ("This event could not be found.", "error"),
}


def register_walk_in(db, event_id, name, phone, age_range, screened_before, consent):
    status, reg_id = register_participant(db, event_id, name, phone, age_range,
                                          screened_before, consent)
    if status != "REGISTERED":
        return status, reg_id
    db.execute("UPDATE Registrations SET Assisted = 'walk-in' WHERE Registrations_ID = ?",
               (reg_id,))
    db.commit()
    return check_in(db, reg_id, event_id), reg_id


def walk_in_message(status, reg_id=None):
    text, colour = WALK_IN_MESSAGES.get(status, ("Something went wrong. Please try again.", "error"))
    return text.format(reg_id=reg_id), colour
