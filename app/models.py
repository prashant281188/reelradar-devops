from flask import current_app

from .db import db


class Movie(db.Model):
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, unique=True)
    year = db.Column(db.Integer, nullable=False)
    genre = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Float, nullable=False)
    tag = db.Column(
        db.String(80),
        nullable=False,
        default="DISCOVER",
    )
    art = db.Column(
        db.String(80),
        nullable=False,
        default="poster-horizon",
    )

    def __repr__(self):
        return f"<Movie {self.title}>"


class WatchlistEntry(db.Model):
    __tablename__ = "watchlist"

    id = db.Column(db.Integer, primary_key=True)

    session_id = db.Column(
        db.String(36),
        nullable=False,
        index=True,
    )

    movie_id = db.Column(
        db.Integer,
        db.ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now(),
    )

    movie = db.relationship(
        "Movie",
        backref=db.backref(
            "watchlist_entries",
            lazy=True,
        ),
    )

    __table_args__ = (
        db.UniqueConstraint(
            "session_id",
            "movie_id",
            name="uq_watchlist_session_movie",
        ),
    )

    def __repr__(self):
        return f"<WatchlistEntry movie_id={self.movie_id}>"


def seed_movies():
    """Insert the initial catalogue without duplicating existing movies."""

    movies = [
        {
            "title": "The Last Horizon",
            "year": 2025,
            "genre": "Sci-Fi",
            "description": (
                "A deep-space expedition discovers a signal "
                "that could change humanity's future."
            ),
            "rating": 8.7,
            "tag": "EDITOR'S PICK",
            "art": "poster-horizon",
        },
        {
            "title": "Velvet Shadows",
            "year": 2024,
            "genre": "Thriller",
            "description": (
                "A determined journalist follows a trail of clues "
                "through a city built on secrets."
            ),
            "rating": 8.3,
            "tag": "TRENDING",
            "art": "poster-velvet",
        },
        {
            "title": "Neon District",
            "year": 2025,
            "genre": "Action",
            "description": (
                "An ex-detective returns to a neon-lit metropolis "
                "to confront an old enemy."
            ),
            "rating": 8.1,
            "tag": "NEW ARRIVAL",
            "art": "poster-neon",
        },
        {
            "title": "A Quiet Tomorrow",
            "year": 2023,
            "genre": "Drama",
            "description": (
                "Two strangers find unexpected hope while rebuilding "
                "their lives in a coastal town."
            ),
            "rating": 7.9,
            "tag": "HIDDEN GEM",
            "art": "poster-tomorrow",
        },
        {
            "title": "The Paper Kingdom",
            "year": 2022,
            "genre": "Adventure",
            "description": (
                "A young cartographer sets out to find a lost city "
                "beyond the edge of every map."
            ),
            "rating": 8.0,
            "tag": "STAFF FAVOURITE",
            "art": "poster-kingdom",
        },
        {
            "title": "Orbit 9",
            "year": 2024,
            "genre": "Sci-Fi",
            "description": (
                "A stranded crew must decide what to save when "
                "their orbital station begins to fail."
            ),
            "rating": 8.5,
            "tag": "HIGHLY RATED",
            "art": "poster-orbit",
        },
        {
            "title": "Midnight in June",
            "year": 2021,
            "genre": "Romance",
            "description": (
                "One unexpected summer evening brings two musicians together."
            ),
            "rating": 7.6,
            "tag": "FEEL GOOD",
            "art": "poster-midnight",
        },
        {
            "title": "The Final Frame",
            "year": 2025,
            "genre": "Mystery",
            "description": (
                "A restoration artist notices a detail in an old film "
                "that was never meant to be seen."
            ),
            "rating": 8.2,
            "tag": "JUST ADDED",
            "art": "poster-frame",
        },
    ]

    inserted = 0

    for movie_data in movies:
        existing = db.session.execute(
            db.select(Movie).where(
                Movie.title == movie_data["title"]
            )
        ).scalar_one_or_none()

        if existing is None:
            db.session.add(Movie(**movie_data))
            inserted += 1

    db.session.commit()

    current_app.logger.info(
        "Movie seed completed; inserted %s movies",
        inserted,
    )

    return inserted