"""The main blueprint: app-level / ops routes (health checks, root)."""

from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.get("/ping")
def ping():
    """Minimal liveness check, used here to prove the blueprint is wired."""
    return "pong"
