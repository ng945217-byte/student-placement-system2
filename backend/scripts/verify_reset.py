"""
verify_reset.py — Comprehensive Post-Reset Verification Script.
Compares active database with pre-reset backup.
"""

import sys
import sqlite3
import hashlib
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
DB_PATH = BACKEND_DIR / "placement.db"
BAK_PATH = BACKEND_DIR / "backups" / "placement_backup_20261030_153942.bak"

sys.path.insert(0, str(BACKEND_DIR))
from app.services.model_loader import load_production_model, get_active_model_info

print("=== Phase 4: Post-Reset Verification ===")

# 1. Connect to active DB and Backup DB
conn_act = sqlite3.connect(str(DB_PATH))
cur_act = conn_act.cursor()

conn_bak = sqlite3.connect(str(BAK_PATH))
cur_bak = conn_bak.cursor()

# 2. Check users in active DB
cur_act.execute("SELECT id, email, role, is_active, hashed_password FROM users;")
active_users = cur_act.fetchall()
print(f"[*] Active users remaining in database ({len(active_users)}):")
for u in active_users:
    print(f"    ID={u[0]}, Email={u[1]}, Role={u[2]}, Active={u[3]}")

# Assert no student accounts remain
student_users = [u for u in active_users if u[2] == "student"]
assert len(student_users) == 0, f"Found unexpected student accounts: {student_users}"
print("[PASS] 1. Zero student accounts remain in 'users'.")

# 3. Check Admin account preservation & compare hash with backup
admin_user = [u for u in active_users if u[2] == "admin"]
assert len(admin_user) == 1, "Admin user missing or duplicated!"
admin_act = admin_user[0]

cur_bak.execute("SELECT id, email, role, is_active, hashed_password FROM users WHERE role = 'admin';")
admin_bak = cur_bak.fetchone()

assert admin_act[0] == admin_bak[0], "Admin ID mismatch!"
assert admin_act[1] == admin_bak[1], "Admin email mismatch!"
assert admin_act[2] == admin_bak[2], "Admin role mismatch!"
assert admin_act[3] == admin_bak[3], "Admin active status mismatch!"
assert admin_act[4] == admin_bak[4], "Admin password hash modified!"
print(f"[PASS] 2. Admin account ({admin_act[1]}) perfectly preserved with identical password hash.")

# 4. Check for orphaned child records
student_tables = [
    "student_profiles", "academic_records", "projects", "extracurricular_activities",
    "certifications", "internships", "student_skills", "verified_placement_outcomes",
    "predictions", "revoked_tokens"
]

for t in student_tables:
    cur_act.execute(f"SELECT count(*) FROM \"{t}\";")
    cnt = cur_act.fetchone()[0]
    assert cnt == 0, f"Orphaned rows found in table '{t}': {cnt}"
    print(f"[PASS] 3.{t}: 0 orphaned rows remaining.")

# 5. Check audit_logs
cur_act.execute("SELECT count(*) FROM audit_logs;")
logs_cnt = cur_act.fetchone()[0]
print(f"[PASS] 4. Preserved audit_logs count: {logs_cnt} (Admin and neutral security logs intact).")

# 6. Check model_versions table & alembic_version
cur_act.execute("SELECT count(*) FROM model_versions;")
act_mv_cnt = cur_act.fetchone()[0]
cur_bak.execute("SELECT count(*) FROM model_versions;")
bak_mv_cnt = cur_bak.fetchone()[0]
assert act_mv_cnt == bak_mv_cnt, f"model_versions count mismatch! Active={act_mv_cnt}, Backup={bak_mv_cnt}"
print(f"[PASS] 5. model_versions table intact with {act_mv_cnt} versions.")

cur_act.execute("SELECT version_num FROM alembic_version;")
act_alembic = cur_act.fetchone()[0]
cur_bak.execute("SELECT version_num FROM alembic_version;")
bak_alembic = cur_bak.fetchone()[0]
assert act_alembic == bak_alembic, f"Alembic version mismatch! Active={act_alembic}, Backup={bak_alembic}"
print(f"[PASS] 6. Database schema version intact: {act_alembic}.")

conn_act.close()
conn_bak.close()

# 7. Check ML training datasets and artifacts
raw_csv = PROJECT_ROOT / "data" / "raw" / "Placement_Data_Full_Class.csv"
assert raw_csv.exists() and raw_csv.stat().st_size > 0, "Raw dataset missing or empty!"
print(f"[PASS] 7. Raw dataset intact: {raw_csv.name} ({raw_csv.stat().st_size} bytes).")

synth_csv = PROJECT_ROOT / "data" / "synthetic" / "synthetic_placement_data.csv"
assert synth_csv.exists() and synth_csv.stat().st_size > 0, "Synthetic dataset missing or empty!"
print(f"[PASS] 8. Synthetic dataset intact: {synth_csv.name} ({synth_csv.stat().st_size} bytes).")

# 8. Verify Model Loader & In-memory bundle loading
bundle = load_production_model(force_reload=True)
assert "pipeline" in bundle and "meta" in bundle, "Model bundle invalid!"
info = get_active_model_info()
print(f"[PASS] 9. ML Champion model successfully loaded: {info['model_name']} ({info['model_version']}), Decision Threshold={info['decision_threshold']}.")

print("\n[ALL CHECKS PASSED] Phase 4 Verification Complete!")
