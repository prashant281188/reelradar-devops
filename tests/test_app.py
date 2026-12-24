import pytest

from app import create_app
from app.db import init_db, seed_db


@pytest.fixture()
def app(tmp_path):
    app = create_app("testing")
    app.config.update(
        DATABASE_PATH=str(tmp_path / "test-reelradar.sqlite3"),
        TESTING=True,
    )

    with app.app_context():
        init_db()
        seed_db()

    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_home_page_renders_reelradar(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"reel" in response.data.lower()
    assert b"The Last Horizon" in response.data


def test_health_endpoint_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
    assert response.get_json()["application"] == "reelradar"


def test_catalogue_contains_seeded_movies(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Velvet Shadows" in response.data
    assert b"Neon District" in response.data


def test_movie_detail_page(client):
    response = client.get("/movies/1")

    assert response.status_code == 200
    assert b"The Last Horizon" in response.data
    assert b"deep-space expedition" in response.data.lower()


def test_unknown_movie_returns_404(client):
    response = client.get("/movies/9999")

    assert response.status_code == 404


def test_search_filters_movies_by_title(client):
    response = client.get("/?q=Velvet")

    assert response.status_code == 200
    assert b"Velvet Shadows" in response.data
    assert b"The Last Horizon" not in response.data


def test_genre_filter(client):
    response = client.get("/?genre=Sci-Fi")

    assert response.status_code == 200
    assert b"The Last Horizon" in response.data
    assert b"Orbit 9" in response.data
    assert b"Velvet Shadows" not in response.data


def test_add_movie_to_watchlist(client):
    response = client.post(
        "/watchlist/1/add",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"The Last Horizon" in response.data
    assert b"My watchlist" in response.data


def test_remove_movie_from_watchlist(client):
    client.post("/watchlist/1/add")

    response = client.post(
        "/watchlist/1/remove",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Your watchlist is waiting" in response.data


def test_duplicate_watchlist_add_is_safe(client):
    client.post("/watchlist/1/add")
    response = client.post(
        "/watchlist/1/add",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert response.data.count(b"The Last Horizon") >= 1