import html
from functools import partial
from pywebio import config, start_server
from pywebio.input import input_group, input, radio, checkbox
from pywebio.output import put_html, put_button, put_error, put_column, clear
from pywebio.session import run_js
from auth import CSS, TEAL, DARK_TEAL, image_block
from data import get_event_summaries, _connect
from logic import (AGE_RANGES, spaces_message, upcoming_events,
                   validate_registration, registration_message)
from registration import register_participant

GREEN ="#5cb85c"
GREY = "#9aa7a8"

CONSENT_TEXT = ("I agree that the ROSE Foundation can keep my name, phone number, age group "
                "and screening answer. They are only used to run this screening event and are "
                "only seen by event organisers and staff. I also agree to be contacted about "
                "this event by WhatsApp or phone.")

PARTICIPANT_CSS = """
body { background:#eef3f3; }
body:not(.app) .container { max-width:860px !important; }
.topbar { background:__DARK__; color:white; padding:16px 24px; border-radius:14px;
          display:flex; align-items:center; justify-content:space-between;
          margin:8px 0 20px; box-shadow:0 4px 14px rgba(0,0,0,.12); }
.topbar .logo { font-size:1.25rem; font-weight:700; letter-spacing:.3px; }
.topbar .tag { font-size:.85rem; opacity:.85; }
.hero { background:linear-gradient(135deg,__TEAL__,__DARK__); color:white;
        border-radius:18px; padding:38px 34px; margin-bottom:26px; }
.hero h1 { margin:0 0 8px; font-size:2rem; font-weight:700; }
.hero p { margin:0; font-size:1.1rem; opacity:.92; }
.steps { display:flex; flex-wrap:wrap; gap:10px 22px; margin-top:18px; font-size:.95rem; }
.steps span { background:rgba(255,255,255,.18); padding:6px 14px; border-radius:999px; }
.site-footer { text-align:center; color:#6b8486; font-size:.9rem;
               padding:26px 10px 34px; border-top:1px solid #dbe5e5; margin-top:30px; }
.btn-primary { border-radius:999px !important; padding:10px 26px !important;
               font-weight:600; }
"""
PARTICIPANT_CSS = PARTICIPANT_CSS.replace("__TEAL__", TEAL).replace("__DARK__", DARK_TEAL)

CARD_STYLE = ("background:white;border-radius:18px;overflow:hidden;"
              "box-shadow:0 6px 20px rgba(0,0,0,.08);margin:0 0 22px 0;")


def site_header():
    put_html("<div class='topbar'><div class='logo'>ROSE Foundation</div>"
             "<div class='tag'>Cervical cancer screening</div></div>")


def site_footer():
    put_html("<div class='site-footer'>ROSE Foundation &middot; Free cervical screening for "
             "our community<br>Questions? Contact the organiser: 012-000 0000 (demo number)"
             "<br>In an emergency call 999</div>")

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
    site_header()
    if title:
        put_html(f"<div class='page-title'>{html.escape(title)}</div>")
    if subtitle:
        put_html(f"<div class='subtle'>{html.escape(subtitle)}</div>")


def event_list_page():
    start_page("")
    put_html("""
    <div class='hero'>
      <h1>Book your cervical screening</h1>
      <p>Choose an event below. Registering takes about two minutes.</p>
      <div class='steps'><span>1. Choose an event</span><span>2. Tell us a few details</span>
      <span>3. Get your registration number</span></div>
    </div>""")
    events = upcoming_events(get_event_summaries())
    if not events:
        put_html("<div class='event'>There are no upcoming events right now. "
                 "Please check again soon.</div>")
        site_footer()
        return
    for event in events:
        about = short_text(event["description"] or "More details will be added soon.")
        put_column([
            image_block(event, 200),
            put_html(f"""
            <div style='padding:20px 26px 4px 26px;'>
              {spaces_pill(event)}
              <h3 style='margin:0;font-size:1.3rem;'>{html.escape(event['title'])}</h3>
              <div class='meta'>{html.escape(when_text(event))} &middot; {html.escape(event['location'])}</div>
              <p style='margin:8px 0 0;color:#32575b;'>{html.escape(about)}</p>
            </div>"""),
            put_button("See details and register",
                       onclick=partial(event_detail_page, event["event_id"]),
                       color="primary").style("margin:10px 26px 24px 26px;"),
        ], size="auto auto auto").style(CARD_STYLE)
    site_footer()


def event_detail_page(event_id):
    event = find_event(event_id)
    start_page("")
    if event is None:
        put_html("<div class='event'>Sorry, we could not find that event.</div>")
        put_button("Back to events", onclick=event_list_page)
        site_footer()
        return
    time_span = (f"<span><b>Time:</b> {html.escape(event['start_time'])}</span>"
                 if event["start_time"] else "")
    about = event["description"] or "More details will be added soon."
    put_column([
        image_block(event, 260),
        put_html(f"""
        <div style='padding:22px 28px 14px 28px;'>
          {spaces_pill(event)}
          <h3 style='margin:0;font-size:1.5rem;'>{html.escape(event['title'])}</h3>
          <div class='numbers'>
            <span><b>Date:</b> {html.escape(event['event_date'])}</span>
            {time_span}
            <span><b>Place:</b> {html.escape(event['location'])}</span>
          </div>
          <p style='margin:16px 0 4px;color:#32575b;font-size:1.05rem;'>{html.escape(about)}</p>
        </div>"""),
    ], size="auto auto").style(CARD_STYLE)
    if is_full(event):
        put_html("<div class='subtle'>This event is full, so you cannot register for it.</div>")
    else:
        put_button("Register for this event", onclick=partial(registration_page, event_id),
                   color="primary")
    put_button("Back to events", onclick=event_list_page, color="light")
    site_footer()


def when_text(event):
    text = event["event_date"]
    if event["start_time"]:
        text += f" at {event['start_time']}"
    return text


def short_text(text, limit=140):
    text = (text or "").strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."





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
        status, reg_id = register_participant(con, event_id, data["name"], data["phone"], data["age_range"], data["screened_before"], consent)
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


@config(title="ROSE Foundation - Screening events", css_style=CSS + PARTICIPANT_CSS)
def participant_main():
    event_list_page()

if __name__ == "__main__":
    start_server(participant_main, port=8082)