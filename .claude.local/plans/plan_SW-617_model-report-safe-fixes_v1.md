# SW-617 + part of SW-618: model report fixes (v1, 2026-12-16)

Status: DRAFT, waiting for Tram's review. Nothing implemented.
Branch: `tram/sw-617-report-threshold-default` from `origin/master` (line numbers checked at 2c97a68).
Goal: no report fits its threshold on the test set by default, tables name the set they show, and age is age at
sampling when the sample date is known.
Main file: `src/visualization/model_report.py` (called "report" below).

## W1. SW-617: threshold default
| Where | Change |
|---|---|
| report L3695, `build_relive_confounding_factor_report` | Default `"test"` -> `"validation"` |
| report L2217, L3123, L4743 | Fallback for an empty value: `"test"` -> `"validation"` |
| report L3725, L4365 | Docstrings: default is `validation` |

Already `validation`, no change: LUCIA builder (L4343), both cluster builders (L7413, L7482), holdout comparison (L8323),
pipeline stage (`model_reports.py` L60, L169).

Effect:
- Pipeline reports: none. The stage always passes `roc_curve_set`. No other direct call to the ReLIVE builder is on master.
- A direct ReLIVE call without `roc_curve_set` gets its threshold and ROC plot from validation. Its factor sections also
  move from test to validation, because `factor_set` follows `roc_curve_set` when it isn't given (as in LUCIA).
- Passing `roc_curve_set="test"` still works.

Not changed: if the chosen set has no rows, the threshold is fitted on all rows without a warning (L2238-2244,
L4757-4763). A file with only test rows is therefore still fitted on test. Decision 1.

Tests: all public builders default to `validation`; the ReLIVE builder without the argument gives the same threshold as
with `"validation"`, on data where validation and test give different thresholds.

## W2. SW-618: labels name the right set
| Where | Change |
|---|---|
| report L3126, L4750 | `participants in Test` -> `participants`. The table has one row per set, with a `set` column |
| report L3378, L5061 | `High Risk Summary` -> `High Risk Summary (<set>)`, using `factor_set`, the set its rows come from |

The finding says the High Risk table uses `roc_curve_set` rows. Today it uses `factor_set`, which is the same set unless
the caller passes another one. Holdout reports pass `test`; training reports show validation.

Not changed: L705-706 and L781-782, in an older report function; check which rows they count before touching them.
No code, doc or notebook on master reads these headers by name. Numbers don't change.

Test: build a report with `roc_curve_set="validation", factor_set="test"`; the heading says test, no header says
"in Test".

## W3. SW-618: age at sampling
Today LUCIA age is `current year - birth_year_per` in two places (L2934, L6658), so a patient can change age group when
the report is rebuilt in a later year. ReLIVE uses the breath day, and today's date only when no row has an age (L2919).

Which reports have a sample date:
| Report | Date available |
|---|---|
| LUCIA holdout (cluster level) | Yes, `file_write_time`. Same for trace level if the column is kept: check first |
| LUCIA training (patient level) | Only with `sql_path` (`breath_sample_date`). The one config that has the setting leaves it empty |
| ReLIVE holdout | Already correct |
| ReLIVE training | No, the stage passes no clinical folders |

Change: one helper for the LUCIA age, used in both places:
1. Sample date = `file_write_time`, else `breath_sample_date`. Age = sample year - birth year (eCRF has only the year, so
   it can be 1 year off).
2. Some rows have a date, this row doesn't: age `unspecified`. Never mix two kinds of age in one table.
3. No row has a date: decision 2.

Effect: some patients move to a younger age group in LUCIA holdout reports, so the age tables, p-values and histogram can
change. AUC, threshold and accuracy don't. Say this in the PR.

Tests: sample in 2024 and birth year 1960 gives 64 whatever today's date is (fake "now"); missing date gives
`unspecified`; the tables and the statistics use the same age groups; no date in the report follows decision 2.

## Decisions for Tram
1. Chosen set has no rows: leave as is, or log a warning? **Recommend: warning only**, in W1. Raising an error could
   break reports that work today.
2. No sample date at all (LUCIA and ReLIVE training reports): keep today's date but say "age at report date" in the
   report, or drop the age sections? **Recommend: keep and label.** The age can still change later, but the reader
   knows. Getting the date into training reports is a separate change.

## Out of scope (waiting for Eran)
SW-614, SW-615, SW-616; in SW-618 the greyzone boundary and confidence intervals. SW-618 stays open after this PR.

## Conflict risk
- `gilad/relive_type5_beta` (2026-12-14) rewrites the ROC blocks right after both High Risk headings. It doesn't touch
  the lines changed here, but W2 is next to them. Do a trial merge before the PR.
- `avichai/lucia_and_reprots` (2026-11-23) also edits the report.
- `docs/pipeline_review_findings.md` is edited on 2 open branches (`gilad/eran-tsf-thirds-on-master`,
  `eran/tsf-thirds-scale-dec8`): change only M18 and L17.

## Steps
1. Worktree from fresh `origin/master`. Test environment: the existing one lacks `bs4`, needed by
   `test_lucia_confounding_report.py`. Run the report tests before any change as the baseline.
2. W1: test first (must fail), fix, commit, push, **stop for review**.
3. W2: same, **stop for review**.
4. W3: same, **stop for review**.
5. `pipeline_review_findings.md`: M18 FIXED, L17 partly fixed. Tram reviews the wording before commit.
6. Full unit tests, trial merge with `gilad/relive_type5_beta`. Tram opens the PR; link it on SW-617 and SW-618.

Checks: tests pass; one LUCIA and one ReLIVE report on made-up data, before and after, differ only where this plan says.
No patient data needed.

## Definition of done
- No public report builder defaults to the test set for its threshold.
- Set names in headings match the rows shown.
- LUCIA age doesn't depend on the report date when a sample date exists; when none exists, the report says so.
- PR merged, SW-617 Done, SW-618 updated with what is left.

## Log
- 2026-12-16: v1 written.
