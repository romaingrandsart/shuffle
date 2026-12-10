#!/usr/bin/env python3
"""Build the palette banks from tinted-theming/schemes.

    python3 tools/build_palettes.py        (needs git and network access)

Reads the base16 and base24 schemes of a pinned commit and writes one palette
per line to random-pick/banks/palettes/{dark,light}.txt:

    Nord (dark): bg #2e3440, text #e5e9f0, accents #bf616a #d08770 ...

A palette available in both formats is kept once (base16).
To update: change COMMIT, run again, then update random-pick/SOURCES.md.
This script is a development tool; it is not part of the published skill.
"""

import re
import subprocess
import tempfile
from pathlib import Path

REPO = "https://github.com/tinted-theming/schemes.git"
COMMIT = "6f92e2d42f1ecff784a7a7b2e1dc9da00a97b8b6"  # 2026-11-30
SKILL_DIR = Path(__file__).resolve().parent.parent / "random-pick"
SYSTEMS = ("base16", "base24")  # in order of preference
# Roles defined by the base16 format: 00 background, 05 text, 08-0F accents.
BACKGROUND, TEXT = "00", "05"
ACCENTS = ("08", "09", "0A", "0B", "0C", "0D", "0E", "0F")


def fetch(directory):
    def git(*args):
        subprocess.run(["git", "-C", directory, *args], check=True)

    git("init", "--quiet")
    git("remote", "add", "origin", REPO)
    git("fetch", "--quiet", "--depth", "1", "origin", COMMIT)
    git("checkout", "--quiet", "FETCH_HEAD")


def parse(path):
    """Return (name, variant, colors by role number) of one scheme file."""
    text = path.read_text(encoding="utf-8")
    name = re.search(r'^name:\s*"?(.*?)"?\s*$', text, re.MULTILINE)
    variant = re.search(r'^variant:\s*"?(dark|light)\b', text, re.MULTILINE)
    colors = {role.upper(): f"#{value.lower()}" for role, value in
              re.findall(r'^\s*base([0-9A-Fa-f]{2}):\s*["\']?#?([0-9A-Fa-f]{6})', text, re.MULTILINE)}
    if not name or not variant or any(role not in colors for role in (BACKGROUND, TEXT, *ACCENTS)):
        raise SystemExit(f"error: unexpected format in {path.name}")
    return name.group(1), variant.group(1), colors


def build_banks(root):
    banks = {"dark": [], "light": []}
    seen_slugs, seen_colors = set(), set()
    for system in SYSTEMS:
        for path in sorted((root / system).glob("*.yaml")):
            name, variant, colors = parse(path)
            accents = " ".join(dict.fromkeys(colors[role] for role in ACCENTS))
            signature = (colors[BACKGROUND], colors[TEXT], accents)
            if path.stem in seen_slugs or signature in seen_colors:
                continue
            seen_slugs.add(path.stem)
            seen_colors.add(signature)
            banks[variant].append(
                f"{name} ({variant}): bg {colors[BACKGROUND]}, text {colors[TEXT]}, accents {accents}")
    return banks


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    with tempfile.TemporaryDirectory() as directory:
        fetch(directory)
        root = Path(directory)
        banks = build_banks(root)
        license_text = (root / "LICENSE").read_text(encoding="utf-8")

    for variant, lines in banks.items():
        write(SKILL_DIR / "banks" / "palettes" / f"{variant}.txt", "\n".join(sorted(lines)) + "\n")
        print(f"palettes/{variant}: {len(lines)}")
    write(SKILL_DIR / "licenses" / "tinted-theming-MIT.txt", license_text)


if __name__ == "__main__":
    main()
