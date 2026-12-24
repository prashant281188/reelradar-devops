
import os

import click
from flask import Flask

from .config import CONFIG_BY_NAME
from .db import db, migrate
from .models import seed_movies


def create_app(config_name=None, test_config=None):
    """Create and configure the ReelRadar Flask application."""

    app = Flask(__name__, instance_relative_config=True)

    selected_config = config_name or os.getenv(
        "APP_ENV",
        "development",
    )

    config_class = CONFIG_BY_NAME.get(
        selected_config,
        CONFIG_BY_NAME["development"],
    )

    app.config.from_object(config_class)

    if test_config:
        app.config.update(test_config)

    app.config["APP_ENV"] = selected_config

    os.makedirs(app.instance_path, exist_ok=True)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = (
            "sqlite:///"
            + os.path.join(app.instance_path, "reelradar.sqlite3")
        )

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models before migrations inspect the metadata.
    from . import models  # noqa: F401
    from .api import api
    from .routes import main

    app.register_blueprint(main)
    app.register_blueprint(api)

    @app.cli.command("seed-db")
    def seed_db_command():
        """Seed the movie catalogue."""
        inserted = seed_movies()
        click.echo(f"Inserted {inserted} new movies.")

    return app
