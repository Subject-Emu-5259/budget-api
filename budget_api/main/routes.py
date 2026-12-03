import re

from flask import Blueprint, g, jsonify, request

from ..auth.utils import jwt_required
from ..extensions import db
from ..models import User

main_bp = Blueprint("main", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@main_bp.route("/")
def index():
    return jsonify({"message": "budget-api is running"})


@main_bp.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@main_bp.route("/profile", methods=["GET"])
@jwt_required
def profile():
    user = User.query.get(g.current_user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"id": user.id, "email": user.email, "created_at": user.created_at.isoformat()}), 200


@main_bp.route("/profile", methods=["PUT"])
@jwt_required
def update_profile():
    user = User.query.get(g.current_user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": {"code": "VALIDATION_ERROR", "message": "request body must be a JSON object"}}), 400
    email = data.get("email")
    if not isinstance(email, str) or email.strip() == "" or len(email) > 255 or not EMAIL_RE.match(email):
        return jsonify({"error": {"code": "VALIDATION_ERROR", "message": "email must be a valid email address (max 255 chars)"}}), 400
    email = email.strip().lower()
    if User.query.filter(User.email == email, User.id != user.id).first():
        return jsonify({"error": {"code": "EMAIL_TAKEN", "message": "email already registered"}}), 409
    user.email = email
    db.session.commit()
    return jsonify({"id": user.id, "email": user.email, "created_at": user.created_at.isoformat()}), 200
