import pytest

from services.movie.app import create_app
from services.movie.app.db import db
from services.movie.app.models import Movie

@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()

        db.session.add_all([
            Movie(
                title="The Last Horizon",
                year=2025,
                genre="Sci-Fi",
                description="A deep-space expedition.",
                rating=8.7,
                tag="EDITOR'S PICK",
                art="poster-horizon",
            ),
            Movie(
                title="Velvet Shadows",
                year=2024,
                genre="Thriller",
                description="A journalist follows a trail of clues.",
                rating=8.3,
                tag="TRENDING",
                art="poster-velvet",
            ),
        ])

        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert response.json["service"] == "movie"


def test_list_movies(client):
    response = client.get("/api/movies")

    assert response.status_code == 200
    assert response.json["count"] == 2


def test_search_movies(client):
    response = client.get("/api/movies?q=Horizon")

    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["movies"][0]["title"] == "The Last Horizon"


def test_filter_movies_by_genre(client):
    response = client.get("/api/movies?genre=Sci-Fi")

    assert response.status_code == 200
    assert response.json["count"] == 1


def test_get_movie_details(client):
    response = client.get("/api/movies/1")

    assert response.status_code == 200
    assert response.json["movie"]["title"] == "The Last Horizon"


def test_unknown_movie_returns_404(client):
    response = client.get("/api/movies/999")

    assert response.status_code == 404
