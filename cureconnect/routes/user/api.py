from flask import Blueprint, jsonify, session
from middleware.auth import user_required
from services.placeholders import MockService

user_api_bp = Blueprint('user_api', __name__, url_prefix='/api/user')

@user_api_bp.route('/dashboard')
@user_required
def dashboard():
    # In a real app, this would fetch user-specific stats
    return jsonify({'message': 'Welcome to your dashboard'})

@user_api_bp.route('/appointments')
@user_required
def appointments():
    email = session.get('user_email', 'guest')
    return jsonify(MockService.get_user_appointments(email))
