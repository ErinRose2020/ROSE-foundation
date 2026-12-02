import sqlite3
from auth import hash_password

con = sqlite3.connect("rose.db")
cur = con.cursor()

accounts = [
    ("test_organiser@example.com", "Oogaboogadoo@123", "organiser"),
    ("test_admin@example.com", "Oogaboogadoo@123", "admin"),
    ("test_staff@example.com", "Oogaboogadoo@123", "staff"),
]

for email, password, role in accounts:
    cur.execute(
        "INSERT INTO Staff (Email, Password_Hash, Role) VALUES (?, ?, ?)",
        (email, hash_password(password), role),
    )

con.commit()
con.close()