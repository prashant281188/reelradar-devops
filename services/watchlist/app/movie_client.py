import os

import requests


class MovieServiceError(Exception):
    """Raised when the Movie Service cannot be reached."""


def get_movie(movie_id):
    """Retrieve movie details from the Movie Service."""

    base_url = os.getenv(
        "MOVIE_SERVICE_URL",
        "http://localhost:5001",
    ).rstrip("/")

    try:
        response = requests.get(
            f"{base_url}/api/movies/{movie_id}",
            timeout=3,
        )
    except requests.RequestException as exc:
        raise MovieServiceError(
            "Movie Service is unavailable."
        ) from exc

    if response.status_code == 404:
        return None

    if response.status_code != 200:
        raise MovieServiceError(
            f"Movie Service returned HTTP {response.status_code}."
        )

    try:
        return response.json()["movie"]
    except (ValueError, KeyError, TypeError) as exc:
        raise MovieServiceError(
            "Movie Service returned an invalid response."
        ) from exc
