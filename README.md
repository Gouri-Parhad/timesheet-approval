# Timesheet Approval Prototype

A small full-stack prototype for a fictional client. Employees submit weekly hours and a manager approves or rejects them. All data is synthetic; no real company integration, credentials or personal data are used.

**Live demo:** https://catlover.pythonanywhere.com

Built for Fullstack Development, Assessment FS-006 (individual assignment).

## Tech stack

- Backend: Flask (Python)
- Database: SQLite
- Frontend: HTML, CSS and JavaScript (single page, served by Flask)
- Version control: Git and GitHub

## Features

- Employee submits weekly hours (week start date and hours) and sees only their own timesheets
- Manager sees all timesheets and approves or rejects Pending ones, with an optional comment
- Status flow: Pending, then Approved or Rejected (reviewed timesheets are locked)
- Validation on both sides: in the browser and again in the API
- Role-based access: only managers can approve or reject, only employees can submit
- Records persist in SQLite, so a refresh or server restart keeps the data
- Empty state: "No timesheets yet" when there are no records

## Validation rules

- Week start date is required and must be a valid date (YYYY-MM-DD)
- Hours must be a number, more than 0 and at most 60
- One timesheet per employee per week (duplicate weeks are rejected)
- Comment is optional, up to 200 characters
- Only managers can review, and only Pending timesheets can be reviewed

## Database

Two tables linked by a foreign key (`timesheets.user_id` references `users.id`).

| Table | Fields |
|---|---|
| users | id, name, role (employee or manager) |
| timesheets | id, user_id, week_start, hours, status, comment |

Database constraints also enforce the hours range, the three allowed statuses and one timesheet per user per week.

## Fake users

| Role | Name |
|---|---|
| Manager | Meera Rao |
| Employee | Arjun Mehta, Sana Khan, Rohan Patil, Kavya Nair |

There are no passwords. Choose a user from the dropdown on the first screen.

## Run locally

1. Clone the repository and open the folder
2. Create and activate a virtual environment (Windows):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install Flask:
   ```
   pip install flask
   ```
4. Create the database and fake records:
   ```
   python init_db.py
   ```
5. Start the app:
   ```
   python app.py
   ```
6. Open http://127.0.0.1:5000

Running `init_db.py` again is safe; it does not duplicate the seed data.

## Demo flow

1. Choose **Arjun Mehta** and submit hours for a week. The status shows Pending.
2. Try invalid input (empty form, hours 100, same week again) and see the errors.
3. Logout and choose **Meera Rao**. Approve or reject a Pending timesheet with a comment.
4. Logout and choose Arjun again to see the updated status.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/users | List users (for the login dropdown) |
| POST | /api/login | Start a session with a user id |
| POST | /api/logout | End the session |
| GET | /api/me | Current user |
| GET | /api/timesheets | Employee: own timesheets. Manager: all |
| POST | /api/timesheets | Submit a timesheet (employee only) |
| POST | /api/timesheets/<id>/approve | Approve a Pending timesheet (manager only) |
| POST | /api/timesheets/<id>/reject | Reject a Pending timesheet (manager only) |

## Project structure

```
app.py              Flask app and API routes
init_db.py          Creates tables and seeds fake records
templates/
  index.html        Frontend (login, employee and manager screens)
notes.md            Implementation notes
```

## Limitations

- Login is a dropdown of fake users, with no passwords (prototype only)
- The Flask secret key is for development only
- The reviewing manager's name is not stored