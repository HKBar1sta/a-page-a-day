// ===== 遊戲共用部分 =====
// 每個遊戲是 GAMES[id]={name,k,draw(),turn(),act(name,dataset),help()}。寫法見 docs/GAMES.md
const GAMES={};
let G=null,helping=false,broken=false;
const timers=new Set();
let pace=1; // 測試時設為 0，電腦不用等
const later=(fn,ms)=>{const t=setTimeout(()=>{timers.delete(t);because("act",()=>guard(fn))},ms*pace);timers.add(t);return t};
const stopTimers=()=>{timers.forEach(clearTimeout);timers.clear()};
const clone=x=>JSON.parse(JSON.stringify(x));

// 一個遊戲的存檔：現在的局面 s、退一步用的舊局面 past、開新一局時留下的上一局 old（連同它的 past）。
// valid(s) 檢查讀回來的局面；不合格的存檔另存一份，再開新一局。
const PAST_KEPT=200,PAST_SAVED=20;
function keeper(id,v,valid,fresh){
  const ok=s=>{try{return!!s&&typeof s==="object"&&valid(s)===true}catch(e){return false}}; // 壞存檔可以是任何東西，檢查時出錯即是不合格
  // 退一步的舊局面要和現在的一局相連；由最近的看起，一斷便不要更早的
  const list=(a,s)=>{const o=[],same=GAMES[id].same;let newer=s;for(const x of(Array.isArray(a)?a:[]).slice(-PAST_SAVED).reverse()){if(!ok(x)||same&&!same(x,newer))break;o.unshift(x);newer=x}return o};
  let seen={raw:null,on:false};
  const k={s:null,past:[],old:null,
    open(a){if(k.s)return;const d=store.get("g."+id,null);
      if(d&&d.v===v&&ok(d.s)){k.s=d.s;k.past=list(d.past,d.s);k.old=d.old&&ok(d.old.s)?{s:d.old.s,past:list(d.old.past,d.old.s)}:null}
      else{const raw=store.raw("g."+id);if(raw!==null)store.set("bad."+id,d||raw);k.s=fresh(a);k.save()}},
    save(){store.set("g."+id,{v,s:k.s,past:k.past.slice(-PAST_SAVED),old:k.old&&{s:k.old.s,past:k.old.past.slice(-PAST_SAVED)}})},
    // 玩家每次作決定、改動局面之前叫一次
    mark(){k.past.push(clone(k.s));if(k.past.length>PAST_KEPT)k.past.shift();k.old=null;k.s.started=true},
    undo(){if(!k.past.length)return false;stopTimers();k.s=k.past.pop();k.save();return true},
    // 上一局留到新一局的第一步為止。未走一步便再開新局，仍留着原來那一局
    restart(a){stopTimers();if(k.s&&k.s.started&&!k.s.over)k.old={s:clone(k.s),past:k.past};else if(k.s&&k.s.over)k.old=null;k.s=fresh(a);k.past=[];k.save()},
    // 有沒有未玩完的一局。未打開過的，看存檔是否合格；同一份存檔只看一次
    unfinished(){let s=k.s;if(!s){const raw=store.raw("g."+id);if(raw!==seen.raw){const d=store.get("g."+id,null);seen={raw,on:!!(d&&d.v===v&&ok(d.s)&&d.s.started&&!d.s.over)}}return seen.on}return!!s.started&&!s.over},
    drop(){k.s=null;k.past=[];k.old=null}, // 另一個分頁改了存檔：下次重新讀
    canReturn:()=>!!k.old,
    giveBack(){if(!k.old)return false;stopTimers();k.s=k.old.s;k.past=k.old.past;k.old=null;k.save();return true}};
  return k;
}
// 有沒有未玩完的一局（首頁和遊戲頁用來寫「繼續上一局」）
const unfinished=id=>GAMES[id].k.unfinished();
// 同一頁在另一個分頁打開並玩過：正在看着便立即換上最新的局面，否則等到再看到這頁時才換
let stale=false;
addEventListener("storage",e=>{for(const id in GAMES)if(e.key===null||e.key==="mryy.g."+id){GAMES[id].k.drop();if(G===id){stopTimers();stale=true;if(!document.hidden)renew()}}});
const renew=()=>{stale=false;openGame(G)};
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&G&&stale)renew()});

// 標題字型的 D 像「口」字，所以用明體
const heading=()=>GAMES[G].name.replace("D",`<span class="ming">D</span>`);
// 換上新畫面，但保留鍵盤和讀屏的位置
function paint(html){
  const f=document.activeElement,d=f&&f.dataset||{},k=d.g?`[data-g="${d.g}"]${d.i!==undefined?`[data-i="${d.i}"]`:""}`:d.act?`[data-act="${d.act}"]`:null;
  app.innerHTML=html;const n=k&&$(k);if(n)n.focus({preventScroll:true});
}
// 遊戲畫面。o={msg,board,bar:[pbtn(...)],bar2,cls}。msg 和 board 是本頁自己寫的 HTML，不可放入外來文字
const pbtn=(g,label,o={})=>`<button class="pb${o.main?" main":""}" data-g="${g}"${o.i!==undefined?` data-i="${o.i}"`:""}${o.off?' aria-disabled="true"':""}>${label}</button>`;
const bar=b=>b&&b.length?`<div class="pbar">${b.join("")}</div>`:"";
function play(o){
  const cls=`play p-${G} ${o.cls||""}`.trim(),bars=bar(o.bar2)+bar(o.bar),old=$("#app>.play");
  if(old&&old.className===cls&&!helping){ // 同一個遊戲：只換內容，保留捲動位置和讀屏的訊息欄
    const f=document.activeElement,d=f&&f.dataset&&f.dataset.g?f.dataset:null,key=d&&`[data-g="${d.g}"]${d.i!==undefined?`[data-i="${d.i}"]`:""}`,m=$(".pmsg"),b=$(".pboard"),y=b.scrollTop;
    remember();if(m.innerHTML!==o.msg){m.innerHTML=o.msg;if(cause)appear(m,LIFT,.7)}b.innerHTML=o.board;b.scrollTop=y;$(".pbars").innerHTML=bars;
    if(key){const n=$(key)||$(".pbars button")||$("h1");n&&n.focus({preventScroll:true})}
    return}
  paint(`<div class="${cls}"><div class="ptop"><button class="back" data-g="_leave">返回</button><h1 tabindex="-1">${heading()}</h1><button class="size" data-g="_help">說明</button></div>
  <p class="pmsg" role="status">${o.msg}</p><div class="pboard">${o.board}</div><div class="pbars">${bars}</div></div>`);
  if(cause){remember();fresh=performance.now();appear($(".pboard"),TURN,.35)}
}
// o={won,title,body,extra}：title 一句話；body 可放番數等；extra 是另一個按鈕
function finished(o){
  play({cls:"end",msg:o.msg||"",board:`<div class="done">${o.won?`<div class="seal" aria-hidden="true">好</div>`:""}<h2>${o.title}</h2>${o.body||""}<div class="stack"><button class="btn" data-g="new">再玩一局</button>${o.extra||""}<a class="btn line" href="#/game">返回遊戲</a></div></div>`});
}
// 棋盤最多可以放多大：w、h 是以棋盤單位計的闊和高；回傳每單位多少像素
function fit(w,h,min=0){
  const b=$(".pboard");if(!b)return min;const r=b.getBoundingClientRect(),c=getComputedStyle(b);
  return Math.max(min,Math.min((r.width-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight))/w,(r.height-parseFloat(c.paddingTop)-parseFloat(c.paddingBottom))/h));
}

// ---------- 進入、離開和按鈕 ----------
// 遊戲出錯時不可拖垮整頁：說一句話，並留一條回去的路
function guard(fn){
  try{fn()}catch(e){console.error(e);broken=true;stopTimers();
    paint(`<div class="play"><div class="ptop"><button class="back" data-g="_leave">返回</button><h1 tabindex="-1">${heading()}</h1><span></span></div><div class="pboard"><div class="done"><h2>這一局出了問題</h2><p>請開新一局。其他遊戲和故事不受影響。</p><div class="stack"><button class="btn" data-g="new">開新一局</button><a class="btn line" href="#/game">返回遊戲</a></div></div></div></div>`)}
}
const refresh=()=>guard(()=>{if(stale){renew();return}stopTimers();helping?drawHelp():(GAMES[G].draw(),GAMES[G].turn&&GAMES[G].turn())});
function drawHelp(){
  paint(`<div class="play helping"><div class="ptop"><button class="back" data-g="_close">返回</button><h1 tabindex="-1">${heading()}</h1>${sizeBtn()}</div><div class="phelp">${GAMES[G].help()}<button class="btn" data-g="_close">明白了</button></div></div>`);
}
function openGame(id,arg){cause="";stopTimers();G=id;helping=broken=stale=false;guard(()=>GAMES[id].k.open(arg));if(!broken)refresh()}
function leaveGame(){stopTimers();G=null;helping=false}
const gameTap=(g,data)=>because(g==="undo"?"back":g==="new"||g==="fresh"?"deal":g==="old"||g[0]==="_"?"":"act",()=>tapped_(g,data));
function tapped_(g,data){
  const m=GAMES[G];
  if(g==="_leave"){goal=from;menu=false;location.hash=from;return}
  if(stale){renew();return}
  if(g==="_help"||g==="_close"){stopTimers();helping=g==="_help";refresh();scrollTo(0,0);const h=$("h1");if(h)h.focus({preventScroll:true});arrive(0);return}
  guard(()=>{
    if(g==="new"){broken=false;m.k.restart(data.i)}
    else if(g==="undo"){if(!m.k.undo())return}
    else if(g==="old"){if(!m.k.giveBack())return}
    else{m.act(g,data);return}
    refresh()});
}

// ---------- 撲克牌：c = "3d"（點數 3-9 T J Q K A 2，花色 d c h s） ----------
const SUIT={d:"階磚",c:"梅花",h:"紅心",s:"葵扇"};
const cardRank=c=>c[0]==="T"?"10":c[0];
const cardName=c=>SUIT[c[1]]+({T:"十",J:"J",Q:"Q",K:"K",A:"A"}[c[0]]||num(+c[0]));
const SUITP={d:"M12 1L21 13L12 25L3 13z",h:"M12 24C4 17 1 13 1 8.500C1 4.500 4 2 7 2C9.500 2 11.200 3.400 12 5.500C12.800 3.400 14.500 2 17 2C20 2 23 4.500 23 8.500C23 13 20 17 12 24z",
  s:"M12 1C20 8 23 11.500 23 15.500C23 19 20.500 21 17.800 21C15.800 21 14 20 13 18.500L15.500 25H8.500L11 18.500C10 20 8.200 21 6.200 21C3.500 21 1 19 1 15.500C1 11.500 4 8 12 1z",
  c:"M12 1A5.600 5.600 0 0 1 16.600 9.800A5.600 5.600 0 1 1 13 17.500L15.500 25H8.500L11 17.500A5.600 5.600 0 1 1 7.400 9.800A5.600 5.600 0 0 1 12 1z"};
function card(c){
  const col=c[1]==="d"||c[1]==="h"?"#A2362B":"#26140F",r=cardRank(c);
  return`<svg viewBox="0 0 60 84" aria-hidden="true"><rect x="1" y="1" width="58" height="82" rx="5" fill="#FBF3E2" stroke="#26140F" stroke-width="1.500"/><text x="${r==="10"?19:16}" y="32" text-anchor="middle" font-family="BodoniD,MingD,serif" font-weight="700" font-size="34"${r==="10"?' textLength="31" lengthAdjust="spacingAndGlyphs"':""} fill="${col}">${r}</text><path d="${SUITP[c[1]]}" fill="${col}" transform="translate(24 42) scale(1.350)"/></svg>`;
}

// ---------- 天九牌：d = "65"（上下兩半的點數）。一點和四點是紅色；兩點並排，靠近牌的一端；天牌（66）紅白各半 ----------
function domino(d,back){
  const W="#FBF3E2",R="#E0705A",base=`<rect x="1" y="1" width="58" height="118" rx="7" fill="#26140F" stroke="#F3E9D6" stroke-width="1.500"/>`;
  if(back)return`<svg viewBox="0 0 60 120" aria-hidden="true">${base}<rect x="9" y="9" width="42" height="102" rx="3" fill="none" stroke="#E0975A" stroke-width="2"/><path d="M30 38L46 60L30 82L14 60zM30 49L38 60L30 71L22 60z" fill="none" stroke="#E0975A" stroke-width="2"/></svg>`;
  const at={1:[[30,30]],2:[[18,17],[42,17]],3:[[17,15],[30,30],[43,45]],4:[[18,18],[42,18],[18,42],[42,42]],5:[[16,15],[44,15],[30,30],[16,45],[44,45]],6:[[18,13],[42,13],[18,30],[42,30],[18,47],[42,47]]};
  const half=(n,y0)=>at[n].map(([x,y])=>`<circle cx="${x}" cy="${n===2&&y0?120-y:y+y0}" r="${n===1?10:n===4?8:6.800}" fill="${n===1||n===4||(d==="66"&&x<30)?R:W}"/>`).join("");
  return`<svg viewBox="0 0 60 120" aria-hidden="true">${base}${half(+d[0],0)}${half(+d[1],60)}</svg>`;
}
// 給一張牌的圖加上名稱，動畫才認得它（見 docs/GAMES.md）
const named=(svg,m,from)=>svg.replace("<svg ",`<svg data-m="${m}"${from?` data-from="${from}"`:""} `);
// 文字中間的花色小圖（字型沒有花色符號）
const suitMark=x=>`<svg class="suit" viewBox="0 0 24 26" role="img" aria-label="${SUIT[x]}"><path d="${SUITP[x]}" fill="${x==="d"||x==="h"?"#A2362B":"#26140F"}"/></svg>`;
