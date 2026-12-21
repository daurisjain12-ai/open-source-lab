---
key: non-ascii-name
title: A file with a Hindi name is reported as outside my folder, with strange numbers in the name
labels: bug, needs triage, needs repro, area: bot
---
I wanted to keep some notes in my folder, so I made a file with a Hindi name. I know only the three lab files are allowed, but the message I got is confusing and looks wrong.

### Steps to reproduce

```shell
git switch -c task-1-about-me
# make submissions/<you>/about.md as in Task 1
echo "my notes" > "submissions/<you>/नोट्स.md"
git add -A
git commit -s -m "Add my files"
python3 tools/check.py <you>
```

### What happened

```text
[FAIL] Files are only in your own folder
   - `"submissions/<you>/\340\244\250\340\245\213\340\244\237\340\245\215\340\244\270.md"` is outside your folder. Only change files inside `submissions/<you>/`.
```

The file IS inside my folder. And the name is printed as numbers with backslashes, with quote marks around it.

### What I expected

A message that shows the real file name and says that this file name isn't part of the lab, the same message you get for any other extra file such as `notes.md`.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
