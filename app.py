from flask import Flask, render_template, request, redirect, session, send_file, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Table
from reportlab.lib import colors
import statistics

app = Flask(__name__)
app.secret_key = "secret"


# ---------------- DB ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- HOME ----------------
@app.route('/')
def index():

    if 'user' not in session:
        return redirect('/login')

    conn = get_db()
    user_email = session['email']

    # -------- MONTHLY TREND --------
    monthly_data = conn.execute("""
        SELECT strftime('%m', date) as month,
               SUM(amount) as total
        FROM transactions
        WHERE user_email=? AND type='expense'
        GROUP BY month
        ORDER BY month
    """, (user_email,)).fetchall()

    month_map = {
        "01": "Jan",
        "02": "Feb",
        "03": "Mar",
        "04": "Apr",
        "05": "May",
        "06": "Jun",
        "07": "Jul",
        "08": "Aug",
        "09": "Sep",
        "10": "Oct",
        "11": "Nov",
        "12": "Dec"
    }

    months = [month_map[row["month"]] for row in monthly_data]
    amounts = [row["total"] for row in monthly_data]

    # -------- MONTH FILTER --------
    month = request.args.get('month')

    if month:
        data = conn.execute("""
            SELECT *
            FROM transactions
            WHERE user_email=?
            AND strftime('%m', date)=?
        """, (user_email, month)).fetchall()

    else:
        data = conn.execute("""
            SELECT *
            FROM transactions
            WHERE user_email=?
        """, (user_email,)).fetchall()

    # -------- TOTAL INCOME --------
    income = conn.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE type='income'
        AND user_email=?
    """, (user_email,)).fetchone()[0] or 0

    # -------- TOTAL EXPENSE --------
    expense = conn.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE type='expense'
        AND user_email=?
    """, (user_email,)).fetchone()[0] or 0

    # -------- AI EXPENSE PREDICTION --------
    if len(amounts) > 0:
        predicted_expense = round(statistics.mean(amounts), 2)
    else:
        predicted_expense = 0

    # -------- AI BUDGET RECOMMENDATION --------
    recommended_budget = predicted_expense + 2000

    if expense > recommended_budget:
        budget_advice = "⚠️ You are spending above your recommended budget."

    elif expense > recommended_budget * 0.8:
        budget_advice = "📊 You are close to your budget limit."

    else:
        budget_advice = "✅ Your spending is under control."

    # -------- TOP CATEGORY --------
    top_category = conn.execute("""
        SELECT category,
               SUM(amount) as total
        FROM transactions
        WHERE type='expense'
        AND user_email=?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """, (user_email,)).fetchone()

    top_category_name = top_category[0] if top_category else "None"

    # -------- SMART INSIGHTS --------
    if expense > income:
        advice = "🚨 Overspending detected!"

    elif expense > income * 0.8:
        advice = "⚠️ High spending trend"

    elif income - expense > 3000:
        advice = "💰 Strong savings habit!"

    else:
        advice = "📊 Balanced financial behavior"

    # -------- STATIC BUDGET --------
    budget = 5000

    if expense > budget:
        alert = "⚠️ Budget Exceeded!"

    elif expense > budget * 0.8:
        alert = "⚡ Near Budget Limit"

    else:
        alert = "✅ Safe"

    # -------- PAYMENT ANALYTICS --------
    cash = sum(
        row["amount"]
        for row in data
        if row["payment_method"] == 'Cash'
    )

    upi = sum(
        row["amount"]
        for row in data
        if row["payment_method"] == 'UPI'
    )

    card = sum(
        row["amount"]
        for row in data
        if row["payment_method"] == 'Card'
    )

    net = sum(
        row["amount"]
        for row in data
        if row["payment_method"] == 'Net Banking'
    )

    razor = sum(
        row["amount"]
        for row in data
        if row["payment_method"] == 'Razorpay'
    )

    conn.close()

    return render_template(
        "index.html",
        data=data,
        income=income,
        expense=expense,
        budget=budget,
        alert=alert,
        cash=cash,
        upi=upi,
        card=card,
        net=net,
        razor=razor,
        top_category=top_category_name,
        advice=advice,
        months=months,
        amounts=amounts,
        predicted_expense=predicted_expense,
        recommended_budget=recommended_budget,
        budget_advice=budget_advice
    )


# ---------------- ADD TRANSACTION ----------------
@app.route('/add', methods=['POST'])
def add():

    if 'email' not in session:
        return redirect('/login')

    t_type = request.form['type']
    amount = float(request.form['amount'])
    category = request.form['category']
    payment_method = request.form['payment_method']
    user_email = session['email']

    # Razorpay Simulation
    if payment_method == "Razorpay":

        session['pending'] = {
            "type": t_type,
            "amount": amount,
            "category": category
        }

        return redirect('/razorpay')

    date = datetime.now().strftime("%Y-%m-%d")

    conn = get_db()

    conn.execute("""
        INSERT INTO transactions
        (type, amount, category, payment_method, date, user_email)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        t_type,
        amount,
        category,
        payment_method,
        date,
        user_email
    ))

    conn.commit()
    conn.close()

    return redirect('/')


# ---------------- RAZORPAY PAGE ----------------
@app.route('/razorpay')
def razorpay():

    if 'pending' not in session:
        return redirect('/')

    return render_template(
        "razorpay.html",
        data=session['pending']
    )


# ---------------- CONFIRM PAYMENT ----------------
@app.route('/confirm_payment')
def confirm_payment():

    if 'email' not in session:
        return redirect('/login')

    data = session.get('pending')

    if not data:
        return redirect('/')

    user_email = session['email']
    date = datetime.now().strftime("%Y-%m-%d")

    conn = get_db()

    conn.execute("""
        INSERT INTO transactions
        (type, amount, category, payment_method, date, user_email)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data['type'],
        data['amount'],
        data['category'],
        "Razorpay",
        date,
        user_email
    ))

    conn.commit()
    conn.close()

    session.pop('pending', None)

    return redirect('/')


# ---------------- DELETE ----------------
@app.route('/delete/<int:id>')
def delete(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM transactions WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        password = request.form['password']
        confirm = request.form['confirm_password']

        if password != confirm:
            return "Passwords do not match!"

        password = generate_password_hash(password)

        conn = get_db()

        conn.execute("""
            INSERT INTO users
            (full_name, email, phone, dob, password,
             country, state, city, pincode, role)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form['full_name'],
            request.form['email'],
            request.form['phone'],
            request.form['dob'],
            password,
            request.form['country'],
            request.form['state'],
            request.form['city'],
            request.form['pincode'],
            request.form['role']
        ))

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (request.form['email'],)
        ).fetchone()

        conn.close()

        if user and check_password_hash(
            user['password'],
            request.form['password']
        ):

            session['user'] = user['full_name']
            session['email'] = user['email']

            if user['role'] == 'admin':
                return redirect('/admin')

            return redirect('/')

        return "Invalid Login"

    return render_template("login.html")


# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():

    if 'user' not in session:
        return redirect('/login')

    conn = get_db()

    users = conn.execute(
        "SELECT * FROM users"
    ).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        users=users
    )


# ---------------- DOWNLOAD PDF ----------------
@app.route('/download')
def download():

    if 'email' not in session:
        return redirect('/login')

    conn = get_db()

    data = conn.execute("""
        SELECT type, amount, category, payment_method
        FROM transactions
        WHERE user_email=?
    """, (session['email'],)).fetchall()

    conn.close()

    file = "report.pdf"

    pdf = SimpleDocTemplate(file)

    table_data = [["Type", "Amount", "Category", "Payment"]]

    for row in data:
        table_data.append(list(row))

    table = Table(table_data)

    table.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white)
    ])

    pdf.build([table])

    return send_file(file, as_attachment=True)


# ---------------- AI CHATBOT ----------------
@app.route('/chatbot', methods=['POST'])
def chatbot():

    if 'email' not in session:
        return jsonify({
            "reply": "Please login first"
        })

    data = request.get_json()

    if not data:
        return jsonify({
            "reply": "No message received"
        })

    user_message = data.get('message', '').lower()

    conn = get_db()
    user_email = session['email']

    # -------- EXPENSE --------
    expense = conn.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE type='expense'
        AND user_email=?
    """, (user_email,)).fetchone()[0] or 0

    # -------- INCOME --------
    income = conn.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE type='income'
        AND user_email=?
    """, (user_email,)).fetchone()[0] or 0

    # -------- FOOD --------
    food = conn.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE category='Food'
        AND user_email=?
    """, (user_email,)).fetchone()[0] or 0

    # -------- TOP CATEGORY --------
    top = conn.execute("""
        SELECT category,
               SUM(amount) as total
        FROM transactions
        WHERE type='expense'
        AND user_email=?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """, (user_email,)).fetchone()

    conn.close()

    # -------- BOT LOGIC --------
    if (
        'spend' in user_message or
        'expense' in user_message or
        'spent' in user_message
    ):

        return jsonify({
            "reply": f"💸 Your total expense is ₹{expense}"
        })

    elif (
        'income' in user_message or
        'earn' in user_message
    ):

        return jsonify({
            "reply": f"💰 Your total income is ₹{income}"
        })

    elif 'food' in user_message:

        return jsonify({
            "reply": f"🍔 You spent ₹{food} on Food"
        })

    elif (
        'top category' in user_message or
        'highest expense category' in user_message or
        'most spending' in user_message
    ):

        if top:
            return jsonify({
                "reply": f"📊 Highest spending category is {top[0]}"
            })

        return jsonify({
            "reply": "No expense data found"
        })

    elif (
        'balance' in user_message or
        'remaining money' in user_message
    ):

        return jsonify({
            "reply": f"🏦 Current balance is ₹{income - expense}"
        })

    elif (
        'advice' in user_message or
        'suggestion' in user_message
    ):

        if expense > income:

            return jsonify({
                "reply": "⚠️ You are overspending."
            })

        return jsonify({
            "reply": "✅ Your finances look healthy."
        })

    elif (
        'prediction' in user_message or
        'predict' in user_message
    ):

        return jsonify({
            "reply": f"🤖 Predicted next month expense is ₹{round(expense * 1.1, 2)}"
        })

    else:

        return jsonify({
            "reply": "🤖 Sorry, I didn't understand."
        })


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)