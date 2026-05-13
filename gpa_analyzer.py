"""
GPA Analyzer — Rashid Omar Mohamed
A CLI tool to track academic performance by semester with SQLite persistence.
Demonstrates: OOP-style modular design, SQLite database, error handling, CLI UX.
"""

from database import (
    init_db, add_student, get_student_by_name, list_students,
    add_semester, get_semesters, add_course, get_courses,
    calculate_semester_gpa, calculate_cumulative_gpa, GRADE_SCALE
)


# ── DISPLAY HELPERS ───────────────────────────────────

def divider(char="─", width=50):
    print(char * width)


def header(text):
    print()
    divider("═")
    print(f"  {text}")
    divider("═")


def gpa_badge(gpa) -> str:
    if gpa is None:
        return "N/A"
    if gpa >= 3.7:
        return f"{gpa} ★ Distinction"
    if gpa >= 3.0:
        return f"{gpa} ✓ Good Standing"
    if gpa >= 2.0:
        return f"{gpa} △ Satisfactory"
    return f"{gpa} ✗ At Risk"


# ── STUDENT SELECTION ─────────────────────────────────

def select_or_create_student() -> dict:
    """Load an existing student or create a new one."""
    students = list_students()

    if students:
        print("\nExisting students:")
        for i, s in enumerate(students, 1):
            print(f"  {i}. {s['name']}")
        print(f"  {len(students)+1}. ➕ Add new student")

        while True:
            choice = input("\nSelect a number: ").strip()
            if choice.isdigit():
                idx = int(choice)
                if 1 <= idx <= len(students):
                    return dict(students[idx - 1])
                elif idx == len(students) + 1:
                    break
            print("  Invalid choice.")

    # Create new student
    while True:
        name = input("Enter student name: ").strip()
        if not name:
            print("  Name cannot be empty.")
            continue
        student_id = add_student(name)
        if student_id is None:
            print(f"  A student named '{name}' already exists.")
            row = get_student_by_name(name)
            return dict(row)
        print(f"  ✅ Student '{name}' created.")
        return {"id": student_id, "name": name}


# ── ADD SEMESTER ──────────────────────────────────────

def add_semester_flow(student: dict):
    """Guide user through adding a semester and its courses."""
    label = input("Semester name (e.g. Semester 1, Fall 2024): ").strip()
    if not label:
        print("  Cancelled.")
        return

    semester_id = add_semester(student["id"], label)
    print(f"\n  📚 Adding courses for '{label}'")
    print(f"  Valid grades: {', '.join(GRADE_SCALE.keys())}")
    print(f"  (IP = In Progress, W = Withdrawn — excluded from GPA)\n")

    while True:
        course_name = input("  Course name (or DONE to finish): ").strip()
        if course_name.upper() == "DONE" or not course_name:
            break

        # Credits
        while True:
            credits_input = input(f"  Credits for '{course_name}': ").strip()
            try:
                credits = float(credits_input)
                if credits <= 0:
                    raise ValueError
                break
            except ValueError:
                print("  ❌ Enter a positive number for credits.")

        # Grade
        while True:
            grade = input(f"  Grade for '{course_name}': ").strip().upper()
            if grade in GRADE_SCALE:
                break
            print(f"  ❌ Invalid grade. Choose from: {', '.join(GRADE_SCALE.keys())}")

        success = add_course(semester_id, course_name, credits, grade)
        if success:
            print(f"  ✅ Added: {course_name} | {credits} cr | {grade}\n")

    # Show semester GPA immediately
    result = calculate_semester_gpa(semester_id)
    print()
    divider()
    if result["gpa"] is not None:
        print(f"  📊 {label} GPA: {gpa_badge(result['gpa'])}")
        print(f"  📦 Credits counted: {result['total_credits']}")
    else:
        print(f"  ⚠️  No graded courses yet for {label}.")
    if result["incomplete_courses"]:
        print(f"  ⏳ Excluded (IP/W): {', '.join(result['incomplete_courses'])}")
    divider()


# ── VIEW REPORT ───────────────────────────────────────

def view_report(student: dict):
    """Display full academic report for a student."""
    data = calculate_cumulative_gpa(student["id"])

    header(f"Academic Report — {student['name']}")

    if not data["semesters"]:
        print("  No semesters recorded yet.")
        return

    for sem in data["semesters"]:
        print(f"\n  📅 {sem['label']}")
        divider("-", 45)
        courses = sem["courses"]
        if not courses:
            print("    No courses recorded.")
        else:
            print(f"    {'Course':<25} {'Cr':>4}  {'Grade':>5}  {'Points':>6}")
            divider(" ", 5)
            for c in courses:
                pts = f"{c['grade_points']:.1f}" if c["grade_points"] is not None else "—"
                print(f"    {c['name']:<25} {c['credits']:>4.1f}  {c['grade']:>5}  {pts:>6}")

        if sem["gpa"] is not None:
            print(f"\n    Semester GPA : {gpa_badge(sem['gpa'])}")
            print(f"    Credits      : {sem['credits']}")
        if sem["incomplete"]:
            print(f"    Excluded     : {', '.join(sem['incomplete'])} (IP/W)")

    print()
    divider("═")
    print(f"  🎓 CUMULATIVE GPA  : {gpa_badge(data['cumulative_gpa'])}")
    print(f"  📦 TOTAL CREDITS   : {data['total_credits']}")
    divider("═")


# ── MAIN MENU ─────────────────────────────────────────

def main():
    init_db()

    print("=" * 50)
    print("   🎓 GPA Analyzer — Academic Performance Tracker")
    print("=" * 50)

    student = select_or_create_student()
    print(f"\n  Welcome, {student['name']}!")

    while True:
        print("\n  What would you like to do?")
        print("  1. Add a semester + courses")
        print("  2. View full academic report")
        print("  3. Switch student")
        print("  4. Exit")

        choice = input("\n  Choice (1-4): ").strip()

        if choice == "1":
            add_semester_flow(student)
        elif choice == "2":
            view_report(student)
        elif choice == "3":
            student = select_or_create_student()
            print(f"\n  Switched to: {student['name']}")
        elif choice == "4":
            print("\n  👋 Goodbye!\n")
            break
        else:
            print("  ❌ Enter 1–4.")


if __name__ == "__main__":
    main()
