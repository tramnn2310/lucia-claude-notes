# SW-634 Inventory the codebase and agree the cleanup (v1, 2026-12-03)

Status: In Progress since 2026-12-03. Parent SW-630. No code changes in this ticket.
Jira scope: who uses each module, script, notebook, config and the dashboard; mark keep, merge, archive
or delete; propose a folder layout. Done when each item has an owner who confirmed the decision, and
Gilad and Avichai agree the layout and what must keep working.

## Steps

1. **Agree what "messy" means** with Gilad and Avichai: a short list of what hurts (e.g. finding a
   model's runs, knowing which script is current). The inventory is judged against this list.
2. **Inventory the repository automatically** (read-only). Per module, script, notebook, config and the
   dashboard: size, last change and main author (git), who imports or calls it, CLI entry point or not,
   test coverage.
   Size today: src 75 files / ~53k lines, notebooks 69, tests 56; largest `src/visualization/model_report.py`
   (8,737 lines).
3. **Flag candidates:** unused (no importer, no entry point, no recent change), duplicate paths (e.g. two
   inference paths: `src/core/saved_model_inference.py` and the prediction code; several report generators),
   very large files, configs no run uses, unmerged branches a cleanup would conflict with
   (e.g. `gilad/relive_type5_beta`).
4. **Inventory the bucket** `nanose_ml`: folders, record formats (manifest vs ad hoc), whose runs are where.
   Check 3 showed scattered records are part of the problem.
5. **Review sheet:** one row per item with purpose, owner, users, proposed decision, risk. Owners confirm.
6. **Propose** a folder layout and a must-keep-working list; agree with Gilad and Avichai.

Outputs: review workbook (`docs/SW-634_codebase-inventory.xlsx`, proposed) and a short summary.

## Open

- Where to store the inventory scripts (scratchpad or `scripts/`), since this ticket changes no code.
- Notebook owners: notebooks in `notebooks/<person>` may have no other record.

## Log

- 2026-12-03: plan v1. Review before starting step 2.
