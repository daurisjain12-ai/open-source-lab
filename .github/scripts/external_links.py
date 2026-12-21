"""Weekly check of every link to another website in the lab's Markdown files.

If any link is broken, it opens one issue (or updates the one that is already
open) with the list, so that a student can pick it up. When everything works
again, it closes that issue.

A link counts as broken only when the site says the page doesn't exist (404 or
410) or the site can't be reached at all. Answers like 403 or 429 often mean
"no robots, please", so those are listed separately as "couldn't check".
"""
from __future__ import annotations

import re
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path

import ghapi

ROOT = Path(__file__).resolve().parents[2]
URL = re.compile(r"https?://[^\s)<>\]`\"']+")
MARK = "<!-- weekly-link-check -->"
TITLE = "Broken links found by the weekly link check"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv"}


def links() -> dict[str, list[str]]:
    """Each external URL, with the places it appears."""
    found: dict[str, list[str]] = {}
    for path in sorted(ROOT.rglob("*.md")):
        rel = path.relative_to(ROOT)
        if SKIP_DIRS & set(rel.parts):
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for url in URL.findall(line):
                url = url.rstrip(".,;:!?*_")
                if not re.match(r"https?://[^/\s]+\.[^/\s]+", url):
                    continue  # "https://" on its own, in a sentence about links
                if "<" in url or "example.com" in url or "localhost" in url:
                    continue  # placeholders such as https://github.com/<you>/...
                found.setdefault(url, []).append(f"{rel.as_posix()}:{lineno}")
    return found


def status(url: str) -> tuple[str, str]:
    """('ok' | 'broken' | 'unknown', detail)."""
    headers = {"User-Agent": "Mozilla/5.0 (open-source-lab link check)"}
    last = ""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url.split("#")[0], method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return "ok", str(resp.status)
        except urllib.error.HTTPError as e:
            last = str(e.code)
            if e.code in (404, 410) and method == "GET":
                return "broken", last
            continue  # some sites refuse HEAD; try GET before deciding
        except (urllib.error.URLError, socket.timeout, ConnectionError) as e:
            reason = getattr(e, "reason", e)
            last = str(reason)
            if isinstance(reason, socket.gaierror):
                return "broken", f"the site's name doesn't resolve ({reason})"
    return "unknown", last


def report(results: dict[str, tuple[str, str]], where: dict[str, list[str]]) -> str:
    broken = [u for u, (s, _) in results.items() if s == "broken"]
    unknown = [u for u, (s, _) in results.items() if s == "unknown"]
    lines = [MARK, "The weekly link check found links that don't work any more.", ""]
    lines += ["| Link | Answer | Where |", "| --- | --- | --- |"]
    for u in broken:
        lines.append(f"| {u} | {results[u][1]} | {', '.join(where[u])} |")
    if unknown:
        lines += ["", "These sites didn't answer clearly, so check them by hand:", ""]
        lines += [f"- {u} ({results[u][1]}), in {', '.join(where[u])}" for u in unknown]
    lines += ["", "To fix one: find the page's new address, or a page that says the same "
              "thing, and change the link. If you claim this issue, say in a comment "
              "which links you are fixing."]
    return "\n".join(lines)


def main() -> int:
    where = links()
    results = {u: status(u) for u in where}
    for u, (s, d) in results.items():
        print(f"{s:8} {d:>6}  {u}")
    broken = [u for u, (s, _) in results.items() if s == "broken"]
    existing = [i for i in ghapi.paginate(ghapi.repo_path("/issues"), {"state": "open"})
                if MARK in (i.get("body") or "") and "pull_request" not in i]
    if broken:
        body = report(results, where)
        if existing:
            ghapi.request("PATCH", ghapi.repo_path(f"/issues/{existing[0]['number']}"),
                          {"body": body})
        else:
            ghapi.request("POST", ghapi.repo_path("/issues"),
                          {"title": TITLE, "body": body,
                           "labels": ["documentation", "needs triage", "area: docs"]})
    elif existing:
        n = existing[0]["number"]
        ghapi.comment(n, "This week every link works again, so I'm closing this issue.")
        ghapi.request("PATCH", ghapi.repo_path(f"/issues/{n}"),
                      {"state": "closed", "state_reason": "completed"})
    print(f"{len(results)} links, {len(broken)} broken.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
