# SW-633 Check the release package fields against the code (v1, 2026-12-02)

Status: In Progress since 2026-12-02. Parent SW-630. Field list: plan_SW-632_release-package-fields_v1.md
(and docs/SW-632_release-package-review.xlsx, sent for review). No code changed.

## Method and limits

- Read the code in `lucia` that writes run records (branch tram/sw-589-estimation-tools, 16f2ee6).
  Serving side: release format already read earlier (nanose_infra, a4815b6).
- No saved runs exist on this machine, so every "saved" below is from the code, not from a real run
  file. To close this: open one published run (`runs pull`) and compare. (Check 3, dry run.)
- Not reachable: etl-jobs, the release builder, any real release file.

## Status per field (code reading)

Status values: Saved, Partly, Missing, Several places.

| # | Status | Where / note |
|---|---|---|
| P1-P10 | Serving side only | Read earlier in the release format; `lucia` does not write a release. Parity with training not yet compared. |
| P3 | Saved | `group_comparison` and `target_column` in the model run record and its resolved config |
| P11 | Missing in lucia | Training fits a threshold on pooled validation (operating_points.csv, strategy top_left or Youden) and a grayzone accuracy band (low_acc, high_acc). The serving rule lives only in the database. |
| T1 | Saved | Run manifest: dataset_id, contract_version, selection_id, source_uris, checksums |
| T2 | Saved | Run manifest (include_sites) and resolved config; holdout filter_summary.csv |
| T3 | Several places | Feature run: train_validation_set.pkl, test_set.pkl. Holdout run: holdout assignment csv, train/validation/test tracking csvs. Training session: patient counts and overlap. No single list per model. |
| T4 | Saved | model_run_id and feature_run_id in the model manifest; holdout_run_id and base_run_id in the holdout manifest |
| T5 | Saved | Run manifest: effective_config path and sha256; model run: resolved_model_config.yaml with model_config_hash |
| T6 | Saved | Model run record and resolved config: permutations, random_seed, val_size, model definitions, selected_feature_count; seeds list in run manifest. Selected feature names: holdout manifest and selected_features csvs; feature run metadata. |
| T7 | Several places | Run manifest identity (git_commit, git_branch, git_dirty); holdout manifest identity; tracker config. The model run record does not carry it (reachable through the feature run). |
| T8 | Saved | Run manifest "environment": Python version, platform, all package versions (feature run only) |
| T9 | Missing | Only the dataset contract_version is saved. No signal-processing (ETL) version. Needs the data side. |
| T10 | Saved | Owner in run manifest; created_at and updated_at in manifests |
| T11 | Missing | No purpose note field |
| J1 | Partly | Holdout operating_points.csv: sensitivity, specificity, accuracy, AUC, TP/FN/TN/FP per population. No confidence intervals. Training run: per-set metrics tables. |
| J2 | Saved | greyzone_pct and n_greyzone in operating_points.csv; greyzone count in the decision metrics table |
| J3 | Partly | Populations include test-only site groups; no breakdown per site or per sensor unit. Estimation manifest counts rows by study group and sensor type. |
| J4 | Partly | Holdout test-set tracking files list the patients; estimation manifest records input file sha256, patient count, row counts. Not tied to the model as one field. |
| J5 | Missing | Estimation compares with training (compare_with_training); nothing compares two releases or models |
| J6, J9 | Missing | Person-written fields; none exist |
| J7 | Missing | No training distribution summary (class balance by site, feature summaries) found |
| J8 | Missing | No test samples with expected scores |

Counts (31 fields): Saved 9 (P3, T1, T2, T4, T5, T6, T8, T10, J2); several places 2 (T3, T7); partly 3 (J1, J3, J4);
missing in lucia 8 (P11, T9, T11, J5, J6, J7, J8, J9); serving side only 9 (P1, P2, P4 to P10).

## Gaps and proposed fix (for the SW-633 report)

1. One record per model (option A): collect T and J fields from the places above into one file.
2. T9: ask the data side where the processing version can be read.
3. J1, J3, J4: decide metrics and groups (open point 2), then add intervals and per-site tables.
4. J5, J7, J8: new work; belongs to the evaluation gate and release builder.
5. P11: decide owner and place (open point 3).

## Check 4: lucia settings vs the six-model release (2026-12-02)

Read nanose_infra tony/sw-556-nanose-infra-1.1.5 (a4815b6), prediction/ package, against lucia
configs and code. Static comparison; no run, no real release file.

Match (same names or same logic):
- Cut and align: before_up_buffer / after_down_buffer, fixed alignment, target landmarks, 5-point smoothing in the flat parts
  (lucia before_up_trig / after_down_trig, alignment_strategy fixed).
- Normalization: l2, minmax, robust, none exist on both sides.
- Clustering: KMeans 2 clusters, random_state 42, n_init 10; cohesive selection; weighted_mean.
- Feature sections and buffers: increase_buffer, recovery_buffer, four sections.
- Decision: serving mirrors lucia model_report (grayzone on vote share, threshold on mean score).

Differences (parity risks):
1. Serving supports only fixed alignment, cohesive selection and weighted_mean. Lucia also allows majority selection and
   mean or median aggregation. A model trained with those cannot be served.
2. Serving parses grid_cleaning_enabled, blip_filter_enabled and apply_overrides, but nothing else in nanose_infra uses them.
   A model trained with grid_clean, blip_filter or overrides on would be scored on signals prepared differently.
3. Serving supports 11 feature types (skewness, kurtosis, iqr, gradient_skew, second_deriv_skew, inflection_points, peak
   positions, valley positions, peak_height_std, wavelet_entropy_scale_2, outlier_ratio). Lucia extracts many more
   (percentiles, cv, mad, gradient_kurtosis, direction_changes, time-series features). A model that selects one of those
   fails with "unsupported frozen feature".
4. Lucia trains on one breath (breath_number 2 in validation_only.yaml). Serving deliberately scores every breath
   (not enforced, customer requirement). The release stores the training breath but does not use it.
5. Release setting names differ from lucia (before_up_buffer vs before_up_trig, target_* vs fixed_target_length,
   signal_length range). A builder must translate; the mapping is not written down anywhere found.
6. Serving requires positive integers for all buffers; lucia accepts 0 (feature_selection_mrmr_consensus.yaml sets
   increase_buffer 0 and recovery_buffer 0). Such a model fails release validation.
7. The release carries no field for the lucia grid_clean or blip_filter settings, only on/off flags.

Implication for the field list: P7 to P10 need an agreed mapping from lucia settings, and the release gate (J8 parity test)
must cover items 1 to 3 and 6 before any model is released.

## Still to do

- Check 3: dry run on two or three real runs (needs access to published runs, `runs pull`).
- Check 5: find the release builder (outside lucia?).
- Re-verify the table against a real run; then write the SW-633 report.

## Log

- 2026-12-02: check 4 done (see above).
- 2026-12-02: SW-633 moved to In Progress. Read the run-record code; first status table drafted.
