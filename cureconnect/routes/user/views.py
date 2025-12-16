from flask import Blueprint, render_template, session, redirect, url_for
from utils.db import get_db_connection
from psycopg2.extras import RealDictCursor

user_views_bp = Blueprint('user_views', __name__, url_prefix='/user')

@user_views_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'user':
        return redirect(url_for('auth.login', mode='online'))
    
    user_id = session.get('user_id')
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Fetch upcoming appointments
    cur.execute("""
        SELECT a.*, d.name as doctor_name 
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.user_id = %s AND a.appointment_date >= CURRENT_DATE
        ORDER BY a.appointment_date ASC
    """, (user_id,))
    appointments = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('user/dashboard.html', appointments=appointments)