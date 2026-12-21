"""Check that the lab itself still works, after a change to the lab.

    python3 tools/selftest.py

The bot runs this on pull requests that fix an issue, instead of the task
tests. It checks that:

  1. every Python file in the lab compiles,
  2. the worked example in submissions/mishrsoumitra/about.md still passes Task 1,
  3. the starter files fail every Task 2 and Task 3 test with NotImplementedError,
     so the tests still load and students still see a clear first error,
  4. every link between the lab's Markdown files still works,
  5. the tests in tools/tests/ pass, if that folder exists.
"""
from __future__ import annotations

import os
import py_compile
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_links  # noqa: E402
import lab_checks as lc  # noqa: E402

ROOT = lc.LAB_ROOT
SKIP = {".git", "submissions", ".venv", "venv"}


def compiles() -> lc.Result:
    r = lc.Result("Every Python file compiles")
    files = [p for p in ROOT.rglob("*.py") if not SKIP & set(p.relative_to(ROOT).parts)]
    for path in files:
        try:
            py_compile.compile(str(path), doraise=True, cfile=None)
        except py_compile.PyCompileError as e:
            r.fail(f"{path.relative_to(ROOT).as_posix()}: {e.msg.strip()}")
    r.note(f"{len(files)} files")
    return r


def example() -> lc.Result:
    r = lc.check_about(ROOT / "submissions/mishrsoumitra/about.md", "mishrsoumitra")
    r.name = "The worked example still passes Task 1"
    return r


def starters() -> list[lc.Result]:
    out = []
    for task in (2, 3):
        res = lc.run_task_tests(task, ROOT / "starter")
        r = lc.Result(f"Task {task}: the starter file fails every test clearly")
        r.notes = res.notes
        if res.ok:
            r.fail("The starter file passes the tests. A test must be checking nothing.")
        for p in res.problems:
            if "NotImplementedError" not in p:
                name, _, why = p.partition("\n")
                r.fail(f"{name}: fails with `{why.strip()[:80]}` instead of "
                       "NotImplementedError, so a student would see a confusing first error.")
        out.append(r)
    return out


def links() -> lc.Result:
    r = lc.Result("Links between the lab's pages work")
    files = check_links.markdown_files()
    for f in files:
        for p in check_links.check_file(f):
            r.fail(p)
    r.note(f"{len(files)} Markdown files")
    return r


def tool_tests() -> lc.Result | None:
    folder = ROOT / "tools" / "tests"
    if not folder.is_dir():
        return None
    r = lc.Result("The tests in tools/tests/ pass")
    # The test files can `import lab_checks` directly, because tools/ is on the path.
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(folder),
                           "-t", str(folder)], cwd=ROOT, env=env, capture_output=True,
                          text=True, timeout=300)
    last = (proc.stderr.strip().splitlines() or [""])[-1]
    r.note(last)
    if proc.returncode != 0:
        r.fail("Run `PYTHONPATH=tools python3 -m unittest discover -s tools/tests -v` to "
               "see which test failed.")
    return r


def main() -> int:
    results = [compiles(), example(), *starters(), links()]
    t = tool_tests()
    if t:
        results.append(t)
    ok = lc.print_report(results, "Lab self-test")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
