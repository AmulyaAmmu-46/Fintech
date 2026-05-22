import sqlite3

conn = sqlite3.connect("database.db")

conn.execute("""
INSERT INTO transactions (type, amount, category, payment_method, date, user_email)
VALUES ('expense', 200, 'Food', 'Cash', '2026-04-10', 'amulyamd46@gmail.com')
""")

conn.execute("""
INSERT INTO transactions (type, amount, category, payment_method, date, user_email)
VALUES ('expense', 500, 'Shopping', 'UPI', '2026-03-15', 'your_email@gmail.com')
""")

conn.commit()
conn.close()

print("✅ Test data added")