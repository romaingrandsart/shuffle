# Bank sources

The code of this skill is under the MIT license (`LICENSE`). The banks keep the license of their source.

Where each bank comes from and under which license. License texts are in `licenses/`.

## `banks/colors/**/*.txt`

- **Source:** [meodai/color-names](https://github.com/meodai/color-names)
- **Version:** commit [`3fbb7b5`](https://github.com/meodai/color-names/tree/3fbb7b5f5d2a7eaf97b76f2404711281445298d9) (2026-12-04)
- **License:** MIT, Copyright (c) 2017 David Aerne ([full text](licenses/color-names-MIT.txt))
- **Changes:** kept only the colors flagged "good name"; reformatted as `Name #rrggbb`;
  sorted by family and by tone, computed from the hex value.
- **Note:** the source aggregates names from many lists (listed in its README).

## `banks/fonts/*.txt`

- **Source:** [google/fonts](https://github.com/google/fonts) (`METADATA.pb` files)
- **Version:** commit [`1179807`](https://github.com/google/fonts/tree/1179807583d55291a13604e30b6affd988d08bb4) (2026-12-07)
- **License:** only family names and categories are used; no font file is included. Each font
  keeps its own license (OFL, Apache 2.0 or UFL), listed in the source repository.
- **Changes:** one bank per category; kept Latin-alphabet families; removed utility fonts
  (barcodes, placeholders, symbols, guides) and a few overused ones (Inter, Lato, Montserrat,
  Open Sans, Playfair Display, Poppins, Roboto, Space Grotesk). Titling variants of serif and
  sans-serif fonts (SC, Unicase, Display, Inline, Shadow) are filed under display.

## `banks/words/**/*.txt`

- **Words and categories:** [WordNet 3.0](https://wordnet.princeton.edu/), Princeton University
  ([license](licenses/WordNet.txt)).
- **Commonness filter:** [SCOWL 2020.12.07](https://wordlist.aspell.net/) by Kevin Atkinson, level 50
  and below, American spelling ([license](licenses/SCOWL.txt)).
- **Offensive-word filter:** [LDNOOBW list](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words)
  (commit `5faf2ba`, CC BY 4.0), used only to remove words, with our own additions and exceptions.
- **Changes:** single lowercase words of 3 letters or more; offensive and sensitive words removed;
  each word filed in one category per part of speech, with manual corrections for nouns.

## `banks/palettes/{dark,light}.txt`

- **Source:** [tinted-theming/schemes](https://github.com/tinted-theming/schemes) (base16 and base24)
- **Version:** commit [`6f92e2d`](https://github.com/tinted-theming/schemes/tree/6f92e2d42f1ecff784a7a7b2e1dc9da00a97b8b6) (2026-11-30)
- **License:** MIT ([full text](licenses/tinted-theming-MIT.txt)). Each scheme names its author in the source.
- **Changes:** one line per palette (background, text, accents); duplicates between the two formats removed.

## `banks/gradients.txt`

- **Source:** [ghosh/uiGradients](https://github.com/ghosh/uiGradients)
- **Version:** commit [`afb0184`](https://github.com/ghosh/uiGradients/tree/afb018418e92c3fa4048daa88eb6525a78f5486e) (2026-03-16)
- **License:** MIT ([full text](licenses/uiGradients-MIT.txt))
- **Changes:** one gradient per line, as `Name: #colors`.

## `banks/art-movements.txt`, `architecture-styles.txt`, `techniques.txt`

- **Source:** [Wikidata](https://www.wikidata.org/) (classes Q968159, Q32880, Q11177771)
- **Retrieved:** 2026-12-10
- **License:** [CC0](https://www.wikidata.org/wiki/Wikidata:Licensing)
- **Changes:** English labels of subjects with an article in at least 8 languages (5 for
  techniques); misfits removed by hand.
