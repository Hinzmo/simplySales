from functools import wraps
from flask import request, jsonify, g
import jwt
from flask import current_app


def _identity_from_request():
    """Decode the Bearer token if one is present and valid.

    Returns the user dict on success, or None when there is no token or the
    token is missing/invalid. Never raises — callers decide whether a missing
    identity is an error (write routes) or simply "anonymous" (read routes).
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
    return result

    


def require_auth(f):
    """Hard auth: a valid token is mandatory. 401 otherwise."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        identity = _identity_from_request()

        if identity["status"] == "expired":
            return jsonify({"code": "AUTH_ERROR", "message": "Token is expired"}), 401
        elif identity["status"] != "ok":
            return jsonify({"code": "AUTH_ERROR", "message": "Authentication error"}), 401
        else:
            g.current_user_id = int(identity["user_id"])
            return f(*args, **kwargs)

    return wrapper

def optional_auth(f):
    """Soft auth: parse the token if present, but never reject the request.

    Read routes use this so an anonymous caller still gets public data, while a
    signed-in caller is recognised and can be shown their own private recipes.
    `g.current_user` is the user dict when a valid token was sent, else None.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        g.current_user = _identity_from_request()
        return f(*args, **kwargs)

    return wrapper
