---
key: sync-fork-docs
title: README: mention the Sync fork button on GitHub
labels: documentation, accepted, good first issue, area: docs
---
"Start the next task" in the README only shows the command-line way to update your fork's `main`:

```shell
git switch main
git pull upstream main
git push origin main
```

GitHub also has a **Sync fork** button on the page of your fork, which does the same thing for the fork on GitHub. Many students will find it easier.

What to do:

- Add a short paragraph after the commands, which explains the button and where to find it.
- Say clearly that after you press the button, your laptop still has the old `main`, and you still need `git switch main` and `git pull origin main` on your laptop.
- Check every step yourself on your own fork before you write it.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
