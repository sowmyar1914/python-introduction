"""Create and query a small product catalog with SQLAlchemy."""

from sqlalchemy import Boolean, Float, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


engine = create_engine("sqlite:///product_catalog.db", echo=True)


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String, nullable=True)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    in_stock: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    category_name: Mapped[str] = mapped_column(String, nullable=False)


def seed_catalog(session):
    categories = [
        Category(name="Electronics", description="Computer and audio accessories"),
        Category(name="Kitchen", description="Tools for cooking and baking"),
        Category(name="Office"),
    ]
    products = [
        Product(name="Wireless Mouse", price=29.99, category_name="Electronics"),
        Product(name="Headphones", price=79.99, category_name="Electronics"),
        Product(name="Measuring Cup Set", price=12.50, category_name="Kitchen"),
        Product(name="Cast Iron Skillet", price=49.99, category_name="Kitchen"),
        Product(name="Notebook", price=6.99, in_stock=False, category_name="Office"),
        Product(name="Desk Lamp", price=50.00, category_name="Office"),
    ]

    # Skip sample entries already present so rerunning the script preserves them.
    category_names = set(session.scalars(select(Category.name)))
    product_keys = {
        (name, category_name)
        for name, category_name in session.execute(select(Product.name, Product.category_name))
    }
    session.add_all(category for category in categories if category.name not in category_names)
    session.add_all(
        product
        for product in products
        if (product.name, product.category_name) not in product_keys
    )


def print_products(title, products):
    print(f"\n{title}")
    for product in products:
        status = "In stock" if product.in_stock else "Out of stock"
        print(f"  {product.name} | ${product.price:.2f} | {product.category_name} | {status}")


def main():
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        seed_catalog(session)
        session.commit()

        categories = session.scalars(select(Category).order_by(Category.name)).all()
        print("\n1. All categories")
        for category in categories:
            if category.description:
                print(f"  {category.name} | {category.description}")
            else:
                print(f"  {category.name}")

        in_stock = session.scalars(
            select(Product).where(Product.in_stock.is_(True)).order_by(Product.name)
        ).all()
        print_products("2. Products in stock", in_stock)

        under_50 = session.scalars(
            select(Product).where(Product.price < 50).order_by(Product.price, Product.name)
        ).all()
        print_products("3. Products priced under $50", under_50)


if __name__ == "__main__":
    main()
