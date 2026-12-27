<p align="center">
  <img src="assets/logo.png" alt="shuffle logo: three playing cards fanned out" width="280">
</p>

# shuffle

**An agent skill that makes AI work less predictable, by drawing creative decisions with real randomness.**

Ask an AI for a portfolio and you tend to get the same fonts, the same colors and the same layout.
Asking it to "be creative" or to "pick at random" does not help much: its random pick is not random.
`shuffle` takes the open decisions out of the model's hands. A small script draws them from large
banks (or from lists found online or written for your case), and the agent then has to make the result work.

It follows the [Agent Skills](https://agentskills.io) format (a `SKILL.md` folder), so it is meant
to work with Claude Code, Codex, Antigravity and other agents that support it.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add <user>/<repo>        # current project
npx skills add <user>/<repo> -g     # all your projects
```

Or copy the `shuffle/` folder into your agent's skills folder, for example `~/.claude/skills/`
for Claude Code or `.agents/skills/` inside a project for several other agents.

You need Python 3.8 or later. No package to install.

## Use

Ask for something original, unpredictable or "not generic", or call the skill by name. In Claude Code:

```text
/shuffle make my portfolio
/shuffle 52-pickup a landing page for a bakery
```

### Levels

| Level | What gets drawn |
|---|---|
| `cut` | the identity: theme, palette, fonts |
| `riffle` (default) | + the structure: layout, navigation, visual style, signature element |
| `52-pickup` | + the details: every creative decision the agent can name |

Technical choices (code, accessibility, your requirements) are never drawn.

### The report

The agent ends its reply with every draw and what it became, for example:

```text
SHUFFLE · riffle
Theme       lighthouse        → the portfolio is a coastline, one beam per project
Palette     Nord (dark)       → bg #2e3440, text #e5e9f0, accent #88c0d0
Title font  Fraunces          → headings only
Layout      map to explore    → projects are places on a pannable map
```

## Banks

| Bank | Items | Content |
|---|---|---|
| `colors` | 5000 | named colors, also sorted by family and by tone |
| `palettes` | 546 | background, text and accent sets, dark or light |
| `gradients` | 382 | named CSS gradients |
| `fonts` | 1270 | Google Fonts, by category |
| `words` | 29903 | English nouns, verbs and adjectives, by category |
| `art-movements` | 304 | visual directions |
| `architecture-styles` | 274 | visual directions |
| `techniques` | 70 | art and craft techniques |

When no bank fits, the agent can draw from a list it finds online (a Wikipedia list, a glossary) and
gives you its URL.

### Your own banks

Ask your agent to "add a shuffle bank with...", or run:

```bash
python3 shuffle/scripts/banks.py add moods --description "Moods I like" --from "calm,electric,foggy"
python3 shuffle/scripts/banks.py remove moods
```

They are stored in `~/.shuffle/banks/` (or `$SHUFFLE_HOME/banks/`), outside the skill, so updating
the skill keeps them.

### The script alone

```bash
python3 shuffle/scripts/pick.py colors:3 fonts/serif "dark,light"
python3 shuffle/scripts/pick.py --list
```

## Report a problem

The banks are built automatically from public data and only partly reviewed by hand, so they have
flaws. **Please [open an issue](https://github.com/<user>/<repo>/issues) if you find:**

- an offensive or inappropriate item that got through the filters;
- an obscure or unusable word;
- an item filed in the wrong category (a "person" among the animals, a title font among body fonts);
- a perfectly good word that was filtered out;
- a color, palette or gradient that is broken or badly sorted;
- the agent not using the skill, redrawing until it likes the result, or ignoring a draw.

Include the bank name and the item, or what you asked the agent and what it did.

Known limits:

- Draws are independent: two projects can get the same item.
- A random result is not a good design by itself; the quality still depends on the agent.
- Some palettes have low text contrast. The agent is told to check and adjust it.
- Word categories come from WordNet, where many words have several meanings.

## Development

```text
shuffle/          the skill: SKILL.md, scripts/, references/, banks/, licenses/, SOURCES.md
tools/            scripts that build the banks, and their hand-made corrections
```

The banks are generated: do not edit them by hand, change the build script or the correction files
and run it again (network access needed, and `git` for fonts and palettes).

```bash
python3 tools/build_colors.py
python3 tools/build_fonts.py
python3 tools/build_palettes.py
python3 tools/build_words.py     # corrections: tools/words_{overrides,blocklist,allowlist}.txt
python3 tools/build_design.py    # corrections: tools/design_exclude.txt
```

## Credits and license

The data in the banks comes from other projects, each under its own license: see
[shuffle/SOURCES.md](shuffle/SOURCES.md). Thanks to their authors.

The code and instructions of this project are under the [MIT license](LICENSE), Copyright (c) 2026
Romain Grandsart. The banks keep the license of their source.
