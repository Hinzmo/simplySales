from flask import Flask
from app.extensions import db, migrate
from app.config import Dev, Testing, Production
import os
from dotenv import load_dotenv

from app.routes import bp as main_bp   # 👈 import the blueprint object

def create_app(config_name: str = "development"):
    load_dotenv()

    app = Flask(__name__)
    app.config["JWT_SECRET"] = os.environ["JWT_SECRET"]

    config_map = {
        "development": Dev,
        "testing": Testing,
        "production": Production
    }
    config_class = config_map[config_name]

    app.config.from_object(config_class)
    print("DB URI at runtime:", app.config.get("SQLALCHEMY_DATABASE_URI"))

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    # ❌ delete your ping_bp / health_bp Blueprints
    # ✅ register the real blueprint that has routes
    app.register_blueprint(main_bp, url_prefix="")  # so /ping and /health are at the root

    return app