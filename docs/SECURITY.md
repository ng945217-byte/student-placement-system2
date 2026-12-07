# Application Security Architecture & Audit Report

## 1. Security Architecture & Threat Model

The **Student Placement Prediction System** implements defense-in-depth security principles across authentication, session management, data access control, input bounds validation, and audit logging.

```mermaid
flowchart TD
    Client["Client (Browser / React SPA)"] -->|HTTPS / Bearer JWT| WAF["Reverse Proxy / Nginx"]
    WAF -->|Sanitized Request| SecurityMiddleware["FastAPI Security & Error Shield"]
    
    subgraph FastAPI Application
        SecurityMiddleware --> RateLimiter["Login Abuse Protection (Audit-backed 429)"]
        RateLimiter --> AuthFilter["JWT Signature & Revocation Filter"]
        AuthFilter --> RBAC["Role-Based Access Control (Admin vs Student)"]
        RBAC --> Validation["Pydantic Schema Bounds Validation"]
        Validation --> ServiceLayer["Business Logic & Audit Logging"]
    end

    ServiceLayer --> SQLite[("Encrypted / Protected SQLite DB")]
```

---

## 2. Authentication & Credential Security

### 2.1 Password Hashing (Argon2id)
All user passwords are encrypted using memory-hard **Argon2id** hashing via the maintained `argon2-cffi` library:
- **Type**: Argon2id (hybrid variant offering optimal resistance to side-channel and GPU cracking attacks).
- **Time Cost**: 3 iterations.
- **Memory Cost**: 65,536 KiB (64 MiB).
- **Parallelism**: 4 lanes / threads.
- **Salt**: 16 cryptographically secure random bytes generated per hash.
- **Backward Compatibility**: Existing bcrypt hashes are verified and automatically upgraded on subsequent login.

### 2.2 JWT Session & Revocation Management
- **Token Format**: Standard JSON Web Token (JWT) signed with HMAC-SHA256 (`HS256`).
- **Secret Isolation**: `SECRET_KEY` is loaded strictly from environment variables and never committed to source code.
- **Expiry Window**: 60 minutes default.
- **Revocation Blacklist**: When a user logs out (`POST /api/v1/auth/logout`), the token signature is persisted in the `revoked_tokens` table. Every incoming request verifies that the bearer token does not appear in the revoked registry.

### 2.3 Brute-Force Abuse Protection
- **Mechanism**: The login service monitors failed authentication attempts (`LOGIN_FAILURE` in `audit_logs`).
- **Threshold**: Accounts experiencing $\ge 5$ consecutive failures within a rolling 15-minute window are locked.
- **Response**: The API immediately returns `HTTP 429 Too Many Requests` with a descriptive retry cooldown message.

---

## 3. Authorization & Role-Based Access Control (RBAC)

### 3.1 Strict Privilege Escalation Blocks
- **Public Registration**: `POST /api/v1/auth/register` explicitly forbids privilege escalation. Any client-supplied payload attempting `role: "admin"` is intercepted and either rejected or coerced to `role: "student"`.
- **Administrative Account Bootstrapping**: Administrator accounts can only be provisioned through secure CLI scripts (`python -m app.scripts.create_admin`) or by authenticated institutional super-administrators.

### 3.2 Student Ownership & Isolation Boundaries
- **Identity Derivation**: All `/api/v1/students/*` and `/api/v1/predictions` routes derive the student profile ID directly from the validated JWT token principal.
- **Client-Supplied ID Tampering**: Client-supplied `student_id` fields are completely ignored in user-scoped mutations.
- **Cross-Student Prediction Isolation**: A student querying `GET /api/v1/predictions/{id}` belonging to another student receives `HTTP 404 Not Found`, preventing account enumeration or information leakage.

---

## 4. Input Bounds Validation & File Upload Security

### 4.1 Strict Schema Constraints (Pydantic V2)
- All numeric academic scores (`ssc_p`, `hsc_p`, `degree_p`, `mba_p`) are strictly bounded between $0.0$ and $100.0$.
- `current_cgpa` is bounded between $0.0$ and $10.0$.
- Backlogs are bounded between $0$ and $30$.
- Submissions violating these bounds immediately trigger `HTTP 422 Unprocessable Entity` without reaching the database or ML inference models.

### 4.2 File Upload Hardening
Institutional dataset uploads via `POST /api/v1/admin/datasets/validate` are fortified against common vulnerabilities:
- **Maximum File Size**: Strict enforcement of $10\text{MB}$ ceiling (`MAX_DATASET_UPLOAD_SIZE = 10 * 1024 * 1024`). Files exceeding this size are rejected with `HTTP 413 Payload Too Large`.
- **MIME & Extension Whitelist**: Only `.csv` files and `text/csv` / `application/vnd.ms-excel` types are permitted. Executables, scripts, and archives are blocked with `HTTP 422`.
- **Path Traversal Sanitization**: Uploaded filenames are stripped using `Path(file.filename).name` to eliminate directory traversal sequences (e.g. `../../etc/passwd`).

---

## 5. Information Leakage & Production Shielding

### 5.1 Stack Trace Suppression
In production mode (`DEBUG=false`), the global unhandled exception handler in `app/main.py` intercepts any uncaught internal errors and returns a generic, sanitized JSON response:
```json
{
  "detail": "An internal server error occurred. Please contact the system administrator."
}
```
Internal Python stack traces, file paths, database queries, and environment details are never exposed to clients.

### 5.2 Content Security & HTTP Security Headers
The production Nginx proxy injects the following security headers:
- `X-Frame-Options: DENY` (Clickjacking defense)
- `X-Content-Type-Options: nosniff` (MIME-sniffing prevention)
- `X-XSS-Protection: 1; mode=block` (Reflected XSS filter)
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Content-Security-Policy: default-src 'self' ...`
