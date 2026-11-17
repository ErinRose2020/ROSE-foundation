#LOGIN PAGE To build -- hashing, password check, user lookup, login page and role guard.
# Import following modules
from pywebio.input import *
from pywebio.output import *
from pywebio import start_server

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

if __name__ == "__main__":
    start_server(main, port=8080)