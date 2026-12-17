"""Automated tests. Run: python -m unittest -v"""

import os
import sqlite3
import tempfile
import unittest
from datetime import date

import attendance
import database
import reports
import validation
from sorting import merge_sort


def make_records(present=0, late=0, absent=0):
    """Make a simple list of records for tests."""
    statuses = ["Present"] * present + ["Late"] * late + ["Absent"] * absent
    return [{"status": status} for status in statuses]


class RuleTests(unittest.TestCase):
    """Tests for counting, search, sorting and dates."""

    def test_no_lessons_gives_no_percent(self):
        self.assertIsNone(attendance.summarize([])["percent"])

    def test_late_counts_as_attended(self):
        summary = attendance.summarize(make_records(6, 3, 1))
        self.assertEqual(summary["percent"], 90.0)
        self.assertEqual(summary["Late"], 3)

    def test_six_lates_are_inside_limit(self):
        summary = attendance.summarize(make_records(late=6))
        self.assertEqual(summary["extra_lates"], 0)

    def test_eighth_late_gives_two_extra(self):
        summary = attendance.summarize(make_records(late=8))
        self.assertEqual(summary["extra_lates"], 2)

    def test_search_ignores_case(self):
        students = [{"name": "Sara K."}, {"name": "Dana M."}]
        found = attendance.search_students(students, "  saRa ")
        self.assertEqual(found, [{"name": "Sara K."}])

    def test_empty_search_finds_nothing(self):
        students = [{"name": "Sara K."}]
        self.assertEqual(attendance.search_students(students, " "), [])

    def test_merge_sort_order(self):
        rows = [
            {"percent": 50, "Late": 0},
            {"percent": 100, "Late": 2},
            {"percent": 100, "Late": 0},
        ]
        result = merge_sort(rows)
        self.assertEqual(result, [rows[2], rows[1], rows[0]])
        self.assertEqual(rows[0]["percent"], 50)  # source is not changed

    def test_merge_sort_empty_list(self):
        self.assertEqual(merge_sort([]), [])

    def test_date_rules(self):
        today = date(2026, 12, 16)
        self.assertEqual(validation.parse_date("", today), "2026-12-16")
        for wrong in ["abc", "2026-02-30", "2026-12-17"]:
            with self.assertRaises(ValueError):
                validation.parse_date(wrong, today)


class DatabaseTests(unittest.TestCase):
    """Tests with a temporary database in memory."""

    def setUp(self):
        self.connection = database.connect(":memory:")
        first = database.get_students(self.connection, "Monday")[0]
        self.student_id = first["id"]
        database.save_lesson(
            self.connection, "2026-12-01", {self.student_id: "Present"})

    def tearDown(self):
        self.connection.close()

    def test_students_are_not_duplicated(self):
        database.load_students(
            self.connection, {"Monday": ["Saparbek Matayev"]})
        self.assertEqual(len(database.get_students(self.connection)), 10)

    def test_same_mark_cannot_be_saved_twice(self):
        with self.assertRaises(sqlite3.IntegrityError):
            database.save_lesson(
                self.connection, "2026-12-01", {self.student_id: "Late"})

    def test_failed_lesson_saves_nothing(self):
        marks = {self.student_id: "Late", self.student_id + 1: "Sleeping"}
        with self.assertRaises(sqlite3.IntegrityError):
            database.save_lesson(self.connection, "2026-12-02", marks)
        records = database.get_records(
            self.connection, lesson_date="2026-12-02")
        self.assertEqual(records, [])

    def test_edit_mark(self):
        changed = database.update_status(
            self.connection, self.student_id, "2026-12-01", "Late")
        records = database.get_records(self.connection, status="Late")
        self.assertTrue(changed)
        self.assertEqual(len(records), 1)

    def test_delete_lesson(self):
        count = database.delete_lesson(
            self.connection, "Monday", "2026-12-01")
        self.assertEqual(count, 1)
        self.assertFalse(database.lesson_exists(
            self.connection, "Monday", "2026-12-01"))

    def test_rating_skips_students_without_lessons(self):
        self.assertEqual(len(attendance.rating(self.connection)), 1)

    def test_export_csv(self):
        rows = attendance.student_statistics(self.connection, "Monday")
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.csv")
            reports.export_csv(rows, path)
            with open(path, encoding="utf-8-sig") as file:
                self.assertEqual(len(file.readlines()), 6)


if __name__ == "__main__":
    unittest.main()
