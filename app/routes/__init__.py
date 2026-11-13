from flask import Blueprint

bp = Blueprint("main", __name__)

@bp.get("/ping")
def ping():
    return "ok"