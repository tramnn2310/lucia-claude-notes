# SW-647: every dataset records its source, filters and filtering methods (DRAFT, 2026-12-15)

Goal (Tram, from the 2026-12-14 meeting): organize the datasets in `nanose_ml` so that each one shows its data source,
the filters applied and the methods used to create it, as Eran does by hand today. Not approved yet.

## What is recorded today (checked in the bucket 2026-12-15; field names and settings only)
- 16 dataset manifests. 10 say only `source.kind = local-files`; 4 say `cloud-sql` (2 of them also record
  `exclude_qa` and `labeled_only`); 2 use their own format (`lab-pins-2026-09-26`, `eran_61_type1`).
- The publisher has no field for a parent dataset, filters or manual drops (`src/datasets/manifest.py`), so
  publishing `LI_TYPE2_BP` did not carry over Eran's record. It lives only in `LI_TYPE2_BP_meta.json`.
- Eran's records are useful but each has different fields, e.g. the source is `source_gcs_uri`, `source_pickle`,
  `source_measurements`, `ri_pickle` or `source_pin`. Only `LI_TYPE2_BP` names a bucket source with its checksum.
- Missing from all of Eran's records checked: the script and git commit, and rows before/after each filter.
- Manual drops: `LI_TYPE2_BP` gives a reason for the 72 force-included channels, not for the 86 dropped ones;
  `RI_TYPE2` gives none; `eran_61_type1/trace_drops.csv` has a `note` column.

## Proposal
One `lineage.json` per dataset folder, same fields everywhere, next to `manifest.json`:

| Field | Content |
|---|---|
| `kind` | `raw` (from the database) or `derived` (made from other datasets) |
| `sources` | raw: database, query type, query options, extraction date. derived: parent dataset ID, file, sha256 |
| `steps` | ordered list: method, parameters, reason, rows/patients before and after |
| `manual_changes` | drop/include list: file name, sha256, counts, who reviewed. Never the IDs themselves |
| `code` | script, git commit, uncommitted changes yes/no |
| `created_by`, `created_at`, `description` | |
| `unknown` | what could not be recovered, so a gap is visible and not silent |

Folder layout (existing folders and paths do not move: manifests are immutable and runs point to them):

    datasets/<dataset_id>/manifest.json
    datasets/<dataset_id>/lineage.json
    datasets/<dataset_id>/data/*.pkl
    datasets/<dataset_id>/filters/<manual drop list>      (contains patient IDs: bucket only, never repo or Jira)

## How it is recorded: people choose, the tool records
- The person writes the choices in a small file: parent dataset, ordered filter steps with settings and reason, and a
  manual drop list (exam, channel, reason) with the reviewer.
- A script applies the file and writes `lineage.json`: parent checksum, rows/patients before and after each step,
  drop-list checksum and counts, script, git commit, date, who ran it.
- Safety check before publishing: compare the new dataset with its parent. Rows removed, or signals changed, that no step
  explains are reported and publishing is refused until explained. This also catches filtering done in a notebook.
- Limits: reasons missing from older datasets must come from the owner; a new kind of filter needs code once.

## Step 0: rebuild test on LI_TYPE2_BP (read-only, before building anything)
Question: is what Eran recorded enough to rebuild the dataset from its parent?

1. Download to a temporary folder: the parent `clinical-li-site1-ri-site1-2026-11-03/data/full_LI-Site1_2026-11-03.pkl`
   (552 MB), the published `LI_TYPE2_BP` pickle, its `_meta.json` and `_manual_drops.json`. Verify the checksums.
2. Find a row key that is unique in both files, and match every published row to a parent row.
3. Apply the recorded filters in order (breath 2, sensor `type_2`, length gate 60/122, manual drops, forced includes, late
   drops) and count rows after each.
4. Compare with the published 388 rows: same rows, extra, missing; same signals or changed; changed columns.

| Result | Meaning |
|---|---|
| Every row matches a parent row by a unique key | The safety check is possible |
| Rebuilt = the same 388 rows | Recorded fields are enough |
| Different rows | Something is not recorded: list what, add a field or ask Eran |

Rules: throwaway script, no bucket or repo change; print counts only, no patient IDs; delete the data afterwards.
Stop after the result for Tram's review before workstream 1.

## Workstreams
1. Agree the fields (Avichai, Gilad, Eran).
2. Code: `publish_clinical_dataset.py` takes `--lineage`, checks it (parent exists and checksum matches) and uploads it
   before the manifest. A derived dataset without lineage is refused or warned about (decision 2). Unit tests.
3. Helper for filtering scripts that records each step with its before/after counts. First user: one `pin_*` script
   (depends on SW-657: Eran's answer on those scripts).
4. Fill in existing datasets: add `lineage.json` only, no data file changed. `LI_TYPE2_BP` first, from its meta file.
   Owners supply what is missing; the rest goes under `unknown`.
5. Docs: `shared_datasets.md`, `PIPELINE_V2_ARCHITECTURE.md` (with SW-649).

## Decisions needed
1. Fill in existing datasets, or only new ones? Includes the 4 folders Tram said to leave alone (2026-12-15).
2. Derived dataset without lineage: refuse or warn? (Runs: Avichai chose warn in SW-642.)
3. Must every manually dropped channel have a reason?
4. One ticket or split: SW-647 for the bucket, a new ticket for the code?

## Step 0 result (2026-12-15): DONE, the recorded fields are not enough
Both checksums matched. Data and scripts deleted; nothing changed in the bucket or repo.

- **Matching works:** `file_write_time` + `unit_id` + `device_channel` is unique in both files; 388/388 rows found in the
  parent, and no value changed in any of the 31 columns. The safety check is possible.
- **Rebuild:** breath 2 + type_2 sensor + not QA = 2,610 rows; VALID minus recorded drops plus forced includes = **1,686
  rows, against 388 published**. All 388 are included; 1,298 are extra.
- The manual lists are accurate: 0 of the 86 dropped channels, 2 whole exams (24 rows) and 2 late drops are in the
  dataset; all 72 forced includes are.
- **What explains the extra rows:**
  | Extra rows | Likely reason | In his record? |
  |---|---|---|
  | 706 | Study group other than LC / NOT_LC (no eCRF data, IPN) | Only visible from the group counts, not as a filter |
  | 486 (64 exams) | Whole exams left out; 57 of the 64 are before 2025-02 or in 2025-09 to 2025-12 | No |
  | 106 (inside his exams) | Probably the automatic shape check his notes mention ("red shape hf / mid") | Mentioned in notes, no rule or limits |
- The date pattern is an observation, not a confirmed rule: ask Eran.
- Length gate: not applied in the count above. Its limits are recorded, but not how the length is measured. The three
  measures tried would each remove 11 of his own rows. It cannot explain the gap (at most 145 rows).
- Not recorded either: the script. `LI_TYPE2_BP` is not named anywhere in the repo on this machine's checkout.

Effect on the design: `steps` must also cover cohort selection (study group, date range, exams left out) and automatic
quality checks with their limits and how each value is measured. Compare-with-parent check is worth building.
