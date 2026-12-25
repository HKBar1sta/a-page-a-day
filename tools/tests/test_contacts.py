"""聯絡: people typed in on the phone, and what each button opens. No link is ever followed; every name and number is invented.

    python3 tools/tests/test_contacts.py          all parts, side by side
    python3 tools/tests/test_contacts.py use      one part
Ends with PASSED or FAILED."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/tests"))
os.environ.setdefault("PAGE", str(ROOT / "index.html"))
from browser import Page
URL = Path(os.environ["PAGE"]).resolve().as_uri()
failed = []


def check(ok, what, detail=""):
    print(("  ok    " if ok else "  FAIL  ") + what + ("" if ok else f"   {detail}"), flush=True)
    if not ok: failed.append(what)


NOLINKS = "addEventListener('click',e=>{const a=e.target.closest('a');if(a&&!a.getAttribute('href').startsWith('#'))e.preventDefault()});"
one = lambda i, name, ways, tel="+85220000000", wx="": {"id": f"t{i}", "name": name, "tel": tel, "ways": ways, "wx": wx}
put = lambda people: "if(!localStorage.getItem('mryy.people'))localStorage.setItem('mryy.people'," + json.dumps(json.dumps(people)) + ");"
hrefs = lambda p, q: p.js(f"[...document.querySelectorAll({json.dumps(q)})].map(a=>a.getAttribute('href'))")
TOLD = "document.querySelector('[name=name]').dispatchEvent(new Event('input',{bubbles:true}));"  # as typing does
fill = lambda p, **v: p.run("const f=document.querySelector('form');" + "".join(f"f.elements[{json.dumps(k)}].value={json.dumps(x)};" for k, x in v.items()) + TOLD)
tick = lambda p, *w: p.run(f"document.querySelectorAll('[name=ways]').forEach(b=>b.checked={json.dumps(w)}.includes(b.value));" + TOLD)
JPEG = "const c=document.createElement('canvas');c.width=1600;c.height=1200;const g=c.getContext('2d');for(let i=0;i<4000;i++){g.fillStyle=`hsl(${i*37%360} 60% 50%)`;g.fillRect(i*71%1600,i*43%1200,60,60)}const b=await new Promise(r=>c.toBlob(r,'image/jpeg'));"
PICK = "const t=new DataTransfer();t.items.add(new File([b],'x.jpg',{type:'image/jpeg'}));const i=document.querySelector('[type=file]');i.files=t.files;i.dispatchEvent(new Event('change',{bubbles:true}));"


def use():
    # numbers
    p = Page(390, 660, init=NOLINKS); p.goto(URL + "#/call")
    for typed, want in (("2000 0000", "+85220000000"), ("２０００-００００", "+85220000000"), ("852 2000 0000", "+85220000000"), ("+852 (2000) 0000", "+85220000000"), ("\u202a+852 2000\u00a00000\u202c", "+85220000000"), ("0086 100 0000 0000", "+8610000000000"), ("+86 100 0000 0000", "+8610000000000"), ("999", None), ("2000000", None), ("200000000", None), ("+852 200", None), ("abc", None), ("+44 (0)20 0000 0000", None), ("+44 (\u200e0)20 0000 0000", None), ("1200 0000", None)):
        got = p.js(f"CONTACTS.number({json.dumps(typed)})"); check(got == want, f"number {typed!r}", got)

    # nobody yet; then one is added, by tapping
    check("還未加入聯絡人" in p.text() and "999" in p.text() and "天氣" in p.text(), "with nobody set up, the other buttons are still there")
    p.tap(".head .btn"); p.wait(400); p.tap(".c-pad .btn"); p.wait(400); p.tap("form>button")
    check("請填寫姓名" in p.text(".c-err"), "a missing name is said")
    fill(p, name="<b>甲</b>&\"'", tel="123"); p.wait(400); p.tap("form>button"); check("電話號碼不對" in p.text(".c-err"), "a wrong number is said"); fill(p, tel="2000 0000"); check(p.text(".c-err") == "", "and no longer once it is corrected")
    fill(p, tel=""); p.wait(400); p.tap("form>button"); check("需要電話號碼" in p.text(".c-err"), "a missing number is said")
    fill(p, tel="2000 0000", wx="甲甲"); tick(p); p.wait(400); p.tap("form>button"); check("最少一個" in p.text(".c-err"), "no way chosen is said")
    tick(p, "tel", "wa", "wx"); fill(p, first="wa"); p.wait(400)
    p.run(JPEG + PICK)
    p.wait_for("!!document.querySelector('form img.c-face')"); p.tap("form>button"); p.wait(200)
    check(p.js("location.hash") == "#/call/set" and "+852 2000 0000" in p.text() and "已儲存" in p.text(".c-told"), "saved, and the number is shown back in groups")
    p.goto(URL + "#/call"); p.reload()
    check(p.js("document.querySelector('.c-who h2').textContent") == "<b>甲</b>&\"'" and p.js("!document.querySelector('.c-who b')"), "a name is text, never code; still there after a reload")
    check(hrefs(p, ".c-ways a") == ["https://wa.me/85220000000", "tel:+85220000000", "#/call/wx/" + p.js("CONTACTS.people()[0].id")], "the usual way comes first, and each button has the right address", hrefs(p, ".c-ways a"))
    size = p.js("[document.querySelector('img.c-face').naturalWidth,document.querySelector('img.c-face').naturalHeight,document.querySelector('img.c-face').src.length]"); check(size[:2] == [480, 480] and size[2] < 200000, "the photo is square and small", size)
    p.tap(".c-ways a:nth-child(3)"); p.wait(200); check("甲甲" in p.text(".c-steps") and hrefs(p, ".c-pad .btn") == ["weixin://"], "微信 shows the name used there, then opens")

    # 999 takes a second press, on a page without an address: nothing but 緊急求助 brings it
    DIAL = "!!document.querySelector('[href^=\"tel:999\"]')"
    p.goto(URL + "#/call"); check(not p.js(DIAL), "nothing on 聯絡 dials 999 at once")
    ask = lambda: (p.wait(400), p.tap("[data-p=sos]"), p.wait(100))
    ask(); check(p.js(DIAL) and hrefs(p, ".stack a") == ["tel:999"] and p.js("location.hash") == "#/call", "999 asks first")
    p.wait(400); p.tap("[data-p=list]"); p.wait(100); check(not p.js(DIAL) and "其他" in p.text(), "no, back to 聯絡")
    ask(); p.run("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden"); check(not p.js(DIAL), "after leaving the app, it is gone")
    ask(); p.tap("nav a"); p.wait(200); p.run("history.back()"); p.wait(300); check(not p.js(DIAL) and p.js("location.hash") == "#/call", "back does not bring it")
    ask(); p.wait(400); p.tap("nav [data-k=call]"); p.wait(100); check(not p.js(DIAL) and "其他" in p.text(), "the menu's 聯絡 leaves it")
    r = p.run("const a=document.querySelector('[data-p=sos]').getBoundingClientRect();document.querySelector('[data-p=sos]').click();const x=a.x+a.width/2,y=a.y+a.height/2,h=document.elementFromPoint(x,y);return[!!h.closest('[href]'),(h.closest('button')||{dataset:{}}).dataset.p||'']"); check(r[0] is False, "a second press in the same place does not dial", r)
    p.run("history.forward()"); p.wait(300); p.run("history.back()"); p.wait(300); check(not p.js(DIAL), "nor forward")
    ask(); p.reload(); p.wait(200); check(not p.js(DIAL) and "其他" in p.text(), "nor a reload")
    for h in ("#/call/999", "#/call/sos"): p.goto(URL + h); p.wait(200); check(not p.js(DIAL), f"nor the address {h}")

    # the other way of opening
    p.goto(URL + "#/call/set"); p.tap("[data-k=wa]"); p.wait(400); p.tap("[data-k=yt]"); p.goto(URL + "#/call"); p.reload()
    check(hrefs(p, ".c-ways a")[0] == "whatsapp://send?phone=85220000000" and "youtube://" in hrefs(p, ".c-others a"), "the second way of opening is kept", hrefs(p, ".c-others a"))

    # change, and delete with a question
    p.goto(URL + "#/call/set"); p.tap(".c-person .c-ways a"); p.wait(400); fill(p, name="乙"); p.tap("form>button"); p.wait(200)
    check(p.js("CONTACTS.people().map(x=>x.name)") == ["乙"] and p.js("!!document.querySelector('img.c-face')"), "a change keeps the photo")
    p.tap(".c-person .c-ways a"); p.wait(400); p.tap("[data-p=del]"); check(p.js("CONTACTS.people().length") == 1 and "真的要刪除" in p.text(), "delete asks first")
    p.wait(400); p.tap("[data-p=stay]"); p.wait(400); p.tap("[data-p=del]"); p.wait(400); p.tap("[data-del] [data-p=del]"); p.wait(200)
    check(p.js("CONTACTS.people().length") == 0 and p.js("Object.keys(localStorage).filter(k=>k.startsWith('mryy.face.')).every(k=>localStorage[k]==='\"\"')"), "deleted, and the photo with it")
    failed.extend(p.errors()); p.close()

    # order
    p = Page(390, 660, init=NOLINKS + put([one(1, "甲", ["tel"]), one(2, "乙", ["wa"]), one(3, "丙", ["wx"], "")])); p.goto(URL + "#/call/set"); p.tap("[data-p=up][data-id=t3]"); p.reload()
    check(p.js("CONTACTS.people().map(x=>x.name).join('')") == "甲丙乙", "moved up, and kept"); failed.extend(p.errors()); p.close()

    # a half-filled form is still there after the menu, a reload and another page; 取消 lets it go
    p = Page(390, 660, init=put([one(1, "甲", ["tel"])])); p.goto(URL + "#/call/set/new")
    TYPE = "document.querySelector('[name=name]').dispatchEvent(new Event('input',{bubbles:true}))"
    fill(p, name="乙", tel="2000 0001"); p.run(TYPE); check("完整號碼：+852 2000 0001" in p.text(".c-tel"), "the number that will be called is shown while typing", p.text(".c-tel"))
    p.run(JPEG + PICK); p.wait_for("!!document.querySelector('form img.c-face')"); p.tap("nav a"); p.wait(200); p.goto(URL + "#/call/set/new")
    check(p.js("document.querySelector('[name=name]').value") == "乙" and p.js("!!document.querySelector('form img.c-face')") and "仍在這裏" in p.text(), "kept after a press on the menu, the photo too")
    p.reload(); check(p.js("document.querySelector('[name=tel]').value") == "2000 0001", "kept after a reload")
    p.goto(URL + "#/call/set/t1"); check(p.js("document.querySelector('[name=name]').value") == "甲", "and not put into someone else"); p.tap(".back"); p.wait(200)
    p.goto(URL + "#/call/set/new"); check(p.js("document.querySelector('[name=name]').value") == "乙", "取消 on someone else leaves it alone"); p.tap(".back"); p.wait(200); p.goto(URL + "#/call/set/new"); check(p.js("document.querySelector('[name=name]').value") == "" and p.js("localStorage.getItem('mryy.draft')===null"), "取消 lets it go")
    # only what is needed is asked
    shows = lambda: p.js("['[data-first]','[data-wx]'].map(q=>!!document.querySelector(q).getBoundingClientRect().height)")
    check(shows() == [False, False], "one way: no more questions"); p.tap("[name=ways][value=wx]"); check(shows() == [True, True], "微信 ticked: its name is asked, and which way comes first")
    p.tap("[name=ways][value=tel]"); fill(p, name="丙", wx="丙丙"); p.wait(400); p.tap("form>button"); p.wait(200); check(p.js("CONTACTS.people()[1].ways.join()") == "wx" and p.js("CONTACTS.people()[1].tel") == "", "微信 alone needs no number")

    # copied as text on one phone, pasted on another
    p.goto(URL + "#/call/set"); p.tap("[href='#/call/set/copy']"); p.wait(200); sent = p.js("document.querySelector('textarea').value"); check(sent.startswith("每日一頁聯絡人") and "data:image" not in sent, "the text has the people, not the photos")
    p.run("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async s=>{window.sent=s}}})"); p.tap("[data-p=copy]"); p.wait(100); check(p.js("window.sent") == sent and "已複製" in p.text(".c-err"), "the whole text is copied, and it says so")
    p.run("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw new Error('no')}}});document.execCommand=()=>{throw new Error('no')}"); p.wait(400); p.tap("[data-p=copy]"); p.wait(100); check("未能複製" in p.text(".c-err"), "when copying fails, it says so and how to do it by hand"); failed.extend(p.errors()); p.close()
    p = Page(390, 660, init=put([one(1, "舊名", ["tel"], "+85220000009"), one(9, "壬", ["tel"])]) + "localStorage.setItem('mryy.face.t1','\"data:image/jpeg;base64,AAAA\"');"); p.goto(URL + "#/call/set/paste")
    paste = lambda s: (p.run(f"document.querySelector('textarea').value={json.dumps(s)}"), p.wait(400), p.tap("[data-p=read]"))
    for bad in ("", "你好", sent[:-9], "[]", "[1,2]", '每日一頁聯絡人 {"a":1}'):
        paste(bad); check(p.text(".c-err") != "" and p.js("!document.querySelector('[data-p=take]')") and p.js("CONTACTS.people().length") == 2, f"refused: {bad[:12]!r}")
    paste("你好：\n" + sent + "\n收到請回覆"); check("現時：+852 2000 0009" in p.text(".c-check") and "改為：甲，+852 2000 0000" in p.text(".c-check") and p.js("CONTACTS.people()[0].name") == "舊名", "shown for checking before anything changes")
    p.run("const t=document.querySelector('textarea');t.value+=' ';t.dispatchEvent(new Event('input',{bubbles:true}))"); check(p.js("!document.querySelector('[data-p=take]')"), "the text changed: what was shown before cannot be added")
    paste(sent); check(p.js("[...document.querySelectorAll('.c-check input')].map(b=>b.checked)") == [False], "a change is never ticked beforehand"); p.wait(400); p.tap("[data-p=take]"); p.wait(200); check(p.js("CONTACTS.people().map(x=>x.name+x.tel.slice(-1)).join()") == "舊名9,壬0,丙", "unticked: that person stays as before", p.js("CONTACTS.people().map(x=>x.name+x.tel.slice(-1)).join()"))
    p.goto(URL + "#/call/set/paste"); paste(sent); check("沒有改變" in p.text(".c-check"), "someone already the same is said to be so"); p.tap(".c-check input")
    p.wait(400); p.tap("[data-p=take]"); p.wait(200); check("已更改一位" in p.text(".c-told"), "what was done is said"); check(p.js("CONTACTS.people().map(x=>x.name).join('')") == "甲壬丙" and p.js("JSON.parse(localStorage['mryy.face.t1'])").endswith("AAAA"), "added and updated; nobody lost, the photo stays", p.js("CONTACTS.people().map(x=>x.name)"))
    p.goto(URL + "#/call/set/paste"); evil = json.dumps([{**one(8, "<img src=x onerror=window.hit=1>", ["tel"])}, {**one(7, "辛", ["tel"]), "tel": "+852\"onclick=x"}, {**one(6, "癸", ["tel"]), "id": "__proto__"}], ensure_ascii=False)
    paste(evil); p.wait(200); check(p.js("!document.querySelector('.c-check img')&&!window.hit") and "辛" in p.text(".c-told") and "癸" in p.text(".c-told"), "pasted text is text, never code; what is not right is left out"); failed.extend(p.errors()); p.close()

    # part of the list damaged: the rest shows, and the whole is put aside
    p = Page(390, 660, init=put([one(1, "甲", ["tel"]), {"id": "x", "name": 5}, one(2, "乙", ["tel"], "+852javascript:")])); p.goto(URL + "#/call")
    check(p.js("document.querySelectorAll('.c-person').length") == 1, "damaged people do not show, the others do")
    p.goto(URL + "#/call/set/t1"); p.tap("form>button"); p.wait(200)
    check(p.js("CONTACTS.people().length") == 1 and "javascript" in p.js("store.get('bad.people','')"), "damaged people are put aside, the others show"); failed.extend(p.errors()); p.close()

    # odd values of every field, and two people with one id
    odd = [one(1, "甲", ["tel"]), {**one(2, "乙", ["wx"]), "tel": []}, one(3, "丙", ["tel"], ""), one(1, "丁", ["tel"]), {**one(4, "戊", ["wx"]), "id": "new"}, None, 5, {**one(6, "己", ["tel"]), "tel": "+85212345678"}, {"id": "t7"}, one(7, "庚", ["tel"])]
    p = Page(390, 660, init=put(odd)); p.goto(URL + "#/call/set"); check(p.js("CONTACTS.people().map(x=>x.name).join('')") == "甲庚", "odd values are left out"); failed.extend(p.errors()); p.close()

    # only the photo does not fit: the person is saved, it is said, and nothing half-saved is left
    for key, why in (("mryy.face.", "no room for the photo: the person is saved, and it is said"), ("mryy.room", "no room left for progress in the games: nothing is saved, and it is said")):
        p = Page(390, 660, init="const S=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.startsWith(" + json.dumps(key) + ")&&v!=='\"\"')throw new DOMException('full','QuotaExceededError');return S.call(this,k,v)};" + "S.call(localStorage,'mryy.done','[0,1]');")
        p.goto(URL + "#/call/set/new"); fill(p, name="甲", tel="20000000"); p.run(JPEG + PICK); check(p.js("document.querySelector('form>button').disabled"), "儲存 waits for the photo"); p.wait_for("!!document.querySelector('form img.c-face')&&!document.querySelector('form>button').disabled"); p.tap("form>button"); p.wait(100)
        p.wait(200); clean = p.js("Object.keys(localStorage).filter(k=>k.startsWith('mryy.face.')).every(k=>localStorage[k]==='\"\"')") and p.js("localStorage['mryy.done']") == "[0,1]" and not p.js("store.full")
        if key == "mryy.room": check(clean and "未能儲存" in p.text(".c-err") and p.js("localStorage.getItem('mryy.people')===null") and p.js("document.querySelector('[name=name]').value") == "甲", why)
        else: check(clean and "照片未能儲存" in p.text(".c-told") and p.js("CONTACTS.people().length") == 1 and p.js("localStorage.getItem('mryy.draft')===null"), why)
        failed.extend(p.errors()); p.close()

    # the saved people change after 查看: nothing is written before it is looked at again
    p = Page(390, 660, init=put([one(1, "甲", ["tel"])])); p.goto(URL + "#/call/set/paste"); p.run(f"document.querySelector('textarea').value={json.dumps(json.dumps([one(1, '甲', ['tel'])]))}"); p.tap("[data-p=read]")
    p.run(f"localStorage.setItem('mryy.people',{json.dumps(json.dumps([one(1, '甲', ['tel'], '+85220000008')]))})"); p.wait(400); p.tap("[data-p=take]"); p.wait(100)
    check(p.js("CONTACTS.people()[0].tel") == "+85220000008" and "請再按" in p.text(".c-err"), "a newer number is not put back"); failed.extend(p.errors()); p.close()

    # a half-finished change must not bring back an old number
    NEWER = f"localStorage.setItem('mryy.people',{json.dumps(json.dumps([one(1, '甲', ['tel'], '+85220000008')]))})"
    p = Page(390, 660, init=put([one(1, "甲", ["tel"])])); p.goto(URL + "#/call/set/t1"); fill(p, name="乙"); p.tap("nav a"); p.wait(200)
    p.goto(URL + "#/call/set/paste"); p.run(f"document.querySelector('textarea').value={json.dumps(json.dumps([one(1, '甲', ['tel'], '+85220000008')]))}"); p.tap("[data-p=read]"); p.wait(400); p.tap(".c-check input"); p.wait(400); p.tap("[data-p=take]"); p.wait(200)
    p.goto(URL + "#/call/set/t1"); check(p.js("document.querySelector('[name=tel]').value") == "+852 2000 0008" and "沒有保留" in p.text(".head"), "an unfinished change from before is let go, and it is said"); p.wait(400); p.tap("form>button"); p.wait(200)
    check(p.js("CONTACTS.people()[0].tel") == "+85220000008", "the newer number stays"); failed.extend(p.errors()); p.close()
    p = Page(390, 660, init=put([one(1, "甲", ["tel"])])); p.goto(URL + "#/call/set/t1"); fill(p, name="乙"); p.run(NEWER); p.wait(400); p.tap("form>button"); p.wait(100)
    check(p.js("CONTACTS.people()[0].tel") == "+85220000008" and "剛才改變" in p.text(".c-err"), "changed while the form was open: not written over")
    p.goto(URL + "#/call"); p.run(NEWER.replace("0008", "0007")); p.run("dispatchEvent(new Event('storage'))"); check(hrefs(p, ".c-ways a") == ["tel:+85220000007"], "an open 聯絡 page follows a change", hrefs(p, ".c-ways a"))
    check(p.js("(()=>{localStorage.setItem('mryy.people',JSON.stringify([{id:'a'.repeat(17),name:'甲',tel:'',ways:['wx'],wx:''}]));return CONTACTS.people().length})()") == 0, "an overlong id is not taken"); failed.extend(p.errors()); p.close()

    # a save that is refused leaves no second copy behind
    p = Page(390, 660, init="const S=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='mryy.room')throw new DOMException('full','QuotaExceededError');return S.call(this,k,v)};" + put([one(1, "甲", ["tel"]), 5])); p.goto(URL + "#/call/set/new"); before = p.js("localStorage['mryy.people']")
    fill(p, name="乙", tel="20000001"); p.wait(400); p.tap("form>button"); p.wait(100); check("未能儲存" in p.text(".c-err") and p.js("localStorage['mryy.people']") == before and p.js("localStorage.getItem('mryy.bad.people')===null"), "refused: everything as it was"); failed.extend(p.errors()); p.close()

    # fifty at most, so that what is copied can always be pasted again
    p = Page(390, 660, init=put([one(i, "名" * 40, ["tel", "wa", "wx"], wx="微" * 80) for i in range(50)])); p.goto(URL + "#/call/set/copy"); check(p.js("document.querySelector('textarea').value.length") < 60000 and p.js("CONTACTS.people().length") == 50, "the longest possible text can be pasted")
    p.goto(URL + "#/call/set/new"); fill(p, name="甲", tel="20000000"); p.tap("form>button"); check("最多" in p.text(".c-err") and p.js("CONTACTS.people().length") == 50, "one more is refused, and it is said"); failed.extend(p.errors()); p.close()

    # a list that cannot be read: photos are not cleared away
    p = Page(390, 660, init="localStorage.setItem('mryy.people','false');localStorage.setItem('mryy.face.t1','\"data:image/jpeg;base64,AAAA\"');"); p.goto(URL + "#/call/set"); check(p.js("!!localStorage['mryy.face.t1']"), "an unreadable list clears no photo"); failed.extend(p.errors()); p.close()

    # deleting: the photo and the copy put aside go too, but not a photo whose id only looks alike
    p = Page(390, 660, init="if(!localStorage.getItem('mryy.size')){localStorage.setItem('mryy.size','0');" + put([one(1, "甲", ["tel"]), one(12, "乙", ["tel"])]) + f"localStorage.setItem('mryy.bad.people',{json.dumps(json.dumps(json.dumps([one(1, '甲', ['tel']), 5], ensure_ascii=False)))});for(const i of ['t1','t12','t'])localStorage.setItem('mryy.face.'+i,'\"data:image/jpeg;base64,AAAA\"')}}")
    p.goto(URL + "#/call/set/t1"); p.tap("[data-p=del]"); p.wait(400); p.tap("[data-del] [data-p=del]"); p.wait(200)
    check(p.js("Object.keys(localStorage).filter(k=>k.startsWith('mryy.face.')).join()") == "mryy.face.t12" and "甲" not in p.js("localStorage['mryy.bad.people']"), "deleted everywhere, nobody else's photo touched", p.js("Object.keys(localStorage)")); failed.extend(p.errors()); p.close()

    # a full phone: never says saved when it is not
    p = Page(390, 660, init='Storage.prototype.setItem=function(){throw new DOMException("full","QuotaExceededError")};'); p.goto(URL + "#/call/set/new"); fill(p, name="甲", tel="20000000"); p.tap("form>button")
    check("未能儲存" in p.text(".c-err") and p.js("location.hash") == "#/call/set/new" and p.js("CONTACTS.people().length") == 0, "a full phone is said"); failed.extend(p.errors()); p.close()


# layout and colour, with eight people
import importlib.util
spec = importlib.util.spec_from_file_location("whole", ROOT / "tools/test.py"); whole = importlib.util.module_from_spec(spec); spec.loader.exec_module(whole)
many = [one(i, n, w) for i, (n, w) in enumerate([("甲", ["tel", "wa", "wx"]), ("一個很長很長很長很長很長的稱呼", ["tel", "wa"]), ("Wolfeschlegelsteinha", ["wx"]), ("乙", ["wa"]), ("丙", ["tel"]), ("丁", ["wx", "tel", "wa"]), ("戊", ["tel", "wx"]), ("己", ["tel"])])]


def see(q, h):
    """Go to a page; the 999 page opens only by its button."""
    q.goto(URL + h.replace("/999", ""))
    if h == "#/call/999": q.tap("[data-p=sos]"); q.wait(60)
    if h == "#/call/set/paste": q.run(f"document.querySelector('textarea').value={json.dumps(json.dumps(many))};document.querySelector('[data-p=read]').click()")
    if (h == "#/call/999") != q.js("!!document.querySelector('[href=\"tel:999\"]')") or q.js("location.hash") != h.replace("/999", ""): check(False, f"page {h} did not open")


def layout(w):
    for s in "012":
        q = Page(w, 660, init=whole.size(s) + put(many)); q.goto(URL)
        for h in ("#/", "#/call", "#/call/999", "#/call/set", "#/call/set/t1", "#/call/set/new", "#/call/set/copy", "#/call/set/paste", "#/call/wx/t2"):
            see(q, h); o = q.js(whole.OVER) + q.js(whole.SMALL)
            o += q.js("[...document.querySelectorAll('nav a')].filter(a=>{const r=document.createRange();r.selectNodeContents(a);const t=r.getBoundingClientRect();return t.width>a.clientWidth-4||t.height>a.clientHeight*.8}).map(a=>'menu '+a.textContent)")
            if o: check(False, f"layout {w} size {s} {h}", o[:4])
        failed.extend(q.errors()); q.close()


def colour(dark):
    q = Page(390, 660, dark=dark, init=put(many)); q.goto(URL)
    for h in ("#/call", "#/call/999", "#/call/set", "#/call/set/t1", "#/call/set/copy", "#/call/set/paste", "#/call/wx/t0"):
        see(q, h); q.wait(60); o = q.js(whole.SEEN)
        if q.js("matchMedia('(prefers-color-scheme:dark)').matches") != dark: check(False, "the dark setting was not applied")
        if o: check(False, f"contrast {h} dark={dark}", o)
        if os.environ.get("SHOTS"): q.shot(ROOT / f"shots/contacts/{h[2:].replace('/', '-')}-{'dark' if dark else 'light'}.png", full=True)
    failed.extend(q.errors()); q.close()


PARTS = {"use": use, **{f"layout{w}": (lambda w=w: layout(w)) for w in (320, 375, 390, 430)}, "light": lambda: colour(False), "dark": lambda: colour(True)}
if len(sys.argv) > 1:
    PARTS[sys.argv[1]](); print("FAILED: " + "; ".join(map(str, failed)) if failed else "PASSED"); raise SystemExit(bool(failed))
with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
    done = list(pool.map(lambda n: (n, subprocess.run([sys.executable, __file__, n], capture_output=True, text=True, timeout=600)), PARTS))
for n, r in done: print(f"-- {n}\n{r.stdout}{r.stderr if r.returncode else ''}", end="")
bad = [n for n, r in done if r.returncode]
print("FAILED: " + ", ".join(bad) if bad else "PASSED"); raise SystemExit(bool(bad))
