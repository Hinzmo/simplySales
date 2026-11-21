import jwt
from flask import Blueprint, jsonify, request, current_app
from datetime import datetime, timedelta, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import User
from app.middleware.require_auth import require_auth
bp = Blueprint("main", __name__)

@bp.route("/ping", methods=["GET"])
def ping():
    return "ok"

@bp.route("/health", methods=["GET"])
def health():
    return {'status':'ok'}, 200

@bp.route("/sales", methods=["POST"])    
@require_auth
def create_sale():
    return jsonify({"status":"ok"})
    
        
         
    #if username or password is wrong return same generic 401, invalid credentials to avoid guessing
    
    #If everything is correct return simple {"status" : "ok"}
    

