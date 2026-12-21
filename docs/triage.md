# How Issues Work in This Lab

In a real open-source project, most of the work is not code. Somebody has to read every new issue, ask the reporter for what's missing, check whether it's a real bug, find the duplicates, decide what's worth doing, and share the work out. This is called **triage** (a word from hospitals, where a nurse decides who needs a doctor first). This page explains how we do it in this lab, so that every one of you can practise it.

## Who does what

| Role | Who | What they do |
| --- | --- | --- |
| Reporter | Anyone | Opens an issue with the right form, and answers questions about it. |
| Reproducer | Anyone | Follows a bug report's steps on their own laptop, and says exactly what they saw. |
| Triager | Students on triage duty, listed in [`.github/TRIAGERS`](../.github/TRIAGERS), and the TAs | Labels issues, asks for details, closes duplicates, and accepts issues that are ready. |
| Contributor | Anyone | Claims an accepted issue, fixes it, and opens a pull request. |
| Reviewer | TAs and the maintainer | Reads the pull request, asks for changes, and approves it. |
| Maintainer | The instructor | Decides what the project does and doesn't do, and merges. |

The instructor changes the list of triagers through a pull request, for example every week, so that many of you get a turn.

## The life of an issue

```
 opened ──► needs triage ──► is it clear? ── no ──► needs info ──► (no answer in 14 days: closed)
                                │
                               yes
                                │
                 a bug? ── yes ──► needs repro ──► someone comments /reproduced ──┐
                    │                                                             │
                    no                                                            │
                    │                                                             │
                    └────────────────────► a triager comments /accept ◄───────────┘
                                                        │
                                                        ▼
                                accepted ──► someone comments /claim ──► claimed
                                                        │
                                                        ▼
                             pull request with "Fixes #12" ──► review ──► merged, issue closed
```

At any point, a triager can close an issue as a **duplicate** of another one, as **invalid** (it isn't a problem in the lab, such as a typo in the reporter's own command), or as **wontfix** (a real request that the maintainers decided not to do). Closing an issue is not rude when the comment explains why.

In words, the steps are:

1. Someone opens an issue. It gets the `needs triage` label, and a first-time reporter gets a welcome message.
2. A triager reads it. If it isn't clear, they comment `/needs-info` with a question for the reporter.
3. If it's a bug, it needs someone else to reproduce it first. Anyone can follow the steps and comment `/reproduced` or `/cannot-reproduce`, with what they ran and saw.
4. When the issue is clear, has a kind, and (for a bug) has been reproduced, a triager comments `/accept`.
5. Anyone can then comment `/claim` to be assigned. You can hold one claimed issue at a time.
6. The person who claimed it opens a pull request with `Fixes #` and the issue's number. When it's merged, GitHub closes the issue by itself.

## The labels

| Group | Labels | Meaning |
| --- | --- | --- |
| Kind (one of these) | `bug`, `documentation`, `enhancement`, `tests`, `question` | What kind of issue it is |
| Status | `needs triage`, `needs info`, `needs repro`, `reproduced`, `cannot reproduce`, `accepted`, `claimed` | Where it is in its life |
| Closed because | `duplicate`, `invalid`, `wontfix` | Why it was closed without a fix |
| Who it suits | `good first issue`, `help wanted`, `accessibility`, `translation` | Help for people looking for something to do |
| Area | `area: task 1`, `area: task 2`, `area: task 3`, `area: bot`, `area: docs`, `area: starter`, `area: tests` | Which part of the lab |
| Priority | `priority: high`, `priority: low` | How urgent it is |

Every label is defined in [`.github/labels.toml`](../.github/labels.toml), with a colour and a one-line description. GitHub shows the description when you hover over a label.

## The commands

You don't need write access to the repository to do any of this. You write a command at the start of a line in a comment, and the bot does it for you. Comment `/help` on any issue to see the full list.

| Command | Who | What it does |
| --- | --- | --- |
| `/claim`, `/unclaim` | Anyone | Assigns the issue to you, or gives it back |
| `/reproduced`, `/cannot-reproduce` | Anyone | Says what happened when you followed the steps. Needs a code block with your commands and output. |
| `/help` | Anyone | Lists the commands |
| `/kind bug` | Triagers | Sets the kind |
| `/area task-2` | Triagers | Adds an area |
| `/priority high` | Triagers | Sets the priority |
| `/accept` | Triagers | Marks the issue as ready to claim |
| `/needs-info`, `/needs-repro` | Triagers | Asks for details, or for someone to reproduce it |
| `/good-first-issue`, `/help-wanted` | Triagers | Adds that label |
| `/remove <label>` | Triagers | Removes a label |
| `/duplicate #12` | Triagers | Closes as a duplicate of #12 |
| `/wontfix`, `/invalid`, `/close`, `/reopen` | Triagers | Closes or reopens the issue |
| `/assign @user`, `/unassign @user` | Triagers | Assigns someone else. They must have commented on the issue first. |

Large projects work the same way. Kubernetes, for example, has a bot called Prow that understands commands such as `/assign`, `/kind bug` and `/triage accepted`, so that thousands of contributors can help without write access.

## How to triage an issue

When you are on triage duty, go through the issues with the `needs triage` label, oldest first. For each one, work through these questions in order, and write a short comment that explains what you decided and why.

1. **Is it a duplicate?** Search the open and closed issues for the same error message or the same file. If you find one, comment `/duplicate #` and that issue's number.
2. **Is it a problem in the lab at all?** Read the reporter's commands carefully. If the problem is in their own command, help them in a comment, then `/invalid`.
3. **Is it clear enough to work on?** If you can't tell what to do, ask one specific question and comment `/needs-info`. "Which command did you run, and what did it print?" is a good question. "Please give more details" is not.
4. **What kind and which area?** Comment `/kind` and `/area`.
5. **If it's a bug, has someone reproduced it?** If not, leave it with `needs repro`. Don't accept a bug that nobody else has seen.
6. **Should the lab do this?** For an enhancement, think about the people who use the lab. If it doesn't fit, explain why, and `/wontfix`. When you're unsure, leave it for a TA, and say so in a comment.
7. **Who is it for?** Add `/good-first-issue` if a first-year student can do it in an hour or two, and `/help-wanted` if it's bigger.
8. **Accept it.** Comment `/accept`.

## How to reproduce a bug

Reproducing a bug means following someone else's steps, on your own laptop, from a clean start, and writing down exactly what happens. It's one of the most useful things a new contributor can do, because a bug that nobody can reproduce can't be fixed.

1. Get the latest lab: `git switch main` and `git pull upstream main`. Make sure `git status` shows no changes of your own.
2. Follow the steps in the issue, exactly as they are written. Don't fix anything on the way.
3. Copy every command and every line of output.
4. Write a comment like this one:

   ````markdown
   /reproduced

   I see the same problem on Windows 11, Git Bash, Python 3.12.1, lab version 5df1c02.

   ```shell
   $ python3 tools/check.py example-student
   [FAIL] Task 1: about.md is filled in
      - `GitHub username:` says `** example-student`, ...
   ```
   ````

If you don't see the problem, write `/cannot-reproduce` with the same details. That is useful too, especially if you are on a different operating system from the reporter.

If two people have already reproduced a bug on your operating system, pick another one, or add a report only when you have found something new, such as shorter steps.

## The bots that look after this project

Many of the jobs that keep a project healthy are done by workflows in [`.github/workflows/`](../.github/workflows/). Read them: each file starts with a comment that says what it does.

| Workflow | When it runs | What it does |
| --- | --- | --- |
| Lab checks | Every pull request | Checks task work, or issue fixes (see [CONTRIBUTING.md](../CONTRIBUTING.md)) |
| Docs checks | Pull requests that change a `.md` file | Checks every link between the lab's pages |
| Label pull requests | After Lab checks finishes on a pull request | Labels it by the files it changes |
| Issue intake | Every new issue | Adds `needs triage`, and welcomes first-time reporters |
| Issue commands | Every new issue comment | Runs the commands above |
| Housekeeping | Every day | Reminds about claims with no activity for 7 days, releases them after 10, and closes `needs info` issues after 14 days without an answer |
| Weekly link check | Every Monday | Checks links to other websites, and opens an issue if any are broken |
| Set up labels and issues | When `labels.toml` or the practice issues change | Keeps the labels on GitHub the same as `labels.toml` |
| Dependabot | Every week | Opens a pull request when an action the workflows use has a new version |
