#!/usr/bin/env python3
"""Build the color bank from meodai/color-names.

    python3 tools/build_colors.py

Downloads a pinned version of the source (so the build is reproducible), keeps
the colors the source flags as "good name", and writes:

    random-pick/banks/colors.txt             one "Name #rrggbb" per line
    random-pick/licenses/color-names-MIT.txt the source license

To update the bank: change COMMIT, run again, then update random-pick/SOURCES.md.
This script is a development tool; it is not part of the published skill.
"""

import csv
import io
import re
import urllib.request
from pathlib import Path

COMMIT = "3fbb7b5f5d2a7eaf97b76f2404711281445298d9"  # 2026-12-04
BASE_URL = f"https://raw.githubusercontent.com/meodai/color-names/{COMMIT}"
SKILL_DIR = Path(__file__).resolve().parent.parent / "random-pick"
HEX = re.compile(r"^#[0-9a-f]{6}$")


def download(path):
    with urllib.request.urlopen(f"{BASE_URL}/{path}", timeout=60) as response:
        return response.read().decode("utf-8")


def good_colors(csv_text):
    """'Name #rrggbb' for every row flagged as a good name."""
    lines = []
    for row in csv.DictReader(io.StringIO(csv_text)):
        if row["good name"] != "x":
            continue
        name, code = row["name"].strip(), row["hex"].strip().lower()
        if not name or not HEX.match(code):
            raise ValueError(f"unexpected row in source: {row}")
        lines.append(f"{name} {code}")
    return lines


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(SKILL_DIR.parent)}")


def main():
    colors = good_colors(download("src/colornames.csv"))
    write(SKILL_DIR / "banks" / "colors.txt", "\n".join(colors) + "\n")
    write(SKILL_DIR / "licenses" / "color-names-MIT.txt", download("LICENSE"))
    print(f"{len(colors)} colors")


if __name__ == "__main__":
    main()
