#!/usr/bin/env python3
"""Build the word banks from WordNet, filtered by SCOWL and two blocklists.

    python3 tools/build_words.py        (needs network access)

Writes, one word per line:

    random-pick/banks/words/nouns/<category>.txt
    random-pick/banks/words/verbs/<category>.txt
    random-pick/banks/words/adjectives/{descriptive,relational}.txt

Which words are kept
  - single lowercase words of 3 letters or more (no proper nouns, no phrases);
  - reasonably common ones: SCOWL level <= MAX_LEVEL;
  - not offensive or sensitive: see blocked_words().
    The public list is too broad ("boy", "queen"...): tools/words_allowlist.txt
    puts such words back.

Each word goes into ONE category per part of speech, chosen by category_of().
Nouns that rule gets wrong are corrected by hand in tools/words_overrides.txt.
To update: change a pinned source and its hash, run again, update SOURCES.md.
This script is a development tool; it is not part of the published skill.
"""

import collections
import hashlib
import io
import re
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "random-pick"
BANKS_DIR = SKILL_DIR / "banks" / "words"
EXTRA_BLOCKLIST = ROOT / "tools" / "words_blocklist.txt"
ALLOWLIST = ROOT / "tools" / "words_allowlist.txt"
OVERRIDES = ROOT / "tools" / "words_overrides.txt"

# (url, sha256): the build stops if a download is not exactly the expected file.
WORDNET = ("https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz",
           "658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8")
SCOWL = ("https://downloads.sourceforge.net/project/wordlist/SCOWL/2020.12.07/scowl-2020.12.07.tar.gz",
         "5587667caa20c4891390c2d42dbb4d5c4c3f41bee77af1457ece3ba23fb859cc")
BAD_WORDS = ("https://raw.githubusercontent.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words/"
             "5faf2ba42d7b1c0977169ec3611df25a3c08eb13/en",
             "af851ecef1d5f212caba17339b12ac39cc2fef7d78c74876f67237644fcee8bd")

DROP = "-"  # override value: leave this noun out
MAX_LEVEL = 50  # SCOWL commonness: lower is more common; 50 keeps everyday words

# WordNet "lexicographer file" numbers -> bank names. 3 (noun.Tops: "entity",
# "thing"...) is left out on purpose: too abstract to inspire anything.
NOUNS = {
    4: "act", 5: "animal", 6: "man-made", 7: "attribute", 8: "body", 9: "cognition",
    10: "communication", 11: "event", 12: "feeling", 13: "food", 14: "group",
    15: "location", 16: "motive", 17: "natural-object", 18: "person", 19: "phenomenon",
    20: "plant", 21: "possession", 22: "process", 23: "quantity", 24: "relation",
    25: "shape", 26: "state", 27: "substance", 28: "time",
}
VERBS = {
    29: "body", 30: "change", 31: "cognition", 32: "communication", 33: "competition",
    34: "consumption", 35: "contact", 36: "creation", 37: "emotion", 38: "motion",
    39: "perception", 40: "possession", 41: "social", 42: "stative", 43: "weather",
}
ADJECTIVES = {0: "descriptive", 1: "relational", 44: "descriptive"}

# When usage counts cannot decide, the most concrete category wins.
PRIORITY = [
    "animal", "plant", "man-made", "food", "substance", "natural-object", "phenomenon",
    "location", "body", "person", "feeling", "event", "time", "shape", "group", "act",
    "communication", "cognition", "attribute", "state", "process", "quantity",
    "possession", "relation", "motive",
]

# One sense of one word: its category, how often it was seen in WordNet's
# annotated corpus, its rank among the word's senses, and whether the word is
# the main name of that meaning (first of the synonym set).
Sense = collections.namedtuple("Sense", "category count rank is_headword")


# --- Downloading -------------------------------------------------------------

def download(source):
    url, expected = source
    request = urllib.request.Request(url, headers={"User-Agent": "build-words/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response:
        data = response.read()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise SystemExit(f"error: unexpected content for {url}\n  sha256 {actual}")
    return data


def archive_files(data):
    """Read a .tar.gz in memory: {member name: text}. Nothing is extracted to disk."""
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        return {m.name: tar.extractfile(m).read().decode("latin-1") for m in tar if m.isfile()}


def member(files, suffix):
    return next(text for name, text in files.items() if name.endswith(suffix))


# --- Filters -----------------------------------------------------------------

def common_words(scowl):
    """Words (not proper nouns) of SCOWL level <= MAX_LEVEL, American spelling."""
    words = set()
    for name, text in scowl.items():
        match = re.search(r"/final/(?:english|american)-words\.(\d+)$", name)
        if match and int(match.group(1)) <= MAX_LEVEL:
            words.update(text.split())
    return words


def synsets(data_file):
    """Yield (offset, words, pointers) for each meaning of a WordNet data file."""
    for line in data_file.splitlines():
        if line.startswith("  "):  # license header
            continue
        parts = line.split("|")[0].split()
        count = int(parts[3], 16)
        words = [re.sub(r"\(\w+\)$", "", parts[4 + 2 * i]) for i in range(count)]
        start = 4 + 2 * count
        pointers = [(parts[start + 1 + 4 * i], parts[start + 2 + 4 * i], parts[start + 3 + 4 * i])
                    for i in range(int(parts[start]))]
        yield parts[0], words, pointers


def blocked_words(wordnet, bad_words):
    """Offensive or sensitive words, removed from every bank.

    A public bad-word list and the words WordNet itself labels as slur, obscenity
    or disparagement, minus tools/words_allowlist.txt, plus our own
    tools/words_blocklist.txt (which always wins).
    """
    labels = {"disparagement", "ethnic_slur", "obscenity"}
    nouns = {offset: words for offset, words, _ in synsets(member(wordnet, "data.noun"))}
    blocked = {line.strip().lower() for line in bad_words.splitlines() if line.strip()}
    for pos in ("noun", "verb", "adj", "adv"):
        for _, words, pointers in synsets(member(wordnet, f"data.{pos}")):
            for symbol, target, target_pos in pointers:
                if symbol == ";u" and target_pos == "n" and labels & set(nouns[target]):
                    blocked.update(word.lower() for word in words)
    blocked -= set(ALLOWLIST.read_text(encoding="utf-8").split())
    return blocked | set(EXTRA_BLOCKLIST.read_text(encoding="utf-8").split())


# --- Choosing a category ------------------------------------------------------

def read_senses(wordnet, pos, categories):
    """{word: [Sense, ...]} for one part of speech ('noun', 'verb' or 'adj')."""
    synset_words = {offset: words for offset, words, _ in synsets(member(wordnet, f"data.{pos}"))}
    sense_types = {"noun": "1", "verb": "2", "adj": "35"}[pos]
    senses = collections.defaultdict(list)
    for line in member(wordnet, "index.sense").splitlines():
        key, offset, rank, count = line.split()
        word, rest = key.split("%")
        sense_type, category_number = rest.split(":")[:2]
        # Matching the lowercase word against the data file drops proper-noun senses.
        if sense_type not in sense_types or word not in synset_words[offset]:
            continue
        category = categories.get(int(category_number))
        if category:
            senses[word].append(
                Sense(category, int(count), int(rank), synset_words[offset][0] == word))
    return senses


def category_of(senses):
    """The single category of a word, from all of its senses.

    1. If WordNet counted usage, take the most used category.
    2. Otherwise prefer the meanings the word primarily names, then the most
       concrete category (PRIORITY).
    """
    uses = collections.Counter()
    for s in senses:
        uses[s.category] += s.count
    if sum(uses.values()):
        best = max(uses.values())
        tied = {category for category, n in uses.items() if n == best}
        return min((s for s in senses if s.category in tied), key=lambda s: s.rank).category

    candidates = [s for s in senses if s.is_headword] or senses
    return min(candidates, key=lambda s: (_priority(s.category), s.rank)).category


def _priority(category):
    return PRIORITY.index(category) if category in PRIORITY else len(PRIORITY)


def read_overrides():
    """{word: category} from lines such as "tiger animal" ("-" drops the noun)."""
    return dict(line.split() for line in OVERRIDES.read_text(encoding="utf-8").splitlines() if line.strip())


def build_banks(wordnet, allowed):
    """{'nouns/animal': [words], ...}"""
    overrides = read_overrides()
    banks = collections.defaultdict(list)
    errors = []
    for pos, folder, categories in (("noun", "nouns", NOUNS), ("verb", "verbs", VERBS),
                                    ("adj", "adjectives", ADJECTIVES)):
        for word, senses in read_senses(wordnet, pos, categories).items():
            if not (len(word) >= 3 and word.isalpha() and word in allowed):
                continue
            category = category_of(senses)
            if pos == "noun" and word in overrides:
                category = overrides[word]
                known = sorted({s.category for s in senses})
                if category == DROP:
                    continue
                if category not in known:
                    errors.append(f"'{word} {category}': WordNet only knows {', '.join(known)}")
            banks[f"{folder}/{category}"].append(word)
    if errors:
        raise SystemExit("error: bad overrides\n  " + "\n  ".join(errors))
    return {name: sorted(words) for name, words in banks.items()}


# --- Writing -----------------------------------------------------------------

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    wordnet = archive_files(download(WORDNET))
    scowl = archive_files(download(SCOWL))
    bad_words = download(BAD_WORDS).decode("utf-8")

    allowed = common_words(scowl) - blocked_words(wordnet, bad_words)
    banks = build_banks(wordnet, allowed)

    for old in BANKS_DIR.rglob("*.txt"):  # so a removed category leaves no stale file
        old.unlink()
    for name, words in sorted(banks.items()):
        write(BANKS_DIR / f"{name}.txt", "\n".join(words) + "\n")
        print(f"words/{name}: {len(words)}")

    license_lines = [line[2:] for line in member(wordnet, "data.noun").splitlines()
                     if line.startswith("  ")]
    license_text = "\n".join(re.sub(r"^\d+ ?", "", line).rstrip() for line in license_lines)
    write(SKILL_DIR / "licenses" / "WordNet.txt", license_text.strip() + "\n")
    write(SKILL_DIR / "licenses" / "SCOWL.txt", member(scowl, "/Copyright"))
    print(f"total: {sum(map(len, banks.values()))}")


if __name__ == "__main__":
    main()
