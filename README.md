# Student Grade & SGPA Tracker

A clean, beginner-friendly Python command-line project to manage student marks, compute weighted SGPA on a 10-point scale, rank a class, and export CSV reports. Built with only the Python standard library.

## Features

- Add, search, and delete student records
- Add or update subject marks (0–100) and course credits (1–10)
- Automatic letter grade & grade point mapping
- Weighted SGPA calculation and pass/fail status check
- Ranked class performance summary with topper and class average
- Persistent storage in `students.json`
- Export ranked report to CSV (`class_report.csv`)
- Built-in sample demo data loader (`sample_students.json`)

## Grade Scale

| Marks Range | Letter Grade | Grade Point |
| :--- | :---: | :---: |
| 90 – 100 | O | 10 |
| 80 – 89.99 | A+ | 9 |
| 70 – 79.99 | A | 8 |
| 60 – 69.99 | B+ | 7 |
| 50 – 59.99 | B | 6 |
| 40 – 49.99 | C | 5 |
| Below 40 | F | 0 |

## How to Run

Requires **Python 3.8+** (no external packages needed).

```bash
python grade_tracker.py
```

Tip: Choose option **`8. Load sample demo data`** on your first run, then pick **`4`** to view the ranked summary or **`3`** to inspect a report card.

## Running Tests

```bash
python -m unittest test_grade_tracker.py
```

## Project Structure

```text
student-grade-tracker/
├── grade_tracker.py       # Main CLI app and calculation helpers
├── sample_students.json   # Ready-to-load sample records
├── test_grade_tracker.py  # Unit tests (unittest)
├── .gitignore
├── LICENSE
└── README.md
```

## What I Learned

- Working with dictionaries, lists, and sorting with custom keys
- Reading and writing JSON and CSV files with Python's standard library
- Input validation and exception handling
- Writing basic unit tests with `unittest`

## License

MIT License — see [LICENSE](LICENSE).
