# How a game is built

Each game is `src/games/<id>.js` and `src/games/<id>.css`, with a test in `tools/tests/test_<id>.py`. Ids: `stack` 疊牌, `mahjong` 打麻雀, `bigtwo` 鋤大D, `chess` 象棋, `tiengow` 天九. What each must do: `docs/SPEC.md`, sections 1, 4 and 5. Rules: `docs/RULES.md`.

## The interface
```js
{ // the braces keep the game's own names out of the other games' way
const k = keeper("chess", 1, valid, fresh);   // save key, save version, valid(state) → true, fresh(arg) → new state
GAMES.chess = { name: "象棋", k, draw, turn, act, help };
}
```
- **State `k.s`** is plain JSON with everything needed to go on: whose turn, the phase (a claim being offered, a tile waiting to be replaced), and `msg`, the line now shown. It has `started` (set by `k.mark()`) and `over` (set true by the game at the end). `valid` checks a loaded state properly: right number of every card or tile, indexes in range. Anything can be in storage.
- **`draw()`** shows `k.s` by calling `play({msg, board, bar, bar2, cls})` or, when `k.s.over`, `finished({won, title, body, extra})`. It changes nothing in the state. Sizes: after `play`, measure with `fit(w, h, min)` and set a CSS variable on `.pboard`.
- **`same(older, newer)`** is exported beside `k`: true when both positions belong to one deal and the newer can follow from the older. Kept positions for 退一步 that fail it are dropped on opening.
- **Timers:** `refresh()` stops every pending timer before it draws and calls `turn()`, so turning the phone never makes a computer move twice. A callback should still check that the seat and the position are those it was set for.
- **`turn()`** is called after each opening, undo, new game and return from the help page. If a computer has to act it calls `later(step, 500 to 900)`; otherwise it does nothing. After a move: `k.save(); refresh()`, which draws and calls `turn()` again. Never have two timers waiting: leaving, undo, new game and help cancel all timers and `turn()` starts the right one again. A game closed at any moment must go on when opened.
- **`act(name, dataset)`** answers a tap on `data-g="name"`. Before the player's own decision changes the state call `k.mark()` once. Taps while a computer is thinking are ignored or answered in words, never queued.
- Done for you: `undo` (退一步), `new` (新一局; `data-i` is passed to `fresh`), `old` (返回上一局, offered while `k.canReturn()`), back, help, errors, saving, the seal at the end.
- **`help()`** returns HTML: `h2`, `p`, `ul`, short. The game's own choices go at the top as `<div class="pick" role="group" aria-label="..."><button data-g="level" data-i="2" aria-pressed="true">…`. Rules must say what the program really does.

## Shared pieces (`src/games/_shared.js` and `src/app.js`)
`later`, `clone`, `keeper`, `play`, `pbtn(name, label, {main, off, i})`, `finished`, `fit`, `card("Td")`, `cardName`, `suitMark("s")`, `domino("65", back)`, `tile("m1".."s9", "z1".."z7", back)` with `tileName`, `shuf(array, rng)`, `rng(seed)`, `num(n)` (Chinese numerals), `store`. `pace` is 0 in tests so that computers do not wait. If something shared is missing or wrong, say so in your report; do not change shared files.

## Fair play
A computer player or a hint gets a view made for its seat (`view(state, seat)`): its own hand and what is face up. It is never handed the whole state.

## Look and words
- Colours are the variables in `src/index.src.html`; table colour through `--felt` on `.p-<id>`. No other colours except inside drawings. Square corners. Text sizes only `--t1` to `--t6`; gaps are multiples of `.2rem`. No text on a coloured ground under 4.5 to 1. Colour is never the only sign of a state.
- Screens: 390x660 first; also 375x550, 320x480 and 390x780, in the three text sizes (html class none, `big`, `huge`). The bottom row is always visible; the board may scroll up and down, never sideways. Tap areas at least 44px where the board allows it, always a whole square or tile. No overlapping tap areas that would take the wrong piece.
- The page is also shown dark (`prefers-color-scheme: dark`): use the variables, not fixed page colours, outside the board and pieces.
- Formal written Chinese, Hong Kong characters (裏, 着, 台), short sentences, polite and calm. The computers are 上家 (left), 對家 (across), 下家 (right). No praise words beyond 好, no counts of wins, no money, no times, no "差一點".
- Every button and piece has a spoken name (`aria-label` where the drawing has no text). Selected pieces have `aria-pressed="true"`.
- Movement: the rule is in `docs/DESIGN.md`. A game that redraws its board only gives names; `play()` does the rest (象棋, 疊牌 and 麻雀配對 move their own pieces), and only when somebody has played (`cause` in `src/app.js`; set for taps and for `later`).
  - `data-m="name"` on a piece (`named(svg, name, from)`). After a redraw a piece with the same name goes from its old place to its new one. Twins may share a name. A name starting with `=` never travels and fades in when new. In a button, put it on the drawing; inside `data-f="hand"` the whole button then travels, so that the tap and the picture stay together. Drawings on the table take no taps (`pointer-events:none`). Measuring a place can fail: outside `play()` wrap it in `effect`.
  - `data-from`: where a new piece comes from: `up` (laid down from just above), a `data-at` mark noted before the redraw (`picked`, `last`), or a `data-seat`.
  - `data-f="hand"` on an area: inside it, places are compared with the area, not the screen. `data-v` beside it: when it changes, the area fades in and no piece crosses it (a new sorting). The pieces in `hand` are dealt one by one on 新一局.
  - The tests are in `tools/tests/test_motion.py`. For measuring a page at rest: `Page(still=True)`.
- Language level: Safari 15.4. No `:has`, container queries, `structuredClone`, `Array.prototype.at`, top-level `await`, `toSorted`. The text font holds only characters found in the sources and stops the build at a symbol it lacks (♠, →, ✓): use words or SVG.
- Comments say why, in Chinese like the rest of `src/`. No text from storage goes into HTML unless checked by `valid`.

## Building and testing one game
```
.venv/bin/python tools/build.py --games chess --out shots/chess.html
.venv/bin/python tools/tests/test_chess.py
```
Use your own output file: others are working in the same folder. `tools/browser.py` drives the system's WebKit: `Page(width, height, init, clock, dark)`, `goto(url#/game/chess)`, `tap(selector)`, `js(expression)`, `run(statements)`, `text(selector)`, `shot(path)`, `errors()`, `reload()`. Top-level `const` and `let` of a script can be read from `js(...)`; names inside the braces of a game cannot, so a game puts its pure functions on `GAMES.<id>.lib` for the tests. A test file takes the page from the environment variable `PAGE` or builds its own, prints what it checked, and ends with `PASSED` or `FAILED` and a non-zero exit. About a minute at most: split long runs into parts that run side by side. A new test is seen to fail once, by a deliberate fault, before it is trusted.

The build puts `"use strict"` before each game. Without it, a function declared inside the braces also becomes a global one and replaces the page's own of the same name.
