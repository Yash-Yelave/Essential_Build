from flask import Blueprint, jsonify
from middleware.auth import admin_required
from middleware.local_only import local_only
from services.placeholders import MockService

admin_api_bp = Blueprint('admin_api', __name__, url_prefix='/api/admin')

@admin_api_bp.before_request
@local_only
def restrict_ip():
    pass

@admin_api_bp.route('/dashboard')
@admin_required
def dashboard():
    return jsonify(MockService.get_dashboard_stats())

@admin_api_bp.route('/patients')
@admin_required
def patients():
    return jsonify(MockService.get_patients())

@admin_api_bp.route('/appointments')
@admin_required
def appointments():
    return jsonify(MockService.get_appointments())

@admin_api_bp.route('/doctors')
@admin_required
def doctors():
    return jsonify(MockService.get_doctors())
