import jwt
from flask import Blueprint, jsonify, request, current_app, g
from datetime import datetime, timedelta, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import User, Company
from app.middleware.require_auth import require_auth
from app.extensions import db
from math import ceil 
bp = Blueprint("main", __name__)
from dotenv import load_dotenv

@bp.route("/ping", methods=["GET"])
def ping():
    return "ok"

@bp.route("/admin/server-health", methods=["GET"])
@require_auth
def health():
    user = User.query.get(g.current_user_id)
    if user.role != "admin":
        return jsonify({"code":"VALIDATION_ERROR", "message": "Forbidden access"}), 403
    if user.role == "admin":
        return {'status':'ok'}, 200

@bp.route("/sales", methods=["POST"])    
@require_auth
def create_sale():
    return jsonify({"status":"ok"})
    
@bp.route("/profile", methods=["GET"]) 
@require_auth
def get_profile():
    user = User.query.get(g.current_user_id)
    profile = {"username": user.username, "created_at": user.created_at}
    return jsonify(profile), 200 
    
