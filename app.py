from flask import Flask, render_template, request, redirect, url_for, session
from database import init_db
init_db()
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Global dictionary to temporarily store users
users = {}

@app.route("/")
def home():
    return render_template("index.html")
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('loan.db')
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials. <a href='/login'>Try again</a>"

    return render_template('login.html')
import sqlite3  # Add at the top if not already
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('loan.db')
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
        except sqlite3.IntegrityError:
            return "Username already exists! Try another."
        finally:
            conn.close()

        return redirect('/login')

    return render_template('signup.html')
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    loans = session.get("loans", {}).get(username, [])
    repayments = session.get("repayments", {}).get(username, [])

    total_loan = sum(loan["amount"] for loan in loans)
    total_repaid = sum(repayment["amount"] for repayment in repayments)
    outstanding = total_loan - total_repaid

    return render_template('dashboard.html', username=username,
                           total_loan=total_loan, total_repaid=total_repaid,
                           outstanding=outstanding)
import sqlite3
@app.route("/apply_loan", methods=["GET", "POST"])
def apply_loan():
    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        amount = float(request.form["amount"])
        purpose = request.form["purpose"]

        # Store loan per user in session
        username = session["username"]
        user_loans = session.get("loans", {})
        if username not in user_loans:
            user_loans[username] = []

        loan_entry = {
            "name": name,
            "amount": amount,
            "purpose": purpose
        }
        user_loans[username].append(loan_entry)
        session["loans"] = user_loans

        # 🔔 Check for high loan amount
        if amount > 100000:
            alert_message = "⚠️ Alert: Your loan amount exceeds ₹1,00,000!"
        else:
            alert_message = None

        return render_template("apply_loan.html", alert=alert_message)

    return render_template("apply_loan.html")
@app.route("/repayment", methods=["GET", "POST"])
def repayment():
    if "username" not in session:
        return redirect(url_for("login"))

    message = None
    if request.method == "POST":
        amount = float(request.form["amount"])
        username = session["username"]

        repayments = session.get("repayments", {})
        if username not in repayments:
            repayments[username] = []

        repayments[username].append({"amount": amount})
        session["repayments"] = repayments

        message = "Repayment recorded successfully."

    return render_template("repayment.html", message=message)

@app.route("/repayment_history")
def repayment_history():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    repayments = session.get("repayments", {}).get(username, [])

    return render_template("repayment_history.html", repayments=repayments)

@app.route("/balance")
def balance():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    loans = session.get("loans", {}).get(username, [])
    repayments = session.get("repayments", {}).get(username, [])

    total_loan = sum(l["amount"] for l in loans)
    total_repaid = sum(r["amount"] for r in repayments)
    outstanding = total_loan - total_repaid

    return render_template("balance.html", total_loan=total_loan, total_repaid=total_repaid, outstanding=outstanding)
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))
@app.route("/loan_history")
def loan_history():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    loans = session.get("loans", {}).get(username, [])

    return render_template("loan_history.html", loans=loans)


if __name__ == "__main__":
    app.run(debug=True)
