# Student Placement Prediction System — Dataset & Feature Documentation

## 1. Dataset Provenance & Overview

The machine learning subsystem utilizes two structured datasets for model development, benchmarking, and pipeline verification:

| Dataset Identifier | Origin / Source | Scope | Sample Size | Class Balance (`Placed` / `Not Placed`) | Usage Purpose |
|---|---|---|---|---|---|
| **Real Benchmark Dataset** | Kaggle Campus Recruitment Dataset (`Placement_Data_Full_Class.csv`) | Historical undergraduate & MBA recruitment cohort records | 60–215 verified records | 68.3% Placed / 31.7% Not Placed | Ground-truth model training, hyperparameter tuning & evaluation |
| **Synthetic Verification Dataset** | Programmatic Generator (`synthetic_placement_data.csv`) | Simulated recruitment parameters matching empirical distributions | 215 generated records | 68.4% Placed / 31.6% Not Placed | CI/CD testing, pipeline validation, and demo preview |

> [!IMPORTANT]
> **Predictive Scope & Non-Guarantee Statement**:
> The models trained on these datasets predict statistical historical recruitment patterns based on past academic and internship features. **A model prediction is a probability estimate, not a guarantee of an individual student's future employment or placement outcome.**

---

## 2. Target Variable Specification

- **Target Column**: `status`
- **Type**: Binary Categorical / Supervised Classification
- **Encodings**:
  - `Placed` $\rightarrow 1$: The student received at least one verified campus recruitment job offer during the recruitment cycle.
  - `Not Placed` $\rightarrow 0$: The student was eligible and participated in recruitment drives but received zero verified offers.
- **Exclusion Policy**: Records with missing or unverified placement status are strictly excluded from training and validation to prevent label contamination.

---

## 3. Input Feature Schema & Mapping

Every feature passed to the model represents information strictly known **prior to the campus placement decision**:

| Feature Name | Type | Permitted Domain / Range | Description | Preprocessing Transformation |
|---|---|---|---|---|
| `ssc_p` | Float | `[0.0, 100.0]` | Secondary School Certificate (10th Standard) percentage | Median Imputation + `StandardScaler` |
| `ssc_b` | Categorical | `["Central", "Others"]` | 10th Standard education examination board | Mode Imputation + `OneHotEncoder` |
| `hsc_p` | Float | `[0.0, 100.0]` | Higher Secondary Certificate (12th Standard) percentage | Median Imputation + `StandardScaler` |
| `hsc_b` | Categorical | `["Central", "Others"]` | 12th Standard education examination board | Mode Imputation + `OneHotEncoder` |
| `hsc_s` | Categorical | `["Commerce", "Science", "Arts"]` | Specialization stream during 12th Standard | Mode Imputation + `OneHotEncoder` |
| `degree_p` | Float | `[0.0, 100.0]` | Undergraduate degree aggregate score / converted CGPA | Median Imputation + `StandardScaler` |
| `degree_t` | Categorical | `["Sci&Tech", "Comm&Mgmt", "Others"]` | Undergraduate field of degree | Mode Imputation + `OneHotEncoder` |
| `workex` | Categorical | `["Yes", "No"]` | Relevant internship experience or industrial training | Mode Imputation + `OneHotEncoder` |
| `etest_p` | Float | `[0.0, 100.0]` | Standardized institutional employability & aptitude test score | Median Imputation + `StandardScaler` |
| `specialisation` | Categorical | `["Mkt&HR", "Mkt&Fin"]` | Major academic concentration / career track | Mode Imputation + `OneHotEncoder` |
| `mba_p` | Float | `[0.0, 100.0]` | Postgraduate aggregate or normalized communication score | Median Imputation + `StandardScaler` |
| `gender` | Categorical | `["M", "F"]` | Demographic category (monitored for fairness diagnostics) | Mode Imputation + `OneHotEncoder` |

### Raw Student Profile $\rightarrow$ Model Input Mapping:
- **`current_cgpa`**: If `degree_p` is not directly recorded, CGPA is mapped via $\text{degree\_p} = \min(100.0, \max(0.0, \text{CGPA} \times 9.5))$.
- **`active_backlogs`**: Students with standing backlogs have their effective academic eligibility flagged; clean backlog history aligns with standard degree completion.
- **`internships_count`**: Mapped to `workex = "Yes"` if count $\ge 1$, else `"No"`.
- **`aptitude_score`**: Directly mapped to `etest_p`.
- **`communication_rating`**: Normalized to percentage scale ($\text{Rating} \times 10$) as an input to `mba_p`.

---

## 4. Target Leakage Prevention & Excluded Fields

To ensure absolute integrity and prevent data leakage, the following fields are **strictly excluded from all training and feature extraction**:

1. **`salary`**: Annual compensation package (LPA). In placement datasets, salary is populated ONLY for placed candidates and is `NaN` for unplaced students. Retaining salary causes 100% artificial target leakage.
2. **`company` / `role_title` / `offer_date`**: Post-recruitment verification attributes available only after a job offer is extended.
3. **`sl_no` / `id` / `user_id` / `roll_number`**: Direct database primary keys and student identifiers that carry zero generalizable predictive signal.
4. **Hobbies & Non-Academic Interests**: Kept for student profile display and guidance, but excluded from predictive employability weights to prevent arbitrary bias.

---

## 5. Preprocessing & Leakage-Free Workflow

```mermaid
flowchart TD
    Raw["Raw Dataset (CSV)"] --> Clean["Data Validation & Deduplication\n(Drop sl_no, salary, target NaNs)"]
    Clean --> Split["Stratified Split (80% Train/Val / 20% Held-Out Test)"]
    Split --> TrainFold["Train/Val Set (Folds)"]
    Split --> TestSet["Held-Out Test Set (Unseen)"]
    TrainFold --> FitPipe["Fit ColumnTransformer\n(SimpleImputer + StandardScaler + OneHotEncoder)"]
    FitPipe --> TrainModels["Train 5 Candidate Classifiers\n(LogisticRegression, DecisionTree, RandomForest, XGBoost, SVM)"]
    TrainModels --> CV["5-Fold Stratified Cross-Validation & Threshold Tuning"]
    CV --> Champion["Select Champion by Validation F1-Score"]
    Champion --> FinalEval["Evaluate Champion ONCE on Held-Out Test Set"]
    FinalEval --> Artifacts["Serialize Artifacts (.joblib, meta.json, DB Registry)"]
```

1. **Fitting Isolation**: All transformers (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) are fitted **strictly inside the Scikit-Learn Pipeline on training folds**. No test set statistics leak into training.
2. **Unseen Categories**: Categorical encoders use `handle_unknown="ignore"` to safely generate zero vectors for rare categories at inference time without crashing.

---

## 6. Model Comparison & Evaluation Standards

1. **Model Selection Metric**: Candidate models are selected based on **Validation F1-score**, not raw training accuracy, because placement datasets exhibit moderate class imbalance (~68% placed).
2. **Probability Quality & Calibration**:
   - Calibrated probability estimates $P(\text{Placed}=1)$ are verified against true outcomes.
   - **Brier Score** ($\frac{1}{N}\sum (y_i - p_i)^2$) is computed for every model, where values close to 0 indicate superior probability calibration.
3. **Threshold Optimization**: Out-of-fold validation probabilities are analyzed across thresholds $\tau \in [0.20, 0.80]$ to maximize F1, and stored in the artifact metadata.
4. **Generalization Gap Monitoring**: Training F1 is compared to validation and test F1 to detect and penalize overfitting.

---

## 7. Known Dataset Limitations

1. **Sample Size**: The benchmark dataset contains 60–215 student rows. While sufficient for baseline linear, tree, and kernel models, results should be interpreted as proof of concept rather than nationwide demographic models.
2. **Historical Context**: The data reflects specific institutional placement cycles; changes in macroeconomic hiring conditions or new academic curricula require retraining with current cohort records.
3. **Class Imbalance**: Approximately 68% of candidates are placed. Models that naively predict all students are placed would achieve 68% accuracy; hence precision, recall, and F1 must always be reported.
