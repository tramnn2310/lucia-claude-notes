# SW-633 Check 3 results: where tracing a model breaks (v1, 2026-12-03)

Parent: SW-630. Ticket: SW-633, check 3 (dry run on real saved runs). Field list: SW-632 workbook.
Field status by code reading (checks 1 and 2): `SW-633_check-results_v1.md`.

## Scope and limits

- Source: published runs in `gs://nanose_ml/datasets_models/lucia/results/` and the release manifest in
  `gs://nanose_ml/model_runs/api models/lucia/lucia_k100_s-type_2_savemodels_20261007/`. Read directly from the bucket;
  nothing saved locally, nothing in the bucket changed.
- Runs read: `eran57` (base, feature and holdout runs), three `clinical-multisite-2026-08-18-v1` runs (BC test, LI + RI smoke,
  single model), `ri-site1` 150 permutations (source folder and derived report), release `20261007`.
- Chosen by what was available (runs with a manifest, plus the only release found). Not the runs Gilad compared.
  The results show that tracing can break in these ways, not how often across all models.
- Not opened: weights, `.pkl` data, patient tracking files. The `eran57` dataset checksum was not verified against a copy.

## Where tracing breaks

Following a model back means going from its weights to its record, then its parent runs, the dataset file, signal
engineering, and the code.

| Step | Where it breaks | Example |
|---|---|---|
| Release → training run | No recorded link. Only folder names in the weight paths, and no training records found | Release `20261007`, the production model |
| Weights → model record | Weights with no per-model manifest | Multisite BC: 900 weight files |
| Model record → parent runs | The model record lacks data, code and environment; its feature run isn't published | Multisite single model |
| Run → dataset file | Empty checksum, a named folder that doesn't exist, or no file hash | Multisite runs; `eran57`; `ri-site1` |
| Run → code | Uncommitted changes, commits not in the repo, or no commit on the model record | Multisite; `ri-site1`; model run |
| Dataset → signal engineering | Never recorded | All runs |
| Run → weights | No weights saved | `eran57` holdout |

## What we can trace about a model today

- Configuration, verified by hash (3 runs)
- Training settings, seeds and selected features
- Target groups
- Holdout metrics and grayzone share
- Run IDs, owner and date
- Environment, on base runs only

## What we can't

- How the production release was trained: data, code or run
- The exact data file when the checksum is empty
- The exact code when changes were uncommitted
- The signal engineering version of the data
- Anything when only the model record is published

## In short

Configuration is well traced. Data, code and the link from a release back to training are where tracing breaks.
That matches Gilad's problem, and it's what the Trace fields and one record per model are meant to fix.

## Effect on field status (from code reading to real files)

- T1 data version: Saved → Partly saved (empty checksums in both multisite base runs; no dataset field on the model run).
- T8 environment: Saved → Partly saved (missing on the model run).
- T4 run links: saved, but can point to an unpublished run.
- T7 code version: saved in several places, uneven (missing on the model run; uncommitted changes in some runs).
- Confirmed: P3, T2, T3 (existence only), T5, T6, J2; J1 and J3 partly, as predicted.
- Still missing: P11, T9, T11, J5 to J9 (`ri-site1` has hand-made comparison and limits text, not standard fields).

## Still to do

- Repeat on 2 or 3 models Gilad actually compared.
- Find the training records of release `20261007`.
