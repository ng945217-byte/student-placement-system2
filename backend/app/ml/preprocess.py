"""
preprocess.py
=============
Data cleaning and preprocessing pipeline for the Student Placement System.

PURPOSE:
  This file does two things:
    1. `clean_dataframe(df)` — Cleans a raw dataset DataFrame:
         - Drops irrelevant columns (sl_no, salary)
         - Removes duplicates
         - Handles missing values
         - Standardises categorical values

    2. `build_preprocessor()` — Returns a scikit-learn ColumnTransformer
       pipeline that:
         - One-hot encodes categorical columns
         - Standard-scales numerical columns
       This preprocessor is fitted on training data ONLY and applied to
       both training and test/inference data — preventing data leakage.

DATA LEAKAGE EXPLANATION:
  Data leakage means accidentally letting test/future data influence
  the training process (e.g. computing the mean of ALL data including
  test rows, then scaling with that mean). This makes the model appear
  better than it really is.
  Prevention: fit the preprocessor on TRAINING data only, then apply
  the same fitted preprocessor to test/inference data.

USAGE (in train.py):
  df_clean = clean_dataframe(pd.read_csv("data/raw/..."))
  X = df_clean.drop(columns=["status"])
  y = (df_clean["status"] == "Placed").astype(int)
  preprocessor = build_preprocessor()
  # Fit only on X_train!
  pipeline = Pipeline([("preprocessor", preprocessor), ("model", model)])
  pipeline.fit(X_train, y_train)
  joblib.dump(pipeline, "models/production/pipeline.joblib")
"""

import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer


# ---------------------------------------------------------------------------
# Column definitions
# ---------------------------------------------------------------------------
TARGET_COLUMN   = "status"

# Columns to drop entirely (not used for prediction)
DROP_COLUMNS    = ["sl_no", "salary"]

# Features used for training
NUMERICAL_FEATURES = [
    "ssc_p",     # Secondary school percentage
    "hsc_p",     # Higher secondary percentage
    "degree_p",  # Undergraduate degree percentage
    "etest_p",   # Employability test percentage
    "mba_p",     # MBA percentage
]

CATEGORICAL_FEATURES = [
    "gender",         # M / F
    "ssc_b",          # SSC board
    "hsc_b",          # HSC board
    "hsc_s",          # HSC stream
    "degree_t",       # Degree type
    "workex",         # Work experience
    "specialisation", # MBA specialisation
]

ALL_FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES


# ---------------------------------------------------------------------------
# Step 1: Raw DataFrame cleaning
# ---------------------------------------------------------------------------
def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean a raw placement dataset DataFrame.

    Steps:
      1. Drop irrelevant columns (sl_no, salary).
      2. Remove exact duplicate rows.
      3. Strip whitespace from string columns.
      4. Standardise known categorical values (e.g. 'yes' -> 'Yes').
      5. Drop rows where the target column is missing.
      6. Fill missing numerical values with column median.
      7. Fill missing categorical values with column mode.

    Returns a cleaned DataFrame ready for feature extraction.
    """
    df = df.copy()

    # 1. Drop irrelevant columns
    cols_to_drop = [c for c in DROP_COLUMNS if c in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)

    # 2. Remove duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed > 0:
        print(f"  Removed {removed} duplicate rows")

    # 3. Strip whitespace from all string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    # 4. Standardise categorical values to known labels
    value_maps = {
        "gender" : {"m": "M", "f": "F", "male": "M", "female": "F"},
        "workex" : {"yes": "Yes", "no": "No", "YES": "Yes", "NO": "No"},
        "status" : {"placed": "Placed", "not placed": "Not Placed",
                    "Placed": "Placed", "Not Placed": "Not Placed"},
    }
    for col, mapping in value_maps.items():
        if col in df.columns:
            df[col] = df[col].replace(mapping)

    # 5. Drop rows with missing target
    before = len(df)
    df = df.dropna(subset=[TARGET_COLUMN])
    dropped_target = before - len(df)
    if dropped_target > 0:
        print(f"  Dropped {dropped_target} rows with missing target ('{TARGET_COLUMN}')")

    # 6. Fill missing numericals with median
    for col in NUMERICAL_FEATURES:
        if col in df.columns and df[col].isnull().any():
            median_val = df[col].median()
            n_filled = df[col].isnull().sum()
            df[col] = df[col].fillna(median_val)
            print(f"  Filled {n_filled} missing values in '{col}' with median={median_val:.2f}")

    # 7. Fill missing categoricals with mode
    for col in CATEGORICAL_FEATURES:
        if col in df.columns and df[col].isnull().any():
            mode_val = df[col].mode()[0]
            n_filled = df[col].isnull().sum()
            df[col] = df[col].fillna(mode_val)
            print(f"  Filled {n_filled} missing values in '{col}' with mode='{mode_val}'")

    print(f"  Clean dataset: {len(df)} rows x {len(df.columns)} columns")
    return df


# ---------------------------------------------------------------------------
# Step 2: scikit-learn Preprocessing Pipeline
# ---------------------------------------------------------------------------
def build_preprocessor() -> ColumnTransformer:
    """
    Build a scikit-learn ColumnTransformer that:

    Numerical columns (ssc_p, hsc_p, degree_p, etest_p, mba_p):
      - SimpleImputer(median) — fallback safety for any remaining NaNs
      - StandardScaler — zero mean, unit variance
        WHY scale? Algorithms like Logistic Regression and SVM are
        sensitive to feature magnitude. Without scaling, a feature with
        range [0, 100] dominates one with range [0, 1].
        Tree-based models (Decision Tree, Random Forest) do NOT need
        scaling but it doesn't hurt them.

    Categorical columns (gender, workex, etc.):
      - SimpleImputer(most_frequent) — fallback for any NaNs
      - OneHotEncoder — converts 'M'/'F' to [1,0]/[0,1]
        WHY not label encode? Label encoding implies an order (0 < 1).
        OneHot treats each category as equally different.
        handle_unknown='ignore' means unseen categories at inference
        produce all-zero columns instead of crashing.

    IMPORTANT: Call .fit() on TRAINING DATA ONLY.
    """
    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler",  StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numerical_pipeline,  NUMERICAL_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",  # Drop any other columns (e.g. sl_no if still present)
    )

    return preprocessor


def get_feature_names(preprocessor: ColumnTransformer) -> list[str]:
    """
    Extract human-readable feature names after fitting the ColumnTransformer.
    Useful for SHAP explanations — we need to know what each output column means.
    """
    names = []
    # Numerical features keep their original names
    names.extend(NUMERICAL_FEATURES)
    # Categorical features become one-hot columns like 'gender_M', 'gender_F'
    cat_encoder = preprocessor.named_transformers_["cat"]["encoder"]
    for feature, categories in zip(CATEGORICAL_FEATURES, cat_encoder.categories_):
        for cat in categories:
            names.append(f"{feature}_{cat}")
    return names


def prepare_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Split a cleaned DataFrame into X (features) and y (target).

    y is encoded as:
      1 = Placed
      0 = Not Placed

    This binary encoding is required by scikit-learn classifiers.
    """
    available_features = [f for f in ALL_FEATURES if f in df.columns]
    missing = [f for f in ALL_FEATURES if f not in df.columns]
    if missing:
        raise ValueError(
            f"These required feature columns are missing from the dataset: {missing}\n"
            f"Available columns: {list(df.columns)}"
        )

    X = df[available_features].copy()
    y = (df[TARGET_COLUMN] == "Placed").astype(int)

    return X, y
