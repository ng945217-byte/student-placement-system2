# Student Placement Prediction System — Complete Hinglish Master Guide

> **Document Type**: Line-by-Line Hinglish Comprehensive Study, Architecture & Viva Guide  
> **Target Audience**: BCA / B.Tech Computer Science Students learning Full-Stack Development and AI/ML  
> **Source of Truth**: Actual Repository Codebase (FastAPI + React 18 + SQLite + Scikit-Learn + SHAP)

---

## Table of Contents
- [PART 1: POORA PROJECT SIRF 50 LINES MEIN](#part-1-poora-project-sirf-50-lines-mein)
- [PART 2: COMPLETE DEEP EXPLANATION OF THE PROJECT](#part-2-complete-deep-explanation-of-the-project)
  - [SECTION A — PROJECT OVERVIEW](#section-a--project-overview)
  - [SECTION B — COMPLETE ARCHITECTURE](#section-b--complete-architecture)
  - [SECTION C — TECHNOLOGY STACK (WHAT, WHY, WHERE)](#section-c--technology-stack-what-why-where)
  - [SECTION D — DIRECTORY STRUCTURE & FILE-BY-FILE GUIDE](#section-d--directory-structure--file-by-file-guide)
  - [SECTION E — FRONTEND IN DETAIL (REACT + VITE + TAILWIND)](#section-e--frontend-in-detail-react--vite--tailwind)
  - [SECTION F — BACKEND IN DETAIL (FASTAPI + DEPENDENCIES + APIS)](#section-f--backend-in-detail-fastapi--dependencies--apis)
  - [SECTION G — DATABASE IN DETAIL (SQLITE + SQLALCHEMY + ALEMBIC)](#section-g--database-in-detail-sqlite--sqlalchemy--alembic)
  - [SECTION H — MACHINE LEARNING FROM ZERO TO IMPLEMENTATION](#section-h--machine-learning-from-zero-to-implementation)
  - [SECTION I — SHAP IN DETAIL (EXPLAINABLE AI)](#section-i--shap-in-detail-explainable-ai)
  - [SECTION J — AUTHENTICATION AND SECURITY](#section-j--authentication-and-security)
  - [SECTION K — END-TO-END CODE TRACES & WORKFLOWS](#section-k--end-to-end-code-traces--workflows)
  - [SECTION L — RUNNING AND DEBUGGING (WINDOWS LAUNCHER)](#section-l--running-and-debugging-windows-launcher)
  - [SECTION M — TESTING AND QUALITY ASSURANCE](#section-m--testing-and-quality-assurance)
  - [SECTION N — COMPLETE PROJECT VIVA (60+ QUESTIONS & DETAILED ANSWERS)](#section-n--complete-project-viva-60-questions--detailed-answers)
  - [SECTION O — GLOSSARY AND FINAL REVISION](#section-o--glossary-and-final-revision)

---

# PART 1: POORA PROJECT SIRF 50 LINES MEIN

1. Is project ka naam **Student Placement Prediction System with Explainable AI (SHAP)** hai, jo students ki placement probability predict karta hai aur transparent mathematical explanation deta hai.
2. Problem yeh hai ki students ko aakhri waqt tak pata nahi chalta ki unki placement readiness kitni hai aur traditional systems black-box ki tarah bina reason ke result dete hain.
3. Main objective hai students ko calibrated placement probability dena, SHAP ke through unke strengths aur weaknesses explain karna, aur 0–100 performance scorecards provide karna.
4. Target users do hain: Students (jo apni profile aur prediction dekhte hain) aur Training & Placement Officers / TPO Admins (jo batch-level analytics aur student dossiers monitor karte hain).
5. Student features mein personal profile management, academic records entry, real-time ML prediction, SHAP visual charts, 0–100 indicators, aur prediction history tracking shaamil hain.
6. Admin features mein college placement KPI dashboard, department-wise charts, searchable student directory with CGPA filters, student dossiers, verified placement recording, aur global SHAP analytics aate hain.
7. Frontend React 18, Vite 5, TypeScript 5.6, Tailwind CSS v4, Lucide React icons, aur Recharts charting library par bana hua hai.
8. Backend modern asynchronous Python framework FastAPI aur Uvicorn ASGI server par implement kiya gaya hai.
9. Database relational SQLite (`backend/placement.db`) hai jise SQLAlchemy ORM manage karta hai aur schema migrations Alembic se handle hoti hain.
10. Application ke do main entry points hain: Backend ke liye `backend/app/main.py` aur Frontend ke liye `frontend/src/main.tsx` (jise Vite `index.html` mein load karta hai).
11. Project structure mein `frontend/` (React UI), `backend/` (FastAPI app, tests, scripts), `models/production/` (trained `.joblib` artifacts), aur root batch scripts (`run.bat`, `stop.bat`) hain.
12. Frontend aur Backend HTTP RESTful APIs ke through JSON format mein communicate karte hain.
13. Har authenticated API request ke sath Axios interceptor HTTP Authorization header mein `Bearer <JWT_TOKEN>` bhejta hai aur response JSON object milta hai.
14. Authentication ke liye RFC 9106 compliant **Argon2id** password hashing aur stateless **JSON Web Tokens (JWT)** with HS256 algorithm use hote hain.
15. Authorization Role-Based Access Control (RBAC) se enforce hoti hai jahan `require_student` aur `require_admin` FastAPI dependencies server-side check karti hain; public register strictly `student` role deta hai.
16. Student profile mein roll number, department, batch year, 10th %, 12th %, Degree %, CGPA, backlogs count, skills, projects, aur internships ka data store hota hai.
17. Database schema mein `users`, `student_profiles`, `academic_records`, `student_skills`, `projects`, `internships`, `activities`, `prediction_history`, `verified_outcomes`, `revoked_tokens`, aur `audit_logs` tables hain.
18. Dataset standard campus placement benchmark hai jisme 215 past students ke academic aur demographic records hain.
19. ML input features mein `ssc_p`, `hsc_p`, `degree_p`, `etest_p`, `mba_p`, `workex`, `gender`, `hsc_s`, `degree_t` hain aur target variable binary `status` (1 = Placed, 0 = Not Placed) hai.
20. Active champion ML algorithm **Support Vector Machine (SVC)** with Radial Basis Function (RBF) kernel aur Platt probability calibration (`probability=True`) hai.
21. Data preprocessing mein continuous numbers ke liye `StandardScaler()` aur categorical text ke liye `OneHotEncoder(handle_unknown='ignore')` use hua hai.
22. Model training 80% train split par hoti hai aur 20% unseen test split par evaluate ki jati hai bina kisi data leakage ke.
23. Model evaluation mein Test Accuracy $\approx 75.0\%$, ROC-AUC $\approx 0.85$, F1-Score $\approx 0.80$, aur Brier calibration score $\approx 0.1616$ verified hain.
24. Trained pipeline `models/production/pipeline_SVM_*.joblib` mein serialize hai aur metadata `meta_SVM_*.json` aur `active_model.json` mein store rehta hai.
25. Prediction workflow mein student form bharta hai, input features scale hote hain, SVM pipeline calibrated probability return karti hai, aur SHAP explainer feature contributions calculate karta hai.
26. Placement probability ek statistical likelihood (0.00 se 1.00) hai; model conservative threshold **$0.60$** use karta hai taaki unplaced student ko galat confirmation na mile.
27. SHAP (SHapley Additive exPlanations) Lloyd Shapley ki cooperative game theory use karke prove karta hai ki har feature ne prediction ko baseline average se kitna badhaya ya ghataya.
28. Positive SHAP value (+ve green) placement probability ko upar push karti hai jabki Negative SHAP value (-ve red) probability ko neeche kheenchti hai.
29. Implemented **0–100 Feature Scoring Engine** (`scoring_service.py`) har parameter ko normalize karta hai: Green ($\ge 70$, strong), Amber ($50-69$, moderate), aur Red ($< 50$, weak).
30. Admin analytics mein batch-wide placement percentage, department distribution, CGPA-wise placement trends, aur global SHAP feature importance rankings live calculate hoti hain.
31. Admin portal par CSV dataset upload aur schema validation (`/api/v1/admin/datasets/validate`) implemented hai jo columns aur 10MB file limit verify karta hai.
32. Input validation Pydantic schemas se hoti hai jo boundary checking karti hain (e.g. invalid percentage par `422 Unprocessable Entity`), aur errors try-catch se handle hote hain.
33. Security measures mein memory-hard Argon2id hashing, logout par database JTI blacklisting, brute-force lockout (15 min mein 5 fail par 429), aur IDOR data isolation shaamil hain.
34. Configuration `backend/app/config.py` Pydantic Settings class se `backend/.env` file read karti hai jisme `SECRET_KEY` cryptographically random generate hoti hai.
35. SQLite persistence direct file `backend/placement.db` mein hoti hai aur schema modifications `alembic upgrade head` se bina data lose kiye apply hoti hain.
36. Windows single-click launcher `run.bat` Python/Node check karta hai, venv banata hai, migrations aur champion model verify karta hai, aur `runner.py` supervisor ke through app launch karta hai.
37. Frontend `npm run build` TypeScript aur Vite Rollup se clean bundle compile karta hai; Backend `pytest` 57 automated tests ko 10 second ke andar pass karta hai.
38. Important limitations yeh hain ki SQLite enterprise multi-tenant cloud concurrency ke liye nahi hai, model real-time market layoffs predict nahi kar sakta, aur interview soft skills data mein nahi hain.
39. Data leakage se bachne ke liye `StandardScaler` strictly training split par fit hota hai aur test data par sirf transform hota hai.
40. Student workflow: Form Fill $\rightarrow$ Axios POST $\rightarrow$ FastAPI Router $\rightarrow$ RBAC Check $\rightarrow$ SVM Inference $\rightarrow$ SHAP Calculation $\rightarrow$ 0–100 Scoring $\rightarrow$ DB Save $\rightarrow$ UI Render.
41. Admin workflow: CLI Se Provisioning $\rightarrow$ Login $\rightarrow$ Institutional Dashboard $\rightarrow$ Student Directory Search $\rightarrow$ Dossier View $\rightarrow$ Job Offer Verification.
42. React frontend presentation handle karta hai, FastAPI business logic aur security enforce karta hai, SQLite persistent state rakhta hai, aur Scikit-Learn/SHAP mathematical intelligence provide karte hain.
43. Important Python dependencies: `fastapi`, `uvicorn`, `sqlalchemy`, `alembic`, `argon2-cffi`, `python-jose`, `scikit-learn`, `shap`, `joblib`, `pandas`, `pydantic`.
44. Actual testing status mein **57 backend unit/integration tests fully PASSED** hain, ESLint 0 errors deta hai, aur frontend production build completely error-free hai.
45. Multi-tenant live cloud hosting, automated resume PDF OCR extraction, aur live email notifications current codebase mein unverified / planned future scope hain.
46. Yeh project isliye useful hai kyunki yeh student ko aakhri semester se pehle unki academic kamiyon ko sudharne ka actionable mathematical roadmap deta hai.
47. Main technical challenge tha UI scrolling architecture (rubber-band bounce hatana) aur heavy SHAP matrix calculations ko real-time API response mein smoothly integrate karna.
48. Future scope mein PDF resume parser via NLP/Named Entity Recognition, PostgreSQL migration, aur AWS/Docker container deployment shaamil hain.
49. **Viva One-Line Intro (Hinglish)**: "Sir, hamara project ek intelligent placement predictor hai jo calibrated probability deta hai aur SHAP use karke student ko mathematically explain karta hai ki unki chances kyun badhi ya ghati."
50. **Viva One-Line Intro (English)**: "Our system is an end-to-end placement prediction web platform that combines calibrated machine learning with Explainable AI (SHAP) and 0–100 readiness scorecards to provide transparent academic guidance."

---

# PART 2: COMPLETE DEEP EXPLANATION OF THE PROJECT

---

## SECTION A — PROJECT OVERVIEW

### 1. The Real-World Problem
University aur engineering/management colleges mein har saal final year placement drives hoti hain. Lekin 80% students ko aakhri samay tak yeh pata hi nahi hota ki unki profile company standards ke hisab se kitni ready hai.
- **Problem 1 (Late Realization)**: Student ko 7th ya 8th semester mein pata chalta hai ki unka aptitude score kam tha ya internship experience missing tha, jab sudharne ka time khatam ho chuka hota hai.
- **Problem 2 (Black-Box Confusion)**: Agar koi mock test ya online placement portal student ko bolta hai *"Aapka 60% chance hai"*, toh student confuse ho jata hai: *"Mera CGPA kam hai isliye 60% mila, ya backlogs ki wajah se?"*
- **Problem 3 (TPO Blind Spots)**: Training & Placement Officers (TPOs) hazaro students ka data Excel spreadsheets mein maintain karte hain. Excel se yeh identify karna mushkil hota hai ki kaunse students "Borderline Risk" category mein hain jinhe extra training ki zaroorat hai.

### 2. The Solution (What This System Does)
Hamara system ek **Full-Stack Intelligent Web Application** hai jo:
1. Student ke complete academic parameters (10th %, 12th %, Degree %, Employability/Aptitude Test Score, Communication Score, aur Internship/Work Experience) collect karta hai.
2. Trained Machine Learning Pipeline (Support Vector Machine) ke through student ki **Calibrated Placement Probability** calculate karta hai.
3. **Explainable AI (SHAP)** ke through student ko exact positive aur negative factors dikhata hai.
4. Har feature par **0–100 Normalized Performance Score** aur Green/Amber/Red indicators provide karta hai.
5. College TPO ko batch-wide analytics, CGPA filters, student dossiers, aur verified placement recording ka interface deta hai.

### 3. What the System CAN and CANNOT Do (Honest Scope)
- **CAN DO**: High-accuracy calibrated tabular predictions, mathematical SHAP feature attribution, independent dual-pane dashboard scrolling, Argon2id security, student-admin isolation, offline local execution on Windows.
- **CANNOT DO (Out of Scope)**: Soft skills (interview body language, spoken tone) assess nahi kar sakta, live macro-economic hiring freezes predict nahi kar sakta, aur currently resume PDF se text OCR parse nahi karta (features student ko enter karne padte hain).

---

## SECTION B — COMPLETE ARCHITECTURE

### 1. Application Layers Explained
Application 4 decoupled layers mein divided hai:
1. **Presentation Layer (Frontend)**: React 18 Single Page Application (SPA) jo Vite dev server se serve hoti hai. Pure UI ko Tailwind CSS v4 styling aur Lucide icons se design kiya gaya hai.
2. **API & Security Gateway (Backend)**: FastAPI asynchronous ASGI server jo port 8000 par listen karta hai. Authentication, RBAC, Pydantic validation, aur error handling isi layer par hoti hai.
3. **Intelligence & Logic Layer (Services & ML)**: `prediction_service.py`, `scoring_service.py`, `model_loader.py`, aur SHAP explainer jo models aur algorithms execute karte hain.
4. **Data Persistence Layer (Storage)**: Relational tables ke liye SQLite database (`placement.db`) aur serialized ML weights ke liye `models/production/` directory.

### 2. Mermaid Architecture Diagram

```mermaid
flowchart TB
    subgraph ClientLayer ["🖥️ Presentation Layer (Port 5173)"]
        Browser["Student / Admin Web Browser"]
        ReactApp["React 18 SPA (Vite + TS + Tailwind CSS)"]
        AuthContext["Auth Context & Token Store"]
        AxiosClient["Axios HTTP Client (/api/v1)"]
        Browser <--> ReactApp
        ReactApp --> AuthContext
        ReactApp --> AxiosClient
    end

    subgraph ProcessSupervisor ["⚙️ Windows Supervisor"]
        Batch["run.bat Launcher"]
        Runner["backend/scripts/runner.py (.launcher.pids)"]
        Batch --> Runner
        Runner -.->|Spawns & Monitors| ReactApp
        Runner -.->|Spawns & Health-Checks| FastAPIApp
    end

    subgraph APILayer ["⚡ Backend Gateway (Port 8000)"]
        FastAPIApp["FastAPI Instance (app/main.py)"]
        CORS["CORS Middleware (localhost:5173)"]
        Dependencies["app/core/dependencies.py (require_student, require_admin)"]
        SecurityCore["app/core/security.py (Argon2id + JWT + JTI)"]
        Routers["Routers: auth.py, students.py, predictions.py, admin.py"]
        
        FastAPIApp --> CORS
        FastAPIApp --> Routers
        Routers --> Dependencies
        Dependencies --> SecurityCore
    end

    subgraph LogicLayer ["🧠 Intelligence & Service Layer"]
        AuthService["auth_service.py (Registration, Lockout)"]
        StudentService["student_service.py (Profiles, Academics)"]
        PredService["prediction_service.py (Inference, DB Sync)"]
        ScoringService["scoring_service.py (0-100 Normalization)"]
        ModelLoader["model_loader.py (In-Memory Pipeline Cache)"]
        ShapEngine["SHAP Kernel/Tree Explainer"]

        Routers --> AuthService
        Routers --> StudentService
        Routers --> PredService
        PredService --> ModelLoader
        PredService --> ShapEngine
        PredService --> ScoringService
    end

    subgraph StorageLayer ["💾 Storage & Artifacts Layer"]
        DB[("placement.db (SQLite via SQLAlchemy ORM)")]
        AlembicEngine["Alembic Migrations (alembic/versions)"]
        ModelFiles[("models/production/ (pipeline_SVM_*.joblib, active_model.json)")]

        AuthService <--> DB
        StudentService <--> DB
        PredService <--> DB
        AlembicEngine -.-> DB
        ModelLoader <--> ModelFiles
    end

    AxiosClient <-->|JSON REST over HTTP| FastAPIApp
```

### 3. Step-by-Step Architecture Walkthrough
1. Student browser mein form bharta hai aur "Generate Prediction" click karta hai.
2. React client request payload serialize karta hai aur Axios interceptor ke through `Authorization: Bearer <token>` header laga kar backend port 8000 par bhejta hai.
3. FastAPI router dependency `require_student` execute karta hai. Yeh token decode karta hai, SQLite `revoked_tokens` table check karta hai, aur user ka role verify karta hai.
4. Valid request `prediction_service.py` ko pass hoti hai.
5. Service feature schema `app/ml/features.py` ke mutabiq validation aur default imputation karti hai.
6. `model_loader.py` pre-loaded in-memory Support Vector Machine pipeline se `predict_proba` call karke calibrated probability nikalta hai.
7. SHAP Explainer model aur input feature vector ko evaluate karke har feature ka exact marginal Shapley value ($\phi_i$) calculate karta hai.
8. `scoring_service.py` har raw feature ko 0–100 standard scale par normalize karke Green/Amber/Red performance tier assign karta hai.
9. Pura result `prediction_history` table mein save hota hai aur JSON format mein frontend ko return hota hai.
10. Frontend React cards aur Recharts visual gauges ko re-render karke screen par detailed report dikhata hai.

---

## SECTION C — TECHNOLOGY STACK (WHAT, WHY, WHERE)

### 1. Detailed Breakdown of Every Library

| Technology | What is it? (Beginner Hindi) | Why is it used? (Project Reason) | Where is it used? (Actual Files) | What happens if removed? |
| :--- | :--- | :--- | :--- | :--- |
| **FastAPI** | Modern asynchronous Python web framework for building APIs. | Native async support, high performance, automatic Pydantic request validation, and automatic Swagger docs (`/docs`). | `backend/app/main.py`, `backend/app/routers/*.py` | Pura backend crash ho jayega; APIs ko Flask ya Django mein scratch se rewrite karna padega. |
| **Uvicorn** | Lightning-fast ASGI web server for Python. | FastAPI ko HTTP network requests ke sath bind karke run karne ke liye zaroori server engine hai. | `backend/scripts/runner.py`, `run.bat` | Python backend start hi nahi ho payega; browser backend connect nahi kar payega. |
| **SQLite** | Serverless, self-contained relational SQL database. | College demo aur single-host runs ke liye zero-configuration database hai; external server install nahi karna padta. | `backend/placement.db`, `backend/app/database.py` | Relational tables nahi rahengi; MySQL ya PostgreSQL alag se setup aur run karna padega. |
| **SQLAlchemy** | Python Object Relational Mapper (ORM). | Database tables ko Python classes ke roop mein map karta hai, raw SQL likhne ki zaroorat nahi padti, SQL injection rokta hai. | `backend/app/models/*.py`, `backend/app/database.py` | Queries manually raw string SQL mein likhni padengi, type-safety chali jayegi, security risk badhega. |
| **Alembic** | Lightweight database migration tool for SQLAlchemy. | Jab models mein naye columns add hote hain, Alembic bina existing data delete kiye database schema alter kar deta hai. | `backend/alembic/`, `backend/alembic.ini` | Model update hone par tables drop karke pura data lose ho sakta hai. |
| **Argon2id** | Gold-standard cryptographic password hashing algorithm. | Winner of Password Hashing Competition; memory-hard hai, attacker GPU use karke password brute-force nahi kar sakta. | `backend/app/core/security.py`, `auth_service.py` | Passwords vulnerable ho jayenge aur security audit fail ho jayega. |
| **python-jose** | JWT (JSON Web Token) encoding and decoding library. | Stateless authentication tokens generate aur verify karta hai; session management provide karta hai. | `backend/app/core/security.py`, `dependencies.py` | User login ke baad identify nahi ho sakega; har request par password mangna padega. |
| **Scikit-Learn** | Primary classical Machine Learning library for Python. | Data preprocessing (StandardScaler, OneHotEncoder), model training (SVM), metrics calculation, aur pipeline integration. | `backend/app/ml/*.py`, `model_loader.py` | Machine Learning classification pipeline execute nahi ho payega. |
| **SHAP** | Game-theory based Explainable AI (XAI) framework. | Black-box model ko transparent banata hai; har factor ka positive/negative impact mathematically nikalta hai. | `backend/app/services/prediction_service.py` | Model sirf blind probability dega; student ko samajh nahi aayega ki selection kyun ruka. |
| **Joblib** | Serialization library optimized for NumPy arrays and ML models. | Trained model bundle (Pipeline + Metadata + Decision Threshold) ko disk par `.joblib` file mein save/load karta hai. | `backend/app/services/model_loader.py`, `train.py` | Har API request par model scratch se train karna padega jo system freeze kar dega. |
| **React 18** | Component-based UI library for single-page applications. | Declarative components, fast virtual DOM, state management, aur clean reactive user experience ke liye. | `frontend/src/**/*.tsx` | Pura frontend plain HTML aur vanilla JavaScript mein likhna padega. |
| **Vite 5** | Next-generation frontend build tool and dev server. | Sub-second fast Hot Module Replacement (HMR) aur highly optimized Rollup production bundling deta hai. | `frontend/vite.config.ts`, `package.json` | Development server startup slow ho jayega aur build time badh jayega. |
| **TypeScript 5.6** | Typed superset of JavaScript. | Compile-time par hi bugs aur undefined property errors pakad leta hai; strict interface typing deta hai. | `frontend/src/**/*.ts`, `frontend/src/**/*.tsx` | Runtime type errors badhenge (e.g. `cannot read properties of undefined`). |
| **Tailwind CSS v4**| Utility-first CSS framework. | Custom CSS likhe bina direct JSX classes mein responsive design, overscroll protection, aur animations deta hai. | `frontend/src/index.css`, UI components | CSS manually maintain karni padegi, styling break hogi, responsiveness kharab hogi. |
| **Recharts** | Composable charting library built on React components. | Probability gauges, trend graphs, aur SHAP diverging bar charts render karta hai. | `frontend/src/pages/admin/*.tsx`, Prediction pages | Data visualizations gayab ho jayenge; tabular plain text dekhna padega. |
| **Lucide React** | Modern, clean vector SVG icon library. | Navigation, cards, aur alerts ke liye consistent, lightweight visual icons deta hai. | `frontend/src/components/**/*.tsx` | Icons gayab ho jayenge; UI confusing lagegi. |
| **Pytest** | Python automated testing framework. | 57 backend security, ML, prediction, aur end-to-end tests ko automatically verify karta hai. | `backend/tests/*.py`, `backend/pytest.ini` | Code changes verify nahi ho sakenge; bugs manual testing se pakadne padenge. |

---

## SECTION D — DIRECTORY STRUCTURE & FILE-BY-FILE GUIDE

### 1. Real Repository Directory Tree
```text
student-placement-system/
├── run.bat                          # Single-click Windows launcher (preflights + runner supervisor)
├── stop.bat                         # Clean shutdown script for background FastAPI/Vite PIDs
├── README.md                        # Master comprehensive documentation
├── SUMMARY.md                       # THIS COMPLETE HINGLISH LEARNING GUIDE
├── .env.example                     # Root environment variables template
├── placement.db                     # Root database copy
│
├── backend/                         # FastAPI Backend Application Directory
│   ├── alembic.ini                  # Alembic DB migration configuration
│   ├── bootstrap_admin.py           # Management CLI to provision/reset TPO administrator accounts
│   ├── placement.db                 # Active SQLite database file
│   ├── pytest.ini                   # Pytest test discovery & execution settings
│   ├── requirements.txt             # Python backend dependencies manifest
│   │
│   ├── alembic/                     # Database Schema Migrations
│   │   ├── env.py                   # Connects SQLAlchemy models to migration context
│   │   └── versions/                # Migration scripts generated over time
│   │
│   ├── app/                         # Core Backend Application Source Code
│   │   ├── main.py                  # Entry Point: FastAPI app instance, CORS middleware, router mounts
│   │   ├── config.py                # Pydantic Settings (ENV variables: DB URL, Secret Key, Origins)
│   │   ├── database.py              # SQLite engine, SessionLocal, get_db() dependency
│   │   │
│   │   ├── core/                    # Security & System Dependencies
│   │   │   ├── security.py          # Argon2id password hasher, JWT encoder/decoder, JTI generator
│   │   │   └── dependencies.py      # Auth guards: get_current_user, require_student, require_admin
│   │   │
│   │   ├── models/                  # SQLAlchemy Relational Models (Database Tables)
│   │   │   ├── user.py              # 'users' table (email, password hash, role)
│   │   │   ├── student_profile.py   # 'student_profiles' table (roll no, branch, batch)
│   │   │   ├── academic_record.py   # 'academic_records' table (CGPA, 10th, 12th, backlogs)
│   │   │   ├── student_skill.py     # 'student_skills' table (skills list)
│   │   │   ├── project.py           # 'projects' table (project title, tech stack)
│   │   │   ├── internship.py        # 'internships' table (company, duration)
│   │   │   ├── activity.py          # 'activities' table (extracurriculars)
│   │   │   ├── prediction_history.py# 'prediction_history' table (probability, SHAP JSON)
│   │   │   ├── verified_outcome.py  # 'verified_outcomes' table (TPO placed status)
│   │   │   ├── revoked_token.py     # 'revoked_tokens' table (JWT revocation blacklist)
│   │   │   ├── audit_log.py         # 'audit_logs' table (security event logs)
│   │   │   └── model_version.py     # 'model_versions' table (historical ML benchmarks)
│   │   │
│   │   ├── schemas/                 # Pydantic Request/Response Data Contracts
│   │   │   ├── auth.py              # UserRegisterRequest, UserLoginRequest, TokenResponse
│   │   │   ├── student.py           # StudentProfileUpdate, AcademicRecordResponse
│   │   │   ├── prediction.py        # PredictionInput, PredictionResult, FeaturePerformanceScore
│   │   │   └── admin.py             # StudentListItemResponse, PlacementAnalyticsResponse
│   │   │
│   │   ├── routers/                 # API Controllers (HTTP Endpoints)
│   │   │   ├── auth.py              # /api/v1/auth (register, login, logout, me)
│   │   │   ├── students.py          # /api/v1/students (me, academics, skills, history)
│   │   │   ├── predictions.py       # /api/v1/predictions (predict, submit, history)
│   │   │   └── admin.py             # /api/v1/admin (dashboard, students, shap-summary)
│   │   │
│   │   ├── services/                # Business Logic Implementation
│   │   │   ├── auth_service.py      # Registration transaction, credential verify, lockout
│   │   │   ├── student_service.py   # Student profile queries and profile updates
│   │   │   ├── admin_service.py     # Aggregated analytics, student dossiers
│   │   │   ├── prediction_service.py# ML execution, SHAP computation, DB commit
│   │   │   ├── scoring_service.py   # 0–100 normalization formulas & color rules
│   │   │   └── model_loader.py      # In-memory thread-safe model caching
│   │   │
│   │   └── ml/                      # Machine Learning Training & Evaluation
│   │       ├── features.py          # Feature schema, numerical bounds, default imputation
│   │       ├── train.py             # Training CLI (compares candidate models, finds threshold)
│   │       ├── evaluate.py          # Evaluation metrics (ROC-AUC, F1, Brier score)
│   │       └── validate_dataset.py  # Dataset schema and column validation
│   │
│   ├── scripts/                     # Operational Automation Scripts
│   │   ├── runner.py                # Process supervisor for concurrent FastAPI + Vite
│   │   ├── stop_services.py         # PID-based cleanup utility
│   │   ├── backup_db.py             # Online non-blocking SQLite backup script
│   │   └── restore_db.py            # SQLite database restore tool
│   │
│   └── tests/                       # 57 Automated Unit & Integration Tests
│       ├── test_phase2_security.py  # Hashing, RBAC, Privilege escalation, Token revocation
│       ├── test_phase3_ml.py        # ML validation, Data leakage, Feature bounds
│       ├── test_phase4_prediction.py# Inference service, SHAP labels, Fallback mechanics
│       ├── test_phase5_e2e_scenarios.py # Full student & admin user lifecycles, 429 lockout
│       └── test_scoring_service.py  # 0–100 score ranges, color thresholds, edge cases
│
├── frontend/                        # React 18 + Vite Frontend Application
│   ├── package.json                 # Node.js dependencies & scripts
│   ├── vite.config.ts               # Vite configuration (port 5173, React plugin)
│   ├── index.html                   # HTML host template with #root div
│   │
│   └── src/
│       ├── main.tsx                 # React DOM mount point
│       ├── App.tsx                  # Master router, ProtectedRoute guards, AppLayout wrapper
│       ├── index.css                # Tailwind CSS v4, overscroll rules, .dashboard-shell
│       ├── components/              # Reusable UI Components
│       │   ├── layout/
│       │   │   ├── AppLayout.tsx    # Dual-pane stationary layout (independent scrolling)
│       │   │   ├── Navbar.tsx       # Top branding bar with user avatar & logout
│       │   │   └── Sidebar.tsx      # Navigation links with smooth hover animations
│       │   ├── common/              # Breadcrumbs, ErrorBoundary, StatCards
│       │   └── prediction/
│       │       ├── FeaturePerformanceCard.tsx # 0-100 scorecards with Green/Amber/Red tags
│       │       └── ShapAttributionCard.tsx    # Horizontal positive/negative SHAP bars
│       ├── hooks/                   # Custom React Hooks (useAuth)
│       ├── store/                   # AuthContext state store & localStorage sync
│       ├── lib/                     # Axios API client & scoring helper functions
│       └── pages/                   # Application Views
│           ├── public/              # LandingPage, LoginPage, RegisterPage, NotFoundPage
│           ├── student/             # Dashboard, Profile, Academics, Skills, Prediction, History
│           └── admin/               # AdminDashboard, StudentManagement, Predictions, Analytics
│
└── models/                          # Machine Learning Artifacts Storage
    └── production/
        ├── active_model.json        # Pointer to active champion pipeline file
        ├── pipeline_*.joblib        # Serialized champion model bundle
        └── meta_*.json              # Test metrics, accuracy, threshold, confusion matrix
```

---

## SECTION E — FRONTEND IN DETAIL (REACT + VITE + TAILWIND)

### 1. Application Mount Point & Routing (`main.tsx` & `App.tsx`)
- `frontend/src/main.tsx` entry point hai jo browser ke DOM mein `index.html` ke `<div id="root">` element ko target karta hai aur `App.tsx` ko mount karta hai.
- `frontend/src/App.tsx` master router configure karta hai using `react-router-dom` v6.
- Isme public routes (`/`, `/login`, `/register`, `/unauthorized`) aur protected workspace routes (`/student/*`, `/admin/*`) clearly separated hain.

### 2. Client Authentication Guard: `ProtectedRoute`
File: [`frontend/src/App.tsx`](file:///d:/student%20placement%20system2/frontend/src/App.tsx#L35-L64)
- Jab bhi user kisi URL par click karta hai (e.g. `/student/prediction`), `ProtectedRoute` component verify karta hai:
  1. `auth.isLoading`: Agar authentication state verify ho rahi ho toh clean spinner dikhata hai.
  2. `!auth.isAuthenticated`: Agar user logged in nahi hai, toh use turant `/login` redirect karta hai (`replace: true` taaki browser back button se loop na bane).
  3. `requiredRole && auth.user?.role !== requiredRole`: Agar student admin route kholne ki koshish kare ya vice-versa, toh use `/unauthorized` route par redirect kar deta hai.

### 3. Dual-Pane Independent Scrolling Architecture
File: [`frontend/src/components/layout/AppLayout.tsx`](file:///d:/student%20placement%20system2/frontend/src/components/layout/AppLayout.tsx)  
File: [`frontend/src/index.css`](file:///d:/student%20placement%20system2/frontend/src/index.css)
- **Problem**: Aam web apps mein sidebar scroll karne par pura body bounce hota hai aur mobile browsers par rubber-band effect se white blank space expose ho jata hai.
- **Implementation**:
  1. Outer container `.dashboard-shell` ko strict `100dvh` (Dynamic Viewport Height) aur `overflow: hidden` diya gaya hai.
  2. `overscroll-behavior-y: none` lagaya gaya hai taaki window-level drag disable ho jaye.
  3. Top Navbar stationary hai.
  4. Sidebar aur Main Content panel (`#main-content-scroll`) dono independent `overflow-y-auto` containers hain. Jab user sidebar scroll karta hai toh main content stationary rehta hai, aur jab main content scroll karta hai toh sidebar stationary rehta hai.
  5. Har route navigation change par `window.scrollTo(0,0)` aur `mainScrollRef.current.scrollTo(0,0)` call hota hai taaki har page clean top position par render ho.

### 4. Interactive Prediction Visual Cards
Prediction results do dedicated components mein visualize hote hain:
1. **`FeaturePerformanceCard.tsx`**:
   - Har student attribute ka 0–100 normalized score calculate karke horizontal progress bar dikhata hai.
   - **Green Badge ($\ge 70$)**: Strong placement factor (e.g., CGPA > 7.5, Aptitude > 70).
   - **Amber Badge ($50 - 69$)**: Moderate performance, candidate needs practice.
   - **Red Badge ($< 50$)**: High-risk factor (e.g., active backlogs, low communication score).
2. **`ShapAttributionCard.tsx`**:
   - Horizontal diverging bar chart render karta hai.
   - Baseline average ke right side green bars = factors increasing placement chances.
   - Baseline average ke left side red bars = factors dragging placement probability down.


---

## SECTION F — BACKEND IN DETAIL (FASTAPI + DEPENDENCIES + APIS)

### 1. Application Startup & Configuration
File: [`backend/app/main.py`](file:///d:/student%20placement%20system2/backend/app/main.py)  
File: [`backend/app/config.py`](file:///d:/student%20placement%20system2/backend/app/config.py)
- Startup par FastAPI instance create hota hai with branded title *"Student Placement Prediction System API"*.
- `CORSMiddleware` register hota hai jo specify karta hai ki sirf frontend origins (`http://localhost:5173`) hi APIs access kar sakti hain.
- Model preloading: `app/main.py` startup event par `load_production_model()` call karta hai taaki active Support Vector Machine model disk se RAM mein load ho jaye aur pehli user prediction request par cold-start lag na aaye.
- Routers ko proper API versioning prefix ke sath mount kiya jata hai:
  - `/api/v1/auth` $\rightarrow$ Authentication router.
  - `/api/v1/students` $\rightarrow$ Student profile & academics router.
  - `/api/v1/predictions` $\rightarrow$ ML inference & history router.
  - `/api/v1/admin` $\rightarrow$ TPO admin management & analytics router.

### 2. Dependency Injection System
File: [`backend/app/core/dependencies.py`](file:///d:/student%20placement%20system2/backend/app/core/dependencies.py)
FastAPI ka `Depends()` mechanism har route ke liye security aur database gates banata hai:
1. `get_db()`: Request shuru hone par database session deta hai aur request complete hone par `finally: db.close()` call karke connection safely release karta hai.
2. `get_current_user()`: Header se Bearer token extract karta hai, signature decode karta hai, SQLite table `revoked_tokens` mein JTI check karta hai, aur database se User model fetch karta hai.
3. `require_student(current_user)`: Verify karta hai ki user ka role strictly `"student"` hai; varna `HTTP 403 Forbidden` throw karta hai.
4. `require_admin(current_user)`: Verify karta hai ki user ka role strictly `"admin"` hai; unauthorized users ko block karta hai.

### 3. Complete Verified API Reference Table

| Method | Endpoint Path | Role Required | Request Body / Query | Response Model | Description | Source File |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Public | None | `dict` | DB & ML model health status | `app/main.py` |
| `POST` | `/api/v1/auth/register` | Public | `UserRegisterRequest` | `UserResponse` | Public student registration | `routers/auth.py` |
| `POST` | `/api/v1/auth/login` | Public | `UserLoginRequest` | `TokenResponse` | Argon2id verification & JWT issue | `routers/auth.py` |
| `POST` | `/api/v1/auth/logout` | Authenticated | Bearer Token | `MessageResponse` | Revokes token via JTI blacklist | `routers/auth.py` |
| `GET` | `/api/v1/auth/me` | Authenticated | Bearer Token | `UserResponse` | Returns current user profile | `routers/auth.py` |
| `POST` | `/api/v1/auth/change-password` | Authenticated | `PasswordChangeRequest` | `MessageResponse` | Updates password with new hash | `routers/auth.py` |
| `GET` | `/api/v1/students/me` | `student` | Bearer Token | `StudentWithProfileResponse` | Own profile details | `routers/students.py` |
| `PUT` | `/api/v1/students/me` | `student` | `StudentProfileUpdate` | `StudentProfileResponse` | Update personal details | `routers/students.py` |
| `GET` | `/api/v1/students/academics`| `student` | Bearer Token | `AcademicRecordResponse` | Fetch marks, CGPA, backlogs | `routers/students.py` |
| `PUT` | `/api/v1/students/academics`| `student` | `AcademicRecordUpdate` | `AcademicRecordResponse` | Update marks, CGPA, backlogs | `routers/students.py` |
| `POST` | `/api/v1/predictions/` | `student` | `PredictionInput` | `PredictionResult` | Run SVM prediction & SHAP | `routers/predictions.py` |
| `GET` | `/api/v1/predictions/history`| `student` | `limit`, `offset` | `List[PredictionHistoryItem]` | Paginated past predictions | `routers/predictions.py` |
| `GET` | `/api/v1/predictions/{id}` | `student`/`admin` | `prediction_id` (Path) | `PredictionDetailResponse` | View specific prediction record | `routers/predictions.py` |
| `GET` | `/api/v1/admin/dashboard` | `admin` | None | `PlacementAnalyticsResponse`| Batch stats, placed % & counts | `routers/admin.py` |
| `GET` | `/api/v1/admin/students` | `admin` | `search`, `min_cgpa`, `batch` | `List[StudentListItemResponse]` | Search/filter student directory | `routers/admin.py` |
| `GET` | `/api/v1/admin/students/{id}` | `admin` | `student_id` (Path) | `StudentDetailResponse` | Full student academic dossier | `routers/admin.py` |
| `POST` | `/api/v1/admin/placements/verify`| `admin`| `VerifiedPlacementOutcomeCreate`| `VerifiedOutcomeResponse`| Record job offer & package | `routers/admin.py` |
| `GET` | `/api/v1/admin/predictions`| `admin` | `search`, `limit`, `offset` | `List[AdminPredictionListItem]` | All student prediction audits | `routers/admin.py` |
| `GET` | `/api/v1/admin/shap-summary`| `admin` | None | `GlobalShapSummaryResponse`| Global feature ranks & matrix | `routers/admin.py` |
| `POST` | `/api/v1/admin/datasets/validate`| `admin` | Multipart CSV file | `DatasetValidationReport` | Validate uploaded dataset | `routers/admin.py` |

---

## SECTION G — DATABASE IN DETAIL (SQLITE + SQLALCHEMY + ALEMBIC)

### 1. Database Configuration & Engine
File: [`backend/app/database.py`](file:///d:/student%20placement%20system2/backend/app/database.py)
- **Database Engine**: SQLite 3 file-based database stored at `backend/placement.db`.
- **Connection Configuration**: `create_engine(DATABASE_URL, connect_args={"check_same_thread": False})`. SQLite mein multi-threading support ke liye `check_same_thread: False` lagaya gaya hai taaki FastAPI ke concurrent asynchronous workers safely query kar sakein.
- **ORM Mapping**: Har table ek Python class hai jo SQLAlchemy `Base = declarative_base()` inherit karti hai.

### 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENT_PROFILES : "has (1-to-1)"
    USERS ||--o{ REVOKED_TOKENS : "revokes (1-to-N)"
    USERS ||--o{ AUDIT_LOGS : "logs (1-to-N)"
    STUDENT_PROFILES ||--o| ACADEMIC_RECORDS : "owns (1-to-1)"
    STUDENT_PROFILES ||--o{ STUDENT_SKILLS : "possesses (1-to-N)"
    STUDENT_PROFILES ||--o{ PROJECTS : "builds (1-to-N)"
    STUDENT_PROFILES ||--o{ INTERNSHIPS : "completes (1-to-N)"
    STUDENT_PROFILES ||--o{ ACTIVITIES : "participates (1-to-N)"
    STUDENT_PROFILES ||--o{ PREDICTION_HISTORY : "receives (1-to-N)"
    STUDENT_PROFILES ||--o{ VERIFIED_OUTCOMES : "records (1-to-1)"

    USERS {
        int id PK
        string email UK "unique, indexed"
        string full_name
        string hashed_password "Argon2id"
        string role "student | admin"
        boolean is_active
        datetime created_at
    }

    STUDENT_PROFILES {
        int id PK
        int user_id FK "foreign key to users.id"
        string roll_number UK "unique"
        string department
        string batch
        string placement_status "Eligible | Placed"
    }

    ACADEMIC_RECORDS {
        int id PK
        int student_profile_id FK "foreign key to student_profiles.id"
        float current_cgpa
        float ssc_percentage
        float hsc_percentage
        float degree_percentage
        float etest_percentage
        float mba_percentage
        int active_backlogs
        int history_backlogs
    }

    PREDICTION_HISTORY {
        int id PK
        int student_profile_id FK
        float probability
        string predicted_status "Placed | Not Placed"
        float threshold "Default: 0.60"
        string model_version
        text features_snapshot "JSON serialized input"
        text shap_values "JSON serialized attributions"
        datetime created_at
    }

    REVOKED_TOKENS {
        int id PK
        string jti UK "unique JWT UUID"
        int user_id FK
        datetime revoked_at
        datetime expires_at
    }
```

### 3. Database Persistence & Migrations (Alembic)
- **Cascade Deletes**: `User` model mein `relationship("StudentProfile", cascade="all, delete-orphan")` configured hai. Iska fayda yeh hai ki agar koi student account delete hota hai, toh uske profile, academic records, skills, aur predictions database mein orphan junk bankar nahi bachte; woh automatically clean delete ho jate hain.
- **Alembic Engine**: `backend/alembic.ini` aur `backend/alembic/env.py` SQLAlchemy models ke metadata ko track karte hain. Jab bhi schema alter hota hai, `alembic revision --autogenerate -m "message"` script banata hai aur `alembic upgrade head` bina data wipe kiye change apply karta hai.
- **Online Backup**: `backend/scripts/backup_db.py` SQLite ke online backup API (`sqlite3.Connection.backup()`) ko use karta hai jo production database ko lock kiye bina `.bak` snapshot create karta hai.

---

## SECTION H — MACHINE LEARNING FROM ZERO TO IMPLEMENTATION

### 1. Basic Concepts Explained Simply
- **Dataset**: Ek structured table jisme historical students ka data rows aur columns mein store hota hai.
- **Features ($X$)**: Independent variables ya input columns jinke basis par prediction ki jati hai (e.g. 10th %, 12th %, CGPA, Aptitude).
- **Target Variable ($y$)**: Output column jise hume predict karna hai — `status` ("Placed" = 1, "Not Placed" = 0).
- **Supervised Classification**: Machine learning task jahan model ko labeled data (features + correct answers) diya jata hai taaki woh binary classes (Placed vs Not Placed) distinguish karna seekh sake.
- **Training vs Testing**: Data ko split kiya jata hai (80% train karne ke liye, 20% unseen test data par evaluate karne ke liye) taaki model answers "ratte" (overfit) na mare.

### 2. Dataset Characteristics & Features Schema
File: [`backend/app/ml/features.py`](file:///d:/student%20placement%20system2/backend/app/ml/features.py)
Dataset 215 rows ka verified benchmark placement dataset hai. Isme 14 attributes hote hain:
1. `ssc_p`: Secondary school (10th) percentage ($0 - 100$).
2. `hsc_p`: Higher secondary (12th) percentage ($0 - 100$).
3. `degree_p`: Undergraduate degree percentage / CGPA equivalent ($0 - 100$).
4. `etest_p`: Employability / Aptitude entrance test score ($0 - 100$).
5. `mba_p`: MBA / Communication score ($0 - 100$).
6. `workex`: Work Experience / Internship (`"Yes"` ya `"No"`).
7. `gender`: Categorical (`"M"` ya `"F"`).
8. `ssc_b` / `hsc_b`: Board of education (`"Central"` ya `"Others"`).
9. `hsc_s`: 12th stream specialization (`"Commerce"`, `"Science"`, `"Arts"`).
10. `degree_t`: Degree undergraduate branch (`"Sci&Tech"`, `"Comm&Mgmt"`, `"Others"`).

### 3. Preprocessing Pipeline & Data Leakage Prevention
File: [`backend/app/ml/train.py`](file:///d:/student%20placement%20system2/backend/app/ml/train.py)
- **Numerical Scaling**: `StandardScaler()` continuous numbers ko scale karta hai ($\mu = 0, \sigma = 1$). Agar hum scale na karein, toh 10th percentage ($60 - 90$) backlogs count ($0 - 3$) par artificially dominate kar legi.
- **Categorical Encoding**: `OneHotEncoder(handle_unknown='ignore')` text categories ko binary vectors mein convert karta hai bina artificial rank enforce kiye.
- **Data Leakage Prevention**: Scaler strictly sirf 80% training data par `fit_transform` hota hai. Test data aur runtime inference data par scaler sirf `transform` execute karta hai (`test_no_data_leakage_in_scaling` unit test dwara verified).

### 4. Active Champion Algorithm & Decision Threshold
- **Selected Model**: **Support Vector Machine (SVC)** with Radial Basis Function (RBF) kernel and Platt probability calibration (`probability=True`).
- **Why SVM over Deep Learning or Random Forest?**: 215 rows ke tabular data par deep neural networks violent overfitting karte hain aur random forests chote samples par boundary over-memorize kar lete hain. SVM maximum-margin hyperplane banata hai jo unseen test profiles par best generalization deta hai.
- **Conservative Decision Threshold ($0.60$)**: Standard binary classifiers $0.50$ cutoff use karte hain. Hamare production model mein threshold **$0.60$** set kiya gaya hai.
  - *Reason*: False Positive (ek aise student ko "Placed" bol dena jo placement-ready nahi hai) dangerous hota hai kyunki student interview prep chhod deta hai. $0.60$ threshold conservatism enforce karta hai.

### 5. Actual Verified Evaluation Metrics
From metadata artifact: [`models/production/meta_SVM_v20261025_164339_REAL.json`](file:///d:/student%20placement%20system2/models/production/meta_SVM_v20261025_164339_REAL.json)
- **Test Accuracy**: $\approx 75.0\%$ (Percentage of correctly predicted students on test split).
- **F1-Score**: $\approx 0.80$ (Harmonic mean of Precision and Recall; proves balanced performance).
- **ROC-AUC Score**: $\approx 0.85$ (Area Under Receiver Operating Characteristic curve; excellent class separation).
- **Brier Score**: $\approx 0.1616$ (Mean squared error of probability calibration; lower is better, proves probabilities are reliable).

---

## SECTION I — SHAP IN DETAIL (EXPLAINABLE AI)

### 1. What is SHAP & Why is it Critical?
Standard ML models black-box hote hain. Jab student screen par dekhta hai *"68% Placement Probability"*, toh use yeh samajh nahi aata ki CGPA achha tha ya aptitude kam hone ki wajah se 68% mila.  
**SHAP (SHapley Additive exPlanations)** cooperative game theory (Lloyd Shapley, Nobel Prize) par based ek mathematical framework hai. Yeh model ke prediction ko features ke beech unke exact marginal contribution ke roop mein divide karta hai:

$$\text{Final Predicted Probability } f(x) = \phi_0 + \sum_{i=1}^{M} \phi_i$$

- $\phi_0$ (**Base Value**): Training dataset ka average expected placement rate (e.g. $0.68$).
- $\phi_i$ (**Shapley Value**): Feature $i$ ne probability ko base value se kitna badhaya (+ve green) ya kitna ghataya (-ve red).

### 2. Hypothetical Numerical Example (Viva Explanation)
*Note: Yeh pedagogical illustrative example viva mein whiteboard par explain karne ke liye hai:*

Suppose Dataset Base Value ($\phi_0$) = **0.65** (65% baseline placement rate).

| Feature Name | Student Input | SHAP Value ($\phi_i$) | Impact | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| **Degree % / CGPA** | 82.0% | $+0.16$ | Positive (Green) | Degree marks ne probability +16% boost ki. |
| **Aptitude (etest_p)**| 78.0% | $+0.09$ | Positive (Green) | Employability test ne probability +9% badhayi. |
| **Work Experience** | "No" (0 Internships) | $-0.14$ | Negative (Red) | Internship na hone se probability -14% gir gayi. |
| **Active Backlogs** | 1 Backlog | $-0.06$ | Negative (Red) | Backlog ne probability -6% kam ki. |
| **Final Predicted Probability** | — | **0.70 (70%)** | — | $0.65 + 0.16 + 0.09 - 0.14 - 0.06 = \mathbf{0.70}$ |

### 3. Four Distinct Concepts Compared
1. **Model Accuracy ($\approx 75\%$)**: Pura model unseen test set par overall kitne percent sahi answer deta hai.
2. **Placement Probability (e.g., 0.70)**: Is specific student ke placed hone ka calibrated statistical chance.
3. **0–100 Feature Score (e.g., 82/100)**: Student ke individual parameter ka standalone normalized performance tier.
4. **SHAP Value (e.g., +0.16)**: Is specific feature ne probability ko baseline average se kitna push ya pull kiya.

> [!IMPORTANT]
> **Correlation vs Causation**: SHAP yeh prove karta hai ki *model* ne decision lene ke liye kis feature ko kitna importance diya; yeh real-world physical causation prove nahi karta.

---

## SECTION J — AUTHENTICATION AND SECURITY

File: [`backend/app/core/security.py`](file:///d:/student%20placement%20system2/backend/app/core/security.py)  
File: [`backend/app/core/dependencies.py`](file:///d:/student%20placement%20system2/backend/app/core/dependencies.py)  
File: [`backend/app/services/auth_service.py`](file:///d:/student%20placement%20system2/backend/app/services/auth_service.py)

### 1. Multi-Layer Defense Architecture
1. **Argon2id Password Hashing**: Passwords RFC 9106 recommended Argon2id se hash hote hain (`time_cost=3`, `memory_cost=64MB`, `parallelism=4`). Attacker GPU clusters se rainbow table ya dictionary attacks run nahi kar sakta. Legacy bcrypt verify karne ke liye fallback context moujood hai.
2. **Stateless JWT with Server-Side JTI Blacklist**: Aam JWT tokens stateless hote hain aur logout ke baad bhi expire hone tak valid rehte hain. Hamare system mein har token ko unique UUID `jti` (JWT ID) diya jata hai. Logout API call hone par `jti` ko SQLite ki `revoked_tokens` table mein store kar diya jata hai. Har protected endpoint check karta hai; agar JTI blacklist table mein hai toh request turant `401 Unauthorized` throw karti hai.
3. **Privilege Escalation Prevention**: Public registration endpoint ([`UserRegisterRequest`](file:///d:/student%20placement%20system2/backend/app/schemas/auth.py)) mein `role` field ka provision hi nahi hai. Backend `create_student_user` strictly `role="student"` assign karta hai. Admin sirf backend console CLI `bootstrap_admin.py` se provision hota hai.
4. **IDOR (Insecure Direct Object Reference) Isolation**: Student A student B ke academic records ya prediction history ko inspect nahi kar sakta (`test_student_data_strictly_isolated` dwara verified). Backend route client-supplied ID par nahi balki authenticated token claim par query filter karta hai (`filter(StudentProfile.user_id == current_user.id)`).
5. **Brute-Force Rate Limiting Lockout**: Agar ek email par 15 minute ke andar 5 baar failed login attempts hote hain, toh `auth_service.py` account ko 15 minute ke liye lock kar deta hai aur `HTTP 429 Too Many Requests` status code return karta hai.


---

## SECTION K — END-TO-END CODE TRACES & WORKFLOWS

### 1. Complete Prediction & SHAP Sequence Trace

```mermaid
sequenceDiagram
    autonumber
    actor Student as 🧑‍🎓 Student Browser
    participant React as ⚛️ PredictionPage.tsx
    participant Router as ⚡ predictions.py
    participant Guard as 🛡️ dependencies.py (require_student)
    participant Service as 🧠 prediction_service.py
    participant Scoring as 📊 scoring_service.py
    participant ML as 📦 model_loader.py (SVM)
    participant SHAP as 🔍 shap.KernelExplainer
    participant DB as 💾 SQLite placement.db

    Student->>React: Fill form & click "Predict Placement"
    React->>Router: POST /api/v1/predictions/ (JSON payload + Bearer Token)
    Router->>Guard: require_student(token)
    Guard->>DB: Check revoked_tokens & role == 'student'
    DB-->>Guard: Token Validated
    Guard-->>Router: current_user (student)
    Router->>Service: submit_prediction(db, student_id, input_data)
    Service->>ML: load_production_model()
    ML-->>Service: cached SVM Pipeline (threshold=0.60)
    Service->>ML: pipeline.predict_proba(features)
    ML-->>Service: Calibrated Probability (e.g. 0.784)
    Service->>SHAP: explainer(features_scaled)
    SHAP-->>Service: Shapley attribution values ($\phi_i$)
    Service->>Scoring: calculate_all_scores(features)
    Scoring-->>Service: 0-100 normalized scores (Green/Amber/Red)
    Service->>DB: INSERT INTO prediction_history (prob, SHAP, scores)
    DB-->>Service: Record Saved (atomic commit)
    Service-->>Router: PredictionResult Response
    Router-->>React: HTTP 200 OK (JSON)
    React->>Student: Re-renders Recharts Gauge + 0-100 Bars + SHAP Diverging Cards
```

### 2. Eight Core Workflows Traced

1. **Application Startup**:
   - `run.bat` $\rightarrow$ Checks Python $\ge 3.10$, Node.js $\rightarrow$ Creates/Reuses `backend\venv` $\rightarrow$ Installs requirements $\rightarrow$ Generates `.env` $\rightarrow$ Executes `alembic upgrade head` $\rightarrow$ Runs `backend/scripts/runner.py` $\rightarrow$ Spawns FastAPI (8000) & Vite (5173) $\rightarrow$ Polls `/api/v1/health` $\rightarrow$ Opens default browser.
2. **Student Registration**:
   - User inputs data on `/register` $\rightarrow$ React calls `POST /api/v1/auth/register` $\rightarrow$ `auth_service.create_student_user()` hashes password with Argon2id $\rightarrow$ Creates `User`, `StudentProfile`, `AcademicRecord`, and `AuditLog` in one single atomic transaction $\rightarrow$ Commits to SQLite $\rightarrow$ Returns HTTP 201 Created.
3. **Login & Session Issuance**:
   - User submits `/login` $\rightarrow$ `POST /api/v1/auth/login` $\rightarrow$ `auth_service.authenticate_user()` checks 15-min lockout $\rightarrow$ Argon2id verifies hash $\rightarrow$ `create_access_token()` encodes payload with unique `jti` $\rightarrow$ Returns `access_token` $\rightarrow$ React stores in `localStorage` & updates `AuthContext`.
4. **Student Profile Update**:
   - Student submits changes on `/student/profile` $\rightarrow$ `PUT /api/v1/students/me` $\rightarrow$ `require_student` verifies JWT $\rightarrow$ `student_service.update_profile()` updates `student_profiles` row in SQLite $\rightarrow$ Returns updated `StudentProfileResponse` $\rightarrow$ UI updates instantly.
5. **Placement Prediction Execution**:
   - Student enters marks on `/student/prediction` $\rightarrow$ `POST /api/v1/predictions/` $\rightarrow$ Features imputed via `app/ml/features.py` $\rightarrow$ SVM pipeline computes calibrated probability $\rightarrow$ Probability compared against conservative $0.60$ threshold $\rightarrow$ Returns `predicted_status: "Placed" | "Not Placed"`.
6. **SHAP Attribution Generation**:
   - `prediction_service.py` passes scaled feature vector to `shap.KernelExplainer` $\rightarrow$ Computes marginal impact vector against reference background $\rightarrow$ Maps raw column names (`degree_p`, `workex`) to readable labels $\rightarrow$ Formats into top positive and top negative factors.
7. **Admin Dashboard Data Loading**:
   - Admin opens `/admin/dashboard` $\rightarrow$ React calls `GET /api/v1/admin/dashboard` $\rightarrow$ `require_admin` ensures role == 'admin' $\rightarrow$ `admin_service.get_dashboard_analytics()` executes SQL aggregation queries on `student_profiles` & `prediction_history` $\rightarrow$ Returns batch metrics $\rightarrow$ Renders Recharts bar & pie charts.
8. **Admin Dataset Upload & Validation**:
   - Admin uploads CSV on `/admin/dataset` $\rightarrow$ `POST /api/v1/admin/datasets/validate` $\rightarrow$ Validates `.csv` extension & $\le 10\text{MB}$ size $\rightarrow$ `app/ml/validate_dataset.py` reads via Pandas $\rightarrow$ Verifies target column `status` & feature types $\rightarrow$ Returns validation summary report.

---

## SECTION L — RUNNING AND DEBUGGING (WINDOWS LAUNCHER)

### 1. Single-Click Launch & Stop
- **Start**: Double-click `run.bat` in the root directory (or run `.\run.bat` in CMD/PowerShell).
  - Automatically handles Python venv, dependencies, migrations, ML weights, and starts FastAPI (port 8000) and Vite (port 5173).
  - Automatically opens default browser at `http://localhost:5173`.
- **Stop**: Double-click `stop.bat` in the root directory (or run `.\stop.bat`).
  - Reads child process IDs from `.launcher.pids` and uses Windows `taskkill /F /T` to shut down background servers cleanly without port conflicts.

### 2. Manual CLI Execution (For Separate Debugging)
#### Terminal 1: Backend
```powershell
cd backend
.\venv\Scripts\activate
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Base: `http://127.0.0.1:8000`
- Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/api/v1/health`

#### Terminal 2: Frontend
```powershell
cd frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`

### 3. Admin Account Provisioning Command
Public registration se Admin nahi ban sakta. Admin account create ya password reset karne ke liye:
```powershell
cd backend
.\venv\Scripts\python.exe bootstrap_admin.py --email admin@university.edu --password MySecurePassword123 --name "TPO Administrator"
```

### 4. Common Errors & Immediate Fixes
1. **Port 8000 ya 5173 already in use**:
   - *Fix*: Run `stop.bat` to terminate orphaned launcher processes.
2. **`ModuleNotFoundError: No module named 'app'`**:
   - *Fix*: Ensure you are inside the `backend` folder and `venv` is activated before running python commands.
3. **Database migration out of sync**:
   - *Fix*: Run `cd backend; .\venv\Scripts\python.exe -m alembic upgrade head`.

---

## SECTION M — TESTING AND QUALITY ASSURANCE

### 1. Test Suite Verification
Application ke paas **57 automated Pytest backend tests** hain jo sabhi 100% pass hote hain:
```powershell
# Run backend tests:
cd backend
.\venv\Scripts\pytest.exe -v

# Run frontend lint:
cd frontend
npm run lint

# Run frontend production build:
cd frontend
npm run build
```

### 2. What the 57 Tests Actually Verify
- **Security (`test_phase2_security.py` - 12 tests)**: Argon2id hash formatting, legacy bcrypt verification, registration privilege escalation prevention, student-to-admin forbidden (403), admin-to-student forbidden (403), JTI token revocation on logout, cascade deletes, ownership isolation.
- **Machine Learning (`test_phase3_ml.py` - 17 tests)**: Dataset column validation, target label checking, minimum rows enforcement, data leakage prevention during scaling, student profile adapter mapping, input feature bounds checking, unseen categorical value handling.
- **Prediction & SHAP (`test_phase4_prediction.py` - 11 tests)**: Calibrated probability return, SHAP labels and values presence, empirical recommendations generation, fallback heuristics on error, cross-student history isolation, admin monitoring access.
- **End-to-End Scenarios (`test_phase5_e2e_scenarios.py` - 9 tests)**: Complete student lifecycle, complete admin lifecycle, brute-force login lockout (429 status code), oversized upload rejection (>10MB), SQLite schema table integrity, online backup and restore cycle.
- **Scoring Engine (`test_scoring_service.py` - 8 tests)**: 0–100 score threshold definitions, CGPA scoring, low communication red flag, intermediate amber indicator, missing data handling ("Unavailable" instead of zero), valid range clamping, categorical exclusion, backlogs penalty rule.

---

## SECTION N — COMPLETE PROJECT VIVA (60+ QUESTIONS & DETAILED ANSWERS)

### Part 1: Project Overview & Objectives (Q1 – Q10)

**Q1: Aapke project ka main objective kya hai?**  
**Ans**: Project ka main objective hai students ko campus placement se pehle unki placement probability predict karke dena, Explainable AI (SHAP) ke through transparently samjhana ki kaunse factors unhe strengthen ya weaken kar rahe hain, aur 0–100 scorecards provide karna.

**Q2: Yeh project traditional placement systems se alag kaise hai?**  
**Ans**: Conventional tools black-box ki tarah blind prediction dete hain (e.g. "65% chance") bina reasoning ke. Hamara system SHAP use karta hai jo har academic feature ka mathematical marginal attribution (+ve ya -ve impact) transparently explain karta hai.

**Q3: System mein kitne roles hain aur unka kya scope hai?**  
**Ans**: 2 roles hain: `student` (apna profile, marks, prediction aur history dekh sakta hai) aur `admin` (batch-wide analytics, student directory, dossiers, aur verified outcome recording handle karta hai).

**Q4: Kya koi student public registration form se Admin account bana sakta hai?**  
**Ans**: Bilkul nahi. Public registration API strictly `role="student"` enforce karti hai. Admin account sirf server console CLI `bootstrap_admin.py` se provision kiya ja sakta hai.

**Q5: Target users kaun hain?**  
**Ans**: Final year / pre-final year college students jo placement ki taiyari kar rahe hain aur college ke Training & Placement Officers (TPOs).

**Q6: 30 seconds mein viva examiner ko project kaise introduce karoge?**  
**Ans**: "Sir, hamara project ek intelligent Student Placement Prediction System hai jo calibrated machine learning aur Explainable AI (SHAP) combine karta hai. Yeh student ke marks aur skills par placement probability predict karta hai aur transparent mathematical scorecards deta hai taaki student apni weaknesses pehle hi sudhar sake."

**Q7: Model ka output student ke liye actionable kaise banta hai?**  
**Ans**: Model ke sath 0–100 Feature Scoring Engine juda hai jo parameters ko Green ($\ge 70$), Amber ($50-69$), aur Red ($< 50$) tags assign karta hai aur specific recommendations deta hai (e.g. "Take mock aptitude tests", "Clear active backlogs").

**Q8: Kya yeh tool student ke selection ki 100% guarantee deta hai?**  
**Ans**: Nahi. Examiner ko honestly bolna hai: *"Placement prediction ek statistical likelihood estimate hai, koi legal ya contractual guarantee nahi hai. Soft skills aur interview performance model ke numerical scope se bahar hain."*

**Q9: Application ka primary interface kaisa dikhta hai?**  
**Ans**: Dual-pane responsive dashboard hai jisme stationary top navbar, independent scrollable sidebar, aur Recharts visual gauges ke sath animated scorecards hain.

**Q10: System mein student ka data isolated kaise rehta hai?**  
**Ans**: Har request mein user identity JWT token se extract hoti hai. Backend database queries strictly `user_id == current_user.id` par filter hoti hain, isliye student doosre student ka record inspect nahi kar sakta.

---

### Part 2: Architecture & Technology Selection (Q11 – Q20)

**Q11: Architecture ka high-level pattern kya hai?**  
**Ans**: Client-Server Decoupled Architecture hai. Frontend React 18 SPA hai jo RESTful JSON APIs ke through asynchronous FastAPI backend se communicate karta hai.

**Q12: Backend ke liye FastAPI kyun chuna gaya, Flask ya Django kyun nahi?**  
**Ans**: FastAPI asynchronous ASGI framework hai jo high performance deta hai, Pydantic se automatic type validation karta hai, aur automatic Swagger interactive documentation (`/docs`) generate karta hai. Flask mein yeh sab manual karna padta hai aur Django is use-case ke liye over-heavy hota.

**Q13: Frontend ke liye Vite kyun select kiya gaya, Create-React-App kyun nahi?**  
**Ans**: Vite native ES modules use karta hai jo sub-second Hot Module Replacement (HMR) aur fast Rollup production build deta hai, jabki CRA obsolete ho chuka hai aur development startup mein slow hota hai.

**Q14: Database ke liye SQLite kyun use kiya gaya?**  
**Ans**: College demonstration aur evaluation ke liye zero-configuration standalone file-based database ideal hota hai; user ko alag se heavy MySQL/PostgreSQL server install ya configure nahi karna padta.

**Q15: Agar future mein 50,000 students ek sath use karein toh architecture mein kya change karna padega?**  
**Ans**: SQLite ko PostgreSQL mein migrate karna padega, backend workers ko multiple instances mein scale karke Nginx load balancer lagana padega, aur SHAP computations ko Celery/Redis asynchronous task queue par daalna padega.

**Q16: Uvicorn kya hai aur iska kya role hai?**  
**Ans**: Uvicorn ek fast ASGI (Asynchronous Server Gateway Interface) web server hai jo incoming HTTP network requests ko FastAPI Python asynchronous code ke sath bind karke execute karta hai.

**Q17: SQLAlchemy ORM raw SQL se behtar kyun hai?**  
**Ans**: SQLAlchemy Python classes ko relational tables se map karta hai, queries type-safe banata hai, aur SQL Injection attacks ko automatically parameterized queries ke through neutralize kar deta hai.

**Q18: Single-click launcher `run.bat` ka kya role hai?**  
**Ans**: Yeh Windows automation script hai jo Python $\ge 3.10$, Node.js, virtual environment, dependencies, migrations, aur ML artifacts verify karke process supervisor `runner.py` ke through FastAPI aur Vite concurrent start karta hai aur browser open karta hai.

**Q19: `stop.bat` script ki kya zaroorat hai?**  
**Ans**: Windows par background processes port 8000 aur 5173 block kar sakte hain. `stop.bat` launcher PIDs file read karke `taskkill /F /T` se exact processes terminate karta hai.

**Q20: System health monitoring kaise hoti hai?**  
**Ans**: `GET /api/v1/health` endpoint database connection aur ML model loading state check karke `{"status": "healthy"}` return karta hai.

---

### Part 3: Frontend, Backend & API Implementation (Q21 – Q30)

**Q21: Dashboard par independent scrolling kaise implement ki gayi hai?**  
**Ans**: `.dashboard-shell` container ko `100dvh` aur `overflow: hidden` diya gaya hai. Top Navbar stationary hai. Sidebar aur Main Content area dono ko alag-alag `overflow-y-auto` containers mein divide kiya gaya hai taaki ek pane scroll karne par doosra move na ho.

**Q22: Pull-down karne par white blank screen aane ka issue kaise solve hua?**  
**Ans**: `html`, `body` aur `#root` par background color `#f8fafc` set kiya gaya aur CSS property `overscroll-behavior-y: none` apply ki gayi. Isse mobile aur browser elastic bounce effect disable ho gaya aur white canvas expose nahi hota.

**Q23: React mein ProtectedRoute guard kaise kaam karta hai?**  
**Ans**: Yeh `useAuth()` hook se check karta hai. Agar session loading hai toh spinner deta hai, agar unauthenticated hai toh `/login` redirect karta hai, aur agar required role match nahi karta toh `/unauthorized` bhej deta hai.

**Q24: Pydantic schemas ka backend mein kya role hai?**  
**Ans**: Pydantic HTTP request bodies aur response data transfer objects ko strictly validate karta hai. Agar student CGPA `15.0` bhejega, toh Pydantic use route handler tak pahunchne se pehle hi `HTTP 422 Unprocessable Entity` return kar deta hai.

**Q25: Axios API client kaise configured hai?**  
**Ans**: `frontend/src/lib/api.ts` mein Axios instance create kiya gaya hai with `baseURL: '/api/v1'`. Request interceptor har outgoing request mein `localStorage` se bearer token attach karta hai.

**Q26: Agar user invalid URL route enter kare toh kya hota hai?**  
**Ans**: `App.tsx` ke aakhri route par catch-all path `path="*"` laga hai jo `NotFoundPage.tsx` (404 UI) render karta hai.

**Q27: FastAPI mein Dependency Injection kahan use hui hai?**  
**Ans**: `get_db` (database session provide aur close karne), `get_current_user` (JWT token parse karne), aur `require_student`/`require_admin` (role boundary enforce karne) ke liye `Depends()` use hua hai.

**Q28: Database connection leak hone se kaise bachaya gaya hai?**  
**Ans**: `app/database.py` mein `get_db()` function `try ... finally` block use karta hai jisme `db.close()` strictly ensure kiya gaya hai har request complete hone par.

**Q29: Recharts charts frontend mein kahan use ho rahe hain?**  
**Ans**: Prediction page par probability speed gauges, SHAP horizontal diverging bars, aur Admin Dashboard par department placement distribution aur batch trends render karne ke liye.

**Q30: Lucide icons ka kya benefit hai?**  
**Ans**: Lightweight pure vector SVG icons hain jo fast load hote hain aur Tailwind utility classes (`w-5 h-5 text-blue-600`) se easily style ho jate hain.

---

### Part 4: Database & Schema Design (Q31 – Q38)

**Q31: Database mein kaun-kaun se tables hain?**  
**Ans**: `users`, `student_profiles`, `academic_records`, `student_skills`, `projects`, `internships`, `activities`, `prediction_history`, `verified_outcomes`, `revoked_tokens`, aur `audit_logs`.

**Q32: User delete hone par orphan data kaise prevent hota hai?**  
**Ans**: SQLAlchemy models mein `cascade="all, delete-orphan"` configured hai. Jab user delete hota hai, toh uska profile, academic records, skills, aur prediction history automatically cascade delete ho jate hain.

**Q33: Student registration transaction atomic kaise hai?**  
**Ans**: `auth_service.create_student_user()` mein `User`, `StudentProfile`, `AcademicRecord`, aur `AuditLog` ek hi database session mein add hote hain. Agar kisi step par failure aaye, toh `db.rollback()` call hota hai jisse half-created junk records nahi bachte.

**Q34: Alembic migrations kya hain aur inki zaroorat kyun hai?**  
**Ans**: Alembic database schema migration tool hai. Jab hum models mein naya column add karte hain, toh Alembic version script generate karke existing database par bina purana data delete kiye change apply kar deta hai (`alembic upgrade head`).

**Q35: SQLite file kahan locate hoti hai?**  
**Ans**: Active persistent database file `backend/placement.db` mein store rehti hai.

**Q36: Database online backup kaise kaam karta hai?**  
**Ans**: `backend/scripts/backup_db.py` SQLite ke online backup API (`sqlite3.Connection.backup()`) ko use karta hai jo production database ko lock kiye bina `.bak` snapshot create karta hai.

**Q37: `revoked_tokens` table ka kya purpose hai?**  
**Ans**: Logout hone par JWT token ke unique identifier `jti` ko is table mein insert kar diya jata hai taaki stateless token dubara use na ho sake.

**Q38: `audit_logs` table mein kya record hota hai?**  
**Ans**: Security-sensitive events record hote hain jaise student registration, successful login, failed login attempts (with target email), password change, aur admin dossier inspections.

---

### Part 5: Authentication & Security (Q39 – Q45)

**Q39: Password hashing ke liye Argon2id kyun choose kiya gaya?**  
**Ans**: Argon2id Password Hashing Competition ka gold standard winner hai. Yeh memory-hard algorithm hai, jisse attacker GPU ya ASIC chips use karke brute-force dictionary attack nahi kar sakta.

**Q40: Stateless JWT token ko logout par revoke kaise kiya jata hai?**  
**Ans**: Har token ke payload mein unique UUID `jti` (JWT ID) hota hai. Logout call hone par `jti` ko SQLite ki `revoked_tokens` table mein store kar diya jata hai. Har API request par dependency check karti hai ki token blacklist mein toh nahi hai.

**Q41: Brute-force attacks se system ko kaise protect kiya gaya hai?**  
**Ans**: `auth_service.py` failure tracking karta hai. Agar ek email se 15 minute ke andar 5 se zyada failed attempts aate hain, toh server account ko temporarily 15 minute ke liye lock kar deta hai aur `HTTP 429 Too Many Requests` throw karta hai.

**Q42: IDOR (Insecure Direct Object Reference) protection kaise ensure ki gayi hai?**  
**Ans**: Endpoints URL parameter par trust nahi karte. Backend route JWT token se user identity extract karta hai aur database query strictly `filter(StudentProfile.user_id == current_user.id)` par run karta hai.

**Q43: CORS configuration kahan hai aur iska kya kaam hai?**  
**Ans**: `backend/app/main.py` mein `CORSMiddleware` configured hai jisme `ALLOWED_ORIGINS` strictly frontend port (`http://localhost:5173`) par restricted hai. Yeh unauthorized domains se malicious API access block karta hai.

**Q44: Secret key kaise generate aur store hoti hai?**  
**Ans**: `run.bat` runtime par template se `backend/.env` create karta hai aur `secrets.token_hex(32)` se 256-bit secure cryptographically random key assign karta hai.

**Q45: Admin CSV upload security kaise verify hoti hai?**  
**Ans**: Endpoint strictly `.csv` extension check karta hai, `10MB` file size ceiling enforce karta hai (`HTTP 413 Payload Too Large`), aur Pandas se schema columns validate karta hai.

---

### Part 6: Machine Learning & Preprocessing (Q46 – Q53)

**Q46: Active production champion model kaunsa hai?**  
**Ans**: Support Vector Machine (SVC) with Radial Basis Function (RBF) kernel and Platt probability calibration (`probability=True`).

**Q47: SVM ko Deep Neural Network ya Random Forest ke mukable kyun select kiya gaya?**  
**Ans**: 215 rows ke chote-medium tabular dataset par deep neural networks severely overfit karte hain. SVM maximum-margin hyperplane draw karta hai jo unseen test profiles par best generalization accuracy deta hai.

**Q48: Continuous features ko standardize kyun kiya gaya?**  
**Ans**: `StandardScaler` continuous features ko zero mean aur unit variance ($\mu=0, \sigma=1$) par scale karta hai. Iske bina 10th/12th percentage ($60 - 90$) backlogs count ($0 - 3$) par artificially dominate kar legi.

**Q49: Data Leakage kya hota hai aur codebase mein kaise avoid kiya gaya?**  
**Ans**: Data Leakage tab hota hai jab test data ki information training phase mein leak ho jaye. `test_phase3_ml.py` ensure karta hai ki `StandardScaler` strictly sirf train split par `fit` hota hai aur test/inference data par sirf `transform` hota hai.

**Q50: Decision threshold 0.50 se 0.60 kyun badhaya gaya?**  
**Ans**: Real world university setting mein False Positive (unplaced student ko placed predict karna) False Negative se zyada dangerous hota hai kyunki student prep chhod sakta hai. Isliye $0.60$ threshold conservatism enforce karta hai.

**Q51: Model evaluation metrics kya hain?**  
**Ans**: Verified metrics: Test Accuracy $\approx 75.0\%$, F1-Score $\approx 0.80$, ROC-AUC $\approx 0.85$, aur Brier Score $\approx 0.1616$.

**Q52: Brier Score kya represent karta hai?**  
**Ans**: Brier Score predicted probabilities aur actual binary outcomes ke beech ka Mean Squared Error hota hai (lower is better, 0 is perfect). Champion model ka Brier score $\approx 0.1616$ hai jo calibrated probability reliability prove karta hai.

**Q53: F1-Score accuracy se better metric kyun hai?**  
**Ans**: Agar dataset imbalanced ho, toh ek naive model sabko "Placed" bolkar bhi high accuracy dikha sakta hai. F1-Score Precision aur Recall ka harmonic mean hota hai, isliye minority class performance accurately represent karta hai.

---

### Part 7: Explainable AI & SHAP (Q54 – Q58)

**Q54: SHAP ka full form kya hai aur iska theoretical background kya hai?**  
**Ans**: SHAP ka full form hai **SHapley Additive exPlanations**. Yeh Lloyd Shapley ke Nobel Prize-winning Cooperative Game Theory ke Shapley Values concept par based hai jahan har player (feature) ko uske contribution ke hisab se reward/payout (impact) milta hai.

**Q55: SHAP Base Value kya hoti hai?**  
**Ans**: Base value ($\phi_0$) training dataset par model ka expected/average output hota hai jab kisi specific feature ki value na pata ho (e.g. $0.68$).

**Q56: Positive aur Negative SHAP values ka kya difference hai?**  
**Ans**: Positive SHAP value (+ve green) probability ko base value se upar badhati hai (favorable factor), jabki Negative SHAP value (-ve red) probability ko base value se neeche kheenchti hai (risk factor).

**Q57: Kya SHAP prove karta hai ki ek feature placement ka direct real-world "Cause" hai?**  
**Ans**: Bilkul nahi. SHAP sirf **Correlation aur Model Dependency** batata hai, direct real-world causality prove nahi karta.

**Q58: 0–100 Feature Scoring Engine kaise kaam karta hai?**  
**Ans**: `scoring_service.py` raw values ko standard benchmarks par normalize karta hai (CGPA $\times 10$, percentages direct scale, backlogs par penalty subtraction). Score $\ge 70$ par Green, $50-69$ par Amber, aur $< 50$ par Red flag karta hai.

---

### Part 8: Testing, Limitations & Viva Defense (Q59 – Q65)

**Q59: Pytest suite mein kitne tests hain aur unka status kya hai?**  
**Ans**: 57 automated tests hain jo Phase 2 (Security), Phase 3 (ML pipeline), Phase 4 (Prediction & SHAP), Phase 5 (End-to-End Scenarios), aur Scoring Service ko cover karte hain. Sabhi 57 tests 100% pass hote hain.

**Q60: Production deployment ke liye SQLite ke kya limitations hain?**  
**Ans**: SQLite file-level locking use karta hai, isliye simultaneously hazaro concurrent write transactions handle nahi kar sakta. Enterprise production ke liye PostgreSQL use karna padega.

**Q61: Agar company recession ya hiring freeze announce kar de toh aapka model kaise adapt karega?**  
**Ans**: Classical ML models static historical patterns par train hote hain; woh real-time macro-economic shocks ko predict nahi kar sakte. Yeh model ka genuine limitation hai jise viva mein openly acknowledge karna chahiye.

**Q62: Agar student ki koi field missing ho toh pipeline crash kyun nahi hoti?**  
**Ans**: `model_loader.py` aur `features.py` mein validation aur imputation rules hain jo missing numerical features ko median aur categorical features ko mode values se impute kar dete hain.

**Q63: Is project ko banate waqt sabse bada technical challenge kya tha?**  
**Ans**: Frontend dashboard scrolling stability (rubber-band bounce hatana) aur complex mathematical SHAP matrix calculations ko real-time API response time ke andar smoothly serve karna.

**Q64: Live viva mein live prediction kaise demonstrate karoge?**  
**Ans**: Main `run.bat` chalaunga, student portal par login karke `/student/prediction` page par marks enter karunga, aur live probability gauge, 0–100 scorecards aur SHAP diverging bars demonstrate karunga.

**Q65: Next 6 months mein is project mein kya naya add kiya ja sakta hai?**  
**Ans**: NLP-based automated resume parser (PDF upload karke skills aur projects automatically extract karna), PostgreSQL cloud migration, aur Docker containerization.

---

## SECTION O — GLOSSARY AND FINAL REVISION

### 1. Essential Technical Glossary
- **Alembic**: Database migration tool jo SQLAlchemy models ke code changes ko database tables mein sync karta hai bina data lose kiye.
- **Argon2id**: Memory-hard modern password hashing algorithm jo GPU attacks se protect karta hai.
- **Brier Score**: Probabilistic predictions ki accuracy check karne ka metric; value jitni 0 ke paas ho, probability utni accurate hoti hai.
- **CORS (Cross-Origin Resource Sharing)**: Browser security policy jo specify karti hai ki kaunsi websites hamare backend API ko access kar sakti hain.
- **Data Leakage**: Training phase ke dauran test data ki information galti se model mein introduce ho jana.
- **Dual-Pane Scrolling**: Dashboard layout jisme sidebar aur main content alag-alag independently scroll hote hain.
- **FastAPI**: Modern, asynchronous Python web framework for building REST APIs.
- **F1-Score**: Precision aur Recall ka harmonic mean jo imbalanced datasets par model ki true capability dikhata hai.
- **IDOR (Insecure Direct Object References)**: Security flaw jahan user URL mein doosre user ka ID daal kar uska private data dekh leta hai (hamare system mein strictly blocked hai).
- **Joblib**: Python library jo trained machine learning models aur preprocessors ko binary `.joblib` format mein disk par serialize karti hai.
- **JWT (JSON Web Token)**: Cryptographically signed token jo client authentication verify karne ke liye use hota hai.
- **One-Hot Encoding**: Categorical text data (e.g. "Commerce", "Science") ko binary columns (0 aur 1) mein convert karne ka tarika.
- **Overscroll Behavior**: CSS rule (`overscroll-behavior-y: none`) jo page ke top ya bottom par unnecessary bounce aur white canvas reveal ko rokti hai.
- **Pydantic**: Python data validation library jo API request JSON ko strictly type-check karti hai.
- **RBAC (Role-Based Access Control)**: Security rule jahan user roles (`student`, `admin`) ke basis par endpoints aur views access restrict hote hain.
- **ROC-AUC**: Area under the ROC curve jo model ki class separation capability ko 0 se 1 ke beech score deta hai.
- **SHAP (SHapley Additive exPlanations)**: Explainable AI technique jo prove karti hai ki kis feature ne prediction ko kitna push ya pull kiya.
- **StandardScaler**: Feature scaling tool jo continuous numbers ko zero mean aur unit variance ($\mu=0, \sigma=1$) par transform karta hai.
- **Support Vector Machine (SVM)**: Maximum-margin classification algorithm jo optimal hyperplane draw karke classes separate karta hai.
- **Uvicorn**: ASGI web server jo Python async code aur HTTP traffic ko handle karta hai.

---

### 2. Two-Minute Viva Speeches

#### In English (Memorize for Viva Opening):
> *"Good morning, esteemed examiners. My project is the **Student Placement Prediction System with Explainable AI (SHAP)**. It is a full-stack web application engineered using React 18, FastAPI, SQLite, and Scikit-Learn. The primary motivation is to eliminate the late-stage realization problem where students only discover their placement shortcomings in their final semester. Our system collects comprehensive academic metrics, scales them without data leakage, and executes a calibrated Support Vector Machine classifier to predict placement probability. Unlike conventional black-box models, we integrate Explainable AI using SHAP to break down predictions into transparent, feature-level mathematical attributions, showing students exactly which attributes improve or hurt their career readiness. We also provide a normalized 0–100 scoring engine with color-coded performance tiers and a dedicated institutional dashboard for Training & Placement Officers. The entire project is thoroughly tested with 57 automated Pytest tests and can be launched on Windows with a single double-click."*

#### In Hinglish (Quick Conceptual Recall):
> *"Sir, hamara project ek AI-powered Student Placement Prediction System hai jise React, FastAPI, SQLite aur Machine Learning se banaya gaya hai. Iska main purpose yeh hai ki student ko placement drive se pehle pata chal sake ki unki readiness kitni hai. Yeh system calibrated Support Vector Machine model se probability nikalta hai aur SHAP (Explainable AI) use karke student ko mathematically explain karta hai ki kis feature (jaise CGPA ya Aptitude) ne probability badhayi aur kis kami ne probability kam ki. Saath hi TPO ke liye batch analytics dashboard aur student dossiers provide karta hai. Pura system tested hai aur Windows par single double-click se launch hota hai."*

---

### 3. Top 20 Concepts to Remember Before Entering Viva
1. **Architecture**: Decoupled Client-Server (React 18 SPA $\leftrightarrow$ FastAPI ASGI $\leftrightarrow$ SQLite DB).
2. **Active Model**: Support Vector Machine (SVC) with RBF Kernel and Platt Scaling (`probability=True`).
3. **Decision Cutoff**: Conservative threshold **$0.60$** (Reduces dangerous False Positives).
4. **Verified Test Metrics**: Accuracy $\approx 75\%$, ROC-AUC $\approx 0.85$, F1 $\approx 0.80$, Brier Score $\approx 0.1616$.
5. **SHAP Equation**: $\text{Final Prediction} = \text{Base Value } (\phi_0) + \sum \phi_i$ (Additive Shapley values).
6. **Password Security**: **Argon2id** (RFC 9106 recommended, memory-hard against GPU cracking).
7. **Token Revocation**: Stateless JWT with server-side `jti` blacklist in SQLite `revoked_tokens` table.
8. **Scroll Stability**: `.dashboard-shell` (`100dvh`) + `overscroll-behavior-y: none` + Dual-pane independent scrolling.
9. **Automated Tests**: **57 Pytest tests** covering Security, ML leakage, Inference, and E2E lifecycles (All passing).
10. **One-Click Launch**: `run.bat` automates venv, migrations, and process supervisor (`runner.py`) on ports 8000 and 5173.
11. **Clean Shutdown**: `stop.bat` reads `.launcher.pids` and executes `taskkill /F /T`.
12. **Public Role Enforcement**: Registration endpoint forcibly assigns `role="student"` (prevents privilege escalation).
13. **Data Isolation (IDOR)**: Queries strictly filter by `user_id == current_user.id`.
14. **Brute-Force Defense**: 5 failed login attempts within 15 minutes trigger an automated `HTTP 429` lockout.
15. **Preprocessing**: `StandardScaler` for continuous numbers, `OneHotEncoder` for categories, zero data leakage.
16. **Admin Provisioning**: Admin accounts cannot be self-registered; provisioned via CLI `bootstrap_admin.py`.
17. **0–100 Scoring Engine**: Normalizes attributes into Green ($\ge 70$), Amber ($50-69$), Red ($< 50$) tiers.
18. **Alembic**: Database migration tool applying schema changes via `alembic upgrade head`.
19. **Real-World Limitation**: SQLite concurrency limits enterprise scale; soft skills are unmodeled in tabular data.
20. **Correlation vs Causation**: SHAP proves feature attribution within the model, not real-world direct causation.
