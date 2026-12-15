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
- Each person must publish the data before running a model on it. Agreed: warn now, block later. Checked in the code 2026-12-15 (d96c2d9): there is NO unpublished-data warning yet; SW-642 only warns on a checksum mismatch when the config lists checksums. Tram said on 2026-12-14 that no ticket was needed, but that assumed the warning existed; on 2026-12-15 Tram had SW-666 created for the warning (not linked to SW-630); no ticket yet for blocking.

**Why:** this narrows SW-647 (bucket cleanup): no publishing, indexing or deleting inside those folders. `create_run` still accepts any local pickle, as of 2026-12-14.

**How to apply:** treat `model_runs/avichait/` as keep too. Avichai had agreed to delete it in the workbook before this, so delete only if they reconfirm. See [[avichai-decides-release-package]].

Scope confirmed by Tram on 2026-12-15: all of `model_runs/` stays, including the non-personal folders. Outside it, SW-647 publishes only the `LI_TYPE2_BP` dataset; the other 4 dataset folders without a manifest are left alone. Steps: `.claude.local/plans/plan_SW-647_bucket-cleanup_v1.md`.

SW-647's main goal (Tram, 2026-12-15, from the 2026-12-14 meeting): organize the datasets so each records its source, filters and filtering methods, as Eran does by hand. Draft plan: `.claude.local/plans/plan_SW-647_dataset-lineage_v1.md`.
