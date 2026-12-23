#!/usr/bin/env python3
"""疊牌: tests in the system's WebKit. PAGE=<file> tests a page already built; otherwise one is built first.

The rule for free tiles is written again here, from the occupied half-squares, and not taken from the game."""
import json, os, subprocess, sys, time
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from browser import Page  # noqa: E402

SIZES = ("36", "72", "144")
SCREENS = ((390, 660), (375, 550), (320, 480), (390, 780))
failures = []


def check(ok, what):
    if not ok and len(failures) < 40:
        failures.append(what)
        print("  FAILED:", what)


def built():
    if os.environ.get("PAGE"):
        return Path(os.environ["PAGE"]).resolve()
    out = subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--games", "stack", "--out", "shots/stack.html"],
                         capture_output=True, text=True)
    if out.returncode:
        sys.exit("FAILED: the page could not be built\n" + out.stdout + out.stderr)
    return ROOT / "shots/stack.html"


# ---------- the rule, written independently ----------
def cells(p):
    return {(p[0] + i, p[1] + j) for i in (0, 1) for j in (0, 1)}


def free_tiles(at, here):
    """Free: no half-square above it is occupied, at any height, and the column of half-squares beside
    its left edge or beside its right edge is wholly empty on its own layer."""
    filled = {(x, y, at[i][2]) for i in here for x, y in cells(at[i])}
    top = max((z for _, _, z in filled), default=0)
    out = set()
    for i in here:
        x, y, z = at[i]
        if any((cx, cy, h) in filled for cx, cy in cells(at[i]) for h in range(z + 1, top + 1)):
            continue
        if not any((x - 1, y + j, z) in filled for j in (0, 1)) or not any((x + 2, y + j, z) in filled for j in (0, 1)):
            out.add(i)
    return out


def replay(at, faces, here, sol):
    """'' if the recorded solution takes every tile in `here`, two free and identical ones at a time."""
    here = set(here)
    if sorted(sol) != sorted(here):
        return "the solution does not hold every tile once"
    for a, b in zip(sol[::2], sol[1::2]):
        free = free_tiles(at, here)
        if a not in free or b not in free:
            return f"{a} and {b} are not both free"
        if faces[a] != faces[b]:
            return f"{a} and {b} differ"
        here -= {a, b}
    return "tiles left over" if here else ""


def can_clear(at, here, seen=None):
    """Can these places be emptied two free tiles at a time, whatever the faces? Every way is tried."""
    seen = set() if seen is None else seen
    if not here:
        return True
    if here in seen:
        return False
    seen.add(here)
    free = sorted(free_tiles(at, here))
    return any(can_clear(at, here - {a, b}, seen) for n, a in enumerate(free) for b in free[n + 1:])


def flat_places(p, count):
    return p.js(f"GAMES.stack.lib.flatAt({count})")


def state_places(p, s):
    if s["flat"] is None:
        return boards[s["size"]][s["b"]]["at"]
    at = [None] * int(s["size"])
    for i, place in zip(s["flat"], flat_places(p, len(s["flat"]))):
        at[i] = place
    return at


def split(t):
    return [t[i:i + 2] for i in range(0, len(t), 2)]


def left(s):
    return [i for i, c in enumerate(s["here"]) if c == "1"]


def state(p):
    return p.js("GAMES.stack.k.s")


def start(p, size, b=0):
    p.run(f"const m=store.get('stack',null)||{{next:{{}}}};m.size='{size}';m.next=Object.assign({{'36':0,'72':0,'144':0}},m.next,{{'{size}':{b}}});"
          f"store.set('stack',m);GAMES.stack.k.restart('{size}');refresh()")


def tap(p, i):
    p.tap(f'.t[data-i="{i}"]')


# ---------- the parts ----------
def test_boards():
    names = [b["name"] for z in SIZES for b in boards[z]]
    check(len(names) == 12 and len(set(names)) == 12, f"twelve boards with different names: {names}")
    for z in SIZES:
        for b in boards[z]:
            at, layers = b["at"], {}
            for tile in at:
                layers.setdefault(tile[2], []).append(tile)
            check(len(at) == int(z), f"{b['name']}: {len(at)} places")
            check(sorted(layers) == list(range(len(layers))), f"{b['name']}: a layer is missing")
            for n, tiles in layers.items():
                here = set().union(*map(cells, tiles))
                check(len(here) == 4 * len(tiles), f"{b['name']}: tiles overlap on layer {n}")
                check(not n or here <= set().union(*map(cells, layers[n - 1])), f"{b['name']}: a tile on layer {n} hangs in the air")
            check(z != "144" or len(layers) >= 4, f"{b['name']}: only {len(layers)} layers")
    print("boards: 12, right number of tiles, none overlapping, all supported")


def test_deals(p, times={"36": 60, "72": 40, "144": 20}):
    total = 0
    for z in SIZES:
        for n, b in enumerate(boards[z]):
            for d in p.js(f"Array.from({{length:{times[z]}}},(_,i)=>{{const s=GAMES.stack.lib.deal('{z}',{n},rng(i*7919+{n}));return[s.t,s.sol,s.flat]}})"):
                faces, total = split(d[0]), total + 1
                check(d[2] is None, f"{b['name']}: a new board was laid flat")
                check(all(c % 2 == 0 for c in Counter(faces).values()) and len(faces) == int(z), f"{b['name']}: faces not in pairs")
                bad = replay(b["at"], faces, range(int(z)), d[1])
                check(not bad, f"{b['name']}: {bad}")
        order = [p.run(f"GAMES.stack.k.restart('{z}');return GAMES.stack.k.s.b") for _ in range(5)]
        check(len(set(order[:4])) == 4 and order[0] == order[4], f"{z}: boards do not rotate: {order}")
    print(f"deals: {total} new boards, each cleared by its recorded solution; four boards of each size in turn")


SHUFFLE = """(async()=>{const L=GAMES.stack.lib,out=[];for(const [size,b,keep,seed] of %s){const r=rng(seed),s=L.deal(size,b,r);
let at=L.places(s);const here=L.present(s);
if(Array.isArray(keep))here.forEach((_,i)=>{here[i]=keep.includes(i)?1:0});
else{let n=here.length;while(n>keep){const f=L.freeOf(at,here);here[f[r()*f.length|0]]=0;n--}}
const on=here.map((h,i)=>h?i:-1).filter(i=>i>=0),t=s.t.match(/../g),k=shuf(L.KINDS,r);on.forEach((i,j)=>{t[i]=k[(j>>1)%%k.length]});
s.t=t.join('');s.here=here.join('');s.sol=[];const before=s.t,t0=performance.now();L.reshuffle(s,r);
out.push({s,before,ms:performance.now()-t0,ok:L.valid(Object.assign({},s,{started:true,over:false}))})}return out})()"""


def test_shuffles(p):
    jobs = [[z, n, keep, 100 * keep + n] for z in SIZES for n in range(4) for keep in range(2, int(z) + 1, 2 if z != "144" else 6)]
    jobs += [[z, n, keep, seed] for z in SIZES for n in range(4) for keep in (2, 4, 6, 8, 10) for seed in (1, 2, 3)]
    village = boards["144"][0]["at"]
    tower = [village.index(q) for q in ([0, 0, 0], [0, 0, 1], [1, 1, 2], [1, 1, 3], [2, 1, 4])]
    other = [village.index(q) for q in ([14, 14, 0], [14, 14, 1], [13, 13, 2], [13, 13, 3], [12, 13, 4])]
    must = [(tower[:2], True), (tower[:3] + other[:1], True), (tower[:4], True), (tower[:4] + other[:2], True), (tower[:2] + other[:2], False),
            (tower[:3] + other[:3], False), (tower[:4] + other[:4], False), (tower + other, False)]
    done = p.js(SHUFFLE % json.dumps(jobs + [["144", 0, keep, 5] for keep, _ in must]))
    flat = 0
    for n, d in enumerate(done):
        s, what = d["s"], f"shuffle {n} of {len(left(d['s']))} tiles"
        here, old, new = left(s), split(d["before"]), split(s["t"])
        check(Counter(old[i] for i in here) == Counter(new[i] for i in here), f"{what}: the faces changed")
        bad = replay(state_places(p, s), new, here, s["sol"])
        check(not bad, f"{what}: {bad}")
        check(d["ok"], f"{what}: the state would not load again")
        if s["flat"] is not None:
            flat += 1
            check(set(s["flat"]) == set(here), f"{what}: laid flat with the wrong tiles")
            check(free_tiles(state_places(p, s), here) == set(here), f"{what}: laid flat, but not every tile is free")
            check(len(here) > 14 or not can_clear(boards[s["size"]][s["b"]]["at"], frozenset(here)), f"{what}: laid flat although the places can be cleared")
    for (keep, want), d in zip(must, done[len(jobs):]):
        check((d["s"]["flat"] is not None) == want, f"tower {keep}: laid flat = {d['s']['flat'] is not None}")
    print(f"shuffles: {len(done)} remainders of 2 to 144 tiles, same faces, all winnable; {flat} laid flat; slowest {max(d['ms'] for d in done):.0f} ms")


def test_hints(p):
    out = p.js("""(async()=>{const L=GAMES.stack.lib,out=[];for(const size of ['36','72','144'])for(let b=0;b<4;b++)for(let g=0;g<2;g++){
const r=rng(b*31+g+ +size),s=L.deal(size,b,r);for(let n=0;;n++){const m=L.movesOf(s);if(n%5===0||!m.length){const t0=performance.now(),h=L.hintFor(s,r);out.push([size,b,s.t,s.here,h,performance.now()-t0])}
if(!m.length)break;const x=m[r()*m.length|0];s.here=[...s.here].map((c,i)=>x.includes(i)?'0':c).join('')}}return out})()""")
    for size, b, t, here, hint, _ in out:
        faces, on = split(t), {i for i, c in enumerate(here) if c == "1"}
        free = free_tiles(boards[size][b]["at"], on)
        exists = max(Counter(faces[i] for i in free).values(), default=0) > 1
        check((hint is not None) == exists, f"hint {hint} but a pair exists: {exists}")
        check(hint is None or (set(hint) <= free and len(set(hint)) == 2 and faces[hint[0]] == faces[hint[1]]), f"the hint {hint} is not legal")
    # following the hints from the first move clears the board
    won = p.js("""(async()=>{let n=0;const L=GAMES.stack.lib;for(const size of ['36','72','144'])for(let b=0;b<4;b++){const s=L.deal(size,b,rng(b+77));let h;
while((h=L.hintFor(s)))s.here=[...s.here].map((c,i)=>h.includes(i)?'0':c).join('');if(!L.leftOf(s))n++}return n})()""")
    check(won == 12, f"only {won} of 12 boards were cleared by following the hints")
    print(f"hints: {len(out)} positions of random play, every hint legal; 12 of 12 boards cleared by hints; slowest {max(o[5] for o in out):.0f} ms")


def test_taps(p):
    start(p, "36", 0)
    s = state(p)
    at, faces = state_places(p, s), split(s["t"])
    free = sorted(free_tiles(at, left(s)))
    a = free[0]
    b = next(i for i in free if faces[i] != faces[a])
    tap(p, a)
    check(p.js(f"document.querySelector('.t[data-i=\"{a}\"]').getAttribute('aria-pressed')") == "true", "a picked tile is not marked as pressed")
    tap(p, a)
    check(state(p)["sel"] == -1, "a second tap does not put the tile down")
    tap(p, a)
    tap(p, b)
    check(state(p)["sel"] == b and len(left(state(p))) == 36, "a tile that does not match does not take over the choice")
    for i in set(range(36)) - set(free):
        filled = {(x, y, at[j][2]) for j in range(36) for x, y in cells(at[j])}
        over = any((x, y, h) in filled for x, y in cells(at[i]) for h in range(at[i][2] + 1, 6))
        p.run(f"document.querySelector('.t[data-i=\"{i}\"]').click()")
        said = p.text(".pmsg .now")
        check(said == ("上面有牌壓住" if over else "左右兩邊都有牌"), f"tile {i}: {said}")
    check(state(p)["sel"] == b and not p.js("GAMES.stack.k.past.length"), "a tile that is not free changed the game")
    print("taps: pick, put down, change choice; every blocked tile says the right reason")


def test_full_games(p):
    for n, z in enumerate(SIZES):
        start(p, z, n)
        sol = state(p)["sol"]
        for count, i in enumerate(sol):
            tap(p, i)  # no waiting: a tap while the last pair fades must count
            if count == len(sol) // 2 | 1:
                check(len(left(state(p))) == len(sol) - count - 1, f"{z}: a quick tap was lost")
        p.wait_for("!!document.querySelector('.seal')", 5)
        check(state(p)["over"] is True and "全部配對完成" in p.text(), f"{z}: no ending")
        check(p.js("document.querySelectorAll('.done [data-g=new]').length") == 3, f"{z}: the other sizes are not offered at the end")
        old = state(p)["b"]
        p.tap(".done .btn[data-g=new]")
        s = state(p)
        check(s["size"] == z and s["b"] != old and len(left(s)) == int(z), f"{z}: no next board after one tap")
    print("full games: 36, 72 and 144 tiles cleared by real taps, and the next board one tap away")


def test_undo_and_reload(p):
    start(p, "72", 1)
    first = state(p)
    for i in first["sol"][:12]:
        tap(p, i)
    p.tap("[data-g=mix]")
    check(state(p)["t"] != first["t"] and len(left(state(p))) == 60, "洗牌 did not shuffle")
    for i in state(p)["sol"][:6]:
        tap(p, i)
    before = state(p)
    p.reload()
    check(state(p) == before, "the game is not the same after loading the page again")
    steps = 0
    while p.js("GAMES.stack.k.past.length"):
        p.tap("[data-g=undo]")
        steps += 1
    s = state(p)
    check(steps == 10 and s["t"] == first["t"] and s["here"] == first["here"] and not s["started"] and s["sel"] == -1, f"undo did not reach the start ({steps} steps)")
    check(p.js("document.querySelectorAll('.t:not(.off)').length") == 72, "not every tile is back on the screen")
    # a new game keeps the old one until the first move
    tap(p, s["sol"][0])
    tap(p, s["sol"][1])
    kept = state(p)
    p.tap("[data-g=choose]")
    p.tap('.sizes [data-i="144"]')
    check(state(p)["size"] == "144", "the size chosen is not dealt")
    p.tap("[data-g=old]")
    check(state(p) == kept, "返回上一局 does not give the old game back")
    # the size is also in the help page
    p.tap("[data-g=_help]")
    p.tap('.pick [data-i="36"]')
    check(p.js("document.querySelector('.pick [data-i=\"36\"]').getAttribute('aria-pressed')") == "true", "the size chosen in the help page is not marked")
    p.tap(".phelp .btn[data-g=_close]")
    check(p.js("document.querySelectorAll('.t').length") == 36, "the help page's size is not dealt")
    # leaving in the middle of choosing comes back to the board
    p.tap("[data-g=choose]")
    p.js("void (location.hash='#/game')")
    p.wait(60)
    p.js("void (location.hash='#/game/stack')")
    p.wait(60)
    check(p.js("document.querySelectorAll('.t').length") == 36, "the board is not shown after leaving the page of sizes")
    print("undo to the start through a shuffle; reload; return to the last game; size from both places")


def test_stuck(p):
    """Two different pairs, each tile lying on its twin's partner: no move, then a shuffle that must lay flat."""
    start(p, "144", 0)
    village = boards["144"][0]["at"]
    keep = [village.index(q) for q in ([0, 0, 0], [0, 0, 1], [1, 1, 2], [1, 1, 3])]
    p.run(f"""const s=GAMES.stack.k.s,t=s.t.match(/../g),on={json.dumps(keep)};['m1','m2','m1','m2'].forEach((f,n)=>t[on[n]]=f);
        s.t=t.join('');s.here=[...s.here].map((_,i)=>on.includes(i)?'1':'0').join('');s.sol=[];s.started=true;refresh()""")
    check("沒有成對的牌" in p.text(".pmsg") and p.js("document.querySelector('[data-g=mix]').classList.contains('main')"), "a stuck game does not say so")
    p.tap("[data-g=mix]")
    s = state(p)
    check(s["flat"] is not None and "鋪平" in p.text(".pmsg"), "the tower was not laid flat, or it is not said")
    p.shot(ROOT / "shots/stack-flat.png")
    p.tap("[data-g=undo]")
    check(state(p)["flat"] is None and len(left(state(p))) == 4, "undo does not bring the tower back")
    p.tap("[data-g=mix]")
    for i in state(p)["sol"]:
        tap(p, i)
    p.wait_for("!!document.querySelector('.seal')", 5)
    print("stuck: said, shuffled flat, undone, cleared")


def test_saves(page):
    p = Page(390, 660)
    p.goto(page)
    good = state(p)
    # sorted, the last two tiles are a pair: without them every other face is still in pairs, so only the line breaks are wrong
    in_order = {**good, "t": "".join(sorted(split(good["t"])))}
    line_breaks = {**in_order, "t": in_order["t"][:68] + '"\n"\n'}
    check(p.js(f"GAMES.stack.lib.valid({json.dumps(in_order)})") is True, "the save the line breaks are put into is itself refused")
    bad = [None, 5, "x", [], {}, {"size": "36"}, {**good, "t": "<b>" * 24}, {**good, "t": good["t"][:-2]}, line_breaks, {**good, "t": good["t"][:70] + "\n\n"}, {**good, "t": good["t"][1:] + good["t"][0]},
           {**good, "t": good["t"][:70] + "m0"}, {**good, "t": good["t"][:70] + "z8"}, {**good, "here": "1" * 35}, {**good, "here": "0" + good["here"][1:]},
           {**good, "b": 9}, {**good, "b": "0"}, {**good, "size": "99"}, {**good, "sel": 99}, {**good, "sel": "0"}, {**good, "hint": [0]}, {**good, "hint": [0, 1, 2]},
           {**good, "sol": [0, 0]}, {**good, "flat": [0, 1]}, {**good, "flat": "all"}, {**good, "msg": "<img src=x onerror=alert(1)>"}, {**good, "msg": {"c": "<b>", "i": 0}},
           {**good, "msg": {"c": "pair", "i": 500}}, {**good, "over": True}, {**good, "started": 1}, {**good, "here": "0" * 36}]
    results = p.js(f"{json.dumps(bad)}.map(s=>{{try{{return GAMES.stack.lib.valid(s)===true}}catch(e){{return false}}}})")
    check(not any(results), f"damaged saves accepted: {[n for n, ok in enumerate(results) if ok]}")
    check(p.js(f"GAMES.stack.lib.valid({json.dumps(good)})") is True, "a good save is refused")
    for raw in ("{broken", json.dumps({"v": 1, "s": line_breaks, "past": [line_breaks]}), json.dumps({"v": 1, "s": bad[6], "past": [bad[8]], "old": {"s": bad[9]}}), json.dumps({"v": 9, "s": good})):
        p.run(f"localStorage.setItem('mryy.g.stack',{json.dumps(raw)});localStorage.setItem('mryy.stack',{json.dumps(raw)})")
        p.reload()
        check(len(left(state(p))) == 36 and p.js("document.querySelectorAll('.t').length") == 36 and not p.errors(), f"a damaged save is not replaced: {raw[:40]}")
    p.close()
    q = Page(390, 660, init="for(const f of ['getItem','setItem'])Storage.prototype[f]=()=>{throw new DOMException('no','QuotaExceededError')};")
    q.goto(page)
    s = state(q)
    for i in s["sol"][:4]:
        tap(q, i)
    check(len(left(state(q))) == 32 and not q.errors(), "the game does not work when storage is refused")
    q.close()
    print(f"saves: {len(bad)} damaged states refused, page recovers from 4 damaged saves, plays with storage refused")


LAYOUT = """(async()=>{const out=[],q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],k=GAMES.stack.k,bad=[];
const wide=()=>document.documentElement.scrollWidth>innerWidth||all('.pboard,.phelp').some(e=>e.scrollWidth>e.clientWidth);
const inside=()=>all('.pbars .pb,.ptop button').every(e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+.5&&r.left>=0&&r.right<=innerWidth+.5&&e.scrollWidth<=e.clientWidth+1&&r.height>=44&&r.height<=5*parseFloat(getComputedStyle(document.documentElement).fontSize)});
const said=()=>{const m=q('.pmsg').getBoundingClientRect(),b=q('.pboard').getBoundingClientRect();return['.now','.left'].every(x=>{const r=q(x).getBoundingClientRect();return r.height>10&&r.top>=m.top-.5&&r.bottom<=m.bottom+.5&&r.bottom<=b.top+.5&&r.right<=innerWidth})&&q('.now').getBoundingClientRect().bottom<=q('.left').getBoundingClientRect().top+.5};
const lines=()=>Math.round(q('.now').getBoundingClientRect().height/parseFloat(getComputedStyle(q('.now')).lineHeight));
for(const n of [SIZE]){const cls=['','big','huge'][n];store.set('size',n);setSize();for(const size of ['36','72','144'])for(let b=0;b<4;b++){
store.set('stack',{size,next:{'36':b,'72':b,'144':b}});k.restart(size);refresh();const id=innerWidth+'x'+innerHeight+' '+(cls||'standard')+' '+size+'-'+b,B=q('.pboard'),R=B.getBoundingClientRect();
if(wide())bad.push(id+': wider than the screen');if(!inside())bad.push(id+': a button is cut off');
const h=q('.pmsg').getBoundingClientRect().height;
for(const c of [{c:'up',i:0},{c:'side',i:0},{c:'hint',i:0},{c:'flat',i:-1},{c:'pair',i:0}]){k.s.msg=c;refresh();if(!said())bad.push(id+': message or count cut off: '+q('.now').textContent);if(lines()===1&&q('.pmsg').getBoundingClientRect().height!==h)bad.push(id+': the message moves the board')}
const whole=k.s.here;k.s.here='1'+'0'.repeat(whole.length-1);refresh();if(!q('.now').textContent.includes('沒有成對的牌')||!said()||!inside())bad.push(id+': stuck: message, count or a button cut off');
if(innerWidth>=375&&!cls&&lines()!==1)bad.push(id+': stuck: the message moves the board');k.s.here=whole;k.s.msg={c:'new',i:-1};refresh();
const at=GAMES.stack.lib.places(k.s);let miss=0,seen=0;for(const e of all('.t:not(.no)')){const r=e.getBoundingClientRect(),x=r.x+r.width*.45,y=r.y+r.height*.45;if(y<R.top||y>R.bottom)continue;seen++;const hit=document.elementFromPoint(x,y);if(!hit||hit.closest('.t')!==e)miss++;
// a corner of its face may be hidden by a taller stack beside it, and then belongs to that tile; never to one on its own layer or lower
const own=at[+e.dataset.i][2];
for(const[u,v]of[[.12,.1],[.8,.1],[.12,.82],[.8,.82]]){const cx=r.x+r.width*u,cy=r.y+r.height*v;if(cy<R.top||cy>R.bottom)continue;const t=document.elementFromPoint(cx,cy);if(t===B&&cx>innerWidth-24&&B.scrollHeight>B.clientHeight)continue; // the desktop's scroll bar; an iPhone's takes no taps
const o=t&&t.closest('.t');if(!o||(o!==e&&at[+o.dataset.i][2]<=own))miss++}}
if(miss||!seen)bad.push(id+': '+miss+' taps on free tiles would miss, '+seen+' seen');
out.push([innerWidth+'x'+innerHeight,n,size,parseFloat(getComputedStyle(q('.sk')).getPropertyValue('--w')),B.scrollHeight>B.clientHeight+1])}
for(const g of ['choose','_help']){q('[data-g='+g+']').click();if(wide())bad.push(innerWidth+' '+cls+' '+g+': wider than the screen');if(!inside())bad.push(innerWidth+'x'+innerHeight+' '+cls+' '+g+': a button is cut off');(q('[data-g=keep]')||q('[data-g=_close]')).click()}
const s=k.s,here=s.here;s.here='0'.repeat(here.length);s.over=true;refresh();q('.seal').style.animation='none'; // while the seal is being stamped it is larger for a moment
if(wide())bad.push(innerWidth+' '+cls+' ending: wider than the screen');const e=q('.seal').getBoundingClientRect();if(Math.abs(e.x+e.width/2-innerWidth/2)>12)bad.push(innerWidth+' '+cls+' ending: not in the middle');s.here=here;s.over=false;
}store.set('size',0);setSize();return{out,bad}})()"""


def test_same(p):
    """Every pair of states along one game is the same deal; states of other deals are not."""
    r = p.js("""(async()=>{const L=GAMES.stack.lib,same=GAMES.stack.same,wrong=[];for(const size of ['36','72','144'])for(let b=0;b<4;b++){
const r=rng(+size+b),s=L.deal(size,b,r),line=[clone(s)];for(let n=0;L.leftOf(s);n++){if(n%7===6)L.reshuffle(s,r);else{let m=L.movesOf(s);if(!m.length){L.reshuffle(s,r);m=L.movesOf(s)}
const x=m[r()*m.length|0];s.here=[...s.here].map((c,i)=>x.includes(i)?'0':c).join('')}line.push(clone(s))}
line.forEach((a,i)=>line.forEach((c,j)=>{if(same(a,c)!==(j>=i||L.leftOf(a)===L.leftOf(c)&&same(a,c)))wrong.push([size,b,i,j,'refused'])}));
const other=L.deal(size,b,rng(9999+b)),next=L.deal(size,(b+1)%4,rng(+size+b));for(const x of [other,next,L.deal(size==='36'?'72':'36',b,r)])line.forEach((a,i)=>{if(same(a,x)||same(x,a))wrong.push([size,b,i,'another deal accepted'])});
const mid=line[3],odd=clone(line[5]);odd.here=[...odd.here].map((c,i)=>i===[...mid.here].indexOf('0')?'1':c).join('');const gone=[...odd.here].lastIndexOf('1');odd.here=odd.here.slice(0,gone)+'0'+odd.here.slice(gone+1);
if(same(mid,odd))wrong.push([size,b,'a tile came back'])}return wrong})()""", timeout=240)  # long: other work may be using the computer
    check(not r, f"same deal: {r[:5]}")
    print("same deal: every state of 12 games with shuffles recognised, other deals refused")


def test_layout(page):
    rows = []
    for width, height in SCREENS:
        p = Page(width, height)
        p.goto(page)
        for n in range(3):
            r = p.js(LAYOUT.replace("SIZE", str(n)), timeout=240)  # long: other work may be using the computer
            for b in r["bad"]:
                check(False, b)
            rows += r["out"]
        check(not p.errors(), f"errors at {width}: {p.errors()}")
        p.close()
    print("layout: 4 screens x 3 text sizes x 12 boards. Width of a tile in px, least to most (s = the board scrolls):")
    for width, height in SCREENS:
        parts = []
        for n, word in enumerate(("standard", "big", "huge")):
            for z in SIZES:
                got = [r for r in rows if r[:3] == [f"{width}x{height}", n, z]]
                w = [r[3] for r in got]
                parts.append(f"{word} {z}: {min(w):g}-{max(w):g}{' s' if any(r[4] for r in got) else ''}")
                # eight tiles side by side, and the thickness of the stacks, do not fit 320px at 40
                least = 38 if z == "144" and width == 320 else 40 if z == "144" else 44
                check(min(w) >= least, f"{width}x{height} {word} {z}: tiles of {min(w)}px")
                if (width, height, n) == (390, 660, 0):
                    check(min(w) >= {"36": 60, "72": 54, "144": 44}[z], f"390x660 {z}: tiles of {min(w)}px")
        print(f"  {width}x{height}  " + "; ".join(parts))


def main():
    global boards
    began = time.monotonic()
    page = built().as_uri() + "#/game/stack"
    p = Page(390, 660)
    p.goto(page)
    p.run("pace=0")
    boards = p.js("GAMES.stack.lib.BOARDS")
    test_boards()
    only = sys.argv[1:]  # names of parts, to run some of them alone
    for part in (test_deals, test_shuffles, test_hints, test_taps, test_full_games, test_stuck, test_undo_and_reload, test_same):
        if not only or part.__name__[5:] in only:
            part(p)
    check(not p.errors(), f"errors: {p.errors()}")
    p.close()
    for part in (test_saves, test_layout):
        if not only or part.__name__[5:] in only:
            part(page)
    print(f"{time.monotonic() - began:.0f} s")
    print("FAILED: " + "; ".join(failures) if failures else "PASSED")
    sys.exit(bool(failures))


if __name__ == "__main__":
    main()
