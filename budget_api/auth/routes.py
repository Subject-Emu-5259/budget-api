import re
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User
from .utils import admin_required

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


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid credentials"}), 401

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid credentials"}), 401

    user = User.query.filter_by(email=email.strip().lower()).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    expires_minutes = current_app.config["JWT_EXPIRES_MINUTES"]
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_minutes),
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token}), 200


@auth_bp.route("/admin/users", methods=["GET"])
@admin_required
def list_users():
    users = User.query.all()
    return jsonify([{"id": u.id, "email": u.email, "role": u.role} for u in users]), 200
