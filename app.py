from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "dev-only-secret-key"
DB = "timesheet.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@app.route("/")
def home():
    return "Timesheet Approval app is running"


@app.route("/api/users")
def list_users():
    conn = get_db()
    rows = conn.execute("SELECT id, name, role FROM users").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    app.run(debug=True)