## What

<!-- One or two lines: what changes and why. -->

## Linked issue

Closes #

## Checklist

- [ ] The PR targets `dev` (never `main`)
- [ ] Acceptance criteria of the issue are met (ticked on the issue)
- [ ] Metrics are logged to MLflow with the same names as the other runs (if the PR trains a model)
- [ ] The test set was not used to choose the model or the threshold
- [ ] `pytest` run locally in the dev container
- [ ] Docs updated if behaviour or the model package changed
- [ ] No secrets or data committed (only `.env.example`)
- [ ] The other teammate is requested as reviewer
