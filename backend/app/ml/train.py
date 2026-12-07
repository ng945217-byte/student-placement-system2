"""
train.py
========
Machine Learning Model Training, Comparison, Evaluation & Registry Pipeline
for the Student Placement Prediction System.

PURPOSE:
  1. Validates input dataset with SHA-256 fingerprinting and quality diagnostics.
  2. Splits into stratified train-validation (80%) and held-out test (20%) sets.
  3. Trains and cross-validates candidate models:
       - Logistic Regression (Baseline)
       - Decision Tree
       - Random Forest
       - XGBoost Classifier
       - Support Vector Classifier (RBF)
  4. Prevents data leakage by fitting transformers (StandardScaler, OneHotEncoder)
     strictly on training data folds.
  5. Computes multi-dimensional performance:
       Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC, Confusion Matrix, Brier score.
  6. Calibrates decision threshold on validation set.
  7. Selects champion model based on validation F1-score (never training accuracy).
  8. Refits champion on full training data, evaluates on held-out test set ONCE.
  9. Serializes versioned production artifacts (*.joblib, meta_*.json, active_model.json).
 10. Persists candidate and winner metrics to database `model_versions` registry.
"""

import argparse
import json
import warnings
import os
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Tuple, Optional

import numpy as np
import pandas as pd
import joblib

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    brier_score_loss,
)

from app.ml.preprocess import (
    clean_dataframe,
    build_preprocessor,
    prepare_features,
    get_feature_names,
    TARGET_COLUMN,
    NUMERICAL_FEATURES,
    CATEGORICAL_FEATURES,
)
from app.ml.validate_dataset import validate_dataset, generate_data_quality_report
from app.ml.features import (
    TARGET_MAPPING,
    ALL_FEATURES,
    LEAKAGE_COLUMNS,
)

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SYNTHETIC_CSV = DATA_DIR / "synthetic" / "synthetic_placement_data.csv"
REAL_CSV = DATA_DIR / "raw" / "Placement_Data_Full_Class.csv"
MODELS_DIR = PROJECT_ROOT / "models" / "production"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Hyperparameters & Candidate Model Factory
# ---------------------------------------------------------------------------
def get_candidate_models(random_seed: int = 42) -> Dict[str, Any]:
    """Returns candidate classifiers configured with deterministic random seeds."""
    return {
        "LogisticRegression": LogisticRegression(
            max_iter=1000,
            C=1.0,
            penalty="l2",
            solver="lbfgs",
            random_state=random_seed,
        ),
        "DecisionTree": DecisionTreeClassifier(
            max_depth=5,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=random_seed,
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=100,
            max_depth=8,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=random_seed,
            n_jobs=-1,
        ),
        "XGBoost": XGBClassifier(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.85,
            eval_metric="logloss",
            random_state=random_seed,
            verbosity=0,
        ),
        "SVM": SVC(
            kernel="rbf",
            C=1.0,
            probability=True,
            random_state=random_seed,
        ),
    }


# Backward compatibility dictionary
CANDIDATE_MODELS = get_candidate_models(42)


def evaluate_on_test(pipeline: Pipeline, X_test, y_test) -> dict:
    """Compute all metrics on the held-out test set."""
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]
    return compute_comprehensive_metrics(y_test, y_pred, y_proba)


def compute_comprehensive_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_proba: np.ndarray) -> Dict[str, Any]:
    """Computes all required classification, probability quality, and calibration metrics."""
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "precision_macro": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "recall_macro": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "f1_macro": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_proba)), 4),
        "brier_score": round(float(brier_score_loss(y_true, y_proba)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def find_optimal_threshold(y_true: np.ndarray, y_proba: np.ndarray) -> Tuple[float, float]:
    """
    Scans candidate decision thresholds in [0.20, 0.80] on validation probabilities
    to find the threshold that maximizes validation F1 score.
    Returns: (optimal_threshold, max_f1)
    """
    best_thresh = 0.50
    best_f1 = 0.0
    for t in np.arange(0.20, 0.85, 0.05):
        t_round = round(float(t), 2)
        preds = (y_proba >= t_round).astype(int)
        score = float(f1_score(y_true, preds, zero_division=0))
        if score > best_f1:
            best_f1 = score
            best_thresh = t_round
    return best_thresh, round(best_f1, 4)


def train_and_evaluate(
    data_path: Optional[str] = None,
    dataset_type: str = "synthetic",
    output_dir: Path = MODELS_DIR,
    test_size: float = 0.20,
    cv_folds: int = 5,
    random_seed: int = 42,
    register_in_db: bool = True,
) -> Dict[str, Any]:
    """
    Executes the complete reproducible, leakage-free training pipeline.
    """
    # 1. Determine dataset path
    if data_path:
        csv_path = Path(data_path)
    elif dataset_type.lower() == "real":
        csv_path = REAL_CSV
    else:
        csv_path = SYNTHETIC_CSV

    if not csv_path.exists():
        raise FileNotFoundError(f"Placement dataset not found at: {csv_path}")

    # Determine provenance label
    data_label = "SYNTHETIC" if "synthetic" in str(csv_path).lower() else "REAL"

    print("\n" + "=" * 70)
    print(f"PHASE 3: ML TRAINING & COMPARISON [{data_label} DATA]")
    print("=" * 70)
    print(f"Source file    : {csv_path}")
    print(f"Test split     : {int(test_size * 100)}% held-out (evaluated ONCE)")
    print(f"Cross-val folds: {cv_folds}-Fold Stratified CV on Train/Val")
    print(f"Random seed    : {random_seed} (deterministic)")

    # 2. Dataset validation & fingerprinting
    val_report = validate_dataset(str(csv_path))
    if not val_report["is_valid"]:
        raise ValueError(
            f"Dataset failed pre-training validation:\n" +
            "\n".join(val_report["errors"])
        )
    fingerprint = val_report.get("fingerprint", "unknown")
    print(f"Validation     : PASSED ({val_report['row_count']} rows, SHA-256: {fingerprint[:12]}...)")

    # 3. Load & clean
    raw_df = pd.read_csv(csv_path)
    clean_df = clean_dataframe(raw_df)
    X, y = prepare_features(clean_df)

    # 4. Stratified split: Train/Val (80%) vs Held-Out Test (20%)
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_seed,
        stratify=y,
    )

    n_train_val = len(X_train_val)
    n_test = len(X_test)
    placed_train = int(y_train_val.sum())
    unplaced_train = int((y_train_val == 0).sum())
    placed_test = int(y_test.sum())
    unplaced_test = int((y_test == 0).sum())

    print(f"\nSplit Distribution:")
    print(f"  Train/Val set: {n_train_val} rows (Placed: {placed_train}, Not Placed: {unplaced_train})")
    print(f"  Held-out Test: {n_test} rows (Placed: {placed_test}, Not Placed: {unplaced_test})")

    # 5. Stratified Cross-Validation on Train/Val
    candidate_models = get_candidate_models(random_seed=random_seed)
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_seed)

    model_evaluations: Dict[str, Any] = {}

    print("\n" + "-" * 75)
    print(f"{'Algorithm':<20} | {'CV F1 (mean±std)':<18} | {'CV ROC-AUC':<11} | {'CV Accuracy':<11}")
    print("-" * 75)

    for name, estimator in candidate_models.items():
        # Stratified out-of-fold cross validation
        oof_probas = np.zeros(n_train_val)
        oof_preds = np.zeros(n_train_val)
        fold_f1s = []
        fold_aucs = []
        fold_accs = []
        train_f1s = []

        for train_idx, val_idx in cv.split(X_train_val, y_train_val):
            X_tr, X_val = X_train_val.iloc[train_idx], X_train_val.iloc[val_idx]
            y_tr, y_val = y_train_val.iloc[train_idx], y_train_val.iloc[val_idx]

            # Build pipeline: preprocessor is FITTED ON TRAINING FOLD ONLY (no leakage!)
            pipe = Pipeline([
                ("preprocessor", build_preprocessor()),
                ("model", estimator),
            ])
            pipe.fit(X_tr, y_tr)

            val_proba = pipe.predict_proba(X_val)[:, 1]
            val_pred = (val_proba >= 0.50).astype(int)

            oof_probas[val_idx] = val_proba
            oof_preds[val_idx] = val_pred

            fold_f1s.append(f1_score(y_val, val_pred, zero_division=0))
            fold_aucs.append(roc_auc_score(y_val, val_proba))
            fold_accs.append(accuracy_score(y_val, val_pred))

            # Train fold score (to monitor generalization gap)
            tr_pred = pipe.predict(X_tr)
            train_f1s.append(f1_score(y_tr, tr_pred, zero_division=0))

        # Out-of-fold validation metrics
        val_metrics = compute_comprehensive_metrics(y_train_val.values, oof_preds, oof_probas)
        val_metrics["cv_f1_mean"] = round(float(np.mean(fold_f1s)), 4)
        val_metrics["cv_f1_std"] = round(float(np.std(fold_f1s)), 4)
        val_metrics["cv_roc_auc_mean"] = round(float(np.mean(fold_aucs)), 4)
        val_metrics["cv_accuracy_mean"] = round(float(np.mean(fold_accs)), 4)
        val_metrics["train_f1_mean"] = round(float(np.mean(train_f1s)), 4)

        # Threshold calibration on validation set
        opt_thresh, opt_thresh_f1 = find_optimal_threshold(y_train_val.values, oof_probas)
        val_metrics["optimal_threshold"] = opt_thresh
        val_metrics["optimal_threshold_f1"] = opt_thresh_f1

        model_evaluations[name] = {
            "validation_metrics": val_metrics,
            "estimator": estimator,
        }

        print(
            f"{name:<20} | "
            f"{val_metrics['cv_f1_mean']:.4f} ± {val_metrics['cv_f1_std']:.4f}  | "
            f"{val_metrics['cv_roc_auc_mean']:>11.4f} | "
            f"{val_metrics['cv_accuracy_mean']:>11.4f}"
        )

    # 6. Select Champion Model based on Validation F1 (never training accuracy)
    champion_name = max(
        model_evaluations,
        key=lambda k: model_evaluations[k]["validation_metrics"]["cv_f1_mean"],
    )
    champion_val_f1 = model_evaluations[champion_name]["validation_metrics"]["cv_f1_mean"]
    optimal_threshold = model_evaluations[champion_name]["validation_metrics"]["optimal_threshold"]

    print("\n" + "=" * 70)
    print(f"CHAMPION MODEL SELECTED: {champion_name}")
    print(f"  Selection Criterion: Validation F1 = {champion_val_f1:.4f}")
    print(f"  Optimal Threshold  : {optimal_threshold} (Default: 0.50)")
    print("=" * 70)

    # 7. Fit Champion on ALL Train/Val data and evaluate on Held-Out Test set ONCE
    champion_pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("model", candidate_models[champion_name]),
    ])
    champion_pipeline.fit(X_train_val, y_train_val)

    # Train set final metrics
    train_pred = champion_pipeline.predict(X_train_val)
    train_proba = champion_pipeline.predict_proba(X_train_val)[:, 1]
    train_metrics = compute_comprehensive_metrics(y_train_val.values, train_pred, train_proba)

    # Test set metrics (held-out)
    test_proba = champion_pipeline.predict_proba(X_test)[:, 1]
    test_pred_default = (test_proba >= 0.50).astype(int)
    test_pred_optimal = (test_proba >= optimal_threshold).astype(int)

    test_metrics = compute_comprehensive_metrics(y_test.values, test_pred_default, test_proba)
    test_metrics["f1_at_optimal_threshold"] = round(float(f1_score(y_test.values, test_pred_optimal, zero_division=0)), 4)
    test_metrics["decision_threshold"] = optimal_threshold

    print("\nHELD-OUT TEST SET EVALUATION (Evaluated exactly ONCE):")
    print(f"  Accuracy (Default 0.50)    : {test_metrics['accuracy']:.4f}")
    print(f"  Precision (Binary)         : {test_metrics['precision']:.4f}")
    print(f"  Recall (Binary)            : {test_metrics['recall']:.4f}")
    print(f"  F1-Score (Default 0.50)    : {test_metrics['f1_score']:.4f}")
    print(f"  F1-Score (Tuned {optimal_threshold}) : {test_metrics['f1_at_optimal_threshold']:.4f}")
    print(f"  ROC-AUC Score              : {test_metrics['roc_auc']:.4f}")
    print(f"  PR-AUC (Average Precision) : {test_metrics['pr_auc']:.4f}")
    print(f"  Brier Calibration Score    : {test_metrics['brier_score']:.4f} (lower is better calibrated)")
    print(f"  Confusion Matrix [[TN,FP],[FN,TP]]: {test_metrics['confusion_matrix']}")

    # 8. Feature Names and SHAP background representation
    preprocessor = champion_pipeline.named_steps["preprocessor"]
    feature_names = get_feature_names(preprocessor)
    X_train_val_trans = preprocessor.transform(X_train_val)

    import shap
    bg_sample_size = min(50, X_train_val_trans.shape[0])
    shap_background = shap.sample(X_train_val_trans, bg_sample_size)

    # 9. Serialize Model Artifacts
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    version_tag = f"{champion_name}_v{timestamp}_{data_label}"
    artifact_path = output_dir / f"pipeline_{version_tag}.joblib"
    meta_path = output_dir / f"meta_{version_tag}.json"

    metadata = {
        "pipeline_name": version_tag,
        "model_name": champion_name,
        "model_version": version_tag,
        "algorithm": candidate_models[champion_name].__class__.__name__,
        "data_label": data_label,
        "data_source": data_label,
        "dataset_path": str(csv_path),
        "dataset_fingerprint": fingerprint,
        "dataset_rows": len(raw_df),
        "trained_at": timestamp,
        "train_rows": n_train_val,
        "test_rows": n_test,
        "cv_folds": cv_folds,
        "feature_names": feature_names,
        "raw_features": ALL_FEATURES,
        "decision_threshold": optimal_threshold,
        "brier_score": test_metrics["brier_score"],
        "train_metrics": train_metrics,
        "validation_metrics": model_evaluations[champion_name]["validation_metrics"],
        "test_metrics": test_metrics,
        "all_candidate_evaluations": {
            k: v["validation_metrics"] for k, v in model_evaluations.items()
        },
        "dependency_versions": {
            "scikit-learn": joblib.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
    }

    joblib.dump(
        {
            "pipeline": champion_pipeline,
            "meta": metadata,
            "feature_names": feature_names,
            "shap_background": shap_background,
            "decision_threshold": optimal_threshold,
        },
        artifact_path,
    )

    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # Update active_model.json
    active_path = output_dir / "active_model.json"
    active_path.write_text(
        json.dumps({
            "active_pipeline": version_tag,
            "active_model_name": champion_name,
            "active_model_path": str(artifact_path.resolve()),
            "updated_at": timestamp,
        }, indent=2),
        encoding="utf-8",
    )

    print(f"\n[SAVED] Pipeline artifact: {artifact_path}")
    print(f"[SAVED] Metadata artifact: {meta_path}")
    print(f"[ACTIVE] Pointer updated : {active_path}")

    # 10. Persist Model Registry into Database
    if register_in_db:
        try:
            from app.database import SessionLocal
            from app.models.model_version import ModelVersion
            db = SessionLocal()

            # Deactivate previous models
            db.query(ModelVersion).filter(ModelVersion.is_active == True).update({"is_active": False})

            # Record each candidate model
            for name, eval_info in model_evaluations.items():
                vm = eval_info["validation_metrics"]
                is_champ = (name == champion_name)
                v_tag = version_tag if is_champ else f"{name}_v{timestamp}_{data_label}"

                record = ModelVersion(
                    model_name=name,
                    version=v_tag,
                    algorithm=candidate_models[name].__class__.__name__,
                    data_source=data_label,
                    dataset_rows=len(raw_df),
                    dataset_fingerprint=fingerprint,
                    accuracy=test_metrics["accuracy"] if is_champ else vm["cv_accuracy_mean"],
                    precision=test_metrics["precision"] if is_champ else vm["precision"],
                    recall=test_metrics["recall"] if is_champ else vm["recall"],
                    f1_score=test_metrics["f1_score"] if is_champ else vm["cv_f1_mean"],
                    roc_auc=test_metrics["roc_auc"] if is_champ else vm["cv_roc_auc_mean"],
                    brier_score=test_metrics["brier_score"] if is_champ else vm["brier_score"],
                    decision_threshold=optimal_threshold if is_champ else 0.50,
                    train_metrics_json=json.dumps(train_metrics if is_champ else {}),
                    val_metrics_json=json.dumps(vm),
                    test_metrics_json=json.dumps(test_metrics if is_champ else {}),
                    feature_names_json=json.dumps(feature_names),
                    is_active=is_champ,
                    artifact_path=str(artifact_path) if is_champ else None,
                )
                db.add(record)
            db.commit()
            db.close()
            print(f"[DATABASE] Stored {len(candidate_models)} model records into 'model_versions' table.")
        except Exception as e:
            print(f"[DATABASE WARNING] Could not persist to database: {e}")

    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reproducible ML Training & Comparison Pipeline")
    parser.add_argument("--data-path", type=str, default=None, help="Custom path to CSV dataset")
    parser.add_argument("--dataset", choices=["real", "synthetic"], default="real", help="Dataset type fallback")
    parser.add_argument("--test-size", type=float, default=0.20, help="Held-out test set fraction (default: 0.20)")
    parser.add_argument("--cv-folds", type=int, default=5, help="Number of Stratified CV folds (default: 5)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument("--no-db", action="store_true", help="Skip database registry insertion")

    args = parser.parse_args()

    train_and_evaluate(
        data_path=args.data_path,
        dataset_type=args.dataset,
        test_size=args.test_size,
        cv_folds=args.cv_folds,
        random_seed=args.seed,
        register_in_db=not args.no_db,
    )
