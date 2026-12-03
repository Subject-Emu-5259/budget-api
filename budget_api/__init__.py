import os

from flask import Flask

from .extensions import db, migrate


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    from config import config_by_name
    config_class = config_by_name.get(config_name, config_by_name["development"])

    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401  (register models for migrations)
    from .cli import register_commands
    register_commands(app)
    from .main.routes import main_bp
    from .auth import auth_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    return app
