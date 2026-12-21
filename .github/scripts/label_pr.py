"""Label a pull request by the files it changes, and link it to the issue it fixes.

Runs on pull_request_target, so it has a token that can write labels. That's
safe here only because it never checks out or runs anything from the pull
request: it reads the list of changed files and the description from the API.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import ghapi
from ghapi import GitHubError

TASK_FILES = {"about.md": "area: task 1", "git_hash.py": "area: task 2", "diff.py": "area: task 3"}
KINDS = {"bug", "documentation", "enhancement", "tests", "question"}
CLOSES = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):?\s+#(\d+)\b", re.I)


def labels_for(path: str) -> set[str]:
    parts = path.split("/")
    if parts[0] == "submissions" and len(parts) == 3:
        return {"task work", TASK_FILES.get(parts[2], "task work")}
    if parts[0] in {"tools", ".github"}:
        return {"area: bot"}
    if parts[0] == "tests":
        return {"area: tests"}
    if parts[0] == "starter":
        return {"area: starter"}
    if parts[0] in {"docs", "tasks"} or (len(parts) == 1 and path.endswith(".md")):
        return {"area: docs"}
    return set()


def main() -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    pr = event["pull_request"]
    if pr["user"].get("type") == "Bot":
        return 0
    number = pr["number"]
    files = ghapi.paginate(ghapi.repo_path(f"/pulls/{number}/files"))
    wanted: set[str] = set()
    for f in files:
        wanted |= labels_for(f["filename"])
    body = re.sub(r"<!--.*?-->", "", pr.get("body") or "", flags=re.S)
    for m in CLOSES.finditer(body):
        wanted.add("issue fix")
        try:
            issue = ghapi.request("GET", ghapi.repo_path(f"/issues/{m.group(1)}"))
        except GitHubError:
            continue
        wanted |= {l["name"] for l in issue.get("labels", []) if l["name"] in KINDS}
    have = {l["name"] for l in pr.get("labels", [])}
    new = sorted(wanted - have)
    if new:
        print("adding", new)
        ghapi.add_labels(number, new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
