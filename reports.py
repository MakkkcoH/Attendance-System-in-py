"""Printing tables and exporting them to CSV."""

import csv
import os

from attendance import LATE_LIMIT, MIN_PERCENT

FOLDER = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(FOLDER, "report.csv")


def format_percent(percent):
    """Return the percent as text."""
    if percent is None:
        return "No data"
    return f"{percent}%"


def warning_text(row):
    """Return warnings for one student."""
    warnings = []
    if row["percent"] is not None and row["percent"] < MIN_PERCENT:
        warnings.append("LOW ATTENDANCE")
    if row["extra_lates"] > 0:
        warnings.append(f"{row['extra_lates']} late(s) over {LATE_LIMIT}")
    return ", ".join(warnings)


def print_statistics(rows):
    """Print a table with one student per line."""
    if not rows:
        print("No data.")
        return
    print(f"\n{'#':<4}{'Name':<20}{'Group':<9}{'Pres':>5}{'Late':>5}"
          f"{'Abs':>5}{'Attend':>9}  Warning")
    for number, row in enumerate(rows, start=1):
        print(f"{number:<4}{row['name']:<20}{row['group_name']:<9}"
              f"{row['Present']:>5}{row['Late']:>5}{row['Absent']:>5}"
              f"{format_percent(row['percent']):>9}  {warning_text(row)}")


def print_records(records):
    """Print attendance records."""
    if not records:
        print("No records found.")
        return
    print(f"\n{'Date':<12}{'Group':<9}{'Name':<20}Status")
    for record in records:
        print(f"{record['lesson_date']:<12}{record['group_name']:<9}"
              f"{record['name']:<20}{record['status']}")
    print(f"Total records: {len(records)}")


def export_csv(rows, path=REPORT_PATH):
    """Write statistics to a CSV file that Excel can open."""
    header = ["Name", "Group", "Present", "Late", "Absent",
              "Attendance %", "Lates over limit"]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(header)
        for row in rows:
            writer.writerow([
                row["name"], row["group_name"], row["Present"],
                row["Late"], row["Absent"],
                format_percent(row["percent"]), row["extra_lates"],
            ])
