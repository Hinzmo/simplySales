from functools import wraps
from flask import request, jsonify, g, current_app
import jwt


def _identity_from_request():
    """Decode the Bearer token if one is present and valid.

    Returns the identity dict with status ('ok', 'expired', or 'invalid') and
    user_id. Never raises — callers decide whether a missing identity is an error.
    """
    auth_header = request.headers.get("Authorization", "")
    result = {"status": "invalid", "user_id": None}

    if not auth_header.startswith("Bearer "):
        return result

    token = auth_header[len("Bearer "):].strip()
    if not token:
        return result

    try:
        claims = jwt.decode(
            token,
            current_app.config["JWT_SECRET_KEY"],
            algorithms=["HS256"],
        )
        user_id_str = claims.get("sub")
        result["status"] = "ok"
        result["user_id"] = user_id_str
    except jwt.ExpiredSignatureError:
        result["status"] = "expired"
        return result
    except jwt.InvalidTokenError:
        result["status"] = "invalid"
        return result
    return result


def require_auth(f):
    """Hard auth: a valid token is mandatory. 401 otherwise."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        identity = _identity_from_request()

        if identity["status"] == "expired":
            return jsonify({"code": "AUTH_ERROR", "message": "Token is expired"}), 401
        if identity["status"] != "ok" or not identity["user_id"]:
            return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
        try:
            g.current_user_id = int(identity["user_id"])
        except (TypeError, ValueError):
            return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
        return f(*args, **kwargs)

    return wrapper


def optional_auth(f):
    """Soft auth: parse the token if present, but never reject the request."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        g.current_user = _identity_from_request()
        return f(*args, **kwargs)

    return wrapper
