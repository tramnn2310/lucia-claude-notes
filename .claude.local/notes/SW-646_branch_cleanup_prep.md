# SW-646 branch cleanup: prep (2026-12-08)

Re-checked against `origin/master` (`3bb79ed`) on 2026-12-08: 100 remote branches, 39 fully merged.
Every branch the workbook marks "Delete (merged)" is still fully merged (no commits that master lacks), and
no other branch is. Nothing has been deleted.

## Done 2026-12-10: 54 branches deleted from Bitbucket (Tram approved; Gilad's answers in the workbook)

Re-checked right before deleting (after `fetch --prune`); each delete used `--force-with-lease` on the recorded
commit, so a branch that had moved would not have been deleted. Bitbucket: 102 branches before, 48 after.

- **39 merged** (Wave 1 table below): every commit already in master.
- **6 covered** (Gilad: delete): every change is already on `gilad/relive_type5_beta` or `gilad/lenny_archive`
  (`git cherry`: 0 missing).
- **9 legacy** (Gilad: "Legacy code before pipeline"): 138 commits not on any other branch. Kept as tags
  `archive/<branch>` (pushed and checked on Bitbucket before deleting).

Restore any of them: `git push origin <commit>:refs/heads/<branch>` (legacy: `git push origin
archive/<branch>^{}:refs/heads/<branch>`).

| Group | Branch | Commit ID |
|---|---|---|
| covered | gilad/pipeline_sensor_clusters | `09a6a7a0540b` |
| covered | gilad_pr_9_NOV | `afb4dd2bd23b` |
| covered | lenny/post_pipeline | `280b3509b4ef` |
| covered | lenny/new_pipe | `ac4fc3c74ff4` |
| covered | lenny/data_change_may | `84bf5725cbca` |
| covered | lenny/adding_tuning | `cc22a5b2822f` |
| legacy | gilad/limonene_spiking | `e05bf763b63b` |
| legacy | gilad/Lucia_jan11 | `d1c182e60cae` |
| legacy | gilad_clustering | `41a8b27ddd70` |
| legacy | gilad/url_embeddings | `fe00e8ddac9a` |
| legacy | NFLD_aug24_results | `affa95f4bd4d` |
| legacy | veiwing_AN_data | `daef09bd706b` |
| legacy | gilad/spiking_master_merge | `d5bea7fb30e8` |
| legacy | gilad/Lucia_results_updated_jan11 | `9324f4b81855` |
| legacy | per_patient_analysis | `fddef7bdb472` |

**2026-12-10, Tony's 4 branches deleted** (Tony: delete; he re-pushes from his local copy if needed). 44 left.

| Branch | Commit ID | Commits not in master |
|---|---|---|
| tony/unified-model-dashboard-cloudbuild | `0bbb75ee1825` | 3 |
| lab_experiment_query | `99b1186d1e29` | 1 |
| tony/upgrade_investigate_in_cloud | `bee3008f08c0` | 2 |
| tony/create_spiking_pipeline | `5fe7374d8aa6` | 2 |

**2026-12-11, Avichai's 4 branches deleted** (workbook Owner answer "Remove instead"). Each kept as tag
`archive/<branch>`, checked on Bitbucket before deleting. 39 left.

| Branch | Commit ID |
|---|---|
| avichai/eran-reproduction-check | `fa22f8463be7` |
| avichai/signal_humid_combination | `d10c1a8e5a45` |
| avichai/Lucia_jan11_from_lenny | `d5ac40578764` |
| avichai/add_cloud_pipeline | `cc73e6ee725f` |

Avichai keeps `avichai/lucia_and_reprots` ("Agree" with keep).
**2026-12-11, `avichai/notebook_updates` deleted** (Tony's 3 commits; Tram approved). Commit `88ce9d29a768`, kept as
tag `archive/avichai/notebook_updates`. 38 left.

**2026-12-14: `gilad/pipeline_dev` is kept** (Tram). No Gilad branch is left to act on.

Still open: Eran's branches. Gilad kept `gilad/lenny_archive` and `pipeline_v2_pr_clean_code` (merge later; SW-651).

## Wave 1: the 39 merged branches (ready; needs Avichai's OK on P8)

Safe: every commit on them is already in master. The last commit ID is kept here so any branch can be restored:
`git push origin <commit>:refs/heads/<branch>`.

| Owner | Branch | Last commit | Commit ID |
|---|---|---|---|
| Avichai | `avichai/fixes_to_label_scheme` | 2026-02-03 | `f297f0ff98` |
| Avichai | `avichai/merge_model_pipeline_gilad` | 2026-08-13 | `339b38a453` |
| Avichai | `avichai/merging_branches` | 2025-11-30 | `9cb6989f2a` |
| Avichai | `avichai/model_pipeline1_0_1_upgrades` | 2026-09-07 | `8a675227d4` |
| Avichai | `avichai/new_label_scheme` | 2026-01-12 | `25d5937831` |
| Avichai | `avichai/pipeline_v2_merge_scoped` | 2026-11-02 | `8cfd5aa330` |
| Avichai | `avichai/remove_label_scheme_and__added_notebooks` | 2026-03-30 | `a43f36d6dd` |
| Avichai | `avichai/update_notebooks` | 2026-11-03 | `531cadeea7` |
| Avichai Toubi | `tony/refactor_lucia_repo` | 2026-03-30 | `54ae97d3d4` |
| Eran | `eran/confunding_factors_pipeline` | 2026-02-03 | `436d008553` |
| Eran | `eran/pipeline-v2-oof-tsf-mrmr-anchors-pr` | 2026-09-10 | `99db420b14` |
| Eran | `eran/post-pr-continuation` | 2026-09-26 | `025bf49052` |
| Eran | `eran/preprocess-plateau-norm-on-master` | 2026-11-12 | `40ef11a449` |
| Gilad | `LUCIA_dataset_explore` | 2025-11-29 | `8e014cead8` |
| Gilad | `PR_branch_report_updates` | 2026-11-10 | `5851dacf9f` |
| Gilad | `gilad/PR38` | 2026-10-29 | `0df6cd8ba5` |
| Gilad | `gilad/lucia` | 2026-01-11 | `c6bbf09dc8` |
| Gilad | `gilad/master_merge_2026_06_11` | 2026-06-11 | `dbed9b990b` |
| Gilad | `gilad/merge_clustring` | 2026-03-08 | `b500fdebf7` |
| Gilad | `gilad/model_result` | 2026-01-11 | `e98183fe52` |
| Gilad | `gilad/pipeline_v2_merge` | 2026-11-01 | `3d0c9369d9` |
| Gilad | `gilad/relive` | 2026-01-18 | `a95b45f99d` |
| Gilad | `gilad_master_rawsignalcut_pr` | 2026-05-01 | `2a1c48c013` |
| Gilad | `gilad_updates_2025_24_07` | 2025-07-24 | `c12ff26f61` |
| Gilad | `main_Lenny` | 2025-08-04 | `98628978db` |
| Gilad | `main_Lenny_fixes` | 2025-08-04 | `98628978db` |
| Gilad | `parallel_holdouts_PR` | 2026-11-11 | `383b6a2c32` |
| Gilad | `results_AUG25` | 2025-09-16 | `6edde45aa7` |
| Gilad | `update_manual_cleaning_by_xlsx` | 2025-06-26 | `4d346dea19` |
| Lenny | `features_unsupervised` | 2026-03-29 | `8c5b6ce69a` |
| Lenny | `lenny/Lucia_jan11` | 2026-02-26 | `868654c935` |
| Lenny | `lenny/Lucia_results_updated_jan11` | 2026-01-11 | `234d647ec9` |
| Lenny | `lenny/NFLD_Feb26` | 2026-03-27 | `0b8f4db2a8` |
| Lenny | `lenny/features_unsupervised` | 2026-04-27 | `008336824c` |
| Lenny | `lenny/pipeline-v2-focused` | 2026-08-31 | `db09133e04` |
| Lenny | `ood_implement` | 2026-04-28 | `354c34e826` |
| Tony | `tony/sw-568-test-mechanism` | 2026-11-10 | `45d65909b4` |
| Tony | `tony/sw553-iam-db-notebooks` | 2026-10-05 | `87dd7b4257` |
| Tram | `tram/sw-589-reports` | 2026-11-27 | `83b1a758de` |

Delete command (run only after approval; one push, all 39):

```bash
git push origin --delete \
  avichai/fixes_to_label_scheme \
  avichai/merge_model_pipeline_gilad \
  avichai/merging_branches \
  avichai/model_pipeline1_0_1_upgrades \
  avichai/new_label_scheme \
  avichai/pipeline_v2_merge_scoped \
  avichai/remove_label_scheme_and__added_notebooks \
  avichai/update_notebooks \
  tony/refactor_lucia_repo \
  eran/confunding_factors_pipeline \
  eran/pipeline-v2-oof-tsf-mrmr-anchors-pr \
  eran/post-pr-continuation \
  eran/preprocess-plateau-norm-on-master \
  LUCIA_dataset_explore \
  PR_branch_report_updates \
  gilad/PR38 \
  gilad/lucia \
  gilad/master_merge_2026_06_11 \
  gilad/merge_clustring \
  gilad/model_result \
  gilad/pipeline_v2_merge \
  gilad/relive \
  gilad_master_rawsignalcut_pr \
  gilad_updates_2025_24_07 \
  main_Lenny \
  main_Lenny_fixes \
  parallel_holdouts_PR \
  results_AUG25 \
  update_manual_cleaning_by_xlsx \
  features_unsupervised \
  lenny/Lucia_jan11 \
  lenny/Lucia_results_updated_jan11 \
  lenny/NFLD_Feb26 \
  lenny/features_unsupervised \
  lenny/pipeline-v2-focused \
  ood_implement \
  tony/sw-568-test-mechanism \
  tony/sw553-iam-db-notebooks \
  tram/sw-589-reports
```

## Wave 2: Tony (ask him; workbook decision recorded)

- `tony/unified-model-dashboard-cloudbuild`: replaced by master (`40326c1` removed the permission step on purpose).
  Proposed: delete.
- 3 more stale Tony branches + 1 under `tonyn`: "Owner: merge, keep or delete".

## Wave 3: owner decisions still needed

- Gilad: 9 stale branches + Lenny's 5 stale (Gilad is now accountable for Lenny's branches): answer due 2026-12-09.
- Eran: 15 stale branches.
- Avichai: 2 stale branches.

## Keep (active): merge or close before cleaning shared files

Eran 10, Tram 5, Gilad 4, Avichai 3 (incl. `tony/...` row listed under Avichai Toubi).

## New since the inventory (not in the workbook)

- `avichai/original-1445-10fold-repro` (2026-12-07): active, Avichai.
- `tram/sw-648-requirements-cleanup` (2026-12-08): P6, waiting (see day plan).
- `tram/sw-634-codebase-inventory`: **deleted 2026-12-08** (local and Bitbucket) at Tram's request; it held only
  commit `2eca67b` (the private workbook). The workbook lives in the notes repo and on OneDrive.
