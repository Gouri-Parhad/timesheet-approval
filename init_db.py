import sqlite3

conn = sqlite3.connect("timesheet.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('employee', 'manager'))
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS timesheets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    week_start TEXT NOT NULL,
    hours REAL NOT NULL CHECK (hours > 0 AND hours <= 60),
    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK (status IN ('Pending', 'Approved', 'Rejected')),
    comment TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE (user_id, week_start)
)
""")

# Seed data: sirf tab daalo jab users table khali ho
cur.execute("SELECT COUNT(*) FROM users")
if cur.fetchone()[0] == 0:
    users = [
        ("Meera Rao", "manager"),
        ("Arjun Mehta", "employee"),
        ("Sana Khan", "employee"),
        ("Rohan Patil", "employee"),
        ("Kavya Nair", "employee"),
    ]
    cur.executemany("INSERT INTO users (name, role) VALUES (?, ?)", users)

    timesheets = [
        (2, "2026-11-30", 40, "Approved", "Hours sahi hain"),
        (2, "2026-12-07", 38.5, "Pending", None),
        (3, "2026-12-07", 42, "Pending", None),
        (4, "2026-11-30", 45, "Rejected", "Overtime ki detail missing hai"),
        (5, "2026-12-07", 40, "Pending", None),
    ]
    cur.executemany(
        "INSERT INTO timesheets (user_id, week_start, hours, status, comment) "
        "VALUES (?, ?, ?, ?, ?)",
        timesheets,
    )
    print("Seed data added")
else:
    print("Seed data already present, skipping")

conn.commit()
conn.close()
print("Database ready")