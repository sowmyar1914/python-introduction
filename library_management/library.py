"""Run with python library.py, or add --seed to load the demo."""

import argparse
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from models import Author, Member, open_database
from operations import (
    LOAN_DAYS, LibraryError, add_author, add_book, add_member, checkout_book,
    find_books_by_author, list_books, member_borrowings, overdue_books,
    remove_book, remove_member, return_book, search_books, update_member_email,
)
from seed import seed_database


MENU = """
📚 Library Management System
1. Add a book
2. Add a member
3. Search books
4. Check out a book
5. Return a book
6. View member's borrowings
7. View overdue books
8. Exit
9. More operations
"""

MORE_MENU = """
a. Add an author
b. List authors
c. Find books by author
d. List all books
e. Update a member's email
f. Remove a book
g. Remove a member
h. List members
"""


def number(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError as error:
        raise LibraryError("Enter a whole number.") from error


def author_ids():
    try:
        return [int(value) for value in input("Author IDs (comma-separated): ").split(",")]
    except ValueError as error:
        raise LibraryError("Enter author IDs as comma-separated whole numbers.") from error


def book_results(books):
    lines = []
    for book in books:
        authors = ", ".join(author.name for author in book.authors)
        lines.append(
            f"[Book {book.id}] {book.title} ({book.year_published}) by {authors} | "
            f"ISBN {book.isbn} | {book.available_copies} available"
        )
    return "\n".join(lines) or "No books found."


def loan_results(loans):
    lines = []
    for loan in loans:
        due = loan.checkout_date + timedelta(days=LOAN_DAYS)
        lines.append(
            f"[Borrowing {loan.id}] {loan.book.title} | {loan.member.name} | "
            f"Checked out {loan.checkout_date} | Due {due}"
        )
    return "\n".join(lines) or "No matching active borrowings."


def run_action(engine, operation, *args, write=False, created=None, success=None, render=None):
    with Session(engine) as session, session.begin():
        if write:
            # Reserve SQLite's writer before reading availability or checking active loans.
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
        result = operation(session, *args)
        if created:
            session.flush()
            output = f"{created} (ID {result.id})."
        elif render:
            output = render(result)
        else:
            output = success
    print(output)


def list_people(session, model):
    people = session.scalars(select(model).order_by(model.name, model.id))
    return "\n".join(f"[{person.id}] {person.name}" for person in people) or "No records found."


def more_operations(engine):
    print(MORE_MENU)
    choice = input("Choose an option: ").strip().lower()
    if choice == "a":
        run_action(engine, add_author, input("Name: "), input("Bio (optional): "),
                   write=True, created="Author added")
    elif choice == "b":
        run_action(engine, list_people, Author, render=str)
    elif choice == "c":
        run_action(engine, find_books_by_author, input("Author name: "), render=book_results)
    elif choice == "d":
        run_action(engine, list_books, render=book_results)
    elif choice == "e":
        run_action(engine, update_member_email, number("Member ID: "), input("New email: "),
                   write=True, success="Member email updated.")
    elif choice == "f":
        run_action(engine, remove_book, number("Book ID: "), write=True, success="Book removed.")
    elif choice == "g":
        run_action(engine, remove_member, number("Member ID: "), write=True, success="Member removed.")
    elif choice == "h":
        run_action(engine, list_people, Member, render=str)
    else:
        print("Choose a letter from a to h.")


def menu(engine):
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
            if choice == "1":
                print("Use option 9 to add or look up author IDs.")
                run_action(engine, add_book, input("Title: "), input("ISBN: "),
                           number("Publication year: "), number("Available copies: "), author_ids(),
                           write=True, created="Book added")
            elif choice == "2":
                run_action(engine, add_member, input("Name: "), input("Email: "),
                           write=True, created="Member added")
            elif choice == "3":
                run_action(engine, search_books, input("Title (blank lists all): "), render=book_results)
            elif choice == "4":
                run_action(engine, checkout_book, number("Book ID: "), number("Member ID: "),
                           write=True, created="Book checked out. Borrowing created")
            elif choice == "5":
                run_action(engine, return_book, number("Borrowing ID (see option 6): "),
                           write=True, success="Book returned.")
            elif choice == "6":
                run_action(engine, member_borrowings, number("Member ID: "), render=loan_results)
            elif choice == "7":
                run_action(engine, overdue_books, render=loan_results)
            elif choice == "8":
                print("Goodbye!")
                return
            elif choice == "9":
                more_operations(engine)
            else:
                print("Choose a number from 1 to 9.")
        except LibraryError as error:
            print(error)
        except IntegrityError as error:
            detail = str(error.orig)
            if "books.isbn" in detail:
                print("That ISBN already exists.")
            elif "members.email" in detail:
                print("That email already exists.")
            else:
                print("The change did not satisfy a database constraint.")
        except OperationalError as error:
            print(f"Database operation failed. {error.orig}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return


def main():
    parser = argparse.ArgumentParser(description="Manage a small library.")
    parser.add_argument("--db", type=Path, default=Path(__file__).with_name("library.db"),
                        help="SQLite file path")
    parser.add_argument("--seed", action="store_true", help="Add sample data to an empty database")
    args = parser.parse_args()

    try:
        engine = open_database(args.db)
        if args.seed:
            run_action(engine, seed_database, write=True,
                       render=lambda seeded: "Sample data added." if seeded
                       else "Sample data skipped because the database already contains records.")
    except (IntegrityError, OperationalError) as error:
        parser.exit(1, f"Database setup failed. {error.orig}\n")
    menu(engine)


if __name__ == "__main__":
    main()
