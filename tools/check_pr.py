"""The bot: run the lab checks on a pull request, inside GitHub Actions.

The workflow checks out the lab's own copy of this file from `main`, so a pull
request can't change the checks it is judged by.

    python lab/tools/check_pr.py --repo pr --user LOGIN --association ASSOC
"""
from __future__ import annotations

import argparse
import os
import py_compile
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_checks as lc  # noqa: E402

MAINTAINERS = {"OWNER", "MEMBER", "COLLABORATOR"}


def folder_for(repo: Path, user: str) -> Path:
    subs = repo / "submissions"
    for p in subs.iterdir() if subs.exists() else []:
        if p.is_dir() and p.name.lower() == user.lower():
            return p
    return subs / user


def write_summary(md: str) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(md)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="checkout of the pull request")
    ap.add_argument("--user", required=True, help="the pull request author's login")
    ap.add_argument("--association", default="NONE")
    args = ap.parse_args()
    repo = Path(args.repo)

    changed = lc.git(repo, "diff", "--name-only", "--no-renames",
                     "HEAD^1", "HEAD").split()

    is_bot = os.environ.get("PR_AUTHOR_TYPE") == "Bot"
    if args.association.upper() in MAINTAINERS or is_bot:
        r = lc.Result("Maintainer pull request: Python files compile")
        for path in changed:
            if path.endswith(".py") and (repo / path).exists():
                try:
                    py_compile.compile(str(repo / path), doraise=True)
                except py_compile.PyCompileError as e:
                    r.fail(f"{path}: {e.msg}")
        r.note("Student checks are skipped for maintainers, collaborators and bots.")
        ok = lc.print_report([r], "Lab checks")
        write_summary(lc.markdown_report([r], "Lab checks"))
        return 0 if ok else 1

    body = os.environ.get("PR_BODY", "")
    issues = lc.linked_issues(body)
    if issues:
        results = [lc.check_issue_paths(changed)]
        results += [lc.check_issue(n, args.user) for n in issues]
        results.append(lc.run_selftest(repo))
        results.append(lc.check_signoff(lc.commits_between(repo, "HEAD^1", "HEAD^2")))
        results.append(lc.check_description(body))
        heading = f"Issue fix checks for @{args.user}"
        ok = lc.print_report(results, heading)
        write_summary(lc.markdown_report(results, heading))
        return 0 if ok else 1

    folder = folder_for(repo, args.user)
    results = [lc.check_paths(changed, folder.name, repo)]
    for t in lc.tasks_in(changed):
        if t == 1:
            results.append(lc.check_about(folder / "about.md", args.user))
        else:
            results.append(lc.run_task_tests(t, folder))
    if os.environ.get("PR_HEAD_REF") == "main":
        results[0].note("This pull request comes from your fork's `main` branch. It "
                        "will work this time, but for the next task make a new branch, "
                        "as the README shows.")
    results.append(lc.check_signoff(lc.commits_between(repo, "HEAD^1", "HEAD^2")))
    results.append(lc.check_description(body))

    heading = f"Lab checks for @{args.user}"
    ok = lc.print_report(results, heading)
    write_summary(lc.markdown_report(results, heading))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
