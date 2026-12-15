# keras_runs.py: what is this file for?

**In one sentence:** it trains three versions of the Keras network, picks a threshold for each one on the validation
set, and logs each one to MLflow as a run, with the model package inside, so that the Keras runs can be compared
with the logistic regression and Random Forest runs.

File: `back/src/ictus/models/keras_runs.py` · Tests: `back/tests/test_keras_runs.py` · Run it with
`uv run python -m ictus.models.keras_runs` (training only) or `... --log` (also logs to MLflow) from `back/`.

**How to read the boxes:** normal text explains, text in `code` names the function, class or setting that is called.

**Colour legend (same as `preprocessing.md`)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (input, output) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something that is **learned from the train set** (preprocessor, weights, threshold rule) |
| 🟥 Red | an error or a stop |

---

## 1. The three variants: one change at a time

A run is only comparable with another one if they differ by **one** thing. Each variant adds one idea to the
previous one (`VARIANTS`), so the results show what each idea is worth.

| Run name | `dropout` | `l2` | `class_weight` | What it tests |
|---|---|---|---|---|
| `keras-base` | 0 | 0 | off | the plain network: the reference |
| `keras-class-weight` | 0 | 0 | **on** | does weighting the rare class help? |
| `keras-dropout-l2` | 0.3 | 1e-3 | off | does regularisation help against memorising? |

The run name is the variant name, so a run can be found in the MLflow table without opening it.

---

## 2. The script from start to end (`run()`)

```mermaid
flowchart TD
    DATA["📥 train.csv and val.csv<br/>(data/splits/, the test set is never read)"]
    PRE["build_preprocessor() fitted on TRAIN only<br/>raw fields → 21 numbers"]
    FIT["① fit_all(): for each variant<br/>fit_keras(...) with the variant's KerasConfig<br/>→ model, p_train, p_val"]
    THR["choose_threshold(y_val, p_val, precision_floor)<br/><br/>the highest recall among the thresholds<br/>where the validation precision ≥ 0.15"]
    REACH{"a threshold<br/>exists?"}
    SKIP["❌ NO_THRESHOLD<br/>no run is logged for this variant"]
    ONLOG{"--log?"}
    PRINT["prints the validation table only<br/>nothing is written"]
    DUP{"a run with this name<br/>already exists?"}
    ALREADY["ALREADY_LOGGED<br/>nothing is added (no duplicate)"]
    LOG["② log_variants(): log_run(...)<br/><br/>params, metrics (same names as LR and RF),<br/>and the model package"]
    OUT["📦 MLflow run<br/>keras-base / keras-class-weight / keras-dropout-l2"]

    DATA --> PRE --> FIT --> THR --> REACH
    REACH -- no --> SKIP
    REACH -- yes --> ONLOG
    ONLOG -- no --> PRINT
    ONLOG -- yes --> DUP
    DUP -- yes --> ALREADY
    DUP -- no --> LOG --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class DATA,OUT,PRINT,ALREADY data
    class FIT,LOG step
    class PRE,THR learn
    class REACH,ONLOG,DUP check
    class SKIP err
```

**Why the training and the logging are two separate steps (`fit_all` then `log_variants`):** running without `--log`
trains and shows the validation table with nothing written. The check "a run with this name already exists" happens
in the logging step, **after** the training: it prevents duplicates in MLflow, it does not save the training time.

**Why `--log` refuses to start without `MLFLOW_TRACKING_URI`:** otherwise MLflow would silently write the runs in a
local folder (`mlruns/`) that nobody reads. The script stops before any training (`require_tracking_server`).

---

## 3. What is logged in each run

| Kind | Content |
|---|---|
| **Params** | every field of the variant's `KerasConfig` (units, dropout, l2, learning rate, epochs, batch size, patience, seed, class_weight), `model = keras`, `precision_floor`, plus `threshold`, `seed` and `data_version` (added by `log_run`) |
| **Metrics** | the same names as the other runs (`METRIC_NAMES`): `val_recall`, `val_precision`, `val_f1`, `val_auc_roc`, `val_auc_pr`, `train_val_gap` |
| **Artefact** | the model package (`model_package/`): preprocessor + `model.keras` + `config.json` with the run's own threshold |
| **Tag** | `git_commit`, the code version that produced the run (`data_version`, the hash of the split files, is a param, above) |

**No test metric is logged.** The test set is looked at once, in T23, by the model chosen in T21.

**`train_val_gap`** is the train recall minus the validation recall at the chosen threshold. Above 5 points it is a
flagged alarm to explain, never a number to tune against the test set.

---

## 4. Why each run has its own threshold

A network trained with `class_weight` gives higher probabilities to everyone, and one trained without gives lower
ones, so the same threshold (say 0.5) would mean two different things. The threshold is therefore chosen **per model,
on validation**, by the same rule for every model (`choose_threshold`, with the provisional `PRECISION_FLOOR` of
0.15). The runs are compared at their own threshold.

---

## 5. The pieces of the code, in plain words

| Name in the code | In plain words | Learns from the train set? |
|---|---|---|
| `VARIANTS` | the three network settings, one change at a time | no |
| `KerasFitted` | one trained variant: config, preprocessor, model, probabilities, threshold | no (it is a container) |
| `fit_variant()` | trains one variant and finds its threshold | **yes** (the weights) |
| `fit_all()` | does it for every variant | **yes** |
| `log_variants()` | logs the variants that have a threshold and are not already in MLflow | no |
| `run()` | the script: data, training, table, optional logging | no (it calls the pieces above) |

---

## 6. The tests that guard each rule (`back/tests/test_keras_runs.py`)

The tests use tiny networks (8 and 4 neurons, 3 epochs) on synthetic patients, so they are fast and need no CSV.

| Rule | Test |
|---|---|
| the variants differ by one setting each | `test_the_three_variants_change_one_thing_at_a_time` |
| the metric names are the same as for LR and RF | `test_every_variant_logs_a_run_with_the_same_metric_names_as_lr_and_rf` |
| each run records its hyperparameters, seed and own threshold | `test_each_run_records_its_hyperparameters_seed_and_own_threshold` |
| the logged package is a Keras package with the run's threshold | `test_the_logged_package_is_a_keras_package_with_the_runs_threshold` |
| no test metric is logged | `test_no_test_metric_is_logged` |
| no reachable threshold, no run | `test_a_variant_without_a_reachable_threshold_logs_no_run` |
| logging twice does not duplicate the runs | `test_logging_twice_does_not_duplicate_the_runs` |
| `--log` without a tracking server is refused before any work | `test_log_without_a_tracking_server_is_refused_before_any_work` |

---

## 7. What comes next

- **T22:** Optuna tunes the hyperparameters (the variants here are hand-picked, not tuned).
- **T21:** the final model is chosen from all the runs by the written rule, with Manon. A model whose
  `train_val_gap` is flagged must be handled by that rule (handoff #117).
- **T23:** the test set is looked at once, for the chosen model only.
