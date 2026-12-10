#!/usr/bin/env python3
"""Draw random items from word banks, text files or an inline list. Prints JSON.

Why this exists: a language model cannot pick at random (it always drifts to
the same favourites), so the draw is done here, outside the model.

    pick.py colors:3 fonts               3 items from banks/colors.txt, 1 from banks/fonts.txt
    pick.py words:3                      3 words from every bank of the banks/words folder
    pick.py ./my_list.txt:2              2 items from any text file
    pick.py "red,green,blue":2           2 items from an inline comma-separated list
    pick.py --list                       show the available banks

Each source is SOURCE[:N]: N items are drawn from it (default 1), all distinct.
SOURCE is one of:
  - an inline list, if it contains a comma: "red,green,blue"
  - a bank, if it is a valid bank name such as "colors" or "fonts/serif"
    (read from banks/<name>.txt). A folder of banks is a bank too: "words" or
    "words/nouns" draws from all the banks inside it, each item counted once
  - otherwise a path to a text file (write "./list.txt" for the current folder)

A trailing ":digits" is always read as the count, so write the count explicitly
when the last item itself ends that way ("16:9,4:3":1).

Banks come from two places, merged: the skill's own banks/ folder, and the
user's ~/.shuffle/banks/ (set SHUFFLE_HOME to move it), managed with banks.py.

Text files are one item per line. Blank lines are ignored and duplicate lines
are merged. Inline items cannot contain commas: use a file for those.

Output (stdout, JSON), one key per source, named exactly as it was written:
    {"draws": {"colors": ["...", "...", "..."], "fonts": ["..."]}}
Errors go to stderr as "error: ..." with exit code 2.
"""

import argparse
import json
import os
import re
import secrets
import sys
from pathlib import Path

# Built-in banks live next to the scripts folder: <skill>/banks/<name>.txt
BANKS_DIR = Path(__file__).resolve().parent.parent / "banks"
# The user's banks live outside the skill, so that updating it never erases them.
USER_BANKS_DIR = Path(os.environ.get("SHUFFLE_HOME") or Path.home() / ".shuffle") / "banks"
# Bank names are lowercase words, optionally nested: "colors" or "colors/warm".
BANK_NAME = re.compile(r"^[a-z0-9_-]+(/[a-z0-9_-]+)*$")


class PickError(Exception):
    """A user-facing error: bad input, missing bank, not enough items."""


# --- Reading items ----------------------------------------------------------

def read_items(path):
    """Read a text file into a list of unique items, in file order."""
    try:
        text = path.read_text(encoding="utf-8-sig")  # also accepts files saved with a BOM
    except OSError as exc:
        raise PickError(f"cannot read {path}: {exc.strerror}")
    lines = (line.strip() for line in text.splitlines())
    items = [line for line in lines if line]
    return list(dict.fromkeys(items))  # removes duplicates, keeps order


def load_source(name):
    """Return the items of a source: an inline list, a bank name or a file path."""
    if "," in name:
        items = (item.strip() for item in name.split(","))
        return list(dict.fromkeys(item for item in items if item))
    if not BANK_NAME.match(name):
        return read_items(Path(name).expanduser())
    items = load_bank(name)
    if items is None:
        raise PickError(f"unknown bank '{name}' (run with --list to see the banks)")
    return items


def load_bank(name):
    """Unique items of everything found under a bank name, or None if nothing.

    A name matches a bank file (<name>.txt) and/or a folder of banks, in both
    the built-in and the user's banks.
    """
    paths = []
    for root in (BANKS_DIR, USER_BANKS_DIR):
        if (root / f"{name}.txt").is_file():
            paths.append(root / f"{name}.txt")
        if (root / name).is_dir():
            paths.extend(sorted((root / name).rglob("*.txt")))
    if not paths:
        return None
    return list(dict.fromkeys(item for path in paths for item in read_items(path)))


def bank_names(root):
    """Names of the banks and bank folders found under one root."""
    names = set()
    for path in root.rglob("*") if root.is_dir() else ():
        name = path.relative_to(root).with_suffix("").as_posix()
        if (path.is_dir() or path.suffix == ".txt") and BANK_NAME.match(name):
            names.add(name)
    return names


def description_of(name):
    """The one-line description of a user bank ('' if it has none)."""
    path = USER_BANKS_DIR / f"{name}.md"
    lines = path.read_text(encoding="utf-8-sig").strip().splitlines() if path.is_file() else []
    return lines[0] if lines else ""


def list_banks():
    """All banks with their size, plus the user's banks with their description."""
    names = sorted(bank_names(BANKS_DIR) | bank_names(USER_BANKS_DIR))
    banks = {name: len(load_bank(name)) for name in names}
    user_banks = {name: description_of(name) for name in sorted(bank_names(USER_BANKS_DIR))
                  if (USER_BANKS_DIR / f"{name}.txt").is_file()}
    return {"banks": banks, "user_banks": user_banks, "user_banks_folder": str(USER_BANKS_DIR)}


# --- Drawing ----------------------------------------------------------------

def split_count(spec):
    """'colors:3' -> ('colors', 3); 'colors' -> ('colors', 1).

    Only a trailing ':<digits>' counts as a number, so a path such as
    'C:\\lists\\x.txt' is left alone.
    """
    name, sep, count = spec.rpartition(":")
    if sep and count.isdigit():
        if int(count) < 1:
            raise PickError(f"invalid count in '{spec}' (N must be at least 1)")
        return name, int(count)
    return spec, 1


def draw(pool, n, label):
    """Pick n distinct items from pool, using the operating system's randomness."""
    if not pool:
        raise PickError(f"'{label}' has no items")
    if n > len(pool):
        raise PickError(f"'{label}' has only {len(pool)} items, cannot draw {n}")
    return secrets.SystemRandom().sample(pool, n)


# --- Command line -----------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog='Output is JSON: {"draws": {source: [items]}}.',
    )
    parser.add_argument("sources", nargs="*", metavar="SOURCE[:N]",
                        help="a bank, a text file or an inline 'a,b,c' list, optionally followed by :N items to draw (default 1)")
    parser.add_argument("--list", action="store_true", help="list the available banks and exit")
    return parser


def run(args):
    if args.list:
        return list_banks()
    if not args.sources:
        raise PickError("nothing to draw from: give a bank, a file or an inline list (or use --list)")

    draws = {}

    for spec in args.sources:
        name, n = split_count(spec)
        if name in draws:
            raise PickError(f"'{name}' requested twice; ask for one larger draw instead")
        draws[name] = draw(load_source(name), n, name)

    return {"draws": draws}


def main():
    args = build_parser().parse_args()
    try:
        result = run(args)
    except PickError as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
