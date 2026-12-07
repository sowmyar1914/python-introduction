"""Demonstrate contact CRUD operations with SQLAlchemy and in-memory SQLite."""

from sqlalchemy import Boolean, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String, nullable=True)
    favorite: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


engine = create_engine("sqlite:///:memory:")
# Keep returned contacts readable after their sessions close.
ContactSession = sessionmaker(engine, expire_on_commit=False)
Base.metadata.create_all(engine)


def add_contact(first_name, last_name, email, phone=None):
    """Insert and return a contact. Duplicate emails raise IntegrityError."""
    contact = Contact(first_name=first_name, last_name=last_name, email=email, phone=phone)
    with ContactSession.begin() as session:
        session.add(contact)
    return contact


def list_contacts():
    with ContactSession() as session:
        query = select(Contact).order_by(Contact.last_name, Contact.first_name, Contact.id)
        return session.scalars(query).all()


def _find_by_email(session, email):
    return session.scalar(select(Contact).where(Contact.email == email))


def find_contact(email):
    """Return the matching contact, or None if the email is absent."""
    with ContactSession() as session:
        return _find_by_email(session, email)


def update_phone(email, new_phone):
    """Set the phone number and return the contact, or None if absent."""
    with ContactSession.begin() as session:
        contact = _find_by_email(session, email)
        if contact is not None:
            contact.phone = new_phone
    return contact


def toggle_favorite(email):
    """Flip the favorite flag and return the contact, or None if absent."""
    with ContactSession.begin() as session:
        contact = _find_by_email(session, email)
        if contact is not None:
            contact.favorite = not contact.favorite
    return contact


def delete_contact(email):
    """Return True when a contact is deleted, or False if absent."""
    with ContactSession.begin() as session:
        contact = _find_by_email(session, email)
        if contact is None:
            return False
        session.delete(contact)
    return True


def print_contact(contact):
    phone = contact.phone or "No phone"
    favorite = "Yes" if contact.favorite else "No"
    print(f"  {contact.first_name} {contact.last_name} | {contact.email} | {phone} | Favorite: {favorite}")


def main():
    samples = [
        ("Maya", "Patel", "maya@example.com", "612-555-0101"),
        ("Jordan", "Lee", "jordan@example.com"),
        ("Sofia", "Rivera", "sofia@example.com", "763-555-0102"),
        ("Noah", "Kim", "noah@example.com"),
        ("Ava", "Brooks", "ava@example.com", "651-555-0103"),
    ]

    print("1. Add five contacts")
    for sample in samples:
        print_contact(add_contact(*sample))

    print("\n2. List contacts by last name")
    for contact in list_contacts():
        print_contact(contact)

    print("\n3. Find Jordan by email")
    print_contact(find_contact("jordan@example.com"))

    print("\n4. Update Jordan's phone")
    print_contact(update_phone("jordan@example.com", "952-555-0104"))

    print("\n5. Toggle Maya's favorite status twice, then mark Ava as a favorite")
    print_contact(toggle_favorite("maya@example.com"))
    print_contact(toggle_favorite("maya@example.com"))
    print_contact(toggle_favorite("ava@example.com"))

    print("\n6. Delete Noah")
    if delete_contact("noah@example.com"):
        print("  Deleted noah@example.com")

    print("\n7. List remaining contacts")
    for contact in list_contacts():
        print_contact(contact)


if __name__ == "__main__":
    main()
