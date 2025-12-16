import os
import sys

# Ensure the project root is in sys.path to fix module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template, request, jsonify, session
from config.settings import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    
    app.config.from_object(config_class)

    # Configure Logging
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler(app.config['LOG_FILE'], maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('CureConnect startup')

    # Error Handling
    @app.errorhandler(404)
    def not_found_error(error):
        app.logger.error(f'404 Error: {error}, Path: {request.path}')
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Not Found'}), 404
        if request.path.startswith('/admin/'):
            return render_template('admin/404.html'), 404 # We need to create this template later or use a generic one
        return render_template('user/404.html'), 404 # We need to create this template later

    @app.errorhandler(403)
    def forbidden_error(error):
        app.logger.warning(f'403 Error: {error}, Path: {request.path}, IP: {request.remote_addr}')
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Forbidden'}), 403
        if request.path.startswith('/admin/'):
            return render_template('admin/403.html'), 403
        return render_template('user/403.html'), 403

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'500 Error: {error}')
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal Server Error'}), 500
        if request.path.startswith('/admin/'):
            return render_template('admin/500.html'), 500
        return render_template('user/500.html'), 500

    # Register Blueprints
    from routes.auth.auth_routes import auth_bp
    from routes.admin.views import admin_views_bp
    from routes.admin.api import admin_api_bp
    from routes.user.views import user_views_bp
    from routes.user.api import user_api_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_views_bp)
    app.register_blueprint(admin_api_bp)
    app.register_blueprint(user_views_bp)
    app.register_blueprint(user_api_bp)

    from flask import redirect, url_for
    @app.route('/')
    def index():
        """
        Root Route: Detects Access Mode (Local vs Online)
        and redirects to the appropriate login context.
        """
        # Check for Cloudflare headers to detect Online access
        if request.headers.get('CF-Connecting-IP') or request.headers.get('CF-Ray'):
            session['access_mode'] = 'online'
            # Redirect to login with 'online' mode query param
            return redirect(url_for('auth.login', mode='online'))
        else:
            session['access_mode'] = 'local'
            # Redirect to login with 'local' mode query param
            return redirect(url_for('auth.login', mode='local'))

    return app

if __name__ == '__main__':
    from waitress import serve
    app = create_app()
    print("-------------------------------------------------------")
    print("CureConnect System Started")
    print("Local Access:  http://localhost:8081")
    print("Tunnel Access: Point Cloudflare to http://localhost:8081")
    print("-------------------------------------------------------")
    serve(app, host='0.0.0.0', port=8081)
