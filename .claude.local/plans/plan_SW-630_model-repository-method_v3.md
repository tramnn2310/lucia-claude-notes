# SW-630 Model repository: approach and tickets (v3, 2026-12-01)

Status: approach accepted by Tram. Tickets 1-4 approved and created in Jira on
2026-12-01 as sub-tasks of SW-630, assigned to Tram, status To Do:
1 = SW-632, 2 = SW-633, 3 = SW-634, 4 = SW-635. Tickets 5-7 are still drafts, to
be created after SW-633 and SW-634. SW-632 In Progress since 2026-12-02 (plan:
`plan_SW-632_release-package-fields_v1.md`). No code changed.

Update 2026-12-03: SW-633 Done (report: comment 20545). Ticket 5 created as SW-642
(scope revised: warn on uncommitted code, not block, per open point 5). SW-634 In
Progress (plan: `plan_SW-634_codebase-inventory_v1.md`). Tickets 6-7 still drafts.
Avichai decided the prediction code must handle all lucia features: one shared
feature implementation with same-output tests needs its own ticket (prediction code,
outside the release package phase).

v3 changes the order of work and adds codebase cleanup. Findings, target design
and open questions stay in `plan_SW-630_model-repository-method_v2.md`.

## Approach

- Release package: field list -> Gilad confirms -> check against code (including
  serving code outside lucia) -> fill gaps -> build the package.
- Codebase cleanup: agree what "messy" means -> inventory with owners -> safety
  check on reference runs -> small pull requests.
- The field list does not decide what is redundant; usage and owners do.
- Agree where new release code belongs before writing it.
- Merging lucia and serving preprocessing/feature code needs same-output tests first.

## Order

1 -> 2 -> 5 -> 6
3 -> 4 -> 7
3 also before 5 (code location). Create 1-4 now; 5-7 after 2 and 3 are done.

## Sub-tasks of SW-630 (1-4 in Jira, 5-7 draft)

### 1. Define what the release package stores
Scope
- Field list in three groups (Predict, Trace, Judge and monitor): for each field,
  the question it answers, who fills it in, required or optional.
- Includes how to keep a good single model (current release format needs six).
- Out of scope: code changes.
Definition of Done
- Field table shared.
- Gilad confirmed it; open points have an owner.

### 2. Check the field list against the code
Scope
- lucia, serving code and one existing release file.
- Mark each field: saved, produced but not saved, missing, saved in several places.
- Out of scope: fixing gaps.
Definition of Done
- Every confirmed field has a status and a location.
- Gaps listed with a proposed fix; anything not accessible is stated.

### 3. Inventory the codebase and agree the cleanup
Scope
- Modules, scripts, notebooks, configs, dashboard: who uses each.
- Mark keep, merge, archive or delete; propose the new folder layout.
- Out of scope: changing code.
Definition of Done
- Each item has an owner and a decision confirmed by that owner.
- Layout and must-keep-working list agreed with Gilad and Avichai.

### 4. Set up a safety check for the cleanup
Scope
- Choose reference runs and compare their results before and after a change.
- Out of scope: full test coverage.
Definition of Done
- Comparison is repeatable and passes on the current code.
- Parts it does not cover are listed.

### 5. Save the missing information during training
Scope
- Add the missing Trace and metric fields to every training run.
- Out of scope: filling in old runs.
Definition of Done
- A new run records all required fields.
- Tests pass.

### 6. Build a release package from a training run
Scope
- Create a draft release from a run, readable by the serving code.
- Out of scope: activation, evaluation gate, monitoring.
Definition of Done
- A draft release is built from one run with all required fields.
- Serving code loads it and gives the same scores as training.

### 7. Clean up and reorganize the codebase
Scope
- Apply the decisions from ticket 3 in small pull requests, after open ones merge.
- Out of scope: behaviour changes; merging with serving preprocessing code.
Definition of Done
- All agreed items done; safety check passes.
- Docs updated; notebook owners confirmed their notebooks run.

## Not ticketed yet

Evaluation gate and activation, monitoring, same-output tests and a single copy of
preprocessing/feature code.
