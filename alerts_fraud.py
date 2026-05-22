import sqlite3
from datetime import datetime, timedelta
import statistics
from typing import List, Dict, Tuple

class SmartAlerts:
    def __init__(self, db_path="database.db"):
        self.db_path = db_path

    def get_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create_alert(self, user_email: str, alert_type: str, message: str,
                    severity: str = "medium", transaction_id: int = None):
        """Create a new alert"""
        conn = self.get_db()
        conn.execute("""
            INSERT INTO alerts (user_email, alert_type, message, severity, transaction_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_email, alert_type, message, severity, transaction_id,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()

    def get_user_alerts(self, user_email: str, limit: int = 10) -> List[Dict]:
        """Get recent alerts for a user"""
        conn = self.get_db()
        alerts = conn.execute("""
            SELECT * FROM alerts
            WHERE user_email = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_email, limit)).fetchall()
        conn.close()
        return [dict(alert) for alert in alerts]

    def mark_alert_read(self, alert_id: int):
        """Mark an alert as read"""
        conn = self.get_db()
        conn.execute("UPDATE alerts SET is_read = 1 WHERE id = ?", (alert_id,))
        conn.commit()
        conn.close()

    def check_budget_alerts(self, user_email: str, current_expense: float, budget: float):
        """Check for budget threshold alerts"""
        threshold = self.get_budget_threshold(user_email)
        if current_expense >= budget * threshold:
            percentage = (current_expense / budget) * 100
            self.create_alert(
                user_email=user_email,
                alert_type="budget",
                message=f"Budget alert: You've spent {percentage:.1f}% of your monthly budget (₹{current_expense:.2f})",
                severity="high" if current_expense >= budget else "medium"
            )

    def check_unusual_spending(self, user_email: str, transaction_amount: float,
                              category: str, transaction_id: int):
        """Check for unusual spending patterns"""
        conn = self.get_db()

        # Get historical spending for this category in the last 30 days
        thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        historical = conn.execute("""
            SELECT amount FROM transactions
            WHERE user_email = ? AND category = ? AND type = 'expense'
            AND date >= ?
        """, (user_email, category, thirty_days_ago)).fetchall()

        conn.close()

        if len(historical) < 3:  # Not enough data
            return

        amounts = [row[0] for row in historical]
        avg_spending = statistics.mean(amounts)
        std_dev = statistics.stdev(amounts) if len(amounts) > 1 else 0

        threshold = self.get_unusual_spending_threshold(user_email)

        if transaction_amount > avg_spending * threshold:
            self.create_alert(
                user_email=user_email,
                alert_type="unusual_spending",
                message=f"Unusual spending detected in {category}: ₹{transaction_amount:.2f} (avg: ₹{avg_spending:.2f})",
                severity="medium",
                transaction_id=transaction_id
            )

    def check_recurring_expenses(self, user_email: str):
        """Check for recurring expenses that might need attention"""
        conn = self.get_db()

        # Find expenses that occur regularly (same amount, same category, within 25-35 days)
        recurring = conn.execute("""
            SELECT category, amount, COUNT(*) as frequency,
                   AVG(julianday(date)) as avg_date
            FROM transactions
            WHERE user_email = ? AND type = 'expense'
            GROUP BY category, ROUND(amount, 0)
            HAVING frequency >= 3
        """, (user_email,)).fetchall()

        conn.close()

        for expense in recurring:
            category, amount, frequency, avg_date = expense
            # Check if this is a monthly recurring expense
            days_between = 30.44  # Average days in a month

            if frequency >= 3:  # At least 3 occurrences
                self.create_alert(
                    user_email=user_email,
                    alert_type="recurring_expense",
                    message=f"Recurring expense detected: ₹{amount:.2f} in {category} ({frequency} times)",
                    severity="low"
                )

    def get_budget_threshold(self, user_email: str) -> float:
        """Get user's budget alert threshold"""
        conn = self.get_db()
        setting = conn.execute("""
            SELECT budget_alert_threshold FROM user_settings
            WHERE user_email = ?
        """, (user_email,)).fetchone()
        conn.close()
        return setting[0] if setting else 0.8

    def get_unusual_spending_threshold(self, user_email: str) -> float:
        """Get user's unusual spending threshold"""
        conn = self.get_db()
        setting = conn.execute("""
            SELECT unusual_spending_threshold FROM user_settings
            WHERE user_email = ?
        """, (user_email,)).fetchone()
        conn.close()
        return setting[0] if setting else 2.0


class FraudDetection:
    def __init__(self, db_path="database.db"):
        self.db_path = db_path

    def get_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def detect_fraud(self, user_email: str, transaction_data: Dict) -> List[Dict]:
        """Run fraud detection on a transaction"""
        fraud_alerts = []

        # Check for duplicate transactions
        duplicates = self.check_duplicate_transactions(user_email, transaction_data)
        if duplicates:
            fraud_alerts.append({
                'type': 'duplicate_transaction',
                'message': f'Potential duplicate transaction detected: ₹{transaction_data["amount"]:.2f} in {transaction_data["category"]}',
                'risk_score': 0.7,
                'transaction_ids': duplicates
            })

        # Check for unusual amount patterns
        unusual_amount = self.check_unusual_amount(user_email, transaction_data)
        if unusual_amount:
            fraud_alerts.append({
                'type': 'unusual_amount',
                'message': f'Unusually high amount: ₹{transaction_data["amount"]:.2f} (much higher than your typical transactions)',
                'risk_score': 0.6
            })

        # Check for rapid successive transactions
        rapid_transactions = self.check_rapid_transactions(user_email, transaction_data)
        if rapid_transactions:
            fraud_alerts.append({
                'type': 'rapid_transactions',
                'message': 'Multiple transactions in quick succession detected',
                'risk_score': 0.8,
                'transaction_ids': rapid_transactions
            })

        # Check for payment method anomalies
        payment_anomaly = self.check_payment_method_anomaly(user_email, transaction_data)
        if payment_anomaly:
            fraud_alerts.append({
                'type': 'payment_method_anomaly',
                'message': f'Unusual payment method usage: {transaction_data["payment_method"]}',
                'risk_score': 0.5
            })

        return fraud_alerts

    def check_duplicate_transactions(self, user_email: str, transaction_data: Dict) -> List[int]:
        """Check for potential duplicate transactions within last 24 hours"""
        conn = self.get_db()

        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

        duplicates = conn.execute("""
            SELECT id FROM transactions
            WHERE user_email = ? AND type = ? AND amount = ? AND category = ?
            AND date >= ? AND payment_method = ?
        """, (user_email, transaction_data['type'], transaction_data['amount'],
              transaction_data['category'], yesterday, transaction_data['payment_method'])).fetchall()

        conn.close()
        return [row[0] for row in duplicates]

    def check_unusual_amount(self, user_email: str, transaction_data: Dict) -> bool:
        """Check if transaction amount is unusually high"""
        if transaction_data['type'] != 'expense':
            return False

        conn = self.get_db()

        # Get all expense amounts for user
        amounts = conn.execute("""
            SELECT amount FROM transactions
            WHERE user_email = ? AND type = 'expense'
        """, (user_email,)).fetchall()

        conn.close()

        if len(amounts) < 5:  # Not enough data
            return False

        expense_amounts = [row[0] for row in amounts]
        avg_amount = statistics.mean(expense_amounts)
        max_amount = max(expense_amounts)

        # Flag if current transaction is 3x the average or 2x the max
        return transaction_data['amount'] > max(avg_amount * 3, max_amount * 2)

    def check_rapid_transactions(self, user_email: str, transaction_data: Dict) -> List[int]:
        """Check for multiple transactions in short time span"""
        conn = self.get_db()

        # Check transactions in last hour
        last_hour = (datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")

        recent_transactions = conn.execute("""
            SELECT id FROM transactions
            WHERE user_email = ? AND date >= ?
        """, (user_email, last_hour)).fetchall()

        conn.close()

        transaction_ids = [row[0] for row in recent_transactions]
        return transaction_ids if len(transaction_ids) >= 3 else []

    def check_payment_method_anomaly(self, user_email: str, transaction_data: Dict) -> bool:
        """Check if payment method usage is unusual"""
        conn = self.get_db()

        # Get payment method usage statistics
        method_usage = conn.execute("""
            SELECT payment_method, COUNT(*) as count
            FROM transactions
            WHERE user_email = ?
            GROUP BY payment_method
        """, (user_email,)).fetchall()

        conn.close()

        if not method_usage:
            return False

        total_transactions = sum(row[1] for row in method_usage)
        current_method_count = 0

        for row in method_usage:
            if row[0] == transaction_data['payment_method']:
                current_method_count = row[1]
                break

        # Flag if this payment method is used less than 10% of the time
        return (current_method_count / total_transactions) < 0.1

    def save_fraud_alert(self, user_email: str, fraud_data: Dict):
        """Save fraud detection alert to database"""
        conn = self.get_db()
        conn.execute("""
            INSERT INTO fraud_patterns
            (user_email, pattern_type, description, transaction_ids, risk_score, detected_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_email,
            fraud_data['type'],
            fraud_data['message'],
            ','.join(map(str, fraud_data.get('transaction_ids', []))),
            fraud_data['risk_score'],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        conn.close()

        # Also create a regular alert
        # Also create a regular alert
        alerts = SmartAlerts(self.db_path)
        alerts.create_alert(
            user_email=user_email,
            alert_type="fraud_alert",
            message=f"🚨 Fraud Alert: {fraud_data['message']}",
            severity="high"
        )