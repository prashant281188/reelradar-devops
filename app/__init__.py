import os
from flask import Flask

from .config import CONFIG_BY_NAME
from .routes import main


def create_app(config_name=None):
    """Application factory for the ReelRadar Flask application."""
    app = Flask(__name__, instance_relative_config=True)

    selected_config = config_name or os.getenv("APP_ENV", "development")
    config_class = CONFIG_BY_NAME.get(selected_config, CONFIG_BY_NAME["development"])
    app.config.from_object(config_class)
    app.config["APP_ENV"] = selected_config

    os.makedirs(app.instance_path, exist_ok=True)
    app.register_blueprint(main)

    return app
