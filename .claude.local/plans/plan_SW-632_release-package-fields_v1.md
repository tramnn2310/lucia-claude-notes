# SW-632 What the release package stores (v1, 2026-12-02)

Status: In Progress since 2026-12-02. DRAFT table for Tram's review; not yet sent to
Gilad. No code changed. Shared page for Gilad (Basis and Answer columns, private until
Tram shares it): https://claude.ai/artifact/3ntyETMvhZsCZz24swRAF3 . This file stays the
source; the page adds a Basis column (serving code / run records / design) and an Answer
dropdown (Keep / Change / Remove). Parent: SW-630, plan v3. Design background: plan v2, section
"Release package groups".

## Plan

1. Draft the field table from Gilad's needs: which data and configuration trained a
   model, and how a new model compares with a good one. (this file)
2. Tram reviews; fix wording and the open points.
3. Share with Gilad, collect his answers, update the table.
4. Record the confirmed table; give each open point an owner.

The table says what to store, not where it is today. Where it is today is SW-633.

## Draft field table

Filled in by: **Training** = saved automatically by the training run; **Builder** =
the release builder when it packs a run; **Person** = written or approved by a person.

### 1. Predict (what the serving code needs to score a sample)

| # | Field | Question it answers | Filled in by | Required |
|---|---|---|---|---|
| P1 | Release ID and version | Which release gave this result? | Builder | Yes |
| P2 | Format version | Can the serving code read this release? | Builder | Yes |
| P3 | Target: study (LUCIA or ReLIVE), label, positive class | What does the score mean? | Training | Yes |
| P4 | Models in the release: types, count, permutations | Which models vote? | Builder | Yes |
| P5 | Weight files with checksums | Are these exactly the files that were trained? | Builder | Yes |
| P6 | Input rules: sensor type, breath, channels, minimum quality | Which samples can this release score? | Training | Yes |
| P7 | Preprocessing settings | How is a signal prepared? | Training | Yes |
| P8 | Clustering settings | How are breaths grouped? | Training | Yes |
| P9 | Feature definitions: names, sections, buffers | Which features go into the model? | Training | Yes |
| P10 | Fill values for missing features | What replaces a missing feature? | Training | Yes |
| P11 | Decision rule: vote threshold and grayzone | When is a result positive, negative or grayzone? | Person (set at the gate) | Yes |

### 2. Trace (where the model came from)

| # | Field | Question it answers | Filled in by | Required |
|---|---|---|---|---|
| T1 | Dataset ID and file checksums | Which data trained it? | Training | Yes |
| T2 | Data settings: sites, groups, label source, filters | Which patients and samples were used? | Training | Yes |
| T3 | Patient splits: train, validation, test | Which patients were unseen? | Training | Yes |
| T4 | Training run ID and model run ID | Which run produced it? | Training | Yes |
| T5 | Full configuration and its hash | Which configuration was used? | Training | Yes |
| T6 | Model settings: hyperparameters, feature selection, permutations, seed | How was it trained? | Training | Yes |
| T7 | Code version: git commit, branch, uncommitted changes | Which code trained it? | Training | Yes |
| T8 | Python and library versions | Which environment trained it? | Training | Yes |
| T9 | Signal processing version of the data | Was the data prepared like the serving data? | Training | Yes |
| T10 | Owner and date | Who trained it, and when? | Training | Yes |
| T11 | Purpose note, and the release it replaces | Why does it exist? | Person | No |

### 3. Judge and monitor (how good it is, and how to watch it)

| # | Field | Question it answers | Filled in by | Required |
|---|---|---|---|---|
| J1 | Sensitivity, specificity, AUC with intervals | How good is it on unseen patients? | Training | Yes |
| J2 | Grayzone share | How often does it decline to decide? | Training | Yes |
| J3 | Results by site and sensor unit | Does it work everywhere? | Training | Yes |
| J4 | Evaluation set: dataset and patients | On whom was it tested? | Training | Yes |
| J5 | Comparison with the active release on the same patients | Is the new one better? | Gate | Before activation |
| J6 | Intended use and limits | When should it not be trusted? | Person | Yes |
| J7 | Training distributions: class balance, site mix, feature summaries | Has new data drifted from training data? | Training | Yes |
| J8 | Test samples with expected scores | Does serving give the same score as training? | Builder | Yes |
| J9 | Known issues | What went wrong or is uncertain? | Person | No |

### Outside the package

- Status, approver and dates (registry)
- The training data itself (referenced by T1)
- The code (referenced by T7)
- Predictions and results

## How to keep a good single model

Today's release format requires six models (LUCIA and ReLIVE, three types each). Gilad's
case is one good model he wants to compare against.

| Option | What it means | Cost |
|---|---|---|
| A | Every training run saves Trace and Judge fields (T and J) as its own record. A release is built only for what goes to serving. | Small; builds on what `lucia` saves. Recommended. |
| B | Change the release format to allow any set of models. | Needs agreement with the serving code owner. |
| C | Keep the six-model rule; single models have no record. | Does not solve Gilad's case. |

Recommendation: A now. B is only needed if a partial release must be served.

## Open points (proposed owners, to confirm)

| # | Point | Proposed owner |
|---|---|---|
| 1 | Patient identifiers in T3, J4 and J8: coded and restricted, or counts and hashes only | Avichai and Gilad |
| 2 | Which metrics and which groups J1 to J3 report | Gilad |
| 3 | Who sets the decision rule (P11), and where it is stored | Gilad and Tony |
| 4 | Single model: option A, B or C | Gilad, Tony |
| 5 | May a run with uncommitted code (T7) become a release? | Gilad |
| 6 | Minimum performance for a first release | Avichai and Gilad |

## Log

- 2026-12-02: v1 drafted. SW-632 moved to In Progress.
- 2026-12-02: built the shared page (rev 8), not yet shared with Gilad.
