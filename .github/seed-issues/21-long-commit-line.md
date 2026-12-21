---
key: long-commit-line
title: Warn when a commit's first line is too long
labels: enhancement, needs triage, area: bot
---
CONTRIBUTING.md asks for a first line under about 50 characters, but nothing checks it. I've seen commit messages in this repository like "Added my about.md file for task 1 of the open source lab as asked in class".

Idea: the bot could look at the first line of each commit and warn when it is too long.

Before anyone works on it, the maintainers need to decide:

1. 50 characters, or 72? Git's own documentation calls 50 a soft limit, and many projects use 72.
2. Warn only, or fail?
3. Should it also check that the first line is written as a command ("Add", not "Added")?

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
