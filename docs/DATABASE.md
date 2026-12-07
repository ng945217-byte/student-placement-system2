# Database Architecture & Migration Guide

## 1. Relational Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENT_PROFILES : "has one"
    USERS ||--o{ AUDIT_LOGS : "triggers"
    USERS ||--o{ REVOKED_TOKENS : "invalidates"

    STUDENT_PROFILES ||--o| ACADEMIC_RECORDS : "owns"
    STUDENT_PROFILES ||--o{ SKILLS : "possesses"
    STUDENT_PROFILES ||--o{ PROJECTS : "develops"
    STUDENT_PROFILES ||--o{ INTERNSHIPS : "completes"
    STUDENT_PROFILES ||--o{ CERTIFICATIONS : "earns"
    STUDENT_PROFILES ||--o{ EXTRACURRICULAR_ACTIVITIES : "participates"
    STUDENT_PROFILES ||--o{ PREDICTIONS : "receives"
    STUDENT_PROFILES ||--o| VERIFIED_PLACEMENT_OUTCOMES : "secures"

    USERS {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string role
        boolean is_active
        datetime created_at
    }

    STUDENT_PROFILES {
        int id PK
        int user_id FK,UK
        string full_name
        string email UK
        string roll_number UK
        string department
        string batch
        string gender
        string placement_status
    }

    ACADEMIC_RECORDS {
        int id PK
        int student_profile_id FK,UK
        float ssc_percentage
        float hsc_percentage
        float degree_percentage
        float current_cgpa
        int active_backlogs
        int history_backlogs
        float aptitude_score
    }

    PREDICTIONS {
        int id PK
        int student_profile_id FK
        string model_version
        string model_name
        float placement_probability
        string predicted_outcome
        float decision_threshold
        json feature_snapshot
        json shap_contributions
        datetime created_at
    }

    VERIFIED_PLACEMENT_OUTCOMES {
        int id PK
        int student_profile_id FK,UK
        string company
        float package_lpa
        string role_title
        string offer_date
        int verified_by_user_id FK
    }

    AUDIT_LOGS {
        int id PK
        int user_id FK
        string action
        string target_entity
        string ip_address
        datetime created_at
    }
```

---

## 2. Relational Tables & Constraint Specifications

### 2.1 Primary Application Entities
1. **`users`**:
   - `id`: Integer primary key, autoincrement.
   - `email`: String(255), unique, indexed, non-nullable.
   - `hashed_password`: String(255), Argon2id formatted hash.
   - `role`: String(50), enum-like constraint (`'student'`, `'admin'`).
   - `is_active`: Boolean default `True`.

2. **`student_profiles`**:
   - `id`: Integer primary key.
   - `user_id`: Integer foreign key -> `users.id` with `ON DELETE CASCADE`, unique.
   - `roll_number`: String(50), unique, indexed.
   - `department`: String(100), indexed for fast aggregated queries.

3. **`academic_records`**:
   - `student_profile_id`: Foreign key -> `student_profiles.id` with `ON DELETE CASCADE`, unique.
   - `current_cgpa`: Float, bounded between 0.0 and 10.0.
   - `active_backlogs`: Integer, non-negative.

4. **`predictions`**:
   - `student_profile_id`: Foreign key -> `student_profiles.id` with `ON DELETE CASCADE`, indexed.
   - `placement_probability`: Float bounded $[0.0, 1.0]$.
   - `decision_threshold`: Float default $0.60$.
   - `feature_snapshot`: JSON dictionary storing exact inputs used for inference.
   - `shap_contributions`: JSON array preserving feature attributions for historical explainability.

5. **`verified_placement_outcomes`**:
   - `student_profile_id`: Foreign key -> `student_profiles.id` with `ON DELETE CASCADE`, unique.
   - **Crucial Architectural Principle**: Verified historical hiring offers are stored in this dedicated table and strictly segregated from model probability predictions.

6. **`revoked_tokens`**:
   - `token`: String(500), unique, indexed.
   - `revoked_at`: Timestamp for pruning expired tokens.

---

## 3. Migration Management (Alembic)

The database schema is strictly version-controlled with Alembic migrations.

### 3.1 Migration Head Verification
The current production migration head is:
```
Revision: ede962048756
Message: add verified placement outcomes table
```

### 3.2 Running Migrations
To bring a new database from scratch to the latest schema:
```bash
# Navigate to backend directory
cd backend

# Execute all migrations up to head
alembic upgrade head
```

### 3.3 Adding a New Schema Migration
```bash
# Generate auto-migration script based on SQLAlchemy models
alembic revision --autogenerate -m "describe_schema_change"

# Review the generated script in alembic/versions/
# Apply the migration
alembic upgrade head
```

---

## 4. SQLite Storage & Enterprise PostgreSQL Migration Roadmap

### 4.1 Production SQLite Operational Guidelines
- **Foreign Key Enforcement**: SQLite does not enable foreign key checking by default. The connection pool in `app/database.py` activates `PRAGMA foreign_keys = ON;` upon connection establishment.
- **WAL Mode**: For high-concurrency environments, Write-Ahead Logging (`PRAGMA journal_mode=WAL;`) should be enabled to support concurrent readers alongside active writers without locking the database file.
- **Backups**: Never copy the live SQLite file while the server is actively writing. Always execute `python scripts/backup_db.py` which utilizes Python's native `sqlite3.backup` API.

### 4.2 Migration Thresholds (When to Move to PostgreSQL)
Migrate to PostgreSQL when the deployment crosses any of the following metrics:
1. **Concurrent Active Writers**: $> 100$ concurrent write transactions per second.
2. **Multi-Instance Horizontal Scaling**: Deploying multiple backend container replicas behind a load balancer (SQLite cannot be concurrently mounted across multiple independent host containers).
3. **Database Size**: Placement history and institutional audit logs exceed $10\text{GB}$.

### 4.3 PostgreSQL Migration Steps
1. Provision a PostgreSQL 15+ instance.
2. In `backend/.env`, set:
   ```env
   DATABASE_TYPE=postgresql
   DATABASE_URL=postgresql+psycopg2://user:password@db-host:5432/placement_db
   ```
3. Run `alembic upgrade head` to construct tables and indexes in PostgreSQL.
4. Export SQLite data to CSV or JSON using `scripts/export_sqlite_data.py`.
5. Import data into PostgreSQL maintaining relational foreign key sequences.
