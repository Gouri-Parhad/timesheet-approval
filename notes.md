# Timesheet Approval: Implementation Notes

## 1. Problem
Ek fictional company ke liye weekly timesheet approval prototype.
Employee hours submit karta hai, manager approve ya reject karta hai.

## 2. Roles
- Employee: apni timesheet submit karta hai aur sirf apni list dekhta hai
- Manager: sabki timesheets dekhta hai, approve ya reject karta hai

## 3. User Journey
Employee:
1. Employee select/login karta hai
2. Week ki date aur hours bharta hai
3. Submit dabata hai, status "Pending" ban jata hai
4. Apni list mein status dekhta hai

Manager:
1. Manager select/login karta hai
2. Pending timesheets ki list dekhta hai
3. Approve ya Reject dabata hai (comment optional)
4. Status "Approved" ya "Rejected" ho jata hai

## 4. Data Fields
Table users: id, name, role
Table timesheets: id, user_id, week_start, hours, status, comment

## 5. Validation Rules
- week_start zaroori hai
- hours number ho, 0 se zyada aur 60 ya usse kam(weekly limit)
- ek employee ek week ke liye sirf ek timesheet de sakta hai
- sirf manager approve/reject kar sakta hai
- sirf Pending timesheet hi approve/reject ho sakti hai
(Ye checks frontend aur backend dono mein honge)

## 6. API List
- GET  /timesheets          -> list dekhna
- POST /timesheets          -> naya timesheet submit karna
- POST /timesheets/<id>/approve -> approve karna
- POST /timesheets/<id>/reject  -> reject karna

## 7. Fake Seed Data
Manager: Meera Rao
Employees: Arjun Mehta, Sana Khan, Rohan Patil, Kavya Nair
Sample timesheets: 5 records (3 Pending, 1 Approved, 1 Rejected)
Setup: python init_db.py se tables aur fake data ban jata hai

## 8. Tools
Flask, SQLite, HTML/CSS/JS, Git, VS Code