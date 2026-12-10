# Ictus MLOps: stroke-risk classification prototype

Prototype for hospital F5 (IA School P5, Neural Networks and MLOps). It classifies whether a patient
profile resembles patients who had a stroke, using a scikit-learn baseline and a Keras dense network,
tracked with MLflow and served through a FastAPI API with a Streamlit front-end.

> **Limits.** The dataset says whether a patient *had* a stroke, not what happens next. Results are a
> classification, never a proven future risk. Never enter real patient data in the app.

Team: Charlotte ([@Charlottedoulcet](https://github.com/Charlottedoulcet)) and Manon ([@ManonChab](https://github.com/ManonChab)).
Assignment: [`briefing.md`](briefing.md) (Spanish). Team decisions: [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Status

Work in progress. Done: repo and board, short EDA, Python project skeleton, data loader and stratified split.
To come: preprocessing, baselines, Keras network, MLflow runs, API, Streamlit, Docker, PostgreSQL,
Render deployment. The plan is on the [board](https://github.com/orgs/IA-P1-BCN/projects/78).

## Data

[Kaggle "Stroke Prediction Dataset"](https://www.kaggle.com/datasets/fedesoriano/stroke-prediction-dataset)
(fedesoriano): 5,110 patients, about 5 % positive (249 strokes). Download
`healthcare-dataset-stroke-data.csv` and put it in `data/` (the folder is git-ignored, never commit the CSV).
`bmi` contains `N/A` text for 201 patients.

## Requirements

- [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you; the project pins `>=3.12,<3.13`).
- Docker, later, for the full stack.

## Install

```bash
git clone git@github.com:IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon.git
cd P5_Ictus_MLOps_Charlotte-Manon/back
uv sync                 # creates .venv from uv.lock, same versions for everyone
cp ../.env.example ../.env   # then adjust the values
```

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

## Project layout

```
back/
  pyproject.toml, uv.lock      # project and pinned dependencies
  src/ictus/                   # ML package (split, preprocessing, models, training, evaluation, packaging)
  tests/
notebooks/                     # 01_eda.ipynb (committed without outputs)
docs/DECISIONS.md              # confirmed team decisions
openspec/                      # one spec change per board task
data/                          # CSV, git-ignored
```

Planned: `back/api/` (FastAPI, `/health` and `/predict`), `back/alembic/` (PostgreSQL migrations),
`front/streamlit/`, `docker-compose.yml`, `reports/`.

## Environment variables

Listed with placeholder values in [`.env.example`](.env.example): PostgreSQL, MLflow tracking server,
registered model URI, API URL and allowed origins. `.env` is git-ignored; never commit secrets.

## Modelling rules

- Main metric: **recall of the positive class**, without a precision collapse. Accuracy is never the
  headline (always answering "no" scores 95 %). Also reported: precision, F1, AUC-ROC, confusion matrix,
  feature importance.
- Stratified 60/20/20 split (seed 42). Model and decision threshold are chosen on validation; the test set
  is looked at once.
- Every preprocessing step is fitted on train only, in one pipeline reused by training and serving.
- At least five MLflow runs with the same metric names; the final model is picked by a written rule
  (to be added here once decided).

## Workflow

`main` (stable) <- `dev` (integration) <- feature branches (`feat/...`, `docs/...`). Pull requests target
`dev`, are reviewed by the other teammate, and use Conventional Commits. One issue per task on the board,
one OpenSpec change per task (`openspec/changes/<issue>-tNN-slug`).
