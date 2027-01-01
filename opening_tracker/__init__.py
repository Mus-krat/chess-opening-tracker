"""Application factory for the Chess Opening Tracker."""

from flask import Flask

from .config import config_by_name
from .extensions import db, migrate


def create_app(config_name="development"):
    """Build and configure the Flask application.

    config_name selects a config class from config_by_name; that class
    (loaded via config.py, which reads .env) provides the database URI,
    JWT secret, and debug settings.
    """
    app = Flask(__name__)

    # Load the selected config class (secrets come from .env via config.py).
    app.config.from_object(config_by_name[config_name])
    app.config["CONFIG_NAME"] = config_name

    # Bind the shared extensions to THIS app instance.
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401

    # Register blueprints inside the factory, not at import time.
    from .main import main_bp
    app.register_blueprint(main_bp)

    from .auth import auth_bp
    app.register_blueprint(auth_bp)

    from .admin import admin_bp
    app.register_blueprint(admin_bp)

    # Register custom CLI commands (e.g. promote-admin).
    from .commands import register_commands
    register_commands(app)

    return app
