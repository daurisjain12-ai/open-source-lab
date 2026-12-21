"""Daily tidy-up: remind and release stale claims, close unanswered needs-info issues.

A claim is "active" when the person assigned to it has done something recently:
claimed it, commented on it, or opened a pull request that mentions it. An open
pull request from them that mentions the issue keeps the claim, however old,
because then the wait is for a reviewer, not for them.
"""
from __future__ import annotations

import os
import sys
from datetime import timedelta

import ghapi

REMIND_DAYS = int(os.environ.get("CLAIM_REMIND_DAYS", "7"))
RELEASE_DAYS = int(os.environ.get("CLAIM_RELEASE_DAYS", "10"))
INFO_DAYS = int(os.environ.get("NEEDS_INFO_DAYS", "14"))
REMINDER = "<!-- claim-reminder:{} -->"


def timeline(number: int) -> list[dict]:
    return ghapi.paginate(ghapi.repo_path(f"/issues/{number}/timeline"))


def who(event: dict) -> str:
    user = event.get("actor") or event.get("user") or {}
    return (user.get("login") or "").lower()


def check_claim(issue: dict, events: list[dict]) -> None:
    number = issue["number"]
    for login in [a["login"] for a in issue.get("assignees") or []]:
        me = login.lower()
        last, open_pr, reminded = None, False, None
        for e in events:
            kind, when = e.get("event"), e.get("created_at") or e.get("updated_at")
            if kind == "assigned" and (e.get("assignee") or {}).get("login", "").lower() == me:
                last = max(last or when, when)
            elif kind == "commented" and who(e) == me:
                last = max(last or when, when)
            elif kind == "commented" and REMINDER.format(me) in (e.get("body") or ""):
                reminded = max(reminded or when, when)
            elif kind == "cross-referenced":
                src = (e.get("source") or {}).get("issue") or {}
                if "pull_request" in src and (src.get("user") or {}).get("login", "").lower() == me:
                    last = max(last or when, when)
                    open_pr |= src.get("state") == "open"
        if open_pr or last is None:
            continue
        idle = ghapi.now() - ghapi.parse_time(last)
        if idle >= timedelta(days=RELEASE_DAYS):
            print(f"#{number}: releasing {login} (idle {idle.days} days)")
            ghapi.request("DELETE", ghapi.repo_path(f"/issues/{number}/assignees"),
                          {"assignees": [login]})
            if len(issue.get("assignees") or []) == 1:
                ghapi.remove_label(number, "claimed")
            ghapi.comment(number, (
                f"`{login}`, there has been no activity from you here for {idle.days} days, "
                "so I've released your claim, and anyone can `/claim` it now. If you are "
                "still working on it, comment `/claim` again. If you have work in progress, "
                "push it and open a draft pull request that says "
                f"`Fixes #{number}`, so that nobody repeats it."))
        elif idle >= timedelta(days=REMIND_DAYS) and (reminded is None or reminded < last):
            print(f"#{number}: reminding {login} (idle {idle.days} days)")
            ghapi.comment(number, (
                f"`{login}`, you claimed this issue, and there has been no activity for "
                f"{idle.days} days. How is it going? Comment with where you are, or open a "
                f"draft pull request with `Fixes #{number}`. If there's still no activity, "
                f"the claim is released after {RELEASE_DAYS} days so that someone else can "
                f"take it. If you've stopped, comment `/unclaim`.\n\n{REMINDER.format(me)}"))


def check_needs_info(issue: dict, events: list[dict]) -> None:
    number, author = issue["number"], issue["user"]["login"].lower()
    asked = None
    for e in events:
        if e.get("event") == "labeled" and (e.get("label") or {}).get("name") == "needs info":
            asked = e["created_at"]
    if asked is None:
        return
    for e in events:
        if e.get("event") == "commented" and who(e) == author and e["created_at"] > asked:
            return  # they answered; issue_commands.py moves it back to triage
    idle = ghapi.now() - ghapi.parse_time(asked)
    if idle >= timedelta(days=INFO_DAYS):
        print(f"#{number}: closing, needs info for {idle.days} days")
        ghapi.comment(number, (
            f"There's been no answer for {idle.days} days, so I'm closing this issue. "
            f"`{issue['user']['login']}`, if you still have the problem, add the details "
            "in a comment, and a maintainer will reopen it."))
        ghapi.request("PATCH", ghapi.repo_path(f"/issues/{number}"),
                      {"state": "closed", "state_reason": "not_planned"})


def main() -> int:
    for issue in ghapi.paginate(ghapi.repo_path("/issues"), {"state": "open"}):
        if "pull_request" in issue:
            continue
        labels = {l["name"] for l in issue.get("labels", [])}
        if not (issue.get("assignees") or "needs info" in labels):
            continue
        events = timeline(issue["number"])
        if issue.get("assignees"):
            check_claim(issue, events)
        if "needs info" in labels:
            check_needs_info(issue, events)
    return 0


if __name__ == "__main__":
    sys.exit(main())
