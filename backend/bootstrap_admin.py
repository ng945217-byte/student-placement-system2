"""
bootstrap_admin.py — Management command to securely initialize or reset an administrator account.

Usage:
    python bootstrap_admin.py --email admin@university.edu --password <password> --name "TPO Admin"

Or run interactively:
    python bootstrap_admin.py
"""

import sys
import argparse
import getpass
from pathlib import Path

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.database import SessionLocal
from app.services.auth_service import create_admin_user


def main():
    parser = argparse.ArgumentParser(description="Bootstrap or reset system administrator account.")
    parser.add_argument("--email", help="Administrator university email address")
    parser.add_argument("--password", help="Administrator password (min 6 characters)")
    parser.add_argument("--name", help="Administrator full name / title", default="TPO Administrator")

    args = parser.parse_args()

    email = args.email
    password = args.password
    name = args.name

    if not email:
        email = input("Enter Admin Email (e.g., admin@university.edu): ").strip()
    if not password:
        password = getpass.getpass("Enter Admin Password (min 6 chars): ").strip()
    if not name or name == "TPO Administrator":
        name_input = input("Enter Admin Full Name [TPO Administrator]: ").strip()
        if name_input:
            name = name_input

    if len(password) < 6:
        print("Error: Password must be at least 6 characters.")
        sys.exit(1)

    db = SessionLocal()
    try:
        admin = create_admin_user(db, email=email, password=password, full_name=name)
        print(f"\n[SUCCESS] Administrator account successfully provisioned:")
        print(f"  ID:        {admin.id}")
        print(f"  Email:     {admin.email}")
        print(f"  Name:      {admin.full_name}")
        print(f"  Role:      {admin.role}")
        print(f"  Active:    {admin.is_active}")
        print(f"  Hash:      Argon2id\n")
    except Exception as e:
        print(f"\n[ERROR] Failed to provision administrator: {e}\n")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
