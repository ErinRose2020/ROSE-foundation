import html
from functools import partial

from pywebio.output import put_html, put_text, put_button, put_scope, use_scope, clear, toast
from pywebio.pin import put_select, put_input, pin

from auth import require_role, page
from data import get_event_summaries, _connect
from checkin import search_registrations, check_in

CHECKIN_MESSAGES = {
    "CHECKED_IN": ("Checked in. Welcome!", "success"),
    "ALREADY_CHECKED_IN": ("Already checked in.", "warn"),
    "NOT_ALLOWED": ("This registration is cancelled.", "error"),
    "NOT_FOUND": ("No registration found for this event.", "warn"),
}


def show_count(event_id):
    event = next((e for e in get_event_summaries() if e["event_id"] == event_id), None)
    with use_scope("checkin_count", clear=True):
        if event:
            put_html(f"<div class='subtle'>{html.escape(event['title'])} &middot; "
                     f"<b>{event['checked_in']}</b> of {event['registered']} checked in</div>")


def confirm_arrival(registration_id, event_id):
    con = _connect()
    try:
        result = check_in(con, registration_id, event_id)
    finally:
        con.close()
    text, colour = CHECKIN_MESSAGES[result]
    toast(text, color=colour)
    clear("checkin_results")
    show_count(event_id)


def search_click():
    event_id = pin.checkin_event
    term = (pin.checkin_search or "").strip()
    with use_scope("checkin_results", clear=True):
        if not term:
            put_text("Type a name, phone number or registration number first.")
            return
        con = _connect()
        try:
            matches = search_registrations(con, term, event_id)
        finally:
            con.close()
        if not matches:
            put_text("No registration found. Walk-ins will be added with F12.")
            return
        put_text("Choose the person to check in:")
        for m in matches:
            ending = (m["Phone_Number"] or "")[-4:]
            put_button(f"{m['Full_Name']} (phone ending {ending})",
                       onclick=partial(confirm_arrival, m["Registrations_ID"], event_id),
                       color="primary")


@require_role("organiser", "admin", "staff")
def checkin_page():
    events = get_event_summaries()
    with page("Check-in", "Check-in"):
        if not events:
            put_text("No events yet.")
            return
        put_select("checkin_event", label="Event",
                   options=[(f"{e['title']} - {e['event_date']}", e["event_id"]) for e in events],
                   value=events[0]["event_id"])
        put_scope("checkin_count")
        put_input("checkin_search", label="Search by name, phone number or registration number")
        put_button("Search", onclick=search_click, color="primary")
        put_scope("checkin_results")
        show_count(events[0]["event_id"])
