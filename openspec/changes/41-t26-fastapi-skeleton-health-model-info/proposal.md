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

Owner: Charlottedoulcet. Part of the user story linked in issue #41. Closes #41 when merged.
