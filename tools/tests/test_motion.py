"""Movement: does each one say something true, and is it never in the way? Rules in docs/DESIGN.md, 'Movement'.

    python3 tools/tests/test_motion.py            all parts, side by side
    python3 tools/tests/test_motion.py cards      one part
Ends with PASSED or FAILED. Every movement is held still at its first moment, and the piece's place on the screen is compared with where it was before the tap."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/tests"))
os.environ.setdefault("PAGE", str(ROOT / "index.html"))
URL = Path(os.environ["PAGE"]).resolve().as_uri()
PARTS = ["front", "loops", "answers", "pairs", "cards", "rows", "order", "small", "dominoes", "tiles", "chessmen", "stacks", "safety", "broken", "faults", "traces", "still"]
failed = []


def check(ok, what, detail=""):
    print(("  ok    " if ok else "  FAIL  ") + what + ("" if ok else f"   {detail}"), flush=True)
    if not ok:
        failed.append(what)


# at(): the middle of an element; hold(t): every movement stopped at t ms; on(): what is moving now
HELP = r"""
window.at=q=>{const e=typeof q==='string'?document.querySelector(q):q;if(!e)return null;const r=e.getBoundingClientRect();return[Math.round(r.x+r.width/2),Math.round(r.y+r.height/2),Math.round(r.width)]};
window.near=(a,b,n=3)=>!!a&&!!b&&Math.abs(a[0]-b[0])<=n&&Math.abs(a[1]-b[1])<=n;
window.anims=()=>document.getAnimations().filter(a=>!a.animationName||!['bar','show'].includes(a.animationName));
window.hold=t=>{anims().forEach(a=>{a.pause();a.currentTime=t})};
window.finish=()=>document.getAnimations().forEach(a=>{try{a.finish()}catch(e){}});
window.nameOf=a=>{const e=a.effect.target,s=e.matches('button')&&e.querySelector('svg[data-m]');return e.dataset&&e.dataset.m||s&&s.dataset.m||''};
window.on=()=>[...new Set(anims().map(a=>{const e=a.effect.target,s=e.matches('button')&&e.querySelector('svg[data-m]');return e.dataset&&e.dataset.m||s&&s.dataset.m||e.getAttribute('class')||e.tagName}))];
window.pieces=()=>on().filter(n=>document.querySelector(`[data-m="${n}"]`)&&n[0]!=='=');
window.soon=()=>new Promise(r=>setTimeout(r,0)); // after the microtask that starts the movements
// seen(q): at no moment of a movement is there a point where one button's picture shows and another button takes the tap
window.seen=q=>[0,30,60,90,120,150,180,210,300,440].every(t=>{hold(t);const all=[...document.querySelectorAll(q)],box=new Map(all.map(b=>[b,b.querySelector('svg').getBoundingClientRect()])),on=(r,x,y,d=0)=>x>r.left-d&&x<r.right+d&&y>r.top-d&&y<r.bottom+d; // 3 points of slack at an edge
  return all.every(b=>{const r=box.get(b);for(let y=r.top+2;y<Math.min(r.bottom,innerHeight);y+=5)for(let x=r.left+2;x<r.right;x+=6){const h=document.elementFromPoint(x,y),k=h&&h.closest(q);if(k&&k!==b&&!on(box.get(k),x,y,3)&&on(r,x,y)){window.bad=[t,all.indexOf(b),all.indexOf(k),[x,y].map(Math.round),[r,box.get(k),k.getBoundingClientRect()].map(q=>[q.left,q.top,q.right,q.bottom].map(Math.round))];return false}}
    const m=document.elementFromPoint(r.left+r.width/2,r.top+r.height*.6);if(r.bottom>innerHeight||m&&m.closest(q))return true;window.bad=[t,all.indexOf(b),m&&m.outerHTML.slice(0,60),Math.round(r.top),Math.round(r.bottom)];return false})});
window.said=()=>document.querySelector('.pmsg').innerText;
"""


def page(hash_="", width=390, height=660, **more):
    from browser import Page
    p = Page(width, height, init=HELP + more.pop("init", ""), **more)
    p.goto(URL + hash_)
    return p


def end(p):
    check(not p.errors(), "no script errors", p.errors())
    p.close()


def part_front():
    p = page()
    p.wait(150)
    r = p.run("const all=['.sun','.junk'].flatMap(q=>document.querySelector(q).getAnimations());all.forEach(a=>{a.pause();a.currentTime=0});const a=[at('.sun'),at('.junk')];all.forEach(a=>a.finish());return[a,[at('.sun'),at('.junk')]]")
    check(r[0][0][1] > r[1][0][1] + 20 and r[0][0][0] == r[1][0][0], "the sun rises", r)
    check(r[0][1][0] < r[1][1][0] - 30 and r[0][1][1] == r[1][1][1], "the junk comes in from the left", r)
    for box, q, name in ((".b0", ".cap", "the top tile is laid on the pile"), (".b1", ".lamp", "the windows light up"), (".b4>svg", ".bus", "the bus comes to its stop")):
        before = p.js(f"document.querySelector('{box} {q}, {q}').getAnimations().map(a=>a.playState)")
        p.run(f"document.querySelector('{box}').scrollIntoView({{block:'center'}})"); p.wait(250)
        check(before == ["paused"] and p.js(f"document.querySelector('{q}').getAnimations().map(a=>a.playState)") == ["running"], f"{name}, only when it is in sight", before)
    p.wait(2600)
    check(p.js("document.getAnimations().length") == 0, "all of it has stopped within three seconds", p.js("on()"))
    p.goto(URL + "#/old"); p.goto(URL + "#/"); p.wait(200)
    check(p.js("anims().length") == 0, "the drawings do not move again on the same visit", p.js("on()"))
    # pages: from the right going in, from the left coming back, a fade from the menu, nothing for the phone's own way back
    def turn(sel):
        return p.run(f"document.querySelector('{sel}').click();await new Promise(r=>addEventListener('hashchange',r,{{once:true}}));await soon();const a=document.querySelector('#app>*').getAnimations()[0];if(!a)return null;const f=a.effect.getKeyframes()[0].transform;finish();return f")
    p.goto(URL + "#/story"); p.wait(400); p.goto(URL + "#/"); p.wait(100)  # drawn once before: the first time, the drawing alone takes longer than the fade here
    r = turn("nav [data-k=story]")
    check(r == "translateX(0px)", "the menu: a fade, no sideways movement", r)
    check(turn(".tales a") == "translateX(24px)", "into a story: from the right")
    check(turn(".stack .btn") == "translateX(24px)", "the next story: from the right")
    check(turn(".back") == "translateX(-24px)", "back to the list: from the left")
    check(p.run("history.back();await new Promise(r=>addEventListener('hashchange',r,{once:true}));await soon();return document.querySelector('#app>*').getAnimations().length") == 0, "the phone's own way back is not moved a second time")
    p.goto(URL + "#/game")
    check(turn(".gbig") == "translateX(24px)", "into a game: from the right")
    check(turn("[data-g=_leave]") == "translateX(-24px)", "返回 from a game: from the left")
    end(p)


def part_loops():
    """Nothing goes on for ever, anywhere."""
    p = page()
    for h in ("#/", "#/story", "#/story/2", "#/idiom", "#/old", "#/game", "#/mj", "#/game/stack", "#/game/chess"):
        p.goto(URL + h)
        check(p.js("document.getAnimations().every(a=>a.effect.getComputedTiming().endTime<=2500)"), f"{h or 'front'}: nothing repeats or lasts")
    end(p)


def part_answers():
    p = page("#/idiom")
    r = p.run("const w=BANKS.i.find(x=>x[0]===Q.key),b=document.querySelector(`[data-c='${w[0][w[1]]}']`),was=at(b);b.click();hold(0);const a=at('.quiz .ok');hold(449);const m=at('.quiz .ok');finish();return[was,a,m,at('.quiz .ok')]")
    check(p.js(f"near({r[0]},{r[1]})&&near({r[2]},{r[3]})&&!near({r[1]},{r[3]},20)"), "填字: the character goes from its button to the blank", r)
    r = p.run("document.querySelector('[data-act=nextq]').click();const f=document.querySelector('.quiz').getAnimations().length,h=document.querySelector('.game').getAnimations().length;finish();return[f,h]")
    check(r == [1, 0], "the next question comes in, the heading stays", r)
    # a finger that taps twice: the second tap does nothing on the page that has just come
    r = p.run("const tap=(e,far)=>e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,detail:1,clientX:100,clientY:far?500:300}));const w=BANKS.i.find(x=>x[0]===Q.key);await new Promise(r=>setTimeout(r,400));tap(document.querySelector(`[data-c='${w[0][w[1]]}']`));const n=()=>document.querySelector('[data-act=nextq]');tap(n());const a=!!n();await new Promise(r=>setTimeout(r,400));tap(n());const b=!!n(),e=document.querySelector('.opts button');tap(e);const c=Q.ok||Q.wrong.length>0;tap(e,1);const d=Q.ok||Q.wrong.length>0;finish();step('i',Q.key);idiom('i');finish();await new Promise(r=>setTimeout(r,400));return[a,b,c,d]")
    check(r == [True, False, False, True], "a second tap in the same place within .35 s does not press what has just appeared; a tap elsewhere counts", r)
    r = p.run("const w=BANKS.i.find(x=>x[0]===Q.key),c=Q.opts.find(x=>x!==w[0][w[1]]&&!Q.wrong.includes(x));document.querySelector(`[data-c='${c}']`).click();const e=document.querySelector(`[data-c='${c}']`),a=e.getAnimations().map(a=>Object.keys(a.effect.getKeyframes()[0]).filter(k=>k==='transform'));finish();return[e.disabled,a]")
    check(r == [True, [[]]], "a wrong character fades to crossed out and does not shake", r)
    p.goto(URL + "#/old"); p.wait(400)
    r = p.run("const k=T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1]),w=[0,1,2,3].find(i=>i!==k),b=()=>document.querySelector(`[data-act=tans][data-i='${w}']`),y=e=>e.getBoundingClientRect(),was=y(b()).top;b().click();const now=y(b()).top,end=y(document.querySelector('.pick4')).bottom,nav=y(document.querySelector('nav')).top;finish();const o=[was,now,end,nav,document.querySelector('.step').textContent];scrollTo(0,0);return o")
    check(r[2] <= r[3] + 1 and r[0] == r[1] and r[4] == "不是這個，再選一次。", "a wrong answer: it is said, nothing moves from under the finger, no answer is behind the menu", r)
    r = p.run("const k=T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1]),b=document.querySelector(`[data-act=tans][data-i='${k}']`),was=at(b);b.click();hold(0);const a=at('.why>b');hold(250);const h=[...document.querySelectorAll('.why p')].map(e=>getComputedStyle(e).opacity);finish();return[was,a,h,at('.why>b'),k]")
    check(abs(r[0][1] - r[1][1]) <= 2 and (r[4] == 0 or r[1][1] > r[3][1]), "舊事: the answer rises from its button to the top", r)
    check(all(float(x) == 0 for x in r[2]), "the explanation waits until the answer has passed", r)
    # the end of a set
    p.run("for(let i=0;i<9&&!document.querySelector('.done');i++){const n=document.querySelector('[data-act=tnext]');if(n)n.click();else{const k=T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1]);document.querySelector(`[data-act=tans][data-i='${k}']`).click()}}")
    r = p.run("const e=document.querySelector('.seal');const w=t=>{e.getAnimations().forEach(a=>{a.pause();a.currentTime=t});return e.getBoundingClientRect().width};const o=[0,100,200,300,419].map(w);finish();return[o,e.getBoundingClientRect().width]")
    check(all(a >= b - .1 for a, b in zip(r[0], r[0][1:])) and r[0][-1] >= r[1] - .1, "the seal is pressed down once, never smaller than it ends", r)
    end(p)


def part_pairs():
    p = page("#/mj")
    r = p.run("const q='.board [data-i=\"3\"] svg',was=at(q);document.querySelector('.board [data-i=\"3\"]').click();await soon();hold(0);const a=at(q);finish();return[was,a,at(q)]")
    check(p.js(f"near({r[0]},{r[1]},1)") and r[2][1] < r[0][1], "麻雀配對: a tile lifts from where it lay", r)
    r = p.run("const j=M.t.findIndex((t,i)=>i!==3&&t!==M.t[3]);document.querySelector(`.board [data-i='${j}']`).click();await soon();const e=[3,j].map(i=>document.querySelector(`.board [data-i='${i}']`)),x=t=>{e.forEach(b=>b.getAnimations().forEach(a=>{a.pause();a.currentTime=t}));return e.map(b=>at(b))},a=x(0),z=x(419);finish();return[a,z,e.map(b=>at(b))]")
    check(all(a[1] < c[1] and a[0] == c[0] for a, c in zip(r[0], r[2])), "two that differ: both go down again, neither shakes", r)
    r = p.run("const i=0,j=M.t.findIndex((t,k)=>k&&t===M.t[0]);document.querySelector(`.board [data-i='0']`).click();document.querySelector(`.board [data-i='${j}']`).click();await new Promise(r=>setTimeout(r,690));const o=()=>[0,j].map(i=>+getComputedStyle(document.querySelector(`.board [data-i='${i}']`)).opacity);hold(0);const a=o();finish();return[a,o()]")
    check(r == [[1, 1], [0, 0]], "a pair fades and is gone", r)
    r = p.run("deal('open');mj('open');finish();document.querySelector('.board [data-i=\"0\"]').click();const j=M.t.findIndex((t,i)=>i&&t!==M.t[0]);document.querySelector(`.board [data-i='${j}']`).click();const a=document.querySelectorAll('.board .no').length;route();return[a,document.querySelectorAll('.board .no').length]")
    check(r == [2, 0], "the page drawn again: the wrong pair does not settle a second time", r)
    p.goto(URL + "#/mj/hide")
    r = p.run("document.querySelector('.board [data-i=\"2\"]').click();await soon();return document.getAnimations().filter(a=>a.effect.target.parentNode&&a.effect.target.parentNode.dataset&&a.effect.target.parentNode.dataset.i).map(a=>[a.effect.target.parentNode.dataset.i,a.effect.getKeyframes()[0].transform])")
    check(["2", "scaleX(0.1)"] in r and all(x[0] == "2" for x in r), "暗牌: only the tile pressed turns over", r)
    # the pixels too: WebKit drew an svg squeezed in one direction all over the page
    import tempfile
    from PIL import Image, ImageChops
    with tempfile.TemporaryDirectory() as d:
        shots = []
        for t in (0, 60, 260):
            p.run(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
            shots.append(Image.open(p.shot(f"{d}/{t}.png")).convert("RGB").copy())
        b = p.run("const r=document.querySelector('.board [data-i=\"2\"]').getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]")
        k = shots[0].width / 390
        seen = [ImageChops.difference(s, shots[2]).getbbox() for s in shots[:2]]
        inside = [x and x[0] >= (b[0] - 7) * k and x[1] >= (b[1] - 7) * k and x[2] <= (b[2] + 7) * k and x[3] <= (b[3] + 9) * k for x in seen]
        check(all(inside), "while it turns, nothing is drawn outside its own place", [seen, b, k])
    p.run("finish();document.querySelector('[data-act=deal]').click();await soon()")
    check(p.js("document.querySelectorAll('.board svg').length===anims().length&&anims().every(a=>a.effect.getComputedTiming().endTime<=800)"), "重新洗牌: the tiles are laid out within .8 s", p.js("[anims().length]"))
    end(p)


# No piece moves when nobody has played: the phone turned, the help page, another tab, the same game opened again
QUIET = """const out={};const see=async(n,f)=>{finish();f();await soon();out[n]=pieces();finish()};
await see('turned',()=>refresh());await see('help and back',()=>{gameTap('_help',{});gameTap('_close',{})});await see('another tab',()=>{GAMES[G].k.drop();renew()});
stopTimers();return out"""


def quiet(p, game):
    r = p.run(QUIET)
    check(all(v == [] for v in r.values()), f"{game}: nobody has played, no piece moves", r)


def part_cards():
    p = page("#/game/bigtwo", init="Math.random=(n=>()=>{n=n*16807%2147483647;return n/2147483647})(77);")
    p.run("window.pace=0;pace=1000;stopTimers()")
    hers = """const g=GAMES.bigtwo,T=()=>g.lib.table(g.k.s);for(let i=0;i<9&&(T().turn||!T().play);i++){g.lib.put(g.lib.decide(g.lib.view(g.k.s,T().turn)));stopTimers()}"""
    p.run(hers + "if(T().turn)throw Error('not her turn');g.k.s.sel=[];refresh();stopTimers();finish()")
    quiet(p, "鋤大D")
    r = p.run("const e=document.querySelector('.bt-hand button'),c=e.dataset.i,was=at(`svg[data-m='${c}']`);e.click();await soon();const n=pieces();hold(0);const a=at(`svg[data-m='${c}']`);finish();return[c,n,was,a,at(`svg[data-m='${c}']`)]")
    check(r[1] == [r[0]] and p.js(f"near({r[2]},{r[3]},1)") and r[4][1] < r[2][1], "a card pressed lifts, and only that card", r)
    p.run("GAMES.bigtwo.k.s.sel=[];refresh();stopTimers()")
    r = p.run("""document.querySelector('[data-g=hint]').click();await soon();finish();const s=[...GAMES.bigtwo.k.s.sel];if(!s.length)return null;const q=c=>`svg[data-m='${c}']`,was=s.map(c=>at(q(c)));
      document.querySelector('[data-g=play]').click();await soon();hold(0);const a=s.map(c=>at(q(c))),hit=seen('.bt-hand button');finish();
      return[was,a,s.map(c=>at(q(c))),s.every(c=>document.querySelector(q(c)).closest('.bt-play')),hit]""")
    if r:
        check(all(p.js(f"near({a},{b})") for a, b in zip(r[0], r[1])) and r[3], "cards played go from the hand to the table", r)
        check(r[4], "while the hand closes up, a tap takes the card that is seen there", p.js("window.bad"))
    else:
        p.run("document.querySelector('[data-g=pass]').click();finish()"); check(False, "the hand of this test has no play: choose another seed")
    r = p.run("const key='mryy.g.bigtwo',old=JSON.parse(localStorage.getItem(key)),k=GAMES.bigtwo.k,n=document.querySelectorAll('.bt-hand button').length;const was=k.past[k.past.length-1];old.s=was;old.past=[];const now=localStorage.getItem(key);finish();localStorage.setItem(key,JSON.stringify(old));k.drop();renew();stopTimers();await soon();const o=[pieces(),document.querySelectorAll('.bt-hand button').length!==n];finish();localStorage.setItem(key,now);k.drop();renew();stopTimers();finish();return o")
    check(r == [[], True], "played on in another tab: the new position is simply there", r)
    # a computer: its card comes from its own place at the table; a pass moves nothing in the middle
    r = p.run("""const g=GAMES.bigtwo,o=[];for(let i=0;i<40&&o.length<14&&!g.k.s.over;i++){const t=g.lib.table(g.k.s),mv=g.lib.decide(g.lib.view(g.k.s,t.turn));finish();
      because('act',()=>g.lib.put(mv));stopTimers();if(g.k.s.over)break;await soon();hold(0);const m=pieces().filter(n=>document.querySelector(`.bt-play [data-m="${n}"]`));
      if(t.turn)o.push([mv.length,m.length,mv.every(c=>near(at(`.bt-play [data-m="${c}"]`),at(`[data-seat=p${t.turn}]`)))])}finish();return o""")
    check(any(x[0] for x in r) and all(x[1] == x[0] and (not x[0] or x[2]) for x in r), "a computer's cards come from its seat; 過 moves no card", r)
    r = p.run(hers + "if(g.k.s.over)return 'over';refresh();stopTimers();finish();document.querySelector('[data-g=sort]').click();await soon();const o=[pieces(),document.querySelector('.bt-hand').getAnimations().length];finish();return o")
    check(r == "over" or r == [[], 1], "排列: the hand fades in its new order, no card crosses another", r)
    r = p.run("finish();const n=GAMES.bigtwo.k.past.length;gameTap('undo',{});stopTimers();await soon();hold(0);const bad=pieces().filter(c=>[1,2,3].some(s=>near(at(`[data-m='${c}']`),at(`[data-seat=p${s}]`))));finish();return[n,bad]")
    check(r[0] > 0 and r[1] == [], "退一步 does not look as if the others had just played", r)
    r = p.run("gameTap('new',{});stopTimers();await soon();const a=anims().filter(x=>nameOf(x)).map(x=>x.effect.getComputedTiming().endTime);finish();return[a.length,Math.max(...a)]")
    check(r[0] == 13 and r[1] <= 800, "新一局: thirteen cards dealt within .8 s", r)
    end(p)


def part_small():
    """Small screens: 填字 at the largest text, the bus with the phone on its side, a card of 鋤大D put down again."""
    p = page("#/idiom", width=320, height=480, init="localStorage.setItem('mryy.size','2')")
    r = p.run("""const y=()=>[...document.querySelectorAll('.opts button')].map(e=>e.getBoundingClientRect().top+scrollY),a=y(),w=BANKS[Q.kind].find(x=>x[0]===Q.key),c=Q.opts.find(c=>c!==w[0][w[1]]);
      document.querySelector(`.opts [data-c="${c}"]`).click();finish();return[document.documentElement.className,document.querySelector('.ask').innerText,a,y()]""")
    check("huge" in r[0] and "再選" in r[1] and r[2] == r[3], "填字, 320 wide at 特大: a wrong answer does not move the others", r)
    end(p)
    p = page("#/", width=568, height=320)
    p.js("document.querySelector('.b4>svg').scrollIntoView({block:'start'})"); p.wait(500)
    check(p.js("played.has('bus')"), "the bus starts with the phone on its side", p.js("[...played]"))
    end(p)
    p = page("#/game/bigtwo")
    r = p.run("""stopTimers();const f=()=>document.querySelectorAll('.bt-hand>div')[1].children[2],all=()=>[...document.querySelectorAll('.bt-hand button')].map(b=>b.getBoundingClientRect().top);
      f().click();stopTimers();await soon();finish();const a=all();f().click();stopTimers();await soon();hold(0);return[f().getAttribute('aria-pressed'),a,all(),anims().map(x=>x.effect.target.tagName+JSON.stringify(x.effect.getKeyframes()[0].transform||''))]""")
    check(r[0] == "false" and r[1] == r[2] and any("translate" in x for x in r[3]), "a card put down again: its button stays where it is, only the picture moves", r)
    end(p)


def part_order():
    """天九: when the hand regroups, no sliding tile crosses another sliding one (one that fades in may be overlapped at first)."""
    p = page("#/game/tiengow")
    r = p.run("""pace=1000;const L=GAMES.tiengow.lib,out=[0,0,0];for(let n=0;n<25;n++){gameTap('new',{});stopTimers();finish();const k=GAMES.tiengow.k,T=()=>L.table(k.s);
      for(let i=0;i<32&&T().turn!==null;i++){const t=T();if(t.trick&&t.trick.done)k.s.seen=t.tricks.length;const mv=L.decide(L.view(k.s,t.turn));because('act',()=>{L.put(mv);refresh()});stopTimers();await soon();
        if(!t.turn){const x=ms=>{hold(ms);return[...document.querySelectorAll('.tg-hand button')].filter(e=>!anims().some(q=>q.effect.target===e&&!q.effect.getKeyframes()[0].transform)).map(b=>at(b))},a=x(0),b=x(110);out[0]++;out[2]+=anims().filter(q=>q.effect.target.matches('.tg-hand button')&&!q.effect.getKeyframes()[0].transform).length;
          for(const w of[a,b])for(let j=1;j<w.length;j++)if(Math.abs(w[j][1]-w[j-1][1])<20&&w[j][0]<=w[j-1][0])out[1]++}finish()}}return out""")
    check(r[0] > 100 and r[1] == 0 and r[2] > 0, "%d plays: the sliding tiles keep their order on the way, %d faded into a new place" % (r[0], r[2]), r)
    end(p)


def part_rows():
    """鋤大D on a narrow screen: two rows of cards close up into one."""
    p = page("#/game/bigtwo", width=320, height=480)
    p.run("pace=1000;stopTimers()")
    done = 0
    for _ in range(40):
        r = p.run("""gameTap('new',{});stopTimers();finish();const g=GAMES.bigtwo,T=()=>g.lib.table(g.k.s);
          for(let i=0;i<60&&!g.k.s.over;i++){const t=T();if(!t.turn&&!t.play&&t.hands[0].length<=9&&t.hands[0].length>=6){refresh();stopTimers();const rows=()=>document.querySelectorAll('.bt-hand>div').length,n=rows();if(n<2)return 0;
              for(const c of t.hands[0]){if(!g.lib.classify([c]))continue;const keep=JSON.stringify(g.k.s);g.k.s.sel=[c];refresh();stopTimers();finish();const b=document.querySelector('[data-g=play]');b.click();stopTimers();if(g.k.s.over||T().hands[0].length===t.hands[0].length){g.k.s=JSON.parse(keep);continue}
                await soon();if(rows()===1)return seen('.bt-hand button')?1:-1;g.k.s=JSON.parse(keep);g.k.past.pop()}return 0}
            because('act',()=>g.lib.put(g.lib.decide(g.lib.view(g.k.s,t.turn))));stopTimers();finish()}return 0""")
        if r:
            done += 1
            check(r == 1, "two rows become one: a tap takes the card that is seen there", r)
        if done == 3:
            break
    check(done > 0, "a hand was found that closes from two rows into one")
    end(p)


def part_dominoes():
    p = page("#/game/tiengow", init="Math.random=(n=>()=>{n=n*16807%2147483647;return n/2147483647})(5);")
    p.run("pace=1000;stopTimers()")
    step = """const g=GAMES.tiengow,L=g.lib,T=()=>L.table(g.k.s);const one=()=>{const t=T();if(t.trick&&t.trick.done&&g.k.s.seen<t.tricks.length){g.k.s.seen=t.tricks.length}const mv=L.decide(L.view(g.k.s,t.turn)),seat=t.turn;because('act',()=>{L.put(mv);refresh()});stopTimers();return[seat,mv]};"""
    p.run(step + "for(let i=0;i<4&&T().turn;i++)one();finish()")
    quiet(p, "天九")
    r = p.run(step + """const o=[];for(let i=0;i<14&&T().turn!==null;i++){const was={};document.querySelectorAll('.tg-hand svg').forEach(e=>was[e.dataset.m]=at(e));const[p,mv]=one();await soon();hold(0);
      const s=document.querySelectorAll('.tg-s.s'+p+' .tg-d svg'),from=[...s].map(at),home=at(`[data-seat=p${p}]`);o.push([p,mv.down,from.length===mv.t.length&&from.every((a,j)=>p?near(a,home):near(a,was['x'+mv.t[j]])),pieces().filter(n=>n[0]==='b'||!was[n]).length===(p?mv.t.length:0)]);finish()}return o""")
    check({x[0] for x in r} == {0, 1, 2, 3} and all(x[2] and x[3] for x in r), "each tile comes from its own player, and only those just played move", r)
    check(any(x[1] for x in r), "tiles laid face down were among them")
    end(p)


def part_tiles():
    from test_mahjong import HELP as RIG
    p = page("#/game/mahjong", init=RIG and "")
    p.run("pace=1000;stopTimers()"); p.run(RIG)
    put = "const k=GAMES.mahjong.k,put=s=>{k.s=s;k.past=[];k.save();refresh();stopTimers();finish()},ht=()=>[...document.querySelectorAll('.ht')];"
    p.run(put + "put(rig({turn:0,hands:{0:'m123 p4456 s789 z112'.replace('p4456','p445')+' z3'},drawn:'p4'}))")
    quiet(p, "打麻雀")
    r = p.run(put + "const e=ht()[3],was=at(e.firstChild);e.click();stopTimers();await soon();const n=pieces().length;hold(0);const a=at(ht()[3].firstChild);finish();return[n,was,a,at(ht()[3].firstChild)]")
    check(r[0] == 1 and p.js(f"near({r[1]},{r[2]},1)") and r[3][1] < r[1][1], "one tile pressed, one tile lifts, though it has two twins", r)
    r = p.run(put + "const was=at('.ht.sel svg'),new_=at('.ht.new svg');document.querySelector('.ht.sel').click();stopTimers();await soon();hold(0);const l=at('.last svg'),h=ht().map(e=>at(e.firstChild)),tap=seen('.ht');finish();return[was,l,at('.last svg'),h.some(a=>near(a,new_)),h.some(a=>near(a,was)),at('.last'),tap]")
    check(p.js(f"near({r[0]},{r[1]})&&near({r[2]},{r[5]})"), "the discard goes from the tile pressed to 剛打出", r)
    check(r[3] and not r[4], "the tile just drawn goes into its place in the hand; no twin starts from the one played", r)
    check(r[6], "while the hand closes up, a tap takes the tile that is seen there", p.js("window.bad"))
    # a computer discards, then the next draws: from the row of the one who played
    r = p.run(put + """put(rig({turn:2,hands:{2:'m123 p456 s789 z1122'},drawn:'z6',how:'wall'}));const L=GAMES.mahjong.lib;because('act',()=>{L.apply(k.s,2,'out:z6');refresh()});stopTimers();await soon();hold(0);const a=at('.last svg'),b=at('[data-seat=p2]');finish();return[a,b,pieces()]""")
    check(p.js(f"near({r[0]},{r[1]})"), "a computer's discard comes from its own row", r)
    # a set taken: only the tile that was taken travels
    r = p.run(put + """put(rig({phase:'claim',turn:3,pool:[['p5',3]],hands:{0:'m123 p55 s789 z11223'}}));k.s.ans=[null,'pass','pass','pass'];refresh();stopTimers();finish();const was=at('.last svg'),b=document.querySelector('[data-g=do][data-i=pong]');if(!b)return 'no 碰';b.click();stopTimers();finish();if(k.s.phase==='claim'){because('act',()=>{GAMES.mahjong.lib.step(k.s);refresh()});stopTimers()}await soon();hold(0);const s=[...document.querySelectorAll('.me .set svg')].map(at),ok=seen('.ht');finish();return[ok&&s.filter(a=>near(a,was)).length,s.length,[...document.querySelectorAll('.me .set svg')].map(at).filter(a=>near(a,was)).length]""")
    check(r == [1, 3, 0], "碰: one tile comes from the discard, the other two do not; a tap in the hand takes the tile seen there", r)
    r = p.run(put + "gameTap('undo',{});stopTimers();await soon();hold(0);const a=[at('.last svg'),at('[data-seat=p3]')];const n=document.querySelector('.last svg').getAnimations().length;finish();return[n,k.s.phase]")
    check(r == [0, "claim"], "退一步 does not play the other's discard again", r)
    r = p.run("gameTap('new',{});stopTimers();await soon();const a=anims().filter(x=>nameOf(x)).map(x=>x.effect.getComputedTiming().endTime);finish();return[a.length,Math.max(...a)]")
    check(r[0] in (13, 14) and r[1] <= 800, "新一局: the hand is dealt within .8 s", r)
    end(p)


def part_chessmen():
    p = page("#/game/chess")
    p.run("pace=1000;stopTimers()")
    quiet(p, "象棋")
    r = p.run("const q=i=>`[data-g=pt][data-i='${i}']`,m=i=>document.querySelector(q(i)+'>svg>.man');document.querySelector(q(64)).click();stopTimers();const dots=anims().length;await soon();const d2=anims().length;finish();const was=at(m(64));document.querySelector(q(67)).click();stopTimers();await soon();hold(0);const a=at(m(67));hold(499);const b=at(m(67));finish();return[was,a,b,at(m(67)),d2]")
    check(p.js(f"near({r[0]},{r[1]})&&near({r[2]},{r[3]})&&!near({r[1]},{r[3]},20)"), "a piece goes from its old point to the new one", r)
    r = p.run("document.querySelector(`[data-g=pt][data-i='85']`).click();because('act',refresh);stopTimers();await soon();const e=document.querySelector(`[data-i='67']`);return[e.className,getComputedStyle(e).getPropertyValue('--t')]")
    check("go" in r[0] and int(r[1].strip()[:-2]) < 0, "drawn again on its way, it goes on from there", r)
    r = p.run("const n=()=>document.querySelectorAll('.go,.ate').length,a=n();gameTap('_help',{});gameTap('_close',{});stopTimers();return[a,n()]")
    check(r == [1, 0], "說明 opened and closed on the way: the piece is there, the move is not played again", r)
    p.wait(600)
    r = p.run("refresh();stopTimers();return document.querySelectorAll('.go,.ate').length")
    check(r == 0, "once there, it is not played again", r)
    from test_chess import HELP as CH
    r = p.run("const L=GAMES.chess.lib,K=GAMES.chess.k;K.s=L.position('4k4/9/9/9/p8/9/9/9/9/R2K5 w');refresh();stopTimers();finish();document.querySelector(`[data-i='81']`).click();document.querySelector(`[data-i='36']`).click();stopTimers();const e=document.querySelector(`[data-i='36'] .ate`);if(!e)return null;const o=t=>{e.getAnimations().forEach(a=>{a.pause();a.currentTime=t});return+getComputedStyle(e).opacity},x=[o(0),o(250),o(499)];finish();return[x,+getComputedStyle(e).opacity,!!document.querySelector(`[data-i='36']>svg>.man`)]")
    check(r and r[0][0] == 1 and r[0][1] == 1 and r[0][2] < .2 and r[1] == 0 and r[2], "the piece taken stays until the other arrives, then is gone", r)
    r = p.run("gameTap('undo',{});stopTimers();await soon();return document.querySelectorAll('.go,.ate').length")
    check(r == 0, "退一步 does not show a move that nobody made", r)
    end(p)


def part_stacks():
    p = page("#/game/stack", init="Math.random=(n=>()=>{n=n*16807%2147483647;return n/2147483647})(77);")
    quiet(p, "疊牌")
    r = p.run("""document.querySelector('[data-g=hint]').click();const tipped=[...GAMES.stack.k.s.hint],tip=anims().filter(a=>a.effect.getComputedTiming().duration===900).map(a=>+a.effect.target.closest('.t').dataset.i);finish();const q=i=>document.querySelector(`.t[data-i="${i}"]`),far=x=>{const[a,b]=x.map(i=>at(q(i)));return Math.hypot(a[0]-b[0],a[1]-b[1])},h=GAMES.stack.lib.movesOf(GAMES.stack.k.s).map(x=>x.slice(0,2)).sort((a,b)=>far(b)-far(a))[0],rest=h.map(i=>at(q(i)));
      q(h[0]).click();finish();q(h[1]).click();hold(0);const a=h.map(i=>at(q(i))),v=h.map(i=>getComputedStyle(q(i)).visibility);hold(288);const b=h.map(i=>[at(q(i)),+getComputedStyle(q(i)).opacity]);hold(479);const c=h.map(i=>+getComputedStyle(q(i)).opacity);
      const next=GAMES.stack.lib.movesOf(GAMES.stack.k.s)[0];return{tipped,h,tip,rest,a,v,b,c,next}""")
    d = lambda x, y: ((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2) ** .5
    check(sorted(r["tip"]) == sorted(r["tipped"]), "提示 lifts the two tiles it names", r)
    check(r["v"] == ["visible"] * 2 and all(d(x, y) < 9 for x, y in zip(r["rest"], r["a"])), "a pair starts from where the tiles lay", r)
    check(d(r["b"][0][0], r["b"][1][0]) < d(*r["rest"]) - 8 and all(x[1] > .95 for x in r["b"]) and max(r["c"]) < .1, "they draw together, and only then fade", r)
    first = r
    r = p.run("const g=[...document.querySelectorAll('.t:disabled')].filter(e=>e.getAnimations().some(a=>a.effect.getComputedTiming().duration===480));document.querySelector('[data-g=undo]').click();const o=g.map(e=>[e.disabled,getComputedStyle(e).opacity,getComputedStyle(e).visibility,e.getAnimations().filter(a=>a.effect.getComputedTiming().duration===480).length]);return o")
    check(len(r) == 2 and all(x[0] is False and x[1] == "1" and x[2] == "visible" and x[3] == 0 for x in r), "退一步 while a pair is going: it is back, and does not go on fading", r)
    p.run("finish();const h=%s;h.forEach(i=>document.querySelector(`.t[data-i=\"${i}\"]`).click())" % first["h"])
    # with a pair still on its way, the next pair can be taken
    n = first["next"]
    if n:
        r = p.run(f"const n={list(n)[:2]};for(const i of n){{const e=document.querySelector(`.t[data-i=\"${{i}}\"]`),b=e.getBoundingClientRect(),h=document.elementFromPoint(b.x+b.width*.3,b.y+b.height*.3);(h.closest('.t')||h).click()}}return GAMES.stack.lib.leftOf(GAMES.stack.k.s)")
        check(r == 32, "two more can be taken while a pair is on its way", r)
    p.run("finish();const L=GAMES.stack.lib,k=GAMES.stack.k;for(let i=0;i<60&&L.leftOf(k.s)>2;i++){const h=L.hintFor(k.s);if(!h){document.querySelector('[data-g=mix]').click();continue}h.forEach(j=>document.querySelector(`.t[data-i=\"${j}\"]`).click())}")
    r = p.run("const L=GAMES.stack.lib,k=GAMES.stack.k;if(!L.hintFor(k.s))document.querySelector('[data-g=mix]').click();const h=L.hintFor(k.s);h.forEach(j=>document.querySelector(`.t[data-i=\"${j}\"]`).click());const saved=JSON.parse(localStorage.getItem('mryy.g.stack')).s.over,a=!!document.querySelector('.seal');await new Promise(r=>setTimeout(r,750));return[saved,a,!!document.querySelector('.seal')]")
    check(r == [True, False, True], "the last pair is saved at once, seen to go, and then the seal comes", r)
    r = p.run("gameTap('new',{});await soon();const a=document.querySelector('.sk').getAnimations().length;finish();document.querySelector('[data-g=mix]').click();const b=document.querySelector('.sk').getAnimations().length;finish();return[a,b]")
    check(r == [1, 1], "新一局 and 洗牌: the board fades in", r)
    end(p)


PLAY = """const o=[];const g=n=>GAMES[n].k.s;
location.hash='#/game/bigtwo';await new Promise(r=>setTimeout(r,80));pace=1000;stopTimers();{const B=GAMES.bigtwo.lib;for(let i=0;i<6;i++){const t=B.table(g('bigtwo'));because('act',()=>B.put(B.decide(B.view(g('bigtwo'),t.turn))));stopTimers()}o.push(g('bigtwo').log.length,document.querySelectorAll('.bt-hand button').length===B.table(g('bigtwo')).hands[0].length)}await soon();
location.hash='#/game/chess';await new Promise(r=>setTimeout(r,80));stopTimers();document.querySelector('[data-i="64"]').click();document.querySelector('[data-i="67"]').click();stopTimers();await soon();o.push(g('chess').moves.length,!!document.querySelector('[data-i="67"] .man'));
location.hash='#/game/stack';await new Promise(r=>setTimeout(r,80));{const L=GAMES.stack.lib,h=L.hintFor(g('stack'));h.forEach(j=>document.querySelector(`.t[data-i="${j}"]`).click());o.push(L.leftOf(g('stack')))}
location.hash='#/idiom';await new Promise(r=>setTimeout(r,80));{const w=BANKS.i.find(x=>x[0]===Q.key);document.querySelector(`[data-c='${w[0][w[1]]}']`).click();document.querySelector('[data-act=nextq]').click();o.push(document.querySelector('.step').textContent)}
location.hash='#/mj';await new Promise(r=>setTimeout(r,80));document.querySelector('.board [data-i="0"]').click();await soon();o.push(M.sel.length);
o.push(['bigtwo','chess','stack'].map(n=>JSON.stringify(JSON.parse(localStorage.getItem('mryy.g.'+n)).s)===JSON.stringify(g(n))).join());return o"""
WANT = [6, True, 1, True, 34, "第二題，共五題", 1, "true,true,true"]


def part_safety(cases=(("as it is", ""), ("animate() fails", "Element.prototype.animate=function(){throw new Error('broken')};"))):
    """The page must go on when the movement itself is what is broken."""
    for name, init in cases:
        p = page(init=init)
        r = p.run(PLAY)
        check(r == WANT, f"{name}: every game and page goes on, and is saved", r)
        end(p)


def part_broken():
    part_safety((("animate() is missing", "delete Element.prototype.animate;"), ("there is no IntersectionObserver", "delete window.IntersectionObserver;")))
    p = page(init="addEventListener('DOMContentLoaded',()=>{place=()=>{throw new Error('broken')}});")
    r = p.run(PLAY.replace("location.hash='#/idiom'", "o.push(document.querySelectorAll('.sk .t').length>30,location.hash);location.hash='#/idiom'").replace("location.hash='#/mj'", "location.hash='#/old';await new Promise(r=>setTimeout(r,80));{const k=T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1]);document.querySelector(`[data-act=tans][data-i='${k}']`).click();o.push(!!document.querySelector('.why p'))}location.hash='#/mj'"))
    check(r == WANT[:5] + [True, "#/game/stack"] + WANT[5:6] + [True] + WANT[6:], "places cannot be measured: every game and question goes on, none stops at the page for faults", r)
    p.close()


def part_faults():
    """Each thing a movement asks of the browser fails in turn; the page and the save must not notice."""
    p = page(init="IntersectionObserver.prototype.observe=()=>{throw new Error('broken')};")
    p.wait(100)
    check(p.js("anims().length") == 0 and p.js("getComputedStyle(document.querySelector('.junk')).transform") == "none" and p.js("!!document.querySelector('nav [aria-current]')"), "the drawings cannot be watched: they are simply there")
    end(p)
    p = page("#/old", init="const real=Element.prototype.getBoundingClientRect;Element.prototype.getBoundingClientRect=function(){if(this.matches('.opts,.pick4,.t'))throw new Error('broken');return real.call(this)};Animation.prototype.cancel=()=>{throw new Error('broken')};")
    r = p.run("const k=T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1]);document.querySelector(`[data-act=tans][data-i='${(k+1)%4}']`).click();const a=document.querySelectorAll('.pick4 button:disabled').length;document.querySelector(`[data-act=tans][data-i='${k}']`).click();return[a,!!document.querySelector('[data-act=tnext]')]")
    check(r == [1, True], "舊事 goes on when the answers cannot be measured", r)
    end(p)
    p = page("#/game/stack", init="Animation.prototype.cancel=()=>{throw new Error('broken')};"); p.wait(100)
    r = p.run("const n=()=>GAMES.stack.lib.leftOf(GAMES.stack.k.s),o=[];GAMES.stack.lib.hintFor(GAMES.stack.k.s).forEach(j=>document.querySelector(`.t[data-i=\"${j}\"]`).click());o.push(n());document.querySelector('[data-g=undo]').click();o.push(n(),document.querySelectorAll('.sk .t:not(:disabled)').length);return o")
    check(r == [34, 36, 36], "疊牌: a pair taken and put back when a movement cannot be cancelled", r)
    end(p)


def part_traces():
    p = page("#/game/bigtwo")
    p.wait(3200)
    check(p.js("[...document.querySelectorAll('[data-m],.pboard,.pmsg')].every(e=>!e.style.transform&&!e.style.opacity&&!e.style.zIndex)"), "no movement leaves a style on a piece")
    check(p.js("document.getAnimations().length") == 0 and p.js("[...document.querySelectorAll('.bt-hand button,.bt-play svg')].every(e=>{const c=getComputedStyle(e);return c.opacity==='1'&&c.transform==='none'})"), "nor an effect that lasts")
    end(p)


def part_still():
    """The phone asks for reduced motion."""
    p = page(still=True)
    p.wait(200)
    check(p.js("document.getAnimations().length") == 0, "front page: nothing moves")
    r = p.run(PLAY.replace("await soon()", "await soon();window.N=(window.N||0)+document.getAnimations().length"))
    check(r == WANT and p.js("N") == 0, "every game goes on, and nothing moves", [r, p.js("N")])
    p.goto(URL + "#/story"); p.run("document.querySelector('.tales a').click()"); p.wait(40)
    check(p.js("document.getAnimations().length") == 0, "changing pages: nothing moves")
    end(p)
    # the setting switched on while something moves
    p = page()
    p.wait(300)
    before = p.js("document.getAnimations().length")
    from browser import Gtk
    Gtk.Settings.get_default().set_property("gtk-enable-animations", False)
    p.wait(300)
    if p.js("matchMedia('(prefers-reduced-motion:reduce)').matches"):
        check(before > 0 and p.js("document.getAnimations().length") == 0, "switched on half way: it stops at once", [before, p.js("on()")])
    else:
        print("  note  this browser does not report the setting to an open page: stopping half way was not tested")
    end(p)


if __name__ == "__main__":
    if "--list" in sys.argv:
        print(*PARTS); sys.exit()
    if len(sys.argv) > 1:
        globals()["part_" + sys.argv[1]]()
        sys.exit(bool(failed))
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
        done = list(pool.map(lambda n: (n, subprocess.run([sys.executable, __file__, n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)), PARTS))
    for n, r in done:
        print(f"--- {n}\n{r.stdout}", end="")
    bad = [n for n, r in done if r.returncode]
    print("FAILED: " + ", ".join(bad) if bad else "PASSED")
    sys.exit(bool(bad))
