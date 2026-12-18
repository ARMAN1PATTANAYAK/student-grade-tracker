"""Unit tests for Student Grade & SGPA Tracker."""

import csv
import os
import tempfile
import unittest

import grade_tracker as gt


class TestGradeTracker(unittest.TestCase):
    def test_marks_to_grade(self):
        self.assertEqual(gt.marks_to_grade(95), ("O", 10))
        self.assertEqual(gt.marks_to_grade(80), ("A+", 9))
        self.assertEqual(gt.marks_to_grade(74), ("A", 8))
        self.assertEqual(gt.marks_to_grade(60), ("B+", 7))
        self.assertEqual(gt.marks_to_grade(52), ("B", 6))
        self.assertEqual(gt.marks_to_grade(40), ("C", 5))
        self.assertEqual(gt.marks_to_grade(39.9), ("F", 0))

    def test_calculate_sgpa_weighted(self):
        subjects = [
            {"name": "Maths", "marks": 92, "credits": 4},  # 10 * 4 = 40
            {"name": "Physics", "marks": 75, "credits": 3},  # 8 * 3 = 24
        ]
        # (40 + 24) / 7 = 9.1428... -> 9.14
        self.assertEqual(gt.calculate_sgpa(subjects), 9.14)
        self.assertEqual(gt.calculate_sgpa([]), 0.0)

    def test_add_update_and_delete_student(self):
        students = []
        s1 = gt.add_student(students, "cs2501", "Alice", "cse", 1)
        self.assertEqual(s1["roll_no"], "CS2501")

        with self.assertRaises(ValueError):
            gt.add_student(students, "CS2501", "Duplicate")

        gt.add_or_update_subject(s1, "C Programming", 82, 4)
        gt.add_or_update_subject(s1, "c programming", 91, 4)
        self.assertEqual(len(s1["subjects"]), 1)
        self.assertEqual(s1["subjects"][0]["marks"], 91.0)
        self.assertTrue(gt.has_passed_all(s1["subjects"]))

        self.assertEqual(len(gt.search_students(students, "ali")), 1)
        self.assertTrue(gt.delete_student(students, "cs2501"))
        self.assertFalse(gt.delete_student(students, "cs2501"))

    def test_validation_errors(self):
        students = []
        s = gt.add_student(students, "CS1", "Bob", "IT", 2)
        with self.assertRaises(ValueError):
            gt.add_or_update_subject(s, "Maths", 105, 4)
        with self.assertRaises(ValueError):
            gt.add_or_update_subject(s, "Maths", 50, 0)

    def test_save_load_and_export_csv(self):
        students = []
        s1 = gt.add_student(students, "CS10", "Diya", "CSE", 1)
        gt.add_or_update_subject(s1, "Maths", 95, 4)
        s2 = gt.add_student(students, "CS11", "Rohan", "CSE", 1)
        gt.add_or_update_subject(s2, "Maths", 35, 4)

        with tempfile.TemporaryDirectory() as tmp:
            json_path = os.path.join(tmp, "students.json")
            csv_path = os.path.join(tmp, "report.csv")

            gt.save_students(students, json_path)
            loaded = gt.load_students(json_path)
            self.assertEqual(len(loaded), 2)

            gt.export_to_csv(loaded, csv_path)
            with open(csv_path, "r", encoding="utf-8") as f:
                rows = list(csv.reader(f))

            self.assertEqual(rows[0][0], "Rank")
            self.assertEqual(rows[1][2], "Diya")
            self.assertEqual(rows[1][8], "PASS")
            self.assertEqual(rows[2][2], "Rohan")
            self.assertEqual(rows[2][8], "FAIL")


if __name__ == "__main__":
    unittest.main()
