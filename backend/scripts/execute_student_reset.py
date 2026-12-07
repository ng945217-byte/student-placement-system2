"""
execute_student_reset.py — Atomic Selective Deletion of Student Records.
Operates inside a strict SQL transaction.
"""

import sys
import sqlite3
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BACKEND_DIR / "placement.db"

if not DB_PATH.exists():
    print(f"[ERROR] Database file not found at: {DB_PATH}", file=sys.stderr)
    sys.exit(1)

conn = sqlite3.connect(str(DB_PATH))
conn.execute("PRAGMA foreign_keys = ON;")
cursor = conn.cursor()

try:
    print(f"[*] Starting atomic selective student deletion on {DB_PATH}...")
    cursor.execute("BEGIN TRANSACTION;")

    # 1. Identify target student user IDs and profile IDs
    cursor.execute("SELECT id, email FROM users WHERE role = 'student';")
    student_users = cursor.fetchall()
    student_user_ids = [u[0] for u in student_users]
    student_emails = [u[1] for u in student_users]
    print(f"[*] Found {len(student_users)} student user accounts: {student_users}")

    if not student_user_ids:
        print("[!] No student accounts found to delete.")
        cursor.execute("COMMIT;")
        sys.exit(0)

    # Convert IDs to comma-separated placeholders
    u_placeholders = ",".join("?" for _ in student_user_ids)

    cursor.execute(f"SELECT id, user_id FROM student_profiles WHERE user_id IN ({u_placeholders});", student_user_ids)
    profiles = cursor.fetchall()
    profile_ids = [p[0] for p in profiles]
    print(f"[*] Found {len(profiles)} associated student profiles: {profiles}")

    p_placeholders = ",".join("?" for _ in profile_ids) if profile_ids else "NULL"

    # Step 1: predictions
    if profile_ids:
        cursor.execute(f"DELETE FROM predictions WHERE student_profile_id IN ({p_placeholders}) OR user_id IN ({u_placeholders});", profile_ids + student_user_ids)
    else:
        cursor.execute(f"DELETE FROM predictions WHERE user_id IN ({u_placeholders});", student_user_ids)
    preds_deleted = cursor.rowcount
    print(f"  [+] Deleted {preds_deleted} rows from 'predictions'")

    # Step 2: projects
    if profile_ids:
        cursor.execute(f"DELETE FROM projects WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        projs_deleted = cursor.rowcount
    else:
        projs_deleted = 0
    print(f"  [+] Deleted {projs_deleted} rows from 'projects'")

    # Step 3: extracurricular_activities
    if profile_ids:
        cursor.execute(f"DELETE FROM extracurricular_activities WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        acts_deleted = cursor.rowcount
    else:
        acts_deleted = 0
    print(f"  [+] Deleted {acts_deleted} rows from 'extracurricular_activities'")

    # Step 4: academic_records
    if profile_ids:
        cursor.execute(f"DELETE FROM academic_records WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        acad_deleted = cursor.rowcount
    else:
        acad_deleted = 0
    print(f"  [+] Deleted {acad_deleted} rows from 'academic_records'")

    # Step 5: certifications, internships, student_skills, verified_placement_outcomes
    cert_deleted = 0
    intern_deleted = 0
    skills_deleted = 0
    outcomes_deleted = 0
    if profile_ids:
        cursor.execute(f"DELETE FROM certifications WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        cert_deleted = cursor.rowcount
        cursor.execute(f"DELETE FROM internships WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        intern_deleted = cursor.rowcount
        cursor.execute(f"DELETE FROM student_skills WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        skills_deleted = cursor.rowcount
        cursor.execute(f"DELETE FROM verified_placement_outcomes WHERE student_profile_id IN ({p_placeholders});", profile_ids)
        outcomes_deleted = cursor.rowcount
    print(f"  [+] Deleted child records: certifications={cert_deleted}, internships={intern_deleted}, student_skills={skills_deleted}, verified_outcomes={outcomes_deleted}")

    # Step 6: student_profiles
    if profile_ids:
        cursor.execute(f"DELETE FROM student_profiles WHERE id IN ({p_placeholders});", profile_ids)
        profiles_deleted = cursor.rowcount
    else:
        profiles_deleted = 0
    print(f"  [+] Deleted {profiles_deleted} rows from 'student_profiles'")

    # Step 7: revoked_tokens
    cursor.execute(f"DELETE FROM revoked_tokens WHERE user_id IN ({u_placeholders});", student_user_ids)
    tokens_deleted = cursor.rowcount
    print(f"  [+] Deleted {tokens_deleted} rows from 'revoked_tokens'")

    # Step 8: audit_logs (only student-specific logs)
    # Build list of student user IDs as strings and emails for target_id
    target_ids = [str(uid) for uid in student_user_ids] + student_emails
    t_placeholders = ",".join("?" for _ in target_ids)
    cursor.execute(
        f"DELETE FROM audit_logs WHERE user_id IN ({u_placeholders}) OR target_id IN ({t_placeholders});",
        student_user_ids + target_ids
    )
    logs_deleted = cursor.rowcount
    print(f"  [+] Deleted {logs_deleted} rows from 'audit_logs'")

    # Step 9: users
    cursor.execute(f"DELETE FROM users WHERE id IN ({u_placeholders}) AND role = 'student';", student_user_ids)
    users_deleted = cursor.rowcount
    print(f"  [+] Deleted {users_deleted} rows from 'users'")

    # Step 10: Commit transaction
    cursor.execute("COMMIT;")
    print("[SUCCESS] All student-specific records deleted cleanly and transaction committed.")

    # Integrity verification
    cursor.execute("PRAGMA quick_check;")
    chk = cursor.fetchone()
    print(f"[*] Database quick_check: {chk[0]}")

except Exception as e:
    cursor.execute("ROLLBACK;")
    print(f"[FATAL] Transaction rolled back due to error: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    conn.close()
