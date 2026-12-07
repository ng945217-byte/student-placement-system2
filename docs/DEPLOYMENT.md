# Production Deployment & Operations Guide

## 1. Deployment Architecture

The application is deployed as a two-tier containerized stack managed via Docker Compose:
- **`backend`**: FastAPI application executed with `uvicorn` (4 worker processes), running behind Python 3.10-slim.
- **`frontend`**: Production React SPA compiled via Vite and served with an optimized Alpine Nginx web server.

```mermaid
flowchart LR
    Internet((Internet / Campus Network)) -->|Port 80 / 443| Nginx["Nginx Reverse Proxy & Static Host (frontend:80)"]
    Nginx -->|SPA Static Assets| BrowserClient["Client Browser"]
    Nginx -->|Proxy /api/| FastAPI["FastAPI ASGI Server (backend:8000)"]
    FastAPI --> DB[("SQLite Persistent Volume (/app/data)")]
    FastAPI --> Models[("ML Models Volume (/app/models)")]
```

---

## 2. Prerequisites & Environment Setup

### 2.1 Host Prerequisites
- Docker Engine 24.0+ and Docker Compose v2.20+
- At least 2GB of host RAM and 10GB free disk space
- Ports `80` (HTTP) and `8000` (API direct, optional) available

### 2.2 Configuring Environment Variables
1. Clone the repository onto the production host:
   ```bash
   git clone https://github.com/organization/student-placement-system.git
   cd student-placement-system
   ```
2. Create the production `.env` file from `.env.example`:
   ```bash
   cp .env.example .env
   ```
3. Generate a cryptographically secure 256-bit secret key:
   ```bash
   openssl rand -hex 32
   ```
4. Update `.env` with the generated secret and configuration:
   ```env
   APP_ENV=production
   DEBUG=false
   SECRET_KEY=e839f972b251a...generated_hex_key...
   ALLOWED_ORIGINS=https://placement.campus.edu,http://localhost
   ```

---

## 3. Containerized Deployment (Docker Compose)

### 3.1 Building and Launching Containers
Run the build and start sequence:
```bash
docker compose up -d --build
```

### 3.2 Verifying Service Health
Check running container status:
```bash
docker compose ps
```
Both `placement_backend` and `placement_frontend` should report state `healthy` or `running`.

Test the backend health check:
```bash
curl -f http://localhost:8000/api/v1/health
# Returns: {"status":"healthy","database":"connected","models_loaded":true}
```

### 3.3 Inspecting Logs
```bash
# View backend real-time logs
docker compose logs -f backend

# View frontend / nginx access logs
docker compose logs -f frontend
```

---

## 4. Persistent Storage & Backup Operations

### 4.1 Persistent Volumes
The `docker-compose.yml` mounts three named volumes to ensure data survives container updates:
- `placement_db_data`: Mapped to `/app/data` (stores `placement.db`).
- `placement_models_data`: Mapped to `/app/models/production` (stores `pipeline.joblib`).
- `placement_backups_data`: Mapped to `/app/backups` (stores snapshot `.bak` archives).

### 4.2 Online Database Backups
Execute an online, non-blocking ACID backup inside the running backend container:
```bash
docker compose exec backend python scripts/backup_db.py
```
To run a automated daily cron job on the host:
```bash
0 2 * * * cd /opt/student-placement-system && docker compose exec -T backend python scripts/backup_db.py >> /var/log/placement_backup.log 2>&1
```

### 4.3 Database Restore Procedure
To restore the live database from a verified backup archive:
```bash
docker compose exec backend python scripts/restore_db.py backups/placement_backup_YYYYMMDD_HHMMSS.bak
```
The restore script automatically creates a rollback copy, checks archive integrity, applies the backup, and validates the restored database.

---

## 5. SSL/TLS Termination & Production Hardening

For production internet exposure, terminate HTTPS using Certbot / Let's Encrypt or an upstream reverse proxy (e.g. Cloudflare or AWS ALB).

### Example Nginx HTTPS Configuration (`/etc/nginx/sites-available/placement`):
```nginx
server {
    listen 80;
    server_name placement.campus.edu;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name placement.campus.edu;

    ssl_certificate /etc/letsencrypt/live/placement.campus.edu/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/placement.campus.edu/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://127.0.0.1:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
    }
}
```

---

## 6. Windows Non-Docker Operations & One-Click Launcher (`run.bat`)

For local execution on Windows without Docker or container virtualization, a dedicated one-click automation suite is provided in the repository root.

### 6.1 Prerequisites
- **Python 3.10+**: Download from [python.org](https://www.python.org/downloads/). Enable **"Add python.exe to PATH"** in the Windows installer.
- **Node.js 18+**: Download from [nodejs.org](https://nodejs.org/). Includes npm.
- *Internet Connectivity*: Required during the very first run to resolve pip wheels and npm dependencies. Subsequent runs operate completely offline.

### 6.2 The `run.bat` Workflow
Double-clicking **`run.bat`** (or running `.\run.bat` in Command Prompt) executes the full startup pipeline:
1. **Root Directory Anchor**: Dynamically resolves the project root using `%~dp0`, fully supporting folder paths with spaces (e.g. `d:\student placement system2`).
2. **Runtime Verification**: Checks system Python version ($\ge 3.10$) and Node.js/npm presence.
3. **Virtual Environment Isolation**: Automatically creates `backend\venv` if missing or reuses the existing environment.
4. **Dependency Resolution**: Checks Python package imports and executes `pip install -r backend\requirements.txt` only when missing packages are detected.
5. **Frontend Dependencies**: Installs `frontend\node_modules` via `npm ci` (or `npm install --legacy-peer-deps`) only if missing.
6. **Environment Configuration**: Copies `backend\.env.example` to `backend\.env` with a generated 256-bit cryptographically secure random `SECRET_KEY` if not present. Never overwrites existing user configurations.
7. **Database Migrations**: Applies all pending schema migrations via `alembic upgrade head`.
8. **ML Model Integrity Check**: Verifies active champion model and SHAP pipeline loading before opening ports.
9. **Process Supervisor**: Starts FastAPI (`http://127.0.0.1:8000`) and Vite (`http://localhost:5173`), polls `/api/v1/health` until healthy, and automatically opens the browser.

### 6.3 Safe Process Termination & `stop.bat`
- **In-Console Termination**: Pressing `Ctrl+C` in the `run.bat` terminal triggers an orderly termination of both child process trees.
- **Dedicated Stopper**: Double-clicking **`stop.bat`** reads `.launcher.pids` and terminates only the exact FastAPI and Vite processes started by the launcher, leaving unrelated system Python and Node.js processes intact.

### 6.4 Troubleshooting & Maintenance
- **Diagnostics**: Run `backend\venv\Scripts\python.exe backend\scripts\check_environment.py` to inspect runtime health, DB connection, and model artifacts.
- **Virtual Environment Corruption Recovery**: If `backend\venv` becomes corrupted, delete the folder (`Remove-Item -Recurse -Force backend\venv`) and double-click `run.bat`. A fresh environment will be automatically provisioned.
- **Administrator Bootstrapping**:
  ```powershell
  backend\venv\Scripts\python.exe backend\bootstrap_admin.py --email admin@campus.edu --password AdminPassword123! --name "Director of Placements"
  ```

