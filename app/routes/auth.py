from flask import jsonify, request, current_app, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt
from app.models import User
from app.extensions import db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"code": "VALIDATION_ERROR", "message": "Bad request."}), 400
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or len(username) < 8:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Username required and must be at least 8 characters long.",
        }), 400
    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Password must be at least 8 characters long.",
        }), 400

    existing = User.query.filter_by(username=username).first()
    if existing is not None:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Username already exists"}), 409

    password_hash = generate_password_hash(password)
    user = User(username=username, password_hash=password_hash, role="user")

    db.session.add(user)
    db.session.commit()
    return jsonify({"code": "ACCOUNT_CREATED", "message": "Account successfully created."}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"code": "AUTHENTICATION_ERROR", "message": "Username and password required."}), 400
    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"code": "AUTHENTICATION_ERROR", "message": "Username and password required."}), 400

    user = User.query.filter_by(username=username).first()
    if user is None:
        return jsonify({"code": "AUTHENTICATION_ERROR", "message": "Username or password incorrect."}), 401

    password_hash = check_password_hash(user.password_hash, password)
    if not password_hash:
        return jsonify({"code": "AUTHENTICATION_ERROR", "message": "Username or password incorrect."}), 401

    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=current_app.config["JWT_LIFETIME_SECONDS"]
    )
    payload = {
        "sub": str(user.id),
        "exp": expires_at,
        "role": user.role,
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )

    return jsonify({"access_token": token}), 200
