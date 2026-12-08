import datetime
import string
from checkin import normalise_phone

COMMON_PASSWORDS = {"password", "password123", "passwordpassword", "qwertyuiop123",
                    "123456789012345", "welcome1234567", "letmein1234567"}


def check_password_rules(password):
    """Return a list of problems. An empty list means the password is accepted."""
    if not isinstance(password, str):
        return ["Password must be text."]
    problems = []
    if len(password) < 14:
        problems.append("Use at least 14 characters.")
    if not any(c.isupper() for c in password):
        problems.append("Add an uppercase letter.")
    if not any(c.islower() for c in password):
        problems.append("Add a lowercase letter.")
    if not any(c.isdigit() for c in password):
        problems.append("Add a number.")
    if not any(c in string.punctuation for c in password):
        problems.append("Add a special character.")
    if password.lower() in COMMON_PASSWORDS:
        problems.append("This password is too common.")
    return problems


def dashboard_figures(registered, capacity, checked_in):
    if capacity <= 0:
        return {"percent": 0, "spaces_left": 0, "colour": "red",
                "label": "No capacity set", "checked_in": checked_in}
    percent = round(registered * 100 / capacity, 1)
    spaces_left = max(capacity - registered, 0)
    if registered >= capacity:
        colour, label = "green", "Full Event"
    elif registered * 100 >= 85 * capacity:
        colour, label = "yellow", "Nearly full"
    elif registered * 100 >= 50 * capacity:
        colour, label = "orange", "Filling"
    else:
        colour, label = "red", "Needs promotion"
    return {"percent": percent, "spaces_left": spaces_left, "colour": colour,
            "label": label, "checked_in": checked_in}


def validate_event(title, event_date, location, capacity, registered=0, today=None,
                   start_time=None, description=None):
    """Return a list of problems. An empty list means the event is valid."""
    if today is None:
        today = datetime.date.today()
    problems = []
    if not (title or "").strip():
        problems.append("Title is required.")
    if not (location or "").strip():
        problems.append("Location is required.")
    try:
        parsed = datetime.datetime.strptime(event_date or "", "%Y-%m-%d").date()
        if parsed < today:
            problems.append("Date cannot be in the past.")
    except ValueError:
        problems.append("Date must be in the format YYYY-MM-DD.")
    try:
        number = int(capacity)
        if number <= 0:
            problems.append("Capacity must be above 0.")
        elif number < registered:
            problems.append(f"Capacity cannot be below the {registered} already registered.")
    except (TypeError, ValueError):
        problems.append("Capacity must be a whole number.")
    if start_time:
        try:
            datetime.datetime.strptime(start_time, "%H:%M")
        except ValueError:
            problems.append("Start time must look like 14:30.")
    if description and len(description) > 500:
        problems.append("The description must be 500 characters or fewer.")
    return problems

AGE_RANGES = ["Under 25", "25-29", "30-39", "40-49", "50-59", "60+"]
PHONE_CHARACTERS = set("0123456789 -+()")

def validate_registration(name, phone, age_range, screened_before, consent):
    """Return a list of problems. An empty list means the registration is valid"""
    problems = []
    if not (name or "").strip():
        problems.append("Please enter your name")

    phone = str(phone or "")
    digits = "".join(ch for ch in phone if ch.isdigit())
    if not digits:
        problems.append("Please enter your phone number")
    elif any(ch not in PHONE_CHARACTERS for ch in phone):
        problems.append("Your phone number can only use numbers, spaces, + and -")
    elif not 9 <= len(digits) <= 12:
        problems.append("That phone number looks too short or two long. Please check it")

    if age_range not in AGE_RANGES:
        problems.append("Please choose your age group")
    if screened_before not in (0, 1):
        problems.append("Please say if you have been screened before")
    if not consent:
        problems.append("Please tick the box to agree before you register")
    return problems

def spaces_message(registered, capacity):
    """Plain language spaces left for participants"""
    left = max(capacity - registered, 0)
    if left == 0:
        return "Full"
    if left == 1:
        return "1 space left"
    return f"{left} spaces left"

def upcoming_events(events, today=None):
    """Events happening tosay or later, closest first"""
    if today is None:
        today = datetime.date.today()
    cutoff = today.isoformat()
    upcoming = [e for e in events if e["event_date"] >= cutoff]
    return sorted(upcoming, key=lambda e: e["event_date"])

REGISTRATION_MESSAGES = {
    "ALREADY_REGISTERED": "This phone number is already registered for this event. "
                          "You do not need to register again.",
    "EVENT_FULL": "Sorry, this event is now full. Please choose another event.",
    "NO_CONSENT": "Please agree to the use of your information before you register.",
    "EVENT_NOT_FOUND": "Sorry, we could not find that event.",
}

def registration_message(status):
    return REGISTRATION_MESSAGES.get(status, "Something went wring. Please try again")