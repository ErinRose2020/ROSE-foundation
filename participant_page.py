import html
from functools import partial
from pywebio import config, start_server
from pywebio.input import input_group, input, radio, checkbox
from pywebio.output import put_html, put_button, put_error, clear
from pywebio.session import run_js
from auth import CSS
from data import get_event_summaries, _connect
from logic import (AGE_RANGES, spaces_message, upcoming_events,
                   validate_registration, registration_message)
from registration import register_participant

GREEN ="#5cb85c"
GREY = "#9aa7a8"

def find_event(event_id):
    return next((e for e in get_event_summaries() if e["event_id"] == event_id), None)

def is_full(event):
    return event["registered"] >= event["capacity"]

def spaces_pill(event):
    colour = GREY if is_full(event) else GREEN
    text = html.escape(spaces_message(event["registered"], event["capacity"]))
    return f"<span class='pill' style='background:{colour};color:white;'>{text}</span>"


def start_page(title, subtitle=""):
    clear()
    run_js("document.body.classList.remove('app')")
    put_html(f"<div class='page-title'>{html.escape(title)}</div>")
    if subtitle:
        put_html(f"<div class='subtle'>{html.escape(subtitle)}</div>")


def event_list_page():
    start_page("Screening events", "Choose an event to see the details.")
    events = upcoming_events(get_event_summaries())
    if not events:
        put_html("<div class='event'>There are no upcoming events right now. "
                 "Please check again soon.</div>")
        return
    for event in events:
        put_html(f"""
        <div class='event'>
          {spaces_pill(event)}
          <h3>{html.escape(event['title'])}</h3>
          <div class='meta'>{html.escape(event['event_date'])} &middot; {html.escape(event['location'])}</div>
        </div>""")
        put_button("See details", onclick=partial(event_detail_page, event["event_id"]),
                   color="primary")


def event_detail_page(event_id):
    event = find_event(event_id)
    start_page("Event details")
    if event is None:
        put_html("<div class='event'>Sorry, we could not find that event.</div>")
        put_button("Back to events", onclick=event_list_page)
        return
    put_html(f"""
    <div class='event'>
      {spaces_pill(event)}
      <h3>{html.escape(event['title'])}</h3>
      <div class='numbers'>
        <span><b>Date:</b> {html.escape(event['event_date'])}</span>
        <span><b>Place:</b> {html.escape(event['location'])}</span>
      </div>
    </div>""")
    if is_full(event):
        put_html("<div class='subtle'>This event is full, so you cannot register for it.</div>")
    else:
        put_button("Register for this event", onclick=partial(registration_page, event_id),
                   color="primary")
    put_button("Back to events", onclick=event_list_page, color="light")

CONSENT_TEXT = ("I agree that the ROSE Foundation can keep my name, phone number, age group and screening answer. They are only used to run this screening event and are only seen by event organisers and staff")

def registration_page(event_id):
    event = find_event(event_id)
    if event is None or is_full(event):
        return event_detail_page(event_id)
    previous = {}
    problems = []
    while True:
        start_page("Register", f"{event['title']} on {event['event_date']}")
        for problem in problems:
            put_error(problem)
        data = input_group("Your details", [
            input("Your name", name="name", value=previous.get("name", "")),
            input("Your phone number", name="phone", placeholder="For example 012-345789",
                  value=previous.get("phone", "")),
            radio("Your age group", name="age_range", options=AGE_RANGES,
                  value=previous.get("age_range")),
            radio("Have you been screened for cervical cancer before?", name="screened_before",
                  options=[("Yes", 1), ("No", 0)], value=previous.get("screened_before")),
            checkbox("Agreement", name="consent", options=[(CONSENT_TEXT, True)]),
        ], cancelable=True)
        if data is None:
            return event_detail_page(event_id)
        previous = data
        consent = bool(data['consent'])
        problems = validate_registration(data["name"], data["phone"], data["age_range"], data["screened_before"], consent)
        if not problems:
            break

    con = _connect()
    try:
        status, reg_id = register_participant(con, event_id, data["name"], data["phone"], data["age_range"], data["screened_before", consent])
    finally:
        con.close()
    if status == "REGISTERED":
        confirmation_page(event, reg_id)
    else:
        problem_page(event_id, status)

def confirmation_page(event, reg_id):
    start_page("You are registered")
    put_html(f"""
    <div class='event'>
      <h3>{html.escape(event['title'])}</h3>
      <div class='meta'>{html.escape(event['event_date'])} &middot; {html.escape(event['location'])}</div>
      <div class='numbers'><span>Your registration number: <b>{reg_id}</b></span></div>
      <div class='subtle'>Please bring this number, or give your phone number, when you arrive.</div>
    </div>""")
    put_button("Back to events", onclick=event_list_page, color="primary")


def problem_page(event_id, status):
    start_page("We could not register you")
    put_html(f"<div class='event'>{html.escape(registration_message(status))}</div>")
    put_button("Back to events", onclick=event_list_page, color="primary")


@config(title="ROSE Foundation - Screening events", css_style=CSS)
def participant_main():
    event_list_page()

if __name__ == "__main__":
    start_server(participant_main, port=8081)