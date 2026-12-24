import os

from flask import Flask

from .config import CONFIG_BY_NAME
from .db import close_db, init_db_command, seed_db_command
from .routes import main


def create_app(config_name=None):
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
    app.config["APP_ENV"] = selected_config

    os.makedirs(app.instance_path, exist_ok=True)

    if not app.config.get("DATABASE_PATH"):
        app.config["DATABASE_PATH"] = os.path.join(
            app.instance_path,
            "reelradar.sqlite3",
        )

    from . import db

    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)

    app.register_blueprint(main)

    return app