from flask import Blueprint, g, jsonify

from ..auth.utils import jwt_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return jsonify({"message": "budget-api is running"})


@main_bp.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@main_bp.route("/profile")
@jwt_required
def profile():
    return jsonify({"user_id": g.current_user_id}), 200
