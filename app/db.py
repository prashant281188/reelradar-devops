import sqlite3

import click
from flask import current_app, g


def get_db():
    """Return one SQLite connection per Flask application context."""
    if "db" not in g:
        database_path = current_app.config["DATABASE_PATH"]
        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(_error=None):
    """Close the database connection at the end of the application context."""
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """Create the database schema."""
    db = get_db()

    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            year INTEGER NOT NULL,
            genre TEXT NOT NULL,
            description TEXT NOT NULL,
            rating REAL NOT NULL,
            tag TEXT NOT NULL DEFAULT 'DISCOVER',
            art TEXT NOT NULL DEFAULT 'poster-horizon'
        );

        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            movie_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(session_id, movie_id),
            FOREIGN KEY(movie_id) REFERENCES movies(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_movies_title
            ON movies(title);

        CREATE INDEX IF NOT EXISTS idx_movies_genre
            ON movies(genre);

        CREATE INDEX IF NOT EXISTS idx_watchlist_session
            ON watchlist(session_id);
        """
    )

    db.commit()


def seed_db():
    """Insert the sample catalogue without duplicating existing movies."""
    db = get_db()

    movies = [
        (
            "The Last Horizon", 2025, "Sci-Fi",
            "A deep-space expedition discovers a signal that could change humanity's future.",
            8.7, "EDITOR'S PICK", "poster-horizon",
        ),
        (
            "Velvet Shadows", 2024, "Thriller",
            "A determined journalist follows a trail of clues through a city built on secrets.",
            8.3, "TRENDING", "poster-velvet",
        ),
        (
            "Neon District", 2025, "Action",
            "An ex-detective returns to a neon-lit metropolis to confront an old enemy.",
            8.1, "NEW ARRIVAL", "poster-neon",
        ),
        (
            "A Quiet Tomorrow", 2023, "Drama",
            "Two strangers find unexpected hope while rebuilding their lives in a coastal town.",
            7.9, "HIDDEN GEM", "poster-tomorrow",
        ),
        (
            "The Paper Kingdom", 2022, "Adventure",
            "A young cartographer sets out to find a lost city beyond the edge of every map.",
            8.0, "STAFF FAVOURITE", "poster-kingdom",
        ),
        (
            "Orbit 9", 2024, "Sci-Fi",
            "A stranded crew must decide what to save when their orbital station begins to fail.",
            8.5, "HIGHLY RATED", "poster-orbit",
        ),
        (
            "Midnight in June", 2021, "Romance",
            "One unexpected summer evening brings two musicians together.",
            7.6, "FEEL GOOD", "poster-midnight",
        ),
        (
            "The Final Frame", 2025, "Mystery",
            "A restoration artist notices a detail in an old film that was never meant to be seen.",
            8.2, "JUST ADDED", "poster-frame",
        ),
    ]

    db.executemany(
        """
        INSERT INTO movies
            (title, year, genre, description, rating, tag, art)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(title) DO NOTHING
        """,
        movies,
    )
    db.commit()


@click.command("init-db")
def init_db_command():
    """Create the ReelRadar database tables."""
    init_db()
    click.echo("Initialized the ReelRadar database.")


@click.command("seed-db")
def seed_db_command():
    """Create tables and insert the sample movie catalogue."""
    init_db()
    seed_db()
    click.echo("ReelRadar movie catalogue seeded.")
