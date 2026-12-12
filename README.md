# Timesheet Approval


Ek fictional company ke liye timesheet approval prototype.
Employee weekly hours submit karta hai, manager approve ya reject karta hai.
Saara data fake hai, koi real credential ya personal data nahi.

## Tech stack
Flask (Python), SQLite, HTML/CSS/JavaScript

## Setup
1. Repo clone karo aur folder mein jao
2. Virtual environment banao: python -m venv venv
3. Activate karo (Windows): venv\Scripts\activate
4. Install: pip install flask
5. Database banao aur fake data daalo: python init_db.py
6. App chalao: python app.py
7. Browser mein kholo: http://127.0.0.1:5000

## Fake users
Manager: Meera Rao
Employees: Arjun Mehta, Sana Khan, Rohan Patil, Kavya Nair
(Login screen par dropdown se chuno, password nahi hai)

## Features
- Employee: weekly hours submit, apni timesheets ki list
- Manager: sabki timesheets, comment ke saath approve/reject
- Validation frontend aur backend dono mein
- Role-based access (employee approve nahi kar sakta)
- Data SQLite mein save, refresh par bana rehta hai
- Empty state: "No timesheets yet"

## API
POST /api/login, POST /api/logout, GET /api/me, GET /api/users
GET /api/timesheets, POST /api/timesheets
POST /api/timesheets/<id>/approve, POST /api/timesheets/<id>/reject

## Demo flow
1. Arjun chuno, hours submit karo, status Pending dikhega
2. Logout karke Meera chuno, comment ke saath approve ya reject karo
3. Wapas Arjun se dekho, status badla hua dikhega