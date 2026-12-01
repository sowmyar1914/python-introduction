import sqlite3
from contextlib import closing

products = [
    ("Wireless Mouse", "Accessories", 29.99, 4.5, 1),
    ("Mechanical Keyboard", "Accessories", 89.99, 4.8, 1),
    ("USB-C Hub", "Accessories", 34.99, 4.2, 0),
    ("27-inch Monitor", "Displays", 299.99, 4.6, 1),
    ("24-inch Monitor", "Displays", 179.99, 4.3, 1),
    ("Webcam HD", "Accessories", 49.99, 3.9, 1),
    ("Noise-Canceling Headphones", "Audio", 199.99, 4.7, 1),
    ("Bluetooth Speaker", "Audio", 59.99, 4.1, 0),
    ("Laptop Stand", "Accessories", 39.99, 4.4, 1),
    ("External SSD 1TB", "Storage", 89.99, 4.6, 1),
    ("External SSD 2TB", "Storage", 149.99, 4.5, 1),
    ("Flash Drive 64GB", "Storage", 12.99, 4.0, 1),
]


def print_results(connection, title, query):
    cursor = connection.execute(query)
    columns = [column[0] for column in cursor.description]

    print(f"\n{title}")
    print(" | ".join(columns))

    for row in cursor:
        values = [
            f"${value:.2f}" if column == "price" else str(value)
            for column, value in zip(columns, row)
        ]
        print(" | ".join(values))


with closing(sqlite3.connect(":memory:")) as connection:
    connection.execute("""
        CREATE TABLE products (
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            rating REAL NOT NULL,
            in_stock INTEGER NOT NULL
        )
    """)

    connection.executemany("""
        INSERT INTO products (name, category, price, rating, in_stock)
        VALUES (?, ?, ?, ?, ?)
    """, products)

    print_results(connection, "1. Out-of-stock products", """
        SELECT name, category
        FROM products
        WHERE in_stock = 0
    """)

    print_results(connection, "2. Rated 4.5 or higher and under $100", """
        SELECT name, rating, price
        FROM products
        WHERE rating >= 4.5 AND price < 100
    """)

    print_results(connection, "3. Three most expensive Accessories", """
        SELECT name, price
        FROM products
        WHERE category = 'Accessories'
        ORDER BY price DESC
        LIMIT 3
    """)

    print_results(connection, "4. Products with 'Monitor' in the name", """
        SELECT *
        FROM products
        WHERE name LIKE '%Monitor%'
    """)

    print_results(connection, "5. In-stock products outside Accessories", """
        SELECT name, category, price
        FROM products
        WHERE category <> 'Accessories' AND in_stock = 1
        ORDER BY category ASC, price ASC
    """)