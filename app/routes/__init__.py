import jwt
from flask import Blueprint, jsonify, request, current_app
from datetime import datetime, timedelta, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import User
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


@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if username is None or password is None:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Username and password required."}), 400

    user = User.query.filter_by(username=username).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"code": "VALIDATION_ERROR"}), 401

    # success path: build token
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=current_app.config["JWT_LIFETIME_MINUTES"]
    )

    payload = {
        "sub": str(user.id),
        "role": "user",
        "exp": expires_at
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({"access_token": token}), 200       
        
         
    #if username or password is wrong return same generic 401, invalid credentials to avoid guessing
    
    #If everything is correct return simple {"status" : "ok"}
    

