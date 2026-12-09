"""F12 Participants page (Bruk). Uses Erin's role guard and page layout from auth.py."""
from pywebio.output import put_html, put_text, put_table, put_button, put_scope, use_scope
from pywebio.pin import put_select, put_input, pin, pin_on_change
from pywebio.session import local

from data import get_event_summaries, _connect
from participants import event_participants, table_rows


def show_participants():
    event_id = pin.participants_event
    con = _connect()
    try:
        people = event_participants(con, event_id, pin.participants_search)
    finally:
        con.close()
    with use_scope("participants_table", clear=True):
        checked_in = sum(1 for p in people if p["checked_in"])
        put_html(f"<div class='subtle'><b>{len(people)}</b> shown &middot; "
                 f"<b>{checked_in}</b> checked in</div>")
        if people:
            put_table(table_rows(people, local.role))
        else:
            put_text("No participants found.")


def participants_page():
    from auth import require_role, page

    @require_role("organiser", "admin", "staff")
    def show():
        events = get_event_summaries()
        with page("Participants", "Participants"):
            if not events:
                put_text("No events yet.")
                return
            put_select("participants_event", label="Event",
                       options=[(f"{e['title']} - {e['event_date']}", e["event_id"]) for e in events],
                       value=events[0]["event_id"])
            put_input("participants_search",
                      label="Search by name, phone number or registration number")
            put_button("Search", onclick=show_participants, color="primary")
            put_scope("participants_table")
            show_participants()
        pin_on_change("participants_event", onchange=lambda _: show_participants())

    show()
