"""Compare SQLAlchemy author deletion with and without an ORM cascade."""

from sqlalchemy import ForeignKey, create_engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


def run_demo(cascade):
    class Base(DeclarativeBase):
        pass

    class Author(Base):
        __tablename__ = "authors"

        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str]
        posts: Mapped[list["Post"]] = relationship(
            back_populates="author", cascade=cascade
        )

    class Post(Base):
        __tablename__ = "posts"

        id: Mapped[int] = mapped_column(primary_key=True)
        title: Mapped[str]
        author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"), nullable=False)
        author: Mapped[Author] = relationship(back_populates="posts")

    engine = create_engine("sqlite:///:memory:")
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA foreign_keys = ON")
        connection.commit()
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        author = Author(name="Maya", posts=[Post(title="Draft one"), Post(title="Draft two")])
        session.add(author)
        session.commit()

        author_count = select(func.count()).select_from(Author)
        post_count = select(func.count()).select_from(Post)
        before = (session.scalar(author_count), session.scalar(post_count))
        print(f"Before: {before[0]} author, {before[1]} posts")
        assert before == (1, 2)

        session.delete(author)
        try:
            session.commit()
        except IntegrityError as error:
            session.rollback()
            print(f"Delete failed: {error.orig}")
            expected = (1, 2)
        else:
            expected = (0, 0)

        after = (session.scalar(author_count), session.scalar(post_count))
        print(f"After:  {after[0]} authors, {after[1]} posts")
        assert after == expected

    engine.dispose()
    return after


if __name__ == "__main__":
    print("1. Default relationship cascade")
    default_result = run_demo("save-update, merge")
    assert default_result == (1, 2)
    print("\n2. Cascade set to all, delete-orphan")
    cascade_result = run_demo("all, delete-orphan")
    assert cascade_result == (0, 0)
