"""A very small GitHub REST API client, standard library only.

The workflows give it a token through GITHUB_TOKEN and the repository through
GITHUB_REPOSITORY. GITHUB_API_URL can point it at another server, which is how
these scripts are tested without touching GitHub.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
REPO = os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DRY_RUN = os.environ.get("DRY_RUN", "").lower() in {"1", "true", "yes"}


class GitHubError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(f"GitHub API returned {status}: {message}")
        self.status = status


def request(method: str, path: str, data: dict | list | None = None,
            params: dict | None = None):
    """Call the API and return the decoded JSON (or None for an empty reply)."""
    if DRY_RUN and method != "GET":
        print(f"[dry run] {method} {path} {json.dumps(data)[:200] if data else ''}")
        return {}
    url = path if path.startswith("http") else f"{API}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    body = json.dumps(data).encode() if data is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "open-source-lab-bot",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(3):
        req = urllib.request.Request(url, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            if e.code in (502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            try:
                text = json.loads(text).get("message", text)
            except ValueError:
                pass
            raise GitHubError(e.code, text) from None
    raise GitHubError(0, "no answer")


def paginate(path: str, params: dict | None = None) -> list:
    """Every item of a list endpoint, following the pages."""
    params = dict(params or {}, per_page=100)
    items, page = [], 1
    while True:
        params["page"] = page
        batch = request("GET", path, params=params) or []
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def repo_path(suffix: str = "") -> str:
    return f"/repos/{REPO}{suffix}"


# Small helpers for the things the scripts do often.

def comment(number: int, body: str) -> None:
    request("POST", repo_path(f"/issues/{number}/comments"), {"body": body})


def add_labels(number: int, labels: list[str]) -> None:
    if labels:
        request("POST", repo_path(f"/issues/{number}/labels"), {"labels": labels})


def remove_label(number: int, label: str) -> None:
    try:
        request("DELETE", repo_path(f"/issues/{number}/labels/{urllib.parse.quote(label)}"))
    except GitHubError as e:
        if e.status != 404:  # 404 means the label wasn't on the issue
            raise


def react(comment_id: int, content: str) -> None:
    try:
        request("POST", repo_path(f"/issues/comments/{comment_id}/reactions"),
                {"content": content})
    except GitHubError:
        pass  # a missing reaction is not worth failing over


def parse_time(stamp: str) -> datetime:
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def now() -> datetime:
    fixed = os.environ.get("LAB_NOW")  # lets the tests pretend it's another day
    return parse_time(fixed) if fixed else datetime.now(timezone.utc)
