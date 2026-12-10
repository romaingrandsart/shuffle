---
name: shuffle
description: Make creative work less predictable by taking open decisions out of your hands and drawing them with real randomness (colors, palettes, fonts, words, or your own list of options). Use when the user says "shuffle", asks for something original, unique, surprising, random or "not generic / not AI-looking", or asks to decide design or creative choices at random. Also use when the user wants to add or remove their own shuffle banks. Do not use when the user has already specified those choices.
argument-hint: "[cut|riffle|52-pickup]"
license: MIT
---

# Shuffle

Left to yourself you converge: the same fonts, the same palette, the same layout, the same game. Choosing "randomly" in your head does not help, because that choice is not random either. This skill draws with the operating system's randomness. Your job is to **decide what to draw, accept what comes out, and make it work**.

## Level

How much to draw. Take it from the argument given with the skill, or from the user's words; without one, use `riffle`. Levels add up: each includes the ones before.

| Level | Draw | Website | Game |
|---|---|---|---|
| `cut` | the identity | theme, palette, fonts | theme, visual mood |
| `riffle` (default) | + the structure | layout, navigation, visual style, signature element | mechanic, point of view, constraint, tone |
| `52-pickup` | + the details | shapes, density, animation, copy voice, imagery, section order | controls, win condition, interface, sound, names |

For other kinds of work (story, naming, slides...), follow the same logic: identity, then structure, then details.

At `52-pickup`, draw **every creative decision you can name**, not only those in the table. When a choice depends on an earlier one (the animation style depends on the layout), draw in several calls. With that many draws, find the one idea that ties them together before building.

No level draws technical choices: code architecture, accessibility, correctness and the user's requirements are never random.

The level applies to the whole task. When the user asks for changes, keep the earlier draws and draw only for what is new.

## Workflow

1. **Separate fixed from open.** Fixed: what the user asked for, the project's existing design system, accessibility, facts. Never draw those. Open: every choice you would otherwise make by habit (theme, structure, palette, fonts, tone, mechanics...). Write the open list down.
2. **Choose a source for each open decision**: a bank, or a list you write yourself. Run `--list` once first: the user may have added banks of their own (`user_banks`, with their descriptions). Use them where they fit.
3. **Draw everything the level covers**, in one call when possible, asking for exactly the number you will use.
4. **Apply the results**, then end your reply with the shuffle report (below).

## Drawing

Run the script that sits next to this file (use `python` or `py` if `python3` does not exist):

```bash
python3 <this skill's folder>/scripts/pick.py SOURCE[:N] [SOURCE[:N] ...]
```

`N` is how many distinct items to draw from that source (default 1). A source is:

| Source | Example |
|---|---|
| a bank | `palettes/dark` |
| a folder of banks (all of them together) | `words/nouns` |
| an inline list, comma-separated | `"top bar,side rail,no menu"` |
| a text file, one item per line | `./ideas.txt:3` |

Output is JSON, `{"draws": {"<source>": [items]}}`. Errors start with `error:`. `--list` shows every bank and its size.

## Banks

| Bank | Content |
|---|---|
| `palettes/dark`, `palettes/light` | coherent sets: background, text, accents |
| `colors` | single named colors, `Name #hex` |
| `colors/family/<name>` | beige, black, blue, brown, cyan, gray, green, orange, pink, purple, red, white, yellow |
| `colors/tone/<name>` | dark, muted, pale, vivid |
| `fonts/<category>` | Google Fonts: display, handwriting, monospace, sans-serif, serif |
| `gradients` | named CSS gradients, `Name: #hex #hex` |
| `art-movements`, `architecture-styles` | visual directions (Bauhaus, brick expressionism...) |
| `techniques` | art and craft techniques (marquetry, linocut...), good for texture |
| `words` | any English word |
| `words/nouns/<category>` | animal, artifact-like `man-made`, `natural-object`, location, person, plant, food, substance, phenomenon, feeling, event... |
| `words/verbs/<category>` | motion, creation, change, perception, contact, social... |
| `words/adjectives` | descriptive and relational adjectives |

For a **visual style**, draw from `art-movements`, `architecture-styles` or `techniques`. Look up what you do not know instead of falling back on a familiar style.

For a **theme** or any other open concept (universe, character, name), do not write a list: it would only hold your usual ideas. Draw words (`words/nouns:2`, or `words/nouns words/adjectives`) and invent from them, using every word drawn.

## User banks

The user can keep their own banks. They are stored in `~/.shuffle/banks/` (or `$SHUFFLE_HOME/banks/`), outside this skill, so updates do not erase them, and every agent on the machine shares them.

```bash
python3 <this skill's folder>/scripts/banks.py add NAME --description "What it is for" --from "a,b,c"
python3 <this skill's folder>/scripts/banks.py add NAME --description "What it is for" --file items.txt
python3 <this skill's folder>/scripts/banks.py remove NAME
```

- Add or remove a bank only when the user asks. Use their items as given; write the description in one line, so that you will know later when to draw from it.
- Use `--file` if an item contains a comma.
- `fonts/mine` joins the `fonts` folder: drawing from `fonts` then includes it.
- Built-in banks cannot be removed or replaced. To change a user bank, edit its `.txt` file.

## Your own lists

Most structural decisions have no bank: layout, navigation, interaction, animation style, game mechanic, point of view, narrative device. Write a list and draw from it. This matters most, because structure is what makes results look alike.

- At least 8 options, **different in kind**, not eight shades of one idea.
- Include options you would never propose first. A list of your favourites only randomizes your habits.
- Write the list before drawing, and do not edit it after seeing the result.
- Inline items cannot contain commas.

## Rules

- **The draw decides.** Do not draw again because you dislike a result or find it hard. That puts your habits back in charge.
- Redraw only the item concerned if it breaks a fixed requirement or cannot technically work, and say why.
- Do not draw spares and keep the best one.
- Never invent a draw: if the script fails, report it.

## Making the results work

A random choice is a starting constraint, not a finished design.

- **Words** must shape the result, not decorate it. In a game, a drawn noun or verb should change what the player does. If removing the word changes nothing, it has not been used. An obscure word is fine: find out what it means.
- **Colors**: give each one a role (background, text, accent). Check contrast (at least 4.5:1 for body text), including in drawn palettes, and adjust lightness while keeping the hue.
- **Fonts**: use display and handwriting fonts for headings only; take body text from `serif` or `sans-serif`. Check the weights the font actually offers.
- **Clashes** between draws are the point. Find the idea that holds them together instead of quietly softening one.

## Report

Always end the reply with this block, after the work is done. Write it in the user's language.

```text
SHUFFLE · riffle
Theme       lighthouse, patient     → the portfolio is a coastline, one slow beam per project
Palette     Nord (dark)             → bg #2e3440, text #e5e9f0, accent #88c0d0
Title font  Fraunces                → headings only
Layout      map to explore          → projects are places on a pannable map
Tone        clinical                → short factual captions
Changed     text color lightened to reach 4.5:1 contrast
```

- One line per draw, **every draw included**: decision, what came out, then `→` what it became in the result.
- The outcome says what you actually built. If a draw ended up with no visible effect, write `→ not used` and why.
- Add a `Changed` line for any adjustment or redraw, with the reason. Leave it out if there is none.

## Examples

Portfolio, style left free:

```bash
python3 scripts/pick.py palettes fonts/display fonts/serif words/nouns/location "one long scroll,horizontal track,map to explore,index of cards,terminal,newspaper grid,single screen with drawers,timeline" "paper,glass,concrete,neon,cloth,ink,plastic,wood"
```

Game on a free theme:

```bash
python3 scripts/pick.py words/nouns/man-made words/verbs/motion words/adjectives/descriptive "top-down,side view,first person,cross-section,isometric,text only,seen from the enemy,one fixed screen" "one button,no text,no enemies,time runs backwards,the level shrinks,you cannot stop moving,score goes down,two things controlled at once"
```
