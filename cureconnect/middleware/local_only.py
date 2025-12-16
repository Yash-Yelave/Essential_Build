from functools import wraps
from flask import request, jsonify, session

def local_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check session mode or headers to ensure request is local
        if session.get('access_mode') == 'online':
            return jsonify({'error': 'Forbidden: Local Access Only'}), 403
        if request.headers.get('CF-Connecting-IP') or request.headers.get('CF-Ray'):
            return jsonify({'error': 'Forbidden: Local Access Only'}), 403
        return f(*args, **kwargs)
    return decorated_function