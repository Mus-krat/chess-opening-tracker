"""Shared, unbound extension instances for the Chess Opening Tracker.

Created once at module level with no app attached. The application
factory binds them to a specific app via init_app().
"""

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
