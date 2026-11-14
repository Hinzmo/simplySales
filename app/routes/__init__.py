from flask import Flask, Blueprint, jsonify

bp = Blueprint("main", __name__)

@bp.route("/ping", methods=["GET"])
def ping():
    return "ok"

@bp.route("/health", methods=["GET"])
def health():
    return {'status':'ok'}, 200
