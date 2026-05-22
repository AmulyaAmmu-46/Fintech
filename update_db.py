import sqlite3

conn = sqlite3.connect("database.db")

conn.execute("ALTER TABLE transactions ADD COLUMN user_email TEXT")

conn.commit()
conn.close()

print("✅ Column added successfully")