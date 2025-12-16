from flask import Blueprint, render_template, session, redirect, url_for
from utils.db import get_db_connection
from psycopg2.extras import RealDictCursor

admin_views_bp = Blueprint('admin_views', __name__, url_prefix='/admin')

@admin_views_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login', mode='local'))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Metrics
    cur.execute("SELECT COUNT(*) as count FROM users")
    total_patients = cur.fetchone()['count']
    
    cur.execute("SELECT COUNT(*) as count FROM appointments WHERE appointment_date = CURRENT_DATE")
    appointments_today = cur.fetchone()['count']
    
    cur.execute("SELECT COUNT(*) as count FROM appointment_tokens WHERE status = 'running' AND token_date = CURRENT_DATE")
    tokens_running = cur.fetchone()['count']
    
    cur.execute("SELECT COUNT(*) as count FROM appointment_tokens WHERE status = 'waiting' AND token_date = CURRENT_DATE")
    pending_tokens = cur.fetchone()['count']

    # Queue Data (Dr 1 & 2)
    # Assuming Dr 1 is ID 1 and Dr 2 is ID 2 based on seed order
    queues = {}
    for doc_id in [1, 2]:
        cur.execute("""
            SELECT token_number FROM appointment_tokens 
            WHERE doctor_id = %s AND status = 'running' AND token_date = CURRENT_DATE
        """, (doc_id,))
        current = cur.fetchone()
        queues[doc_id] = current['token_number'] if current else '-'
        
        cur.execute("""
            SELECT COUNT(*) as count FROM appointment_tokens 
            WHERE doctor_id = %s AND status = 'waiting' AND token_date = CURRENT_DATE
        """, (doc_id,))
        queues[f"{doc_id}_pending"] = cur.fetchone()['count']

    cur.close()
    conn.close()
    
    return render_template('admin/dashboard.html', 
                           total_patients=total_patients,
                           appointments_today=appointments_today,
                           tokens_running=tokens_running,
                           pending_tokens=pending_tokens,
                           queues=queues)

@admin_views_bp.route('/patients')
def patients():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login', mode='local'))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM users ORDER BY created_at DESC")
    patients = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('admin/patients.html', patients=patients)

@admin_views_bp.route('/appointments')
def appointments():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login', mode='local'))
    
    # For now, just render the template. Real data fetching for appointments 
    # would follow similar logic if we had a populated appointments table.
    # We will pass an empty list or fetch real ones if they exist.
    return render_template('admin/appointments.html', appointments=[])