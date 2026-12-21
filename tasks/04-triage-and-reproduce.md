# Task 4: Reproduce a Bug or Report a Problem

In Tasks 1 to 3, you sent code. In this task, you will do the work that comes before any code: checking whether a bug report is true, or writing a report that someone else can act on. Maintainers of real projects say that a good bug report or a careful reproduction is often worth more than a quick fix. It will take about an hour.

You can use AI to help you understand an error message, but the commands and output in your comment must be the ones you ran yourself.

## Start with a question

Think of a time when a friend told you "my laptop isn't working", and you couldn't help, because you didn't know what they did or what they saw. What would you have needed them to tell you?

Write your answer in your notebook. Then read [How Issues Work in This Lab](../docs/triage.md), from top to bottom.

## Ex. 1. Read three issues as a triager would

Open the [issues of this lab](https://github.com/mishrsoumitra/open-source-lab/issues). Pick three issues with the `needs triage` label. For each one, answer these questions in your notebook. Don't comment on the issues yet.

1. Is it clear what the reporter did and what they saw?
2. Do you think it's a real problem in the lab, a mistake in the reporter's own commands, or a duplicate of another issue? What makes you think so?
3. What would you ask the reporter, if you could ask one question?

## Ex. 2. Reproduce one bug

Pick one issue with the `needs repro` label. If two people have already reproduced it on your operating system, pick another one.

1. Get the latest lab with `git switch main` and `git pull upstream main`, and check that `git status` shows no changes of your own.
2. Follow the steps in the issue exactly, without fixing anything on the way.
3. Copy every command you ran and everything it printed.
4. Comment on the issue with `/reproduced` or `/cannot-reproduce` on the first line, then your operating system, your Python version, the lab's version from `git rev-parse --short HEAD`, and your commands and output in a code block. The [triage page](../docs/triage.md#how-to-reproduce-a-bug) shows an example.

If the bot answers that your comment needs a code block, edit nothing: write a new comment with the code block.

## Ex. 3. Or report a new problem

While you worked on Tasks 1 to 3, you may have found something in the lab that is wrong, confusing or missing: a step that didn't work on your laptop, a sentence you had to read three times, or an error message that didn't help. Instead of Ex. 2, you can report one of these.

1. Search the open and closed issues first, to check that nobody has reported it.
2. Click **New issue**, and pick the form that fits: Bug report, Documentation problem, Feature request or Question.
3. Fill in every field. For a bug, start from a fresh clone, and follow your own steps again before you send them.

A triager will read your issue. If they ask you a question, answer it in a comment within a few days, or your issue will be closed after 14 days.

## If you are on triage duty

If your username is in `.github/TRIAGERS` this week, you can also use the triage commands. Go through the issues with the `needs triage` label, oldest first, and follow [How to triage an issue](../docs/triage.md#how-to-triage-an-issue). Write a comment that explains each decision. A triager who closes an issue without a word is not doing the job.

## What to hand in

This task has no pull request. Write the link to your comment (Ex. 2) or to your new issue (Ex. 3) in your notebook, and show it to your TA. To copy the link to a comment, click the three dots at its top right, then **Copy link**.

## Before you go

1. Why do we ask for the lab's version, your operating system and your Python version in every bug report?
2. You followed the steps and didn't see the bug. Why is `/cannot-reproduce` still useful to the maintainers?
3. A triager closed your issue as a duplicate. What should you do with any new details you have?
