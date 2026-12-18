# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Stroke-risk **classification** prototype for hospital F5 (IA School P5, Neural Networks and MLOps). The full assignment (Spanish) is `briefing.md`; read it before planning. Dataset: Kaggle `fedesoriano` Stroke Prediction, 5,110 patients, ~5 % positive, at `data/healthcare-dataset-stroke-data.csv` (git-ignored, never commit it; `bmi` has `N/A` strings, 201 of them).

- **Target level: advanced** = the briefing's 🟢 essential + 🟡 medium + 🟠 advanced tiers (Dockerized app, DB storing inputs and predictions, public deploy, e.g. Render). 
- Milestones are sequential: repo/Kanban/short EDA/sklearn baseline → Keras dense net vs baseline → ≥5 MLflow experiments → usable app → README, report, rehearsed demo.
- Serving: **Streamlit** for now (a better front-end comes after the project is done). The briefing's advanced tier says "dockerized *API*", so a FastAPI `/health` + `/predict` will probably be needed for that item; confirm with the team before building it.
- The dataset says whether a patient *had* a stroke, not what happens next: describe results as classification, never as proven future risk.

## Modelling rules (they are graded)

- Main metric is **recall of the positive class** without a precision collapse. Never report accuracy as the headline (always-"no" scores 95 %). Report recall, precision, F1, AUC-ROC, confusion matrix and feature importance on test.
- Handle the imbalance explicitly (`class_weight`, oversampling or threshold tuning) and justify it.
- Model **and threshold** are chosen on validation; the **test set is looked at once**. Report the train–test gap; > 5 points is a flagged alarm to explain, never a number to tune against test.
- Fit every preprocessing step (imputer, scaler, encoder) on train only, inside one reusable function/pipeline, to avoid leakage. The `bmi` imputation is the known trap: missing-BMI patients have a much higher stroke rate (19.9 % vs 4.3 %). Decided: median placeholder (train only) **plus** a `bmi_missing` flag column (confirmed by the T39 comparison, `docs/DECISIONS.md` §4c). The other EDA-driven preprocessing rules (glucose flag, gender, work_type) are in `docs/DECISIONS.md` §4b.
- MLflow: ≥5 runs, **always the same metric names**, and each run logs the model package (model + preprocessing + config). The README must state the rule used to pick the final model.
- The model package that the app loads must be the same artefact MLflow registered, not a re-trained copy.

## Layout

Existing: `notebooks/01_eda.ipynb` (Intro / Loading / Exploration / Cleaning decisions / Analysis / Conclusion done; every stroke-related view runs on the train split; the closing reflection is still to be written by the team), `data/`, `briefing.md`.
Chosen structure (`docs/DECISIONS.md` §9, **not** the briefing's suggested one; built so far: `back/` skeleton (T03), `back/api/` FastAPI serving `/predict` (T26, T27), `back/src/ictus/packaging.py` model package (T20), `back/Dockerfile`, `docker-compose.yml`, `front/streamlit/` patient form (T28), `back/Dockerfile.render` and `render.yaml` (T33); the rest is not created yet): `back/` (`pyproject.toml`, `uv.lock`, `src/ictus/` ML package: config, data/split, preprocessing, models, train, evaluate, tune, packaging; `api/` FastAPI + `db/`; `alembic/`; `tests/`; `models/`; `Dockerfile`), `front/streamlit/` (and `front/react/` later), `notebooks/`, `reports/figures/`, `docs/`, `docker-compose.yml`, `.github/workflows/ci.yml`. Briefing mapping: `src/` → `back/src/ictus/`, `api/` → `back/api/`, `modelos/` → `back/models/`.
Keep one preprocessing code path used by training **and** serving; a second copy in the app is the classic train/serve skew bug.
Notebooks are committed **stripped** (`nbstripout`); the rendered EDA goes to `reports/` as HTML.

## Commands

From `back/` (Python 3.12, uv): `uv sync` · `uv run pytest` · `uv run ruff check . && uv run ruff format --check .` (`uv run ruff format .` to fix).
From the root: `docker compose up --build -d` (postgres, mlflow, api, streamlit; needs `.env` from `.env.example`) · `docker compose ps` · `docker compose logs <service>` · `docker compose down` (`-v` also deletes the data volumes).
Migrations (app database): the `api` container runs `alembic upgrade head` at startup; by hand, in that container because Postgres is not published on the host: `docker compose exec api alembic upgrade head` (`downgrade base` to undo). `DATABASE_URL` is built by compose from `POSTGRES_USER/PASSWORD/DB`: do not put it in `.env`.
Local URLs: Streamlit `localhost:8501`, API Swagger `localhost:8000/docs`, MLflow `localhost:5001` (not 5000: macOS AirPlay uses it). Postgres is not published on the host.
The `api` and `mlflow` services share one image (`back/Dockerfile`); `front/streamlit/` has its own `pyproject.toml` and `uv.lock`.
Public deploy on Render, from `dev`: see README "Deploy on Render" (URLs, setup, limits).

## Git and workflow

- Branches: `main` (stable) ← `dev` (integration) ← feature branches (`docs/…`, `feat/…`). **PRs target `dev`, never `main`**; request the other teammate as reviewer. Template: `.github/pull_request_template.md`.
- Commit messages: Conventional Commits (`feat:`, `fix:`, `docs:`, …). Each member is evaluated individually, including commit history, so commit your own work with clear messages.
- Board: https://github.com/orgs/IA-P1-BCN/projects/78 (Status: 📥 Handoff / Backlog / Ready / In progress / In review / Done). One issue per task, `Closes #N` in the PR.
- **OpenSpec** (same as P4): config in `openspec/config.yaml`, one change per task issue named `<issue-number>-slug`, driven by the `/opsx:*` commands (`propose`, `apply`, `explore`, `sync`, `update`, `archive`). Status lives on the board, never in OpenSpec; acceptance criteria are ticked on the issue, not in `tasks.md`.

## Teammate handoff

Before starting work on any board task (#N), use the `handoff` skill to check the open points assigned to you (one issue per point, label `handoff`). When you find something that affects a teammate's task, propose a point (new `handoff` issue) to the user with the same skill; never send one without their confirmation. A sent point sits in the shared **📥 Handoff** column (both teammates' points go there; the assignee tells whose), moves to **In progress** when picked up, and is archived when closed.

**PR reviews:** the findings of every PR review (`/code-review`, "review PR N") are delivered as `handoff` issues assigned to the PR author, never as PR comments or chat-only. Section 5 of the `handoff` skill has the procedure.

The `handoff` skill's team table still says the Manon/Charlotte task split is "to be defined": fill it in once agreed. The `handoff` label does not exist yet in this repo's label list; create it (`gh label create handoff`) before the first point.
