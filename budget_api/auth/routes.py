import re
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validation_error(message):
    return jsonify({"error": {"code": "VALIDATION_ERROR", "message": message}}), 400


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return validation_error("request body must be a JSON object")

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or email.strip() == "" or len(email) > 255 or not EMAIL_RE.match(email):
        return validation_error("email must be a valid email address (max 255 chars)")
    if not isinstance(password, str) or password.strip() == "" or not (8 <= len(password) <= 128):
        return validation_error("password must be a string of 8-128 characters")

    email = email.strip().lower()

    if User.query.filter_by(email=email).first():
        return jsonify({"error": {"code": "EMAIL_TAKEN", "message": "email already registered"}}), 409

    user = User(email=email, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()

    return jsonify({"id": user.id, "email": user.email, "created_at": user.created_at.isoformat()}), 201
