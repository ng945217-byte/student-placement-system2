# Student Placement Prediction System — Project Plan

## Executive Overview
The **Student Placement Prediction System** is an enterprise-grade academic analytics and machine learning application engineered to assess student academic, skill, and internship profiles to predict campus recruitment placement probability. It incorporates Explainable AI (SHAP) to provide personalized, actionable recommendations for student skill improvement, alongside a high-level institutional dashboard for Training & Placement Officers (TPO) and Academic Administrators.

---

## 1. Agreed Technology Stack

| Layer | Component | Specification |
|---|---|---|
| **Frontend Framework** | React 18 with Vite | Modern single-page application with lightning-fast HMR and optimized builds |
| **Language** | TypeScript (~5.6) | Strict type checking across components, state models, and service interfaces |
| **UI & Styling** | Tailwind CSS v4 & Lucide Icons | Utility-first CSS, responsive mobile/tablet/desktop layouts, dark navy navigation accents |
| **Component System** | shadcn/ui compatible | Accessible primitives (`@radix-ui`), custom reusable form and data components |
| **Routing** | React Router DOM v6 | Role-based protected routes (`/admin/*`, `/student/*`, public portals) |
| **Data Visualization** | Recharts | Academic KPIs, placement distribution by department, batch trends, confusion matrix |
| **Form Validation** | React Hook Form + Zod | Client-side schema validation with real-time feedback and accessible ARIA attributes |
| **Backend Framework** | Python 3.10+ / FastAPI | Clean asynchronous REST API with Pydantic validation (Phase 2 integration) |
| **Database** | SQLite | Serverless zero-configuration relational database with SQLAlchemy ORM and Alembic migrations (Phase 2) |
| **Machine Learning** | scikit-learn, XGBoost, SHAP | Supervised classification, probability calibration, and explainability (Phases 3 & 4) |

---

## 2. Multi-Phase Roadmap

```mermaid
flowchart TD
    P1["Phase 1: Project Foundation & UI Prototype (Done)"] --> P2["Phase 2: Database Schema & Authentication Backend (Done)"]
    P2 --> P3["Phase 3: Machine Learning Training & Evaluation (Done)"]
    P3 --> P4["Phase 4: End-to-End Prediction & SHAP Explainability (Done)"]
    P4 --> P5["Phase 5: Production Hardening, Containerization & Deployment (Active)"]
```

### Phase 1: Project Foundation & UI Prototype (Completed)
- Comprehensive workspace audit and structure alignment.
- Complete public, student, and admin routes with role-based navigation guards.
- Accessible UI components: Navbar with breadcrumbs, collapsible sidebar, responsive layout, KPI cards, reusable data tables, dialog modals, status badges.
- Polished authentication UI with Zod validation, password toggles, and demo credentials helpers.
- Student dashboard with profile completion indicator, academic records, skills portfolio, project tracker, extracurriculars, simulation placeholder, and history.
- Admin dashboard with placement KPIs, department/batch charts, student directory, dataset manager preview, model evaluation preview, and cycle settings.
- Clearly labelled demo/preview states indicating backend and ML pipeline dependencies for subsequent phases.

### Phase 2: Database Architecture, SQLite, Argon2id & Role-Based Authentication (Completed)
- SQLite database configuration with `PRAGMA foreign_keys = ON` connection listener.
- SQLAlchemy 2.0 ORM models:
  - `User` (email, full_name, hashed_password, role, is_active, timestamps)
  - `RevokedToken` (jti blacklist for instantaneous logout revocation)
  - `StudentProfile` (user_id FK, roll_number, gender, department, batch, placement_status, etc.)
  - `AcademicRecord` (10th/12th percentages, degree marks, current CGPA, backlogs, aptitude, communication)
  - `Skill` catalog and `StudentSkill` association with proficiency ratings (1–5) and unique constraints
  - `Project` (title, category, tech_stack, description, URLs, completed date)
  - `Internship` (organization, role, duration, description)
  - `Certification` (title, issuer, issue date, credential URL)
  - `ExtracurricularActivity` (activity_type, title, organization, description)
  - `Prediction` (student_profile_id, model_version_id, outcome, probability, SHAP JSON)
  - `ModelVersion` (model name, version, algorithm, accuracy, precision, recall, f1, ROC-AUC)
  - `VerifiedPlacementOutcome` (company, package LPA, role, status, verified by TPO)
  - `AuditLog` (user_id, action, target_type, target_id, details, ip_address, timestamp)
- Alembic migration version control (`alembic upgrade head`).
- Argon2id password hashing via `argon2-cffi` (`$argon2id$v=19$m=65536,t=3,p=4$...`) with legacy bcrypt verification fallback.
- Privilege escalation defense: public registration strictly enforces `student` role; client-supplied `admin` role returns HTTP 422.
- Admin bootstrapping CLI: `python bootstrap_admin.py` with CLI arguments and interactive prompts.
- Strict ownership isolation: students can only view and mutate their own profile, academics, skills, projects, internships, and activities.
- Admin management endpoints: student directory search/filters, full student dossier, verified placement recording, institutional analytics, model benchmarks, and audit logs.
- Frontend integration: real backend communication across `authService`, `studentService`, `adminService`, and session validation via `useAuth` hook.
- Test suite: 86 passed backend pytest unit and security tests.

### Phase 3: Machine Learning Training, Model Comparison & Evaluation (Completed)
- Dataset validation pipeline (`validate_dataset.py`) with cryptographic SHA-256 fingerprinting, class imbalance checks, duplicate detection, and automated Data Quality Assessment report generation.
- Documented feature schema (`features.py`) with strict leakage prevention (dropping `sl_no`, `salary`, post-placement offers). Documented deterministic mapping from raw student profile entities to model feature vectors.
- Reproducible Scikit-Learn `ColumnTransformer` preprocessing fitted strictly on training data folds.
- Candidate models trained and evaluated:
  - Logistic Regression (Baseline)
  - Decision Tree Classifier
  - Random Forest Classifier
  - XGBoost Classifier (`XGBClassifier`)
  - Support Vector Classifier (RBF kernel)
- 5-Fold Stratified Cross-Validation on Train/Val partition; held-out Test set (20%) evaluated strictly ONCE.
- Comprehensive metric tracking: Accuracy, Precision (binary & macro), Recall (binary & macro), F1-Score (binary & macro), ROC-AUC, PR-AUC, Confusion Matrix, and Brier Score calibration diagnostics.
- Decision threshold calibration scanning out-of-fold validation probabilities.
- Model champion selection governed strictly by Validation F1-score (balancing precision and recall on imbalanced recruitment data; never training accuracy).
- Versioned model serialization (`models/production/*.joblib` and `meta_*.json`) with active model pointer management (`active_model.json`).
- Persistent database model registry in `model_versions` table distinguishing training, validation, held-out test metrics, dataset size, and synthetic vs real data provenance.
- Thread-safe production model loader service (`app/services/model_loader.py`) ready for Phase 4 prediction & SHAP API integration.
- Dedicated Phase 3 test suite: 17 tests covering validation, leakage prevention, reproducibility, thresholding, and inference (total 103 passed tests across the application).
### Phase 4: End-to-End Placement Prediction, SHAP Explainability & Analytics (Completed)
- Dedicated prediction service (`backend/app/services/prediction_service.py`):
  - Loads validated production model and calibrated threshold ($\tau = 0.60$) without retraining on student requests.
  - Validates feature schema, input bounds, and categorical values.
  - Computes model-appropriate SHAP explanations (`TreeExplainer` for trees, `LinearExplainer` for linear, `KernelExplainer` with sampled background matrix for SVM).
  - Maps model features to human-readable UI labels (e.g. `ssc_p` $\rightarrow$ "Secondary School (10th) %").
  - Identifies top positive and negative contributions, generating targeted, actionable recommendations.
  - Includes robust try-except error handling: if SHAP calculation encounters any issue, gracefully sets `explanation_status = "unavailable"` without failing the HTTP 201 response.
- Prediction REST API:
  - `POST /api/v1/predictions`: authenticated student endpoint; derives student identity from JWT principal token; stores snapshot in SQLite `predictions` table.
  - `GET /api/v1/predictions/history` & `GET /api/v1/predictions`: student retrieves only their own prediction logs.
  - `GET /api/v1/predictions/{id}`: students can only access their own prediction; admin access is authorized and audited in `audit_logs` (`action="VIEW_PREDICTION"`).
  - `GET /api/v1/admin/predictions`: admin searches and inspects student prediction audit logs.
  - `GET /api/v1/admin/shap-summary`: returns active champion model's global SHAP feature importance rankings and confusion matrix.
- Frontend UI Polish:
  - `PredictionPage.tsx`: real prediction form auto-filled from student profile; live inference assessment; probability meter with decision threshold indicator; interactive waterfall/bar chart of SHAP contributions (positive green, negative red); personalized recommendation cards; empirical cohort guidance disclaimer.
  - `HistoryPage.tsx`: displays real historical simulation runs; interactive modal to inspect full prediction dossier and SHAP factors.
  - `DashboardPage.tsx`: displays latest simulation assessment or prompts student to evaluate profile.
  - `PredictionsPage.tsx` (Admin): lists all student trials with name, roll number, department, estimated probability, verified status, and detail modal.
  - `ModelPerformancePage.tsx` (Admin): displays cross-validation benchmarks for all 5 models; active champion status; global SHAP feature importance bars; holdout confusion matrix.
  - `AnalyticsPage.tsx` (Admin): strictly partitions verified placement recruitment outcomes from model-predicted estimates.
- Comprehensive Testing & Verification:
  - 11 dedicated Phase 4 backend tests covering inference, SHAP, fallbacks, thresholding, authorization, and audit logging.
  - Total backend test suite: **114 passed tests across 8 test files**.
  - Frontend TypeScript build & ESLint: **0 errors, 0 warnings**.

### Phase 5: Production Hardening, Quality Assurance, Documentation & Deployment (Completed)
- **Application Security & Hardening**:
  - Brute-force login abuse rate limiting: blocks accounts after $\ge 5$ consecutive failures in a 15-minute window with `HTTP 429 Too Many Requests`.
  - Secure dataset file upload validation: enforces $10\text{MB}$ file size limit (`HTTP 413`), CSV format whitelist (`HTTP 422`), and path traversal sanitization.
  - Production error shielding: global exception handler suppresses internal Python tracebacks and returns sanitized JSON 500 error messages.
  - Privilege escalation defense: public registration payload strictly coerces or rejects non-student roles.
  - Student ownership and cross-student isolation: prevents unauthorized access to student profiles, academic records, and prediction histories.
- **Frontend Live State Integration**:
  - Removed all Phase 1 placeholder notices across all student and admin pages.
  - Profile, Academics, Skills, Projects, Activities, Settings, Admin Students, and Dataset Management connected directly to backend services.
  - Zero ESLint errors, zero ESLint warnings, and zero TypeScript build errors.
- **Automated Quality Assurance**:
  - Created `test_phase5_e2e_scenarios.py` implementing Scenarios A (Student Complete Lifecycle), B (Admin Complete Lifecycle), C (Security Boundaries & Failure Modes), and D (Clean Database Integrity & Backup/Restore).
  - Total backend test suite: **123 tests passed out of 123 (100% pass rate) across 9 test suites**.
- **Deployment & Containerization**:
  - Production `backend/Dockerfile` using Python 3.10-slim with non-root security principles and health checks.
  - Multi-stage `frontend/Dockerfile` using Node 20 builder and Alpine Nginx server with SPA fallback and security headers.
  - Root `docker-compose.yml` with persistent volume mappings for SQLite database, ML models, and backup archives.
  - ACID-compliant SQLite online backup and restore CLI scripts (`backend/scripts/backup_db.py`, `backend/scripts/restore_db.py`).
- **Comprehensive Documentation Suite**:
  - `docs/API.md`: Full REST API reference with OpenAPI schemas, status codes, and curl examples.
  - `docs/DATABASE.md`: Relational ER diagrams, constraint specifications, Alembic migrations, and PostgreSQL migration roadmap.
  - `docs/ML_PIPELINE.md`: Data ingestion, leakage prevention rules, 5-fold CV evaluation matrix, threshold calibration, and SHAP explainability.
  - `docs/SECURITY.md`: Security architecture, Argon2id parameters, JWT revocation blacklist, RBAC boundaries, upload controls, and stack trace suppression.
  - `docs/DEPLOYMENT.md`: Production deployment guide, Docker Compose setup, persistent volume requirements, Nginx reverse proxying, and SSL/TLS termination.
  - `docs/TEST_REPORT.md`: Exhaustive test report covering 123 automated tests, scenario outcomes, and static code analysis.

---

## 3. Project Deliverables Verification Checklist

- [x] **Phase 1: Foundation & UI Prototype**: Responsive white-dominant UI with dark navy navigation, Recharts analytics, Zod forms, and full client routing.
- [x] **Phase 2: Database & Role-Based Authentication**: SQLite with SQLAlchemy 2.0, Alembic migrations, Argon2id hashing, JWT revocation blacklist, and role-based access control.
- [x] **Phase 3: Machine Learning Training & Evaluation**: Leakage-safe feature engineering, 5-fold CV, XGBoost champion model selection, and calibrated decision threshold ($\tau = 0.60$).
- [x] **Phase 4: End-to-End Prediction & SHAP Explainability**: Production inference service, TreeSHAP / KernelSHAP feature decomposition, personalized actionable recommendations, and snapshot persistence.
- [x] **Phase 5: Final QA, Security Audit, Documentation & Deployment**: 123 passing automated tests (100%), brute-force rate limiting, upload restrictions, error shielding, Docker Compose stack, backup/restore scripts, and complete documentation manuals.
