from flask import Flask
from app.extensions import db, migrate
from app.routes import bp
from app.config import Dev, Testing, Production
import os
from dotenv import load_dotenv

load_dotenv
app.config["JWT_SECRET"] = os.environ["JWT_SECRET"]
def create_app(config_name: str = "development"):
    app = Flask(__name__)
    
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

    app.register_blueprint(bp)

    return app