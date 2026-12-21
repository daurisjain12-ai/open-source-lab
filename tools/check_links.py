"""Check the links between the lab's own Markdown files.

    python3 tools/check_links.py              # every .md file in the lab
    python3 tools/check_links.py README.md    # only these files

For each link to another file in the lab, it checks that the file exists, and
for a link with a #part, that a heading with that anchor exists. Links to other
websites are checked once a week by a separate workflow, not here.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv"}


def strip_code(text: str) -> str:
    """Blank out fenced code blocks and `inline code`, keeping the line numbers."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.strip().startswith(("```", "~~~")):
            fenced = not fenced
            out.append("")
        elif fenced:
            out.append("")
        else:
            out.append(re.sub(r"`[^`]*`", "", line))
    return "\n".join(out)


def slug(heading: str) -> str:
    """The anchor GitHub makes for a heading."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # [text](link) -> text
    text = re.sub(r"[*`]", "", text)  # bold, italics and code marks
    text = text.strip().lower()
    keep = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in " -_" or cat[0] in "LMN":
            keep.append(ch)
    return "".join(keep).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    seen: dict[str, int] = {}
    result = set()
    for line in strip_code(path.read_text(encoding="utf-8")).splitlines():
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        base = slug(m.group(1))
        n = seen.get(base, 0)
        result.add(base if n == 0 else f"{base}-{n}")
        seen[base] = n + 1
    return result


def check_file(path: Path) -> list[str]:
    problems = []
    text = strip_code(path.read_text(encoding="utf-8"))
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in LINK.finditer(line):
            target = m.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                continue  # https:, mailto: and so on
            file_part, _, anchor = target.partition("#")
            dest = path if not file_part else (path.parent / unquote(file_part)).resolve()
            where = f"{path.relative_to(ROOT).as_posix()}:{lineno}"
            try:
                dest.relative_to(ROOT)
            except ValueError:
                problems.append(f"{where}: `{target}` points outside the lab")
                continue
            if not dest.exists():
                problems.append(f"{where}: `{target}`: there is no file "
                                f"`{dest.relative_to(ROOT).as_posix()}`")
            elif anchor and dest.suffix == ".md" and anchor.lower() not in anchors(dest):
                problems.append(f"{where}: `{target}`: `{dest.name}` has no heading "
                                f"with the anchor `#{anchor}`")
    return problems


def markdown_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md")
                  if not SKIP_DIRS & set(p.relative_to(ROOT).parts))


def main(argv: list[str]) -> int:
    files = [Path(a).resolve() for a in argv] if argv else markdown_files()
    problems = []
    for f in files:
        if f.suffix == ".md" and f.exists():
            problems += check_file(f)
    for p in problems:
        print(p)
    print(f"Checked {len(files)} file(s): "
          + ("every link works." if not problems else f"{len(problems)} broken link(s)."))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
