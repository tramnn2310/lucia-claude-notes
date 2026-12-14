---
name: model-runs-folders-untouched
description: "Avichai's bucket decision - leave every model_runs/<person> folder as is; data must be published before running a model"
metadata:
  node_type: memory
  type: project
  originSessionId: 73a66cc3-b116-4cd8-bc7b-580b752c0062
  modified: 2026-12-14T05:46:19.679Z
---

Decided by Avichai, relayed by Tram on 2026-12-14:

- Do not touch any person's folder under `model_runs/` in the `nanose_ml` bucket (Avichai's, Gilad's, Eran's, others). It is personal work and keeping it does no harm.
- Each person must publish the data before running a model on it. Today the pipeline only warns; forcing it before training is the end goal. Tram said on 2026-12-14 that no ticket for this is needed now.

**Why:** this narrows SW-647 (bucket cleanup): no publishing, indexing or deleting inside those folders. `create_run` still accepts any local pickle, as of 2026-12-14.

**How to apply:** treat `model_runs/avichait/` as keep too. Avichai had agreed to delete it in the workbook before this, so delete only if they reconfirm. See [[avichai-decides-release-package]].
