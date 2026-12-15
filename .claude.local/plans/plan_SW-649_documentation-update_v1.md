# SW-649 Documentation update (v1, 2026-12-15)

Status: W1 and W2 done and pushed (a19c6e7). PR #71 opened, waiting for review and merge.
Branch: `tram/sw-649-doc-update` from `origin/master` (checked at d96c2d9). Docs only; the only code-side edits are 2 comments (W2, TYPE1_61).
Goal: the docs name only files that exist, and show the bucket as it is. Line numbers are from d96c2d9.

## W1. Bucket layout
Where the tree comes from: it describes what exists, it is not a new structure.
- Checked in the bucket 2026-12-15, down to run level: `datasets_models/{lucia,relive}/{datasets,results}/`,
  `model_runs/` with `api models`, `avichai`, `eran`, `gilad`. No `models/` folder. The run path matches the code
  (`src/core/config/paths.py`).
- Older runs have one more level, `results/<dataset_id>/sites_<sites>/<owner>/...`: 6 lucia datasets, no relive ones.
  The code stopped writing it on 2026-11-05 (aac57b7); the last run with it is from 2026-11-09. The docs show the current path and mention the old one.
- 173 run folders, only 5 with a run-level `manifest.json`. 149 hold only audit Excel files, which the stages upload by default (`upload_audit`).
- Agreed by Avichai: `model_runs/<person>/` stays as personal work.

| Doc | Change |
|---|---|
| `PIPELINE_V2_ARCHITECTURE.md` L129-208 | Replace the tree with the one below; replace `lucia` by `<study>` in the dataset and results paths; remove the `models/` branch; replace L207-208 (`Gilad_data/`): the folder was moved to `model_runs/gilad/` |
| `shared_datasets.md` L9-23 | Same tree, shorter. Results path: remove the `<selection>` level from the tree and add one line: some older runs (up to early November 2026) still have it. Remove `models/` |
| `NEW_VM_SETUP.md` L433-444 | Says approved models go under a `models/` prefix that doesn't exist. Replace with: no agreed location yet (SW-630) |
| `README.md` L33-35 | `notebooks/gilad/` "frozen legacy parity references": most are now in `notebooks/gilad/archive/`. Use `<study>` in the results path, drop `Gilad_data` |

```text
gs://nanose_ml/
├── datasets_models/
│   └── <study>/                         lucia or relive
│       ├── datasets/<dataset_id>/       manifest.json, data/*.pkl
│       └── results/<dataset_id>/<owner>/<experiment_name>/<run_id>/
│                                        manifest.json, feature_runs/, holdout_runs/, models/<model_run_id>/
└── model_runs/<person>/                 personal work, not published runs
```

Text to add under the tree:
- A folder without `manifest.json` is not published: pipeline commands and `runs list` don't see it. Most run folders
  under `results/` are like this, so a folder there doesn't mean the run was published.
- Some older runs (up to early November 2026) have an extra `sites_<sites>/` level after `<dataset_id>/`.
- `model_runs/` is personal: the pipeline doesn't write there and `runs list` doesn't read it. Publish data before
  running a model on it. The pipeline doesn't check this for `--clinical-path` runs (no warning found in the code).
- `model_runs/api models/` holds the models used by the results API; its permanent place is decided in SW-630.
- Not the same as the local `<run>/model_runs/<model_run_id>/` folder (architecture L280, 455): say so in one line.

## W2. Stale paths and descriptions
| Doc | Change |
|---|---|
| `shared_datasets.md` L98 | The script moved: `notebooks/avichai/algo_data_download.sh`. Fix the path and link |
| `pipeline_v2_configuration.md` L210-213 | Mark the lab route "not on master" and name Eran's branch (decision 1) |
| `pipeline_v2_configuration.md` L230-231, L381-383 | Same for `scripts/build_lab_reports.py` only. The reports themselves are on master: keep their description |
| `PIPELINE_V2_ARCHITECTURE.md` L376-377 | Drop the link to `LAB_PIPELINE_END_TO_END.md`; point to the configuration doc |
| `pipeline_v2_canonical_modules.md` L3-5 | The `notebooks/gilad/pipeline_v2_*` chain is archived: describe the pipeline commands and stages instead |
| `pipeline_v2_canonical_modules.md` L28-49 | Remove the 4 deleted modules; keep `Feature_Extraction_BB_June3_LUCIA.py` (only archived notebooks import it); remove the `training.py` paragraph (file gone) |
| `pipeline_v2_canonical_modules.md` L51-90 | Add the missing `run_holdout` and `run_estimation`; update the last paragraph on Gilad's old notebooks |
| `REPRESENTATION_PROJECT_ONBOARDING.md` L361-363 | Notebook isn't in the repo: say "prototyped earlier (notebook not in the repo)" |
| `TYPE1_61_CROP_WP_M1_A070_PW2_HANDOFF.md` | DROPPED 2026-12-15, back to SW-657 (see Log). Was: move to `docs/archive/` (from SW-657; Avichai answered "Remove instead", archived like the other 3). Update the path in the comments of `configs/pipeline/experiments/type1_61_crop_wp_m1_a070_pw2.yaml` L13 and `tests/unit/test_type1_61_crop_wp_handoff_config.py` L3 |

## Not stale (leave)
- Architecture L773 "configs/manifests/artifacts" and shared_datasets L155 "notebooks/scripts": lists of words, not
  paths.
- User guide `configs/experiments/my_experiment.yaml`: an example the reader creates.
- `pipeline_review_findings.md`: log of past state. `docs/archive/`: not maintained.

## Out of scope
- Command and option descriptions (SW-659, SW-660); publish and pull destinations (SW-661); dataset lineage (SW-647);
  one requirements file (SW-657). Each ticket updates its own docs.
- The `.pptx` files.

## Conflict risk
`pipeline_v2_configuration.md` is edited on 14 open branches, two updated 2026-12-14
(`gilad/relive_type5_beta`, `gilad/eran-tsf-thirds-on-master`). Change only the lines listed. No open branch with a
shared history edits the architecture, shared datasets, canonical modules or onboarding docs.
The TYPE1_61 doc is edited on 8 open branches (7 of Eran's, `gilad/relive_type5_beta`): move it without editing its text,
so git can follow the rename.

## Steps
1. Worktree from fresh `origin/master`. W1, check, commit, push, stop for review.
2. W2, check, commit, push, stop for review.
3. Trial merge with the two active Gilad branches. Tram opens the PR; link it on SW-649.

Checks:
- Re-run the stale-path check on every `docs/*.md` and `README.md`. Expected left over: the "Not stale" list, and the lab
  route lines marked "not on master".
- Every relative link in the edited docs opens an existing file.
- `gcloud storage ls` (read-only) down to the dataset and run level matches the tree: done 2026-12-15.
- Unit tests that read docs (`test_grid_clean_doc.py`) and `test_type1_61_crop_wp_handoff_config.py` pass.

## Decision for Tram
1. Lab route: mark "not on master" and name a branch, or remove the text? Proposed: mark. The config, both scripts and
   the doc exist together on 4 of Eran's branches: `new-trig-eran-cliff-share`, `post-pr-continuation-cloud`,
   `type1-61-reproducible-wave`, `w144-abmerge-reproducible-wave`. Ask Eran which one is current; SW-646 should keep at
   least that one.

## Log
- 2026-12-15: plan written.
- 2026-12-15: Tram decided not to merge SW-649 with SW-657; the TYPE1_61 doc moved here from SW-657.
- 2026-12-15: bucket checked down to run level; added the old `sites_` level and the count of unpublished run folders.
- 2026-12-15: Tram approved W1. Done in b0c3091, worktree `C:\10. NANOSE\lucia-sw-649`. Trees also show `model_runs/` (publish-results) next to `models/` (publish-model, publish-models).
- 2026-12-15: W2 done in b021440 (pushed). 22 tests pass. Relative link in the TYPE1_61 doc updated for the move. Trial merge: `gilad/eran-tsf-thirds-on-master` clean; `gilad/relive_type5_beta` conflicts only on the TYPE1_61 doc, which it moves to `docs/relive_review_2026_nov/`. Unpublished-data warning: new ticket SW-666, not linked to SW-630.
- 2026-12-15: TYPE1_61 move undone in 4f5198d (Tram): Gilad's branch moves the doc to `docs/relive_review_2026_nov/`. The two comments are updated in SW-657 after it merges. Trial merges with both Gilad branches are now clean. Jira descriptions of SW-649 and SW-657 updated.
- 2026-12-15: Avichai (via Tram): personal models in `model_runs/<person>/`; published models in `datasets_models/<study>/results/`, also used by the API; current published ones move to `results/archive/`, current API models to `results/`. Docs updated in a19c6e7 ("agreed, not done yet"). Replaces the "no agreed location yet" text in W1. The bucket move is not part of SW-649.
- 2026-12-15: Tram opened PR #71 (https://bitbucket.org/nanosemedalgoteam/lucia/pull-requests/71); web link added on SW-649.
