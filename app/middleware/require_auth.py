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
   
    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header[len("Bearer "):].strip()
    if not token:
        return None


    try:
        claims = jwt.decode(
            token,
            current_app.config["JWT_SECRET_KEY"],
            algorithms=["HS256"],
        )
    except Exception:
        return None

    return claims.get("sub")
    


def require_auth(f):
    """Hard auth: a valid token is mandatory. 401 otherwise."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        user_id_str = _identity_from_request()
        if user_id_str is None:
            return jsonify({"error": "authentication required"}), 401
        else:
            g.current_user_id = int(user_id_str)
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
