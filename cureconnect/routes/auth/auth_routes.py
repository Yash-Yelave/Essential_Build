from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from utils.db import get_db_connection
from psycopg2.extras import RealDictCursor

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Determine access mode: 'local' or 'online'
    mode = request.args.get('mode', session.get('access_mode', 'local'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # --- LOCAL ACCESS: ADMIN ONLY ---
        if mode == 'local':
            conn = get_db_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute("SELECT * FROM admins WHERE username = %s", (username,))
            admin = cur.fetchone()
            cur.close()
            conn.close()

            if admin and check_password_hash(admin['password_hash'], password):
                session['user'] = admin['username']
                session['role'] = 'admin'
                session['user_id'] = admin['id']
                return redirect(url_for('admin_views.dashboard'))
            
            flash('Invalid Admin Credentials')
        
        # --- ONLINE ACCESS: USER ONLY ---
        else:
            conn = get_db_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute("SELECT * FROM users WHERE user_id = %s", (username,))
            user = cur.fetchone()
            cur.close()
            conn.close()

            if user and check_password_hash(user['password_hash'], password):
                session['user'] = user['user_id']
                session['role'] = 'user'
                session['user_id'] = user['id']
                return redirect(url_for('user_views.dashboard'))
            
            flash('Invalid User Credentials')
    
    if mode == 'local':
        return render_template('admin/login.html')
    else:
        return render_template('user/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form.get('fullname') # Note: Schema uses user_id, we might map fullname to user_id or add column
        # For this implementation, we will use 'fullname' as the 'user_id' (username) for simplicity based on schema
        password = request.form.get('password')
        
        hashed_pw = generate_password_hash(password)
        
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO users (user_id, password_hash) VALUES (%s, %s)", (fullname, hashed_pw))
            conn.commit()
            cur.close()
            conn.close()
            flash('Registration successful! Please login.')
            return redirect(url_for('auth.login', mode='online'))
        except Exception as e:
            flash('Error: Username already exists.')
            
    return render_template('user/register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))