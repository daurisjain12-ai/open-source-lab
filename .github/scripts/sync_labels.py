"""Create or update every label in .github/labels.toml. Never deletes a label."""
from __future__ import annotations

import sys
import tomllib
import urllib.parse
from pathlib import Path

import ghapi

LABELS_FILE = Path(__file__).resolve().parents[1] / "labels.toml"


def main() -> int:
    wanted = tomllib.loads(LABELS_FILE.read_text(encoding="utf-8"))["label"]
    existing = {l["name"].lower(): l for l in ghapi.paginate(ghapi.repo_path("/labels"))}
    for label in wanted:
        data = {"name": label["name"], "color": label["color"],
                "description": label["description"]}
        old = existing.get(label["name"].lower())
        if old is None:
            ghapi.request("POST", ghapi.repo_path("/labels"), data)
            print(f"created  {label['name']}")
        elif (old["name"], old["color"].lower(), old.get("description") or "") != (
                label["name"], label["color"].lower(), label["description"]):
            data["new_name"] = data.pop("name")
            path = ghapi.repo_path("/labels/" + urllib.parse.quote(old["name"]))
            ghapi.request("PATCH", path, data)
            print(f"updated  {label['name']}")
        else:
            print(f"ok       {label['name']}")
    extra = sorted(set(existing) - {l["name"].lower() for l in wanted})
    if extra:
        print("Labels on GitHub that aren't in labels.toml (left alone):", ", ".join(extra))
    return 0


if __name__ == "__main__":
    sys.exit(main())
