---
name: link-pr-to-jira-ticket
description: "When committing/pushing a branch and opening a pull request, link the PR to its Jira ticket"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 73a66cc3-b116-4cd8-bc7b-580b752c0062
  modified: 2026-12-11T13:25:09.162Z
---

When committing or pushing a branch and a pull request is opened, link the pull request to the corresponding Jira ticket (project SW). Tram asked for this on 2026-12-11.

**Why:** the ticket should show which PR delivers it.

**How to apply:** put the ticket key in the branch name, commit messages and PR title, then check the PR is linked on the ticket; if it isn't, add the PR URL to the ticket. This is part of finishing the push/PR step, not an optional follow-up. Tram usually opens the PR ([[always-push-branch]]), so link it once the PR URL exists, and ask for the URL if you can't see it. If linking takes a Jira comment, follow [[jira-comments-under-tram]].
