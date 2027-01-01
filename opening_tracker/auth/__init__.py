"""Authentication blueprint.

Security note: user passwords are never stored in plaintext. Registration
stores them with Werkzeug generate_password_hash (scrypt), and any future
login or verification must use check_password_hash only; the scrypt hash is
one-way and is never reversed or compared directly.
"""
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User
from .decorators import token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

EMAIL_MAX = 255
PASSWORD_MIN = 8
PASSWORD_MAX = 255


def _error(code, message, status, errors=None):
    payload = {"code": code, "message": message}
    if errors is not None:
        payload["errors"] = errors
    return jsonify(payload), status


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error(
            "BAD_REQUEST",
            "Invalid request data.",
            400,
            {"body": ["Request body must be a JSON object."]},
        )

    errors = {}

    email = data.get("email")
    if email is None:
        errors["email"] = ["This field is required."]
    elif not isinstance(email, str):
        errors["email"] = ["Must be a string."]
    else:
        email = email.strip().lower()
        if not 1 <= len(email) <= EMAIL_MAX:
            errors["email"] = [f"Must be between 1 and {EMAIL_MAX} characters."]

    password = data.get("password")
    if password is None:
        errors["password"] = ["This field is required."]
    elif not isinstance(password, str):
        errors["password"] = ["Must be a string."]
    elif len(password) < PASSWORD_MIN:
        errors["password"] = [f"Must be at least {PASSWORD_MIN} characters."]
    elif len(password) > PASSWORD_MAX:
        errors["password"] = [f"Must be at most {PASSWORD_MAX} characters."]

    if errors:
        return _error("BAD_REQUEST", "Invalid request data.", 400, errors)

    if User.query.filter_by(email=email).first() is not None:
        return _error("CONFLICT", "Email is already registered.", 409)

    user = User(email=email, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()

    return (
        jsonify(
            {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error("UNAUTHORIZED", "Invalid email or password.", 401)

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return _error("UNAUTHORIZED", "Invalid email or password.", 401)

    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return _error("UNAUTHORIZED", "Invalid email or password.", 401)

    now = datetime.now(timezone.utc)
    lifetime_minutes = current_app.config["JWT_ACCESS_LIFETIME_MINUTES"]
    payload = {
        "sub": str(user.id),
        "role": "user",
        "iat": now,
        "exp": now + timedelta(minutes=lifetime_minutes),
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
    return jsonify({"access_token": token}), 200


@auth_bp.get("/me")
@token_required
def me():
    user = g.current_user
    return (
        jsonify(
            {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
        ),
        200,
    )


@auth_bp.patch("/me")
@token_required
def update_me():
    user = g.current_user
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not ({"email"} & data.keys()):
        return _error(
            "BAD_REQUEST",
            "Nothing to update.",
            400,
            {"body": ["Provide at least one updatable field: email."]},
        )

    errors = {}
    new_email = None
    email = data["email"]
    if not isinstance(email, str):
        errors["email"] = ["Must be a string."]
    else:
        email = email.strip().lower()
        if not 1 <= len(email) <= EMAIL_MAX:
            errors["email"] = [f"Must be between 1 and {EMAIL_MAX} characters."]
        else:
            new_email = email

    if errors:
        return _error("BAD_REQUEST", "Invalid request data.", 400, errors)

    if new_email != user.email:
        existing = User.query.filter_by(email=new_email).first()
        if existing is not None and existing.id != user.id:
            return _error("CONFLICT", "Email is already registered.", 409)
        user.email = new_email
        db.session.commit()

    return (
        jsonify(
            {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
        ),
        200,
    )
