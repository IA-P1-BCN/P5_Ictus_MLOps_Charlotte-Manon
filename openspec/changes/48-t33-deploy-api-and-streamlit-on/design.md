# Design

## Context

See proposal.md. Project decisions are in `docs/DECISIONS.md`; this change must follow them.

## Goals / Non-Goals

**Goals:**
- Deliver the behaviour of the spec in this change and tick the acceptance criteria of issue #48.

**Non-Goals:**
- Anything owned by another task of the same user story.

## Decisions

- No TensorFlow in the deployed API, model exported into the image (`docs/DECISIONS.md`, 2026-12-16).
  Set aside: ONNX export, a paid plan, an MLflow server on Render.
- Both services follow `dev`; `API_URL` is typed by hand because Render suffixes the host names.

## Risks / Trade-offs

- Free services sleep: open the app before a demo.
- The free database expires after 30 days: check the date before a demo.
- A failed save does not fail `/predict`: read the table to check persistence.
