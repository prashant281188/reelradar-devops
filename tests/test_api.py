
def test_api_lists_movies(client):
    response = client.get("/api/movies")

    assert response.status_code == 200
    data = response.get_json()

    assert data["count"] == 8
    assert data["movies"][0]["title"] == "The Last Horizon"
    assert "Sci-Fi" in data["genres"]


def test_api_search_movies(client):
    response = client.get("/api/movies?q=Velvet")

    assert response.status_code == 200
    data = response.get_json()

    assert data["count"] == 1
    assert data["movies"][0]["title"] == "Velvet Shadows"


def test_api_filter_movies_by_genre(client):
    response = client.get("/api/movies?genre=Sci-Fi")

    assert response.status_code == 200
    movies = response.get_json()["movies"]

    titles = [movie["title"] for movie in movies]

    assert "The Last Horizon" in titles
    assert "Orbit 9" in titles
    assert "Velvet Shadows" not in titles


def test_api_movie_details(client):
    response = client.get("/api/movies/1")

    assert response.status_code == 200
    movie = response.get_json()["movie"]

    assert movie["title"] == "The Last Horizon"
    assert movie["genre"] == "Sci-Fi"


def test_api_unknown_movie_returns_404(client):
    response = client.get("/api/movies/9999")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Movie not found"


def test_api_add_to_watchlist(client):
    response = client.post("/api/watchlist/1")

    assert response.status_code == 201
    assert response.get_json()["movie"]["watchlisted"] is True


def test_api_watchlist_returns_saved_movies(client):
    client.post("/api/watchlist/1")

    response = client.get("/api/watchlist")

    assert response.status_code == 200
    data = response.get_json()

    assert data["count"] == 1
    assert data["movies"][0]["title"] == "The Last Horizon"


def test_api_remove_from_watchlist(client):
    client.post("/api/watchlist/1")

    response = client.delete("/api/watchlist/1")

    assert response.status_code == 200
    assert response.get_json()["movie"]["watchlisted"] is False

    watchlist = client.get("/api/watchlist").get_json()
    assert watchlist["count"] == 0


def test_api_duplicate_watchlist_add_is_safe(client):
    first = client.post("/api/watchlist/1")
    second = client.post("/api/watchlist/1")

    assert first.status_code == 201
    assert second.status_code == 200

    watchlist = client.get("/api/watchlist").get_json()
    assert watchlist["count"] == 1


def test_api_cors_allows_configured_frontend(client):
    response = client.get(
        "/api/movies",
        headers={"Origin": "http://localhost:8080"},
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == (
        "http://localhost:8080"
    )
    assert response.headers["Access-Control-Allow-Credentials"] == "true"
