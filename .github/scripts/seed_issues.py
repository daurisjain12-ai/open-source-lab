"""Open the practice issues in .github/seed-issues/, once each.

Each file starts with a small header:

    ---
    key: bold-labels
    title: about.md check fails when the field names are in bold
    labels: bug, needs triage, needs repro
    ---

and the rest is the issue's text. The key is hidden in the issue as a comment,
so running this again never opens the same issue twice, even after it's closed.
"""
from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

import ghapi

SEED_DIR = Path(__file__).resolve().parents[1] / "seed-issues"
MARK = "<!-- seed:{} -->"
# GitHub asks bots to wait about a second between requests that create content.
PAUSE = float(os.environ.get("SEED_PAUSE", "2"))


def read_seed(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: the header between --- lines is missing")
    head = dict(line.split(": ", 1) for line in m.group(1).splitlines() if line.strip())
    for field in ("key", "title", "labels"):
        if not head.get(field):
            raise ValueError(f"{path.name}: the header has no {field}")
    labels = [x.strip() for x in head["labels"].split(",") if x.strip()]
    return {"key": head["key"], "title": head["title"], "labels": labels,
            "body": m.group(2).strip() + "\n\n" + MARK.format(head["key"])}


def main() -> int:
    seeds = [read_seed(p) for p in sorted(SEED_DIR.glob("*.md"))]
    keys = [s["key"] for s in seeds]
    if len(keys) != len(set(keys)):
        print("Two seed files have the same key.")
        return 1
    done = set()
    for issue in ghapi.paginate(ghapi.repo_path("/issues"), {"state": "all"}):
        done.update(re.findall(r"<!-- seed:([\w-]+) -->", issue.get("body") or ""))
    opened = 0
    for seed in seeds:
        if seed["key"] in done:
            print(f"already open or closed: {seed['title']}")
            continue
        made = ghapi.request("POST", ghapi.repo_path("/issues"),
                             {"title": seed["title"], "body": seed["body"],
                              "labels": seed["labels"]})
        print(f"opened #{made.get('number', '?')}: {seed['title']}")
        opened += 1
        time.sleep(PAUSE)
    print(f"Opened {opened} new issue(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
