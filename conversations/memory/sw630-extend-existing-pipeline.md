---
name: sw630-extend-existing-pipeline
description: "SW-630 decision (2026-12-01): extend the existing prediction pipeline; serving code lives outside lucia (nanose_infra, etl-jobs, experiment-status-api)"
metadata:
  node_type: memory
  type: project
  originSessionId: 73a66cc3-b116-4cd8-bc7b-580b752c0062
  modified: 2026-12-03T14:07:23.919Z
---

Tram decided on 2026-12-01 that SW-630 (Model Repository platform) extends the existing prediction pipeline instead of building a parallel one.

**Why:** the first proposal was drawn from `lucia` alone and missed that a release registry, scoring job and results API already exist in other repos.

Also on 2026-12-01 Tram accepted a new order of work: release package field list confirmed by Gilad, then checked against the code; codebase cleanup runs on its own inventory and safety check. Gilad wants the messy codebase reorganized.

**How to apply:** order of work and draft tickets are in `.claude.local/plans/plan_SW-630_model-repository-method_v3.md` (on 2026-12-01 SW-632 field list, SW-633 gap check, SW-634 inventory, SW-635 safety check were created; the last three tickets stay drafts until SW-633 and SW-634 are done; on 2026-12-03 SW-633 was closed Done, ticket 5 was created as SW-642, and SW-634 moved to In Progress; tickets 6-7 remain drafts); findings and design stay in `..._v2.md`. Also use Tony's overview `lucia-claude-notes/.claude.local/artifactory/prediction-pipeline.html`. Survey all pipeline repos before stating what exists. `git@ssh.bitbucket.org:nanosemedalgoteam/nanose_infra.git` is readable (prediction package on branch `tony/sw-556-nanose-infra-1.1.5`, not on main); `etl-jobs` and `experiment-status-api` did not clone under those names. Manager report: https://claude.ai/artifact/35FjuwdmXtj8Tqe3jt73J6 (no file paths in it). Tram's idea of Artifactory + Kubernetes was discussed on 2026-12-01; plan keeps Cloud Storage + Cloud Run as a suggestion, not yet decided. Related: [[plans-in-claude-local]]
