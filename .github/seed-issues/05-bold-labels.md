---
key: bold-labels
title: about.md check fails when the field names are in bold
labels: bug, needs triage, needs repro, area: bot, area: task 1
---
### Steps to reproduce

1. Make `submissions/<you>/about.md` and write each field name in bold, which is a normal way to write a list like this in Markdown:

   ```markdown
   - **GitHub username:** <you>
   - **A tool I use:** Flask
   - **Its license:** BSD 3-Clause
   - **Link to its license file:** https://github.com/pallets/flask/blob/main/LICENSE.txt
   - **One thing its CONTRIBUTING file asks:** It asks you to open an issue before you start a big change.
   ```

2. Commit it with `git commit -s`, and run `python3 tools/check.py <you>`.

### What I expected

Task 1 passes, because every field is filled in correctly. On GitHub the file looks exactly like the example, only with bold names.

### What happened

```text
[FAIL] Task 1: about.md is filled in
   - `GitHub username:` says `** <you>`, but this pull request comes from `<you>`. They must match.
   - `Link to its license file:` must be a full link starting with https:// to the project's LICENSE (or COPYING) file.
```

It looks like the `**` after the colon becomes part of the value.

### Version

Lab at commit `5df1c02`, Python 3.12, Ubuntu.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
