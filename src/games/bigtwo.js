// ===== 鋤大D ===== 規則：docs/RULES.md 第一部分的 Default
{
// 座位：0 是玩家，1 下家（右），2 對家，3 上家（左）。逆時針出牌，所以下一位是座位加一
const WHO=["你","下家","對家","上家"];
const RANKS="3456789TJQKA2",SUITS="dchs"; // 都是由小到大
const DECK=[...RANKS].flatMap(r=>[...SUITS].map(x=>r+x));
const value=c=>RANKS.indexOf(c[0])*4+SUITS.indexOf(c[1]);
const rankOf=c=>value(c)>>2,suitOf=c=>value(c)&3;
const low=(a,b)=>value(a)-value(b);
// 蛇由小到大：34567 …… 10JQKA、23456、A2345
const SNAKES=[...Array.from({length:8},(_,i)=>RANKS.slice(i,i+5)),"34562","345A2"];
const NAME={single:"單張",pair:"一對",triple:"三條",snake:"蛇",flush:"花",full:"俘虜",four:"四條",royal:"同花順"};
const FIVES=["snake","flush","full","four","royal"]; // 由小到大

// ---------- 牌型和比較 ----------
// 回傳 {type,key}；key 逐個數字比較，大的贏。不成牌型回傳 null。byFlush：1 是鬥花色，0 是鬥點數
function classify(cards,byFlush=0){
  const s=[...cards].sort(low),n=s.length,top=s[n-1],r=s.map(rankOf);
  if(n===1)return{type:"single",key:[value(top)]};
  if((n===2||n===3)&&r[0]===r[n-1])return{type:n===2?"pair":"triple",key:n===2?[value(top)]:[r[0]]};
  if(n!==5)return null;
  const same=s.every(c=>c[1]===s[0][1]),snake=SNAKES.indexOf(s.map(c=>c[0]).join("")),five=(type,...k)=>({type,key:[FIVES.indexOf(type),...k]});
  if(snake>=0)return same?five("royal",snake,suitOf(top)):five("snake",snake,suitOf(top)); // A2345 和 23456 以 2 為最大的一張
  if(same){const down=[...r].reverse();return byFlush?five("flush",suitOf(top),...down):five("flush",...down,suitOf(top))}
  // 排好次序後，第三張一定屬於三條或四條
  const many=r.filter(x=>x===r[2]).length,kinds=new Set(r).size;
  if(kinds===2)return many===4?five("four",r[2]):five("full",r[2]);
  return null;
}
function beats(a,b,byFlush){
  if(a.length!==b.length)return false;
  const x=classify(a,byFlush),y=classify(b,byFlush);if(!x||!y)return false;
  const i=x.key.findIndex((v,j)=>v!==y.key[j]);return i>=0&&x.key[i]>y.key[i];
}
const pick=(a,n)=>n===0?[[]]:a.flatMap((c,i)=>pick(a.slice(i+1),n-1).map(p=>[c,...p]));
// 手上所有五張的牌型，每組只出現一次
function fives(hand){
  const by={},suits={};hand.forEach(c=>{(by[c[0]]=by[c[0]]||[]).push(c);(suits[c[1]]=suits[c[1]]||[]).push(c)});
  const out=[],groups=Object.values(by);
  for(const q of SNAKES)if([...q].every(r=>by[r]))out.push(...[...q].reduce((ps,r)=>ps.flatMap(p=>by[r].map(c=>[...p,c])),[[]]));
  for(const x of Object.values(suits))if(x.length>4)out.push(...pick(x,5).filter(p=>classify(p).type==="flush"));
  for(const a of groups){
    if(a.length>2)for(const t of pick(a,3))for(const b of groups)if(b!==a&&b.length>1)out.push(...pick(b,2).map(p=>[...t,...p]));
    if(a.length===4)out.push(...hand.filter(c=>c[0]!==a[0][0]).map(c=>[...a,c]));
  }
  return out;
}
function sets(hand){ // 單張、對子、三條
  const by={};hand.forEach(c=>(by[c[0]]=by[c[0]]||[]).push(c));
  return[...hand.map(c=>[c]),...Object.values(by).flatMap(a=>[...pick(a,2),...pick(a,3)])];
}
const hasCombo=hand=>new Set(hand.map(c=>c[0])).size<hand.length||fives(hand).length>0;

// ---------- 牌局：由派牌和每一手的紀錄重新推算，存檔就不會自相矛盾 ----------
function table(s,upto=s.log.length){
  const t={hands:s.dealt.map(h=>[...h]),turn:s.leader,play:null,last:[null,null,null,null],passes:0,winner:null};
  for(let i=0;i<upto;i++)move(t,s.log[i]);
  return t;
}
function move(t,cards){ // cards 是空的，即是過
  const p=t.turn;t.last[p]=cards;t.turn=(p+1)%4;
  if(cards.length){t.hands[p]=t.hands[p].filter(c=>!cards.includes(c));t.play={by:p,cards};t.passes=0;if(!t.hands[p].length)t.winner=p}
  else if(++t.passes===3){t.play=null;t.passes=0;t.last=[null,null,null,null]} // 三家都過，由出牌的人再出
}
// 一個座位看得見的東西：自己的手牌、各家張數、出過的牌。電腦和提示只得到這些
function view(s,seat,t=table(s)){
  return{seat,hand:[...t.hands[seat]],counts:t.hands.map(h=>h.length),play:t.play,last:[...t.last],log:s.log.map(m=>[...m]),leader:s.leader,opening:s.first&&!s.log.some(m=>m.length),byFlush:s.flush};
}
// 不可以出的原因；可以出便是空字串
function why(v,cards){
  const n=cards.length,need=v.play?v.play.cards.length:0;
  if(!n)return"請先點選要出的牌。";
  if(need&&n!==need)return{1:"要出一張牌。",2:"要出一對，即是兩張。",3:"要出三條，即是三張。",5:"要出五張牌。"}[need]+"不想出，請按「過」。";
  const kind=classify(cards,v.byFlush);
  if(!kind)return n===2?"這兩張不是一對。":n===3?"這三張不是三條。":n===4?"不可以只出四張。四條要多帶一張牌。":n===5?"這五張不成牌型。可以出蛇、花、俘虜、四條或同花順。":"最多出五張牌。";
  if(v.opening&&!cards.includes("3d"))return"第一手要有階磚三。";
  if(need&&!beats(cards,v.play.cards,v.byFlush))return{1:"這張牌不夠大。",2:"這對牌不夠大。",3:"這三條不夠大。",5:`這手${NAME[kind.type]}不夠大。`}[need]+`要大過${v.play.by===0?"你":WHO[v.play.by]}出的牌。`;
  if(n===1&&v.counts[(v.seat+1)%4]===1){ // 頂大
    const next=v.seat===0?"下家":"下一家";
    if(!need&&hasCombo(v.hand))return next+"只剩一張，請不要出單張，出一對或以上的牌。";
    if(v.hand.some(c=>low(c,cards[0])>0))return next+"只剩一張，單張要出最大的。";
  }
  return"";
}
function legal(v){
  const need=v.play?v.play.cards.length:0,all=[...(need===5?[]:sets(v.hand)),...(need&&need<5?[]:fives(v.hand))];
  return all.filter(p=>!why(v,p));
}

// ---------- 電腦的打法 ----------
// 估計一手牌還有多難出完：分成一組一組，每組越小越難出。對子和五張牌自然會留在一起，二會留到最後
const single=r=>1.15-.075*r,pair=r=>1.05-.065*r,triple=r=>.85-.05*r;
function fiveCost(p){const k=classify(p);return{snake:.8-.02*k.key[1],flush:.6,full:.5-.02*k.key[1],four:.2,royal:.1}[k.type]}
function burden(hand){
  if(!hand.length)return 0;
  const n={};hand.forEach(c=>{const r=rankOf(c);n[r]=(n[r]||0)+1});
  let best=0;for(const r in n)best+=n[r]===1?single(+r):n[r]===2?pair(+r):n[r]===3?triple(+r):triple(+r)+single(+r);
  if(hand.length>4)for(const p of fives(hand))best=Math.min(best,fiveCost(p)+burden(hand.filter(c=>!p.includes(c))));
  return best;
}
// 可以出的牌，最好的排在最前
function ranked(v){
  const now=burden(v.hand),others=v.counts.filter((_,i)=>i!==v.seat);
  return legal(v).map(p=>{
    const n=p.length,rest=v.hand.filter(c=>!p.includes(c));let gain=now-burden(rest);
    if(!v.play){gain+=.1*n;if(others.includes(n))gain-=.6} // 帶頭時多出幾張，並避開別人剛好可以出完的張數
    if(n===1&&others.includes(1))gain=.1*rankOf(p[0])-(v.play?0:.6); // 有人剩一張：單張要大
    if(!rest.length)gain=99;
    return{p,gain};
  }).sort((a,b)=>b.gain-a.gain||low(a.p[0],b.p[0]));
}
function decide(v){ // 回傳要出的牌，空的即是過
  const best=ranked(v)[0];if(!best)return[];
  if(!v.play)return best.p;
  const least=Math.min(...v.counts.filter((_,i)=>i!==v.seat));
  const worth=least<3?-.4:least<5||v.hand.length<6?0:.3; // 平時不為小牌拆對或用二；有人快出完便要攔
  return best.gain>=worth?best.p:[];
}

// ---------- 開局和存檔 ----------
function fresh(){
  const o=k.s,d=shuf(DECK),dealt=[0,1,2,3].map(i=>d.slice(i*13,i*13+13)),won=o&&o.over?table(o).winner:null;
  const first=won===null&&(!o||o.first),leader=won!==null?won:first?dealt.findIndex(h=>h.includes("3d")):o.leader;
  const next=o?o.next:0,me=leader===0;
  return{dealt,leader,first,log:[],sel:[],sort:o?o.sort:"rank",flush:next,next,started:false,over:false,
    msg:first?(me?"你有階磚三，由你先出。第一手要有階磚三。":`${WHO[leader]}有階磚三，由${WHO[leader]}先出。`):me?"上一局你先出完，這一局由你先出。":`這一局由${WHO[leader]}先出。`};
}
function valid(s){
  const subset=(a,b)=>Array.isArray(a)&&new Set(a).size===a.length&&a.every(c=>b.includes(c));
  if(!Array.isArray(s.dealt)||s.dealt.length!==4||!s.dealt.every(h=>Array.isArray(h)&&h.length===13)||!subset(s.dealt.flat(),DECK))return false;
  if(![0,1,2,3].includes(s.leader)||typeof s.first!=="boolean"||s.first&&!s.dealt[s.leader].includes("3d"))return false;
  if(!["rank","suit"].includes(s.sort)||![0,1].includes(s.flush)||![0,1].includes(s.next)||typeof s.over!=="boolean"||typeof s.started!=="boolean")return false;
  if(typeof s.msg!=="string"||s.msg.length>120||/[<>&"]/.test(s.msg)||!Array.isArray(s.log)||s.log.length>220)return false; // msg 會放進 HTML
  const t=table(s,0);
  for(let i=0;i<s.log.length;i++){
    const m=s.log[i];if(!Array.isArray(m)||t.winner!==null)return false;
    if(m.length?!subset(m,t.hands[t.turn])||why(view({...s,log:s.log.slice(0,i)},t.turn,t),m)!=="":!t.play)return false;
    move(t,m);
  }
  return s.over===(t.winner!==null)&&subset(s.sel,t.hands[0]);
}
const k=keeper("bigtwo",1,valid,fresh);

// ---------- 說話 ----------
const count=n=>n===2?"兩":num(n); // 量詞之前用「兩」
const rankWord=c=>cardName(c).slice(2); // 去掉花色
function called(cards){const t=classify(cards).type;return t==="single"?cardName(cards[0]):t==="pair"||t==="triple"?NAME[t]+rankWord(cards[0]):NAME[t]}
function told(p,cards,t){ // 出完一手之後的一句話
  if(t.winner!==null)return"";
  const did=cards.length?`${WHO[p]}出了${called(cards)}`:`${WHO[p]}過`;
  if(!t.play)return t.turn===0?`${did}。大家都過了，由你隨意出牌。`:`${did}。由${WHO[t.turn]}再出。`;
  const left=cards.length&&t.hands[p].length===1?`，${p?"":"你"}只剩一張牌`:"";
  return`${did}${left}。輪到${WHO[t.turn]}。`;
}
function put(cards){ // 輪到的人出牌或過
  const s=k.s,p=table(s).turn;s.log.push(cards);const t=table(s);
  s.sel=s.sel.filter(c=>t.hands[0].includes(c));s.over=t.winner!==null;s.msg=told(p,cards,t);
  k.save();refresh();
}

// ---------- 畫面 ----------
const mini=c=>`<svg class="bt-mini" viewBox="0 0 36 60" aria-hidden="true"><rect x="1" y="1" width="34" height="58" rx="4" fill="#FBF3E2"/><text x="18" y="30" text-anchor="middle" font-family="BodoniD,Didot,MingD,serif" font-weight="700" font-size="${c[0]==="T"?26:31}" fill="${suitOf(c)%2?"#26140F":"#A2362B"}">${cardRank(c)}</text><path d="${SUITP[c[1]]}" fill="${suitOf(c)%2?"#26140F":"#A2362B"}" transform="translate(8.400 34) scale(.8)"/></svg>`;
const minis=cards=>`<span class="bt-minis" role="img" aria-label="${cards.map(cardName).join("、")}">${[...cards].sort(low).map(mini).join("")}</span>`;
const bySuit=(a,b)=>suitOf(a)-suitOf(b)||low(a,b);
function seat(p,t){
  const n=t.hands[p].length,now=t.turn===p,l=t.last[p];
  return`<li class="${now?"now ":""}${n===1?"one":""}"><p><span class="v">${WHO[p]}</span><b>${n}</b><span>張</span></p>${now?`<i>想牌中</i>`:l?l.length?minis(l):`<i>過</i>`:`<i>未出牌</i>`}</li>`;
}
const SUITROW=[...SUITS].map(x=>`<li><svg viewBox="0 0 24 26" aria-hidden="true"><path d="${SUITP[x]}"/></svg><span>${SUIT[x]}</span></li>`).join("");
function middle(s,t,moved){
  if(!t.play)return`<div class="bt-mid open"><p><b>${s.log.length?"新一輪":"開局"}</b><span>${s.first&&!s.log.length?"第一手<br>要有階磚三":t.turn?`由${WHO[t.turn]}出牌`:"由你<br>隨意出牌"}</span></p><div class="bt-order"><p>花色由小到大</p><ol>${SUITROW}</ol></div></div>`;
  const{by,cards}=t.play,own=[...cards].sort(low);
  return`<div class="bt-mid${moved?" from"+by:""}"><p><span>${WHO[by]}出</span><b>${NAME[classify(cards).type]}</b></p><div class="bt-play" role="img" aria-label="${own.map(cardName).join("、")}">${own.map(card).join("")}</div></div>`;
}
const CLOTH=`<svg class="bt-cloth" viewBox="0 0 390 470" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path d="${SUITP.s}" transform="translate(196 -36) rotate(9) scale(9.500)"/><path d="${SUITP.h}" transform="translate(-70 226) rotate(-9) scale(11)"/></svg>`;
let shown=-1; // 上次畫到第幾手，只有新出的牌才會滑入
function draw(){
  const s=k.s,t=table(s);if(s.over)return ending(s,t);
  const mine=t.turn===0,v=view(s,0,t),hand=[...t.hands[0]].sort(s.sort==="suit"?bySuit:low),n=hand.length,news=shown!==s.log.length,moved=shown>=0&&s.log.length===shown+1&&s.log[shown].length>0;shown=s.log.length;
  const cols=n>7?Math.ceil(n/2):n;
  play({msg:s.msg,board:`<div class="bt">${CLOTH}<ul class="bt-seats">${[3,2,1].map(p=>seat(p,t)).join("")}</ul>${middle(s,t,moved)}
<div class="bt-me${mine?" now":""}"><b>${mine?"輪到你":"你的牌"}</b><button data-g="sort">排列：${s.sort==="suit"?"花色":"點數"}</button></div>
<div class="bt-hand" role="group" aria-label="你的牌，${count(n)}張">${[hand.slice(0,cols),hand.slice(cols)].map(row=>row.length?`<div>${row.map(c=>`<button data-g="card" data-i="${c}" aria-label="${cardName(c)}" aria-pressed="${s.sel.includes(c)}">${card(c)}</button>`).join("")}</div>`:"").join("")}</div></div>`,
    bar:[pbtn("play","出牌",{main:mine&&!why(v,s.sel),off:!mine||!!why(v,s.sel)}),pbtn("pass","過",{off:!mine||!t.play}),pbtn("hint","提示",{off:!mine}),
      !k.past.length&&k.canReturn()?pbtn("old","上一局"):pbtn("undo","退一步",{off:!k.past.length})]});
  size(n,news);
}
// 牌的大小：手牌盡量大，但先留位置給台面。十三張和八張一樣大，剩七張以下排成一行
function size(n,news){
  const b=$(".pboard"),tight=b.clientHeight<460;$(".bt").classList.toggle("tight",tight);
  const rem=parseFloat(getComputedStyle(document.documentElement).fontSize),gap=4,lift=tight?12:.8*rem,mid=Math.max(tight?68:Math.min(5.2*rem,96),$(".bt-mid>p").offsetHeight+.4*rem),wide=b.clientWidth-8,set=(name,x)=>b.style.setProperty(name,Math.floor(x*10)/10+"px");
  const other=$(".bt-seats").offsetHeight+$(".bt-me").offsetHeight+mid+.4*rem+2;
  const full=Math.min(64,wide/7-gap),w=Math.max(Math.min(full,41),Math.min(full,((b.clientHeight-other)/2-lift)/1.4)),area=2*(w*1.4+lift);
  set("--area",area+gap);set("--mid",mid);set("--lift",lift);
  set("--cw",n>7?w:Math.min(1.45*w,wide/n-gap,(area-lift)/1.4)); // 每張牌左右各多兩點，也可以按
  if(news)b.scrollTop=b.scrollHeight; // 放不下時，每一手之後都先讓她看見自己的牌
  const p=$(".bt-play");if(p){const c=p.childElementCount;set("--pw",Math.min(76,(p.clientHeight-2)/1.4,(p.clientWidth-(c-1)*gap)/c))}
}
function ending(s,t){
  shown=-1;const w=t.winner,last=[...s.log[s.log.length-1]].sort(low);
  finished({won:w===0,title:w===0?"你先出完牌":`這一局由<span style="display:inline-block">${WHO[w]}先出完</span>`,
    body:`<div class="bt-end"><div><p>${WHO[w]}最後出了${called(last)}</p>${minis(last)}</div>${[3,2,1,0].filter(p=>p!==w).map(p=>`<div><p>${WHO[p]}還有${count(t.hands[p].length)}張</p>${minis(t.hands[p])}</div>`).join("")}</div>`,
    extra:k.past.length?`<button class="btn line" data-g="undo">退一步</button>`:""});
}

// ---------- 輪流和按鈕 ----------
function turn(){
  const s=k.s,t=table(s);if(s.over||t.turn===0)return;
  const n=s.log.length;
  later(()=>{const now=table(k.s);if(k.s.log.length===n&&now.turn===t.turn&&now.winner===null)put(decide(view(k.s,t.turn,now)))},700); // 萬一有兩個計時器，也只走一步
}
const only=msg=>{if(msg!==undefined)k.s.msg=msg;k.save();draw()}; // 只換畫面，不動正在等的電腦
function chosen(v,sel){ // 每次點牌之後說的話
  if(!sel.length)return v.play?`請出牌，或者按「過」。`:"請點選要出的牌。";
  const need=v.play?v.play.cards.length:0,kind=classify(sel,v.byFlush),no=why(v,sel);
  if(!no)return`${called(sel)}，可以出牌。`;
  return kind&&(!need||need===sel.length)||sel.length===need||sel.length>5?no:`已選${count(sel.length)}張牌。`;
}
// 玩家的選擇不屬於某一步：退一步或返回上一局之後也不變
const prefer=(name,x)=>[k.s,...k.past,...(k.old?[k.old.s,...k.old.past]:[])].forEach(s=>{s[name]=x});
function act(name,d){
  const s=k.s,t=table(s),v=view(s,0,t),mine=t.turn===0;
  if(name==="flush"){prefer("next",d.i==="1"?1:0);if(!s.log.length)s.flush=s.next;k.save();refresh();return}
  if(name==="fresh"){k.restart();helping=false;refresh();return}
  if(s.over)return;
  if(name==="sort"){prefer("sort",s.sort==="suit"?"rank":"suit");only();return}
  if(name==="card"){
    if(!v.hand.includes(d.i))return;
    s.sel=s.sel.includes(d.i)?s.sel.filter(c=>c!==d.i):[...s.sel,d.i];
    only(mine?chosen(v,s.sel):undefined);return}
  if(!mine){only(`還未輪到你，${WHO[t.turn]}正在想牌。`);return}
  if(name==="play"){const no=why(v,s.sel);if(no){only(no);return}k.mark();put([...s.sel].sort(low));return}
  if(name==="pass"){if(!t.play){only("這一輪由你先出，不可以過。");return}k.mark();s.sel=[];put([]);return}
  if(name==="hint"){
    const all=ranked(v).map(x=>x.p),key=p=>[...p].sort(low).join(),at=all.findIndex(p=>key(p)===key(s.sel));
    if(!all.length){s.sel=[];only("沒有牌可以出，請按「過」。");return}
    s.sel=all[(at+1)%all.length];only(`可以出${called(s.sel)}。${all.length>1?"再按提示，看另一個出法。":""}`)}
}
const help=()=>`<div class="pick" role="group" aria-label="花的比較方法"><button data-g="flush" data-i="0" aria-pressed="${k.s.next===0}">花鬥點數</button><button data-g="flush" data-i="1" aria-pressed="${k.s.next===1}">花鬥花色</button></div>
<p>${k.s.next===k.s.flush?"這一局用這個方法比較。":"由下一局開始用這個方法。"}</p>
<h2>怎樣玩</h2><p>四個人，每人十三張牌，最先出完的人勝出。由你的右邊，即下家，順序輪流。</p>
<ul><li>點一下牌，牌會升起；再點一下便放下。選好後按「出牌」。</li><li>要出同樣張數而更大的牌。不想出可以按「過」，再輪到你時仍可以出。</li><li>其他三家都過，便由最後出牌的人隨意再出。</li><li>第一局由有階磚三的人先出，第一手要有階磚三。以後由上一局勝出的人先出。</li></ul>
<h2>大小</h2><p>點數由大到小：2、A、K、Q、J、10、9、8、7、6、5、4、3。</p><p>點數相同便比花色，由大到小：葵扇、紅心、梅花、階磚。</p>
<h2>可以出的牌</h2><ul><li>單張、一對、三條。</li><li>五張牌，由小到大：蛇、花、俘虜、四條、同花順。</li><li>蛇：五張點數相連。最大是 A2345，其次是 23456，然後是 10JQKA，最小是 34567。JQKA2 不算蛇。</li><li>花：五張花色相同。${k.s.next?"先比花色，花色相同再比點數。":"先比最大一張的點數，相同再比下一張；五張點數都相同才比花色。"}</li><li>俘虜：三條帶一對，比三條的點數。</li><li>四條：四張點數相同，再帶任何一張。</li><li>同花順：花色相同的蛇。</li></ul>
<h2>下家只剩一張</h2><p>這時不可以隨便放走下家。跟單張，要出手上最大的一張，也可以過。由你先出時，有一對或以上便不可以出單張；沒有的話，要出最大的一張。電腦也要守這個規矩。</p>
<button class="btn line" data-g="fresh">開新一局</button>`;

// 舊局面 a 是否和 b 同一局，而且在它之前
const same=(a,b)=>a.leader===b.leader&&JSON.stringify(a.dealt)===JSON.stringify(b.dealt)&&a.log.length<=b.log.length&&JSON.stringify(a.log)===JSON.stringify(b.log.slice(0,a.log.length));

GAMES.bigtwo={same,name:"鋤大D",k,draw,turn,act,help,lib:{DECK,classify,beats,fives,legal,why,view,table,move,decide,ranked,valid,put}};
}
