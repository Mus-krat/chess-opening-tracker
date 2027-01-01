"""Admin blueprint: routes that require the admin role.

Authentication (a valid token) is enforced by token_required; authorization
(the admin role) is checked inside each view against g.current_user.role,
which comes from the database, never from the request.
"""
from flask import Blueprint, g, jsonify

from ..auth.decorators import token_required
from ..models import User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _forbidden():
    return (
        jsonify({"code": "FORBIDDEN", "message": "Admin privileges required."}),
        403,
    )


@admin_bp.get("/users")
@token_required
def list_users():
    # Role check (authorization): g.current_user was set by token_required
    # from the DB, so this trusts server state, not the request.
    if g.current_user.role != "admin":
        return _forbidden()

    users = User.query.order_by(User.id).all()
    return (
        jsonify(
            {
                "users": [
                    {
                        "id": u.id,
                        "email": u.email,
                        "role": u.role,
                        "created_at": u.created_at.isoformat(),
                    }
                    for u in users
                ]
            }
        ),
        200,
    )
