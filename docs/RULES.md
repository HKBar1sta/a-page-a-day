# Game rules, as played in Hong Kong

Rules for four seats, one person and three computer players, with no stakes and no money.
Compiled 24 December 2026 from pages opened that day. There is no single official rulebook for
鋤大D, 天九 or 香港麻雀, so each part gives one "Default" to program and lists where sources differ.

Marks used:

- **[2+]** two or more independent sources opened agree.
- **[1]** one source only.
- **[choice]** sources differ or are silent; this file picks one so the program has a rule.
- **[from memory, not checked]** no source opened.

---

# Part 1. 鋤大D (Big Two)

## Default rules to program

1. Four players, one 52-card deck, no jokers. Each gets 13 cards, dealt one at a time. Play is anticlockwise (the next player is the one on your right). [2+]
2. Card ranks, high to low: 2, A, K, Q, J, 10, 9, 8, 7, 6, 5, 4, 3. [2+]
3. Suits, high to low: 葵扇 ♠, 紅心 ♥, 梅花 ♣, 階磚 ♦. So ♠2 is the highest single and ♦3 the lowest. [2+]
4. First hand of a session: the holder of ♦3 leads, and that first play must contain ♦3 (alone or inside a combination). [2+]
5. Later hands: the winner of the previous hand leads, with any legal play. ♦3 has no special role. [2+]
6. Legal plays [2+]:
   - 單 single card.
   - 對 (孖) pair of one rank.
   - 三條 three of one rank.
   - Five-card hands only: 蛇 (順子) straight, 花 (同花) flush, 俘虜 (葫蘆, 夫佬) full house, 四條 (鐵支) four of a kind plus any one card, 同花順 straight flush.
   - No other four-card or five-card shapes. No two pair. A bare four of a kind cannot be played.
7. A play is answered only by a play with the same number of cards that ranks higher. [2+]
8. Single: higher rank wins; same rank, higher suit wins. [2+]
9. Pair: higher rank wins; same rank, the pair holding the higher suit wins (the pair with ♠ beats the other). [2+]
10. Triple: higher rank wins. [2+]
11. Five-card types, low to high: 蛇 < 花 < 俘虜 < 四條 < 同花順. A higher type beats any hand of a lower type. [2+]
12. 蛇 (straight): five consecutive ranks, not all one suit. A and 2 may join only at the low end. Order, highest first [2+, see differences]:
    A-2-3-4-5 > 2-3-4-5-6 > 10-J-Q-K-A > 9-10-J-Q-K > 8-9-10-J-Q > 7-8-9-10-J > 6-7-8-9-10 > 5-6-7-8-9 > 4-5-6-7-8 > 3-4-5-6-7.
    Not straights: J-Q-K-A-2, Q-K-A-2-3, K-A-2-3-4.
13. Two straights of the same sequence: compare the suit of the highest card. [2+] For A-2-3-4-5 and 2-3-4-5-6 the "highest card" is the 2. [choice: follows from rank order 2 high; no source says it in words]
14. 同花順: same sequence order as rule 12; same sequence, higher suit wins. [2+]
15. 花 (flush): compare the highest card by rank (2 highest), then the second, third, fourth and fifth; if all five ranks match, the higher suit wins. [choice; sources differ, see below]
16. 俘虜: the higher three-of-a-kind wins; the pair does not matter. [2+]
17. 四條: the higher four wins; the fifth card does not matter. [2+]
18. Passing (「pass」) is always allowed when following, even if you could beat the play. A player who passed **may** play again when the turn comes back in the same round. [choice; sources differ]
19. When the other three all pass one after another, the played cards are cleared and the player who made the last play leads anything legal. A leader may not pass. [2+ for leading again; "may not pass" is from memory, not checked]
20. 頂大 (when the next player holds exactly one card) [2+]:
    - If single cards are being played and you choose to play, you must play your highest single.
    - If you are leading, lead a combination of two or more cards if you have one; if you lead a single, it must be your highest.
    - In a money game a player who ignores this and lets the next player go out pays for everyone (包賠). Here the program simply does not allow the illegal single.
    - Whether you may still pass while the next player has one card: allow it. [choice; no source forbids it clearly]
21. A player down to one card announces it (「Last card」). [2+]
22. The hand ends the moment one player plays their last card. That player wins; nobody gets to answer it. [1: pagat]
23. Gentle tally (optional, no money): each loser counts 1 point per card left; 10 to 12 cards count double; all 13 count triple. Lower is better. [2+]

## Where sources differ

**How 花 (flush) is compared.** The biggest split.
- By highest card (the Default): pagat: "Some play that the rank of a flush is determined by the rank of its highest card; the suit only becomes relevant if the highest cards are equal. ... This is the usual version played in Hong Kong." Cosmopolitan HK: 「會先比較數字最大的一張牌，如果相同則比較第二大，如此類推」.
- By suit first: pagat's main description: "A flush in a higher suit beats a flush in a lower suit, irrespective of the ranks of the cards." 神來也: 「若玩家的花色相同，則比較最大張數字」. 中文維基 says suit-first (its 版本一) may be the more widely supported because it is simple.
- 粵語維基 lists both: 「注意同花有2種計法。1) 以花色來計算等級… 2) 以5隻中點數最大嘅作等級比較」.
- When ranks tie, the next step also differs: compare the second card (粵語維基, Cosmopolitan) or go to suit at once (pagat: "the suit only becomes relevant if the highest cards are equal"). Offering a setting "花鬥花色 / 花鬥點數" is worth it.

**Which straights exist and which is highest.** 中文維基 lists eight versions.
- Default (A2345 top): pagat, "Hong Kong Big Two": "The highest straight or straight flush is A2345, then 23456, TJQKA, 9TJQK, and so on down to 34567 (lowest)." 神來也: 「A2345> 23456>10JQKA>910JQK >8910JQ > 78910J >678910 > 56789 >45678 > 34567」. 中文維基 版本一 matches. Cosmopolitan HK: 「最大蛇仔組合：A2345」.
- pagat also reports another HK view: "twos and threes are never consecutive, so that the highest type of straight is 2-A-K-Q-J and the lowest is 7-6-5-4-3. Karl Boehnker tells me that this version is the most common one in Hong Kong."
- Other 中文維基 versions make 23456 the highest (版本七: 「因此A2345為最小蛇，第二小蛇為34567，而23456為最大蛇」) or 10JQKA the highest (版本二).

**Passing.**
- pagat: "Passing does not prevent you from playing when your turn comes round again."
- 中文維基: 「沒有牌值更高的牌時，該玩家說「過」或「pass」，之後在該輪不可再出牌。」

**Clubs and diamonds.** pagat: "Some players in Taiwan and a few in Hong Kong interchange clubs and diamonds."

**Who leads later hands.** pagat's basic description has ♦3 lead every deal; its Hong Kong section says "The second and subsequent deals are begun by the winner of the previous deal", as does 粵語維基 (「由上局贏家行頭話事」).

**Extras reported by one source, left off by default.**
- 一條龍 (13 different ranks) wins at once: pagat ("some play"); 神來也 treats it as an unbeatable 13-card play.
- "The deal cannot be won by playing a single 2 as your last card." (pagat, Hong Kong section.)
- Triples banned: 中文維基 「某些地區不允許」.
- 四條 or 同花順 cutting singles or pairs: reported for Taiwan, not Hong Kong.

## Sources

- pagat, Big Two: https://www.pagat.com/climbing/bigtwo.html
- 中文維基百科, 鋤大弟: https://zh.wikipedia.org/zh-hk/%E9%8B%A4%E5%A4%A7D
- 粵語維基百科, 鋤大弟: https://zh-yue.wikipedia.org/wiki/%E9%8B%A4%E5%A4%A7D
- Cosmopolitan HK, 鋤大弟玩法教學: https://www.cosmopolitan.com.hk/lifestyle/how-to-play-deuces
- 神來也鋤大D, 遊戲規則 (a game operator's help page): https://www.gamesofa.com/bigtwod/?op=rule_guide&topic=list2_2

---

# Part 2. 天九 (Tien Gow), four players

## The 32 tiles

Red pips: every 1 and every 4 is red; all other pips are white (drawn dark on a light tile), except 6-6, which has 3 red and 3 white pips on each end. [2+: pagat, English Wikipedia] The counts below were worked out from that rule; they give exactly 13 tiles with no red, which matches pagat's figure.

### 文子 (civil): 11 kinds, two of each, 22 tiles. Highest first. Order is by tradition, not pips. [2+]

| Rank | 名稱 | Pips | Total | Red pips per tile |
|---|---|---|---|---|
| 1 | 天 | 6-6 | 12 | 6 |
| 2 | 地 | 1-1 | 2 | 2 |
| 3 | 人 | 4-4 | 8 | 8 |
| 4 | 和 (鵝) | 1-3 | 4 | 1 |
| 5 | 梅花 | 5-5 | 10 | 0 |
| 6 | 長三 (長衫) | 3-3 | 6 | 0 |
| 7 | 板凳 | 2-2 | 4 | 0 |
| 8 | 斧頭 (虎頭) | 5-6 | 11 | 0 |
| 9 | 紅頭十 (屏風) | 4-6 | 10 | 4 |
| 10 | 高腳七 | 1-6 | 7 | 1 |
| 11 | 伶冧六 (銅錘六) | 1-5 | 6 | 1 |

### 武子 (military): 10 single tiles. Highest first. Two tiles of the same rank are equal. [2+]

| Rank | 名稱 | Tiles (red pips) |
|---|---|---|
| 1 | 九 (雜九) | 3-6 (0), 4-5 (4) |
| 2 | 八 (雜八) | 2-6 (0), 3-5 (0) |
| 3 | 七 (雜七) | 2-5 (0), 3-4 (4) |
| 4 | 大頭六 (大雞、大么) | 2-4 (4) |
| 5 | 五 (雜五) | 1-4 (5), 2-3 (0) |
| 6 | 三雞 (細么、丁三) | 1-2 (1) |

## Default rules to program

1. Four players, the 32 tiles above, 8 tiles each. Play is anticlockwise. [2+]
2. The first 莊 (dealer) is chosen by lot or dice and leads. After that the winner of a round is the next 莊 and leads (飛莊). [2+]
3. A lead is one of nine shapes. A trick can only be won by a tile group of the **same shape** as the lead. [2+]

| Shape | Contents | Ranking inside the shape, high to low |
|---|---|---|
| 單文 | one civil tile | 天 地 人 和 梅花 長三 板凳 斧頭 紅頭十 高腳七 伶冧六 |
| 單武 | one military tile | 九 八 七 大頭六 五 三 |
| 文對 (孖) | two identical civil tiles | 雙天 雙地 孖人 孖和 孖梅 孖長 孖板 孖斧 孖紅頭 孖高腳 孖伶冧 |
| 武對 | the two military tiles of one total | 九對 > 八對 > 七對 > 五對 |
| 文武對 | one civil + one matching military | 天九 > 地八 > 人七 > 和五 |
| 三文 | two 天/地/人/和 + one matching military | 三文天九 > 三文地八 > 三文人七 > 三文和五 |
| 三武 | one 天/地/人/和 + both matching military | 三武天九 > 三武地八 > 三武人七 > 三武和五 |
| 四 (四大賀) | civil pair + both matching military | 四天九 > 四地八 > 四人七 > 四和五 |
| 至尊 | 大頭六 2-4 + 三雞 1-2 | only one |

4. "Matching" means 天 with a 九, 地 with an 八, 人 with a 七, 和 with a 五. No other mixtures exist. [2+]
5. 至尊 led is unbeatable and wins the trick. 至尊 held when someone else leads beats nothing; its tiles can only be played as discards or singly. It is not a 武對. [2+]
6. Each of the other three, in turn, plays the **same number of tiles** as the lead. They either 打 (beat the best play so far, face up) or 墊 (discard face down, any tiles at all). [2+]
7. There is no duty to follow suit and no duty to beat. A player who could beat may still discard. [2+]
8. To beat, a play must be the same shape and strictly higher. An equal play does not beat; the earlier one holds. [2+]
9. Discards are hidden: the program must not show or let computer players use the faces of discarded tiles. [2+]
10. The best play takes the trick and leads next. [2+]
11. Count 棟 (戙): one 棟 per tile in the winning play, so a single is 1 棟, a pair 2, a triple 3, a four 4. Eight 棟 per round. [2+]
12. **結:** the winner of the last trick wins the round, however many 棟 others have. [2+]
13. **No 棟, no 結:** if the last trick is a single tile, a player who has taken no trick before it must discard and cannot win it. (So the winner ends with at least 2 棟.) If the last trick is a pair or more, a player with no 棟 may still win it. [2+]
14. Ordinary tally (played here as points, not money): 4 棟 is break even (歸本). Each of the three who did not 結 scores their 棟 minus 4; a player with no 棟 scores −5 instead of −4. The 結 winner scores the opposite of the three added together, so the round sums to zero. [2+]

Gentle default: leave out everything below (dealer doubling, bonuses, instant wins). The screen needs only "各人攞咗幾多棟" and who 結.

## Where sources differ, and optional rules

- **莊 doubling.** 中文維基 and a Hong Kong blog: the dealer's results count double, then ×3, ×4 while the dealer keeps winning. pagat: doubled, with rising multipliers as "A local variation in Hong Kong". navpil: the rising multiplier is optional. [choice: off]
- **贏過 4 棟.** 中文維基 calls 5 or 6 棟 without 結 「入一」「入二」 and the player receives from the winner. Same arithmetic as rule 14.
- **結 with a strong play.** 中文維基: 至尊 to finish doubles (包尊結); a four-tile group to finish counts ×4 (包四結); taking all eight 棟 counts ×2 or ×4 (七支／八支); finishing with 三雞 or 銅錘六 doubles (么結). pagat: the end-of-round result is doubled if the last trick is won by "Any quartet", "The Gee Joon" or "The singleton Little Three". Neither gives a special bonus for finishing with an ordinary pair, except that 中文維基 counts a pair finish with all eight 棟 as 八支.
- **么結被擒.** 中文維基: a 三雞 finish beaten by 大頭六, or a 銅錘六 finish beaten by 高腳七, makes the loser pay for everyone (「包賠」). pagat describes only the 大頭六／三雞 case.
- **至尊 bonus when led.** pagat: "immediately collects two points from each other player". 中文維基: 閒家 pay 2 棟 and 莊 pays 4 (「尊錢」). Four-tile leads similarly collect 4 (賀四; pagat and 中文維基).
- **文尊.** 中文維基: an optional rule where 雙伶冧六 is a second supreme that only 孖高腳 can beat; 「文尊非一般標準牌例」. A commenter's family plays it as an ordinary pair. [choice: off]
- **例牌** (hands that win on the deal: 一頂紅 = exactly one red pip in the hand, 素一色 = no red at all, and others): 中文維基 calls them non-standard advanced rules; pagat: "not used in all gaming groups". [choice: off]
- **Splitting groups when leading.** One Hong Kong blog states 「祇可拆打，不可拆出」: a player holding a combination may split it to answer a lead but not when leading. [1; choice: off]
- **Old form.** Historically only pure pairs existed; mixed and multi-tile groups are later (navpil, English Wikipedia).

## Sources

- pagat, Tien Gow (Joe Celko with Anthony Kam of Hong Kong): https://www.pagat.com/domino/trick/tiengow.html
- pagat, Chinese dominoes (colours): https://www.pagat.com/domino/chinese.html
- 中文維基百科, 天九: https://zh.wikipedia.org/zh-hk/%E5%A4%A9%E4%B9%9D
- English Wikipedia, Tien Gow: https://en.wikipedia.org/wiki/Tien_Gow
- English Wikipedia, Chinese dominoes: https://en.wikipedia.org/wiki/Chinese_dominoes
- navpil, Tien Gow: https://navpil.github.io/gupai/tien-gow.html
- happiness Lai, 天九 (Hong Kong blog; much of its wording matches 中文維基, so not counted as independent where it does): https://happiness486.com/2021/05/20/%E5%A4%A9%E4%B9%9D/
- Alone in the Fart, 天九入門（一） (tile names and ranks, with a reader's family rules in the comments): https://aloneinthefart.blogspot.com/2009/02/blog-post_04.html

---

# Part 3. 香港麻雀 (Hong Kong old style, 清章／廣東牌)

## Default rules to program

### Tiles, seats, deal
1. 144 tiles: 萬, 筒, 索 numbered 1 to 9, four of each (108); 東南西北 and 中發白, four of each (28); 8 花 (春夏秋冬, 梅蘭菊竹). Without flowers, 136 tiles. Default: play with flowers. [2+]
2. Four seats 東 南 西 北 in anticlockwise turn order. 東 is 莊. 下家 is on your right and plays after you; 上家 on your left. [2+]
3. Flower numbers match seats: 1 = 東 (春, 梅), 2 = 南 (夏, 蘭), 3 = 西 (秋, 菊), 4 = 北 (冬, 竹). [2+]
4. Deal 13 tiles each; 東 takes a 14th and discards first without drawing. (At a real table: wall of 18 stacks a side, dice, three rounds of four tiles, then 跳牌. A program only needs a shuffled wall.) [2+]
5. 補花: every flower is set aside face up and replaced from the back of the wall, starting with 東 and going round, repeating until no one holds a flower. A flower drawn later is treated the same. [2+]

### A turn
6. Draw from the front of the wall, then discard one. Discards stay face up in the middle. [2+]
7. 上 (chow): only the **discard of your 上家** (the player before you), to complete three in a row in one suit. [2+]
8. 碰 (pong): any player's discard, with a pair in hand. [2+]
9. 槓 (kong), replacement tile from the back of the wall, then discard [2+]:
   - 明槓: three in hand plus another's discard.
   - 加槓: add the fourth tile to your own 碰, on your own turn.
   - 暗槓: four in hand, on your own turn. In Hong Kong all four are shown.
   - A discard matching your already exposed 碰 cannot be 槓-ed. [1: HKMA]
   - No 暗槓 or 加槓 straight after taking a tile by 上 or 碰. [1: HKMA]
10. After a claim the turn passes on from the claimer; players in between are skipped. [2+]
11. Priority on one discard: 食糊 > 碰 or 槓 > 上. [2+]
12. Two or more can win on the same discard: only the first in turn order after the discarder wins (截糊). [choice; sources differ]

### Winning
13. Winning shape: four sets (順子, 刻子 or 槓) plus one pair (眼). The one special shape is 十三么. Seven pairs is not a winning hand. [2+]
14. The hand must reach the minimum faan: **三番起糊** (standard) or **雞糊** (0 faan allowed; offer as the gentle setting). [2+]
15. 上限 (limit): 10 faan (滿糊／爆棚). [2+; 8 and 13 also used]
16. When a hand can be read two ways, take the reading with more faan. [2+]
17. 搶槓: a tile added by 加槓 may be taken to win. A 暗槓 can be robbed only by 十三么. [2+]
18. 過水: if you pass a winning discard, you may not win on that same tile from another player's discard before your own next draw. Self-draw is unaffected; 上 and 碰 are unaffected. [choice, from HKMA; sources differ]

### End of hand and match
19. Draw every tile: no dead wall (摸到尾). If the last tile is drawn and the discard after it is not won, the hand is drawn (流局); nobody scores. [2+; see differences]
20. 莊 stays (連莊) after winning or after a drawn hand; otherwise the seat passes to the next player. [choice; sources differ on drawn hands]
21. 圈: 東, 南, 西, 北. A round wind lasts until all four seats have been 莊 and passed it on. A full game is four 圈. Offer shorter games of one 圈. [2+ for the structure; the short option is a choice]

## Default faan table

| Pattern | 中文 | Faan | Note |
|---|---|---|---|
| Chicken hand | 雞糊 | 0 | wins only if the minimum is 0 |
| All sequences | 平糊 | 1 | four 順子; any pair; any wait [choice] |
| Self-draw | 自摸 | 1 | |
| Concealed hand | 門前清 | 1 | no 上, 碰 or 槓 of any kind, including 暗槓 |
| No flowers | 無花 | 1 | |
| Own flower | 正花 | 1 each | own-number flower; own-number season counts separately |
| Full set of flowers or seasons | 一台花 | 2 | includes the 正花 in that set |
| Dragon set | 中／發／白 | 1 each | |
| Seat wind set | 門風 | 1 | |
| Round wind set | 圈風 | 1 | seat and round the same wind: 2 in all |
| Robbing a kong | 搶槓 | 1 | |
| Win on kong replacement | 槓上開花 (槓上自摸) | 1 | plus 自摸, so 2 in all |
| Last tile of the wall, self-drawn | 海底撈月 | 1 | plus 自摸 |
| Mixed one suit | 混一色 | 3 | one suit plus honours |
| All triplets | 對對糊 | 3 | |
| Terminals and honours, all triplets | 花么九 | 4 | includes 對對糊 |
| Small three dragons | 小三元 | 5 | includes the two dragon sets |
| Small four winds | 小四喜 | 6 | [choice; HKMA counts it as a limit hand] |
| Pure one suit | 清一色 | 7 | replaces 混一色 |
| Big three dragons | 大三元 | 8 | includes the three dragon sets |
| Seven flowers | 花糊 | 3 | may be declared at once; no extra 自摸 |
| All eight flowers | 大花糊 (八仙過海) | 8 | may be declared at once [choice; HKMA 10] |

**Limit hands (10, nothing added on top):** 字一色, 清么九, 大四喜, 坎坎糊 (four concealed triplets; won by self-draw, or on a discard only when the discard completes the pair), 九子連環 (concealed 1112345678999 in one suit plus any tile of it), 十八羅漢 (four 槓), 十三么, 天糊 (莊 wins with the opening 14), 地糊 (win on 莊's first discard). [2+ for each pattern; the value 10 follows HKMA]

### What combines
- Add every pattern that applies, unless one is inside another. [2+]
- Already included, never added again: 清一色 replaces 混一色; 花么九 includes 對對糊; 小三元 and 大三元 include their dragon sets; 一台花 includes that set's 正花; 坎坎糊 includes 對對糊 and 門前清; 十三么 and 九子連環 include 門前清.
- 對對糊 and 平糊 cannot both occur.
- 對對糊 stacks with 混一色 (6) or 清一色 (10). Seat, round and dragon sets stack with 混一色 and 對對糊.
- Limit hands take no flower, wind, 自摸 or other additions.

### Points without money (optional)
半辣上 by faan 0 to 10: 1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128. Winner on a discard: the discarder alone gives the points (全銃). Self-draw: each of the other three gives half, so the winner gets 1.5 times. [2+: English Wikipedia, mahjonghouse; HKMA uses the same curve on a different base] A gentle screen can show faan only. Leave 包牌 penalties out.

## Where sources differ

- **門前清 with flowers.** Default counts it (中文維基, Cosmopolitan HK, mahjonghouse, HKMA's GGHK tournament rules). HKMA's general rules mark it 「「無花」規則限定」, that is, only when flowers are not used.
- **平糊.** HKMA: 「手牌有四個順子﹐沒有坎/槓。（以番子做眼或叫單扉均可算平糊。）」 mahjonghouse: 「四組順子，眼不是三元牌、門風或圈風，並以兩頭聽食糊（不可單吊、坎張或邊張）。」
- **Several winners.** mahjonghouse: 「由出牌者之後最先輪到的一家食（截糊）」. GGHK tournament rules: 「兩家或以上同時喊「食」﹐可以同時食出，稱為「雙響/三響」。」 中文維基 lists 一炮多響 as what 「有些玩家」 do.
- **過水.** HKMA: 「在同巡內（即下一次摸牌前）不能食跟張牌，但碰牌及上牌則沒有此限制」. 中文維基 also bars other tiles of the same wait, and 碰 of a tile just passed; it notes the rule is often not applied, or lifted when the later tile is worth more faan. mahjonghouse's house game: 「不設過水」.
- **Dealer after a draw.** 中文維基 and mahjonghouse: 莊 stays. HKMA: 「流局時莊家不會連莊」, and its preliminary rounds have no 連莊 at all. 中文維基 adds that many players pass the deal on to speed up.
- **Dead wall.** HKMA, mahjonghouse: draw to the last tile. Some tables stop with 7 or 8 stacks (中文維基) or 14 tiles (mahjonghouse, as a variant) left.
- **Faan values.** 小四喜: 6 (中文維基, English Wikipedia, Cosmopolitan, mahjonghouse) or limit (HKMA). 坎坎糊: limit (HKMA, mahjonghouse) or 8 (中文維基 list, Cosmopolitan). 槓上槓 (winning after two kongs in a row): 8 (中文維基, English Wikipedia, Cosmopolitan) or limit (HKMA); in the default it is simply 自摸 plus 槓上開花 unless you add it. 花么九: 1 plus 對對糊 3 = 4, though the English Wikipedia table gives the pattern 1.
- **坎坎糊 with 暗槓.** HKMA: 「不可有槓」. mahjonghouse allows concealed kongs.
- **海底撈月.** HKMA: only the self-drawn last wall tile. English Wikipedia also counts a win on the last discard; mahjonghouse calls that 海底炮, 1 faan.
- **花上自摸** (winning on a flower replacement): mahjonghouse 1 faan; HKMA says a flower replacement is an ordinary 自摸. Default: ordinary 自摸.
- **Flower wins.** 8 flowers: 8 (中文維基, mahjonghouse), 10 (HKMA) or 13 (English Wikipedia, as a custom). Some tables do not play 花糊.
- **Limit.** 10 (HKMA, mahjonghouse), 8 or 10 (Cosmopolitan), up to 13 (English Wikipedia, 中文維基).
- **Minimum.** 中文維基: the old habit was 雞糊起糊 with a 4-faan top (「雞四」); 三番起糊 is now usual.
- **Old 二二制.** 混一色 and 對對糊 2 faan, 清一色 4 or 5: an older, mostly village count (中文維基).
- **Table rules some add:** 七對子, 一條龍 and similar (中文維基 calls them custom); 食換 penalty (HKMA forbids discarding the same tile, or the matching end, right after 碰 or 上); 包牌.

## Sources

- 香港麻雀協會, 香港麻雀總例 (primary for Hong Kong practice): https://www.hkmahjong.org/rules → https://docs.google.com/document/d/1TgdYpE_5Qiht_lBco3BqN_ijZJDRWugwzRzv946raq0/edit
- 香港麻雀協會, GGHK 十三張清張麻雀規則 (tournament, 2023): https://gghk-assets.oss-cn-shanghai.aliyuncs.com/assets/pdf/GGHK-Classical-Hong-Kong-Mahjong-Rulebook-CN.pdf
- 中文維基百科, 香港麻雀: https://zh.wikipedia.org/zh-hk/%E9%A6%99%E6%B8%AF%E9%BA%BB%E5%B0%87
- 中文維基百科, 香港麻雀食糊列表: https://zh.wikipedia.org/zh-hk/%E9%A6%99%E6%B8%AF%E9%BA%BB%E9%9B%80%E9%A3%9F%E7%B3%8A%E5%88%97%E8%A1%A8
- English Wikipedia, Hong Kong mahjong scoring rules: https://en.wikipedia.org/wiki/Hong_Kong_mahjong_scoring_rules
- Cosmopolitan HK, 麻雀玩法: https://www.cosmopolitan.com.hk/lifestyle/how-to-play-mahjong
- 麻雀館 (a game's rule pages): https://mahjonghouse.app/zh-hant/rules and https://mahjonghouse.app/zh-hant/scoring
- mahjonglogbook, 香港麻雀番數表: https://mahjonglogbook.com/guides/hong-kong-mahjong-scoring-table/

pagat has no Hong Kong rules page; its Mah Jong page is only a general introduction.

---

# Part 4. 象棋 (Chinese chess)

Article numbers below are from the World Xiangqi Federation's World Xiangqi Rules (2018, English). That PDF is a scan; the pages quoted were read as images.

## Default rules to program

### Board and start
1. 9 files by 10 ranks; pieces stand on the 90 intersections. A 河 (river) lies between the 5th rank of each side. Each side has a 九宮 (palace): files 4 to 6, its own ranks 1 to 3, with two diagonals. [WXF 1.1; 2+]
2. Each side has 16 pieces. 紅: 帥, 仕×2, 相×2, 俥×2, 傌×2, 炮×2, 兵×5. 黑: 將, 士×2, 象×2, 車×2, 馬×2, 砲×2, 卒×5. (Many sets print 車 馬 for both colours.) [WXF 1.2 for names and numbers]
3. Start, counting files 1 to 9 from left to right and ranks from the player's own edge: rank 1 = 車 馬 相 仕 帥 仕 相 馬 車; 炮 on files 2 and 8 of rank 3; 兵 on files 1, 3, 5, 7, 9 of rank 4. The other side mirrors it. [WXF 1.4 diagram; 2+]
4. 紅 moves first; sides alternate. [WXF 4.1]

### Moves (a piece never lands on its own side's piece; landing on an enemy piece captures it)
5. 帥／將: one point up, down or sideways, inside the palace. [WXF 2.1]
6. 仕／士: one point diagonally, inside the palace, along its lines. [WXF 2.2]
7. 相／象: exactly two points diagonally; never crosses the river. Blocked if the point in between is occupied (塞象眼). [WXF 2.3]
8. 車: any distance in a straight line, no jumping. [WXF 2.4]
9. 馬: one point straight, then one diagonally outward. Blocked if the first, straight point is occupied by either side (蹩馬腳). [WXF 2.5]
10. 炮／砲: moves like 車 when not capturing. To capture, exactly one piece of either side (炮架) must stand between it and the target. [WXF 2.6]
11. 兵／卒: one point forward. After crossing the river, forward or sideways. Never backward; no promotion. [WXF 2.7]
12. 王不見王: the two generals may not face each other on a file with nothing between. A move that leaves them so is illegal. [WXF 2.9]

### Check and result
13. A player may not make or leave a move that lets their general be taken; a 將軍 (check) must be answered. [WXF 2.10]
14. 將死 (checkmate) loses. [WXF 3.1.A.I]
15. **困斃 (stalemate: no legal move, not in check) also loses.** This differs from Western chess. [WXF 2.11, 3.1.A.II; 2+]
16. **長將 (perpetual check) is not allowed:** a player who keeps checking so that the position repeats three times must change the move, or loses. If both sides check perpetually, draw. [WXF 19.8, 20.1]
17. Other repetition with no forbidden play by either side: draw when the same position has occurred four times. [WXF 3.2.B]
18. 長捉 (perpetually chasing one unprotected piece) is also forbidden, with many exceptions (a general or soldier may chase; chasing a piece of the same kind is a draw; and so on). [WXF 19.10, 20.3 to 20.9] A gentle program may apply only rules 16, 17 and 19. [choice]
19. 50 moves by each side without a capture: draw. [WXF 3.2.D]

Program suggestion [choice]: simply do not offer the move that would make a third repetition by continuous check, and tell the player why in plain words. Tournament matters (clocks, 摸子走子, scoring of moves) are left out.

## Where sources differ

No disagreement was found on how the pieces move or on 困斃 being a loss.

- **Repetition** is where rulebooks differ. WXF and the Asian Xiangqi Federation each have their own detailed repetition rules; the AXF page describes its set as one that "serves to prevent endless repetition of moves in a xiangqi competition". The AXF text was not opened, so any difference in detail is not recorded here.
- **Casual play** often only bans endless checking; pychess states the loss for perpetual check "after three repetitions" and the same duty to stop for chasing.
- **Hong Kong Chinese Chess Association:** its own rules page could not be reached, so nothing here rests on it. Hong Kong's use of the Asian and World rules is from memory, not checked.

## Sources

- World Xiangqi Federation, World Xiangqi Rules 2018: https://www.wxf-xiangqi.org/images/wxf-rules/2018_World_XiangQi_Rules_English2018.pdf
- 中文維基百科, 象棋: https://zh.wikipedia.org/zh-hk/%E8%B1%A1%E6%A3%8B
- pychess, Xiangqi: https://www.pychess.org/variants/xiangqi
- Asian Xiangqi Federation, about AXF rules: https://asianxiangqi.org/English/AXFrulesEng.htm
