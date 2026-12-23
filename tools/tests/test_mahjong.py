"""Tests of 打麻雀. All parts: python3 tools/tests/test_mahjong.py   One part: ... --part rules
JOBS says how many parts run side by side (2 unless set)."""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
SHOTS = ROOT / "shots"
PARTS = ["rules", "table", "review", "play0", "play0b", "play3", "play3b", "seats", "ui", "taps", "layout1", "layout2"]
failed = []


def check(ok, what, detail=""):
    print(("  ok    " if ok else "  FAIL  ") + what + ("" if ok else f"   {detail}"), flush=True)
    if not ok:
        failed.append(what)


# Helpers put into the page. "m123 z11" is m1 m2 m3 z1 z1. rig() makes a legal state out of a few given hands:
# what is not named is dealt from the tiles left, and `wall` says how many stay in the wall (the rest go to the pool).
HELP = r"""
window.L=GAMES.mahjong.lib;
window.tiles=x=>(x||'').split(' ').filter(Boolean).flatMap(w=>[...w.slice(1)].map(n=>w[0]+n));
window.melds=x=>(x||'').split(',').filter(Boolean).map(w=>{const[k,t]=w.trim().split(' ');return{k,t}});
window.S=(con,o={})=>{const r=L.score({con:tiles(con),melds:melds(o.melds),fl:tiles(o.fl===undefined?'f1':o.fl),seat:o.seat===undefined?1:o.seat,round:o.round||0,win:o.win||tiles(con)[0],self:!!o.self,rob:!!o.rob,kong:!!o.kong,last:!!o.last,heaven:!!o.heaven,earth:!!o.earth});return r&&[r.total,r.list.map(x=>x[0]).sort()]};
window.away=(con,melds)=>{const m=window.melds(melds);return L.missing(L.count(tiles(con)),m.length,L.ownCap(m))};
window.rig=(o={})=>{
  const s=L.deal(null,rng(o.seed||5));s.round=o.round||0;s.dealer=s.first=o.dealer===undefined?0:o.dealer;s.min=o.min||0;
  let left=[...L.KIND,...L.KIND,...L.KIND,...L.KIND,...L.FLOWER];
  const take=t=>{const i=left.indexOf(t);if(i<0)throw new Error('no tile left '+t);left.splice(i,1);return t};
  s.phase=o.phase||'act';s.turn=o.turn||0;s.how=o.how===undefined?(s.phase==='act'?'wall':''):o.how;
  s.melds=[0,1,2,3].map(p=>melds((o.melds||{})[p]));s.melds.flat().forEach(m=>L.meldTiles(m).forEach(take));
  s.flowers=[0,1,2,3].map(p=>tiles((o.fl||{})[p]).map(take));
  const lastOut=(o.pool||[]).map(([t,p])=>[take(t),p]);
  const named=[0,1,2,3].map(p=>(o.hands||{})[p]===undefined?null:tiles(o.hands[p]).map(take));
  s.drawn=o.drawn?take(o.drawn):null;const front=tiles(o.front).map(take),back=tiles(o.back).map(take);
  if(o.rob){s.rob=o.rob;if(!o.rob.closed)take(o.rob.t)}
  const fl=left.filter(t=>t[0]==='f');s.flowers[o.rest===undefined?2:o.rest].push(...fl);
  left=shuf(left.filter(t=>t[0]!=='f'),rng(o.seed||5));
  s.hands=named.map((h,p)=>L.sorted(h||left.splice(0,13-3*s.melds[p].length)));
  if(s.phase==='act'&&!s.drawn&&s.how!=='claim')s.drawn=left.pop();
  s.wall=[...front,...left.splice(0,o.wall===undefined?40:o.wall),...back];
  s.pool=[...left.map((t,i)=>[t,i%4]),...lastOut];s.n=o.n===undefined?s.pool.length:o.n;
  s.top=s.phase==='claim';if(s.top||s.phase==='rob'){s.ans=[null,null,null,null];s.ans[s.turn]='pass'}
  s.ret=o.ret||'';s.msg='';
  return s};
// Counts the tiles without the game's own function
window.tilesOk=s=>{const n={},add=t=>n[t]=(n[t]||0)+1;s.wall.forEach(add);s.hands.forEach(h=>h.forEach(add));s.flowers.forEach(h=>h.forEach(add));s.pool.forEach(x=>add(x[0]));if(s.drawn)add(s.drawn);
  s.melds.forEach(a=>a.forEach(m=>{if(m.k==='chow')[0,1,2].forEach(i=>add(m.t[0]+(+m.t[1]+i)));else for(let i=0;i<(m.k==='pong'||m.k==='robbed'?3:4);i++)add(m.t)}));if(s.rob&&!s.rob.closed)add(s.rob.t);
  let sum=0;for(const t in n)sum+=n[t];return sum===144&&Object.keys(n).length===42&&Object.entries(n).every(([t,c])=>c===(t[0]==='f'?1:4))};
"""


# guard() in _shared.js turns an error in a game into words on the page: here it counts as an error
LOUD = "console.error=(...a)=>window.__errs.push(a.map(x=>x&&x.stack?x.message+' '+x.stack:String(x)).join(' '));"


def page(width=390, height=660, dark=False, init="", game=True):
    from browser import Page

    class Patient(Page):  # a busy computer can take minutes over a page: the limits only stop a run that hangs
        def _until(self, done, seconds, what):
            super()._until(done, seconds * 5, what)

        def wait_for(self, condition, seconds=15):
            super().wait_for(condition, seconds * 5)
    p = Patient(width, height, dark=dark, init=LOUD + init)
    p.goto(Path(os.environ["PAGE"]).resolve().as_uri() + ("#/game/mahjong" if game else "#/"))
    p.run(HELP)
    return p


# ---------- the faan table and what combines ----------
OPEN = "chow m1"  # one open set, so that 門前清 does not count; f1 is a flower that is not one's own for seat 南
BASE = "p222 s345 s678 m99"
SCORES = [
    ("雞糊", BASE, dict(melds=OPEN), 0, "雞糊"),
    ("平糊", "p234 s345 s678 m99", dict(melds=OPEN), 1, "平糊"),
    ("平糊 with a dragon pair", "p234 s345 s678 z55", dict(melds=OPEN), 1, "平糊"),
    ("平糊 on a single wait", "p234 s345 s678 m99", dict(melds=OPEN, win="m9"), 1, "平糊"),
    ("自摸", BASE, dict(melds=OPEN, self=1), 1, "自摸"),
    ("門前清", "m123 " + BASE, {}, 1, "門前清"),
    ("門前清 is lost by 暗槓", BASE, dict(melds="closed m1"), 0, "雞糊"),
    ("無花", BASE, dict(melds=OPEN, fl=""), 1, "無花"),
    ("正花, one", BASE, dict(melds=OPEN, fl="f2"), 1, "正花（夏）"),
    ("正花, both", BASE, dict(melds=OPEN, fl="f26"), 2, "正花（夏）+正花（蘭）"),
    ("another's flower gives nothing", BASE, dict(melds=OPEN, fl="f38"), 0, "雞糊"),
    ("一台花 holds its own 正花", BASE, dict(melds=OPEN, fl="f1234"), 2, "一台花"),
    ("一台花 and the other 正花", BASE, dict(melds=OPEN, fl="f12346"), 3, "一台花+正花（蘭）"),
    ("seven flowers in an ordinary win", BASE, dict(melds=OPEN, fl="f1234567"), 3, "花糊"),
    ("eight flowers in an ordinary win", BASE, dict(melds=OPEN, fl="f12345678"), 8, "大花糊"),
    ("紅中", "z555 s345 s678 m99", dict(melds=OPEN), 1, "三元牌（中）"),
    ("發財", "z666 s345 s678 m99", dict(melds=OPEN), 1, "三元牌（發）"),
    ("白板", "z777 s345 s678 m99", dict(melds=OPEN), 1, "三元牌（白）"),
    ("a dragon 槓 counts as its set", "s345 s678 m99", dict(melds=OPEN + ",closed z5"), 1, "三元牌（中）"),
    ("門風", "z222 s345 s678 m99", dict(melds=OPEN), 1, "門風（南）"),
    ("圈風", "z111 s345 s678 m99", dict(melds=OPEN), 1, "圈風（東）"),
    ("門風 and 圈風 the same", "z111 s345 s678 m99", dict(melds=OPEN, seat=0, fl="f2"), 2, "圈風（東）+門風（東）"),
    ("another wind gives nothing", "z333 s345 s678 m99", dict(melds=OPEN), 0, "雞糊"),
    ("搶槓", BASE, dict(melds=OPEN, rob=1), 1, "搶槓"),
    ("槓上開花", "s345 s678 m99", dict(melds=OPEN + ",kong p2", self=1, kong=1), 2, "槓上開花+自摸"),
    ("海底撈月", BASE, dict(melds=OPEN, self=1, last=1), 2, "海底撈月+自摸"),
    ("the last discard is no 海底撈月", BASE, dict(melds=OPEN, last=1), 0, "雞糊"),
    ("混一色", "m456 m789 z333 m99", dict(melds=OPEN), 3, "混一色"),
    ("對對糊", "p333 s444 s666 m99", dict(melds="pong m2"), 3, "對對糊"),
    ("花么九 holds 對對糊", "p999 s111 z333 z44", dict(melds="pong m1"), 4, "花么九"),
    ("小三元 holds its two dragon sets", "z555 z666 p345 z77", dict(melds=OPEN), 5, "小三元"),
    ("小四喜 (always with 混一色)", "z333 z444 p123 z22", dict(melds="pong z1", round=1), 9, "小四喜+混一色"),
    ("小四喜 with 門風 and 圈風, held at ten", "z333 z222 p123 z44", dict(melds="pong z1"), 10, "圈風（東）+小四喜+混一色+門風（南）"),
    ("清一色 replaces 混一色", "m456 m789 m222 m99", dict(melds=OPEN), 7, "清一色"),
    ("大三元 holds its three dragon sets", "z555 z666 z777 m99", dict(melds="chow p1"), 8, "大三元"),
    ("字一色", "z333 z555 z666 z77", dict(melds="pong z1"), 10, "字一色"),
    ("清么九", "p999 p111 s999 m99", dict(melds="pong m1"), 10, "清么九"),
    ("大四喜", "z222 z333 z444 p55", dict(melds="pong z1"), 10, "大四喜"),
    ("坎坎糊 by self-draw", "m222 p333 s444 s666 m99", dict(self=1, win="s6"), 10, "坎坎糊"),
    ("坎坎糊 on a discard that makes the pair", "m222 p333 s444 s666 m99", dict(win="m9"), 10, "坎坎糊"),
    ("a discard that makes a triplet is 對對糊", "m222 p333 s444 s666 m99", dict(win="s6"), 4, "對對糊+門前清"),
    ("坎坎糊 needs all in hand", "p333 s444 s666 m99", dict(melds="closed m2", self=1), 4, "對對糊+自摸"),
    ("九子連環", "m1112345678999 m5", dict(win="m5"), 10, "九子連環"),
    ("九子連環, the extra tile a 1", "m1112345678999 m1", dict(win="m1", self=1), 10, "九子連環"),
    ("not 九子連環 with an open set", "m456 m789 m999 m11", dict(melds=OPEN), 7, "清一色"),
    ("十八羅漢", "m99", dict(melds="kong m2,closed p3,added s4,kong s6"), 10, "十八羅漢"),
    ("十三么", "m19 p19 s19 z1234567 z7", dict(self=1), 10, "十三么"),
    ("天糊", "m123 " + BASE, dict(self=1, heaven=1), 10, "天糊"),
    ("地糊", "m123 " + BASE, dict(earth=1), 10, "地糊"),
    ("對對糊 with 混一色", "m333 m555 z333 m99", dict(melds="pong m2"), 6, "對對糊+混一色"),
    ("對對糊 with 清一色", "m333 m555 m777 m99", dict(melds="pong m2"), 10, "對對糊+清一色"),
    ("seat, round and dragon sets with 混一色 and 對對糊", "z111 z222 z555 m99", dict(melds="pong m2"), 9, "三元牌（中）+圈風（東）+對對糊+混一色+門風（南）"),
    ("花么九 with 混一色", "m999 z333 z444 z55", dict(melds="pong m1"), 7, "混一色+花么九"),
    ("小三元 with 混一色", "z555 z666 m345 z77", dict(melds=OPEN), 8, "小三元+混一色"),
    ("平糊, 門前清, 自摸, 無花", "m123 p234 s345 s678 m99", dict(fl="", self=1), 4, "平糊+無花+自摸+門前清"),
    ("a sum over ten is held at ten", "z555 z666 z777 p99", dict(melds="chow p1", self=1), 10, "大三元+混一色+自摸"),
    ("a limit hand takes nothing on top", "z333 z555 z666 z77", dict(melds="pong z2", self=1, fl="f2", kong=1, last=1), 10, "字一色"),
    ("two limit hands together are still ten", "z222 z333 z444 z55", dict(melds="pong z1"), 10, "大四喜+字一色"),
    ("read two ways: three rows beat three triplets", "m111222333 p789 s99", dict(win="p7"), 2, "平糊+門前清"),
    ("read two ways: triplets beat rows", "m222333444 s99", dict(melds="pong p2"), 3, "對對糊"),
]
NOT_WON = ["m1122 p3344 s5566 z11", "m123 " + BASE[:-1] + "8", "m19 p19 s19 z1234567 m5"]
AWAY = [
    ("a complete hand", "m123 m456 p789 s234 z11", "", 0),
    ("ready", "m123 m456 p789 s23 z11", "", 1),
    ("ready on a single tile", "m123 m456 p789 s234 z1", "", 1),
    ("two away", "m123 m456 p78 s23 z11", "", 2),
    ("a tile held four times is no wait for itself", "m1111 p123456789", "", 2),
    ("no wait on the tile of one's own 碰", "m1 p123456789", "pong m1", 2),
    ("six pairs and a single", "m1144 p1144 s1144 z1", "", 4),
    ("nothing that goes together", "m258 p258 s258 z1234", "", 9),
    ("nothing that goes together, nearest to 十三么", "m147 p147 s147 z1234", "", 7),
    ("ready for 十三么 with a pair", "m19 p19 s19 z123456 z6", "", 1),
    ("ready for 十三么 on thirteen tiles", "m19 p19 s19 z1234567", "", 1),
    ("four open sets", "z1", "pong m1,pong p1,chow s1,kong z5", 1),
    ("three open sets, a pair and two in a row", "m99 s45", "pong m1,pong p1,chow s1", 1),
]
# The distance worked out again from a plain list of every way to fill one suit, written apart from the game's own method.
AGAIN = r"""
const shapes=[];for(let i=0;i<9;i++){const v=new Array(9).fill(0);v[i]=3;shapes.push(v);if(i<7){const w=new Array(9).fill(0);w[i]=w[i+1]=w[i+2]=1;shapes.push(w)}}
const all=new Map();const grow=(v,from,n)=>{if(v.some(x=>x>4))return;for(let j=-1;j<9;j++){const w=[...v];if(j>=0)w[j]+=2;if(w.every(x=>x<5)){const k=n+','+(j>=0?1:0);all.set(k+w.join(''),[k,w])}}
  if(n<4)for(let i=from;i<shapes.length;i++)grow(v.map((x,q)=>x+shapes[i][q]),i,n+1)};grow(new Array(9).fill(0),0,0);
const by={};for(const[k,w]of all.values())(by[k]=by[k]||[]).push(w);
const suit=c=>{const o={};for(const k in by){let b=99;for(const w of by[k]){let d=0;for(let i=0;i<9;i++)if(w[i]>c[i])d+=w[i]-c[i];if(d<b)b=d}o[k]=b}return o};
const hon=c=>{const o={};for(let n=0;n<5;n++)for(let j=0;j<2;j++){let b=99;const rec=(i,n,j,d)=>{if(i===7){if(!n&&!j)b=Math.min(b,d);return}rec(i+1,n,j,d);if(n)rec(i+1,n-1,j,d+Math.max(0,3-c[i]));if(j)rec(i+1,n,0,d+Math.max(0,2-c[i]))};rec(0,n,j,0);o[n+','+j]=b}return o};
const r=rng(77),bad=[],term=i=>i>26||i%9===0||i%9===8;
for(let g=0;g<120;g++){
  const melds=r()*3|0,few=g%3; // some hands in fewer suits, where the readings run together
  const c=L.count(shuf([0,1,2,3].flatMap(()=>L.KIND).filter(t=>few===0||(few===1?t[0]==='m'||t[0]==='p':t[0]==='m'||t[0]==='z')),r).slice(0,13-3*melds));
  const gs=[suit(c.slice(0,9)),suit(c.slice(9,18)),suit(c.slice(18,27)),hon(c.slice(27))],need=4-melds;let best=99;
  for(let a=0;a<=need;a++)for(let b=0;a+b<=need;b++)for(let d=0;a+b+d<=need;d++)for(let j=0;j<4;j++)best=Math.min(best,[a,b,d,need-a-b-d].reduce((x,n,i)=>x+gs[i][n+','+(i===j?1:0)],0));
  if(!melds)best=Math.min(best,14-c.filter((n,i)=>n&&term(i)).length-(c.some((n,i)=>n>1&&term(i))?1:0));
  const got=L.missing(c,melds,new Array(34).fill(4));if(got!==best)bad.push([c.join(''),melds,got,best])}
return bad"""


def part_rules():
    p = page(game=False)
    print("faan")
    for name, con, o, total, names in SCORES:
        got = p.js(f"S({json.dumps(con)},{json.dumps(o)})")
        check(bool(got) and got[0] == total and set(got[1]) == set(names.split("+")), f"{name}: {total}", got)
    for con in NOT_WON:
        check(p.js(f"S('{con}')") is None, f"not a winning hand: {con}")
    ways = p.run("""const r=rng(31),bad=[];for(let g=0;g<60;g++){const c=L.count(shuf([0,1,2,3].flatMap(()=>L.KIND),r).slice(0,13-3*(g%3))),cap=new Array(34).fill(4),aim=[{},{suit:g%3},{trip:true}][g%4%3],m=L.missing(c,g%3,cap,aim),f=L.closer(c,g%3,cap,aim,m);
      for(let t=0;t<34;t++){if(c[t]>3)continue;c[t]++;const want=L.missing(c,g%3,cap,aim)<m;c[t]--;if(f(t)!==want)bad.push([g,t])}}return bad""")
    check(ways == [], "which tiles bring a hand nearer: the quick way and the plain way agree", ways[:4])
    print("distance to ready (0 is complete, 1 is ready)")
    for name, con, melds, want in AWAY:
        got = p.js(f"away('{con}','{melds}')")
        check(got == want, f"{name}: {want}", got)
    wrong = p.run(AGAIN, timeout=200)
    check(wrong == [], "120 random hands agree with a separate count of every way to fill them", wrong[:3])


# ---------- claims, 截糊, 搶槓, 過水, the end of the wall, winds ----------
def part_table():
    p = page(game=False)
    print("claims")
    hers = "m46 p123 p456 s789 z11"  # wins on m5
    base = "{phase:'claim',turn:1,dealer:3,pool:[['m5',1]],hands:{0:'%s',2:'m34 m67 p12345 z2233',3:'m55 p2468 s2468 z233'}}" % hers
    got = p.run(f"const s=rig({base});return [0,2,3].map(q=>L.options(s,q))")
    check(got == [["win"], ["chow:m3", "chow:m4", "chow:m5"], ["pong"]], "who may do what on one discard; 上 only for the seat after it", got)
    for ans, want, name in [
        (["pass", "pass", "chow:m3", "pong"], ["act", 3, False, True, True], "碰 comes before 上"),
        (["win", "pass", "chow:m3", "pong"], ["over", 0, 0, True, True], "食糊 comes before 碰 and 上"),
        (["pass", "pass", "chow:m4", "pass"], ["act", 2, False, True, True], "上 stands when nobody else claims"),
        (["pass", "pass", "pass", "pass"], ["draw", 2, False, True, True], "no claim: the next seat draws"),
    ]:
        got = p.run(f"const s=rig({base});s.ans={json.dumps(ans)};L.settle(s);return [s.phase,s.turn,s.over&&s.res.w,tilesOk(s),L.valid(s)]")
        check(got == want, name, got)
    both = "rig({phase:'claim',turn:%d,dealer:%d,pool:[['m5',%d]],hands:{0:'" + hers + "',2:'m46 p123 p789 s123 z44',%s}})"
    got = p.run("const s=" + both % (1, 3, 1, "3:'m1378 p2468 s2468 z2'") + ";L.answer(s);const a=[...s.ans];L.settle(s);return [a,s.res.w,s.res.cut,tilesOk(s)]")
    check(got == [["pass", "pass", "win", "pass"], 2, True, True], "截糊: the nearest seat wins, and the player is not asked in vain", got)
    got = p.run("const s=" + both % (3, 2, 3, "1:'m1378 p2468 s2468 z2'") + ";L.answer(s);const b=L.live(s);L.apply(s,0,'win');L.settle(s);return [b,s.res.w,s.res.cut]")
    check(got == [["win"], 0, True], "截糊: the player wins when she is the nearer one", got)
    got = p.run("const s=rig({phase:'claim',turn:1,dealer:3,pool:[['m5',1]],melds:{0:'pong m5'},hands:{0:'p2468 s2468 z23'}});return L.options(s,0)")
    check(got == [], "a discard may not be added to one's own 碰", got)
    got = p.run("const s=rig({phase:'claim',turn:1,dealer:3,pool:[['m5',1]],hands:{0:'m555 p2468 s2468 z23'}});const a=L.options(s,0);s.ans=['kong','pass','pass','pass'];L.settle(s);const b=[s.phase,s.how,tilesOk(s)];L.step(s);return [a,b,s.phase,s.turn,L.valid(s)]")
    check(got == [["kong", "pong"], ["replace", "kong", True], "act", 0, True], "明槓, then a tile from the end of the wall", got)
    got = p.run("const s=rig({how:'claim',melds:{0:'pong p5'},hands:{0:'m1111 p2468 s246'}});return [L.valid(s),L.options(s,0)]")
    check(got == [True, []], "no 暗槓 straight after 上 or 碰", got)

    print("搶槓")
    got = p.run("const s=rig({turn:0,melds:{0:'pong m5'},hands:{0:'p2468 s2468 z23',1:'m1378 p1357 s1357 z4',2:'m46 p123 p789 s123 z44'},drawn:'m5'});L.apply(s,0,'kong:m5');const ok=tilesOk(s)&&L.valid(s);L.answer(s);L.settle(s);return [ok,s.res.w,s.res.from,L.tally(s,2,s.drawn,false).list.map(x=>x[0]).includes('搶槓'),s.melds[0][0].k,tilesOk(s),L.valid(s)]")
    check(got == [True, 2, 0, True, "pong", True, True], "a tile added to a 碰 is taken to win", got)
    got = p.run("const s=rig({turn:0,melds:{0:'pong m5'},hands:{0:'p2468 s2468 z23',1:'m1378 p1357 s1357 z4',2:'m1378 p1357 s1357 z4',3:'m1278 p1379 s1379 z4'},drawn:'m5'});L.apply(s,0,'kong:m5');L.answer(s);L.settle(s);const a=[s.phase,s.melds[0][0].k];L.step(s);return [a,s.phase,s.how,L.valid(s)]")
    check(got == [["replace", "added"], "act", "kong", True], "加槓 that nobody takes: a tile from the end of the wall", got)
    closed = "const s=rig({turn:0,dealer:1,hands:{0:'%s p2468 s2468 z22',%s},drawn:'%s'});L.apply(s,0,'kong:%s');const ok=tilesOk(s)&&L.valid(s);L.answer(s);L.settle(s);return [ok,s.over,s.phase,s.melds[0][0].k,tilesOk(s),L.valid(s)]"
    got = p.run(closed % ("z111", "2:'m199 p19 s19 z234567'", "z1", "z1"))
    check(got == [True, True, "over", "robbed", True, True], "a 暗槓 is robbed by 十三么", got)
    got = p.run(closed % ("m111", "3:'m23 p123 p789 s123 z55'", "m1", "m1"))
    check(got == [True, False, "replace", "closed", True, True], "and by nothing else", got)

    print("過水")
    water = "const s=rig({phase:'claim',turn:1,dealer:3,pool:[['m5',1]],hands:{0:'m3455 p123456 s789',2:'m25 p2468 s2468 z223',3:'m2 p1357 s1357 z2233'},front:'p99'});s.ans=[null,'pass','pass','pass'];"
    got = p.run(water + """const out=[L.options(s,0)];L.apply(s,0,'pass');L.settle(s);out.push([...s.skip[0]]);
      const put=(q,t)=>{s.phase='claim';s.turn=q;s.pool.push([t,q]);s.top=true;s.ans=[null,null,null,null]};
      put(2,'m5');out.push(L.options(s,0));put(3,'m2');out.push(L.options(s,0).includes('win'));
      s.turn=0;s.phase='act';s.how='wall';s.drawn='m5';out.push(L.options(s,0).includes('win'));s.drawn=null;
      s.phase='draw';L.step(s);out.push(s.skip[0]);s.drawn=null;put(2,'m5');out.push(L.options(s,0).includes('win'));return out""")
    check(got[:2] == [["win", "pong"], ["m5"]], "passing a win is remembered", got)
    check(got[2] == ["pong"], "the same tile may not be won from another player; 碰 is free", got[2])
    check(got[3:5] == [True, True], "another winning tile and self-draw are not touched", got[3:5])
    check(got[5:] == [[], True], "it is over after the next draw", got[5:])
    got = p.run(water + "L.apply(s,0,'pong');return s.skip[0]")
    check(got == ["m5"], "碰 in place of a win is 過水 too", got)

    print("the end of the wall, flowers")
    got = p.run("const s=rig({phase:'draw',turn:0,dealer:2,wall:0,front:'z1',hands:{0:'m123 p222 s345 s678 z1'}});L.step(s);const r=L.tally(s,0,s.drawn,true).list.map(x=>x[0]),o=L.options(s,0);L.apply(s,0,'win');return [r.includes('海底撈月'),o,s.res.w,L.valid(s)]")
    check(got == [True, ["win"], 0, True], "海底撈月 on the last tile", got)
    got = p.run("const s=rig({turn:0,dealer:2,wall:0,hands:{0:'m123 p222 s345 s678 z1',1:'m46 p44688 s2468 z22',2:'m55 p1357 s13579 z33',3:'m1278 p1379 s1379 z4'},drawn:'m5'});L.apply(s,0,'out:m5');const o=[1,2,3].map(q=>L.options(s,q));L.answer(s);L.settle(s);L.step(s);return [o,s.over,s.res,tilesOk(s),L.winds(s,Math.random).dealer]")
    check(got == [[[], [], []], True, {"w": -1, "from": -1, "min": 0}, True, 2], "after the last discard only a win counts; then 流局, and 莊 stays", got)
    got = p.run("const s=rig({turn:0,wall:0,hands:{0:'m1111 p2468 s2468 z2'},drawn:'z3'});return L.options(s,0)")
    check(got == [], "no 槓 when no tile is left to replace it", got)
    others = "fl:{2:'f2345678'},front:'f1'"
    got = p.run("const s=rig({phase:'draw',turn:1,wall:0,%s});L.step(s);const a=[s.phase,s.flowers[1]];L.step(s);return [a,s.over,s.res.w,tilesOk(s)]" % others)
    check(got == [["replace", ["f1"]], True, -1, True], "a flower as the last tile, no replacement left: 流局", got)
    got = p.run("const s=rig({phase:'replace',how:'kong',turn:0,wall:0,%s,hands:{0:'p2468 s2468 z23'},melds:{0:'kong m5'}});L.step(s);L.step(s);return [s.over,s.res.w,tilesOk(s),L.valid(s)]" % others)
    check(got == [True, -1, True, True], "the same after a 槓", got)
    seven = "const s=rig({phase:'draw',turn:0,dealer:0,wall:%d,fl:{0:'f123456',2:'f8'},front:'f7'});L.step(s);"
    got = p.run(seven % 5 + "const a=[s.phase,L.pending(s),L.live(s),tilesOk(s),L.valid(s)];L.apply(s,0,'win');return [a,s.res.flower,L.valid(s),L.flowerFaan(s.flowers[0],0)]")
    check(got == [["fwin", 0, ["win"], True, True], True, True, [["花糊", 3]]], "seven flowers may be declared at once: 花糊", got)
    got = p.run(seven % 0 + "L.apply(s,0,'pass');L.step(s);return [s.over,s.res.w,L.valid(s)]")
    check(got == [True, -1, True], "seven flowers on the last tile, not declared: 流局", got)
    got = p.run("const s=rig({phase:'draw',turn:0,fl:{0:'f1234567'},front:'f8'});L.step(s);L.step(s,true);return [s.res.flower,L.flowerFaan(s.flowers[0],0)[0]]")
    check(got == [True, ["大花糊", 8]], "eight flowers: 大花糊", got)
    got = p.run("const s=rig({phase:'replace',how:'kong',turn:0,wall:5,fl:{2:'f2345678'},back:'m9 f1',hands:{0:'p222 s345 s678 m9'},melds:{0:'kong m5'}});L.step(s);L.step(s);return [s.drawn,s.how,L.tally(s,0,s.drawn,true).list.map(x=>x[0])]")
    check(got[0] == "m9" and "槓上開花" not in got[2] and "自摸" in got[2], "a win on a flower's replacement is an ordinary 自摸", got)

    print("天糊, 地糊, least hand, winds")
    got = p.run("const s=rig({how:'deal',turn:0,dealer:0,n:0,hands:{0:'m123 p222 s345 s678 z1'},drawn:'z1'});const a=L.tally(s,0,'z1',true).list;const t=rig({phase:'claim',turn:0,dealer:0,n:1,pool:[['m5',0]],hands:{2:'m46 p123 p789 s123 z44'}});return [a[0][0],L.tally(t,2,'m5',false).list[0][0]]")
    check(got == ["天糊", "地糊"], "天糊 on the opening fourteen, 地糊 on 莊's first discard", got)
    got = p.run("const o={phase:'claim',turn:1,dealer:3,pool:[['m5',1]],hands:{0:'m46 p222 s345 s678 z33'},fl:{0:'f1'}},a=rig(o),b=rig({...o,min:3});return [L.options(a,0),L.options(b,0),L.tally(b,0,'m5',false).total]")
    check(got[:2] == [["win"], []] and got[2] < 3, "under 三番起糊 a hand below three faan is not offered", got)
    got = p.run("""const go=(dealer,first,round,w)=>{const x=L.winds({over:true,res:{w},dealer,first,round},Math.random);return [x.dealer,x.round,x.first]};
      return [go(1,1,0,1),go(1,1,0,-1),go(1,1,0,3),go(0,1,0,2),go(0,1,3,2),L.winds({over:false,res:null,dealer:2,first:1,round:1},Math.random)]""")
    check(got == [[1, 0, 1], [1, 0, 1], [2, 0, 1], [1, 1, 1], [1, 0, 1], {"dealer": 2, "round": 1, "first": 1}],
          "莊 stays on a win or 流局 and passes otherwise; the round moves when all four have had it; an unfinished hand changes nothing", got)


# ---------- whole hands by four computers ----------
PLAY = r"""
const r=rng(SEED),out={hands:0,draws:0,self:0,off:0,rob:0,flower:0,wins:[0,0,0,0],faan:{},discards:0,bad:[],slow:0,total:0,n:0};let s=null;
for(let g=0;g<HANDS;g++){
  s=L.deal(s,r);s.min=MIN;let i=0;
  for(;!s.over&&i<900;i++){
    const p=L.pending(s);
    const timed=p>=0&&s.phase==='act',t0=performance.now();L.step(s,true); // a move, with the other three's answers to it
    if(timed){const t=performance.now()-t0;out.slow=Math.max(out.slow,t);out.total+=t;out.n++}
    if(!tilesOk(s)||!L.valid(s)){out.bad.push(['tiles',g,i,s.phase]);break}
  }
  if(!s.over){out.bad.push(['no end',g]);break}
  out.hands++;out.discards+=s.n;const e=s.res;
  if(e.w<0){out.draws++;if(s.wall.length)out.bad.push(['drawn with a wall',g])}
  else{out.wins[e.w]++;let f;if(e.flower){out.flower++;f=s.flowers[e.w].length===8?8:3}else{if(e.rob)out.rob++;else e.from<0?out.self++:out.off++;f=L.tally(s,e.w,s.drawn,e.from<0).total}
    out.faan[f]=(out.faan[f]||0)+1;if(f<MIN)out.bad.push(['below the least hand',g,f])}
}
return out"""


def play(least, seed, hands):
    p = page(game=False)
    r = p.run(PLAY.replace("SEED", str(seed)).replace("HANDS", str(hands)).replace("MIN", str(least)), timeout=500)
    print(f"  {r['hands']} hands: wins by seat {r['wins']}, 自摸 {r['self']}, on a discard {r['off']}, 搶槓 {r['rob']}, flowers {r['flower']}, 流局 {r['draws']}; faan {r['faan']}; "
          f"{r['discards'] / max(1, r['hands']):.0f} discards a hand; a move {r['total'] / max(1, r['n']):.1f} ms on average, {r['slow']:.0f} ms at most")
    check(r["hands"] == hands and r["bad"] == [], f"{hands} hands: 144 tiles after every step, all ended, no win under {least} faan", r["bad"][:4])
    check((r["draws"] > 0 or least == 0) and r["self"] > 0  # with no least hand a 流局 is rare: about 1 in 100
           and r["off"] > 0, "each ending came up: 流局, 自摸, on a discard")
    check(r["total"] / max(1, r["n"]) < 50, "under 50 ms a move on average")


def part_play0():
    play(0, 11, 100)


def part_play0b():
    play(0, 57, 100)


def part_play3():
    play(3, 23, 100)


def part_play3b():
    play(3, 91, 100)


def part_seats():
    p = page(game=False)
    r = p.run(r"""const r=rng(4),bad=[];let n=0,claims=0;
      for(let g=0;g<20;g++){const s=L.deal(null,r);s.min=g%2*3;
        while(!s.over){const p=L.pending(s);
          if(p>=0&&(s.phase!=='act'||r()<.3)){const t=clone(s),hid=[...t.wall];[0,1,2,3].forEach(q=>{if(q!==p)hid.push(...t.hands[q])});
            const mix=shuf(hid,r);t.wall=mix.splice(0,t.wall.length);[0,1,2,3].forEach(q=>{if(q!==p)t.hands[q]=mix.splice(0,t.hands[q].length)});
            const a=JSON.stringify(L.decide(L.view(s,p))),b=JSON.stringify(L.decide(L.view(t,p)));n++;if(s.phase!=='act')claims++;if(a!==b)bad.push([g,p,a,b])}
          L.step(s,true)}}
      return [bad,n,claims]""", timeout=280)
    check(r[0] == [] and r[1] > 200, f"the same choice when the hidden tiles are mixed ({r[1]} times)", r[0][:3])
    r = p.run(r"""const r=rng(9),bad=[];let n=0;for(let g=0;g<400;g++){const s=rig({phase:'claim',turn:0,seed:g+1,pool:[['mps'[g%3]+(g%9+1),0]]});for(const q of[1,2,3]){if(!L.options(s,q).length)continue;const t=clone(s),hid=[...t.wall];[0,1,2,3].forEach(x=>{if(x!==q)hid.push(...t.hands[x])});
      const mix=shuf(hid,r);t.wall=mix.splice(0,t.wall.length);[0,1,2,3].forEach(x=>{if(x!==q)t.hands[x]=mix.splice(0,13)});n++;if(JSON.stringify(L.decide(L.view(s,q)))!==JSON.stringify(L.decide(L.view(t,q))))bad.push([g,q])}}return [bad,n]""", timeout=120)
    check(r[0] == [] and r[1] > 50, f"the same for claims on a discard ({r[1]} times)", r[0][:3])
    r = p.run("const v=L.view(rig({}),1);return [Object.keys(v).sort(),v.hand.length]")
    check(r == [["flowers", "hand", "held", "how", "melds", "min", "opts", "p", "phase", "pool", "rob", "round", "seat", "turn", "wall"], 13], "a seat's view holds nothing of the others' hands or the wall", r)
    r = p.run(r"""const bad=[];for(let g=0;g<10;g++){const a=L.deal(null,rng(100+g));let b=clone(a);while(!a.over)L.step(a,true);while(!b.over){b=JSON.parse(JSON.stringify(b));L.step(b,true)}
      if(JSON.stringify(a)!==JSON.stringify(b))bad.push(g)}return bad""", timeout=120)
    check(r == [], "a hand saved and loaded at every step ends just as one never closed", r)


# ---------- the screen ----------
PUT = "stopTimers();GAMES.mahjong.k.past=[];GAMES.mahjong.k.s=%s;GAMES.mahjong.k.save();refresh();stopTimers();"
ALONE = "GAMES.mahjong.k.s.ans=[null,'pass','pass','pass'];refresh();"  # the other three have passed
QUIET = "1:'p2468 s2468 z11223',2:'p1357 s1357 z33444'"
STATES = {
    "start": "(()=>{const s=L.deal(null,rng(3));while(L.pending(s)!==0)L.step(s);return s})()",
    "act": "rig({turn:0,dealer:3,wall:60,hands:{0:'m123 m56 p234 p77 s578'},drawn:'z4',rest:1})",
    "claim": "rig({phase:'claim',turn:3,dealer:2,pool:[['m5',3]],hands:{0:'m34 m55 m67 p234 s567 z1',%s},rest:1})" % QUIET,
    "win": "rig({phase:'claim',turn:3,dealer:2,pool:[['m5',3]],hands:{0:'m3455 p123456 s789',%s},rest:1})" % QUIET,
    "late": "rig({turn:0,dealer:1,wall:3,melds:{0:'pong z5,chow s3',1:'kong p2,pong z2,chow m2',2:'closed p9,pong s9',3:'chow s1,chow p4,pong z6'},fl:{0:'f15',1:'f26',2:'f37',3:'f48'},hands:{0:'m345 p5 p678'},drawn:'m9'})",
    "ready": "rig({phase:'claim',turn:1,dealer:0,wall:30,pool:[['z4',1]],hands:{0:'m123456 m78 p234 s55'},rest:3})",
    "most": "rig({phase:'claim',turn:3,dealer:2,pool:[['m5',3]],hands:{0:'m3455567 p234 s567',%s},rest:1})" % QUIET,
}
ASKED = ("claim", "win", "most")
READY = "GAMES.mahjong.lib.pending(GAMES.mahjong.k.s)===0||GAMES.mahjong.k.s.over"


def pick_and_tap(p):
    """Do what the hint says, with real taps."""
    p.tap('[data-g="hint"]')
    mark = p.js("GAMES.mahjong.k.s.mark")
    p.tap(f'.claims [data-i="{mark}"]' if mark else '[data-g="out"]')


def part_ui():
    print("closed and opened again at every phase")
    # Loading can take longer than a computer's pause, so waits of half a second and more are held back in this part.
    p = page(init="const wait=setTimeout;window.setTimeout=(f,ms,...a)=>wait(f,ms>=500?ms*100:ms,...a);")
    phases = {
        "bu": "L.deal(null,rng(3))",
        "draw": "rig({phase:'draw',turn:2})",
        "replace": "rig({phase:'replace',how:'flower',turn:3})",
        "act, a computer's": "rig({turn:1})",
        "act after 碰, a computer's": "rig({turn:1,how:'claim',melds:{1:'pong m2'},hands:{1:'m13 p2468 s2468 z2'}})",
        "act, hers": STATES["act"],
        "claim, not yet answered": STATES["claim"],
        "claim, partly answered": "(()=>{const s=%s;s.ans[1]='pass';return s})()" % STATES["claim"],
        "rob": "rig({phase:'rob',turn:1,how:'',melds:{1:'pong m5'},rob:{t:'m5',closed:false},hands:{0:'m46 p123 p789 s123 z44'}})",
        "fwin": "rig({phase:'fwin',ret:'replace',how:'flower',turn:0,fl:{0:'f1234567'}})",
        "over": "(()=>{const s=L.deal(null,rng(8));while(!s.over)L.step(s,true);return s})()",
    }
    for name, state in phases.items():
        p.run("const s=%s;s.msg='測試。';window.was=JSON.stringify(s);%s" % (state, PUT % "s"))
        before = p.js("JSON.parse(was)")
        p.reload()
        p.run("stopTimers()")
        same = p.js("GAMES.mahjong.k.s") == before
        p.run(HELP + "pace=0;stopTimers();refresh()")
        try:
            p.wait_for(READY, 20)
            on = True
        except TimeoutError:
            on = False
        check(same and on and not p.errors(), f"{name}: the same position, and the hand goes on", (same, on, p.errors()))
    print("undo")
    p.run("Math.random=rng(6);pace=0;stopTimers();GAMES.mahjong.k.restart();refresh()")
    seen = []
    snap = "(()=>{const s=clone(GAMES.mahjong.k.s);s.up=-1;s.tip='';s.mark='';s.started=true;return JSON.stringify(s)})()"
    for _ in range(12):
        p.wait_for(READY)
        if p.js("GAMES.mahjong.k.s.over"):
            break
        seen.append(p.js(snap))
        pick_and_tap(p)
    p.wait_for(READY)
    good = True
    for want in reversed(seen):
        p.tap('[data-g="undo"]')
        good = good and p.js(snap) == want
    check(good and len(seen) > 5, f"退一步 goes back through all {len(seen)} decisions, each exactly as it was")
    check(p.js("GAMES.mahjong.k.past.length") == 0 and p.js("""$('[data-g="undo"]').getAttribute('aria-disabled')""") == "true", "and is then shown as not possible")
    print("taps")
    p.run("pace=1;" + PUT % STATES["act"])
    n = p.js("GAMES.mahjong.k.s.pool.length")
    tile, last = '[data-g="t"][data-i="%d"]', "GAMES.mahjong.k.s.pool.slice(-1)[0]"
    p.tap(tile % 3)
    check(p.js("GAMES.mahjong.k.s.pool.length") == n and p.js("$('.ht[data-i=\"3\"]').getAttribute('aria-pressed')") == "true", "one tap only raises a tile")
    p.tap(tile % 5)
    check(p.js("$('.hand').querySelectorAll('[aria-pressed=true]').length") == 1 and p.js("GAMES.mahjong.k.s.up") == 5, "a tap on another tile moves the choice")
    p.tap(tile % 5)
    check(p.js(last) == ["p2", 0], "a second tap on it discards it", p.js(last))
    p.tap(tile % 2)
    check("請等一等" in p.text(".pmsg") and p.js("timers.size") == 1, "a tap while the others play is answered in words, with one timer waiting", (p.text(".pmsg"), p.js("timers.size")))
    p.run(PUT % STATES["act"])
    p.tap('[data-g="hint"]')
    check(p.js("GAMES.mahjong.k.s.up") == 13 and "可打北風" in p.text(".pmsg"), "提示 raises a tile and says why: " + p.text(".pmsg"))
    p.tap('[data-g="out"]')
    check(p.js(last) == ["z4", 0], "打出 discards the raised tile")
    p.run(PUT % STATES["ready"])
    p.tap('[data-g="waits"]')
    check(p.js("[...document.querySelectorAll('.waits .wt')].map(x=>x.getAttribute('aria-label'))") == ["三萬", "六萬", "九萬"], "叫糊 shows the tiles that win", p.text(".waits"))
    p.run(PUT % STATES["claim"] + ALONE)
    acts = p.js("[...document.querySelectorAll('.claims button')].map(x=>x.dataset.i)")
    check(acts == ["pong", "chow:m3", "chow:m4", "chow:m5", "pass"], "碰, each 上 and 過 have a button of their own", acts)
    p.tap('[data-i="chow:m4"]')
    check(p.js("GAMES.mahjong.k.s.ans[0]") == "chow:m4", "a tap on one of them takes that row")
    p.run(PUT % STATES["win"] + ALONE)
    p.tap('[data-i="pass"]')
    check("過水" in p.text(".pmsg") and "五萬" in p.text(".pmsg"), "passing a win: 過水 is explained in the message line: " + p.text(".pmsg"))
    print("help, least hand, new game")
    p.run(PUT % STATES["act"])
    p.tap('[data-g="_help"]')
    p.tap('[data-g="min"][data-i="3"]')
    p.tap('.phelp [data-g="_close"]')
    check(p.js("GAMES.mahjong.k.s.min") == 3, "三番起糊 is chosen in the help page and holds at once")
    p.tap(tile % 0)
    p.tap(tile % 0)
    kept = p.js("JSON.stringify(GAMES.mahjong.k.s.pool)")
    p.tap('[data-g="new"]')
    check(p.js("[GAMES.mahjong.k.s.min,GAMES.mahjong.k.s.n]") == [3, 0], "a new hand keeps the setting")
    p.tap('[data-g="old"]')
    check(p.js("JSON.stringify(GAMES.mahjong.k.s.pool)") == kept, "返回上一局 gives the hand back")
    p.run("stopTimers()")
    print("damaged saves, refused storage")
    p.run("""window.damage=[['tile doubled',s=>{s.wall[0]=s.wall.find(t=>t!==s.wall[0])}],['tile lost',s=>{s.wall.pop()}],['script in the message',s=>{s.msg='<img src=x onerror=alert(1)>'}],['script in the note',s=>{s.tip='<b>'}],['unknown tile',s=>{s.hands[0][0]='q9'}],['turn out of range',s=>{s.turn=7}],
      ['no hands',s=>{delete s.hands}],['phase unknown',s=>{s.phase='x'}],['a tile moved to another hand',s=>{s.hands[1].push(s.hands[2].pop())}],['won without a winning hand',s=>{s.phase='over';s.over=true;s.res={w:0,from:-1}}],['prototype name as a tile',s=>{s.wall[3]='toString'}],
      ['rob without a tile',s=>{s.phase='rob'}],['claim without a discard',s=>{s.phase='claim'}],['mark with markup',s=>{s.mark='"><b>'}],['drawn missing',s=>{s.wall.push(s.drawn);s.drawn=null}],['null',()=>null]]""")
    bad = p.run("const g=%s;if(L.valid(g)!==true)return ['the sound one is refused'];return damage.filter(([n,f])=>{const s=clone(g),x=f(s)===null?null:s;try{return L.valid(x)===true}catch(e){return false}}).map(x=>x[0])" % STATES["act"])
    check(bad == [], "16 kinds of damage are all refused, the sound state is not", bad)
    p.run("""localStorage.setItem('mryy.g.mahjong','{"v":1,"s":{"over":false,"wall":[]},"past":7}')""")
    p.reload()
    check(p.js("GAMES.mahjong.k.s.hands.length") == 4 and p.js("!!localStorage.getItem('mryy.bad.mahjong')") and not p.errors(), "a damaged save is put aside and a new hand begins", p.errors())
    q = page(init="Storage.prototype.setItem=()=>{throw new Error('full')};Storage.prototype.getItem=()=>{throw new Error('no')};")
    q.run("pace=0;stopTimers();refresh()")
    q.wait_for(READY)
    pick_and_tap(q)
    q.wait_for(READY)
    check(not q.errors() and q.js("GAMES.mahjong.k.past.length") == 1, "with storage refused the hand is still played", q.errors())


def part_review():
    """Faults found by the review of 24 December 2026, each with the steps that showed it."""
    p = page()
    ONE = "rig({phase:'claim',turn:1,dealer:3,pool:[['m5',1]],hands:{0:'m46 p222 s345 s678 z33',2:'p13579 s1379 z4455',3:'p13468 s1259 z1122'},fl:{0:'f1'},rest:1})"
    print("a win passed, the least hand raised, then 退一步")
    p.run(PUT % ONE + ALONE + "stopTimers()")
    offered = p.js("[...document.querySelectorAll('.claims button')].map(x=>x.dataset.i)")
    p.tap('.claims [data-i="pass"]')
    p.tap('[data-g="_help"]')
    p.tap('[data-g="min"][data-i="3"]')
    p.tap('.phelp [data-g="_close"]')
    p.tap('[data-g="undo"]')
    state = p.js("[GAMES.mahjong.k.s.min,GAMES.mahjong.k.s.phase,timers.size,!!$('.claims'),GAMES.mahjong.lib.valid(GAMES.mahjong.k.s)]")
    check(offered == ["win", "pass"] and state == [3, "claim", 1, False, True], "no answer is asked for, and the hand goes on by itself", (offered, state))
    p.run("pace=0;refresh()")
    p.wait_for(READY)
    check(p.js("GAMES.mahjong.k.s.over||GAMES.mahjong.lib.live(GAMES.mahjong.k.s).length>0||GAMES.mahjong.k.s.phase==='act'") and not p.errors(), "it comes to a real decision again", p.errors())
    p.run("pace=1;" + PUT % ONE + ALONE + "stopTimers()")
    p.tap('[data-g="new"]'); p.tap('[data-g="_help"]'); p.tap('[data-g="min"][data-i="3"]'); p.tap('.phelp [data-g="_close"]')
    p.run("GAMES.mahjong.k.s.started||(GAMES.mahjong.k.old=GAMES.mahjong.k.old||{s:%s,past:[]});GAMES.mahjong.k.old.s.min=3;stopTimers();refresh()" % ONE)
    p.tap('[data-g="old"]')
    check(p.js("[timers.size,!!$('.claims')]") == [1, False], "the same after 返回上一局", p.js("[timers.size,!!$('.claims')]"))
    p.run(PUT % ONE + ALONE + "stopTimers();gameTap('_help',{});gameTap('min',{i:'3'});gameTap('_close',{})")
    check(p.js("[timers.size,!!$('.claims')]") == [1, False], "the same when the least hand is raised while she is asked", p.js("[timers.size,!!$('.claims')]"))
    p.run("stopTimers()")

    print("saves that look right but are not")
    late = STATES["late"]
    got = p.run(f"const s={late},n=L.holding(s,0).length;return [n,[n-1,n,13].map(u=>L.valid({{...s,up:u}})),L.valid({{...{STATES['act']},up:13}}),L.valid({{...{STATES['claim']},up:2}})]")
    check(got == [8, [True, False, False], True, False], "a raised tile must be one that is there, on her own turn", got)
    got = p.run(f"const s={STATES['claim']};return ['win','kong','pong','chow:m3','pass'].map(a=>{{const t=clone(s);t.ans[1]=a;return L.valid(t)}})")
    check(got == [False, False, False, False, True], "a saved answer must be one that seat may give", got)
    low = "(()=>{const s=%s;L.answer(s);L.apply(s,0,'win');L.settle(s);return s})()" % ONE
    got = p.run(f"const s={low};return [s.over,L.valid(s),L.valid({{...s,min:3}}),L.valid({{...s,res:{{...s.res,min:3}}}}),L.valid({{...s,res:{{w:0,from:1,cut:false}}}})]")
    check(got == [True, True, True, False, False], "a win under the least hand of its time is refused; a real one stays won when the least hand is raised later", got)
    p.run(PUT % low + "gameTap('_help',{});gameTap('min',{i:'3'})")
    p.reload()
    p.run(HELP)
    check(p.js("[GAMES.mahjong.k.s.over,GAMES.mahjong.k.s.min]") == [True, 3] and p.text(".done h2") == "你食糊了", "also through a real reload")

    print("叫糊 is said only of what can really win")
    poor = "rig({min:%d,turn:0,dealer:3,wall:50,hands:{0:'m46 p222 s345 s678 z11'},drawn:'z4',fl:{0:'f1'},rest:1})"
    for least, said in ((3, False), (0, True)):
        p.run(PUT % (poor % least))
        p.tap('[data-g="t"][data-i="13"]')
        a = p.text(".pmsg")
        p.tap('[data-g="hint"]')
        b = p.text(".pmsg")
        p.tap('[data-g="t"][data-i="13"]') if p.js("GAMES.mahjong.k.s.up") == 13 else p.run("GAMES.mahjong.act('t',{i:'13'});GAMES.mahjong.act('t',{i:'13'})")
        c = p.text(".pmsg")
        button = p.js("!!$('.ready')")
        check([("叫糊" in a), ("叫糊" in c), button] == [said] * 3 and (said or "叫糊" not in b), f"least hand {least}: {'said' if said else 'not said'} on raising, by the hint, after the discard, on the button", (a, b, c, button))
        p.run("stopTimers()")
    p.run(PUT % STATES["win"] + ALONE + "stopTimers()")
    p.tap('.claims [data-i="pass"]')
    p.run("stopTimers();GAMES.mahjong.k.s.show=true;GAMES.mahjong.draw()")
    got = p.js("[...document.querySelectorAll('.wt')].map(x=>x.getAttribute('aria-label'))")
    check(got == ["二萬", "五萬，只限自摸"], "after 過水 that tile is shown as 自摸 only", got)

    print("the same deal")
    got = p.run("""const r=rng(12),bad=[];let n=0;for(let g=0;g<12;g++){const s=L.deal(null,r),past=[clone(s)];while(!s.over){L.step(s,true);past.push(clone(s))}
      const other=L.deal(null,r);Object.assign(other,{dealer:s.dealer,first:s.first,round:s.round});const later=clone(other);while(!later.over)L.step(later,true);
      for(let i=0;i<past.length;i+=5)for(let j=i;j<past.length;j+=7){n++;if(GAMES.mahjong.same(past[i],past[j])!==true)bad.push(['own',g,i,j])}
      for(const x of past.slice(0,-1)){if(GAMES.mahjong.same(x,later)||(x.wall.length&&GAMES.mahjong.same(other,x)))bad.push(['other',g,x.n])}}return [bad,n]""", timeout=300)
    check(got[0] == [] and got[1] > 500, f"positions of one deal belong together, those of another do not ({got[1]} pairs)", got[0][:4])

    print("raised tile and hint after a reload; turning the phone")
    p.run(PUT % STATES["act"])
    p.tap('[data-g="hint"]')
    before = [p.text(".pmsg"), p.js("GAMES.mahjong.k.s.up")]
    p.reload()
    check([p.text(".pmsg"), p.js("GAMES.mahjong.k.s.up")] == before and p.js("$('.ht.sel').getAttribute('aria-pressed')") == "true", f"both are still there: {before[0]}")
    p.run(HELP + PUT % "rig({turn:2})" + "refresh()")
    for _ in range(3):
        p.run("dispatchEvent(new Event('resize'))")
        p.wait(170)
    check(p.js("[timers.size,GAMES.mahjong.k.s.turn]") == [1, 2], "three resizes in a computer's turn: one timer, the same seat", p.js("[timers.size,GAMES.mahjong.k.s.turn]"))
    n = p.js("GAMES.mahjong.k.s.n")
    try:
        p.wait_for("GAMES.mahjong.k.s.n>%d||GAMES.mahjong.k.s.over" % n, 60)
    except TimeoutError:
        print("   ", p.errors(), p.text(".pmsg, .done"), p.js("[timers.size,pace,broken,GAMES.mahjong.k.s.phase,GAMES.mahjong.k.s.turn,GAMES.mahjong.k.s.how]"))
    check(p.js("GAMES.mahjong.k.s.over||(GAMES.mahjong.k.s.n===%d&&GAMES.mahjong.k.s.pool.slice(-1)[0][1]===2)" % (n + 1)) and not p.errors(), "and that seat makes one move")


ENDS = {
    "won": "(()=>{const s=rig({turn:0,dealer:0,wall:20,hands:{0:'m123456 m99 z55'},melds:{0:'pong z6'},fl:{0:'f1'},rest:1,drawn:'z5'});L.apply(s,0,'win');return s})()",
    "lost": "(()=>{const s=rig({phase:'claim',turn:0,dealer:3,pool:[['m5',0]],hands:{1:'m1378 p2468 s2468 z2',2:'m46 p123 p789 s123 z44'},rest:1});L.answer(s);L.settle(s);return s})()",
    "drawn": "(()=>{const s=rig({phase:'draw',turn:1,wall:0});L.step(s);return s})()",
    "flowers": "(()=>{const s=rig({phase:'fwin',ret:'replace',how:'flower',turn:0,fl:{0:'f1234567'}});L.apply(s,0,'win');return s})()",
}


def part_taps():
    p = page()
    p.run("Math.random=rng(20);pace=0;stopTimers();GAMES.mahjong.k.restart();refresh()")
    for _ in range(3):
        taps = 0
        while taps < 80:
            p.wait_for(READY)
            if p.js("GAMES.mahjong.k.s.over"):
                break
            pick_and_tap(p)
            taps += 1
        over, w = p.js("[GAMES.mahjong.k.s.over,GAMES.mahjong.k.s.res&&GAMES.mahjong.k.s.res.w]")
        seal = p.js("!!$('.seal')")
        check(over and seal == (w == 0) and p.js("tilesOk(GAMES.mahjong.k.s)") and not p.errors(), f"a whole hand by taps ({taps} decisions): {p.text('.done h2')}", (over, w, seal, p.errors()))
        p.tap('[data-g="new"]')
    for name, state in ENDS.items():
        p.run(PUT % state)
        check(p.js("L.valid(GAMES.mahjong.k.s)") and p.js("!!$('.seal')") == (name in ("won", "flowers")) and not p.errors(), f"the end, {name}: {p.text('.done h2')}", p.errors())


LAYOUT = r"""
const out=[],box=e=>e.getBoundingClientRect(),b=$('.pboard'),B=box(b),W=innerWidth,H=innerHeight;
if(document.documentElement.scrollWidth>W||b.scrollWidth>b.clientWidth)out.push('sideways scroll');
const bar=box($('.pbars'));if(bar.bottom>H+.5||bar.top<0)out.push('bottom row off the screen');
document.querySelectorAll('.pbars button,.ptop button').forEach(e=>{const r=box(e);if(e.scrollWidth>e.clientWidth+1||r.right>W||r.left<0)out.push('button text cut: '+e.innerText);if(r.height<43.5)out.push('button under 44px: '+e.innerText)});
document.querySelectorAll('.claims button,.ready').forEach(e=>{const r=box(e),n=e.innerText;if(e.scrollWidth>e.clientWidth+1||r.right>W||r.left<0)out.push('claim cut: '+n);if(r.height<43.5||r.width<Math.min(43.5,box($('.ht')).width-1))out.push('claim under 44px: '+n);if((r.top<B.top-1||r.bottom>B.bottom+1)&&!$('.mine.tall'))out.push('claim out of view: '+n)});
const top=(e,r)=>{const h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return h&&(h===e||e.contains(h))};
document.querySelectorAll('.ht').forEach((e,i)=>{const r=box(e);if($('.mine.tall'))return;if(!top(e,r)||r.bottom>B.bottom+1||r.left<0||r.right>W)out.push('hand tile '+i+' hidden')});
const n=$('.last');if(n&&NEWEST){const r=box(n);const m=box($('.mine')).top;if(!top(n,r)||r.right>W||r.top<B.top||r.bottom>m||r.bottom>box($('.mid')).bottom+1)out.push('newest tile not whole '+[r.top,r.bottom,r.right,B.top,m,box($('.mid')).bottom,top(n,r)].map(x=>+(+x).toFixed(1)))}
if(ROOMY){const i=box($('.info'));if(i.top<B.top-1||b.scrollHeight>b.clientHeight+1)out.push('the board scrolls by '+(b.scrollHeight-b.clientHeight))}
document.querySelectorAll('.who,.held,.fl,.info span,.newest span').forEach(e=>{const r=box(e);if(r.right>W-2||r.left<0)out.push('text off the side: '+e.innerText)});
const inf=[...document.querySelectorAll('.info span')].map(box);for(let i=1;i<inf.length;i++)if(inf[i].left<inf[i-1].right)out.push('info overlaps');
if($('.mine.tall')&&(H>=500||document.documentElement.className===''))out.push('claims and hand higher than the board');
document.querySelectorAll('.ht').forEach((e,i)=>{if(box(e).width<43.9)out.push('hand tile under 44px: '+box(e).width.toFixed(1))});
return [out,+box($('.ht')).width.toFixed(1),Math.round(B.height),Math.round(box($('.pool')).height)]"""


def layout(screens):
    # known limit: at 320x480 in the largest text the newest discard can be partly under the hand; the message names it
    for w, h in screens:
        p = page(w, h)
        for size in range(3):
            p.run(f"stopTimers();store.set('size',{size});setSize()")
            for name, state in STATES.items():
                says = "上家打出五萬。" if name in ASKED else "上家打出三筒。你摸到九萬。"  # the game adds what she may do
                p.run(PUT % state + (ALONE if name in ASKED else "") + f"const s=GAMES.mahjong.k.s;s.msg='{says}';s.show=true;GAMES.mahjong.draw();stopTimers()")
                p.wait(30)
                roomy = h >= 660 and (name in ("start", "act", "win") or size == 0 and name == "ready" or h == 780 and size == 0) and not (h == 660 and size and name in ASKED)
                bad, tile, room, pool = p.run(LAYOUT.replace("ROOMY", str(roomy).lower()).replace("NEWEST", str((h >= 660 or name not in ASKED) and not (h == 480 and size == 2)).lower()))
                check(bad == [], f"{w}x{h} size {size} {name} (tile {tile}px, board {room}px, pool {pool}px)", bad)
            p.run(PUT % STATES["act"] + "gameTap('_help',{})")
            check(p.js("document.documentElement.scrollWidth<=innerWidth&&$('.phelp').scrollWidth<=$('.phelp').clientWidth"), f"{w}x{h} size {size} help page")
            p.run("gameTap('_close',{});" + PUT % "(()=>{const s=rig({turn:0,dealer:0,wall:20,melds:{0:'closed p2,kong z6,added z2'},hands:{0:'m99 z11'},fl:{0:'f15'},drawn:'z1'});L.apply(s,0,'win');return s})()")
            check(p.js("document.documentElement.scrollWidth<=innerWidth&&$('.pboard').scrollWidth<=$('.pboard').clientWidth"), f"{w}x{h} size {size} end page")
        check(not p.errors(), f"{w}x{h}: no errors", p.errors())
        p.close()


def part_layout1():
    layout([(390, 660), (375, 550)])


def part_layout2():
    layout([(320, 480), (390, 780)])


def run_part(name):
    done = subprocess.run([sys.executable, str(HERE), "--part", name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1800)
    print(f"== {name}\n{done.stdout}", end="", flush=True)
    return done.returncode


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--part", choices=PARTS)
    part = args.parse_args().part
    if "PAGE" not in os.environ:
        os.environ["PAGE"] = str(SHOTS / "mahjong.html")
        subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--games", "mahjong", "--out", "shots/mahjong.html"], check=True, timeout=600)
    if part:
        globals()[f"part_{part}"]()
        return 1 if failed else 0
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
        codes = list(pool.map(run_part, PARTS))
    broken = [n for n, c in zip(PARTS, codes) if c]
    print(f"FAILED: {', '.join(broken)}" if broken else "PASSED")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
