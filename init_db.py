import sqlite3

conn = sqlite3.connect("database.db")

# Users table
conn.execute('''
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    email TEXT,
    phone TEXT,
    dob TEXT,
    password TEXT,
    country TEXT,
    state TEXT,
    city TEXT,
    pincode TEXT,
    role TEXT
)
''')

# Transactions table
conn.execute('''
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    amount REAL,
    category TEXT,
    date TEXT
)
''')

conn.commit()
conn.close()

print("Database created successfully")