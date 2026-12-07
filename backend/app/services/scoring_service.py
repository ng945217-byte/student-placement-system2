"""
scoring_service.py
==================
Normalized Feature Performance Scoring Service.

Computes transparent 0–100 benchmark scores for relevant student features.

CRITICAL ARCHITECTURAL DISTINCTIONS:
1. Feature Performance Score (0–100):
   An empirical readiness score measuring how well the student's submitted value
   meets explicitly documented academic, institutional, or industry criteria.
   - Green (Strong):            score >= 75
   - Amber (Moderate):          50 <= score < 75
   - Red (Needs Improvement):   score < 50

2. SHAP Contribution (Model Explanation):
   The marginal contribution calculated by the trained ML pipeline (log-odds / probability).
   A high feature score does NOT necessarily mean a positive SHAP contribution (and vice-versa).
   The two measure fundamentally different concepts.

3. Overall Placement Probability:
   The model's actual output probability (0.0 to 1.0, displayed as a percentage),
   derived from the complete multi-feature inference pipeline.
"""

from typing import Dict, Any, List, Optional
import math


# Documented thresholds for 0-100 performance scores
SCORE_THRESHOLDS = {
    "STRONG": 75.0,
    "MODERATE": 50.0,
}


def _classify_score(score: Optional[float]) -> tuple[str, str]:
    """
    Returns (status, color) based on the 0-100 performance score.
    Returns ('Unavailable', 'gray') if score is None.
    """
    if score is None or math.isnan(score):
        return "Unavailable", "gray"
    if score >= SCORE_THRESHOLDS["STRONG"]:
        return "Strong", "green"
    if score >= SCORE_THRESHOLDS["MODERATE"]:
        return "Moderate", "amber"
    return "Needs Improvement", "red"


def compute_feature_scores(input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Computes normalized 0-100 performance scores for all relevant student inputs.
    
    Returns a list of dicts with:
      - feature     : str (e.g. 'degree_p', 'mba_p', 'etest_p')
      - label       : str human-readable name
      - raw_value   : raw value or None
      - raw_display : formatted display string (e.g. '8.8/10', '42/100', 'Not provided')
      - score       : float (0.0 to 100.0) or None
      - status      : 'Strong' | 'Moderate' | 'Needs Improvement' | 'Categorical' | 'Unavailable'
      - color       : 'green' | 'amber' | 'red' | 'gray'
      - is_scorable : bool
      - explanation : str plain-language context
    """
    scores: List[Dict[str, Any]] = []

    # 1. CGPA / Degree Performance
    cgpa_val = input_data.get("cgpa")
    degree_val = input_data.get("degree_p")
    
    if cgpa_val is not None:
        cgpa_f = float(cgpa_val)
        cgpa_score = max(0.0, min(100.0, round(cgpa_f * 10.0, 1)))
        status, color = _classify_score(cgpa_score)
        scores.append({
            "feature": "degree_p",
            "label": "CGPA & Degree Performance",
            "raw_value": cgpa_f,
            "raw_display": f"{cgpa_f:.2f}/10 ({cgpa_score:.1f}%)",
            "score": cgpa_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Undergraduate academic record normalized to a 100-point scale (benchmark: >=75 for distinction).",
        })
    elif degree_val is not None:
        deg_f = float(degree_val)
        deg_score = max(0.0, min(100.0, round(deg_f, 1)))
        status, color = _classify_score(deg_score)
        scores.append({
            "feature": "degree_p",
            "label": "Undergraduate Degree Aggregate",
            "raw_value": deg_f,
            "raw_display": f"{deg_f:.1f}%",
            "score": deg_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Degree percentage normalized to a 100-point scale (benchmark: >=75% distinction).",
        })
    else:
        scores.append({
            "feature": "degree_p",
            "label": "CGPA & Degree Performance",
            "raw_value": None,
            "raw_display": "Not provided",
            "score": None,
            "status": "Unavailable",
            "color": "gray",
            "is_scorable": True,
            "explanation": "Degree academic score was omitted.",
        })

    # 2. Communication Score (mba_p / communication_score)
    comm_val = input_data.get("communication_score")
    if comm_val is None:
        comm_val = input_data.get("mba_p")

    if comm_val is not None:
        comm_f = float(comm_val)
        # If entered on 0-10 scale, normalize to 100
        if comm_f <= 10.0:
            comm_norm = max(0.0, min(100.0, round(comm_f * 10.0, 1)))
            raw_disp = f"{comm_f:.1f}/10 ({comm_norm:.0f}/100)"
        else:
            comm_norm = max(0.0, min(100.0, round(comm_f, 1)))
            raw_disp = f"{comm_f:.0f}/100"
            
        status, color = _classify_score(comm_norm)
        scores.append({
            "feature": "mba_p",
            "label": "Communication & Professional Fluency",
            "raw_value": comm_f,
            "raw_display": raw_disp,
            "score": comm_norm,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Assesses professional articulation, case study communication, and interview fluency.",
        })
    else:
        scores.append({
            "feature": "mba_p",
            "label": "Communication & Professional Fluency",
            "raw_value": None,
            "raw_display": "Not provided",
            "score": None,
            "status": "Unavailable",
            "color": "gray",
            "is_scorable": True,
            "explanation": "No communication assessment score was provided.",
        })

    # 3. Aptitude & Employability Score (etest_p)
    etest_val = input_data.get("etest_p")
    if etest_val is not None:
        etest_f = float(etest_val)
        etest_score = max(0.0, min(100.0, round(etest_f, 1)))
        status, color = _classify_score(etest_score)
        scores.append({
            "feature": "etest_p",
            "label": "Aptitude & Logical Reasoning",
            "raw_value": etest_f,
            "raw_display": f"{etest_f:.0f}/100",
            "score": etest_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Quantitative problem-solving and logical speed benchmark (benchmark: >=75 for competitive drives).",
        })
    else:
        scores.append({
            "feature": "etest_p",
            "label": "Aptitude & Logical Reasoning",
            "raw_value": None,
            "raw_display": "Not provided",
            "score": None,
            "status": "Unavailable",
            "color": "gray",
            "is_scorable": True,
            "explanation": "Employability aptitude test score was omitted.",
        })

    # 4. Industry Experience & Internships (workex / internships_count)
    internships_val = input_data.get("internships_count")
    workex_val = input_data.get("workex")
    if workex_val is None:
        workex_val = "Yes" if input_data.get("work_experience") else "No"

    if internships_val is not None:
        int_c = int(internships_val)
        if int_c >= 2:
            int_score = 100.0
            int_disp = f"{int_c} Completed"
        elif int_c == 1:
            int_score = 75.0
            int_disp = "1 Completed"
        else:
            int_score = 35.0
            int_disp = "0 Completed"
        status, color = _classify_score(int_score)
        scores.append({
            "feature": "workex",
            "label": "Internship & Practical Experience",
            "raw_value": int_c,
            "raw_display": int_disp,
            "score": int_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Verified corporate internship exposure (capped at 2+ to prevent score inflation).",
        })
    elif workex_val is not None:
        is_yes = str(workex_val).strip().lower() in ("yes", "1", "true")
        we_score = 85.0 if is_yes else 35.0
        status, color = _classify_score(we_score)
        scores.append({
            "feature": "workex",
            "label": "Industry Work Experience",
            "raw_value": "Yes" if is_yes else "No",
            "raw_display": "Yes (Completed)" if is_yes else "No (None reported)",
            "score": we_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Practical industry or software engineering experience prior to recruitment.",
        })
    else:
        scores.append({
            "feature": "workex",
            "label": "Industry Work Experience",
            "raw_value": None,
            "raw_display": "Not provided",
            "score": None,
            "status": "Unavailable",
            "color": "gray",
            "is_scorable": True,
            "explanation": "Work experience record not provided.",
        })

    # 5. Academic Backlogs (active_backlogs / backlogs)
    backlogs_val = input_data.get("active_backlogs")
    if backlogs_val is None:
        backlogs_val = input_data.get("backlogs")

    if backlogs_val is not None:
        b_count = int(backlogs_val)
        if b_count == 0:
            b_score = 100.0
            b_status = "Strong"
            b_color = "green"
            b_exp = "Zero active backlogs; satisfies recruitment baseline across all corporate partners."
        elif b_count == 1:
            b_score = 50.0
            b_status = "Moderate"
            b_color = "amber"
            b_exp = "1 active backlog; eligible for selective companies, but requires clearance before final onboarding."
        elif b_count == 2:
            b_score = 25.0
            b_status = "Needs Improvement"
            b_color = "red"
            b_exp = "2 active backlogs; high risk of recruitment screening disqualification."
        else:
            b_score = 10.0
            b_status = "Needs Improvement"
            b_color = "red"
            b_exp = f"{b_count} active backlogs; ineligible for campus drives until cleared."

        scores.append({
            "feature": "active_backlogs",
            "label": "Academic Standing (Backlogs)",
            "raw_value": b_count,
            "raw_display": f"{b_count} Active" if b_count > 0 else "0 (Clean Record)",
            "score": b_score,
            "status": b_status,
            "color": b_color,
            "is_scorable": True,
            "explanation": b_exp,
        })
    elif "active_backlogs" in input_data:
        scores.append({
            "feature": "active_backlogs",
            "label": "Academic Standing (Backlogs)",
            "raw_value": None,
            "raw_display": "Not provided",
            "score": None,
            "status": "Unavailable",
            "color": "gray",
            "is_scorable": True,
            "explanation": "Active backlog count was omitted.",
        })

    # 6. Technical Projects (projects_count)
    proj_val = input_data.get("projects_count")
    if proj_val is not None:
        p_count = int(proj_val)
        if p_count >= 3:
            p_score = 100.0
            p_disp = f"{p_count} Projects (Exceptional)"
        elif p_count == 2:
            p_score = 85.0
            p_disp = "2 Projects (Strong)"
        elif p_count == 1:
            p_score = 60.0
            p_disp = "1 Project (Developing)"
        else:
            p_score = 25.0
            p_disp = "0 Projects"
        status, color = _classify_score(p_score)
        scores.append({
            "feature": "projects_count",
            "label": "Project Portfolio & Software Builds",
            "raw_value": p_count,
            "raw_display": p_disp,
            "score": p_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Verifiable capstone or technical repository builds demonstrating applied skills.",
        })

    # 7. Higher Secondary (12th %) (hsc_p)
    hsc_val = input_data.get("hsc_p")
    if hsc_val is not None:
        hsc_f = float(hsc_val)
        hsc_score = max(0.0, min(100.0, round(hsc_f, 1)))
        status, color = _classify_score(hsc_score)
        scores.append({
            "feature": "hsc_p",
            "label": "Higher Secondary (12th) %",
            "raw_value": hsc_f,
            "raw_display": f"{hsc_f:.1f}%",
            "score": hsc_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Senior secondary academic percentage (benchmark: >=75% for corporate shortlists).",
        })

    # 8. Secondary School (10th %) (ssc_p)
    ssc_val = input_data.get("ssc_p")
    if ssc_val is not None:
        ssc_f = float(ssc_val)
        ssc_score = max(0.0, min(100.0, round(ssc_f, 1)))
        status, color = _classify_score(ssc_score)
        scores.append({
            "feature": "ssc_p",
            "label": "Secondary School (10th) %",
            "raw_value": ssc_f,
            "raw_display": f"{ssc_f:.1f}%",
            "score": ssc_score,
            "status": status,
            "color": color,
            "is_scorable": True,
            "explanation": "Foundational secondary school percentage.",
        })

    # 9. Categorical Attributes (Non-Scored)
    # Specialisation
    spec_val = input_data.get("specialisation")
    if spec_val is not None:
        scores.append({
            "feature": "specialisation",
            "label": "Academic Specialisation",
            "raw_value": str(spec_val),
            "raw_display": "Marketing & Finance (Mkt&Fin)" if "Fin" in str(spec_val) else "Marketing & HR (Mkt&HR)",
            "score": None,
            "status": "Categorical",
            "color": "gray",
            "is_scorable": False,
            "explanation": "Academic specialization track (categorical attribute; non-scored).",
        })

    # Degree Discipline
    deg_t_val = input_data.get("degree_t")
    if deg_t_val is not None:
        scores.append({
            "feature": "degree_t",
            "label": "Degree Discipline",
            "raw_value": str(deg_t_val),
            "raw_display": str(deg_t_val),
            "score": None,
            "status": "Categorical",
            "color": "gray",
            "is_scorable": False,
            "explanation": "Degree discipline category (categorical attribute; non-scored).",
        })

    return scores
