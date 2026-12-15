# The database (T31): what is this for?

**In one sentence:** the app keeps a table `predictions` in PostgreSQL, where every question asked to the model and
its answer can be stored; the table is created and versioned by an Alembic migration, so the same schema exists
everywhere (tests, Docker, Render).

Files: `back/api/db/models.py` (the table), `back/api/db/settings.py` (where the database is),
`back/alembic/` + `back/alembic.ini` (the migrations) · Tests: `back/tests/test_db.py`.

**T31 created the table; T32 fills it:** `/predict` writes one row per valid call (see `api.md` section 4).

**How to read the boxes:** normal text explains, text in `code` names a file, a function, a table or a variable.

**Colour legend (same as the other diagrams)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (a table, a row, a file) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something **decided in the code** that the database must follow (the schema) |
| 🟥 Red | an error or a refusal |

---

## 1. Where the database sits in the stack

```mermaid
flowchart LR
    ST["📱 Streamlit<br/>(the form)"]
    API["⚙️ api<br/>FastAPI /predict"]
    PG[("🗄️ postgres<br/>ONE instance")]
    APPDB["database POSTGRES_DB<br/><br/>table predictions (T31)<br/>table alembic_version"]
    MLDB["database mlflow<br/><br/>runs, metrics, registry<br/>(MLflow manages it)"]
    ML["📊 mlflow server"]

    ST -- "patient fields" --> API
    API -- "T32: one row per valid call" --> APPDB
    ML --> MLDB
    PG --- APPDB
    PG --- MLDB

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    class APPDB,MLDB,PG data
    class ST,API,ML step
```

**Two databases, one instance.** One container is cheaper than two, and the two databases never mix: MLflow keeps
its own tables in `mlflow`, the app keeps its own in `POSTGRES_DB`. `docker/postgres/init-mlflow-db.sh` creates
`mlflow` the first time the volume is empty (T30). T31 only touches the app database.

---

## 2. The table `predictions`

One row = one question asked to the model, with its answer.

| Column | Type in PostgreSQL | Empty allowed? | Content |
|---|---|---|---|
| `id` | integer, auto-increment | no | row number, primary key |
| `created_at` | timestamp with time zone | no | filled **by the database** (`now()`), not by Python |
| `gender` | text | no | the patient field as sent |
| `age` | double precision | no | |
| `hypertension` | integer | no | 0 or 1 |
| `heart_disease` | integer | no | 0 or 1 |
| `ever_married` | text | no | |
| `work_type` | text | no | |
| `Residence_type` | text | no | (capital R, like the dataset column) |
| `avg_glucose_level` | double precision | no | |
| `bmi` | double precision | **yes** | empty when the patient does not know it |
| `smoking_status` | text | no | |
| `probability` | double precision | no | the model's score |
| `label` | integer | no | 0 or 1 |
| `threshold` | double precision | no | the threshold used for this answer |
| `model_version` | text | no | which model answered |

**Why one column per patient field, and not one JSON blob?** Columns can be filtered and counted
(`WHERE age > 60`, `GROUP BY work_type`), and the database refuses a missing field. A blob accepts anything.
The names are the dataset columns, taken from `RAW_FIELDS`: a test compares them, so if the preprocessing gets a
new field, the test breaks and reminds us to add the column.

**Why store the threshold and the model version in every row?** The threshold and the model change over time. Without
them, a row from last month cannot be explained once a new model is in place.

**Why `bmi` is the only nullable column.** An unknown BMI is a normal case (201 patients in the dataset, and the
form accepts it). Every other field is required by the API, so the database requires it too.

**What the table does NOT store:** the real outcome (did the patient have a stroke?). It stores what the model
said, not what happened, so it cannot be used to measure the model in production (`docs/DECISIONS.md` §4b).

---

## 3. The safety rules inside the table

Pydantic (the API) and the package already check the values. The database is the **last net**: if a future bug
sends `label = 2`, the database refuses instead of storing a wrong number that nobody notices.

```mermaid
flowchart TD
    ROW["📥 a row to insert"]
    Q1{"probability<br/>filled?"}
    Q2{"label, hypertension and<br/>heart_disease IN (0, 1)?<br/>one rule each"}
    Q3{"probability between 0 and 1?<br/>ck_predictions_probability"}
    Q4{"threshold between 0 and 1?<br/>ck_predictions_threshold"}
    OK["✅ stored, id and created_at<br/>are filled by the database"]
    E["❌ IntegrityError<br/>the row is NOT stored,<br/>the message names the rule"]

    ROW --> Q1
    Q1 -- yes --> Q2
    Q2 -- yes --> Q3
    Q3 -- yes --> Q4
    Q4 -- yes --> OK
    Q1 -- no --> E
    Q2 -- no --> E
    Q3 -- no --> E
    Q4 -- no --> E

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class ROW,OK data
    class Q1,Q2,Q3,Q4 check
    class E err
```

The same applies to every other column that is `NOT NULL` (all except `bmi`). The five `CHECK` rules have **names**:
the error message says which rule was broken, and the migration can drop them by name.

---

## 4. Model, migration, table: who does what

```mermaid
flowchart LR
    M["🟪 api/db/models.py<br/><br/>class Prediction<br/>the schema as Python code"]
    MIG["🟩 alembic/versions/<br/>0001_create_predictions.py<br/><br/>upgrade: create_table<br/>downgrade: drop_table"]
    CMD["alembic upgrade head"]
    T[("🗄️ table predictions<br/>in PostgreSQL")]
    V[("table alembic_version<br/>'0001'")]

    M -. "must stay identical<br/>(a test compares them)" .- MIG
    CMD -- "runs" --> MIG
    MIG --> T
    MIG --> V

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    class T,V data
    class MIG,CMD step
    class M learn
```

- **The model** (`Prediction`) is the schema written as a Python class. `/predict` uses it to write each row (T32).
- **The migration** is a versioned script: `upgrade` builds the table, `downgrade` removes it. It is written by
  hand so it stays readable. Think of it as a **git history for the database structure**.
- **`alembic_version`** is a one-row table that Alembic creates to remember which migration was applied. That is
  how `upgrade head` knows what is left to do, and does nothing if the database is already up to date.
- **Why not `Base.metadata.create_all()` at startup?** It creates missing tables but never changes an existing one,
  and it cannot go back. When a column is added later, a migration will do it without losing the stored rows.

**Two guards keep the model and the migration identical:**
1. `test_the_migration_and_the_model_have_not_drifted_apart` asks Alembic to compare the migrated database with
   the model. It already caught one real difference (`Float` in the migration, `Double` in the model).
2. `test_the_migration_gives_the_same_columns_as_the_model` compares the column names and the nullable ones.

---

## 5. Applying and undoing the migration

```mermaid
flowchart TD
    A["empty database<br/>(no table)"]
    B["alembic upgrade head<br/><br/>creates predictions<br/>and alembic_version = '0001'"]
    C["database at version 0001"]
    D["alembic upgrade head again<br/><br/>nothing to do"]
    E["alembic downgrade base<br/><br/>drops predictions<br/>(alembic_version stays, empty)"]

    A --> B --> C
    C --> D --> C
    C --> E --> A

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    class A,C data
    class B,D,E step
```

`downgrade` deletes the table **and the rows in it**. It is for development, never something to run on a database
that holds real predictions.

**The command, inside Docker:** the `api` container runs `alembic upgrade head` by itself before it starts
(`CMD` in `back/Dockerfile`). By hand: `docker compose exec api alembic upgrade head`. It runs in the `api` container
because Postgres is not published on the Mac: the name `postgres` only exists inside the Docker network.

---

## 6. Where the database address comes from (`DATABASE_URL`)

```mermaid
flowchart LR
    ENV[".env<br/><br/>POSTGRES_USER<br/>POSTGRES_PASSWORD<br/>POSTGRES_DB"]
    COMP["docker-compose.yml<br/>service api<br/><br/>DATABASE_URL =<br/>postgresql+psycopg://USER:PASSWORD<br/>@postgres:5432/DB"]
    FN["database_url()<br/>api/db/settings.py"]
    Q{"DATABASE_URL<br/>set and not empty?"}
    ERR["❌ RuntimeError<br/>'DATABASE_URL is not set.<br/>Copy .env.example to .env ...'"]
    USE["alembic/env.py<br/>creates the connection"]

    ENV --> COMP --> FN --> Q
    Q -- yes --> USE
    Q -- no --> ERR

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class ENV data
    class COMP,FN,USE step
    class Q check
    class ERR err
```

- **`DATABASE_URL` is not written in `.env`.** Compose builds it from the three `POSTGRES_*` variables, so the
  password exists in one place only. A `DATABASE_URL` line in `.env` would be ignored.
- **`postgres` in the URL is the service name**, not an internet address. It only works inside Docker.
- **One function, one rule.** Alembic and the API (`get_engine()` in `main.py`, T32) both use `database_url()`. The error message
  never contains the password (the example URL in it is made up).

---

## 7. The pieces of the code, in plain words

| Name in the code | In plain words |
|---|---|
| `Base` | the parent class of every table of the app (SQLAlchemy needs it to list the tables) |
| `Prediction` | the table `predictions`, as a Python class |
| `database_url()` | gives the database address, or stops with a clear message (the API catches that stop when saving, and logs it) |
| `alembic.ini` | says where the migrations are; `prepend_sys_path = .` lets the command find the `api` package in the container |
| `alembic/env.py` | connects to the database with `database_url()` and gives the model to Alembic |
| `alembic/versions/0001_…` | the first migration: creates / drops the table |
| `alembic/script.py.mako` | the template of the next migrations (`alembic revision -m "..."`) |
| `server_default=func.now()` | "the database fills this column with the current time" |
| `CheckConstraint(..., name=…)` | a rule the database enforces on every insert |

## 8. The tests that guard each rule (`back/tests/test_db.py`)

They run on an in-memory SQLite database (fast, no Docker). SQLite enforces `NOT NULL` and `CHECK` like
PostgreSQL. The PostgreSQL behaviour was checked by hand (below).

| Rule | Test |
|---|---|
| the table is named `predictions` | `test_the_table_is_called_predictions` |
| columns = the 10 patient fields + the 4 result fields + `id` + `created_at` | `test_columns_are_the_patient_fields_the_result_an_id_and_a_timestamp` |
| only `bmi` may be empty | `test_only_bmi_may_be_empty` |
| a complete row is stored with an id and a timestamp | `test_a_complete_row_is_stored_with_a_timestamp` |
| an unknown `bmi` is accepted | `test_a_row_without_bmi_is_accepted` |
| a row without `probability` is refused | `test_a_row_without_probability_is_rejected` |
| `label`, `probability`, `threshold` out of range are refused | `test_a_label_or_a_probability_or_a_threshold_out_of_range_is_rejected` |
| the migration creates the table on an empty database | `test_the_migration_creates_the_table_on_an_empty_database` |
| the migrated table has the model's columns | `test_the_migration_gives_the_same_columns_as_the_model` |
| the downgrade removes the table | `test_the_downgrade_removes_the_table` |
| the migrated table also refuses a bad `label` | `test_the_migrated_table_refuses_an_out_of_range_label` |
| model and migration have not drifted apart | `test_the_migration_and_the_model_have_not_drifted_apart` |
| the URL is read from the environment | `test_the_url_is_read_from_the_environment` |
| a missing or empty URL gives a clear message | `test_a_missing_or_empty_url_fails_with_a_clear_message` |
| Alembic without the URL gives the same message | `test_alembic_without_the_url_fails_with_the_same_message` |

**Checked by hand on the real PostgreSQL 17 (Docker, 2026-12-13):** `alembic upgrade head` creates the table;
a valid row with a null `bmi` is stored; a row without `probability`, with `label = 2` or with
`probability = 1.5` is refused with the name of the rule; `downgrade base` then `upgrade head` gives the table
back; the `mlflow` database is untouched. This run also found a bug SQLite could not show: inside the container
the `alembic` command did not find the `api` package, fixed with `prepend_sys_path = .`.

## 9. What comes next

| Ticket | What it adds |
|---|---|
| T32 (done) | `/predict` writes one row per valid call, stores nothing for an invalid one, and logs a database failure without breaking the answer. Tests: `back/tests/test_api.py`, section "T32" |
| T33 | deploy on Render; the migration already runs at API start, so nobody has to type the command there |
