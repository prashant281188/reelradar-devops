import uuid

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from .db import db
from .models import Movie, WatchlistEntry

main = Blueprint("main", __name__)


def get_session_id():
    """Assign a stable anonymous browser-session identifier."""
    if "watchlist_session_id" not in session:
        session["watchlist_session_id"] = str(uuid.uuid4())

    return session["watchlist_session_id"]


def get_movie_or_404(movie_id):
    movie = db.session.get(Movie, movie_id)

    if movie is None:
        abort(404)

    return movie


@main.get("/")
def home():
    query = request.args.get("q", "").strip()
    selected_genre = request.args.get("genre", "").strip()

    statement = db.select(Movie)

    if query:
        statement = statement.where(
            Movie.title.ilike(f"%{query}%")
        )

    if selected_genre:
        statement = statement.where(
            Movie.genre == selected_genre
        )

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

    watchlist_ids = set(
        db.session.execute(
            db.select(WatchlistEntry.movie_id).where(
                WatchlistEntry.session_id == get_session_id()
            )
        ).scalars().all()
    )

    return render_template(
        "index.html",
        movies=movies,
        genres=[{"genre": genre} for genre in genres],
        query=query,
        selected_genre=selected_genre,
        watchlist_ids=watchlist_ids,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.get("/movies/<int:movie_id>")
def movie_detail(movie_id):
    movie = get_movie_or_404(movie_id)

    saved = db.session.execute(
        db.select(WatchlistEntry.id).where(
            WatchlistEntry.session_id == get_session_id(),
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none() is not None

    return render_template(
        "movie_detail.html",
        movie=movie,
        saved=saved,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.get("/watchlist")
def watchlist():
    statement = (
        db.select(Movie)
        .join(
            WatchlistEntry,
            Movie.id == WatchlistEntry.movie_id,
        )
        .where(
            WatchlistEntry.session_id == get_session_id()
        )
        .order_by(WatchlistEntry.created_at.desc())
    )

    movies = db.session.execute(statement).scalars().all()

    return render_template(
        "watchlist.html",
        movies=movies,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.post("/watchlist/<int:movie_id>/add")
def add_to_watchlist(movie_id):
    get_movie_or_404(movie_id)

    session_id = get_session_id()

    existing = db.session.execute(
        db.select(WatchlistEntry).where(
            WatchlistEntry.session_id == session_id,
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none()

    if existing is None:
        db.session.add(
            WatchlistEntry(
                session_id=session_id,
                movie_id=movie_id,
            )
        )
        db.session.commit()

    flash("Added to your watchlist.", "success")

    return redirect(
        request.referrer or url_for("main.home")
    )


@main.post("/watchlist/<int:movie_id>/remove")
def remove_from_watchlist(movie_id):
    entry = db.session.execute(
        db.select(WatchlistEntry).where(
            WatchlistEntry.session_id == get_session_id(),
            WatchlistEntry.movie_id == movie_id,
        )
    ).scalar_one_or_none()

    if entry is not None:
        db.session.delete(entry)
        db.session.commit()

    flash("Removed from your watchlist.", "success")

    return redirect(
        request.referrer or url_for("main.watchlist")
    )


@main.get("/health")
def health():
    """Check application and database availability."""
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Database health check failed"
        )

        return jsonify(
            status="error",
            application="reelradar",
            environment=current_app.config.get(
                "APP_ENV",
                "development",
            ),
        ), 503

    return jsonify(
        status="ok",
        application="reelradar",
        environment=current_app.config.get(
            "APP_ENV",
            "development",
        ),
    ), 200