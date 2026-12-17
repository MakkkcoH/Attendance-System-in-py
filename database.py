"""All work with the SQLite database is in this module."""

import os
import sqlite3

from students_data import GROUPS

FOLDER = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(FOLDER, "attendance.db")


def connect(path=DEFAULT_PATH):
    """Open the database, create tables and load the student lists."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row  # read columns by name
    connection.execute("PRAGMA foreign_keys = ON")
    create_tables(connection)
    load_students(connection, GROUPS)
    return connection


def create_tables(connection):
    """Create the two tables if they do not exist yet."""
    with connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                group_name TEXT NOT NULL,
                UNIQUE (name, group_name)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY,
                student_id INTEGER NOT NULL REFERENCES students (id),
                lesson_date TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('Present', 'Late', 'Absent')),
                UNIQUE (student_id, lesson_date)
            )
        """)


def load_students(connection, groups):
    """Add the ready-made students. Existing students are skipped."""
    with connection:
        for group_name, names in groups.items():
            for name in names:
                connection.execute(
                    "INSERT OR IGNORE INTO students (name, group_name) "
                    "VALUES (?, ?)",
                    (name, group_name),
                )


def get_groups(connection):
    """Return the list of group names."""
    rows = connection.execute(
        "SELECT DISTINCT group_name FROM students ORDER BY group_name"
    )
    return [row["group_name"] for row in rows]


def get_students(connection, group=None):
    """Return students of one group, or all students."""
    query = "SELECT id, name, group_name FROM students"
    values = []
    if group:
        query += " WHERE group_name = ?"
        values.append(group)
    query += " ORDER BY group_name, name"
    return connection.execute(query, values).fetchall()


def lesson_exists(connection, group, lesson_date):
    """Check whether this group is already marked on this date."""
    return len(get_records(connection, group, lesson_date)) > 0


def save_lesson(connection, lesson_date, marks):
    """Save marks {student_id: status}. All are saved or none."""
    with connection:
        for student_id, status in marks.items():
            connection.execute(
                "INSERT INTO attendance (student_id, lesson_date, status) "
                "VALUES (?, ?, ?)",
                (student_id, lesson_date, status),
            )


def get_records(connection, group=None, lesson_date=None,
                status=None, student_id=None):
    """Return attendance records. Every filter is optional."""
    query = (
        "SELECT students.id AS student_id, name, group_name, "
        "lesson_date, status "
        "FROM attendance "
        "JOIN students ON students.id = attendance.student_id "
        "WHERE 1 = 1"
    )
    values = []
    filters = [
        ("group_name", group),
        ("lesson_date", lesson_date),
        ("status", status),
        ("students.id", student_id),
    ]
    for column, value in filters:
        if value is not None:
            query += f" AND {column} = ?"
            values.append(value)
    query += " ORDER BY lesson_date, group_name, name"
    return connection.execute(query, values).fetchall()


def update_status(connection, student_id, lesson_date, status):
    """Change one mark. Return True if the mark was found."""
    with connection:
        cursor = connection.execute(
            "UPDATE attendance SET status = ? "
            "WHERE student_id = ? AND lesson_date = ?",
            (status, student_id, lesson_date),
        )
    return cursor.rowcount == 1


def delete_lesson(connection, group, lesson_date):
    """Delete all marks of a group on a date. Return how many."""
    with connection:
        cursor = connection.execute(
            "DELETE FROM attendance WHERE lesson_date = ? AND student_id IN "
            "(SELECT id FROM students WHERE group_name = ?)",
            (lesson_date, group),
        )
    return cursor.rowcount
