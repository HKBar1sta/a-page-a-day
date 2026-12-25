// ---------- 聯絡：致電家人，或打開其他程式 ----------
// 姓名、電話和照片只存在這部手機裏，不會寫進程式碼，也不會傳送出去。說明見 docs/SPEC-contacts.md
var CONTACTS=(()=>{ // var：這一段出錯時，首頁仍可知道它不存在
  const WAYS=[["tel","打電話"],["wa","WhatsApp"],["wx","微信"]],FACE=480,BIG=120000,ROOM=300000,MOST=60000,CROWD=50; // 最多五十位：複製出來的文字一定可以再貼上
  // 照片存成正方形，每邊最多 480 點
  // 有些打開方法未必在每部手機都有效，所以各有兩個，在「家人設定」可以更改
  const WA=[n=>`https://wa.me/${n}`,n=>`whatsapp://send?phone=${n}`],YT=["https://www.youtube.com/","youtube://"],WX="weixin://",WEATHER="https://www.hko.gov.hk/tc/home.htm";
  const esc=s=>String(s).replace(/[&<>"']/g,c=>`&#${c.charCodeAt(0)};`); // 姓名是人手輸入的，不可當作程式碼
  const good=x=>!!x&&typeof x==="object"&&typeof x.wx==="string"&&typeof x.id==="string"&&/^[a-z0-9]{1,16}$/.test(x.id)&&!["new","copy","paste"].includes(x.id)&&typeof x.name==="string"&&!!x.name&&typeof x.tel==="string"&&(x.tel===""||number(x.tel)===x.tel)&&x.name.length<=40&&x.wx.length<=80&&Array.isArray(x.ways)&&x.ways.length>0&&x.ways.every(w=>WAYS.some(y=>y[0]===w)&&(w==="wx"||!!x.tel));
  function people(){const v=store.get("people",[]);return Array.isArray(v)?v.filter((x,i)=>good(x)&&v.findIndex(y=>good(y)&&y.id===x.id)===i):[]}
  // 要真的存進手機才算；只留在記憶中的，關閉後便沒有了
  function keep(k,v){store.set(k,v);if(!(k in mem))return true;delete mem[k];store.full=Object.keys(mem).length>0;return false}
  // 有讀不懂的資料，便先放在一旁；放不下，便甚麼也不改。多了資料之後，仍要有地方存遊戲和故事的進度
  function keepPeople(P){
    const raw=store.raw("people"),aside=store.raw("bad.people"),back=(k,v)=>{try{v===null?localStorage.removeItem("mryy."+k):localStorage.setItem("mryy."+k,v)}catch(x){console.warn(x)}};let whole=[];try{whole=JSON.parse(raw)}catch(x){whole=null}
    if(raw!==null&&(!Array.isArray(whole)||people().length<whole.length)&&!keep("bad.people",raw))return false;
    if(!keep("people",P)){back("bad.people",aside);return false}
    if(JSON.stringify(P).length<=(raw||"").length||room())return true;
    back("people",raw);back("bad.people",aside); // 放回較短的舊資料
    return false;
  }
  // 照片之後仍要有地方存遊戲和故事的進度
  function room(){const ok=keep("room","x".repeat(ROOM));try{localStorage.removeItem("mryy.room")}catch(x){return false}return ok}
  const face=id=>{const v=store.get("face."+id,"");return typeof v==="string"&&v.startsWith("data:image/jpeg;base64,")?v:""};
  const picture=(src,name)=>src?`<img class="c-face" src="${esc(src)}" alt="">`:`<span class="c-face" aria-hidden="true">${esc([...name][0]||"人")}</span>`;
  // 香港號碼可以只寫八個數字；其他地方要有 + 和地區號碼
  function number(s){
    s=s.normalize("NFKC").replace(/\p{Cf}/gu,"");if(/\(\s*0\s*\)/.test(s))return null; // 例如 +44 (0)20：括號內的 0 由外地致電時不可按
    const n=s.replace(/[\s\-\u2010-\u2015().]/g,"").replace(/^00/,"+");
    if(/^[2-9]\d{7}$/.test(n))return"+852"+n;
    if(/^852[2-9]\d{7}$/.test(n))return"+"+n;
    return/^\+852/.test(n)?(/^\+852[2-9]\d{7}$/.test(n)?n:null):/^\+[1-9]\d{7,14}$/.test(n)?n:null;
  }
  const shown=n=>n.startsWith("+852")?`+852 ${n.slice(4,8)} ${n.slice(8)}`:n;
  const alt=k=>store.get("alt."+k,0)===1?1:0;
  const href=(x,w)=>w==="tel"?"tel:"+x.tel:w==="wa"?WA[alt("wa")](x.tel.slice(1)):"#/call/wx/"+x.id;

  const bar=left=>`<div class="top">${left}${sizeBtn()}</div>`; // 「返回聯絡」和「緊急 999」在同一位置：連按兩下，只會返回
  const many=n=>(n===2?"兩":num(n))+"位";
  let drawn=null; // 畫這一頁時的聯絡人
  const again=()=>{if(!document.hidden&&$("[data-p=sos]",app)&&store.raw("people")!==drawn)list()};
  addEventListener("storage",again);addEventListener("pageshow",again);document.addEventListener("visibilitychange",again);
  function list(){
    const P=people();drawn=store.raw("people");
    app.innerHTML=bar(`<button class="size" data-p="sos">緊急 999</button>`)+`<div class="head"><h1 tabindex="-1">聯絡</h1>${P.length?"":`<p>還未加入聯絡人。請家人幫忙設定。</p><a class="btn" href="#/call/set">家人設定</a>`}</div>
    ${P.map(x=>`<section class="c-person"><div class="c-who">${picture(face(x.id),x.name)}<h2>${esc(x.name)}</h2></div><div class="c-ways">${x.ways.map((w,i)=>`<a class="btn${i?" line":""}" rel="noreferrer" href="${esc(href(x,w))}" aria-label="${WAYS.find(y=>y[0]===w)[1]}：${esc(x.name)}">${WAYS.find(y=>y[0]===w)[1]}</a>`).join("")}</div></section>`).join("")}
    ${P.some(x=>x.ways.includes("wa"))?`<p class="c-tip">按 WhatsApp 會打開對話，可以看訊息、寫訊息，也可以在那裏按電話圖示通話。</p>`:""}
    <section class="c-others"><h2>其他</h2><a class="btn light" rel="noreferrer" href="${WEATHER}">天氣</a><a class="btn light" rel="noreferrer" href="${YT[alt("yt")]}">YouTube 影片</a></section>
    ${P.length?`<section class="foot"><a class="back" href="#/call/set">家人設定</a></section>`:""}`;
  }
  const asking999=()=>!!$('[href="tel:999"]',app);
  function emergency(){
    app.innerHTML=bar(`<button class="back" data-p="list">返回聯絡</button>`)+`<div class="head"><h1 class="m" tabindex="-1">要致電 999 嗎？</h1><p>有危險，或需要警察、消防或救護車時，才致電 999。如果這裏打不通，請用手機的「電話」程式，按 999。</p></div><div class="stack c-pad"><a class="btn" href="tel:999">致電 999</a><button class="btn line" data-p="list">不用，返回</button></div>`;
    scrollTo(0,0);focusOn("h1");arrive(1);
  }
  // 致電 999 的一頁沒有自己的網址，所以按上一頁、重新打開，都不會回到那裏；離開程式時也收起。否則她第一下便會按中
  document.addEventListener("visibilitychange",()=>{if(document.hidden&&asking999())list()});
  addEventListener("pagehide",()=>{if(asking999())list()});
  $("nav").addEventListener("click",e=>{if(asking999()&&e.target.closest('[href="#/call"]')){list();scrollTo(0,0)}}); // 網址沒有變，所以要自己返回
  function wechat(id){
    const x=people().find(p=>p.id===id);if(!x){location.replace("#/call");return}
    app.innerHTML=top_("#/call","返回聯絡")+`<div class="head"><h1 class="m" tabindex="-1">用微信聯絡</h1></div><div class="c-pad"><div class="c-who">${picture(face(id),x.name)}<h2>${esc(x.name)}</h2></div><ol class="c-steps"><li>按下面的「打開微信」。</li><li>在對話列表找這個名字，找不到便用搜尋：<b>${esc(x.wx||x.name)}</b></li><li>按這個名字，打開對話。要通話，便按輸入欄旁邊的加號，再選通話。</li></ol><a class="btn" href="${WX}">打開微信</a></div>`;
  }

  // ---------- 家人設定 ----------
  let draft="",asking=false; // 正在加入或更改的照片；是否正在問要不要刪除
  let told=""; // 剛完成了甚麼，回到設定時說一次
  function settings(){
    const P=people(),way=k=>`方法${alt(k)?"二":"一"}`;sweep();
    app.innerHTML=top_("#/call","返回聯絡")+`<div class="head"><h1 class="m" tabindex="-1">家人設定</h1><p>這一頁給幫忙設定的家人使用。資料只存在這部手機裏。</p>${told?`<p role="status" class="c-told">${esc(told)}</p>`:""}</div>
    <div class="stack c-pad"><a class="btn" href="#/call/set/new">加入聯絡人</a><a class="btn line" href="#/call/set/paste">貼上聯絡人</a></div>
    ${P.map((x,i)=>`<section class="c-person"><div class="c-who">${picture(face(x.id),x.name)}<h2>${esc(x.name)}<small>${esc(shown(x.tel))}</small></h2></div><div class="c-ways c-two"><a class="btn line" href="#/call/set/${x.id}" aria-label="更改${esc(x.name)}">更改</a>${i?`<button class="btn line" data-p="up" data-id="${x.id}" aria-label="上移${esc(x.name)}">上移</button>`:""}</div></section>`).join("")}
    ${P.length?`<div class="stack c-pad"><p>可以把聯絡人複製成文字，留作備份，或傳給家人。</p><a class="btn line" href="#/call/set/copy">複製聯絡人</a></div>`:""}
    <div class="stack c-pad"><p>如果 WhatsApp 或 YouTube 打不開，可以按下面的按鈕，改用另一個方法，再回到聯絡頁試一試。</p><button class="btn line" data-p="alt" data-k="wa">WhatsApp：${way("wa")}</button><button class="btn line" data-p="alt" data-k="yt">YouTube：${way("yt")}</button><p role="alert" class="c-err"></p></div>`;
    told="";
  }
  // 已刪除的人若仍有照片留下，便清除。讀不到或讀不懂時，甚麼也不清
  function sweep(){
    try{
      const ids=v=>v===null?[]:v.map(x=>x&&x.id),read=k=>JSON.parse(localStorage.getItem("mryy."+k));
      const known=new Set([...ids(read("people")),...ids(JSON.parse(read("bad.people")))]); // 放在一旁的，是原來那段文字，所以要讀兩次
      Object.keys(localStorage).filter(k=>k.startsWith("mryy.face.")&&!known.has(k.slice(10))).forEach(k=>localStorage.removeItem(k));
    }catch(x){console.warn(x)}
  }
  // 刪除了的人，放在一旁的舊資料內也不留
  function forgetPerson(id){
    let old=null;try{old=JSON.parse(store.get("bad.people","null"))}catch(x){old=null} // 讀不懂的，找不到是哪一位
    if(Array.isArray(old)&&old.some(x=>x&&x.id===id))store.set("bad.people",JSON.stringify(old.filter(x=>!(x&&x.id===id))));
  }
  // 聯絡人變成一段文字，可以用訊息傳送。照片太大，不包括在內
  const asText=()=>"每日一頁聯絡人\n"+JSON.stringify(people());
  function copyPage(){
    app.innerHTML=top_("#/call/set","返回設定")+`<div class="head"><h1 class="m" tabindex="-1">複製聯絡人</h1><p>這段文字有各人的姓名和電話，不包括照片。請只傳給信任的家人。</p><p>如果按「複製」沒有反應，可以按住下面的文字，全選，再按「拷貝」。</p></div><div class="stack c-pad"><button class="btn" data-p="copy">複製</button><p role="status" class="c-err"></p><label>聯絡人文字<textarea readonly rows="6">${esc(asText())}</textarea></label></div>`;
  }
  function pastePage(){
    app.innerHTML=top_("#/call/set","返回設定")+`<div class="head"><h1 class="m" tabindex="-1">貼上聯絡人</h1><p>家人用「複製聯絡人」傳來的文字，可以貼在這裏。先在訊息中複製整段，再貼在下面。</p></div><div class="stack c-pad"><label>聯絡人文字<textarea rows="5" autocomplete="off" autocapitalize="off" spellcheck="false"></textarea></label><button class="btn" data-p="read">查看</button><p role="alert" class="c-err"></p><div class="stack" data-new></div></div>`;
  }
  let coming=[],seen="",then=null; // 看過、未加入的聯絡人；看的是哪一段文字；當時手機裏的聯絡人
  const same=(a,b)=>["name","tel","wx"].every(k=>a[k]===b[k])&&a.ways.join()===b.ways.join();
  const about=x=>`${esc(shown(x.tel)||"沒有電話號碼")}（${x.ways.map(w=>WAYS.find(y=>y[0]===w)[1]).join("、")}）`;
  const clearNew=()=>{coming=[];$("[data-new]",app).innerHTML=""};
  function readText(){
    const s=$("textarea",app).value;let v=null;clearNew();
    if(s.length>MOST)return say("文字太長，不是聯絡人文字。");
    try{v=JSON.parse(s.slice(s.indexOf("["),s.lastIndexOf("]")+1))}catch(x){v=null} // 不是聯絡人文字：下面會說明
    if(!Array.isArray(v)||!v.length)return say("這裏只可以貼上由「複製聯絡人」得來的整段文字。自己寫的姓名和電話，請用「加入聯絡人」。");
    seen=s;then=store.raw("people");coming=v.filter((x,i)=>good(x)&&v.findIndex(y=>good(y)&&y.id===x.id)===i).map(({id,name,tel,ways,wx})=>({id,name,tel,ways:[...new Set(ways)],wx}));
    if(!coming.length)return say("這段文字內沒有可以使用的聯絡人。");
    const P=people(),left=v.map((x,i)=>coming.some(y=>x&&y.id===x.id)?"":x&&typeof x.name==="string"&&x.name.slice(0,40)||`第${num(i+1)}位`).filter(Boolean);say("");
    const row=x=>{const now=P.find(p=>p.id===x.id),twin=!now&&x.tel&&P.find(p=>p.tel===x.tel);
      if(!now)return`<li><b>${esc(x.name)}</b><span>${about(x)}</span>${twin?`<span>注意：${esc(twin.name)}已有相同的號碼。</span>`:""}</li>`;
      if(same(now,x))return`<li><b>${esc(x.name)}</b><span>已有這位，沒有改變。</span></li>`;
      return`<li><b>${esc(now.name)}</b><span>現時：${about(now)}</span><span>改為：${x.name===now.name?"":esc(x.name)+"，"}${about(x)}${x.wx===now.wx?"":`，微信名字：${esc(x.wx||"沒有")}`}</span><label class="c-tick"><input type="checkbox" value="${x.id}">改用新的資料</label></li>`};
    $("[data-new]",app).innerHTML=`<h2 class="c-h">請核對姓名和電話</h2>${coming.some(x=>P.some(p=>p.id===x.id&&!same(p,x)))?"<p>已有的人不會自動更改。要改用新的資料，請在那一位打勾。</p>":""}<ul class="c-check">${coming.map(row).join("")}</ul>${left.length?`<p class="c-told">資料不完整或不正確，不會加入：${esc(left.join("、"))}</p>`:""}<button class="btn" data-p="take">儲存</button>`;
    $(".c-h",app).scrollIntoView({block:"start"});
  }
  function take(){
    if($("textarea",app).value!==seen){clearNew();return say("文字已經改變，請再按「查看」。")}
    if(store.raw("people")!==then){clearNew();return say("手機裏的聯絡人剛才改變了，請再按「查看」。")} // 核對過的，才可以寫入
    const P=people(),boxes=[...app.querySelectorAll(".c-check input")],not=x=>boxes.some(b=>b.value===x.id&&!b.checked);let added=0,changed=0;
    coming.forEach(x=>{if(not(x))return;const i=P.findIndex(y=>y.id===x.id);if(i<0){P.push(x);added++}else if(!same(P[i],x)){P[i]=x;changed++}});
    if(P.length>CROWD)return say(`最多可以有${num(CROWD)}位聯絡人。`);
    if((added||changed)&&!keepPeople(P))return say("未能儲存。手機的儲存空間可能已滿。");
    coming=[];told=(added?`已加入${many(added)}聯絡人。`:"")+(changed?`已更改${many(changed)}聯絡人。`:"")+(added||changed?"":"沒有改變。")+(added?"照片要另外加入：按「更改」，再按「選擇照片」，最後按「儲存」。":"");
    location.hash="#/call/set";
  }
  // 頁面上只問需要的：不用微信，便不問微信名字；只有一個方法，便不問哪個最常用
  function sync(f){
    const d=new FormData(f),ways=d.getAll("ways"),typed=d.get("tel").trim(),n=typed?number(typed):"";
    $("[data-first]",f).hidden=ways.length<2;$("[data-wx]",f).hidden=!ways.includes("wx");
    [...f.elements.first.options].forEach(o=>o.hidden=o.disabled=!ways.includes(o.value));
    if(ways.length&&!ways.includes(f.elements.first.value))f.elements.first.value=ways[0];
    $("[data-tel]",f).textContent=n?"完整號碼："+shown(n):typed?"號碼未完整，或不正確。":"";
  }
  // 未儲存的內容也記下：按錯選單，或離開去抄電話號碼，回來時仍在
  // 內容是按那一位當時的資料寫的：那一位後來改變了，便不可再用，否則會放回舊號碼
  let base="";const asNow=id=>{const x=people().find(p=>p.id===id);return x?JSON.stringify(x):""};
  let typing=null,photo=null; // 記憶中的一份；未儲存的照片只留在這裏
  const dropDraft=()=>{try{localStorage.removeItem("mryy.draft")}catch(x){console.warn(x)}};
  const lastDraft=()=>typing||store.get("draft",null);
  function forget(id){const w=lastDraft();if(w&&w.id===id){typing=null;dropDraft()}if(photo&&photo.id===id)photo=null}
  function note(f){
    const d=new FormData(f);typing={id:f.dataset.id||"new",base,name:d.get("name"),tel:d.get("tel"),ways:d.getAll("ways"),first:f.elements.first.value,wx:d.get("wx"),photo:!!photo&&photo.id===(f.dataset.id||"new")};
    const ok=keep("draft",typing);if(!ok)dropDraft(); // 存不到，便不可留下較舊的一份
    $(".c-err",f).textContent=ok?"":"手機的儲存空間可能已滿。關閉前請先按「儲存」。";
  }
  function form(id){
    const x=id==="new"?{id:"",name:"",tel:"",ways:["tel"],wx:""}:people().find(p=>p.id===id);if(!x){location.replace("#/call/set");return}
    base=asNow(id);const w=lastDraft(),old=!!w&&w.id===id&&w.base!==base;if(old)forget(id);const half=!old&&!!w&&w.id===id&&["name","tel","first","wx"].every(k=>typeof w[k]==="string")&&Array.isArray(w.ways);
    draft=half&&photo&&photo.id===id?photo.src:x.id?face(x.id):"";asking=false;const y=half?w:{...x,tel:shown(x.tel),first:x.ways[0]};
    app.innerHTML=top_("#/call/set","取消")+`<div class="head"><h1 class="m" tabindex="-1">${x.id?"更改聯絡人":"加入聯絡人"}</h1>${half?`<p>剛才未儲存的內容仍在這裏。不要的話，請按「取消」。${w.photo===true&&!(photo&&photo.id===id)?"照片要重新選擇。":""}</p>`:old?"<p>這位聯絡人的資料之後改變了，所以未儲存的內容沒有保留。</p>":""}</div>
    <form class="stack c-pad" data-id="${x.id}" novalidate>
      <label>姓名或稱呼<input name="name" maxlength="20" autocomplete="off" value="${esc(y.name)}"></label>
      <label>電話號碼<input name="tel" type="tel" maxlength="40" autocomplete="off" value="${esc(y.tel)}"></label><p data-tel role="status" class="c-tel"></p><p>香港號碼只需寫八個數字。其他地方要先寫 + 和國際區號，例如內地是 +86。</p>
      <fieldset><legend>聯絡方法</legend>${WAYS.map(([k,n])=>`<label class="c-tick"><input type="checkbox" name="ways" value="${k}"${y.ways.includes(k)?" checked":""}>${n}</label>`).join("")}</fieldset>
      <label data-first>最常用的方法<select name="first">${WAYS.map(([k,n])=>`<option value="${k}"${y.first===k?" selected":""}>${n}</option>`).join("")}</select></label>
      <label data-wx>在這部手機的微信上，這個人叫甚麼<input name="wx" maxlength="40" autocomplete="off" value="${esc(y.wx)}"></label>
      <div class="c-photo">${picture(draft,x.name)}<label class="btn line">選擇照片<input type="file" accept="image/*"></label></div>
      <p role="alert" class="c-err"></p>
      <button class="btn">儲存</button>
      ${x.id?`<div class="stack" data-del><button type="button" class="btn line" data-p="del">刪除</button></div>`:""}
    </form>`;
    sync($("form",app));
  }
  const say=t=>{const e=$(".c-err",app);if(!e)return;e.textContent=t;e.scrollIntoView({block:"center"})};
  // 剪成正方形並縮小。重新畫過，照片內藏的地點和日期也不會留下
  async function shrink(file){
    const url=URL.createObjectURL(file);
    try{const i=new Image();i.src=url;await i.decode();const s=Math.min(i.naturalWidth,i.naturalHeight),d=Math.min(s,FACE),c=document.createElement("canvas");c.width=c.height=d;
      c.getContext("2d").drawImage(i,(i.naturalWidth-s)/2,(i.naturalHeight-s)/2,s,s,0,0,d,d);
      for(const q of[.8,.6,.4,.2]){const p=c.toDataURL("image/jpeg",q);if(p.length<BIG||q===.2)return p}}
    finally{URL.revokeObjectURL(url)}
  }
  function save(f){
    const d=new FormData(f),name=d.get("name").trim(),typed=d.get("tel").trim(),tel=typed?number(typed):"",first=d.get("first"),ways=d.getAll("ways").sort((a,b)=>(b===first)-(a===first));
    if(!name)return say("請填寫姓名或稱呼。");
    if(!ways.length)return say("請選擇最少一個聯絡方法。");
    if(tel===null)return say("電話號碼不對。香港號碼是八個數字；其他地方要先寫 + 和國際區號。");
    if(!tel&&ways.some(w=>w!=="wx"))return say("打電話和 WhatsApp 都需要電話號碼。");
    const P=people(),id=f.dataset.id||Date.now().toString(36),x={id,name,tel,ways,wx:d.get("wx").trim()},at=P.findIndex(p=>p.id===id);
    if(at<0&&f.dataset.id)return say("這位聯絡人已經刪除。請按「取消」返回。");
    if(f.dataset.id&&asNow(id)!==base)return say("這位聯絡人的資料剛才改變了。請按「取消」，再按「更改」。");
    if(at<0&&P.length>=CROWD)return say(`最多可以有${num(CROWD)}位聯絡人。`);
    if(at<0)P.push(x);else P[at]=x;
    if(!keepPeople(P))return say("未能儲存。手機的儲存空間可能已滿。");
    const was=face(id);
    if(draft!==was&&!(keep("face."+id,draft)&&(!draft||room()))){keep("face."+id,was);told="姓名和電話已儲存，但照片未能儲存。手機的儲存空間可能已滿。"}
    else told=`已儲存${name}。請返回聯絡，試按這個人的按鈕。`;
    forget(f.dataset.id||"new");location.hash="#/call/set";
  }
  let pick=0; // 只有最後選的一張照片才算
  app.addEventListener("input",e=>{const f=e.target.form;if(e.target.matches("textarea")&&coming.length){clearNew();say("")}if(f&&e.target.type!=="file"){sync(f);note(f)}});
  app.addEventListener("submit",e=>{e.preventDefault();save(e.target)});
  app.addEventListener("change",async e=>{
    if(e.target.type!=="file"||!e.target.files.length)return;const f=e.target.form,turn=++pick,b=$("button:not([type])",f);
    b.disabled=true;b.textContent="正在準備照片";
    try{const p=await shrink(e.target.files[0]);if(!f.isConnected||turn!==pick)return;draft=p;photo={id:f.dataset.id||"new",src:p};note(f);$(".c-face",f).outerHTML=picture(draft,"");say("")}catch(x){console.warn(x);if(f.isConnected&&turn===pick)say("這張照片打不開，請選另一張。")}
    finally{if(turn===pick){b.disabled=false;b.textContent="儲存"}}
  });
  app.addEventListener("click",async e=>{
    if(e.target.closest('.back[href="#/call/set"]')&&$("form",app))forget($("form",app).dataset.id||"new"); // 取消
    const b=e.target.closest("[data-p]");if(!b)return;const{p,id,k}=b.dataset;
    if(p==="sos")emergency();
    if(p==="list"){list();scrollTo(0,0);focusOn("h1");arrive(-1)}
    if(p==="alt"){if(keep("alt."+k,alt(k)?0:1)){settings();focusOn(`[data-k=${k}]`)}else say("未能儲存。手機的儲存空間可能已滿。")}
    if(p==="read")readText();
    if(p==="take")take();
    if(p==="copy"){
      const t=$("textarea",app);let ok=false;
      try{await navigator.clipboard.writeText(t.value);ok=true}
      catch(x){try{t.focus();t.setSelectionRange(0,t.value.length);ok=document.execCommand("copy")}catch(y){console.warn(y)}} // 舊方法作後備；兩樣都不行，下面會說明
      if(t.isConnected)say(ok?"已複製。可以貼在訊息中傳送。":"未能複製。請按上面的說明，自己拷貝文字。")}
    if(p==="up"){const P=people(),i=P.findIndex(x=>x.id===id);if(i>0){P.splice(i-1,0,...P.splice(i,1));if(keepPeople(P)){settings();focusOn(`[data-id="${id}"],[href="#/call/set/${id}"]`)}else say("未能儲存。手機的儲存空間可能已滿。")}}
    if(p==="del"){const f=b.form,who=people().find(x=>x.id===f.dataset.id);
      if(!asking){asking=true;$("[data-del]",f).innerHTML=`<p>真的要刪除${esc(who?who.name:"")}嗎？刪除後要重新輸入。</p><button type="button" class="btn line" data-p="stay">保留</button><button type="button" class="btn line" data-p="del">確定刪除</button>`;focusOn("[data-p=stay]");fresh=performance.now();return}
      if(!keepPeople(people().filter(x=>x.id!==f.dataset.id)))return say("未能刪除，請再試一次。");
      if(!keep("face."+f.dataset.id,""))return say("聯絡人已經刪除，但照片未能清除。");
      forget(f.dataset.id);forgetPerson(f.dataset.id);told="已刪除。";location.hash="#/call/set"}
    if(p==="stay"){asking=false;$("[data-del]",b.form).innerHTML=`<button type="button" class="btn line" data-p="del">刪除</button>`;focusOn("[data-p=del]");fresh=performance.now()}
  });

  // 舊式轉盤電話
  const phoneArt=()=>`<svg viewBox="0 0 200 150" aria-hidden="true"><path d="M46 74h108l26 66H20z" fill="#26140F"/><path d="M8 56c0-34 40-46 92-46s92 12 92 46v14h-46V52H54v18H8z" fill="#26140F"/><path d="M62 52h14v24H62zM124 52h14v24h-14z" fill="#26140F"/><circle cx="100" cy="104" r="31" fill="#FBF3E2"/>${[...Array(10)].map((_,i)=>{const a=(i*30-60)*Math.PI/180;return`<circle cx="${(100+22*Math.cos(a)).toFixed(1)}" cy="${(104+22*Math.sin(a)).toFixed(1)}" r="4.600" fill="#26140F"/>`}).join("")}<circle cx="100" cy="104" r="9" fill="#CA6641"/></svg>`;
  const band=()=>`<a class="band b5" href="#/call"><h2>聯絡</h2><p>致電家人和朋友，看天氣，看影片。</p>${phoneArt()}<span class="btn light">打開</span></a>`;
  function open(b,c){
    b==="wx"?wechat(c):b==="set"?(c==="copy"?copyPage():c==="paste"?pastePage():c?form(c):settings()):list();
  }
  return{open,band,number,shrink,people};
})();
