"""
database.py — SQLite layer for GPA Analyzer
Handles all database creation, inserts, queries, and updates.
"""

import sqlite3
import os

DB_FILE = "gpa_analyzer.db"


def get_connection() -> sqlite3.Connection:
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Allows column access by name
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL UNIQUE,
            created  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS semesters (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            label      TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );

        CREATE TABLE IF NOT EXISTS courses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            semester_id INTEGER NOT NULL,
            name        TEXT NOT NULL,
            credits     REAL NOT NULL,
            grade       TEXT,
            grade_points REAL,
            FOREIGN KEY (semester_id) REFERENCES semesters(id)
        );
    """)

    conn.commit()
    conn.close()


# ── STUDENTS ──────────────────────────────────────────

def add_student(name: str) -> int:
    """Insert a new student. Returns their ID."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (name) VALUES (?)", (name.strip(),))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None  # Name already exists
    finally:
        conn.close()


def get_student_by_name(name: str) -> sqlite3.Row | None:
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute("SELECT * FROM students WHERE name = ?", (name.strip(),)).fetchone()
    conn.close()
    return row


def list_students() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM students ORDER BY name").fetchall()
    conn.close()
    return rows


# ── SEMESTERS ─────────────────────────────────────────

def add_semester(student_id: int, label: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO semesters (student_id, label) VALUES (?, ?)", (student_id, label.strip()))
    conn.commit()
    sid = cursor.lastrowid
    conn.close()
    return sid


def get_semesters(student_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM semesters WHERE student_id = ? ORDER BY id", (student_id,)
    ).fetchall()
    conn.close()
    return rows


# ── COURSES ───────────────────────────────────────────

GRADE_SCALE = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "F": 0.0,
    "IP": None,  # In Progress — excluded from GPA
    "W":  None,  # Withdrawn — excluded
}


def grade_to_points(grade: str) -> float | None:
    """Convert a letter grade to grade points. Returns None if not countable."""
    return GRADE_SCALE.get(grade.upper().strip())


def add_course(semester_id: int, name: str, credits: float, grade: str) -> bool:
    """Add a course to a semester. Returns False if grade is invalid."""
    grade = grade.upper().strip()
    if grade not in GRADE_SCALE:
        return False

    grade_points = grade_to_points(grade)

    conn = get_connection()
    conn.execute(
        "INSERT INTO courses (semester_id, name, credits, grade, grade_points) VALUES (?, ?, ?, ?, ?)",
        (semester_id, name.strip(), credits, grade, grade_points)
    )
    conn.commit()
    conn.close()
    return True


def get_courses(semester_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM courses WHERE semester_id = ?", (semester_id,)
    ).fetchall()
    conn.close()
    return rows


# ── GPA CALCULATIONS ──────────────────────────────────

def calculate_semester_gpa(semester_id: int) -> dict:
    """Calculate GPA for a single semester."""
    courses = get_courses(semester_id)
    total_points = 0.0
    total_credits = 0.0
    incomplete = []

    for c in courses:
        if c["grade_points"] is not None:
            total_points += c["grade_points"] * c["credits"]
            total_credits += c["credits"]
        else:
            incomplete.append(c["name"])

    gpa = round(total_points / total_credits, 2) if total_credits > 0 else None
    return {
        "gpa": gpa,
        "total_credits": total_credits,
        "incomplete_courses": incomplete
    }


def calculate_cumulative_gpa(student_id: int) -> dict:
    """Calculate cumulative GPA across all semesters."""
    semesters = get_semesters(student_id)
    total_points = 0.0
    total_credits = 0.0
    semester_summaries = []

    for sem in semesters:
        result = calculate_semester_gpa(sem["id"])
        courses = get_courses(sem["id"])
        semester_summaries.append({
            "label": sem["label"],
            "gpa": result["gpa"],
            "credits": result["total_credits"],
            "incomplete": result["incomplete_courses"],
            "courses": courses
        })
        total_credits += result["total_credits"]
        for c in courses:
            if c["grade_points"] is not None:
                total_points += c["grade_points"] * c["credits"]

    cumulative_gpa = round(total_points / total_credits, 2) if total_credits > 0 else None
    return {
        "cumulative_gpa": cumulative_gpa,
        "total_credits": total_credits,
        "semesters": semester_summaries
    }
