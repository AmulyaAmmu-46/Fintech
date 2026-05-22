import sqlite3

conn = sqlite3.connect("database.db")

conn.execute("DELETE FROM transactions")

conn.commit()
conn.close()

print("✅ All transactions deleted")