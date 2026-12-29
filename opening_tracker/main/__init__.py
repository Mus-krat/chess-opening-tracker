from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__)


@main_bp.get("/ping")
def ping():
    return "pong"


@main_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200
