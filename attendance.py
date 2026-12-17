"""Attendance rules and statistics."""

import database
from sorting import merge_sort

STATUSES = ["Present", "Late", "Absent"]
LATE_LIMIT = 6        # every late after this number is counted separately
MIN_PERCENT = 70      # below this value the student gets a warning


def summarize(records):
    """Count statuses and attendance percent for a list of records."""
    summary = {"Present": 0, "Late": 0, "Absent": 0}
    for record in records:
        summary[record["status"]] += 1
    total = len(records)
    summary["total"] = total
    summary["extra_lates"] = max(0, summary["Late"] - LATE_LIMIT)
    if total == 0:
        summary["percent"] = None  # no lessons: we cannot divide by zero
    else:
        attended = summary["Present"] + summary["Late"]
        summary["percent"] = round(attended / total * 100, 1)
    return summary


def student_statistics(connection, group=None):
    """Return one summary for every student."""
    records_by_student = {}
    for record in database.get_records(connection, group):
        records_by_student.setdefault(record["student_id"], []).append(record)

    result = []
    for student in database.get_students(connection, group):
        row = summarize(records_by_student.get(student["id"], []))
        row["id"] = student["id"]
        row["name"] = student["name"]
        row["group_name"] = student["group_name"]
        result.append(row)
    return result


def rating(connection, group=None):
    """Return students with lessons, best attendance first."""
    rows = []
    for row in student_statistics(connection, group):
        if row["percent"] is not None:
            rows.append(row)
    return merge_sort(rows)


def search_students(students, text):
    """Linear search: find students whose name contains the text."""
    text = text.strip().lower()
    found = []
    if text == "":
        return found
    for student in students:
        if text in student["name"].lower():
            found.append(student)
    return found
