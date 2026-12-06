import os
from typing import Optional
from dotenv import load_dotenv
from flask import Flask, jsonify
from werkzeug.security import generate_password_hash

from app.config import Dev, Testing, Production
from app.extensions import db, migrate
from app.routes import bp as main_bp
from app.routes.auth import auth_bp
from app.routes.companies import companies_bp


def create_app(config_name: Optional[str] = None):
    load_dotenv()

    app = Flask(__name__)

    @app.errorhandler(400)
    def handle_error_400(error):
        return jsonify({
            "code": "BAD_REQUEST",
            "message": getattr(error, "description", "Bad request."),
        }), 400

    @app.errorhandler(403)
    def handle_error_403(error):
        return jsonify({
            "code": "FORBIDDEN",
            "message": "You don't have access to this resource.",
        }), 403

    @app.errorhandler(404)
    def handle_error_404(error):
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Not found.",
        }), 404

    config_name = config_name or os.environ.get("APP_ENV", "development")
    config_map = {
        "development": Dev,
        "testing": Testing,
        "production": Production,
    }

    if config_name not in config_map:
        raise ValueError(f"Invalid config_name '{config_name}'. Expected one of {list(config_map)}.")

    app.config.from_object(config_map[config_name])

    if not app.config.get("JWT_SECRET_KEY"):
        raise RuntimeError("JWT_SECRET_KEY environment variable must be set.")
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("SQLALCHEMY_DATABASE_URI environment variable must be set.")

    from app import models

    db.init_app(app)
    migrate.init_app(app, db)

    @app.cli.command("create-admin")
    def create_admin():
        existing = models.User.query.filter_by(username="admin").first()
        if existing:
            print("Admin user already exists.")
            return
        admin_password = os.environ.get("ADMIN_PASSWORD", "admin")
        user = models.User(
            username="admin",
            password_hash=generate_password_hash(admin_password),
            role="admin",
        )
        db.session.add(user)
        db.session.commit()
        print("Admin user created.")

    app.register_blueprint(main_bp, url_prefix="")
    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(companies_bp, url_prefix="")

    return app
