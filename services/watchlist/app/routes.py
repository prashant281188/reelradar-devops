import uuid

from flask import Blueprint, jsonify, session

from .db import db
from .models import WatchlistEntry
from .movie_client import MovieServiceError, get_movie

watchlist_api = Blueprint("watchlist_api", __name__)


def get_session_id():
    """Return the current browser-session identifier."""
    if "watchlist_session_id" not in session:
        session["watchlist_session_id"] = str(uuid.uuid4())

    return session["watchlist_session_id"]


@watchlist_api.get("/health")
def health():
    """Check Watchlist Service and database availability."""
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception:
        db.session.rollback()
        return jsonify(
            status="error",
            service="watchlist",
        ), 503

    return jsonify(
        status="ok",
        service="watchlist",
    ), 200


@watchlist_api.get("/api/watchlist")
def get_watchlist():
    """Return movies saved in the current browser session."""
    session_id = get_session_id()

    entries = db.session.execute(
        db.select(WatchlistEntry)
        .where(WatchlistEntry.session_id == session_id)
        .order_by(WatchlistEntry.created_at.desc())
    ).scalars().all()

    movies = []

    try:
        for entry in entries:
            movie = get_movie(entry.movie_id)

            if movie is not None:
                movie["watchlisted"] = True
                movies.append(movie)

    except MovieServiceError as exc:
        return jsonify(error=str(exc)), 503

    return jsonify(
        movies=movies,
        count=len(movies),
    )


@watchlist_api.post("/api/watchlist/<int:movie_id>")
def add_to_watchlist(movie_id):
    """Add a movie to the current session's watchlist."""
    try:
        movie = get_movie(movie_id)
    except MovieServiceError as exc:
        return jsonify(error=str(exc)), 503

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
        movie["watchlisted"] = True

        return jsonify(
            message="Movie is already in your watchlist.",
            movie=movie,
        ), 200

    db.session.add(
        WatchlistEntry(
            session_id=session_id,
            movie_id=movie_id,
        )
    )
    db.session.commit()

    movie["watchlisted"] = True

    return jsonify(
        message="Movie added to your watchlist.",
        movie=movie,
    ), 201


@watchlist_api.delete("/api/watchlist/<int:movie_id>")
def remove_from_watchlist(movie_id):
    """Remove a movie from the current session's watchlist."""
    try:
        movie = get_movie(movie_id)
    except MovieServiceError as exc:
        return jsonify(error=str(exc)), 503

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

    movie["watchlisted"] = False

    return jsonify(
        message="Movie removed from your watchlist.",
        movie=movie,
    ), 200
