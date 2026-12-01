# SW-630 Model Repository platform: extend the existing pipeline (v2)

Status: DRAFT for Tram's review. Nothing implemented.
Date: 2026-12-01. Replaces v1 (kept for history). Decision (Tram, 2026-12-01): extend the
existing prediction pipeline, do not build a parallel one.
Report: https://claude.ai/artifact/35FjuwdmXtj8Tqe3jt73J6

## 1. Evidence

| Source | Level |
| --- | --- |
| `lucia` origin/master 3bb79ed | code read |
| `nanose_infra` branch `tony/sw-556-nanose-infra-1.1.5` a4815b6 | code read (shallow clone in session scratchpad) |
| `etl-jobs`, `experiment-status-api` | NOT read (clone failed under the names tried); from `.claude.local/prediction-pipeline.html` |
| Jira SW-557, SW-573 (Done) | ticket text only, not proof of behaviour |
| Live Cloud jobs and database | not checked |

## 2. Existing pipeline

Flow: new sample -> ETL -> signals in Cloud SQL -> one `experiment-prediction` Cloud Run
job per experiment -> load release from GCS, verify checksums -> `nanose_infra.prediction`
(preprocess, cluster, features, score) -> results in Cloud SQL -> experiment-status-api.

### nanose_infra findings (`nanose_infra/`)
- N1. Prediction package exists only on the 1.1.5 branch; none of it on main.
- N2. Registry tables: release (DRAFT/VALIDATED/ACTIVE/DISABLED/RETIRED, timestamps,
  manifest URI and checksum), model, model-release (`configuration_json`)
  (`clinical_studies/models/prediction_registry.py`; lab equivalent). No approver field.
  Who sets statuses: not found here (expected in etl-jobs).
- N3. Manifest schema (`prediction/release.py`): six fixed model keys, exactly 50
  artifacts each with sha256, input, preprocessing, clustering, feature names, buffers,
  imputation medians. No dataset, training run, code commit, library versions or metrics.
- N4. Decision threshold and grayzone come from `configuration_json` in the database
  (`prediction/decision.py`), not from the manifest. Results snapshot them.
- N5. `grid_cleaning_enabled`, `blip_filter_enabled`, `apply_overrides` are validated but
  not read by the preprocessing code. etl-jobs behaviour unknown.
- N6. `prediction/features.py` reimplements a subset (11 feature types x 4 sections) of
  lucia features; any other name raises FEATURE_MISSING.
- N7. Only fixed alignment (same algorithm as lucia `align_signal_preserve_shape`).
- N8. Every breath is scored and experiments with no valid channel are scored as
  LOW_QUALITY; code comments call both customer requirements.
- N9. Non-finite features are filled with release medians (lucia holdout scoring does not).
- N10. Results store release link, score, votes, label, threshold, grayzone, input
  quality, errors, duration. No code or image version.
- N11. One model failing does not remove the other scores.
- N12. Tests cover decision, input requirement and registry models; no comparison with
  lucia output found.
- N13. Dependencies are lower bounds only (image pins live elsewhere, not checked).

### Other
- E1. No release builder found on lucia master or in nanose_infra.
- E2. lucia master config uses 100 and 200 permutations in different sections; N3 needs 50.
- E3. Overview reports score differences between Cloud Run CPU types; fix pending.
- E4. Model card (`write_model_card`) is not on lucia master.

## 3. Target design (extensions)

| Block | Reuse | Extend | New |
| --- | --- | --- | --- |
| Versioned data, training | yes | | |
| ETL, results API | yes | | |
| Release builder (training run -> manifest + weights -> DRAFT) | | | yes |
| Release contents | | lineage, code and library versions, metrics, decision rule, monitoring reference, test samples; flexible model set and permutations | |
| Registry | | approver; confirm status handling; rollback | |
| Evaluation gate (DRAFT -> VALIDATED; approval -> ACTIVE) | | SW-557 validation job if it exists | gate rules |
| Preprocessing and features | | parity tests first; then one source of truth | |
| Prediction job and results | | code/image version, flag enforcement | |
| Monitoring and feedback | | SW-573 failure alerts if built | drift, performance, new data versions |
| MLOps | | merge to main, pin versions, CPU fix, CI, release process | |

Choices: keep the GCS + Cloud SQL registry (no MLflow or Vertex); keep per-experiment
scoring (v1 "batch first" withdrawn); a person decides retraining; no feature store.

Open design option (Design 3), source of truth for transforms: (a) lucia calls
`nanose_infra.prediction`, (b) both use a library packaged from lucia, (c) two copies with
parity tests in CI. Start with (c), decide (a)/(b) after parity results.

### Infrastructure view (2026-12-01; merged into the report's Level 1 diagram)

One diagram: building (left), stored data and models (middle), serving (right); colour =
reuse / extend / build; dashed border = overview only or not checked.

| Component | Runs or lives on | Evidence |
| --- | --- | --- |
| Training | VM | `docs/NEW_VM_SETUP.md` |
| Release builder, gate and activation | VM | proposal |
| Datasets; release files and weights | Cloud Storage | code; overview |
| Registry, signals, results | Cloud SQL | branch code; live not checked |
| ETL jobs | runtime not checked | overview |
| Prediction job | Cloud Run job | overview |
| Results API | FastAPI service, hosting not checked | overview |
| Monitoring | scheduled job | proposal |
| Job image | Artifact Registry | assumed; confirmed only for the dashboard (`cloudbuild.yaml`) |

Suggested, not decided: keep Cloud Storage (not Artifactory) and Cloud Run (not
Kubernetes). Revisit Kubernetes if load time needs an always-running service, the company
already runs it, or CPU score differences cannot be fixed in code. Measure load time, run
time and memory; ask about the pending CPU fix.

### Release package groups (added 2026-12-01; named in the report diagram and its own section)

| Group | Contents | Today |
| --- | --- | --- |
| Predict | release ID and schema version; model keys, target label, positive class; weights with checksums; input rules; preprocessing and clustering settings; feature names, buffers, fill values; decision rule | in manifest, except the decision rule (database) |
| Trace | dataset ID and checksums; study, sites, filters, groups, label source; patient splits; training run, type, permutations, seed; hyperparameters, selection method; git commit, Python and library versions | not required by schema |
| Judge and monitor | metrics with intervals, grayzone share, by site and unit; evaluation set; intended use and limits; training distributions; test samples | not required by schema |

Proposed layout: `manifest.json`, `weights/<model>/`, `lineage.json`, `evaluation.json`,
monitoring reference, test samples. Outside the package: status and approver (registry),
training data (referenced by ID), code (git and image), predictions. Open: patient
identifiers in splits and test samples (coded and restricted, or kept beside the dataset).

## 4. Steps and gates

Design 1: verify etl-jobs, API, live release and registry with owners; requirements. Gate A.
Design 2: release contents, gate rules, monitoring. Gate B.
Design 3: release builder, shared transforms, registry and job changes. Gate C.
- B1. With owners: merge scoring code to main, pin versions, fix CPU difference.
- B2. Parity tests, lucia vs production, on the same exams.
- B3. Release builder in lucia with lineage.
- B4. Extend release schema and registry (lineage, metrics, decision, flexible shape).
- B5. Evaluation gate, activation, rollback.
- B6. One source of truth for preprocessing and features.
- B7. Monitoring on result tables; feedback into new data versions.
- B8. User docs and runbook.

Process: one plan file per workstream, stop for approval after each commit. Changes in
etl-jobs and nanose_infra need agreement with their owners.

Acceptance:
- lucia and production give the same scores within an agreed tolerance;
- every result traces to release, data version and code version;
- a tampered file, unsupported setting or wrong library version is refused;
- no release becomes ACTIVE without a recorded gate result and approver.

## 5. Open questions
1. How is a release built today, and what else does the real manifest hold?
2. What sets release statuses, and has a rollback been done?
3. Should LUCIA and ReLIVE models both score every experiment? Which result counts?
4. Does the SW-557 validation job exist and run?
5. Does etl-jobs reject releases with grid cleaning, blip filter or overrides enabled?
6. Where should the decision rule live?
7. Who owns changes in each repository?
8. Research or clinical/regulated use?
9. Which error costs more, who approves, minimum performance for a first gated release?
10. Label delay, new patients per month, an unused patient set?
