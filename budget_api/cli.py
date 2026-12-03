import click
from flask import current_app
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import User


def register_commands(app):
    @app.cli.command("create-admin")
    @click.argument("email")
    @click.argument("password")
    def create_admin(email, password):
        """Create or promote a user to admin (CLI only, not an HTTP endpoint)."""
        with app.app_context():
            user = User.query.filter_by(email=email.strip().lower()).first()
            if user is None:
                user = User(email=email.strip().lower(), password_hash=generate_password_hash(password))
                db.session.add(user)
            user.role = "admin"
            db.session.commit()
            click.echo(f"Admin user ready: {user.email} (role={user.role}, id={user.id})")
