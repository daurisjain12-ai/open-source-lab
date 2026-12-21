# Task 5: Fix an Issue

In this task, you will claim an issue that a triager has accepted, fix it, and send the fix as a pull request that closes the issue. This is the same path that a fix to Python or to VS Code follows. Depending on the issue, it will take between one hour and a few hours.

You may use AI in this task in the same way as in Tasks 2 and 3: as a tutor, not as your typist. Read the [AI policy](../AI_POLICY.md) again before you start.

## Ex. 1. Pick and claim an issue

1. Open the [issues with the `accepted` label and nobody assigned](https://github.com/mishrsoumitra/open-source-lab/issues?q=is%3Aissue+is%3Aopen+label%3Aaccepted+no%3Aassignee). If this is your first fix, start with one that also has the `good first issue` label.
2. Read the whole issue, including every comment. Make sure you understand what "done" means for it. If you don't, ask in a comment before you claim it.
3. Comment `/claim` on its own line. The bot assigns the issue to you, and replies with the next steps.

You can hold one claimed issue at a time. If you stop working on it, comment `/unclaim`, so that a classmate can take it. If there's no activity from you for 7 days, the bot reminds you, and after 10 days it releases the claim.

## Ex. 2. See the problem yourself first

Before you change anything, see the problem with your own eyes.

1. Make a branch from the latest `main`:

   ```bash
   git switch main
   git pull upstream main
   git switch -c issue-12
   ```

   Use your issue's number instead of 12.
2. For a bug, follow the steps in the issue, and copy the output. For a documentation issue, read the page as a student seeing it for the first time.
3. Write down in your notebook what is wrong, and what will be different when it's fixed.

## Ex. 3. Fix it, and test it

1. Make the smallest change that fixes the issue. Don't fix other things on the way. If you notice another problem, open a new issue for it.
2. Follow the steps from Ex. 2 again, and check that the problem is gone.
3. Run the checks for an issue fix:

   ```bash
   python3 tools/check.py <your-username> --issue 12
   ```

   This runs the lab's self-test, `tools/selftest.py`, which checks that every Python file compiles, that the worked example still passes, that the starter files still fail every test with a clear message, and that every link between the pages works.
4. If you changed a Markdown page, run `python3 tools/check_links.py` too.

## Ex. 4. Send the pull request

1. Commit with `git commit -s`, and push your branch to your fork.
2. Open a pull request. Under **Which task**, write `Fixes #` and your issue's number, for example `Fixes #12`. Then GitHub links the pull request to the issue, and closes the issue when the pull request is merged.
3. Fill in every other section. In **How I tested it**, show the problem before your change and after it. In **In my own words**, explain what caused the problem and why your change fixes it.

The bot checks that the issue is accepted and assigned to you, that you didn't change anything in `submissions/`, that the self-test passes, and that your commits are signed off. If your fix changes `tools/`, `tests/`, `starter/`, `tasks/` or `.github/`, the maintainer has to review it too, because those files decide how everyone else's work is checked.

## Ex. 5. Answer the review

A reviewer may ask for changes. Reply to every comment, push the changes to the same branch, and write a short comment when you are done. The review is part of the task: a pull request that is never merged closes nothing.

## Before you go

1. Why does the bot refuse a fix for an issue that isn't assigned to you, even when the fix is correct?
2. Why should a fix be the smallest change that solves the problem?
3. Your fix for a bug in `tools/lab_checks.py` is merged. How would you make sure the same bug can never come back?
