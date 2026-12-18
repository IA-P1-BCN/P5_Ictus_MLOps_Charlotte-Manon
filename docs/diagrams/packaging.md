# packaging.py: what is this file for?

**In one sentence:** it puts the preprocessor, the model and the threshold in **one box** (an MLflow `pyfunc`
package), so the application gives raw patient fields and gets a probability and a label, without ever redoing
the preprocessing itself.

File: `back/src/ictus/packaging.py` · Tests: `back/tests/test_packaging.py` · Contract: `docs/tech.md` section 2.

**How to read the boxes:** normal text explains, text in `code` names the function, class or file that is called.

**Colour legend (same as `preprocessing.md` and `keras_nn.md`)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (input, output, files) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something that is **learned from the train set** (preprocessor, model) |
| 🟥 Red | an error |

---

## 1. Why a package? The train/serve skew

A prediction needs three things that must stay together:

| Piece | Role |
|---|---|
| the **preprocessor** | turns a raw patient into 21 numbers (it learned its means and its BMI median on train) |
| the **model** | turns the 21 numbers into a probability |
| the **threshold** | turns the probability into 0 or 1 (chosen on validation, T14) |

If the app rebuilt the preprocessing on its own, even slightly differently, the model would receive numbers that
mean something else, and it would predict nonsense **without any error**. That is the train/serve skew.
The package closes the problem: the pieces travel in one box, and the app only opens it.

```mermaid
flowchart LR
    subgraph TRAIN ["AT TRAINING TIME"]
        direction TB
        T1["🧠 preprocessor + model<br/>fitted on the train set"]
        T2["save_package(...)<br/>puts them in one box"]
        T1 --> T2
    end

    BOX["📦 THE PACKAGE<br/><br/>a folder with an MLmodel file<br/>logged in MLflow by log_run"]

    subgraph SERVE ["AT SERVING TIME (API, T27)"]
        direction TB
        S1["mlflow.pyfunc.load_model(<br/>'runs:/&lt;run_id&gt;/model_package')<br/>opens the box"]
        S2["package.predict(raw patients)<br/>probability + label"]
        S1 --> S2
    end

    T2 --> BOX --> S1

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    class BOX data
    class T2,S1,S2 step
    class T1 learn
```

The app never imports the preprocessor and never reads the threshold: it only knows the two calls on the right.

---

## 2. Making the box (`save_package`)

```python
save_package(preprocessor, model, threshold, model_version, path)
```

```mermaid
flowchart TD
    IN["📥 INPUT<br/><br/>preprocessor and model, already fitted<br/>threshold (e.g. 0.3)<br/>model_version (e.g. 'logreg-1')<br/>path of the folder to create"]

    F["threshold = float(threshold)<br/><br/>a numpy float cannot be written in<br/>the MLmodel yaml (found by a test)"]
    V{"0 <= threshold <= 1 ?<br/>(false for nan too)"}
    VE["❌ ValueError, nothing is written<br/>(found by the Codex review)"]
    FE["a folder that already has content<br/>raises FileExistsError"]

    TMP["tempfile.TemporaryDirectory()<br/><br/>a scratch folder, deleted at the end"]

    J1["🧠 joblib.dump(preprocessor)<br/>→ preprocessor.joblib<br/><br/>joblib freezes a Python object in a file,<br/>with everything it learned"]
    J2["🧠 the model: joblib.dump → model.joblib<br/>or, for a Keras network,<br/>model.save → model.keras"]
    J3["config.json<br/><br/>threshold, model_version,<br/>columns (the 10 RAW_FIELDS),<br/>model_kind = 'sklearn' or 'keras'"]

    SAVE["mlflow.pyfunc.save_model(<br/>python_model = StrokePackage(),<br/>artifacts = the 3 files,<br/>signature = SIGNATURE,<br/>metadata = version + threshold)<br/><br/>builds the final folder"]

    OUT["📦 returns Path(path)<br/><br/>the folder that log_run expects<br/>(it checks that MLmodel exists)"]

    IN --> F --> V
    V -- no --> VE
    V -- yes, but path not empty --> FE
    V -- yes --> TMP
    TMP --> J1
    TMP --> J2
    TMP --> J3
    J1 --> SAVE
    J2 --> SAVE
    J3 --> SAVE
    SAVE --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class IN,OUT data
    class F,TMP,J3,SAVE step
    class J1,J2 learn
    class V check
    class VE err
```

**What is on the disk afterwards** (measured on a real package):

```
pkg/
├── MLmodel                  the identity card MLflow reads first: signature, metadata, file list
├── python_model.pkl         the instructions: the StrokePackage class (section 3)
├── artifacts/
│   ├── preprocessor.joblib  the fitted preprocessor
│   ├── model.joblib         the fitted model (scikit-learn), or model.keras for a Keras network
│   └── config.json          threshold, model_version, columns, model_kind
├── conda.yaml, python_env.yaml, requirements.txt, uv.lock, pyproject.toml, .python-version
└──                          the Python environment, so the package can be reloaded with the same versions
```

MLflow detected the `uv` project by itself and recorded 116 pinned dependencies: that is what protects the package
from a library that changes between training and serving.

---

## 3. The instructions (`StrokePackage`)

MLflow does not know what a "preprocessor" or a "threshold" is. It only knows how to call two methods that we write.

```mermaid
flowchart TD
    OPEN["📦 mlflow.pyfunc.load_model(path)"]

    subgraph LOAD ["load_context(context): ONCE, when the box is opened"]
        direction TB
        L2["self.config = json.loads(config.json)<br/>read first: it says the model_kind"]
        L1["self.preprocessor = joblib.load(...)<br/>sklearn: self.model = joblib.load(...)<br/>keras: self.model = keras.saving.load_model(...)<br/>any other kind: ValueError"]
    end

    CALL["📋 package.predict(patients)<br/><br/>called for every request"]

    subgraph PRED ["predict(context, model_input): EVERY CALL"]
        direction TB
        P0{"MLflow checks the input<br/>against the signature<br/>(section 4)"}
        P1["self.preprocessor.transform(model_input)<br/><br/>raw fields → 21 numbers"]
        P2["_probability(features)<br/><br/>sklearn: predict_proba(...)[:, 1]<br/>keras: predict(...).ravel()<br/>probability of stroke"]
        P3["label = probability >= config['threshold']<br/><br/>→ 1 or 0"]
        P0 --> P1 --> P2 --> P3
    end

    ERR["❌ MlflowException<br/>names the field"]
    RES["📋 DataFrame, one row per patient<br/><br/>probability · label · threshold"]

    OPEN --> L2 --> L1
    L1 --> CALL --> P0
    P0 -- "wrong input" --> ERR
    P3 --> RES

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class OPEN,CALL,RES data
    class L2,P3 step
    class L1,P1,P2 learn
    class P0 check
    class ERR err
```

**The output** follows `docs/tech.md`: three columns, one row per patient, in the same order as the input.

| Column | Type | Meaning |
|---|---|---|
| `probability` | double, 0 to 1 | model score for the positive class |
| `label` | long, 0 or 1 | 1 when `probability >= threshold` |
| `threshold` | double | the threshold stored in the package, repeated on every row |

---

## 4. The guard at the entrance (`SIGNATURE`)

The signature lists the 10 fields and their types. It is built from the constants of `preprocessing.py`
(`NUMERIC`, `BINARY`, `RAW_FIELDS`), so there is no second list to keep in step.

| Fields | MLflow type |
|---|---|
| `age`, `avg_glucose_level`, `bmi` | `double` (a decimal number) |
| `hypertension`, `heart_disease` | `long` (an integer) |
| `gender`, `ever_married`, `work_type`, `Residence_type`, `smoking_status` | `string` |

MLflow checks this **before** `predict` and does not turn an integer `age` into a decimal. The API does it
(`PatientInput` declares `float`); any other caller must send decimals.

```mermaid
flowchart TD
    IN["📋 a table of patients"]
    Q1{"every one of the<br/>10 columns is there?"}
    Q2{"every column has<br/>the right type?"}
    DROP["extra columns are dropped<br/>by MLflow: they never reach the model"]
    OK["✅ predict() runs"]
    E1["❌ error naming the missing field<br/>e.g. 'missing inputs [age]'"]
    E2["❌ error naming the field<br/>e.g. age sent as 'old'"]

    IN --> Q1
    Q1 -- no --> E1
    Q1 -- yes --> Q2
    Q2 -- no --> E2
    Q2 -- yes --> DROP --> OK

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class IN data
    class DROP,OK step
    class Q1,Q2 check
    class E1,E2 err
```

**Two cases that must work:**
- `bmi` is `NaN` or `None`: accepted, the preprocessor fills it with the train median and sets `bmi_missing = 1`.
- `gender` is `Other`: accepted, scored from the other variables (the one-hot encoder gives zeros).

**What the package does NOT check:** allowed values and ranges (`age` between 0 and 120, `work_type` in the list...).
That is the job of the API (FastAPI / Pydantic), which will answer 422. The package only checks the **types**.

---

## 5. One patient from start to end (example)

A man, 67 years old, glucose 228, BMI unknown, hypertension. The package was saved with threshold 0.3.
The numbers are an illustration, not a real result.

```mermaid
flowchart TD
    P["📋 RAW RECORD<br/>gender 'Male', age 67.0, glucose 228.0,<br/>bmi NaN, hypertension 1, ..."]

    G["signature: 10 fields present, types correct ✅"]

    PRE["🧠 preprocessor.transform<br/><br/>scales age and glucose with the TRAIN mean and std,<br/>bmi_missing = 1, high_glucose = 1,<br/>BMI filled with the TRAIN median,<br/>one-hot columns<br/>→ 21 numbers"]

    MOD["🧠 model.predict_proba<br/><br/>probability = 0.31"]

    LAB["0.31 >= 0.3 → label = 1"]

    R["📋 ANSWER<br/>probability 0.31 · label 1 · threshold 0.3"]

    P --> G --> PRE --> MOD --> LAB --> R

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    class P,R data
    class LAB step
    class PRE,MOD learn
    class G check
```

Same patient with a threshold of 0.35: the probability stays 0.31, but the label becomes 0.
The threshold is a decision rule stored **in the package**, so changing it means saving a new package.

---

## 6. Where the package fits in the project

```mermaid
flowchart LR
    TRAIN["models/baseline.py (T10)<br/>models/keras_nn.py (T13)<br/><br/>fit preprocessor + model"]
    PKG["packaging.py (T20)<br/><br/>save_package(...)"]
    LOG["tracking.py (T18)<br/><br/>log_run / log_cv_run<br/>logs the folder under<br/>'model_package'"]
    MLF["🗄️ MLflow<br/>run + metrics + package"]
    REG["registry 'ictus'<br/>(chosen run, T21)"]
    API["API /predict (T27, see api.md)<br/><br/>load_model(MLFLOW_MODEL_URI)"]

    TRAIN --> PKG --> LOG --> MLF --> REG --> API

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    class MLF,REG data
    class TRAIN,PKG,LOG,API step
```

`log_run` and `log_cv_run` already expect a `package_dir` with an `MLmodel` file inside: `save_package` is the
missing piece they were written for. The app loads the **registered** package, never a re-trained copy.

**What the file does NOT do (yet):**
- **Only two kinds of model.** `config.json` has `model_kind` = `sklearn` or `keras` (added in T19); any other kind
  is refused at load time. A package with a Keras network needs Keras installed to be loaded, so the API image must
  have it. Open question in `docs/DECISIONS.md`: serve with TensorFlow or with ONNX (memory on Render).
- **The run id is not in the package.** It does not exist yet when the package is built; the API reads it from the
  registry (`docs/tech.md` section 2, "Registry and run id").
- **The package needs `ictus` to be importable** when it is loaded: joblib saves the preprocessor classes by
  reference (`ictus.preprocessing`). The `back` image has the code, so this holds in Docker. A package saved before a
  change of the preprocessing code should not be reloaded with the new code.

---

## 7. The pieces of the code, in plain words

| Name in the code | In plain words | Learns from the train set? |
|---|---|---|
| `SIGNATURE` | the list of 10 fields and their types, checked by MLflow | no |
| `StrokePackage` | the instructions: how to reopen the box and how to answer | no (it only uses what was learned) |
| `StrokePackage.load_context` | reloads the 3 files, once, with the loader of the `model_kind` | no |
| `StrokePackage.predict` | raw patients → probability, label, threshold | no |
| `save_package()` | puts the pieces in the box and returns the folder | no |
| `preprocessor.joblib`, `model.joblib` or `model.keras` | the fitted pieces, frozen | **yes** (fitted before, on train) |

## 8. The tests that guard each rule (`back/tests/test_packaging.py`)

They use small synthetic patients and a logistic regression fitted on them, so they are fast and need no CSV.

| Rule | Test |
|---|---|
| raw fields in, probability + label + threshold out | `test_raw_fields_in_probability_and_label_out` |
| the box holds the model, the preprocessor and the config | `test_package_contains_model_preprocessor_and_config` |
| a missing field raises an error naming it | `test_a_missing_field_raises_an_error_naming_it` |
| a wrong type raises an error naming the field | `test_a_wrong_type_raises_an_error_naming_the_field` |
| an extra column is ignored | `test_an_extra_column_is_ignored` |
| a null `bmi` still gives a prediction | `test_a_null_bmi_still_gives_a_prediction` |
| version and threshold are readable without running the model | `test_version_and_threshold_are_in_the_metadata` |
| a threshold outside 0 to 1 (or nan) is refused and nothing is written | `test_a_threshold_outside_zero_one_is_refused_and_nothing_is_written` |
| integers sent to the API reach the package as floats | `test_integers_sent_to_the_api_reach_the_package_as_floats` |
| an unsupported `model_kind` is refused at load | `test_a_package_of_an_unsupported_model_kind_is_refused_at_load` |
| a Keras network goes through the package, same predictions as direct | `test_a_keras_model_goes_through_the_package` |
| a folder that already has content is refused | `test_a_folder_with_content_is_refused` |
| the threshold decides the label | `test_the_threshold_decides_the_label` |
| logged in MLflow, reloaded by run id in a fresh process, same predictions | `test_the_package_logged_in_mlflow_loads_by_run_id_in_a_fresh_process` |
