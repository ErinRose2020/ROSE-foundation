#LOGIN PAGE To build -- hashing, password check, user lookup, login page and role guard.
# Import following modules
# LOGIN PAGE
#import CSS
from pywebio.input import *
from pywebio.output import *
from pywebio import start_server, config
from pywebio.session import local, run_js, hold
from functools import wraps, partial
from contextlib import contextmanager
import base64
import hashlib
import secrets
import sqlite3
import html

from logic import dashboard_figures, validate_event
from data import get_event_summaries, get_registered_count, add_event, update_event, count_staff, get_event_registrations
from urllib.parse import quote



TEAL = "#53989f"
DARK_TEAL = "#3f7f86"
BAND_COLOURS = {"red": "#d9534f", "orange": "#f0ad4e", "yellow": "#f7e463", "green": "#5cb85c"}

SIDEBAR_STYLE = ("position:fixed;top:0;left:0;bottom:0;width:250px;z-index:10;"
                 f"background:{DARK_TEAL};padding:26px 16px;overflow-y:auto;"
                 "align-content:start;")
ACTIVE_STYLE = "background:rgba(255,255,255,.22);border-radius:8px;"

SIDEBAR_STYLE = ("position:fixed;top:0;left:0;bottom:0;width:250px;z-index:10;"
                 f"background:{DARK_TEAL};padding:26px 16px;overflow-y:auto;"
                 "align-content:start;")
ACTIVE_STYLE = "background:rgba(255,255,255,.22);border-radius:8px;"

CSS = """
body { background:#eef3f3; color:#1f3a3d;
       font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif; }
.container { max-width:100% !important; }
body:not(.app) .container { max-width:620px !important; margin:40px auto; }
body.app .container { padding:32px 40px 40px 290px !important; }

.brand { color:white; font-size:1.35rem; font-weight:700; line-height:1.2; }
.brand span { display:block; font-size:.8rem; font-weight:400; opacity:.8; margin-top:2px; }
.who { color:rgba(255,255,255,.85); font-size:.82rem; padding:12px 0 18px;
       border-bottom:1px solid rgba(255,255,255,.25); margin-bottom:14px; word-break:break-all; }
.btn-link { color:white !important; text-decoration:none !important; display:block;
            width:100%; text-align:left; padding:7px 14px; border-radius:8px; font-size:.97rem; }
.btn-link:hover { background:rgba(255,255,255,.14); }
.btn-primary { background-color:__TEAL__; border-color:__TEAL__; }
.btn-primary:hover { background-color:__DARK__; border-color:__DARK__; }

.page-title { font-size:1.8rem; font-weight:700; color:__DARK__; }
.subtle { color:#6b8486; margin:2px 0 6px; }
.stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr));
         gap:16px; margin:18px 0 26px; }
.stat { background:white; border-radius:14px; padding:18px 20px;
        box-shadow:0 2px 8px rgba(0,0,0,.06); border-top:4px solid __TEAL__; }
.stat .n { font-size:2rem; font-weight:700; color:__DARK__; }
.stat .l { color:#6b8486; font-size:.9rem; }
.event { background:white; border-radius:14px; padding:18px 22px; margin-bottom:16px;
         box-shadow:0 2px 8px rgba(0,0,0,.06); }
.event h3 { margin:0; font-size:1.15rem; }
.event .meta { color:#6b8486; font-size:.9rem; margin:2px 0 12px; }
.bar { background:#e5ecec; border-radius:999px; height:14px; overflow:hidden; }
.bar > div { height:100%; border-radius:999px; }
.pill { float:right; padding:3px 12px; border-radius:999px; font-size:.78rem; font-weight:600; }
.numbers { display:flex; flex-wrap:wrap; gap:8px 28px; margin-top:10px;
           color:#32575b; font-size:.92rem; }

table { background:white; box-shadow:0 2px 8px rgba(0,0,0,.06); border:none !important; }
table td, table th { border-color:#e5ecec !important; vertical-align:middle !important;
                     padding:12px 16px !important; }
thead td, thead th { background:__TEAL__; color:white; font-weight:600; }
.card { border:none !important; border-radius:14px !important;
        box-shadow:0 6px 20px rgba(0,0,0,.10); }
.card-header { background:white !important; font-weight:700; font-size:1.2rem;
               border-bottom:1px solid #e5ecec; }
""".replace("__TEAL__", TEAL).replace("__DARK__", DARK_TEAL)

@config(title="ROSE Foundation", css_style=CSS)
def main():
    error_message = ""
    while True:
        clear()

        run_js("document.body.classList.remove('app')")

        put_html(f"""
            <div style="background:linear-gradient(135deg,{TEAL},{DARK_TEAL});
                        padding:56px 30px;border-radius:16px;text-align:center;
                        color:white;margin-bottom:22px;">
                <h1 style="margin:0;">Welcome to the<br>ROSE Foundation</h1>
                <p style="margin:10px 0 0;opacity:.85;">Staff and organiser sign in</p>
            </div>
        """)
        if error_message:
            put_error(error_message)

        data = input_group("Login", [
            input("Email", name="email",
                  placeholder="Enter Email"),

            input("Password", name="password",
                  type=PASSWORD,
                  placeholder="Enter password")
        ])

        email = data["email"]
        password = data["password"]

        try:
            user = user_lookup(email)

        except sqlite3.Error:
            error_message = "Something went wrong, please try again."
            continue

        if user is None or not verify_password(password, user["Password_Hash"]):
            error_message = "Something went wrong, please try again."
            continue


        # Successful login
        local.email = email
        local.role = user["Role"]

        home()
        hold()
        break




ALGORITHM = "pbkdf2_sha256"
def hash_password(password, salt=None, iterations=600000):
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations
    )
    b64_hash = base64.b64encode(pw_hash).decode("ascii").strip()
    return "{}${}${}${}".format(ALGORITHM, iterations, salt, b64_hash)


def verify_password(password, password_hash):
    if not isinstance(password, str):
        return False
    if (password_hash or "").count("$") != 3:
        return False
    algorithm, iterations, salt, b64_hash = password_hash.split("$", 3)
    if algorithm != ALGORITHM:
       return False
    try:
        compare_hash = hash_password(password, salt, int(iterations))
        return secrets.compare_digest(password_hash, compare_hash)
    except (ValueError, TypeError):
        return False

def user_lookup(email):

        con = sqlite3.connect("rose.db")
        con.execute("PRAGMA foreign_keys = ON")
        con.row_factory = sqlite3.Row
        row = con.execute(
            "SELECT Password_Hash, Role FROM Staff WHERE Email = ?", (email,)
        ).fetchone()
        con.close()
        return row

def is_allowed(role, allowed_roles):
    return role in allowed_roles


def require_role(*allowed_roles):
    def decorator(page_function):
        @wraps(page_function)
        def wrapper(*args, **kwargs):
            if not is_allowed(local.role, allowed_roles):
                put_error("You do not have permission to open this page.")
                return None
            return page_function(*args, **kwargs)
        return wrapper
    return decorator


def logout():
    local.email = None
    local.role = None
    run_js("window.location.reload()")

def sidebar(active):
    from checkin_page import checkin_page
    from licenses_page import licenses_page
    entries = [
        ("Dashboard", dashboard_page, ["organiser", "admin"]),
        ("Events", events_page, ["organiser", "admin"]),
        ("Check-in", checkin_page, ["organiser", "admin", "staff"]),
        ("Participants", participants_page, ["organiser", "admin"]),
        ("Analytics", analytics_page, ["organiser", "admin"]),
        ("Messages", messages_page, ["organiser", "admin"]),
        ("Safety information", safety_page, ["organiser", "admin", "staff"]),
        ("Help", help_page, ["organiser", "admin", "staff"]),
        ("Licences", licenses_page, ["organiser", "admin", "staff"]),
    ]
    items = [
        put_html("<div class='brand'>ROSE Foundation<span>Screening events</span></div>"),
        put_html(f"<div class='who'>{html.escape(local.email or '')}<br>"
                 f"{html.escape(local.role or '')}</div>"),
    ]
    for label, target, roles in entries:
        if is_allowed(local.role, roles):
            button = put_button(label, onclick=target, link_style=True)
            items.append(button.style(ACTIVE_STYLE) if label == active else button)
    items.append(put_button("Log Out", onclick=logout, color="light").style("margin-top:14px;"))
    put_column(items).style(SIDEBAR_STYLE)


@contextmanager
def page(title, active=None):
    clear()
    run_js("document.body.classList.add('app')")
    sidebar(active)
    put_scope("content")
    with use_scope("content"):
        put_html(f"<div class='page-title'>{html.escape(title)}</div>")
        yield


def home():
    if is_allowed(local.role, ["organiser", "admin"]):
        dashboard_page()
    else:
        safety_page()


def stat_card(number, label):
    return (f"<div class='stat'><div class='n'>{number}</div>"
            f"<div class='l'>{html.escape(label)}</div></div>")


def event_card(row):
    figures = dashboard_figures(row["registered"], row["capacity"], row["checked_in"])
    colour = BAND_COLOURS[figures["colour"]]
    text = "#333" if figures["colour"] == "yellow" else "white"
    width = min(figures["percent"], 100)
    return f"""
    <div class='event'>
      <span class='pill' style='background:{colour};color:{text};'>{html.escape(figures['label'])}</span>
      <h3>{html.escape(row['title'])}</h3>
      <div class='meta'>{html.escape(row['event_date'])} &middot; {html.escape(row['location'])}</div>
      <div class='bar'><div style='width:{width}%;background:{colour};'></div></div>
      <div class='numbers'>
        <span><b>{row['registered']}</b> of {row['capacity']} registered ({figures['percent']}%)</span>
        <span><b>{figures['spaces_left']}</b> spaces left</span>
        <span><b>{row['checked_in']}</b> checked in</span>
      </div>
    </div>"""


@require_role("organiser", "admin")
def dashboard_page():
    rows = get_event_summaries()
    with page("Attendance dashboard", "Dashboard"):
        put_html("<div class='subtle'>Registrations, check-ins and capacity for every event</div>")
        put_html("<div class='stats'>"
                 + stat_card(sum(r["registered"] for r in rows), "Registered")
                 + stat_card(sum(r["checked_in"] for r in rows), "Checked in")
                 + stat_card(sum(r["capacity"] for r in rows), "Total capacity")
                 + stat_card(count_staff(), "Staff accounts")
                 + "</div>")
        if not rows:
            put_text("No events yet.")
        for row in rows:
            put_html(event_card(row))



@require_role("organiser", "admin")
def participants_page():
    with page("Participants", "Participants"):
        put_text("Participant data goes here (F12)")


EMERGENCY_NUMBERS = [
    ("Ambulance and police", "999 (or 112 from a mobile phone)"),
    ("Fire and rescue (Bomba)", "994"),
    ("Venue safety lead (demo)", "012-000 0001"),
]

EVACUATION_STEPS = [
    "Stay calm and tell everyone to leave by the nearest marked exit.",
    "Do not use lifts. Help anyone who needs assistance.",
    "Take the participant list and go to the assembly point.",
    "Count everyone at the assembly point and tell the safety lead if anyone is missing.",
    "Do not go back inside until the safety lead says it is safe.",
]

CROWD_NOTES = [
    "Keep entrances and exits clear at all times.",
    "Admit people only up to the event capacity shown on the dashboard.",
    "Keep a quiet area for anyone who feels unwell or anxious.",
    "Tell the safety lead if the queue becomes crowded.",
]

ORGANISER_CONTACT = {
    "Name": "Demo Organiser",
    "Phone": "012-000 0000",
    "Email": "demo.organiser@example.com",
}


def html_list(items, ordered=False):
    tag = "ol" if ordered else "ul"
    inner = "".join(f"<li>{html.escape(item)}</li>" for item in items)
    return f"<{tag} style='margin:8px 0 0 18px;'>{inner}</{tag}>"


def info_card(title, body_html):
    return f"<div class='event'><h3>{html.escape(title)}</h3>{body_html}</div>"


@require_role("organiser", "admin", "staff")
def safety_page():
    numbers = "".join(
        f"<div class='numbers'><span><b>{html.escape(name)}</b></span>"
        f"<span>{html.escape(value)}</span></div>"
        for name, value in EMERGENCY_NUMBERS)
    with page("Safety information", "Safety information"):
        put_html("<div class='subtle'>Draft: replace with the venue's own plan and check "
                 "the numbers against the official source.</div>")
        put_html(info_card("Emergency numbers", numbers))
        put_html(info_card("If there is a fire or evacuation", html_list(EVACUATION_STEPS, True)))
        put_html(info_card("Crowd management", html_list(CROWD_NOTES)))


@require_role("organiser", "admin", "staff")
def help_page():
    details = {label: value for label, value in ORGANISER_CONTACT.items() if value}
    with page("Help", "Help"):
        if not details:
            put_info("No organiser contact details have been saved yet.")
        else:
            rows = "".join(
                f"<div class='numbers'><span><b>{html.escape(label)}</b></span>"
                f"<span>{html.escape(value)}</span></div>"
                for label, value in details.items())
            put_html(info_card("Contact the organiser", rows))
        put_html("<div class='subtle'>In an emergency, use the numbers on the "
                 "Safety information page.</div>")

SAMPLE_AGE_COUNTS = [("Under 25", 6), ("25-29", 9), ("30-39", 14),
                     ("40-49", 8), ("50-59", 5), ("60+", 2)]
SAMPLE_SCREENED = [("Screened before", 18), ("Not screened before", 26)]

MESSAGE_TEMPLATES = {
    "Reminder": "Hello, this is the ROSE Foundation. Your appointment is on {date} at {place}. "
                "Your registration number is {reg}. Please bring it with you.",
    "Event changed": "Hello, this is the ROSE Foundation. The details of your appointment have "
                     "changed. It is now on {date} at {place}. Your registration number is {reg}.",
    "Event cancelled": "Hello, this is the ROSE Foundation. We are sorry, but your appointment "
                       "on {date} has been cancelled. We will contact you about a new date.",
}


def demo_card(title, body_html):
    return f"<div class='event'><h3>{html.escape(title)}</h3>{body_html}</div>"


def bar_rows(rows, colour):
    biggest = max(count for _, count in rows) or 1
    return "".join(
        f"<div style='display:flex;align-items:center;gap:10px;margin:8px 0;'>"
        f"<div style='width:170px;'>{html.escape(label)}</div>"
        f"<div class='bar' style='flex:1;'><div style='width:{count * 100 / biggest}%;"
        f"background:{colour};'></div></div><div style='width:32px;'>{count}</div></div>"
        for label, count in rows)


@require_role("organiser", "admin")
def analytics_page():
    with page("Analytics", "Analytics"):
        put_html("<div class='subtle'><b>Demo mockup:</b> sample data, not read from the "
                 "database. Real analytics (F13) is not built yet.</div>")
        put_html(demo_card("Sign-ups by age group (sample)", bar_rows(SAMPLE_AGE_COUNTS, TEAL)))
        put_html(demo_card("Screened before? (sample)", bar_rows(SAMPLE_SCREENED, DARK_TEAL)))
        put_html(demo_card("Outreach suggestion (example text)",
                           "<p>Most sign-ups are aged 30-39. Ask local leaders to focus on "
                           "reaching women under 25 and over 50.</p>"))


def whatsapp_link(phone, text):
    digits = "".join(ch for ch in str(phone) if ch.isdigit())
    return f"https://wa.me/{digits}?text={quote(text)}"


def initials(name):
    parts = [p for p in (name or "").split() if p]
    return "".join(p[0].upper() for p in parts[:2]) or "?"


def avatar(name):
    return (f"<span style='display:inline-flex;align-items:center;justify-content:center;"
            f"width:34px;height:34px;border-radius:50%;background:{TEAL};color:white;"
            f"font-weight:700;font-size:.85rem;margin-right:10px;'>"
            f"{html.escape(initials(name))}</span>")


def wa_button(url):
    safe = html.escape(url, quote=True)
    return (f"<a href='{safe}' target='_blank' rel='noopener noreferrer' "
            "style='background:#25D366;color:white;padding:6px 16px;border-radius:999px;"
            "text-decoration:none;font-weight:600;font-size:.9rem;'>Open WhatsApp</a>")


def step_label(text):
    return f"<div style='margin:22px 0 8px;font-weight:700;color:{DARK_TEAL};'>{html.escape(text)}</div>"


@require_role("organiser", "admin")
def messages_page(event_id=None, kind="Reminder"):
    events = get_event_summaries()
    if event_id is None and events:
        event_id = events[0]["event_id"]
    event = next((e for e in events if e["event_id"] == event_id), None)
    with page("Messages", "Messages"):
        put_html("<div class='subtle'>Send reminders and updates by WhatsApp. Each button opens "
                 "a chat with the message already written, and staff press send. Nothing is sent "
                 "automatically, and messages never include health information.</div>")
        if event is None:
            put_text("No events yet.")
            return
        put_html(step_label("1. Choose an event"))
        put_buttons([{"label": f"{e['title']} - {e['event_date']}", "value": e["event_id"],
                      "color": "primary" if e["event_id"] == event_id else "light"}
                     for e in events],
                    onclick=lambda value: messages_page(value, kind))
        put_html(step_label("2. Choose a message"))
        put_buttons([{"label": name, "value": name,
                      "color": "primary" if name == kind else "light"}
                     for name in MESSAGE_TEMPLATES],
                    onclick=lambda value: messages_page(event_id, value))

        rows = get_event_registrations(event_id)
        sample = MESSAGE_TEMPLATES[kind].format(
            date=event["event_date"], place=event["location"],
            reg=rows[0]["reg_id"] if rows else "123")
        put_html(step_label("3. Preview"))
        put_html(f"<div style='max-width:520px;background:#dcf8c6;border-radius:14px 14px 14px 2px;"
                 f"padding:14px 18px;box-shadow:0 1px 4px rgba(0,0,0,.12);color:#1f3a3d;'>"
                 f"{html.escape(sample)}</div>")

        if not rows:
            put_html(step_label("4. Send"))
            put_html("<div class='event'>Nobody is registered for this event yet.</div>")
            return
        put_html(step_label(f"4. Send to {len(rows)} registered people"))
        table = [["Name", "Phone", "Registration no.", ""]]
        for r in rows:
            text = MESSAGE_TEMPLATES[kind].format(date=event["event_date"],
                                                  place=event["location"], reg=r["reg_id"])
            table.append([
                put_html(f"<div style='display:flex;align-items:center;'>{avatar(r['name'])}"
                         f"{html.escape(r['name'])}</div>"),
                put_text("•••• " + str(r["phone"])[-4:]),
                put_text(str(r["reg_id"])),
                put_html(wa_button(whatsapp_link(r["phone"], text))),
            ])
        put_table(table)

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}


def image_block(row, height=190):
    image = row["image_data"]
    if image and image.startswith("data:image/"):
        return put_html(f"<div style='height:{height}px;'><img src='{image}' "
                        "style='width:100%;height:100%;object-fit:cover;display:block;'></div>")
    initial = html.escape((row["title"] or "?")[:1].upper())
    return put_html(
        f"<div style='height:{height}px;display:flex;align-items:center;"
        f"justify-content:center;background:linear-gradient(135deg,{TEAL},{DARK_TEAL});"
        f"color:white;font-size:3.4rem;font-weight:700;'>{initial}</div>")


def event_details_html(row):
    figures = dashboard_figures(row["registered"], row["capacity"], row["checked_in"])
    colour = BAND_COLOURS[figures["colour"]]
    text = "#333" if figures["colour"] == "yellow" else "white"
    when = row["event_date"] + (f" at {row['start_time']}" if row["start_time"] else "")
    summary = row["description"] or "No description yet."
    if len(summary) > 160:
        summary = summary[:157] + "..."
    width = min(figures["percent"], 100)
    return f"""
      <div style='padding:18px 22px 4px 22px;'>
        <span class='pill' style='background:{colour};color:{text};'>{html.escape(figures['label'])}</span>
        <h3 style='margin:0;font-size:1.2rem;'>{html.escape(row['title'])}</h3>
        <div class='meta'>{html.escape(when)} &middot; {html.escape(row['location'])}</div>
        <p style='margin:6px 0 12px;color:#32575b;'>{html.escape(summary)}</p>
        <div class='bar'><div style='width:{width}%;background:{colour};'></div></div>
        <div class='numbers'>
          <span><b>{row['registered']}</b> of {row['capacity']} registered</span>
          <span><b>{figures['spaces_left']}</b> spaces left</span>
        </div>
      </div>"""


@require_role("organiser", "admin")
def events_page():
    rows = get_event_summaries()
    with page("Events", "Events"):
        put_html(f"<div class='subtle'>{len(rows)} events. Add, edit and give each one a picture.</div>")
        put_button("+ Add event", onclick=event_form_page, color="primary")
        if not rows:
            put_text("No events yet.")
        for row in rows:
            put_row([
                image_block(row),
                put_column([
                    put_html(event_details_html(row)),
                    put_button("Edit event", onclick=partial(event_form_page, row),
                               small=True, color="primary"),
                ]).style("padding:0 0 16px 22px;"),
            ], size="260px 1fr").style(
                "background:white;border-radius:14px;overflow:hidden;"
                "box-shadow:0 2px 8px rgba(0,0,0,.06);margin:16px 0;")


@require_role("organiser", "admin")
def event_form_page(event=None):
    registered = get_registered_count(event["event_id"]) if event else 0
    base = {
        "title": event["title"] if event else "",
        "date": event["event_date"] if event else "",
        "start_time": (event["start_time"] or "") if event else "",
        "location": event["location"] if event else "",
        "capacity": event["capacity"] if event else None,
        "description": (event["description"] or "") if event else "",
    }
    problems = []
    while True:
        with page("Edit event" if event else "Add event", "Events"):
            for problem in problems:
                put_error(problem)
            if event and event["image_data"] and event["image_data"].startswith("data:image/"):
                put_html("<div style='max-width:360px;border-radius:12px;overflow:hidden;'>"
                         f"<img src='{event['image_data']}' style='width:100%;display:block;'></div>"
                         "<div class='subtle'>Current picture. Choose a new file to replace it.</div>")
        data = input_group("Event details", [
            input("Title", name="title", value=base["title"]),
            input("Date", name="date", type=DATE, value=base["date"]),
            input("Start time", name="start_time", type=TIME, value=base["start_time"]),
            input("Location", name="location", value=base["location"]),
            input("Capacity", name="capacity", type=NUMBER, value=base["capacity"]),
            textarea("Short description (what happens, who it is for)", name="description",
                     rows=4, value=base["description"]),
            file_upload("Event picture (optional, PNG or JPEG, max 1 MB)", name="picture",
                        accept="image/*", max_size="1M", required=False),
        ], cancelable=True)
        if data is None:
            return events_page()
        base.update({"title": data["title"], "date": data["date"],
                     "start_time": data["start_time"], "location": data["location"],
                     "capacity": data["capacity"], "description": data["description"]})
        problems = validate_event(data["title"], data["date"], data["location"],
                                  data["capacity"], registered,
                                  start_time=data["start_time"],
                                  description=data["description"])
        image_data = None
        picture = data["picture"]
        if picture:
            if picture["mime_type"] not in ALLOWED_IMAGE_TYPES:
                problems.append("The picture must be a PNG, JPEG, WEBP or GIF file.")
            else:
                image_data = (f"data:{picture['mime_type']};base64,"
                              + base64.b64encode(picture["content"]).decode("ascii"))
        if problems:
            continue
        if event:
            update_event(event["event_id"], data["title"], data["date"], data["location"],
                         data["capacity"], data["start_time"], data["description"], image_data)
        else:
            add_event(data["title"], data["date"], data["location"], data["capacity"],
                      data["start_time"], data["description"], image_data)
        toast("Event saved", color="success")
        return events_page()

if __name__ == "__main__":
    start_server(main, port=8080)