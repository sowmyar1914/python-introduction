"""SQLAlchemy mappings and SQLite configuration."""

from datetime import date
from pathlib import Path

from sqlalchemy import CheckConstraint, ForeignKey, String, URL, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class BookAuthor(Base):
    __tablename__ = "book_authors"

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), primary_key=True)


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("available_copies >= 0"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    isbn: Mapped[str] = mapped_column(unique=True)
    year_published: Mapped[int]
    available_copies: Mapped[int]
    authors: Mapped[list["Author"]] = relationship(
        secondary=BookAuthor.__table__, back_populates="books"
    )


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    bio: Mapped[str | None]
    books: Mapped[list[Book]] = relationship(
        secondary=BookAuthor.__table__, back_populates="authors"
    )


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(String(collation="NOCASE"), unique=True)
    membership_date: Mapped[date] = mapped_column(default=date.today)


class Borrowing(Base):
    __tablename__ = "borrowings"
    __table_args__ = (CheckConstraint("return_date IS NULL OR return_date >= checkout_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id", ondelete="CASCADE"), index=True)
    checkout_date: Mapped[date]
    return_date: Mapped[date | None]
    book: Mapped[Book] = relationship()
    member: Mapped[Member] = relationship()


def open_database(path: Path):
    engine = create_engine(URL.create("sqlite", database=str(path)))

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys = ON")

    Base.metadata.create_all(engine)
    return engine
