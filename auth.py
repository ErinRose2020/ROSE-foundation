#LOGIN PAGE To build -- hashing, password check, user lookup, login page and role guard.
# Import following modules
from sre_compile import isstring

from pywebio.input import *
from pywebio.output import *
from pywebio import start_server
import base64
import hashlib
import secrets

def main():

    put_html(f"""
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
    data = input_group("Login", [
        input("Username", name="username",
              placeholder="Enter username"),

        input("Password", name="password",
              type=PASSWORD,
              placeholder="Enter password")
    ])

    username = data["username"]
    password = data["password"]

    #TEMPORARY STANDIN
    if username == "admin" and password == "1234":
        put_text(f"Welcome, {username}!")
    else:
        put_text("Invalid username or password.")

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

if __name__ == "__main__":
    start_server(main, port=8080)