"""
restore_db.py — Safe SQLite Database Restore Utility.

Restores a production SQLite database from a verified .bak backup archive.
Ensures source integrity check before restoring and runs post-restore verification.
"""

import os
import sys
import sqlite3
import argparse
import shutil
from pathlib import Path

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


def perform_restore(backup_file: Path, target_db_path: Path = None) -> Path:
    if not backup_file.exists():
        raise FileNotFoundError(f"Backup file not found at: {backup_file}")

    # Verify backup archive integrity
    print(f"[*] Verifying integrity of backup file: {backup_file}")
    check_conn = sqlite3.connect(str(backup_file))
    try:
        cursor = check_conn.cursor()
        cursor.execute("PRAGMA quick_check;")
        res = cursor.fetchone()
        if not res or res[0] != "ok":
            raise RuntimeError(f"Backup archive failed integrity check: {res}")
    finally:
        check_conn.close()

    if target_db_path is None:
        dest_db = resolve_sqlite_path(settings.DATABASE_URL)
    else:
        dest_db = Path(target_db_path).resolve()
    print(f"[*] Restoring database to: {dest_db}")

    # If destination exists, create a temporary rollback copy
    rollback_file = dest_db.with_suffix(".db.rollback")
    if dest_db.exists():
        shutil.copy2(dest_db, rollback_file)

    try:
        src_conn = sqlite3.connect(str(backup_file))
        dest_conn = sqlite3.connect(str(dest_db))
        try:
            src_conn.backup(dest_conn, pages=100)
            dest_conn.commit()
        finally:
            src_conn.close()
            dest_conn.close()

        # Post-restore integrity verification
        verify_conn = sqlite3.connect(str(dest_db))
        try:
            cursor = verify_conn.cursor()
            cursor.execute("PRAGMA quick_check;")
            post_check = cursor.fetchone()
            if not post_check or post_check[0] != "ok":
                raise RuntimeError(f"Restored database failed integrity check: {post_check}")
        finally:
            verify_conn.close()

        # Remove rollback file on success
        if rollback_file.exists():
            rollback_file.unlink()

        print(f"[+] Database restore completed and verified successfully: {dest_db}")
        return dest_db

    except Exception as e:
        if rollback_file.exists():
            print("[!] Restore encountered an error, rolling back to previous database file...")
            shutil.copy2(rollback_file, dest_db)
            rollback_file.unlink()
        raise e


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Restore SQLite Database from Backup")
    parser.add_argument("backup_path", type=str, help="Path to .bak backup archive")
    args = parser.parse_args()

    b_path = Path(args.backup_path)
    try:
        perform_restore(b_path)
        sys.exit(0)
    except Exception as e:
        print(f"[-] Restore failed: {e}", file=sys.stderr)
        sys.exit(1)
