# Timesheet Approval: Implementation Notes

## 1. Problem and scope

A fictional client needs a standalone timesheet approval prototype for a simulated environment. Employees submit weekly hours and a manager approves or rejects them. No real company integration is required, and all data is synthetic.

## 2. Approach

I built a narrow end-to-end application: a usable screen, one core business operation (submit, then approve or reject), and persistent records.

- Backend: Flask (Python) exposing a JSON API
- Database: SQLite (`timesheet.db`), created by `init_db.py`
- Frontend: a single HTML page with CSS and JavaScript, served by Flask
- Tools: VS Code, Git and GitHub, PythonAnywhere for hosting

The work followed the three-day plan: Day 1 for the user journey, data fields and seed data; Day 2 for the API, UI and persistence; Day 3 for testing, fixes, documentation and deployment.

## 3. Roles and user journey

**Employee**
1. Selects a user from the dropdown on the first screen
2. Enters a week start date and hours, then submits
3. The timesheet is saved with status Pending
4. Sees only their own timesheets and their statuses

**Manager**
1. Selects the manager user
2. Sees all timesheets
3. Approves or rejects a Pending timesheet, with an optional comment
4. The status changes to Approved or Rejected and the row is locked

## 4. Data model

Two tables linked by a foreign key (`timesheets.user_id` references `users.id`).

| Table | Fields |
|---|---|
| users | id, name, role (employee or manager) |
| timesheets | id, user_id, week_start, hours, status, comment |

Database constraints add a second layer of safety: hours must be more than 0 and at most 60, status must be Pending, Approved or Rejected (default Pending), and each user can have only one timesheet per week.

## 5. Validation

Validation runs in the browser and again in the API, because the API can be called directly without the form.

- Week start date is required and must be a valid date (YYYY-MM-DD)
- Hours must be a number, more than 0 and at most 60
- Duplicate week for the same employee is rejected (409)
- Comment is optional and limited to 200 characters
- Only managers can approve or reject (403 otherwise)
- Only Pending timesheets can be reviewed (409 otherwise)
- Requests without a session return 401

## 6. API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/users | List users for the login dropdown |
| POST | /api/login | Start a session with a user id |
| POST | /api/logout | End the session |
| GET | /api/me | Current user |
| GET | /api/timesheets | Employee: own rows. Manager: all rows |
| POST | /api/timesheets | Submit a timesheet (employee only) |
| POST | /api/timesheets/<id>/approve | Approve (manager only) |
| POST | /api/timesheets/<id>/reject | Reject (manager only) |

All SQL uses parameter placeholders (`?`) instead of string concatenation, and the frontend inserts data as text, not HTML.

## 7. Key features

- Complete workflow from UI to storage
- Role-based access with a server-side session
- Validation on both sides
- Persistent records: a page refresh or server restart keeps the data
- Empty state ("No timesheets yet")
- Idempotent seed script (running `init_db.py` twice does not duplicate data)
- Live deployment on PythonAnywhere

## 8. Fake data

Manager: Meera Rao. Employees: Arjun Mehta, Sana Khan, Rohan Patil, Kavya Nair. The seed data contains 5 sample timesheets (3 Pending, 1 Approved, 1 Rejected). There are no real credentials or personal data in the repository.

## 9. Testing

- Empty form, hours of 0, negative hours, hours above 60 and non-numeric hours are rejected in the UI
- The same invalid inputs sent directly to the API are also rejected
- A duplicate week for the same employee is rejected
- An employee calling the approve endpoint receives 403
- Approved and Rejected timesheets cannot be reviewed again
- Employees see only their own rows; the manager sees all rows
- Records survive a page refresh and a server restart
- The empty state appears when there are no timesheets

## 10. Setup and deployment

Run locally: create a virtual environment, `pip install flask`, run `python init_db.py`, then `python app.py` and open http://127.0.0.1:5000. Full steps are in `README.md`.

Live demo: https://catlover.pythonanywhere.com (Flask app on PythonAnywhere using the same SQLite database approach).

## 11. Limitations

- Login is a dropdown of fake users with no passwords (acceptable for this prototype)
- The Flask secret key is for development only
- The reviewing manager's name is not stored
- SQLite suits a prototype; a larger system would need a server database