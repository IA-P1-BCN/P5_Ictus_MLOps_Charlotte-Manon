# Technical contracts

The three interfaces both of us build against (task T09, issue #24):

1. [Split and preprocessing](#1-split-and-preprocessing-contract): what every model is trained on.
2. [Model package](#2-model-package-contract): what training hands to the API.
3. [API](#3-api-contract): what the API offers to its clients (Streamlit now, React later).

Decisions behind them are in [`DECISIONS.md`](DECISIONS.md) §4 and §4b. A change to a
contract goes through a pull request that both of us approve.

The model classifies a patient profile (did a patient like this have a stroke in the dataset).
It does not predict a proven future risk. Never send real patient data.

## Raw patient fields

The same ten fields, with the dataset's column names (case-sensitive), are the input of the
preprocessor, of the model package and of `POST /predict`.

| Field | Type | Allowed values |
|---|---|---|
| `gender` | string | `Female`, `Male`, `non-binary` |
| `age` | number | 0 to 120 |
| `hypertension` | integer | `0`, `1` |
| `heart_disease` | integer | `0`, `1` |
| `ever_married` | string | `Yes`, `No` |
| `work_type` | string | `Private`, `Self-employed`, `Govt_job`, `children`, `Never_worked` |
| `Residence_type` | string | `Urban`, `Rural` |
| `avg_glucose_level` | number | greater than 0, at most 500 (mg/dL) |
| `bmi` | number or null | greater than 0, at most 100; null or absent when unknown |
| `smoking_status` | string | `formerly smoked`, `never smoked`, `smokes`, `Unknown` |

The upper limits on `avg_glucose_level` and `bmi` are generous sanity limits against typing errors, not
clinical ones; every value in the dataset is inside them.

`bmi_missing` and `high_glucose` are not input fields: the preprocessor computes them.

## 1. Split and preprocessing contract

### Split files

`uv run python -m ictus.split` (from `back/`) writes the files to `data/splits/` (git-ignored).
`ictus.split.load_split()` reads them. Seed 42, stratified on `stroke`, same rows on every run.

| File | Rows | Strokes | Use |
|---|---|---|---|
| `train.csv` | 3,065 | 149 | fit everything, cross-validation |
| `val.csv` | 1,022 | 50 | choose the model and the threshold |
| `test.csv` | 1,022 | 50 | looked at once, for the final model |
| `set_aside.csv` | 1 | 0 | the `gender = Other` row, to test the serving path |

Each file keeps the 12 raw columns: `id`, the ten fields above and `stroke`. A missing `bmi`
stays missing.

### Preprocessor

```python
# ictus/preprocessing.py
build_preprocessor(bmi_imputer: Literal["median", "knn"] = "median", bmi_flag: bool = True)
```

- Returns an **unfitted** scikit-learn transformer. It is fitted on train only, or on the training
  folds inside cross-validation.
- Input: a DataFrame with the ten raw fields, found by name. Their order does not matter and extra
  columns (`id`, `stroke`) are ignored. A missing column raises an error that names it.
- The same preprocessor, saved with joblib, is used by the baselines, the neural network and
  the API.

Rules:

| Step | Rule |
|---|---|
| Missing `bmi` | median of train, or KNN (5 neighbours; the distance uses scaled `age` and `avg_glucose_level`, `hypertension`, `heart_disease` and `high_glucose`; not the one-hot columns, the target or `bmi_missing`). Median with the flag is the default, confirmed by T39 (#73) |
| `bmi_missing` | 1 when `bmi` was missing, else 0; the column exists only when `bmi_flag` is true |
| `high_glucose` | 1 when `avg_glucose_level` >= 126, computed before scaling |
| `work_type` | `Never_worked` has no column of its own: all four `work_type` columns are 0, at any age |
| `smoking_status` | `Unknown` stays its own category |
| Unseen category | all zeros for that variable, no error (`non-binary` and `Other` both end up here) |
| Scaling | `age`, `avg_glucose_level` and `bmi` are standardised; 0/1 columns are not |

Output columns, in this order (21, or 20 without `bmi_missing`), as returned by
`get_feature_names_out()`:

```text
age, avg_glucose_level, bmi,
hypertension, heart_disease,
bmi_missing, high_glucose,
gender_Female, gender_Male,
ever_married_No, ever_married_Yes,
work_type_Govt_job, work_type_Private, work_type_Self-employed, work_type_children,
Residence_type_Rural, Residence_type_Urban,
smoking_status_Unknown, smoking_status_formerly smoked,
smoking_status_never smoked, smoking_status_smokes
```

## 2. Model package contract

One `mlflow.pyfunc` model holding the model, the fitted preprocessor and `config.json`. The caller
passes raw fields and does no preprocessing.

The model is a scikit-learn estimator (`model.joblib`, `model_kind` `sklearn` in `config.json`) or a
Keras network (`model.keras`, native format, `model_kind` `keras`). Any other `model_kind` is refused
when the package is loaded. The inputs and outputs below are the same for both.

```python
model = mlflow.pyfunc.load_model(model_uri)   # MLFLOW_MODEL_URI, e.g. models:/ictus/1
result = model.predict(patients)            # patients: DataFrame, one row per patient
version = model.metadata.metadata["model_version"]
threshold = model.metadata.metadata["threshold"]
```

### Input signature

All ten columns are required. `bmi` may hold NaN.

| Column | MLflow type |
|---|---|
| `gender`, `ever_married`, `work_type`, `Residence_type`, `smoking_status` | `string` |
| `age`, `avg_glucose_level`, `bmi` | `double` |
| `hypertension`, `heart_disease` | `long` |

- MLflow does not convert `long` to `double`: send `age`, `avg_glucose_level` and `bmi` as floats
  (`67.0`, not `67`). An unknown `bmi` is NaN or `None`.
- A missing column or a wrong type raises an error that names the field.
- Extra columns are dropped by MLflow and never reach the model.
- The package checks types, not allowed values or ranges. The API does that.

### Output

A DataFrame with one row per input row, in the same order.

| Column | Type | Meaning |
|---|---|---|
| `probability` | double, 0 to 1 | model score for the positive class |
| `label` | long, `0` or `1` | `1` when `probability` >= `threshold` |
| `threshold` | double, 0 to 1 | threshold chosen on validation, stored in the package |

### Version

The package is saved with `metadata={"model_version": <string>, "threshold": <float>}`, taken from
`config.json`. A retrained model gets a new `model_version`.
`save_package` refuses a threshold outside 0 to 1 (or `nan`) with a `ValueError`.

### Registry and run id

The package of the chosen run (`runs:/<run_id>/model_package`) is registered in the MLflow model
registry as `ictus`. The API loads the registry version named in `MLFLOW_MODEL_URI`.

The run id is not stored in the package (it does not exist yet when the package is built), and
`model.metadata.run_id` is empty. The API reads it from the registry:
`MlflowClient().get_model_version("ictus", version).run_id`.

## 3. API contract

Local base URL `http://localhost:8000`, interactive documentation at `/docs`. JSON only. Browser
origins allowed by CORS are listed in `CORS_ORIGINS`.

| Endpoint | Answers |
|---|---|
| `GET /health` | `{"status": "ok", "model_loaded": true}`; still 200 when the model cannot be loaded, with `false` |
| `GET /model-info` | `{"version": string, "run_id": string, "threshold": number, "fields": [string]}` |
| `POST /predict` | one prediction, see below |

### `POST /predict`

Request body: one object with the raw patient fields. All are required except `bmi`. Any other
field, including `bmi_missing` and `high_glucose`, is rejected with 422.

```json
{
  "gender": "non-binary",
  "age": 67,
  "hypertension": 0,
  "heart_disease": 1,
  "ever_married": "Yes",
  "work_type": "Private",
  "Residence_type": "Urban",
  "avg_glucose_level": 228.69,
  "bmi": null,
  "smoking_status": "formerly smoked"
}
```

`age`, `avg_glucose_level` and `bmi` may be sent as integers or decimals. The API converts them to
float before calling the model package, which refuses integers (section 2).

In the request, a null or omitted `bmi` is valid: the API passes it to the model package as an empty value (NaN) in the `bmi` column, which the preprocessor fills (median, as T39 (#73) decided).

Response, 200:

```json
{"probability": 0.31, "label": 1, "threshold": 0.3, "model_version": "logreg-1"}
```

The values above only show the format. `label` 1 means "classified as higher risk".

### Errors

| Status | When | Body |
|---|---|---|
| 422 | missing field, unknown field, wrong type, value outside the allowed ones | see below |
| 404 | unknown route | `{"detail": "Not Found"}` |
| 405 | wrong method | `{"detail": "Method Not Allowed"}` |
| 500 | the model package fails on a valid request; the cause is logged, not returned | `{"detail": "Prediction failed"}` |
| 503 | `/predict` or `/model-info` while no model is loaded | `{"detail": "Model not available"}` |

The API never returns a made-up prediction when the model fails.

A 422 uses FastAPI's format; `loc` names the field:

```json
{
  "detail": [
    {
      "type": "extra_forbidden",
      "loc": ["body", "bmi_missing"],
      "msg": "Extra inputs are not permitted",
      "input": 1
    }
  ]
}
```

### Not yet in the code

`back/api/` is still the T26 skeleton with a dummy model. T27 (#42) brings it to this contract:

- `gender` accepts `non-binary` instead of `Other`;
- unknown fields are rejected (today they are silently ignored);
- `avg_glucose_level` and `bmi` have their upper limits;
- the three numbers are converted to float before the model is called;
- `/model-info` returns `run_id`;
- the 500 and 503 answers exist.
