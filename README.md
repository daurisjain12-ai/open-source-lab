# Open Source Lab

In this lab, every one of you will send a real pull request to a real public repository on GitHub. You will fork this repository, make a branch, write your work, sign off your commits, open a pull request, and answer a reviewer's comments. This is exactly how people contribute to Python, Linux, NumPy and every other open-source project.

There are three tasks. The first one teaches the steps of contributing. The other two are harder, and they teach you how Git itself works inside, which is something most working programmers have never looked at.

## The three tasks

| Task | What you add | What you learn | Can you use AI? |
| --- | --- | --- | --- |
| [Task 1: Your first pull request](tasks/01-first-pull-request.md) | `submissions/<your-username>/about.md` | How a project tells you its rules, through its LICENSE and CONTRIBUTING files | No |
| [Task 2: How Git names your files](tasks/02-how-git-names-files.md) | `submissions/<your-username>/git_hash.py` | Git names every file and every folder by a hash of what is inside it | Yes, as a tutor |
| [Task 3: How a patch is made](tasks/03-how-a-patch-is-made.md) | `submissions/<your-username>/diff.py` | How `git diff` finds the smallest change between two files, using dynamic programming | Yes, as a tutor |

Do them in order. Each task is a separate pull request, from a separate branch. Before you use AI in Tasks 2 and 3, read [AI_POLICY.md](AI_POLICY.md).

## Part 2: Looking after the project

Most of the work in a real open-source project isn't writing code. Somebody has to read every new issue, check whether a bug report is true, ask the reporter for what's missing, find duplicates, and share the work out. After Tasks 1 to 3, you will do this work too, on real issues in this repository.

| Task | What you do | What you learn |
| --- | --- | --- |
| [Task 4: Reproduce a bug or report a problem](tasks/04-triage-and-reproduce.md) | Follow a bug report's steps and say exactly what you saw, or write a new report | How maintainers decide what's true and what's worth doing |
| [Task 5: Fix an issue](tasks/05-fix-an-issue.md) | Claim an accepted issue, fix it, and send a pull request that closes it | The whole path of a fix, from issue to merge |

Some of you will also be on **triage duty** for a week, which means you label new issues, ask for details and accept issues that are ready. [How Issues Work in This Lab](docs/triage.md) explains every step, every label and every command. You don't need write access to the repository for any of it: you write commands such as `/claim` or `/reproduced` in a comment, and a bot does the rest.

## How a contribution travels

```
  GitHub
  +-----------------------------------+    6. pull request
  | mishrsoumitra/open-source-lab     | <--------------------+
  | (we call it "upstream")           |                      |
  +-----------------------------------+                      |
                  |                                          |
                  | 1. fork                                  |
                  v                                          |
  +-----------------------------------+                      |
  | <your-username>/open-source-lab   | ---------------------+
  | (we call it "origin")             |
  +-----------------------------------+
                  |                 ^
         2. clone |                 | 5. push
                  v                 |
  +-----------------------------------+
  | Your laptop                       |
  | 3. make a branch                  |
  | 4. write your work, commit -s     |
  +-----------------------------------+
```

You never push to `mishrsoumitra/open-source-lab` directly, and you don't need permission to do any of these steps. You only ask, through the pull request, for your change to be pulled in. A maintainer decides.

## Before you start

You need four things. Check each one with the command shown.

1. A GitHub account. Use a profile name that your TA can recognise.
2. Git, version 2.23 or newer. Type `git --version`. On Windows, install [Git for Windows](https://git-scm.com/downloads) and type every command in this lab in **Git Bash**, not in PowerShell or Command Prompt.
3. Python, version 3.9 or newer. Type `python3 --version`. On Windows, the command is `python`, so type `python` wherever this lab says `python3`.
4. The GitHub command-line tool, so that `git push` can log in. Install it from [cli.github.com](https://cli.github.com/), then type `gh auth login` once. Choose GitHub.com, then HTTPS, and say yes when it asks to authenticate Git with your GitHub credentials.

Then tell Git who you are. Every commit you make carries this name and email, and in a public repository anyone can read them. So use the private email address that GitHub gives you. You'll find it on GitHub under **Settings → Emails**, in the line that ends with `@users.noreply.github.com`. Tick **Keep my email addresses private** on the same page.

```bash
git config --global user.name "Your Full Name"
git config --global user.email "12345678+your-username@users.noreply.github.com"
```

## Your first pull request, step by step

These steps are for Task 1. Tasks 2 and 3 use the same steps with a different branch name and a different file.

**Step 1. Fork the repository.** On this page, click **Fork** at the top right, then click **Create fork**. You now have your own copy at `github.com/<your-username>/open-source-lab`.

**Step 2. Clone your fork to your laptop.** Copy the address of *your* fork, not of this repository.

```bash
git clone https://github.com/<your-username>/open-source-lab.git
cd open-source-lab
```

**Step 3. Connect your clone to the original repository.** Git already calls your fork `origin`. We add the original repository as `upstream`, so that later you can bring in other students' merged work.

```bash
git remote add upstream https://github.com/mishrsoumitra/open-source-lab.git
git fetch upstream
git remote -v
```

You should see four lines: two for `origin` and two for `upstream`.

**Step 4. Make a branch for this task.** Never work on `main`. A branch keeps one piece of work separate from everything else, so that you can send it, fix it and forget it without touching anything else.

```bash
git switch -c task-1-about-me
```

**Step 5. Do the task.** Read [tasks/01-first-pull-request.md](tasks/01-first-pull-request.md) and make your file inside `submissions/<your-username>/`. Your folder name must be your GitHub username, spelt exactly as GitHub spells it.

**Step 6. Run the checks on your laptop.** These are the same checks that the bot will run on GitHub.

```bash
python3 tools/check.py <your-username>
```

Read every message it prints. Fix what it asks you to fix, and run it again until every check passes.

**Step 7. Commit, and sign off.** The `-s` adds a line `Signed-off-by: Your Name <your email>` to the end of your commit message. With it, you are stating that you wrote this work and you have the right to give it to the project. This is called the [Developer Certificate of Origin](https://developercertificate.org/), and the Linux kernel asks the same of every contributor.

```bash
git add submissions/<your-username>/about.md
git commit -s -m "Add about.md for <your-username>"
```

Write commit messages the way Git's own project asks: a short first line, under about 50 characters, written as a command ("Add about.md", not "Added about.md" or "my changes").

**Step 8. Push your branch to your fork.**

```bash
git push -u origin task-1-about-me
```

**Step 9. Open the pull request.** Go to your fork on GitHub. You'll see a box near the top with a **Compare & pull request** button. Click it, and check the line at the top: the base repository must be `mishrsoumitra/open-source-lab` with base `main`, and the head repository must be your fork with your branch. The description box is already filled with our template. Fill in every section, tick every box in the checklist that is true, and click **Create pull request**.

**Step 10. Wait for the bot, then for a reviewer.**

- On your very first pull request, the bot will say it is waiting for approval. GitHub asks a maintainer to approve the first workflow run of every first-time contributor, as a safety rule. Don't close and reopen the pull request; a TA will approve it.
- When the bot finishes, click **Details** next to the check called `check`. Its report is printed under the step **Run the lab checks**. If anything failed, fix it on your laptop, commit with `-s`, and push to the same branch. Your pull request updates by itself. Never open a second pull request for the same task.
- A TA will then review your work. If they ask for changes, reply to each comment, make the change, and push again. This conversation is the most important part of open source. Be polite, be clear, and don't take a review personally.

## Start the next task

After your Task 1 pull request is merged, bring your `main` up to date with `upstream`, and make the next branch from it.

```bash
git switch main
git pull upstream main
git push origin main
git switch -c task-2-git-hash
```

For Task 3, use the branch name `task-3-diff`. If you ever see the bot say that your pull request "touches more than one task", it means you made the new branch from your old task branch instead of from `main`. Make a fresh branch from `main` as shown above, and copy your new file into it.

## Rules of this lab

1. For Tasks 1 to 3, only change files inside `submissions/<your-username>/`. If you find a mistake in the lab itself, [open an issue](https://github.com/mishrsoumitra/open-source-lab/issues/new/choose) instead. You change other files only to fix an issue that a triager has accepted and that is assigned to you.
2. One task or one issue in each pull request, from its own branch.
3. Every commit is signed off with `git commit -s`.
4. Fill in every section of the pull request template, in your own words.
5. Follow the [AI policy](AI_POLICY.md). You must be able to explain every line you send.
6. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) in every comment and issue.
7. Don't put personal information in your files: no phone number, no address, no college roll number.

[CONTRIBUTING.md](CONTRIBUTING.md) explains each of these rules and why open-source projects have them.

## What the bot checks

| Check | What it looks for |
| --- | --- |
| Files are only in your own folder | Every changed file is inside `submissions/<your-username>/`, has one of the three allowed names, and touches only one task. |
| The task's tests | Task 1: every line of `about.md` is filled in. Tasks 2 and 3: your code passes the tests in `tests/`. |
| Every commit is signed off | Each commit message has a `Signed-off-by:` line. |
| Pull request description | Every heading of the template has your own text under it, and the checklist is ticked. |

For a pull request that fixes an issue (it says `Fixes #` and the issue's number), the bot checks something different: that the issue is accepted and assigned to you, that you didn't change anything in `submissions/`, and that the lab's self-test, `tools/selftest.py`, still passes.

The bot is only a first check. A person still reads your code and your description before anything is merged, as in every real project.

## What is in this repository

| Path | What it is |
| --- | --- |
| `tasks/` | The five task pages. Read the one you are working on from top to bottom. |
| `starter/` | Starting files for Tasks 2 and 3. Copy them into your folder. |
| `submissions/` | One folder for each student. Yours is the only one you may change. |
| `tests/` | The tests for Tasks 2 and 3. |
| `tools/` | `check.py`, which you run on your laptop, the lab's self-test, the link checker, and the code the bot runs. |
| `.github/` | The workflows, the pull request template, the issue forms, the labels, the list of triagers, and the practice issues. |
| `docs/triage.md` | How issues, labels, triage and the slash commands work. |
| `docs/for-teachers.md` | How to set up and run this lab for a class. |

## License

Everything in this repository is under the [MIT License](LICENSE). When your pull request is merged, your contribution is shared under the same license, as [CONTRIBUTING.md](CONTRIBUTING.md) explains.
