// ===== 疊牌：找出兩張相同、又可以拿的牌，一對一對拿走 =====
{
// ---------- 牌陣 ----------
// 位置以半張牌為一單位：[x,y,z]，每張牌佔 2×2，z 是第幾層。全部是本頁自己設計的牌陣。
// 每層寫成一串 [y,x,張數]：由 x 開始，一張接一張向右排
const line=([y,x,n])=>Array.from({length:n},(_,i)=>[x+2*i,y]);
const board=(name,...layers)=>({name,at:layers.flatMap((rows,z)=>rows.flatMap(line).map(([x,y])=>[x,y,z]))});
const rows=(ys,...parts)=>ys.flatMap(y=>parts.map(([x,n])=>[y,x,n]));
// 風車：左上角一片葉，轉四次成為整個風車
const four=leaf=>leaf.flatMap(line).flatMap(([x,y])=>[[y,x,1],[x,14-y,1],[14-y,14-x,1],[14-x,y,1]]);
const WALL=[...rows([0,2,12,14],[0,8]),...rows([4,10],[0,2],[12,2]),...rows([6,8],[0,2],[6,2],[12,2])];
const BOARDS={
"36":[
  board("方城",rows([0,2,4,6],[0,5]),rows([1,3,5],[1,4]),rows([2,4],[3,2])),
  board("小橋",[[0,2,4],[2,0,6],...rows([4,6],[0,2],[8,2])],[[0,3,3],[2,1,5],...rows([4,6],[1,1],[9,1])],[[1,4,2],...rows([3,5],[1,1],[9,1])]),
  board("小山",[[0,5,1],[2,4,2],[4,0,1],[4,3,3],[4,10,1],[6,0,6],[8,0,6]],[[2,5,1],[4,4,2],[6,1,5],[8,1,5]],[[7,3,3]]),
  board("葫蘆",[[0,4,1],[2,2,3],[4,3,2],[6,1,4],[8,0,5],[10,1,4]],[[2,3,2],[4,3,2],[7,2,3],[9,1,4]],[[2,4,1],[8,2,3]],[[8,3,2]])],
"72":[
  board("帆船",[[0,4,2],[2,3,3],[4,2,4],[6,1,5],[9,0,6],[11,1,5]],[[0,5,1],[2,4,2],[4,3,3],[6,1,5],[9,1,5],[11,2,4]],[[2,5,1],[4,4,2],[6,2,4],[9,1,5],[11,3,3]],[[4,5,1],[6,4,2],[9,2,4],[11,4,2]],[[6,5,1],[9,4,2]]),
  board("寶塔",[[0,5,1],[2,2,4],[4,4,2],[6,1,5],[8,3,3],[10,0,6]],[[0,5,1],[2,3,3],[4,4,2],[6,1,5],[8,3,3],[10,0,6]],[[2,4,2],[4,4,2],[6,2,4],[8,3,3],[10,1,5]],[[2,5,1],[4,5,1],[6,3,3],[8,4,2],[10,2,4]],[[6,4,2],[10,4,2]]),
  board("蝴蝶",[...rows([0,10],[0,2],[8,2]),...rows([2,4,8],[0,6]),[6,2,4]],[...rows([0,10],[0,2],[8,2]),...rows([2,8],[0,6]),[4,1,5],[6,3,3]],[...rows([1,9],[1,1],[9,1]),...rows([3],[2,1],[8,1]),...rows([2,4,6,8],[5,1])],rows([2,4,6,8],[5,1])),
  board("鯉魚",[[0,4,2],[2,2,4],[4,0,6],[6,2,4],[8,4,2],...rows([10],[1,2],[7,2])],[[0,4,2],[2,2,4],[4,1,5],[6,2,4],[8,4,2],...rows([10],[1,2],[7,2])],[[0,4,2],[2,3,3],[4,2,4],[6,3,3],[8,5,1],...rows([10],[2,1],[8,1])],[[2,4,2],[4,3,3],[6,4,2],[8,5,1],...rows([10],[2,1],[8,1])],[[2,5,1],[4,4,2],[6,5,1]])],
"144":[
  board("圍村",WALL,WALL,[...rows([1,13],[1,7]),...rows([3,5,7,9,11],[1,1],[13,1]),...rows([6,8],[7,1])],rows([1,13],[1,2],[7,1],[11,2]),rows([1,13],[2,1],[12,1])),
  board("水田",rows([0,2,4,6,8,10,12,14],[0,8]),[...rows([0,6,8,14],[0,8]),...rows([2,4,10,12],[0,1],[6,2],[14,1])],[...rows([0,14],[0,2],[7,1],[12,2]),...rows([2,4,10,12],[0,1],[7,1],[14,1]),...rows([6,8],[7,1]),...rows([7],[0,3],[10,3])],rows([6,8],[7,1])),
  board("燈籠",[[0,4,4],[2,2,6],...rows([4,6,8],[0,8]),[10,2,6],[12,4,4],[14,6,2]],[[0,5,3],[2,2,6],...rows([4,6,8],[1,7]),[10,2,6],[12,4,4],[14,7,1]],[[0,6,2],[2,3,5],...rows([4,6,8],[2,6]),[10,3,5]],rows([4,6,8],[3,5]),rows([4,6,8],[4,4])),
  board("風車",four([[0,0,4],[2,2,3],[4,4,2],[6,6,1]]),four([[0,0,4],[2,2,3],[4,4,2],[6,6,1]]),four([[0,2,3],[2,2,3],[4,4,2],[6,6,1]]),four([[0,4,1],[2,4,2],[4,4,2]]),four([[2,4,1],[4,6,1]]))]};
const SIZES=Object.keys(BOARDS);
const KINDS=[..."mps"].flatMap(k=>Array.from({length:9},(_,i)=>k+(i+1))).concat(Array.from({length:7},(_,i)=>"z"+(i+1)));

// 鋪平：只有一層，兩張一組，組與組之間有空位，所以每張都有一邊沒有牌
function flatAt(count){
  const across=count<=8?2:3;
  return Array.from({length:count},(_,k)=>{const g=k>>1;return[(g%across)*5+(k%2)*2,(g/across|0)*2,0]});
}
// 一個局面裏每張牌的位置。鋪平之後，已經拿走的牌沒有位置
const cache=new Map();
function places(s){
  if(!s.flat)return BOARDS[s.size][s.b].at;
  const key=s.flat.join();if(!cache.has(key)){cache.clear();const at=Array(+s.size).fill(null);flatAt(s.flat.length).forEach((p,k)=>{at[s.flat[k]]=p});cache.set(key,at)}
  return cache.get(key);
}

// ---------- 哪些牌可以拿 ----------
// 每張牌的上面、左邊、右邊有哪些牌。面積有一點重疊便算壓住；同一層貼着一邊的任何一段便算擋住那一邊
const nets=new WeakMap();
function net(at){
  if(!nets.has(at))nets.set(at,at.map(a=>{const n={up:[],left:[],right:[]};
    if(a)at.forEach((b,j)=>{if(!b||b===a||Math.abs(a[1]-b[1])>1)return;const dx=b[0]-a[0];
      if(b[2]>a[2]){if(Math.abs(dx)<2)n.up.push(j)}else if(b[2]===a[2]){if(dx===-2)n.left.push(j);if(dx===2)n.right.push(j)}});
    return n}));
  return nets.get(at);
}
const why=(n,here)=>n.up.some(j=>here[j])?"up":n.left.some(j=>here[j])&&n.right.some(j=>here[j])?"side":"";
const freeOf=(at,here)=>{const n=net(at);return n.map((_,i)=>i).filter(i=>here[i]&&!why(n[i],here))};
const present=s=>[...s.here].map(Number);
const face=(s,i)=>s.t.substr(2*i,2);
const facesOf=s=>Array.from({length:s.t.length/2},(_,i)=>face(s,i)); // 按固定位置取，與 face() 讀到的完全一樣
const leftOf=s=>[...s.here].filter(c=>c==="1").length;

// ---------- 派牌：先定出一個拿得完的次序，再把一對一對的牌放進去 ----------
const TRIES=80;
// 把 here 裏的位置兩個兩個拿光的次序；每一對都在同一刻可以拿。試 TRIES 次仍不成便回傳 null
function order(at,here,r){
  for(let n=0;n<TRIES;n++){
    const h=[...here],out=[];let left=h.filter(Boolean).length;
    // 愈後的嘗試愈偏向先拿高處，免得最後剩下一座孤塔
    const pick=list=>{const w=list.map(i=>(1+at[i][2])**(n%5));let x=r()*w.reduce((a,b)=>a+b,0);const k=w.findIndex(v=>(x-=v)<0);return list.splice(k<0?0:k,1)[0]};
    while(left){const free=freeOf(at,h);if(free.length<2)break;const a=pick(free),b=pick(free);h[a]=h[b]=0;out.push(a,b);left-=2}
    if(!left)return out;
  }
  return null;
}
// faces：每對牌一個。回傳 {t 每個位置的牌, sol 拿牌的次序}
function lay(at,here,faces,old,r){
  const sol=order(at,here,r);if(!sol)return null;
  const t=[...old],f=shuf(faces,r);for(let k=0;k<sol.length;k+=2)t[sol[k]]=t[sol[k+1]]=f[k/2];
  return{t:t.join(""),sol};
}
// 36 張：五種牌各四張、八種各兩張；72 張：十八種各四張；144 張：三十四種各四張，另外四種再多一對
function pairsFor(size,r){
  const k=shuf(KINDS,r);
  return size==="36"?[...k.slice(0,5),...k.slice(0,13)]:size==="72"?[...k.slice(0,18),...k.slice(0,18)]:[...k,...k,...k.slice(0,4)];
}
// 餘下的牌重新放進餘下的位置；位置本身拿不完（例如兩張疊在一起），便全部鋪平
function reshuffle(s,r=Math.random){
  const here=present(s),t=facesOf(s),count={},faces=[];
  here.forEach((h,i)=>{if(h){count[t[i]]=(count[t[i]]||0)+1;if(count[t[i]]%2===0)faces.push(t[i])}});
  let d=lay(places(s),here,faces,t,r);
  if(!d){s.flat=here.map((h,i)=>h?i:-1).filter(i=>i>=0);d=lay(places(s),here,faces,t,r)}
  s.t=d.t;s.sol=d.sol;
}
function deal(size,b,r=Math.random){
  const at=BOARDS[size][b].at,here=Array(+size).fill(1),s={size,b,t:"",here:"1".repeat(+size),sol:[],flat:null,sel:-1,hint:null,msg:{c:"new",i:-1}};
  const d=lay(at,here,pairsFor(size,r),Array(+size).fill(""),r);
  if(d){s.t=d.t;s.sol=d.sol}
  else{s.flat=here.map((_,i)=>i);Object.assign(s,lay(places(s),here,pairsFor(size,r),Array(+size).fill(""),r))}
  return s;
}

// ---------- 提示 ----------
function pairsOf(t,free){const by={},out=[];free.forEach(i=>{(by[t[i]]=by[t[i]]||[]).forEach(j=>out.push([j,i]));by[t[i]].push(i)});return out}
const movesOf=s=>pairsOf(facesOf(s),freeOf(places(s),present(s)));
const LOOKS=60,LONGEST=400; // 舊手機較慢：最多找 LONGEST 毫秒
// 先看原來的次序是否仍然走得通，再試玩 LOOKS 次找一條拿得完的路；都不成便給任何一對
function hintFor(s,r=Math.random){
  const at=places(s),here=present(s),t=facesOf(s),all=pairsOf(t,freeOf(at,here));if(!all.length)return null;
  let whole=true,first=null;
  for(let k=0;k<s.sol.length;k+=2){const a=s.sol[k],b=s.sol[k+1];if(here[a]!==here[b]){whole=false;break}if(here[a]&&!first)first=[a,b]}
  if(whole&&first&&all.some(p=>p.includes(first[0])&&p.includes(first[1])))return first;
  const until=performance.now()+LONGEST;
  for(let n=0;n<LOOKS&&performance.now()<until;n++){
    const h=[...here];let start=null,left=h.filter(Boolean).length;
    while(left){
      const free=freeOf(at,h),moves=pairsOf(t,free);if(!moves.length)break;
      const total={};h.forEach((x,i)=>{if(x)total[t[i]]=(total[t[i]]||0)+1});
      // 同一種牌餘下的全部可以拿：先拿走一定沒有壞處
      let m=moves.find(([a])=>free.filter(i=>t[i]===t[a]).length===total[t[a]]);
      if(!m){const w=moves.map(([a,b])=>(1+at[a][2]+at[b][2])**(n%4));let x=r()*w.reduce((a,b)=>a+b,0);m=moves[Math.max(0,w.findIndex(v=>(x-=v)<0))]}
      start=start||m;h[m[0]]=h[m[1]]=0;left-=2;
    }
    if(!left)return start;
  }
  return all[0];
}

// ---------- 存檔 ----------
// 記住上次玩的大小，以及每種大小下一次輪到哪個牌陣
const memo=()=>{const m=store.get("stack",null),next={};SIZES.forEach(z=>{const n=m&&m.next&&m.next[z];next[z]=Number.isInteger(n)&&BOARDS[z][n]?n:0});return{size:m&&SIZES.includes(m.size)?m.size:"36",next}};
function fresh(arg){
  const m=memo(),size=SIZES.includes(String(arg))?String(arg):m.size,b=m.next[size];
  m.size=size;m.next[size]=(b+1)%BOARDS[size].length;store.set("stack",m);
  return Object.assign(deal(size,b),{started:false,over:false});
}
const SAYS=["","new","up","side","pair","hint","mixed","flat","back"];
function valid(s){
  if(!SIZES.includes(s.size)||!Number.isInteger(s.b)||!BOARDS[s.size][s.b])return false;
  const n=+s.size,index=i=>Number.isInteger(i)&&i>=0&&i<n,set=a=>Array.isArray(a)&&a.length%2===0&&a.every(index)&&new Set(a).size===a.length;
  if(typeof s.t!=="string"||s.t.length!==2*n||!facesOf(s).every(f=>KINDS.includes(f)))return false;
  if(typeof s.here!=="string"||s.here.length!==n||!/^[01]+$/.test(s.here)||!set(s.sol))return false;
  const on=i=>s.here[i]==="1",count={};
  if(s.flat!==null&&!(set(s.flat)&&[...s.here].every((c,i)=>c==="0"||s.flat.includes(i))))return false;
  facesOf(s).forEach((f,i)=>{if(on(i))count[f]=(count[f]||0)+1});if(Object.values(count).some(c=>c%2))return false;
  const free=freeOf(places(s),present(s)),ok=i=>index(i)&&free.includes(i);
  if(s.sel!==-1&&!ok(s.sel))return false;
  if(s.hint!==null&&!(set(s.hint)&&s.hint.length===2&&s.hint.every(ok)&&face(s,s.hint[0])===face(s,s.hint[1])))return false;
  if(!s.msg||!SAYS.includes(s.msg.c)||!(s.msg.i===-1||index(s.msg.i)))return false;
  return typeof s.started==="boolean"&&s.over===(leftOf(s)===0);
}
// 兩個局面是否屬於同一副牌（退一步和存檔用）：大小、牌陣和全部牌相同；一個局面的牌包括另一個的全部；
// 先前已拿走的牌不會再變，洗牌只改變仍在桌上的
function same(a,b){
  if(a.size!==b.size||a.b!==b.b||facesOf(a).sort().join()!==facesOf(b).sort().join())return false;
  return leftOf(a)>=leftOf(b)&&[...a.here].every((c,i)=>c==="1"||(b.here[i]==="0"&&face(a,i)===face(b,i)));
}
const k=keeper("stack",1,valid,fresh);

// ---------- 畫面 ----------
// 牌面用 tile() 的圖，去掉它自己的底，再配上較厚的牌身。牌面闊 58、高 73；厚 DEEP
const FW=58,FH=73,DEEP=6;
const hull=d=>`M6 0H52A6 6 0 0 1 56.240 1.760L${56.24+d} ${1.76+d}A6 6 0 0 1 ${58+d} ${6+d}V${67+d}A6 6 0 0 1 ${52+d} ${73+d}H${6+d}A6 6 0 0 1 ${1.76+d} ${71.24+d}L1.760 71.240A6 6 0 0 1 0 67V6A6 6 0 0 1 6 0z`;
const picture=t=>tile(t).replace(/^<svg[^>]*>(<rect[^>]*>){2}/,"").replace("</svg>","");
const shortName=t=>tileName(t).replace(/^.（(.+)）$/,"$1");
const defs=s=>`<svg class="defs" aria-hidden="true"><symbol id="skb" viewBox="0 0 64 79"><path d="${hull(DEEP)}" fill="#2F5A40"/><path d="${hull(2.6)}" fill="#CDB98C"/></symbol>${[...new Set(facesOf(s))].map(t=>`<symbol id="sk${t}" viewBox="0 0 64 79"><g transform="translate(-1 -1)">${picture(t)}</g></symbol>`).join("")}</svg>`;
// 每張牌的左上角，以牌面的闊度為單位。愈高的牌愈向左上移，露出右邊和下邊的牌身
function spots(at){
  const p=at.map(a=>a&&[a[0]/2-a[2]*DEEP/FW,a[1]/2*FH/FW-a[2]*DEEP/FW]),on=p.filter(Boolean),x0=Math.min(...on.map(a=>a[0])),y0=Math.min(...on.map(a=>a[1]));
  return{p:p.map(a=>a&&[a[0]-x0,a[1]-y0]),w:Math.max(...on.map(a=>a[0]))-x0+1+DEEP/FW,h:Math.max(...on.map(a=>a[1]))-y0+(FH+DEEP)/FW};
}
const leaving=new Map(); // 正在消失的一對：到完為止仍是選中的顏色
const tag=(s,i,here)=>["t",!here[i]?"off"+(leaving.get(i)>performance.now()?" sel":""):why(net(places(s))[i],here)?"no":"",s.sel===i?"sel":"",s.hint&&s.hint.includes(i)?"tip":""].filter(Boolean).join(" ");
const label=(s,i,here)=>shortName(face(s,i))+(why(net(places(s))[i],here)?"，未能拿":"")+(s.hint&&s.hint.includes(i)?"，提示":"");
function boardHTML(s){
  const at=places(s),here=present(s),{p,w,h}=spots(at),n3=v=>+v.toFixed(4),layers=[];
  at.forEach((a,i)=>{if(a)(layers[a[2]]=layers[a[2]]||[]).push(i)});
  // 由低層到高層，同一層由左上到右下：後畫的蓋住先畫的牌身
  return defs(s)+`<div class="sk" style="--bw:${n3(w)};--bh:${n3(h)}">`+layers.map(l=>`<svg class="sh" viewBox="0 0 ${n3(w*FW)} ${n3(h*FW)}" aria-hidden="true"><g>${l.map(i=>`<rect class="${here[i]?"":"off"}" data-s="${i}" x="${n3(p[i][0]*FW+DEEP+2)}" y="${n3(p[i][1]*FW+DEEP+3)}" width="${FW}" height="${FH}" rx="7"/>`).join("")}</g></svg>`+
    l.sort((a,b)=>at[a][0]+at[a][1]-at[b][0]-at[b][1]).map(i=>`<button class="${tag(s,i,here)}" data-g="tile" data-i="${i}" aria-label="${label(s,i,here)}" aria-pressed="${s.sel===i}" style="left:calc(var(--w)*${n3(p[i][0])});top:calc(var(--w)*${n3(p[i][1])})"><svg viewBox="0 0 64 79" aria-hidden="true"><use href="#skb"/><rect class="fc" x=".5" y=".5" width="57" height="72" rx="5.500"/><use href="#sk${face(s,i)}"/><path class="dim" d="${hull(DEEP)}"/><rect class="ring" x="2.500" y="2.500" width="53" height="68" rx="4"/></svg></button>`).join("")).join("")+`</div>`;
}
function say(s){
  const c=s.msg.c,name=s.msg.i>=0?shortName(face(s,s.msg.i)):"";
  if(c==="up")return"上面有牌壓住";
  if(c==="side")return"左右兩邊都有牌";
  if(!s.over&&!movesOf(s).length)return"沒有成對的牌，請洗牌或退一步";
  if(s.sel>=0)return`已選${shortName(face(s,s.sel))}，再選一張`;
  return{new:"請選兩張相同的牌",pair:`拿走一對${name}`,hint:`這一對${name}可以拿`,mixed:"已重新洗牌",flat:"原來的位置拿不完，已鋪平",back:"已退一步"}[c]||"請選兩張相同的牌";
}
const msgHTML=s=>`<span class="now">${say(s)}</span><span class="left">${BOARDS[s.size][s.b].name}，剩下 ${leftOf(s)} 張</span>`;
function barList(s){
  const stuck=!s.over&&!movesOf(s).length;
  return[pbtn("hint","提示",{off:stuck}),pbtn("mix","洗牌",{main:stuck}),
    !k.past.length&&k.canReturn()?`<button class="pb" data-g="old" aria-label="返回上一局">上一局</button>`:pbtn("undo","退一步",{off:!k.past.length}),pbtn("choose","新一局")];
}
// 字的大小或螢幕改變時，牌的大小也重新計算。牌最少闊 44（144 張是 40），但永遠不闊過螢幕
function tileWidth(w,h,size){
  const wide=fit(w,.001),tall=fit(.001,h);
  return Math.floor(2*Math.min(wide,Math.max(size==="144"?40:44,tall),Math.max(66,innerWidth*.13)))/2;
}
let shown=null; // 現在畫面上的牌陣：同一副牌只改變牌的樣子，不重畫，所以連續快按也不會漏掉
let choosing=null; // 正在為哪一局選新的大小；局面一換，這一頁便自動關上
const keyOf=s=>[s.size,s.b,s.t,s.flat].join("|");
function patch(s){
  const here=present(s);
  shown.el.querySelectorAll(".t").forEach(e=>{
    const i=+e.dataset.i,c=tag(s,i,here);
    if(here[i]&&e.disabled)effect(()=>e.getAnimations().forEach(a=>a.cancel())); // 退一步拿回來的牌：不再繼續消失
    if(e.className!==c){e.className=c;e.setAttribute("aria-label",label(s,i,here))}
    if(e.getAttribute("aria-pressed")!==String(s.sel===i))e.setAttribute("aria-pressed",s.sel===i);
    e.disabled=!here[i]});
  shown.el.querySelectorAll("[data-s]").forEach(e=>e.setAttribute("class",here[+e.dataset.s]?"":"off"));
  const m=msgHTML(s),b=bar(barList(s)),pm=$(".pmsg"),pb=$(".pbars");
  if(pm.innerHTML!==m)pm.innerHTML=m;
  if(shown.bars!==b){pb.innerHTML=b;shown.bars=b}
}
function draw(){
  const s=k.s;
  if(choosing&&(choosing!==s||!$(".p-stack")))choosing=null;
  if(choosing)return chooser(s);
  if(s.over)return finished({won:true,title:"全部配對完成",extra:SIZES.filter(z=>z!==s.size).map(z=>`<button class="btn line" data-g="new" data-i="${z}">改玩 ${z} 張</button>`).join("")});
  const same=shown&&shown.el.isConnected&&shown.key===keyOf(s);
  if(!same){
    play({msg:msgHTML(s),board:boardHTML(s),bar:barList(s)});
    const el=$(".sk");shown={el,key:keyOf(s),bars:null};if(cause)appear(el,320); // 新的牌陣，或洗過牌
  }
  patch(s); // 先寫訊息：訊息多佔一行時，牌陣可用的地方會少一點
  const c=getComputedStyle(shown.el);
  shown.el.style.setProperty("--w",tileWidth(+c.getPropertyValue("--bw"),+c.getPropertyValue("--bh"),s.size)+"px");
}
// 選大小的一頁：三種大小，各畫出下一個牌陣的樣子
const HEAP=["#8C8468","#A89E7E","#C5B995","#E2D6B4","#FBF3E2"];
function mini(at){
  const{p,w,h}=spots(at);
  return`<svg viewBox="-2 -2 ${(w*20+4).toFixed(1)} ${(h*20+4).toFixed(1)}" aria-hidden="true">${at.map((a,i)=>[a,p[i]]).sort((a,b)=>a[0][2]-b[0][2]||a[0][0]+a[0][1]-b[0][0]-b[0][1]).map(([a,q])=>`<rect x="${(q[0]*20).toFixed(1)}" y="${(q[1]*20).toFixed(1)}" width="20" height="25.200" rx="2.500" fill="${HEAP[a[2]]}" stroke="#0B3C46" stroke-width="1.600"/>`).join("")}</svg>`;
}
const ABOUT={"36":"牌最大","72":"牌較大","144":"牌最多"};
function chooser(s){
  const next=memo().next;
  play({cls:"choose",msg:"想玩哪一種？",board:`<div class="sizes">${SIZES.map(z=>`<button data-g="new" data-i="${z}">${mini(BOARDS[z][next[z]].at)}<span><b>${z} 張</b>${BOARDS[z][next[z]].name}，${ABOUT[z]}</span></button>`).join("")}</div>`,
    bar:[...(k.canReturn()?[pbtn("old","返回上一局")]:[]),pbtn("keep","繼續這一局",{main:true})]});
}

// ---------- 動畫 ----------
const MEET=480,at_=i=>shown.el.querySelector(`.t[data-i="${i}"]`);
// 拿走的一對：升起，互相靠近（最多半張多一點），才淡去，讓人看清是哪兩張
function meet(...n){effect(()=>meet_(...n))}
function meet_(i,j){
  const a=at_(i),b=at_(j);if(!a||!b)return;
  const p=place(a),q=place(b),d=Math.hypot(q.x-p.x,q.y-p.y)||1,go=Math.min(.6*p.w,Math.max(0,(d-p.w)/2))/d,x=(q.x-p.x)*go,y=(q.y-p.y)*go,on={visibility:"visible",zIndex:99};
  [[a,1],[b,-1]].forEach(([e,k])=>{const there=`translate(${k*x}px,${k*y}px) translate(-4%,-6%)`;move(e,[{transform:"translate(-4%,-6%)",opacity:1,easing:WALK,...on},{transform:there,opacity:1,offset:.6,easing:"ease-in",...on},{transform:there,opacity:0,...on}],MEET,{easing:"linear"})});
}
// 提示：那一對慢慢升起再放下，只一次
const nod=i=>effect(()=>move(at_(i).firstChild,[{transform:"none"},{transform:"translate(0,-9%)"},{transform:"none"}],900,{easing:"ease-in-out"}));

// ---------- 玩家的動作 ----------
function done(){k.save();refresh()}
// 局面改變之前記下乾淨的一刻，退一步時便回到那裏
function mark(s){s.sel=-1;s.hint=null;s.msg={c:"back",i:-1};k.mark()}
function tap(s,i){
  if(!Number.isInteger(i)||s.here[i]!=="1")return;
  const no=why(net(places(s))[i],present(s));
  if(no){s.msg={c:no,i};return done()}
  s.msg={c:"",i:-1};
  if(s.sel===i){s.sel=-1;return done()}
  if(s.sel<0||face(s,s.sel)!==face(s,i)){s.sel=i;if(s.hint&&!s.hint.includes(i))s.hint=null;return done()}
  const j=s.sel;mark(s);
  s.here=[...s.here].map((c,n)=>n===i||n===j?"0":c).join("");s.msg={c:"pair",i};s.over=leftOf(s)===0;
  [i,j].forEach(n=>leaving.set(n,performance.now()+MEET));
  if(!s.over){done();meet(i,j);return}
  k.save();patch(s);meet(i,j);later(refresh,moving()?MEET+40:0); // 讓最後一對牌淡去，才換上完成的一頁
}
function act(name,d){
  const s=k.s;
  if(name==="size"){if(d.i!==s.size){k.restart(d.i);refresh()}return}
  if(s.over)return;
  if(name==="choose"){choosing=s;return refresh()}
  if(name==="keep"){choosing=null;return refresh()}
  if(name==="tile")return tap(s,+d.i);
  if(name==="mix"){mark(s);const flat=s.flat;reshuffle(s);s.msg={c:s.flat!==flat?"flat":"mixed",i:-1};return done()}
  if(name==="hint"){
    const h=hintFor(s);if(!h)return done();
    s.hint=h;if(!h.includes(s.sel))s.sel=-1;s.msg={c:"hint",i:h[0]};done();
    h.forEach(i=>shown.el.querySelector(`[data-i="${i}"]`).scrollIntoView({block:"nearest"}));h.forEach(nod);
  }
}
const help=()=>`<div class="pick" role="group" aria-label="牌的數目">${SIZES.map(z=>`<button data-g="size" data-i="${z}" aria-pressed="${k.s.size===z}">${z} 張</button>`).join("")}</div>
<p>張數愈少，牌愈大。按另一個數目便開新一局；未走第一步之前，按「上一局」可以返回原來那一局。</p>
<h2>怎樣玩</h2><p>找出兩張相同的牌，先後按一下，便可以拿走。全部拿走便完成。</p>
<h2>哪些牌可以拿</h2><ul><li>上面沒有牌壓住；</li><li>左邊或右邊，最少有一邊沒有牌貼着。</li></ul><p>可以拿的牌較光亮，未能拿的牌較暗。選錯了不要緊，再按一下便放下。</p>
<h2>幫手</h2><ul><li>提示：指出一對可以拿的牌。</li><li>洗牌：把餘下的牌重新排過，一定有方法拿完。如果原來的位置拿不完，便把牌鋪平。</li><li>退一步：可以一直退，洗牌也可以退回。</li></ul>`;

GAMES.stack={name:"疊牌",k,draw,act,help,same,lib:{BOARDS,KINDS,places,freeOf,present,leftOf,deal,reshuffle,hintFor,movesOf,valid,flatAt}};
}
