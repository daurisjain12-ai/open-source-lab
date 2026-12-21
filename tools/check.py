"""Run the lab checks on your laptop, before you push.

    python3 tools/check.py <your-github-username>
    python3 tools/check.py <your-github-username> --task 2
    python3 tools/check.py <your-github-username> --issue 12

These are the same checks the bot runs on your pull request, except the
pull request description, which only exists on GitHub.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_checks as lc  # noqa: E402

ROOT = lc.LAB_ROOT


def find_base() -> str | None:
    """The commit your branch started from: upstream/main if you added it."""
    for ref in ("upstream/main", "origin/main", "main"):
        try:
            return lc.git(ROOT, "merge-base", "HEAD", ref).strip()
        except subprocess.CalledProcessError:
            continue
    return None


def changed_files(base: str) -> tuple[list[str], list[str]]:
    """Files changed since `base` that Git knows about, and new files it doesn't track yet."""
    tracked = lc.git(ROOT, "diff", "--name-only", "--no-renames", base).splitlines()
    untracked = lc.git(ROOT, "ls-files", "--others", "--exclude-standard").splitlines()
    return sorted(set(tracked)), sorted(set(untracked) - set(tracked))


def user_folder(user: str) -> Path:
    subs = ROOT / "submissions"
    for p in subs.iterdir() if subs.exists() else []:
        if p.is_dir() and p.name.lower() == user.lower():
            return p
    return subs / user


def check_issue_fix(user: str, number: int) -> int:
    base = find_base()
    results = []
    if base:
        tracked, untracked = changed_files(base)
        paths = lc.check_issue_paths(tracked)
        for p in untracked:
            paths.note(f"`{p}` is new and not tracked by Git. If it's part of your fix, "
                       "`git add` it; if not, leave it out.")
        results.append(paths)
    results.append(lc.check_issue(number, user))
    results.append(lc.run_selftest(ROOT))
    if base:
        results.append(lc.check_signoff(lc.commits_between(ROOT, base, "HEAD")))
    ok = lc.print_report(results, f"Checks for {user}'s fix of issue #{number}")
    print("\nOn GitHub, the bot also checks the pull request description. Write "
          f"`Fixes #{number}` under `## Which task`.")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("user", help="your GitHub username, exactly as on GitHub")
    ap.add_argument("--task", type=int, choices=[1, 2, 3],
                    help="check only this task")
    ap.add_argument("--issue", type=int, metavar="N",
                    help="check a fix for issue #N instead of a task")
    args = ap.parse_args()
    user = args.user.lstrip("@")
    if args.issue:
        return check_issue_fix(user, args.issue)
    folder = user_folder(user)
    results: list[lc.Result] = []

    base = find_base()
    changed: list[str] = []
    if base:
        tracked, untracked = changed_files(base)
        prefix = f"submissions/{folder.name}/".lower()
        mine = [p for p in untracked if p.lower().startswith(prefix)]
        stray = [p for p in untracked if not p.lower().startswith(prefix)]
        changed = tracked + mine
        if changed:
            paths = lc.check_paths(changed, folder.name, ROOT)
        else:
            paths = lc.Result("Files are only in your own folder")
            paths.note("Your branch has no changes yet, compared with `main`.")
        for p in mine:
            paths.note(f"`{p}` is new and not committed yet. Remember `git add` and "
                       "`git commit -s`.")
        for p in stray:
            paths.note(f"`{p}` is outside your folder, but Git isn't tracking it, so it "
                       "won't be sent. Don't `git add` it.")
        results.append(paths)
    else:
        print("Note: no git history found, so the file and commit checks are skipped.")

    if args.task:
        tasks = [args.task]
    else:
        tasks = lc.tasks_in(changed) or sorted(
            {lc.TASK_FILES[f.name] for f in folder.glob("*") if f.name in lc.TASK_FILES})
    if not tasks:
        print(f"Nothing to check yet: `{folder.relative_to(ROOT).as_posix()}/` has no "
              "lab files. Start with tasks/01-first-pull-request.md")
        return 1

    for t in tasks:
        if t == 1:
            results.append(lc.check_about(folder / "about.md", user))
        else:
            results.append(lc.run_task_tests(t, folder))

    if base:
        commits = lc.commits_between(ROOT, base, "HEAD")
        sign = lc.check_signoff(commits)
        if not commits:
            sign.notes = ["There are no commits on this branch yet. When you commit, "
                          "use `git commit -s`."]
        results.append(sign)

    ok = lc.print_report(results, f"Lab checks for {user}")
    print("\nOn GitHub, the bot also checks that you filled in the pull request "
          "description.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
