# Bank sources

Where each bank comes from and under which license. License texts are in `licenses/`.

## `banks/colors.txt`

- **Source:** [meodai/color-names](https://github.com/meodai/color-names)
- **Version:** commit [`3fbb7b5`](https://github.com/meodai/color-names/tree/3fbb7b5f5d2a7eaf97b76f2404711281445298d9) (2026-12-04)
- **License:** MIT, Copyright (c) 2017 David Aerne ([full text](licenses/color-names-MIT.txt))
- **Changes:** kept only the colors flagged "good name"; reformatted as `Name #rrggbb`.
- **Note:** the source aggregates names from many lists (listed in its README).

## `banks/fonts/*.txt`

- **Source:** [google/fonts](https://github.com/google/fonts) (`METADATA.pb` files)
- **Version:** commit [`1179807`](https://github.com/google/fonts/tree/1179807583d55291a13604e30b6affd988d08bb4) (2026-12-07)
- **License:** only family names and categories are used; no font file is included. Each font
  keeps its own license (OFL, Apache 2.0 or UFL), listed in the source repository.
- **Changes:** one bank per category; kept Latin-alphabet families; removed utility fonts
  (barcodes, placeholders, symbols, guides) and a few overused ones (Inter, Lato, Montserrat,
  Open Sans, Playfair Display, Poppins, Roboto, Space Grotesk).
