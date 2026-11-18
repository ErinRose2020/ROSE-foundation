import sqlite3

con = sqlite3.connect("rose.db")
cur = con.cursor()

with open("schema.sql", "r") as file:
    sql = file.read()

cur.executescript(sql)

con.commit()
con.close()