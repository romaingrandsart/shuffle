#!/usr/bin/env python3
"""Build the design banks: gradients, art movements, architecture styles, techniques.

    python3 tools/build_design.py        (needs network access)

Writes four banks of the skill, one item per line:

    shuffle/banks/gradients.txt             "Name: #a #b #c", from uiGradients
    shuffle/banks/art-movements.txt         from Wikidata
    shuffle/banks/architecture-styles.txt   from Wikidata
    shuffle/banks/techniques.txt            from Wikidata (art techniques)

Wikidata is a live database, so its three banks can change between two runs:
review the git diff before committing. Only subjects with an article in many
languages are kept (this removes obscure entries); tools/design_exclude.txt
removes the remaining misfits.
This script is a development tool; it is not part of the published skill.
"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "shuffle"
EXCLUDE = ROOT / "tools" / "design_exclude.txt"
USER_AGENT = "shuffle-bank-builder/1.0"

GRADIENTS_COMMIT = "afb018418e92c3fa4048daa88eb6525a78f5486e"  # 2026-03-16
GRADIENTS_URL = f"https://raw.githubusercontent.com/ghosh/uiGradients/{GRADIENTS_COMMIT}"

# bank: (Wikidata class, minimum number of languages that have an article)
WIKIDATA = {
    "art-movements": ("Q968159", 8),
    "architecture-styles": ("Q32880", 8),
    "techniques": ("Q11177771", 5),
}


def download(url, attempts=5):
    """Fetch a text file, waiting and retrying when a server is busy."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == attempts:
                raise SystemExit(f"error: cannot download {url}\n  {error}")
            time.sleep(20 * attempt)


def wikidata_labels(wikidata_class, min_languages):
    """English names of the instances of a class, well known ones only."""
    query = f"""SELECT ?label WHERE {{
      ?item wdt:P31 wd:{wikidata_class} .
      ?item wikibase:sitelinks ?links . FILTER(?links >= {min_languages})
      ?item rdfs:label ?label . FILTER(LANG(?label) = "en")
    }}"""
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": query, "format": "json"})
    rows = json.loads(download(url))["results"]["bindings"]
    return [row["label"]["value"] for row in rows]


def gradients():
    lines = []
    for gradient in json.loads(download(f"{GRADIENTS_URL}/gradients.json")):
        name, colors = gradient["name"].strip(), [c.strip().lower() for c in gradient["colors"]]
        if not name or not all(re.fullmatch(r"#([0-9a-f]{3}){1,2}", c) for c in colors):
            raise SystemExit(f"error: unexpected gradient: {gradient}")
        lines.append(f"{name}: {' '.join(colors)}")
    return lines


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_bank(name, items):
    unique = {item.lower(): item for item in sorted(items)}  # "Minimalism" == "minimalism"
    items = [unique[key] for key in sorted(unique)]
    if not items:
        raise SystemExit(f"error: bank '{name}' would be empty")
    write(SKILL_DIR / "banks" / f"{name}.txt", "\n".join(items) + "\n")
    print(f"{name}: {len(items)}")


def main():
    excluded = {line.strip() for line in EXCLUDE.read_text(encoding="utf-8").splitlines() if line.strip()}
    write_bank("gradients", gradients())
    write(SKILL_DIR / "licenses" / "uiGradients-MIT.txt", download(f"{GRADIENTS_URL}/LICENSE.md"))
    for bank, (wikidata_class, min_languages) in WIKIDATA.items():
        labels = wikidata_labels(wikidata_class, min_languages)
        write_bank(bank, [label for label in labels if label not in excluded])


if __name__ == "__main__":
    main()
