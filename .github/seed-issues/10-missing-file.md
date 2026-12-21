---
key: missing-file
title: git_hash.py prints a long traceback for a missing file or a folder
labels: bug, needs triage, needs repro, area: starter, area: task 2
---
### Steps to reproduce

```shell
python3 starter/git_hash.py nothere.txt
python3 starter/git_hash.py tools
git hash-object nothere.txt
```

### What happened

The first two commands print a long Python traceback that ends with:

```text
FileNotFoundError: [Errno 2] No such file or directory: 'nothere.txt'
IsADirectoryError: [Errno 21] Is a directory: 'tools'
```

### What I expected

One clear line, like Git gives:

```text
fatal: could not open 'nothere.txt' for reading: No such file or directory
```

A first-year student who sees a 10-line traceback thinks their own code is broken, but here the file name was wrong.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
