import pytest

from app import create_app
from app.db import db
from app.models import seed_movies


@pytest.fixture()
def app(tmp_path):
    database_path = tmp_path / "test_reelradar.sqlite3"

    test_app = create_app(
        "testing",
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
            "SECRET_KEY": "test-only-secret",
        },
    )

    with test_app.app_context():
        db.create_all()
        seed_movies()

    yield test_app

    with test_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
