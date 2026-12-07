# REST API Reference Manual

The **Student Placement Prediction System** exposes a versioned REST API adhering to OpenAPI 3.0 standards. All API endpoints are mounted under the base path `/api/v1`.

Interactive Swagger UI documentation is available locally at `http://localhost:8000/docs`, and ReDoc is available at `http://localhost:8000/redoc`.

---

## 1. Authentication & Security Conventions

### 1.1 Authorization Header
Protected routes require a JSON Web Token (JWT) transmitted via standard HTTP Bearer authorization:
```http
Authorization: Bearer <access_token>
```

### 1.2 Common HTTP Status Codes
| HTTP Code | Name | Description |
|---|---|---|
| `200 OK` | Request Succeeded | Normal query or update success. |
| `201 Created` | Resource Created | Entity or prediction successfully created. |
| `400 Bad Request` | Client Error | Malformed request or semantic error. |
| `401 Unauthorized` | Authentication Failure | Missing, expired, or revoked JWT token. |
| `403 Forbidden` | Access Denied | Authenticated principal lacks required RBAC role. |
| `404 Not Found` | Resource Missing | Requested student, prediction, or model does not exist. |
| `413 Payload Too Large` | Size Limit Exceeded | File upload exceeds maximum 10MB limit. |
| `422 Unprocessable` | Validation Error | Request schema or field bounds constraint violation. |
| `429 Too Many Requests`| Rate Limited | Brute-force lockout triggered (≥ 5 failed attempts in 15m). |
| `500 Server Error` | Internal Failure | Sanitized generic error; stack traces suppressed in production. |

---

## 2. Authentication Router (`/api/v1/auth`)

### 2.1 Public Student Registration
* **Endpoint**: `POST /api/v1/auth/register`
* **Access**: Public
* **Description**: Registers a new student account. Automatically creates an associated `StudentProfile` and initializes an empty `AcademicRecord`. Privilege escalation is strictly forbidden: passing `role: "admin"` is forced to `"student"`.

**Request Body**:
```json
{
  "email": "student@campus.edu",
  "password": "StrongPassword123!",
  "full_name": "Jane Doe",
  "roll_number": "CS20261001",
  "department": "Computer Science",
  "batch": "2023-2027"
}
```

**Response (`201 Created`)**:
```json
{
  "id": 14,
  "email": "student@campus.edu",
  "full_name": "Jane Doe",
  "role": "student",
  "is_active": true
}
```

### 2.2 User Login & Token Generation
* **Endpoint**: `POST /api/v1/auth/login`
* **Access**: Public (Subject to abuse rate limiting)
* **Description**: Authenticates email and Argon2id password hash. Emits a signed JWT containing identity claims. Blocks logins after 5 consecutive failures for 15 minutes with HTTP 429.

**Request Body**:
```json
{
  "email": "student@campus.edu",
  "password": "StrongPassword123!"
}
```

**Response (`200 OK`)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "role": "student"
}
```

### 2.3 User Logout & Token Revocation
* **Endpoint**: `POST /api/v1/auth/logout`
* **Access**: Authenticated (`student` or `admin`)
* **Description**: Revokes the active JWT token by recording its signature and expiry in the `revoked_tokens` table.

**Response (`200 OK`)**:
```json
{
  "message": "Token successfully revoked. Session terminated."
}
```

### 2.4 Authenticated Identity Check
* **Endpoint**: `GET /api/v1/auth/me`
* **Access**: Authenticated (`student` or `admin`)
* **Description**: Returns the active authenticated user's profile metadata and role.

---

## 3. Student Portal Router (`/api/v1/students`)
*All routes strictly require role `student`. Identification is derived from the verified JWT principal.*

### 3.1 Get Student Profile
* **Endpoint**: `GET /api/v1/students/me`
* **Response (`200 OK`)**:
```json
{
  "id": 14,
  "email": "student@campus.edu",
  "full_name": "Jane Doe",
  "role": "student",
  "is_active": true,
  "profile": {
    "id": 8,
    "user_id": 14,
    "full_name": "Jane Doe",
    "email": "student@campus.edu",
    "roll_number": "CS20261001",
    "department": "Computer Science",
    "batch": "2023-2027",
    "gender": "Female",
    "phone": "+91 9876543210",
    "bio": "Aspiring AI/ML Engineer",
    "placement_status": "Eligible"
  }
}
```

### 3.2 Update Student Profile
* **Endpoint**: `PUT /api/v1/students/me` or `PATCH /api/v1/students/me`
* **Request Body**:
```json
{
  "phone": "+91 9876543210",
  "bio": "Updated bio text",
  "gender": "Female"
}
```

### 3.3 Get Academic Records
* **Endpoint**: `GET /api/v1/students/me/academics`
* **Response (`200 OK`)**:
```json
{
  "id": 8,
  "student_profile_id": 8,
  "ssc_percentage": 89.2,
  "ssc_board": "Central",
  "hsc_percentage": 86.4,
  "hsc_board": "Central",
  "hsc_stream": "Science",
  "degree_percentage": 82.5,
  "degree_type": "Sci&Tech",
  "current_cgpa": 8.75,
  "active_backlogs": 0,
  "history_backlogs": 0,
  "aptitude_score": 85.0,
  "communication_rating": 8.5
}
```

### 3.4 Manage Skills & Projects
* `GET /api/v1/students/me/skills` — Returns student's skill inventory.
* `PUT /api/v1/students/me/skills` — Add or update skill rating.
* `DELETE /api/v1/students/me/skills/{id}` — Remove skill.
* `GET /api/v1/students/me/projects` — List student projects.
* `POST /api/v1/students/me/projects` — Create project record.
* `DELETE /api/v1/students/me/projects/{id}` — Delete project record.

---

## 4. Prediction & Explainability Router (`/api/v1/predictions`)

### 4.1 Compute Inference & SHAP Factor Breakdown
* **Endpoint**: `POST /api/v1/predictions`
* **Access**: Authenticated `student`
* **Description**: Evaluates student feature vector against champion production pipeline (`pipeline.joblib`), calculates TreeSHAP or KernelSHAP marginal feature attributions, generates personalized developmental recommendations, and persists a reproducible snapshot in SQLite.

**Request Body**:
```json
{
  "gender": "M",
  "ssc_p": 78.5,
  "ssc_b": "Central",
  "hsc_p": 74.0,
  "hsc_b": "Central",
  "hsc_s": "Science",
  "degree_p": 76.5,
  "degree_t": "Sci&Tech",
  "workex": "Yes",
  "etest_p": 82.0,
  "specialisation": "Mkt&Fin",
  "mba_p": 71.0
}
```

**Response (`201 Created`)**:
```json
{
  "id": 42,
  "prediction_id": 42,
  "model_version": "v1.0.0-xgb",
  "model_name": "XGBoost Classifier",
  "predicted_outcome": "Placed",
  "predicted_class": "Placed",
  "placement_probability": 0.842,
  "estimated_probability": 0.842,
  "decision_threshold": 0.60,
  "explanation_status": "available",
  "shap_contributions": [
    {
      "feature": "degree_p",
      "label": "Undergraduate Degree Percentage",
      "value": 76.5,
      "contribution": 0.142,
      "direction": "positive"
    },
    {
      "feature": "workex",
      "label": "Work Experience / Internships",
      "value": 1.0,
      "contribution": 0.089,
      "direction": "positive"
    },
    {
      "feature": "hsc_p",
      "label": "12th / Senior Secondary Percentage",
      "value": 74.0,
      "contribution": -0.012,
      "direction": "negative"
    }
  ],
  "recommendations": [
    {
      "feature": "etest_p",
      "label": "Technical & Aptitude Test Score",
      "recommendation": "Maintain aptitude consistency with timed practice mocks.",
      "priority": "Medium",
      "action_type": "Coursework"
    }
  ],
  "created_at": "2026-10-25T17:28:30Z"
}
```

### 4.2 Prediction History & Isolation
* `GET /api/v1/predictions/history` — Returns current student's historical predictions.
* `GET /api/v1/predictions/{id}` — Returns single prediction snapshot. Cross-student queries are rejected with `404 Not Found`.

---

## 5. Administrative Router (`/api/v1/admin`)
*All administrative endpoints enforce `role == 'admin'` server-side. Student attempts receive `403 Forbidden`.*

### 5.1 Institutional Student Directory
* **Endpoint**: `GET /api/v1/admin/students`
* **Query Parameters**: `search`, `department`, `batch`, `placement_status`, `min_cgpa`, `page`, `page_size`.

### 5.2 Dossier Inspection & Security Audit
* **Endpoint**: `GET /api/v1/admin/students/{student_id}`
* **Description**: Returns 360-degree candidate portfolio (profile, academics, skills, projects, verified placement offers, prediction history). Generates an immutable `AuditLog` entry.

### 5.3 Record Verified Placement
* **Endpoint**: `POST /api/v1/admin/students/{student_id}/placement`
* **Request Body**:
```json
{
  "company": "Microsoft Corporation",
  "package_lpa": 16.5,
  "role_title": "Software Engineer (Cloud & AI)",
  "offer_date": "2026-10-15"
}
```

### 5.4 Campus Placement Analytics
* **Endpoint**: `GET /api/v1/admin/analytics`
* **Response (`200 OK`)**:
```json
{
  "total_registered": 142,
  "eligible_candidates": 118,
  "actual_placed": 48,
  "placement_rate": 81.4,
  "average_package_lpa": 8.75,
  "department_breakdown": [
    { "department": "Computer Science", "total": 60, "placed": 26, "predicted_eligible": 52 }
  ],
  "batch_trends": [
    { "year": "2022", "rate": 78.4 },
    { "year": "2026", "rate": 87.4 }
  ]
}
```

### 5.5 Dataset Ingestion & Validation
* **Endpoint**: `POST /api/v1/admin/datasets/validate`
* **Payload**: Multipart form upload (`file: File`)
* **Restrictions**: Max 10MB; CSV format; strict schema validation; sanitized file paths.
