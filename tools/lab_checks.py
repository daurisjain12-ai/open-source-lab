"""The checks this lab runs on every pull request.

The same code runs in two places:
  * on your laptop, through `python3 tools/check.py <your-username>`
  * on GitHub, through `.github/workflows/lab-checks.yml`

Standard library only, Python 3.9 or newer.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from io import StringIO
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent

# The only files a student may add, and the task each one belongs to.
TASK_FILES = {
    "about.md": 1,
    "git_hash.py": 2,
    "diff.py": 3,
}
TEST_MODULES = {2: "test_git_hash", 3: "test_diff"}
MAX_FILE_BYTES = 100_000

ABOUT_FIELDS = [
    "GitHub username",
    "A tool I use",
    "Its license",
    "Link to its license file",
    "One thing its CONTRIBUTING file asks",
]

PR_SECTIONS = [
    ("Which task", 1),
    ("What I changed", 3),
    ("How I tested it", 3),
    ("In my own words", 40),
    ("How I used AI", 4),
]


class Result:
    """A list of problems found by one check. No problems means it passed."""

    def __init__(self, name: str):
        self.name = name
        self.problems: list[str] = []
        self.notes: list[str] = []

    @property
    def ok(self) -> bool:
        return not self.problems

    def fail(self, msg: str) -> None:
        self.problems.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)


# ---------------------------------------------------------------------------
# 1. Which files did you change?
# ---------------------------------------------------------------------------
def check_paths(changed: list[str], user: str, repo: Path) -> Result:
    r = Result("Files are only in your own folder")
    if not changed:
        r.fail("This pull request doesn't change any files.")
        return r
    folder = f"submissions/{user}/".lower()
    for path in changed:
        low = path.lower()
        if not low.startswith(folder):
            r.fail(f"`{path}` is outside your folder. Only change files inside "
                   f"`submissions/{user}/`. If you are fixing an issue, write `Fixes #` "
                   "and the issue's number under `## Which task`. If you found a "
                   "mistake in the lab, open an issue first.")
            continue
        rest = path[len(folder):]
        if "/" in rest:
            r.fail(f"`{path}` is inside a sub-folder. Put your files directly in "
                   f"`submissions/{user}/`.")
            continue
        if rest not in TASK_FILES:
            allowed = ", ".join(f"`{n}`" for n in TASK_FILES)
            r.fail(f"`{path}`: this file name isn't part of the lab. The allowed "
                   f"names are {allowed}.")
            continue
        full = repo / path
        if full.exists() and full.stat().st_size > MAX_FILE_BYTES:
            r.fail(f"`{path}` is bigger than {MAX_FILE_BYTES // 1000} KB. "
                   "Your solution should be much smaller than that.")
    tasks = sorted({TASK_FILES.get(Path(p).name) for p in changed
                    if Path(p).name in TASK_FILES})
    if len(tasks) > 1:
        r.fail("This pull request touches more than one task "
               f"({', '.join('Task ' + str(t) for t in tasks)}). "
               "Send one task per pull request. Each task needs its own branch, made "
               "from the latest `main` (see \"Start the next task\" in the README).")
    return r


def tasks_in(changed: list[str]) -> list[int]:
    return sorted({TASK_FILES[Path(p).name] for p in changed
                   if Path(p).name in TASK_FILES})


# ---------------------------------------------------------------------------
# 2. Task 1: about.md
# ---------------------------------------------------------------------------
def parse_about(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        m = re.match(r"^\s*[-*]?\s*\**([A-Za-z ]+?)\**\s*:\s*(.*)$", line)
        if m:
            values[m.group(1).strip().lower()] = m.group(2).strip()
    return values


def check_about(path: Path, user: str) -> Result:
    r = Result("Task 1: about.md is filled in")
    if not path.exists():
        r.fail(f"`{path.as_posix()}` doesn't exist.")
        return r
    values = parse_about(path.read_text(encoding="utf-8", errors="replace"))
    for field in ABOUT_FIELDS:
        v = values.get(field.lower(), "")
        if not v or v.startswith("<") or v.lower() in {"todo", "tbd", "-"}:
            r.fail(f"Fill in the line `{field}:` in about.md.")
    name = values.get("github username", "")
    if name and name.lstrip("@").lower() != user.lower():
        r.fail(f"`GitHub username:` says `{name}`, but this pull request comes "
               f"from `{user}`. They must match.")
    link = values.get("link to its license file", "")
    if link and not link.startswith("https://"):
        r.fail("`Link to its license file:` must be a full link starting with "
               "https:// to the project's LICENSE (or COPYING) file.")
    asks = values.get("one thing its contributing file asks", "")
    if asks and len(asks.split()) < 6:
        r.fail("`One thing its CONTRIBUTING file asks:` needs a full sentence "
               "(at least 6 words). Read the file and say what it asks of you.")
    return r


# ---------------------------------------------------------------------------
# 3. Tasks 2 and 3: run the tests on your file
# ---------------------------------------------------------------------------
def run_task_tests(task: int, submission_dir: Path, time_limit: int = 180) -> Result:
    """Run the task's tests in a separate Python process.

    A separate process means a crash, an endless loop or a `sys.exit()` in the
    student's file can't stop the other checks or end them early as a pass.
    """
    r = Result(f"Task {task}: tests pass")
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "result.json"
        env = dict(os.environ, LAB_SUBMISSION_DIR=str(submission_dir.resolve()))
        try:
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--run-tests",
                 str(task), str(out_file)],
                env=env, capture_output=True, text=True, timeout=time_limit)
        except subprocess.TimeoutExpired:
            r.fail(f"The tests didn't finish in {time_limit} seconds. Look for a "
                   "loop in your code that never ends.")
            return r
        if not out_file.exists():
            tail = (proc.stderr or proc.stdout).strip().splitlines()[-3:]
            msg = ("The tests stopped before they finished. This usually means your "
                   "file calls exit() or crashes while it loads.")
            r.fail("\n      ".join([msg] + tail))
            return r
        data = json.loads(out_file.read_text(encoding="utf-8"))
    r.note(f"{data['passed']} of {data['total']} tests passed")
    for doc, why in data["failures"]:
        r.fail(f"{doc}\n      {why}")
    return r


def _run_tests_here(task: int, out_file: str) -> None:
    """Runs inside the child process started by run_task_tests()."""
    sys.path.insert(0, str(LAB_ROOT / "tests"))
    suite = unittest.defaultTestLoader.loadTestsFromName(TEST_MODULES[task])
    res = unittest.TextTestRunner(stream=StringIO(), verbosity=2).run(suite)
    failures = [(t.shortDescription() or str(t), _why(tb))
                for t, tb in res.failures + res.errors]
    data = {"total": res.testsRun - len(res.skipped),
            "passed": res.testsRun - len(res.skipped) - len(failures),
            "failures": failures}
    Path(out_file).write_text(json.dumps(data), encoding="utf-8")


def _why(trace: str) -> str:
    """The useful part of a traceback: the error line and the test's message."""
    lines = trace.strip().splitlines()
    for line in lines:
        if re.match(r"^[A-Za-z_.]*(Error|Exception|Exit)\b", line):
            out = line
            if lines[-1].startswith(" : ") and lines[-1] != line:
                out += "\n      " + lines[-1].strip(" :")
            return out
    return lines[-1] if lines else ""


# ---------------------------------------------------------------------------
# 3b. Pull requests that fix an issue
# ---------------------------------------------------------------------------
CLOSES = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):?\s+#(\d+)\b", re.I)
PROTECTED = (".github/", "tests/", "tools/", "starter/", "tasks/")


def linked_issues(body: str) -> list[int]:
    """Issue numbers after Fixes, Closes or Resolves, ignoring <!-- comments -->."""
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    return sorted({int(n) for n in CLOSES.findall(body)})


def check_issue_paths(changed: list[str]) -> Result:
    r = Result("The fix doesn't touch anyone's submissions")
    if not changed:
        r.fail("This pull request doesn't change any files.")
    for path in changed:
        if path.lower().startswith("submissions/"):
            r.fail(f"`{path}`: a pull request that fixes an issue must not change "
                   "`submissions/`. Send task work in its own pull request.")
    owned = sorted({p for p in changed if p.startswith(PROTECTED)})
    if owned:
        r.note("These files need a review from the maintainer (see CODEOWNERS): "
               + ", ".join(f"`{p}`" for p in owned))
    return r


def fetch_issue(number: int) -> dict:
    """Read an issue from GitHub. Uses GITHUB_TOKEN when it is set."""
    repo = os.environ.get("GITHUB_REPOSITORY", "mishrsoumitra/open-source-lab")
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "open-source-lab"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(f"{api}/repos/{repo}/issues/{number}", headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def check_issue(number: int, user: str, fetch=fetch_issue) -> Result:
    r = Result(f"Issue #{number} is accepted and assigned to you")
    try:
        issue = fetch(number)
    except urllib.error.HTTPError as e:
        r.fail(f"#{number} doesn't exist in this repository (GitHub said {e.code}). "
               "Check the number after `Fixes #`.")
        return r
    except (urllib.error.URLError, OSError) as e:
        r.fail(f"Couldn't read #{number} from GitHub ({e}). Try again later.")
        return r
    if "pull_request" in issue:
        r.fail(f"#{number} is a pull request. Write the number of the issue you fixed.")
        return r
    labels = {l["name"] for l in issue.get("labels", [])}
    assignees = {a["login"].lower() for a in issue.get("assignees") or []}
    if issue.get("state") != "open":
        r.fail(f"#{number} is closed. Pick an open issue.")
    if "accepted" not in labels:
        r.fail(f"#{number} hasn't been accepted by a triager yet, so nobody should work "
               "on it yet. Look for issues with the `accepted` label.")
    if user.lower() not in assignees:
        r.fail(f"#{number} isn't assigned to you. Comment `/claim` on the issue first. "
               "Then edit this description, or push again, to run the checks again.")
    return r


def run_selftest(repo: Path, time_limit: int = 600) -> Result:
    """Run tools/selftest.py from the pull request's own copy of the lab."""
    r = Result("The lab's self-test passes with your change")
    repo = Path(repo).resolve()
    try:
        proc = subprocess.run([sys.executable, str(repo / "tools" / "selftest.py")],
                              cwd=repo, capture_output=True, text=True, timeout=time_limit)
    except subprocess.TimeoutExpired:
        r.fail(f"The self-test didn't finish in {time_limit} seconds.")
        return r
    failed = [line.strip() for line in proc.stdout.splitlines()
              if line.startswith("[FAIL]") or line.strip().startswith("- ")]
    if proc.returncode != 0:
        if not failed:  # it crashed before it could print a report
            failed = (proc.stderr or proc.stdout).strip().splitlines()[-4:]
        r.fail("Run `python3 tools/selftest.py` on your laptop to see the whole report."
               + "".join("\n      " + line for line in failed[:12]))
    return r


# ---------------------------------------------------------------------------
# 4. Every commit is signed off (Developer Certificate of Origin)
# ---------------------------------------------------------------------------
def check_signoff(commits: list[tuple[str, str]]) -> Result:
    r = Result("Every commit is signed off")
    if not commits:
        r.note("No commits to check.")
    for sha, message in commits:
        if not re.search(r"^Signed-off-by: .+ <.+>", message, re.M):
            first = message.strip().splitlines()[0] if message.strip() else ""
            r.fail(f"Commit {sha[:7]} (\"{first}\") has no `Signed-off-by:` line. "
                   "Fix it with `git commit --amend -s --no-edit` (last commit) or "
                   "`git rebase --signoff main` (all commits), then "
                   "`git push --force-with-lease`.")
    return r


# ---------------------------------------------------------------------------
# 5. The pull request description
# ---------------------------------------------------------------------------
def _sections(body: str) -> dict[str, str]:
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    parts = re.split(r"^##\s+(.+?)\s*$", body, flags=re.M)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        out[parts[i].strip().lower()] = parts[i + 1].strip()
    return out


def check_description(body: str) -> Result:
    r = Result("Pull request description is filled in")
    secs = _sections(body)
    for title, min_words in PR_SECTIONS:
        text = secs.get(title.lower())
        if text is None:
            r.fail(f"The heading `## {title}` is missing. Use the pull request "
                   "template and keep all its headings.")
            continue
        words = len(re.findall(r"\w+", text))
        if words < min_words:
            r.fail(f"`## {title}` needs at least {min_words} word"
                   f"{'s' if min_words > 1 else ''} (it has {words}).")
    checklist = secs.get("checklist", "")
    unticked = re.findall(r"^\s*-\s*\[ \]\s*(.+)$", checklist, re.M)
    if "checklist" not in secs:
        r.fail("The `## Checklist` heading is missing.")
    for item in unticked:
        r.fail(f"Checklist item not ticked: {item.strip()}")
    return r


# ---------------------------------------------------------------------------
# git helpers
# ---------------------------------------------------------------------------
def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


def commits_between(repo: Path, base: str, head: str) -> list[tuple[str, str]]:
    raw = git(repo, "log", "--no-merges", "--format=%H%x00%B%x01", f"{base}..{head}")
    out = []
    for chunk in raw.split("\x01"):
        chunk = chunk.strip("\n")
        if chunk:
            sha, _, msg = chunk.partition("\x00")
            out.append((sha.strip(), msg))
    return out


def print_report(results: list[Result], heading: str) -> bool:
    print(f"\n{heading}\n" + "=" * len(heading))
    for r in results:
        mark = "PASS" if r.ok else "FAIL"
        print(f"\n[{mark}] {r.name}")
        for n in r.notes:
            print(f"   {n}")
        for p in r.problems:
            print(f"   - {p}")
    ok = all(r.ok for r in results)
    print("\nAll checks passed." if ok else
          "\nSome checks failed. Read each message above, fix it, and run the "
          "checks again.")
    return ok


def markdown_report(results: list[Result], heading: str) -> str:
    lines = [f"## {heading}", "", "| Check | Result |", "| --- | --- |"]
    for r in results:
        lines.append(f"| {r.name} | {'✅ pass' if r.ok else '❌ fail'} |")
    for r in results:
        if r.problems or r.notes:
            lines += ["", f"**{r.name}**", ""]
            lines += [f"- {n}" for n in r.notes]
            lines += [f"- ❌ {p}".replace("\n      ", "<br>") for p in r.problems]
    if all(r.ok for r in results):
        lines += ["", "All checks passed. A TA will now review your pull request."]
    else:
        lines += ["", "Fix each ❌ above, commit with `git commit -s`, and push to the "
                  "same branch. The checks run again by themselves."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "--run-tests":
    _run_tests_here(int(sys.argv[2]), sys.argv[3])
