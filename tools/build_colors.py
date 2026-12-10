#!/usr/bin/env python3
"""Build the color bank from meodai/color-names.

    python3 tools/build_colors.py

Downloads a pinned version of the source (so the build is reproducible), keeps
the colors the source flags as "good name", and writes:

    random-pick/banks/colors/family/<family>.txt   blue, brown, gray...
    random-pick/banks/colors/tone/<tone>.txt       dark, muted, vivid, pale
    random-pick/licenses/color-names-MIT.txt       the source license

Lines are "Name #rrggbb". Every color is in exactly one family AND one tone,
both computed from its hex value (see family_of and tone_of).

To update the bank: change COMMIT, run again, then update random-pick/SOURCES.md.
This script is a development tool; it is not part of the published skill.
"""

import collections
import csv
import io
import math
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


def oklch(code):
    """Convert "#rrggbb" to OKLCH: lightness 0-1, chroma (saturation), hue in degrees.

    OKLCH follows human perception much better than RGB or HSL.
    """
    r, g, b = (int(code[i:i + 2], 16) / 255 for i in (1, 3, 5))
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b))
    long = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    medium = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    short = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    lightness = 0.2104542553 * long + 0.7936177850 * medium - 0.0040720468 * short
    a = 1.9779984951 * long - 2.4285922050 * medium + 0.4505937099 * short
    b = 0.0259040371 * long + 0.7827717662 * medium - 0.8086757660 * short
    return lightness, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def family_of(lightness, chroma, hue):
    """Which color it looks like. The order of the tests matters."""
    if lightness < 0.22:
        return "black"
    if lightness > 0.93 and chroma < 0.03:
        return "white"
    if chroma < 0.03:
        return "gray"
    if 25 <= hue < 92 and lightness < 0.68 and chroma < 0.14:
        return "brown"  # a darkened, softened orange
    if 40 <= hue < 100 and chroma < 0.085:
        return "beige"  # a light, washed-out orange or yellow
    if hue < 12 or hue >= 335:
        return "pink"
    if hue < 35:
        return "pink" if lightness > 0.72 else "red"
    for limit, family in ((75, "orange"), (112, "yellow"), (170, "green"), (230, "cyan"), (285, "blue")):
        if hue < limit:
            return family
    return "purple"


def tone_of(lightness, chroma):
    if lightness < 0.42:
        return "dark"
    if chroma >= 0.14:
        return "vivid"
    if lightness > 0.82:
        return "pale"
    return "muted"


def build_banks(lines):
    """{'family/blue': [lines], 'tone/dark': [lines], ...}"""
    banks = collections.defaultdict(list)
    for line in lines:
        lightness, chroma, hue = oklch(line[-7:])
        banks[f"family/{family_of(lightness, chroma, hue)}"].append(line)
        banks[f"tone/{tone_of(lightness, chroma)}"].append(line)
    return banks


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(SKILL_DIR.parent)}")


def main():
    colors = good_colors(download("src/colornames.csv"))
    banks_dir = SKILL_DIR / "banks" / "colors"
    for old in banks_dir.rglob("*.txt"):  # so a removed category leaves no stale file
        old.unlink()
    for name, lines in sorted(build_banks(colors).items()):
        write(banks_dir / f"{name}.txt", "\n".join(lines) + "\n")
    write(SKILL_DIR / "licenses" / "color-names-MIT.txt", download("LICENSE"))
    print(f"{len(colors)} colors")


if __name__ == "__main__":
    main()
