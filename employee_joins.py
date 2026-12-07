"""Demonstrate five SQLite joins using an in-memory employee directory."""

import sqlite3
from contextlib import closing


def print_report(connection, title, query):
    cursor = connection.execute(query)
    print(f"\n{title}")
    print(" | ".join(column[0] for column in cursor.description))
    for row in cursor:
        print(" | ".join("None" if value is None else str(value) for value in row))


def main():
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript("""
            CREATE TABLE departments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                location TEXT NOT NULL
            );

            CREATE TABLE employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                salary REAL NOT NULL,
                department_id INTEGER NOT NULL REFERENCES departments(id)
            );

            CREATE TABLE projects (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                employee_id INTEGER NOT NULL REFERENCES employees(id)
            );

            INSERT INTO departments VALUES
                (1, 'Engineering', 'Minneapolis'),
                (2, 'Operations', 'Plymouth'),
                (3, 'Marketing', 'Saint Paul'),
                (4, 'Research', 'Duluth');

            INSERT INTO employees VALUES
                (1, 'Maya Patel', 'Software Engineer', 95000, 1),
                (2, 'Jordan Lee', 'QA Analyst', 76000, 1),
                (3, 'Sofia Rivera', 'Data Analyst', 82000, 1),
                (4, 'Noah Kim', 'Operations Manager', 91000, 2),
                (5, 'Ava Brooks', 'Project Coordinator', 66000, 2),
                (6, 'Liam Carter', 'Content Producer', 72000, 3),
                (7, 'Nina Shah', 'Marketing Analyst', 74000, 3),
                (8, 'Omar Ali', 'Support Specialist', 59000, 2);

            INSERT INTO projects VALUES
                (1, 'Employee Portal', 1),
                (2, 'Reporting Dashboard', 3),
                (3, 'Inventory Review', 4),
                (4, 'Brand Campaign', 6),
                (5, 'Accessibility Update', 1);
        """)

        print_report(connection, "1. Employees and their departments", """
            SELECT e.name AS Employee, e.role AS Role, d.name AS Department
            FROM employees AS e
            INNER JOIN departments AS d ON d.id = e.department_id
            ORDER BY e.name, e.id
        """)

        print_report(connection, "2. All departments and their employees", """
            SELECT d.name AS Department, d.location AS Location, e.name AS Employee
            FROM departments AS d
            LEFT JOIN employees AS e ON e.department_id = d.id
            ORDER BY d.name, e.name, e.id
        """)

        print_report(connection, "3. All employees and the projects they lead", """
            SELECT e.name AS Employee, p.title AS Project
            FROM employees AS e
            LEFT JOIN projects AS p ON p.employee_id = e.id
            ORDER BY e.name, e.id, p.title, p.id
        """)

        # A missing project produces a NULL in the joined project ID.
        print_report(connection, "4. Employees who lead no projects", """
            SELECT e.name AS Employee
            FROM employees AS e
            LEFT JOIN projects AS p ON p.employee_id = e.id
            WHERE p.id IS NULL
            ORDER BY e.name, e.id
        """)

        print_report(connection, "5. Projects with lead and department", """
            SELECT p.title AS Project, e.name AS Lead, d.name AS Department
            FROM projects AS p
            INNER JOIN employees AS e ON e.id = p.employee_id
            INNER JOIN departments AS d ON d.id = e.department_id
            ORDER BY p.title, p.id
        """)


if __name__ == "__main__":
    main()
