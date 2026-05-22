import sqlite3

conn = sqlite3.connect("database.db")
rows = conn.execute("SELECT date FROM transactions").fetchall()

for r in rows:
    print(r)

conn.close()