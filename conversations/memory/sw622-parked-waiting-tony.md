---
name: sw622-parked-waiting-tony
description: "SW-622 (G17 ReLIVE overrides) parked 2026-11-30 while Tram waits for Tony's reply; open questions and SW-623 follow-up"
metadata:
  node_type: memory
  type: project
  originSessionId: 08e38896-893d-490f-a22e-0f724216fc7f
  modified: 2026-11-30T02:46:55.269Z
---

On 2026-11-30 Tram parked SW-622 (finding G17) while texting Tony and waiting for a reply. SW-622 shows Done in Jira, but it is not confirmed resolved.

Open: whether ReLIVE has any DCUs (`unit_id`) or date periods to exclude; where the database stores the overrides (the pipeline recalculates `aggregated_reason` on load, `src/core/schema_mapper.py`, so a value stored only there is lost); whether code temperature limits or the database `temper_reason` should win. Gilad's branch `gilad/relive_type5_beta` has a 2026-11-15 note saying the SQL tables are not fixed.

Answered by Avichai: the database update is over a month old, so the 2026-11-05 ReLIVE dataset should include it (data not checked).

The SW-622 description and the G17 findings text say all code overrides are LUCIA values. That overstates it: the DCU list 1107–1117 and the PCB temperature limits carry no study label.

SW-623 (G19) is cleared on Avichai's confirmation (Tony did the database change). When last checked on 2026-11-27 the findings file still showed it WAITING.

**How to apply:** Resume from Tony's reply; re-read the SW-622 comments first. Post nothing and change no status without Tram's OK. Related: [[jira-ticket-style]], [[sw589-bug-tickets-tracking]].
