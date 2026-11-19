from flask import Flask, Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app.models import User
from app.extensions import db

bp = Blueprint("main", __name__)

@bp.route("/ping", methods=["GET"])
def ping():
    return "ok"

@bp.route("/health", methods=["GET"])
def health():
    return {'status':'ok'}, 200

@bp.route("/register", methods=["POST"])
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
    user = User(username=username, password_hash=password_hash)

    db.session.add(user)
    db.session.commit()
    return jsonify({"code": "ACCOUNT_CREATED", "message": "Account successfully created."}), 201

    
    