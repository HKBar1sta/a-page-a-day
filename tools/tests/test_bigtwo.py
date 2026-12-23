"""Tests for 鋤大D. PAGE=<built page> to test another file; otherwise it builds shots/bigtwo.html.
The rules are written a second time here, in Python, so that the game is not checked against itself."""
import itertools, json, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
RANKS, SUITS = "3456789TJQKA2", "dchs"
DECK = [r + s for r in RANKS for s in SUITS]
STRAIGHTS = ["34567", "45678", "56789", "6789T", "789TJ", "89TJQ", "9TJQK", "TJQKA", "23456", "A2345"]  # low to high
SEED = """(()=>{let s=%d;Math.random=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();"""
fails = []


def check(name, ok, detail=""):
    print(("ok    " if ok else "WRONG ") + name + (f": {detail}" if detail and not ok else ""), flush=True)
    if not ok:
        fails.append(name)


# ---------- the rules, a second time ----------
def rank(c): return RANKS.index(c[0])
def suit(c): return SUITS.index(c[1])
def order(c): return rank(c) * 4 + suit(c)


def strength(cards, by_flush=0):
    """A tuple that compares as the plays do; its first number is the number of cards. None: not a play."""
    cards = sorted(cards, key=order)
    n, counts = len(cards), sorted((sum(c[0] == r for c in cards), RANKS.index(r)) for r in {c[0] for c in cards})
    if n == 1 or n == 2 and len(counts) == 1:
        return n, order(cards[-1])
    if n == 3 and len(counts) == 1:
        return n, rank(cards[0])
    if n != 5:
        return None
    flush = len({c[1] for c in cards}) == 1
    run = next((i for i, r in enumerate(STRAIGHTS) if set(r) == {c[0] for c in cards}), None)
    if run is not None:
        return 5, 4 if flush else 0, run, suit(cards[-1])
    if flush:
        ranks = [rank(c) for c in reversed(cards)]
        return (5, 1, suit(cards[0]), *ranks) if by_flush else (5, 1, *ranks, suit(cards[0]))
    if [n for n, _ in counts] == [2, 3]:
        return 5, 2, counts[1][1]
    if [n for n, _ in counts] == [1, 4]:
        return 5, 3, counts[1][1]
    return None


def all_legal(v):
    """Slow: every set of cards in the hand is tried."""
    hand, play = v["hand"], v["play"]
    out, every = set(), [c for n in (1, 2, 3, 5) for c in itertools.combinations(hand, n)]
    plays = [(c, strength(c, v["byFlush"])) for c in every]
    combo = any(s and len(c) > 1 for c, s in plays)
    for c, s in plays:
        if not s or v["opening"] and "3d" not in c:
            continue
        if play:
            old = strength(play["cards"], v["byFlush"])
            if s[0] != old[0] or s <= old:
                continue
        if len(c) == 1 and v["counts"][(v["seat"] + 1) % 4] == 1 and (not play and combo or order(c[0]) < max(map(order, hand))):
            continue
        out.add(frozenset(c))
    return out


def referee(s):
    """Replays a whole deal by the rules. Returns the winner, or what went wrong."""
    hands, turn, play, passes, opening = [set(h) for h in s["dealt"]], s["leader"], None, 0, s["first"]
    for i, move in enumerate(s["log"]):
        if move:
            v = dict(hand=sorted(hands[turn]), play=play and {"cards": play}, counts=[len(h) for h in hands], seat=turn, opening=opening, byFlush=s["flush"])
            if frozenset(move) not in all_legal(v):
                return f"illegal play {move} at {i}"
            hands[turn] -= set(move)
            play, passes, opening = move, 0, False
            if not hands[turn]:
                return turn if i == len(s["log"]) - 1 else "went on after the end"
        else:
            if not play:
                return f"passed when leading at {i}"
            passes += 1
            if passes == 3:
                play, passes = None, 0
        turn = (turn + 1) % 4
    return "did not end"


# ---------- the page ----------
LIB = "const g=GAMES.bigtwo,L=g.lib;"
# One deal by four computers, from a new state. The page's own timers are off.
DEAL = """window.checked=window.checked||0;window.lost=window.lost||0;const deal=()=>{const s=g.k.s;let n=0;while(!s.over){if(++n>220)throw Error('endless');const t=L.table(s);s.log.push(L.decide(L.view(s,t.turn,t)));
const u=L.table(s),all=[...u.hands.flat(),...s.log.flat()];checked++;if(all.length!==52||new Set(all).size!==52)lost++;s.over=u.winner!==null}return s};"""


def page(width=390, height=660, seed=1, init="", size=0, quick=True, dark=False):
    from browser import Page
    p = Page(width, height, init=SEED % seed + f"try{{localStorage.setItem('mryy.size','{size}')}}catch(e){{}}" + init, dark=dark)
    p.goto(Path(os.environ["PAGE"]).resolve().as_uri() + "#/game/bigtwo")
    if quick:
        p.js("void(pace=0)")
    return p


def lib(p, code, *args):
    return p.run(LIB + code.replace("ARG", json.dumps(args[0] if args else None)))


def no_errors(p, where):
    check(f"no script errors ({where})", p.errors() == [] and "這一局出了問題" not in p.text(), p.errors())


def part_rules():
    p = page()
    p.js("stopTimers()")
    beat = lambda pairs, by=0: p.run(LIB + f"return {json.dumps(pairs)}.map(([a,b])=>[L.beats(a,b,{by}),L.beats(b,a,{by})])")
    cards = lambda s: s.split()
    worked = {
        "single: rank": ("4d", "3s"), "single: suit": ("7h", "7c"), "single: 葵扇二 beats all": ("2s", "2h"), "single: 二 over A": ("2d", "As"),
        "pair: rank": ("4d 4c", "3h 3s"), "pair: the one with 葵扇": ("9d 9s", "9c 9h"), "triple: rank": ("2d 2c 2h", "Ac Ah As"),
        "straight: 34567 suit of the 7": ("3d 4d 5d 6d 7s", "3s 4s 5s 6s 7h"), "straight: A2345 suit of the 2": ("Ad 2s 3d 4d 5d", "As 2h 3s 4s 5s"),
        "straight: 23456 suit of the 2": ("2h 3d 4d 5d 6d", "2c 3s 4s 5s 6s"), "straight: 10JQKA suit of the A": ("Td Jd Qd Kd As", "Ts Js Qs Ks Ah"),
        "flush over straight": ("3d 4d 5d 6d 8d", "As 2d 3s 4s 5s"), "full house over flush": ("3d 3c 3h 4d 4c", "2s As Ks Qs Ts"),
        "four over full house": ("3d 3c 3h 3s 4d", "2d 2c 2h As Ah"), "straight flush over four": ("3d 4d 5d 6d 7d", "2d 2c 2h 2s As"),
        "full house: by the three": ("4d 4c 4h 3d 3c", "3h 3s 3c 2d 2c"), "four: by the four": ("5d 5c 5h 5s 3d", "4d 4c 4h 4s 2s"),
        "straight flush: sequence before suit": ("4d 5d 6d 7d 8d", "3s 4s 5s 6s 7s"), "straight flush: suit": ("3c 4c 5c 6c 7c", "3d 4d 5d 6d 7d"),
        "straight flush: A2345 highest": ("Ad 2d 3d 4d 5d", "2s 3s 4s 5s 6s"),
    }
    for by in (0, 1):
        got = beat([[cards(a), cards(b)] for a, b in worked.values()], by)
        check(f"{len(worked)} worked comparisons, flush setting {by}", all(g == [True, False] for g in got), [n for n, g in zip(worked, got) if g != [True, False]])
    flushes = {"highest card": ("2d 3d 4d 5d 7d", "As Ks Qs Js 9s", 0), "second card": ("2d Kd 4d 5d 7d", "2s Qs Js Ts 8s", 0), "fifth card": ("2d Kd 9d 7d 5d", "2s Ks 9s 7s 4s", 0),
               "same ranks, suit": ("2h Kh 9h 7h 5h", "2c Kc 9c 7c 5c", 0), "鬥花色: suit first": ("3s 4s 5s 6s 8s", "2h Ah Kh Qh Th", 1), "鬥花色: same suit, rank": ("3s 4s 5s 6s 9s", "3s 4s 5s 6s 8s", 1)}
    for name, (a, b, by) in flushes.items():
        check("花 " + name, beat([[cards(a), cards(b)]], by) == [[True, False]])
    mixed = [[r + s for r, s in zip(run, "dchsd")] for run in STRAIGHTS]
    got = beat([[mixed[b], mixed[a]] for a in range(10) for b in range(a + 1, 10)])
    check("all ten straights in the order of rule 12, all 45 pairs", all(g == [True, False] for g in got))
    kinds = lambda hands: p.run(LIB + f"return {json.dumps(hands)}.map(h=>(L.classify(h)||{{type:null}}).type)")
    check("JQKA2, QKA23 and KA234 are not straights", kinds([cards("Jd Qc Kh As 2d"), cards("Qd Kc Ah 2s 3d"), cards("Kd Ac 2h 3s 4d")]) == [None] * 3)
    check("not plays: four alone, two pair, three and two odd cards", kinds([cards("9d 9c 9h 9s"), cards("9d 9c 8h 8s 3d"), cards("9d 9c 9h 8s 3d"), cards("3d 4d"), []]) == [None] * 5)
    r = random.Random(3)
    fives = [r.sample([c for c in DECK if c[1] in s and c[0] in k], 5) for _ in range(2500) for s, k in [r.choice([("d", RANKS), ("dc", "34567"), ("dchs", "9T"), ("dchs", "A23456"), ("dchs", RANKS)])]]
    for by in (0, 1):
        got = beat([[a, b] for a, b in zip(fives, fives[1:])], by)
        ranks = [strength(f, by) for f in fives]
        want = [[bool(x and y) and x > y, bool(x and y) and y > x] for x, y in zip(ranks, ranks[1:])]
        check(f"2,499 random five-card comparisons agree with the second set of rules, setting {by}", got == want)
    views = []
    for i in range(500):
        pool = r.sample(DECK, 52) if i % 3 else r.sample([c for c in DECK if c[0] in "3456A2"], 24)
        hand, others = pool[:r.randint(1, 9)], pool[10:]
        plays = [c for n in (1, 2, 3, 5) for c in itertools.combinations(others[:12], n) if strength(c)]
        play = r.choice(plays) if i % 4 else None
        views.append(dict(seat=(seat := r.randrange(4)), hand=hand, play=play and dict(by=(seat + 2) % 4, cards=list(play)), counts=[r.choice([1, 1, 4, 9]) for _ in range(4)], last=[None] * 4, log=[], leader=0,
                          opening=not play and "3d" in hand, byFlush=i % 2))
    got = p.run(LIB + f"return {json.dumps(views)}.map(v=>L.legal(v))")
    bad = [v for v, plays in zip(views, got) if {frozenset(x) for x in plays} != all_legal(v) or len(plays) != len(all_legal(v))]
    check("legal plays agree with trying every set of cards, 500 small hands", not bad, bad[:1])
    # rule 20 in words, seen from the player's seat
    v = dict(seat=0, hand=cards("5d 9c Kh"), play=None, counts=[3, 1, 5, 5], last=[None] * 4, log=[], leader=0, opening=False, byFlush=0)
    why = lambda chosen, **k: p.run(LIB + f"return L.why({json.dumps({**v, **k})},{json.dumps(cards(chosen))})")
    four = dict(by=3, cards=["4d"])
    check("rule 20, leading: only the highest single", "單張要出最大的" in why("9c") and why("Kh") == "")
    check("rule 20, leading with a pair: no single at all", "不要出單張" in why("Kh", hand=cards("5d 5c Kh")) and why("5d 5c", hand=cards("5d 5c Kh")) == "")
    check("rule 20, following: only the highest single", "單張要出最大的" in why("9c", play=four) and why("Kh", play=four) == "")
    check("rule 20 is about the next player only", why("9c", play=four, counts=[3, 5, 1, 1]) == "")
    no_errors(p, "rules")


def part_deals():
    p = page(seed=int(sys.argv[2]))
    p.js("stopTimers()")
    count, start = 130, time.time()
    games = []
    for _ in range(count // 10):
        games += lib(p, DEAL + "const out=[];for(let i=0;i<10;i++){g.k.restart();stopTimers();if(Math.random()<.2)g.k.s.flush=g.k.s.next=1-g.k.s.flush;out.push(JSON.parse(JSON.stringify(deal())))}return out")
    print(f"      {count} deals, {sum(len(s['log']) for s in games)} turns, {time.time() - start:.0f} s")
    winners = [referee(s) for s in games]
    check("every deal is legal at every play and ends", all(isinstance(w, int) for w in winners), [w for w in winners if not isinstance(w, int)][:2])
    check("52 different cards, held or played, after every turn", p.js("[lost,checked]") == [0, sum(len(s["log"]) for s in games)], p.js("[lost,checked]"))
    check("the last winner leads the next deal, without 階磚三", all(b["leader"] == a and not b["first"] for a, b in zip(winners, games[1:])))
    check("the first deal is led by 階磚三", games[0]["first"] and "3d" in games[0]["dealt"][games[0]["leader"]] and "3d" in games[0]["log"][0])
    check("finished deals pass the check on saved games", lib(p, "return ARG.every(s=>L.valid(s))", games))
    again = sum(any(not s["log"][i] and s["log"][i + 4] for i in range(len(s["log"]) - 4) if all(s["log"][i + j] or j < 3 for j in range(4))) for s in games)
    check("some players pass and play again in the same round", again > 0, again)
    slowest, changed = 0, []  # the live game is changed too, so that a look at it past the view would show
    r = random.Random(9)
    for s in r.sample(games, 30):
        for i in r.sample(range(len(s["log"]) - 1), 5):
            now = {**s, "log": s["log"][:i], "over": False, "sel": []}
            t = lib(p, "g.k.s=ARG;const t=L.table(ARG),a=performance.now(),d=L.ranked(L.view(ARG,t.turn)).map(x=>x.p),m=L.decide(L.view(ARG,t.turn));return{turn:t.turn,hands:t.hands,d,m,ms:performance.now()-a}", now)
            slowest = max(slowest, t["ms"])
            hidden = [c for q in range(4) if q != t["turn"] for c in t["hands"][q]]
            r.shuffle(hidden)
            other = [list(h) for h in s["dealt"]]
            for q in range(4):
                if q != t["turn"]:
                    kept, n = [c for c in s["dealt"][q] if c not in t["hands"][q]], len(t["hands"][q])
                    other[q], hidden = kept + hidden[:n], hidden[n:]
            u = lib(p, "g.k.s=ARG;const t=L.table(ARG),v=L.view(ARG,t.turn);return{d:L.ranked(v).map(x=>x.p),m:L.decide(v)}", {**now, "dealt": other})
            if (u["d"], u["m"]) != (t["d"], t["m"]):
                changed.append(i)
    check("150 decisions and hints unchanged when the hidden cards are dealt again", not changed, changed)
    print(f"      slowest decision and hint together: {slowest:.0f} ms")
    no_errors(p, "deals")


def her_move(p):
    """Her turn: the cards are tapped one at a time, then 出牌 or 過."""
    move = lib(p, "stopTimers();const s=g.k.s,m=L.decide(L.view(s,0));return{m,sel:s.sel}")
    for c in set(move["sel"]) ^ set(move["m"]):
        p.tap(f'[data-g=card][data-i="{c}"]')
    p.tap("[data-g=play]" if move["m"] else "[data-g=pass]")


def her_turn(p):
    p.wait_for("(s=>s.over||GAMES.bigtwo.lib.table(s).turn===0)(GAMES.bigtwo.k.s)", 60)
    return not p.js("GAMES.bigtwo.k.s.over")


def part_play():
    p = page(seed=int(sys.argv[2]))
    turns = 0
    while her_turn(p):
        her_move(p)
        turns += 1
    s = p.js("GAMES.bigtwo.k.s")
    winner = referee(s)
    check(f"a whole deal by real taps, {turns} turns of hers", isinstance(winner, int), winner)
    check("the seal only when she won", p.js("!!document.querySelector('.seal')") == (winner == 0))
    check("the end names the winner and shows what the others had left", (("你先出完牌" if winner == 0 else f"由{['', '下家', '對家', '上家'][winner]}先出完") in p.text()) and p.js("document.querySelectorAll('.bt-end .bt-mini').length") == 52 - sum(map(len, s["log"])) + len(s["log"][-1]))
    # taking moves back, from the end to the start
    past, back = p.js("GAMES.bigtwo.k.past"), 0
    while p.js("GAMES.bigtwo.k.past.length"):
        p.js("gameTap('undo',{})")
        if p.js("GAMES.bigtwo.k.s") != past[-1 - back]:
            break
        back += 1
    check(f"退一步 gives back each of {len(past)} positions", back == len(past) == turns, back)
    for _ in range(3):
        if her_turn(p):
            her_move(p)
            p.wait(5)
            p.tap("[data-g=undo]")  # while the computers may be thinking
    check("play goes on after 退一步", her_turn(p) and p.js("timers.size") == 0)
    # reasons, in words
    says = lambda: p.text(".pmsg")
    opening = p.js("GAMES.bigtwo.lib.view(GAMES.bigtwo.k.s,0)")
    p.run("GAMES.bigtwo.k.s.sel=[];refresh()")
    p.tap("[data-g=play]")
    check("出牌 with nothing chosen says so", "請先點選" in says(), says())
    if not opening["play"]:
        p.tap("[data-g=pass]")
        check("過 when leading says why not", "不可以過" in says(), says())
    # fixed positions: her hand, and what 上家 has just led
    def position(hand, led, sel=(), flush=0):
        rest = [c for c in DECK if c not in hand + led]
        dealt = [hand, rest[:13], rest[13:26], led + rest[26:39 - len(led)]]
        p.run("stopTimers();GAMES.bigtwo.k.s=%s;GAMES.bigtwo.k.past=[];refresh()" % json.dumps(dict(dealt=dealt, leader=3, first=False, log=[led], sel=list(sel), sort="rank", flush=flush, next=flush, started=True, over=False, msg="輪到你。")))
        check("the made position is a valid save", p.js("GAMES.bigtwo.lib.valid(GAMES.bigtwo.k.s)"))
    hand = "3c 4c 4h 6d 7c 8h 9s Td Jd Qc Kh Kd 2d".split()
    for led, taps, words in (("5d 5c", "4c 4h", "這對牌不夠大"), ("5d 5c", "6d", "要出一對"), ("5d 5c", "6d 7c", "不是一對"), ("5d", "3c", "這張牌不夠大"), ("5d", "Kd Kh", "要出一張牌"),
                             ("3d 4d 5d 6h 7d", "3c", "要出五張牌"), ("3d 4d 5d 6h 7d", "3c 4c 6d 7c 9s", "不成牌型"), ("9d Tc Jh Qh Kc", "6d 7c 8h 9s Td", "這手蛇不夠大")):
        position(hand, led.split())
        for c in taps.split():
            p.tap(f'[data-g=card][data-i="{c}"]')
        dim = p.js("document.querySelector('[data-g=play]').getAttribute('aria-disabled')")
        p.tap("[data-g=play]")
        check(f"{taps} on {led}: dimmed, and '{words}'", dim == "true" and words in says() and p.js("GAMES.bigtwo.k.s.log.length") == 1, says())
    up = p.js("[...document.querySelectorAll('.bt-hand [aria-pressed=true]')].map(e=>e.dataset.i).sort()")
    p.tap("[data-g=sort]")
    order_ = p.js("[...document.querySelectorAll('.bt-hand button')].map(e=>e.dataset.i)")
    check("排列 changes to suits and keeps the raised cards", order_ == sorted(hand, key=lambda c: (suit(c), rank(c))) and up == p.js("[...document.querySelectorAll('.bt-hand [aria-pressed=true]')].map(e=>e.dataset.i).sort()"))
    position(hand, "5d 5c".split())
    seen = []
    for _ in range(2):
        p.tap("[data-g=hint]")
        seen.append(p.js("GAMES.bigtwo.k.s.sel"))
    check("提示 raises the only pair that wins, again and again", all(sorted(x) == ["Kd", "Kh"] for x in seen) and "可以出一對K" in says(), seen)
    position(hand, ["5d"])
    seen = []
    for _ in range(4):
        p.tap("[data-g=hint]")
        seen.append(tuple(p.js("GAMES.bigtwo.k.s.sel")))
    check("提示 again offers another play", len(set(seen)) == 4, seen)
    position(hand, "2h 2s".split())
    p.tap("[data-g=hint]")
    check("提示 with nothing possible", says() == "沒有牌可以出，請按「過」。", says())
    p.js("void(pace=1)")
    p.tap("[data-g=pass]")
    p.tap("[data-g=card]")
    check("a card may be raised while the computers think, and one timer waits", p.js("[GAMES.bigtwo.k.s.sel.length,timers.size]") == [1, 1])
    p.tap("[data-g=play]")
    check("出牌 out of turn is answered in words", "還未輪到你" in says() and p.js("timers.size") == 1, says())
    # the choice of flush, and a new deal
    p.tap("[data-g=_help]")
    p.tap('[data-g=flush][data-i="1"]')
    check("鬥花色 waits for the next deal once this one has begun", p.js("[GAMES.bigtwo.k.s.flush,GAMES.bigtwo.k.s.next]") == [0, 1] and "由下一局開始" in p.text())
    p.js("stopTimers()")
    before = p.js("GAMES.bigtwo.k.s.dealt")
    p.tap("[data-g=fresh]")
    p.js("stopTimers()")
    check("開新一局 from the help page deals and closes the page", p.js("[GAMES.bigtwo.k.s.flush,helping]") == [1, False] and p.js("GAMES.bigtwo.k.s.dealt") != before)
    p.tap("[data-g=old]")
    check("上一局 brings back the deal that was left", p.js("GAMES.bigtwo.k.s.dealt") == before)
    # a choice made after a move outlives taking that move back
    if her_turn(p):
        her_move(p)
        p.js("stopTimers()")
        p.run("GAMES.bigtwo.act('flush',{i:'0'});stopTimers();gameTap('undo',{});stopTimers()")
        check("退一步 does not bring back the older choice of flush", p.js("GAMES.bigtwo.k.s.next") == 0)
    # turning the phone, or a second timer, while 上家 is about to play: one move, and then it is her turn
    for name, disturb in {"three resizes": "for(let i=0;i<3;i++){dispatchEvent(new Event('resize'));await new Promise(r=>setTimeout(r,180))}", "a second timer": "GAMES.bigtwo.turn();GAMES.bigtwo.turn()"}.items():
        n = lib(p, """for(let i=0;i<20;i++){g.k.restart();stopTimers();while(!g.k.s.over&&(L.table(g.k.s).turn!==3||g.k.s.log.length<4)){const t=L.table(g.k.s);L.put(L.decide(L.view(g.k.s,t.turn)));stopTimers()}if(!g.k.s.over)break}
          pace=1.5;refresh();const n=g.k.s.log.length;""" + disturb + ";return n")
        p.wait(2600)
        got = p.js("[GAMES.bigtwo.k.s.log.length,GAMES.bigtwo.k.s.over||GAMES.bigtwo.lib.table(GAMES.bigtwo.k.s).turn===0,timers.size]")
        check(f"{name} during a computer's turn: one move, by the right seat", got == [n + 1, True, 0], got)
    p.js("void(pace=0)")
    # earlier positions must belong to the same deal
    mixed = lib(p, DEAL + """g.k.restart();stopTimers();const other=JSON.parse(JSON.stringify(g.k.s));g.k.restart();stopTimers();const b=JSON.parse(JSON.stringify(deal())),a={...b,log:b.log.slice(0,6),over:false};
      const bent={...a,log:[...a.log.slice(0,5),['3d']]};const r=[g.same(a,b),g.same(b,b),g.same(b,a),g.same(other,b),g.same(bent,b),g.same({...a,leader:(b.leader+1)%4},b)];
      const now={...b,log:b.log.slice(0,8),over:false};localStorage.setItem('mryy.g.bigtwo',JSON.stringify({v:1,s:now,past:[other,a]}));return r""")
    check("only earlier positions of the same deal count as its history", mixed == [True, True, False, False, False, False], mixed)
    p.reload()
    check("a saved history from another deal is left out", p.js("(stopTimers(),GAMES.bigtwo.k.past.length)") == 1)
    p.js("void(pace=0)")
    # rule 20 on the page
    found = lib(p, DEAL + """const out={};for(let i=0;i<60&&!(out.lead&&out.follow);i++){g.k.restart();stopTimers();const s=deal();for(let j=0;j<s.log.length;j++){const c={...s,log:s.log.slice(0,j),over:false,sel:[]},v=L.view(c,0);
      if(L.table(c).turn===0&&v.counts[1]===1&&v.hand.length>1){const low=[...v.hand].sort((a,b)=>L.DECK.indexOf(a)-L.DECK.indexOf(b)).find(x=>L.why(v,[x]).includes('下家只剩一張'));if(low)out[v.play?'follow':'lead']=[c,low]}}}g.k.restart();stopTimers();return out""")
    for kind in ("lead", "follow"):
        state, card = found[kind]
        p.run(f"GAMES.bigtwo.k.s={json.dumps(state)};refresh()")
        p.tap(f'[data-g=card][data-i="{card}"]')
        p.tap("[data-g=play]")
        check(f"rule 20 explained on the page ({kind})", "下家只剩一張" in says() and p.js("GAMES.bigtwo.k.s.log.length") == len(state["log"]), says())
    no_errors(p, "play")
    # damaged saves
    good = p.js("JSON.parse(localStorage.getItem('mryy.g.bigtwo'))")
    def broken(change):
        d = json.loads(json.dumps(good))
        change(d["s"])
        return d
    damage = {"no JSON": "{", "null state": {"v": 1, "s": None}, "number": 5, "a card twice": broken(lambda s: s["dealt"][0].__setitem__(0, s["dealt"][1][0])), "a hand short": broken(lambda s: s["dealt"][2].pop()),
              "HTML in the message": broken(lambda s: s.update(msg="<img src=x onerror=__errs.push('bad')>")), "said to be over": broken(lambda s: s.update(over=not s["over"])), "an illegal play": broken(lambda s: s["log"].append(["3d", "2s"])),
              "leader out of range": broken(lambda s: s.update(leader=7)), "a raised card she has not": broken(lambda s: s.update(sel=["Zz"])), "log of nonsense": broken(lambda s: s.update(log=[None, 3]))}
    for name, value in damage.items():
        text = value if name == "no JSON" else json.dumps(value)
        p.run(f"stopTimers();localStorage.setItem('mryy.g.bigtwo',{json.dumps(text)})")
        p.reload()
        p.js("stopTimers()")
        check(f"damaged save, {name}: a new deal", p.js("GAMES.bigtwo.lib.valid(GAMES.bigtwo.k.s)&&!GAMES.bigtwo.k.s.started&&document.querySelectorAll('.bt-hand button').length>9") and p.errors() == [], p.errors())
    q = page(seed=4, init="Storage.prototype.setItem=()=>{throw Error('full')};Storage.prototype.getItem=()=>{throw Error('refused')};")
    for _ in range(3):
        if her_turn(q):
            her_move(q)
    check("storage refused: the game still plays", len(q.js("GAMES.bigtwo.k.s.log")) > 3)
    no_errors(q, "storage refused")


def part_reload():
    p = page(seed=7, quick=False)
    steps, bad = 0, []
    while True:
        p.js("stopTimers()")
        now = p.js("GAMES.bigtwo.k.s")
        if now["over"]:
            break
        p.reload()
        got = p.js("(stopTimers(),GAMES.bigtwo.k.s)")
        if got["dealt"] != now["dealt"] or got["log"][:len(now["log"])] != now["log"] or not p.js("GAMES.bigtwo.k.s.over||document.querySelector('.bt-hand')!==null"):
            bad.append(steps)
        waiting = p.js("(refresh(),timers.size)")  # what opening the page starts
        turn = p.js("GAMES.bigtwo.lib.table(GAMES.bigtwo.k.s).turn")
        if waiting != (0 if turn == 0 or got["over"] else 1):
            bad.append((steps, waiting))
        p.js("stopTimers()")
        steps += 1
        if got["over"]:
            continue
        if turn == 0:
            her_move(p)
        else:
            p.run("pace=0;refresh();")
            p.wait_for(f"GAMES.bigtwo.k.s.log.length>{len(got['log'])}")
    check(f"closed and opened again at each of {steps} steps of a deal", not bad and steps > 15, bad)
    p.reload()
    check("a finished deal is still finished after opening again", p.js("GAMES.bigtwo.k.s.over&&!!document.querySelector('.bt-end')"))
    no_errors(p, "reload")


MEASURE = """const W=innerWidth,H=innerHeight,b=document.querySelector('.pboard'),out=[],R=e=>e.getBoundingClientRect(),name=e=>(e.className.baseVal||e.className||e.tagName)+':'+e.textContent.slice(0,8);
if(b.scrollWidth>b.clientWidth)out.push('scrolls sideways');
document.querySelectorAll('.pbars button,.ptop button,.ptop h1,.pmsg').forEach(e=>{const r=R(e);if(r.left<-1||r.right>W+1||r.top<-1||r.bottom>H+1||e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2)out.push('cut: '+name(e))});
document.querySelectorAll('.bt-seats li,.bt-seats p,.bt-seats i,.bt-mid,.bt-mid p,.bt-mid p>*,.bt-me>*,.bt-order li').forEach(e=>{const r=R(e);if(r.left<-1||r.right>W+1||e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')out.push('wide: '+name(e))});
document.querySelectorAll('.bt-seats p,.bt-end p').forEach(e=>{const q=document.createRange();q.selectNodeContents(e);const r=q.getBoundingClientRect(),o=R(e.parentNode);if(r.left<o.left-1||r.right>o.right+1)out.push('text out of its place: '+name(e))});
const boxes=[...document.querySelectorAll('.bt-hand button,.bt-me button,.bt-me>b,.bt-play svg,.bt-mid>p,.bt-seats li')].map(e=>[name(e),R(e)]);
boxes.forEach(([n,a],i)=>boxes.slice(i+1).forEach(([m,c])=>{if(a.left<c.right-1&&c.left<a.right-1&&a.top<c.bottom-1&&c.top<a.bottom-1)out.push('overlap: '+n+' / '+m)}));
const c=[...document.querySelectorAll('.bt-hand button')].map(R),v=R(b);
const d=[...document.querySelectorAll('.bt-hand svg')].map(R);
return{out,card:c.length?Math.min(...c.map(r=>r.width)):0,drawn:d.length?Math.min(...d.map(r=>r.width)):0,hidden:Math.max(0,Math.round(b.scrollHeight-b.clientHeight))}"""


def part_layout():
    width, height = int(sys.argv[2]), int(sys.argv[3])
    for size in range(3):
        p = page(width, height, seed=5, size=size)
        p.js("stopTimers()")
        p.run("const e=document.createElement('style');e.textContent='*{animation:none!important;transition:none!important}';document.head.append(e)")  # cards on their way would seem to overlap
        lib(p, DEAL + "g.k.restart();stopTimers();window.D=JSON.parse(JSON.stringify(deal()))")
        # the start, every kind of moment in the deal, a five-card play where there is one, and the end
        moments = lib(p, """const five=D.log.findIndex(m=>m.length===5)+1,mine=D.log.findIndex((m,i)=>i>8&&L.table(D,i).turn===0),one=D.log.findIndex((m,i)=>L.table(D,i).hands.some(h=>h.length===1));return[0,1,5,five,mine,one,D.log.length-1,D.log.length].filter(x=>x>=0)""")
        worst, faults, small, drawn = 0, [], 99, 99
        for n in moments:
            p.run(LIB + f"const s=JSON.parse(JSON.stringify(D));s.log=s.log.slice(0,{n});s.over=s.log.length===D.log.length;s.sel=[];s.msg='這手俘虜不夠大。要大過上家出的牌。';g.k.s=s;refresh();stopTimers()")
            m = p.run(MEASURE)
            faults += [f"{n}: {x}" for x in m["out"]]
            if n < len(moments) and m["card"]:
                small, drawn = min(small, m["card"]), min(drawn, m["drawn"])
            if not p.js("GAMES.bigtwo.k.s.over"):
                worst = max(worst, m["hidden"])
        check(f"{width}x{height}, text size {size}: nothing cut, wide or overlapping", not faults, sorted(set(faults))[:6])
        print(f"      narrowest place to tap a card {small:.1f}px, card drawn {drawn:.1f}px; {worst}px of the table below the edge")
        check("every card can be tapped on at least 44px", small >= 44, small)
        if (height >= 550 and size == 0) or height >= 660:
            check("the whole table fits without scrolling", worst == 0, worst)
        p.tap("[data-g=_help]")
        check("help is not wider than the screen", p.js("(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('.phelp'))"))
        no_errors(p, f"layout {size}")
        p.close()


PARTS = [["rules"], ["deals", "1"], ["deals", "2"], ["deals", "3"], ["play", "3"], ["reload"]] + [["layout", w, h] for w, h in (("390", "660"), ("375", "550"), ("320", "480"), ("390", "780"))]
if len(sys.argv) > 1:
    globals()["part_" + sys.argv[1]]()
    sys.exit(bool(fails))
if "PAGE" not in os.environ:
    os.environ["PAGE"] = str(ROOT / "shots/bigtwo.html")
    subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--games", "bigtwo", "--out", "shots/bigtwo.html"], check=True)
start = time.time()
def run(a): return a, subprocess.run([sys.executable, __file__, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
bad = []
with ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as pool:  # JOBS: how many browsers at once
    for a, done in pool.map(run, PARTS):
        print(f"--- {' '.join(a)}\n{done.stdout}", end="", flush=True)
        if done.returncode:
            bad.append(" ".join(a))
print(f"{time.time() - start:.0f} s\n" + (f"FAILED: {', '.join(bad)}" if bad else "PASSED"))
sys.exit(bool(bad))
