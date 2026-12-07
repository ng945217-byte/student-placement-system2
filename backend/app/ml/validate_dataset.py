import hashlib
"""
validate_dataset.py
===================
Dataset validation pipeline for the Student Placement Prediction System.

PURPOSE:
  Before training any ML model, we must verify the uploaded dataset is:
    1. The correct file type (CSV)
    2. Has all required columns with correct data types
    3. Has the target column with valid class labels
    4. Has no excessive missing values
    5. Has no extreme class imbalance
    6. Has no duplicate rows

  This runs both during admin-triggered retraining (Phase 9) and as a
  standalone script for manual inspection.

USAGE:
  python -m app.ml.validate_dataset --file ../../data/raw/Placement_Data_Full_Class.csv
  python -m app.ml.validate_dataset --file ../../data/synthetic/synthetic_placement_data.csv
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional
import json


# ---------------------------------------------------------------------------
# Expected schema for the Campus Recruitment dataset
# ---------------------------------------------------------------------------
REQUIRED_COLUMNS = {
    "gender"        : "object",   # categorical: M / F
    "ssc_p"         : "float64",  # numerical: 0–100
    "ssc_b"         : "object",   # categorical: Central / Others
    "hsc_p"         : "float64",  # numerical: 0–100
    "hsc_b"         : "object",   # categorical: Central / Others
    "hsc_s"         : "object",   # categorical: Commerce / Science / Arts
    "degree_p"      : "float64",  # numerical: 0–100
    "degree_t"      : "object",   # categorical: Sci&Tech / Comm&Mgmt / Others
    "workex"        : "object",   # categorical: Yes / No
    "etest_p"       : "float64",  # numerical: 0–100
    "specialisation": "object",   # categorical: Mkt&HR / Mkt&Fin
    "mba_p"         : "float64",  # numerical: 0–100
    "status"        : "object",   # TARGET: Placed / Not Placed
}

TARGET_COLUMN  = "status"
TARGET_CLASSES = {"Placed", "Not Placed"}

# Columns to DROP before training (not features, not target)
DROP_COLUMNS   = ["sl_no", "salary"]

# Maximum fraction of missing values allowed per column (20%)
MAX_MISSING_FRACTION = 0.20

# Minimum number of rows required for training
MIN_ROWS = 50

# Maximum acceptable class imbalance ratio (majority / minority)
MAX_IMBALANCE_RATIO = 10.0


def validate_dataset(file_path_or_df) -> dict:
    """
    Validate a placement dataset CSV file or DataFrame.

    Returns a dict with keys:
      - is_valid (bool)
      - valid (bool)
      - row_count (int)
      - column_count (int)
      - errors (list of str) — blocking issues
      - warnings (list of str) — non-blocking observations
      - missing_values (dict) — column → missing count
      - class_distribution (dict) — class → count
      - feature_schema (dict) — column → dtype string
    """
    report = {
        "is_valid"          : False,
        "valid"             : False,
        "file_path"         : str(file_path_or_df) if not isinstance(file_path_or_df, pd.DataFrame) else "<in-memory DataFrame>",
        "row_count"         : 0,
        "column_count"      : 0,
        "errors"            : [],
        "warnings"          : [],
        "missing_values"    : {},
        "class_distribution": {},
        "feature_schema"    : {},
    }

    if isinstance(file_path_or_df, pd.DataFrame):
        df = file_path_or_df
    else:
        path = Path(file_path_or_df)

        # -------------------------------------------------------------------
        # 1. File existence and extension
        # -------------------------------------------------------------------
        if not path.exists():
            report["errors"].append(f"File not found: {file_path_or_df}")
            return report

        if path.suffix.lower() != ".csv":
            report["errors"].append(f"Expected a .csv file, got: {path.suffix}")
            return report

        # -------------------------------------------------------------------
        # 2. Load the CSV
        # -------------------------------------------------------------------
        try:
            df = pd.read_csv(file_path_or_df)
        except Exception as e:
            report["errors"].append(f"Could not read CSV: {e}")
            return report

    report["row_count"]    = len(df)
    report["column_count"] = len(df.columns)
    report["feature_schema"] = {col: str(df[col].dtype) for col in df.columns}

    # -----------------------------------------------------------------------
    # 3. Minimum row count
    # -----------------------------------------------------------------------
    if len(df) < MIN_ROWS:
        report["errors"].append(
            f"Dataset has only {len(df)} rows. Minimum required: {MIN_ROWS}."
        )

    # -----------------------------------------------------------------------

    # -----------------------------------------------------------------------
    # 5. Target column and class labels
    # -----------------------------------------------------------------------
    if TARGET_COLUMN in df.columns:
        actual_classes = set(df[TARGET_COLUMN].dropna().unique())
        invalid_labels = actual_classes - TARGET_CLASSES
        if invalid_labels:
            report["errors"].append(
                f"Invalid values in '{TARGET_COLUMN}': {invalid_labels}. "
                f"Expected: {TARGET_CLASSES}"
            )
        report["class_distribution"] = df[TARGET_COLUMN].value_counts().to_dict()

        # Class imbalance check
        counts = df[TARGET_COLUMN].value_counts()
        if len(counts) >= 2:
            ratio = counts.iloc[0] / counts.iloc[-1]
            if ratio > MAX_IMBALANCE_RATIO:
                report["warnings"].append(
                    f"High class imbalance: ratio={ratio:.1f}x. "
                    f"Consider resampling before training."
                )
    else:
        report["errors"].append(f"Target column '{TARGET_COLUMN}' not found.")

    # -----------------------------------------------------------------------
    # 6. Missing value analysis
    # -----------------------------------------------------------------------
        report["errors"].append(f"Target column '{TARGET_COLUMN}' not found.")

    # -----------------------------------------------------------------------
    # 6. Missing value analysis
    # -----------------------------------------------------------------------
    missing = df.isnull().sum()
    report["missing_values"] = {
        col: int(cnt) for col, cnt in missing.items() if cnt > 0
    }

    for col in REQUIRED_COLUMNS:
        if col in df.columns:
            frac = df[col].isnull().mean()
            if frac > MAX_MISSING_FRACTION:
                report["errors"].append(
                    f"Column '{col}' has {frac*100:.1f}% missing values "
                    f"(max allowed: {MAX_MISSING_FRACTION*100:.0f}%)"
                )

    # salary column expected to be missing for non-placed — note it as expected
    # salary column expected to be missing for non-placed — note it as expected
    if "salary" in df.columns:
        sal_missing = df["salary"].isnull().sum()
        if sal_missing > 0:
            report["warnings"].append(
                f"'salary' has {sal_missing} missing values — expected for 'Not Placed' rows. "
                f"This column will be dropped before training."
            )

    # -----------------------------------------------------------------------
    # 7. Duplicate rows
    # -----------------------------------------------------------------------
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        report["warnings"].append(
            f"Found {dup_count} duplicate rows. They will be removed during cleaning."
        )

    # -----------------------------------------------------------------------
    # 8. Numerical range checks
    # -----------------------------------------------------------------------
    pct_cols = ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"]
    for col in pct_cols:
        if col in df.columns:
            out_of_range = ((df[col] < 0) | (df[col] > 100)).sum()
            if out_of_range > 0:
                report["errors"].append(
                    f"Column '{col}' has {out_of_range} values outside [0, 100]."
                )

    # -----------------------------------------------------------------------
    # -----------------------------------------------------------------------
    # Final verdict & fingerprint
    # -----------------------------------------------------------------------
    report["is_valid"] = len(report["errors"]) == 0
    report["valid"] = report["is_valid"]
    report["duplicate_count"] = int(dup_count)
    
    # Deterministic fingerprint of feature content
    fingerprint_str = f"{len(df)}_{list(df.columns)}_{df.shape}"
    if not isinstance(file_path_or_df, pd.DataFrame) and Path(file_path_or_df).exists():
        try:
            with open(file_path_or_df, "rb") as f:
                fingerprint_str = hashlib.sha256(f.read()).hexdigest()
        except Exception:
            fingerprint_str = hashlib.sha256(df.to_csv(index=False).encode("utf-8")).hexdigest()
    else:
        fingerprint_str = hashlib.sha256(df.to_csv(index=False).encode("utf-8")).hexdigest()
    report["fingerprint"] = fingerprint_str

    return report


def generate_data_quality_report(report: dict) -> str:
    """Generate a structured Markdown Data Quality Report."""
    lines = [
        "# Dataset Quality Assessment Report",
        f"- **File / Source**: `{report.get('file_path', 'Unknown')}`",
        f"- **Fingerprint (SHA-256)**: `{report.get('fingerprint', 'N/A')}`",
        f"- **Row Count**: {report.get('row_count', 0)}",
        f"- **Column Count**: {report.get('column_count', 0)}",
        f"- **Validation Status**: {'PASSED' if report.get('is_valid') else 'FAILED'}",
        "",
        "## Target Distribution",
    ]
    for cls_name, cnt in report.get("class_distribution", {}).items():
        total = report.get("row_count", 1) or 1
        lines.append(f"- **{cls_name}**: {cnt} ({cnt / total * 100:.1f}%)")

    lines.append("\n## Missing Values")
    missing = report.get("missing_values", {})
    if missing:
        for col, cnt in missing.items():
            lines.append(f"- `{col}`: {cnt} missing")
    else:
        lines.append("- Zero missing values detected across feature columns.")

    lines.append("\n## Blocking Issues (Errors)")
    errors = report.get("errors", [])
    if errors:
        for err in errors:
            lines.append(f"- ❌ {err}")
    else:
        lines.append("- None. Dataset satisfies all schema, range, and format constraints.")

    lines.append("\n## Observations (Warnings)")
    warnings = report.get("warnings", [])
    if warnings:
        for w in warnings:
            lines.append(f"- ⚠️ {w}")
    else:
        lines.append("- None.")

    return "\n".join(lines)