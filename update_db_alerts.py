import sqlite3

conn = sqlite3.connect("database.db")

# Add payment_method column if it doesn't exist
try:
    conn.execute("ALTER TABLE transactions ADD COLUMN payment_method TEXT")
    print("✅ Added payment_method column")
except:
    print("⚠️ payment_method column already exists")

# Create alerts table
conn.execute('''
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    alert_type TEXT,
    message TEXT,
    severity TEXT,
    transaction_id INTEGER,
    created_at TEXT,
    is_read INTEGER DEFAULT 0
)
''')

# Create fraud_patterns table
conn.execute('''
CREATE TABLE IF NOT EXISTS fraud_patterns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    pattern_type TEXT,
    description TEXT,
    transaction_ids TEXT,
    risk_score REAL,
    detected_at TEXT,
    status TEXT DEFAULT 'active'
)
''')

# Create user_settings table for alert preferences
conn.execute('''
CREATE TABLE IF NOT EXISTS user_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT UNIQUE,
    budget_alert_threshold REAL DEFAULT 0.8,
    unusual_spending_threshold REAL DEFAULT 2.0,
    fraud_detection_enabled INTEGER DEFAULT 1,
    email_alerts_enabled INTEGER DEFAULT 1
)
''')

conn.commit()
conn.close()

print("✅ Database updated with Smart Alerts and Fraud Detection tables")