# Ictus MLOps: stroke-risk classification prototype

Prototype for hospital F5 (IA School P5, Neural Networks and MLOps). It classifies whether a patient
profile resembles patients who had a stroke, using a scikit-learn baseline and a Keras dense network,
tracked with MLflow and served through a FastAPI API with a Streamlit front-end.

> **Limits.** The dataset says whether a patient *had* a stroke, not what happens next. Results are a
> classification, never a proven future risk. Never enter real patient data in the app.

Team: Charlotte ([@Charlottedoulcet](https://github.com/Charlottedoulcet)) and Manon ([@ManonChab](https://github.com/ManonChab)).
Assignment: [`briefing.md`](briefing.md) (Spanish). Team decisions: [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Status

Done: repo and board, short EDA, preprocessing pipeline, baselines, Keras network, five-plus MLflow runs,
the written selection rule, the single test evaluation, model package and registry, FastAPI `/predict`
backed by the registered model, Streamlit form, PostgreSQL storage of every prediction, Docker stack, feature importance.
Deployed on Render ([public app](https://ictus-app-663i.onrender.com)). Clean-clone test (T35) done
on 2026-12-17: a fresh clone reached a stored prediction; the gaps found are fixed in this README, except
the Windows line-ending bug of the Postgres init script (point #171). Still to come: demo rehearsal.
The plan is on the
[board](https://github.com/orgs/IA-P1-BCN/projects/78).

## Contents

1. [Quick start](#quick-start) · [Data](#data) · [Requirements](#requirements) · [Install](#install)
2. [Train, choose and register the model](#train-choose-and-register-the-model) · [Run the whole stack with Docker](#run-the-whole-stack-with-docker) · [Use the app](#use-the-app) · [Deploy on Render](#deploy-on-render)
3. [Performance report](#performance-report) · [Limits and warnings](#limits-and-warnings) · [Choosing the final model](#choosing-the-final-model-t21)
4. [Modelling rules](#modelling-rules) and the experiment write-ups (T11 to T22, T16)

## Quick start

From a fresh clone, with [uv](https://docs.astral.sh/uv/) and Docker installed, and the CSV in `data/`
(see [Data](#data)):

```bash
cp .env.example .env                 # then set POSTGRES_PASSWORD (a password without @ : / %)
docker compose up --build -d         # postgres, mlflow, api, streamlit
cd back && uv sync                   # the training code runs on your machine
# then: train, choose and register the model (next sections), and restart the api
```

Until a model is registered the API starts but has no model: `/health` says `model_loaded: false` and
`/predict` answers 503. It never invents a prediction. The full path is described below, step by step.

> **To redo once the Docker stack is ready.** The EDA notebook, the split and the tests were run on the
> host Python (3.14), not in the 3.12 container. When the Docker stack is handed over, rerun everything
> inside it: the tests, `python -m ictus.split`, and the notebook top to bottom. Then re-render
> `reports/eda.html` from that run and commit it.

## Data

[Kaggle "Stroke Prediction Dataset"](https://www.kaggle.com/datasets/fedesoriano/stroke-prediction-dataset)
(fedesoriano): 5,110 patients, about 5 % positive (249 strokes). `bmi` contains `N/A` text for 201 patients.

The CSV is not in the repository (`data/` is git-ignored, never commit it). Get it in one of two ways:

- **By hand:** sign in to Kaggle, open the dataset page above, click *Download* and unzip
  `healthcare-dataset-stroke-data.csv`.
- **With the Kaggle CLI** (needs a Kaggle API token: Kaggle > *Settings* > *API* > *Create New Token*
  downloads `kaggle.json`; save it as `~/.kaggle/kaggle.json`, `%USERPROFILE%\.kaggle\kaggle.json` on Windows):

  ```bash
  mkdir -p data
  kaggle datasets download -d fedesoriano/stroke-prediction-dataset -p data --unzip
  ```

Either way the file must end up at **`data/healthcare-dataset-stroke-data.csv`** (from the project root).
If it is missing, the code stops with a message that gives this path and the dataset link.

## Requirements

- [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you; the project pins `>=3.12,<3.13`).
  Install it with `curl -LsSf https://astral.sh/uv/install.sh | sh` (macOS/Linux) or
  `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"` (Windows).
- Docker (with Compose) for the full stack, with about 10 GB of free disk: if the drive fills up, Docker
  Desktop turns read-only and crashes ("read-only file system").

**If Windows blocks local Python** ("Application Control policy has blocked this file", seen with Smart
App Control), run the `uv` commands of this README in a container instead. From the project root, with the
stack up (the network is called `<project folder name in lower case>_default`, see `docker network ls`):

In Git Bash (the shell used in the clean-clone test):

```bash
docker run --rm --network <network> -v "${PWD}:/work" -v ictus_venv:/venv -w /work/back \
  -e UV_PROJECT_ENVIRONMENT=/venv -e MLFLOW_TRACKING_URI=http://mlflow:5000 \
  ghcr.io/astral-sh/uv:python3.12-bookworm uv run python -m ictus.split   # any command of this README
```

In PowerShell, the same command on one line (the line continuation is a backtick there, and `$PWD:` would be read as a scoped variable, hence the braces):

```powershell
docker run --rm --network <network> -v "${PWD}:/work" -v ictus_venv:/venv -w /work/back -e UV_PROJECT_ENVIRONMENT=/venv -e MLFLOW_TRACKING_URI=http://mlflow:5000 ghcr.io/astral-sh/uv:python3.12-bookworm uv run python -m ictus.split
```

Inside the network MLflow is `http://mlflow:5000`, not `localhost:5001`. This path was tested end to end
(split, runs, Optuna, selection, final test, register).

## Install

```bash
git clone git@github.com:IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon.git
cd P5_Ictus_MLOps_Charlotte-Manon/back
uv sync                 # creates .venv from uv.lock, same versions for everyone
cp ../.env.example ../.env   # then adjust the values
uv run pre-commit install    # once per clone: runs nbstripout + ruff before every commit
```

The git hooks live in `.git/hooks/`, which Git does not share, so **every teammate runs
`pre-commit install` once in their own clone**. Tests do not run locally on push (too slow): CI runs ruff
and the tests on every PR.

`uv.lock` is the only list of pinned versions (there is no `requirements.txt`). Add a library with
`uv add <name>` (`uv add --dev <name>` for tools, `uv add --group train <name>` for training-only libraries such as Optuna; install them with `uv sync --group train`) and commit both `pyproject.toml` and `uv.lock`.

## Everyday commands

Run them from `back/`:

```bash
uv run pytest                  # tests
uv run ruff check . && uv run ruff format --check .   # the one check command (lint + format, CI runs it)
uv run ruff format .           # fix formatting when the check fails
uv run python -m ictus.split   # write the shared 60/20/20 split to data/splits/ (seed 42)
```

## Train, choose and register the model

The API serves a model that MLflow has registered, so a fresh clone first has to train and register it.
It needs the CSV in `data/` and the MLflow server running (`docker compose up -d postgres mlflow` from
the root is enough; the full stack is in the next section). Run everything from `back/`, with the
tracking URI pointing at the server:

```bash
export MLFLOW_TRACKING_URI=http://localhost:5001       # PowerShell: $env:MLFLOW_TRACKING_URI="http://localhost:5001"

uv run python -m ictus.split                           # 1. shared 60/20/20 split, seed 42 (data/splits/)
uv run python -m ictus.models.runs --log               # 2. logistic regression + Random Forest runs
uv run python -m ictus.models.keras_runs --log         # 3. the three Keras runs
uv run --group train python -m ictus.tune              # 4. Optuna: run `keras-optuna` (about 15 minutes)
uv run python -m ictus.models.selection                # 5. apply the written rule, print the winner's run id
uv run python -m ictus.final_test                      # 6. score the winner on the test split, ONCE
```

- Steps 2 to 4 log to the `ictus` experiment with the same metric names and attach the model package to
  each run. A run that already exists is not logged twice. Metrics can differ slightly from the tables
  below (other machine, other library build), so read the winner from step 5, not from this README.
- Step 5 prints the ranking and `Final model: <name> (run id <id>)`. The rule is
  [described below](#choosing-the-final-model-t21).
- Step 6 refuses a run that already has test metrics: the test set is looked at once. It writes
  `reports/final_test.md` and `reports/figures/test_confusion_matrix.png`.
- Optional extras: `ictus.models.cross_validation --log` (T12), `ictus.models.comparison --write`
  (the T16 table), `ictus.models.bmi_comparison --log` (T39).

**Register the winner**, with the run id printed in step 5 (this is the artefact the API loads, never a
retrained copy):

```bash
uv run python -c "import mlflow; print(mlflow.register_model('runs:/<RUN_ID>/model_package', 'ictus').version)"
```

The first registration is version 1, which is what `MLFLOW_MODEL_URI=models:/ictus/1` in `.env.example`
expects. If the version printed is another number, set `MLFLOW_MODEL_URI=models:/ictus/<version>` in `.env`.
Then recreate the API so it loads the model: `docker compose up -d --force-recreate api` (from the root).
`restart` is not enough: the container keeps the `MLFLOW_MODEL_URI` it was created with, and plain `up -d api`
does nothing when only the registry changed, while the API only reads the registry at startup. Check
`curl http://localhost:8000/model-info` returns the run id you registered.

## Run the whole stack with Docker

From the project root, after `cp .env.example .env` (set at least `POSTGRES_PASSWORD`):

```bash
docker compose up --build -d    # postgres, mlflow, api, streamlit; waits for each healthcheck
docker compose ps               # every service should say "healthy"
docker compose down             # stop (data kept); add -v to also delete the data volumes
```

| Service | URL (localhost only) | Notes |
|---|---|---|
| Streamlit | http://localhost:8501 | patient form, calls the API |
| API | http://localhost:8000/docs | Swagger; `/health`, `/model-info`, `/predict` (answers 503 until a model is registered) |
| MLflow | http://localhost:5001 | backed by Postgres, artifacts in the `mlflow_artifacts` volume. Port 5001 because macOS AirPlay uses 5000 |

Postgres is not published on the host (reach it with `docker compose exec postgres psql -U ictus`).
It holds two databases: `ictus` (the app) and `mlflow`. The API and MLflow share one image built from
`back/Dockerfile` with `uv sync --frozen`, so versions match `uv.lock` exactly. To log runs from your
machine, set `MLFLOW_TRACKING_URI=http://localhost:5001`. Use a password without `@`, `:`, `/` or `%`
(it is put as is into a connection URL, for the API and for MLflow).
The `api` container runs `alembic upgrade head` before it starts, so the `predictions` table is always there.
`docker compose down -v` also deletes the MLflow runs and the registered model (they live in the
volumes): after it, train and register again.

## Use the app

1. Open Streamlit at http://localhost:8501, fill the ten fields (leave BMI unknown if it is) and submit.
   It shows the model probability, the decision threshold and the resulting label.
2. Or call the API directly: Swagger at http://localhost:8000/docs (*Try it out*), or

   ```bash
   curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{
     "gender": "Female", "age": 67, "hypertension": 0, "heart_disease": 1, "ever_married": "Yes",
     "work_type": "Private", "Residence_type": "Urban", "avg_glucose_level": 228.69,
     "bmi": null, "smoking_status": "formerly smoked"}'
   ```

3. Every call is stored in the `predictions` table (inputs and answer):

   ```bash
   docker compose exec postgres psql -U ictus -d ictus -c "SELECT count(*) FROM predictions;"
   ```

The field contract and the model package contract are in [`docs/tech.md`](docs/tech.md).

## Deploy on Render

| Public service | URL |
|---|---|
| Streamlit app | https://ictus-app-663i.onrender.com |
| API (Swagger) | https://ictus-api-8ozh.onrender.com/docs |

Never send real patient data: the app is public and stores what it receives.

`render.yaml` (a Render *Blueprint*) describes the API, the Streamlit app and a Postgres database, all on
the free plan. Both services follow the `dev` branch and redeploy on every push to it.

**Set it up from scratch**

1. Render dashboard: **New > Blueprint**, pick this repository and the `dev` branch.
2. Deploy, then open `ictus-api` and copy its real URL. Render adds a suffix when the name is taken
   (`ictus-api.onrender.com` belongs to someone else).
3. In `ictus-app` > **Environment**, set `API_URL` to that URL (no trailing `/`), then save and redeploy.

No secret is written in the repository: Render fills `DATABASE_URL` from the database.

**Check that it works:** `<API URL>/health` answers `"model_loaded": true`, then classify one made-up
patient in the app. The app shows the result even if the row could not be saved, so also read the table:
take the host, user and database name from `ictus-db` > **Connect** > **External** and run, with the local
stack up (`psql` asks for the password, so it stays out of the shell history and the process list):

```bash
docker compose exec postgres psql "host=<host> user=<user> dbname=<database> sslmode=require" -x -c "SELECT * FROM predictions;"
```

Never commit the password or the database URL, and never show them on screen.

**What runs there.** The API image (`back/Dockerfile.render`, 1.41 GB built locally) has no TensorFlow
and carries the model of `models:/ictus/1` (`back/serving_model/`), the selected run
`7c44c1829392420fb2c777d9b7c5a287` ("Choosing the final model"). MLflow is not deployed: choosing
another model means exporting it to `back/serving_model/` and pushing.

**Free plan limits**

- A service sleeps when idle: the first request afterwards is slow (cold start measured
  on 2026-12-16: under 1 minute). Open the app a few
  minutes before a demo.
- The database expires 30 days after it is created (the current one on **15 January 2027**), then Render
  deletes it after a 14-day grace period ([Render docs](https://render.com/docs/free)): the stored
  predictions are lost.

## Project layout

```
back/
  pyproject.toml, uv.lock      # project and pinned dependencies
  src/ictus/                   # ML package (split, preprocessing, models, training, evaluation, packaging)
  api/                         # FastAPI app (main.py, schemas.py)
  tests/
  Dockerfile                   # image shared by the API and the MLflow server
front/streamlit/               # Streamlit app, its own pyproject.toml, uv.lock and Dockerfile
docker/postgres/               # init script creating the `mlflow` database
docker-compose.yml             # postgres, mlflow, api, streamlit
notebooks/                     # 01_eda.ipynb (committed without outputs)
docs/DECISIONS.md              # confirmed team decisions
openspec/                      # one spec change per board task
data/                          # CSV, git-ignored
```

Also: `reports/` (rendered EDA, final test report, figures), `back/alembic/` (PostgreSQL migrations) and `back/api/db/` (the `predictions` model).

## Environment variables

Listed with placeholder values in [`.env.example`](.env.example): PostgreSQL, MLflow tracking server,
registered model URI, API URL and allowed origins. `.env` is git-ignored; never commit secrets.

## Performance report

What the delivered model does on patients it has never seen. The numbers come from the single test
evaluation ([`reports/final_test.md`](reports/final_test.md)); the model and the threshold were chosen on
validation before the test set was opened ([Choosing the final model](#choosing-the-final-model-t21)).
The model is the balanced logistic regression (run `7c44c1829392420fb2c777d9b7c5a287`, threshold 0.54).
**It classifies who looks like a past stroke patient in this dataset; it does not predict the future.**

### Metrics on the test set (1,022 patients, 50 strokes)

| Metric | Test | Validation |
|---|---|---|
| **Recall** (strokes found) | **0.720** (36 of 50; 95 % interval 0.58 to 0.83) | 0.800 |
| Precision | 0.137 | 0.156 |
| F1 | 0.231 | 0.261 |
| AUC-ROC | 0.808 | 0.850 |
| AUC-PR | 0.206 | 0.232 |

Recall on train is 0.832, so the train-test gap is **0.112**, above our 5 point limit. It is flagged and
explained in [`reports/final_test.md`](reports/final_test.md) ("Reading the gap"), not tuned away.
Accuracy is not a headline: a model that always answers "no stroke" would score 95 % accuracy and find
no stroke at all.

### Confusion matrix

| | predicted no stroke | predicted stroke |
|---|---|---|
| actual no stroke | 746 | 226 |
| actual stroke | 14 | 36 |

![Confusion matrix on the test set](reports/figures/test_confusion_matrix.png)

In plain words: out of 50 patients who had a stroke, the model flags 36 and misses 14. To do that it
raises 262 alerts, of which 226 are false: about six alerts out of seven.

### Which fields the model uses

Permutation importance on validation (a field is shuffled, the score lost is measured), detail in
[`reports/feature_importance.md`](reports/feature_importance.md):

- **Age dominates.** Shuffling it costs 0.158 AUC-PR and about half of the recall.
- **`bmi` comes second, mostly through the missing value.** The model uses *whether the BMI was recorded*
  (19.9 % stroke rate when missing against 4.3 %) far more than the BMI itself. That reflects how the data
  was collected, not a clinical factor.
- **`work_type` comes third, probably as an age proxy** (children are young and had no stroke).
- The other fields are within the noise on validation. This does not mean they do not matter: age carries
  most of the same information (hypertension, for example, has a 13.8 % stroke rate against 3.9 % without).

![Feature importance on validation](reports/figures/feature_importance.png)

An importance is an association the model uses, not a cause of stroke and not advice about a patient.

### Where to read more

- How the model was chosen: [Choosing the final model (T21)](#choosing-the-final-model-t21), the validation
  tables above it (T11 to T22) and the
  [comparison table against Keras (T16)](#comparison-table-baselines-against-keras-t16).
- Data exploration: [`reports/eda.html`](reports/eda.html) (from `notebooks/01_eda.ipynb`).
- All figures: [`reports/figures/`](reports/figures/). Decisions and their reasons: [`docs/DECISIONS.md`](docs/DECISIONS.md).
- What these numbers do **not** say: [Limits and warnings](#limits-and-warnings) below.

## Limits and warnings

> **Never enter real patient data.** This is a school prototype trained on a public Kaggle table, not on
> hospital F5's records. Every `/predict` call is saved in the database, so anything typed in is stored.
> Use invented profiles only.

- **Classification, not prediction of the future.** The dataset says whether a patient *had* a stroke, not
  what happens next. The output means "this profile looks like the profiles of patients who had a stroke
  in this dataset", never a proven risk. It is not a medical device and must not drive a clinical decision.
- **Many false alarms.** At the chosen threshold about six alerts out of seven are false (precision
  0.137 on test). Recall was favoured on purpose, because a missed stroke costs more than a false alarm.
- **Small numbers.** Only 50 strokes in the test set: one patient moves recall by 2 points, and the 95 %
  interval of the test recall runs from 0.58 to 0.83. No model was clearly better than another.
- **Generalisation.** Recall dropped from 0.832 on train and 0.800 on validation to 0.720 on test
  (gap above 5 points). Expect a similar loss on new patients, probably more on patients unlike the dataset.
- **Dataset limits.** 5,110 patients, one source, about 5 % positive; `bmi` is missing for 201 patients
  (they have a much higher stroke rate, so a `bmi_missing` flag is kept); the single `Other` gender row is
  set aside (the app's "non-binary" option is scored from the other variables only). See [`docs/DECISIONS.md`](docs/DECISIONS.md).
- **Prototype security.** No authentication; ports are published on `localhost` only.

## Modelling rules

- Main metric: **recall of the positive class**, without a precision collapse. Accuracy is never the
  headline (always answering "no" scores 95 %). Also reported: precision, F1, AUC-ROC, confusion matrix,
  feature importance.
- Stratified 60/20/20 split (seed 42). Model and decision threshold are chosen on validation; the test set
  is looked at once.
- Every preprocessing step is fitted on train only, in one pipeline reused by training and serving.
- At least five MLflow runs with the same metric names. Two families of runs exist and they are **not
  comparable**, so only one of them is ranked:
  - **Validation runs** (`val_*`, `train_val_gap`): each model at its own threshold chosen on validation.
    These are the "five runs" and the only runs the model comparison and the selection rule look at.
  - **Cross-validated runs on train** (`cv_*`, `train_cv_gap`, threshold fixed at 0.5; T12 and T39, see
    DECISIONS §5; the T39 ones are in their own experiment, `ictus-bmi-t39`): they measure the noise between folds and the train–CV gap, and support preprocessing
    choices. They never rank models.

  The final model is picked among the validation runs by a written rule (see "Choosing the final model", T21).

## Random Forest against the logistic regression (T11)

Same split, same preprocessing and same metric names, both with `class_weight="balanced"`, validation at the
default threshold 0.5 (`uv run python -m ictus.models.forest` from `back/`; the test split is not read).

| Model | Recall | Precision | F1 | AUC-ROC | AUC-PR | Train - validation recall |
|---|---|---|---|---|---|---|
| Logistic regression | 0.80 | 0.141 | 0.240 | 0.850 | 0.232 | 0.046 |
| Random Forest, leaves of 20 patients or more | 0.82 | 0.135 | 0.232 | 0.836 | 0.207 | 0.153 |
| Random Forest, full depth (reference) | 0.08 | 0.167 | 0.108 | 0.809 | 0.174 | 0.920 |

- The non-linear model does not change the picture: one stroke more caught (41 of 50 against 40), with more
  false alarms and a lower AUC-ROC and AUC-PR. With 50 strokes in validation, these differences are small.
- **Overfitting alarm:** the forest's recall is 15 points higher on train than on validation, above our
  5 point limit. A full-depth forest memorises the training patients (92 points). The leaf size of 20 was
  fixed before the first run and not searched; tuning is T22.
- Confusion matrix: `reports/figures/forest_confusion_matrix.png`.

### Cross-validation of the baselines (T12)

With about 150 strokes in train, one validation split is a noisy judge. So the two baselines are also
cross-validated: 5 stratified folds on **train only** (validation and test are not read), the whole
pipeline refitted on each fold's training part, at the fixed threshold 0.5. Mean and standard deviation
over the folds (`uv run python -m ictus.models.cross_validation`, add `--log` to log one MLflow run per
model, named `cv-<model>`; an existing run is not logged again, and if it was logged with another split
or other settings the script stops and names what differs, so old numbers never pass for current ones):

| Model | Recall | Precision | AUC-PR | Train - CV recall |
|---|---|---|---|---|
| Logistic regression | 0.792 ± 0.087 | 0.138 | 0.206 ± 0.031 | 0.058 |
| Random Forest (leaves of 20 or more) | 0.785 ± 0.078 | 0.129 | 0.176 ± 0.036 | 0.179 |

- **Recall is noisy.** It moves by about 8 to 9 points from one fold to the next, more than our 5 point
  tolerance, so a single validation recall (50 strokes) should not be over-read.
- **On recall the two models are tied** (0.792 against 0.785, far inside the spread). On AUC-PR the logistic
  regression is ahead by 0.030, about one standard deviation: a hint, not a proof.
- **Overfitting alarm, again.** The forest's train-CV recall gap is 17.9 points, as on validation. The
  logistic regression is at 5.8 points, just above the 5 point limit: small, but flagged.
- These numbers use the default threshold 0.5 and are not comparable with the validation table of T19
  (each model at its own threshold).
## Imbalance and the decision threshold (T14)

Only about 5 % of the patients had a stroke, so the model is told that a missed stroke costs more
(`class_weight="balanced"`) and the cut-off that turns a probability into "stroke / no stroke" is chosen
on **validation** (`uv run python -m ictus.models.imbalance` from `back/`; the test split is not read).

Rule: scan thresholds from 0.01 to 0.99 and keep the one with the **highest recall among those with a
precision of at least 0.15**. The 0.15 floor is a team choice, not a medical one, and stays provisional until
the first results of all models are in. The chosen value is saved in `back/models/threshold.json`. Nothing
reads that file: the model package writes into `config.json` whatever threshold it is given, and the T19
runs (below) choose each model's threshold the same way and pass it in. 0.54 is valid for this logistic
regression only; every model needs its own threshold. The recall/precision curve is in `reports/figures/threshold_curve.png`.

Logistic regression, validation (50 strokes out of about 1,000 patients), seed 42:

| Handling | Threshold | Recall | Precision | F1 | AUC-PR |
|---|---|---|---|---|---|
| none | 0.50 | 0.00 | 0.000 | 0.000 | 0.234 |
| `class_weight` | 0.50 | 0.80 | 0.141 | 0.240 | 0.232 |
| `class_weight` + tuned threshold | 0.54 | 0.80 | 0.156 | 0.261 | 0.232 |
| none + tuned threshold (reference) | 0.06 | 0.78 | 0.152 | 0.254 | 0.234 |

How to read it:

- Without any handling the model never says "stroke" at 0.5 (recall 0): it behaves like "always no".
- `class_weight` and a tuned threshold do almost the same job: both move the cut-off so that the rare class
  is flagged. The ranking quality (AUC-PR) is the same, only the cut-off moves.
- We keep `class_weight` plus the tuned threshold: the same recall as `class_weight` alone, with a precision
  that now clears the floor (0.156 against 0.141).
- The threshold is very sensitive to the floor. Floors from 0.14 to 0.156 all give 0.54 (recall 0.80);
  0.157 already gives 0.59 (recall 0.72) and 0.16 gives 0.63 (recall 0.68). Confirm the floor with this in mind.
- Limits: with 50 strokes in validation, one patient changes recall by 2 points, so 0.54 is a noisy
  choice and the validation numbers are optimistic (the threshold was tuned on them). The honest number is
  the test one, looked at once at the end. These results classify who had a stroke in this dataset; they do
  not prove future risk.

## MLflow runs: logistic regression and Random Forest (T19)

Two of the five runs (the three Keras runs are in the next section). Each model is fitted on train,
gets **its own threshold chosen on validation** (rule of the previous section, precision floor 0.15), and is
logged to the `ictus` experiment with the shared `val_*` metrics and its model package. The test split is
not read.


```bash
# from back/, with MLFLOW_TRACKING_URI set (from the host: http://localhost:5001)
uv run python -m ictus.models.runs          # prints the validation table only
uv run python -m ictus.models.runs --log    # also logs the two runs
```

A run whose name already exists in the experiment is not logged again, so re-running `--log` does not add
duplicates. To redo a run, delete the old one in the MLflow UI first.

| Run | Threshold | Recall | Precision | F1 | AUC-ROC | AUC-PR | Train - validation recall |
|---|---|---|---|---|---|---|---|
| `logistic-regression-balanced` | 0.54 | 0.80 | 0.156 | 0.261 | 0.850 | 0.232 | 0.032 |
| `random-forest-balanced` | 0.59 | 0.66 | 0.158 | 0.255 | 0.836 | 0.207 | **0.239** |

- **Why the forest differs from the T11 table.** T11 compares both models at the fixed threshold 0.5, where
  the forest has recall 0.82 and precision 0.135. Here the forest gets its own threshold: it needs 0.59 to
  reach the precision floor, and recall falls to 0.66. Same model, different cut-off.
- **Overfitting alarm.** The forest's recall is 23.9 points higher on train than on validation, far above
  the 5 point limit. The logistic regression is within it. This is to be addressed in T22 (tuning) and
  weighed in the selection rule (T21), never fixed by looking at the test set.
- **Making the forest simpler does not fix it.** Checked on validation only, nothing logged: larger leaves
  close the gap, but only because the forest learns train less well, and validation AUC-PR drops each time.

  | Forest leaf size | Val AUC-PR | Train recall | Val recall | Gap |
  |---|---|---|---|---|
  | 20 (the logged run) | 0.207 | 0.90 | 0.66 | 0.24 |
  | 50 | 0.197 | 0.77 | 0.64 | 0.13 |
  | 100 | 0.186 | 0.60 | 0.58 | 0.02 |
  | 200 | 0.179 | 0.44 | 0.46 | -0.02 |

  The logistic regression is ahead of the forest on every validation metric. With 50 strokes in validation
  (one patient is 2 recall points), the AUC trend is more reliable than the recall differences.

## MLflow runs: the three Keras runs (T19)

The other three of the five runs. Same rules as above: fitted on train, **own threshold chosen on
validation** (precision floor 0.15), shared `val_*` metrics, model package attached, test split not read.
The variants change **one thing at a time**, so a difference can be traced to its cause.

```bash
# from back/, with MLFLOW_TRACKING_URI set (from the host: http://localhost:5001)
uv run python -m ictus.models.keras_runs          # prints the validation table only
uv run python -m ictus.models.keras_runs --log    # also logs the three runs
```

| Run | Dropout | L2 | `class_weight` |
|---|---|---|---|
| `keras-base` | 0 | 0 | no |
| `keras-class-weight` | 0 | 0 | yes (same "balanced" formula as the sklearn models) |
| `keras-dropout-l2` | 0.3 | 1e-3 | no |

All five runs, validation (50 strokes), seed 42, sorted by AUC-PR. A gap above 0.05 is the flagged alarm:

| Run | Threshold | Recall | Precision | AUC-PR | Train - validation recall |
|---|---|---|---|---|---|
| `keras-dropout-l2` | 0.07 | 0.76 | 0.160 | 0.244 | 0.099 (alarm) |
| `logistic-regression-balanced` | 0.54 | 0.80 | 0.156 | 0.232 | 0.032 |
| `random-forest-balanced` | 0.59 | 0.66 | 0.158 | 0.207 | 0.239 (alarm) |
| `keras-base` | 0.07 | 0.76 | 0.150 | 0.215 | 0.072 (alarm) |
| `keras-class-weight` | 0.49 | 0.46 | 0.154 | 0.164 | 0.533 (alarm) |

- **Class weight does not help here.** `keras-class-weight` is the worst on AUC-PR, which does not depend on
  the threshold, so the weighting made the *ranking* of patients worse, and it overfits the most. The
  validation threshold already corrects the imbalance, so the weighting is partly redundant.
- **Dropout and L2 give the best AUC-PR, and still a flagged gap** (0.099). Regularising helps compared with
  `keras-base` (0.215), but not enough to get under the 5 point limit. Only the logistic regression is within it.
- **No model is proven better yet.** With 50 strokes in validation (one patient is 2 recall points), a
  0.012 AUC-PR difference between `keras-dropout-l2` and the logistic regression is within the noise. Tuning
  (T22) and the selection rule, including how a flagged gap is treated (T21), decide.
- Early stopping watches the validation loss, so validation is also used to stop the training, not only to
  choose the threshold. The test split stays untouched.

### Training curves and the train-validation gap (T15)

`uv run python -m ictus.models.keras_runs --figure` writes `reports/figures/keras_training_curves.png` (only on request, the PNG is tracked): loss and
AUC-PR per epoch, train (solid) against validation (dashed), one column per Keras run. AUC-PR is plotted
instead of recall because recall at the default 0.5 is 0 on both splits; the recall gap in the table above
is measured at each run's own validation threshold.

![Keras training curves](reports/figures/keras_training_curves.png)

- **`keras-base`** (gap 0.072, alarm): the losses stay close, but train AUC-PR keeps rising while the
  validation one flattens after about 10 epochs. It starts to memorise the train set; early stopping fires at epoch 16.
- **`keras-class-weight`** (gap 0.533, alarm): the clearest case. Train AUC-PR climbs to 0.58 while the
  validation one *falls* from 0.23 to 0.16. The weighted loss keeps pushing the network to fit the few
  train strokes, which does not carry over to validation.
- **`keras-dropout-l2`** (gap 0.099, alarm): the validation curves are the flattest and the best (AUC-PR 0.24),
  but train AUC-PR is noisy and higher (dropout is on while training). The gap is reduced, not closed.
- All three gaps are above 5 points and stay flagged; none is tuned away. Validation has only 50 strokes,
  so recall differences of a few points are noise. Tuning (T22) and the selection rule (T21) decide what to do with them.

## Tuning the Keras network with Optuna (T22)

Optuna searches the Keras settings on **validation only** (the test split is never loaded). The
objective is the **validation AUC-PR**, which does not depend on the threshold; each trial then gets its
own threshold on validation (`choose_threshold`, precision floor 0.15), like every other run.

```bash
# from back/, MLFLOW_TRACKING_URI set; Optuna is in the `train` dependency group, not in the API image
uv run --group train python -m ictus.tune                        # 30 trials, 30 minutes at most
uv run --group train python -m ictus.tune --trials 5 --timeout 300   # a short try
```

**Search space** (also stored as the `search_space` param of the parent run):

| Setting | Range |
|---|---|
| `units` | (32, 16), (64, 32) or (128, 64) |
| `dropout` | 0.0 to 0.5 |
| `l2` | 1e-5 to 1e-2 (log scale) |
| `learning_rate` | 1e-4 to 1e-2 (log scale) |
| `class_weight` | yes or no (kept although it hurt in T19, so the search confirms or rejects it) |
| `batch_size` | fixed at 64 |

**Budget and pruning.** 30 trials, 30 minutes at most, `TPESampler(seed=42)`, `MedianPruner`
(5 start-up trials, 5 warm-up epochs). A small Keras callback reports the validation AUC-PR after each
epoch and stops a trial that is clearly below the median.

**MLflow.** One parent run `keras-optuna` carries the best trial's `val_*` metrics (same names as every run,
including `train_val_gap`), its model package, the search space, the trial counts and the time used, so the
comparison can rank it like the other runs. Each trial is a child run (tag `optuna_state`): a finished trial has the
same metrics and a package; a pruned trial only has `pruned_at_epoch` and `last_auc_pr`, and has no `val_*`
metric, so it can never be ranked. The parent also has a `trials.csv` artifact.

**What happened** (logged run: 30 trials in 921 s, 17 finished, 13 pruned, best trial #3):

| Run | Threshold | Recall | Precision | AUC-PR | Train - validation recall |
|---|---|---|---|---|---|
| `keras-dropout-l2` (untuned) | 0.07 | 0.76 | 0.160 | 0.244 | 0.099 (alarm) |
| `keras-optuna` (best trial) | 0.06 | 0.76 | 0.156 | 0.247 | 0.112 (alarm) |

Best settings: units (64, 32), dropout 0.26, L2 6e-4, learning rate 1.2e-4, no class weight.

- **Tuning did not help in any way that can be told apart from noise.** AUC-PR is +0.003, recall is the same
  (38 of 50 strokes), precision is 0.004 lower and the train-validation gap is *larger* (0.112 against 0.099).
  One patient moves recall by 2 points, so none of these differences is meaningful.
- **The search found a plateau, not a better region.** The 17 finished trials have a validation AUC-PR
  between 0.194 and 0.247, and the untuned model (0.244) is inside that range. Ten of the 17 are
  within 0.02 of the best.
- **Class weight stays rejected for ranking.** 15 of the 17 finished trials used it and none beat the best
  trial without it (0.247); the best with it is 0.244 (trial #28). Only two finished trials had no class
  weight, so this is a weak confirmation, not a proof. A weighted trial ends with a threshold between 0.4 and 0.63,
  an unweighted one 0.06 to 0.07.
- **The best of 17 is optimistic.** Picking the maximum on validation also picks some of its noise (50
  strokes), so the 0.247 is probably a little too high, which makes the "no gain" conclusion stronger.
- **The gap alarm is reported, not tuned away.** Both runs above have a train-validation gap over 0.05, and
  the search did not use the gap, to avoid tuning against it. It is for the selection rule (T21) to decide how
  a flagged gap is treated.
- Validation is used three times here: early stopping, the pruning and the choice of the best trial. The
  test split is still untouched; T23 looks at it once.
## Comparison table: baselines against Keras (T16)

One table, generated from the MLflow runs (never typed by hand): the five validation runs, the same `val_*`
metric names and the same validation split, each model at its own validation threshold. No test metric
appears. The best value of each column is in bold (for the gap, the one closest to 0).

It needs the five T19 runs logged in the MLflow you point to (`MissingRunsError` otherwise); the table below
was generated from the runs of the local MLflow of the author, so other clones may differ slightly.

```bash
# from back/, with MLFLOW_TRACKING_URI set (from the host: http://localhost:5001)
uv run python -m ictus.models.comparison           # prints the table
uv run python -m ictus.models.comparison --write   # also writes reports/model_comparison.md
```

| Model | Threshold | Recall | Precision | F1 | AUC-ROC | AUC-PR | Train - validation recall |
|---|---|---|---|---|---|---|---|
| logistic-regression-balanced | 0.54 | **0.800** | 0.156 | 0.261 | 0.850 | 0.232 | **0.032** |
| random-forest-balanced | 0.59 | 0.660 | 0.158 | 0.255 | 0.836 | 0.207 | 0.239 |
| keras-base | 0.07 | 0.760 | 0.150 | 0.251 | **0.851** | 0.215 | 0.072 |
| keras-class-weight | 0.49 | 0.460 | 0.154 | 0.231 | 0.804 | 0.164 | 0.533 |
| keras-dropout-l2 | 0.07 | 0.760 | **0.160** | **0.265** | 0.848 | **0.244** | 0.099 |

- **The Keras network does not beat the logistic regression on recall** (0.76 against 0.80 at the same
  precision floor), the metric that matters most here. It wins only on F1 and AUC-PR, by margins that
  are within the noise of 50 validation strokes (one patient is 2 recall points).
- Only the logistic regression stays under the 0.05 train-validation gap; the other four are flagged.
- The choice of the final model is the selection rule of T21, not this table.

## Choosing the final model (T21)

**The rule.** Only validation numbers are used; the test split is not read. Candidates are the five
validation runs plus the best tuned run (`keras-optuna`, the parent run; its child trials are not ranked).

1. Keep the candidates whose validation **precision is at least 0.15** (the floor).
2. Among them, the **highest validation recall** wins.
3. A tie in recall is broken by the **higher validation AUC-PR**.
4. A flagged train-validation gap (> 0.05) does **not** exclude a model: it is reported next to the winner,
   and it must be explained if the winner has one.
5. If nobody reaches the floor, the README says so and the floor is discussed, never lowered silently.

The rule is coded in `ictus.models.selection` (`uv run python -m ictus.models.selection` from `back/`, with
`MLFLOW_TRACKING_URI` set; it prints the ranking and the run id).

| Run | Run id | Recall | Precision | AUC-PR | Train - validation recall | Result |
|---|---|---|---|---|---|---|
| `logistic-regression-balanced` | `7c44c1829392420fb2c777d9b7c5a287` | **0.800** | 0.156 | 0.232 | 0.032 | **selected** |
| `keras-optuna` | `25b48ff5a39a4608a54a3c5aeeae72be` | 0.760 | 0.156 | 0.247 | 0.112 (alarm) | recall 0.04 lower |
| `keras-dropout-l2` | `077e111899724befaa83eac89fd5fe5c` | 0.760 | 0.160 | 0.244 | 0.099 (alarm) | recall 0.04 lower |
| `keras-base` | `2edaf6f609884f32b930db8d2f3e205c` | 0.760 | 0.150 | 0.215 | 0.072 (alarm) | recall 0.04 lower |
| `random-forest-balanced` | `ca2fe6ec65634a168bfac030c4aebcd9` | 0.660 | 0.158 | 0.207 | 0.239 (alarm) | recall 0.14 lower |
| `keras-class-weight` | `6a8122ccff9140b090717018a7178a02` | 0.460 | 0.154 | 0.164 | 0.533 (alarm) | recall 0.34 lower |

The reference runs were logged from the Docker container (Python 3.12). Outside it, the Random Forest
AUC-PR differs by about 0.01 (0.216 on macOS against 0.207 here).

**Final model: the balanced logistic regression, run `7c44c1829392420fb2c777d9b7c5a287`**, threshold 0.54
(the one stored in `back/models/threshold.json`). All six candidates meet the floor, so it is the recall that
decides, with no tie. It is also the only candidate without a train-validation alarm.

- **The margin is small and the README says so.** 0.80 against 0.76 is 40 against 38 of the 50 validation
  strokes: two patients, so no model is clearly better on recall (AUC-ROC is 0.850 for the logistic
  regression and 0.851 for `keras-base`). The recall rule, the 0.15 floor and the AUC-PR tie-break date
  from 2026-12-09 (`docs/DECISIONS.md`), before the runs; the clause on the train-validation gap and the
  `keras-optuna` candidate were written in this section, after seeing the results. The winner would be the
  same if the flagged models were excluded. What separates the logistic regression is the gap (0.032
  against 0.07 to 0.53) and its simplicity, which the rule itself does not weigh.
- **Tuning did not change the choice.** The Optuna run does not beat the logistic regression on recall (see the
  T22 section); it was ranked with the others, as the rule requires.
- **The floor stays at 0.15** (confirmed on the first results, reason in `docs/DECISIONS.md` §5). Every run ends
  with a precision between 0.150 and 0.160, because each threshold is the one with the most recall that still
  reaches the floor: the floor sets the operating point. At 0.15 about six alerts out of seven are false, which
  is three times the 5 % base rate; lowering it after seeing validation would be tuning against it.

## Workflow

`main` (stable) <- `dev` (integration) <- feature branches (`feat/...`, `docs/...`). Pull requests target
`dev`, are reviewed by the other teammate, and use Conventional Commits. One issue per task on the board,
one OpenSpec change per task (`openspec/changes/<issue>-tNN-slug`).
