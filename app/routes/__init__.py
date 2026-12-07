from flask import Blueprint, jsonify, g
from app.models import User
from app.middleware.require_auth import require_auth

bp = Blueprint("main", __name__)


@bp.route("/health", methods=["GET"])
def health_check():
    return {"status": "ok"}, 200


@bp.route("/admin/server-health", methods=["GET"])
@require_auth
def health():
    user = User.query.get(g.current_user_id)
    if user is None:
        return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
    if user.role != "admin":
        return jsonify({"code": "FORBIDDEN", "message": "Forbidden access"}), 403
    return {"status": "ok"}, 200


@bp.route("/sales", methods=["POST"])
@require_auth
def create_sale():
    return jsonify({"status": "ok"})


@bp.route("/profile", methods=["GET"])
@require_auth
def get_profile():
    user = User.query.get(g.current_user_id)
    if user is None:
        return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
    profile = {"username": user.username, "created_at": user.created_at}
    return jsonify(profile), 200
