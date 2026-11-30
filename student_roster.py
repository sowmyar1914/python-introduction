import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("school.db")


def create_table():
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                grade INTEGER NOT NULL,
                gpa REAL
            )
        """)
        connection.commit()


def add_student(name, grade, gpa):
    """Insert a student and return the ID assigned by SQLite."""
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        cursor = connection.execute(
            "INSERT INTO students (name, grade, gpa) VALUES (?, ?, ?)",
            (name, grade, gpa),
        )
        connection.commit()
        return cursor.lastrowid


def get_all_students():
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        return connection.execute(
            "SELECT id, name, grade, gpa FROM students ORDER BY id"
        ).fetchall()


def get_student_by_id(student_id):
    """Return the matching student, or None if the ID is missing."""
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        return connection.execute(
            "SELECT id, name, grade, gpa FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()


def update_student_gpa(student_id, new_gpa):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        cursor = connection.execute(
            "UPDATE students SET gpa = ? WHERE id = ?", (new_gpa, student_id)
        )
        connection.commit()
        return cursor.rowcount == 1


def delete_student(student_id):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        cursor = connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
        connection.commit()
        return cursor.rowcount == 1


def print_student(student):
    student_id, name, grade, gpa = student
    gpa_text = "N/A" if gpa is None else f"{gpa:.2f}"
    print(f"  ID {student_id} | {name} | Grade {grade} | GPA {gpa_text}")
def main():
    create_table()

    # Use the IDs SQLite assigns so we change only this run's demo rows.
    maya_id = add_student("Maya Patel", 10, 3.50)
    add_student("Jordan Lee", 11, 3.80)
    add_student("Sofia Rivera", 9, 3.20)
    noah_id = add_student("Noah Kim", 12, 3.60)

    print("Roster after adding four students")
    for student in get_all_students():
        print_student(student)

    print("\nLook up Maya by ID")
    print_student(get_student_by_id(maya_id))

    update_student_gpa(maya_id, 3.90)
    print("\nUpdated Maya's GPA to 3.90.")

    delete_student(noah_id)
    print("Deleted Noah from the roster.")

    print("\nRoster after the update and deletion")
    for student in get_all_students():
        print_student(student)


if __name__ == "__main__":
    main()
