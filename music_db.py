import sqlite3
from pathlib import Path


def main():
    database_path = Path(__file__).with_name("music.db")
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS artists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                genre TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS albums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER,
                artist_id INTEGER NOT NULL,
                FOREIGN KEY (artist_id) REFERENCES artists(id),
                UNIQUE (artist_id, title, year)
            )
        """)

        artists = [
            ("Adele", "Pop"),
            ("Coldplay", "Alternative rock"),
            ("Daft Punk", "Electronic"),
        ]
        cursor.executemany("""
            INSERT INTO artists (name, genre)
            VALUES (?, ?)
            ON CONFLICT(name) DO NOTHING
        """, artists)

        albums = [
            ("21", 2011, "Adele"),
            ("25", 2015, "Adele"),
            ("Parachutes", 2000, "Coldplay"),
            ("A Rush of Blood to the Head", 2002, "Coldplay"),
            ("Discovery", 2001, "Daft Punk"),
        ]

        # Look up each artist's database ID instead of guessing it.
        for title, year, artist_name in albums:
            cursor.execute("SELECT id FROM artists WHERE name = ?", (artist_name,))
            artist_id = cursor.fetchone()[0]
            cursor.execute("""
                INSERT INTO albums (title, year, artist_id)
                VALUES (?, ?, ?)
                ON CONFLICT(artist_id, title, year) DO NOTHING
            """, (title, year, artist_id))

        connection.commit()

        # Match each album's foreign key to its artist's primary key.
        cursor.execute("""
            SELECT albums.title, albums.year, artists.name
            FROM albums
            JOIN artists ON albums.artist_id = artists.id
            ORDER BY artists.name, albums.year, albums.title
        """)

        print("Music collection:")
        for title, year, artist_name in cursor:
            print(f'  "{title}" ({year}) belongs to {artist_name}.')
    finally:
        connection.close()

if __name__ == "__main__":
    main()