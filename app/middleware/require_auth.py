from functools import wraps
from flask import request, jsonify, g, current_app
import jwt


def _identity_from_request():
    """Decode the Bearer token if one is present and valid.

    Returns a dict with `status` ('ok', 'expired', or 'invalid') and `user_id`
    (int when valid, else None). Never raises on malformed or expired tokens.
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
        result["user_id"] = int(claims["sub"])
        result["status"] = "ok"
    except jwt.ExpiredSignatureError:
        result["status"] = "expired"
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        result["status"] = "invalid"

    return result


def require_auth(f):
    """Hard auth: a valid token is mandatory. 401 otherwise."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        identity = _identity_from_request()

        if identity["status"] == "expired":
            return jsonify({"code": "AUTH_ERROR", "message": "Token is expired"}), 401
        if identity["status"] != "ok":
            return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401

        g.current_user_id = identity["user_id"]
        return f(*args, **kwargs)

    return wrapper


def optional_auth(f):
    """Soft auth: parse the token if present, but never reject the request.

    `g.current_user` is the identity dict when a valid token was sent, else None.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        identity = _identity_from_request()
        g.current_user = identity if identity["status"] == "ok" else None
        return f(*args, **kwargs)

    return wrapper
