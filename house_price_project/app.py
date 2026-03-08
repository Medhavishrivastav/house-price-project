import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from model import predict_price, get_accuracy

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Create database
def init_db():
    conn = sqlite3.connect('database.db')

    conn.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT,
                 password TEXT)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS admin
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT,
                 password TEXT)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS predictions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 bhk INTEGER,
                 furnishing INTEGER,
                 sqft INTEGER,
                 oldyears INTEGER,
                 floor INTEGER,
                 price REAL)''')

    conn.close()

init_db()
def create_admin():
    conn = sqlite3.connect('database.db')
    
    admin = conn.execute("SELECT * FROM admin WHERE username='admin'").fetchone()
    
    if not admin:
        conn.execute("INSERT INTO admin (username,password) VALUES ('admin','admin123')")
        conn.commit()

    conn.close()

create_admin()

@app.route('/admin', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        admin = conn.execute("SELECT * FROM admin WHERE username=? AND password=?",
                             (username,password)).fetchone()
        conn.close()

        if admin:
            session['admin'] = username
            return redirect(url_for('admin_dashboard'))
        else:
            return "Invalid Admin Login"

    return render_template("admin_login.html")

@app.route('/admin_dashboard')
def admin_dashboard():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect('database.db')

    users = conn.execute("SELECT * FROM users").fetchall()

    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    total_predictions = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]

    conn.close()

    return render_template("admin_dashboard.html",
                           users=users,
                           total_users=total_users,
                           total_predictions=total_predictions)

@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):

    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin_dashboard'))        

@app.route('/')
def home():
    return render_template("home.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO users (username,password) VALUES (?,?)",
                     (username,password))
        conn.commit()
        conn.close()

        return redirect(url_for('login'))
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?",
                            (username,password)).fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect(url_for('predict'))
        else:
            return "Invalid Credentials"

    return render_template("login.html")

@app.route('/predict')
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template("predict.html")

@app.route('/result', methods=['POST'])
def result():
    location = request.form['location']
    bhk = float(request.form['bhk'])
    furnishing = float(request.form['furnishing'])
    sqft = float(request.form['sqft'])
    oldyears = float(request.form['oldyears'])
    floor = float(request.form['floor'])

    prediction = predict_price(bhk, furnishing, sqft, oldyears, floor, location)
    accuracy = get_accuracy()

    conn = sqlite3.connect('database.db')

    conn.execute("INSERT INTO predictions (bhk,furnishing,sqft,oldyears,floor,price) VALUES (?,?,?,?,?,?)",
                 (bhk,furnishing,sqft,oldyears,floor,prediction))

    conn.commit()
    conn.close()

    return render_template("result.html", prediction=prediction, accuracy=accuracy, location=location)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))

@app.route('/history')
def history():

    conn = sqlite3.connect('database.db')
    data = conn.execute("SELECT * FROM predictions").fetchall()
    conn.close()

    return render_template("history.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)