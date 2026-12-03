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
from data import get_event_summaries, get_registered_count, add_event, update_event, count_staff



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
            width:100%; text-align:left; padding:10px 14px; border-radius:8px; font-size:1rem; }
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
    put_column(items).style(SIDEBAR_STYLE)
    put_button("Log Out", onclick=logout, color="light").style(
        "position:fixed;bottom:24px;left:24px;z-index:11;")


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
def events_page():
    rows = get_event_summaries()
    with page("Events", "Events"):
        put_button("Add event", onclick=event_form_page, color="primary")
        table = [["Title", "Date", "Location", "Capacity", "Registered", ""]]
        for row in rows:
            table.append([put_text(row["title"]), put_text(row["event_date"]),
                          put_text(row["location"]), row["capacity"], row["registered"],
                          put_button("Edit", onclick=partial(event_form_page, row), small=True)])
        put_table(table)


@require_role("organiser", "admin")
def event_form_page(event=None):
    registered = get_registered_count(event["event_id"]) if event else 0
    problems = []
    while True:
        with page("Edit event" if event else "Add event", "Edit event"):
            for problem in problems:
                put_error(problem)
        data = input_group("Event details", [
            input("Title", name="title", value=event["title"] if event else ""),
            input("Date", name="date", type=DATE, value=event["event_date"] if event else ""),
            input("Location", name="location", value=event["location"] if event else ""),
            input("Capacity", name="capacity", type=NUMBER,
                  value=event["capacity"] if event else None),
        ], cancelable=True)
        if data is None:
            return events_page()
        problems = validate_event(data["title"], data["date"], data["location"],
                                  data["capacity"], registered)
        if problems:
            continue
        if event:
            update_event(event["event_id"], data["title"], data["date"],
                         data["location"], data["capacity"])
        else:
            add_event(data["title"], data["date"], data["location"], data["capacity"])
        toast("Event saved", color="success")
        return events_page()


@require_role("organiser", "admin")
def participants_page():
    with page("Participants", "Participants"):
        put_text("Participant data goes here (F12)")


EMERGENCY_NUMBERS = [
    ("Ambulance", "TO CONFIRM"),
    ("Police", "TO CONFIRM"),
    ("Fire and rescue", "TO CONFIRM"),
    ("Venue safety lead", "TO CONFIRM"),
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

ORGANISER_CONTACT = {"Name": "", "Phone": "", "Email": ""}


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

if __name__ == "__main__":
    start_server(main, port=8080)