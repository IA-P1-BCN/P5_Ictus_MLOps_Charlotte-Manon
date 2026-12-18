# P5 Ictus MLOps — Team decisions (draft for Manon's review)

Status: **proposed by Charlotte, confirmed jointly with Manon on 2026-12-09, with the amendments of §4b (EDA decisions) and the notes marked "(amended)".**

Deadlines: **delivery Thursday 17 Dec 2026, 23:59** · **presentation Friday 18 Dec 2026**.
Scope: **all levels** (essential + medium + advanced).

---

## 1. Kanban and organisation (same as project 64 "P4_Data_Automation")

Board: https://github.com/orgs/IA-P1-BCN/projects/78 · Repo: `IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon`

| Topic | Decision |
|---|---|
| Status columns | `User Stories`, `📥 Inbox`, `Backlog`, `In progress`, `In review`, `Done` (project 78 currently has different ones: will be changed) |
| Issue naming | English. User stories: `[US] ...`. Tickets: `T01 - ...` numbered. Extras: `[Extra]` |
| Labels | Copy the P4 labels (`user-story`, `milestone`, `pairing`, `blocker`, `extra`, `handoff`, `must fix`, `discuss`, `minor`, `docker`, `documentation`, ...) + ML labels: `eda`, `model`, `mlflow`, `api`, `frontend`, `db`, `report` |
| Level (instead of Priority) | One label per level, applied on **every** issue: `level-essential` (green), `level-medium` (yellow), `level-advanced` (orange) |
| Size | Field `Size` (XS..XL) filled on every ticket |
| Milestones | 5 real GitHub Milestones = the 5 milestones of the briefing, with due dates |
| Handoff | Same process as P4: one `handoff` issue per action point for the teammate (`must fix` / `discuss` / `minor`) |
| Creation | Claude drafts user stories + tickets first, **both validate**, then issues are created |

## 2. Git and quality

- Branches: `main` + `dev` protected. Work in `feat/T12-short-name` branches from `dev`, PR to `dev`. Never commit on `dev`/`main`.
- Every PR is reviewed by the **other** person (1 approval) + PR template.
- Conventional Commits. Commits balanced between both: the history is graded per person.
- GitHub Actions CI: `pytest` + `ruff check` required to merge (as T80/T80b in P4).
- `nbstripout` pre-commit so notebooks do not pollute diffs. (amended) Notebooks are committed stripped; the executed EDA is exported as HTML to `reports/` (and key charts to `reports/figures/`) so reviewers see the evidence without running it.
- (amended) Branch names carry the board ticket: `feat/T##-short-name` (the EDA branch `docs/eda-first-review` is renamed once its ticket exists).
- TDD: tests before code (preprocessing and endpoint).

## 3. Environment

- Python **3.12** (pin `requires-python = ">=3.12,<3.13"`), **uv** + `back/pyproject.toml` + `uv.lock`. (amended 2026-12-09) No `requirements.txt`: `uv.lock` is the only pinned list (the briefing's folder tree is only a suggestion). If one is ever needed, `uv export` generates it. Notebooks run in the MistLock container (Compose name `mistlock-p5-ictus`), not on the host Python.
- Keras 3 on TensorFlow (`tensorflow-cpu` if possible, because of Render).
- `ruff` for lint + format.

## 4. Data and preprocessing

- CSV in `data/` (gitignored). README section + a download script (Google Drive link of the briefing).
- Split: **60/20/20 train/val/test, stratified, fixed seed (42)**. Test is looked at **once**, for the final model.
  - Why: with ~5 % positives (~250 of 5110), 20 % test = ~50 positives. Smaller test or val would make recall far too noisy. A fixed seed + saved split keeps both of us comparing the same data.
  - Baseline cross-validation (`StratifiedKFold`, 5 folds) is done on the **train** part only.
- (amended) `bmi` nulls (201 rows): median placeholder fitted on train only **plus a `bmi_missing` flag** (`SimpleImputer(strategy="median", add_indicator=True)`). See §4b. Confirmed by the T39 comparison (§4c).
- Drop `id`; `gender = Other` (1 row) handled as in §4b; one-hot for categoricals, standardisation for numerics.
- (amended) The whole EDA that looks at the target (stroke rates, correlations, Q3) is redone on the **train** split only.
- **One** sklearn `ColumnTransformer`/`Pipeline`, saved with joblib, shared by baseline, Keras and the API (avoids data leakage and train/serve mismatch).

## 4b. Preprocessing decisions from the first EDA (`notebooks/01_eda.ipynb`, 2026-12-09)

Evidence is in the notebook (Exploration items 1-9). Numbers are on the full 5,110 rows; they were rechecked on train (3,065 rows) in the Analysis section, item 9 of the notebook: every stroke rate moves by less than 1 point, every Spearman by less than 0.02, and no decision changes.

| # | Issue (evidence) | Decision | Why |
|---|---|---|---|
| 1 | `bmi` missing for 201 patients (3.93%). Not random: older (median 58 vs 44), hypertension 23.4% vs 9.2%, stroke rate 19.9% vs 4.3%, other variables predict the gap (AUC 0.705) | Median placeholder (train only) + `bmi_missing` 0/1 column. The API must accept a null BMI. **Confirmed by T39, see §4c** | Models need a number; the flag carries the information, the placeholder is neutral. Keeps all rows and the 40 strokes in this group |
| 2 | EDA used all rows, including future test rows | Split first (60/20/20, stratified, seed 42, saved); redo every stroke-related view on train only; descriptive views (counts, missing, outliers) stay | Test is looked at once |
| 3 | BMI extremes: 110 rows > 47.5, 13 rows >= 60 (max 97.6), 16 minors >= 40 | Keep all values, no cap. If the neural net suffers from the scale, use a robust scaler | No proof they are errors; none of the 13 has a stroke |
| 4 | Glucose bimodal (clusters near 90 and 200); 627 rows above the IQR fence, stroke rate 13.4% vs 3.7% | Keep values and add a `high_glucose` flag (glucose >= 126 mg/dL, a fixed clinical threshold, not learned from data) | A real group (diabetic range), not outliers; the IQR rule is misleading on a two-humped variable |
| 5 | `gender = Other`: 1 row (age 26, no stroke) | Set aside before the split (saved separately), excluded from training and from test metrics. The app form offers a "non-binary" option scored from the other variables only. Gender is one-hot **without dropping a baseline column** and `handle_unknown="ignore"`, so an unseen value encodes as all zeros (neutral), not as Female. The set-aside row is used to test the serving path | One row cannot be learned; the API must not break or silently score as Female. Retraining on this category needs labelled data, and the prediction DB stores predictions, not true outcomes: state this limit in the README |
| 6 | `work_type`: `Never_worked` n = 22 (ages 13-23, 0 strokes); 152 minors with Private/Self-employed/Govt_job | (amended 2026-12-11) `Never_worked` gets no column of its own and is **not** merged into `children`: all four `work_type` columns are 0. Keep the 152 minors as they are | Avoids a near-empty level. The earlier merge would have scored a 50-year-old who never worked as a child (`children` spans ages 0.08-16, `Never_worked` 13-23). All zeros claims no job group, at any age |
| 7 | `smoking_status = Unknown`: 1,544 rows (30.2%), 682 are minors | Keep as its own level, never read as "never smoked" | Hidden gap, partly a proxy of age |

Other EDA facts to carry on: target 249 / 5,110 (4.87%); always-"no" accuracy 95.1% with recall 0; `id` has no signal (Spearman 0.006); age is the strongest numeric link (Spearman 0.25 on the full data, to be rechecked on train); 229 of 249 strokes are aged 50 or more.

### 4c. Blank `bmi`: median or KNN, with or without the flag (T39, 2026-12-11)

**Chosen: median filling plus the `bmi_missing` flag** (the previous default, now backed by numbers).

Logistic regression baseline, same hyperparameters and `class_weight`, stratified 5-fold on the **train** split only (seed 42, same folds for every variant). Reproduce with `uv run python -m ictus.models.bmi_comparison`.

| Run | Filling | Flag | AUC-PR (mean ± std over folds) | Recall at precision >= 0.15 (pooled) |
|---|---|---|---|---|
| A | median | yes | 0.206 ± 0.031 | 0.685 |
| B | KNN (5) | yes | 0.205 ± 0.031 | 0.685 |
| C | KNN (5) | no | 0.181 ± 0.021 | 0.611 |
| D | median | no | 0.181 ± 0.021 | 0.617 |

Rule, confirmed before the first run: folds are compared in pairs, and the more complex option wins only if its mean AUC-PR gain is larger than the standard deviation of the gains.

- KNN over median (B − A): −0.0009, std 0.0006. KNN does not help, so the median stays.
- Flag over no flag (A − D): +0.0251, std 0.0215. The flag stays. All five folds gain, but unevenly (+0.002 to +0.065), so the margin over the rule is small. The std is the population one (`ddof=0`, as in the `cv_*_std` metrics); the stricter sample std (`ddof=1`) is 0.024, still under the gain.

Limit: a blank `bmi` carrying signal is probably about how the data was collected, not about medicine. A clinician who leaves the field empty in the app can raise the score for that reason. State it in the README.

## 5. Models and metrics

- Baselines: Logistic Regression (mandatory) + Random Forest as comparison point. CV on the baseline.
- Keras dense network: 2 dense layers (64 → 32) + Dropout + L2 + EarlyStopping as starting point, varied in MLflow.
- Imbalance: `class_weight` + threshold tuning (SMOTE only if time, applied inside the train fold only).
- **Model selection rule** (written in the README, "Choosing the final model", T21): best **recall on validation** among models with **precision ≥ 0.15**; tie-break by AUC-PR; a flagged train-validation gap (> 0.05) does not exclude a model, it is reported with the winner. The six candidates are the five validation runs plus the best tuned run (`keras-optuna`). **Floor confirmed at 0.15 on 2026-12-16**: all six runs reach it, so it never excluded a model, and every threshold sits at 0.150–0.160 precision because the threshold search stops at the floor. Changing it after seeing validation would be tuning against it. Result: the balanced logistic regression (run `7c44c1829392420fb2c777d9b7c5a287`, recall 0.80, gap 0.032), by two patients over the Keras runs (0.76).
- Threshold chosen on validation only, stored in `config.json`.
- Serialization: sklearn pipeline → joblib; Keras → `.keras` (never pickle a Keras model); config → `config.json`.

## 6. MLflow

- MLflow server **in Docker (local)**, backed by PostgreSQL, artifacts in a volume. (amended 2026-12-10) Published on host port **5001** (macOS AirPlay Receiver owns 5000 and answers 403), bound to `127.0.0.1`. It runs from the same `back/Dockerfile` image as the API, so client and server versions match `uv.lock`.
- At least 5 runs, same metrics on all: recall, precision, F1, AUC-ROC, AUC-PR, train/val gap (computed on validation). Test metrics are logged only for the final model.
- Cross-validated runs on train (T39, `log_cv_run`): 5 stratified folds, threshold fixed at 0.5. Metrics `cv_recall`, `cv_precision`, `cv_f1`, `cv_auc_roc`, `cv_auc_pr` (mean) and the same with `_std`, `train_cv_gap` (recall) and `cv_recall_at_p015` (pooled out-of-fold, no std, reported only: AUC-PR decides). One run per variant, no child runs; the package is the pipeline refitted on the whole train set; tag `evaluation=cv_train` (always set; the caller adds its own through `tags`, e.g. `imputer`, `bmi_flag`). `X_train` stays a DataFrame so a pipeline can select columns by name. The AUC-PR of each fold is also logged as `cv_auc_pr_fold` (step = fold index, same seed so same folds for every variant), because the T39 decision rule compares variants fold by fold. (agreed with Manon, 2026-12-10)
- MLflow experiment `ictus-bmi-t39`, apart from `ictus` (the validation runs that are ranked): the four runs answer one question and use `cv_*` metrics, so they do not belong with the ranked ones (decided with Manon, 2026-12-16); `data_version` is the first 12 characters of the SHA-256 of `train.csv` (line endings normalised). The T39 runs are logged from `back/` with `MLFLOW_TRACKING_URI=http://localhost:5001 uv run python -m ictus.models.bmi_comparison --log` (PowerShell: set `$env:MLFLOW_TRACKING_URI` first). The script does not read `.env` and stops if the variable is unset.
- Planned runs: LR, RF, Keras base, Keras + class_weight, Keras + Dropout/L2, then Optuna trials as nested runs.
- Model bundle = one `mlflow.pyfunc` model packaging the Keras model + the joblib preprocessor + `config.json`, with an input signature.

## 7. Optimisation (medium level)

- Optuna (logged in MLflow). Cross-validation for the baseline. pytest on preprocessing and on the endpoint (`TestClient`).
- **Keras tuning (T22, decided and run 2026-12-15).** Optuna maximises the **validation AUC-PR** (threshold-free); each trial's own threshold is chosen on validation (precision floor 0.15). Space: units {(32,16), (64,32), (128,64)}, dropout 0-0.5, L2 1e-5..1e-2 (log), learning rate 1e-4..1e-2 (log), `class_weight` yes/no, `batch_size` fixed at 64. Budget: 30 trials, 30 minutes, `TPESampler(seed=42)`, `MedianPruner(n_startup_trials=5, n_warmup_steps=5)` fed by the validation AUC-PR at each epoch. MLflow: parent run `keras-optuna` with the best trial's shared `val_*` metrics and its package, one nested child run per trial (tag `optuna_state`: `complete`, `pruned` or `no_threshold`; only `complete` children carry `val_*` metrics and a package, so only they can be ranked), `trials.csv` on the parent. Only train and validation are read.
- **T22 result (honest).** 30 trials in 921 s: 17 finished, 13 pruned, best trial #3 (units (64,32), dropout 0.26, L2 6e-4, lr 1.2e-4, no class weight). Against the untuned `keras-dropout-l2` on validation: recall 0.76 vs 0.76, precision 0.156 vs 0.160, AUC-PR 0.247 vs 0.244, train-validation gap 0.112 vs 0.099 (both flagged). **Tuning did not help beyond noise** (50 validation strokes, 1 patient = 2 recall points; the best of 17 trials chosen on validation is also optimistic). The gap alarm is reported, never tuned against. T21 ranks the parent run `keras-optuna`, not its child runs.

## 8. API and front

- **FastAPI**: `/health`, `/predict`, `/model-info`, Pydantic schemas, Swagger. CORS enabled (for React later).
- **Streamlit** = a client of the API (HTTP), not importing the model.
- **React** (Vite + MUI + Axios) in `front/react/`: **second phase**, only after the essential/medium/advanced deliverables are done.

## 9. Repo structure (confirmed; replaces the briefing's suggested one)

Why: the briefing's flat layout does not fit a project with a Dockerised API, a DB, Streamlit now and React later. This layout has one folder per deployable service. The briefing's folders map to it (`src/` → `back/src/ictus/`, `api/` → `back/api/`, `modelos/` → `back/models/`).

```
P5_Ictus_MLOps_Charlotte-Manon/
├── back/
│   ├── pyproject.toml, uv.lock
│   ├── src/ictus/            # ML package: config, data (split), preprocessing, models (baseline, keras_nn),
│   │                         #   train, evaluate, tune (Optuna), packaging (pyfunc)
│   ├── api/                  # FastAPI: main.py, schemas.py, routers, db/ (SQLAlchemy models, session)
│   ├── alembic/              # DB migrations
│   ├── tests/
│   ├── models/               # exported bundle (gitignored if heavy)
│   └── Dockerfile
├── front/
│   ├── streamlit/            # app.py, Dockerfile (now)
│   └── react/                # (later)
├── notebooks/                # 01_eda.ipynb, 02_models.ipynb
├── reports/figures/          # plots used by the report
├── data/                     # CSV (gitignored)
├── docs/                     # tech.md (API contract), ARCHI.md, DECISIONS.md
├── docker-compose.yml        # postgres, mlflow, api, streamlit
├── .env.example
├── README.md  (+ report section)
├── CLAUDE.md / AGENTS.md
└── .github/workflows/ci.yml
```

## 10. Advanced level

- Docker + `docker-compose` (uv-based images): `postgres`, `mlflow`, `api`, `streamlit`.
- **PostgreSQL from the start** (SQLAlchemy 2 + Alembic). One instance, two databases (MLflow and app). Table `predictions`: inputs, probability, threshold, label, model version, timestamp.
- README warning: public dataset, **never enter real patient data**.
- Render: deploy **API + Streamlit** (2 services). TensorFlow is heavy: try `tensorflow-cpu` first, ONNX export only if the image or start-up time is too big.
  (measured 2026-12-10) The `back` image is 3.4 GB and importing mlflow + pandas + scikit-learn + TensorFlow already takes **687 MB of RAM** (FastAPI alone: 48 MB), above the 512 MB of the small Render plans (check current plans at T33). Splitting dependency groups would only slim the MLflow server image, since the API needs mlflow and TensorFlow to load the pyfunc. To decide together before T33 (T20 does not depend on it: `config.json` carries `model_kind`, so the model can be swapped later): serve through ONNX (`onnxruntime`) without TensorFlow, or pay for a bigger plan. Not a handoff yet.
- (decided 2026-12-16, T33) The deployed API has **no TensorFlow** and carries the model in its image. `back/serving_model/` is the `model_package` of run `7c44c1829392420fb2c777d9b7c5a287` (`models:/ictus/1`, logistic regression: the selected model, the same config and threshold 0.54 as `d37b338f`, re-logged on the reference MLflow), committed because Render builds from Git and cannot reach the local MLflow; it holds fitted coefficients and statistics, no patient rows. `back/Dockerfile.render` leaves out the `keras` dependency group. Measured locally with a 512 MB limit: 208 MiB of RAM, image 1.41 GB, `/health` answering after 3 s. A Keras winner would need the group back and a bigger plan. An MLflow server on Render was set aside (one more service and storage).
- (deployed 2026-12-16, T33) Both services run on Render's free plan from `dev`; public URLs and setup are in the README. Render suffixed both host names, so `API_URL` is typed in the dashboard after the first deploy.

## 11. Deliverables

- Report = section of the README (figures in `reports/figures/`): recall, precision, F1, AUC-ROC on test, confusion matrix, feature importance, train/test gap (> 5 points = explain it).
- Live demo rehearsed for Friday 18 Dec.

## 12. Work split (revised 2026-12-09: each of us touches data, models, app and docs; Docker and the database stay with Charlotte and start early)

Principle: whoever owns a chain owns its upstream step; hand-offs happen at stable interfaces (the contracts, the model package), not mid-chain. Manon owns data, EDA, split, preprocessing and the baselines; Charlotte owns Keras, MLflow, the package, API and infra, and starts with T17, T18, T26 and T31 while T08 lands (T20 follows T10).

| | Manon | Charlotte |
|---|---|---|
| Data | T05-T06 EDA; T07 split; T08 `build_preprocessor()` pipeline | T09 contracts (paired) |
| Models | T10-T12 LR, RF, CV; T14 imbalance + threshold (on the LR baseline); T16 comparison | T13 Keras network (once T08 lands); T15 loss curves |
| MLOps | T19 LR + RF runs; T22 Optuna | T18 logging helper; T20 model package (LR first, Keras swapped in later); T19 Keras runs |
| Evaluation | T23 test evaluation; T24 importance; T25 report | T21 selection rule (shared) |
| App | T28 Streamlit; T29 endpoint tests | T26 API skeleton; T27 `/predict` |
| Infra (all Docker and database, done early) | | T17 MLflow server; T30 Dockerfiles + api service in compose (postgres + mlflow come with T17; done 2026-12-10 with a placeholder streamlit page that T28 replaces); T31-T32 PostgreSQL + persistence; T33 Render |
| Docs | T34 README | T35-T36 clean-clone test and demo (shared) |

Order rules: T20 (package, built around the LR baseline first) and T18 (helper, logs the package it is given) both need only T17 and meet in T19; T21 selection ranks the Optuna run (T22) with the base runs.

Hand-offs between us: T09 contracts are written first, together; T20 (Charlotte) feeds Manon's T28.

Three contracts to agree on first so we do not block each other:
1. **Preprocessing/split contract**: `build_preprocessor()` and the saved split files (Charlotte).
2. **API contract** `docs/tech.md`: `/predict` request/response (Charlotte drafts, Manon validates).
3. **Model bundle contract**: the pyfunc takes the raw patient fields and returns probability + label with the threshold.

Rules: every PR reviewed by the other; each of us must be able to explain **everything** at the presentation (the grading is individual) → short "teach-back" session before 18 Dec. Each person works with Claude in the mode she prefers.

## 13. Planning (proposal)

| Milestone | Target |
|---|---|
| M1 Repo, Kanban, short EDA, sklearn baseline | Fri 11 Dec |
| M2 First Keras network vs baseline | Mon 14 Dec |
| M3 MLflow, ≥ 5 runs, selection rule | Tue 15 Dec |
| M4 API + Streamlit working locally (+ Docker, DB) | Tue 15 Dec |
| M5 README + report + Render + demo rehearsed | Wed 16 Dec |
| Buffer + **delivery 23:59** | Thu 17 Dec |
| **Presentation** | Fri 18 Dec |

---

## Confirmation status (2026-12-09)

- [x] Sections 2-3 amended (nbstripout + HTML export, `uv`, no `requirements.txt`, Python 3.12).
- [x] Split 60/20/20, seed 42 (§4) with the amendments of §4b.
- [x] Repo structure (§9) confirmed.
- [ ] Still to confirm: Kanban (§1) and CI check names, work split (§12), milestone dates (§13).
- EDA branch: `docs/eda-first-review` (notebook `notebooks/01_eda.ipynb`). Nothing else of the EDA is committed on `main`.
