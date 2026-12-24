
import uuid

from flask import Blueprint, current_app, jsonify, request, session

from .db import db
from .models import Movie, WatchlistEntry

api = Blueprint("api", __name__)


def get_session_id():
    """Return the current anonymous browser-session identifier."""
    if "watchlist_session_id" not in session:
        session["watchlist_session_id"] = str(uuid.uuid4())

    return session["watchlist_session_id"]


def serialize_movie(movie, watchlisted=False):
    """Convert a Movie model into a JSON-compatible dictionary."""
    return {
        "id": movie.id,
        "title": movie.title,
        "year": movie.year,
        "genre": movie.genre,
        "description": movie.description,
        "rating": movie.rating,
        "tag": movie.tag,
        "art": movie.art,
        "watchlisted": watchlisted,
    }


def is_watchlisted(movie_id, session_id):
    return db.session.execute(
        db.select(WatchlistEntry.id).where(
            WatchlistEntry.session_id == session_id,
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none() is not None


@api.after_request
def add_cors_headers(response):
    """Allow the configured frontend origin to access the API."""
    origin = request.headers.get("Origin")
    allowed_origin = current_app.config.get("FRONTEND_ORIGIN")

    if origin and origin == allowed_origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = (
            "GET, POST, DELETE, OPTIONS"
        )
        response.headers["Vary"] = "Origin"

    return response


@api.get("/api/movies")
def list_movies():
    """Return movies, optionally filtered by title and genre."""
    query = request.args.get("q", "").strip()
    genre = request.args.get("genre", "").strip()

    statement = db.select(Movie)

    if query:
        statement = statement.where(Movie.title.ilike(f"%{query}%"))

    if genre:
        statement = statement.where(Movie.genre == genre)

    statement = statement.order_by(
        Movie.rating.desc(),
        Movie.title.asc(),
    )

    movies = db.session.execute(statement).scalars().all()

    genres = db.session.execute(
        db.select(Movie.genre)
        .distinct()
        .order_by(Movie.genre)
    ).scalars().all()

    session_id = get_session_id()

    watchlisted_ids = set(
        db.session.execute(
            db.select(WatchlistEntry.movie_id).where(
                WatchlistEntry.session_id == session_id
            )
        ).scalars().all()
    )

    return jsonify(
        movies=[
            serialize_movie(movie, movie.id in watchlisted_ids)
            for movie in movies
        ],
        genres=genres,
        count=len(movies),
    )


@api.get("/api/movies/<int:movie_id>")
def get_movie(movie_id):
    """Return one movie and its watchlist status."""
    movie = db.session.get(Movie, movie_id)

    if movie is None:
        return jsonify(error="Movie not found"), 404

    saved = is_watchlisted(movie_id, get_session_id())

    return jsonify(movie=serialize_movie(movie, saved))


@api.get("/api/watchlist")
def get_watchlist():
    """Return movies saved in the current browser session."""
    session_id = get_session_id()

    entries = db.session.execute(
        db.select(WatchlistEntry)
        .where(WatchlistEntry.session_id == session_id)
        .order_by(WatchlistEntry.created_at.desc())
    ).scalars().all()

    movies = [
        serialize_movie(entry.movie, True)
        for entry in entries
    ]

    return jsonify(movies=movies, count=len(movies))


@api.post("/api/watchlist/<int:movie_id>")
def add_to_watchlist(movie_id):
    """Add a movie to the current session's watchlist."""
    movie = db.session.get(Movie, movie_id)

    if movie is None:
        return jsonify(error="Movie not found"), 404

    session_id = get_session_id()

    existing = db.session.execute(
        db.select(WatchlistEntry).where(
            WatchlistEntry.session_id == session_id,
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none()

    if existing is not None:
        return jsonify(
            message="Movie is already in your watchlist.",
            movie=serialize_movie(movie, True),
        ), 200

    db.session.add(
        WatchlistEntry(
            session_id=session_id,
            movie_id=movie_id,
        )
    )
    db.session.commit()

    return jsonify(
        message="Movie added to your watchlist.",
        movie=serialize_movie(movie, True),
    ), 201


@api.delete("/api/watchlist/<int:movie_id>")
def remove_from_watchlist(movie_id):
    """Remove a movie from the current session's watchlist."""
    movie = db.session.get(Movie, movie_id)

    if movie is None:
        return jsonify(error="Movie not found"), 404

    entry = db.session.execute(
        db.select(WatchlistEntry).where(
            WatchlistEntry.session_id == get_session_id(),
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none()

    if entry is not None:
        db.session.delete(entry)
        db.session.commit()

    return jsonify(
        message="Movie removed from your watchlist.",
        movie=serialize_movie(movie, False),
    ), 200

