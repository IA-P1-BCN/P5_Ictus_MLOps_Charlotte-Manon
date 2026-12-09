# Proposal

## Why

GitHub issue #48 (T33): Public demo.

## What Changes

- Deploy two services on Render (API and Streamlit) with a managed Postgres; try `tensorflow-cpu` first, ONNX export only if the image or start-up is too heavy.

## Capabilities

### New Capabilities
- `deployment`: Public deployment of the API and the Streamlit app.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #48 (T33) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #13 (US11)
- Depends on: #45 (T30)
- Assignee: @Charlottedoulcet
- Level: advanced
- Out of scope: Autoscaling, custom domains, monitoring.
