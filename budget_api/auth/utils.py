import functools

import jwt
from flask import current_app, g, jsonify, request

from ..models import User


def jwt_required(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header"}), 401

        token = auth[len("Bearer "):].strip()
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        g.current_user_id = int(payload["sub"])
        return f(*args, **kwargs)

    return wrapper


def admin_required(f):
    @functools.wraps(f)
    @jwt_required
    def wrapper(*args, **kwargs):
        user = User.query.get(g.current_user_id)
        if user is None or user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)

    return wrapper
