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

from .db import get_db

main = Blueprint("main", __name__)


def get_session_id():
    """Assign a stable anonymous browser-session identifier."""
    if "watchlist_session_id" not in session:
        session["watchlist_session_id"] = str(uuid.uuid4())

    return session["watchlist_session_id"]


def get_movie_or_404(movie_id):
    movie = get_db().execute(
        "SELECT * FROM movies WHERE id = ?",
        (movie_id,),
    ).fetchone()

    if movie is None:
        abort(404)

    return movie


@main.get("/")
def home():
    db = get_db()

    query = request.args.get("q", "").strip()
    selected_genre = request.args.get("genre", "").strip()

    sql = "SELECT * FROM movies WHERE 1 = 1"
    params = []

    if query:
        sql += " AND title LIKE ?"
        params.append(f"%{query}%")

    if selected_genre:
        sql += " AND genre = ?"
        params.append(selected_genre)

    sql += " ORDER BY rating DESC, title ASC"

    movies = db.execute(sql, params).fetchall()

    genres = db.execute(
        "SELECT DISTINCT genre FROM movies ORDER BY genre"
    ).fetchall()

    watchlist_rows = db.execute(
        """
        SELECT movie_id
        FROM watchlist
        WHERE session_id = ?
        """,
        (get_session_id(),),
    ).fetchall()

    watchlist_ids = {row["movie_id"] for row in watchlist_rows}

    return render_template(
        "index.html",
        movies=movies,
        genres=genres,
        query=query,
        selected_genre=selected_genre,
        watchlist_ids=watchlist_ids,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.get("/movies/<int:movie_id>")
def movie_detail(movie_id):
    movie = get_movie_or_404(movie_id)

    saved = get_db().execute(
        """
        SELECT 1
        FROM watchlist
        WHERE session_id = ? AND movie_id = ?
        """,
        (get_session_id(), movie_id),
    ).fetchone() is not None

    return render_template(
        "movie_detail.html",
        movie=movie,
        saved=saved,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.get("/watchlist")
def watchlist():
    db = get_db()

    movies = db.execute(
        """
        SELECT movies.*
        FROM movies
        INNER JOIN watchlist
            ON movies.id = watchlist.movie_id
        WHERE watchlist.session_id = ?
        ORDER BY watchlist.created_at DESC
        """,
        (get_session_id(),),
    ).fetchall()

    return render_template(
        "watchlist.html",
        movies=movies,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.post("/watchlist/<int:movie_id>/add")
def add_to_watchlist(movie_id):
    get_movie_or_404(movie_id)

    db = get_db()
    db.execute(
        """
        INSERT INTO watchlist (session_id, movie_id)
        VALUES (?, ?)
        ON CONFLICT(session_id, movie_id) DO NOTHING
        """,
        (get_session_id(), movie_id),
    )
    db.commit()

    flash("Added to your watchlist.", "success")
    return redirect(request.referrer or url_for("main.home"))


@main.post("/watchlist/<int:movie_id>/remove")
def remove_from_watchlist(movie_id):
    db = get_db()
    db.execute(
        """
        DELETE FROM watchlist
        WHERE session_id = ? AND movie_id = ?
        """,
        (get_session_id(), movie_id),
    )
    db.commit()

    flash("Removed from your watchlist.", "success")
    return redirect(request.referrer or url_for("main.watchlist"))


@main.get("/health")
def health():
    """Check application and database availability."""
    try:
        get_db().execute("SELECT 1").fetchone()
    except Exception:
        current_app.logger.exception("Database health check failed")
        return jsonify(
            status="error",
            application="reelradar",
            environment=current_app.config.get("APP_ENV", "development"),
        ), 503

    return jsonify(
        status="ok",
        application="reelradar",
        environment=current_app.config.get("APP_ENV", "development"),
    ), 200