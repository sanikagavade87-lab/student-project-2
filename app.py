import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "db.sqlite")


# ---------- Database helpers ----------
def get_db():
    """Open a connection for the current request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Delete the DB if it exists, then recreate it."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT,
            disease TEXT NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


# ---------- Routes ----------
@app.route("/")
def index():
    db = get_db()
    patients = db.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    return render_template("index.html", patients=patients)


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "").strip()
    gender = request.form.get("gender", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    disease = request.form.get("disease", "").strip()

    if not (name and age.isdigit() and gender and phone and disease):
        flash("Please fill in all required fields correctly.", "danger")
        return redirect(url_for("index"))

    db = get_db()
    db.execute(
        """
        INSERT INTO patients (name, age, gender, phone, address, disease)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (name, int(age), gender, phone, address, disease),
    )
    db.commit()
    flash(f"Patient '{name}' registered successfully.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    # use_reloader=False prevents init_db() from running twice in debug mode
    app.run(debug=True, use_reloader=False)