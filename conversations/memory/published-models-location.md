---
name: published-models-location
description: Avichai's 2026-12-15 decision on where personal, published and API models live in the nanose_ml bucket
metadata:
  type: project
---

Decided by Avichai, relayed by Tram on 2026-12-15 (asked whether `model_runs/api models/<study>` stays the release place):

- Personal models: `model_runs/<person>/`.
- Published models: `datasets_models/<study>/results/`, also used by the API.
- Current published models move to `datasets_models/<study>/results/archive/`; the current API models move to `datasets_models/<study>/results/`.

**Why:** one place per study for models that are really used, separate from personal work.

**How to apply:** nothing moved yet as of 2026-12-15. This replaces the earlier "all of model_runs/ stays" for `api models/` only; personal folders still stay ([[model-runs-folders-untouched]]). Before moving: the API reads the old path (outside lucia, Tony), and every pipeline run uploads audit files to `results/` by default, so it would fill up again. See [[sw630-extend-existing-pipeline]], [[avichai-decides-release-package]].
