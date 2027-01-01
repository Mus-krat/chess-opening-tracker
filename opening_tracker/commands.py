"""Custom Flask CLI commands.

These run from a trusted shell by someone with server access, e.g.
`flask --app opening_tracker promote-admin <email>`. They are deliberately
not exposed over HTTP, so a user's role can never be changed by a client
request body.
"""
import click
from flask.cli import with_appcontext

from .extensions import db
from .models import User


@click.command("promote-admin")
@click.argument("email")
@with_appcontext
def promote_admin(email):
    """Set an existing user's role to "admin", looked up by email."""
    normalized = email.strip().lower()
    user = User.query.filter_by(email=normalized).first()
    if user is None:
        raise click.ClickException(f"No user found with email {normalized!r}.")
    user.role = "admin"
    db.session.commit()
    click.echo(f"Promoted {user.email} (id {user.id}) to role {user.role!r}.")


def register_commands(app):
    """Attach custom CLI commands to the Flask app."""
    app.cli.add_command(promote_admin)
