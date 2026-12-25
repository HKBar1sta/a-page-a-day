"""All checks of the built index.html, in the system's WebKit. Run tools/build.py first.

    python3 tools/test.py            everything: the page's own parts and every game's tests, side by side
    python3 tools/test.py layout     one part (content, layout, play, saved, shared, colour) one game (stack, bigtwo ...) motion or contacts
Ends with ALL PASSED, or FAILED and a list.
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
fails = []
rd = lambda p: (ROOT / p).read_text(encoding="utf-8")
def check(ok, what):
    if not ok:
        fails.append(what)
BUILT = rd("index.html")
GAMES = ["stack", "mahjong", "bigtwo", "chess", "tiengow"]  # all five must be in the page
SER = "window.SER=SERIALS.map(s=>({id:s.id,n:s.eps.length}))"
size = lambda s: f'localStorage.setItem("mryy.size","{s}");'


def content():
    from browser import Page, URL
    import opencc
    text = rd("src/content.js") + rd("src/app.js") + rd("src/index.src.html") + rd("src/contacts.js") + "".join(rd(f"src/games/{g}.js") for g in GAMES)
    han = sorted(set(re.findall(r"[\u4e00-\u9fff]", text)))
    s2t = opencc.OpenCC("s2t"); fine = set("丑台吃后床游秘里着羣麪裏糭系余干松鑒局几布咸谷面准范雇采郁岳征制胡須借回向志炮升庄御朴累千秋丰沖出曲板折周卷卜仆只於夸了表致扎合杆托注念伙占舍才云同家别唇污厘么凶划岩峰恒斗涌灶群")
    odd = [c for c in han if s2t.convert(c) != c and c not in fine]
    check(not odd, f"possible simplified characters: {odd}")
    p = Page(); p.goto(URL)
    r = p.run('''const bad=[];
      for(const[n,B]of[["idioms",IDIOMS],["sayings",SAYINGS],["poems",POEMS]]){
        if(B.length%5)bad.push(n+" not in fives: "+B.length);if(new Set(B.map(x=>x[0])).size!==B.length)bad.push(n+" repeats an entry");
        B.forEach(([w,b,x,e,by])=>{const a=w[b],s=new Set([...x]);if(!a||a==="，"||s.size!==3||[...x].length!==3||s.has(a)||!e||(n==="poems"&&!by))bad.push(n+": "+w)})}
      if(TRIVIA.length%5)bad.push("trivia not in fives");
      TRIVIA.forEach(t=>{if(t.length!==5||t[2].length!==3||new Set([t[1],...t[2]]).size!==4||!t[3])bad.push("trivia form: "+t[0]);if(t[0].includes(t[1]))bad.push("answer in the question: "+t[0])});
      if(new Set(TRIVIA.map(t=>t[0])).size!==TRIVIA.length)bad.push("a trivia question repeats");
      for(let i=0;i<TRIVIA.length;i+=5){const g=TRIVIA.slice(i,i+5);g.forEach(a=>g.forEach(b=>{if(a!==b&&a[1].length>1&&(b[0]+b[1]+b[3]).includes(a[1]))bad.push("one question gives another away: "+a[0]+" / "+b[0])}))}
      const ids=TALES.map(t=>t.id).concat(SERIALS.map(s=>s.id));if(new Set(ids).size!==ids.length)bad.push("two stories share an id");
      if(ids.some(i=>/^\\d/.test(i||"x")))bad.push("a story id starts with a digit");
      SERIALS.forEach(s=>s.eps.forEach((e,i)=>{const last=i===s.eps.length-1;if(!e.t||!e.p.length||(!last&&!(e.q&&e.o.length===2&&(e.a===0||e.a===1)))||(last&&e.q))bad.push(s.title+" "+(i+1))}));
      TALES.forEach(t=>{if(!t.t||!t.s||!t.p.length)bad.push("tale "+t.id)});if(TERM_NOTE.length!==24)bad.push("term notes");
      return [bad,[IDIOMS,SAYINGS,POEMS,TRIVIA,TALES,SERIALS].map(x=>x.length),TRIVIA.map(t=>t[0])]''')
    fails.extend(r[0]); print("idioms, sayings, poems, trivia, tales, serials:", r[1])
    sources = rd("docs/trivia-sources.md")
    missing = [q for q in r[2] if q not in sources]
    check(not missing, f"trivia without a source entry: {len(missing)} {missing[:3]}")
    check(not re.search(r"<script[^>]+src=|<link[^>]+href=\"http|@import|url\(http|<meta[^>]+apple-mobile-web-app-capable|<link[^>]+manifest", BUILT), "an outside file, or a tag that would move saved progress")
    p.close()
    for d, want in (("2026-12-23T04:00:00Z", "農曆丙午"), ("2026-12-22T17:00:00Z", "二十三日"), ("2027-02-05T17:00:00Z", "農曆丁未"), ("2027-04-05T02:00:00Z", "清明"), ("2028-06-25T02:00:00Z", "閏五月"), ("2040-12-31T02:00:00Z", "農曆"), ("2041-06-01T02:00:00Z", "二〇四一年")):
        q = Page(clock=d); q.goto(URL); t = re.sub(r"\s+", " ", q.text(".date") + " | " + q.text(".today")); print(d, t)
        check(want in t, f"calendar {d}: {want} not in {t}"); fails.extend(q.errors()); q.close()


PAGES = ["#/", "#/story", "#/story/2", "#/story/8", "#/story/snake", "#/idiom", "#/idiom/say", "#/idiom/poem", "#/old", "#/game", "#/mj", "#/mj/hide", "#/call", "#/call/set", "#/call/set/new", "#/call/set/copy", "#/call/set/paste"]
OVER = '''(()=>{const W=innerWidth,r=[];document.querySelectorAll("#app h1,#app h2,#app b,#app p,#app a,#app button,#app i,#app span,#app summary,#app .n,nav a").forEach(e=>{
  const x=e.getBoundingClientRect();if(!x.width||e.closest("svg")||e.classList.contains("v"))return;if(x.right>W+1||x.left<-1||e.scrollWidth>e.clientWidth+2&&!["inline","contents"].includes(getComputedStyle(e).display))r.push((e.className||e.tagName)+":"+e.textContent.slice(0,10))});
  if(document.documentElement.scrollWidth>W+1)r.push("page wider than the screen");return r})()'''
SMALL = '''(()=>[...document.querySelectorAll("#app a,#app button,#app summary,nav a")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.height<44||r.width<44)}).map(e=>(e.className||e.tagName)+":"+e.textContent.slice(0,8)+" "+Math.round(e.getBoundingClientRect().width)+"x"+Math.round(e.getBoundingClientRect().height)))()'''
HIT = '''(()=>{const R=s=>{const e=document.querySelector(s);return e&&e.getBoundingClientRect()},hit=(a,b)=>!(a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top),r=[];
  for(const b of [".b0",".b1"]){const h=R(b+" h2"),i=R(b+" .in"),k=R(b);if(!h)continue;if(hit(h,i))r.push(b+" title over text");if(h.bottom>k.bottom)r.push(b+" title too long")}
  if(R(".hero h1").bottom>R(".hero").bottom)r.push("hero title");return r})()'''


def layout(widths=(320, 360, 390, 430)):
    from browser import Page, URL
    first = [f"#/story/{i}/{n}" for i, n in re.findall(r'id: "([a-z0-9]+)",\n  title: "[^"]+",\n  intro[^\0]*?()', rd("src/content.js"))] and []
    for w in widths:
        for s in (0, 1, 2):
            q = Page(w, 660, init=size(s)); q.goto(URL)
            more = q.js("SERIALS.slice(1).flatMap(s=>['#/story/'+s.id+'/1','#/story/'+s.id+'/'+s.eps.length]).concat(['#/story/'+TALES[TALES.length-1].id])")
            for h in PAGES + first + more:
                q.goto(URL + h)
                if h == "#/story": q.run("document.querySelectorAll('details').forEach(d=>d.open=true)")
                o = q.js(OVER); check(not o, f"overflow width={w} size={s} {h}: {o[:4]}")
                o = q.js(SMALL); check(not o, f"small target width={w} size={s} {h}: {o[:4]}")
                if h == "#/": o = q.js(HIT); check(not o, f"home overlap width={w} size={s}: {o}")
            # every episode's title must fit the home page's band
            q.goto(URL)
            o = q.js("(()=>{const bad=[];SERIALS.forEach((x,j)=>{SERIALS.slice(0,j).forEach(y=>store.set(sKey(y,'done'),y.eps.map((e,i)=>i)));x.eps.forEach((e,n)=>{store.set(sKey(x,'done'),x.eps.slice(0,n).map((e,i)=>i));home();const h=%s;if(!document.querySelector('.b1').textContent.includes(e.t))h.push('not shown');if(h.length)bad.push(x.title+' '+(n+1)+': '+h)})});return bad})()" % HIT)
            check(not o, f"episode titles on the home page, width={w} size={s}: {o[:4]}")
            fails.extend(f"{e} (width {w}, size {s})" for e in q.errors()); q.close()


def play():
    from browser import Page, URL
    p = Page(390, 660); p.goto(URL)
    low = {}
    for h, b, var in (("#/idiom", "i", "Q"), ("#/idiom/say", "s", "Q"), ("#/idiom/poem", "p", "Q"), ("#/old", "t", "T")):
        p.goto(URL + h); n = p.js(f"BANKS.{b}.length"); seen = []
        for r in range(n // 5):
            for i in range(5):
                seen.append(p.js(f"{var}.key"))
                if b == "t":
                    k = p.js("T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1])"); right, wrong, nxt, box = f'[data-act=tans][data-i="{k}"]', f'[data-act=tans][data-i="{(k + 1) % 4}"]', "[data-act=tnext]", ".pick4"
                else:
                    a, x = p.js("(()=>{const w=BANKS[Q.kind].find(x=>x[0]===Q.key),a=w[0][w[1]];return[a,Q.opts.find(c=>c!==a)]})()"); right, wrong, nxt, box = f'[data-c="{a}"]', f'[data-c="{x}"]', "[data-act=nextq]", ".opts"
                low[h] = max(low.get(h, -999), p.js(f'Math.round(document.querySelector("{box}").getBoundingClientRect().bottom+scrollY-document.querySelector("nav").getBoundingClientRect().top)'))
                if r < 3: p.tap(wrong); check("再選" in p.text(".step" if b == "t" else ".ask"), h + ": no word after a wrong answer")
                p.tap(right)
                if r == 0: check("答對了" in p.text(".why"), h + ": no answer shown")
                p.tap(nxt)
            check("全部完成" in p.text(), h + ": the end of a set is missing")
            if r == n // 5 - 1: check(("由頭再來" in p.text()), h + ": the end of the bank is not said")
            p.tap(".done button")
        check(len(seen) == n and len(set(seen)) == n, f"{h}: {len(set(seen))} different of {n} before any came back")
        print(h, n, "items, none came back early | lowest answer against the menu (negative = in view):", low[h])
    # a set in progress survives a reload
    p.goto(URL + "#/old"); k = p.js("T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1])"); p.tap(f'[data-act=tans][data-i="{k}"]'); p.tap("[data-act=tnext]"); now = p.js("T.key"); p.reload()
    check(p.js("T.key") == now and "第二題" in p.text(".step"), "a reload lost the place in a set")
    # answered, then reloaded while the explanation is on the screen: it is still answered
    for h, v, sel in (("#/old", "T", "[data-act=tnext]"), ("#/idiom", "Q", "[data-act=nextq]")):
        p.goto(URL + h)
        if p.js("!document.querySelector('.quiz')"): p.tap(".done button")
        right = p.js("T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1])") if v == "T" else p.js("Q.opts.indexOf((w=>w[0][w[1]])(BANKS[Q.kind].find(x=>x[0]===Q.key)))")
        p.tap(f".quiz button:nth-of-type({right + 1})"); was = p.js(v + ".key"); p.reload()
        check(p.js(v + ".key") == was and "答對了" in p.text(".why"), h + ": the answer was lost by a reload"); p.tap(sel); check(p.js(v + ".key") != was, h + ": cannot go on after a reload")
    # fewer than five left: those come first, then the bank starts again
    left = p.js("(()=>{const a=TRIVIA.map(x=>x[0]);store.set('seen.t',a.slice(3));const s=newSet('t');return[s.keys.slice(0,3).sort().join()===a.slice(0,3).sort().join(),new Set(s.keys).size]})()"); check(left == [True, 5], f"the last few of a bank: {left}")
    # those three answered: only then does the bank start again, and a second tab cannot skip a question
    n = p.js("(()=>{const o=[];for(let i=0;i<3;i++){const k=curSet('t').keys[i];step('t','another');answered('t',k);step('t',k);o.push(curSet('t').at,doneList('seen.t').length)}return o})()"); check(n == [1, 183, 2, 184, 3, 0] or n[0::2] == [1, 2, 3] and n[5] == 0 and n[3] > 0, f"the end of a bank: {n}")
    p.run("localStorage.setItem('mryy.now.t',JSON.stringify({keys:Array(5).fill(TRIVIA[0][0]),at:0}))"); check(p.js("new Set(curSet('t').keys).size") == 5, "a set of the same question five times was accepted"); p.run("localStorage.removeItem('mryy.seen.t');localStorage.removeItem('mryy.now.t')")
    for h, n in (("#/mj", 20), ("#/mj/hide", 12)):
        p.goto(URL + h); p.reload(); T = p.js("M.t"); check(len(T) == n, h + " tiles")
        x = next(i for i in range(1, n) if T[i] != T[0]); p.tap('[data-i="0"]'); p.tap(f'[data-i="{x}"]'); check("不" in p.text(".msg"), h + " mismatch"); p.wait(2000)
        for t in dict.fromkeys(T):
            for i, k in enumerate(T):
                if k == t: p.tap(f'[data-i="{i}"]')
            p.wait(750)
        check("全部配對完成" in p.text(), h + " win"); check(p.js("document.querySelector('nav [aria-current]').dataset.k") == "game", h + " menu"); print(h, "won")
    # the stories, one after another, by tapping only
    p.goto(URL + "#/story/1"); p.tap('[data-act=guess][data-i="0"]'); p.tap(".guess a"); p.wait(100); check("上一集你猜" in p.text(), "the guess is not recalled")
    for s, n in enumerate(p.js("SERIALS.map(s=>s.eps.length)")):
        p.goto(URL + "#/story"); p.tap(f".serial:nth-of-type({s + 1}) .btn"); p.wait(80)
        while "全劇完" not in p.text("article"):
            p.run("document.querySelector('.guess').scrollIntoView()"); p.wait(80); p.tap(".guess a"); p.wait(80)
        p.run("document.querySelector('.stack').scrollIntoView()"); p.wait(150)
        check(p.js(f"seenEps(SERIALS[{s}]).length") == n, f"serial {s + 1}: {p.js(f'seenEps(SERIALS[{s}]).length')} of {n} episodes marked")
    p.goto(URL + "#/"); check("民間故事" in p.text(".b1") and p.js("nextEp()===null"), "home after the serials"); print("home band:", re.sub(r"\s+", " ", p.text(".b1")))
    fails.extend(p.errors()); p.close()
    q = Page(init='''window.S=[];Object.defineProperty(window,"speechSynthesis",{value:{getVoices:()=>[{lang:"zh-HK",name:"x"}],cancel(){},speak(u){S.push(u.text);setTimeout(()=>u.onend(),5)}}});window.SpeechSynthesisUtterance=function(t){this.text=t}''')
    q.goto(URL + "#/story/1"); q.tap("[data-act=read]"); q.wait(500); print("read aloud (imitated voice):", q.js("[S.length,SERIAL_1.eps[0].p.length]"), q.text(".read")); check(q.js("S.length>=SERIAL_1.eps[0].p.length"), "read aloud"); fails.extend(q.errors()); q.close()


def shared():
    """What every game gets from _shared.js: one timer after a turn of the phone, history of this deal only, damaged saves kept, two tabs."""
    from browser import Page, URL
    for g in GAMES:
        p = Page(390, 660); p.goto(URL + f"#/game/{g}")
        for i in range(3):
            p.run("dispatchEvent(new Event('resize'))"); p.wait(190); check(p.js("timers.size") <= 1, f"{g}: {p.js('timers.size')} timers after the phone was turned")
        check(p.js(f"typeof GAMES.{g}.same") == "function", f"{g}: no check that kept positions are of this deal")
        # a position of another deal among the kept ones
        r = p.js(f"""(()=>{{const k=GAMES.{g}.k,a=clone(k.s);k.mark();k.s.started=false;k.restart();const b=clone(k.s);b.started=true;const n=JSON.stringify(b)===JSON.stringify(a);
          store.set("g.{g}",{{v:1,s:b,past:[a],old:null}});k.drop();k.open();return[n,k.past.length,JSON.stringify(k.s)===JSON.stringify(b)]}})()""")
        check(r[2], f"{g}: the present position was lost"); check(r[1] == 0 or g == "chess", f"{g}: a position of another deal was kept for 退一步")
        # text that is not a save is put aside, and the list does not promise a game to go on with
        p.run(f"stopTimers();localStorage.removeItem('mryy.bad.{g}');localStorage.setItem('mryy.g.{g}','{{\"v\":1,\"s\":{{\"started\":true}}}}');GAMES.{g}.k.drop()"); check(not p.js(f"unfinished('{g}')"), f"{g}: promises to go on with a damaged save")
        p.run(f"localStorage.setItem('mryy.g.{g}','{{broken')"); p.goto(URL + f"#/game/{g}"); p.reload(); check(p.js(f"store.get('bad.{g}',null)") == "{broken", f"{g}: a broken save was not put aside")
        # another tab played on
        p.run(f"stopTimers();dispatchEvent(new StorageEvent('storage',{{key:'mryy.g.{g}'}}))"); check(not p.js("stale") and p.js(f"!!GAMES.{g}.k.s") and p.js("timers.size") <= 1, f"{g}: not renewed after another tab changed the save")
        fails.extend(f"{g}: {e}" for e in p.errors()); p.close()
    p = Page(); p.goto(URL); p.run("store.set('done',[0]);localStorage.setItem('mryy.done','[0,1]')"); check(p.js("store.get('done')") == [0, 1], "progress made in another tab is not read"); p.close()
    print("shared: turning the phone, history, damaged saves and two tabs, in", ", ".join(GAMES))


def saved():
    from browser import Page, URL
    # the values the first version of the page kept, read by the new one
    old = 'if(!localStorage.getItem("mryy.size")){localStorage.setItem("mryy.size","1");localStorage.setItem("mryy.done","[0,1,2,3]");localStorage.setItem("mryy.guess",\'{"0":1,"1":0,"3":1}\')}'
    p = Page(390, 660, init=old); p.goto(URL)
    check("第五集" in p.text(".b1") and p.js("document.documentElement.className").strip() != "", "progress from the first version is not carried over: " + p.text(".b1"))
    p.goto(URL + "#/story"); check(p.text(".serial:nth-of-type(1)").count("已看") >= 5, "episodes already read are not marked")
    p.goto(URL + "#/story/5"); check("上一集你猜" in p.text(), "an old guess is lost"); check(p.js("location.hash") == "#/story/5", "old address")
    check(p.js("localStorage.getItem('mryy.done')") in ("[0,1,2,3]", "[0,1,2,3,4]"), "old progress was rewritten"); print("carried over:", re.sub(r"\s+", " ", p.text("article h1"))); fails.extend(p.errors()); p.close()
    # damaged values of every kind must not stop any page
    keys = ["people", "draft", "alt.wa", "size", "done", "guess", "seen.i", "seen.t", "now.i", "now.s", "now.p", "now.t"] + ["g." + g for g in GAMES]
    for bad in ("{", "null", '"x"', "[]", "{}", "-5", '[null,"a",99]', '{"keys":["x"],"at":9}', '{"v":1,"s":{}}', '{"v":1,"s":{"started":true}}', '{"toString":null}', '{"0":{"toString":null},"1":{"toString":null}}'):
        q = Page(init="".join(f"localStorage.setItem('mryy.{k}',{json.dumps(bad)});" for k in keys)); q.goto(URL)
        for h in PAGES + [f"#/game/{g}" for g in GAMES]:
            q.goto(URL + h); t = q.text(); check(len(t) > 20 and "出了問題" not in t, f"damaged save {bad} breaks {h}")
        fails.extend(f"{e} (damaged save {bad})" for e in set(q.errors())); q.close()
    # no storage at all, and a full one
    for name, init in (("none", 'Object.defineProperty(window,"localStorage",{get(){throw new Error("x")}});'), ("full", 'Storage.prototype.setItem=function(){throw new DOMException("full","QuotaExceededError")};')):
        q = Page(init=init); q.goto(URL)
        for h in PAGES + [f"#/game/{g}" for g in GAMES]: q.goto(URL + h); check(len(q.text()) > 20, f"storage {name}: {h}")
        q.goto(URL + "#/old"); k = q.js("T.opts.indexOf(TRIVIA.find(x=>x[0]===T.key)[1])"); q.tap(f'[data-act=tans][data-i="{k}"]'); q.tap("[data-act=tnext]"); check("第二題" in q.text(".step"), f"storage {name}: a set cannot be played")
        q.goto(URL + "#/"); check("進度未能儲存" in q.text(".today"), f"storage {name}: she is not told"); q.tap(".foot [data-act=size]"); check(q.js("document.documentElement.className") != "", f"storage {name}: size"); fails.extend(f"{e} (storage {name})" for e in q.errors()); q.close()
    print("damaged, refused and full storage: every page opened")


# the real colours on the page: each piece of text against the nearest filled background behind it
SEEN = '''(()=>{const P=c=>{const m=c.match(/[\\d.]+/g).map(Number);return m.length<4?[...m,1]:m},L=c=>{const v=c.slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
  const mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1),out={};
  document.querySelectorAll("#app *,nav *").forEach(e=>{if(e.closest("svg")||e.closest(".hero")&&e.tagName!=="P"||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))return;const r=e.getBoundingClientRect();if(!r.width)return;
    const st=[];let n=e;while(n){const b=P(getComputedStyle(n).backgroundColor);if(b[3])st.push(b);if(b[3]===1)break;n=n.parentElement}let bg=st.length&&st[st.length-1][3]===1?st.pop():[255,255,255,1];while(st.length)bg=mix(st.pop(),bg);
    const c=getComputedStyle(e),f=mix(P(c.color),bg),a=L(f),b=L(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    if(k<4.5&&!e.disabled&&e.getAttribute("aria-disabled")!=="true")out[(e.className||e.tagName)+" "+c.color+" on "+bg.map(Math.round)]=[+k.toFixed(2),e.textContent.trim().slice(0,8)]});return out})()'''


def colour():
    from browser import Page, URL
    for dark in (False, True):
        q = Page(390, 660, dark=dark); q.goto(URL)
        for h in PAGES + [f"#/game/{g}" for g in GAMES]:
            q.goto(URL + h); q.wait(60); o = q.js(SEEN); check(not o, f"low contrast {'dark' if dark else 'light'} {h}: {o}")
            if h in ("#/idiom", "#/old"):
                k = q.js("h=>0".replace("h=>0", "document.querySelector('.opts button,.pick4 button')&&1")); q.run("const w=document.querySelectorAll('.opts button,.pick4 button');for(const b of [...w]){if(document.querySelector('.why'))break;b.isConnected&&b.click()}")
                o = q.js(SEEN); check(not o, f"low contrast after answering, {'dark' if dark else 'light'} {h}: {o}")
        check(q.js("matchMedia('(prefers-color-scheme:dark)').matches") == dark, "the dark setting was not applied"); fails.extend(q.errors()); q.close()
    css = rd("src/index.src.html"); check("prefers-reduced-motion" in css, "no rule for reduced motion")
    print("contrast measured on", len(PAGES) + len(GAMES), "pages, light and dark")


PARTS = {"content": content, "play": play, "saved": saved, "shared": shared, "colour": colour, **{f"layout{w}": (lambda w=w: layout((w,))) for w in (320, 360, 390, 430)}}


def one(name):
    os.environ.setdefault("PAGE", str(ROOT / "index.html"))  # the games' tests too run on the page that is published
    game = ROOT / f"tools/tests/test_{name}.py"
    if name in PARTS:
        try:
            PARTS[name]()
        except Exception as e:
            fails.append(f"{type(e).__name__}: {e}")
            import traceback; traceback.print_exc()
        print("\n".join(["FAILED"] + [f"{name}: {f}" for f in fails]) if fails else "ALL PASSED")
        return 1 if fails else 0
    return subprocess.run([sys.executable, str(game)], cwd=ROOT).returncode


def everything(names):
    t0 = time.time()
    def go(n):
        t = time.time(); r = subprocess.run([sys.executable, __file__, "--one", n], cwd=ROOT, capture_output=True, text=True, timeout=1500)
        return n, r.returncode, r.stdout + (r.stderr if r.returncode else ""), time.time() - t
    bad = []
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "5"))) as pool:
        for n, code, out, took in pool.map(go, names):
            print(f"===== {n} ({took:.0f} s) {'passed' if code == 0 else 'FAILED'}\n{out.strip()[-6000:]}\n", flush=True)
            if code: bad.append(n)
    print(f"{len(names)} test files, {time.time() - t0:.0f} s"); print("FAILED: " + ", ".join(bad) if bad else "ALL PASSED")
    return bool(bad)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--one"]: raise SystemExit(one(a[1]))
    names = [n for n in list(PARTS) + ["motion", "contacts"] + GAMES if not a or any(n.startswith(x) for x in a)]
    wrong = [x for x in a if not any(n.startswith(x) for n in list(PARTS) + ["motion", "contacts"] + GAMES)]
    if wrong: print("no such part:", *wrong); raise SystemExit(1)
    lost = [g for g in GAMES if not (ROOT / f"tools/tests/test_{g}.py").exists()]
    if lost: print("no test file for", lost); raise SystemExit(1)
    raise SystemExit(everything(names))
