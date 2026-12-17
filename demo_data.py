"""Create demo.db with FICTIONAL marks for screenshots and the demo."""

import os
import random

import database

DEMO_PATH = os.path.join(database.FOLDER, "demo.db")
DATES = [f"2026-11-{day:02d}" for day in (2, 4, 9, 11, 16, 18, 23, 25, 30)]


def main():
    """Fill a separate database. attendance.db is not changed."""
    if os.path.exists(DEMO_PATH):
        os.remove(DEMO_PATH)
    connection = database.connect(DEMO_PATH)
    random.seed(1)  # the same demo data every time
    students = database.get_students(connection)
    for lesson_date in DATES:
        marks = {}
        for student in students:
            marks[student["id"]] = random.choices(
                ["Present", "Late", "Absent"], weights=[75, 15, 10])[0]
        marks[students[0]["id"]] = "Late"  # shows the "over 6 lates" case
        database.save_lesson(connection, lesson_date, marks)
    connection.close()
    print("demo.db is ready. Run: python main.py demo.db")


if __name__ == "__main__":
    main()
