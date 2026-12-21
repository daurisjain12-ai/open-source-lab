---
key: troubleshooting
title: README: add a section for common push errors
labels: documentation, accepted, help wanted, area: docs
---
Students get stuck on the same few errors when they push. The README has no help for any of them. These are the ones TAs have seen most:

1. `remote: Permission to mishrsoumitra/open-source-lab.git denied` with a 403 error, when someone pushes to `upstream` instead of `origin`.
2. `error: src refspec task-1-about-me does not match any`, when the branch name in `git push` is spelt differently from the real branch.
3. `! [rejected] ... (fetch first)` or `(non-fast-forward)`, when the branch on GitHub has commits the laptop doesn't have.
4. `fatal: not a git repository`, when the command is run outside the lab folder.

What to do:

- Add a section called "If something goes wrong" near the end of the README.
- For each error: show the message, say in one or two sentences why it happens, and give the command that fixes it.
- Make each error happen on purpose in your own fork first, and copy the exact message from your terminal. Don't copy messages from the internet or from an AI, because the wording changes between Git versions.

This is a bigger issue, so it's fine to fix two of the errors and leave a comment saying which ones are left.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
