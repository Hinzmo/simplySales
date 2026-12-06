from math import ceil
from flask import Blueprint, jsonify, request, g

from app.extensions import db
from app.middleware.require_auth import require_auth
from app.models import Company, User

companies_bp = Blueprint("companies", __name__)

MAX_PER_PAGE = 100


def _serialize_company(company):
    return {
        "id": company.id,
        "name": company.name,
        "contact": company.contact,
        "revenue": company.revenue,
        "owner_id": company.owner_id,
    }


def _validation_error(fields):
    return jsonify({
        "code": "VALIDATION_ERROR",
        "message": "Request Validation Error",
        "fields": fields,
    }), 400


def _validate_company_payload(data, partial=False):
    fields = {}

    if not partial or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            fields["name"] = ["This field is required and must be a non-empty string"]

    if not partial or "contact" in data:
        contact = data.get("contact")
        if not isinstance(contact, str) or not contact.strip():
            fields["contact"] = ["This field is required and must be a non-empty string"]

    if not partial or "revenue" in data:
        revenue = data.get("revenue")
        if isinstance(revenue, bool) or not isinstance(revenue, int) or revenue < 0:
            fields["revenue"] = ["Revenue must be a non-negative integer"]

    return fields


def _get_authorized_company(company_id):
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return None, (jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401)

    company = db.session.get(Company, company_id)
    if company is None:
        return None, (jsonify({"code": "NOT_FOUND", "message": "Not found."}), 404)

    if user.role != "admin" and company.owner_id != g.current_user_id:
        return None, (jsonify({
            "code": "FORBIDDEN",
            "message": "You do not have access to this company.",
        }), 403)

    return company, None


def _parse_positive_int(raw_value, field_name, max_value=None):
    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        return None, _validation_error({field_name: ["Must be a positive integer"]})

    if value < 1:
        return None, _validation_error({field_name: ["Must be a positive integer"]})
    if max_value is not None and value > max_value:
        return None, _validation_error({field_name: [f"Must be at most {max_value}"]})

    return value, None


@companies_bp.route("/companies", methods=["POST"])
@require_auth
def create_company():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _validation_error({"body": ["JSON object is required"]})

    fields = _validate_company_payload(data, partial=False)
    if fields:
        return _validation_error(fields)

    company = Company(
        name=data["name"].strip(),
        contact=data["contact"].strip(),
        revenue=data["revenue"],
        owner_id=g.current_user_id,
    )
    db.session.add(company)
    db.session.commit()

    return jsonify(_serialize_company(company)), 201


@companies_bp.route("/companies", methods=["GET"])
@require_auth
def list_all():
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401

    page, err = _parse_positive_int(request.args.get("page", "1"), "page")
    if err:
        return err

    per_page, err = _parse_positive_int(
        request.args.get("per_page", "10"), "per_page", max_value=MAX_PER_PAGE
    )
    if err:
        return err

    base_query = Company.query
    if user.role != "admin":
        base_query = base_query.filter_by(owner_id=g.current_user_id)

    total = base_query.count()
    pages = ceil(total / per_page) if total > 0 else 1
    offset = (page - 1) * per_page

    companies = (
        base_query.order_by(Company.id.asc())
        .limit(per_page)
        .offset(offset)
        .all()
    )

    return jsonify({
        "items": [_serialize_company(c) for c in companies],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200


@companies_bp.route("/companies/<int:company_id>", methods=["GET"])
@require_auth
def get_by_id(company_id):
    company, err = _get_authorized_company(company_id)
    if err:
        return err

    return jsonify(_serialize_company(company)), 200


@companies_bp.route("/companies/<int:company_id>", methods=["PATCH"])
@require_auth
def update_account(company_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return _validation_error({"body": ["JSON object with at least one field is required"]})

    company, err = _get_authorized_company(company_id)
    if err:
        return err

    fields = _validate_company_payload(data, partial=True)
    if fields:
        return _validation_error(fields)

    if "name" in data:
        company.name = data["name"].strip()
    if "contact" in data:
        company.contact = data["contact"].strip()
    if "revenue" in data:
        company.revenue = data["revenue"]

    db.session.commit()
    return jsonify(_serialize_company(company)), 200


@companies_bp.route("/companies/<int:company_id>", methods=["DELETE"])
@require_auth
def delete_account(company_id):
    company, err = _get_authorized_company(company_id)
    if err:
        return err

    db.session.delete(company)
    db.session.commit()
    return "", 204
