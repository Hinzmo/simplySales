from flask import Blueprint, jsonify, g

from app.extensions import db
from app.middleware.require_auth import require_auth
from app.models import User

bp = Blueprint("main", __name__)


@bp.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok"}), 200


@bp.route("/ping", methods=["GET"])
def ping():
    return "ok", 200


@bp.route("/admin/server-health", methods=["GET"])
@require_auth
def health():
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
    if user.role != "admin":
        return jsonify({"code": "FORBIDDEN", "message": "Forbidden access"}), 403
    return jsonify({"status": "ok"}), 200


@bp.route("/sales", methods=["POST"])
@require_auth
def create_sale():
    return jsonify({"status": "ok"}), 200


@bp.route("/profile", methods=["GET"])
@require_auth
def get_profile():
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
    profile = {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
    return jsonify(profile), 200

