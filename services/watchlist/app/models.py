from .db import db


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
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now(),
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
