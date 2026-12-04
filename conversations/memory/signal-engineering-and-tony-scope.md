---
name: signal-engineering-and-tony-scope
description: "ETL step is called \"signal engineering\" (preprocessing is in lucia); Tony owns ETL, prediction job, results API; current SW-630 phase is release package only, no Tony input"
metadata:
  node_type: memory
  type: project
  originSessionId: e6be9a0e-ba26-4cb2-8182-0b8845c4f340
  modified: 2026-12-04T13:42:29.951Z
---

Stated by Tram on 2026-12-03:

- The ETL block is called **signal engineering**. **Signal preprocessing** is done inside the lucia repo. Don't call the ETL step "signal processing".
- Tony is in charge of three blocks in the SW-630 architecture: ETL signal engineering, the prediction job, and the results API. Tony doesn't know the whole lucia codebase and has no idea how a release package is created from lucia.
- The current phase focuses on the **release package** block only, so no input from Tony is needed.
- Tony's git author name in lucia is `ndthanh20` (Tram, 2026-12-04); main author of `model_dashboard/`.

**Why:** earlier question lists and the review workbook assigned release package questions to Tony that Tony can't answer.

**How to apply:** keep the block ownership in memory only; never show "Owner: Tony" or who owns a block in the architecture report or other documents (Tram, 2026-12-03). don't list Tony as reviewer or blocker for release package work; check prediction code behaviour from code and the bucket instead. Related: [[avichai-decides-release-package]], [[sw630-extend-existing-pipeline]].
