---
key: tool-tests
title: The checks in tools/lab_checks.py have no tests of their own
labels: tests, accepted, help wanted, area: bot, area: tests
---
`tools/lab_checks.py` decides whether a student's pull request passes, but it has no tests. Several bugs in it were found by students, not by tests.

What to do:

- Make a folder `tools/tests/` with a test file that uses `unittest` from the standard library, like the files in `tests/`.
- Start with `parse_about()`, `check_about()`, `check_description()` and `check_signoff()`. For each one, write at least one test that passes and one that should fail.
- Your test files can `import lab_checks` directly. Run them with `PYTHONPATH=tools python3 -m unittest discover -s tools/tests -v`.
- `tools/selftest.py` already runs `tools/tests/` if the folder exists, so the bot will run your tests on every later pull request.
- If one of your tests finds a bug that has an open issue, mark the test with `@unittest.expectedFailure` and write the issue number in a comment.

This is a bigger issue, and more than one person can work on it if you agree in the comments who tests which function.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
