---
name: jira-comments-under-tram
description: "Always post Jira comments under Tram's own name (the connected Atlassian account); draft first and get approval"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e6be9a0e-ba26-4cb2-8182-0b8845c4f340
  modified: 2026-12-03T14:11:55.474Z
---

Always post Jira comments under Tram's name, i.e. through Tram's own connected Atlassian account, written in Tram's voice. Never sign as or mention Claude in the comment.

**Why:** Tram asked on 2026-12-03 ("keep in your memory that always post comments on Jira under my name"); comments are read by the team as Tram's work.

**How to apply:** draft the comment in chat first; keep it short per [[jira-ticket-style]]. Comments posted through the Atlassian connector show Tram as author but Jira labels them as made with Claude, and that label can't be removed through the API (seen 2026-12-03 on SW-633). So don't post comments through the connector: give Tram the final text to paste in Jira, ready to copy.
