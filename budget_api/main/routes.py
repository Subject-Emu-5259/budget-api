import re
from datetime import datetime

from flask import Blueprint, g, jsonify, request

from ..auth.utils import jwt_required
from ..extensions import db
from ..models import Transaction, User

main_bp = Blueprint("main", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def transaction_json(t):
    return {
        "id": t.id,
        "date": t.date.isoformat(),
        "amount": str(t.amount),
        "description": t.description,
        "category": t.category,
        "user_id": t.user_id,
    }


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


def _validate_transaction(data):
    if not isinstance(data, dict):
        return None, ("request body must be a JSON object",)
    amount = data.get("amount")
    description = data.get("description")
    category = data.get("category")
    date = data.get("date")
    if isinstance(amount, str):
        try:
            amount = float(amount)
        except ValueError:
            amount = None
    if not isinstance(amount, (int, float)) or isinstance(amount, bool):
        return None, ("amount must be a number",)
    if description is not None and (not isinstance(description, str) or len(description) > 255):
        return None, ("description must be a string of max 255 chars",)
    if category is not None and (not isinstance(category, str) or len(category) > 100):
        return None, ("category must be a string of max 100 chars",)
    parsed_date = datetime.now(tz=None)
    if date is not None:
        if not isinstance(date, str):
            return None, ("date must be an ISO 8601 string",)
        try:
            parsed_date = datetime.fromisoformat(date)
        except ValueError:
            return None, ("date must be a valid ISO 8601 string",)
    return {"amount": amount, "description": description, "category": category, "date": parsed_date}, None


@main_bp.route("/transactions", methods=["POST"])
@jwt_required
def create_transaction():
    data = request.get_json(silent=True)
    fields, err = _validate_transaction(data)
    if err:
        return jsonify({"error": {"code": "VALIDATION_ERROR", "message": err[0]}}), 400
    t = Transaction(
        user_id=g.current_user_id,
        amount=fields["amount"],
        description=fields["description"],
        category=fields["category"],
        date=fields["date"],
    )
    db.session.add(t)
    db.session.commit()
    return jsonify(transaction_json(t)), 201


@main_bp.route("/transactions", methods=["GET"])
@jwt_required
def list_transactions():
    txs = Transaction.query.filter_by(user_id=g.current_user_id).order_by(Transaction.date.desc()).all()
    return jsonify([transaction_json(t) for t in txs]), 200


@main_bp.route("/transactions/<int:tx_id>", methods=["GET"])
@jwt_required
def get_transaction(tx_id):
    t = Transaction.query.get(tx_id)
    if t is None:
        return jsonify({"error": {"code": "NOT_FOUND", "message": "transaction not found"}}), 404
    if t.user_id != g.current_user_id:
        return jsonify({"error": {"code": "FORBIDDEN", "message": "you do not own this transaction"}}), 403
    return jsonify(transaction_json(t)), 200
