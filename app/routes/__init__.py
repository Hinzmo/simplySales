import jwt
from flask import Blueprint, jsonify, request, current_app, g
from datetime import datetime, timedelta, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import User, Company
from app.middleware.require_auth import require_auth
from app.extensions import db
from math import ceil 
bp = Blueprint("main", __name__)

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
    
@bp.route("/companies", methods=["POST"])
@require_auth
def create_company():
    data = request.get_json()
    if not data:
        return {"code": "VALIDATION_ERROR",
  "message": "Request Validation Error",
  "fields": {
    "name": ["This field is required"],
    "revenue": ["Revenue must be an integer"]
  }}
        
    name = data.get("name")
    contact = data.get("contact")
    revenue = data.get("revenue")
    owner = g.current_user_id
    if not name or not contact or revenue is None:
        return jsonify({
    "code": "VALIDATION_ERROR",
    "message": "Request Validation Error",
    "fields": {
        "name": ["This field is required"]
    }}), 400 
    company = Company(
        name=name,
        contact=contact,
        revenue=revenue,
        owner_id=owner
    )
    db.session.add(company)
    db.session.commit()
    
    return jsonify({"name": company.name,
                    "contact": company.contact,
                    "revenue": company.revenue,
                    "owner_id": company.owner_id}), 201

@bp.route("/companies", methods=["GET"])
@require_auth
def list_all():
    page_raw = request.args.get("page", "1")
    per_page_raw = request.args.get("per_page", "10")

    # validate page
    try:
        page = int(page_raw)
        if page < 1:
            error = {
                "code": "VALIDATION_ERROR",
                "message": "Request Validation Error",
                "fields": {
                    "page": ["Must be a positive integer"]
                }
            }
            return jsonify(error), 400
    except ValueError:
        error = {
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {
                "page": ["Must be a positive integer"]
            }
        }
        return jsonify(error), 400

    # validate per_page
    try:
        per_page = int(per_page_raw)
        if per_page < 1:
            error = {
                "code":"VALIDATION_ERROR",
                "message": "Request Validation Error",
                "fields": {
                    "per_page": ["Must be a positive integer"]
                }
            }
            return jsonify(error), 400
    except ValueError:
        error = {
            "code": "VALIDATION_ERROR",
            "message":"Request Validation Error",
            "fields": {
                "per_page": ["Must be a positive integer"]
            }
        }
        return jsonify(error), 400

    # (for now) still your old query
    offset = (page - 1) * per_page

    base_query = Company.query.filter_by(owner_id=g.current_user_id)
    companies = (
        base_query.order_by(Company.id.asc())
        .limit(per_page)
        .offset(offset)
        .all()
)   
    total = base_query.count()
    pages = ceil(total / per_page) if total > 0 else 1
    
    
    companies = (
    base_query
    .order_by(Company.id.asc())
    .limit(per_page)
    .offset(offset)
    .all()
)

# 6) items list
    items = [
        {
            "id": c.id,
            "name": c.name,
            "contact": c.contact,
            "revenue": c.revenue,
            "owner_id": c.owner_id,
        }
        for c in companies
    ]

    # 7) response with metadata
    response_body = {
        "items": items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }

    return jsonify(response_body), 200
       
from app.models import Company # Make sure to import Company

@bp.route("/companies/<int:company_id>", methods=["GET"])
@require_auth
def get_by_id(company_id):
        error = {
            "code": "FORBIDDEN",
            "message": "You do not have access to this company."
        }, 403 
        if not company_id:
            return error, 403
        company = ownership_check(company_id)
        if company is None:
            return jsonify({"code":"NOT_FOUND", "message": "Not found."}), 404
        return jsonify({"name": company.name,
                    "contact": company.contact}), 200

   
@bp.route("/companies/<int:company_id>", methods=["PATCH"])
@require_auth
def update_account(company_id):
    data = request.get_json()
    
    error_body = {
        "code": "FORBIDDEN",
        "message": "You do not have access to this company."
        }
    
    company = ownership_check(company_id)
    
    if ownership_check(company) != True:
        return jsonify(error_body), 403
    
    if company is None:
        return jsonify({"code":"NOT_FOUND","message":"Not found."}), 404
    if "name" in data:
        company.name = data["name"] 
    if "contact" in data:
        company.contact = data["contact"]
    if "revenue" in data:
        company.revenue = data["revenue"]

        db.session.commit()

    return jsonify({
        "id": company.id,
        "name": company.name,
        "contact": company.contact,
        "revenue": company.revenue,
        "owner_id": company.owner_id,
        }), 200

@bp.route("/companies/<int:company_id>", methods=["DELETE"])
@require_auth
def delete_account(company_id):
    company = ownership_check(company_id)
    if company is None:
        return jsonify({"code":"NOT_FOUND", "message":"Not found."}), 404
    
    db.session.delete(company)
    db.session.commit()
    return "", 204

def ownership_check(company_id):
   company = Company.query.filter_by(id=company_id).first()
   if company is None:
       return None
   user = User.query.get(g.current_user_id)
   if user.role == "admin":
       return company
   if company.owner_id == g.current_user_id:
       return company
   else:
       return None   