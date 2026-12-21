---
key: star-checklist
title: The bot passes a checklist written with * [ ] even when nothing is ticked
labels: bug, needs triage, needs repro, area: bot
---
In Markdown, a list can start with `-` or with `*`. GitHub shows both as checkboxes. But the bot only notices unticked boxes that start with `-`.

### Steps to reproduce

1. Open a pull request, and in the description change the checklist to use `*`:

   ```markdown
   ## Checklist

   * [ ] I only changed files inside `submissions/<my-username>/`.
   * [ ] I ran `python3 tools/check.py <my-username>` and every check passed.
   ```

2. Leave every box unticked.

### What happened

`Pull request description is filled in` passes.

### What I expected

It should fail and list the unticked items, the same as it does with `- [ ]`.

You can also see it without GitHub, by calling `check_description()` in `tools/lab_checks.py` with a description like the one above.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
