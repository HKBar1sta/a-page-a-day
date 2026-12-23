# Fonts (build inputs)

| File | Source | Used for |
|---|---|---|
| `lubrifont-tc.woff2` | WDXL Lubrifont TC, npm `@fontsource/wdxl-lubrifont-tc` | Poster-style titles (`--poster`) |
| `ming-hk-black.woff2` | Noto Serif CJK HK Black, from the official `SubsetOTF/HK` file, reduced to the characters of Big5 and the Hong Kong supplementary set | Ming headings, puzzle and tile characters (`--ming`) |
| `bodoni-moda-500.woff2` | Bodoni Moda 500, npm `@fontsource/bodoni-moda` | Large numerals (`--num`) |

All three are under the SIL Open Font License 1.1. `tools/build.py` cuts them down to the characters actually used and embeds them in `index.html`.
