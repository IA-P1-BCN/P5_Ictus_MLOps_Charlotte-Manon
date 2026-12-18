# Design

## Context

See proposal.md. The package contract is `docs/tech.md` section 2 (input signature, 3-column output, metadata,
registry). Project decisions are in `docs/DECISIONS.md`. Code: `back/src/ictus/packaging.py`; diagram:
`docs/diagrams/packaging.md`.

## Goals / Non-Goals

**Goals:**
- One `mlflow.pyfunc` package: raw patient fields in, `probability`, `label`, `threshold` out.
- The preprocessor, the model and the threshold travel together, so the app cannot rebuild the preprocessing
  differently from training (train/serve skew).
- Loadable by `runs:/<run_id>/model_package` once logged with `tracking.log_run`.

**Non-Goals:**
- Keras inside the package (follow-up once T19 trains it; see "model_kind").
- Range checks on the fields (the API does it) and the registry (T21).
- Reading the run id from the package (the API reads it from the registry).

## Decisions

- **Preprocessor and model stay two separate joblib files**, not one sklearn `Pipeline`. A Keras network does not
  fit in a `Pipeline`, so the same package shape serves the baseline now and Keras later.
- **`config.json` carries `model_kind` (`"sklearn"`)** next to `threshold`, `model_version` and `columns`. Swapping
  in Keras or ONNX changes `load_context`/`predict`, not the callers. The TensorFlow vs ONNX choice (687 MB RAM vs
  512 MB on small Render plans) is deferred and must be settled with Manon before T33.
- **Signature taken from `docs/tech.md`**: `double` for age, glucose and bmi, `long` for hypertension and
  heart_disease, `string` for the rest, built from `NUMERIC`, `BINARY`, `RAW_FIELDS` of `preprocessing.py`
  (no second list to keep in step). MLflow rejects a missing column or a wrong type and drops extra columns.
- **The threshold is stored in the package** (config + metadata) and `save_package` refuses a value outside
  0 to 1 or `nan` (Codex review): `probability >= nan` is always false, so every patient would silently be 0.
- **The run id is not stored in the package** (it does not exist when the package is built); the API reads it from
  the registry.
- **`float(threshold)` before writing**: a numpy float cannot be written in the `MLmodel` yaml (found by a test).

## Risks / Trade-offs

- joblib stores classes by reference, so `ictus` must be importable where the package is loaded and the code
  version must match the training code. Mitigation: the `back` image has the code; MLflow records the pinned
  dependencies (uv.lock); a package saved before a preprocessing change is not reloaded with the new code.
- `predict` calls `predict_proba` (scikit-learn way). Mitigation: `model_kind` marks where Keras plugs in.
- Types only are checked here. Mitigation: the API validates values and ranges (422).
