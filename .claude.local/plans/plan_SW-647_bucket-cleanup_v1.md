# SW-647 bucket cleanup: remaining work (2026-12-15)

## Decisions (relayed by Tram, 2026-12-15)
- `lucia/results`, `relive/results`: proposal agreed with Gilad and Avichai (2026-12-14): folders without a
  `manifest.json` are published or deleted by their owner.
- `model_runs/` (personal and other folders): not touched.
- `_iam-smoke-tests/`: deleted. `Gilad_data/`: moved to `model_runs/gilad` (both confirmed in the bucket 2026-12-15).
- Datasets without a manifest: publish `LI_TYPE2_BP`; leave `RI_TYPE2`, `RI_LI_TYPE2_BP`,
  `BB_type2_additional_cadidates_2026_12_03` and `eran_abmerge_rest75_exactonset` as they are.

## Publish LI_TYPE2_BP: DONE 2026-12-15
Published from TramNN2 (gcloud now installed there). Manifest: `datasets_models/lucia/datasets/LI_TYPE2_BP/manifest.json`.
388 rows, LI-Site1, sha256 `cb01d5d2...` (same as in `_meta.json`), no validation warnings. Read back with
`cache_dataset`: OK. Local copy deleted. Not yet recorded on SW-647. Steps used, for reference:

From `C:\10. NANOSE\lucia`, in PowerShell, on up-to-date master:

```powershell
$g = "$env:USERPROFILE\google-cloud-sdk\bin\gcloud.cmd"
$d = "$env:TEMP\li_type2_bp"; New-Item -ItemType Directory -Force $d | Out-Null
& $g storage cp "gs://nanose_ml/datasets_models/lucia/datasets/LI_TYPE2_BP/*.pkl" $d
$pkl = (Get-ChildItem $d -Filter *.pkl).FullName

# 1. Check only: no bucket write
.venv\Scripts\python.exe scripts\publish_clinical_dataset.py files --dataset-id LI_TYPE2_BP --input $pkl --manifest-output "$d\manifest.json"

# 2. Publish, only after step 1 is reviewed
.venv\Scripts\python.exe scripts\publish_clinical_dataset.py files --dataset-id LI_TYPE2_BP --input $pkl --manifest-output "$d\manifest.json" --publish
```

Step 2 needs Application Default Credentials (`gcloud auth application-default login`), separate from the normal login.

Check before step 2:
- 388 rows expected (from `LI_TYPE2_BP_meta.json`), one site, target `.../lucia/datasets/LI_TYPE2_BP`.
- The check can refuse the file: it needs one `site_name` and the contract columns (`src/datasets/contract.py`).
  If it refuses, stop: do not edit the data to make it pass.

Effects:
- Adds `data/<file>.pkl` and `manifest.json`. The 3 existing files stay, so the pickle is there twice (6.8 MB).
- Published IDs are immutable: the tool will not overwrite them.
- The manifest records only `source.kind = local-files`. The link to `full_LI-Site1_2026-11-03.pkl` and the filters
  stay in `LI_TYPE2_BP_meta.json`, so keep that file.
- The 28 experiment folders in `lucia/results/LI_TYPE2_BP/` still have no run record: publishing the dataset does not
  make them visible to `runs list`.

After: confirm `manifest.json` exists, delete the local copy, record the result on SW-647.
