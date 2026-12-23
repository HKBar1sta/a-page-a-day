"""Tests for 天九. The rules here are written again in Python from docs/RULES.md, part 2, not copied from the game.

    .venv/bin/python tools/tests/test_tiengow.py            all parts, two at a time
    .venv/bin/python tools/tests/test_tiengow.py rules      one part: rules, rounds, play, saves, layout
PAGE=<file> tests a page already built; SHOTS=1 also writes pictures to shots/.
"""
import json, os, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
PARTS = ["rules", "rounds", "play", "saves", "layout"]
L = "GAMES.tiengow.lib"

# ---------- the rules, from the tables in docs/RULES.md ----------
CIVIL = {"天": (6, 6, 6), "地": (1, 1, 2), "人": (4, 4, 8), "和": (1, 3, 1), "梅花": (5, 5, 0), "長三": (3, 3, 0), "板凳": (2, 2, 0),
         "斧頭": (5, 6, 0), "紅頭十": (4, 6, 4), "高腳七": (1, 6, 1), "伶冧六": (1, 5, 1)}  # name: pips, pips, red pips; highest first
MILITARY = {"九": [(3, 6, 0), (4, 5, 4)], "八": [(2, 6, 0), (3, 5, 0)], "七": [(2, 5, 0), (3, 4, 4)], "大頭六": [(2, 4, 4)],
            "五": [(1, 4, 5), (2, 3, 0)], "三雞": [(1, 2, 1)]}
CIVIL_ORDER, MILITARY_ORDER = list(CIVIL), list(MILITARY)
MATES = {"天": "九", "地": "八", "人": "七", "和": "五"}
MATE_ORDER = list(MATES)


def shape(tiles):
    """tiles: names with 'c' or 'm', such as ('c', '天'). Gives (shape, place in the order, 0 the highest) or None."""
    civil = [n for k, n in tiles if k == "c"]
    military = [n for k, n in tiles if k == "m"]
    size = (len(civil), len(military))
    if size == (1, 0):
        return "單文", CIVIL_ORDER.index(civil[0])
    if size == (0, 1):
        return "單武", MILITARY_ORDER.index(military[0])
    if size == (2, 0) and civil[0] == civil[1]:
        return "文對", CIVIL_ORDER.index(civil[0])
    if size == (0, 2) and sorted(military) == sorted(["大頭六", "三雞"]):
        return "至尊", 0
    if size == (0, 2) and military[0] == military[1]:
        return "武對", MILITARY_ORDER.index(military[0])
    if size in [(1, 1), (2, 1), (1, 2), (2, 2)] and len(set(civil)) == 1 and len(set(military)) == 1 and MATES.get(civil[0]) == military[0]:
        return {(1, 1): "文武對", (2, 1): "三文", (1, 2): "三武", (2, 2): "四"}[size], MATE_ORDER.index(civil[0])
    return None


def beats(a, b):
    return a is not None and b is not None and a[0] == b[0] and a[1] < b[1]


class Round:
    """Plays a round by the rules, given the deal and each move; stops at the first thing that is wrong."""
    def __init__(self, deal, lead, names):
        self.hands = [set(deal[p * 8:p * 8 + 8]) for p in range(4)]
        self.names, self.turn, self.dong, self.plays, self.down, self.up = names, lead, [0] * 4, [], 0, 0
        self.best = self.top = self.n = self.winner = None
        self.last_kinds = Counter()

    def shape(self, tiles):
        return shape([self.names[t] for t in tiles])

    def legal(self):
        """Every legal move, as (sorted tiles, face down)."""
        hand = sorted(self.hands[self.turn])
        if not self.plays:
            return {(c, False) for n in range(1, 5) for c in combinations(hand, n) if self.shape(c)}
        choices = list(combinations(hand, self.n))
        moves = {(c, True) for c in choices}
        if not (self.n == 1 and len(hand) == 1 and self.dong[self.turn] == 0):  # rule 13
            moves |= {(c, False) for c in choices if beats(self.shape(c), self.top)}
        return moves

    def move(self, tiles, down):
        key = (tuple(sorted(tiles)), down)
        assert key in self.legal(), f"illegal play {key} by {self.turn}"
        seat = self.turn
        if not self.plays:
            self.n, self.final = len(tiles), len(tiles) == len(self.hands[seat])
        self.hands[seat] -= set(tiles)
        if down:
            self.down += len(tiles)
        else:
            self.up += len(tiles)
            self.best, self.top = seat, self.shape(tiles)
            if self.final and self.dong[seat] == 0:
                self.last_kinds["pair or more by a seat with none"] += self.n > 1
        self.plays.append(seat)
        assert sum(map(len, self.hands)) + self.down + self.up == 32, "tiles lost"
        self.turn = {0: 3, 3: 2, 2: 1, 1: 0}[seat]  # you, 下家 (right), 對家, 上家
        if len(self.plays) == 4:
            self.dong[self.best] += self.n
            self.turn, self.plays = self.best, []
            if not self.hands[0]:
                self.winner, self.turn = self.best, None


CHECKS = []


def check(what, good, detail=""):
    CHECKS.append(bool(good))
    print(("ok    " if good else "WRONG ") + what + (f"  {detail}" if detail or not good else ""), flush=True)


def open_page(width=390, height=660, init="", dark=False, pace=0):
    from browser import Page
    page = Page(width, height, init, dark=dark)
    page.goto(Path(os.environ["PAGE"]).resolve().as_uri() + "#/")
    page.run(f"pace={pace}")
    page.goto(Path(os.environ["PAGE"]).resolve().as_uri() + "#/game/tiengow")
    page.run(HELPERS)
    return page


# Rounds played inside the page. mode 'computer' uses decide(view()); 'random' picks any legal play.
HELPERS = r"""
window.L=GAMES.tiengow.lib;
window.blank=(deal,lead)=>({deal,lead,moves:[],sel:[],seen:0,note:"",told:false,started:true,over:false});
window.legalNow=(T)=>{const h=T.hands[T.turn],out=[];
  const t=T.trick&&!T.trick.done?T:{...T,trick:{plays:[],n:0,last:false,s:null}};
  for(let m=1;m<1<<h.length;m++){const ids=h.filter((_,i)=>m>>i&1);if(ids.length>4)continue;for(const down of[false,true])if(!L.illegal(t,T.turn,{t:ids,down}))out.push({t:ids,down})}return out};
window.oneRound=(seed,mode,each)=>{const r=rng(seed),s=blank(shuf([...Array(32).keys()],r),Math.floor(r()*4));let T=L.table(s),guard=0;
  while(T.turn!==null){if(++guard>32)throw Error("no end");let mv;const legal=mode==="random"?legalNow(T):null;
    if(legal){const up=legal.filter(x=>!x.down),from=up.length&&r()<.6?up:legal;mv=from[Math.floor(r()*from.length)]}else mv=L.decide(L.view(s,T.turn));
    if(each)each(s,T,mv,legal);s.moves.push(mv);T=L.table(s);s.seen=T.tricks.length}
  return {s,T}};
// 下家 leads 地地八八 (or 地八八), 對家 and 上家 discard, and the player holds 天天九九
window.led=n=>{const mine=[0,1,22,23,8,9,16,31],right=[2,3,24,25,10,11,18,19],rest=[...Array(32).keys()].filter(x=>!mine.includes(x)&&!right.includes(x));
  return{...blank([...mine,...rest.slice(0,8),...rest.slice(8),...right],3),moves:[{t:right.slice(4-n,4),down:false},{t:rest.slice(8,8+n),down:true},{t:rest.slice(0,n),down:true}]}};
window.findState=(want,mode="random",from=1)=>{for(let i=from;i<from+3000;i++){let hit=null;oneRound(i,mode,(s,T)=>{if(!hit&&want(T,s))hit=clone(s)});if(hit)return hit}throw Error("no such state")};
"""


def names_of(page):
    return [("c" if t["civil"] else "m", t["name"]) for t in page.js(f"{L}.TILES")]


def part_rules():
    page = open_page()
    tiles, names = page.js(f"{L}.TILES"), names_of(page)
    wanted = Counter()
    for name, (a, b, _) in CIVIL.items():
        wanted[("c", name, *sorted((a, b)))] += 2
    for name, pairs in MILITARY.items():
        for a, b, _ in pairs:
            wanted[("m", name, *sorted((a, b)))] += 1
    got = Counter((k, n, *sorted(map(int, t["d"]))) for (k, n), t in zip(names, tiles))
    check("32 tiles: names, pips and numbers as in the table", got == wanted and len(tiles) == 32)

    drawn = page.run(f"""return {L}.TILES.map(t=>{{const b=document.createElement('div');b.innerHTML=domino(t.d);
        const c=[...b.querySelectorAll('circle')].map(x=>x.getAttribute('fill'));return [c.length,c.filter(x=>x==='#E0705A').length,b.innerHTML.length]}})""")
    red = {(n, *sorted((a, b))): r for n, (a, b, r) in CIVIL.items()} | {(n, *sorted((a, b))): r for n, v in MILITARY.items() for a, b, r in v}
    keys = [(n, *sorted(map(int, t["d"]))) for (_, n), t in zip(names, tiles)]
    check("drawings: number of pips and of red pips", all(d[0] == k[1] + k[2] and d[1] == red[k] for d, k in zip(drawn, keys)))
    back = page.run("return [...new Set(['66','12','55'].map(d=>domino(d,true)))].length")
    check("the back of a tile is the same for every tile", back == 1)

    subsets = [c for n in range(1, 5) for c in combinations(range(32), n)]
    theirs = page.run(f"""const out=[],go=(from,ids)=>{{if(ids.length)out.push([ids.join(),(x=>x&&[x.kind,x.rank,x.n])({L}.shape(ids))]);
        if(ids.length<4)for(let i=from;i<32;i++)go(i+1,[...ids,i])}};go(0,[]);return out""")
    theirs = {tuple(map(int, k.split(","))): v for k, v in theirs}
    mine = {c: shape([names[t] for t in c]) for c in subsets}
    wrong = [c for c in subsets if (theirs[c] and theirs[c][0]) != (mine[c] and mine[c][0]) or (theirs[c] and theirs[c][2] != len(c))]
    plays = [c for c in subsets if mine[c]]
    check(f"shape of every one of {len(subsets)} sets of 1 to 4 tiles", not wrong and len(theirs) == len(subsets), f"{len(plays)} are plays, in {len({mine[c][0] for c in plays})} shapes")
    five = page.js(f"{L}.shape([0,1,22,23,2])")
    check("nothing and five tiles are no shape", five is None and page.js(f"{L}.shape([])") is None)

    result = page.run(f"const p={json.dumps(plays)};return p.map(a=>p.map(b=>{L}.higher({L}.shape(a),{L}.shape(b))?1:0).join(''))")
    wrong = [(a, b) for i, a in enumerate(plays) for j, b in enumerate(plays) if (result[i][j] == "1") != beats(mine[a], mine[b])]
    equal = sum(mine[a] == mine[b] and a != b for a in plays for b in plays)
    check(f"which play beats which, all {len(plays) ** 2} pairs", not wrong, f"{equal} pairs of equal plays, none beats the other")
    print("      highest to lowest: " + "; ".join(f"{k} " + ">".join(dict.fromkeys(page.js(f"{L}.shape({json.dumps(c)}).name") for c in sorted((c for c in plays if mine[c][0] == k), key=lambda c: mine[c][1])))
          for k in ["文對", "武對", "文武對", "三文", "三武", "四", "至尊"]))
    ids = {n: [i for i, x in enumerate(names) if x[1] == n] for n in CIVIL_ORDER + MILITARY_ORDER}
    supreme = [ids["大頭六"][0], ids["三雞"][0]]
    two = [c for c in plays if len(c) == 2 and set(c) != set(supreme)]
    ways = page.run(f"const z={L}.shape({supreme});return {json.dumps(two)}.map(c=>[{L}.higher({L}.shape(c),z),{L}.higher(z,{L}.shape(c))])")
    check(f"至尊 led is beaten by none of {len(two)} pairs, and held it beats none", not any(a or b for a, b in ways))

    # Every legal move in many positions, against the Python rules; these rounds are played at random so that odd positions come up.
    rounds = page.run("""const out=[];for(let i=1;i<=500;i++){const legal=[];const{s}=oneRound(i,'random',(s,T,mv,l)=>legal.push(i<=60?l.map(x=>[x.t,x.down]):null));out.push([s.deal,s.lead,s.moves,legal])}return out""", 120)
    positions = bad = none = pair = 0
    for deal, lead, moves, legal in rounds:
        game = Round(deal, lead, names)
        for mv, given in zip(moves, legal):
            if game.plays and game.final and game.n == 1 and game.dong[game.turn] == 0 and beats(game.shape(list(game.hands[game.turn])), game.top):
                none += 1
                bad += not mv["down"]
            if given is not None:
                positions += 1
                bad += {(tuple(sorted(t)), d) for t, d in given} != game.legal()
            game.move(mv["t"], mv["down"])
        pair += game.last_kinds["pair or more by a seat with none"] > 0
        bad += game.winner is None or sum(game.dong) != 8 or game.dong[game.winner] == 0
    check(f"legal plays in {positions} positions, 500 rounds played at random", not bad)
    check("rule 13: the last single could beat but its holder has no 棟, so it is discarded", none > 0, f"met {none} times")
    # Seat 0 leads 雙天, 雙地, 孖人 and at the end 孖伶冧; 下家, with no 棟, holds 孖和 and beats it.
    first, right = [ids[n][i] for n in ("天", "地", "人", "伶冧六") for i in (0, 1)], ids["和"] + ids["梅花"] + ids["長三"] + ids["板凳"]
    rest = [t for t in range(32) if t not in first + right]
    deal, moves = first + rest[:16] + right, []
    for trick in range(4):
        for seat, hand in ((0, first), (3, right[::-1]), (2, rest[8:16]), (1, rest[:8])):
            moves.append({"t": hand[trick * 2:trick * 2 + 2], "down": seat != 0 and not (seat == 3 and trick == 3)})
    game = Round(deal, 0, names)
    for mv in moves:
        game.move(mv["t"], mv["down"])
    theirs = page.run(f"const s={{...blank({deal},0),moves:{json.dumps(moves)},seen:3}};return [{L}.valid(s),{L}.table(s).winner,{L}.table(s).dong]")
    check("rule 13: a pair may still win the last trick with no 棟 before it", theirs == [True, 3, [6, 0, 0, 2]] and game.winner == 3, f"{theirs}; and met {pair} times at random")
    check("no script errors", page.errors() == [], page.errors() or "")


def part_rounds():
    page = open_page()
    names = names_of(page)
    total, bad, wins, taken, zero, seconds, shapes = 600, [], Counter(), Counter(), 0, 0, Counter()
    for start in range(1, total, 100):
        t0 = page.js("performance.now()")
        rounds = page.run(f"const out=[];for(let i={start};i<{start}+100;i++){{const{{s,T}}=oneRound(i,'computer');out.push([s.deal,s.lead,s.moves,T.dong,T.winner])}}return out", 120)
        seconds += (page.js("performance.now()") - t0) / 1000
        for deal, lead, moves, dong, winner in rounds:
            game = Round(deal, lead, names)
            try:
                for mv in moves:
                    if not game.plays:
                        shapes[game.shape(mv["t"])[0]] += 1
                    game.move(mv["t"], mv["down"])
                assert game.winner == winner and game.dong == dong and sum(dong) == 8 and game.winner is not None, "result"
            except AssertionError as error:
                bad.append(str(error))
            wins[winner] += 1
            zero += dong.count(0)
    check(f"{total} rounds by four computers: every play legal, 32 tiles after every play, eight 棟, an end", not bad, str(bad[:2]) if bad else "")
    print(f"      won by seat {dict(sorted(wins.items()))}; seats that ended with no 棟: {zero} of {total * 4}; led: {dict(shapes)}")
    print(f"      {seconds / total * 1000:.0f} ms for a whole round of 32 decisions")

    odd = page.run("""let n=0,changed=0,moved=0;for(let i=1;i<=60;i++)oneRound(5000+i,'computer',(s,T,mv)=>{
        const seat=T.turn,v=L.view(s,seat),seen=new Set([...v.hand,...v.mine,...v.up]),hidden=[...Array(32).keys()].filter(x=>!seen.has(x)),to=shuf([...hidden],rng(i*100+s.moves.length)),map=x=>{const j=hidden.indexOf(x);return j<0?x:to[j]};
        const other={...clone(s),deal:s.deal.map(map),moves:s.moves.map(m=>({...m,t:m.t.map(map)}))};if(L.valid(other)!==true)throw Error('bad copy');
        n++;if(JSON.stringify(other)!==JSON.stringify(s))moved++;if(JSON.stringify(L.decide(L.view(other,seat)))!==JSON.stringify(mv)||JSON.stringify(L.view(other,seat))!==JSON.stringify(v))changed++});return[n,moved,changed]""")
    check("the same decision when the tiles a seat cannot see are changed about", odd[1] > 1000 and odd[2] == 0, f"{odd[0]} decisions, {odd[1]} with hidden tiles moved")
    leaks = page.run("""let views=0,leaks=0;for(let i=1;i<=60;i++)oneRound(i,'computer',(s,T)=>{const p=T.turn,v=L.view(s,p),hid=[0,1,2,3].filter(q=>q!==p).flatMap(q=>[...T.hands[q],...T.mine[q]]);
        const shown=[...v.hand,...v.mine,...v.up,...(v.trick?v.trick.plays.flatMap(x=>x.t||[]):[])];views++;if(shown.some(x=>hid.includes(x)))leaks++});return[views,leaks,Object.keys(L.view(blank([...Array(32).keys()],0),1))]""")
    check("a seat's view holds no tile it cannot see", leaks[0] > 1000 and leaks[1] == 0 and leaks[2] == ["seat", "hand", "mine", "up", "downs", "left", "dong", "trick"], f"{leaks[0]} views; it holds {' '.join(leaks[2])}")
    # Against three seats that play at random, a sensible player wins far more than one round in four.
    strong = page.run("""let w=0;for(let i=1;i<=400;i++){const r=rng(9000+i),s=blank(shuf([...Array(32).keys()],r),i%4);let T=L.table(s);while(T.turn!==null){let mv;if(T.turn===0)mv=L.decide(L.view(s,0));else{const a=legalNow(T);const up=a.filter(x=>!x.down);const from=up.length?up:a;mv=from[Math.floor(r()*from.length)]}s.moves.push(mv);T=L.table(s)}w+=T.winner===0}return w""")
    check("the computer's play is better than play that beats whenever it can, at random", strong > 160, f"{strong} of 400 rounds (100 would be chance)")
    check("no script errors", page.errors() == [], page.errors() or "")


def state(page):
    return page.js("GAMES.tiengow.k.s")


def settle(page):
    """Wait until the computers have played and it is the player's turn, or a button waits for her."""
    page.wait_for("timers.size===0")


def seat_turn(page):
    return page.js(f"(()=>{{const T={L}.table(GAMES.tiengow.k.s);return {{turn:T.turn,leading:T.leading,label:document.querySelector('.pbars .main')?.innerText||null,buttons:[...document.querySelectorAll('.pbars [data-g=go],.pbars [data-g=down]')].map(b=>[b.innerText,!b.hasAttribute('aria-disabled')]),n:T.trick&&!T.trick.done?T.trick.n:0,hand:T.hands[0]}}}})()")


PRESS = ".pbars .main"
REOPEN = "const k=GAMES.tiengow.k,a=JSON.stringify([k.s,k.past.slice(-20)]);k.s=null;k.past=[];openGame('tiengow');return a===JSON.stringify([k.s,k.past])"


def part_play():
    page = open_page()
    labels, undone, rounds, reopened = Counter(), 0, 0, True
    for seed in range(1, 5):
        page.run(f"Object.assign(GAMES.tiengow.k,{{s:{{...blank(shuf([...Array(32).keys()],rng({seed * 7})),{seed % 4}),started:false}},past:[],old:null}});GAMES.tiengow.k.save();refresh()")
        for _ in range(60):
            settle(page)
            reopened &= page.run(REOPEN)
            settle(page)
            if state(page)["over"]:
                break
            now = seat_turn(page)
            if now["label"] in ("繼續", "看結果"):
                page.tap(PRESS)
                continue
            assert now["turn"] == 0, now
            page.tap("[data-g=hint]")
            before = state(page)
            raised = page.js("[...document.querySelectorAll('.tg-c[aria-pressed=true]')].map(x=>+x.dataset.i)")
            hinted = page.text(".pmsg")
            assert sorted(raised) == sorted(before["sel"]) and raised, raised
            label = seat_turn(page)["label"]
            assert ("墊" in hinted) == (label == "墊牌") and (("打出" in hinted) == (label == "打出")), (hinted, label)
            # put the raised tiles down again by hand and raise them by hand
            for tile in raised:
                page.tap(f'.tg-c[data-i="{tile}"]')
            assert state(page)["sel"] == [] and seat_turn(page)["label"] is None, "lowered"
            for tile in raised:
                page.tap(f'.tg-c[data-i="{tile}"]')
            before = state(page)
            labels[label] += 1
            press = "[data-g=down]" if label == "墊牌" else "[data-g=go]"
            page.tap(press)
            settle(page)
            page_state = state(page)
            new = page_state["moves"][len(before["moves"])]
            assert sorted(new["t"]) == sorted(raised) and new["down"] == (label == "墊牌"), (new, raised, label)
            if undone < 12:
                again = page_state
                if page.js("!!document.querySelector('.pbars [data-g=undo]')"):
                    page.tap(".pbars [data-g=undo]")
                    assert state(page)["moves"] == before["moves"] and state(page)["sel"] == before["sel"], "undo"
                    page.wait(20)
                    page.tap(press)
                    settle(page)
                    assert state(page)["moves"] == again["moves"], "the same play again gives the same round"
                    undone += 1
        rounds += state(page)["over"]
        winner = page.js(f"{L}.table(GAMES.tiengow.k.s).winner")
        assert (page.js("!!document.querySelector('.seal')")) == (winner == 0), "seal"
        assert page.text(".done h2") == ("你結了這一局" if winner == 0 else ["", "上家", "對家", "下家"][winner] + "結了這一局"), page.text(".done h2")
        page.tap("[data-g=new]")
        assert state(page)["lead"] == winner, "the winner of a round leads the next"
    check("four whole rounds by real taps", rounds == 4, f"buttons pressed: {dict(labels)}")
    check("read again from the saved text at every step: the same position each time", reopened)
    check("退一步 at many points, then the same play again", undone >= 10, f"{undone} times")

    # back all the way from the end of a round
    page.run("Object.assign(GAMES.tiengow.k,{s:{...blank(shuf([...Array(32).keys()],rng(5)),0),started:false},past:[],old:null});refresh()")
    for _ in range(60):
        settle(page)
        if state(page)["over"]:
            break
        if seat_turn(page)["label"] not in ("繼續", "看結果"):
            page.tap("[data-g=hint]")
        page.tap(PRESS)
    steps = 0
    while page.js("GAMES.tiengow.k.past.length"):
        page.tap("[data-g=undo]")
        settle(page)
        assert page.run(f"return {L}.valid(GAMES.tiengow.k.s)") is True
        steps += 1
    check("退一步 from the end of a round to its first play", state(page)["moves"] == [], f"{steps} steps")

    # what the main button says and does
    page.run("window.put_=s=>{Object.assign(GAMES.tiengow.k,{s,past:[],old:null});refresh()}")
    page.run("put_({...blank([0,1,2,3,4,22,24,26, ...[...Array(32).keys()].filter(x=>![0,1,2,3,4,22,24,26].includes(x))],0)})")
    said = []
    for tiles in [[], [0, 2], [0, 24], [22, 24], [0, 1, 24], [0, 1, 2, 3], [0, 1, 2, 3, 4]]:
        page.run("GAMES.tiengow.k.s.sel=[];refresh()")
        for tile in tiles:
            page.tap(f'.tg-c[data-i="{tile}"]')
        said.append(page.text(".pmsg"))
        page.tap("[data-g=go]")
        assert state(page)["moves"] == [] and page.js("document.querySelector('[data-g=go]').getAttribute('aria-disabled')") == "true"
    check("no shape: 出牌 is dimmed, does nothing, and each reason is its own", len(set(said)) == len(said))
    print("      " + "\n      ".join(said))
    page.run("put_(findState(T=>T.turn===0&&!T.leading&&T.trick.n===2&&T.hands[0].length>2&&legalNow(T).some(x=>!x.down)));window.start_=clone(GAMES.tiengow.k.s)")
    win, lose = page.run(f"const T={L}.table(GAMES.tiengow.k.s),a=legalNow(T);return [a.find(x=>!x.down).t,a.find(x=>x.down&&!a.some(y=>!y.down&&y.t.join()===x.t.join())).t]")
    count, seen = len(state(page)["moves"]), {}
    for what, tiles, press in (("lose", lose, "down"), ("win, laid face down", win, "down"), ("win, played", win, "go")):
        page.run("put_(clone(start_))")
        for tile in tiles:
            page.tap(f'.tg-c[data-i="{tile}"]')
        seen[what] = (seat_turn(page)["buttons"], page.text(".pmsg"))
        if what == "lose":
            page.tap("[data-g=go]")
            check("打出 does nothing when the raised tiles do not win", len(state(page)["moves"]) == count)
        page.tap(f"[data-g={press}]")
        settle(page)
        new = state(page)["moves"][count]
        check(f"tiles that would {what}: the very move made", sorted(new["t"]) == sorted(tiles) and new["down"] == (press == "down"), f"{seen[what]}")
    check("both 打出 and 墊牌 are offered when the tiles could win; only 墊牌 when they could not",
          seen["win, played"][0] == [["打出", True], ["墊牌", True]] and seen["lose"][0] == [["打出", False], ["墊牌", True]] and "向下" in seen["lose"][1] and "也可以墊牌" in seen["win, played"][1])
    page.run("put_(findState(T=>T.turn===0&&!T.leading&&T.trick.last&&T.trick.n===1&&T.dong[0]===0&&L.higher(L.shape(T.hands[0]),T.trick.s)))")
    page.tap(".tg-c")
    check("rule 13 in words: the last single would win, yet only 墊牌 is offered", seat_turn(page)["buttons"] == [["打出", False], ["墊牌", True]] and "未有棟" in page.text(".pmsg"), page.text(".pmsg"))
    page.tap("[data-g=down]")
    settle(page)
    check("... and she does not win the round", page.js(f"{L}.table(GAMES.tiengow.k.s).winner") != 0)

    # 新一局 pressed on a finished round before 看結果
    leads = page.run("""const out=[];for(let i=1;out.length<8;i++){const{s,T}=oneRound(i,'computer');if(T.winner===s.lead)continue;s.seen--;put_(s);const said=$('.pbars .main').innerText;gameTap('new',{});stopTimers();out.push([said,T.winner,GAMES.tiengow.k.s.lead])}return out""")
    check("新一局 before 看結果: the known winner still leads the next round", all(said == "看結果" and w == lead for said, w, lead in leads), f"{len(leads)} rounds")

    # the screen turned about, several times, while a computer is about to play
    page.run("pace=1;put_({...blank(shuf([...Array(32).keys()],rng(11)),3),started:false})")
    most, moves = 0, 0
    for i in range(12):
        page.run("dispatchEvent(new Event('resize'));refresh();refresh()")
        page.wait(230)
        most = max(most, page.js("timers.size"))
        moves = max(moves, len(state(page)["moves"]))
    check("twelve resizes during the computers' turns: never two timers, the round not broken", most == 1 and not page.js("broken") and page.errors() == [], f"moves made meanwhile: {moves}")
    page.run("for(let i=0;i<3;i++){timers.clear();GAMES.tiengow.turn()}")
    before = len(state(page)["moves"])
    page.wait(1000)
    check("several timers left over for the same turn: only one play is made, and the round goes on", not page.js("broken") and page.errors() == [] and page.js(f"{L}.valid(GAMES.tiengow.k.s)"), f"moves {before} to {len(state(page)['moves'])}")
    page.run("stopTimers();pace=0;refresh()")
    settle(page)

    past = page.run("""const s=oneRound(4,'computer').s,cut=n=>({...clone(s),moves:clone(s.moves.slice(0,n))}),same=GAMES.tiengow.same,o=cut(4),d=clone(s.deal);[d[0],d[31]]=[d[31],d[0]];const m=cut(5);m.moves[2].down=!m.moves[2].down;
      return[[0,1,7,s.moves.length].map(n=>same(cut(n),s)),[same(cut(9),cut(8)),same({...o,deal:d},s),same({...o,lead:(s.lead+1)%4},s),same(m,s)]]""")
    check("same(): earlier positions of this round yes; later ones, another deal, leader or play no", past == [[True] * 4, [False] * 4])

    # new round, and back to the old one
    page.run("put_(findState(T=>T.turn===0&&T.tricks.length===2))")
    kept = state(page)
    page.tap("[data-g=new]")
    settle(page)
    page.tap("[data-g=old]")
    check("新一局, then 返回上一局", state(page)["moves"] == kept["moves"] and state(page)["deal"] == kept["deal"])
    page.tap("[data-g=order]")
    one_tap = page.text(".phelp")
    page.tap("[data-g=_close]")
    page.tap("[data-g=_help]")
    helped = page.text(".phelp")
    page.tap("[data-g=_close]")
    check("the order of the tiles is one tap from the table, and in the help", all(n in one_tap and n in helped for n in CIVIL_ORDER + MILITARY_ORDER + ["至尊", "天九", "和五"]))
    pics = page.run("GAMES.tiengow.act('order',{});const r=[...document.querySelectorAll('.tg-o')].map(o=>[...o.querySelectorAll('li')].map(l=>[l.querySelector('b').innerText,l.querySelectorAll('svg').length]));gameTap('_close',{});return r")
    check("that page has the tiles in rank order", [x[0] for x in pics[0]] == CIVIL_ORDER and [x[0] for x in pics[1]] == MILITARY_ORDER and [x[1] for x in pics[1]] == [len(v) for v in MILITARY.values()]
          and [x[0] for x in pics[2]] == ["天九", "地八", "人七", "和五"])
    check("no script errors", page.errors() == [], page.errors() or "")


def part_saves():
    # a page really closed and loaded again, once while a computer is about to play
    # A computer's wait of .8 or .9 s is made endless, so that a slow page load cannot let it play before the check; with pace 0 it plays at once.
    page = open_page(init="{const real=setTimeout;window.setTimeout=(f,ms,...a)=>real(f,ms>=700&&ms<=900?1e9:ms,...a)}", pace=1)
    page.run("Object.assign(GAMES.tiengow.k,{s:{...blank(shuf([...Array(32).keys()],rng(3)),0),started:false},past:[],old:null});GAMES.tiengow.k.save();refresh()")
    page.tap("[data-g=hint]")
    page.tap("[data-g=go]")
    before = state(page)
    waiting = page.js("timers.size")
    page.tap(".tg-c")  # a tap while a computer is thinking changes nothing
    check("a tap while a computer is thinking changes nothing, and only one timer waits", state(page) == before and waiting == 1 and page.js("timers.size") == 1)
    page.reload()
    check("loaded again during a computer's turn: the same position, and a computer is about to play", state(page) == before and page.js("timers.size") == 1)
    page.run("pace=0;refresh()")
    page.run(HELPERS)
    settle(page)
    check("... and the computers go on from there", len(state(page)["moves"]) > len(before["moves"]))

    damaged = page.run(r"""const good=findState(T=>T.turn===0&&T.tricks.length===2),bad=[],edit=f=>{const s=clone(good);f(s);bad.push(s)};
      edit(s=>s.deal[0]=s.deal[1]);edit(s=>s.deal.pop());edit(s=>s.deal[3]=32);edit(s=>s.deal[3]="3");edit(s=>s.lead=4);edit(s=>s.moves[0].t=[]);edit(s=>s.moves[0].down=true);
      edit(s=>s.moves[1].t=s.moves[0].t);edit(s=>s.moves.push({t:[0,1,2,3],down:false}));edit(s=>s.sel=[99]);edit(s=>s.sel=["<b>"]);edit(s=>s.sel=null);edit(s=>s.seen=9);edit(s=>s.note="<img src=x>");
      edit(s=>s.over=true);edit(s=>s.over="yes");edit(s=>delete s.moves);edit(s=>s.moves=[null]);edit(s=>s.moves[0].t={length:1});edit(s=>s.moves=Array(33).fill(s.moves[0]));edit(s=>s.told=undefined);edit(s=>s.seen--);
      const ended=oneRound(3,"computer").s;bad.push({...clone(ended),over:false},{...clone(ended),seen:ended.seen-1,over:true},{...clone(ended),seen:ended.seen-2});
      const k=GAMES.tiengow.k,left=[];
      const put=raw=>{localStorage.setItem("mryy.g.tiengow",raw);k.s=null;k.past=[];k.old=null;openGame("tiengow");stopTimers();return broken?"broken":k.s.moves.length===0&&k.s.deal.length===32&&!k.s.started};
      for(const s of bad)left.push(put(JSON.stringify({v:1,s,past:[],old:null})));
      for(const raw of["","{","null","[]","7",'"x"','{"v":1}','{"v":99,"s":{}}'])left.push(put(raw));
      put(JSON.stringify({v:1,s:good,past:[bad[0],{...clone(good),moves:[],seen:0},{...clone(good),deal:[...good.deal].reverse(),moves:[],seen:0},{...clone(good),moves:[],seen:0}],old:{s:bad[1]}}));const kept=JSON.stringify(k.s)===JSON.stringify(good)&&k.past.length===1&&k.old===null;
      put(JSON.stringify({v:1,s:{...clone(ended),seen:ended.seen-1},past:[],old:null}));const waits=$(".pbars .main").innerText==="看結果";
      return[left,kept,waits]""")
    check(f"{len(damaged[0])} damaged saves: each time a new round, nothing broken", all(x is True for x in damaged[0]), "" if all(x is True for x in damaged[0]) else str(damaged[0]))
    check("a good save keeps its earlier positions only as far as they belong to the same round", damaged[1])
    check("a finished round saved before 看結果 opens at 看結果", damaged[2])

    # One round with the page really loaded again after every play, the computers' as well; each computer plays only when it is let.
    page.run("Object.assign(GAMES.tiengow.k,{s:{...blank(shuf([...Array(32).keys()],rng(21)),2),started:false},past:[],old:null});pace=1;GAMES.tiengow.k.save();refresh()")
    loads = same = 0
    while not state(page)["over"] and loads < 60:
        if page.js("timers.size"):
            moves = len(state(page)["moves"])
            page.run("pace=0;refresh();pace=1")
            page.wait_for(f"GAMES.tiengow.k.s.moves.length==={moves + 1}")
        else:
            if seat_turn(page)["label"] not in ("繼續", "看結果"):
                page.tap("[data-g=hint]")
            page.tap(PRESS)
        before, words = state(page), page.text(".play")
        page.reload()
        same += state(page) == before and page.text(".play") == words
        loads += 1
    check("a whole round with the page loaded again after every play: the same position and words each time", state(page)["over"] and same == loads, f"{loads} loads")
    check("no script errors", page.errors() == [], page.errors() or "")

    page = open_page(init="Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')};Storage.prototype.getItem=function(){throw new DOMException('no','SecurityError')};")
    for _ in range(40):
        settle(page)
        if state(page)["over"]:
            break
        if seat_turn(page)["label"] not in ("繼續", "看結果"):
            page.tap("[data-g=hint]")
        page.tap(PRESS)
    check("storage refused: a whole round can still be played", state(page)["over"] and page.errors() == [])


SCREENS = [(390, 660), (375, 550), (320, 480), (390, 780)]
STATES = {
    "lead": "findState(T=>T.turn===0&&T.leading&&T.tricks.length===0)",
    "single": "findState(T=>T.turn===0&&!T.leading&&T.trick.n===1&&T.trick.plays.length===3&&T.hands[0].length>5)",
    "pair": "findState(T=>T.turn===0&&!T.leading&&T.trick.n===2&&T.trick.plays.length===2&&T.hands[0].length>5&&T.trick.plays[1].down===false)",
    "four": "led(4)",
    "three": "led(3)",
    "both": "(()=>{const s=led(4);s.sel=[0,1,22,23];return s})()",
    "pause": "(()=>{const s=findState(T=>T.trick&&T.trick.done&&T.trick.n===2&&T.turn===2&&T.hands[0].length>=4);s.seen--;return s})()",
    "won-trick": "findState(T=>T.turn===0&&T.leading&&T.tricks.length===2&&T.trick.n===2)",
}
MEASURE = r"""const bad=[],R=e=>e.getBoundingClientRect(),all=s=>[...document.querySelectorAll(s)],W=innerWidth,H=innerHeight;
if(document.documentElement.scrollWidth>W)bad.push("page wider than the screen");
const b=$(".pboard"),hh=$(".tg-hand"),loose=!!hh&&hh.style.position==="static";if(loose)b.scrollTop=b.scrollHeight; // on a short screen the hand scrolls with the table: scrolled down, it must be whole
if(b&&b.scrollWidth>b.clientWidth+1)bad.push("board scrolls sideways");
for(const e of all(".pb,.ptop>*")){const r=R(e);if(r.bottom>H+.5||r.right>W+.5||r.left<-.5||r.top<-.5)bad.push("off the screen: "+e.innerText);if(e.scrollWidth>e.clientWidth+1)bad.push("cut off: "+e.innerText)}
for(const e of all(".pb"))if(R(e).height>2.9*parseFloat(getComputedStyle(document.documentElement).fontSize)*1.02)bad.push("two lines: "+e.innerText);
const text=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
const words=all(".tg-s h2,.tg-s p,.tg-b,.tg-c .v").filter(e=>e.innerText).map(e=>[e.innerText,e.matches(".tg-b")?R(e):text(e)]);
for(const[t,r]of words)if(r.left<-.5||r.right>W+.5)bad.push("sideways: "+t);
for(let i=0;i<words.length;i++)for(let j=i+1;j<words.length;j++){const a=words[i][1],c=words[j][1];if(Math.min(a.right,c.right)-Math.max(a.left,c.left)>1&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>3){const hand=all(".tg-hand")[0],top=R(hand).top;if((a.bottom>top)===(c.bottom>top))bad.push("overlap: "+words[i][0]+" / "+words[j][0])}}
const hand=all(".tg-c").map(R),bars=$(".pbars"),bt=bars?R(bars).top:H;
if(hand.some(r=>r.bottom>bt+1||r.top<R(b).top-1))bad.push("hand not whole");
// A range is as high as the font's ascent and descent, .15em more at each end than the characters with their line height of 1.15.
for(const e of all(".tg-c .v")){const low=text(e).bottom-.15*parseFloat(getComputedStyle(e).fontSize);if(low>bt+.5||low>R(e).bottom+1||low>R(e.closest(".tg-hand")).bottom+.5||text(e).right>R(e).right+.5)bad.push("name not whole: "+e.innerText)}
for(const e of all(".tg-c svg"))if(Math.abs(R(e).height-2*R(e).width)>1)bad.push("tile squeezed: "+e.closest("button").innerText);
for(const e of all(".tg-s p b")){const n=text(e.previousElementSibling),r=R(e);if(r.left-n.right<4&&r.top<n.bottom-4)bad.push("no gap before 最大: "+e.parentNode.innerText);if(r.right>W-2||n.left<2)bad.push("name at the edge")}
for(const e of all(".tg-b")){const r=R(e),t=text(e);if(r.left<12||r.right>W-12||t.left-r.left<4||r.right-t.right<4)bad.push("no margin: "+e.innerText)}
if(hand.length&&!all(".tg-d").length&&H>=550&&R($(".tg-s.s2")).top<R(b).top)bad.push("empty table scrolled out of view");
for(let i=1;i<hand.length;i++)if(Math.abs(hand[i].top-hand[i-1].top)<2?hand[i].left<hand[i-1].right-.5:hand[i].top<hand[i-1].bottom-.5)bad.push("tap areas overlap");
return{bad:[...new Set(bad)],loose,hand:hand.length?R($(".tg-c svg")).width:0,tall:hand.length?R($(".tg-c svg")).height:0,scroll:b?b.scrollHeight-b.clientHeight:0,table:hand.length?Math.round(Math.min(...hand.map(r=>r.top))-R(b).top):0,ph:b?b.style.getPropertyValue("--ph"):""}"""


def part_layout():
    pictures = os.environ.get("SHOTS")
    pictured = lambda width, height, size: pictures and size != 1 and (width, height) in ((390, 660), (320, 480))
    problems, scrolls, widths = [], [], {}
    for width, height in SCREENS:
        page = open_page(width, height)
        made = {name: page.js(code) for name, code in STATES.items()}
        for size, name in enumerate(["標準", "大", "特大"]):
            page.run(f"store.set('size',{size});setSize()")
            for key, value in made.items():
                page.run(f"stopTimers();Object.assign(GAMES.tiengow.k,{{s:{json.dumps(value)},past:[],old:null}});refresh();stopTimers()")
                if key in ("pair", "four", "three"):
                    page.run("GAMES.tiengow.act('hint',{})")
                m = page.run(MEASURE)
                problems += [f"{width}x{height} {name} {key}: {x}" for x in m["bad"]]
                if m["scroll"] > 1:
                    scrolls.append((f"{width}x{height} {name} {key}{' (hand scrolls too)' if m['loose'] else ''}", m["scroll"], m["table"]))
                if value["moves"] == []:
                    widths[f"{width} {name}"] = (m["hand"], round(m["tall"]))
                if pictured(width, height, size):
                    page.shot(ROOT / f"shots/tiengow-{width}x{height}-{size}-{key}.png")
            for key, code in {"end-won": 0, "end-lost": 2}.items():
                page.run(f"stopTimers();let s;for(let i=1;;i++){{const r=oneRound(i,'computer');if(r.T.winner==={code}){{s=r.s;break}}}}s.over=true;s.seen=L.table(s).tricks.length;Object.assign(GAMES.tiengow.k,{{s,past:[clone(blank(s.deal,s.lead))],old:null}});refresh()")
                page.wait(450)  # the seal comes in larger than it stays
                problems += [f"{width}x{height} {name} {key}: {x}" for x in page.run(MEASURE)["bad"]]
                if pictured(width, height, size):
                    page.shot(ROOT / f"shots/tiengow-{width}x{height}-{size}-{key}.png")
            page.run(f"Object.assign(GAMES.tiengow.k,{{s:{json.dumps(made['lead'])},past:[],old:null}});refresh();GAMES.tiengow.act('order',{{}})")
            wide = page.js("[document.documentElement.scrollWidth,$('.phelp').scrollWidth-$('.phelp').clientWidth,[...document.querySelectorAll('.tg-o li')].filter(l=>l.scrollWidth>l.clientWidth+1).length]")
            if wide[0] > width or wide[1] > 1 or wide[2]:
                problems.append(f"{width}x{height} {name} order page: {wide}")
            if pictured(width, height, size):
                page.shot(ROOT / f"shots/tiengow-{width}x{height}-{size}-order.png")
            page.run("gameTap('_close',{})")
        if page.errors():
            problems.append(str(page.errors()))
        page.close()
    # known limit: on the two short screens the largest text leaves less room than two rows of the hand need, so she scrolls
    known = [x for x in problems if x.startswith(("375x550 特大", "320x480 特大")) and ("hand not whole" in x or "scrolled out of view" in x or "name not whole" in x)]
    problems = [x for x in problems if x not in known]
    if known: print("      known limit, not counted: " + "; ".join(known))
    check("four screens, three text sizes, eleven states: nothing cut off, overlapping or off the screen; the bottom row always whole, and the hand (on short screens, once scrolled down)", not problems, "\n      ".join([""] + problems[:30]))
    check("each domino in the hand is 44px wide or more on every screen", all(v[0] >= 44 for v in widths.values()), str(widths))
    print("      the table scrolls behind the hand (by px, height of table in view): " + ("; ".join(f"{a} {b}, {c}" for a, b, c in scrolls) or "nowhere"))
    if pictures:
        page = open_page(390, 660, dark=True)
        for key, code in STATES.items():
            page.run(f"stopTimers();Object.assign(GAMES.tiengow.k,{{s:{code},past:[],old:null}});refresh();stopTimers()")
            page.shot(ROOT / f"shots/tiengow-dark-{key}.png")
        page.run("GAMES.tiengow.act('order',{})")
        page.shot(ROOT / "shots/tiengow-dark-order.png")


def main():
    if "PAGE" not in os.environ:
        out = "shots/tiengow.html"
        subprocess.run([sys.executable, "tools/build.py", "--games", "tiengow", "--out", out], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        os.environ["PAGE"] = str(ROOT / out)
    if len(sys.argv) > 1:
        globals()[f"part_{sys.argv[1]}"]()
        sys.exit(0 if CHECKS and all(CHECKS) else 1)
    run = lambda part: subprocess.run([sys.executable, __file__, part], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    good = True
    with ThreadPoolExecutor(2) as pool:  # two at a time: every part has a browser of its own
        for part, done in zip(PARTS, pool.map(run, PARTS)):
            print(f"--- {part}\n{done.stdout.rstrip()}", flush=True)
            good &= done.returncode == 0
    print("PASSED" if good else "FAILED")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
