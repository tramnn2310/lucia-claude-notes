# SW-634 Inventory the codebase and agree the cleanup (v2, 2026-12-04)

Status: In Progress since 2026-12-03. Parent SW-630. No code changes in this ticket.
v2 replaces v1 (`plan_SW-634_codebase-inventory_v1.md`): same steps, with scope, method, sheet layout,
review points and links to other tickets added. Nothing from v1 has been executed yet.

Jira scope: who uses each module, script, notebook, config and the dashboard; mark keep, merge, archive
or delete; propose a folder layout. Out of scope: code changes.
Done when: each item has an owner who confirmed the decision; Gilad and Avichai agree the layout and what
must keep working. Avichai decides disputes ([[avichai-decides-release-package]] applies to SW-630 work).

## Status of v1 (reviewed 2026-12-04)

| v1 step | State |
|---|---|
| 1 Agree what "messy" means | Not started |
| 2 Automatic inventory | Not started; sizes were counted on 2026-12-01 only |
| 3 Flag candidates | Not started |
| 4 Bucket inventory | Partly known from SW-633 check 3 (results folders, `model_runs/`, release folder) |
| 5 Review sheet | Not started |
| 6 Layout and must-keep-working list | Not started |
| Open: where scripts live | Decided below: notes repo |

Gaps in v1: no baseline documents, no rule for "unused", notebooks and branches only mentioned,
no sheet layout, no review checkpoints, no privacy rule for notebooks and the bucket.

## Existing baselines (use, don't redo)

- `docs/pipeline_v2_canonical_modules.md` (Gilad, 2026-11-09): canonical module per concern, and modules
  that are "not canonical". First source for keep vs merge.
- `docs/NOTEBOOK_MIGRATION.md` (Lenny, 2026-08-31): legacy workflows mapped to `notebooks/pipeline/`.
- `docs/PIPELINE_V2_ARCHITECTURE.md` (Gilad, 2026-11-05): source-of-truth tree, GCS layout, run directory.
- `docs/pipeline_review_findings.md`: known problems from SW-589.
- SW-633 check 3 results (`notes/SW-633_check3-tracing-results_v1.md`): where run records are scattered.

## What is inventoried (counted 2026-12-04, master 3bb79ed)

| Area | Count | Notes |
|---|---|---|
| `src/` Python | 75 files, ~53k lines | `core`, `core/config`, `core/stages`, `datasets`, `utils`, `visualization`. Largest: `model_report.py` 8,737, `heat_vis.py` 3,198, `unit_report.py` 3,062, `feature_extraction.py` 2,755, `train.py` 2,255 |
| `scripts/` | 17 | 13 Python with `__main__`, 4 shell. Includes one-off dataset pinning scripts (`pin_*`) and tuning scripts |
| `configs/` | 27 | `datasets`, `experiments`, `pipeline`, `pipeline/experiments`, `pipeline/models` |
| `notebooks/` | 62 `.ipynb` | avichai 16, gilad 13, lenny 18, pipeline 13, General 2 |
| `model_dashboard/` | 12 | builder, service app, Dockerfile, own requirements |
| `tests/` | 58 | unit, invariants, system, `conftest.py` |
| `docs/` | 21 | includes 3 `.pptx` |
| Root | 5 requirements files, `cloudbuild.yaml`, `pytest.ini`, `README.md` | Which requirements file is current? |
| Branches | 98 remote, 58 not merged into master | Active: `gilad/relive_type5_beta` (2026-12-03), Tram's SW-606/611 branches, `avichai/lucia_and_reprots`, Eran's branches |
| Bucket `nanose_ml` | top: `datasets_models/{lucia,relive}/{datasets,results}`, `model_runs/<person>`, `model_runs/api models`, `Gilad_data` | Names and record types only |

## Steps

### 1. List the problems from evidence (changed 2026-12-04, approved by Tram)
Gilad and Avichai are not asked to define "messy" up front. Instead we explore the code and its behaviour,
then propose a specific solution and ask their opinion; they say how to change it.
- Problems come from evidence: the inventory (steps 2-4), SW-633 check 3, and Gilad's stated pain point
  (which data and configuration made a model).
- Each proposed change names the problem it fixes and the evidence.
- Where there is a real trade-off, offer 2-3 options (e.g. old notebooks: archive, fix imports, delete).
Output: a problem list with evidence, built into the proposal (step 6). No separate review point.

### 2. Automatic inventory of the repository (read-only)
Scripts in `lucia-claude-notes/.claude.local/scripts/sw634/` (kept across both machines; nothing added
to lucia). Run on master at a recorded commit. Per item:
- **Git:** lines, first and last commit date, main author, number of authors, commits in the last 90 days.
- **Used by (static):** Python import graph from `ast` over `src`, `scripts`, `model_dashboard`, `tests`,
  and the code cells of notebooks. Reverse it to get "imported by".
- **Used by (by name):** names referenced as strings, which imports miss: config keys such as
  `model_config_files`, `importlib`, CLI subcommands, `cloudbuild.yaml`, Dockerfiles, docs.
- **Entry point:** has `__main__` (19 found), CLI subcommand of `scripts/lucia_pipeline.py`, notebook.
- **Tested:** imported by any file under `tests/`.
- **Canonical status:** from `pipeline_v2_canonical_modules.md` (canonical, not canonical, not listed).
- **Configs:** referenced by code, docs, or a published run (`provenance.run_config_path` in run manifests
  in the bucket). A config referenced by none is a candidate.
- **Notebooks:** folder owner, last change, which `src` modules they import, whether listed in
  `NOTEBOOK_MIGRATION.md`. Read code cells only; never copy outputs (may hold patient data).
- **Branches:** last commit, author, commits ahead of and behind master, files changed. Overlap with
  candidate files gives the conflict risk for ticket 7.

### 3. Flag candidates (rules, so results are repeatable)
| Flag | Rule |
|---|---|
| Unused | No importer, not an entry point, not named in config/docs/cloudbuild, no commit in 90 days |
| Not canonical | Listed as an alternative in the canonical modules doc but still imported |
| Duplicate | Two items for one concern (e.g. inference: `src/core/saved_model_inference.py` and `nanose_infra.prediction`; several report generators; 5 requirements files; `lucia_pipeline.py` vs `lucia_pipeline_parallel.py`) |
| Very large | Over 2,000 lines (5 files) |
| One-off | Script tied to one dataset or run (e.g. `pin_*`) |
| Stale doc | Doc describing a module or flow that changed after the doc's last edit |
| Conflict risk | Changed on an active unmerged branch |
A flag proposes a decision; it does not make one.

### 4. Bucket inventory (names and record types only)
List `nanose_ml` prefixes with object counts, total size, newest date, owner folder, and record type
(`manifest.json`, `publication.json`/`study.json`, release manifest, none). Do not open data, weights
or tracking files. Compare with the layout in `PIPELINE_V2_ARCHITECTURE.md`.

### 5. Review workbook `docs/SW-634_codebase-inventory.xlsx`
Sheets: Read me; Problems; Code (`src`, `model_dashboard`); Scripts; Notebooks; Configs; Docs and root
files; Branches; Bucket; Must keep working; Proposed layout.
Columns per item: path, purpose (one line), owner (proposed from git, then confirmed), used by,
entry point, tested, canonical status, flags, proposed decision (keep, merge into X, archive, delete),
problem addressed (with evidence), risk, owner answer, comment.
**Review point B:** Tram reviews the draft sheet before it goes to owners.
Owners: Gilad, Avichai, Lenny, Eran per main author; Tram fills in for her own branches.

### 6. Proposed layout and must-keep-working list
- Layout: a target tree for `src`, `scripts`, `configs`, `notebooks` and the bucket, with a move list.
  Proposal only; moves happen in ticket 7.
- Must keep working: a checklist of entry points, scripts and notebooks, each with one question
  ("do you still use this? yes / no / rarely"), recognition rather than recall. Answers plus every
  item marked keep become the input to SW-635 (safety check).
- The proposal goes to Gilad and Avichai with the problem list, options and the checklist; they comment
  and change it. If replies are short, the checklist answers are the minimum needed to clean up safely.
**Review point C:** Gilad and Avichai agree; Avichai decides disputes. Then SW-634 is Done.

## Links to other tickets

- **SW-635 safety check:** uses the must-keep-working list to choose reference runs.
- **Ticket 7 cleanup (draft):** applies the decisions; waits for SW-634 and SW-635.
- **SW-642:** the inventory shows where run records are written (e.g. `v2_pipeline_run.py`,
  `stages/holdout.py`), i.e. where SW-642 changes belong.
- **Shared feature code (Avichai's decision):** `src/core/feature_extraction.py` vs
  `nanose_infra/prediction/features.py` is recorded as a duplicate; its fix needs its own ticket.

## Risks

- Static imports miss dynamic use: covered by the "by name" search, but owners must confirm "unused".
- Active branches (e.g. `gilad/relive_type5_beta`, changed 2026-12-03) can make a cleanup conflict;
  the Branches sheet shows which.
- Personal notebooks may depend on hard-coded paths or old module names; owners decide, not the tool.
- Notebook outputs and bucket data may contain patient data: only code cells and object names are read.

## Rough effort

Steps 2-4 scripted: about 1 day. Sheet draft: 0.5 day. Owner review and agreement: depends on replies.

## Log

- 2026-12-03: plan v1.
- 2026-12-04: v2: status of v1 reviewed; baselines, counts, method, flag rules, sheet layout, review
  points A-C, ticket links and risks added. Review before step 1.
- 2026-12-04: step 2 done (read-only). Python 3.12 installed for the user on the TramNN2 machine.
  Script `.claude.local/scripts/sw634/inventory.py`; results and first findings in
  `.claude.local/notes/SW-634_inventory/` (README.md). Step 1 (pain points) still with Tram. Next: step 3
  flags, step 4 bucket (needs gcloud on this machine or the other one).
- 2026-12-04: Tram approved: step 1 no longer asks Gilad and Avichai to define "messy"; problems come from
  evidence, the proposal offers options and a usage checklist, and they comment on it. Review point A removed.
- 2026-12-04: step 3 done. `scripts/sw634/flags.py`, results in `notes/SW-634_inventory/flags.csv` and
  README (85 of 287 flagged; duplicates measured: only eran_preprocess vs grid_clean_preprocess, 71%).
  Next: step 4 bucket inventory (needs gcloud here or the other machine), then step 5 workbook.
- 2026-12-04: step 4 done on the Windows machine (gcloud re-login). `scripts/sw634/bucket.py`; results in
  `notes/SW-634_inventory/bucket_*.csv` and README. Main finding: 87% of objects and 203 of 211 `manifest.json` files (not distinct runs)
  are in `model_runs/<person>`, outside the documented layout and `runs list`. Next: step 5 workbook.
- 2026-12-04: counted distinct top-level runs: about 104 (13 listable-format + 91 without a dataset block,
  all Eran's, copied into avichai/avichait); `runs list` finds 3. Details in notes README.
- 2026-12-04: step 5 draft built: `docs/SW-634_codebase-inventory.xlsx` on lucia branch
  `tram/sw-634-codebase-inventory` (from master 3bb79ed, upstream removed; not committed). Generator:
  `scripts/sw634/workbook.py`. Sheets: Read me, Problems (P1-P11 with options), Code, Scripts, Notebooks,
  Configs, Docs and root, Branches, Bucket, Must keep working, Proposed layout. Flag rule fix: 83 flagged.
  Waiting for review point B (Tram).
- 2026-12-04: Tram: the workbook will not be committed; Tram uploads it to OneDrive. Tram reviews and wants to
  understand every item before sending it for review. ndthanh20 = Tony (owner mapping updated).
- 2026-12-04: Tram: order changed. The proposal came too early. Current state = checks run and problems
  found (steps 2-4). Next, Tram continues finding and understanding problems, then writes the proposed
  solutions and decisions herself; only then is a review workbook prepared for owners. The step 5 draft
  workbook is not shared.
- 2026-12-04: option B: the draft workbook stays a private working file. Committed on lucia branch
  `tram/sw-634-codebase-inventory` (2eca67b, `git add -f` since `*.xlsx` is ignored) and pushed. No PR.
  When the workbook is complete, Tram moves it to OneDrive to share and deletes the branch.
- 2026-12-07: workbook moved to `.claude.local/docs/` (lucia branch copy no longer used). Review meeting held.
  Read-only follow-ups done (P1, P2, P7, P8, P9 checks, P3/P4 ticket draft): `notes/SW-634_followups_v1.md`.
  Corrections: P1 count (Eran's dataset-less records are fold/cell runs in 8 experiments), P4 (`pin_type278` is
  imported by a test), Tony's dashboard branch not fully on master. SW-624 on hold; dashboard cleanup is P11 here.
  Tram renamed the sheet "Must keep working" to "Files must still work after fix".
  Follow-up tickets created, each "relates to" SW-634, assigned to Tram, To Do: SW-646 branch cleanup,
  SW-647 bucket cleanup, SW-648 repository cleanup (after SW-646), SW-649 documentation update (after SW-647 and
  SW-648). A "fix now" docs PR (definite broken references in 4 docs) is planned for later.
