# Decisions

All dated 23 December 2026 unless noted. Status matters, so don't treat every line as the owner's wish:

- **Owner**: the owner said it.
- **Accepted**: the owner agreed to a default Claude proposed.
- **Claude**: Claude's choice. It shipped without objection but was never specifically approved, so it is open to change.

## Purpose and audience

| Decision | Status |
|---|---|
| Built for an older reader who can use a phone but isn't tech-savvy | Owner |
| Mainly for mobile | Owner |
| Must work best in formal Traditional Chinese | Owner |
| Content must fit Hong Kong and the wider south of China | Owner |
| Offer TV-drama-like stories | Owner |
| Assume a fluent reader who needs large text | Accepted |
| Formal Chinese for the interface; Cantonese only as puzzle content | Accepted |
| General Cantonese content, not tied to one ancestral region | Accepted |

## Structure

| Decision | Status | Reason |
|---|---|---|
| Name 每日一頁 | Claude | Fits a daily page and leaves room for new sections |
| Repository name `a-page-a-day` | Owner | |
| Daily page as home, with idioms and mahjong inside | Claude | Gives a reason to come back each day |
| No word search, though it was the first idea | Claude | It relies on spelling; Chinese suits character puzzles |
| Five questions a round | Claude | Short enough to finish |
| One HTML file | Owner | |
| Original drama serial plus five folk tales | Claude | No official drama source could be confirmed |

## Look

| Decision | Status |
|---|---|
| Muted orange and pink, with blue as the complement where suitable | Owner |
| Give the theme a Chinese character | Owner |
| Palette from vintage Mallorca travel postcards, above all "Formentor Sunset" | Owner |
| Old-fashioned and high-fashion type and palettes, with a modern layout | Owner |
| Lion Rock, junk, bauhinia, tong lau and bus illustrations | Claude |
| No oversized first letters in stories | Claude, bug fix: 一 looked like a dash and names were split |

The postcards are a colour and mood reference only. Don't copy their artwork.

## Trivia (香港舊事)

| Decision | Status |
|---|---|
| Add Hong Kong trivia: bus routes and well-remembered history | Owner |
| Some bus questions on the routes of east Kowloon | Owner |
| 1950s to 1980s | Accepted |
| Mostly everyday life, with a few milestones | Accepted |
| No disasters, riots, politics or crime | Accepted |
| Easy enough to get about four in five right | Accepted |
| Start with 30 questions | Accepted |
| Conversation prompts after 20 of the answers | Claude |

Left out on purpose: a few sensitive subjects, listed in the private notes. Adding any of these is the owner's call.

## Looked into and not used

- **TVB's official YouTube drama channels** say they don't serve Hong Kong.
- **RTHK's 獅子山下 page** led to an error when checked.
- `DRAMAS` in `src/index.src.html` is ready for links. Add one only after confirming it plays in Hong Kong.

## Version 2 (24 December 2026)

| Decision | Status | Reason |
|---|---|---|
| More of every kind of content | Owner | The first version's was nearly used up |
| Accuracy above everything; an unproven question is dropped | Owner | |
| 疊牌 (tile matching) in three sizes: 36, 72 and 144 | Owner | |
| 鋤大D, 打麻雀, 象棋 and 天九, all four | Owner | |
| Publish once every test passes, keeping saved progress | Owner | |
| Follow the owner's design standard, read for an iPhone | Owner asked for the standard; the app list is Claude's reading of it | |
| Keep the first version's look, tidied into fixed sizes and colours, with a dark setting | Claude | The look was already chosen |
| Menu: 首頁, 故事, 舊事, 填字, 遊戲 | Claude | Six games need one door |
| A puzzle or question returns only after the whole bank is done | Claude | Repeats were the complaint |
| Two new serials: a family story (留一個茶位) and a gentle mystery (第三十七張照片) | Claude | |
| 詩詞填字, a third kind of fill-in | Claude | |
| New material comes first, the first version's questions last | Claude | Those have been seen |
| 打麻雀: Hong Kong rules, a win at any faan by default, three as a choice; see `docs/RULES.md` | Claude | |
| Every game can go back a step, never times, never scores against the reader | Claude, from the rule on pressure | |
| 麻雀配對 (both kinds) stays as the easy game | Claude | |
| Seven old questions reworded and two dropped after checking | Claude | Their pages did not bear them out |

## Movement (24 December 2026)

| Decision | Status | Reason |
|---|---|---|
| Add calm, easily understood movement throughout | Owner | The page was "generally devoid of animation" |
| Pieces travel slowly (about .45 s) from where they were | Claude | So that the eye can follow; no source found for a figure for older readers |
| The front-page drawings move once a visit (sun and junk, windows, bus, top tile) | Claude | It replaces the rule that nothing moves by itself; can be taken out alone (`scene` in `src/app.js`) |
| The computers wait longer: 鋤大D .9 s (was .7), 打麻雀 1 s (was .55), 象棋 .8 s (was .5) | Claude | Each play has to come to rest before the next |
| A second tap in the same place within .35 s is ignored when the first has changed the page | Claude | Two reviews: tapping twice could answer a question not yet seen |
| 香港舊事: 「不是這個，再選一次」 takes the place of 「第一題，共五題」 for a moment | Claude | Three reviews: as an added line it moved the answers from under the finger and pushed the last behind the menu |
| A wrong pair in 麻雀配對 settles down; the shake is gone. The seal no longer bounces | Claude | Mistakes are harmless; calm |
| Nothing loops. No movement while a story is read, except the paragraph being read aloud | Claude | |

## 聯絡, 25 December 2026

| Decision | By |
|---|---|
| Inside 每日一頁, with a sixth menu place and a block on the front page | Owner |
| Phone, WhatsApp and 微信; weather, YouTube and 999; photo and name | Owner |
| Names, numbers and photos are typed in on the phone and stay there | Owner |
| 微信 shows whom to look for, since no documented link to one person's chat was found | Owner |
| 緊急 999 at the top of 聯絡, on a page that asks first and has no address | Claude |
| People can be copied as text and pasted on another phone; changes only where ticked | Claude |
