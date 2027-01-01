"""Authentication decorators for protecting routes."""
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from ..extensions import db
from ..models import User


def _unauthorized():
    return (
        jsonify({"code": "UNAUTHORIZED", "message": "Authentication required."}),
        401,
    )


def token_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        parts = header.split()
        if len(parts) != 2 or parts[0] != "Bearer" or not parts[1]:
            return _unauthorized()

        try:
            payload = jwt.decode(
                parts[1],
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
            )
        except jwt.ExpiredSignatureError:
            return (
                jsonify({"code": "TOKEN_EXPIRED", "message": "Token has expired."}),
                401,
            )
        except jwt.PyJWTError:
            return _unauthorized()

        try:
            user_id = int(payload.get("sub"))
        except (TypeError, ValueError):
            return _unauthorized()

        user = db.session.get(User, user_id)
        if user is None:
            return _unauthorized()

        g.current_user = user
        return view(*args, **kwargs)

    return wrapper
