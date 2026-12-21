"""Label a pull request by the files it changes, and copy the kind of the issue it fixes.

Runs after the "Lab checks" workflow finishes (the workflow_run event), with a
token that can write labels. It finds the pull request through the API by the
fork's owner and branch, and reads the changed files and the description from
the API. It never checks out, downloads or runs anything from the pull request.

Run by hand (workflow_dispatch), it labels every open pull request.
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


def pulls_for(event: dict) -> list[dict]:
    """The open pull requests that the triggering run was for."""
    run = event.get("workflow_run")
    if run is None:  # run by hand: every open pull request
        return ghapi.paginate(ghapi.repo_path("/pulls"), {"state": "open"})
    owner = ((run.get("head_repository") or {}).get("owner") or {}).get("login")
    if not owner or not run.get("head_branch"):
        return []
    pulls = ghapi.paginate(ghapi.repo_path("/pulls"),
                           {"state": "open", "head": f"{owner}:{run['head_branch']}"})
    return [p for p in pulls if p["head"]["sha"] == run.get("head_sha")] or pulls


def label(pr: dict) -> None:
    if pr["user"].get("type") == "Bot":
        return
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
    print(f"#{number}: adding {new}" if new else f"#{number}: labels are up to date")
    if new:
        ghapi.add_labels(number, new)


def main() -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    for pr in pulls_for(event):
        label(pr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
