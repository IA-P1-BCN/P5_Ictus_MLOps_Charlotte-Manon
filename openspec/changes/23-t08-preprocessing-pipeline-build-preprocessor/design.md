# Design

## Context

See proposal.md. Project decisions are in `docs/DECISIONS.md` §4b and the interface is
`docs/tech.md` §1; this change follows them.

## Goals / Non-Goals

**Goals:**
- Deliver the behaviour of the spec in this change and tick the acceptance criteria of issue #23.

**Non-Goals:**
- Anything owned by another task of the same user story.
- Checking allowed values and ranges: the API does that.

## Decisions

- **One `Pipeline` in `ictus.preprocessing`, three steps**: derived fields (pick the ten fields by
  name, add the flags), encoding (`ColumnTransformer`), `bmi` filling.
- **Filling after encoding.** KNN needs the other variables as scaled numbers. `StandardScaler`
  ignores blank values when fitted, so the median option shares the same steps. Alternative:
  fill first with `SimpleImputer`, rejected because KNN would need a second encoding.
- **KNN distance** uses the scaled `age` and `avg_glucose_level` and the 0/1 health columns
  (`hypertension`, `heart_disease`, `high_glucose`). The 11 one-hot columns are left out because
  together they outweighed age and glucose (#86). `bmi_missing` and the target are never inputs.
- **An absent `bmi` column is an error**, like any other field. An unknown value is a blank: the API
  fills an omitted `bmi` with null before calling the package (#87).
- **`Never_worked` is not a listed category**, so it encodes as all zeros. It was first merged
  into `children`, which would score an adult who never worked as a child.
- **Categories are listed in the code**, so a small training fold cannot change the output columns.
  A value outside the list encodes as all zeros. Alternative: learn them from train, rejected
  because the contract fixes the columns.
- **Own small `BmiImputer`** over a nested `ColumnTransformer`: it fills one column and keeps the
  column order of the contract.

## Risks / Trade-offs

- A saved preprocessor refers to the classes of `ictus.preprocessing` → the model package (T20)
  must ship the `ictus` package with it (`log_cv_run` already takes `package_dir`).
- A new category in future data is silently scored as "none of them" → the API rejects values
  outside the allowed ones.
