---
name: sw606-defaults-decisions
description: "SW-606 / G3 default config values from Avichai (2026-11-30) and Tram's decisions (2026-12-01); blind test question pending with Gilad"
metadata:
  node_type: memory
  type: project
  originSessionId: e79822ef-c5ca-4f96-9a19-eb67ba0dce34
  modified: 2026-12-01T03:37:34.492Z
---

Avichai's defaults (SW-606 comment, 2026-11-30): LUCIA NOT_LC vs LC, 10 features, 100 permutations, 10% test set, 10 holdouts. ReLIVE F0+F1 vs F3+F4, 5 features, 50 permutations, 10% test set, 10 holdouts.

Tram's decisions on 2026-12-01:
- All other settings stay unchanged for now (sensor type 2, breath 2, etc.).
- The holdouts belong in the defaults: holdout stage on by default, `holdout.n_holdouts: 10`.
- Option A: normal training stays on alongside holdout.
- Meaning of "10% test set" (`features.blind_test_percent`, holdout test share): Tram asked Gilad; waiting.

Gilad (SW-606, 2026-11-25): legacy models for cluster runs, adapted models for trace runs.

State on 2026-12-01: implemented and pushed on `tram/sw-606-config-defaults` (`40a1481`, tag `sw606-review`, includes SW-611), approved by Tram 2026-12-01. PR draft in `.claude.local/prs/sw606_description.txt` (open after SW-611 merges); PR not opened, no Jira change, findings not edited. Review note: `.claude.local/reviews/review_SW-606.md`. Open: ReLIVE report labels still read F1 / F3; F0 in real data unchecked.

**How to apply:** Start from the review note. `model_reports.source: auto` was changed instead of setting `source: training` (to confirm with Tram). Re-read SW-606 for Gilad's reply. Related: [[jira-ticket-style]], [[plans-in-claude-local]], [[sw589-bug-tickets-tracking]].
