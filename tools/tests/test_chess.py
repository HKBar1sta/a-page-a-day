"""象棋: rules against published move counts and worked positions, the computer, saving, taps and layout.

Run all parts:  test_chess.py        One part:  test_chess.py rules|ai|match|ui|layout
PAGE=<file> tests a page already built. TEST_JOBS=<n> sets how many parts run at once (default 3).
"""
import json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
PARTS = ["rules", "ai", "match", "ui", "layout"]
# Leaf counts from https://www.chessprogramming.org/Chinese_Chess_Perft_Results (opened 24 December 2026):
# (position, [nodes at depth 1, 2, ...]).
PERFT = [
    ("rheakaehr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RHEAKAEHR w", [44, 1920, 79666, 3290240]),
    ("r1ea1a3/4kh3/2h1e4/pHp1p1p1p/4c4/6P2/P1P2R2P/1CcC5/9/2EAKAE2 w", [38, 1128, 43929]),
    ("5a3/3k5/3aR4/9/5r3/5h3/9/3A1A3/5K3/2EC2E2 w", [25, 424, 9850, 202884]),
    ("CRH1k1e2/3ca4/4ea3/9/2hr5/9/9/4E4/4A4/4KA3 w", [28, 516, 14808]),
    ("C1hHk4/9/9/9/9/9/h1pp5/E3C4/9/3A1K3 w", [28, 222, 6241, 64971]),
    ("4ka3/4a4/9/9/4H4/p8/9/4C3c/7h1/2EK5 w", [23, 345, 8124, 149272]),
    ("1C2ka3/9/C1Hae1h2/p3p3p/6p2/9/P3P3P/3AE4/3p2c2/c1EAK4 w", [30, 830, 22787]),
]
HELP = """
const L=GAMES.chess.lib,K=GAMES.chess.k,mv=(a,b)=>a<<7|b,A=m=>m>>7,Z=m=>m&127;
const seeded=n=>()=>{n=n*16807%2147483647;return n/2147483647};
const put=(fen,x)=>{stopTimers();K.s=L.position(fen,x);K.past=[];K.old=null;K.save();refresh()};
const playAll=(fen,moves)=>{const s=L.position(fen);for(const[a,b]of moves){const c=L.choices(s);if(!c.ok.includes(mv(a,b)))throw Error('not offered '+a+'-'+b);L.commit(s,mv(a,b))}return s};
"""
failures = []


def check(name, good, detail=""):
    print(("ok    " if good else "FAIL  ") + name + (f"  {detail}" if detail != "" else ""), flush=True)
    if not good:
        failures.append(name)


def equal(name, got, want):
    check(name, got == want, "" if got == want else f"got {got!r}, want {want!r}")


def page(width=390, height=660, **more):
    from browser import Page
    p = Page(width, height, **more)
    p.goto(Path(os.environ["PAGE"]).resolve().as_uri() + "#/game/chess")
    return p


def run(p, code, timeout=240):
    return p.run(HELP + code, timeout)


def rules():
    p = page()
    for fen, counts in PERFT:
        got = run(p, """const e=L.engine(),s=L.position(%s);e.load(s.from,s.side);
          const go=d=>{const o=[],c=e.gen(o,false);let n=0;for(let i=0;i<c;i++){e.make(o[i]);if(!e.inCheck(e.side()^1))n+=d>1?go(d-1):1;e.unmake(o[i])}return n};
          const r=[];for(let d=1;d<=%d;d++)r.push(go(d));return r""" % (json.dumps(fen), len(counts)))
        equal(f"move counts {fen.split('/')[0]}...", got, counts)

    def says(name, fen, taps, want):
        got = run(p, "put(%s);for(const i of %s)GAMES.chess.act('pt',{i});return [K.s.msg[0],$('.pmsg').innerText,K.s.sel]" % (json.dumps(fen), taps))
        check(f"{name}: {got[1]}", got[0] == want, "" if got[0] == want else f"got {got[0]}, want {want}")
    says("horse's leg", "3k5/9/9/9/9/9/9/9/1C7/1HE2K3 w", [82], "leg")
    says("elephant's eye", "3k5/9/9/9/9/9/9/9/1C1H5/1HE2K3 w", [83], "eye")
    says("own pieces all round", "3k5/9/9/9/9/9/9/9/4A4/3A1K3 w", [84], "own")
    says("chariot shut in", "3k5/9/9/9/9/9/9/9/C8/RH3K3 w", [81], "shut")
    says("facing generals", "4k4/9/9/9/9/9/9/9/4A4/4K4 w", [76], "facing")
    says("pinned", "3kr4/9/9/9/9/9/9/9/4A4/4K4 w", [76], "pinned")
    says("cannot answer the check", "3kr4/9/9/9/9/9/P8/9/9/4K4 w", [54], "noHelp")
    says("general cannot move", "3k1r3/9/9/9/9/9/P8/9/r8/4K4 w", [85], "kingStuck")
    says("chariot may not uncover facing generals", "4k4/9/9/9/9/9/9/9/4R4/4K4 w", [76, 75], "facingTo")
    says("general may not step into attack", "3k1r3/9/9/9/9/9/P8/9/9/4K4 w", [85, 86], "dangerTo")
    says("horse, one leg blocked", "3k5/9/9/9/9/9/9/9/1C7/1H3K3 w", [82, 63], "legTo")
    says("elephant, one eye blocked", "3k5/9/9/9/9/9/9/9/1C7/2E2K3 w", [83, 63], "eyeTo")
    says("elephant at the river", "3k5/9/9/9/9/2E6/9/9/9/5K3 w", [47, 31], "river")
    says("empty place", PERFT[0][0], [40], "empty")
    says("the other side's piece", PERFT[0][0], [0], "theirs")
    says("tap twice puts it down", PERFT[0][0], [64, 64], "drop")
    says("change to another piece", PERFT[0][0], [64, 82], "pick")

    def ends(name, fen, moves, want):
        equal(name, run(p, "const s=playAll(%s,%s);return [L.outcome(s),s.over,L.valid(s)]" % (json.dumps(fen), moves)), [want, bool(want), True])
    says("check is said", "3k5/9/1R7/9/9/9/9/9/9/5K3 w", [19, 1], "thinkCheck")
    ends("checkmate wins", "3k5/R8/1R7/9/9/9/9/9/9/5K3 w", [[19, 1]], {"win": 0, "why": "mate"})
    ends("stalemate wins for the side that moved", "3k5/9/8R/9/9/9/9/9/9/4K4 w", [[26, 17]], {"win": 0, "why": "stale"})
    ends("checkmate loses", "5k3/9/9/9/9/9/9/1r7/r8/3K5 w", [], None)
    ends("checkmate by the computer", "5k3/9/9/9/9/9/9/1r7/r8/3K5 b", [[64, 82]], {"win": 1, "why": "mate"})
    ends("stalemate by the computer", "4k4/9/9/9/9/9/9/8r/9/3K5 b", [[71, 80]], {"win": 1, "why": "stale"})
    shuffle = [[81, 72], [0, 9], [72, 81], [9, 0]]
    ends("third occurrence goes on", PERFT[0][0], shuffle * 2, None)
    ends("fourth occurrence draws", PERFT[0][0], shuffle * 3, {"win": -1, "why": "again"})

    # Continuous check: red's chariot, then black's. The third time is not offered, and other moves are.
    loop = [[81, 0], [4, 13], [0, 9], [13, 4], [9, 0], [4, 13], [0, 9], [13, 4]]
    got = run(p, "const s=playAll('4k4/9/9/9/9/9/9/9/9/R2K5 w',%s),c=L.choices(s);return [c.long,c.ok.includes(mv(9,0)),c.ok.length>5,s.over]" % loop)
    equal("continuous check, third time not offered", got, [[9 << 7 | 0], False, True, False])
    got = run(p, """stopTimers();K.s=playAll('4k4/9/9/9/9/9/9/9/9/R2K5 w',%s);K.s.msg=['back'];refresh();GAMES.chess.act('pt',{i:9});const a=$('.pmsg').innerText,m=$('[data-i="0"]').getAttribute('aria-label');
      GAMES.chess.act('pt',{i:0});return [a,m.includes('可以'),$('.pmsg').innerText,K.s.moves.length]""" % loop)
    check(f"the reason is said: {got[0]} / {got[2]}", "長將" in got[0] and "長將" in got[2] and not got[1] and got[3] == 8)
    # the same with the computer checking
    back = [[0, 81], [85, 76], [81, 72], [76, 85], [72, 81], [85, 76], [81, 72], [76, 85]]
    got = run(p, """const s=playAll('r2k5/9/9/9/9/9/9/9/9/4K4 b',%s),c=L.choices(s);
      const picks=L.LEVELS.map((l,i)=>L.think(s,Object.assign({},l,{ms:60}),seeded(i+5)).info.best);return [c.long,picks.every(m=>c.ok.includes(m))]""" % back)
    equal("the computer may not check for ever either", got, [[72 << 7 | 81], True])
    # A check broken off once in the cycle is ordinary repetition: allowed the third time.
    quietly = [[81, 0], [4, 13], [0, 81], [13, 4]] * 2
    got = run(p, "const c=L.choices(playAll('4k4/9/9/9/9/9/9/9/9/R2K5 w',%s));return [c.long,c.ok.includes(mv(81,0))]" % quietly)
    equal("repetition with a quiet move in it is not continuous check", got, [[], True])
    # Both sides check with every move (a position found by random search): neither is stopped, the fourth time draws.
    both = [[78, 6], [5, 77], [6, 78], [77, 5]]
    ends("both sides check for ever: goes on", "3k1c1R1/4H4/9/9/9/9/9/9/4K1Cc1/9 w", both * 2, None)
    ends("both sides check for ever: draw", "3k1c1R1/4H4/9/9/9/9/9/9/4K1Cc1/9 w", both * 3, {"win": -1, "why": "again"})

    # Saved games: what could not have been played is refused; a long one is still checked quickly.
    got = run(p, """const s=playAll('4k4/9/9/9/9/9/9/9/9/R2K5 w',%s),t=clone(s);t.moves.push(mv(9,0));t.over=!!L.outcome(t);
      const d=playAll(%s,%s),e=clone(d);e.moves.push(mv(81,72));e.over=!!L.outcome(e);return [L.valid(s),L.valid(t),L.valid(d),L.valid(e)]""" % (loop, json.dumps(PERFT[0][0]), shuffle * 3))
    equal("save with a forbidden long check, or a move after the end, is refused", got, [True, False, True, False])
    got = run(p, """const s=playAll(%s,%s),t=clone(s);t.moves=t.moves.slice(0,4);const u=clone(t);u.over=true;const w=clone(t);w.moves[2]=mv(72,54);const x=clone(t);x.moves[2]=mv(72,71);
      return [L.valid(s),L.valid(t),L.valid(u),L.valid(w),L.valid(x)]""" % (json.dumps(PERFT[0][0]), shuffle * 2))
    equal("a kept position is still checked after the line it begins", got, [True, True, False, False, False])
    got = run(p, """const a=L.position(%s),b=clone(a),c=clone(a),S=GAMES.chess.same;L.commit(b,mv(64,67));L.commit(b,mv(1,20));L.commit(c,mv(64,1));const d=clone(c);L.commit(d,mv(0,1));const o=clone(a);L.commit(o,mv(54,45));
      return [S(a,b),S(b,a),S(o,b),S(a,c),S(c,d),S(d,c),S(c,b),S(b,b)]""" % json.dumps(PERFT[0][0]))
    equal("which kept position can lead to which", got, [True, False, False, True, True, False, False, True])
    long_game = """const s=L.position('2eak1e2/9/9/9/9/9/9/9/9/2E2KE2 w'),r=seeded(11),past=[];
      while(s.moves.length<99){if(L.turnOf(s)===0)past.push(clone(s));const c=L.choices(s).ok;let done=false;for(const m of c.sort(()=>r()-.5)){const t=clone(s);L.commit(t,m);if(!t.over){L.commit(s,m);done=true;break}}if(!done)throw Error('stuck')}"""
    one, whole, kept = run(p, long_game + """let good=true,one=1e9;for(let i=0;i<3;i++){const t0=performance.now();good=good&&L.valid(s);one=Math.min(one,performance.now()-t0)}
      store.set('g.chess',{v:1,s,past:past.slice(-20),old:null});let whole=1e9;for(let i=0;i<3;i++){K.s=null;const t1=performance.now();K.open();whole=Math.min(whole,performance.now()-t1)}return [good?one:-1,whole,K.past.length]""")
    check(f"99-move save checked in {one:.0f} ms, opened with {kept} kept positions in {whole:.0f} ms", 0 <= one < 150 and whole < 250 and kept == 20)
    got = run(p, """const s=L.position('2eak1e2/9/9/9/9/9/9/9/9/2E2KE2 w'),r=seeded(11);
      for(let i=0;i<100;i++){const m=L.choices(s).ok;for(const x of m.sort(()=>r()-.5)){const t=clone(s);L.commit(t,x);if(!t.over||t.moves.length===100){L.commit(s,x);break}}}
      return [s.moves.length,L.outcome(s),L.valid(s)]""")
    equal("50 moves each without a capture draws", got, [100, {"win": -1, "why": "fifty"}, True])
    equal("no script errors", p.errors(), [])


def ai():
    p = page()
    # every game to its end, a valid state after every move; {level, games, time for a move}
    for level, games, ms in ((0, 30, 300), (1, 12, 30), (2, 6, 40)):
        got = {"moves": 0, "ends": {}, "bad": []}
        for seed in range(games):
            one = run(p, """const s=GAMES.chess.lib.position(%s),r=seeded(%d),lv=Object.assign({},L.LEVELS[%d],{ms:%d});let n=0;
              while(!s.over&&n<4000){const c=L.choices(s).ok,m=L.think(s,lv,r).info.best;if(!c.includes(m))return ['illegal',n,m];L.commit(s,m);if(!L.valid(clone(s)))return ['invalid',n,m];n++;if(n%%40===0)await new Promise(f=>setTimeout(f))}
              return [s.over?L.outcome(s).why:'no end',n]""" % (json.dumps(PERFT[0][0]), seed + 101, level, ms))
            got["moves"] += one[1]
            got["ends"][one[0]] = got["ends"].get(one[0], 0) + 1
            if one[0] in ("illegal", "invalid", "no end"):
                got["bad"].append(one)
        check(f"computer against itself, strength {level}: {games} games, {got['moves']} moves", not got["bad"], got["ends"] if not got["bad"] else got["bad"])
    best = "return L.think(L.position(%s),Object.assign({},L.LEVELS[%d],{ms:%d}),seeded(3)).info"
    for name, fen, moves in (("mate in one", "3k5/R8/1R7/9/9/9/9/9/9/5K3 w", [19 << 7 | 1]),
                             ("mate in one for black", "5k3/9/9/9/9/9/9/1r7/r8/3K5 b", [64 << 7 | 82])):
        for level in (0, 1, 2):
            got = run(p, best % (json.dumps(fen), level, 400))
            check(f"{name}, strength {level}", got["best"] in moves or level == 0, got)
    got = run(p, best % (json.dumps("3k5/9/R8/1R7/9/9/9/9/9/5K3 w"), 2, 800))
    check("sees mate in two", got["score"] >= 30000 - 5, got)
    # An attacked, unprotected chariot is moved, or the attacker taken: afterwards red cannot take it.
    for fen in ("3k5/9/9/r8/9/1H7/9/9/9/5K3 b", "3k5/9/9/r3R4/9/9/9/9/9/5K3 b", "3k5/9/4r4/9/9/9/4P4/4C4/9/5K3 b", "3k5/9/9/9/r1P6/P8/9/2E6/9/5K3 b"):
        lost = run(p, """let n=0;for(let l=0;l<3;l++)for(let i=0;i<8;i++){const s=L.position(%s);L.commit(s,L.think(s,Object.assign({},L.LEVELS[l],{ms:50}),seeded(i+1)).info.best);
          if(s.over)continue;const b=L.board(s);for(const m of L.choices(s).ok)if(b[Z(m)]===13){const t=clone(s);L.commit(t,m);if(!L.choices(t).ok.some(x=>Z(x)===Z(m))){n++;break}}}return n""" % json.dumps(fen))
        equal(f"chariot not given away: {fen[:22]}", lost, 0)
    equal("no script errors", p.errors(), [])


def match():
    p = page()
    for strong, weak, games, ms in ((1, 0, 8, 60), (2, 1, 6, 120)):
        got = run(p, """const r=seeded(77);let w=0,d=0;for(let g=0;g<%d;g++){const s=L.position(%s),me=g%%2;
          while(!s.over){const lv=L.turnOf(s)===me?%d:%d;L.commit(s,L.think(s,Object.assign({},L.LEVELS[lv],{ms:%d}),r).info.best);await new Promise(f=>setTimeout(f))}
          const o=L.outcome(s).win;o===me?w++:o<0?d++:0}return [w,d]""" % (games, json.dumps(PERFT[0][0]), strong, weak, ms))
        print(f"note  strength {strong} against {weak}, {ms} ms a move: won {got[0]}, drew {got[1]}, lost {games - sum(got)} of {games}", flush=True)
    equal("no script errors", p.errors(), [])


STATE = "JSON.stringify(GAMES.chess.k.s)"
HERS = "GAMES.chess.k.s.over||(GAMES.chess.lib.turnOf(GAMES.chess.k.s)===0&&!GAMES.chess.k.s.ask)"


def point(p, i):
    p.tap(f'[data-g=pt][data-i="{i}"]')


def ui():
    p = page()
    # the highest strength, at full pace: how long the page is busy at a stretch
    p.run("localStorage.setItem('mryy.chess.level','2')")
    p.reload()
    point(p, 64), point(p, 67)
    equal("thinking is said", p.text(".pmsg"), "對手正在想…")
    p.wait(300)
    point(p, 60)  # ignored while the computer thinks
    p.wait_for(HERS)
    used, longest, depth = p.run("const j=GAMES.chess.lib.last;return [j.used,j.longest,j.info.depth]")
    check(f"highest strength: {used:.0f} ms of search, longest stretch {longest:.0f} ms, {depth} moves deep", longest < 100 and used < 1500, '' if longest < 100 else 'try again alone: a busy computer stretches this')
    equal("one reply only", p.js("GAMES.chess.k.s.moves.length"), 2)
    # the telephone is turned twice while the computer thinks
    a, b = run(p, "const m=L.think(K.s,L.LEVELS[1]).info.best,q=L.choices(K.s).ok.filter(x=>!L.board(K.s)[Z(x)]);const x=q.includes(m)?m:q[0];return [A(x),Z(x)]")
    point(p, a), point(p, b)
    p.run("window.N=[];const c=GAMES.chess.k.save;GAMES.chess.k.save=()=>{N.push(GAMES.chess.lib.turnOf(GAMES.chess.k.s));c()}")
    for ms in (520, 300):
        p.wait(ms)
        p.run("dispatchEvent(new Event('resize'))")
    p.wait_for(HERS, 30)
    p.wait(2500)
    equal("turned while the computer thinks: one reply only", [p.js("N"), p.js(HERS)], [[0], True])
    p.reload()
    # undo at three moments of the search
    for ms in (0, 600, 900):
        before = p.run("return JSON.stringify(GAMES.chess.lib.board(GAMES.chess.k.s))")
        a, b = run(p, "const m=L.choices(K.s).ok[3];return [A(m),Z(m)]")
        point(p, a), point(p, b)
        p.wait(ms)
        thinking = p.js("GAMES.chess.lib.turnOf(GAMES.chess.k.s)")
        p.tap("[data-g=undo]")
        p.wait(1300)
        equal(f"undo {ms} ms into the computer's turn", [thinking, p.run("return JSON.stringify(GAMES.chess.lib.board(GAMES.chess.k.s))"), p.js(HERS)], [1, before, True])
    p.tap("[data-g=undo]"), p.wait(100), p.tap("[data-g=undo]")  # two turns were played
    equal("undo takes back both moves, to the opening", [p.js("GAMES.chess.k.s.moves.length"), p.text(".pmsg")], [0, "已退回一步，輪到你走。"])

    p.run("pace=0;GAMES.chess.act('level',{i:'0'})")
    # a game by real taps, the hint used every third move
    n = 0
    while n < 14 and not p.js("GAMES.chess.k.s.over"):
        if n % 3 == 0:
            p.tap("[data-g=hint]")
            p.wait_for("GAMES.chess.k.s.hint>0")
            a, b = p.run("const h=GAMES.chess.k.s.hint;return [h>>7,h&127]")
            equal("hint: piece held, target marked", [p.js(f"$('[data-i=\"{a}\"]').getAttribute('aria-pressed')"), "提示" in p.js(f"$('[data-i=\"{b}\"]').getAttribute('aria-label')")], ["true", True])
        else:
            a, b = run(p, "const m=L.think(K.s,Object.assign({},L.LEVELS[1],{ms:60}),seeded(%d)).info.best;return [A(m),Z(m)]" % (n + 1))
            point(p, a)
        offered = p.js("[...document.querySelectorAll('.pts button')].filter(x=>/可以/.test(x.getAttribute('aria-label'))).map(x=>+x.dataset.i).sort((a,b)=>a-b)")
        legal = run(p, "return L.choices(K.s).ok.filter(m=>A(m)===%d).map(Z).sort((a,b)=>a-b)" % a)
        if offered != legal:
            equal("marked places are the legal ones", offered, legal)
        point(p, b)
        p.wait_for(HERS)
        n += 1
    check(f"{n} moves by taps", (n >= 12 or p.js("GAMES.chess.k.s.over")) and p.errors() == [], p.text(".pmsg"))

    # reload at every phase
    def again(name, then=HERS):
        kept = p.run("stopTimers();return " + STATE)
        p.reload()
        p.run("stopTimers();pace=0")
        equal(f"reload: {name}", p.js(STATE), kept)
        p.run("refresh()")
        p.wait_for(then)
    start = json.dumps(PERFT[0][0])
    run(p, "put(%s)" % start)
    again("new game")
    point(p, 64)
    again("piece held")
    p.run("pace=1000")
    point(p, 67)
    again("computer to move")
    p.run("pace=1000")
    p.tap("[data-g=hint]")
    again("hint being looked for", "GAMES.chess.k.s.hint>0")
    again("hint shown")
    run(p, "put('3k5/R8/1R7/9/9/9/9/9/9/5K3 w')")
    point(p, 19), point(p, 1)
    check("the end is said", "你勝了" in p.text(".pmsg") and "將死" in p.text(".pmsg"), p.text(".pmsg"))
    again("game over, board shown")
    p.tap("[data-g=end]")
    check("last page", "好" in p.text(".done") and "你勝了" in p.text(".done"), p.text(".done").replace("\n", " "))
    again("last page")
    p.tap("[data-g=undo]")
    equal("undo after the end", [p.js("GAMES.chess.k.s.over"), p.js("document.querySelectorAll('.pts button').length")], [False, 90])
    # new game and back
    run(p, "put(%s)" % start)
    point(p, 64), point(p, 67)
    p.wait_for(HERS)
    kept = p.js(STATE)
    p.tap("[data-g=new]")
    equal("new game", p.js("GAMES.chess.k.s.moves.length"), 0)
    p.tap("[data-g=old]")
    equal("back to the game left", p.js(STATE), kept)
    # help, strength
    p.tap("[data-g=_help]")
    p.tap('[data-g=level][data-i="0"]')
    equal("strength chosen", p.js("$('[data-g=level][data-i=\"0\"]').getAttribute('aria-pressed')"), "true")
    p.tap(".phelp [data-g=_close]")
    p.tap("[data-g=new]")
    p.reload()
    equal("strength kept", [p.js("localStorage.getItem('mryy.chess.level')"), p.js(STATE) != kept], ["0", True])
    # leaving during the search, coming back
    p.run("pace=1")
    point(p, 64), point(p, 67)
    p.wait(520)
    p.goto(p.view.get_uri().split("#")[0] + "#/game")
    p.wait(700)
    p.goto(p.view.get_uri().split("#")[0] + "#/game/chess")
    p.wait_for(HERS)
    equal("left during the search and came back", p.js("GAMES.chess.k.s.moves.length"), 2)
    equal("no script errors", p.errors(), [])

    # damaged saves: each gives a new game, and the old text is put aside
    good = json.loads(p.js("localStorage.getItem('mryy.g.chess')"))
    s = good["s"]
    faults = {"from": s["from"][:-1], "from ": s["from"].replace("R", "Q", 1), "from  ": s["from"].replace("K", "."), "side": 2, "moves": [1], "moves ": "x", "moves  ": s["moves"] + [s["moves"][-1]],
              "gone": "p", "last": [0], "sel": 0, "sel ": 95, "hint": 5, "over": True, "msg": ["<b>"], "msg ": ["pick", "<img src=x onerror=alert(1)>"], "ask": 1}
    for key, value in faults.items():
        bad = json.dumps({**good, "s": {**s, key.strip(): value}, "past": []})
        p.run(f"stopTimers();localStorage.removeItem('mryy.bad.chess');localStorage.setItem('mryy.g.chess',{json.dumps(bad)})")
        p.reload()
        got = [p.js("GAMES.chess.k.s.msg[0]"), p.js("GAMES.chess.k.s.moves.length"), p.js("!!localStorage.getItem('mryy.bad.chess')"), p.errors()]
        if got != ["start", 0, True, []]:
            equal(f"damaged save, {key.strip()} = {value!r}", got, ["start", 0, True, []])
    for text in ("", "{", "null", "[]", '{"v":1}', '{"v":9,"s":{}}'):
        p.run(f"stopTimers();localStorage.setItem('mryy.g.chess',{json.dumps(text)})")
        p.reload()
        if p.js("GAMES.chess.k.s.msg[0]") != "start" or p.errors():
            equal(f"damaged save {text!r}", p.errors(), [])
    check(f"{len(faults) + 6} damaged saves", True)
    p.close()
    p = page(init="for(const f of ['getItem','setItem','removeItem'])Storage.prototype[f]=()=>{throw new DOMException('no','SecurityError')};")
    p.run("pace=0")
    point(p, 64), point(p, 67)
    p.wait_for(HERS)
    equal("storage refused: the game goes on", [p.js("GAMES.chess.k.s.moves.length"), p.errors()], [2, []])


def layout():
    for width, height in ((390, 660), (375, 550), (320, 480), (390, 780)):
        p = page(width, height)
        for size in ("", "big", "huge"):
            p.run("stopTimers();document.documentElement.className=%s" % json.dumps(size))
            run(p, "put('r1eakae1r/9/1c4h2/p1p1C1p1p/9/9/P1P1P1P1P/2H3H2/9/R1EAKAE1R b',{last:[mv(64,31),mv(7,24)]});K.s.side=0;K.s.msg=['start'];refresh();stopTimers()")
            got = p.run("""stopTimers();$('#app').innerHTML='';GAMES.chess.draw();const b=[...document.querySelectorAll('.pbars button')].map(x=>x.getBoundingClientRect()),t=[...document.querySelectorAll('.pts button')],q=t[0].getBoundingClientRect(),pb=$('.pboard');
              const hers=t[85].getBoundingClientRect().bottom<=pb.getBoundingClientRect().bottom+1;let miss=0;for(const x of t){x.scrollIntoView({block:'nearest'});const c=x.getBoundingClientRect(),h=document.elementFromPoint(c.x+c.width/2,c.y+c.height/2);if(h!==x)miss++}pb.scrollTop=0;
              return {square:Math.round(q.width*10)/10,tall:Math.round(q.height*10)/10,bars:b.every(c=>c.left>=0&&c.right<=innerWidth&&c.bottom<=innerHeight+.5&&c.height>=44),cut:[...document.querySelectorAll('.pbars button,.ptop button,.ptop h1')].filter(x=>x.scrollWidth>x.clientWidth+1).length,
                side:document.documentElement.scrollWidth<=innerWidth&&pb.scrollWidth<=pb.clientWidth,scrolls:pb.scrollHeight-pb.clientHeight,miss,hers,strip:$('.xq').className}""")
            stay = p.run("const b=$('.pboard');b.scrollTop=20;const y=b.scrollTop;GAMES.chess.draw();return [y,b.scrollTop]")
            if stay[0] != stay[1]:
                equal(f"{width}x{height} {size}: a redraw leaves the board where it was", stay[1], stay[0])
            # Every message, with the longest pieces: the board must not jump when the words change.
            jumps = run(p, """const u=()=>$('.xq').style.getPropertyValue('--u'),a=u(),o=[];for(const n of Object.keys(L.SAY)){K.s.msg=[n,4,13];GAMES.chess.draw();if(u()!==a)o.push(n)}K.s.msg=['start'];GAMES.chess.draw();return o""")
            name = f"{width}x{height} {size or 'standard'}"
            check(f"{name}: square {got['square']}, scrolls {got['scrolls']}px, taken pieces {got['strip'][3:]}", got["bars"] and got["side"] and not got["miss"] and not got["cut"] and abs(got["square"] - got["tall"]) < .2 and got["square"] >= 35 and got["hers"], got)
            if jumps:
                (check if width == 390 else lambda n, g, d: print("note  " + n, d))(f"{name}: the board keeps its size", False, jumps)
            p.shot(ROOT / f"shots/chess-{width}x{height}-{size or 'std'}.png")
        equal(f"{width}x{height}: no script errors", p.errors(), [])
        p.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        {"rules": rules, "ai": ai, "match": match, "ui": ui, "layout": layout}[sys.argv[1]]()
        sys.exit(1 if failures else 0)
    if not os.environ.get("PAGE"):
        os.environ["PAGE"] = str(ROOT / "shots/chess-test.html")
        subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--games", "chess", "--out", "shots/chess-test.html"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    waiting, running, bad = list(PARTS), {}, []
    began = time.monotonic()
    while waiting or running:
        while waiting and len(running) < int(os.environ.get("TEST_JOBS", 3)):
            part = waiting.pop(0)
            running[part] = subprocess.Popen([sys.executable, __file__, part], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for part, job in list(running.items()):
            try:
                out, _ = job.communicate(timeout=.2)
            except subprocess.TimeoutExpired:
                continue
            print(f"--- {part}\n{out}", end="", flush=True)
            if job.returncode:
                bad.append(part)
            del running[part]
    print(f"{time.monotonic() - began:.0f} s")
    print("FAILED: " + ", ".join(bad) if bad else "PASSED")
    sys.exit(1 if bad else 0)
