"""Configuration classes for the Chess Opening Tracker.

load_dotenv() runs at import time (top of this module), before any config
class body reads os.environ, so .env values are available and we avoid the
"read the environment before dotenv loads" trap.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Settings shared across every environment."""

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ACCESS_LIFETIME_MINUTES = 60


class DevelopmentConfig(BaseConfig):
    """Local development: DATABASE_URL if set, else the dev SQLite file."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///dev.db")


class TestingConfig(BaseConfig):
    """Automated tests: DATABASE_URL required (no silent SQLite fallback)."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]


class ProductionConfig(BaseConfig):
    """Production: DATABASE_URL required; debug off."""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
