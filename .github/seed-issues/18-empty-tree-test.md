---
key: empty-tree-test
title: Task 2: add a test for an empty folder
labels: tests, accepted, good first issue, area: tests, area: task 2
---
`tests/test_git_hash.py` has no test for a folder with no files in it. An empty folder has a famous id in Git, and you can see it with:

```shell
git hash-object -t tree /dev/null
```

What to do:

- Add a test to the `TreeHash` class that checks `tree_hash({})`. Give it a one-line docstring, because the bot prints the docstring when a test fails.
- Compare your expected value with the real `git hash-object -t tree /dev/null`, and don't type the 40 characters from memory.
- Run `python3 tools/selftest.py`: the starter file must still fail every test with `NotImplementedError`.
- In your pull request, explain in your own words why the empty folder's id is the same in every Git repository that uses SHA-1, all over the world.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
