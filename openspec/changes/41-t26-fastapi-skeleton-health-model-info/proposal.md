# Proposal

## Why

GitHub issue #41 (T26): Lets the front-end and Docker work start before the real model is ready.

## What Changes

- Create the FastAPI app with `/health`, `/model-info`, Pydantic request/response schemas, CORS and Swagger, using a dummy model until the package exists.

## Capabilities

### New Capabilities
- `prediction-api`: HTTP API exposing health, model information and predictions with validated input.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #41 (T26) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #10 (US8)
- Depends on: #18 (T03), #24 (T09)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Real model loading (see the predict task).
