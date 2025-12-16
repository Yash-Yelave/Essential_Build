import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-prod'
    SESSION_COOKIE_NAME = 'cureconnect_session'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False # Set to True in production with HTTPS
    PERMANENT_SESSION_LIFETIME = 3600 # 1 hour
    
    # Logging
    LOG_FILE = 'logs/app.log'
    LOG_LEVEL = 'INFO'
