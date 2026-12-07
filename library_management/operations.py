"""Library operations. The caller owns the transaction."""

from datetime import date, timedelta

from sqlalchemy import select

from models import Author, Book, Borrowing, Member


LOAN_DAYS = 14


class LibraryError(ValueError):
    pass


def required(value, label):
    value = value.strip()
    if not value:
        raise LibraryError(f"{label} is required.")
    return value


def get_record(session, model, record_id):
    record = session.get(model, record_id)
    if record is None:
        raise LibraryError(f"{model.__name__} ID {record_id} was not found.")
    return record


def add_author(session, name, bio=""):
    author = Author(name=required(name, "Author name"), bio=bio.strip() or None)
    session.add(author)
    return author


def add_book(session, title, isbn, year, copies, author_ids):
    if year < 1 or copies < 0:
        raise LibraryError("Enter a positive publication year and zero or more copies.")
    authors = [get_record(session, Author, author_id) for author_id in dict.fromkeys(author_ids)]
    if not authors:
        raise LibraryError("Choose at least one author ID.")
    book = Book(
        title=required(title, "Title"), isbn=required(isbn, "ISBN"),
        year_published=year, available_copies=copies, authors=authors,
    )
    session.add(book)
    return book


def set_email(member, email):
    email = required(email, "Email").lower()
    local, separator, domain = email.partition("@")
    if not local or not separator or not domain or "@" in domain or any(map(str.isspace, email)):
        raise LibraryError("Enter a valid email address.")
    member.email = email


def add_member(session, name, email):
    member = Member(name=required(name, "Member name"))
    set_email(member, email)
    session.add(member)
    return member


def update_member_email(session, member_id, email):
    set_email(get_record(session, Member, member_id), email)


def checkout_book(session, book_id, member_id, checkout_date=None):
    book = get_record(session, Book, book_id)
    get_record(session, Member, member_id)
    if book.available_copies == 0:
        raise LibraryError("No copies are available.")
    loan = Borrowing(book_id=book_id, member_id=member_id,
                     checkout_date=checkout_date or date.today(), return_date=None)
    book.available_copies -= 1
    session.add(loan)
    return loan


def return_book(session, borrowing_id, returned_on=None):
    loan = get_record(session, Borrowing, borrowing_id)
    if loan.return_date is not None:
        raise LibraryError("This borrowing has already been returned.")
    returned_on = returned_on or date.today()
    if returned_on < loan.checkout_date:
        raise LibraryError("The return date cannot precede checkout.")
    loan.return_date = returned_on
    loan.book.available_copies += 1


def list_books(session):
    return session.scalars(select(Book).order_by(Book.title, Book.id)).all()


def search_books(session, title):
    query = select(Book).where(Book.title.icontains(title.strip(), autoescape=True))
    return session.scalars(query.order_by(Book.title, Book.id)).all()


def find_books_by_author(session, name):
    query = select(Book).where(Book.authors.any(Author.name.icontains(name.strip(), autoescape=True)))
    return session.scalars(query.order_by(Book.title, Book.id)).all()


def active_loans():
    return select(Borrowing).where(Borrowing.return_date.is_(None))


def member_borrowings(session, member_id):
    get_record(session, Member, member_id)
    query = active_loans().where(Borrowing.member_id == member_id)
    return session.scalars(query.order_by(Borrowing.checkout_date, Borrowing.id)).all()


def overdue_books(session, today=None):
    cutoff = (today or date.today()) - timedelta(days=LOAN_DAYS)
    query = active_loans().where(Borrowing.checkout_date < cutoff)
    return session.scalars(query.order_by(Borrowing.checkout_date, Borrowing.id)).all()


def remove_book(session, book_id):
    book = get_record(session, Book, book_id)
    if session.scalar(active_loans().where(Borrowing.book_id == book_id).limit(1)):
        raise LibraryError("Return all active copies before removing this book.")
    session.delete(book)


def remove_member(session, member_id):
    member = get_record(session, Member, member_id)
    if member_borrowings(session, member_id):
        raise LibraryError("Return this member's active borrowings before removal.")
    session.delete(member)
