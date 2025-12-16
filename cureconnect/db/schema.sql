
-- Admin Authentication Table
-- Purpose: Stores local-only admin credentials.
-- Rules: Not shared with normal users. No business logic in this file.

CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimization for authentication lookup
CREATE INDEX IF NOT EXISTS idx_admins_username ON admins(username);

-- Comment to ensure clarity on usage
COMMENT ON TABLE admins IS 'Local-only admin users for system management. NOT for normal patients/doctors.';

-- User (Patient) Authentication Table
-- Purpose: Handles patient authentication via User ID.
-- Rules: Distinct from admins. User ID must be unique.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimization for fast User ID validation and login
CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id);

COMMENT ON TABLE users IS 'Registered patients/users authentication data.';

-- Login Attempts Audit Table
-- Purpose: Log all login attempts for security auditing and brute-force detection.
-- Rules: Logs IP, User Agent, and Status for both Admins and Users.

CREATE TABLE IF NOT EXISTS login_audit (
    id SERIAL PRIMARY KEY,
    username_attempted VARCHAR(255),
    account_type VARCHAR(20), -- 'admin' or 'user'
    ip_address VARCHAR(45),   -- Supports IPv6
    user_agent TEXT,
    status VARCHAR(20),       -- 'SUCCESS', 'FAILURE'
    attempted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimization for brute-force detection (querying recent failures by IP)
CREATE INDEX IF NOT EXISTS idx_audit_ip_time ON login_audit(ip_address, attempted_at);

COMMENT ON TABLE login_audit IS 'Security log for all authentication attempts.';

-- Doctors Table
-- Purpose: Stores doctor profiles.
-- Rules: Independent entities, scalable.

CREATE TABLE IF NOT EXISTS doctors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for searching doctors by name or specialization
CREATE INDEX IF NOT EXISTS idx_doctors_name ON doctors(name);
CREATE INDEX IF NOT EXISTS idx_doctors_specialization ON doctors(specialization);

COMMENT ON TABLE doctors IS 'Medical professionals/doctors in the system.';

-- Appointments Table
-- Purpose: Manages bookings between users and doctors.
-- Rules: Links User and Doctor. Supports Date/Time and Status.

CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    doctor_id INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    appointment_date DATE NOT NULL,
    appointment_time TIME, -- Optional time
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'completed', 'cancelled')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimization for doctor-wise and date-wise filtering
CREATE INDEX IF NOT EXISTS idx_appointments_doctor_date ON appointments(doctor_id, appointment_date);
CREATE INDEX IF NOT EXISTS idx_appointments_user ON appointments(user_id);

COMMENT ON TABLE appointments IS 'Appointment bookings linking patients and doctors.';

-- Appointment Tokens (Queue System)
-- Purpose: Manages queue tokens for appointments.
-- Rules: One token per appointment. Token numbers must be unique per Doctor+Date.

CREATE TABLE IF NOT EXISTS appointment_tokens (
    id SERIAL PRIMARY KEY,
    appointment_id INTEGER NOT NULL REFERENCES appointments(id) ON DELETE CASCADE UNIQUE,
    doctor_id INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE,
    token_date DATE NOT NULL,
    token_number INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'waiting' CHECK (status IN ('waiting', 'running', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(doctor_id, token_date, token_number)
);

-- Index for fast queue lookups
CREATE INDEX IF NOT EXISTS idx_tokens_queue ON appointment_tokens(doctor_id, token_date, token_number);

COMMENT ON TABLE appointment_tokens IS 'Queue tokens for appointments. Logic ensures uniqueness per doctor/day.';

-- Appointment Status History Table
-- Purpose: Audit log for appointment status changes.
-- Rules: Tracks old/new status and who changed it.

CREATE TABLE IF NOT EXISTS appointment_status_history (
    id SERIAL PRIMARY KEY,
    appointment_id INTEGER NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
    old_status VARCHAR(20),
    new_status VARCHAR(20) NOT NULL,
    changed_by VARCHAR(50) DEFAULT 'system',
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_appt_history_id ON appointment_status_history(appointment_id);

COMMENT ON TABLE appointment_status_history IS 'Audit log tracking all status transitions for appointments.';

-- System Settings Table
-- Purpose: Stores global system configurations.
-- Examples: Token reset time, clinic opening hours.

CREATE TABLE IF NOT EXISTS system_settings (
    id SERIAL PRIMARY KEY,
    setting_key VARCHAR(50) NOT NULL UNIQUE,
    setting_value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE system_settings IS 'Global system settings (e.g., clinic hours, reset times).';
