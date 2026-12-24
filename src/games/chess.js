// ===== 象棋 =====
// 棋盤是 90 個交叉點：格 = 行*9+列，第 0 行是黑方底線，第 9 行是紅方底線。
// 棋子：1 至 7 是紅方 帥仕相傌車炮兵，加 8 是黑方。一步棋 = 起點<<7 | 終點。
{
const LETTERS="KAEHRCP",FULL="KAAEEHHRRCCPPPPPkaaeehhrrccppppp",START="rheakaehr..........c.....c.p.p.p.p.p..................P.P.P.P.P.C.....C..........RHEAKAEHR";
const code=ch=>ch==="."?0:ch<"a"?LETTERS.indexOf(ch)+1:LETTERS.indexOf(ch.toUpperCase())+9;
const letter=p=>p?p>8?LETTERS[p-9].toLowerCase():LETTERS[p-1]:".";
// \u4fe5 是紅方的車（人字邊）。Ming 字型沒有這個字，直接寫出來 build.py 會停；訊息用電話的字型，棋子上的由 ink() 拼成
const CAR="\u4fe5",GLYPH=` 帥仕相傌${CAR}炮兵 將士象馬車砲卒`,glyph=p=>GLYPH[p],row=i=>i/9|0,from=m=>m>>7,dest=m=>m&127;
const palace=(r,c,side)=>c>2&&c<6&&(side?r>=0&&r<3:r>6&&r<10);

// ---------- 走法表：每一點預先算好可到之處 ----------
const RAYS=[],HORSE=[],HORSE_AT=[],ELEPHANT=[],ADVISOR=[[],[]],KING=[[],[]],PAWN=[[],[]];
{
  const inside=(r,c)=>r>=0&&r<10&&c>=0&&c<9,line=[[-1,0],[1,0],[0,-1],[0,1]],slant=[[-1,-1],[-1,1],[1,-1],[1,1]];
  for(let i=0;i<90;i++){
    const r=row(i),c=i%9;
    RAYS[i]=line.map(([a,b])=>{const o=[];for(let y=r+a,x=c+b;inside(y,x);y+=a,x+=b)o.push(y*9+x);return o});
    HORSE[i]=[];HORSE_AT[i]=[];
    for(const[a,b]of line)for(const t of[-1,1]){const y=r+a*2+(a?0:t),x=c+b*2+(a?t:0);if(inside(y,x))HORSE[i].push([y*9+x,(r+a)*9+c+b])}
    // 反過來：哪一格的馬可以走到這裏，馬腳在哪裏
    for(const[a,b]of slant)for(const[y,x]of[[r+a*2,c+b],[r+a,c+b*2]])if(inside(y,x))HORSE_AT[i].push([y*9+x,(r+a)*9+c+b]);
    ELEPHANT[i]=slant.filter(([a,b])=>inside(r+a*2,c+b*2)&&(r+a*2>4)===(r>4)).map(([a,b])=>[(r+a*2)*9+c+b*2,(r+a)*9+c+b]);
    for(const s of[0,1]){
      ADVISOR[s][i]=slant.filter(([a,b])=>palace(r+a,c+b,s)).map(([a,b])=>(r+a)*9+c+b);
      KING[s][i]=line.filter(([a,b])=>palace(r+a,c+b,s)).map(([a,b])=>(r+a)*9+c+b);
      const ahead=s?1:-1,over=s?r>4:r<5;
      PAWN[s][i]=[[ahead,0],...(over?[[0,-1],[0,1]]:[])].filter(([a,b])=>inside(r+a,c+b)).map(([a,b])=>(r+a)*9+c+b);
    }
  }
}

// 搜索時每秒看幾十萬次，用一列數字比一對對快：[到，擋，到，擋…]
const JUMPS=[HORSE,ELEPHANT,HORSE_AT].map(t=>t.map(l=>Int32Array.from(l.flat())));

// ---------- 棋子的價值（一隻兵約 100 分），連同所在位置的加減。表只寫左半邊，左右相同 ----------
const WORTH={K:0,A:200,E:200,H:430,R:1000,C:470,P:100};
const PLACE={
  K:[[],[],[],[],[],[],[],[0,0,0,-45,-40],[0,0,0,-25,-20],[0,0,0,0,10]],
  A:[[],[],[],[],[],[],[],[0,0,0,-4,0],[0,0,0,0,8],[]],
  E:[[],[],[],[],[],[],[],[-8,0,0,0,10],[],[]],
  H:[[-10,-5,5,0,-5],[0,15,40,20,5],[10,20,30,35,20],[15,40,30,40,35],[5,25,30,35,40],[5,20,30,35,35],[5,10,20,20,22],[0,5,10,15,10],[-5,0,5,5,-30],[-20,-15,0,-5,-10]],
  R:[[15,15,15,30,20],[20,30,25,40,50],[15,15,15,30,30],[20,30,25,35,35],[20,25,25,35,35],[20,25,25,30,30],[10,15,15,25,25],[5,12,10,20,15],[0,10,10,20,10],[-15,10,5,20,0]],
  C:[[15,15,5,-5,-10],[10,10,5,-5,-10],[8,8,5,-5,0],[5,10,10,12,20],[5,5,10,10,20],[5,5,12,10,20],[5,5,12,10,20],[5,10,15,15,25],[5,5,10,10,10],[0,0,5,10,5]],
  P:[[5,10,15,25,30],[90,115,140,165,175],[85,110,130,150,155],[80,100,115,125,130],[60,75,85,90,95],[10,0,20,0,25],[0,0,0,0,10],[],[],[]]};
const SCORE=new Int32Array(16*90),KEY1=new Int32Array(16*90),KEY2=new Int32Array(16*90);
{
  const next=(()=>{let x=88172645;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return x}})(); // 固定的亂數，用來給每個局面一個編號
  for(let p=1;p<16;p++)if(p!==8)for(let i=0;i<90;i++){
    const l=LETTERS[(p&7)-1],r=p>8?9-row(i):row(i),c=i%9,v=WORTH[l]+(PLACE[l][r][Math.min(c,8-c)]||0);
    SCORE[p*90+i]=p>8?-v:v;KEY1[p*90+i]=next();KEY2[p*90+i]=next();
  }
}
const TURN1=0x5bd1e995|0,TURN2=0x1b873593|0;

// ---------- 棋盤引擎。畫面用一個，思考用另一個，互不干擾 ----------
const MATE=30000,INF=32000,DEEPEST=60;
const TT={n:1<<17};
function engine(){
  const B=new Uint8Array(90),KS=[0,0],K1=new Int32Array(400),K2=new Int32Array(400),TAKEN=new Uint8Array(400);
  const MV=[],SC=[],KILL=new Int32Array(200),HIST=new Int32Array(16*90);
  for(let i=0;i<DEEPEST+4;i++){MV.push(new Int32Array(140));SC.push(new Int32Array(140))}
  let side=0,score=0,n=0,k1=0,k2=0;

  function load(str,who){
    side=who;score=n=0;k1=who?TURN1:0;k2=who?TURN2:0;
    for(let i=0;i<90;i++){const p=B[i]=code(str[i]);if(p){const x=p*90+i;score+=SCORE[x];k1^=KEY1[x];k2^=KEY2[x];if((p&7)===1)KS[p>>3]=i}}
    K1[0]=k1;K2[0]=k2;
  }
  function make(m){
    const a=m>>7,b=m&127,p=B[a],t=B[b],x=p*90+a,y=p*90+b;
    TAKEN[n]=t;B[a]=0;B[b]=p;score+=SCORE[y]-SCORE[x];k1^=KEY1[x]^KEY1[y]^TURN1;k2^=KEY2[x]^KEY2[y]^TURN2;
    if(t){const z=t*90+b;score-=SCORE[z];k1^=KEY1[z];k2^=KEY2[z]}
    if((p&7)===1)KS[p>>3]=b;
    side^=1;n++;K1[n]=k1;K2[n]=k2;
  }
  function unmake(m){
    const a=m>>7,b=m&127,p=B[b],t=TAKEN[--n];
    B[a]=p;B[b]=t;score-=SCORE[p*90+b]-SCORE[p*90+a];if(t)score+=SCORE[t*90+b];
    if((p&7)===1)KS[p>>3]=a;
    side^=1;k1=K1[n];k2=K2[n];
  }
  function pass(){side^=1;k1^=TURN1;k2^=TURN2;TAKEN[n]=0;n++;K1[n]=k1;K2[n]=k2}
  function unpass(){side^=1;n--;k1=K1[n];k2=K2[n]}
  // s 方的帥（將）是否正被攻擊；兩帥對面也算
  function inCheck(s){
    const k=KS[s],foe=s?0:8,rays=RAYS[k];
    for(let d=0;d<4;d++){
      const ray=rays[d];let j=0,p=0;
      while(j<ray.length&&!(p=B[ray[j]]))j++;
      if(j===ray.length)continue;
      if(p===foe+5||(p===foe+1&&d<2))return true;
      if(p===foe+7&&j===0&&(d>1||d===(s?1:0)))return true;
      for(j++;j<ray.length;j++)if(p=B[ray[j]]){if(p===foe+6)return true;break}
    }
    const h=JUMPS[2][k];for(let i=0;i<h.length;i+=2)if(B[h[i]]===foe+4&&!B[h[i+1]])return true;
    return false;
  }
  // 寫出現時一方的走法（未查是否送帥）；caps 只要吃子的
  function gen(out,caps){
    let c=0;const own=side<<3;
    for(let i=0;i<90;i++){
      const p=B[i];if(!p||(p&8)!==own)continue;const a=i<<7,kind=p&7;
      if(kind===5||kind===6){
        const rays=RAYS[i];
        for(let d=0;d<4;d++){
          const ray=rays[d];let j=0,q=0;
          for(;j<ray.length;j++){if(q=B[ray[j]])break;if(!caps)out[c++]=a|ray[j]}
          if(j===ray.length)continue;
          if(kind===6){q=0;for(j++;j<ray.length;j++)if(q=B[ray[j]])break}
          if(q&&(q&8)!==own)out[c++]=a|ray[j];
        }
      }else if(kind===3||kind===4){
        const l=JUMPS[kind===4?0:1][i];
        for(let j=0;j<l.length;j+=2)if(!B[l[j+1]]){const q=B[l[j]];if(q?(q&8)!==own:!caps)out[c++]=a|l[j]}
      }else{
        const l=(kind===1?KING:kind===2?ADVISOR:PAWN)[side][i];
        for(let j=0;j<l.length;j++){const q=B[l[j]];if(q?(q&8)!==own:!caps)out[c++]=a|l[j]}
      }
    }
    return c;
  }
  const safe=m=>{make(m);const bad=inCheck(side^1);unmake(m);return!bad};
  function legal(){const o=[],c=gen(o,false);o.length=c;return o.filter(safe)}
  // 這個局面之前出現過沒有
  function repeated(){for(let i=n-4;i>=0;i-=2)if(K1[i]===k1&&K2[i]===k2)return true;return false}

  // ---------- 搜索 ----------
  function arrange(ply,first,caps){
    const mv=MV[ply],sc=SC[ply],c=gen(mv,caps);
    for(let i=0;i<c;i++){
      const m=mv[i],t=B[m&127],p=B[m>>7];
      sc[i]=m===first?1e9:t?1e6+Math.abs(SCORE[t*90+(m&127)])*16-WORTH[LETTERS[(p&7)-1]]:m===KILL[ply*2]?9e5:m===KILL[ply*2+1]?8e5:HIST[p*90+(m&127)];
    }
    return c;
  }
  function best(ply,i,c){ // 逐個取出分數最高的，不用全部排好
    const mv=MV[ply],sc=SC[ply];let b=i;for(let j=i+1;j<c;j++)if(sc[j]>sc[b])b=j;
    const m=mv[b],s=sc[b];mv[b]=mv[i];sc[b]=sc[i];mv[i]=m;sc[i]=s;return m;
  }
  function quiet(a,b,ply,q){ // 走到吃完子才算分，免得只看一半的兌子
    const chk=q<4&&inCheck(side);let top=-MATE+ply;
    if(!chk){top=side?-score:score;if(top>=b||ply>=DEEPEST)return top;if(top>a)a=top}
    else if(ply>=DEEPEST)return side?-score:score;
    const c=arrange(ply,0,!chk);
    for(let i=0;i<c;i++){
      const m=best(ply,i,c);make(m);
      if(inCheck(side^1)){unmake(m);continue}
      const v=-quiet(-b,-a,ply+1,q+1);unmake(m);
      if(v>top){top=v;if(v>a)a=v;if(v>=b)break}
    }
    return top;
  }
  const slot=()=>(k1^k2>>>7)&(TT.n-1);
  let first=0; // look 找到的上次最佳一步
  function look(d,a,b,ply){
    first=0;const i=slot();if(TT.a[i]!==k1||TT.b[i]!==k2||!TT.set[i])return null;
    first=TT.m[i];if(TT.d[i]<d)return null;
    let v=TT.v[i];if(v>MATE-200)v-=ply;else if(v<-MATE+200)v+=ply;
    const f=TT.set[i];return f===1||(f===2&&v>=b)||(f===3&&v<=a)?v:null;
  }
  function keep(d,v,flag,m,ply){
    const i=slot();if(v>MATE-200)v+=ply;else if(v<-MATE+200)v-=ply;
    TT.a[i]=k1;TT.b[i]=k2;TT.d[i]=d;TT.v[i]=v;TT.set[i]=flag;TT.m[i]=m;
  }
  function cut(m,d,ply){
    if(B[m&127])return;if(KILL[ply*2]!==m){KILL[ply*2+1]=KILL[ply*2];KILL[ply*2]=m}
    const h=B[m>>7]*90+(m&127);HIST[h]=Math.min(7e5,HIST[h]+d*d);
  }
  const armed=()=>{let v=0;for(let i=0;i<90;i++){const p=B[i];if(p>>3===side&&(p&7)>3&&(p&7)<7)v+=(p&7)===5?2:1}return v>1};
  const lazy=(i,d,m,chk)=>i>3&&d>2&&!chk&&!B[m&127]?1:0; // 排得後的靜着先看淺一層
  function flat(d,a,b,ply,nul){
    if(repeated())return 0;
    const chk=inCheck(side);if(chk&&ply<24)d++; // 被將軍時多看一步，但有限度
    if(d<=0||ply>=DEEPEST)return quiet(a,b,ply,0);
    const known=look(d,a,b,ply);if(known!==null)return known;
    const tt=first,a0=a;
    if(nul&&!chk&&d>1&&b<MATE-200&&armed()){pass();const v=-flat(d-3,-b,1-b,ply+1,false);unpass();if(v>=b)return b}
    const c=arrange(ply,tt,false);let top=-MATE+ply,bm=0,seen=0;
    for(let i=0;i<c;i++){
      const m=best(ply,i,c),r=lazy(seen,d,m,chk);make(m);
      if(inCheck(side^1)){unmake(m);continue}
      let v;
      if(!seen)v=-flat(d-1,-b,-a,ply+1,true);
      else{v=-flat(d-1-r,-a-1,-a,ply+1,true);if(v>a&&(r||v<b))v=-flat(d-1,-b,-a,ply+1,true)}
      unmake(m);seen++;
      if(v>top){top=v;bm=m;if(v>a)a=v;if(v>=b){cut(m,d,ply);break}}
    }
    keep(d,top,top>=b?2:top>a0?1:3,bm,ply);return top;
  }
  // 和 flat 相同，但中途可以停下（generator），讓畫面有空回應。只用在上面幾層，因為停頓有代價
  function*deep(d,a,b,ply,nul){
    if(d<2||ply>=DEEPEST)return flat(d,a,b,ply,nul);
    yield;
    if(repeated())return 0;
    const chk=inCheck(side);if(chk&&ply<24)d++; // 被將軍時多看一步，但有限度
    const known=look(d,a,b,ply);if(known!==null)return known;
    const tt=first,a0=a;
    if(nul&&!chk&&b<MATE-200&&armed()){pass();const v=-(yield*deep(d-3,-b,1-b,ply+1,false));unpass();if(v>=b)return b}
    const c=arrange(ply,tt,false);let top=-MATE+ply,bm=0,seen=0;
    for(let i=0;i<c;i++){
      const m=best(ply,i,c),r=lazy(seen,d,m,chk);make(m);
      if(inCheck(side^1)){unmake(m);continue}
      let v;
      if(!seen)v=-(yield*deep(d-1,-b,-a,ply+1,true));
      else{v=-(yield*deep(d-1-r,-a-1,-a,ply+1,true));if(v>a&&(r||v<b))v=-(yield*deep(d-1,-b,-a,ply+1,true))}
      unmake(m);seen++;
      if(v>top){top=v;bm=m;if(v>a)a=v;if(v>=b){cut(m,d,ply);break}}
    }
    keep(d,top,top>=b?2:top>a0?1:3,bm,ply);return top;
  }
  // moves：准走的棋。margin：和最佳一步相差多少分以內的都可以選。結果隨時在 info.best
  function*root(moves,depth,margin,rand,info){
    if(!TT.a)Object.assign(TT,{a:new Int32Array(TT.n),b:new Int32Array(TT.n),v:new Int16Array(TT.n),m:new Int16Array(TT.n),d:new Int8Array(TT.n),set:new Uint8Array(TT.n)});
    TT.set.fill(0);KILL.fill(0);HIST.fill(0);
    let list=moves.map(m=>({m,v:-INF}));info.best=moves[0];
    if(moves.length===1)return;
    for(let d=1;d<=depth;d++){
      let top=-INF,bm=0;list.forEach(x=>x.v=-INF);
      for(const x of list){
        const a=Math.max(-INF,top-margin);make(x.m);
        let v;if(top===-INF||margin)v=-(yield*deep(d-1,-INF,-a,1,true));
        else{v=-(yield*deep(d-1,-a-1,-a,1,true));if(v>a)v=-(yield*deep(d-1,-INF,-a,1,true))}
        unmake(x.m);x.v=v;
        if(v>top){top=v;bm=x.m;if(!margin)info.best=bm;info.score=v}
        yield;
      }
      const near=list.filter(x=>x.m===bm||x.v>top-margin);info.depth=d;
      if(margin)info.best=near[Math.floor(rand()*near.length)].m;
      list.sort((x,y)=>(y.m===bm)-(x.m===bm)||y.v-x.v);
      if(Math.abs(top)>MATE-200)return;
    }
  }
  return{B,load,make,unmake,inCheck,gen,safe,legal,root,side:()=>side,ply:()=>n,score:()=>score,same:(i,j)=>K1[i]===K1[j]&&K2[i]===K2[j]};
}

// ---------- 規則 ----------
// 局面 s：from 是最近一次吃子之後（或開局時）的棋盤，side 是當時輪到誰，moves 是之後走過的棋。
// 重複和五十步都只看這一段，因為吃了子便不會再回到從前的局面。
const E=engine();
const turnOf=s=>s.side^(s.moves.length&1);
const load=(s,e=E)=>{e.load(s.from,s.side);s.moves.forEach(e.make)};
const board=s=>{load(s);return Array.from(E.B)};
// 以下兩個都看引擎現在的局面，引擎要由 from 起一步步走到這裏；checks[i] 是走了 i 步之後有沒有將軍
const times=()=>{const n=E.ply();let t=1;for(let j=n-2;j>=0;j-=2)if(E.same(j,n))t++;return t};
// 剛走的一步是不是長將：局面第三次出現，由倒數第二次起自己步步將軍，而對方不是
function endless(checks){
  const n=E.ply(),same=[];for(let j=n-2;j>=0;j-=2)if(E.same(j,n))same.push(j);
  if(same.length<2)return false;
  const all=t=>{for(let j=t;j>same[1];j-=2)if(!checks[j])return false;return true};
  return all(n)&&!all(n-1);
}
// 准走的棋 ok，和因長將而不准的棋 long
function choices(s){
  const checks=[false];E.load(s.from,s.side);
  s.moves.forEach((m,i)=>{E.make(m);checks[i+1]=E.inCheck(E.side())});
  const ok=[],long=[],n=s.moves.length;
  for(const m of E.legal()){
    E.make(m);checks[n+1]=E.inCheck(E.side());
    const ban=endless(checks);E.unmake(m);(ban?long:ok).push(m);
  }
  return{ok,long};
}
// 完了沒有：null，或 {win:0 紅 1 黑 -1 和, why}
function outcome(s){
  const c=choices(s),me=turnOf(s);
  if(!c.ok.length)return{win:me^1,why:c.long.length?"long":E.inCheck(me)?"mate":"stale"};
  if(times()>=4)return{win:-1,why:"again"};
  return s.moves.length>=100?{win:-1,why:"fifty"}:null;
}
function commit(s,m){
  const b=board(s),me=turnOf(s),taken=b[dest(m)];
  s.last[me]=m;s.sel=-1;s.hint=0;s.ask=false;
  if(taken){b[dest(m)]=b[from(m)];b[from(m)]=0;s.from=b.map(letter).join("");s.side=me^1;s.moves=[];s.gone+=letter(taken)}
  else s.moves.push(m);
  s.over=!!outcome(s);
}

// ---------- 存檔 ----------
const int=(x,a,b)=>Number.isInteger(x)&&x>=a&&x<=b,isMove=m=>int(m,1,(89<<7)+89)&&dest(m)<90;
const tidy=str=>[...str].sort().join("");
const FULL_SORTED=tidy(FULL);
function placed(p,i){
  const s=p>>3,k=p&7,r=row(i),c=i%9,home=s?r:9-r;
  if(k===1)return palace(r,c,s);
  if(k===2)return palace(r,c,s)&&(home+c)%2===1; // 仕只在斜線上的五點
  if(k===3)return home<5&&["2 6","","0 4 8","","2 6"][home].split(" ").includes(""+c);
  return k!==7||(home>4||((home===3||home===4)&&c%2===0));
}
// 由 from 起，每一步都要是當時准走的，而且棋局未完
function playable(s){
  E.load(s.from,s.side);if(E.inCheck(s.side^1))return false;
  // 能走出這一步，便不會是將死或困斃，所以只須再看重複；步數上限由 valid 看
  const checks=[false],o=[];
  for(const m of s.moves){
    if(times()>=4||E.B[dest(m)])return false;
    o.length=E.gen(o,false);if(!o.includes(m)||!E.safe(m))return false;
    E.make(m);checks.push(E.inCheck(E.side()));if(endless(checks))return false;
  }
  return true;
}
// 打開時要查現在的局面和最多二十個退一步的局面，它們多數是同一段棋的開頭：查過整段，便不用逐個再走一次
let checked=null;
const begins=s=>!!checked&&s.from===checked.from&&s.side===checked.side&&s.moves.length<checked.moves.length&&s.moves.every((m,i)=>m===checked.moves[i]);
function valid(s){
  if(typeof s.from!=="string"||typeof s.gone!=="string"||s.from.length!==90||tidy(s.from.replace(/\./g,"")+s.gone)!==FULL_SORTED||/k/i.test(s.gone))return false;
  if(![...s.from].every((ch,i)=>ch==="."||placed(code(ch),i)))return false;
  if(!int(s.side,0,1)||!Array.isArray(s.moves)||s.moves.length>100||!s.moves.every(isMove))return false;
  const part=begins(s);
  if(!part&&!playable(s))return false;
  if(!Array.isArray(s.last)||s.last.length!==2||!s.last.every(m=>m===0||isMove(m)))return false;
  if(![s.over,s.ask,s.shown].every(x=>typeof x==="boolean")||s.over!==(!part&&!!outcome(s)))return false; // 之後還有棋走的局面，一定未完
  if(!part)checked={from:s.from,side:s.side,moves:s.moves.slice()};
  if(!Array.isArray(s.msg)||!Object.hasOwn(SAY,s.msg[0])||!s.msg.slice(1).every(x=>int(x,0,90)))return false;
  const mine=!s.over&&turnOf(s)===0;
  if(!int(s.sel,-1,89)||!int(s.hint,0,(89<<7)+89)||(!mine&&(s.sel>=0||s.ask)))return false;
  if(s.sel<0)return s.hint===0;
  const ok=choices(s).ok;return ok.some(m=>from(m)===s.sel)&&(s.hint===0||(from(s.hint)===s.sel&&ok.includes(s.hint)));
}
// b 可不可以是由 a 走下去的：同一段棋、a 是 b 的開頭；或者 b 已再吃了子（gone 順次序記下），而雙方各走一步最多改變四個位置
const apart=(x,y)=>x.filter((p,i)=>p!==y[i]).length;
const same=(a,b)=>a.from===b.from&&a.side===b.side?a.moves.length<=b.moves.length&&a.moves.every((m,i)=>m===b.moves[i])
  :b.gone.length>a.gone.length&&b.gone.startsWith(a.gone)&&apart(board(a),board(b))<=4;
const fresh=()=>({from:START,side:0,moves:[],gone:"",last:[0,0],sel:-1,hint:0,ask:false,over:false,shown:false,msg:["start"]});
const k=keeper("chess",1,valid,fresh);

// ---------- 說話。存檔裏只存代號和棋子，不存文字 ----------
const SAY={
  start:()=>"你用紅棋，先走。請按一隻紅色的棋子。",
  back:()=>"已退回一步，輪到你走。",
  pick:(p,n)=>`${glyph(p)}有${num(n)}處可走，請按有記號的地方。`,
  pickLong:p=>`${glyph(p)}若再這樣將軍，便是長將，不准。請走別處。`,
  drop:()=>"已放下。請按一隻紅色的棋子。",
  empty:()=>"請先按一隻紅色的棋子。",
  theirs:p=>`${glyph(p)}是對手的棋子。你用紅色的。`,
  far:p=>`${glyph(p)}現在吃不到這隻棋子。`,
  think:()=>"對手正在想…",
  thinkCheck:()=>"將軍！對手正在想…",
  seek:()=>"正在找一步好棋…",
  hint:p=>`可以考慮走${glyph(p)}，走到有雙圈的地方。`,
  went:p=>`對手走了${glyph(p)}，輪到你走。`,
  took:(p,q)=>`對手用${glyph(p)}吃了${glyph(q)}，輪到你走。`,
  wentCheck:p=>`將軍！對手走了${glyph(p)}，請保護帥。`,
  tookCheck:(p,q)=>`將軍！對手用${glyph(p)}吃了${glyph(q)}，請保護帥。`,
  leg:()=>"馬腳被蹩住，這隻傌走不動。",
  eye:()=>"象眼被塞住，這隻相走不動。",
  own:p=>`${glyph(p)}可去的地方都有自己的棋子。`,
  shut:p=>`${glyph(p)}的四面都被擋住，走不動。`,
  pinned:p=>`${glyph(p)}走開便會被將軍，不可以走。`,
  facing:p=>`${glyph(p)}走開，帥便和將對面，不可以走。`,
  noHelp:p=>`正被將軍，走${glyph(p)}救不了帥。請走別的。`,
  kingStuck:()=>"帥走到哪裏都會被吃，請走別的棋子。",
  long:p=>`再走${glyph(p)}便是長將，不准。請走別的棋子。`,
  legTo:()=>"馬腳被蹩住，去不到那裏。",
  eyeTo:()=>"象眼被塞住，去不到那裏。",
  river:()=>"相不可以過河。",
  dangerTo:()=>"走到那裏，帥會被吃，不可以走。",
  facingTo:()=>"帥和將不可以對面，中間要有棋子。",
  longTo:()=>"再這樣將軍便是長將，不准。請走別處。",
  over:()=>""};
const ENDING={
  mate:["對手的將被將死，無路可走。","你的帥被將死，無路可走。"],
  stale:["困斃：對手沒有一步可以走。","困斃：你沒有一步可以走。"],
  long:["對手只剩下長將的棋，不准走，因此算輸。","你只剩下長將的棋，不准走，因此算輸。"],
  again:"同一個局面出現了四次，算和棋。",fifty:"雙方各走了五十步，都沒有吃子，算和棋。"};
const ending=o=>({title:["你勝了","這一局對手勝","和局"][o.win<0?2:o.win],body:o.win<0?ENDING[o.why]:ENDING[o.why][o.win]});

// 走了 m 之後不合法，是因為兩帥對面，還是會被吃
function faces(m){
  E.make(m);const a=E.B.indexOf(1),b=E.B.indexOf(9);let clear=a%9===b%9;
  for(let i=b+9;clear&&i<a;i+=9)if(E.B[i])clear=false;
  E.unmake(m);return clear;
}
// 為甚麼這隻棋子走不動（沒有一步准走時才問）
function whyStuck(s,i,long){
  load(s);const p=E.B[i],kind=p&7,o=[],n=E.gen(o,false),mine=o.slice(0,n).filter(m=>from(m)===i);
  if(long.some(m=>from(m)===i))return["long",p];
  if(!mine.length){
    if(kind===4)return HORSE[i].some(([t,leg])=>E.B[leg])?["leg"]:["own",p];
    if(kind===3)return ELEPHANT[i].some(([t,eye])=>E.B[eye])?["eye"]:["own",p];
    return kind===5||kind===6?["shut",p]:["own",p];
  }
  if(kind===1)return["kingStuck"];
  if(E.inCheck(0))return["noHelp",p];
  return mine.every(faces)?["facing",p]:["pinned",p];
}
// 拿着 a，按了去不到的 b：有特別原因便說，沒有便回傳 null
function whyNot(s,a,b,long){
  load(s);const m=a<<7|b,kind=E.B[a]&7,o=[],n=E.gen(o,false),at=o.indexOf(m);
  if(long.includes(m))return["longTo"];
  if(at>=0&&at<n)return faces(m)?["facingTo"]:["dangerTo"];
  if(kind===4&&HORSE[a].some(([t])=>t===b))return["legTo"];
  if(kind===3){if(ELEPHANT[a].some(([t])=>t===b))return["eyeTo"];if(row(b)<5&&Math.abs(row(a)-row(b))===2&&Math.abs(a%9-b%9)===2)return["river"]}
  return null;
}

// ---------- 電腦 ----------
// slip：有多少機會故意走次一等的棋；wide：那時最多可以差多少分
const LEVELS=[
  {name:"輕鬆",depth:1,ms:300,margin:25,slip:.4,wide:85},
  {name:"普通",depth:3,ms:600,margin:12,slip:0,wide:0},
  {name:"用心",depth:20,ms:1000,margin:0,slip:0,wide:0,loose:8}]; // loose：開局頭幾步有點變化，不會每局一樣
const HINT={depth:20,ms:600,margin:0,slip:0};
const WAIT=800,SLICE=25; // 毫秒：先等一等，讓人看清上一步；每次思考多久便讓一讓畫面
let level=(l=>int(l,0,2)?l:1)(store.get("chess.level",1));
const GLIDE=500; // 棋子走一步要多久：比 WAIT 短，走完停一停，電腦才開始想
let job=null,mind=null;
let going=null; // 正在走的一步 {s, m, at 幾時開始, ate 吃了甚麼}：途中重畫，便由那裏走下去
function ponder(s,lv,rand=Math.random){
  mind=mind||engine();const moves=choices(s).ok,info={best:0,depth:0,score:0};load(s,mind);
  let margin=lv.slip&&rand()<lv.slip?lv.wide:lv.margin;
  if(lv.loose&&s.from===START&&s.moves.length<8)margin=lv.loose;
  return{gen:mind.root(moves,lv.depth,margin,rand,info),info,ms:lv.ms,used:0,longest:0};
}
// 想一小段。想完或夠時間便回傳 true
function slice(j,ms){
  const t=performance.now();let r;do r=j.gen.next();while(!r.done&&performance.now()-t<ms);
  const d=performance.now()-t;j.used+=d;j.longest=Math.max(j.longest,d);return r.done||(j.used>=j.ms&&j.info.depth>0); // 電話再忙，也至少把每一步看過一遍
}
function step(){
  const j=job,s=k.s;if(!slice(j,SLICE)){later(step,0);return}
  job=null;const m=j.info.best;load(s);const p=E.B[from(m)],q=E.B[dest(m)];GAMES.chess.lib.last=j; // 測試用來看想了多久
  
  if(s.ask){s.ask=false;s.sel=from(m);s.hint=m;s.msg=["hint",p]}
  else{going={s,m,at:performance.now(),ate:q};commit(s,m);load(s);const c=E.inCheck(0)?"Check":"";s.msg=s.over?["over"]:q?["took"+c,p,q]:["went"+c,p]}
  k.save();refresh();
}
function turn(){
  stopTimers();const s=k.s;if(s.over||(turnOf(s)===0&&!s.ask)){job=null;return} // 轉動電話時會再叫一次，先停舊的
  if(job&&job.s===s&&job.ask===s.ask){later(step,Math.max(0,job.due-performance.now()));return}
  job=Object.assign(ponder(s,s.ask?HINT:LEVELS[level]),{s,ask:s.ask,due:performance.now()+(s.ask?0:WAIT)});later(step,s.ask?0:WAIT);
}

// ---------- 玩家 ----------
function tap(i){
  const s=k.s;if(s.over||turnOf(s)!==0)return;
  stopTimers();job=null;s.ask=false;
  const{ok,long}=choices(s),p=(load(s),E.B[i]),m=s.sel<<7|i;
  if(s.sel>=0&&ok.includes(m)){
    s.sel=-1;s.hint=0;s.msg=["back"];k.mark(); // 退回來時便是這個樣子
    going={s,m,at:performance.now(),ate:p};commit(s,m);load(s);s.msg=s.over?["over"]:[E.inCheck(1)?"thinkCheck":"think"];
  }else if(p&&p<8){
    s.hint=0;
    if(i===s.sel){s.sel=-1;s.msg=["drop"]}
    else{const n=ok.filter(x=>from(x)===i).length;s.sel=n?i:-1;s.msg=n?long.some(x=>from(x)===i)?["pickLong",p]:["pick",p,n]:whyStuck(s,i,long)}
  }else if(s.sel>=0){
    const why=whyNot(s,s.sel,i,long);load(s);s.msg=why||(p?["far",E.B[s.sel]]:["drop"]);
    if(!why&&!p){s.sel=-1;s.hint=0}
  }else s.msg=p?["theirs",p]:["empty"];
  k.save();refresh();
}
function act(name,d){
  const s=k.s;
  if(name==="level"){if(int(+d.i,0,2)){level=+d.i;store.set("chess.level",level);job=null;refresh()}}
  else if(name==="end"){if(s.over){s.shown=true;k.save();refresh()}}
  else if(name==="hint"){if(!s.over&&turnOf(s)===0){s.sel=-1;s.hint=0;s.ask=true;s.msg=["seek"];k.save();refresh()}}
  else if(name==="pt")tap(+d.i);
}

// ---------- 畫 ----------
const RED="#A2362B",BLACK="#26140F",MARK="#11545E";
// 紅棋雙圈，黑棋一道粗圈：不看顏色也分得出
function piece(p,held){
  const red=p<8,ink=red?held?"#7E1F1A":RED:BLACK; // 拿起時底色較深，字也要深些才夠清楚
  return`<g class="man"><circle cx="50" cy="53.500" r="44.500" fill="#7A4A26"/><circle cx="50" cy="49" r="44.500" fill="${held?"#F0BE5E":"#F6E6C2"}" stroke="#7A4A26" stroke-width="1.500"/>${red?`<circle cx="50" cy="49" r="41" fill="none" stroke="${ink}" stroke-width="2.600"/><circle cx="50" cy="49" r="36.500" fill="none" stroke="${ink}" stroke-width="2"/>`:`<circle cx="50" cy="49" r="39.500" fill="none" stroke="${ink}" stroke-width="6"/>`}<g text-anchor="middle" font-family="MingD,Songti TC,serif" font-weight="900" font-size="57" fill="${ink}">${red&&(p&7)===5?`<svg x="0" y="0" width="39" height="100" viewBox="0 0 39 100" overflow="hidden"><text x="50" y="69.500">傌</text></svg><text transform="translate(59.500 69.500) scale(.66 1)">車</text>`:`<text x="50" y="69.500">${glyph(p)}</text>`}</g></g>`;
}
const corners=(a,l,col,w)=>{const b=100-a;return`<path d="M${a} ${a+l}V${a}H${a+l}M${b-l} ${a}H${b}V${a+l}M${b} ${b-l}V${b}H${b-l}M${a+l} ${b}H${a}V${b-l}" fill="none" stroke="${col}" stroke-width="${w}"/>`};
const PAPER=(()=>{
  const x=c=>50+c*100,L="#6B1B1D";let d="",marks="";
  for(let r=0;r<10;r++)d+=`M50 ${x(r)}H850`;
  for(let c=0;c<9;c++)d+=c%8?`M${x(c)} 50V450M${x(c)} 550V950`:`M${x(c)} 50V950`;
  d+="M350 50L550 250M550 50L350 250M350 950L550 750M550 950L350 750";
  for(const[c,r]of[[1,2],[7,2],[1,7],[7,7],...[0,2,4,6,8].flatMap(c=>[[c,3],[c,6]])])for(const a of[-1,1])if(inFile(c+a))for(const b of[-1,1])marks+=`M${x(c)+a*9} ${x(r)+b*27}V${x(r)+b*9}H${x(c)+a*27}`;
  // 河上的水紋
  let wave="";for(const y of[477,500,523])for(const s of[60,380,760])wave+=`M${s} ${y}q10 -11 20 0t20 0t20 0t20 0${s===380?"t20 0t20 0t20 0":""}`;
  return`<svg class="paper" viewBox="0 0 900 1000" aria-hidden="true"><defs><linearGradient id="xqfold" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#8A5A2E" stop-opacity="0"/><stop offset=".48" stop-color="#8A5A2E" stop-opacity=".2"/><stop offset=".52" stop-color="#FFF8E4" stop-opacity=".55"/><stop offset="1" stop-color="#FFF8E4" stop-opacity="0"/></linearGradient><radialGradient id="xqage" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#B98548" stop-opacity="0"/><stop offset="1" stop-color="#B98548" stop-opacity=".38"/></radialGradient></defs>
  <path d="M0 0H900V1000H0z" fill="#EBD8AE"/><path d="M0 0H900V1000H0z" fill="url(#xqage)"/><path d="M0 485H900V515H0z" fill="url(#xqfold)"/>
  <path d="M30 30H870V970H30z" fill="none" stroke="${L}" stroke-width="9"/><path d="${d}${marks}" fill="none" stroke="${L}" stroke-width="3"/><path d="${wave}" fill="none" stroke="${L}" stroke-width="2" opacity=".5"/>
  <g font-family="MingD,Songti TC,serif" font-weight="900" font-size="70" fill="${L}" text-anchor="middle"><text x="205" y="525">楚</text><text x="305" y="525">河</text><text x="595" y="525">漢</text><text x="695" y="525">界</text></g></svg>`;
})();
function inFile(c){return c>=0&&c<9}
const where=i=>`第${num(9-i%9)}路第${num(10-row(i))}行`; // 紅方慣例：由右數起，由自己底線數起
function draw(){
  const s=k.s,done=s.over&&outcome(s);
  if(s.over&&s.shown){
    const e=ending(done);going=null;
    finished({won:done.win===0,title:e.title,body:`<p>${e.body}</p>`,extra:k.past.length?`<button class="btn line" data-g="undo">退一步再走</button>`:""});return}
  const mine=!s.over&&turnOf(s)===0,ok=mine&&s.sel>=0?choices(s).ok.filter(m=>from(m)===s.sel).map(dest):[],b=board(s);
  const newly=going&&going.s===s&&cause&&!going.seen?dest(going.m):-1; // 剛走到哪裏：不動的時候，也要讓她看見那一格
  const past=going?performance.now()-going.at:0;if(going&&(going.s!==s||!cause||past>=GLIDE||!moving()))going=null; // 沒有人走過（重新打開、關上說明）便不再滑
  const slide=going?going.m:0;if(going)going.seen=true;
  let cells="";
  for(let i=0;i<90;i++){
    const p=b[i],can=ok.includes(i),sel=s.sel===i,tip=s.hint&&dest(s.hint)===i;let art="",say=p?(p<8?"紅":"黑")+glyph(p):can?"":"空位";
    s.last.forEach((m,w)=>{if(m&&(from(m)===i||dest(m)===i)){const here=dest(m)===i;art+=here?corners(3,20,w?BLACK:RED,6):corners(24,14,w?BLACK:RED,5);if(here&&p)say+=w?"，對手剛走":"，你剛走"}});
    if(sel)art+=`<circle data-m="=k${i}" cx="50" cy="51" r="55" fill="${MARK}"/>`;
    if(slide&&dest(slide)===i&&going.ate)art+=`<g class="ate">${piece(going.ate)}</g>`; // 被吃的棋子，等對方走到才消失
    if(p)art+=piece(p,sel||tip);
    if(tip)art+=p?`<circle cx="50" cy="50" r="46" fill="none" stroke="${MARK}" stroke-width="6"/><circle cx="50" cy="50" r="56" fill="none" stroke="${MARK}" stroke-width="6"/>`:`<circle cx="50" cy="50" r="36" fill="#E8B455" stroke="${MARK}" stroke-width="8"/><circle cx="50" cy="50" r="17" fill="none" stroke="${MARK}" stroke-width="7"/>`;
    else if(can)art+=p?`<circle data-m="=${s.sel}-${i}" cx="50" cy="50" r="48" fill="none" stroke="${MARK}" stroke-width="11"/>`:`<circle data-m="=${s.sel}-${i}" cx="50" cy="50" r="19" fill="${MARK}" stroke="#EBD8AE" stroke-width="4"/>`;
    if(can)say+=p?"，可以吃":"可以走到這裏";if(tip)say+="，提示";
    const go=slide&&dest(slide)===i?` style="--dx:${from(slide)%9-i%9};--dy:${row(from(slide))-row(i)};--t:${-Math.round(past)}ms"`:"";
    cells+=`<button data-g="pt" data-i="${i}" aria-label="${where(i)}，${say}"${p&&p<8&&mine?` aria-pressed="${sel}"`:""}${sel||p&&can||go?` class="${sel||p&&can?"up":""}${go?" go":""}"`:""}${go}>${art?`<svg viewBox="0 0 100 100" aria-hidden="true">${art}</svg>`:""}</button>`;
  }
  const shown=!!$(".xq"),at=shown?$(".pboard").scrollTop:0,arrived=newly;
  // 被吃的棋子：同類疊在一起
  const lost=red=>{const g=[...s.gone].map(code).filter(p=>p<8===red).sort((x,y)=>y-x).reduce((o,p)=>{(o[p]=o[p]||[]).push(p);return o},{}),l=Object.values(g);
    return`<div class="lost ${red?"red":"black"}"${l.length?` role="img" aria-label="${red?"對手吃了":"你吃了"}：${l.map(a=>num(a.length)+"隻"+glyph(a[0])).join("、")}"`:""}>${l.map(a=>`<span>${a.map(p=>`<svg viewBox="4 3 92 96" aria-hidden="true">${piece(p)}</svg>`).join("")}</span>`).join("")}</div>`};
  const e=done&&ending(done);
  play({msg:e?`${e.title}。${e.body}`:SAY[s.msg[0]](...s.msg.slice(1)),
    board:`<div class="xq">${lost(true)}<div class="xqb">${PAPER}<div class="pts">${cells}</div></div>${lost(false)}</div>`,
    bar:s.over?[pbtn("undo","退一步",{off:!k.past.length}),pbtn("end","完成",{main:true})]
      :[pbtn("hint","提示",{off:!mine}),k.canReturn()?pbtn("old","返回上一局"):pbtn("undo","退一步",{off:!k.past.length}),pbtn("new","新一局")]});
  size();
  // 小屏幕看不到整個棋盤：先見到自己那一邊；有棋子走到看不見的地方便跟過去
  const area=$(".pboard");area.scrollTop=shown?at:area.scrollHeight; // 換內容時棋盤未有高度，位置會失去，所以量好後再放回
  if(shown&&arrived>=0){const e=$(`[data-g=pt][data-i="${arrived}"]`);e.scrollIntoView({block:"nearest"})}
}
// 每格盡量大；再小便難按準，寧可讓棋盤上下捲動
function size(){
  const p=$(".pboard"),x=$(".xq"),u=fit(9,10,Math.min(35.6,p.clientWidth/9)),room=p.clientHeight-u*10;
  x.style.setProperty("--u",u+"px");
  const two=room>=60,one=!two&&room>=24;
  x.className="xq "+(two?"two":one?"one":"none");x.style.setProperty("--p",(two?Math.min(room/2-10,u*.72):one?Math.min(room-6,u*.49):0)+"px");
}

function help(){
  return`<h2>對手的棋力</h2><div class="pick" role="group" aria-label="對手的棋力">${LEVELS.map((l,i)=>`<button data-g="level" data-i="${i}" aria-pressed="${i===level}">${l.name}</button>`).join("")}</div>
<p>更改後，對手由下一步起便照新的棋力走。</p>
<h2>怎樣走棋</h2><p>你用紅棋，在下面，先走。先按一隻棋子，可以走到的地方便有圓點，可以吃的棋子有粗圈。再按那裏便走。想改用另一隻棋子，直接按它便可。</p>
<p>紅棋有兩道細圈，黑棋有一道粗圈。角形記號是雙方最近走的一步。</p>
<ul><li>提示：指出一步好棋。</li><li>退一步：收回你的一步和對手的回應，次數不限。</li></ul>
<h2>各隻棋子</h2><ul>
<li>帥、將：在九宮內，每次直走或橫走一步。兩者不可以在同一直線上對面而中間沒有棋子。</li>
<li>仕、士：在九宮內，沿斜線走一步。</li>
<li>相、象：斜走兩步，不可以過河。中間那點有棋子，便是塞象眼，走不到。</li>
<li>${CAR}、車：直走橫走，遠近不限，不可以越過棋子。</li>
<li>傌、馬：先直走或橫走一步，再向外斜走一步。先走的那點有棋子，便是蹩馬腳，走不到。</li>
<li>炮、砲：走法和${CAR}相同，但吃子時中間要剛好隔着一隻棋子。</li>
<li>兵、卒：每次向前一步，過河後也可以橫走，不可以後退。</li></ul>
<h2>勝負</h2><ul>
<li>帥或將正受攻擊，叫將軍，必須立即化解。化解不了便是將死，算輸。</li>
<li>沒有被將軍，但沒有一步可以走，叫困斃，也算輸。</li>
<li>不停將軍，令同一局面第三次出現，叫長將，不准走。對手也守這個規矩。若雙方都在不停將軍，則不受限制。</li>
<li>同一局面第四次出現，算和棋。</li><li>雙方各走五十步都沒有吃子，算和棋。</li></ul>`;
}

GAMES.chess={name:"象棋",k,draw,turn,act,help,same,
  lib:{engine,START,LEVELS,HINT,SAY,valid,choices,outcome,commit,ponder,slice,turnOf,letter,board,
    // 由通用的局面寫法（FEN）開一局；不在盤上的棋子當作已被吃
    position(fen,extra={}){
      const[rows,who]=fen.split(" "),str=rows.replace(/\//g,"").replace(/\d/g,d=>".".repeat(+d));let gone=[...FULL];
      for(const ch of str)if(ch!=="."){const i=gone.indexOf(ch);if(i>=0)gone.splice(i,1)}
      const s=Object.assign(fresh(),{from:str,side:who==="b"?1:0,gone:gone.join("")},extra);s.over=!!outcome(s);s.msg=[s.over?"over":s.side?"think":"back"];return s},
    think(s,lv,rand){const j=ponder(s,lv,rand);while(!slice(j,Math.min(SLICE,j.ms)));return j}}};
}
