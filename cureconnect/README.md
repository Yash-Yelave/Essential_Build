# CureConnect - Patient Registration System

CureConnect is a lightweight patient registration system designed with a dual-access architecture. It provides separate interfaces for local hospital staff and online patients using a single application instance.

## Features

*   **Dual Login System:**
    *   **Local Mode:** Detected automatically when accessing via Local LAN or Localhost. Grants access to the **Staff/Admin Dashboard**.
    *   **Online Mode:** Detected automatically when accessing via Cloudflare Tunnel. Grants access to the **Patient Portal**.
*   **Lightweight:** Built with Flask and Waitress.
*   **Secure:** Uses Cloudflare Tunnels for public exposure, keeping the local network secure.

## Database Setup (PostgreSQL)

1.  **Install PostgreSQL Driver:**
    ```powershell
    pip install psycopg2-binary
    ```
2.  **Create Database:**
    Open pgAdmin or SQL Shell and run: `CREATE DATABASE cureconnect;`
3.  **Configure & Run Init Script:**
    *   Open `init_db.py` and update `DB_PASS` with your PostgreSQL password.
    *   Run the script:
        ```powershell
        python init_db.py
        ```

## Application Setup

1.  **Activate Virtual Environment:**
    ```powershell
    .\venv\Scripts\Activate.ps1
    ```

2.  **Run the Application:**
    ```powershell
    python app.py
    ```
    The server will start on **Port 8081**.

## Accessing the System

### 1. Local Access (Staff)
*   **URL:** `http://localhost:8081`
*   **Behavior:** The system detects the local request and redirects to the Staff Login page.
*   **Usage:** For registering new patients and managing records.

### 2. Online Access (Patients)
*   **Prerequisite:** Cloudflare Tunnel (`cloudflared`) must be running.
    ```bash
    cloudflared tunnel --url http://localhost:8081
    ```
*   **URL:** Use the public URL provided by Cloudflare (e.g., `https://your-hospital.trycloudflare.com`).
*   **Behavior:** The system detects the Cloudflare headers (`CF-Connecting-IP`), flags the session as "Online", and redirects to the Patient Login page.
*   **Usage:** For patients to view their status or pre-register.

## Project Structure

*   `app.py`: Main entry point. Handles environment detection and server startup.
*   `routes/`: Contains the logic for Admin, User, and Auth views.
*   `config/`: Configuration settings.