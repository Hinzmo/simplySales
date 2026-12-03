from flask import Flask, g, jsonify, request, current_app, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt
#from app.extensions import limiter
from app.models import User
from app.extensions import db

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"code":"VALIDATION_ERROR", "message": "Bad request."}), 400
    username = data.get("username")
    password= data.get("password")
    existing = User.query.filter_by(username=username).first()
    
    if not username or len(username) < 8:
        return jsonify({"code":"VALIDATION_ERROR", "message":"Username required and must be at least 8 characters long."}), 400
    if existing is not None:
        return jsonify({"code":"VALIDATION_ERROR", "message":"Username already exists"}), 409
    if not password or len(password) < 8:
        return jsonify({"code":"VALIDATION_ERROR", "message":"Password must be at least 8 characters long."}), 400
        
    
    password_hash = generate_password_hash(password)
    user = User(username=username, password_hash=password_hash, role="user")

    db.session.add(user)
    db.session.commit()
    return jsonify({"code": "ACCOUNT_CREATED", "message": "Account successfully created."}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    role = data.get("role")
    if username is None or password is None:
        return jsonify({"code": "AUTHENTICATION_ERROR", "message": "Username and password required."}), 400

    user = User.query.filter_by(username=username).first()
    if user is None:
        return jsonify({"code":"AUTHENTICATION_ERROR", "message": "Username and password required." }), 401
    
    password_hash = check_password_hash(user.password_hash, password)
    
    if not password_hash:
        return jsonify({"code":"AUTHENTICATION_ERROR", "message": "Username or password incorrect." }), 401
 
    
    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=current_app.config["JWT_LIFETIME_SECONDS"]
    )
    payload = {
        "sub": user.id,
        "exp": expires_at,
        "role": user.role
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({"access_token": token}), 200

