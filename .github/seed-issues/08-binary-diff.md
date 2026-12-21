---
key: binary-diff
title: diff.py crashes with UnicodeDecodeError on an image file
labels: bug, needs triage, needs repro, area: starter, area: task 3
---
I was trying my diff.py on different kinds of files to compare it with Git.

### Steps to reproduce

```shell
python3 -c "open('a.png','wb').write(bytes([137,80,78,71,13,10,26,10,0,255]))"
python3 -c "open('b.png','wb').write(bytes([137,80,78,71,13,10,26,10,1,255]))"
python3 starter/diff.py a.png b.png
git diff --no-index a.png b.png
```

The crash happens with the starter file too, before `diff()` is even called, so you don't need a finished Task 3 to see it.

### What happened

```text
UnicodeDecodeError: 'utf-8' codec can't decode byte 0x89 in position 0: invalid start byte
```

### What Git does

```text
Binary files a/a.png and b/b.png differ
```

I think diff.py should do the same as Git instead of crashing.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
