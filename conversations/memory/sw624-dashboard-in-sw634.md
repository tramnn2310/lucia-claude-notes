---
name: sw624-dashboard-in-sw634
description: SW-624 (model dashboard) is ON HOLD; Gilad wants Tram to clean up the dashboard as part of SW-634 codebase inventory
metadata:
  node_type: memory
  type: project
  originSessionId: ac84e3a6-72b0-4ef7-aa66-51e0c4ab9b92
  modified: 2026-12-07T11:41:57.796Z
---

SW-624 (which model dashboard to integrate) is ON HOLD, set by Tram. Gilad asked Tram to organize/clean up the
dashboard, so the dashboard cleanup is part of SW-634 (codebase inventory), problem P11 in the workbook.
Tony was working on the report side. Tony said on SW-624 (2026-11-30) that `model_dashboard/` on master is the only
current version (runs on Cloud Run) and `tony/unified-model-dashboard-cloudbuild` is fully on master (still on the
remote as of 2026-12-07). Open: Gilad hasn't answered whether he still needs the holdout grid dashboard on
`gilad/relive_type5_beta`.

**Why:** the workbook first said "Keep until SW-624 decides", which was wrong once SW-624 went on hold.
**How to apply:** treat dashboard items as SW-634 scope, not as waiting on SW-624. Related: [[sw630-extend-existing-pipeline]].
