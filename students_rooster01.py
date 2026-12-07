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


def read_name():
    name = input("Student name: ").strip()
    if not name:
        raise ValueError("Enter a student name.")
    return name


def read_integer(prompt):
    try:
        number = int(input(prompt))
    except ValueError:
        raise ValueError("Enter a whole number between 1 and 9,223,372,036,854,775,807.") from None
    if not 1 <= number <= 2**63 - 1:
        raise ValueError("Enter a whole number between 1 and 9,223,372,036,854,775,807.")
    return number


def read_gpa(prompt):
    try:
        gpa = float(input(prompt))
    except ValueError:
        raise ValueError("Enter a GPA between 0.0 and 4.0.") from None
    if not 0 <= gpa <= 4:
        raise ValueError("Enter a GPA between 0.0 and 4.0.")
    return gpa


def main():
    try:
        create_table()
    except sqlite3.Error as error:
        print(f"Could not open the roster: {error}")
        return

    while True:
        print("""
Student Roster Manager
1. Add a student
2. View all students
3. Update a student's GPA
4. Delete a student
5. Quit""")

        try:
            choice = input("Choose an option (1-5): ").strip()

            if choice == "1":
                name = read_name()
                grade = read_integer("Grade level: ")
                gpa = read_gpa("GPA (0.0-4.0): ")
                student_id = add_student(name, grade, gpa)
                print(f"Added {name} with ID {student_id}.")
            elif choice == "2":
                students = get_all_students()
                if not students:
                    print("The roster is empty.")
                for student in students:
                    print_student(student)
            elif choice == "3":
                student_id = read_integer("Student ID: ")
                gpa = read_gpa("New GPA (0.0-4.0): ")
                if update_student_gpa(student_id, gpa):
                    print(f"Updated student {student_id}'s GPA to {gpa:.2f}.")
                else:
                    print(f"No student found with ID {student_id}.")
            elif choice == "4":
                student_id = read_integer("Student ID: ")
                if delete_student(student_id):
                    print(f"Deleted student {student_id}.")
                else:
                    print(f"No student found with ID {student_id}.")
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Choose a number from 1 to 5.")
        except ValueError as error:
            print(error)
        except sqlite3.Error as error:
            print(f"Database error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
