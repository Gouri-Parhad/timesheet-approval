import os
import sqlite3
from datetime import datetime

from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = "dev-only-secret-key"  # sirf development ke liye
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "timesheet.db")


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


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


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/users")
def list_users():
    conn = get_db()
    rows = conn.execute("SELECT id, name, role FROM users").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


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


@app.route("/api/timesheets", methods=["POST"])
def submit_timesheet():
    user = current_user()
    if user is None:
        return jsonify({"error": "Not logged in"}), 401
    if user["role"] != "employee":
        return jsonify({"error": "Only employees can submit timesheets"}), 403

    data = request.get_json(silent=True) or {}
    week_start = data.get("week_start")
    hours = data.get("hours")

    # 1. Week date check
    if not week_start:
        return jsonify({"error": "Week start date is required"}), 400
    try:
        datetime.strptime(week_start, "%Y-%m-%d")
    except (ValueError, TypeError):
        return jsonify(
            {"error": "Week start must be a valid date (YYYY-MM-DD)"}
        ), 400

    # 2. Hours check
    try:
        if isinstance(hours, bool):
            raise ValueError
        hours = float(hours)
    except (ValueError, TypeError):
        return jsonify({"error": "Hours must be a number"}), 400
    if not (0 < hours <= 60):
        return jsonify(
            {"error": "Hours must be more than 0 and at most 60"}
        ), 400

    conn = get_db()

    # 3. Duplicate check
    existing = conn.execute(
        "SELECT id FROM timesheets WHERE user_id = ? AND week_start = ?",
        (user["id"], week_start),
    ).fetchone()
    if existing:
        conn.close()
        return jsonify(
            {"error": "You already submitted a timesheet for this week"}
        ), 409

    # 4. Save
    cur = conn.execute(
        "INSERT INTO timesheets (user_id, week_start, hours) VALUES (?, ?, ?)",
        (user["id"], week_start, hours),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return jsonify(
        {"id": new_id, "week_start": week_start, "hours": hours,
         "status": "Pending"}
    ), 201


def review_timesheet(timesheet_id, new_status):
    user = current_user()
    if user is None:
        return jsonify({"error": "Not logged in"}), 401
    if user["role"] != "manager":
        return jsonify(
            {"error": "Only managers can approve or reject timesheets"}
        ), 403

    data = request.get_json(silent=True) or {}
    comment = data.get("comment")
    if comment is not None:
        if not isinstance(comment, str):
            return jsonify({"error": "Comment must be text"}), 400
        comment = comment.strip() or None
        if comment and len(comment) > 200:
            return jsonify(
                {"error": "Comment must be 200 characters or less"}
            ), 400

    conn = get_db()
    ts = conn.execute(
        "SELECT id, status FROM timesheets WHERE id = ?", (timesheet_id,)
    ).fetchone()
    if ts is None:
        conn.close()
        return jsonify({"error": "Timesheet not found"}), 404
    if ts["status"] != "Pending":
        conn.close()
        return jsonify(
            {"error": "Only pending timesheets can be reviewed"}
        ), 409

    conn.execute(
        "UPDATE timesheets SET status = ?, comment = ? "
        "WHERE id = ? AND status = 'Pending'",
        (new_status, comment, timesheet_id),
    )
    conn.commit()
    conn.close()
    return jsonify(
        {"id": timesheet_id, "status": new_status, "comment": comment}
    )


@app.route("/api/timesheets/<int:timesheet_id>/approve", methods=["POST"])
def approve_timesheet(timesheet_id):
    return review_timesheet(timesheet_id, "Approved")


@app.route("/api/timesheets/<int:timesheet_id>/reject", methods=["POST"])
def reject_timesheet(timesheet_id):
    return review_timesheet(timesheet_id, "Rejected")


if __name__ == "__main__":
    app.run(debug=True)