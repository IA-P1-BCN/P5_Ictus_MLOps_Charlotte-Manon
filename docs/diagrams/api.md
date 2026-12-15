# api/main.py and api/schemas.py: what are these files for?

**In one sentence:** they are the front door of the model. A client (the Streamlit form, later a React page) sends one
patient as JSON, the API checks it, hands it to the model package that MLflow registered, and sends back the
probability, the label and the threshold. Each valid call is also written to the database (T32).

Files: `back/api/main.py` (the routes, the loading of the model, the saving of each prediction) and `back/api/schemas.py` (what a request and a
response look like) · Tests: `back/tests/test_api.py` · Contract: `docs/tech.md` section 3.

**How to read the boxes:** normal text explains, text in `code` names the function, class or setting that is called.

**Colour legend (same as `preprocessing.md`)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (input, output) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something that comes from **training** (the model package) |
| 🟥 Red | an error or a stop |

---

## 1. Overview: the API does not think, it carries

The API contains **no model code and no preprocessing code**. It only validates, converts and forwards. This is on
purpose: a second copy of the preprocessing in the app is the classic train/serve skew bug.

```mermaid
flowchart LR
    REQ["🧑 Client<br/><br/>POST /predict<br/>10 raw patient fields (JSON)"]
    VAL["① PatientInput (schemas.py)<br/><br/>checks types, ranges and allowed values<br/>unknown field = refused"]
    CONV["② predict() in main.py<br/><br/>numbers to float<br/>null bmi to NaN"]
    PKG["③ the model package<br/>(MLflow pyfunc)<br/><br/>preprocessing + model + threshold<br/>exactly what MLflow registered"]
    RES["④ PredictionResponse<br/><br/>probability, label,<br/>threshold, model_version"]
    DB[("⑤ table predictions (PostgreSQL)<br/><br/>one row per valid call<br/>a failure is logged, never shown")]

    REQ --> VAL --> CONV --> PKG --> RES
    RES -. "also written" .-> DB

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef learned fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#581c87
    class REQ,RES,DB data
    class CONV step
    class VAL check
    class PKG learned
```

---

## 2. The model is loaded once, at startup (`lifespan`)

Loading a model from MLflow takes seconds; doing it on every request would be slow. So it is loaded **one time**, when
the API starts, and kept in memory (`app.state.model`).

```mermaid
flowchart TD
    START["🚀 The API starts"]
    URI{"MLFLOW_MODEL_URI<br/>is set?"}
    LOAD["mlflow.pyfunc.load_model(uri)<br/><br/>e.g. models:/ictus/1"]
    OK{"loaded<br/>without error?"}
    RUN["read the run id of the registered version<br/>MlflowClient().get_model_version(name, version).run_id"]
    READY["✅ model in memory<br/>/health: model_loaded = true"]
    NONE["⚠️ no model in memory<br/>/health: model_loaded = false<br/>/predict and /model-info: 503<br/>the cause is written in the logs"]

    START --> URI
    URI -- yes --> LOAD --> OK
    URI -- no --> NONE
    OK -- yes --> RUN --> READY
    OK -- no --> NONE

    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef learned fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#581c87
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class START,LOAD,RUN step
    class URI,OK check
    class READY learned
    class NONE err
```

**Why the API still starts without a model:** a container that crashes in a loop is harder to diagnose than one that
says "no model" on `/health`. And the model can be swapped later (T21) by changing only `MLFLOW_MODEL_URI`, without
touching the code.

---

## 3. The three routes

| Route | What it answers | When there is no model |
|---|---|---|
| `GET /health` | `{"status": "ok", "model_loaded": true/false}` | still **200** (the API is alive) |
| `GET /model-info` | `version`, `run_id`, `threshold`, `fields` | **503** `{"detail": "Model not available"}` |
| `POST /predict` | `probability`, `label`, `threshold`, `model_version` | **503** `{"detail": "Model not available"}` |

---

## 4. What happens to one request (`POST /predict`)

```mermaid
flowchart TD
    IN["JSON body"]
    Q1{"valid PatientInput?"}
    E422["❌ 422<br/>names the wrong field.<br/>For a category, lists the allowed values"]
    Q2{"a model<br/>is loaded?"}
    E503["❌ 503 Model not available"]
    CONV["numbers to float, null bmi to NaN"]
    CALL["model.predict(one-row table)"]
    Q3{"did the package<br/>raise an error?"}
    E500["❌ 500 Prediction failed<br/>generic message to the client<br/>the real cause goes to the logs only"]
    SAVE["save one row in predictions<br/>(session_factory)"]
    Q4{"did the<br/>save fail?"}
    LOG["⚠️ error written to the logs<br/>'Could not store the prediction'<br/>nothing changes for the client"]
    OUT["✅ 200<br/>probability, label, threshold, model_version"]

    IN --> Q1
    Q1 -- no --> E422
    Q1 -- yes --> Q2
    Q2 -- no --> E503
    Q2 -- yes --> CONV --> CALL --> Q3
    Q3 -- yes --> E500
    Q3 -- no --> SAVE --> Q4
    Q4 -- yes --> LOG --> OUT
    Q4 -- no --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class IN,OUT data
    class CONV,CALL,SAVE step
    class Q1,Q2,Q3,Q4 check
    class E422,E503,E500 err
    class LOG err
```

**Why a failed save does not break the answer:** the table is an audit trail, not part of the prediction. If the
database is down, or `DATABASE_URL` is missing, the client still gets its 200 and the developer reads the cause in
`docker compose logs api`. An invalid request (422), a missing model (503) and a failing package (500) store
**nothing**: the save only happens after a successful prediction.

**Why a generic 500:** the error text of a model can reveal internals (paths, library versions). The client gets
"Prediction failed"; the developer reads the real cause in `docker compose logs api`.

**Why the numbers are converted to float:** the package signature says `double` for `age`, `avg_glucose_level` and
`bmi`, and MLflow refuses an integer there (`67` instead of `67.0`). The API converts, so a client may send either.

---

## 5. The rules of `PatientInput` (`schemas.py`)

| Field | Rule | Why |
|---|---|---|
| `gender` | `Female`, `Male` or `non-binary` | `non-binary` is scored from the other variables only (`DECISIONS.md` §4b #5) |
| `age` | 0 to 120 | typing errors |
| `avg_glucose_level` | greater than 0, at most 500 | generous sanity limit, every dataset value is inside |
| `bmi` | greater than 0, at most 100, **or null / absent** | unknown BMI is allowed (T39) |
| `hypertension`, `heart_disease` | 0 or 1 | |
| categories | only the listed values (`work_type`, `ever_married`, ...) | the 422 message lists them |
| **any other field** | **refused** (`extra="forbid"`) | `bmi_missing` and `high_glucose` are computed by the preprocessor; a client must never send them |

---

## 6. The pieces of the code, in plain words

| Piece | What it does | Learned from train? |
|---|---|---|
| `Settings` | reads `CORS_ORIGINS` and `MLFLOW_MODEL_URI` from the environment | no |
| `lifespan()` | loads the model once at startup, never crashes the API | no |
| `registry_run_id()` | finds which MLflow run produced the registered version | no |
| `loaded_model()` | gives the model to a route, or answers 503 | no |
| `get_engine()` | opens the database connection once, from `DATABASE_URL` (`db/settings.py`) | no |
| `session_factory()` | gives a function that opens a database session, only when the save needs it, so a missing database cannot break the request | no |
| `Prediction` | the row written for each valid call (`db/models.py`) | no |
| `PatientInput` | the 10 raw fields and their rules | no |
| the model package | preprocessing + model + threshold | **yes** (fitted before, on train) |

---

## 7. The tests that guard each rule (`back/tests/test_api.py`)

The tests build a small package in a temporary folder: no registry and no chosen model are needed. The storage tests
replace Postgres with a temporary SQLite file (`session_factory` is overridden).

| Rule | Test |
|---|---|
| `/health` tells if a model is loaded, and stays 200 without one | `test_health_says_the_model_is_loaded`, `test_health_stays_200_when_there_is_no_model` |
| `/model-info` gives version, threshold, fields and the registry run id | `test_model_info_reports_version_threshold_fields_and_run_id`, `test_model_info_run_id_comes_from_the_registry` |
| the API gives the same probability as the package called directly | `test_predict_gives_the_same_probability_as_the_package_called_directly` |
| null or absent `bmi`, integers, `non-binary` are accepted | `test_predict_accepts_a_null_or_absent_bmi`, `test_predict_accepts_integers_for_the_numeric_fields`, `test_predict_accepts_non_binary_gender` |
| wrong values give 422 and name the field | `test_predict_rejects_invalid_values_naming_the_field` |
| `bmi_missing` and `high_glucose` are refused | `test_predict_rejects_the_fields_the_server_computes` |
| no model, or an unloadable one, gives 503 and the API still starts | `test_predict_and_model_info_say_503_when_no_model_is_loaded`, `test_a_model_uri_that_cannot_be_loaded_does_not_crash_the_startup` |
| a failing package gives a generic 500 and the cause is only logged | `test_a_failing_package_gives_a_generic_500_and_no_prediction` |
| a valid call stores the patient and the answer; an unknown `bmi` is stored as null | `test_a_valid_call_stores_the_patient_and_the_answer`, `test_an_unknown_bmi_is_stored_as_null` |
| an invalid call, or no model, stores nothing | `test_an_invalid_call_stores_nothing`, `test_no_model_stores_nothing` |
| a database failure is logged and the prediction is still returned | `test_a_database_failure_is_logged_and_the_prediction_is_still_returned`, `test_a_missing_database_url_is_logged_and_the_prediction_is_still_returned` |

---

## 8. What comes next

- **T21:** the final model is chosen with Manon and registered as a new version; only `MLFLOW_MODEL_URI` changes.
- **T32 (done here):** every valid prediction is stored in PostgreSQL; see `db.md` for the table.
- **T28:** the Streamlit form calls this API.
