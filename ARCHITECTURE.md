# System Architecture Documentation

## 1. Architectural Style & Principles
The **Student Placement Prediction System** employs a modern decoupled **Client-Server Architecture**:
- **Client Tier**: A Single Page Application (SPA) built with React 18, Vite, TypeScript, and Tailwind CSS. State is managed locally via React Context and Hooks, while data fetching is segregated into a modular API service layer.
- **Server Tier**: A high-performance Python FastAPI REST application organized around modular routers, domain services, Pydantic data transfer schemas, and SQLAlchemy data models.
- **Persistence Tier**: SQLite relational database managed through SQLAlchemy ORM with migrations orchestrated via Alembic (Phase 2).
- **Inference & Explainability Engine**: Standalone ML service layer leveraging serialized Scikit-Learn/XGBoost pipelines and TreeSHAP explainers (Phase 3 & 4).

---

## 2. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client ["Frontend Tier (React + Vite + TypeScript)"]
        UI["UI Layer\nTailwind CSS + shadcn/ui"]
        Router["React Router v6\nRole Guards (Student / Admin / Public)"]
        State["Auth Context & Form State\n(React Hook Form + Zod)"]
        Services["Service Layer (Axios)\nauthService / studentService / adminService"]
    end

    subgraph Server ["Backend Tier (Python 3.10+ & FastAPI)"]
        API["FastAPI Application (Port 8000)"]
        Routers["Versioned Routers (/api/v1)\n/auth | /students | /predictions | /admin"]
        Middleware["Security & CORS Middleware"]
        BizLogic["Service Layer\nAuthService | StudentService | PredictService"]
    end

    subgraph Storage ["Persistence & Model Storage"]
        DB[(SQLite Database\nplacement.db)]
        Models["ML Artifact Store\n(active_model.json + *.joblib)"]
    end

    UI --> Router
    Router --> State
    State --> Services
    Services -- "HTTP / JSON (REST)" --> API
    API --> Middleware
    Middleware --> Routers
    Routers --> BizLogic
    BizLogic --> DB
    BizLogic --> Models
```

---

## 3. Directory & Folder Structure

```
student placement system2/
├── PROJECT_PLAN.md               # Multi-phase engineering roadmap & milestone tracking
├── ARCHITECTURE.md               # Architecture, module design, data flow & security
├── README.md                     # Setup, local development, and test instructions
├── .gitignore                    # Version control ignore rules (DBs, logs, nodes)
├── backend/                      # Python FastAPI application
│   ├── app/
│   │   ├── core/                 # App security, token utils, dependencies
│   │   ├── models/               # SQLAlchemy ORM database models (Phase 2)
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── routers/              # Route controllers (/auth, /students, /admin, etc.)
│   │   ├── services/             # Core business logic
│   │   ├── ml/                   # ML training, preprocessing, inference scripts
│   │   ├── config.py             # Environment configuration
│   │   ├── database.py           # SQLite connection & session maker
│   │   └── main.py               # Application factory & CORS setup
│   ├── tests/                    # Pytest test suites
│   ├── .env.example              # Template backend environment variables
│   └── requirements.txt          # Python dependency specifications
├── frontend/                     # React 18 + Vite frontend application
│   ├── public/                   # Static assets & favicon
│   ├── src/
│   │   ├── api/                  # Dedicated service layer (Axios HTTP clients)
│   │   │   ├── client.ts         # Axios instance & interceptors
│   │   │   ├── authService.ts    # Login, registration, token storage
│   │   │   ├── studentService.ts # Student profile, academics, skills
│   │   │   └── adminService.ts   # Placement KPIs, student table, datasets
│   │   ├── components/
│   │   │   ├── common/           # StatCard, Breadcrumbs, StatusBadge, EmptyState, Modal
│   │   │   ├── layout/           # AppLayout, Navbar, Sidebar, PageHeader
│   │   │   └── ui/               # Form elements, inputs, buttons, alerts
│   │   ├── hooks/                # Custom React hooks (useAuth, useLocalStorage)
│   │   ├── lib/                  # Utility helpers (cn, formatters)
│   │   ├── pages/
│   │   │   ├── public/           # Landing, Login, Register, Unauthorized, NotFound
│   │   │   ├── student/          # Dashboard, Profile, Academics, Skills, Projects,
│   │   │   │                     # Activities, Prediction, History, Settings
│   │   │   └── admin/            # Dashboard, Students, Predictions, Analytics,
│   │   │                         # Dataset, ModelPerformance, Settings
│   │   ├── store/                # AuthContext & session state
│   │   ├── types/                # TypeScript data interfaces & types
│   │   ├── App.tsx               # Routing table & role-based guards
│   │   ├── index.css             # Tailwind v4 styles & brand variables
│   │   └── main.tsx              # React DOM entrypoint
│   ├── .env.example              # Template frontend environment variables
│   ├── package.json              # NPM dependencies & scripts
│   ├── tailwind.config.ts        # Tailwind design tokens & typography
│   ├── tsconfig.json             # TypeScript compiler settings
│   └── vite.config.ts            # Vite bundler & reverse proxy rules
├── data/                         # Datasets (raw, processed, synthetic)
├── models/                       # Versioned ML model pipelines & metadata
└── notebooks/                    # Jupyter exploratory notebooks
```

---

## 4. End-to-End Data Flow

### Student Placement Simulation Flow (Phase 1 Preview → Phase 4 Live)
1. **Input Submission**: Student enters academic scores (SSC, HSC, Degree %, E-Test), technical skills, backlogs, and work experience.
2. **Client Validation**: Zod schema validates boundary rules (e.g. CGPA between 0.0 and 10.0, percentages between 0 and 100) before network dispatch.
3. **Phase 1 State**: In Phase 1, the UI validates the input and presents a structured **Prediction Engine Placeholder**, explaining upcoming inference specifications without generating fabricated numbers.
4. **Phase 4 Execution**:
   - The backend `/predictions/predict` endpoint preprocesses input using the production feature pipeline.
   - The calibrated classification model (XGBoost / SVM) calculates binary outcome and confidence score ($P(\text{Placement} = 1)$).
   - TreeSHAP computes Shapley values quantifying feature contributions.
   - The recommendation engine aggregates negative features and generates actionable improvement targets.

### Administrative Placement Analytics Flow
1. **Aggregations**: Admin visits `/admin/dashboard` or `/admin/analytics`.
2. **KPI Engine**: Total students enrolled, placed count, placement percentage, and average eligibility scores are computed.
3. **Segregated Presentation**: Actual historical outcomes are distinctly partitioned from model-predicted estimates to preserve data integrity.
4. **Student Inspection**: Administrators can drill down into individual student profiles via a responsive modal to view comprehensive academic and skill portfolios.

---

## 5. Security & Authentication Architecture (Implemented in Phase 2)

- **Authentication Protocol**: OAuth2 Password Bearer flow with JSON Web Tokens (JWT).
- **Password Hashing**: State-of-the-art **Argon2id** password hashing via `argon2-cffi` (`time_cost=3`, `memory_cost=65536` KiB, `parallelism=4`), with transparent fallback support for legacy bcrypt verification.
- **Server-Side Token Revocation**:
  - Every access token embeds a cryptographically unique `jti` (JWT ID) claim.
  - On `POST /api/v1/auth/logout`, the server records `(jti, user_id, expires_at)` into the `revoked_tokens` table.
  - Authentication dependency (`get_current_user_with_token`) checks the blacklist on every request, rejecting revoked tokens with HTTP 401.
- **Role-Based Access Control (RBAC)**:
  - `student`: Strictly scoped via authenticated principal ID to own profile, academics, skills, projects, internships, activities, and predictions. Cross-student access is structurally prevented.
  - `admin`: Elevated access to student directory, student dossiers, verified placement outcome recording, institutional analytics, model benchmarks, and security audit logs.
  - Cross-role route access triggers HTTP 403 Forbidden.
- **Privilege Escalation Prevention**:
  - Public registration (`POST /api/v1/auth/register`) strictly forces `role="student"`. Client-supplied `admin` role is rejected with HTTP 422.
  - Mass assignment protection on profile update schemas blocks modification of `role`, `user_id`, or `placement_status`.
- **Administrative Provisioning**:
  - Admin accounts cannot be created via public APIs.
  - Provisioned securely using the administrative CLI command:
    ```bash
    python bootstrap_admin.py --email admin@university.edu --password <secret> --name "Placement Officer"
    ```
- **Auditing & Logging**:
  - Security audit logs (`AuditLog`) track sensitive events (registration, logins, failed attempts, token revocations, placement outcome recording) without leaking passwords or sensitive tokens.

---

## 6. Machine Learning Architecture & Evaluation (Implemented in Phase 3)

### A. Target & Mathematical Formulation
- **Target**: $y \in \{0, 1\}$ where $1 = \text{Placed}$ (verified recruitment offer) and $0 = \text{Not Placed}$ (participated without offer).
- **Inference Goal**: Given pre-placement feature vector $\mathbf{x} \in \mathbb{R}^{d}$, estimate calibrated conditional placement probability:
  $$\hat{p} = P(Y = 1 \mid \mathbf{x})$$
- **Decision Rule**:
  $$\hat{y} = \begin{cases} 1 & \text{if } \hat{p} \ge \tau^* \\ 0 & \text{if } \hat{p} < \tau^* \end{cases}$$
  where $\tau^*$ is the decision threshold calibrated on validation out-of-fold predictions to optimize the F1-score.

### B. Preprocessing & Leakage Prevention
- **Numerical Features** (`ssc_p`, `hsc_p`, `degree_p`, `etest_p`, `mba_p`): Imputed with median, standardized via $\mu, \sigma$ fitted exclusively on training folds.
- **Categorical Features** (`gender`, `ssc_b`, `hsc_b`, `hsc_s`, `degree_t`, `workex`, `specialisation`): Imputed with mode, encoded via `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`.
- **Target Leakage Exclusions**: Compensation (`salary`), recruitment outcomes (`company`, `role_title`, `offer_date`), and student IDs are strictly pruned prior to feature construction.

### C. Model Comparison & Selection Workflow
1. **Train/Val Split**: 80% partitioned for 5-Fold Stratified Cross-Validation; 20% partitioned as an untouched held-out test set.
2. **Algorithms Trained**:
   - **Logistic Regression**: Linear baseline with $L_2$ regularization.
   - **Decision Tree**: Non-linear baseline with depth pruning.
   - **Random Forest**: 100 bagging trees with sub-sampling.
   - **XGBoost Classifier**: Gradient boosted decision trees optimizing log-loss.
   - **Support Vector Classifier**: RBF kernel with Platt-calibrated probabilities.
3. **Selection Criterion**: Champion is chosen strictly based on **Validation F1-score**, avoiding bias toward majority class (~68% placed).
4. **Final Evaluation**: The champion is refitted on all train/val data and evaluated **exactly ONCE on the held-out test set**, recording Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC, and Brier Score.

### D. Model Registry & Serving Layer
- **Artifacts**: Packaged into `.joblib` bundles and `meta_*.json` in `models/production/` containing the full fitted Pipeline, feature names, decision threshold, SHA-256 fingerprint, and SHAP explainer background matrix.
- **Database Persistence**: Registered in `model_versions` table with complete train, validation, and test metrics JSON, distinguishing real benchmark data from synthetic testing data.
- **Model Loading Service**: `backend/app/services/model_loader.py` provides thread-safe, cached in-memory access and input validation ready for Phase 4 prediction endpoints.

---

## 7. End-to-End Prediction, SHAP Explainability & Analytics (Implemented in Phase 4)

### A. Dedicated Prediction Service (`prediction_service.py`)
- **Pipeline Caching**: Production pipeline loaded once into memory via `load_production_model()`; never retrains on student HTTP requests.
- **Input Validation**: Rejects missing required attributes, values outside $[0, 100]$ percentages, and invalid categories (HTTP 422).
- **Classification & Calibration**: Evaluates $P(Y=1 \mid \mathbf{x})$ and applies champion threshold ($\tau = 0.60$ for SVM) to assign binary `"Placed"` / `"Not Placed"`.

### B. SHAP Explainability Engine
- **Explainer Selection**:
  - Tree Models (`RandomForest`, `XGBoost`): `shap.TreeExplainer(model)` (exact, instantaneous).
  - Linear Models (`LogisticRegression`): `shap.LinearExplainer(model, X_trans)`.
  - Non-linear SVM (`SVC` with Platt probabilities): `shap.KernelExplainer(model.predict_proba, background_sample)` where `background_sample` is a pre-computed 15-sample training matrix to keep inference latency under 40ms.
- **Human-Readable UI Mappings**:
  Model feature names (e.g. `degree_p`, `workex_Yes`, `etest_p`) are mapped to clear student labels ("Undergraduate Degree % / CGPA", "Work Experience: Completed", "Aptitude & Employability Score").
- **Graceful Error Recovery**:
  If SHAP computation encounters an issue or times out, it logs a warning and returns `explanation_status = "unavailable"` with empty contributions, ensuring the primary prediction response completes successfully with HTTP 201.

### C. Grounded Recommendation Engine
- **Negative Factor Targeting**: Weakest features contributing negatively ($\phi_i < -0.01$) to the student's probability are extracted.
- **Prioritized Advice**: High-priority flags assigned to major negative drivers ($\phi_i < -0.08$), paired with actionable development guidance (e.g. aptitude test drills, internship pursuit, portfolio demonstration).
- **Empirical Guidance Framing**: Clear disclaimer stating recommendations are derived from historical cohort patterns and provide developmental direction rather than an employment guarantee.

### D. Security, Authorization & Auditing
- **Ownership Enforcement**: `POST /api/v1/predictions` derives student identity from the authenticated JWT token. Client-supplied IDs are ignored.
- **Isolation Boundaries**: Students can only retrieve their own prediction history and dossiers (`GET /predictions/{id}`). Cross-student requests return HTTP 404 to prevent enumeration.
- **Audited Administrative Access**: Admins can inspect any prediction record, automatically generating an `AuditLog` row (`action="VIEW_PREDICTION"`, target prediction ID, timestamp, client IP).
- **Admin Directory & Global SHAP**:
  - `GET /api/v1/admin/predictions`: Paginated, searchable listing of student trial records.
  - `GET /api/v1/admin/shap-summary`: Global SHAP importance rankings and holdout confusion matrix.

---

## 8. Production Deployment, Security Hardening & Operations (Phase 5)

### A. Containerized Topology
```mermaid
flowchart LR
    subgraph Host ["Production Host / Docker Engine"]
        NginxProxy["frontend:80 (Alpine Nginx)"]
        FastAPIServer["backend:8000 (Python 3.10-slim Uvicorn)"]
        VolDB[("Volume: placement_db_data\n(/app/data/placement.db)")]
        VolModels[("Volume: placement_models_data\n(/app/models/production)")]
        VolBackups[("Volume: placement_backups_data\n(/app/backups)")]
    end

    ClientBrowser((Browser Client)) -->|Port 80 HTTP/S| NginxProxy
    NginxProxy -->|SPA Static Files| ClientBrowser
    NginxProxy -->|Proxy /api/| FastAPIServer
    FastAPIServer --> VolDB
    FastAPIServer --> VolModels
    FastAPIServer --> VolBackups
```

### B. Defense-in-Depth Security Controls
- **Brute-Force Rate Limiting**: The login endpoint audits failed authentication events in `audit_logs`. Five failures within 15 minutes trigger an automated HTTP 429 lockout.
- **File Upload Restrictions**: Ingestion of training datasets enforces a $10\text{MB}$ file size ceiling, strict `.csv` MIME validation, and filename path traversal sanitization.
- **Production Error Shielding**: Uncaught server exceptions are intercepted by a global middleware handler that suppresses Python tracebacks and returns sanitized JSON 500 error messages.
- **Nginx Security Headers**: Strict Content-Security-Policy, X-Frame-Options (`DENY`), X-Content-Type-Options (`nosniff`), and X-XSS-Protection headers protect against cross-site scripting and clickjacking.

### C. Backup & Disaster Recovery Architecture
- **Online Non-blocking Backups**: Zero-downtime database backups are performed using Python's native `sqlite3.backup` API (`backend/scripts/backup_db.py`).
- **Safe Restore with Rollback**: Restorations (`backend/scripts/restore_db.py`) execute pre- and post-restore `PRAGMA quick_check;` integrity verifications and maintain temporary rollback copies in case of I/O failure.
