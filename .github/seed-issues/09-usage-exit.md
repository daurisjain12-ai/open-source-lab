---
key: usage-exit
title: git_hash.py exits with code 0 when you don't give it a file
labels: bug, needs triage, needs repro, area: starter, area: task 2
---
### Steps to reproduce

```shell
python3 starter/git_hash.py; echo "exit code: $?"
python3 starter/diff.py; echo "exit code: $?"
```

### What happened

```text
usage: python3 git_hash.py FILE [FILE ...]
exit code: 0
usage: python3 diff.py OLD_FILE NEW_FILE
exit code: 1
```

### What I expected

Both should exit with a code that is not 0, because running them without a file is a mistake. A script that calls git_hash.py would think it worked. The two starter files also disagree with each other.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
