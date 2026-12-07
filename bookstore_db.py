import sqlite3

connection = sqlite3.connect("bookstore.db")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL
    )
""")

customers = [
    ("Maria Santos", "maria@email.com"),
    ("James Chen", "james@email.com"),
    ("Aisha Johnson", "aisha@email.com"),
    ("David Kim", "david@email.com"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO customers (name, email) VALUES (?, ?)",
    customers
)

connection.commit()

cursor.execute("SELECT * FROM customers")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, Name: {row[1]}, Email: {row[2]}")

connection.close()