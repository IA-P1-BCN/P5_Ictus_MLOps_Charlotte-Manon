# Tasks

## 1. T39 acceptance criteria (#73)

> Mirror of the acceptance criteria of issue #73. Tick them on the issue, not here.

- [ ] 1.1 Decision rule confirmed before the first run (verify: design.md no longer says "to confirm")
- [ ] 1.2 Four runs logged in MLflow with the shared metrics, tags and a model package each (verify: MLflow UI). If T18 or T20 is not ready, decide right after T10 from this task's own cross-validation and log the four runs afterwards
- [ ] 1.3 Imputer and scaler fitted inside the train folds only (verify: pytest)
- [ ] 1.4 AUC-PR (mean and standard deviation across folds) and recall at precision >= 0.15 (pooled out-of-fold) compared in a table (verify: the table)
- [ ] 1.5 Winner and reason written in DECISIONS 4b, and set as the preprocessor default (verify: diff)
