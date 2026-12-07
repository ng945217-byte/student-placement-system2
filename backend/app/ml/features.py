"""
features.py
===========
Defines the official feature schema, target semantics, and raw profile field mappings
for the Student Placement Prediction System.

1. TARGET DEFINITION:
   - Target Column: `status`
   - Binary Mapping:
       1 = "Placed"      (Student received at least one verified institutional campus recruitment offer)
       0 = "Not Placed"  (Student participated in recruitment cycle but received zero verified offers)
   - Scope:
       Predicts statistical historical patterns learned from training data.
       DOES NOT claim to guarantee an individual student's future placement outcome.

2. LEAKAGE PREVENTION & EXCLUSIONS:
   - `sl_no`, `id`, `user_id`, `student_profile_id`: Direct identifiers (strictly dropped).
   - `salary`: Post-placement compensation (strictly dropped; NaN for Not Placed = direct target leakage).
   - `company`, `role_title`, `offer_date`: Post-placement verification details (strictly dropped).
   - Hobbies / Personal interests: Excluded from predictive employability models to avoid bias.
"""

from typing import Dict, Any, List

# Target specification
TARGET_COLUMN = "status"
TARGET_MAPPING = {
    "Placed": 1,
    "Not Placed": 0,
}
INVERSE_TARGET_MAPPING = {
    1: "Placed",
    0: "Not Placed",
}

# Features used for model training and inference
NUMERICAL_FEATURES: List[str] = [
    "ssc_p",     # Secondary school (10th) percentage [0.0 - 100.0]
    "hsc_p",     # Higher secondary (12th) percentage [0.0 - 100.0]
    "degree_p",  # Undergraduate degree percentage [0.0 - 100.0]
    "etest_p",   # Standardized employability / aptitude test score [0.0 - 100.0]
    "mba_p",     # Postgraduate / Communication / Final academic score [0.0 - 100.0]
]

CATEGORICAL_FEATURES: List[str] = [
    "gender",         # Categorical: 'M', 'F'
    "ssc_b",          # Board of 10th education: 'Central', 'Others'
    "hsc_b",          # Board of 12th education: 'Central', 'Others'
    "hsc_s",          # Stream in 12th: 'Commerce', 'Science', 'Arts'
    "degree_t",       # Undergraduate Degree Type: 'Sci&Tech', 'Comm&Mgmt', 'Others'
    "workex",         # Work Experience / Relevant Internship: 'Yes', 'No'
    "specialisation", # Academic Specialisation / Career Track: 'Mkt&HR', 'Mkt&Fin'
]

ALL_FEATURES: List[str] = NUMERICAL_FEATURES + CATEGORICAL_FEATURES

# Columns strictly dropped to prevent data leakage and bias
LEAKAGE_COLUMNS: List[str] = [
    "sl_no",
    "salary",
    "company",
    "role_title",
    "offer_date",
    "placement_status",
]

# Value bounds for numerical feature validation
NUMERICAL_BOUNDS: Dict[str, tuple[float, float]] = {
    "ssc_p": (0.0, 100.0),
    "hsc_p": (0.0, 100.0),
    "degree_p": (0.0, 100.0),
    "etest_p": (0.0, 100.0),
    "mba_p": (0.0, 100.0),
}

# Permitted categories for categorical features
PERMITTED_CATEGORIES: Dict[str, List[str]] = {
    "gender": ["M", "F"],
    "ssc_b": ["Central", "Others"],
    "hsc_b": ["Central", "Others"],
    "hsc_s": ["Commerce", "Science", "Arts"],
    "degree_t": ["Sci&Tech", "Comm&Mgmt", "Others"],
    "workex": ["Yes", "No"],
    "specialisation": ["Mkt&HR", "Mkt&Fin"],
}


def map_student_profile_to_features(
    profile: Any,
    academics: Any = None,
    internships_count: int = 0,
    skills_count: int = 0,
) -> Dict[str, Any]:
    """
    Deterministically maps raw application entities (StudentProfile, AcademicRecord)
    into the ML model's expected feature vector without data leakage.
    """
    # 1. 10th Percentage (from academics or profile)
    ssc_p = getattr(academics, "ssc_percentage", None) or getattr(profile, "ssc_percentage", None) or 70.0
    ssc_b = getattr(academics, "ssc_board", "Others") or "Others"
    ssc_b = "Central" if "central" in str(ssc_b).lower() or "cbse" in str(ssc_b).lower() or "icse" in str(ssc_b).lower() else "Others"

    # 2. 12th Percentage
    hsc_p = getattr(academics, "hsc_percentage", None) or getattr(profile, "hsc_percentage", None) or 70.0
    hsc_b = getattr(academics, "hsc_board", "Others") or "Others"
    hsc_b = "Central" if "central" in str(hsc_b).lower() or "cbse" in str(hsc_b).lower() or "icse" in str(hsc_b).lower() else "Others"

    hsc_s = getattr(academics, "hsc_stream", "Science") or "Science"
    if "comm" in str(hsc_s).lower():
        hsc_s = "Commerce"
    elif "art" in str(hsc_s).lower() or "human" in str(hsc_s).lower():
        hsc_s = "Arts"
    else:
        hsc_s = "Science"

    # 3. Degree Percentage (derived from degree_percentage or current_cgpa * 9.5)
    degree_p = getattr(academics, "degree_percentage", None) or getattr(profile, "degree_percentage", None)
    if not degree_p:
        cgpa = getattr(academics, "current_cgpa", None) or getattr(profile, "cgpa", None) or 7.0
        degree_p = min(100.0, max(0.0, cgpa * 9.5))

    degree_t_raw = str(getattr(academics, "degree_type", "") or getattr(profile, "degree_type", "")).lower()
    if "sci" in degree_t_raw or "tech" in degree_t_raw or "b.tech" in degree_t_raw or "b.e" in degree_t_raw or "cs" in degree_t_raw:
        degree_t = "Sci&Tech"
    elif "comm" in degree_t_raw or "mgmt" in degree_t_raw or "bba" in degree_t_raw or "b.com" in degree_t_raw:
        degree_t = "Comm&Mgmt"
    else:
        degree_t = "Others"

    # 4. Work Experience / Internships
    has_workex = (
        bool(getattr(profile, "work_experience", False)) or
        (internships_count > 0) or
        (getattr(profile, "internships_count", 0) > 0)
    )
    workex = "Yes" if has_workex else "No"

    # 5. Aptitude Score
    etest_p = getattr(academics, "aptitude_score", None) or getattr(profile, "etest_percentage", None) or 70.0

    # 6. Communication / Specialisation
    comm_rating = getattr(academics, "communication_rating", None) or getattr(profile, "communication_score", None) or 7.0
    mba_p = getattr(profile, "mba_percentage", None) or (comm_rating * 10.0)
    specialisation = getattr(profile, "specialisation", "Mkt&Fin") or "Mkt&Fin"
    if "hr" in str(specialisation).lower():
        specialisation = "Mkt&HR"
    else:
        specialisation = "Mkt&Fin"

    # Gender (defaults to 'M' if unspecified)
    gender_raw = str(getattr(profile, "gender", "M")).upper()
    gender = "F" if "F" in gender_raw else "M"

    return {
        "gender": gender,
        "ssc_p": float(ssc_p),
        "ssc_b": ssc_b,
        "hsc_p": float(hsc_p),
        "hsc_b": hsc_b,
        "hsc_s": hsc_s,
        "degree_p": float(degree_p),
        "degree_t": degree_t,
        "workex": workex,
        "etest_p": float(etest_p),
        "specialisation": specialisation,
        "mba_p": float(mba_p),
    }
