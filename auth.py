#LOGIN PAGE To build -- hashing, password check, user lookup, login page and role guard.
# Import following modules
from pywebio.input import *
from pywebio.output import *
from pywebio import start_server
from pywebio.session import local
import base64
import hashlib
import secrets
import sqlite3

from functools import wraps
from pywebio.session import local, run_js
from pywebio.session import local, run_js, hold

def main():
    error_message = ""
    while True:
        clear()

        put_html("""
            <div style="
                background-color: turquoise;
                padding: 30px;
                border-radius: 12px;
                text-align: center;
                color: #003333;
            ">
                <h1>ROSE FOUNDATION</h1>
                <p>Organizer sign in</p>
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

def show_header():
    put_html("""
        <div style="background-color: turquoise; padding: 30px;
                    border-radius: 12px; text-align: center; color: #003333;">
            <h1>ROSE FOUNDATION</h1>
            <p>Organiser sign in</p>
        </div>
    """)


def home():
    clear()
    show_header()
    put_success(f"Welcome, {local.email}")
    put_text(f"Signed in as: {local.role}")

    if is_allowed(local.role, ["organiser", "admin"]):
        put_button("Dashboard", onclick=dashboard_page, color="primary")
        put_button("Participants", onclick=participants_page, color="primary")
    put_button("Safety information", onclick=safety_page, color="info")
    put_button("Log out", onclick=logout, color="danger")


@require_role("organiser", "admin")
def dashboard_page():
    clear()
    show_header()
    put_text("Dashboard goes here (F7)")
    put_button("Back", onclick=home, color="secondary")


@require_role("organiser", "admin")
def participants_page():
    clear()
    show_header()
    put_text("Participant data goes here (F12)")
    put_button("Back", onclick=home, color="secondary")


@require_role("organiser", "admin", "staff")
def safety_page():
    clear()
    show_header()
    put_text("Safety information goes here (F10)")
    put_button("Back", onclick=home, color="secondary")


if __name__ == "__main__":
    start_server(main, port=8080)