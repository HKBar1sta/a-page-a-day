const $=(s,r=document)=>r.querySelector(s), app=$("#app");
// 進度存在手機裏。每次都由手機讀，另一個分頁的進度才不會被蓋過；寫不進去時（例如儲存空間已滿），那一項才留在記憶中
const mem={},store={full:false,
  raw(k){try{return k in mem?mem[k]:localStorage.getItem("mryy."+k)}catch(e){return null}},
  get(k,d){try{const v=store.raw(k);return v===null?d:JSON.parse(v)}catch(e){return d}}, // 讀不到或讀不懂，即是沒有進度
  set(k,v){const s=JSON.stringify(v);try{localStorage.setItem("mryy."+k,s);delete mem[k]}catch(e){mem[k]=s}store.full=Object.keys(mem).length>0}}; // full 會在首頁告訴讀者
// ---------- 日曆（以香港時間計算） ----------
const DAY=864e5,EPOCH=Date.UTC(2025,11,1);
const hk=()=>{const p=new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Hong_Kong",year:"numeric",month:"numeric",day:"numeric",hour:"numeric",hourCycle:"h23"}).formatToParts(new Date()),g=t=>+p.find(x=>x.type===t).value;return{y:g("year"),m:g("month"),d:g("day"),h:g("hour")}};
const CN="〇一二三四五六七八九";
const num=n=>n<10?CN[n]:n<20?"十"+(n%10?CN[n%10]:""):n<100?CN[n/10|0]+"十"+(n%10?CN[n%10]:""):CN[n/100|0]+"百"+(n%100?(n%100<10?"零"+CN[n%100]:n%100<20?"一"+num(n%100):num(n%100)):"");
const yr=y=>[...String(y)].map(c=>CN[c]).join("");
const LM=["","正月","二月","三月","四月","五月","六月","七月","八月","九月","十月","十一月","十二月"];
const LD=d=>d===10?"初十":d===20?"二十":d===30?"三十":["初","十","廿"][d/10|0]+CN[d%10];
function lunar(idx){let i=CAL.ms.findIndex((m,j)=>m[0]<=idx&&(!CAL.ms[j+1]||CAL.ms[j+1][0]>idx));if(i<0||i===CAL.ms.length-1)return null;const[s,m,y]=CAL.ms[i];return{y,m:Math.abs(m),leap:m<0,d:idx-s+1}}
const gz=y=>"甲乙丙丁戊己庚辛壬癸"[(y-4)%10]+"子丑寅卯辰巳午未申酉戌亥"[(y-4)%12]+"年（"+"鼠牛虎兔龍蛇馬羊猴雞狗豬"[(y-4)%12]+"年）";
const dayIdx=(y,m,d)=>Math.round((Date.UTC(y,m-1,d)-EPOCH)/DAY);
const termDays=y=>CAL.terms[y]?[...CAL.terms[y]].map((c,i)=>dayIdx(y,(i>>1)+1,parseInt(c,36))):[];
function today(){
  const t=hk(),i=dayIdx(t.y,t.m,t.d),past=t.y>2040,L=past?null:lunar(i); // 日曆資料到二〇四〇年為止
  let term=null;
  if(!past)for(const y of [t.y-1,t.y])termDays(y).forEach((x,k)=>{if(x<=i)term={k,ago:i-x}});
  let next=null;
  for(let a=0;a<400&&!next&&!past;a++){const l=lunar(i+a);if(!l)break;const f=!l.leap&&FEST.find(f=>f[1]===l.m&&f[2]===l.d);let n=f&&f[0];
    if(!n)for(const y of [t.y,t.y+1]){const td=termDays(y);if(td[6]===i+a)n="清明節";if(td[23]===i+a)n="冬至"}
    if(n)next={n,a}}
  return{...t,i,L,term,next,wd:"日一二三四五六"[new Date(Date.UTC(t.y,t.m-1,t.d)).getUTCDay()]};
}
// ---------- 亂數 ----------
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const shuf=(a,r=Math.random)=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=r()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
// ---------- 插圖 ----------
function heroArt(){
  const r=rng(7);let s="";
  const streak=(y0,y1,n,cols,w)=>{for(let i=0;i<n;i++){const y=y0+r()*(y1-y0),x=-20+r()*380,l=40+r()*w,h=1.2+r()*3;s+=`<path fill="${cols[r()*cols.length|0]}" d="M${x} ${y}q${l*.3} ${-h} ${l*.6} ${-h*.2}t${l*.4} ${-h*.3}q${-l*.4} ${h*1.6} ${-l*.6} ${h}z"/>`}};
  streak(20,150,34,["#B85A41","#99392A","#BF6A50"],150);
  streak(150,270,34,["#D67A4C","#C0593C","#DB8655"],170);
  streak(260,345,22,["#E9AB67","#D98350","#EDBB78"],150);
  let w="";const keep=s;s="";
  streak(432,470,26,["#2E7780","#C9BFA2","#0C404A","#E0975A"],70);
  streak(470,580,40,["#1F6A74","#0C404A","#2E7780","#8FA79E"],110);w=s;s=keep;
  const leaf=(x,y,k)=>{let o="";for(let i=0;i<k;i++){const a=x+r()*70-35,b=y+r()*34-17,q=9+r()*10;o+=`<ellipse cx="${a}" cy="${b}" rx="${q}" ry="${q*.62}" fill="${["#33491F","#4F6A35","#5F7D3E","#27391A"][i%4]}" transform="rotate(${r()*80-40} ${a} ${b})"/>`}return o};
  const flower=(x,y,z)=>{let o="";for(let i=0;i<5;i++)o+=`<path d="M0 0C-7 -8 -6 -19 0 -22C6 -19 7 -8 0 0" fill="${i%2?"#C9798A":"#DA97A0"}" transform="rotate(${i*72})"/>`;return`<g transform="translate(${x} ${y}) scale(${z}) rotate(${x})">${o}<path d="M0 0L2 -13M0 0L-4 -11" stroke="#6B1B1D" stroke-width="1.6"/></g>`};
  return `<svg viewBox="0 135 390 445" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <defs><linearGradient id="sk" x2="0" y2="1"><stop offset="0" stop-color="#A2402D"/><stop offset=".4" stop-color="#B9563D"/><stop offset=".72" stop-color="#D37A4B"/><stop offset="1" stop-color="#E9AE6A"/></linearGradient></defs>
  <rect width="390" height="440" fill="url(#sk)"/>${s}
  <circle cx="232" cy="268" r="44" fill="#EDBD62"/>
  <path fill="#8A5F50" d="M-10 392L30 372L70 378L120 352L190 366L250 350L300 368L400 344V450H-10z"/>
  <path fill="#8C5A44" d="M-10 440L18 404L52 372L70 334L84 316L92 296L108 288L128 290L138 300L142 316L160 322L186 318L214 326L250 340L292 352L330 374L400 396V450H-10z"/>
  <path fill="#B98268" d="M92 296L108 288L128 290L126 304L112 312L118 330L98 352L92 380L70 392L78 350L84 316z M160 322L186 318L196 334L176 352L182 376L156 392L150 356z M214 326L250 340L244 360L222 380L226 350z"/>
  <path fill="#D3A184" d="M100 294L118 291L108 306L100 326L92 334z M168 322L184 320L176 338L168 346z"/>
  <path fill="#5D3529" d="M128 290L138 300L142 316L150 356L156 392L132 410L118 372L126 340L122 312z M196 334L214 326L222 380L204 402L184 390z M250 340L292 352L330 374L300 396L262 400L246 376z"/>
  <path fill="#4F6A35" d="M-10 440L10 424L40 418L66 408L96 416L130 408L170 416L210 404L250 414L300 402L350 412L400 402V450H-10z"/>
  <path fill="#33491F" d="M-10 446L30 430L80 432L120 422L180 432L240 422L310 430L400 418V452H-10z"/>
  ${[[4,34,"#E6CDB4"],[24,26,"#CFA58F"],[46,42,"#EAD8BE"],[70,30,"#C98A74"],[92,38,"#E6CDB4"],[118,24,"#D8B39C"],[250,28,"#E6CDB4"],[272,40,"#CFA58F"],[298,30,"#EAD8BE"],[322,44,"#D8B39C"],[348,32,"#E6CDB4"],[372,40,"#C98A74"]].map(([x,h,c],i)=>`<g><rect x="${x}" y="${444-h}" width="20" height="${h+4}" fill="${c}"/><rect x="${x+14}" y="${444-h}" width="6" height="${h+4}" fill="#00000022"/><path d="M${x-1} ${444-h}h22v-4h-22z" fill="#7E2622"/>${Array.from({length:(h/11)|0},(_,k)=>`<path d="M${x+3} ${450-h+k*11}h3v5h-3zM${x+9} ${450-h+k*11}h3v5h-3z" fill="${(i+k)%3?"#2B5F5A":"#EDBD62"}"/>`).join("")}</g>`).join("")}
  <rect y="446" width="390" height="140" fill="#11545E"/>${w}
  <g transform="translate(150 372) scale(1.12)">
   <path d="M6 116C40 126 90 126 122 112L132 100L118 104L10 104L-6 96z" fill="#3B1D16"/><path d="M-6 96L10 104L118 104L132 100L130 105C90 112 40 112 2 104z" fill="#8C4A2F"/>
   <path d="M30 104V20M66 104V-6M100 104V34" stroke="#3B1D16" stroke-width="3"/>
   ${[["M31 24Q8 50 10 92L46 94Q50 54 31 24","#7A2320"],["M67 -4Q34 40 38 92L90 94Q96 40 67 -4","#8E2D26"],["M101 38Q84 62 86 92L120 90Q122 62 101 38","#7A2320"]].map(([d,c])=>`<path d="${d}z" fill="${c}"/>`).join("")}
   <path d="M67 -4Q34 40 38 92L56 93Q48 44 67 -4z" fill="#B4513F"/><path d="M31 24Q8 50 10 92L22 93Q18 56 31 24z" fill="#A04234"/>
   <path d="M22 42L44 44M15 58L48 60M12 74L48 77M56 14L79 17M46 34L88 37M41 54L92 57M39 74L92 77M91 56L116 55M87 74L121 73" stroke="#4A1514" stroke-width="2"/>
   <path d="M4 122Q60 134 124 120L112 132Q60 140 20 131z" fill="#0A353E"/>
  </g>
  ${leaf(20,560,22)}${leaf(70,574,16)}${leaf(360,568,18)}${flower(40,540,1.25)}${flower(82,562,.95)}${flower(352,556,1.05)}
  </svg>`;
}
function tongLau(){
  let o="";const r=rng(3);
  const fl=(y,k)=>{let g=`<rect x="0" y="${y}" width="218" height="86" fill="${k%2?"#C98F78":"#D5A28A"}"/><rect x="0" y="${y}" width="218" height="9" fill="#8C4A38"/>`;
    for(let i=0;i<3;i++){const x=12+i*68,lit=(i+k*2)%3!==1;g+=`<rect x="${x}" y="${y+18}" width="54" height="44" fill="#17393C"/>`;for(let j=0;j<3;j++)g+=`<rect x="${x+3+j*17}" y="${y+21}" width="14" height="38" fill="${lit?(j===1?"#F2CB79":"#E8B455"):"#2F6A6C"}"/>`;g+=`<path d="M${x} ${y+38}h54" stroke="#17393C" stroke-width="3"/>`;
      if(lit&&i===1)g+=`<path d="M${x+20} ${y+59}v-14q0 -4 4 -5a7 7 0 1 1 8 0q4 1 4 5v14z" fill="#4A1E1A"/>`}
    g+=`<rect x="0" y="${y+62}" width="224" height="5" fill="#6B1B1D"/>`;for(let x=4;x<220;x+=8)g+=`<rect x="${x}" y="${y+66}" width="2.4" height="17" fill="#7E2622"/>`;
    return g+`<rect x="0" y="${y+82}" width="224" height="4" fill="#6B1B1D"/>`};
  o+=fl(270,0)+fl(356,1)+fl(442,2)+`<rect y="528" width="218" height="112" fill="#8C4A38"/><rect x="14" y="552" width="88" height="88" fill="#F2CB79"/><rect x="118" y="552" width="86" height="88" fill="#26140F"/><path d="M4 548h108l8 16H-4z" fill="#A8452F"/><path d="M4 548h18l-2 16H-4zM40 548h18l1 16H39zM76 548h18l5 16H79z" fill="#EFD9CC"/>`;
  // 晾衣竹
  o+=`<path d="M218 372L300 352M218 458L296 440" stroke="#C9A277" stroke-width="3"/><path d="M236 369l20 -5 2 30 -20 4zM264 362l22 -5 -2 20 4 18 -9 1 -4 -14 -3 16 -9 1z" fill="#CA6641"/><path d="M262 363l22 -5 -1 24 5 20-9 1-4-15-3 17-10 1z" fill="#DDAE9C"/><path d="M234 455l26-6 6 12-7 3 1 24-20 4-1-24-7 1z" fill="#E8B455"/>`;
  // 街喉與水桶
  o+=`<path d="M258 640V588q0-10 10-10h16v14" fill="none" stroke="#C9A277" stroke-width="8"/><path d="M262 570h14" stroke="#C9A277" stroke-width="6"/><path d="M284 592v16" stroke="#9CC4C4" stroke-width="4"/><path d="M264 606h42l-6 34h-30z" fill="#A9B7B0"/><path d="M264 606h42l-1 6h-40z" fill="#6F8583"/><path d="M322 604h44l-6 36h-32z" fill="#CA6641"/><path d="M322 604h44l-1 6h-42z" fill="#7E2622"/><path d="M324 604q20-34 40 0" fill="none" stroke="#EFD9CC" stroke-width="2.5"/>`;
  for(let i=0;i<26;i++)o+=`<circle cx="${r()*390}" cy="${r()*250}" r="${.7+r()*1.1}" fill="#F3E9D6" opacity="${.3+r()*.5}"/>`;
  return `<svg viewBox="0 0 390 640" preserveAspectRatio="xMinYMax slice" aria-hidden="true"><rect width="390" height="640" fill="#11545E"/><path d="M0 520Q200 470 390 500V640H0z" fill="#0B3C46"/>${o}</svg>`;
}
function busArt(){
  const r=rng(12);let w="";for(let i=0;i<16;i++){const x=r()*390,y=96+r()*46;w+=`<path d="M${x} ${y}q14 -3 ${24+r()*30} 0q-14 3 ${-24-r()*20} 0z" fill="${["#2E7780","#0C404A","#8FA79E"][i%3]}"/>`}
  const win=(x,b)=>`<rect x="${x}" y="84" width="27" height="25" rx="3" fill="#17393C"/><path d="M${x+3} 87h21v10h-21z" fill="#8FB0AC"/>${b?`<circle cx="${x+13}" cy="98" r="6" fill="${b}"/><path d="M${x+4} 109q2-7 9-7t10 7z" fill="${b}"/>`:""}`;
  return `<svg viewBox="0 0 390 210" aria-hidden="true"><path d="M0 70L46 40L84 58L132 22L176 52L236 34L300 62L390 30V120H0z" fill="#C98A5C"/><path d="M132 22L176 52L160 86L128 70zM46 40L84 58L70 84L44 70zM236 34L300 62L276 90L240 72z" fill="#A8694A"/>
  <rect y="88" width="390" height="64" fill="#11545E"/>${w}
  <path d="M0 132Q90 112 190 134T390 128V210H0z" fill="#4F6A35"/><path d="M0 146Q100 130 200 146T390 142V160H0z" fill="#33491F"/>
  <path d="M0 160Q200 150 390 158V210H0z" fill="#5D3529"/><path d="M14 188h40M94 187h40M174 187h40M254 187h40M334 187h40" stroke="#EFD9CC" stroke-width="4"/>
  <g transform="translate(299 -4) scale(-1 1)"><path d="M6 76Q6 62 22 62H186Q202 62 204 78L208 118V164H6z" fill="#F3E9D6"/><path d="M6 78Q6 62 22 62H186Q202 62 204 78z" fill="#A8452F"/><path d="M6 118H208V140H6z" fill="#A8452F"/><path d="M6 160H208V167H6z" fill="#6B1B1D"/>
  ${win(14)}${win(46,"#7E2622")}${win(78)}${win(110,"#4F6A35")}
  <rect x="143" y="84" width="22" height="78" fill="#6B1B1D"/><path d="M146 88h16v34h-16zM146 127h16v31h-16z" fill="#8FB0AC"/><path d="M170 84h31l3 28h-34z" fill="#17393C"/><path d="M173 87h15l1 16h-16z" fill="#8FB0AC"/><circle cx="188" cy="99" r="6" fill="#26140F"/><path d="M178 112q2-8 10-8t11 8z" fill="#26140F"/>
  <rect x="26" y="64" width="112" height="17" rx="2" fill="#26140F"/>
  <circle cx="203" cy="146" r="5" fill="#E8B455"/><circle cx="48" cy="166" r="17" fill="#26140F"/><circle cx="48" cy="166" r="7" fill="#C9A277"/><circle cx="184" cy="166" r="17" fill="#26140F"/><circle cx="184" cy="166" r="7" fill="#C9A277"/></g><text x="218" y="74" text-anchor="middle" font-family="MingD,serif" font-weight="900" font-size="14" fill="#FBF0D8" letter-spacing="2">30 調景嶺</text></svg>`;
}
// ---------- 麻雀牌 ----------
const Z=["","東","南","西","北","中","發"];
const tileName=t=>t[0]==="z"?(t[1]==="7"?"白板":Z[t[1]]+(t[1]<5?"風":t[1]==="5"?"（紅中）":"（發財）")):CN[t[1]]+{m:"萬",p:"筒",s:"索"}[t[0]];
function tile(t,back){
  const P="#1F5D73",G="#47692F",R="#A2362B";let f="";
  const base=`<rect x="1" y="3" width="58" height="76" rx="7" fill="${back?"#7E2622":"#4F7A5A"}"/><rect x="1" y="1" width="58" height="73" rx="7" fill="${back?"#A8452F":"#FBF3E2"}"/>`;
  if(back)return`<svg viewBox="0 0 60 80" aria-hidden="true">${base}<rect x="8" y="8" width="44" height="59" rx="3" fill="none" stroke="#E0975A" stroke-width="2"/><path d="M30 18L44 37L30 57L16 37zM30 27L38 37L30 47L22 37z" fill="none" stroke="#E0975A" stroke-width="2"/></svg>`;
  const n=+t[1],k=t[0],tx=(c,y,z,col)=>`<text x="30" y="${y}" text-anchor="middle" font-family="MingD,serif" font-weight="900" font-size="${z}" fill="${col}">${c}</text>`;
  if(k==="z")f=n===7?`<rect x="13" y="14" width="34" height="47" fill="none" stroke="${P}" stroke-width="4"/><rect x="19" y="20" width="22" height="35" fill="none" stroke="${P}" stroke-width="1.6"/>`:tx(Z[n],55,46,n===5?R:n===6?G:"#26140F");
  if(k==="m")f=tx(CN[n],33,30,P)+tx("萬",66,32,R);
  if(k==="p"){
    const L={1:[[30,37.5]],2:[[30,22],[30,53]],3:[[15,17],[30,37.5],[45,58]],4:[[18,20],[42,20],[18,55],[42,55]],5:[[16,18],[44,18],[30,37.5],[16,57],[44,57]],6:[[19,17],[41,17],[19,39],[41,39],[19,59],[41,59]],7:[[14,12],[30,19],[46,26],[19,43],[41,43],[19,61],[41,61]],8:[[19,13],[41,13],[19,29.5],[41,29.5],[19,46],[41,46],[19,62.5],[41,62.5]],9:[[13,16],[30,16],[47,16],[13,37.5],[30,37.5],[47,37.5],[13,59],[30,59],[47,59]]}[n],rr={1:21,2:12,3:9.5,4:10,5:9,6:8.6,7:7.4,8:7.4,9:7.4}[n];
    const col=(i)=>n===9?[P,R,G][i/3|0]:n===7?(i<3?G:R):n===6?(i<2?G:R):n===5?(i===2?R:i%2?P:G):n===3?[P,R,G][i]:n===2?[G,P][i]:n===4?[P,G,G,P][i]:P;
    f=L.map(([x,y],i)=>n===1?`<circle cx="30" cy="37.5" r="21" fill="none" stroke="${G}" stroke-width="3.5"/><circle cx="30" cy="37.5" r="14.5" fill="none" stroke="${P}" stroke-width="3.5" stroke-dasharray="5 2.6"/><circle cx="30" cy="37.5" r="7.5" fill="${R}"/>`:`<circle cx="${x}" cy="${y}" r="${rr-1.2}" fill="none" stroke="${col(i)}" stroke-width="2.6"/><circle cx="${x}" cy="${y}" r="${rr*.38}" fill="${col(i)}"/>`).join("");
  }
  if(k==="s"){
    if(n===1)f=`<path d="M27 40Q10 52 13 66Q26 62 33 46z" fill="${G}"/><path d="M27 42Q22 58 27 68Q36 58 36 46z" fill="${P}"/><path d="M30 42Q38 56 46 58Q46 46 38 38z" fill="${R}"/><path d="M22 30Q22 46 34 47Q44 44 42 30Q38 20 32 20z" fill="${G}"/><circle cx="32" cy="18" r="8" fill="${R}"/><circle cx="34.5" cy="16.5" r="1.8" fill="#FBF3E2"/><path d="M39 16l9 3-9 3z" fill="#C98A2F"/><path d="M27 11q-3-5-7-4M30 10q0-5-3-7" stroke="${P}" stroke-width="2" fill="none"/>`;
    else{
      const row={2:[1,1],3:[1,2],4:[2,2],5:[2,1,2],6:[3,3],7:[1,3,3],8:[4,4],9:[3,3,3]}[n],h=row.length===2?25:16;
      const ys=row.length===2?[22,53]:[17,37.5,58];let idx=0;
      f=row.map((c,i)=>Array.from({length:c},(_,j)=>{const x=c===1?30:c===2?[18,42][j]:c===3?[14,30,46][j]:[10,23.5,36.5,50][j],y=ys[i];
        const cl=(n===5&&i===1)||(n===7&&i===0)||(n===9&&j===1)||(n===3&&i===0)?R:(n===2&&i===0)||(n===6&&i===0)||(n===4&&(i+j)%2===0)?P:G;
        const rot=n===8?[[-14,14,-14,14],[14,-14,14,-14]][i][j]:0;
        return`<g transform="rotate(${rot} ${x} ${y})"><rect x="${x-3.4}" y="${y-h/2}" width="6.8" height="${h}" rx="3.2" fill="${cl}"/><rect x="${x-4.6}" y="${y-1.6}" width="9.2" height="3.2" rx="1.6" fill="${cl}"/><path d="M${x} ${y-h/2+3}v${h/2-6}M${x} ${y+3}v${h/2-6}" stroke="#FBF3E2" stroke-width="1.4"/></g>`}).join("")).join("");
    }
  }
  return`<svg viewBox="0 0 60 80" aria-hidden="true">${base}${f}</svg>`;
}
// ---------- 朗讀 ----------
let talk=null;
const canTalk="speechSynthesis" in window;
if(canTalk){try{speechSynthesis.getVoices()}catch(e){}}
function stopTalk(){if(talk){talk.on=false;talk=null}if(canTalk)speechSynthesis.cancel();document.querySelectorAll(".p.on").forEach(e=>e.classList.remove("on"));const b=$(".read");if(b){b.textContent="朗讀給我聽";b.classList.remove("on")}}
function startTalk(){
  const vs=speechSynthesis.getVoices(),yue=vs.filter(v=>/^(zh[-_]HK|yue)/i.test(v.lang)),v=yue.find(v=>v.localService)||yue[0],n=$("#vn");
  if(vs.length&&!v){n.hidden=false;n.textContent="這部手機沒有廣東話語音。請家人在手機設定中加入廣東話語音，便可以聽故事。";return}
  n.hidden=true;const me=talk={on:true},ps=[...document.querySelectorAll("article .p")];$(".read").textContent="停止朗讀";$(".read").classList.add("on");
  const go=i=>{if(!me.on)return;ps.forEach(p=>p.classList.remove("on"));if(i>=ps.length){stopTalk();return}
    const u=new SpeechSynthesisUtterance(ps[i].textContent);me.u=u;u.lang="zh-HK";if(v)u.voice=v;u.rate=.85;
    ps[i].classList.add("on");ps[i].scrollIntoView({block:"center",behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"});
    u.onend=()=>go(i+1);u.onerror=e=>{if(!me.on)return;stopTalk();if(e.error!=="canceled"&&e.error!=="interrupted"){n.hidden=false;n.textContent="現在未能朗讀，請稍後再按一次。"}};speechSynthesis.speak(u)};
  go(0);
}
// ---------- 字體大小 ----------
const SZ=["","big","huge"],SN=["標準","大","特大"];
const setSize=()=>{document.documentElement.className=SZ[sizeNow()]};
const sizeBtn=()=>`<button class="size" data-act="size">字體：${SN[sizeNow()]}</button>`;
const top_=(h,l)=>`<div class="top">${h?`<a class="back" href="${h}">${l}</a>`:"<span></span>"}${sizeBtn()}</div>`;
// ---------- 連載故事的進度 ----------
// 第一套故事沿用舊有的 done、guess，讀者的進度才不會失去；其他故事用自己的名稱
const sKey=(s,k)=>s===SERIALS[0]?k:k+"."+s.id,doneList=k=>{const v=store.get(k,[]);return Array.isArray(v)?v:[]},seenEps=s=>doneList(sKey(s,"done")).filter(i=>Number.isInteger(i)&&i>=0&&i<s.eps.length);
// 存檔可能損壞，所以讀出來先看清楚是不是應有的樣子
const guesses=k=>{const v=store.get(k,{});return v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).filter(x=>Number.isInteger(x[1]))):{}},sizeNow=()=>{const v=store.get("size",0);return Number.isInteger(v)&&SN[v]?v:0};
const epLink=(s,n)=>`#/story/${s===SERIALS[0]?"":s.id+"/"}${n+1}`;
const nextIn=s=>{const d=seenEps(s);for(let i=0;i<s.eps.length;i++)if(!d.includes(i))return i;return -1};
// 先接着看未看完的一套，再輪到未開始的
function nextEp(){const open=SERIALS.filter(s=>nextIn(s)>=0),s=open.find(s=>seenEps(s).length)||open[0];return s?{s,i:nextIn(s)}:null}
// ---------- 題庫：全部做過才會重複 ----------
// 以題目本身的文字記住做過哪些，日後增刪題目也不會弄亂
const BANKS={i:IDIOMS,s:SAYINGS,p:POEMS,t:TRIVIA},SET=5;
const seenIn=b=>new Set(doneList("seen."+b));
function newSet(b){
  const all=BANKS[b].map(x=>x[0]);let seen=seenIn(b),keys=all.filter(k=>!seen.has(k)).slice(0,SET);
  keys=shuf(keys);const last=keys.length<SET?keys.length:undefined; // 剩下不足五題：先做完未做過的，才由頭再來
  if(last!==undefined){if(!last)store.set("seen."+b,[]);keys=keys.concat(shuf(all.filter(k=>!keys.includes(k)).slice(0,SET-keys.length)))}
  const s={keys,last,at:0,day:today().i};store.set("now."+b,s);return s;
}
// 未做完的一組會留着；做完了，第二天才自動換新的一組
function peekSet(b){
  const s=store.get("now."+b,null);
  if(!s||!Array.isArray(s.keys)||new Set(s.keys).size!==SET||s.keys.length!==SET||!Number.isInteger(s.at)||s.at<0||s.at>SET||!s.keys.every(k=>BANKS[b].some(x=>x[0]===k)))return null;
  return s.at>=SET&&s.day!==today().i?null:s;
}
const curSet=b=>peekSet(b)||newSet(b);
const itemAt=(b,s)=>BANKS[b].find(x=>x[0]===s.keys[s.at]);
function answered(b,key){store.set("seen."+b,[...seenIn(b).add(key)]);const s=curSet(b);if(s.keys[s.at]===key)store.set("now."+b,{...s,ok:true})} // ok：答對了，還未按下一題
// key 是畫面上的一題。另一個分頁若已走到別的一題，便不可再跳過
const another=b=>{if(curSet(b).at>=SET)newSet(b)};
function step(b,key){const s=curSet(b);if(s.keys[s.at]!==key||!s.ok)return;s.at++;s.ok=false;s.day=today().i;if(s.at===s.last)store.set("seen."+b,[]);store.set("now."+b,s)}
const setsLeft=b=>{const n=seenIn(b);return BANKS[b].some(x=>!n.has(x[0]))};
// ---------- 頁面 ----------
const wordRow=(w,b,fill)=>`<div class="chars ${w.length===5?"five":""}">${[...w].map((c,i)=>i===b?(fill?`<i class="ok">${c}</i>`:`<i class="q" role="img" aria-label="缺字">？</i>`):`<i>${c}</i>`).join("")}</div>`;
const longRow=(w,b,fill)=>`<div class="say${Math.max(...w.split("，").map(x=>x.length))===7?" seven":""}">${[...w].map((c,i)=>i===b?`<span class="${fill?"ok":"q"}"${fill?"":' role="img" aria-label="缺字"'}>${fill?c:"？"}</span>`:c==="，"?"，<br>":c).join("")}</div>`;
// 一疊麻雀牌：[牌, 橫, 直, 層]，下層先畫
function pileArt(){
  const L=[["m1",0,0],["s5",1,0],["p8",2,0],["z2",3,0],["p2",0,1],["z7",1,1],["m9",2,1],["s7",3,1],["s3",0,2],["p5",1,2],["z1",2,2],["m6",3,2]].map(t=>[...t,0]).concat([["z6",.5,.5,1],["p1",1.5,.5,1],["m5",2.5,.5,1],["s8",.5,1.5,1],["z5",1.5,1.5,1],["p9",2.5,1.5,1],["s1",1.5,1,2]]);
  return`<svg viewBox="-4 -16 254 262" aria-hidden="true">${L.map(([t,x,y,z])=>`<g transform="translate(${x*60-z*5} ${y*77-z*9})"><path d="M3 9h58v72H3z" fill="#26140F" opacity=".45"/><svg width="60" height="80">${tile(t)}</svg>${z<2&&!(z===1&&0)?`<rect x="1" y="1" width="58" height="77" rx="7" fill="#26140F" opacity="${z?.16:.42}"/>`:""}</g>`).join("")}</svg>`;
}
// 各遊戲在列表上的介紹和小圖
const GAME_LIST=[
  ["mahjong","四人麻雀，和三位電腦玩家打一局。",()=>`<svg viewBox="0 0 84 88" aria-hidden="true"><g transform="translate(0 8) rotate(-7 30 40)"><svg width="54" height="72">${tile("z5")}</svg></g><g transform="translate(30 6) rotate(8 30 40)"><svg width="54" height="72">${tile("p1")}</svg></g></svg>`],
  ["bigtwo","十三張牌，先出完便勝出。",()=>`<svg viewBox="0 0 84 88" aria-hidden="true"><g transform="rotate(-14 30 90)"><svg x="4" y="8" width="50" height="70">${card("Ad")}</svg></g><g transform="translate(26 0) rotate(10 30 90)"><svg x="4" y="8" width="50" height="70">${card("2s")}</svg></g></svg>`],
  ["chess","和電腦下一盤，可以隨時退一步。",()=>`<svg viewBox="0 0 84 88" aria-hidden="true"><circle cx="42" cy="46" r="38" fill="#26140F" opacity=".5"/><circle cx="42" cy="42" r="38" fill="#EFD0A0"/><circle cx="42" cy="42" r="32" fill="none" stroke="#A2362B" stroke-width="2.500"/><text x="42" y="59" text-anchor="middle" font-family="MingD,serif" font-weight="900" font-size="46" fill="#A2362B">帥</text></svg>`],
  ["tiengow","三十二張骨牌，贏得最後一手便「結」。",()=>`<svg viewBox="0 0 84 88" aria-hidden="true"><g transform="rotate(-8 24 44)"><svg x="2" y="4" width="40" height="80">${domino("66")}</svg></g><g transform="rotate(7 62 44)"><svg x="42" y="4" width="40" height="80">${domino("45")}</svg></g></svg>`]];
const hasGame=id=>typeof GAMES!=="undefined"&&Object.hasOwn(GAMES,id);
const gameRows=()=>GAME_LIST.filter(g=>hasGame(g[0])).map(([id,s,art])=>`<a href="#/game/${id}"><span class="art">${art()}</span><span><b>${GAMES[id].name}</b><span>${s}</span>${unfinished(id)?`<span class="go">繼續上一局</span>`:""}</span></a>`).join("");
const pileText=()=>hasGame("stack")&&unfinished("stack")?"繼續上一局":"開始玩";
function home(){
  const t=today(),e=nextEp(),tale=TALES[t.i%TALES.length],w=peekSet("i"),q=w&&w.at<SET?itemAt("i",w):BANKS.i.find(x=>!seenIn("i").has(x[0]))||BANKS.i[0];
  const hi=t.h<5?"夜深了":t.h<12?"早安":t.h<18?"午安":"晚安";
  const nx=t.next?(t.next.a===0?`<p><strong>今天是${t.next.n}</strong>祝你節日快樂。</p>`:`<p><strong>${t.next.n}</strong>還有${num(t.next.a)}天。</p>`):"";
  const tm=t.term&&t.term.ago<17?`<p><strong>${t.term.ago===0?"今日"+TERMS[t.term.k]:"節氣："+TERMS[t.term.k]}</strong>${TERM_NOTE[t.term.k]}</p>`:"";
  const vt=e?e.s.title:"民間故事",rows=gameRows();
  app.innerHTML=`<section class="hero">${heroArt()}<p>${hi}</p><h1 class="v" tabindex="-1">每日一頁</h1>${sizeBtn()}</section>
  <section class="date"><div class="n" aria-hidden="true">${t.d}</div><div class="d"><b>${num(t.m)}月</b><b>星期${t.wd}</b></div><p class="l">${yr(t.y)}年${num(t.m)}月${num(t.d)}日${t.L?`<br>農曆${gz(t.L.y)}${t.L.leap?"閏":""}${LM[t.L.m]}${LD(t.L.d)}`:""}</p>${hasGame("stack")?`<a class="btn now" href="#/game/stack">疊牌：${pileText()}</a>`:""}</section>
  <section class="today">${tm}${t.next&&t.next.a===0&&t.term&&t.term.ago===0&&t.next.n.startsWith(TERMS[t.term.k])?"":nx}${store.full?`<p><strong>進度未能儲存</strong>手機的儲存空間可能已滿，關閉後進度或會失去。請告訴家人。</p>`:""}</section>
  ${hasGame("stack")?`<a class="band b0" href="#/game/stack"><h2 class="v">疊牌</h2><div class="art">${pileArt()}</div><div class="in"><p>找出兩張相同的牌，逐對取走。不計時，慢慢玩。</p><span class="btn">${pileText()}</span></div></a>`:""}
  <a class="band b1" href="${e?epLink(e.s,e.i):"#/story/"+tale.id}">${tongLau()}<div class="in">${e?`連載故事<b>第${num(e.i+1)}集<br>${e.s.eps[e.i].t}</b>`:`今日故事<b>${tale.t}</b>`}<span class="btn light">${e&&e.i>0?"繼續看":"開始看"}</span></div><h2 class="v${vt.length>5?" long":""}">${vt}</h2></a>
  <a class="band b4" href="#/old"><h2>香港舊事</h2><p>巴士、電視、電影、老地方。你還記得多少？</p><span class="btn">開始答</span>${busArt()}</a>
  <a class="band b2" href="#/idiom"><h2>成語填字</h2><p>這個成語，缺了哪一個字？</p>${q[0].length>5?longRow(q[0],q[1]):wordRow(q[0],q[1])}<span class="btn">開始猜</span></a>
  ${rows?`<section class="games"><h2>遊戲</h2>${rows}</section>`:""}
  <section class="foot"><button class="btn line" data-act="size">字體：${SN[sizeNow()]}（按此更改）</button></section>`;
}
function gamesPage(){
  app.innerHTML=top_()+`<div class="head"><h1 tabindex="-1">遊戲</h1><p>不計時，不計分。隨時可以離開，下次再繼續。</p></div>
  ${hasGame("stack")?`<a class="gbig" href="#/game/stack"><h2>疊牌</h2><div class="art">${pileArt()}</div><p>找出兩張相同的牌，逐對取走。有三十六張、七十二張和一百四十四張三種。</p><span class="btn">${pileText()}</span></a>`:""}
  <section class="games">${gameRows()}<a href="#/mj"><span class="art"><svg viewBox="0 0 84 88" aria-hidden="true"><g transform="rotate(-7 30 44)"><svg x="0" y="8" width="54" height="72">${tile("m1",true)}</svg></g><g transform="rotate(8 56 44)"><svg x="29" y="8" width="54" height="72">${tile("s1")}</svg></g></svg></span><span><b>麻雀配對</b><span>找出相同的一對，最容易上手。每次重新打開都是新的一局。</span></span></a></section>`;
}
function stories(){
  const e=nextEp();
  app.innerHTML=top_()+`<div class="head"><h1 tabindex="-1">故事</h1><p>可以自己看，也可以按「朗讀給我聽」。</p></div>
  ${SERIALS.map((s,k)=>{const d=seenEps(s),n=nextIn(s),now=e&&e.s===s;return`<section class="serial s${k%3}"><h2>${s.title}</h2><p>${s.intro}${d.length?`<br>已看${num(d.length)}集。`:""}</p><a class="btn light" href="${epLink(s,n<0?0:n)}">${n<0?"由第一集再看":n?`繼續看第${num(n+1)}集`:"由第一集開始看"}</a>
  <details ${now?"open":""}><summary>全部${num(s.eps.length)}集</summary><div class="eps">${s.eps.map((x,i)=>`<a href="${epLink(s,i)}"><span class="n">${i+1}</span><b>${x.t}</b><small>${d.includes(i)?"已看":""}</small></a>`).join("")}</div></details></section>`}).join("")}
  ${DRAMAS.length?`<section class="tales"><h2>電視劇</h2>${DRAMAS.map(x=>`<a href="${x.url}" target="_blank" rel="noopener"><b>${x.t}</b><span>${x.s}</span></a>`).join("")}</section>`:""}
  <section class="tales"><h2>民間故事</h2>${TALES.map(x=>`<a href="#/story/${x.id}"><b>${x.t}</b><span>${x.s}</span></a>`).join("")}</section>`;
}
// #/story/3 是第一套的第三集；#/story/名稱/3 是其他故事；#/story/snake 是民間故事
function story(id,part){
  const S=part?SERIALS.find(x=>x.id===id):SERIALS[0],n=+(part||id)-1,ep=S&&S.eps[n],s=ep||(!part&&TALES.find(x=>x.id===id));if(!s){location.hash="#/story";return}
  const gk=ep&&sKey(S,"guess"),g=ep?guesses(gk):{},pv=ep&&n>0&&S.eps[n-1];
  const note=pv&&pv.o&&pv.o[g[n-1]]!==undefined?`<p class="note">上一集你猜「${pv.o[g[n-1]]}」。${g[n-1]===pv.a?"猜中了！請看這一集。":"這次猜不中，劇情出人意表。"}</p>`:"";
  const ti=TALES.indexOf(s),nt=TALES[(ti+1)%TALES.length],ns=ep&&SERIALS.find(x=>x!==S&&nextIn(x)>=0);
  app.innerHTML=top_("#/story","返回故事")+`<article>${ep?`<span class="no" aria-hidden="true">${n+1}</span>`:""}<h1 tabindex="-1">${s.t}</h1><p class="sub">${ep?`${S.title}　第${num(n+1)}集`:s.s}</p>
  ${canTalk?`<button class="btn read" data-act="read">朗讀給我聽</button><p class="note" id="vn" role="status" hidden></p>`:""}${note}
  ${s.p.map(p=>`<p class="p">${p}</p>`).join("")}
  ${ep&&ep.q?`<div class="guess"><h2>猜猜看</h2><p>${ep.q}</p>${ep.o.map((o,i)=>`<button class="btn light ${g[n]===i?"pick":""}" aria-pressed="${g[n]===i}" data-act="guess" data-k="${gk}" data-n="${n}" data-i="${i}">${o}</button>`).join("")}<a class="btn" href="${epLink(S,n+1)}">看下一集</a></div>`
   :`<div class="stack">${ep?(ns?`<a class="btn" href="${epLink(ns,nextIn(ns))}">看另一套：${ns.title}</a>`:`<a class="btn" href="#/story/${TALES[0].id}">看民間故事</a>`):`<a class="btn" href="#/story/${nt.id}">下一個故事：${nt.t}</a>`}<a class="btn line" href="#/story">返回故事</a></div>`}</article>`;
  if(ep&&!seenEps(S).includes(n)){const h=location.hash,k=sKey(S,"done"),io=new IntersectionObserver(es=>{if(es[0].isIntersecting&&location.hash===h){store.set(k,[...new Set([...doneList(k),n])]);io.disconnect()}},{rootMargin:"0px 0px -120px"});io.observe(app.querySelector(".guess,.stack"))}
}
// ---------- 填字 ----------
const TABS={i:["成語","成語填字","#/idiom"],s:["俗語","俗語填字","#/idiom/say"],p:["詩詞","詩詞填字","#/idiom/poem"]};
const fresh_=()=>({wrong:[],ok:false,opts:null});
let Q=null;
function idiom(kind){
  const s=curSet(kind);if(!Q||Q.kind!==kind||Q.key!==s.keys[s.at])Q={kind,key:s.keys[s.at],...fresh_()};Q.ok=s.ok===true; // 答對沒有，以存檔為準：另一個分頁可能已再走到同一題
 
  const hd=`<div class="game"><h1 tabindex="-1">${TABS[kind][1]}</h1>${sizeBtn()}</div><div class="tabs">${Object.entries(TABS).map(([k,t])=>`<a href="${t[2]}" ${k===kind?'aria-current="page"':""}>${t[0]}</a>`).join("")}</div>`;
  if(s.at>=SET){const o=kind==="i"?"s":kind==="s"?"p":"i";app.innerHTML=hd+`<div class="done"><div class="seal" aria-hidden="true">好</div><h2>五題全部完成</h2>${setsLeft(kind)?"":`<p>全部題目都做過了，接着會由頭再來。</p>`}<div class="stack"><button class="btn" data-act="more">再玩五題</button><a class="btn line" href="${TABS[o][2]}">玩${TABS[o][0]}</a></div></div>`;return}
  const it=itemAt(kind,s),[w,b,x,why,by]=it,a=w[b];if(!Q.opts)Q.opts=shuf([a,...x]);
  app.innerHTML=hd+`<div class="quiz"><p class="step">第${num(s.at+1)}題，共五題</p>${/，/.test(w)||w.length>5?longRow(w,b,Q.ok):wordRow(w,b,Q.ok)}${by?`<p class="by">${by}</p>`:""}
  <div role="status">${Q.ok?`<div class="why"><b>答對了</b><p>${why}</p><button class="btn" data-act="nextq">${s.at===SET-1?"完成":"下一題"}</button></div>`
  :`<p class="ask">${Q.wrong.length?"不是這個字，再選一次。":"空格是哪一個字？"}</p>`}</div>${Q.ok?"":`<div class="opts">${Q.opts.map(c=>`<button data-act="ans" data-c="${c}" ${Q.wrong.includes(c)?"disabled":""}>${c}</button>`).join("")}</div>`}</div>`;
}
// ---------- 香港舊事 ----------
let T=null;
function old(){
  const s=curSet("t");if(!T||T.key!==s.keys[s.at])T={key:s.keys[s.at],...fresh_()};T.ok=s.ok===true;
  const hd=`<div class="game"><h1 tabindex="-1">香港舊事</h1>${sizeBtn()}</div>`;
  if(s.at>=SET){app.innerHTML=hd+`<div class="done"><div class="seal" aria-hidden="true">好</div><h2>五題全部完成</h2><p>${setsLeft("t")?"有空和家人說說當年的故事。":"全部題目都答過了，接着會由頭再來。"}</p><div class="stack"><button class="btn" data-act="tmore">再答五題</button><a class="btn line" href="#/">返回首頁</a></div></div>`;return}
  const[q,a,x,why,chat]=itemAt("t",s);if(!T.opts)T.opts=shuf([a,...x]);
  app.innerHTML=hd+`<div class="quiz"><p class="step">第${num(s.at+1)}題，共五題</p><p class="ques">${q}</p><div role="status">${T.ok?`<div class="why"><b>${a}</b><p>答對了。${why}</p>${chat?`<p class="talk">${chat}</p>`:""}<button class="btn" data-act="tnext">${s.at===SET-1?"完成":"下一題"}</button></div>`:T.wrong.length?`<p class="ask">不是這個，再選一次。</p>`:""}</div>${T.ok?"":`<div class="pick4">${T.opts.map((c,i)=>`<button data-act="tans" data-i="${i}" ${T.wrong.includes(c)?"disabled":""}>${c}</button>`).join("")}</div>`}</div>`;
}
// ---------- 麻雀 ----------
let M=null;const ALL=[..."mps"].flatMap(k=>[1,2,3,4,5,6,7,8,9].map(n=>k+n)).concat([1,2,3,4,5,6,7].map(n=>"z"+n));
function deal(kind){const n=kind==="hide"?6:10,p=shuf(ALL).slice(0,n);M={kind,t:shuf([...p,...p]),gone:[],sel:[],msg:kind==="hide"?"翻開兩張牌，看看是否相同。":"找出兩張相同的牌，逐張按下。",no:[],lock:false}}
function mj(kind){
  if(!M||M.kind!==kind)deal(kind);
  const hide=kind==="hide",win=M.gone.length===M.t.length;
  const hd=`<div class="game"><h1 tabindex="-1">麻雀配對</h1>${sizeBtn()}</div><div class="tabs"><a href="#/mj" ${hide?"":'aria-current="page"'}>明牌（易）</a><a href="#/mj/hide" ${hide?'aria-current="page"':""}>暗牌（難）</a></div>`;
  if(win){app.innerHTML=hd+`<div class="done"><div class="seal" aria-hidden="true">好</div><h2>全部配對完成</h2><div class="stack"><button class="btn" data-act="deal">再玩一局</button><a class="btn line" href="#/mj${hide?"":"/hide"}">試試${hide?"明牌":"暗牌"}</a></div></div>`;if(document.activeElement===document.body)focusOn("[data-act=deal]");return}
  const f=document.activeElement,was=f&&f.dataset?f.dataset.act:"",at=was==="tile"?f.dataset.i:null; // 換了畫面，鍵盤和讀屏仍在同一張牌
  app.innerHTML=hd+`<div class="mj"><p class="msg" role="status">${M.msg}</p><div class="board ${hide?"h":""}">${M.t.map((t,i)=>{const up=!hide||M.sel.includes(i)||M.gone.includes(i),g=M.gone.includes(i);return`<button data-act="tile" data-i="${i}" aria-pressed="${M.sel.includes(i)}" aria-label="${g?"已配對":up?tileName(t):"未翻開的牌"}" class="${g?"gone":""} ${M.sel.includes(i)?"sel":""} ${M.no.includes(i)?"no":""}" ${g?"disabled":""}>${tile(t,!up)}</button>`}).join("")}</div><button class="btn line" style="width:100%" data-act="deal">重新洗牌</button></div>`;
  if(at!==null){const n=$(`[data-act=tile][data-i="${at}"]:not(:disabled)`)||$("[data-act=tile]:not(:disabled)");n&&n.focus({preventScroll:true})}
  else if(was)focusOn(`[data-act=${was}]`);
}
function tapTile(i){
  if(M.lock||M.gone.includes(i))return;M.no=[];
  if(M.sel.includes(i)){if(M.kind!=="hide"){M.sel=[];M.msg="已取消，請再選。"}return mj(M.kind)}
  M.sel.push(i);
  if(M.sel.length===1){M.msg=`這張是${tileName(M.t[i])}，請找另一張。`;return mj(M.kind)}
  const[a,b]=M.sel,me=M;
  if(M.t[a]===M.t[b]){M.msg=`對了！一對${tileName(M.t[a])}。`;M.lock=true;mj(M.kind);setTimeout(()=>{me.gone.push(a,b);me.sel=[];me.lock=false;if(M===me&&onMj())mj(me.kind)},650)}
  else if(M.kind==="hide"){M.msg=`${tileName(M.t[a])}和${tileName(M.t[b])}，不相同。`;M.lock=true;mj(M.kind);setTimeout(()=>{me.sel=[];me.lock=false;if(M===me&&onMj())mj(me.kind)},1900)}
  else{M.msg=`${tileName(M.t[a])}和${tileName(M.t[b])}不同，再找找看。`;M.no=[a,b];M.sel=[];mj(M.kind)}
}
const onMj=()=>location.hash.startsWith("#/mj");
// ---------- 路由 ----------
let from="#/game"; // 進入遊戲之前在哪一頁，按「返回」便回到那裏
function route(keep){
  stopTalk();const[,a="",b,c]=location.hash.split("/"),games=typeof GAMES==="undefined"?{}:GAMES,on=a==="game"&&Object.hasOwn(games,b||"");
  if(typeof leaveGame==="function")leaveGame();
  document.body.classList.toggle("playing",on);if(!on)from=a?"#/game":"#/";
  if(on){openGame(b);if(!keep){scrollTo(0,0);const h=$("h1");h&&h.focus({preventScroll:true})}return}
  a==="story"?(b?story(b,c):stories()):a==="idiom"?idiom(b==="say"?"s":b==="poem"?"p":"i"):a==="old"?old():a==="mj"?mj(b==="hide"?"hide":"open"):a==="game"?gamesPage():home();
  const at=a==="mj"?"game":a||"home";
  document.querySelectorAll("nav a").forEach(x=>x.dataset.k===at?x.setAttribute("aria-current","page"):x.removeAttribute("aria-current"));
  if(!keep){scrollTo(0,0);const h=$("h1");h&&h.focus({preventScroll:true})}
}
addEventListener("hashchange",()=>route());
// 換了內容之後，把鍵盤和讀屏帶到下一個要用的地方，不捲動畫面
const focusOn=q=>{const e=$(q);if(!e)return;e.focus({preventScroll:true});if(e.dataset.act&&e.closest(".why"))e.scrollIntoView({block:"nearest"})};
app.addEventListener("click",e=>{
  const g=e.target.closest("[data-g]");if(g){gameTap(g.dataset.g,g.dataset);return}
  const b=e.target.closest("[data-act]");if(!b)return;const d=b.dataset;
  if(d.act==="size"){store.set("size",(sizeNow()+1)%3);setSize();if(document.body.classList.contains("playing")){refresh();return}document.querySelectorAll('[data-act=size]').forEach(x=>x.textContent=`字體：${SN[sizeNow()]}`+(x.classList.contains("btn")?"（按此更改）":""));if(b.classList.contains("btn"))b.scrollIntoView({block:"center"})}
  if(d.act==="read")talk?stopTalk():startTalk();
  if(d.act==="guess"){const g=guesses(d.k);g[d.n]=+d.i;store.set(d.k,g);b.parentNode.querySelectorAll("[data-act=guess]").forEach(x=>{x.classList.toggle("pick",x===b);x.setAttribute("aria-pressed",x===b)})}
  if(d.act==="ans"){const w=BANKS[Q.kind].find(x=>x[0]===Q.key);if(d.c===w[0][w[1]]){Q.ok=true;answered(Q.kind,Q.key)}else Q.wrong.push(d.c);idiom(Q.kind);focusOn(Q.ok?"[data-act=nextq]":".opts button:not(:disabled)")}
  if(d.act==="nextq"){step(Q.kind,Q.key);idiom(Q.kind);focusOn("h1");scrollTo(0,0)}
  if(d.act==="more"){another(Q.kind);idiom(Q.kind);focusOn("h1");scrollTo(0,0)}
  if(d.act==="tans"){const c=T.opts[+d.i],q=TRIVIA.find(x=>x[0]===T.key);if(c===q[1]){T.ok=true;answered("t",T.key)}else T.wrong.push(c);old();focusOn(T.ok?"[data-act=tnext]":".pick4 button:not(:disabled)")}
  if(d.act==="tnext"){step("t",T.key);old();focusOn("h1");scrollTo(0,0)}
  if(d.act==="tmore"){another("t");old();focusOn("h1");scrollTo(0,0)}
  if(d.act==="deal"){deal(M.kind);mj(M.kind);focusOn("[data-act=tile]")}
  if(d.act==="tile")tapTile(+d.i);
});
// 過了午夜再打開時，自動換上新一天
let last=today().i;const newDay=()=>{if(!document.hidden&&today().i!==last){last=today().i;if(!location.hash.replace(/^#\/?/,""))route(true)}};
document.addEventListener("visibilitychange",newDay);setInterval(newDay,60000); // 一直開着的，過了午夜也會換
let turned=null;addEventListener("resize",()=>{clearTimeout(turned);turned=setTimeout(()=>{if(typeof G!=="undefined"&&G)refresh()},150)});
