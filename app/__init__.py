from flask import Flask, current_app,jsonify
from app.extensions import db, migrate
from app.config import Dev, Testing, Production
import os
from dotenv import load_dotenv
from app.routes import bp as main_bp   
from app.routes.auth import auth_bp
import jwt
from werkzeug.security import generate_password_hash
from app.routes.companies import companies_bp

def create_app(config_name: str = "development"):
    load_dotenv()

    app = Flask(__name__)
    
    @app.errorhandler(400)
    def handle_error_400(error):
        error = {
        "code": "VALIDATION_ERROR",
        "message": "Request Validation Error",
        "fields": {
            "name": ["This field is required"],
            "revenue": ["Revenue must be an integer"]
        }}, jsonify(error), 400
        
    @app.errorhandler(403)
    def handle_error_403(error):
        error_body ={
        "code": "FORBIDDEN",
        "message": "You don't have access to this resource."}
        jsonify(error_body), 403 
    
    @app.errorhandler(404)
    def handle_error_404(error):
        error={
            "code": "NOT_FOUND",
            "message": "Not found."
        }            
        return jsonify(error), 404
        
    app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET_KEY"]
    app.config["JWT_LIFETIME_SECONDS"] = 900 
        
    config_map = {
        "development": Dev,
        "testing": Testing,
        "production": Production
    }
    
    config_class = config_map[config_name]
    app.config.from_object(config_class)
    
    print("DB URI at runtime:", app.config.get("SQLALCHEMY_DATABASE_URI"))
    
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    from app import models
    
    db.init_app(app)    
    migrate.init_app(app, db)
    @app.cli.command("create-admin")
    def create_admin():
        user = models.User(username="admin", password_hash=generate_password_hash("admin"), role="admin")
        db.session.add(user)
        db.session.commit()
    app.register_blueprint(main_bp, url_prefix="")
    app.register_blueprint(auth_bp, url_prefix="")  # or "/auth" if you want /auth/login etc.
    app.register_blueprint(companies_bp, url_prefix="")
    
    return app