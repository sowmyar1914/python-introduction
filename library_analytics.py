"""Print five analytical reports for the library checkout exercise."""

import sqlite3

# Database setup provided by the exercise.
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row

conn.executescript("""
    CREATE TABLE members (
        id   INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        tier TEXT NOT NULL DEFAULT 'standard'  -- 'standard' or 'premium'
    );

    CREATE TABLE books (
        id     INTEGER PRIMARY KEY,
        title  TEXT NOT NULL,
        genre  TEXT NOT NULL,
        pages  INTEGER
    );

    CREATE TABLE checkouts (
        id          INTEGER PRIMARY KEY,
        member_id   INTEGER REFERENCES members(id),
        book_id     INTEGER REFERENCES books(id),
        checkout_date TEXT NOT NULL,       -- stored as 'YYYY-MM-DD' strings
        return_date   TEXT                 -- NULL if not returned
    );

    INSERT INTO members VALUES
      (1, 'Alice Chen',    'premium'),
      (2, 'Bob Martinez',  'standard'),
      (3, 'Carol Singh',   'premium'),
      (4, 'Dan Okafor',    'standard'),
      (5, 'Elena Petrov',  'premium');

    INSERT INTO books VALUES
      (1,  'The Hobbit',               'Fantasy',  310),
      (2,  'Dune',                     'Sci-Fi',   688),
      (3,  'Pride and Prejudice',      'Classic',  432),
      (4,  'Neuromancer',              'Sci-Fi',   271),
      (5,  'Good Omens',               'Fantasy',  413),
      (6,  'Nineteen Eighty-Four',     'Classic',  328),
      (7,  'The Left Hand of Darkness','Sci-Fi',   286),
      (8,  'Jane Eyre',                'Classic',  507),
      (9,  'American Gods',            'Fantasy',  635),
      (10, 'Foundation',               'Sci-Fi',   244);

    INSERT INTO checkouts VALUES
      (1,  1, 1,  '2024-01-05', '2024-01-19'),
      (2,  1, 2,  '2024-01-20', '2024-02-03'),
      (3,  1, 5,  '2024-02-10', '2024-02-24'),
      (4,  2, 3,  '2024-01-08', '2024-01-22'),
      (5,  2, 6,  '2024-02-01', NULL),
      (6,  3, 2,  '2024-01-15', '2024-01-29'),
      (7,  3, 4,  '2024-02-05', '2024-02-19'),
      (8,  3, 7,  '2024-03-01', NULL),
      (9,  4, 10, '2024-01-20', '2024-02-03'),
      (10, 5, 1,  '2024-02-01', '2024-02-15'),
      (11, 5, 9,  '2024-02-20', NULL),
      (12, 1, 8,  '2024-03-05', NULL);
""")
conn.commit()


# LEFT JOIN keeps members with zero checkouts in the report.
query1 = """
    SELECT m.name, COUNT(c.id) AS checkout_count
    FROM members AS m
    LEFT JOIN checkouts AS c ON c.member_id = m.id
    GROUP BY m.id, m.name
    ORDER BY checkout_count DESC, m.name, m.id
"""

query2 = """
    SELECT b.genre, COUNT(c.id) AS checkout_count
    FROM books AS b
    JOIN checkouts AS c ON c.book_id = b.id
    GROUP BY b.genre
    ORDER BY checkout_count DESC, b.genre
"""

query3 = """
    SELECT m.name, COUNT(c.id) AS checkout_count
    FROM members AS m
    JOIN checkouts AS c ON c.member_id = m.id
    GROUP BY m.id, m.name
    HAVING COUNT(c.id) > 2
    ORDER BY checkout_count DESC, m.name, m.id
"""

query4 = """
    SELECT genre, AVG(pages) AS avg_pages
    FROM books
    GROUP BY genre
    ORDER BY genre
"""

# The subquery counts every member once, including members with zero checkouts.
query5 = """
    SELECT m.name, COUNT(c.id) AS checkout_count
    FROM members AS m
    LEFT JOIN checkouts AS c ON c.member_id = m.id
    GROUP BY m.id, m.name
    HAVING COUNT(c.id) > (
        SELECT AVG(checkout_count)
        FROM (
            SELECT COUNT(c2.id) AS checkout_count
            FROM members AS m2
            LEFT JOIN checkouts AS c2 ON c2.member_id = m2.id
            GROUP BY m2.id
        ) AS member_counts
    )
    ORDER BY checkout_count DESC, m.name, m.id
"""

print("1. Number of checkouts per member (most active first):")
for row in conn.execute(query1):
    print(f"   {row['name']}: {row['checkout_count']}")
print()

print("2. Most popular genres by checkout count:")
for row in conn.execute(query2):
    print(f"   {row['genre']}: {row['checkout_count']}")
print()

print("3. Members with more than 2 checkouts:")
for row in conn.execute(query3):
    print(f"   {row['name']}: {row['checkout_count']}")
print()

print("4. Average book length (pages) per genre:")
for row in conn.execute(query4):
    avg_pages = row["avg_pages"]
    page_summary = "N/A" if avg_pages is None else f"{avg_pages:.2f} pages"
    print(f"   {row['genre']}: {page_summary}")
print()

print("5. Members with above-average checkout counts:")
for row in conn.execute(query5):
    print(f"   {row['name']}: {row['checkout_count']}")

conn.close()
