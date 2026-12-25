# 每日一頁 (A Page a Day)

A phone web app in Traditional Chinese for older Hong Kong readers: a daily page, stories, questions on old Hong Kong, fill-in puzzles and six games (疊牌, 打麻雀, 鋤大D, 象棋, 天九, 麻雀配對). It is one self-contained `index.html` with no server, accounts, ads or tracking.

- Live: https://hkbar1sta.github.io/a-page-a-day/ (GitHub Pages)
- Repository: https://github.com/HKBar1sta/a-page-a-day (**public**)

## Working with the owner

- How the owner likes to work is in `CLAUDE.local.md`. Define technical terms in plain language the first time they come up.
- Accuracy comes first. Say what you tested, what you didn't, and what you're unsure of.
- Creative and project-direction choices are the owner's. When you ask a question, give a default and your recommendation.

## Files

| Path | What it is |
|---|---|
| `index.html` | **Built file. Never edit by hand.** This is what the live site serves |
| `src/content.js` | Stories, puzzles, questions, solar-term notes, festivals |
| `src/app.js` | Pages, question banks, 麻雀配對, calendar, read-aloud, drawings (SVG in code), mahjong tiles |
| `src/contacts.js` | 聯絡: people typed in on the phone, calls, WhatsApp, 微信, weather, YouTube, 999, and 家人設定 |
| `src/games/_shared.js` | What every game shares: saving, going back a step, timers, the game screen, cards, dominoes |
| `src/games/<id>.js`, `.css` | One game each: `stack`, `mahjong`, `bigtwo`, `chess`, `tiengow` |
| `src/index.src.html` | Page shell, all other CSS, and the `DRAMAS` list (empty) |
| `src/cal.json` | Lunar months and solar terms, 2026 to 2040 |
| `fonts/` | Font inputs, cut down and embedded by the build |
| `tools/build.py` | Builds `index.html`; `--games none --out x.html` for a trial page |
| `tools/browser.py` | Drives the system's WebKit for tests and screenshots |
| `tools/test.py`, `tools/tests/` | All checks; ends with `ALL PASSED` or `FAILED` |
| `tools/make_calendar.py` | Regenerates `cal.json` |

Read these before related work:

- `docs/DECISIONS.md`: what was decided, by whom, and why
- `docs/DESIGN.md`: colours, type, layout, accessibility
- `docs/CONTENT.md`: writing rules, data formats, story notes
- `docs/SPEC.md`: what version 2 set out to be; `docs/SPEC-contacts.md`: 聯絡
- `docs/GAMES.md`: how a game is written; `docs/RULES.md`: the rules each game follows, with sources
- `docs/BACKLOG.md`: open items
- `docs/trivia-sources.md`: source for each trivia answer

## Commands

```
python3 -m venv --system-site-packages .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 tools/build.py && python3 tools/test.py
```

The tests need WebKitGTK 4.1 and its Python bindings (`gi`), which come with the system (GNOME desktops have them). Playwright's Chromium does not run on the owner's computer. `python3 tools/test.py layout` runs one part, `python3 tools/test.py chess` one game; `JOBS=2` limits how many run at once.

After any change: build, test, then look at the changed page at 390 by 660 in all three text sizes, light and dark. Commit `src/` and `index.html` together.

Commit or push only when the owner asks. A push to the published branch changes the page a real person uses every day.

## Rules that must hold

1. **Privacy.** The repository is public. Never commit the owner's or reader's name, family relationship, address or life details, here or in `docs/`. Those belong in `CLAUDE.local.md`, which is gitignored. Check `git status` before every commit.
2. **Language.** All buttons and instructions are formal written Chinese (書面語) in Hong Kong usage and characters (裏, 着, 台). Cantonese appears only inside puzzles and story dialogue. No simplified characters.
3. **No pressure mechanics.** No ads, coins, streaks, levels, timers, combo effects, flashing rewards or "almost!" messages. Finishing shows one quiet seal: 好.
4. **Mistakes are harmless.** A wrong answer is crossed out and she tries again. Nothing is lost.
5. **Tap only.** No dragging, swiping, long-press or double-tap.
6. **Facts need sources.** Every new trivia answer needs an entry in `docs/trivia-sources.md`. Keep questions about the past, since current facts go out of date.
7. **Keep the web address.** Progress is saved per address, and the installed icon points to it. Renaming the repository breaks both.
8. **Works alone.** No outside scripts, fonts or trackers.

## Things that will trip you up

- **Saved progress must survive every update.** All keys start with `mryy.`: `size`; `done` and `guess` (first serial, by episode number); `done.<id>` and `guess.<id>` (the other serials); `seen.<bank>` and `now.<bank>` (which puzzles and questions have been done, by their own text, and whether the present one has been answered); `g.<game>` (a game in progress) and `bad.<game>` (a save that could not be read); `people`, `face.<id>`, `alt.wa`, `alt.yt`, `bad.people`, `draft` (a half-filled form), `room` (written and removed at once, to see that space is left) (聯絡). Never reorder episodes, change a serial's or tale's `id`, or rename a key without a migration.
- **Rewording a question makes it new.** The banks remember an item by its first field.
- **Never add `apple-mobile-web-app-capable` or a manifest.** Either can move the saved progress of an icon already on the home screen.
- **Trivia is grouped by position.** Each block of five is one set, so the total must be a multiple of 5, as must each puzzle bank. The tests check that no question in a set gives another away.
- **Poster font.** New headings in `--poster` must have their characters added to `POSTER` in `build.py`. Serial titles are added automatically.
- **Leave paragraphs in the `p: [ ... ]` form** with no `]` inside; the build relies on it.
- **A game's fault must not stop the page.** Each game has its own script block and runs inside `guard`.
- **Dates use Hong Kong time**, whatever the phone's time zone. **The calendar ends in 2040**; after that the page hides lunar dates, solar terms and festivals.
- **聯絡 holds real phone numbers on the phone.** Never put a real name, number or photo in the code, tests or `docs/`. Every page under `hkbar1sta.github.io` can read them, so no site there may load outside scripts.
- **999 is never pressed in a test.** Its page has no address and closes when the app is left, so that nothing but 緊急 999 can bring it up. Keep it so.
- **Class names are shared by the whole page.** 聯絡 uses the prefix `c-`; unprefixed names of its own once changed the 打麻雀 table.
- **麻雀配對 is in memory only** and resets on reload. The other games save after every move.
- **iPhone text-size settings don't affect the app.** It has its own 字體 button. The page follows the phone's dark setting.
- **Read-aloud needs a Cantonese voice** on the phone (`zh-HK` or `yue`).
- `localStorage` can throw an error, so always go through `store`.
- The tests run in WebKitGTK, which shares Safari's engine but is not Safari. **Nothing has been tested on a real iPhone.**
