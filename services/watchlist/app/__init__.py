import os

from flask import Flask

from .db import db


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "local-development-only-change-me",
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # Import models before registering routes.
    from . import models  # noqa: F401
    from .routes import watchlist_api

    app.register_blueprint(watchlist_api)

    return app
