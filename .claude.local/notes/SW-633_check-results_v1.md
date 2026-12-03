# SW-633 Check results: release package fields against the code (2026-12-02)

Parent: SW-630. Field list: SW-632 (docs/SW-632_release-package-review.xlsx on branch
tram/sw-632-release-package-fields). Working detail: plans/plan_SW-633_field-check_v1.md.

Terms: **development code** = `lucia` (training and evaluation). **Prediction code** =
`nanose_infra.prediction` plus the Cloud Run job that scores real samples (also called serving).
The release package is the handoff between them.

## Summary

| Check | What | State |
|---|---|---|
| 1 | Do the "run record" fields exist in what `lucia` saves? | Done from code. Not confirmed on real run files. |
| 2 | Are the fields marked "design" saved anywhere? | Done from code |
| 3 | Dry run: answer Gilad's questions from real saved runs | Not done. Blocked by access. |
| 4 | `lucia` settings against the six-model release in `nanose_infra` | Done. Posted on SW-633 (comment 20537). |
| 5 | Find the release builder | Not done. Needs access outside `nanose_infra`. |

Limit for all: no saved runs exist on this machine and no real release file was seen.
Every "saved" below comes from reading code.

## Checks 1 and 2: field status (31 fields)

| Status | Fields |
|---|---|
| Saved (9) | P3, T1, T2, T4, T5, T6, T8, T10, J2 |
| Saved in several places (2) | T3 (patient splits), T7 (git commit, branch, uncommitted changes) |
| Partly saved (3) | J1 (no confidence intervals), J3 (no per site or sensor unit breakdown), J4 (patients listed in tracking files, not tied to the model) |
| Missing in `lucia` (8) | P11, T9, T11, J5, J6, J7, J8, J9 |
| Prediction side only (9) | P1, P2, P4 to P10 |

Notes:
- T9: only the dataset contract version is saved; no signal processing (ETL) version.
- T7: git identity is on the run manifest and holdout manifest, not on the model run record.
- T3: no single list per model; spread over feature run files, holdout assignment and tracking files, training session.
- P11: training fits a threshold on pooled validation; the rule used in production lives only in the database.
- J5: estimation compares with training, nothing compares two models or releases.

Existing is not the same as needed: reviewers answer Keep, Change or Remove for every row,
including the saved ones.

## Check 3: dry run (not done)

Needs: read access to the results bucket `nanose_ml` (no Google Cloud credentials and no `gcloud` on this machine),
or run folders copied from the Windows machine; and the IDs of 2 or 3 runs on the same dataset, ideally the ones
Gilad compared (`runs list --dataset-id` lists published runs).
Purpose: confirm check 1 on real files and show Gilad where tracing a model back breaks.

## Check 4: lucia against the six-model release (done)

Source: nanose_infra branch tony/sw-556-nanose-infra-1.1.5 (a4815b6), read-only clone. Static comparison.

Matches: cut and align, normalization (l2, minmax, robust, none), clustering (2-cluster KMeans, random_state 42,
n_init 10, cohesive, weighted_mean), feature sections and buffers, decision rule (grayzone on vote share, threshold on mean score).

Seven differences:
1. Prediction supports only fixed alignment, cohesive selection and weighted_mean. `lucia` also has majority selection and mean or median aggregation.
2. The release carries grid cleaning, blip filter and overrides flags; nothing else in `nanose_infra` uses them. A model trained with them on would be scored on differently prepared signals.
3. Prediction computes 11 feature types; `lucia` extracts many more (percentiles, cv, mad, gradient kurtosis, direction changes, time-series features). A model that selects one fails with "unsupported frozen feature".
4. `lucia` trains on one breath; prediction scores every breath on purpose (customer requirement). The release stores the training breath but does not use it.
5. Setting names differ (before_up_buffer vs before_up_trig, target_* vs fixed_target_length); no written mapping found.
6. Prediction requires buffers above zero; `lucia` accepts 0 (feature_selection_mrmr_consensus.yaml sets both buffers to 0), so such a model fails release validation.
7. Grid clean and blip filter settings are not in the release, only on/off flags.

Consequence: P7 to P10 need an agreed mapping from `lucia` settings; the parity test (J8) must cover differences 1 to 3 and 6
before any release. Tony to confirm differences 2 and 3 (code reading only).

## Check 5: release builder (not done)

Not found in `nanose_infra`. May be in `etl-jobs` or elsewhere. Bitbucket access to `etl-jobs` and
`experiment-status-api` is refused. Needs: ask Tony where it lives and for access. This also answers where the signal
processing version (T9) is stored.

## Gaps and proposed fixes

1. One record per model (option A): gather the Trace and Judge fields from the places above into one file per training run.
2. T9: find where the data side can supply the processing version.
3. J1, J3, J4: decide metrics and groups (open point 2), then add intervals and per-site tables.
4. J5, J7, J8: new work, part of the evaluation gate and release builder.
5. P11: decide owner and place (open point 3).
6. Close the parity differences above before a release is built from `lucia` output.

## Waiting on

- Gilad, Avichai, Tony: answers on the review workbook (Keep, Change or Remove per field; six open points).
- Tony: confirm differences 2 and 3; where the release builder lives; access to `etl-jobs`.
- Tram: Google Cloud credentials or run folders, and the run IDs, for check 3.

## Decisions after the checks

- Avichai: the prediction code must handle all the features lucia can produce (difference 3 is a gap to close).
  lucia `src/core/feature_extraction.py` defines about 86 feature types per section, plus percentiles and an
  `n<count>_i<index>` naming scheme; prediction supports 11, and names differ (`skew` vs `skewness`).
- T9 reworded to the signal preprocessing version (prediction code version the model was checked against);
  signal engineering (ETL) not recorded, it barely changes (Avichai).
- Check 3 results: `SW-633_check3-tracing-results_v1.md`.

## Log

- 2026-12-03: report posted (comment 20545); check 4 comment updated with Avichai's feature decision; SW-633 Done.

- 2026-12-02: checks 1, 2, 4 done; 3 and 5 blocked. Check 4 posted on SW-633.
