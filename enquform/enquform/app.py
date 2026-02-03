"""
This script runs the application using a development server.
It contains the definition of routes and views for the application.
"""
import os
import sqlite3
import hashlib
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "os-prep-secret-key"

# Make the WSGI interface available at the top level so wfastcgi can get it.
wsgi_app = app.wsgi_app



def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_password(password, stored_hash):
    return hash_password(password) == stored_hash

DB_NAME = "site.db"
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    conn = get_db_connection()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()
#Now call the function once so the table is created:
init_db()
@app.route('/')
def home():
    return render_template("home.html")


@app.route('/enquiry', methods=['GET', 'POST'])
def enquiry():
        if request.method == 'POST':
            first_name = request.form.get('fname')
            last_name = request.form.get('lname')
            email= request.form.get('email')
            enquiry_text = request.form.get('message')
            phone_num = request.form.get('phone number')
            print(f"New Enquiry: {first_name} {last_name} {email} - {enquiry_text}")

            database_file = open("database.txt", "a")
            database_file.write(
                f"New Enquiry:\n"
                f"Name: {first_name} {last_name}\n"
                f"Email: {email}\n"
                f"Message: {enquiry_text}\n"
                f"Phone number: {phone_num}"
                f"----------------------------\n"
                )
            database_file.close()

            return redirect(url_for('thanks'))
    
        return render_template('enquiry.html')

"""
@app.route('/enquiry', methods=['GET', 'POST'])
def enquiry():
    if request.method == 'POST':
        # 1. Retrieve data from the form
        first_name = request.form.get('fname')
        last_name = request.form.get('lname')
        email = request.form.get('email')
        enquiry_text = request.form.get('enquiry')

        # 2. Define the absolute path to the database file
        # This prevents the file from being saved in the wrong folder
        basedir = os.path.abspath(os.path.dirname(__file__))
        file_path = os.path.join(basedir, "database.txt")

        # 3. Use 'with' to open and write to the file
        with open(file_path, "a") as database_file:
            entry = (
                f"New Enquiry:\n"
                f"Name: {first_name} {last_name}\n"
                f"Email: {email}\n"
                f"Message: {enquiry_text}\n"
                f"----------------------------\n"
            )
            database_file.write(entry)

        return redirect(url_for('thanks'))

    return render_template('enquiry.html')
"""
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("All fields are required.")
            return redirect(url_for("register"))
        password_hash = hash_password(password)
        try:
            conn = get_db_connection()
            conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",(username, password_hash))
            conn.commit()
            conn.close()
        except sqlite3.IntegrityError:
            flash("Username already exists. Choose another.")
            return redirect(url_for("register"))
            flash("Account created! Please log in.")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?",(username,)).fetchone()
        conn.close()
        if user and check_password(password, user["password_hash"]):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("Login successful.")
            return redirect(url_for("home")) # CHANGE if your homepage route is not called index
        flash("Invalid username or password.")
        return redirect(url_for("login"))
    return render_template("login.html")




@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("index")) # CHANGE if your homepage route is not called index
        

@app.route('/advice')
def adv():
    return render_template("advice.html")

@app.route('/thanks')
def thanks():
    return render_template("thanks.html")




if __name__ == '__main__':
    app.debug = True
    app.run()
