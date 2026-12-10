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
  - a bank, if it is a valid bank name such as "colors" or "colors/warm"
    (read from banks/<name>.txt). A folder of banks is a bank too: "words" or
    "words/nouns" draws from all the banks inside it, each item counted once
  - otherwise a path to a text file (write "./list.txt" for the current folder)

A trailing ":digits" is always read as the count, so write the count explicitly
when the last item itself ends that way ("16:9,4:3":1).

Text files are one item per line. Blank lines are ignored and duplicate lines
are merged. Inline items cannot contain commas: use a file for those.

Output (stdout, JSON), one key per source, named exactly as it was written:
    {"draws": {"colors": ["...", "...", "..."], "fonts": ["..."]}}
Errors go to stderr as "error: ..." with exit code 2.
"""

import argparse
import json
import re
import secrets
import sys
from pathlib import Path

# Banks live next to the scripts folder: <skill>/banks/<name>.txt
BANKS_DIR = Path(__file__).resolve().parent.parent / "banks"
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
    path = BANKS_DIR / f"{name}.txt"
    if path.is_file():
        return read_items(path)
    folder = BANKS_DIR / name
    if folder.is_dir():
        return read_folder(folder)
    raise PickError(f"unknown bank '{name}' (run with --list to see the banks)")


def read_folder(folder):
    """The unique items of every bank in a folder and its subfolders."""
    items = (item for path in sorted(folder.rglob("*.txt")) for item in read_items(path))
    return list(dict.fromkeys(items))


def list_banks():
    """Map each bank name, folders included, to its number of items."""
    banks = {}
    for path in BANKS_DIR.rglob("*"):
        name = path.relative_to(BANKS_DIR).with_suffix("").as_posix()
        if path.is_dir():
            banks[name] = len(read_folder(path))
        elif path.suffix == ".txt":
            banks[name] = len(read_items(path))
    return dict(sorted(banks.items()))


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
        return {"banks": list_banks()}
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
