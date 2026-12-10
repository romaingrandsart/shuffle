#!/usr/bin/env python3
"""Add or remove the user's own banks. Prints JSON.

    banks.py add moods --description "Moods I like" --from "calm,electric,foggy"
    banks.py add games/mine --description "My game ideas" --file ideas.txt
    banks.py remove moods

User banks are stored in ~/.shuffle/banks/ (set SHUFFLE_HOME to move it), as
<name>.txt (one item per line) and <name>.md (the description). They are never
stored inside the skill, and built-in banks cannot be changed from here.
Draw from them, or list them, with pick.py.

Errors go to stderr as "error: ..." with exit code 2.
"""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
from pick import BANK_NAME, BANKS_DIR, USER_BANKS_DIR, PickError, read_items  # noqa: E402


def check_name(name):
    if not BANK_NAME.match(name):
        raise PickError(f"invalid bank name '{name}' (use lowercase letters, digits, - _ and /)")


def is_builtin(name):
    return (BANKS_DIR / f"{name}.txt").is_file() or (BANKS_DIR / name).is_dir()


def add(name, description, items):
    check_name(name)
    description = " ".join(description.split())
    items = list(dict.fromkeys(item.strip() for item in items if item.strip()))
    if is_builtin(name):
        raise PickError(f"'{name}' is a built-in bank: choose another name")
    parts = name.split("/")
    for i in range(1, len(parts)):  # "palettes/dark/x" would silently extend palettes/dark
        parent = "/".join(parts[:i])
        if (BANKS_DIR / f"{parent}.txt").is_file():
            raise PickError(f"'{parent}' is a built-in bank, not a folder: choose another name")
    path = USER_BANKS_DIR / f"{name}.txt"
    if path.exists() or (USER_BANKS_DIR / name).is_dir():
        raise PickError(f"'{name}' already exists: remove it first, or edit {path}")
    if not description:
        raise PickError("the description cannot be empty")
    if not items:
        raise PickError("a bank needs at least one item")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(items) + "\n", encoding="utf-8", newline="\n")
    path.with_suffix(".md").write_text(description + "\n", encoding="utf-8", newline="\n")
    return {"added": name, "items": len(items), "path": str(path)}


def remove(name):
    check_name(name)
    path = USER_BANKS_DIR / f"{name}.txt"
    if not path.is_file():
        if is_builtin(name):
            raise PickError(f"'{name}' is a built-in bank: it cannot be removed")
        raise PickError(f"no user bank named '{name}'")
    path.unlink()
    path.with_suffix(".md").unlink(missing_ok=True)
    folder = path.parent
    while folder != USER_BANKS_DIR and not any(folder.iterdir()):  # drop empty folders
        folder.rmdir()
        folder = folder.parent
    return {"removed": name}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add", help="create a user bank")
    adding.add_argument("name")
    adding.add_argument("--description", required=True, help="one line: what the bank is for")
    source = adding.add_mutually_exclusive_group(required=True)
    source.add_argument("--from", dest="inline", metavar="A,B,C", help="comma-separated items")
    source.add_argument("--file", type=Path, help="text file with one item per line")
    removing = commands.add_parser("remove", help="delete a user bank")
    removing.add_argument("name")
    return parser


def main():
    args = build_parser().parse_args()
    try:
        if args.command == "add":
            items = read_items(args.file) if args.file else args.inline.split(",")
            result = add(args.name, args.description, items)
        else:
            result = remove(args.name)
    except (PickError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
