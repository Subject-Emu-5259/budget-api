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
    print("APP_ENV_NAME =", app.config.get("APP_ENV_NAME"))
    db.init_app(app)
    migrate.init_app(app, db)

    from .main.routes import main_bp
    app.register_blueprint(main_bp)

    return app
