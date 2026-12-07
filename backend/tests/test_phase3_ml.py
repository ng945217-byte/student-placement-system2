"""
test_phase3_ml.py
=================
Comprehensive test suite for Phase 3:
Machine Learning Training, Model Comparison, Evaluation, Leakage Prevention,
Reproducibility, and Inference Services.
"""

import io
import pytest
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.ml.features import (
    ALL_FEATURES,
    NUMERICAL_FEATURES,
    CATEGORICAL_FEATURES,
    TARGET_COLUMN,
    TARGET_MAPPING,
    LEAKAGE_COLUMNS,
    map_student_profile_to_features,
)
from app.ml.preprocess import (
    clean_dataframe,
    build_preprocessor,
    prepare_features,
    get_feature_names,
)
from app.ml.validate_dataset import validate_dataset, generate_data_quality_report
from app.ml.train import (
    get_candidate_models,
    compute_comprehensive_metrics,
    find_optimal_threshold,
    train_and_evaluate,
)
from app.services.model_loader import (
    load_production_model,
    get_active_model_info,
    predict_placement,
    validate_input_features,
)


def make_synthetic_df(n: int = 60, seed: int = 42) -> pd.DataFrame:
    """Creates a deterministic valid placement DataFrame for unit tests."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "sl_no": range(1, n + 1),
        "gender": rng.choice(["M", "F"], n),
        "ssc_p": rng.uniform(50, 90, n).round(2),
        "ssc_b": rng.choice(["Central", "Others"], n),
        "hsc_p": rng.uniform(50, 90, n).round(2),
        "hsc_b": rng.choice(["Central", "Others"], n),
        "hsc_s": rng.choice(["Commerce", "Science", "Arts"], n),
        "degree_p": rng.uniform(50, 90, n).round(2),
        "degree_t": rng.choice(["Sci&Tech", "Comm&Mgmt", "Others"], n),
        "workex": rng.choice(["Yes", "No"], n),
        "etest_p": rng.uniform(50, 95, n).round(2),
        "specialisation": rng.choice(["Mkt&HR", "Mkt&Fin"], n),
        "mba_p": rng.uniform(55, 80, n).round(2),
        "status": rng.choice(["Placed", "Not Placed"], n, p=[0.70, 0.30]),
        "salary": rng.uniform(200000, 700000, n).round(0),
    })


# ===========================================================================
# 1. Dataset Validation & Quality Reporting Tests
# ===========================================================================
class TestDatasetValidationAndQuality:

    def test_valid_dataset_passes_validation(self):
        """Valid dataset produces is_valid=True and a SHA-256 fingerprint."""
        df = make_synthetic_df(60)
        report = validate_dataset(df)
        assert report["is_valid"] is True
        assert report["valid"] is True
        assert report["row_count"] == 60
        assert len(report["fingerprint"]) == 64  # Valid SHA-256 hex string

    def test_missing_target_fails_validation(self):
        """Dataset without status column is rejected with an error."""
        df = make_synthetic_df(60).drop(columns=["status"])
        report = validate_dataset(df)
        assert report["is_valid"] is False
        assert any("status" in err for err in report["errors"])

    def test_invalid_target_labels_rejected(self):
        """Target column with unknown labels (e.g. 'Pending') is rejected."""
        df = make_synthetic_df(60)
        df.loc[0, "status"] = "Pending"
        report = validate_dataset(df)
        assert report["is_valid"] is False
        assert any("Pending" in err for err in report["errors"])

    def test_below_minimum_rows_rejected(self):
        """Datasets with fewer than 50 rows are rejected."""
        df = make_synthetic_df(30)
        report = validate_dataset(df)
        assert report["is_valid"] is False
        assert any("Minimum required" in err for err in report["errors"])

    def test_data_quality_report_formatting(self):
        """Quality report generates markdown sections with metrics."""
        df = make_synthetic_df(60)
        report = validate_dataset(df)
        doc = generate_data_quality_report(report)
        assert "# Dataset Quality Assessment Report" in doc
        assert "## Target Distribution" in doc
        assert "## Missing Values" in doc


# ===========================================================================
# 2. Feature Schema & Leakage Prevention Tests
# ===========================================================================
class TestFeatureSchemaAndLeakage:

    def test_clean_dataframe_drops_leakage_columns(self):
        """sl_no and salary must be strictly dropped before training."""
        df = make_synthetic_df(60)
        cleaned = clean_dataframe(df)
        assert "sl_no" not in cleaned.columns
        assert "salary" not in cleaned.columns
        assert "status" in cleaned.columns

    def test_no_data_leakage_in_scaling(self):
        """Scaler fitted on training data must not reflect test set distributions."""
        df = make_synthetic_df(60)
        cleaned = clean_dataframe(df)
        X, y = prepare_features(cleaned)

        X_train, X_test = X.iloc[:40], X.iloc[40:]
        preprocessor = build_preprocessor()

        # Fit preprocessor strictly on X_train
        preprocessor.fit(X_train)

        # Retrieve the scaler fitted on training data
        scaler = preprocessor.named_transformers_["num"]["scaler"]
        train_means = scaler.mean_

        # Verify scaler mean is computed solely from X_train
        expected_means = X_train[NUMERICAL_FEATURES].mean().values
        np.testing.assert_allclose(train_means, expected_means, rtol=1e-5)

        # Ensure X_test does NOT alter the fitted scaler mean
        _ = preprocessor.transform(X_test)
        np.testing.assert_allclose(scaler.mean_, expected_means, rtol=1e-5)

    def test_student_profile_mapping_adapter(self):
        """map_student_profile_to_features maps profile fields without leakage."""
        class MockProfile:
            gender = "Male"
            department = "CSE"
            batch = "2027"
            cgpa = 8.5
            ssc_percentage = 88.0
            hsc_percentage = 84.0
            degree_percentage = 80.75
            degree_type = "B.Tech"
            work_experience = True
            internships_count = 2
            etest_percentage = 85.0
            communication_score = 8.0
            specialisation = "Mkt&Fin"
            placement_status = "Placed"  # Target field should NOT be in feature output!

        features = map_student_profile_to_features(MockProfile())

        # Ensure all required features are present
        for col in ALL_FEATURES:
            assert col in features, f"Missing feature: {col}"

        # Ensure post-placement or leakage fields are NOT present
        assert "salary" not in features
        assert "placement_status" not in features
        assert "status" not in features
        assert features["workex"] == "Yes"
        assert features["gender"] == "M"
        assert features["degree_t"] == "Sci&Tech"


# ===========================================================================
# 3. Model Training, Comparison & Metrics Tests
# ===========================================================================
class TestModelComparisonAndMetrics:

    def test_candidate_models_contain_required_architectures(self):
        """Candidate dictionary must include LogisticRegression, DecisionTree, RandomForest, XGBoost."""
        candidates = get_candidate_models(random_seed=42)
        required = ["LogisticRegression", "DecisionTree", "RandomForest", "XGBoost"]
        for req in required:
            assert req in candidates, f"Missing required model architecture: {req}"

    def test_reproducibility_with_fixed_seed(self):
        """Identical random seed produces identical cross-validation scores."""
        models_a = get_candidate_models(random_seed=42)
        models_b = get_candidate_models(random_seed=42)

        df = clean_dataframe(make_synthetic_df(60, seed=42))
        X, y = prepare_features(df)

        pipe_a = Pipeline([("prep", build_preprocessor()), ("clf", models_a["RandomForest"])])
        pipe_b = Pipeline([("prep", build_preprocessor()), ("clf", models_b["RandomForest"])])

        pipe_a.fit(X, y)
        pipe_b.fit(X, y)

        preds_a = pipe_a.predict_proba(X)[:, 1]
        preds_b = pipe_b.predict_proba(X)[:, 1]

        np.testing.assert_allclose(preds_a, preds_b, rtol=1e-5)

    def test_compute_comprehensive_metrics_structure(self):
        """Metrics dictionary contains accuracy, precision, recall, f1, roc_auc, pr_auc, brier_score."""
        y_true = np.array([1, 0, 1, 1, 0, 1, 0, 0])
        y_pred = np.array([1, 0, 1, 0, 0, 1, 0, 1])
        y_proba = np.array([0.9, 0.1, 0.8, 0.4, 0.2, 0.85, 0.3, 0.6])

        metrics = compute_comprehensive_metrics(y_true, y_pred, y_proba)

        for key in ["accuracy", "precision", "recall", "f1_score", "roc_auc", "pr_auc", "brier_score", "confusion_matrix"]:
            assert key in metrics, f"Missing metric: {key}"

        assert 0.0 <= metrics["accuracy"] <= 1.0
        assert 0.0 <= metrics["brier_score"] <= 1.0
        assert len(metrics["confusion_matrix"]) == 2

    def test_find_optimal_threshold(self):
        """Threshold search returns float between 0.2 and 0.8 and valid F1 score."""
        y_true = np.array([1, 1, 1, 0, 0, 0, 1, 0])
        y_proba = np.array([0.75, 0.80, 0.65, 0.20, 0.15, 0.45, 0.55, 0.35])

        threshold, best_f1 = find_optimal_threshold(y_true, y_proba)
        assert 0.20 <= threshold <= 0.80
        assert 0.0 <= best_f1 <= 1.0


# ===========================================================================
# 4. Model Loader & Production Inference Tests
# ===========================================================================
class TestModelLoaderAndInference:

    def test_get_active_model_info_returns_valid_structure(self):
        """Active model metadata must return algorithm, version, threshold, and metrics."""
        info = get_active_model_info()
        assert "model_version" in info
        assert "model_name" in info
        assert "algorithm" in info
        assert "decision_threshold" in info
        assert 0.0 < info["decision_threshold"] < 1.0
        assert isinstance(info["feature_names"], list)
        assert len(info["feature_names"]) > 0

    def test_predict_placement_returns_calibrated_probability(self):
        """Placement prediction returns outcome, probability in [0, 1], and threshold."""
        student_input = {
            "gender": "M",
            "ssc_p": 82.5,
            "ssc_b": "Central",
            "hsc_p": 80.0,
            "hsc_b": "Others",
            "hsc_s": "Science",
            "degree_p": 78.5,
            "degree_t": "Sci&Tech",
            "workex": "Yes",
            "etest_p": 84.0,
            "specialisation": "Mkt&Fin",
            "mba_p": 72.0,
        }

        result = predict_placement(student_input)

        assert result["predicted_outcome"] in ["Placed", "Not Placed"]
        assert 0.0 <= result["placement_probability"] <= 1.0
        assert 0.0 < result["decision_threshold"] < 1.0
        assert "model_version" in result
        assert "model_name" in result

    def test_validate_input_features_handles_missing_fields_gracefully(self):
        """Non-critical missing fields are imputed with defaults without crashing."""
        partial_input = {
            "ssc_p": 75.0,
            "hsc_p": 72.0,
            "degree_p": 70.0,
        }
        validated = validate_input_features(partial_input)
        for col in ALL_FEATURES:
            assert col in validated
            assert validated[col] is not None

    def test_validate_input_features_rejects_out_of_bounds(self):
        """Numerical percentage greater than 100 or less than 0 raises ValueError."""
        with pytest.raises(ValueError, match="outside valid academic range"):
            validate_input_features({"ssc_p": 150.0})

        with pytest.raises(ValueError, match="outside valid academic range"):
            validate_input_features({"degree_p": -5.0})

    def test_unseen_categorical_value_does_not_crash_pipeline(self):
        """An unseen category at inference time is gracefully handled by OneHotEncoder."""
        student_input = {
            "gender": "M",
            "ssc_p": 75.0,
            "ssc_b": "UnknownForeignBoard",  # Unseen category
            "hsc_p": 72.0,
            "hsc_b": "UnknownForeignBoard",
            "hsc_s": "Science",
            "degree_p": 70.0,
            "degree_t": "Others",
            "workex": "No",
            "etest_p": 68.0,
            "specialisation": "Mkt&Fin",
            "mba_p": 65.0,
        }
        result = predict_placement(student_input)
        assert result["predicted_outcome"] in ["Placed", "Not Placed"]
        assert 0.0 <= result["placement_probability"] <= 1.0
