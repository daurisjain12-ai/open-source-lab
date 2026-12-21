---
key: link-format
title: about.md check rejects a link written as <https://...> or [text](https://...)
labels: bug, needs triage, needs repro, area: bot, area: task 1
---
### Steps to reproduce

1. In `submissions/<you>/about.md`, write the license link in one of the two normal Markdown ways:

   ```markdown
   - Link to its license file: <https://github.com/pallets/flask/blob/main/LICENSE.txt>
   ```

   or

   ```markdown
   - Link to its license file: [LICENSE.txt](https://github.com/pallets/flask/blob/main/LICENSE.txt)
   ```

2. Run `python3 tools/check.py <you>`.

### What I expected

Both are full https links, so Task 1 should pass.

### What happened

With the angle brackets I get two messages, and the first one is wrong, because I did fill it in:

```text
   - Fill in the line `Link to its license file:` in about.md.
   - `Link to its license file:` must be a full link starting with https:// to the project's LICENSE (or COPYING) file.
```

With the `[LICENSE.txt](...)` form I get the second message only, even though the link inside does start with https://.

### Version

Lab at commit `5df1c02`, Python 3.11, Windows with Git Bash.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
