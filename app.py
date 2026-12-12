from flask import Flask, jsonify, request, session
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

def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    conn = get_db()
    user = conn.execute(
        "SELECT id, name, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return user


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    conn = get_db()
    user = conn.execute(
        "SELECT id, name, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    if user is None:
        return jsonify({"error": "Invalid user"}), 400
    session["user_id"] = user["id"]
    return jsonify(dict(user))


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


@app.route("/api/me")
def me():
    user = current_user()
    if user is None:
        return jsonify({"error": "Not logged in"}), 401
    return jsonify(dict(user))


@app.route("/api/timesheets")
def list_timesheets():
    user = current_user()
    if user is None:
        return jsonify({"error": "Not logged in"}), 401

    query = """
        SELECT t.id, t.user_id, u.name, t.week_start,
               t.hours, t.status, t.comment
        FROM timesheets t
        JOIN users u ON u.id = t.user_id
    """
    conn = get_db()
    if user["role"] == "manager":
        rows = conn.execute(
            query + " ORDER BY t.week_start DESC, t.id DESC"
        ).fetchall()
    else:
        rows = conn.execute(
            query + " WHERE t.user_id = ? ORDER BY t.week_start DESC, t.id DESC",
            (user["id"],),
        ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# TEMPORARY: sirf browser mein test karne ke liye. HTML login page
# banne ke baad ise DELETE kar dena.
@app.route("/dev-login/<int:user_id>")
def dev_login(user_id):
    conn = get_db()
    user = conn.execute(
        "SELECT id, name, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    if user is None:
        return jsonify({"error": "Invalid user"}), 400
    session["user_id"] = user["id"]
    return jsonify(dict(user))
if __name__ == "__main__":
    app.run(debug=True)