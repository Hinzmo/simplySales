from flask import Blueprint, jsonify, request, g
from math import ceil
from app.models import Company, User
from app.middleware.require_auth import require_auth
from app.extensions import db


companies_bp = Blueprint("companies", __name__)


@companies_bp.route("/companies", methods=["POST"])
@require_auth
def create_company():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {
                "name": ["This field is required"],
                "revenue": ["Revenue must be an integer"],
            },
        }), 400

    name = data.get("name")
    contact = data.get("contact")
    revenue = data.get("revenue")
    owner = g.current_user_id

    if not name or not contact or revenue is None:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {
                "name": ["This field is required"],
            },
        }), 400
    if isinstance(revenue, bool) or not isinstance(revenue, int):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {
                "revenue": ["Revenue must be an integer"],
            },
        }), 400

    company = Company(
        name=name,
        contact=contact,
        revenue=revenue,
        owner_id=owner,
    )
    db.session.add(company)
    db.session.commit()

    return jsonify({
        "id": company.id,
        "name": company.name,
        "contact": company.contact,
        "revenue": company.revenue,
        "owner_id": company.owner_id,
    }), 201


@companies_bp.route("/companies", methods=["GET"])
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
                "fields": {"page": ["Must be a positive integer"]},
            }
            return jsonify(error), 400
    except ValueError:
        error = {
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {"page": ["Must be a positive integer"]},
        }
        return jsonify(error), 400

    # validate per_page
    try:
        per_page = int(per_page_raw)
        if per_page < 1:
            error = {
                "code": "VALIDATION_ERROR",
                "message": "Request Validation Error",
                "fields": {"per_page": ["Must be a positive integer"]},
            }
            return jsonify(error), 400
    except ValueError:
        error = {
            "code": "VALIDATION_ERROR",
            "message": "Request Validation Error",
            "fields": {"per_page": ["Must be a positive integer"]},
        }
        return jsonify(error), 400

    offset = (page - 1) * per_page

    base_query = Company.query.filter_by(owner_id=g.current_user_id)
    total = base_query.count()
    pages = ceil(total / per_page) if total > 0 else 1

    companies = (
        base_query
        .order_by(Company.id.asc())
        .limit(per_page)
        .offset(offset)
        .all()
    )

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

    response_body = {
        "items": items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }

    return jsonify(response_body), 200


@companies_bp.route("/companies/<int:company_id>", methods=["GET"])
@require_auth
def get_by_id(company_id):
    if not company_id:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Company id required."}), 400
    company = ownership_check(company_id)
    if company is None:
        return jsonify({"code": "NOT_FOUND", "message": "Not found."}), 404

    return jsonify({
        "id": company.id,
        "name": company.name,
        "contact": company.contact,
        "revenue": company.revenue,
        "owner_id": company.owner_id,
    }), 200


@companies_bp.route("/companies/<int:company_id>", methods=["PATCH"])
@require_auth
def update_account(company_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"code": "VALIDATION_ERROR", "message": "Request Validation Error"}), 400

    company = ownership_check(company_id)
    if company is None:
        return jsonify({"code": "NOT_FOUND", "message": "Not found."}), 404

    if "name" in data:
        if not data["name"]:
            return jsonify({"code": "VALIDATION_ERROR", "message": "Name cannot be empty."}), 400
        company.name = data["name"]
    if "contact" in data:
        company.contact = data["contact"]
    if "revenue" in data:
        if isinstance(data["revenue"], bool) or not isinstance(data["revenue"], int):
            return jsonify({"code": "VALIDATION_ERROR", "message": "Revenue must be an integer."}), 400
        company.revenue = data["revenue"]
    db.session.commit()

    return jsonify({
        "id": company.id,
        "name": company.name,
        "contact": company.contact,
        "revenue": company.revenue,
        "owner_id": company.owner_id,
    }), 200


@companies_bp.route("/companies/<int:company_id>", methods=["DELETE"])
@require_auth
def delete_account(company_id):
    company = ownership_check(company_id)
    if company is None:
        return jsonify({"code": "NOT_FOUND", "message": "Not found."}), 404

    db.session.delete(company)
    db.session.commit()
    return "", 204


def ownership_check(company_id):
    company = Company.query.filter_by(id=company_id).first()
    if company is None:
        return None
    user = User.query.get(g.current_user_id)
    if user is None:
        return None
    if user.role == "admin":
        return company
    if company.owner_id == g.current_user_id:
        return company
    return None
