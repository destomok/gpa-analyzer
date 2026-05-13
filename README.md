# 🎓 GPA Analyzer — Academic Performance Tracker

A Python command-line application that tracks student academic performance across semesters, calculates weighted GPA, and persists all data in a **SQLite database** — built to demonstrate real-world database integration, modular design, and robust error handling.

---

## Features

- 👤 Multi-student support — track multiple students in one database
- 📅 Semester-by-semester GPA breakdown
- ⚖️ Weighted GPA calculation based on course credit hours
- ⏳ Handles In Progress (IP) and Withdrawn (W) courses — excluded from GPA automatically
- 🛡️ Validates all inputs — invalid grades, empty names, zero credits
- 💾 All data persisted in SQLite — survives between sessions
- ✅ 16 unit tests covering happy path and edge cases

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Database | SQLite3 (built-in) |
| Testing | unittest |
| Architecture | Separated DB layer + CLI layer |

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/destomok/gpa-analyzer.git
cd gpa-analyzer
```

### 2. Run the app (no dependencies needed)

```bash
python gpa_analyzer.py
```

### 3. Run the tests

```bash
python tests.py -v
```

---

## Usage Example

```
🎓 GPA Analyzer — Academic Performance Tracker
══════════════════════════════════════════════════

Enter student name: Rashid
  ✅ Student 'Rashid' created.

  What would you like to do?
  1. Add a semester + courses
  2. View full academic report
  3. Switch student
  4. Exit
```

Adding a semester:
```
Semester name: Semester 1

  Adding courses for 'Semester 1'
  Course name: Data Structures
  Credits: 3
  Grade: A
  ✅ Added: Data Structures | 3.0 cr | A

  Course name: DONE

──────────────────────────────────────────────────
  📊 Semester 1 GPA: 4.0 ★ Distinction
  📦 Credits counted: 3.0
──────────────────────────────────────────────────
```

Full report:
```
══════════════════════════════════════════════════
  Academic Report — Rashid
══════════════════════════════════════════════════

  📅 Semester 1
  ─────────────────────────────────────────────
    Course                    Cr  Grade  Points
    Data Structures          3.0      A     4.0
    Algorithms               3.0      A     4.0
    DBMS                     3.0     B+     3.3

    Semester GPA : 3.78 ★ Distinction
    Credits      : 9.0

══════════════════════════════════════════════════
  🎓 CUMULATIVE GPA  : 3.78 ★ Distinction
  📦 TOTAL CREDITS   : 9.0
══════════════════════════════════════════════════
```

---

## Project Structure

```
gpa-analyzer/
├── gpa_analyzer.py   # CLI interface and user interaction
├── database.py       # SQLite layer — all DB operations
├── tests.py          # 16 unit tests
└── README.md
```

---

## Grade Scale

| Grade | Points | Grade | Points |
|-------|--------|-------|--------|
| A / A+ | 4.0 | C | 2.0 |
| A- | 3.7 | C- | 1.7 |
| B+ | 3.3 | D+ | 1.3 |
| B | 3.0 | D | 1.0 |
| B- | 2.7 | F | 0.0 |
| C+ | 2.3 | IP / W | Excluded |

---

## Edge Cases Handled

- Missing or incomplete grades (IP/W) excluded from GPA calculation
- Empty semesters return `None` GPA instead of crashing
- Duplicate student names caught at database level
- Invalid grade inputs rejected before saving
- Zero-credit courses rejected
- All calculations use weighted averages, not simple averages

---

## What I Learned

- How to design and query a **relational SQLite database** with foreign keys
- Separating concerns — database logic vs UI logic in different modules
- Writing **unit tests** that isolate components using a test database
- Handling real-world edge cases (missing data, invalid input, empty states)
- Building a CLI tool that feels reliable and user-friendly

---

## Author

**Rashid Omar Mohamed**  
Software Engineering Student | Backend Developer  
📧 rymotech23@gmail.com  
🔗 [github.com/destomok](https://github.com/destomok)
