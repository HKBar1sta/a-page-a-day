// ===== 打麻雀：四人香港麻雀，一局一局地打。規則見 docs/RULES.md 第三部分 =====
{
// ---------- 牌 ----------
// 牌的寫法："m1" 至 "m9" 萬、"p" 筒、"s" 索、"z1" 至 "z7" 東南西北中發白、"f1" 至 "f8" 春夏秋冬梅蘭菊竹
const KIND=[..."mps"].flatMap(x=>[1,2,3,4,5,6,7,8,9].map(n=>x+n)).concat([1,2,3,4,5,6,7].map(n=>"z"+n));
const FLOWER=["f1","f2","f3","f4","f5","f6","f7","f8"],FNAME="春夏秋冬梅蘭菊竹",WIND="東南西北",WHO=["你","下家","對家","上家"];
const IX={};KIND.concat(FLOWER).forEach((t,i)=>IX[t]=i);
const isF=t=>t[0]==="f",isTerm=i=>i>=27||i%9===0||i%9===8;
const sorted=a=>[...a].sort((x,y)=>IX[x]-IX[y]);
const nm=t=>isF(t)?FNAME[t[1]-1]:t==="z5"?"紅中":t==="z6"?"發財":tileName(t);
const spoken=t=>isF(t)?`花牌${nm(t)}`:nm(t);
const count=a=>{const c=new Array(34).fill(0);a.forEach(t=>c[IX[t]]++);return c};
const without=(a,...ts)=>{a=[...a];ts.forEach(t=>{const i=a.indexOf(t);if(i<0)throw new Error("手上沒有這張牌："+t);a.splice(i,1)});return a};
const upTo=(t,n)=>t[0]+(+t[1]+n); // 同一門之中大 n 點的牌
// 公用的 tile() 沒有花牌，這裏用同一款式畫：左上角是號數，右上角是一朵小花
function pic(t){
  if(!isF(t))return tile(t);
  const n=+t[1],season=n<5,ink=season?"#A2362B":"#47692F",petal=season?"#CA6641":"#1F5D73";
  const bloom=[0,72,144,216,288].map(a=>`<circle cx="45" cy="9.500" r="4.200" fill="${petal}" transform="rotate(${a} 45 16)"/>`).join("");
  return`<svg viewBox="0 0 60 80" aria-hidden="true"><rect x="1" y="3" width="58" height="76" rx="7" fill="#4F7A5A"/><rect x="1" y="1" width="58" height="73" rx="7" fill="#FBF3E2"/><text x="15" y="24" text-anchor="middle" font-family="BodoniD,serif" font-size="24" fill="${ink}">${(n-1)%4+1}</text>${bloom}<circle cx="45" cy="16" r="3" fill="#E8B455"/><text x="30" y="66" text-anchor="middle" font-family="MingD,serif" font-weight="900" font-size="38" fill="${ink}">${nm(t)}</text></svg>`;
}

// ---------- 欠幾張牌 ----------
// 食糊的牌型是四組加一對眼。missing 是「最少還欠幾張才成牌」：0 是已成牌，1 是叫糊。
// 每一門分開算出「湊 s 組、j 對眼最少欠幾張」，再把四門合起來，所以是準確的數，不是估計。
// cap 是每種牌最多還可以用幾張（四張減去別處已見的）。
const FAR=99,tables=new Map(),now=new Uint8Array(90),nxt=new Uint8Array(90);
function suitTable(c,cap,g,runs=g<3){
  const o=g*9,len=g<3?9:7;let key=runs?"r":len===9?"t":"n";for(let i=0;i<len;i++)key+=String.fromCharCode(65+c[o+i]*8+cap[o+i]);
  const hit=tables.get(key);if(hit)return hit;
  // 狀態 a*30+b*10+組數*2+眼：a 是上一張開始的順子數，b 是上兩張開始的順子數。三個相同的順子等於三個刻子，所以每處最多算兩個
  now.fill(FAR);now[0]=0;
  for(let i=0;i<len;i++){
    nxt.fill(FAR);const have=c[o+i],most=cap[o+i],rows=runs&&i<7?2:0;
    for(let from=0;from<90;from++){
      const v=now[from];if(v===FAR)continue;
      const a=from/30|0,b=(from/10|0)%3,s=(from%10)>>1,j=from&1;
      for(let n=0;n<=rows;n++)for(let q=0;q<2;q++)for(let r=0;r<2-j;r++){
        const need=a+b+n+3*q+2*r,s2=s+n+q;if(need>most||s2>4)continue;
        const at=n*30+a*10+s2*2+j+r,w=v+(need>have?need-have:0);if(w<nxt[at])nxt[at]=w}}
    now.set(nxt);
  }
  const out=[...now.subarray(0,10)];if(tables.size>6000)tables.clear();tables.set(key,out);return out;
}
const NOTHING=[0,FAR,FAR,FAR,FAR,FAR,FAR,FAR,FAR,FAR];
const join=(x,y)=>{const o=new Array(10).fill(FAR);for(let i=0;i<10;i++)if(x[i]<FAR)for(let k=0;k<(i&1?9:10)&&i+k<10;k+=i&1?2:1){const w=x[i]+y[k];if(w<o[i+k])o[i+k]=w}return o};
// aim：{suit} 只留一門和番子；{trip:true} 只要刻子
const tableOf=(c,cap,g,aim)=>g<3&&aim.suit!==undefined&&aim.suit!==g?NOTHING:suitTable(c,cap,g,g<3&&!aim.trip);
const orphans=(c,cap)=>{let lack=1,pair=0;for(let i=0;i<34;i++)if(isTerm(i)){if(!c[i])lack+=cap[i]?1:FAR;else if(c[i]>1)pair=1}return lack-pair}; // 十三么欠幾張
const anyShape=(melds,aim)=>!melds&&aim.suit===undefined&&!aim.trip;
function missing(c,melds,cap,aim={}){
  let t=tableOf(c,cap,3,aim);for(let g=0;g<3;g++)t=join(t,tableOf(c,cap,g,aim));
  const m=t[(4-melds)*2+1];return anyShape(melds,aim)?Math.min(m,orphans(c,cap)):m;
}
// 十三張之後，多摸哪一張會近一步：回傳一個檢查 t 的函數。每次只有一門改變，其餘三門先合起來
function closer(c,melds,cap,aim,m){
  const rest=[0,1,2,3].map(g=>[0,1,2,3].filter(x=>x!==g).reduce((t,x)=>join(t,tableOf(c,cap,x,aim)),NOTHING)),want=(4-melds)*2+1;
  return t=>{const g=t/9|0;c[t]++;const x=tableOf(c,cap,g,aim),y=rest[g];let ok=anyShape(melds,aim)&&orphans(c,cap)<m;
    for(let i=0;i<=want&&!ok;i++)if(x[i]+y[want-i]<m)ok=true;c[t]--;return ok};
}
const meldTiles=m=>m.k==="chow"?[m.t,upTo(m.t,1),upTo(m.t,2)]:new Array(m.k==="pong"||m.k==="robbed"?3:4).fill(m.t);
// 只計自己手上和自己擺出的牌
const ownCap=melds=>{const cap=new Array(34).fill(4);melds.forEach(m=>meldTiles(m).forEach(t=>cap[IX[t]]--));return cap};

// ---------- 番數 ----------
const LIMIT=10;
function readings(c,need){ // 所有分拆方法：[[["chow"|"trip",首張牌的編號]...],眼]
  const out=[],sets=[];let pair=-1;
  const go=()=>{let i=0;while(i<34&&!c[i])i++;
    if(i===34){if(sets.length===need&&pair>=0)out.push([sets.map(x=>[...x]),pair]);return}
    if(pair<0&&c[i]>1){c[i]-=2;pair=i;go();pair=-1;c[i]+=2}
    if(sets.length===need)return;
    if(c[i]>2){c[i]-=3;sets.push(["trip",i]);go();sets.pop();c[i]+=3}
    if(i<27&&i%9<7&&c[i+1]&&c[i+2]){c[i]--;c[i+1]--;c[i+2]--;sets.push(["chow",i]);go();sets.pop();c[i]++;c[i+1]++;c[i+2]++}};
  go();return out;
}
function flowerFaan(fl,seat){
  if(!fl.length)return[["無花",1]];
  if(fl.length===8)return[["大花糊",8]]; // 已包括一台花和正花
  if(fl.length===7)return[["花糊",3]];
  const out=[];
  for(const o of[1,5]){const set=[0,1,2,3].map(i=>"f"+(o+i)),own="f"+(o+seat);
    if(set.every(t=>fl.includes(t)))out.push(["一台花",2]);else if(fl.includes(own))out.push([`正花（${nm(own)}）`,1])}
  return out;
}
// h：{con 手上的牌連食的一張, melds, fl, seat 門風 0-3, round 圈風 0-3, win 食的牌, self 自摸, rob 搶槓, kong 槓後補牌, last 牌牆最後一張, heaven 天糊, earth 地糊}
// 回傳 {total, limit, list:[[名稱,番]], groups:[[牌...]...]}；未成牌回傳 null
function score(h){
  const c=count(h.con),kinds=c.filter((n,i)=>n&&isTerm(i)).length,early=[];
  if(h.heaven)early.push("天糊");if(h.earth)early.push("地糊");
  const full=(names,groups)=>({total:LIMIT,limit:true,list:names.map(n=>[n,LIMIT]),groups});
  if(kinds===13&&h.con.length===14&&c.every((n,i)=>!n||isTerm(i)))return full(["十三么",...early],[sorted(h.con)]);
  let best=null;
  for(const[sets,pair]of readings(c,4-h.melds.length)){
    const shown=h.melds.map(m=>[m.k==="chow"?"chow":m.k==="pong"?"trip":"kong",IX[m.t]]),all=shown.concat(sets),used=all.map(x=>x[1]).concat(pair);
    const trips=all.filter(x=>x[0]!=="chow").map(x=>x[1]),allTrip=trips.length===4,suits=new Set(used.filter(i=>i<27).map(i=>i/9|0)),hon=used.some(i=>i>=27);
    const dragons=trips.filter(i=>i>30).length,winds=trips.filter(i=>i>26&&i<31).length,closed=!h.melds.length;
    const names=[...early];
    if(!suits.size)names.push("字一色");
    if(allTrip&&!hon&&used.every(isTerm))names.push("清么九");
    if(winds===4)names.push("大四喜");
    if(allTrip&&closed&&(h.self||IX[h.win]===pair))names.push("坎坎糊"); // 食別人的牌時，只可以是單吊眼
    if(closed&&suits.size===1&&!hon){const o=[...suits][0]*9;if([3,1,1,1,1,1,1,1,3].every((n,i)=>c[o+i]>=n))names.push("九子連環")}
    if(all.every(x=>x[0]==="kong"))names.push("十八羅漢");
    const groups=h.melds.map(meldTiles).concat(sets.map(([k,i])=>k==="chow"?[KIND[i],KIND[i+1],KIND[i+2]]:[KIND[i],KIND[i],KIND[i]]),[[KIND[pair],KIND[pair]]]);
    let r;
    if(names.length)r=full(names,groups);
    else{
      const l=[],add=(on,n,f)=>{if(on)l.push([n,f])};
      add(suits.size===1&&!hon,"清一色",7);add(suits.size===1&&hon,"混一色",3);
      add(allTrip&&used.every(isTerm),"花么九",4);add(allTrip&&!used.every(isTerm),"對對糊",3);add(!trips.length,"平糊",1);
      if(dragons===3)l.push(["大三元",8]);else if(dragons===2&&pair>30)l.push(["小三元",5]);
      else["中","發","白"].forEach((x,i)=>add(trips.includes(31+i),`三元牌（${x}）`,1));
      add(winds===3&&pair>26&&pair<31,"小四喜",6);
      add(trips.includes(27+h.seat),`門風（${WIND[h.seat]}）`,1);add(trips.includes(27+h.round),`圈風（${WIND[h.round]}）`,1);
      add(closed,"門前清",1);add(h.self,"自摸",1);add(h.rob,"搶槓",1);add(h.self&&h.kong,"槓上開花",1);add(h.self&&h.last,"海底撈月",1);
      l.push(...flowerFaan(h.fl,h.seat));
      if(!l.length)l.push(["雞糊",0]);
      r={total:Math.min(LIMIT,l.reduce((a,x)=>a+x[1],0)),limit:false,list:l,groups};
    }
    if(!best||r.total>best.total)best=r;
  }
  return best;
}

// ---------- 局面 ----------
// 座位：0 你，1 下家，2 對家，3 上家；打牌次序是 0、1、2、3
// phase：bu 開局補花；draw 摸牌；replace 補牌；act 食、槓或打牌；claim 各家回應打出的牌；rob 各家回應加槓或暗槓；fwin 有七、八隻花，可以即時食花糊；over 完
// how：手上最後一張怎樣來（deal 開局、wall 摸牌、flower 補花、kong 槓後補牌、claim 上或碰）
const MELD=["chow","pong","kong","added","closed","robbed"];
const seatOf=(s,p)=>(p-s.dealer+4)%4;
function winds(old,r){ // 下一局的圈和莊
  if(!old){const first=r()*4|0;return{round:0,dealer:first,first}}
  let{round,dealer,first}=old;
  if(old.over&&old.res.w>=0&&old.res.w!==dealer){dealer=(dealer+1)%4;if(dealer===first)round=(round+1)%4}
  return{round,dealer,first};
}
function deal(old,r=Math.random){
  const wall=shuf([...KIND,...KIND,...KIND,...KIND,...FLOWER],r),w=winds(old,r),hands=[0,1,2,3].map(()=>[]);
  for(let i=0;i<4;i++)hands[(w.dealer+i)%4]=sorted(wall.splice(0,i?13:14));
  return{...w,min:old?old.min:0,phase:"bu",ret:"",turn:w.dealer,how:"deal",wall,hands,drawn:null,melds:[[],[],[],[]],flowers:[[],[],[],[]],pool:[],top:false,n:0,
    ans:[null,null,null,null],rob:null,skip:[[],[],[],[]],res:null,msg:`${WIND[w.round]}圈，${w.dealer?WHO[w.dealer]:"你"}做莊。`,tip:"",up:-1,show:false,mark:"",started:false,over:false};
}
const lastOut=s=>s.pool[s.pool.length-1][0];
const holding=(s,p)=>p===s.turn&&s.drawn?[...s.hands[p],s.drawn]:s.hands[p];
// 這副牌連 t 有多少番（不理會起糊番數）；未成牌是 null
function tally(s,p,t,self){
  const con=self?holding(s,p):[...s.hands[p],t],melds=s.melds[p];
  if(missing(count(con),melds.length,ownCap(melds))>0)return null;
  const rob=!self&&(s.phase==="rob"||!!(s.res&&s.res.rob)),from=s.res?s.res.from:s.turn;
  return score({con,melds,fl:s.flowers[p],seat:seatOf(s,p),round:s.round,win:t,self,rob,kong:s.how==="kong",last:!s.wall.length,heaven:self&&s.how==="deal",earth:!self&&!rob&&s.n===1&&from===s.dealer});
}
const enough=(s,r)=>!!r&&r.total>=s.min;
// 一家現在可以做的事（打牌除外）
function options(s,p){
  const o=[],h=s.hands[p];
  if(s.phase==="fwin")return p===s.turn?["win"]:o;
  if(s.phase==="act"){
    if(p!==s.turn||s.how==="claim")return o; // 上、碰之後只可以打牌
    if(enough(s,tally(s,p,s.drawn,true)))o.push("win");
    if(s.wall.length){const all=holding(s,p),c=count(all);c.forEach((n,i)=>{if(n===4||(n&&s.melds[p].some(m=>m.k==="pong"&&m.t===KIND[i])))o.push("kong:"+KIND[i])})}
    return o}
  if(p===s.turn||(s.phase!=="claim"&&s.phase!=="rob"))return o;
  const t=s.phase==="rob"?s.rob.t:lastOut(s);
  if(!s.skip[p].includes(t)){const r=tally(s,p,t,false);if(enough(s,r)&&!(s.phase==="rob"&&s.rob.closed&&r.list[0][0]!=="十三么"))o.push("win")}
  if(s.phase==="rob"||!s.wall.length)return o; // 最後一張打出後，只可以食
  const n=h.filter(x=>x===t).length;if(n===3)o.push("kong");if(n>1)o.push("pong");
  if(p===(s.turn+1)%4&&t[0]!=="z")for(let d=-2;d<1;d++){const a=+t[1]+d;if(a>0&&a<8&&[0,1,2].every(i=>i===-d||h.includes(t[0]+(a+i))))o.push("chow:"+t[0]+a)}
  return o;
}
const rank=a=>a==="win"?3:a==="kong"||a==="pong"?2:a&&a.startsWith("chow")?1:0;
const after=(s,p)=>(p-s.turn+4)%4;
// 你可以選的：會被別家先得的不用問
function live(s){
  const o=options(s,0);if(s.phase!=="claim"&&s.phase!=="rob")return o;
  return o.filter(a=>[1,2,3].every(p=>rank(s.ans[p])<rank(a)||(rank(s.ans[p])===rank(a)&&after(s,p)>after(s,0))));
}
// 等哪一家決定；-1 是不用人決定，null 是已完
function pending(s){
  if(s.over)return null;
  if(s.phase==="act"||s.phase==="fwin")return s.turn;
  if(s.phase==="claim"||s.phase==="rob"){for(const p of[1,2,3])if(s.ans[p]===null)return p;return s.ans[0]===null&&live(s).length?0:-1} // 沒有事可做便不用問，當作過
  return-1;
}
const openAsk=s=>{s.ans=[null,null,null,null];s.ans[s.turn]="pass"};
function end(s,res){s.res={...res,min:s.min};s.phase="over";s.over=true}
function winBy(s,p,t,extra){ // 食別人的牌
  const cut=[0,1,2,3].some(q=>q!==p&&q!==s.turn&&(q?s.ans[q]==="win":options(s,0).includes("win"))),from=s.turn;
  if(s.phase==="claim")s.pool.pop();
  s.turn=p;s.drawn=t;s.how="";s.rob=null;s.top=false;end(s,{w:p,from,cut,...extra});
}
function apply(s,p,a){
  const[act,t]=a.split(":");s.tip="";s.up=-1;s.mark="";
  if(s.phase==="claim"||s.phase==="rob"){
    // 可以食而不食，便是過水：自己下次摸牌之前，不能食別家打出的同一張
    if(act!=="win"&&options(s,p).includes("win"))s.skip[p].push(s.phase==="rob"?s.rob.t:lastOut(s));
    s.ans[p]=a;return}
  if(s.phase==="fwin"){
    if(act==="win"){end(s,{w:p,from:-1,flower:true});return}
    s.phase=s.ret;if(s.ret==="bu")s.turn=(p+1)%4;s.ret="";s.msg=`${WHO[p]}繼續打，不食花糊。`;return}
  if(act==="win"){end(s,{w:p,from:-1});return}
  if(act==="kong"){
    const m=s.melds[p].find(m=>m.k==="pong"&&m.t===t);
    s.hands[p]=sorted(without(holding(s,p),...(m?[t]:[t,t,t,t])));s.drawn=null;
    if(!m)s.melds[p].push({k:"closed",t});
    s.rob={t,closed:!m};s.phase="rob";openAsk(s);s.msg=`${WHO[p]}${m?"加槓":"暗槓"}${nm(t)}。`;return}
  s.hands[p]=sorted(without(holding(s,p),t));s.drawn=null;s.pool.push([t,p]);s.n++;s.top=true;s.how="";s.phase="claim";openAsk(s);
  s.msg=`${WHO[p]}打出${nm(t)}。`;
}
function settle(s){ // 各家都回應了：食糊先於碰和槓，碰和槓先於上；同樣是食，近的先得（截糊）
  const by=[1,2,3].map(i=>(s.turn+i)%4),p=by.reduce((b,q)=>rank(s.ans[q])>rank(b===-1?null:s.ans[b])?q:b,-1);
  if(s.phase==="rob"){
    const{t,closed}=s.rob;
    if(p>=0){if(closed)s.melds[s.turn].find(m=>m.k==="closed"&&m.t===t).k="robbed";winBy(s,p,t,{rob:true});return}
    if(!closed)s.melds[s.turn].find(m=>m.k==="pong"&&m.t===t).k="added";
    s.rob=null;s.phase="replace";s.how="kong";return}
  const t=lastOut(s);
  if(p<0){s.turn=(s.turn+1)%4;s.phase="draw";return}
  const[act,low]=s.ans[p].split(":");
  if(act==="win"){winBy(s,p,t,{});return}
  s.pool.pop();s.top=false;s.turn=p;
  const m=act==="chow"?{k:"chow",t:low}:{k:act,t},own=meldTiles(m);own.splice(own.indexOf(t),1);
  s.hands[p]=without(s.hands[p],...own);s.melds[p].push(m);
  s.how=act==="kong"?"kong":"claim";s.phase=act==="kong"?"replace":"act";
  s.msg=`${WHO[p]}${{chow:"上",pong:"碰",kong:"槓"}[act]}${nm(t)}。`;
}
function takeFlowers(s,p,fs,ret){
  s.flowers[p]=sorted([...s.flowers[p],...fs]);s.msg=`${WHO[p]}有花牌：${fs.map(nm).join("、")}。補${num(fs.length)}張。`;
  if(s.flowers[p].length>6){s.phase="fwin";s.ret=ret;s.turn=p;s.msg=`${WHO[p]}有${num(s.flowers[p].length)}隻花。`;return true}
  return false;
}
function supply(s){ // 不用人決定的一步：補花、摸牌、補牌
  if(s.phase==="bu"){
    const p=[0,1,2,3].map(i=>(s.turn+i)%4).find(p=>s.hands[p].some(isF));
    if(p===undefined){s.turn=s.dealer;s.drawn=s.hands[s.dealer].pop();s.phase="act";s.how="deal";s.msg=s.dealer?`${WHO[s.dealer]}先打牌。`:"你做莊，先打牌。";return}
    const fs=s.hands[p].filter(isF);
    s.hands[p]=sorted(s.hands[p].filter(t=>!isF(t)).concat(fs.map(()=>s.wall.pop())));
    if(!takeFlowers(s,p,fs,"bu"))s.turn=(p+1)%4;return}
  if(!s.wall.length){end(s,{w:-1,from:-1});return} // 牌牆摸完，或要補牌而無牌可補：流局
  const back=s.phase==="replace",t=back?s.wall.pop():s.wall.shift(),p=s.turn;s.skip[p]=[];
  if(isF(t)){s.how="flower";s.phase="replace";takeFlowers(s,p,[t],"replace");return}
  s.drawn=t;s.phase="act";if(!back)s.how="wall";
  if(!p)s.msg=`${s.top&&!back?`${WHO[s.pool[s.pool.length-1][1]]}打出${nm(lastOut(s))}。`:""}你${back?"補到":"摸到"}${nm(t)}。`;
}
// 走一步。輪到你決定時不動。all：連你的座位也由電腦打（測試用）
function step(s,all){
  const p=pending(s);if(p===null||(p===0&&!all))return false;
  s.tip="";
  if(s.phase==="claim"||s.phase==="rob"){if(p<0)settle(s);else answer(s,all)}
  else if(p<0)supply(s);
  else apply(s,p,decide(view(s,p)).a);
  if((s.phase==="claim"||s.phase==="rob")&&pending(s)>0)answer(s,all);
  return true;
}
function answer(s,all){ // 電腦即時回應，然後看看要不要問你
  for(const p of[1,2,3])if(s.ans[p]===null)s.ans[p]=options(s,p).length?decide(view(s,p)).a:"pass";
  if(s.ans[0]===null){if(!live(s).length)s.ans[0]="pass";else if(all)apply(s,0,decide(view(s,0)).a)}
}
const DOING={win:"食糊",kong:"槓",pong:"碰",chow:"上"};
// 輪到你時，在訊息後面說清楚可以做甚麼。每次按當時的局面算出，不存起來，所以改了起糊番數或退一步之後也不會說錯
function offer(s){
  const p=pending(s),short=r=>r&&!enough(s,r)?`已成牌，但只有${num(r.total)}番，未夠三番。`:"";
  if(p===0){
    if(s.phase==="fwin")return"可以即時食花糊，或按「過」繼續。";
    const can=[...new Set(live(s).map(a=>DOING[a.split(":")[0]]))].join("、");
    if(s.phase!=="act")return`可以${can}，或按「過」。`;
    return(s.how==="claim"?"":short(tally(s,0,s.drawn,true)))||(can?`可以${can}。`:"請打出一張。")}
  return s.phase==="claim"&&s.turn?short(tally(s,0,lastOut(s),false)):"";
}

// ---------- 電腦和提示 ----------
// 只看到自己的牌和已經攤開的牌
function view(s,p){
  return clone({p,phase:s.phase,turn:s.turn,how:s.how,hand:holding(s,p),melds:s.melds,flowers:s.flowers,pool:s.pool,held:s.hands.map(h=>h.length),wall:s.wall.length,seat:seatOf(s,p),round:s.round,min:s.min,rob:s.rob,opts:p?options(s,p):live(s)});
}
const LATE=24; // 牌牆少於這個數，便開始小心
function outlook(v){ // 已見的牌、各種牌最多還可用幾張、哪些番子值番
  const seen=new Array(34).fill(0);v.melds.flat().forEach(m=>meldTiles(m).forEach(t=>seen[IX[t]]++));v.pool.forEach(([t])=>seen[IX[t]]++);
  const worth=i=>i>30?1:(i===27+v.seat?1:0)+(i===27+v.round?1:0);
  return{seen,cap:seen.map(n=>4-n),worth};
}
// 要三番才可食時，先選一個夠番的方向；雞糊也可以時，只求快成牌
function plans(v,look,c,melds){
  const mine=missing(c,melds.length,look.cap);
  if(!v.min)return[{aim:{},m:mine,v:mine}];
  let sure=flowerFaan(v.flowers[v.p],v.seat).reduce((a,x)=>a+x[1],0);
  for(let i=27;i<34;i++){const n=c[i]+(melds.some(m=>m.t===KIND[i])?3:0);sure+=look.worth(i)*(n>2?1:n===2?.5:0)}
  const of=(aim,f)=>{const m=missing(c,melds.length,look.cap,aim);return{aim,m,v:m+Math.max(0,v.min-sure-f)*1.5}};
  const out=[{aim:{},m:mine,v:mine+Math.max(0,v.min-sure-(melds.length?0:1))*1.5}];
  for(let g=0;g<3;g++)if(melds.every(m=>m.t[0]==="z"||"mps"[g]===m.t[0]))out.push(of({suit:g},3));
  if(melds.every(m=>m.k!=="chow"))out.push(of({trip:true},3));
  return out;
}
const bestPlan=ps=>ps.reduce((a,b)=>b.v<a.v?b:a);
function danger(v,look,i){ // 打出這張給人食的機會，粗略估計
  const t=KIND[i];if(v.pool.slice(-4).some(x=>x[0]===t))return 0; // 剛有人打過而沒有人要
  const out=v.pool.filter(x=>x[0]===t).length;
  let d=i>26?[3,2,1,0,0][look.seen[i]]:(i%9===0||i%9===8?2:i%9===1||i%9===7?3:4)-Math.min(2,out);
  for(let q=0;q<4;q++)if(q!==v.p&&v.melds[q].length>1){const g=new Set(v.melds[q].map(m=>m.t[0]).filter(x=>x!=="z"));if(g.size===1)d+=g.has(t[0])||i>26?2:0}
  return Math.max(0,d);
}
function chooseOut(v){
  const look=outlook(v),c=count(v.hand),melds=v.melds[v.p],plan=bestPlan(plans(v,look,c,melds)),n=melds.length;
  const threat=v.wall<LATE||v.melds.some((m,q)=>q!==v.p&&m.length>2),list=[];
  for(let i=0;i<34;i++)if(c[i]){
    c[i]--;const m=missing(c,n,look.cap,plan.aim);let ways=0;
    if(m===plan.m){const nearer=closer(c,n,look.cap,plan.aim,m);for(let t=0;t<34;t++){const left=look.cap[t]-c[t]-(t===i?1:0);
      if(left>0&&nearer(t)){c[t]++;ways+=m===1?left*worthWin(v,c,melds,t):left;c[t]--}}}
    c[i]++;list.push({i,m,ways,d:danger(v,look,i)})}
  const least=Math.min(...list.map(x=>x.m)),guard=threat&&least>2;
  const val=x=>guard?-x.d*100-x.m*10+x.ways/100:-x.m*1000+x.ways*2-x.d*(threat&&least>1?6:.5);
  const x=list.reduce((a,b)=>val(b)>val(a)?b:a);
  return{...x,guard,plan,alone:c[x.i]===1&&(x.i>26||[-2,-1,1,2].every(d=>{const j=x.i+d;return j<0||j>26||(j/9|0)!==(x.i/9|0)||!c[j]}))};
}
// 叫糊時，這張牌食出來夠不夠番：食別人的牌也夠是 1，只有自摸才夠是 0.3
function worthWin(v,c,melds,t){
  if(!v.min)return 1;
  const con=[];c.forEach((n,i)=>{for(let k=0;k<n;k++)con.push(KIND[i])});
  const h={con,melds,fl:v.flowers[v.p],seat:v.seat,round:v.round,win:KIND[t]},a=score({...h,self:false}),b=score({...h,self:true});
  return a&&a.total>=v.min?1:b&&b.total>=v.min?.3:0;
}
// 十三張的牌是否真的叫糊：有一張未見盡的牌，食出來又夠番
function reallyReady(v,look,c,melds){
  if(missing(c,melds.length,look.cap)!==1)return false;
  return KIND.some((t,i)=>{if(look.cap[i]-c[i]<1)return false;c[i]++;const ok=!missing(c,melds.length,look.cap)&&worthWin(v,c,melds,i)>0;c[i]--;return ok});
}
// 回傳 {a 做甚麼, why 給提示用的原因}
function decide(v){
  if(v.opts.includes("win"))return{a:"win",why:"這副牌已經可以食糊。"};
  const look=outlook(v),melds=v.melds[v.p],c=count(v.hand),asked=v.phase==="claim",held=bestPlan(plans(v,look,c,melds));
  if(v.phase==="rob")return{a:"pass",why:""};
  let pick=null;
  for(const a of v.opts){
    const[act,x]=a.split(":"),t=asked?v.pool[v.pool.length-1][0]:x,added=!asked&&melds.some(m=>m.k==="pong"&&m.t===t);
    const m=act==="chow"?{k:"chow",t:x}:{k:act==="pong"?"pong":"kong",t},own=meldTiles(m);if(asked)own.splice(own.indexOf(t),1);
    const rest=count(without(v.hand,...(added?[t]:own))),next=added?melds:[...melds,m];
    // 打出的一張已算作「見過」，擺出來之後仍是見過；手上拿出去的幾張則要加上去
    const cap=[...look.cap];(added?[t]:own).forEach(y=>cap[IX[y]]--);
    const p=bestPlan(plans(v,{...look,cap},rest,next)),kong=act==="kong";
    if((kong?p.v<=held.v:p.v<held.v&&(act==="pong"||p.m<4))&&(!pick||p.v<pick.v))pick={a,v:p.v,act,rest,next,look:{...look,cap}}}
  if(pick)return{a:pick.a,why:pick.act==="kong"?"四張齊了，槓後可多摸一張。":pick.rest.some((n,i)=>{if(!n)return false;pick.rest[i]--;const ok=reallyReady(v,pick.look,pick.rest,pick.next);pick.rest[i]++;return ok})?`${DOING[pick.act]}了便叫糊。`:`${DOING[pick.act]}了會多成一組牌。`};
  if(asked)return{a:"pass",why:reallyReady(v,look,c,melds)?"你已經叫糊，不用動。":"拿了這張，對手上的牌幫助不大。"};
  const x=chooseOut(v),t=KIND[x.i];
  return{a:"out:"+t,why:x.m===1&&x.ways>0?"打出後便叫糊。":x.guard?"牌局已到後段，這張較安全。":x.plan.aim.suit!==undefined&&t[0]!=="z"&&t[0]!=="mps"[x.plan.aim.suit]?`想夠三番，宜留${["萬","筒","索"][x.plan.aim.suit]}子和番子。`:x.alone?(x.i>26?"單張番子，暫時用不着。":"單張，沒有相連的牌。"):"留下其餘的，最易湊成牌。"};
}
// 十三張時，哪些牌真的可以食：[{t, ron 可以食別家打出的, self 可以自摸}]。過水的一張，下次摸牌前只可以自摸
function waits(s,hand){
  const melds=s.melds[0],cap=ownCap(melds),c=count(hand),out=[];
  if(missing(c,melds.length,cap)!==1)return out;
  KIND.forEach((t,i)=>{if(cap[i]-c[i]<1)return;c[i]++;
    if(!missing(c,melds.length,cap)){const h={con:[...hand,t],melds,fl:s.flowers[0],seat:seatOf(s,0),round:s.round,win:t};const ron=!s.skip[0].includes(t)&&enough(s,score({...h,self:false})),self=enough(s,score({...h,self:true}));if(ron||self)out.push({t,ron,self})}
    c[i]--});
  return out;
}

// ---------- 檢查存檔 ----------
function valid(s){
  const int=(n,a,b)=>Number.isInteger(n)&&n>=a&&n<=b,four=(a,f)=>Array.isArray(a)&&a.length===4&&a.every(f),bool=x=>typeof x==="boolean",known=t=>typeof t==="string"&&Object.hasOwn(IX,t),plain=t=>known(t)&&!isF(t);
  const text=x=>typeof x==="string"&&x.length<160&&/^[\u4e00-\u9fff〇，。、：（）「」]*$/.test(x);
  const act=a=>a===null||(typeof a==="string"&&/^(pass|win|kong|pong|chow:[mps][1-7])$/.test(a));
  if(!int(s.round,0,3)||!int(s.dealer,0,3)||!int(s.first,0,3)||!int(s.turn,0,3)||(s.min!==0&&s.min!==3)||!int(s.n,0,144)||!int(s.up,-1,13))return false;
  if(!["bu","draw","replace","act","claim","rob","fwin","over"].includes(s.phase)||!["","bu","replace"].includes(s.ret)||!["","deal","wall","flower","kong","claim"].includes(s.how))return false;
  if(![s.top,s.show,s.started,s.over].every(bool)||s.over!==(s.phase==="over")||!text(s.msg)||!text(s.tip)||typeof s.mark!=="string"||!/^[a-z]{0,4}(:[mpsz][1-9])?$/.test(s.mark))return false;
  if(!Array.isArray(s.wall)||!s.wall.every(known)||!four(s.hands,h=>Array.isArray(h)&&h.every(known))||!(s.drawn===null||plain(s.drawn)))return false;
  if(!four(s.melds,a=>Array.isArray(a)&&a.length<5&&a.every(m=>m&&MELD.includes(m.k)&&plain(m.t)&&(m.k!=="chow"||(m.t[0]!=="z"&&+m.t[1]<8))&&(m.k!=="robbed"||s.over))))return false;
  if(!four(s.flowers,a=>Array.isArray(a)&&a.every(t=>known(t)&&isF(t)))||!four(s.skip,a=>Array.isArray(a)&&a.length<20&&a.every(plain))||!four(s.ans,act))return false;
  if(!Array.isArray(s.pool)||!s.pool.every(x=>Array.isArray(x)&&x.length===2&&plain(x[0])&&int(x[1],0,3))||(s.top&&!s.pool.length))return false;
  if((s.phase==="rob")!==(s.rob!==null)||(s.rob&&(!plain(s.rob.t)||!bool(s.rob.closed)||!s.melds[s.turn].some(m=>m.t===s.rob.t&&m.k===(s.rob.closed?"closed":"pong")))))return false;
  if((s.phase==="claim"&&(!s.top||s.pool[s.pool.length-1][1]!==s.turn))||(s.phase==="fwin")!==(s.ret!==""&&!s.over)||((s.phase==="claim"||s.phase==="rob")&&s.ans[s.turn]!=="pass"))return false;
  // 一百四十四張牌，每張都要在，不可多也不可少
  const n={};everyTile(s).forEach(t=>n[t]=(n[t]||0)+1);
  if(!KIND.every(t=>n[t]===4)||!FLOWER.every(t=>n[t]===1))return false;
  const opening=s.phase==="bu"||s.ret==="bu",r=s.res;
  if(s.over){if(!r||!int(r.w,-1,3)||!int(r.from,-1,3)||r.from===r.w&&r.w>=0)return false}else if(r!==null)return false;
  const byHand=s.over&&r.w>=0&&!r.flower;
  if((s.drawn!==null)!==(byHand||(s.phase==="act"&&s.how!=="claim"))||(byHand&&s.turn!==r.w))return false;
  if(!s.hands.every((h,p)=>h.length+3*s.melds[p].length===(opening&&p===s.dealer||s.phase==="act"&&s.how==="claim"&&p===s.turn?14:13)&&(opening||!h.some(isF))))return false;
  if(s.up>=0&&(s.phase!=="act"||s.turn||s.up>=holding(s,0).length))return false;
  if((s.phase==="claim"||s.phase==="rob")&&!s.ans.every((a,p)=>a===null||a==="pass"||options(s,p).includes(a)))return false;
  if(s.over&&r.min!==0&&r.min!==3)return false; // 按食糊當時的起糊番數檢查；其後才改的不算
  if(byHand){const got=tally(s,r.w,s.drawn,r.from<0);if(!got||got.total<r.min)return false}
  return!(s.over&&r.flower&&(r.w<0||s.flowers[r.w].length<7))&&!(s.phase==="fwin"&&s.flowers[s.turn].length<7);
}
// a 是較早的局面，b 是較後的：是不是同一副牌。牌牆只會從頭摸、從尾補；牌池除了剛打出的一張，不會再改
function same(a,b){
  if(a.dealer!==b.dealer||a.round!==b.round||a.first!==b.first||a.n>b.n||a.n===b.n&&a.pool.length===b.pool.length&&JSON.stringify(a.pool)!==JSON.stringify(b.pool))return false;
  const less=a.wall.length-b.wall.length;let cut=-1;
  for(let i=0;i<=less&&cut<0;i++)if(b.wall.every((t,j)=>t===a.wall[i+j]))cut=i;
  return cut>=0&&a.pool.slice(0,-1).every((x,i)=>b.pool[i]&&x[0]===b.pool[i][0]&&x[1]===b.pool[i][1])
    &&[0,1,2,3].every(p=>{ // 一家手上的牌，其後只會仍在手上、已打出、或在某一家擺出的牌中
      const later=[...b.hands[p],b.drawn,b.rob&&b.rob.t,...b.melds.flat().flatMap(meldTiles),...b.flowers[p],...b.pool.filter(x=>x[1]===p).map(x=>x[0])];
      return[...holding(a,p)].every(t=>{const i=later.indexOf(t);if(i<0)return false;later.splice(i,1);return true})})
    &&[0,1,2,3].every(p=>a.flowers[p].every(t=>b.flowers[p].includes(t))&&a.melds[p].every((m,i)=>b.melds[p][i]&&b.melds[p][i].t===m.t));
}
const everyTile=s=>[...s.wall,...s.hands.flat(),...s.flowers.flat(),...s.melds.flat().flatMap(meldTiles),...s.pool.map(x=>x[0]),...(s.drawn?[s.drawn]:[]),...(s.rob&&!s.rob.closed?[s.rob.t]:[])];

// ---------- 畫面 ----------
const k=keeper("mahjong",1,valid,()=>deal(k.s));
const small=t=>`<i class="mt">${pic(t)}</i>`;
let out_=""; // 上次畫面上剛打出的一張：有人要了，它便由那裏走到那一組
// 一組牌之中，只有拿來的一張由牌桌走過去，其餘的在原位出現
const setTiles=(m,p,i)=>{let hit=m.k==="closed"||m.k==="added"?-1:meldTiles(m).indexOf(out_);return meldTiles(m).map((t,j)=>`<i class="mt">${named(pic(t),`s${p}-${i}-${j}`,j===hit?"last":"")}</i>`).join("")};
const setsOf=(s,p)=>s.melds[p].map((m,i)=>`<span class="set" role="img" aria-label="${DOING[m.k]||(m.k==="closed"?"暗槓":"槓")}：${meldTiles(m).map(nm).join("、")}">${setTiles(m,p,i)}</span>`).join("");
const windBox=(s,p)=>`<b class="wd">${WIND[seatOf(s,p)]}</b>`;
const cbtn=(a,label,aria,cls="")=>`<button class="pb ${cls}" data-g="do" data-i="${a}" aria-label="${aria}">${label}</button>`;
function claimRow(s){
  const o=live(s),own=s.phase==="act",mk=a=>s.mark===a?" hint":"";if(!o.length)return"";
  const b=o.map(a=>{const[act,t]=a.split(":");
    if(act==="chow"){const x=meldTiles({k:"chow",t});return cbtn(a,`上<span class="set">${x.map(small).join("")}</span>`,"上："+x.map(nm).join("、"),"tiles"+mk(a))}
    if(act==="kong"&&t)return cbtn(a,`槓<span class="set">${small(t)}</span>`,"槓："+nm(t),"tiles"+mk(a));
    return cbtn(a,DOING[act],DOING[act],(act==="win"?"win":"")+mk(a))});
  if(!own)b.push(cbtn("pass","過","過，不要這張牌","pass"+mk("pass")));
  return`<div class="claims" role="group" aria-label="可以做的事">${b.join("")}</div>`;
}
// 手上的十三張：輪到你打牌而已揀起一張時，是打出那張之後的牌
const kept=s=>{const mine=s.phase==="act"&&!s.turn;return!mine?(s.phase==="bu"?null:s.hands[0]):s.up>=0?without(holding(s,0),holding(s,0)[s.up]):s.drawn?s.hands[0]:null};
function draw(){
  const s=k.s;if(s.over){drawEnd(s);return}
  const mine=s.phase==="act"&&!s.turn,all=holding(s,0),own=kept(s),w=own?waits(s,own):[];
  const active=p=>p===s.turn&&s.phase!=="bu"&&!(pending(s)===0&&s.phase!=="act"&&s.phase!=="fwin");
  const line=p=>`<div data-seat="p${p}" class="row${active(p)?" on":""}"><span class="who">${WHO[p]}</span>${windBox(s,p)}<span class="held">${s.hands[p].length+(p===s.turn&&s.drawn?1:0)}張</span>${setsOf(s,p)}${s.flowers[p].length?`<span class="fl">花 ${s.flowers[p].map(nm).join("")}</span>`:""}</div>`;
  const pool=s.top?s.pool.slice(0,-1):s.pool,last=s.top&&s.pool[s.pool.length-1];
  const one=(t,i,cls="")=>`<button class="ht${cls}${s.up===i?" sel":""}" data-g="t" data-i="${i}" aria-pressed="${s.up===i}" aria-label="${spoken(t)}${cls?"，剛摸到":""}">${named(pic(t),t,"up"+(s.up===i?'" data-at="picked':""))}</button>`;
  const ready=w.length&&!(pending(s)===0&&live(s).length)?`<button class="ready" data-g="waits" aria-expanded="${s.show}">叫糊<span>${s.show?"收起":"看牌"}</span></button>`:"",room=all.length<14;
  const hand=all.map((t,i)=>one(t,i,s.drawn&&!s.turn&&i===all.length-1?" new":""));
  const asks=pending(s)===0?claimRow(s):"",strip=s.show&&w.length&&!asks?`<div class="waits" role="status"><b>可食</b>${w.map(x=>`<span class="wt" role="img" aria-label="${nm(x.t)}${x.ron?"":"，只限自摸"}">${small(x.t)}${x.ron?"":"<small>自摸</small>"}</span>`).join("")}</div>`:"";
  const skip=s.skip[0].length?`過水：下次摸牌前，不能食別家的${s.skip[0].map(nm).join("、")}。`:"";
  // 沒有擺出的牌時不用這一行，地方留給牌池；上面已寫明你坐哪個風
  const mineRow=s.melds[0].length||s.flowers[0].length||(ready&&!room)?`<div class="row me${active(0)?" on":""}"><span class="who">你</span>${setsOf(s,0)}${s.flowers[0].length?`<span class="set" role="img" aria-label="花牌：${s.flowers[0].map(nm).join("、")}">${s.flowers[0].map(small).join("")}</span>`:""}${room?"":ready}</div>`:"";
  const board=`<div class="table" data-f="table"><div class="info"><span>${WIND[s.round]}圈</span><span${active(0)?` class="on"`:""}>你坐${WIND[seatOf(s,0)]}</span><span>牌牆 ${s.wall.length}</span></div>
  ${[3,2,1].map(line).join("")}
  <div class="mid${last?"":pool.length?" old":" bare"}"><div class="pool" role="img" aria-label="${pool.length?"已打出的牌："+pool.map(x=>nm(x[0])).join("、"):"未有人打牌"}">${pool.map((x,i)=>`<i class="mt" data-m="=d${i}">${pic(x[0])}</i>`).join("")}</div>
  <div class="newest">${last?`<span>${WHO[last[1]]}打出</span><i class="last" role="img" aria-label="${nm(last[0])}">${named(pic(last[0]),"d"+pool.length,(last[1]?"p"+last[1]:"picked")+'" data-at="last')}</i>`:""}</div></div></div>
  <div class="mine">${asks}${strip}${mineRow}
  <div class="hand" data-f="hand"><div>${hand.slice(0,7).join("")}</div><div>${hand.slice(7).join("")}${room?ready:""}</div></div></div>`;
  play({msg:phrases(s.tip||s.msg+offer(s)+skip),board,bar:[k.canReturn()?pbtn("old","返回上一局"):pbtn("undo","退一步",{off:!k.past.length}),pbtn("new","新一局"),pbtn("hint","提示",{off:pending(s)!==0}),pbtn("out","打出",{main:mine&&s.up>=0,off:!mine||s.up<0})]});
  out_=last?last[0]:"";
  const box=$(".p-mahjong .pool"),b=$(".p-mahjong .pboard");
  if(box){const one=box.querySelector(".mt"); // 只露出完整的行，並且常常看到最新的一行
    if(one){const line=one.offsetHeight+2;box.style.maxHeight=Math.max(1,Math.floor((box.clientHeight+2)/line))*line-2+"px"}
    box.scrollTop=box.scrollHeight}
  if(b&&b.scrollHeight>b.clientHeight+1){const n=$(".p-mahjong .mid"),m=$(".p-mahjong .mine"),tall=m.offsetHeight>b.clientHeight;
    m.classList.toggle("tall",tall);b.scrollTop=tall?m.offsetTop:Math.max(0,n.offsetTop+n.offsetHeight+m.offsetHeight-b.clientHeight)} // 小屏幕：先看剛打出的牌
}
function drawEnd(s){
  const r=s.res,next=winds(s,Math.random),body=[];
  const following=`<p class="nx">下一局：${WIND[next.round]}圈，${next.dealer?WHO[next.dealer]+"做莊":"你做莊"}。</p>`;
  const extra=k.past.length?`<button class="btn line" data-g="undo">退一步</button>`:"";
  if(r.w<0){finished({won:false,title:"流局",body:`<p>牌已摸完，沒有人食糊。</p>${following}`,extra});return}
  const sc=r.flower?{total:s.flowers[r.w].length===8?8:3,limit:false,list:flowerFaan(s.flowers[r.w],0),groups:[]}:tally(s,r.w,s.drawn,r.from<0);
  body.push(`<p>${r.flower?`集齊${num(s.flowers[r.w].length)}隻花`:r.from<0?`自摸${nm(s.drawn)}`:`${WHO[r.from]}${r.rob?"槓":"打出"}${nm(s.drawn)}`}${r.cut?"。另有一家也可以食，但離打牌的人較遠（截糊）":""}。</p>`);
  let marked=false;const pairLast=sc.groups[sc.groups.length-1],inPair=pairLast&&pairLast.includes(s.drawn),from=s.melds[r.w].length;
  const groups=sc.groups.map((g,gi)=>`<span class="set">${g.map(t=>{const hit=!marked&&t===s.drawn&&gi>=from&&(!inPair||g===pairLast);if(hit)marked=true;return hit?`<i class="mt hit">${pic(t)}</i>`:small(t)}).join("")}</span>`);
  if(s.flowers[r.w].length)groups.push(`<span class="set">${s.flowers[r.w].map(small).join("")}</span>`);
  body.push(`<div class="won" role="img" aria-label="${[...sc.groups.flat(),...s.flowers[r.w]].map(nm).join("、")}">${groups.join("")}</div>`);
  body.push(`<dl>${sc.list.map(([n,f])=>`<div><dt>${n}</dt><dd>${sc.limit?"滿糊":num(f)+"番"}</dd></div>`).join("")}<div class="sum"><dt>合計</dt><dd>${num(sc.total)}番</dd></div></dl>`);
  if(sc.total===LIMIT)body.push(`<p>最多計十番。</p>`);
  body.push(following);
  finished({won:r.w===0,title:r.w?`${WHO[r.w]}食糊`:"你食糊了",body:body.join(""),extra});
}
// 沒有人要打出的牌時，下一家隨即摸牌，不用多等一步
function turn(){
  stopTimers(); // 轉動手機等會重畫，不可留下兩個計時
  const s=k.s,p=pending(s);if(p===null||p===0)return;
  later(()=>{step(k.s);if(k.s.phase==="draw")step(k.s);k.save();refresh()},s.phase==="act"?1000:800);
}
// 你決定了：記下退一步的位置，再走
function choose(a){
  const s=k.s,missed=a==="pass"&&s.phase!=="fwin"&&live(s).includes("win");s.up=-1;s.tip="";s.mark="";k.mark();apply(s,0,a);
  if(s.phase==="claim"&&s.turn===0||s.phase==="rob"&&s.turn===0)answer(s);
  if(a.startsWith("out:")&&waits(s,s.hands[0]).length)s.msg+="已叫糊。";
  if(missed)s.msg="你沒有食這張牌。";
  k.save();refresh();
}
// 每句自成一段，盡量在句與句之間轉行
const phrases=x=>(x.match(/[^。]+。?/g)||[]).map(y=>`<span>${y}</span>`).join("");
const tip=x=>{k.s.tip=x;k.save();draw()}; // 揀了的牌和說話也存起來；不重新計時
function act(g,d){
  const s=k.s,mine=s.phase==="act"&&!s.turn;
  if(g==="min"){ // 即時生效；退一步也不會改回去
    const n=d.i==="3"?3:0;[s,...k.past,...(k.old?[k.old.s,...k.old.past]:[])].forEach(x=>{if(x.min===n)return;x.min=n;x.tip=x.mark="";x.up=-1;x.msg=x.msg.replace("已叫糊。","");if(x.phase==="claim"||x.phase==="rob")openAsk(x)}); // 各家的回應是按舊番數作的，要重新問
    k.save();refresh();return}
  if(s.over)return;
  if(g==="waits"){s.show=!s.show;k.save();draw();return}
  if(g==="t"){
    const i=+d.i,t=holding(s,0)[i];if(!t)return;
    if(!mine){tip(pending(s)===0?"請先決定要不要這張牌，或按「過」。":s.phase==="bu"?"正在補花，請等一等。":s.turn?`現在輪到${WHO[s.turn]}，請等一等。`:"請等一等。");return}
    if(s.up===i){choose("out:"+t);return}
    s.up=i;s.mark="";tip(`揀了${nm(t)}。再按一次，或按「打出」。${waits(s,kept(s)).length?"打出後便叫糊。":""}`);return}
  if(g==="out"){if(!mine)tip("未輪到你打牌。");else if(s.up<0)tip("請先按一張牌，再按「打出」。");else choose("out:"+holding(s,0)[s.up]);return}
  if(g==="hint"){
    if(pending(s)!==0){tip("未輪到你，請等一等。");return}
    if(s.phase==="fwin"){s.mark="win";tip("可以食花糊，也可以繼續打。");return}
    const x=decide(view(s,0)),[what,t]=x.a.split(":");s.up=-1;s.mark="";
    if(what==="out"){s.up=holding(s,0).lastIndexOf(t);tip(`可打${nm(t)}：${x.why}`)}
    else{s.mark=x.a;tip(`${what==="pass"?"建議過":"建議"+DOING[what]}：${x.why}`)}
    return}
  if(g==="do"&&pending(s)===0&&(live(s).includes(d.i)||(d.i==="pass"&&!mine)))choose(d.i);
}
const help=()=>`<div class="pick" role="group" aria-label="最少要幾番才可以食糊">${[[0,"雞糊也可以"],[3,"三番起糊"]].map(([n,x])=>`<button data-g="min" data-i="${n}" aria-pressed="${k.s.min===n}">${x}</button>`).join("")}</div>
<p>雞糊也可以：成牌便可食，沒有番也可以。三番起糊：最少要有三番。選了即時生效。</p>
<h2>怎樣打</h2><ul><li>按一張牌，牌會升起；再按一次，或按「打出」，才會打出。</li><li>可以上、碰、槓或食糊時，牌的上方會有按鈕。不要便按「過」。</li><li>「提示」會揀一張宜打的牌，並說明原因。</li><li>「退一步」回到你上一次的決定，次數不限。</li></ul>
<h2>怎樣才算成牌</h2><p>四組牌，加一對眼。一組是同一門的三張連續牌，或三、四張相同的牌。另有十三么。七對不算。</p>
<h2>上、碰、槓</h2><ul><li>上：只可以上「上家」打出的牌。</li><li>碰、槓：任何一家打出的牌都可以。</li><li>槓後從牌牆尾補一張。剛上或碰之後，不能即時槓。</li><li>同一張牌，食糊最先，其次碰和槓，最後是上。</li><li>兩家都可以食時，由打牌的人數起，先輪到的一家食（截糊）。</li></ul>
<h2>過水</h2><p>別家打出的牌可以食而你不食，下次摸牌之前，便不能食別家打出的同一張牌。自摸不受影響。</p>
<h2>花牌</h2><p>摸到花牌會放在一旁，再補一張。你坐東，正花是一號；坐南二號，坐西三號，坐北四號。集齊七隻或八隻花，可以即時食糊。</p>
<h2>圈和莊</h2><p>東家是莊。莊家食糊或流局，便繼續做莊；否則由下一家做莊。四家都做過莊，便轉下一圈。</p>
<h2>番數</h2><ul><li>一番：平糊、自摸、門前清（沒有上、碰、槓）、無花、正花每隻、中發白每組、門風、圈風、搶槓、槓上開花、海底撈月。</li><li>二番：一台花（春夏秋冬，或梅蘭菊竹）。</li><li>三番：混一色、對對糊、七隻花的花糊。</li><li>四番：花么九。五番：小三元。六番：小四喜。七番：清一色。</li><li>八番：大三元、八隻花的大花糊。</li><li>滿糊，計十番：十三么、九子連環、坎坎糊、字一色、清么九、大四喜、十八羅漢、天糊、地糊。</li></ul><p>番數可以相加，最多計十番。沒有番的牌叫雞糊。</p>`;

GAMES.mahjong={name:"打麻雀",k,draw,turn,act,help,same,lib:{KIND,FLOWER,score,missing,closer,ownCap,count,deal,winds,options,live,pending,apply,settle,step,answer,view,decide,waits,valid,everyTile,tally,holding,flowerFaan,sorted,meldTiles,pic}};
}
