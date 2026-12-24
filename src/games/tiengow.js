// ===== 天九 =====
// 規則見 docs/RULES.md 第二部分（預設規則；例牌、文尊、莊家加倍等一概不用）
{
// ---------- 牌 ----------
// 32 隻牌，編號 0 至 31。d 是上下兩半的點數；r 是同類中的大小，越大越高
const CIVIL=[["66","天"],["11","地"],["44","人"],["13","和"],["55","梅花"],["33","長三"],["22","板凳"],["56","斧頭"],["46","紅頭十"],["16","高腳七"],["15","伶冧六"]];
const MILITARY=[["36","45","九"],["26","35","八"],["25","34","七"],["42","大頭六"],["14","23","五"],["12","三雞"]];
const TILES=[];
CIVIL.forEach(([d,name],i)=>{for(let twin=0;twin<2;twin++)TILES.push({d,name,civil:true,i,r:11-i})});
MILITARY.forEach((m,i)=>{for(const d of m.slice(0,-1))TILES.push({d,name:m[m.length-1],civil:false,i,r:6-i})});
const BIG6=TILES.findIndex(t=>t.d==="42"),SMALL3=TILES.findIndex(t=>t.d==="12");
// 天配九、地配八、人配七、和配五：文子的次序對武子的次序
const MATE={0:0,1:1,2:2,3:4};
const ME=0,WHO=["你","上家","對家","下家"];
// 逆時針出牌：你之後是下家，再到對家、上家
const NEXT=[3,0,1,2];
const LIANG="〇一兩三四";
const PAIR_NAME=["雙天","雙地","孖人","孖和","孖梅","孖長","孖板","孖斧","孖紅頭","孖高腳","孖伶冧"],MIX=["天九","地八","人七","和五"];

// 認牌型：{kind,rank,n,name}，不成牌型是 null。同一種牌型才可以比大小
function shape(ids){
  const n=ids.length,t=ids.map(x=>TILES[x]),c=t.filter(x=>x.civil),m=t.filter(x=>!x.civil);
  const make=(kind,rank,name)=>({kind,rank,n,name});
  if(!n||n>4)return null;
  if(n===1)return make(c.length?"單文":"單武",t[0].r,t[0].name);
  const sameC=c.every(x=>x.i===c[0].i),sameM=m.every(x=>x.i===m[0].i);
  if(n===2&&!c.length&&ids.includes(BIG6)&&ids.includes(SMALL3))return make("至尊",1,"至尊");
  if(!sameC||!sameM||c.length>2||m.length>2)return null;
  if(n===2&&c.length===2)return make("文對",c[0].r,PAIR_NAME[c[0].i]);
  if(n===2&&m.length===2)return make("武對",m[0].r,m[0].name+"對");
  if(!c.length||!m.length||MATE[c[0].i]!==m[0].i)return null;
  const kind=n===2?"文武對":n===4?"四":c.length===2?"三文":"三武";
  return make(kind,4-c[0].i,({三文:"三文",三武:"三武",四:"四"}[kind]||"")+MIX[c[0].i]);
}
const higher=(a,b)=>!!a&&!!b&&a.kind===b.kind&&a.rank>b.rank;

// 一手牌裏所有子集（最多 4 隻），用位元表示
function subsets(hand,n){
  const out=[];
  for(let m=1;m<1<<hand.length;m++){const ids=hand.filter((_,i)=>m>>i&1);if(n?ids.length===n:ids.length<=4)out.push({m,ids})}
  return out;
}
const groups=hand=>subsets(hand).map(x=>({...x,s:shape(x.ids)})).filter(x=>x.s);

// 排牌：可以一起出的牌放在一起。回傳一組一組的牌
function arrange(hand){
  const left=new Set(hand),out=[],take=f=>{const a=hand.filter(x=>left.has(x)&&f(TILES[x],x)).sort((a,b)=>a-b);a.forEach(x=>left.delete(x));return a};
  for(let i=0;i<4;i++)if(hand.some(x=>TILES[x].civil&&TILES[x].i===i))out.push([...take(t=>t.civil&&t.i===i),...take(t=>!t.civil&&t.i===MATE[i])]);
  for(let i=4;i<11;i++)out.push(take(t=>t.civil&&t.i===i));
  const supreme=left.has(BIG6)&&left.has(SMALL3)?take((t,x)=>x===BIG6||x===SMALL3):[];
  for(let i=0;i<6;i++)out.push(take(t=>!t.civil&&t.i===i));
  out.push(supreme);
  return out.filter(g=>g.length);
}

// ---------- 牌局 ----------
// 存檔只記派牌、誰先出和每一手牌；其餘全部由頭推算，所以局面不會自相矛盾。
// s={deal:32 隻牌的次序,lead,moves:[{t:[牌],down:有沒有墊下}],sel:升起的牌,seen:看過結果的輪數,note:訊息代號,told,started,over}
const NOTES=["","hint","hintdown"]; // hintdown：提示的是墊下這幾隻
function table(s){
  const T={hands:[0,1,2,3].map(p=>s.deal.slice(p*8,p*8+8)),dong:[0,0,0,0],downs:[0,0,0,0],mine:[[],[],[],[]],up:[],tricks:[],trick:null,turn:s.lead};
  for(const mv of s.moves){
    if(T.turn===null)throw Error("牌局已完");
    if(!T.trick||T.trick.done)T.trick={lead:T.turn,plays:[],best:null,s:null,n:mv.t.length,last:mv.t.length===T.hands[T.turn].length,done:false};
    const why=illegal(T,T.turn,mv);if(why)throw Error(why);
    const seat=T.turn,k=T.trick;
    T.hands[seat]=T.hands[seat].filter(x=>!mv.t.includes(x));
    k.plays.push({seat,t:mv.t,down:mv.down});
    if(mv.down){T.downs[seat]+=mv.t.length;T.mine[seat].push(...mv.t)}else{T.up.push(...mv.t);k.best=seat;k.s=shape(mv.t)}
    if(k.plays.length===4){k.done=true;T.dong[k.best]+=k.n;T.tricks.push(k);T.turn=T.hands[seat].length?k.best:null}
    else T.turn=NEXT[seat];
  }
  T.leading=T.turn!==null&&(!T.trick||T.trick.done);
  T.winner=T.turn===null?T.trick.best:null;
  return T;
}
// 沒有棟的人，最後一輪是單隻時不能結
const barred=(k,dong)=>k.last&&k.n===1&&dong===0;
const beats=(T,seat,ids)=>!barred(T.trick,T.dong[seat])&&higher(shape(ids),T.trick.s);
// 不合規矩便回傳原因
function illegal(T,seat,mv){
  const hand=T.hands[seat];
  if(!mv.t.length||new Set(mv.t).size!==mv.t.length||!mv.t.every(x=>hand.includes(x)))return"沒有這些牌";
  if(!T.trick.plays.length)return mv.down?"先出的不能墊":shape(mv.t)?"":"不成牌型";
  if(mv.t.length!==T.trick.n)return"隻數不對";
  return!mv.down&&!beats(T,seat,mv.t)?"不夠大":"";
}
const permutation=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(x=>Number.isInteger(x)&&x>=0&&x<n)&&new Set(a).size===n;
function valid(s){
  if(!permutation(s.deal,32)||![0,1,2,3].includes(s.lead)||!Array.isArray(s.moves)||s.moves.length>32||!Array.isArray(s.sel)||!NOTES.includes(s.note))return false;
  if(!s.moves.every(m=>m&&Array.isArray(m.t)&&m.t.length<=4&&typeof m.down==="boolean"))return false;
  if([s.told,s.started,s.over].some(x=>typeof x!=="boolean"))return false;
  const T=table(s); // 有一手不合規矩便會出錯，keeper 當作不合格
  // 每一輪都看過結果；只有剛完、而下一手不是玩家的一輪可以仍在等「繼續」或「看結果」。全局完了便一定是在等，或者已結束
  const behind=T.tricks.length-s.seen,ended=T.turn===null,waiting=!!T.trick&&T.trick.done&&T.turn!==ME;
  if(!Number.isInteger(s.seen)||!(behind===0&&s.over===ended||behind===1&&waiting&&!s.over))return false;
  return new Set(s.sel).size===s.sel.length&&s.sel.every(x=>T.hands[ME].includes(x));
}
// a 是不是 b 較早時的局面：同一次派牌、同一個人先出，而且 a 的每一手都是 b 的開頭
const same=(a,b)=>a.lead===b.lead&&a.moves.length<=b.moves.length&&JSON.stringify([a.deal,a.moves])===JSON.stringify([b.deal,b.moves.slice(0,a.moves.length)]);
function fresh(){
  const old=k.s;let lead=Math.floor(Math.random()*4);
  if(old){const w=table(old).winner;lead=w===null?old.lead:w} // 結的人下一局先出，未按「看結果」也一樣；中途重開，仍由原來的人先出
  return{deal:shuf([...TILES.keys()],Math.random),lead,moves:[],sel:[],seen:0,note:"",told:!!old&&old.told,started:false,over:false};
}

// ---------- 電腦和提示 ----------
// 一個座位看得見的東西。別人墊下的牌只有隻數，沒有牌面
function view(s,seat){
  const T=table(s),k=T.trick&&!T.trick.done?T.trick:null;
  return{seat,hand:[...T.hands[seat]].sort((a,b)=>a-b),mine:[...T.mine[seat]],up:[...T.up],downs:[...T.downs],left:T.hands.map(h=>h.length),dong:[...T.dong],
    trick:k&&{lead:k.lead,n:k.n,last:k.last,best:k.best,s:k.s,plays:k.plays.map(p=>p.down?{seat:p.seat,down:true,n:p.t.length}:{seat:p.seat,t:[...p.t]})}};
}
// 有多大機會被 seats 之中的人壓過：逐個數外面還可能有的更大牌型
function risk(g,v,seats,outside,above){
  const count=above[g.kind]?above[g.kind].filter(r=>r>g.rank).length:0;if(!count)return 0;
  const U=outside.length;let safe=1;
  for(const p of seats){let hold=1;for(let i=0;i<g.n;i++)hold*=Math.max(0,v.left[p]-i)/(U-i);safe*=Math.pow(1-hold,count)}
  return 1-safe;
}
const REGAIN={單文:.75,單武:.75,文對:.4,武對:.3,文武對:.35,三文:.1,三武:.1,四:.05,至尊:0};
// 選一手牌。先估計「留下這些牌，最後一輪會不會是我的」，再揀最好的一手。沒有隨機，也不看別人的牌
function decide(v){
  const known=new Set([...v.hand,...v.mine,...v.up]),outside=TILES.map((_,i)=>i).filter(x=>!known.has(x));
  const above={};for(let n=1;n<=4;n++)for(const ids of outsideGroups(outside,n)){const s=shape(ids);(above[s.kind]=above[s.kind]||[]).push(s.rank)}
  const others=[0,1,2,3].filter(p=>p!==v.seat),all=groups(v.hand).map(g=>({...g,risk:risk(g.s,v,others,outside,above)}));
  const memo=new Map(),bits=m=>{let c=0;for(;m;m&=m-1)c++;return c};
  // has：已經有棟。lead=true 是由我先出，false 是等機會取回先出
  const hope=(m,has,lead)=>{
    if(!m)return 0;const key=m*4+(has?2:0)+(lead?1:0);if(memo.has(key))return memo.get(key);
    let best=0;const size=bits(m);
    for(const g of all){if((g.m&m)!==g.m)continue;const rest=m&~g.m;
      if(!lead&&!has&&size===1)continue; // 沒有棟，最後一隻不能結
      const win=(1-g.risk)*(rest?hope(rest,true,true):1);
      best=Math.max(best,lead?win+g.risk*hope(rest,has,false):win*REGAIN[g.s.kind])}
    const value=best+(has?0:-.12*(lead?.3:1)/size); // 越近尾聲仍沒有棟，越要緊
    memo.set(key,value);return value};
  const full=(1<<v.hand.length)-1,worth=m=>v.hand.reduce((sum,x,i)=>m>>i&1?sum+(TILES[x].civil?TILES[x].r/11:TILES[x].r/7):sum,0);
  const has=v.dong[v.seat]>0,out=[],add=(g,down,value)=>out.push({t:g.ids,down,value:value+.004*worth(full&~g.m)});
  const k=v.trick;
  if(!k){for(const g of all){const rest=full&~g.m;add(g,false,(1-g.risk)*(rest?hope(rest,true,true):1)+g.risk*hope(rest,has,false))}}
  else{
    const later=[];for(let p=NEXT[v.seat];p!==k.lead;p=NEXT[p])later.push(p);
    const no=barred(k,v.dong[v.seat]);
    for(const g of subsets(v.hand,k.n)){const rest=full&~g.m,s=shape(g.ids);
      add(g,true,hope(rest,has,false));
      if(!no&&higher(s,k.s)){const r=risk(s,v,later,outside,above);add(g,false,(1-r)*(rest?hope(rest,true,true):1)+r*hope(rest,has,false))}}
  }
  const best=out.reduce((a,b)=>b.value>a.value+1e-9?b:a);
  return{t:best.t,down:best.down};
}
// 外面的牌可以組成的牌型（只用來數更大的有多少個，單隻也算）
function outsideGroups(ids,n){
  if(n===1)return ids.map(x=>[x]);
  const c=i=>ids.filter(x=>TILES[x].civil&&TILES[x].i===i),m=i=>ids.filter(x=>!TILES[x].civil&&TILES[x].i===i),out=[];
  if(n===2){for(let i=0;i<11;i++)if(c(i).length===2)out.push(c(i));for(const i of[0,1,2,4])if(m(i).length===2)out.push(m(i))}
  for(let i=0;i<4;i++){const a=c(i),b=m(MATE[i]);
    if(n===2)a.forEach(x=>b.forEach(y=>out.push([x,y])));
    if(n===3){if(a.length===2)b.forEach(y=>out.push([...a,y]));if(b.length===2)a.forEach(x=>out.push([x,...b]))}
    if(n===4&&a.length===2&&b.length===2)out.push([...a,...b])}
  return out;
}

// ---------- 訊息 ----------
const isPause=(s,T)=>!!T.trick&&T.trick.done&&s.seen<T.tricks.length;
// 升起的牌不能先出，說明原因
function whyNot(ids){
  const t=ids.map(x=>TILES[x]),n=ids.length,c=t.filter(x=>x.civil),m=t.filter(x=>!x.civil);
  if(n>4)return"最多出四隻牌，請放下幾隻。";
  if(n===4)return"四隻牌要是一對文子配一對武子，例如雙天配兩隻九。";
  if(n===3)return"三隻牌要是天九、地八、人七或和五，再加一隻同樣的。";
  if(c.length===2)return"這兩隻文子不同，不成一對。";
  if(m.length===2)return"這兩隻武子不成一對。大頭六只可以配三雞。";
  const mate=MATE[c[0].i];
  return mate===undefined?`${c[0].name}不能配武子，要兩隻${c[0].name}才成一對。`:`${c[0].name}要配${MILITARY[mate][MILITARY[mate].length-1]}，不能配${m[0].name}。`;
}
// 訊息欄寫甚麼，按鈕有哪些。go 是主按鈕（出牌、打出、繼續、看結果）；down 是墊牌，只在跟牌時有。ok 是現在可不可以按
function status(s,T){
  const t=T.trick,sel=s.sel,n=sel.length,q=x=>LIANG[x]+"隻",say=(msg,label,ok,down)=>({msg,go:{label,ok},down});
  if(isPause(s,T)){
    const w=WHO[t.best];
    return T.turn===null?say(`最後一輪，${w}的${t.s.name}最大。${w}結了這一局。`,"看結果",true):say(`${w}的${t.s.name}最大，收${LIANG[t.n]}棟。下一輪由${w}先出。`,"繼續",true);
  }
  if(T.turn!==ME){
    const last=t&&!t.done&&t.plays[t.plays.length-1];
    return say(last?`${WHO[last.seat]}${last.down?`墊了${q(t.n)}牌`:(last.seat===t.lead?"出":"打")+t.s.name}。輪到${WHO[T.turn]}。`:`由${WHO[T.turn]}先出牌。`,"出牌",false);
  }
  if(T.leading){
    const g=shape(sel),start=t?`你收了${LIANG[t.n]}棟，由你先出。`:"新一局，由你先出。";
    if(!n)return say(start+"請點選要出的牌。","出牌",false);
    return g?say(s.note?`提示：可以先出${g.name}。`:`${g.name}，可以出。`,"出牌",true):say(whyNot(sel),"出牌",false);
  }
  const follow=(msg,play,down)=>say(msg,"打出",play,{ok:down}),best=`${WHO[t.best]}的${t.s.name}最大`,can=subsets(T.hands[ME],t.n).some(x=>beats(T,ME,x.ids));
  if(barred(t,T.dong[ME]))return follow(n===1?"你未有棟，最後一隻不能結，只可以墊牌。":"你未有棟，最後一隻不能結。請點選這隻牌來墊。",false,n===1);
  if(!n)return follow(can?`${best}。請選${q(t.n)}牌。`:`${best}，你沒有更大的。請選${q(t.n)}牌來墊。`,false,false);
  if(n<t.n)return follow(`${best}。還要多選${q(t.n-n)}牌。`,false,false);
  if(n>t.n)return follow(`這一輪每人出${q(t.n)}牌，請放下${n-t.n>4?"幾":LIANG[n-t.n]}隻。`,false,false);
  const wins=beats(T,ME,sel),what=n===1?TILES[sel[0]].name:`這${q(n)}`;
  if(s.note==="hintdown")return follow(`提示：墊${what}，留住較好的牌。`,wins,true);
  if(wins)return follow(`${s.note?"提示：打出":""}${shape(sel).name}，大過${WHO[t.best]}的${t.s.name}。${s.note?"":"可以打出，也可以墊牌。"}`,true,true);
  return follow(s.told?`${what}不夠大，只可以墊牌。`:`${what}不夠大，只可以墊牌：牌面向下，不能再用。`,false,true);
}

// ---------- 畫面 ----------
let shown=-1,ordering=false; // shown：上次畫到第幾手；ordering：正在看牌的大小
const full=x=>{const t=TILES[x];return t.civil||x===BIG6||x===SMALL3?t.name:`${t.name}，${num(+t.d[0])}點和${num(+t.d[1])}點`};
function seatHTML(T,p){
  const k=T.trick,play=k&&k.plays.find(x=>x.seat===p),best=k&&k.best===p&&play,now=T.turn===p&&!(k&&k.done&&!T.leading);
  // 電腦墊的牌不寫是哪一隻，只寫哪一家、第幾輪、第幾隻
  const name=(x,i)=>play.down&&p!==ME?`b${p}-${T.tricks.length-(k.done?1:0)}-${i}`:"x"+x;
  const tiles=play?play.t.map((x,i)=>`<span class="tg-d">${named(domino(TILES[x].d,play.down),name(x,i),"p"+p)}</span>`).join(""):"";
  const word=play?(play.down?`墊${LIANG[play.t.length]}隻`:best?`<span>${k.s.name}</span><b>最大</b>`:shape(play.t).name):"";
  return`<section class="tg-s s${p}${now?" now":""}" aria-label="${WHO[p]}"><h2><span data-seat="p${p}">${WHO[p]}</span> ${T.dong[p]}棟</h2><div class="tg-t" data-f="t${p}" ${play?`role="img" aria-label="${play.down?`墊了${LIANG[play.t.length]}隻牌`:play.t.map(full).join("、")}"`:""}>${tiles}</div><p${play&&play.down?' class="d"':""}>${word}</p></section>`;
}
function draw(){
  ordering=false;
  const s=k.s,T=table(s);
  if(s.over){shown=-1;end(T);return}
  const st=status(s,T),pause=isPause(s,T),mine=T.turn===ME&&!pause,t=T.trick;
  // 每一組牌貼在一起，組與組之間留一線空位
  const hand=arrange(T.hands[ME]).map(g=>`<div class="tg-g">${g.map(x=>`<button class="tg-c" data-g="pick" data-i="${x}" aria-pressed="${s.sel.includes(x)}" aria-label="${full(x)}">${named(domino(TILES[x].d),"x"+x)}<span class="v">${TILES[x].name}</span></button>`).join("")}</div>`).join("");
  play({msg:st.msg,
    board:`<div class="tg-table">${[2,1,0,3].map(p=>seatHTML(T,p)).join("")}<button class="tg-b order" data-g="order">牌的<br>大小</button><button class="tg-b deal" data-g="${k.canReturn()?"old":"new"}">${k.canReturn()?"返回<br>上一局":"新<br>一局"}</button></div><div class="tg-hand${mine?"":" wait"}" data-f="hand" role="group" aria-label="你的牌">${hand}</div>`,
    bar:[pbtn("go",st.go.label,{main:st.go.ok&&s.note!=="hintdown",off:!st.go.ok}),...(st.down?[pbtn("down","墊牌",{main:st.down.ok&&(!st.go.ok||s.note==="hintdown"),off:!st.down.ok})]:[]),pbtn("hint","提示",{off:!mine}),pbtn("undo","退一步",{off:!k.past.length})]});
  layout(t?t.n:1);
  if(shown!==s.moves.length){const b=$(".pboard");if(b.scrollHeight>b.clientHeight+1)b.scrollTop=t&&t.best===2?0:b.scrollHeight;shown=s.moves.length}
}
// 手牌每隻的闊度，和桌上的牌可以有多高
const LEAST=52,TIGHT=56,MOST=104,NARROW=374; // 闊度少於 NARROW 時手牌分兩行，每行四隻，見 tiengow.css
function layout(n){
  const b=$(".pboard"),area=$(".tg-table"),rem=parseFloat(getComputedStyle(document.documentElement).fontSize),set=(name,px)=>b.style.setProperty(name,px+"px");
  const width=fit(1,1e-9),gap=width<390?2:4; // 手牌左右各留 4px，組與組之間最多七條空位
  set("--hg",gap);set("--hw",innerWidth<NARROW?Math.min(48,Math.floor((width-8)/4-1.15*rem-2)):Math.min(60,Math.floor((width-8-7*gap)/8*4)/4));
  // 兩行座位以外剩下的高度，用現在的牌高量度
  const spare=high=>{set("--ph",high);set("--pw",high/2);return b.clientHeight-$(".tg-hand").offsetHeight-$(".tg-s.s2").offsetHeight-$(".tg-s.s0").offsetHeight-.6*rem};
  let least=LEAST,left=spare(least);
  if(left<0){area.classList.add("tight");least=TIGHT;left=spare(least)}
  const high=Math.max(least,Math.min(MOST,least+left/2)),wide=Math.floor(Math.min(high/2,($(".tg-s.s0").clientWidth-2*(n-1))/n));
  set("--pw",wide);set("--ph",2*wide);
  const h=$(".tg-hand");h.style.position=b.clientHeight-h.offsetHeight<140?"static":""; // 畫面太矮時，手牌不可蓋住整張枱
}
function end(T){
  const won=T.winner===ME,rows=[0,3,2,1].map(p=>`<tr${p===T.winner?' class="w"':""}><th scope="row">${WHO[p]}</th><td>${T.dong[p]}棟</td><td>${p===T.winner?"結":""}</td></tr>`).join("");
  finished({won,title:won?"你結了這一局":`${WHO[T.winner]}結了這一局`,
    body:`<p>最後一輪，${WHO[T.winner]}的${T.trick.s.name}最大。</p><table class="tg-end"><tbody>${rows}</tbody></table><p>下一局由${WHO[T.winner]}先出牌。</p>`,
    extra:k.past.length?`<button class="btn line" data-g="undo">退一步</button>`:""});
}

// ---------- 動作 ----------
function put(mv){
  const s=k.s;s.moves.push(mv);s.note="";s.sel=[];
  const T=table(s),t=T.trick;
  if(t.done&&T.turn===ME)s.seen=T.tricks.length; // 你贏了這一輪，直接由你先出，不用按「繼續」
  ready(T);
}
// 最後一輪只剩那幾隻牌，替她升起
function ready(T){if(T.turn===ME&&!isPause(k.s,T)&&!T.leading&&T.hands[ME].length===T.trick.n)k.s.sel=[...T.hands[ME]]}
function turn(){
  const s=k.s;if(s.over)return;
  const T=table(s);if(isPause(s,T)||T.turn===ME||T.turn===null)return;
  const seat=T.turn,count=s.moves.length;
  later(()=>{
    if(k.s!==s||s.moves.length!==count)return; // 這一手已經走了，或者換了局面：另有計時器接手
    put(decide(view(s,seat)));k.save();refresh()},T.leading?900:800);
}
function act(name,data){
  if(name==="order"){stopTimers();ordering=helping=true;refresh();const h=$("h1");if(h)h.focus({preventScroll:true});return}
  const s=k.s;if(s.over)return;
  const T=table(s),pause=isPause(s,T),st=status(s,T);
  if(name==="go"&&pause){s.seen=T.tricks.length;if(T.turn===null){s.over=true;s.started=true}k.save();refresh();return}
  if(T.turn!==ME||pause)return; // 未輪到她：訊息欄已寫着輪到誰
  if(name==="pick"){
    const x=+data.i;if(!T.hands[ME].includes(x))return;
    if(s.sel.includes(x))s.sel=s.sel.filter(y=>y!==x);
    else if(!T.leading&&T.trick.n===1)s.sel=[x]; // 只出一隻時，點另一隻便是換牌
    else s.sel=[...s.sel,x];
    s.note="";
  }else if(name==="hint"){const mv=decide(view(s,ME));s.sel=mv.t;s.note=mv.down?"hintdown":"hint"}
  else if(name==="go"||name==="down"){
    const button=st[name];if(!button||!button.ok)return;
    const mv={t:[...s.sel],down:name==="down"};
    k.mark();if(mv.down)s.told=true;put(mv);
  }else return;
  k.save();draw();if(name==="go"||name==="down")turn();
}

// ---------- 說明 ----------
const pic=(ds,name,no)=>`<li>${no?`<i>${no}</i>`:""}<div role="img" aria-label="${name}">${ds.map(d=>domino(d)).join("")}</div><b>${name}</b></li>`;
const order=()=>`<h2>文子：由大到小</h2><p>每款有兩隻，共二十二隻。次序是傳統定下的，不看點數。</p><ol class="tg-o">${CIVIL.map(([d,n],i)=>pic([d],n,i+1)).join("")}</ol>
<h2>武子：由大到小</h2><p>共十隻。同一格的兩隻一樣大。</p><ol class="tg-o wide">${MILITARY.map((m,i)=>pic(m.slice(0,-1),m[m.length-1],i+1)).join("")}</ol>
<h2>文武相配：由大到小</h2><p>天配九，地配八，人配七，和配五。兩隻武子，配哪一隻都可以。</p><ol class="tg-o wide">${MIX.map((n,i)=>pic([CIVIL[i][0],MILITARY[MATE[i]][0]],n,i+1)).join("")}</ol>
<h2>至尊</h2><p>大頭六和三雞。先出時沒有牌可以大過它；別人先出時，它不能用來打。</p><ol class="tg-o wide">${pic(["42","12"],"至尊")}</ol>`;
const help=()=>ordering?order():`<h2>怎樣算勝出</h2><p>四個人各有八隻牌。誰贏得最後一輪，便是「結」，即是勝出。之前收了多少棟，都不影響。</p>
<h2>出牌</h2><p>先出的人出一隻至四隻牌。其他人依次出同樣多的牌，逆時針輪流：你、下家、對家、上家。最大的人收下這一輪，再由他先出。</p>
<ul><li><b>打出</b>：你的牌是同一種牌型，而且更大。一樣大不算。</li><li><b>墊牌</b>：把同樣多的牌面向下放。不夠大時只可以墊牌；夠大也可以不打，改為墊牌。墊了的牌不能再用，也不會給人看見。</li></ul>
<h2>可以先出的牌</h2><ul><li>一隻：文子或武子。文子只和文子比，武子只和武子比。</li><li>兩隻：一對相同的文子；一對武子（兩隻九、八、七或五）；天九、地八、人七、和五；至尊。</li><li>三隻：天九、地八、人七或和五，再加一隻同樣的。多一隻文子的，和多一隻武子的，是兩種牌型。</li><li>四隻：一對天、地、人或和，配一對相配的武子。</li></ul>
<h2>棟</h2><p>收一輪單隻是一棟，兩隻是兩棟，如此類推。一局共八棟。</p><p>最後一輪如果是單隻，未有棟的人不能結，只可以墊牌。</p>
<h2>其他</h2><p>第一局抽籤決定誰先出，以後由結的人先出。三個電腦對手只看自己的牌和桌上打開的牌。這裏不計分，也不計錢。</p>${order()}`;

const k=keeper("tiengow",1,valid,fresh);
GAMES.tiengow={name:"天九",k,draw,turn,act,help,same,lib:{TILES,shape,higher,groups,arrange,table,view,decide,valid,status,illegal,fresh,put,NEXT,WHO}};
}
