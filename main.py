"""Attendance Management System: run this file."""

import sqlite3
import sys

import attendance
import database
import reports
import validation

MENU = """
=== ATTENDANCE SYSTEM ===
1. Mark attendance
2. View records (filters)
3. Edit one mark
4. Delete a lesson
5. Search student
6. Group statistics
7. Attendance rating
8. Export to CSV
0. Exit"""

ALL = "All"


def choose_group(connection, allow_all=False):
    """Let the user pick a group."""
    options = database.get_groups(connection)
    if allow_all:
        options = [ALL] + options
    return validation.ask_choice("Choose a group", options)


def choose_student(connection):
    """Find a student by a part of the name."""
    text = input("Student name or part of it: ")
    students = database.get_students(connection)
    found = attendance.search_students(students, text)
    if not found:
        print("Student not found.")
        return None
    labels = [f"{s['name']} ({s['group_name']})" for s in found]
    label = validation.ask_choice("Found", labels)
    if label is None:
        return None
    return found[labels.index(label)]


def mark_attendance(connection):
    """Mark every student of a group for one date."""
    group = choose_group(connection)
    if group is None:
        return
    lesson_date = validation.ask_date()
    if lesson_date is None:
        return
    if database.lesson_exists(connection, group, lesson_date):
        print("This lesson is already marked. Use 'Edit one mark'.")
        return

    print("p = present, l = late, a = absent, q = cancel")
    marks = {}
    for student in database.get_students(connection, group):
        status = validation.ask_status(f"  {student['name']}: ")
        if status is None:
            print("Cancelled. Nothing was saved.")
            return
        marks[student["id"]] = status
    database.save_lesson(connection, lesson_date, marks)
    print(f"Saved {len(marks)} marks for {group}, {lesson_date}.")


def view_records(connection):
    """Show records filtered by group, date and status."""
    group = choose_group(connection, allow_all=True)
    if group is None:
        return
    text = input("Date YYYY-MM-DD (Enter = all dates): ")
    lesson_date = None
    if text.strip():
        try:
            lesson_date = validation.parse_date(text)
        except ValueError:
            print("Wrong date.")
            return
    status = validation.ask_choice("Status", [ALL] + attendance.STATUSES)
    if status is None:
        return
    records = database.get_records(
        connection,
        group=None if group == ALL else group,
        lesson_date=lesson_date,
        status=None if status == ALL else status,
    )
    reports.print_records(records)


def edit_mark(connection):
    """Change the status of one student on one date."""
    student = choose_student(connection)
    if student is None:
        return
    lesson_date = validation.ask_date()
    if lesson_date is None:
        return
    records = database.get_records(
        connection, lesson_date=lesson_date, student_id=student["id"])
    if not records:
        print("There is no mark on this date.")
        return
    print(f"Current status: {records[0]['status']}")
    status = validation.ask_status("New status (p/l/a, q = back): ")
    if status is None:
        return
    database.update_status(connection, student["id"], lesson_date, status)
    print("Mark updated.")


def delete_lesson(connection):
    """Delete a wrong lesson after confirmation."""
    group = choose_group(connection)
    if group is None:
        return
    lesson_date = validation.ask_date()
    if lesson_date is None:
        return
    if not database.lesson_exists(connection, group, lesson_date):
        print("No lesson on this date.")
        return
    answer = input(f"Delete {group}, {lesson_date}? (yes/no): ")
    if answer.strip().lower() != "yes":
        print("Nothing was deleted.")
        return
    count = database.delete_lesson(connection, group, lesson_date)
    print(f"Deleted {count} marks.")


def search_student(connection):
    """Show one student's statistics and history."""
    student = choose_student(connection)
    if student is None:
        return
    rows = attendance.student_statistics(connection, student["group_name"])
    reports.print_statistics(
        [row for row in rows if row["id"] == student["id"]])
    reports.print_records(
        database.get_records(connection, student_id=student["id"]))


def select_rows(connection, function):
    """Ask for a group and return rows made by the given function."""
    group = choose_group(connection, allow_all=True)
    if group is None:
        return None
    return function(connection, None if group == ALL else group)


def group_statistics(connection):
    """Show statistics of a group."""
    rows = select_rows(connection, attendance.student_statistics)
    if rows is not None:
        reports.print_statistics(rows)


def show_rating(connection):
    """Show students from the best attendance to the worst."""
    rows = select_rows(connection, attendance.rating)
    if rows is not None:
        reports.print_statistics(rows)


def export_report(connection):
    """Save statistics to report.csv."""
    rows = select_rows(connection, attendance.student_statistics)
    if rows is None:
        return
    try:
        reports.export_csv(rows)
    except OSError:
        print("Cannot write report.csv. Close it in Excel and try again.")
        return
    print(f"Saved: {reports.REPORT_PATH}")


ACTIONS = {
    1: mark_attendance,
    2: view_records,
    3: edit_mark,
    4: delete_lesson,
    5: search_student,
    6: group_statistics,
    7: show_rating,
    8: export_report,
}


def run_menu(connection):
    """Show the menu until the user chooses Exit."""
    while True:
        print(MENU)
        choice = validation.ask_number("Choose: ", 0, len(ACTIONS))
        if choice is None or choice == 0:
            return
        try:
            ACTIONS[choice](connection)
        except sqlite3.Error as error:
            print(f"Database error: {error}")


def main():
    """Open the database and start the menu."""
    path = sys.argv[1] if len(sys.argv) > 1 else database.DEFAULT_PATH
    try:
        connection = database.connect(path)
    except sqlite3.Error as error:
        print(f"Cannot open the database {path}: {error}")
        return
    try:
        run_menu(connection)
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        connection.close()
    print("Goodbye!")


if __name__ == "__main__":
    main()
