from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.utils.validators import validate_email, validate_password

users_bp = Blueprint("users", __name__)


@users_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    """Get current user profile."""
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    return jsonify({"user": user.to_dict()})


@users_bp.route("/profile", methods=["PUT", "PATCH"])
@jwt_required()
def update_profile():
    """Update username or email."""
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    if "username" in data:
        username = data["username"].strip()
        if len(username) < 3 or len(username) > 80:
            return jsonify({"error": "Username must be between 3 and 80 characters"}), 400
        existing = User.query.filter_by(username=username).first()
        if existing and existing.id != user_id:
            return jsonify({"error": "Username already taken"}), 409
        user.username = username

    if "email" in data:
        email = data["email"].strip().lower()
        if not validate_email(email):
            return jsonify({"error": "Invalid email address"}), 400
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user_id:
            return jsonify({"error": "Email already registered"}), 409
        user.email = email

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()})


@users_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change user password."""
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")

    if not current_password or not new_password:
        return jsonify({"error": "current_password and new_password are required"}), 400

    if not user.check_password(current_password):
        return jsonify({"error": "Current password is incorrect"}), 401

    pw_error = validate_password(new_password)
    if pw_error:
        return jsonify({"error": pw_error}), 400

    user.set_password(new_password)
    db.session.commit()
    return jsonify({"message": "Password changed successfully"})


@users_bp.route("/account", methods=["DELETE"])
@jwt_required()
def delete_account():
    """Delete account and all associated tasks."""
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    if not data or not user.check_password(data.get("password", "")):
        return jsonify({"error": "Password confirmation required"}), 401

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Account deleted successfully"})
