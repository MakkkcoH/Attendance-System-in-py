# Student Attendance Management System

Console program in Python 3 with an SQLite database.

## Features
- Ready student lists in 2 groups: Monday and Thursday
- Statuses: Present, Late, Absent
- Mark, view, edit and delete attendance
- Filters by group, date and status
- Search a student by part of the name
- Group statistics and warnings
- Rating sorted by our own Merge Sort
- Export to CSV

## How to run
No external libraries are needed.

    python main.py

The database `attendance.db` is created automatically.

Demo with fictional marks (does not change `attendance.db`):

    python demo_data.py
    python main.py demo.db

Tests:

    python -m unittest -v

On some computers use `python3` instead of `python`.

## Rules
- Attendance % = (Present + Late) / all lessons * 100
- Below 70% the program shows `LOW ATTENDANCE`
- Lates are counted. The program shows how many are over 6.
  It does not change any grade itself.
- A lesson cannot be marked twice. Use Edit to fix a mistake.

## Files
| File | What it does |
|---|---|
| main.py | Menu and user actions |
| database.py | SQLite queries |
| attendance.py | Counting, search, rating |
| sorting.py | Merge Sort |
| validation.py | Safe input |
| reports.py | Tables and CSV export |
| students_data.py | Student lists |
| demo_data.py | Fictional demo marks |
| test_attendance.py | Automated tests |

## Database
- `students`: id, name, group_name
- `attendance`: id, student_id, lesson_date, status

You can open the database with DB Browser for SQLite. Save or close
your changes there before marking attendance, or the file stays locked.

To change the student lists, edit `students_data.py` before the first
run. If the database already exists, removed names stay in it.

## Limitations
- One user at a time, no passwords
- No adding or removing students in the menu

## Use of AI
The code was generated with the help of Claude (Anthropic).
