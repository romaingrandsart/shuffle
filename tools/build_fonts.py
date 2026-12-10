#!/usr/bin/env python3
"""Build the font banks from the google/fonts repository.

    python3 tools/build_fonts.py        (needs git and network access)

Fetches only the METADATA.pb files of a pinned commit, keeps the families
meant for the Latin alphabet, drops utility and overused fonts, and writes one
bank per Google Fonts category, one family name per line:

    random-pick/banks/fonts/{display,handwriting,monospace,sans-serif,serif}.txt

A family with two categories appears in both banks. Serif and sans-serif banks
are meant for body text: titling variants (small caps, "Display"...) go to the
display bank instead.
To update the banks: change COMMIT, run again, then update random-pick/SOURCES.md.
This script is a development tool; it is not part of the published skill.
"""

import re
import subprocess
import tempfile
from pathlib import Path

REPO = "https://github.com/google/fonts.git"
COMMIT = "1179807583d55291a13604e30b6affd988d08bb4"  # 2026-12-07
BANKS_DIR = Path(__file__).resolve().parent.parent / "random-pick" / "banks" / "fonts"
CATEGORIES = {
    "DISPLAY": "display",
    "HANDWRITING": "handwriting",
    "MONOSPACE": "monospace",
    "SANS_SERIF": "sans-serif",
    "SERIF": "serif",
}
# Fonts that are not for writing text: barcodes, placeholders, symbols, guides.
UTILITY = re.compile(r"^(Libre Barcode|Redacted|Flow |jsMath|Linefont|Wavefont)|\b(Symbols|Math|Guides)\b")
# Names of titling variants, unfit for body text even when serif or sans-serif.
TITLING = re.compile(r"\b(SC|Unicase|Display|Inline|Shadow)\b")
BODY_CATEGORIES = {"SERIF", "SANS_SERIF"}
# The usual defaults of AI-generated designs: the very thing this skill avoids.
OVERUSED = {
    "Inter", "Lato", "Montserrat", "Open Sans", "Playfair Display",
    "Poppins", "Roboto", "Space Grotesk",
}


def fetch_metadata(directory):
    """Check out only */*/METADATA.pb of the pinned commit into directory."""
    def git(*args):
        subprocess.run(["git", "-C", directory, *args], check=True)

    git("init", "--quiet")
    git("remote", "add", "origin", REPO)
    git("sparse-checkout", "set", "--no-cone", "/*/*/METADATA.pb")
    git("fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", COMMIT)
    git("checkout", "--quiet", "FETCH_HEAD")
    return sorted(Path(directory).glob("*/*/METADATA.pb"))


def fields(text, key):
    """Values of a top-level 'key: "value"' line (indented ones are ignored)."""
    return re.findall(rf'^{key}: "(.*)"', text, re.MULTILINE)


def build_banks(metadata_files):
    banks = {bank: set() for bank in CATEGORIES.values()}
    for path in metadata_files:
        text = path.read_text(encoding="utf-8")
        name = fields(text, "name")[0]
        latin = "latin" in fields(text, "subsets")
        other_script = any(script != "Latn" for script in fields(text, "primary_script"))
        if not latin or other_script or UTILITY.search(name) or name in OVERUSED:
            continue
        for category in fields(text, "category"):
            if category in BODY_CATEGORIES and TITLING.search(name):
                category = "DISPLAY"
            banks[CATEGORIES[category]].add(name)  # KeyError = new category to handle
    return banks


def main():
    with tempfile.TemporaryDirectory() as directory:
        banks = build_banks(fetch_metadata(directory))

    BANKS_DIR.mkdir(parents=True, exist_ok=True)
    for bank, names in sorted(banks.items()):
        if not names:
            raise SystemExit(f"error: bank '{bank}' is empty, nothing was expected to be")
        path = BANKS_DIR / f"{bank}.txt"
        path.write_text("\n".join(sorted(names)) + "\n", encoding="utf-8", newline="\n")
        print(f"fonts/{bank}: {len(names)}")


if __name__ == "__main__":
    main()
