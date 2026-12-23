# Version 2: specification (24 December 2026)

What the owner asked for: much more content; every fact checked; the page to replace a commercial mahjong tile-matching app (Vita Mahjong) for its reader; four more games (鋤大D, 打麻雀, 中國象棋, 天九: "Actually, build all four"); the look brought up to the owner's design standard. Publish when the tests pass.

**Kind of design:** an app, used again and again from an iPhone's home screen. Floor: the owner's `APPS.md`, part A, read for an iPhone, and `USABILITY.md`. (Default taken by the session; the owner was not asked this.) The page keeps its own 字體 button in place of the iPhone's text setting, which a web page cannot follow: a stated exception to that floor's item 26. The look is the one already chosen (`docs/DESIGN.md`): this is more of a chosen design, not a new direction.

**Main tasks**
1. Play a board of 疊牌 from the home page; done when the board is cleared.
2. Go back to a half-finished game of any kind; done when the same position is on the screen.
3. Read the next episode of a serial from the home page; done when its last paragraph is reached.
4. Answer today's five 香港舊事 questions; done when the seal 好 shows.
5. Play a hand of 鋤大D (or 麻雀, 天九, 象棋) for the first time; done when the hand ends.

## 1. What stays true (from CLAUDE.md)
No ads, coins, streaks, levels, timers, combos, flashing rewards, near-miss lines, money or stakes. Tap only: no dragging, swiping, long press or double tap. Mistakes are harmless. Interface in formal written Chinese, Hong Kong usage. One self-contained `index.html`, no outside requests. Saved progress must survive: `mryy.done` and `mryy.guess` keep their meaning for the first serial. `mryy.done`, `mryy.guess` and `mryy.size` are never rewritten or renamed, so the old version still works if it has to be put back. No tag that changes how the installed icon opens (`apple-mobile-web-app-capable`, a manifest) is added: on an iPhone that could open the page with a separate, empty store. Game words that have no other written form (食糊, 雞糊, 墊牌, 上, 碰, 槓) are used as they are: a stated exception to the rule on formal Chinese. Old addresses keep working (`#/story/3`, `#/mj`, `#/mj/hide`, `#/idiom/say`, `#/old`).

## 2. Structure
- Bottom menu, five places: 首頁 · 故事 · 舊事 · 填字 · 遊戲. (成語 becomes 填字, 麻雀 becomes 遊戲.)
- Home, in order: picture and date; **疊牌** band with 開始玩 or 繼續上一局; serial; 香港舊事; 填字; other games.
- `#/game` lists the games: 疊牌 large and first; 打麻雀, 鋤大D, 象棋, 天九 each with its own small drawing; the old 麻雀配對 last. A game with a saved position says 繼續上一局.
- `#/game/<id>` plays. The bottom menu is hidden while playing, to give the board room and to prevent stray taps; 返回 is always at the top left.
- 填字 has three tabs: 成語, 俗語, 詩詞 (new).
- Stories: several serials. New ones use their own keys `done.<id>`, `guess.<id>` and addresses `#/story/<id>/<n>`.
- **Nothing repeats until everything has been seen.** Now, 再答五題 moves on a set but the next day starts from the calendar again, so she meets questions she has just answered. From now on each bank remembers what has been finished (`seen.<bank>`) and gives unseen ones until none is left; a set in progress is saved with its place. An item is remembered by its own text (its idiom, saying, couplet or question), not by its number, so adding or removing items never disturbs what is remembered.

## 3. Content (all new text is checked before it ships)
| Bank | Now | Target |
|---|---|---|
| 香港舊事 | 30 | about 150, blocks of five |
| 成語 | 60 | about 200 |
| 俗語 | 24 | about 80 |
| 詩詞 | 0 | about 60 |
| Serials | 1 of 8 episodes | 3 (8 + 12 + 12) |
| Folk tales | 5 | about 25 |

Everything is checked, old and new: the 30 questions already live, the history behind the first serial, and the 60 idioms and 24 sayings as well as the new banks. Checks: the writer opens two independent sources for each trivia answer and copies the proving sentence; a second agent answers each question blind, from its own sources; Codex reads questions against the saved quotations; the lead reads all. A question that fails any check is dropped.

## 4. Shared game code (`src/games/_shared.js`, written by the lead)
- `GAMES[id] = {name, open(arg), act(name, dataset), leave()}`. Buttons carry `data-g="<name>"`. The router calls `open`, and `leave` when the page changes.
- **One fault must not take the page down.** Each game is built into its own script block; `open` and `act` run inside a guard that, on an error, shows a plain line and a way back to the list; the stories and quizzes do not depend on any game. A game whose tests fail is left off the list tonight.
- Language level: nothing newer than Safari 15.4 (no `structuredClone` without need, no container queries, no `:has`), since her iOS version is unknown.
- `later(fn, ms)`: a timer that is cancelled on leaving, on 退一步 and on 新一局. Computer moves take 500 to 900 ms each so that they can be followed.
- `saveG(id, state)`, `loadG(id)`: JSON under `mryy.g.<id>` with a version number `v`. Each game validates what it loads (a `valid(state)` function); a state that fails is put aside and a new game begins. Saved after every move. **`open` resumes from any saved position**, whoever's turn it is: a page closed during a computer's move goes on with that move. Tests reload at every step of a game.
- Undo: the state is plain JSON, and a stack of earlier states (the player's own decision points, at most 200, in memory and saved for the last 20) lies behind 退一步, free, and unlimited while the page stays open; after closing the page the last 20 are kept.
- Starting anew keeps the old game: 新一局 stores the game being left, and 返回上一局 is offered until the first move.
- `tile(t)`, `card(c)`, `domino(d)`: drawings, each with a spoken name. `fit(el, w, h)`: the largest scale at which a board of w by h units fits the room left on the screen.
- **Screen to design for:** 390 by 660 (an iPhone with Safari's bars showing; the exact figure is from memory), and also 375 by 550, 320 by 480 and 390 by 780, each in the three text sizes. Where a board cannot fit at its least size, the board area scrolls up and down; the buttons stay in view.
- Page frame while playing: top row (返回 · name · 說明), one message line (aria-live), the board, and one bottom row of word buttons at least 54px high, at most four; a game that needs more at one moment puts them in a second row.
- `說明` opens a full page of short rules in formal Chinese, with the 字體 button, the game's own choices (strength, least hand) and 明白了 at the end; not forced on the player.
- The end of a game: if the player won or finished, the seal 好 and one quiet line; otherwise only one quiet line saying who won. Then 再玩一局 and 返回遊戲.
- Randomness: `Math.random` in play; a seed can be set in tests.

## 5. The games
**5.1 疊牌** (tile matching; the most important). Original boards and our own drawing. Two identical tiles are taken away when both are free: nothing lies on them, even partly, and the left or the right side is open. Three sizes: 36張 (tiles about 62px wide), 72張 (about 56px), 144張 (at least 44px wide at 390 by 660, tiles about 1.25 times as high as wide, in four or more layers, for example 64+42+24+12+2; an upright board made for a phone; on a smaller screen the tiles are never under 40px and the board scrolls). At least three boards for each size, each with a name. Faces: 34 kinds of tile, always in pairs of identical tiles (no "any flower matches any flower" rule). Every deal is made backwards from a solution, so it can be won. 提示 shows a pair that can be taken, preferring a move that keeps the board winnable (found by a bounded search; where the search does not finish it may show any legal pair). 洗牌 deals the tiles that are left again into the places that are left, made backwards from a solution, with a bounded number of tries. Some places can never be cleared (two tiles one on the other, a lone tower): then the tiles are laid out flat, one layer deep, with open sides, which can always be cleared, and the message says so. A new board's shape is dealt with the same bounded method and falls back in the same way. Tests cover towers of 2, 3 and 4 and every size of remainder. The free-tile rule for half-offset tiles: any overlap of area counts as lying on; a neighbour on the same layer touching any part of a side closes that side. 退一步 is unlimited. When no pair is free the message says so and offers 洗牌 and 退一步. Tiles that are not free are plainly darker; tapping one says why (上面有牌壓住 / 左右兩邊都有牌). Shows how many tiles are left. Nothing else is counted.

**5.2 鋤大D.** Rules: `docs/RULES.md`, part 1, defaults. The player's 13 cards in two rows, sorted; bottom row: 出牌, 過, 提示, 退一步; 排列 stands beside the hand and switches between by rank and by suit. Tap to raise, tap to lower; 出牌 is dimmed with the reason in the message line when the choice is not legal; 過 ; 提示 raises a sensible play. The three computers are called 上家, 對家, 下家; the number of cards each still holds is always shown, and what each last played or 過. Computers play by simple sound rules, do not look at hidden cards, and are not ruthless.

**5.3 象棋.** Full rules (part 4). The player is red and moves first. Tap a piece: its legal moves are marked; tap one to move. Three strengths: 輕鬆, 普通, 用心. Nine files make each square 43px at 390 wide, just under the floor's 44, and 35px at 320: the board runs edge to edge, the whole square can be tapped, only legal squares answer, and every move can be taken back. Reported as an item not fully met. The search never freezes the screen for more than about a second (run in slices or with a time limit). 退一步 takes back the player's move and the reply. 提示 marks a good move. 將軍 is said in words. Repetition follows `docs/RULES.md`, part 4, rules 16, 17 and 19: continuous check may not make a third repetition (the move is not offered, and the reason is said), and the fourth occurrence of a position is a draw.

**5.4 打麻雀.** Rules: part 3, defaults. 144 tiles with flowers. One hand at a time, with the seat wind and round wind shown and moving on after each hand. The player's tiles in two rows with the drawn tile apart, each about 48px wide. Above them the player's laid-out sets. The table: one line for each computer (its wind, how many tiles it holds, its laid-out sets at about 24px), and one shared pool of discards in order at about 28px, the last one large and outlined; the pool scrolls to its newest row. 上 碰 槓 食糊 appear as large buttons only when possible, with 過, in a row of their own; where more than one 上 is possible each is its own button drawn with its three tiles. 提示 marks a sensible discard and says why in a few words. Choice of least hand: 雞糊也可以 (default) or 三番起糊. At the end the winning hand is laid out with its faan, each pattern named. No points, no payment. Computers play by distance to a ready hand, and do not look at hidden tiles.

**5.5 天九.** Rules: part 2, defaults. Eight dominoes in the player's hand; legal plays can be raised, others are dimmed with the reason; 墊牌 (face-down discards) is explained in the message line when it is all that can be done. Tricks each side has taken are shown. A round ends by the default rule for 結. An order-of-tiles page is one tap away. No stakes.

## 6. Look
World: the vintage travel poster made Chinese, as in `docs/DESIGN.md`. Changes for the standard:
- One set of seven text sizes and one spacing unit (.2rem), used everywhere, in place of about twenty-five sizes.
- A dark version for phones set to dark: dark brown ground, cream text, the coloured blocks kept and slightly deeper.
- Every text at 4.5 to 1 or better, the large episode numerals included.
- Games each have a table colour from the palette with a job: 疊牌 and 打麻雀 deep teal (the felt), 鋤大D wine, 象棋 paper board on orange, 天九 leaf green.
- Movement: a tile lifts when picked, pairs leave with a short fade, cards slide a little way when played; none with reduced motion.

## 7. Files and tests
`src/games/<id>.js`, joined by `tools/build.py`. Tests run in the system's WebKit (Safari's engine) through `tools/browser.py`, because this computer cannot run Chromium; one test file for each game in `tools/tests/`, each under about a minute, all run at once by `tools/test.py`:
- rules tested as pure functions with worked examples from `docs/RULES.md`;
- 疊牌: many boards of each kind generated, and each one solved by its own recorded solution; shuffles in the middle of a game solved too;
- card and tile games: hundreds of complete games played by the computers with checks after every move (no tile lost or doubled, no illegal play, every game ends);
- 象棋: move counts from the opening position compared with published figures (perft);
- computers and hints are given only what their seat can see; with the dice fixed, changing the hidden tiles must not change the decision;
- 疊牌 boards are replayed with geometry written separately in the test, not with the game's own;
- saving and loading in the middle of a game; a damaged save; storage refused;
- layout on the screens of section 4 in the three text sizes: nothing cut off sideways, no text overlapping, the bottom row always on the screen;
- dark, contrast, reduced motion, old addresses, and that nothing repeats before a bank is used up.
First of all, today's tests are run on today's page through the new driver, to show the driver finds what the old one did. WebKit on a desktop is not Safari on an iPhone: the report says so.

## 8. Publishing
The live page is one commit made by hand on the web. The local folder takes that history and adds to it; nothing is rewritten. Before the push: the tests, a reading of everything to be pushed, Codex's review, and a check that saved progress from the live version carries over (a page loaded with the old version's stored values). The owner chose to publish tonight, so there is no trial page first; instead the live page is loaded after the push and its main tasks walked. If the push fails: stop, no retries, and the owner uploads `index.html` by hand. The old page stays in git history: going back is one `git revert`. Not included: offline use (it needs a service worker, a second file that can leave a phone stuck on an old version; the owner has not decided).

## 9. Design steps
The written design is `docs/DESIGN.md`, brought up to date before the screens are restyled. After the build: the session's own check against the floor, a fresh reviewer and Codex on the pictures, and a walk-through reviewer on the five main tasks, then mending. If time runs short the page may be published once the tests, Codex's code review and every High finding are settled; what is left is reported as not met.
