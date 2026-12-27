from flask import Blueprint, jsonify, request

from .db import db
from .models import Movie

movie_api = Blueprint("movie_api", __name__)


@movie_api.get("/health")
def health():
    """Check Movie Service and database availability."""
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception:
        db.session.rollback()
        return jsonify(
            status="error",
            service="movie",
        ), 503

    return jsonify(
        status="ok",
        service="movie",
    ), 200


@movie_api.get("/api/movies")
def list_movies():
    """List movies with optional title and genre filters."""
    query = request.args.get("q", "").strip()
    genre = request.args.get("genre", "").strip()

    statement = db.select(Movie)

    if query:
        statement = statement.where(
            Movie.title.ilike(f"%{query}%")
        )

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

    return jsonify(
        movies=[
            {**movie.to_dict(), "watchlisted": False}
            for movie in movies
        ],
        genres=genres,
        count=len(movies),
    )


@movie_api.get("/api/movies/<int:movie_id>")
def get_movie(movie_id):
    """Return one movie by ID."""
    movie = db.session.get(Movie, movie_id)

    if movie is None:
        return jsonify(error="Movie not found"), 404

    return jsonify(
        movie={
            **movie.to_dict(),
            "watchlisted": False,
        }
    )
