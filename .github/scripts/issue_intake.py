"""When someone opens an issue: make sure it waits for triage, and welcome first-timers."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import ghapi

STATUS = {"needs triage", "needs info", "needs repro", "accepted"}
MAINTAINERS = {"OWNER", "MEMBER", "COLLABORATOR"}
SERVER = os.environ.get("GITHUB_SERVER_URL", "https://github.com")


def main() -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    issue = event["issue"]
    number, author = issue["number"], issue["user"]["login"]
    labels = {l["name"] for l in issue.get("labels", [])}
    if not labels & STATUS:
        ghapi.add_labels(number, ["needs triage"])
    if issue["user"].get("type") == "Bot" or issue.get("author_association") in MAINTAINERS:
        return 0
    theirs = ghapi.paginate(ghapi.repo_path("/issues"), {"state": "all", "creator": author})
    if len([i for i in theirs if "pull_request" not in i]) > 1:
        return 0
    triage = f"{SERVER}/{ghapi.REPO}/blob/main/docs/triage.md"
    ghapi.comment(number, f"""Thank you for opening your first issue here, `{author}`.

This is what happens next:

1. A triager reads it, and gives it a kind (bug, documentation and so on) and an area.
2. If something is missing, they add `needs info` and ask you a question. Answer in a comment, and the issue goes back to them.
3. If it's a bug, someone else follows your steps and comments `/reproduced` or `/cannot-reproduce`.
4. When it's clear, a triager comments `/accept`, and then anyone can `/claim` it and fix it. That can be you.

Read [how triage works in this lab]({triage}) to see every step.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
