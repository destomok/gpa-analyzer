"""
tests.py — Unit tests for GPA Analyzer
Tests the core calculation and database logic.
"""

import unittest
import os
import sqlite3
from database import (
    init_db, add_student, get_student_by_name,
    add_semester, add_course, get_courses,
    calculate_semester_gpa, calculate_cumulative_gpa,
    grade_to_points, DB_FILE
)

# Use a separate test database
TEST_DB = "test_gpa.db"


class TestGPAAnalyzer(unittest.TestCase):

    def setUp(self):
        """Use a fresh test database for each test."""
        import database
        database.DB_FILE = TEST_DB
        init_db()

    def tearDown(self):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    # ── GRADE CONVERSION ──────────────────────────────

    def test_grade_to_points_A(self):
        self.assertEqual(grade_to_points("A"), 4.0)

    def test_grade_to_points_F(self):
        self.assertEqual(grade_to_points("F"), 0.0)

    def test_grade_to_points_IP_returns_None(self):
        self.assertIsNone(grade_to_points("IP"))

    def test_grade_to_points_W_returns_None(self):
        self.assertIsNone(grade_to_points("W"))

    def test_grade_to_points_invalid(self):
        self.assertIsNone(grade_to_points("Z"))

    # ── STUDENT ───────────────────────────────────────

    def test_add_student(self):
        sid = add_student("Rashid")
        self.assertIsNotNone(sid)

    def test_duplicate_student_returns_None(self):
        add_student("Rashid")
        result = add_student("Rashid")
        self.assertIsNone(result)

    def test_get_student_by_name(self):
        add_student("Amina")
        row = get_student_by_name("Amina")
        self.assertEqual(row["name"], "Amina")

    # ── GPA CALCULATION ───────────────────────────────

    def _setup_student_with_courses(self, grades_credits):
        """Helper: create a student with one semester of given (grade, credits) pairs."""
        sid = add_student("TestStudent")
        sem_id = add_semester(sid, "Semester 1")
        for i, (grade, credits) in enumerate(grades_credits):
            add_course(sem_id, f"Course {i+1}", credits, grade)
        return sid, sem_id

    def test_perfect_gpa(self):
        _, sem_id = self._setup_student_with_courses([("A", 3), ("A", 3), ("A", 3)])
        result = calculate_semester_gpa(sem_id)
        self.assertEqual(result["gpa"], 4.0)

    def test_mixed_grades_gpa(self):
        # A(4.0)*3 + C(2.0)*3 = 18, total credits = 6, GPA = 3.0
        _, sem_id = self._setup_student_with_courses([("A", 3), ("C", 3)])
        result = calculate_semester_gpa(sem_id)
        self.assertEqual(result["gpa"], 3.0)

    def test_weighted_credits(self):
        # A(4.0)*1 + F(0.0)*3 = 4, credits = 4, GPA = 1.0
        _, sem_id = self._setup_student_with_courses([("A", 1), ("F", 3)])
        result = calculate_semester_gpa(sem_id)
        self.assertEqual(result["gpa"], 1.0)

    def test_ip_courses_excluded_from_gpa(self):
        _, sem_id = self._setup_student_with_courses([("A", 3), ("IP", 3)])
        result = calculate_semester_gpa(sem_id)
        self.assertEqual(result["gpa"], 4.0)
        self.assertIn("Course 2", result["incomplete_courses"])

    def test_all_ip_returns_none_gpa(self):
        _, sem_id = self._setup_student_with_courses([("IP", 3), ("W", 3)])
        result = calculate_semester_gpa(sem_id)
        self.assertIsNone(result["gpa"])

    def test_empty_semester_returns_none_gpa(self):
        sid = add_student("Empty")
        sem_id = add_semester(sid, "Semester 1")
        result = calculate_semester_gpa(sem_id)
        self.assertIsNone(result["gpa"])

    def test_cumulative_gpa_across_semesters(self):
        sid = add_student("Multi")
        sem1 = add_semester(sid, "Semester 1")
        add_course(sem1, "Math", 3, "A")   # 4.0 * 3 = 12
        sem2 = add_semester(sid, "Semester 2")
        add_course(sem2, "English", 3, "B")  # 3.0 * 3 = 9
        # Total points = 21, credits = 6, GPA = 3.5
        result = calculate_cumulative_gpa(sid)
        self.assertEqual(result["cumulative_gpa"], 3.5)

    def test_invalid_course_not_added(self):
        sid = add_student("Invalid")
        sem_id = add_semester(sid, "Sem 1")
        success = add_course(sem_id, "Bad Course", 3, "Z")
        self.assertFalse(success)
        courses = get_courses(sem_id)
        self.assertEqual(len(courses), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
