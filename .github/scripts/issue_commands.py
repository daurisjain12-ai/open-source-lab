"""Slash commands in issue comments, in the style of Kubernetes' Prow bot.

Anyone can use:
    /claim            assign yourself to an accepted issue
    /unclaim          give the issue back
    /reproduced       you followed the steps and saw the bug (paste them in a code block)
    /cannot-reproduce you followed the steps and did not see it (same)
    /help             list the commands

Triagers (people in .github/TRIAGERS, and anyone with write access) can also use:
    /accept, /kind, /area, /priority, /good-first-issue, /help-wanted,
    /needs-info, /needs-repro, /remove, /duplicate, /wontfix, /invalid,
    /close, /reopen, /assign, /unassign

The workflow runs this for every new comment on an issue. It reads the comment
from the event file, never from the command line, so nothing in a comment can
run as a shell command.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tomllib
from pathlib import Path

import ghapi
from ghapi import GitHubError

ROOT = Path(__file__).resolve().parents[2]
LABELS = tomllib.loads((ROOT / ".github/labels.toml").read_text(encoding="utf-8"))["label"]
KINDS = [l["name"] for l in LABELS if l.get("group") == "kind"]
PRIORITIES = {l["name"].split(": ")[1]: l["name"] for l in LABELS if l.get("group") == "priority"}
AREAS = {l["name"][6:].replace(" ", "-"): l["name"] for l in LABELS
         if l["name"].startswith("area: ")}
ALL_LABELS = {l["name"].lower(): l["name"] for l in LABELS}
KIND_ALIASES = {"docs": "documentation", "doc": "documentation", "test": "tests",
                "feature": "enhancement"}
SERVER = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
MAINTAINERS = {"OWNER", "MEMBER", "COLLABORATOR"}
CLAIM_LIMIT = int(os.environ.get("CLAIM_LIMIT", "1"))
RELEASE_DAYS = os.environ.get("CLAIM_RELEASE_DAYS", "10")

EVERYONE = {"claim", "unclaim", "reproduced", "cannot-reproduce", "help"}
TRIAGE = {"accept", "kind", "area", "priority", "good-first-issue", "help-wanted",
          "needs-info", "needs-repro", "remove", "duplicate", "wontfix", "invalid",
          "close", "reopen", "assign", "unassign"}

HELP = f"""Here are the commands. Write each one at the start of its own line in a comment.

**Anyone**

| Command | What it does |
| --- | --- |
| `/claim` | Assigns the issue to you. It must have the `accepted` label and nobody assigned. You can hold {CLAIM_LIMIT} claimed issue{'s' if CLAIM_LIMIT != 1 else ''} at a time. |
| `/unclaim` | Gives the issue back, so someone else can take it. |
| `/reproduced` | You followed the steps and saw the same bug. Paste your commands and output in a code block in the same comment. |
| `/cannot-reproduce` | You followed the steps and did not see the bug. Paste what you ran and what you saw. |
| `/help` | Shows this list. |

**Triagers** (the people in `.github/TRIAGERS`, and the maintainers)

| Command | What it does |
| --- | --- |
| `/kind bug` | Sets the kind: {', '.join('`' + k + '`' for k in KINDS)}. |
| `/area task-2` | Adds an area: {', '.join('`' + a + '`' for a in AREAS)}. |
| `/priority high` | Sets the priority: {', '.join('`' + p + '`' for p in PRIORITIES)}. |
| `/accept` | Marks the issue as triaged and ready to claim. It needs a kind first, and a bug must be reproduced first. |
| `/needs-info` | Asks the person who opened it for more details. |
| `/needs-repro` | Asks for someone to reproduce the bug. |
| `/good-first-issue`, `/help-wanted` | Adds that label. |
| `/remove <label>` | Removes a label, for example `/remove priority: low`. |
| `/duplicate #12` | Closes this issue as a duplicate of #12. |
| `/wontfix`, `/invalid` | Closes the issue with that label. Explain why in the same comment. |
| `/close`, `/reopen` | Closes or reopens the issue. |
| `/assign @user`, `/unassign @user` | Assigns or unassigns someone else. |

Read [docs/triage.md]({SERVER}/{ghapi.REPO}/blob/main/docs/triage.md) for how triage works in this lab."""


def triagers() -> set[str]:
    path = ROOT / ".github/TRIAGERS"
    if not path.exists():
        return set()
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip().lstrip("@")
        if line:
            names.add(line.lower())
    return names


def commands_in(body: str) -> list[tuple[str, str]]:
    """Lines that start with /word, outside fenced code blocks."""
    found, fenced = [], False
    for line in (body or "").splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = re.match(r"^/([a-z][a-z-]*)(?:\s+(.*))?$", stripped)
        if m:
            found.append((m.group(1), (m.group(2) or "").strip()))
    return found


def has_code_block(body: str) -> bool:
    return bool(re.search(r"^\s*(```|~~~)", body or "", re.M))


class Issue:
    """The issue the comment was made on, with the changes we make to it."""

    def __init__(self, data: dict):
        self.number = data["number"]
        self.author = data["user"]["login"]
        self.state = data["state"]
        self.labels = {l["name"] for l in data.get("labels", [])}
        self.assignees = [a["login"] for a in data.get("assignees") or []]

    def add(self, *labels: str) -> None:
        new = [l for l in labels if l not in self.labels]
        ghapi.add_labels(self.number, new)
        self.labels.update(new)

    def remove(self, *labels: str) -> None:
        for label in labels:
            if label in self.labels:
                ghapi.remove_label(self.number, label)
                self.labels.discard(label)

    def close(self, reason: str = "not_planned", duplicate_id: int | None = None) -> None:
        data = {"state": "closed", "state_reason": reason}
        if duplicate_id is not None:
            data["duplicate_issue_id"] = duplicate_id
        try:
            ghapi.request("PATCH", ghapi.repo_path(f"/issues/{self.number}"), data)
        except GitHubError:
            if reason == "completed":
                raise
            # Older API versions don't know "duplicate"; "not planned" is close enough.
            ghapi.request("PATCH", ghapi.repo_path(f"/issues/{self.number}"),
                          {"state": "closed", "state_reason": "not_planned"})
        self.state = "closed"

    def reopen(self) -> None:
        ghapi.request("PATCH", ghapi.repo_path(f"/issues/{self.number}"),
                      {"state": "open", "state_reason": "reopened"})
        self.state = "open"

    def assign(self, login: str) -> bool:
        res = ghapi.request("POST", ghapi.repo_path(f"/issues/{self.number}/assignees"),
                            {"assignees": [login]})
        got = [a["login"].lower() for a in (res or {}).get("assignees") or []]
        if ghapi.DRY_RUN or login.lower() in got:
            self.assignees.append(login)
            return True
        return False

    def unassign(self, login: str) -> None:
        ghapi.request("DELETE", ghapi.repo_path(f"/issues/{self.number}/assignees"),
                      {"assignees": [login]})
        self.assignees = [a for a in self.assignees if a.lower() != login.lower()]


def other_claims(login: str, number: int) -> list[int]:
    issues = ghapi.paginate(ghapi.repo_path("/issues"),
                            {"state": "open", "assignee": login, "labels": "claimed"})
    return [i["number"] for i in issues if i["number"] != number and "pull_request" not in i]


def handle(name: str, arg: str, issue: Issue, actor: str, can_triage: bool,
           is_maintainer: bool, body: str, replies: list[str]) -> bool:
    """Run one command. Returns True when it worked, so we can react with a thumbs up."""
    me = f"`{actor}`"

    if name == "help":
        replies.append(HELP)
        return True

    if name in TRIAGE and not can_triage:
        replies.append(
            f"{me}, only triagers can use `/{name}`. This week's triagers are listed in "
            "`.github/TRIAGERS`. If you think this issue needs it, say so in a comment, "
            "and explain why. A triager will decide.")
        return False

    if issue.state == "closed" and name not in {"reopen", "help"}:
        replies.append(f"This issue is closed, so `/{name}` does nothing. A triager can `/reopen` it.")
        return False

    if name == "claim":
        if "accepted" not in issue.labels:
            replies.append(
                f"{me}, this issue isn't ready to work on yet: a triager hasn't accepted it. "
                "You can still help, for example by reproducing it. Look for issues with the "
                "`accepted` label to claim.")
            return False
        if issue.assignees:
            if actor.lower() in (a.lower() for a in issue.assignees):
                replies.append(f"{me}, this issue is already yours.")
            else:
                who = ", ".join(f"`{a}`" for a in issue.assignees)
                replies.append(
                    f"{me}, {who} is already working on this issue. Please pick another "
                    "one. If there has been no activity for a long time, the claim is "
                    f"released by itself after {RELEASE_DAYS} days.")
            return False
        if not is_maintainer:
            mine = other_claims(actor, issue.number)
            if len(mine) >= CLAIM_LIMIT:
                held = ", ".join(f"#{n}" for n in mine)
                replies.append(
                    f"{me}, you are already working on {held}. Finish it, or comment "
                    "`/unclaim` there, before you claim another issue. This way, issues "
                    "are shared across the class.")
                return False
        if not issue.assign(actor):
            replies.append(f"{me}, GitHub didn't let me assign you. A maintainer will look at it.")
            return False
        issue.add("claimed")
        replies.append(
            f"{me}, this issue is yours. Next steps:\n\n"
            f"1. Make a branch from the latest `main`, for example `git switch -c issue-{issue.number}`.\n"
            f"2. Fix it, and commit with `git commit -s`.\n"
            f"3. Open a pull request, and write `Fixes #{issue.number}` under **Which task**.\n\n"
            "If you stop working on it, comment `/unclaim`, so that someone else can take it. "
            f"A claim with no activity is released by itself after {RELEASE_DAYS} days.")
        return True

    if name == "unclaim":
        if actor.lower() not in (a.lower() for a in issue.assignees):
            replies.append(f"{me}, this issue isn't assigned to you, so there is nothing to unclaim.")
            return False
        issue.unassign(actor)
        if not issue.assignees:
            issue.remove("claimed")
        replies.append(f"{me}, you are no longer assigned. Thank you for saying so. Anyone can `/claim` it now.")
        return True

    if name in {"reproduced", "cannot-reproduce"}:
        if not has_code_block(body):
            replies.append(
                f"{me}, please add the exact commands you ran and what they printed, in a "
                "code block (three backticks before and after), in the same comment as "
                f"`/{name}`. A report without the steps can't be checked by anyone else.")
            return False
        if name == "reproduced":
            if "needs repro" in issue.labels or "reproduced" not in issue.labels:
                issue.remove("needs repro", "cannot reproduce")
                issue.add("reproduced")
                replies.append(f"Thank you, {me}. The bug is now marked as reproduced, and a triager will decide what happens next.")
            return True
        issue.add("cannot reproduce")
        replies.append(
            f"Thank you, {me}. Check whether something is different on your computer: the "
            "operating system, the Python version, or the lab's version (`git rev-parse "
            "--short HEAD`). Someone on a different setup may see it.")
        return True

    if name == "kind":
        arg = KIND_ALIASES.get(arg, arg)
        if arg not in KINDS:
            replies.append(f"`/kind` takes one of: {', '.join(KINDS)}.")
            return False
        issue.remove(*[k for k in KINDS if k != arg])
        issue.add(arg)
        return True

    if name == "area":
        label = AREAS.get(arg.replace(" ", "-"))
        if not label:
            replies.append(f"`/area` takes one of: {', '.join(AREAS)}.")
            return False
        issue.add(label)
        return True

    if name == "priority":
        label = PRIORITIES.get(arg)
        if not label:
            replies.append(f"`/priority` takes one of: {', '.join(PRIORITIES)}.")
            return False
        issue.remove(*[p for p in PRIORITIES.values() if p != label])
        issue.add(label)
        return True

    if name == "accept":
        if not any(k in issue.labels for k in KINDS):
            replies.append("Set a kind before you accept, for example `/kind bug`.")
            return False
        if "bug" in issue.labels and "reproduced" not in issue.labels:
            replies.append(
                "This bug hasn't been reproduced yet. Someone has to follow the steps and "
                "comment `/reproduced` with what they saw, before it can be accepted.")
            return False
        issue.remove("needs triage", "needs info", "needs repro")
        issue.add("accepted")
        replies.append("Accepted. Anyone can now comment `/claim` to work on it.")
        return True

    if name in {"needs-info", "needs-repro", "good-first-issue", "help-wanted"}:
        issue.add(name.replace("-", " "))
        if name == "needs-info":
            replies.append(
                f"`{issue.author}`, a triager needs more details before anyone can work on "
                "this. Please answer the questions above in a new comment. If there's no "
                "answer in 14 days, the issue will be closed, and you can reopen it later.")
        return True

    if name == "remove":
        label = ALL_LABELS.get(arg.lower())
        if not label or label not in issue.labels:
            replies.append(f"The label `{arg}` isn't on this issue.")
            return False
        issue.remove(label)
        if label == "claimed":
            replies.append("Note: removing `claimed` doesn't unassign anyone. Use `/unassign @user` for that.")
        return True

    if name == "duplicate":
        m = re.fullmatch(r"#(\d+)", arg)
        if not m or int(m.group(1)) == issue.number:
            replies.append("Write the other issue's number, for example `/duplicate #12`.")
            return False
        try:
            other = ghapi.request("GET", ghapi.repo_path(f"/issues/{m.group(1)}"))
        except GitHubError:
            replies.append(f"I couldn't find issue {arg}.")
            return False
        if "pull_request" in (other or {}):
            replies.append(f"{arg} is a pull request, not an issue.")
            return False
        issue.add("duplicate")
        issue.remove("needs triage", "needs repro", "needs info")
        replies.append(
            f"Duplicate of {arg}\n\nThank you for reporting it. Please follow {arg} and "
            "add anything new you know there.")
        issue.close("duplicate", (other or {}).get("id"))
        return True

    if name in {"wontfix", "invalid"}:
        issue.add(name)
        issue.remove("needs triage", "needs repro", "needs info", "accepted")
        issue.close("not_planned")
        return True

    if name == "close":
        issue.close("completed" if arg == "completed" else "not_planned")
        return True

    if name == "reopen":
        if issue.state == "open":
            replies.append("This issue is already open.")
            return False
        issue.reopen()
        issue.add("needs triage")
        return True

    if name in {"assign", "unassign"}:
        m = re.fullmatch(r"@?([A-Za-z0-9-]+)", arg)
        if not m:
            replies.append(f"Write a username, for example `/{name} @someone`.")
            return False
        login = m.group(1)
        if name == "assign":
            if not issue.assign(login):
                replies.append(
                    f"GitHub didn't let me assign `{login}`. Someone can only be assigned "
                    "after they have commented on the issue, or if they have write access.")
                return False
            issue.add("claimed")
        else:
            issue.unassign(login)
            if not issue.assignees:
                issue.remove("claimed")
        return True

    return False


def main() -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    data, comment = event["issue"], event["comment"]
    if "pull_request" in data or comment["user"].get("type") == "Bot":
        return 0
    issue = Issue(data)
    actor = comment["user"]["login"]
    body = comment.get("body") or ""
    is_maintainer = comment.get("author_association") in MAINTAINERS
    can_triage = is_maintainer or actor.lower() in triagers()
    replies: list[str] = []

    # The reporter answered a question: send the issue back to the triagers.
    if actor.lower() == issue.author.lower() and "needs info" in issue.labels:
        issue.remove("needs info")
        issue.add("needs triage")
        replies.append("Thanks for the details. This issue is back with the triagers.")

    worked = False
    for name, arg in commands_in(body):
        if name not in EVERYONE | TRIAGE:
            replies.append(f"I don't know the command `/{name}`. Comment `/help` to see the list.")
            continue
        try:
            worked |= handle(name, arg, issue, actor, can_triage, is_maintainer,
                             body, replies)
        except GitHubError as e:
            replies.append(f"`/{name}` failed: {e}. A maintainer will look at it.")
            print(e, file=sys.stderr)
    if worked:
        ghapi.react(comment["id"], "+1")
    if replies:
        ghapi.comment(issue.number, "\n\n".join(replies))
    return 0


if __name__ == "__main__":
    sys.exit(main())
