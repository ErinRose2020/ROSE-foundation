"""F6 check-in page (Bruk). Uses Erin's role guard and page layout from auth.py."""
import html

from pywebio.input import input, select, actions
from pywebio.output import put_html, put_text, toast

from auth import require_role, page
from data import get_event_summaries, _connect
from checkin import search_registrations, check_in

CHECKIN_MESSAGES = {
    "CHECKED_IN": ("Checked in. Welcome!", "success"),
    "ALREADY_CHECKED_IN": ("Already checked in.", "warn"),
    "NOT_ALLOWED": ("This registration is cancelled.", "error"),
    "NOT_FOUND": ("No registration found for this event.", "warn"),
}


@require_role("organiser", "admin")
def checkin_page():
    events = get_event_summaries()
    with page("Check-in", "Check-in"):
        if not events:
            put_text("No events yet.")
            return
    event_id = select("Which event are you checking people in for?",
                      options=[(f"{e['title']} - {e['event_date']}", e["event_id"]) for e in events])

    while True:
        event = next(e for e in get_event_summaries() if e["event_id"] == event_id)
        with page("Check-in", "Check-in"):
            put_html(f"<div class='subtle'>{html.escape(event['title'])} &middot; "
                     f"<b>{event['checked_in']}</b> of {event['registered']} checked in</div>")
        search = input("Search by name, phone number or registration number", required=True)

        con = _connect()
        try:
            matches = search_registrations(con, search, event_id)
            if not matches:
                toast("No registration found. Walk-ins will be added with F12.", color="warn")
                continue
            person = matches[0]
            if len(matches) > 1:
                choice = actions("More than one person matches. Choose one:", buttons=[
                    {"label": f"{m['Full_Name']} (phone ending {(m['Phone_Number'] or '')[-4:]})",
                     "value": m["Registrations_ID"]} for m in matches
                ] + [{"label": "Cancel", "value": "cancel", "color": "secondary"}])
                if choice == "cancel":
                    continue
                person = next(m for m in matches if m["Registrations_ID"] == choice)
            ending = (person["Phone_Number"] or "")[-4:]
            if actions(f"Check in {person['Full_Name']} (phone ending {ending})?",
                       buttons=["Confirm arrival", "Cancel"]) == "Cancel":
                continue
            result = check_in(con, person["Registrations_ID"], event_id)
        finally:
            con.close()

        text, colour = CHECKIN_MESSAGES[result]
        toast(text, color=colour)
