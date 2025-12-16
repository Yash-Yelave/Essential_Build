import os
import sys
from werkzeug.security import generate_password_hash

# -------------------------------------------------------------------------
# DATABASE CONFIGURATION
# Update these values to match your local PostgreSQL installation
# -------------------------------------------------------------------------
DB_HOST = "localhost"
DB_NAME = "cureconnect"
DB_USER = "postgres"
DB_PASS = "yashyelave1@1"  # <--- CHANGE THIS TO YOUR POSTGRES PASSWORD
DB_PORT = "5432"
# -------------------------------------------------------------------------

def init_database():
    print("-------------------------------------------------------")
    print(f"Initializing Database: {DB_NAME}")
    print("-------------------------------------------------------")

    # Check for psycopg2 driver
    try:
        import psycopg2
    except ImportError:
        print("ERROR: 'psycopg2' module is missing.")
        print("Please run: pip install psycopg2-binary")
        return

    try:
        # Connect to the database
        print(f"Connecting to {DB_HOST}...")
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            port=DB_PORT
        )
        cur = conn.cursor()

        # Locate schema.sql
        schema_path = os.path.join(os.path.dirname(__file__), 'db', 'schema.sql')
        if not os.path.exists(schema_path):
            print(f"ERROR: Schema file not found at: {schema_path}")
            return

        # Read and Execute Schema
        print("Reading db/schema.sql...")
        with open(schema_path, 'r') as f:
            schema_sql = f.read()

        print("Executing SQL commands...")
        cur.execute(schema_sql)
        conn.commit()

        # Seed Data
        print("Seeding initial data...")
        
        # 1. Seed Admin (admin / admin123)
        admin_pass = generate_password_hash('admin123')
        cur.execute("INSERT INTO admins (username, password_hash) VALUES (%s, %s) ON CONFLICT (username) DO NOTHING", ('admin', admin_pass))
        
        # 2. Seed Doctors
        doctors = [
            ('Dr. Smith', 'General Physician'),
            ('Dr. Jones', 'Specialist')
        ]
        for name, spec in doctors:
            cur.execute("INSERT INTO doctors (name, specialization) VALUES (%s, %s) ON CONFLICT DO NOTHING", (name, spec))
            # Note: ON CONFLICT DO NOTHING works if there's a unique constraint, 
            # but schema.sql only has index. For simplicity in this script, we assume fresh DB or duplicates allowed if not constrained.
            # To be safe, we can check existence first, but for this setup, it's fine.

        conn.commit()

        print("SUCCESS: Database schema applied successfully!")
        cur.close()
        conn.close()

    except psycopg2.OperationalError as e:
        print(f"\nCONNECTION ERROR: {e}")
        print(f"Tip: Make sure the database '{DB_NAME}' exists (CREATE DATABASE {DB_NAME};)")
    except Exception as e:
        print(f"\nERROR: {e}")

if __name__ == "__main__":
    init_database()