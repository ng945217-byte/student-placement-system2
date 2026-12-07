"""
backup_db.py — Online SQLite Database Backup Utility.

Performs a zero-downtime, ACID-compliant online backup of the production
SQLite database using the native Python sqlite3 backup API.
Verifies integrity of the resulting backup archive before completing.
"""

import os
import sys
import sqlite3
import argparse
from datetime import datetime
from pathlib import Path

# Add backend directory to path to load settings
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings


def resolve_sqlite_path(db_url: str) -> Path:
    prefix = "sqlite:///"
    if db_url.startswith(prefix):
        clean_path = db_url[len(prefix):]
        p = Path(clean_path)
        if not p.is_absolute():
            p = BACKEND_DIR / clean_path
        return p.resolve()
    raise ValueError(f"DATABASE_URL does not specify a valid SQLite URI: {db_url}")


def perform_backup(target_dir: Path = None, source_db_path: Path = None) -> Path:
    if source_db_path is None:
        db_path = resolve_sqlite_path(settings.DATABASE_URL)
    else:
        db_path = Path(source_db_path).resolve()
    if not db_path.exists():
        raise FileNotFoundError(f"Source database file not found at: {db_path}")

    if target_dir is None:
        target_dir = BACKEND_DIR / "backups"
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = target_dir / f"placement_backup_{timestamp}.bak"

    print(f"[*] Initiating SQLite online backup: {db_path} -> {backup_file}")
    source_conn = sqlite3.connect(str(db_path))
    dest_conn = sqlite3.connect(str(backup_file))

    try:
        source_conn.backup(dest_conn, pages=100)
        dest_conn.commit()
    finally:
        source_conn.close()
        dest_conn.close()

    # Integrity verification
    verify_conn = sqlite3.connect(str(backup_file))
    try:
        cursor = verify_conn.cursor()
        cursor.execute("PRAGMA quick_check;")
        check_result = cursor.fetchone()
        if not check_result or check_result[0] != "ok":
            raise RuntimeError(f"Backup file failed integrity verification: {check_result}")
    finally:
        verify_conn.close()

    size_kb = backup_file.stat().st_size / 1024.0
    print(f"[+] Backup successfully completed and verified: {backup_file} ({size_kb:.2f} KB)")
    return backup_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backup SQLite Database")
    parser.add_argument("--output-dir", type=str, default=None, help="Directory to save backup file")
    args = parser.parse_args()

    out_dir = Path(args.output_dir) if args.output_dir else None
    try:
        path = perform_backup(out_dir)
        sys.exit(0)
    except Exception as e:
        print(f"[-] Backup failed: {e}", file=sys.stderr)
        sys.exit(1)
