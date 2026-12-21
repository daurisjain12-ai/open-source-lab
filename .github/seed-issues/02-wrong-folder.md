---
key: wrong-folder
title: check.py says "Nothing to check yet" but I made my about.md
labels: needs triage
---
I made my about.md and filled in every line, but check.py says there is nothing to check.

These are the commands I ran:

```shell
git switch -c task-1-about-me
mkdir -p submission/example-student
cp submissions/mishrsoumitra/about.md submission/example-student/about.md
# then I edited the file and put my own answers in it
python3 tools/check.py example-student
```

Output:

```text
Nothing to check yet: `submissions/example-student/` has no lab files. Start with tasks/01-first-pull-request.md
```

My file is definitely there, I can open it in VS Code. I'm on macOS, Python 3.12.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
