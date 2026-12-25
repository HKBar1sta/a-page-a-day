# Backlog

## Do first

0. **聯絡 on a real iPhone, before it is set up for the reader:** each button from the home-screen icon, coming back to the app, the photo picker, copy and paste, people still there after closing it, and the call steps given for WhatsApp and 微信. Never press 致電 999.

1. **Try the new version on the real iPhone:** the icon opens the new page, earlier progress is still there, 疊牌 at all three sizes, Cantonese read-aloud, text sizes, the phone's dark setting.
2. **Watch it being used**, above all 疊牌 and the first minute of each new game.
3. **Have a fluent reader check all the Chinese**, the two new serials first.

## Waiting for the owner

| Question | Default |
|---|---|
| Add offline support? It needs a second file, a service worker, which stores the app on the phone | Not until the new version has settled |
| Which house rules for 打麻雀, 鋤大D and 天九? `docs/RULES.md` lists the choices made | As built |
| Which game should come first on the games page after 疊牌? | 打麻雀 |

## Ideas, not decided

- Official drama links, once one is confirmed to play in Hong Kong
- More questions, in blocks of five
- A fourth serial
- Extending the calendar past 2040 with `tools/make_calendar.py`

## Known and left for later (24 December 2026)

- The chosen text size tops out at 1.3 times 標準; the tiles on the 打麻雀 table (discards, exposed sets) stay small and do not grow with it.
- 麻雀配對: 重新洗牌 cannot be taken back, and the open board is taller than the screen.
- 144 tiles on a phone 320 wide: faces 38px wide, less than the 40 the plan asked for. 象棋 points are 41 to 43px at 390 wide.
- A single character sometimes stands alone on a line (湯／圓, 朗／讀).
- 象棋 does not forbid chasing one piece for ever (長捉).
- An undo history edited by hand in the phone's storage can restore a position from another game. The app itself never writes one.
- Tests still to strengthen: a second tab that really changes the save, reading aloud under reduced motion, focus in 麻雀配對, contrast inside drawings.
- 詩詞 on a phone 320 wide at 特大: the longest poem title can be clipped (`.by` needs `overflow-wrap:anywhere`).
- 麻雀配對 at 特大: a picked tile rises 6px over a 4px gap.
- The tests' "known limit" lists for 天九 and 打麻雀 on very small screens are broader than they need to be.
- 天九: how the red and white pips of 天 are arranged in the two halves was not confirmed by a source.
- From the reviews of the movement (24 December 2026), about the look at rest, not changed: at 特大 the junk on the front page is cropped above its hull; the date line on the front page is cut by the menu at 標準; blocked tiles in 疊牌 are dimmed below 4.5 to 1; the numeral on a laid-out flower tile in 打麻雀 is about 10 points; 鋤大D drops its key to the suits at 特大; the vertical titles may stand too close (check on an iPhone).
- 麻雀配對 takes no tap for .65 s after a match.
- At 特大 the questions of 香港舊事 grow little on a phone 390 wide: their size is already capped by the width at 標準.
- From the last reviews (24 December 2026), not changed: 遊戲 shows only 疊牌 on its first screen; the bottom bar of 天九 has three or four buttons, so 提示 and 退一步 change places; 打麻雀 says 揀了 where the other games say 已選; some words split across lines (老地／方, 另／一個); no side insets for the notch when the phone is turned; the table of 鋤大D drops 4px when the message takes two lines; the taken pieces in 象棋 are small; the cloth pattern of 鋤大D is hard to make out.
- To check on an iPhone: a reviewer says a web page can follow the phone's own text setting (`font: -apple-system-body`). Not tried here.
