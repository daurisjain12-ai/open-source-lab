---
key: username-mismatch
title: Bot says my GitHub username doesn't match, but it is exactly the same
labels: needs triage
---
The bot failed my Task 1 pull request with this message:

```text
[FAIL] Task 1: about.md is filled in
   - `GitHub username:` says `** example-student`, but this pull request comes from `example-student`. They must match.
```

But my username IS example-student. I copied it from my GitHub profile. Here is my about.md:

```markdown
# About me

- **GitHub username:** example-student
- **A tool I use:** Flask
- **Its license:** BSD 3-Clause
- **Link to its license file:** https://github.com/pallets/flask/blob/main/LICENSE.txt
- **One thing its CONTRIBUTING file asks:** It asks you to open an issue before you start a big change.
```

I think the bot is wrong.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
