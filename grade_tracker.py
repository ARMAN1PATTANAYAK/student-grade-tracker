"""
Student Grade & SGPA Tracker
A beginner-friendly CLI tool to manage student marks, calculate letter grades
and SGPA (10-point scale), view class rankings, and export CSV reports.
"""

import csv
import json
import os
from typing import Dict, List, Optional, Tuple

DATA_FILE = "students.json"
SAMPLE_FILE = "sample_students.json"


def marks_to_grade(marks: float) -> Tuple[str, int]:
    """Convert numerical marks (0-100) into a letter grade and grade point."""
    if marks >= 90:
        return "O", 10
    if marks >= 80:
        return "A+", 9
    if marks >= 70:
        return "A", 8
    if marks >= 60:
        return "B+", 7
    if marks >= 50:
        return "B", 6
    if marks >= 40:
        return "C", 5
    return "F", 0


def calculate_sgpa(subjects: List[Dict]) -> float:
    """Calculate weighted SGPA from a list of subject dictionaries."""
    if not subjects:
        return 0.0
    total_credits = sum(sub["credits"] for sub in subjects)
    if total_credits == 0:
        return 0.0
    weighted_points = sum(
        marks_to_grade(sub["marks"])[1] * sub["credits"] for sub in subjects
    )
    return round(weighted_points / total_credits, 2)


def calculate_average_marks(subjects: List[Dict]) -> float:
    """Return average marks across all subjects."""
    if not subjects:
        return 0.0
    return round(sum(sub["marks"] for sub in subjects) / len(subjects), 2)


def has_passed_all(subjects: List[Dict]) -> bool:
    """Return True if student scored at least 40 in every subject."""
    if not subjects:
        return False
    return all(sub["marks"] >= 40 for sub in subjects)


def load_students(filepath: str = DATA_FILE) -> List[Dict]:
    """Load student records from a JSON file. Returns an empty list if missing."""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, list):
        return data
    return []


def save_students(students: List[Dict], filepath: str = DATA_FILE) -> None:
    """Save student records to a JSON file."""
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=2)


def find_student_by_roll(students: List[Dict], roll_no: str) -> Optional[Dict]:
    """Find a student using a case-insensitive roll number match."""
    target = roll_no.strip().lower()
    for student in students:
        if student["roll_no"].strip().lower() == target:
            return student
    return None


def search_students(students: List[Dict], query: str) -> List[Dict]:
    """Search students by partial roll number or name."""
    target = query.strip().lower()
    if not target:
        return []
    return [
        student
        for student in students
        if target in student["roll_no"].lower() or target in student["name"].lower()
    ]


def add_student(
    students: List[Dict], roll_no: str, name: str, branch: str = "CSE", semester: int = 1
) -> Dict:
    """Add a new student record after checking for duplicate roll numbers."""
    roll_no = roll_no.strip().upper()
    name = name.strip()
    branch = branch.strip().upper() or "CSE"

    if not roll_no or not name:
        raise ValueError("Roll number and name cannot be empty.")
    if semester < 1 or semester > 8:
        raise ValueError("Semester must be between 1 and 8.")
    if find_student_by_roll(students, roll_no) is not None:
        raise ValueError(f"Student with roll number '{roll_no}' already exists.")

    student = {
        "roll_no": roll_no,
        "name": name,
        "branch": branch,
        "semester": semester,
        "subjects": [],
    }
    students.append(student)
    return student


def add_or_update_subject(
    student: Dict, subject_name: str, marks: float, credits: int = 4
) -> Dict:
    """Add a new subject or update marks/credits if the subject already exists."""
    subject_name = subject_name.strip()
    if not subject_name:
        raise ValueError("Subject name cannot be empty.")
    if marks < 0 or marks > 100:
        raise ValueError("Marks must be between 0 and 100.")
    if credits < 1 or credits > 10:
        raise ValueError("Credits must be between 1 and 10.")

    for existing in student["subjects"]:
        if existing["name"].lower() == subject_name.lower():
            existing["name"] = subject_name
            existing["marks"] = round(float(marks), 2)
            existing["credits"] = int(credits)
            return existing

    entry = {
        "name": subject_name,
        "marks": round(float(marks), 2),
        "credits": int(credits),
    }
    student["subjects"].append(entry)
    return entry


def delete_student(students: List[Dict], roll_no: str) -> bool:
    """Remove a student by roll number. Returns True if removed."""
    student = find_student_by_roll(students, roll_no)
    if student is None:
        return False
    students.remove(student)
    return True


def rank_students(students: List[Dict]) -> List[Dict]:
    """Return students sorted by SGPA descending, then average marks descending."""
    return sorted(
        students,
        key=lambda s: (
            calculate_sgpa(s["subjects"]),
            calculate_average_marks(s["subjects"]),
            s["name"].lower(),
        ),
        reverse=True,
    )


def export_to_csv(students: List[Dict], filepath: str = "class_report.csv") -> None:
    """Export class summary report to a CSV file."""
    ranked = rank_students(students)
    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["Rank", "Roll No", "Name", "Branch", "Semester", "Subjects", "Average %", "SGPA", "Status"]
        )
        for index, student in enumerate(ranked, start=1):
            subjects = student["subjects"]
            status = "PASS" if has_passed_all(subjects) else ("NO DATA" if not subjects else "FAIL")
            writer.writerow(
                [
                    index,
                    student["roll_no"],
                    student["name"],
                    student["branch"],
                    student["semester"],
                    len(subjects),
                    f"{calculate_average_marks(subjects):.2f}",
                    f"{calculate_sgpa(subjects):.2f}",
                    status,
                ]
            )


def print_report_card(student: Dict) -> None:
    """Print a neatly formatted report card for one student."""
    print("\n" + "=" * 62)
    print(f"  REPORT CARD - {student['name']} ({student['roll_no']})")
    print(f"  Branch: {student['branch']} | Semester: {student['semester']}")
    print("=" * 62)

    subjects = student["subjects"]
    if not subjects:
        print("  No subjects added yet.")
        print("=" * 62)
        return

    print(f"  {'Subject':<26} {'Marks':>7} {'Cr':>4} {'Grade':>7} {'Pts':>5}")
    print("-" * 62)
    for sub in subjects:
        grade, points = marks_to_grade(sub["marks"])
        print(
            f"  {sub['name']:<26} {sub['marks']:>7.2f} {sub['credits']:>4} {grade:>7} {points:>5}"
        )
    print("-" * 62)
    status = "PASS" if has_passed_all(subjects) else "NEEDS RE-EXAM"
    print(f"  Average Marks : {calculate_average_marks(subjects):.2f}%")
    print(f"  SGPA          : {calculate_sgpa(subjects):.2f} / 10.00")
    print(f"  Status        : {status}")
    print("=" * 62)


def print_class_summary(students: List[Dict]) -> None:
    """Print a ranked table of all students and class statistics."""
    if not students:
        print("\nNo student records found.")
        return

    ranked = rank_students(students)
    print("\n" + "=" * 78)
    print("  CLASS PERFORMANCE SUMMARY")
    print("=" * 78)
    print(f"  {'Rank':<5} {'Roll No':<12} {'Name':<20} {'Branch':<7} {'Avg %':>7} {'SGPA':>6} {'Status':>8}")
    print("-" * 78)

    for idx, student in enumerate(ranked, start=1):
        subjects = student["subjects"]
        avg = calculate_average_marks(subjects)
        sgpa = calculate_sgpa(subjects)
        status = "PASS" if has_passed_all(subjects) else ("N/A" if not subjects else "FAIL")
        print(
            f"  {idx:<5} {student['roll_no']:<12} {student['name'][:19]:<20} "
            f"{student['branch'][:6]:<7} {avg:>7.2f} {sgpa:>6.2f} {status:>8}"
        )

    students_with_marks = [s for s in ranked if s["subjects"]]
    print("-" * 78)
    if students_with_marks:
        class_avg_sgpa = round(
            sum(calculate_sgpa(s["subjects"]) for s in students_with_marks)
            / len(students_with_marks),
            2,
        )
        topper = students_with_marks[0]
        print(f"  Total Students : {len(students)} | Class Avg SGPA : {class_avg_sgpa:.2f}")
        print(
            f"  Topper         : {topper['name']} ({topper['roll_no']}) "
            f"- SGPA {calculate_sgpa(topper['subjects']):.2f}"
        )
    else:
        print(f"  Total Students : {len(students)} (add marks to view rankings)")
    print("=" * 78)


def read_int(prompt: str, min_val: int, max_val: int) -> int:
    """Safely read an integer within a range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if min_val <= value <= max_val:
                return value
            print(f"Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def read_float(prompt: str, min_val: float, max_val: float) -> float:
    """Safely read a float within a range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if min_val <= value <= max_val:
                return value
            print(f"Please enter a value between {min_val} and {max_val}.")
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def main() -> None:
    """Interactive menu loop for the Student Grade Tracker CLI."""
    students = load_students(DATA_FILE)

    while True:
        print("\n--- Student Grade & SGPA Tracker ---")
        print("1. Add new student")
        print("2. Add or update subject marks")
        print("3. View student report card")
        print("4. View class summary & topper")
        print("5. Search student")
        print("6. Delete student")
        print("7. Export class report to CSV")
        print("8. Load sample demo data")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            roll = input("Roll Number (e.g. CS2501): ")
            name = input("Student Name: ")
            branch = input("Branch (default CSE): ") or "CSE"
            semester = read_int("Semester (1-8): ", 1, 8)
            try:
                add_student(students, roll, name, branch, semester)
                save_students(students, DATA_FILE)
                print("Student added and saved.")
            except ValueError as err:
                print(f"Error: {err}")

        elif choice == "2":
            roll = input("Enter Roll Number: ")
            student = find_student_by_roll(students, roll)
            if student is None:
                print("Student not found.")
                continue
            subject = input("Subject Name: ")
            marks = read_float("Marks (0-100): ", 0, 100)
            credits = read_int("Credits (1-10, default 4): ", 1, 10)
            try:
                add_or_update_subject(student, subject, marks, credits)
                save_students(students, DATA_FILE)
                print(f"Saved marks for {student['name']}.")
            except ValueError as err:
                print(f"Error: {err}")

        elif choice == "3":
            roll = input("Enter Roll Number: ")
            student = find_student_by_roll(students, roll)
            if student is None:
                print("Student not found.")
            else:
                print_report_card(student)

        elif choice == "4":
            print_class_summary(students)

        elif choice == "5":
            query = input("Enter name or roll number to search: ")
            matches = search_students(students, query)
            if not matches:
                print("No matching students found.")
            else:
                print(f"\nFound {len(matches)} match(es):")
                for student in matches:
                    print(
                        f"  - {student['roll_no']} | {student['name']} "
                        f"({student['branch']} Sem {student['semester']}) "
                        f"| SGPA: {calculate_sgpa(student['subjects']):.2f}"
                    )

        elif choice == "6":
            roll = input("Enter Roll Number to delete: ")
            if delete_student(students, roll):
                save_students(students, DATA_FILE)
                print("Student record deleted.")
            else:
                print("Student not found.")

        elif choice == "7":
            if not students:
                print("No students to export.")
                continue
            filename = input("CSV filename (default class_report.csv): ").strip() or "class_report.csv"
            export_to_csv(students, filename)
            print(f"Report exported to {filename}.")

        elif choice == "8":
            if not os.path.exists(SAMPLE_FILE):
                print(f"Sample file '{SAMPLE_FILE}' not found.")
                continue
            sample_data = load_students(SAMPLE_FILE)
            added = 0
            for item in sample_data:
                if find_student_by_roll(students, item["roll_no"]) is None:
                    students.append(item)
                    added += 1
            save_students(students, DATA_FILE)
            print(f"Loaded {added} sample student(s) into {DATA_FILE}.")

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please select a number from 0 to 8.")


if __name__ == "__main__":
    main()
