from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secretkey"

# สร้างฐานข้อมูล
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                password TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                amount REAL,
                date TEXT)""")

    conn.commit()
    conn.close()

init_db()

# หน้าแรก
@app.route("/")
def home():
    return redirect("/login")

# สมัครสมาชิก
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password) VALUES (?,?)",
                  (username, password))
        conn.commit()
        conn.close()
        return redirect("/login")
    return render_template("register.html")

# ล็อกอิน
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")

    return render_template("login.html")

# หน้า dashboard
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    if request.method == "POST":
        type = request.form["type"]
        amount = request.form["amount"]
        date = request.form["date"]

        c.execute("INSERT INTO transactions (user_id,type,amount,date) VALUES (?,?,?,?)",
                  (session["user_id"], type, amount, date))
        conn.commit()

    c.execute("SELECT type, amount, date FROM transactions WHERE user_id=?",
              (session["user_id"],))
    data = c.fetchall()

    income = sum(float(d[1]) for d in data if d[0] == "income")
    expense = sum(float(d[1]) for d in data if d[0] == "expense")

    conn.close()

    return render_template("dashboard.html",
                           data=data,
                           income=income,
                           expense=expense,
                           balance=income-expense)

# ออกจากระบบ
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)