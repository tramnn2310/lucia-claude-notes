# SW-630 Model Repository platform: method for planning and implementation (v1)

Status: DRAFT, waiting for Tram's review. Nothing implemented.
Date: 2026-12-01

## 0. High-level view (added 2026-12-01)

Manager report (high level first, then detail):
https://claude.ai/artifact/35FjuwdmXtj8Tqe3jt73J6

Level 1 architecture (revised 2026-12-01 to follow the usual ML pipeline conventions):

Building: new exams + diagnoses -> validation -> versioned data -> feature pipeline ->
training -> evaluation gate -> repository -> deployment (approved only).
Using: new exam -> validation -> feature pipeline -> inference -> result + logs ->
monitoring -> investigation -> new data version, retrain only if a person decides.

| Block | Design | Build |
| --- | --- | --- |
| Data validation | P1, P4 | W2 |
| Versioned data | P1, P2 | exists; W7 adds the feedback |
| Shared feature pipeline | P4 | W2 |
| Training | P1 | W4 |
| Evaluation gate | P2b | W5 |
| Model Repository | P2, P3 | W1, W3, W4 |
| Deployment | P4, P5 | W6 |
| Inference | P4, P5 | W1, W2 |
| Monitoring | P2c | W7 |
| MLOps layer (testing, release, scheduling, lineage, audit) | P4, P5 | W1, W6, W7 |

Rules added with this revision:
- Every new model passes the evaluation gate, not only drift-triggered ones. The first
  model must meet an agreed minimum performance.
- Candidates are stored with their evaluation result; only approved versions deploy.
- Validation and feature code are the same for training and inference.
- Deliberate choices: no automatic retraining, no feature store for now, batch first.
- Open for Design 3: release and scheduling tools (Cloud Build deploys the dashboard today).

Level 2 is the design of each block (sections below); Level 3 is the work breakdown.
Report names: Design 1 = P0-P1, Design 2 = P2-P2c, Design 3 = P3-P5, Build 1-8 = W1-W8;
Reviews A-C = Gates A-C. Keep the report free of file paths and internal ticket detail.

## 1. Ticket

SW-630, "Model Repository platform". Task, status FUTURE, reporter Avichai, assignee Tram.
No description, comments, links or subtasks. The scope below comes from Tram's request.

Scope: store trained model weights/artifacts and metadata with the data versions they were
trained on; load model and data to run the inference pipeline; return the model output;
evaluate infrastructure options.

## 2. Starting point (read in the repo, 2026-12-01)

Exists:
- Immutable GCS datasets: manifest written last, SHA-256 per file, verified local cache
  (`src/datasets/`).
- Run folders with `manifest.json` (dataset, sites, checksums, git commit and dirty flag,
  packages, seeds, config) and immutable result publication (`src/core/results_store.py`).
- Weights: one joblib per model per permutation, plus a JSON model card
  (`src/core/train.py:271`; card is on the SW-589 branch, not on master).
- Scoring of *feature tables* with saved weights: estimation stage,
  `src/core/saved_model_inference.py`, `scripts/estimate_holdout_run.py`.

Gaps and risks:
- R1. No path found from raw recording to prediction.
- R2. A `models/<name>/<version>/` GCS prefix is documented, but there is no promotion
  command (`docs/NEW_VM_SETUP.md:446-452`).
- R3. Cohort-dependent preprocessing: grid_clean derives the plateau layout from the cohort
  median (`src/core/grid_clean_preprocess.py:371`); enabled in the ReLIVE beta and
  type1_61 configs. Non-"fixed" alignment strategies are also batch-dependent
  (`src/core/signal_alignment.py:85`). One new exam would be processed differently unless
  the training values are frozen.
- R4. Two input contracts: training-run sets are median-imputed from
  `feature_selector.json`; holdout scoring uses raw values with no imputation.
- R5. A "model" is many files: permutations (and holdouts) plus an aggregation rule,
  thresholds and a grayzone band. The two scoring paths aggregate differently.
- R6. joblib needs matching library versions, and loading it executes code, so only
  registry-published, checksum-verified files may be loaded.
- R7. Older runs have weights without cards.

## 3. Planning method

Order: requirements -> inventory -> bundle contract -> storage/registry -> loading and
inference -> infrastructure. Infrastructure comes last so it is judged against written
requirements. Each design decision gets a short record: options, choice, reason, what
would change it.

### P0. Requirements (Gate A)
Open questions:
1. Inference input: raw exam from Cloud SQL/device, published dataset, or feature table?
2. On-demand batch or online per exam? Caller? Latency, volume?
3. Research use, or clinical/regulated (audit trail, approval, validation, PHI)?
4. First study (Lucia / ReLIVE / lab) and first model type (training run or holdout)?
5. Who registers, who approves, who runs inference?
6. Infrastructure limits: GCP only, budget, who operates it, region.
7. Which error costs more (missed cancer or false alarm), and who approves promotion?
8. How long until diagnosis labels arrive, and how many new patients per month?
9. Is there a patient set that no model has ever used?
Output: one-page requirements with explicit non-goals.

### P1. Inventory (Gate A)
- Trace one real model from raw rows to final label; list every file, config value, fitted
  value and external input each step reads.
- Classify each step: stateless per exam / frozen value needed / cohort-dependent.
- List existing runs that are candidates for registration and what each is missing.
Output: lineage table. This defines what must be stored.

### P2. Bundle contract: what to store (Gate B)
Proposed content of one immutable model version:
- weights (all members) with checksums;
- input contract: sensor type, breath, unit (cluster/trace), ordered features, types,
  imputation policy;
- preprocessing recipe: resolved config, frozen cohort values, landmarks, QC/override rules;
- decision rule: member aggregation, thresholds, grayzone band, labels;
- lineage: dataset id and checksums, cohort filters, split membership, labels source,
  run ids, git commit, seed;
- environment: lock file, container image digest;
- evaluation: validation and blind-test metrics, intended use, limits;
- monitoring reference: training distributions of features, signal and instrument fields
  and scores;
- golden samples: a few inputs with expected outputs.
Version content is immutable. Stage (candidate/approved/retired) is recorded separately
with who and when. Data is referenced by id and checksum, not copied.
Open: patient identifiers inside lineage and golden samples.

### P2b. Comparing and promoting models (Gate B)
Added 2026-12-01 (Tram's question).
- A new model never changes an existing version. It enters as a candidate next to the
  approved one (champion/challenger).
- Combining models (ensemble of old and new) is just another candidate with its own version.
- Adding data means retraining on the larger dataset, not updating old weights (keeps
  lineage simple).
- Two comparisons: training recipe (same fold plan, `src/core/patient_folds.py`) and final
  model (frozen benchmark patients that no compared model used for training, selection or
  threshold fitting; the registry checks this from stored split membership).
- Existing starting point: `configs/datasets/LUCIA550/ood_test_only_patients.json`
  (36 patients). Not verified that every earlier run excluded them; size likely too small
  to separate close models.
- Paired, patient-level comparison with confidence intervals; sensitivity, specificity,
  AUC, grayzone share (metrics skip grayzone rows, so always report coverage); by site,
  sensor unit and other agreed subgroups.
- Promotion rule written before results are seen; named approver; rollback to the previous
  version. Optional shadow period: candidate scores new exams, only champion is returned.
- Record every benchmark use; refresh the benchmark with newly collected patients.

### P2c. Monitoring and drift (Gate B)
No drift monitoring found in the repo.
Layers:
1. Data quality: rejected/invalid rate and reasons, missing features.
2. Instrument: unit, PCB, batch, embedded and signal engine version, temperature,
   humidity, gain, usage number (all in the SQL extract); unseen values raise a flag.
3. Signal and feature distributions against a reference stored in the bundle.
4. Outputs: score distribution, positive and grayzone share, member disagreement.
5. Performance once diagnosis labels arrive (the only direct measure).
Thresholds are calibrated by backtesting existing data across time and site; small samples
make distribution tests noisy. Starts as a scheduled report over logged inference runs.

Retraining: drift never retrains or promotes automatically.
Alert -> find cause (pipeline bug / faulty unit / new site or version / real degradation)
-> human decision -> candidate training -> P2b comparison -> approval.
Retraining proposal triggers: performance below an agreed floor, enough new labelled
patients, scheduled review, known change in site, device or signal engine.

### P3. Storage and registry (Gate C)
Options:
- A. GCS only: bundle + manifest, same pattern as datasets.
- B. GCS + metadata tables in Postgres (separate database from clinical).
- C. MLflow (self-hosted).
- D. Vertex AI Model Registry.
Criteria: immutability, lineage queries, approval workflow, access control, audit, cost,
operating effort, fit with current manifests, exit cost.
Starting hypothesis: A, with the registry behind a small Python interface so B can be added.
Changes if P0 needs cross-model queries, concurrent approvals or a UI.

### P4. Loading and inference (Gate C)
- Resolve model reference (exact version, or alias resolved to a version and recorded) ->
  download -> verify checksums -> check environment -> load.
- Reuse the stage functions in `src/core/`; no second copy of the algorithms.
- Inference mode: no fitting; every cohort value comes from the bundle.
- Output contract: per exam probability, vote rate, label (incl. grayzone), per-member
  detail, rejected rows with reason, model version, data checksum, code/image version.
- Failure behaviour: invalid signal, missing feature, wrong sensor/breath, version mismatch.

### P5. Infrastructure (Gate C)
Compute options: CLI on a VM; Cloud Run Job; Cloud Run service; Vertex AI batch/endpoint.
Measure one real exam and one site batch first (time, peak memory, image size).
Compare on those numbers: latency, cost at expected volume, limits, security, operations.
Check current limits and prices from vendor docs. Prototype at most the top two.

## 4. Implementation method (after Gate C)

Detailed plan: `plan_SW-630_<workstream>_v1.md` per workstream. One commit per workstream,
push, stop for approval. Tests first for contracts and parity.

- W1. Thin slice, local only: one existing model -> bundle -> load -> score a feature table.
  Parity with the training run's predictions, as automated tests.
- W2. Raw to prediction for the same model (data checks, shared feature pipeline,
  inference mode, frozen values). Parity at features and at probabilities.
- W3. Registry: register/validate/publish/list/pull, immutability, stage changes.
- W4. Automatic registration from runs; backfill only runs that pass validation.
- W5. Evaluation gate: candidate against champion on the benchmark.
- W6. Packaging, release and rollback on the chosen compute; IAM, logging.
- W7. Monitoring report over logged inference runs, scheduled; new exams and diagnoses
  into new data versions (needs W6; may be a follow-up ticket).
- W8. User docs and runbook.

W3 stores the stages, W2 logs features and outputs, so W5 and W7 need no redesign.

Acceptance:
- same model + same input gives the same output as the training run (tolerance fixed in P4);
- one exam alone gives the same result as inside a batch;
- a tampered file or wrong library version is refused;
- every output traces to model version, data checksum and code version.

## 5. Dependencies and process
- Needs the SW-589 estimation-tools PR (model card, estimation stage) merged, or stack on it.
- Jira: draft a short ticket description and sub-tasks in chat for review before creating.
- Final design goes to `docs/` once approved.
