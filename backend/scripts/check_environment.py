"""
check_environment.py — System Health & Environment Diagnostics Utility.

Validates the full operating environment for the Student Placement Prediction System:
  1. Python runtime version (3.10+).
  2. Required backend packages and versions.
  3. Environment variables and .env configuration.
  4. SQLite database accessibility and Alembic migration state.
  5. Active machine learning artifacts and inference pipeline.
  6. Node.js and frontend dependencies.

Returns exit code 0 if healthy and ready to launch, non-zero on critical failure.
"""

import sys
import os
import shutil
import subprocess
from pathlib import Path

# ANSI colors for readable terminal diagnostics
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Windows virtual terminal processing
if os.name == "nt":
    os.system("")

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Ensure working directory is backend for consistent relative paths
os.chdir(BACKEND_DIR)


def check_python_version() -> bool:
    v = sys.version_info
    print(f"[*] Python Runtime: {v.major}.{v.minor}.{v.micro} ({sys.executable})")
    if v.major < 3 or (v.major == 3 and v.minor < 10):
        print(f"    {RED}[FAIL]{RESET} Python 3.10+ is required (found {v.major}.{v.minor}).")
        return False
    print(f"    {GREEN}[OK]{RESET} Python version meets requirements.")
    return True


def check_python_dependencies() -> bool:
    required_packages = [
        ("fastapi", "FastAPI web framework"),
        ("uvicorn", "ASGI server"),
        ("sqlalchemy", "SQLAlchemy ORM"),
        ("alembic", "Database migrations"),
        ("argon2", "Argon2id password hashing"),
        ("pydantic", "Schema validation"),
        ("sklearn", "Scikit-learn ML"),
        ("xgboost", "XGBoost ML"),
        ("shap", "SHAP explainability"),
        ("joblib", "Model serialization"),
        ("pandas", "Data manipulation"),
        ("numpy", "Numerical computing"),
    ]

    missing = []
    for pkg_name, desc in required_packages:
        try:
            __import__(pkg_name)
        except ImportError:
            missing.append((pkg_name, desc))

    if missing:
        print(f"    {RED}[FAIL]{RESET} Missing required Python packages:")
        for pkg, desc in missing:
            print(f"         - {pkg} ({desc})")
        return False

    print(f"    {GREEN}[OK]{RESET} All essential Python dependencies are installed.")
    return True


def check_env_file() -> bool:
    env_path = BACKEND_DIR / ".env"
    if not env_path.exists():
        print(f"    {YELLOW}[WARN]{RESET} backend/.env not found; using defaults from config.py.")
    else:
        print(f"    {GREEN}[OK]{RESET} backend/.env configuration detected.")
    return True


def check_database_and_migrations() -> bool:
    try:
        from app.config import settings
        from app.database import engine
        from sqlalchemy import text

        db_url = settings.get_database_url()
        print(f"[*] Database URL: {db_url}")

        with engine.connect() as conn:
            conn.execute(text("SELECT 1;"))

        # Check alembic migration head
        from alembic.config import Config
        from alembic.script import ScriptDirectory
        from alembic.runtime.migration import MigrationContext

        alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
        script = ScriptDirectory.from_config(alembic_cfg)
        head_rev = script.get_current_head()

        with engine.connect() as conn:
            context = MigrationContext.configure(conn)
            current_rev = context.get_current_revision()

        if current_rev == head_rev:
            print(f"    {GREEN}[OK]{RESET} Database connected; schema is at Alembic head ({current_rev}).")
        else:
            print(f"    {YELLOW}[WARN]{RESET} Database revision ({current_rev}) != head ({head_rev}). Migration needed.")
        return True
    except Exception as e:
        print(f"    {RED}[FAIL]{RESET} Database check failed: {e}")
        return False


def check_ml_artifacts() -> bool:
    try:
        from app.services.model_loader import load_production_model, get_active_model_path

        path, name = get_active_model_path()
        print(f"[*] Active Model: {name} ({path.name})")

        bundle = load_production_model()
        meta = bundle.get("meta", {})
        algo = meta.get("algorithm", "Unknown")
        print(f"    {GREEN}[OK]{RESET} Champion model loaded successfully (Algorithm: {algo}).")
        return True
    except Exception as e:
        print(f"    {RED}[FAIL]{RESET} ML Model verification failed: {e}")
        print("         Run training pipeline via: python -m app.ml.train --dataset synthetic")
        return False


def check_frontend() -> bool:
    node_path = shutil.which("node")
    npm_path = shutil.which("npm")

    if not node_path or not npm_path:
        print(f"    {RED}[FAIL]{RESET} Node.js or npm not found in system PATH.")
        print("         Download and install Node.js (v18+) from: https://nodejs.org")
        return False

    try:
        node_ver = subprocess.check_output([node_path, "--version"], text=True).strip()
        print(f"[*] Node.js Runtime: {node_ver} ({node_path})")
    except Exception:
        pass

    node_modules = PROJECT_ROOT / "frontend" / "node_modules"
    if not node_modules.exists():
        print(f"    {YELLOW}[WARN]{RESET} frontend/node_modules not found. Dependencies must be installed.")
    else:
        print(f"    {GREEN}[OK]{RESET} Frontend node_modules directory is present.")
    return True


def main() -> int:
    print(f"\n{BOLD}{CYAN}=== Student Placement System — Environment Diagnostics ==={RESET}\n")

    results = [
        check_python_version(),
        check_python_dependencies(),
        check_env_file(),
        check_database_and_migrations(),
        check_ml_artifacts(),
        check_frontend(),
    ]

    print()
    if all(results):
        print(f"{BOLD}{GREEN}[SUCCESS] All system prerequisites and components are operational.{RESET}\n")
        return 0
    else:
        print(f"{BOLD}{RED}[ERROR] One or more environment checks failed. Review details above.{RESET}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
