# Content

**None of the Chinese has been checked by a fluent reader yet.** Claude wrote all of it.

## Data formats (`src/content.js`)

| Name | Format |
|---|---|
| `SERIAL_1`, then `SERIALS` | `{id, title, intro, eps:[{t, p:[paragraphs], q, o:[two guesses], a:index}]}`; the last episode has no guess. The first serial has no `id`, because progress in it was saved before ids existed. New serials go at the end |
| `TALES` | `{id, t, s, p}`; `id` is part of the address |
| `IDIOMS`, `SAYINGS` | `[phrase, missing position from 0, "three wrong characters", meaning]` |
| `POEMS` | The same, then title, poet and dynasty |
| `TRIVIA` | `[question, answer, [three wrong], explanation, prompt or ""]` |
| `TERM_NOTE` | One line per solar term, starting from 小寒 |
| `FEST` | `[name, lunar month, lunar day]`; 清明 and 冬至 are added in code |

`python3 tools/test.py content` prints how many of each there are and checks their form.

Leave paragraph arrays in the `p: [ ... ]` form and don't use `]` inside them, because the build relies on it to skip story text when choosing font characters.

**Order and repeats.** Each bank is dealt five at a time in the order of the file, items not yet done first; nothing returns until the whole bank has been done. Put new items at the front so they are met first. The page remembers an item by its first field, so rewording it makes it new again.

## Writing rules

- Short sentences, formal written Chinese, no slang in instructions.
- Wrong answers must be plausible but clearly wrong. **Check that none makes a real variant.** These were removed for that reason: 龍虎精神, 春風滿臉, 如龍得水, 天長地遠, 針無兩頭尖, 泥菩薩過河, 一竹竿, 一個蘿蔔一個洞, 家合萬事興.
- A question must not contain its own answer.
- Folk tales are told as legend (相傳).
- Keep the tone warm. Avoid deaths and disasters as entertainment.

## 《制水的夏天》 story notes

Sham Shui Po, June 1963 to June 1964, during water rationing.

- **秀蓮**, 19, from Cheung Chau, works in a plastic-flower factory. Her late mother left her a handkerchief embroidered with 容.
- **容姑**, fourth floor, a retired domestic worker (媽姐) from Shunde who vowed never to marry (自梳女). She was sworn sisters with 秀蓮's mother, 何月嫦.
- **家明**, repairs radios on the ground floor and kept the returned letters.
- **福嬸**, the landlady, also from Shunde.
- Thread: words left unsaid too long. It ends with rain, lychees and 「自己的話，要自己說」.
- Running line: 「樓下閂水喉呀！」

The historical setting was looked up on 24 December 2026: four hours of water every four days from 1 June 1963; typhoon rain in late May 1964; then relief by steps, not at once. Episode 8 was corrected to say so.

## 《留一個茶位》 (`teahouse`)

Hung Hom, August to the winter solstice of 1977. 梁小滿, 18, works at the family tea house, where one seat is kept empty. Her uncle 國樑 left in 1958 over a lost recipe; her father 國棟 had spoiled it and never said so. Thread: say it before it is too late (「日日要餵，莫等得閒」).

## 《第三十七張照片》 (`photo37`)

Yau Ma Tei, October to December 1982. 佩珊 of a photo studio and 文傑, a teacher, develop a film from 1970. 樂叔 and 林老師 each waited at "the big clock" of the Star Ferry: he in Tsim Sha Tsui, whose clock had been silent since 1950; she in Central, whose clock chimed every quarter. The clues (the silent clock, the counted chimes, the flat-topped tower, the watch seen in glass) are planted before the answer.

## Trivia confidence

`trivia-sources.md` gives, for each answer, the pages it rests on with a quotation, and a rating. Each new question was written with sources by one agent and answered again by another that was not shown the answer. If the reader's own memory disagrees with an answer, take that seriously and check again.
