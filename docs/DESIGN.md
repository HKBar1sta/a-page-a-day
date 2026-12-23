# Design

**World:** a vintage travel poster crossed with a fashion magazine, made Chinese. It is carried by drawn scenes in flat colour (Lion Rock and the junk, a tong lau at night, a bus on the hill road, stacks of tiles) and by large 1930s poster lettering, often set vertically. Bold blocks of colour, square corners, no card grid. On each page one thing is large; the rest is calm.

The postcards (above all "Formentor Sunset") are a colour and mood reference only. Their artwork is not copied.

## Colours (CSS variables in `src/index.src.html`)

| Name | Light | Dark | Job |
|---|---|---|---|
| `--paper` | #F3E9D6 | #1C110D | Page ground |
| `--panel` | #EFD9CC | #38241C | Quiet panel on the page: notes, character cells |
| `--line` | #B9A594 | #6E574A | Edges of what cannot be used |
| `--ink` | #26140F | #F3E9D6 | Text and outlines on the page |
| `--soft` | #6F5A4D | #BCA592 | Text of what cannot be used |
| `--title` | #A8452F | #E58A68 | Poster titles on the page, episode numerals, date |
| `--head` | #6B1B1D | #EDB09A | Headings on the page |
| `--good` | #11545E | #8CC3C6 | The word 答對了 on the page |
| `--dark` / `--cream` | #26140F / #FBF3E2 | same | Text on coloured blocks; the menu's ground |
| `--wine` | #6B1B1D | #84282A | The main button; the card table |
| `--orange` | #CA6641 | #C86842 | 疊牌 and the open place in the menu: the leading colour |
| `--teal` / `--deep` | #11545E / #0B3C46 | #0F4650 / #0A323B | Stories; correct answers / the felt of the tile tables |
| `--sun` | #E8B455 | #D09E45 | 香港舊事; the paragraph being read aloud |
| `--rose` | #DDAE9C | #C08F7E | 填字; the guess box |
| `--leaf` | #4F6A35 | #45602E | The other games; the domino table |
| `--coral` | #A8452F | #A8452F | The seal; the sky |

The dark version follows the phone's own setting. Orange leads and blue-green supports. No large area of blue with white, which can suggest mourning. Every text is at least 4.5 to 1 on its ground, in both; the test works it out.

## Type: eight sizes, four voices

| Size | At 標準 | Job |
|---|---|---|
| `--t1` | 20px | Labels, small buttons, message line |
| `--t2` | 23px | Body text and main buttons |
| `--t3` | 29px | Headings inside a page |
| `--t4` | 38px | Page headings in Ming, game names, answers |
| `--t5` | 56px | Puzzle characters, episode numerals |
| `--t6` | 72px | Poster titles |
| `--t7` | up to 192px | The date |
| `--tv` | up to 94px | Vertical poster titles, by screen width so that they never meet the text beside them |

Poster titles (`--poster`): WDXL Lubrifont TC. Headings and puzzle characters (`--ming`): Noto Serif HK Black. Large numerals (`--num`): Bodoni Moda. Body (`--body`): the phone's own sans-serif, PingFang HK on an iPhone. The base is 20, 23 or 26px (標準, 大, 特大), chosen with the 字體 button, since a web page cannot follow the iPhone's text setting. On narrow screens the large sizes are capped by the width.

## Space, corners, movement

- One unit, `.2rem` (4px at 標準). Every gap is a multiple of it. Page margin 1.2rem. It grows with the text.
- Square corners everywhere, except on real things that are round: tiles, cards, chessmen.
- Movement answers a tap: a button goes down 2px, the seal lands, a tile lifts, a pair fades. Nothing moves by itself. With reduced motion there is none.

## Use

- Words on every button; no icons alone. Everything tapped is at least 44px, main buttons 56px or more, with two exceptions that the width of the phone forces: the points of the 象棋 board (43px at 390 wide, 41px there at 特大, 35px at 320 wide) and the 144-tile 疊牌 boards at 320 wide (42px; 44px or more at 390).
- The bottom menu has five places and is on every page except in play, where 返回 stands at the top left and the game's own buttons at the bottom.
- The first screen of the front page holds the date, the 字體 button and one main button, 疊牌, at all three text sizes on a 390 by 660 page.
- 返回 in a game goes back to the page it was opened from (首頁 or 遊戲).
- What is chosen is marked by more than colour: 已選, an underline, a raised tile or a ring.
- At 特大 the names and counts on the game tables stop growing at 5.4% of the screen's width, so that the whole table stays in view.
- No sideways scrolling from 320 to 430 wide at any text size.
- Mistakes cost nothing: wrong answers are crossed out, every game has 退一步, a new game can be undone by 返回上一局.

## Read for an iPhone web page

Held to an app's standard, with these readings. Text size is the 字體 button's, since a web page cannot follow the phone's setting. Body text is 20px or more at 標準. 返回, 說明 and 字體 stand at the top, as back and settings controls do; every other main action is in the lower half or follows what it acts on. There is no launch screen file, manifest or notification: adding a manifest could move the saved progress of an icon already on a home screen.

## Accuracy in the art

Hong Kong buses have doors on the kerb side, so a bus showing its door faces left. Mahjong tiles, cards, dominoes and chessmen follow the real layouts and traditional colours.
