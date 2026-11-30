---
name: azure-devops-board
description: Azure DevOps board for creating tasks/items — only the Nanose Medical Team; how to reach it with az
metadata:
  node_type: memory
  type: reference
  originSessionId: edabb1a3-d8ca-4ef7-87f5-9090bc6a0734
  modified: 2026-11-30T14:45:24.899Z
---

Org `https://dev.azure.com/eastgate-software`, project `Nanose Medical`, team `Nanose Medical Team`. Tram said on 2026-11-30 to work only with this team (the org also has another project; leave it alone).

**How to apply:** use the Azure CLI with the `azure-devops` extension (installed, signed in 2026-11-30). If `az` isn't on PATH, call `C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd`. For `az rest` use `--resource 499b84ac-1321-427f-aa17-267ca6975798`; `&` in a URL breaks through `az.cmd`, so keep to one query parameter. Show Tram the items before creating them.

Tram's account can't delete work items (VS403145; `az rest --method delete` still exits 0, so verify). Tram chose "set State `Removed` and unlink from parent" instead (2026-11-30). A `Closed` task must go to `New` before `Removed`.

When copying Jira tickets to Azure tasks (said 2026-11-30): no `SW-xxx` in the title or text, and the description keeps only Goal and Scope (no results, tests, branch, agreements, file references or Jira link). "Done" on this board is state `Closed`.
