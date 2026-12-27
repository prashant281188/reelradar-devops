import pytest

from services.watchlist.app import create_app
from services.watchlist.app.db import db
from services.watchlist.app.models import WatchlistEntry


@pytest.fixture()
def client(monkeypatch):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-watchlist-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def fake_get_movie(movie_id):
    if movie_id != 1:
        return None

    return {
        "id": 1,
        "title": "The Last Horizon",
        "year": 2025,
        "genre": "Sci-Fi",
        "description": "A deep-space expedition.",
        "rating": 8.7,
        "tag": "EDITOR'S PICK",
        "art": "poster-horizon",
        "watchlisted": False,
    }


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert response.json["service"] == "watchlist"


def test_add_movie_to_watchlist(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    response = client.post("/api/watchlist/1")

    assert response.status_code == 201
    assert response.json["movie"]["watchlisted"] is True
    assert response.json["message"] == "Movie added to your watchlist."


def test_duplicate_watchlist_entry(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    client.post("/api/watchlist/1")
    response = client.post("/api/watchlist/1")

    assert response.status_code == 200
    assert response.json["message"] == "Movie is already in your watchlist."


def test_unknown_movie_returns_404(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    response = client.post("/api/watchlist/999")

    assert response.status_code == 404
    assert response.json["error"] == "Movie not found"


def test_get_watchlist(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    client.post("/api/watchlist/1")
    response = client.get("/api/watchlist")

    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["movies"][0]["title"] == "The Last Horizon"


def test_remove_movie_from_watchlist(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    client.post("/api/watchlist/1")
    response = client.delete("/api/watchlist/1")

    assert response.status_code == 200
    assert response.json["movie"]["watchlisted"] is False


def test_watchlist_is_session_specific(client, monkeypatch):
    monkeypatch.setattr(
        "services.watchlist.app.routes.get_movie",
        fake_get_movie,
    )

    first_client = client
    first_client.post("/api/watchlist/1")

    second_client = first_client.application.test_client()
    response = second_client.get("/api/watchlist")

    assert response.status_code == 200
    assert response.json["count"] == 0
