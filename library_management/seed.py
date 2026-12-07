"""Sample records with dates relative to the day the demo is created."""

from datetime import date, timedelta

from sqlalchemy import select

from models import Author, Book, Member
from operations import add_author, add_book, add_member, checkout_book, return_book


def seed_database(session):
    if any(session.scalar(select(model.id).limit(1)) is not None
           for model in (Author, Book, Member)):
        return False

    authors = [
        add_author(session, "Maya Rao", "Writes fiction and travel essays."),
        add_author(session, "Leo Chen"),
        add_author(session, "Nina Brooks"),
    ]
    members = [
        add_member(session, name, f"{name.lower()}@example.com")
        for name in ("Asha", "Jordan", "Elena", "Sam")
    ]
    session.flush()

    book_rows = [
        ("The Lantern Map", "9780000000019", 2019, 2, [0, 1]),
        ("Waterline", "9780000000026", 2021, 1, [1]),
        ("Quiet Orbit", "9780000000033", 2020, 2, [2]),
        ("A City of Seeds", "9780000000040", 2022, 3, [0]),
        ("Field Notes at Dawn", "9780000000057", 2024, 1, [2]),
    ]
    books = [
        add_book(session, title, isbn, year, copies, [authors[index].id for index in indices])
        for title, isbn, year, copies, indices in book_rows
    ]
    session.flush()

    today = date.today()
    loan_rows = [
        (0, 0, 20, None),
        (0, 1, 3, None),
        (1, 2, 18, None),
        (2, 3, 8, None),
        (3, 0, 30, 25),
        (4, 1, 12, 6),
    ]
    for book_index, member_index, days_ago, returned_days_ago in loan_rows:
        loan = checkout_book(
            session, books[book_index].id, members[member_index].id,
            today - timedelta(days=days_ago),
        )
        if returned_days_ago is not None:
            session.flush()
            return_book(session, loan.id, today - timedelta(days=returned_days_ago))

    return True
