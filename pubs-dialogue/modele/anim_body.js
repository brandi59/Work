
// ---------- winter accessories (night, cold car) ----------
(function(){const b=document.createElementNS(NS,'g');
 b.innerHTML=`<path d="M414 470 C 404 350, 466 300, 540 300 C 614 300, 676 350, 666 470Z" fill="#1d3a5a" stroke="#000" stroke-width="6"/>
 <path d="M430 420 Q 540 380 650 420" stroke="#e8f0ff" stroke-width="10" fill="none" opacity=".6"/>
 <rect x="402" y="446" width="276" height="62" rx="26" fill="#2a4a6e" stroke="#000" stroke-width="6"/>${[0,1,2,3,4,5,6].map(i=>`<path d="M${420+i*38} 452 L ${420+i*38} 502" stroke="#1d3a5a" stroke-width="6"/>`).join('')}`;
 $('head').appendChild(b);})();
// seat belts
['','_g'].forEach((x,k)=>{const rig=$('rig'+x),head=$('head'+x);const sg=document.createElementNS(NS,'g');
 sg.innerHTML=k===0?`<path d="M400 820 L 700 1500" stroke="#15161c" stroke-width="44"/><path d="M400 820 L 700 1500" stroke="#2c2e38" stroke-width="30"/><path d="M400 820 L 700 1500" stroke="#3a3d48" stroke-width="4" stroke-dasharray="10 14"/>`
 :`<path d="M680 820 L 380 1500" stroke="#15161c" stroke-width="44"/><path d="M680 820 L 380 1500" stroke="#2c2e38" stroke-width="30"/><path d="M680 820 L 380 1500" stroke="#3a3d48" stroke-width="4" stroke-dasharray="10 14"/>`;
 rig.insertBefore(sg,head);});

let sd3=7;const r3=()=>(sd3=(sd3*16807)%2147483647)/2147483647;
// windshield droplets
const DR=Array.from({length:140},()=>({x:r3()*1080,y:r3()*1920,r:2+Math.pow(r3(),2)*16}));
const SL=Array.from({length:14},()=>({x:r3()*1080,y0:r3()*1920,v:60+r3()*160,r:7+r3()*8,ph:r3()*20}));
const GLC=$('glass').getContext('2d');
function drop(c,x,y,r,a){c.globalAlpha=a;c.fillStyle='rgba(20,30,50,.35)';c.beginPath();c.ellipse(x,y+r*0.15,r,r*1.05,0,0,6.3);c.fill();
 c.fillStyle='rgba(255,255,255,.55)';c.beginPath();c.ellipse(x-r*0.3,y-r*0.35,r*0.35,r*0.25,-0.6,0,6.3);c.fill();
 c.strokeStyle='rgba(255,255,255,.35)';c.lineWidth=Math.max(1,r*0.18);c.beginPath();c.arc(x,y,r,0.3,2.6);c.stroke();c.globalAlpha=1;}
function glass(t,on){GLC.clearRect(0,0,1080,1920);if(!on)return;
 for(const d of DR)drop(GLC,d.x,d.y,d.r,0.85);
 for(const s of SL){const y=((s.y0+s.v*(t+s.ph))%2100)-90;GLC.strokeStyle='rgba(200,220,255,.18)';GLC.lineWidth=s.r*0.9;GLC.beginPath();GLC.moveTo(s.x,y-260);GLC.lineTo(s.x+Math.sin(y*0.01)*4,y);GLC.stroke();drop(GLC,s.x,y,s.r,0.95);}
 // streaks of falling rain
 GLC.strokeStyle='rgba(200,220,255,.22)';GLC.lineWidth=2;for(let i=0;i<70;i++){const x=(i*157.3+t*60)%1180-50,y=((i*311.7+t*1900)%2100)-100;GLC.beginPath();GLC.moveTo(x,y);GLC.lineTo(x-12,y+70);GLC.stroke();}
 const g=GLC.createLinearGradient(0,0,1080,1920);g.addColorStop(0.3,'rgba(255,255,255,0)');g.addColorStop(0.42,'rgba(255,255,255,.06)');g.addColorStop(0.47,'rgba(255,255,255,0)');GLC.fillStyle=g;GLC.fillRect(0,0,1080,1920);}
// passing street-light sweeps over the cabin
const SWC=$('sweepL').getContext('2d');
function sweep(t,on){SWC.clearRect(0,0,1080,1920);if(!on)return;const per=2.3;const ph=((t+0.6)%per)/per;const x=-700+ph*2500;
 const g=SWC.createLinearGradient(x-450,0,x+450,0);g.addColorStop(0,'rgba(255,150,40,0)');g.addColorStop(.5,'rgba(255,170,70,.30)');g.addColorStop(1,'rgba(255,150,40,0)');
 SWC.fillStyle=g;SWC.save();SWC.translate(540,960);SWC.rotate(-0.35);SWC.translate(-540,-960);SWC.fillRect(-600,-600,2400,3200);SWC.restore();}
// rain in product scene
const RPC=$('rainP').getContext('2d');
function rainP(t,on){RPC.clearRect(0,0,1080,1920);if(!on)return;RPC.strokeStyle='rgba(200,220,255,.25)';RPC.lineWidth=2.5;
 for(let i=0;i<90;i++){const x=(i*121.7)%1100,y=((i*377.1+t*1700)%2100)-100;RPC.beginPath();RPC.moveTo(x,y);RPC.lineTo(x-10,y+80);RPC.stroke();
  if(y>1380&&y<1460){RPC.strokeStyle='rgba(220,235,255,.35)';RPC.beginPath();RPC.ellipse(x,1420+(i%5)*40,14+(y-1380)*0.4,5,0,0,6.3);RPC.stroke();RPC.strokeStyle='rgba(200,220,255,.25)';}}}
// headlights
const HLC=$('hl').getContext('2d');
function headl(t,a,m,b){HLC.clearRect(0,0,1080,1920);if(t<a||t>b)return;const up=eo(P(t,a,m)),dn=1-P(t,m,b);const k=Math.min(up,dn);
 for(const cx of [330,750]){const r=60+up*1300;const g=HLC.createRadialGradient(cx,820,0,cx,820,r);g.addColorStop(0,`rgba(255,255,245,${k})`);g.addColorStop(.25,`rgba(255,246,210,${0.85*k})`);g.addColorStop(1,'rgba(255,240,200,0)');HLC.fillStyle=g;HLC.fillRect(0,0,1080,1920);}
 HLC.fillStyle=`rgba(140,200,255,${0.7*k})`;HLC.fillRect(0,812,1080,16*(0.4+up));
 HLC.fillStyle=`rgba(255,255,250,${Math.max(0,(k-0.6)/0.4)})`;HLC.fillRect(0,0,1080,1920);}
const GC=$('grain').getContext('2d');const GI=[];for(let k=0;k<4;k++){const im=GC.createImageData(540,960);let s=1234+k*777;for(let i=0;i<im.data.length;i+=4){s=(s*16807)%2147483647;const v=(s/2147483647)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255;}GI.push(im);}
const TL=[...document.querySelectorAll('.tile')];
// other cars' lights through the rear window
const cbc=$('cbCars');const CARS=[0,1,2,3].map(i=>mk('g',{},cbc));CARS.forEach((c,i)=>c.innerHTML=i%2?'<circle r="16" fill="#ff2a2a"/><circle cx="60" r="16" fill="#ff2a2a"/><ellipse cx="30" rx="120" ry="34" fill="#ff2a2a" opacity=".25"/>':'<circle r="16" fill="#fff6d8"/><circle cx="60" r="16" fill="#fff6d8"/><ellipse cx="30" rx="120" ry="34" fill="#fff6d8" opacity=".3"/>');

function init(words){
 W=words.map(([w,s,e,brk,sp])=>({w,s:s+OFF,e:e+OFF,brk:!!brk,sp}));
 window.G=[];let cur=[];
 W.forEach((w,i)=>{cur.push(w);const len=cur.map(x=>x.w).join(' ').length;const next=W[i+1];
   const nextLen=next?len+1+next.w.length:99;if(w.brk||cur.length>=3||nextLen>17||(next&&next.sp!==w.sp)){G.push(cur);cur=[];}});
 if(cur.length)G.push(cur);
 G.forEach((g,i)=>{g.s=g[0].s;g.sp=g[0].sp;const last=g[g.length-1];g.e=i+1<G.length?Math.min(G[i+1][0].s,last.e+0.4):last.e+0.8;if(i+1<G.length&&G[i+1][0].s-g.e<0.25)g.e=G[i+1][0].s;});
 window.TURNS=[];W.forEach((w,i)=>{if(i===0||W[i-1].sp!==w.sp)TURNS.push({t:w.s,sp:w.sp});});
 const f=(w,n=0)=>{const m=W.filter(x=>x.w===w);if(!m[n])throw new Error('mot '+w);return m[n].s;};
 window.T={merde:f('merde,'),ton:f('Ton'),scotch:f('scotch,'),etinc:f('étincelles !'),et1:f('Et'),ecout:f('écouteur'),bus:f('bus !'),just:f('Justement,'),regarde:f('regarde'),sweet:f('Sweet'),
  n7:f('7'),n7b:f('7',1),dedans:f('dedans ?'),des:f('Des'),c1:f('écouteurs'),c2:f('chargeur'),c3:f('chargeur',1),c4:f('câble…'),c5:f('montre'),c6:f('bracelet'),compat:f('compatible'),
  ca:f('Ça'),combien:f('combien ?'),avec2:f('Avec',1),prix:f('32,99 €,'),livr:f('livraison'),lien:f('lien'),et3:f('Et',2),scotche:f('scotché,'),garde:f('garde ?'),lui:f('Lui,'),degage:f('dégage.'),last:W[W.length-1].e};
 END=window.END=+(T.last+1.2).toFixed(2);
 T.T1a=T.sweet-0.35;T.T1b=T.sweet+0.35;
 T.T2a=T.combien-0.1;T.T2m=T.combien+0.32;T.T2b=T.combien+0.75;
 T.T3a=T.et3-0.42;T.T3m=T.et3-0.1;T.T3b=T.et3+0.35;
 GUY=[{t:0,dx:-230,tilt:-4,lx:14,r:[8,-12,0,'open'],l:[-8,12,0,'open'],ex:'awk'},
  {t:T.ton-0.05,dx:-230,tilt:5,lx:16,r:[8,-12,0,'open'],l:[55,35,0,'point'],ex:'smug'},
  {t:T.et1,dx:-230,tilt:-3,lx:16,r:[8,-12,0,'open'],l:[-8,12,0,'open'],ex:'awk'},
  {t:T.just-0.05,dx:-230,tilt:4,lx:10,r:[8,-12,0,'open'],l:[-8,12,0,'open'],ex:'smug'},
  {t:T.regarde-0.15,dx:-230,tilt:2,lx:6,r:[20,-150,-30,'fist'],l:[-8,12,0,'open'],ex:'proud'},
  {t:T.et3-0.3,dx:-230,tilt:-2,lx:14,r:[8,-12,0,'open'],l:[-8,12,0,'open'],ex:'smug'},
  {t:T.lui-0.12,dx:-230,tilt:6,lx:18,r:[8,-12,0,'open'],l:[150,-35,0,'open'],ex:'wink'}];
 GIRL=[{t:0,dx:190,tilt:6,lx:-16,r:[55,-25,0,'point'],l:[150,40,10,'open'],ex:'angry'},
  {t:T.ton,dx:190,tilt:-4,lx:-16,r:[20,-60,0,'open'],l:[20,-60,0,'open'],ex:'cringe'},
  {t:T.et1-0.05,dx:190,tilt:8,lx:-18,r:[55,-25,0,'point'],l:[20,-60,0,'open'],ex:'angry'},
  {t:T.just,dx:190,tilt:-2,lx:-18,r:[20,-60,0,'open'],l:[20,-60,0,'open'],ex:'awk'},
  {t:T.regarde+0.2,dx:190,tilt:-6,lx:-20,r:[20,-60,0,'open'],l:[15,-130,0,'open'],ex:'wow'},
  {t:T.et3-0.3,dx:190,tilt:-5,lx:-14,r:[20,-150,-30,'fist'],l:[20,-60,0,'open'],ex:'innocent'},
  {t:T.lui+0.15,dx:190,tilt:6,lx:-12,r:[150,40,10,'open'],l:[20,-60,0,'open'],ex:'cringe'},
  {t:T.degage+0.35,dx:190,tilt:-6,lx:-14,r:[10,-15,0,'open'],l:[15,-130,0,'open'],ex:'happy'}];
 const c=window.SFX=[];const cue=(t,name,gain)=>c.push({t:+Math.max(0,t).toFixed(3),name,gain});
 cue(0,'impact',-7);cue(T.etinc-0.02,'zap',-4);cue(T.ecout-0.05,'pophi',-6);cue(T.T1a,'magicwhoosh',-6);cue(T.n7-0.03,'impact',-9);
 cue(T.c1-0.05,'pop',-6);cue(T.c5-0.05,'pop',-6);cue(T.T2a,'whoosh',-6);cue(T.prix+0.9,'chaching',-6);cue(T.T3a,'swoosh',-5);cue(T.lui+0.1,'whoosh',-6);cue(T.lien+0.3,'synthpop',-9);
 window.BURSTS=[[T.prix+0.9,540,760,['#ffd60a','#ffffff','#ff8a2a','#3ac8ff']],[T.degage+0.2,760,900,['#3aff7a','#ffffff','#ffd60a','#ff5ab8']]].map(([t,x,y,cols],k)=>{
   let seed=77+k*321;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
   return {t,ps:Array.from({length:90},()=>{const a=-Math.PI/2+(rnd()-.5)*2.9;const v=700+rnd()*1300;
     return {x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,c:cols[Math.floor(rnd()*cols.length)],w:14+rnd()*12,h:8+rnd()*8,r:rnd()*6,vr:(rnd()-.5)*20,fl:3+rnd()*8};})};});
 return END;
}
function confetti(t){const cv=$('cv'),cx=cv.getContext('2d');cx.clearRect(0,0,1080,1920);
 for(const b of BURSTS){const dt=t-b.t;if(dt<0||dt>2.2)continue;const k=2.2;
  for(const p of b.ps){const e=(1-Math.exp(-k*dt))/k;const x=p.x+p.vx*e;const y=p.y+p.vy*e+1100*dt*dt*0.5;
   const a=dt>1.6?1-(dt-1.6)/0.6:1;cx.save();cx.globalAlpha=a;cx.translate(x,y);cx.rotate(p.r+p.vr*dt);cx.scale(1,Math.cos(dt*p.fl));cx.fillStyle=p.c;cx.fillRect(-p.w/2,-p.h/2,p.w,p.h);cx.restore();}}}
function handPos(L,t){const po=poseAt(L,t);const wob=Math.sin(t*2.1)*3;const [a1,a2,a3]=po.r;const d1=dirR(a1+wob*0.5),d2=dirR(a1+wob*0.5+a2),d3=dirR(a1+wob*0.5+a2+a3+wob);
 return [410+240*d1[0]+210*d2[0]+36*d3[0],830+240*d1[1]+210*d2[1]+36*d3[1],po];}
function turnVal(t,fn){let i=0;while(i+1<TURNS.length&&t>=TURNS[i+1].t)i++;const cur=fn(TURNS[i].sp),prev=i?fn(TURNS[i-1].sp):cur;return lerp(prev,cur,eio(P(t,TURNS[i].t-0.05,TURNS[i].t+0.35)));}
function spkAt(t){const w=W.find(w=>t>=w.s-0.02&&t<w.e+0.08);return w?w.sp:-1;}

function render(t){
 const first=t<0.03;
 const CAR=t<T.T1b||t>=T.T3m, PROD=t>=T.T1a&&t<T.T2m, SPD=t>=T.T2m&&t<T.T3m;
 const sp=spkAt(t);
 // ===== CAR =====
 $('car').style.display=CAR?'block':'none';
 if(CAR){
  const fx=turnVal(t,s=>s?680:400),fz=1.02;
  let z=fz+0.05*gs((t-T.merde)*5)+0.06*gs((t-T.etinc-0.05)*5)+0.04*gs((t-T.bus)*5)+0.05*gs((t-T.regarde)*4)+0.05*gs((t-T.lui-0.1)*5);
  if(t<T.T1b) z+=0.35*eio(P(t,T.T1a,T.T1b));
  const fy=880;
  const shk=[0,T.etinc,T.lui+0.1].reduce((a,k)=>a+(t>=k?Math.max(0,1-(t-k)/0.3):0),0);
  const sx=Math.sin(t*97)*14*shk,sy=Math.cos(t*83)*10*shk;
  const bump=Math.sin(t*9.3)*1.5+Math.sin(t*4.1)*1.2;
  const cam=(k,zz)=>`translate(${sx+(540-fx)*0.3*k}px,${sy+bump*k}px) translate(${fx}px,${fy}px) scale(${zz}) translate(${-fx}px,${-fy}px)`;
  $('carBg').style.transform=cam(0.7,z*0.97);$('chars').style.transform=cam(1,z);$('carF').style.transform=cam(1.25,z*1.04);
  $('glass').style.transform=`scale(${1+0.02*(z-1)})`;
  A('cbBokeh','transform',`translate(${-((t*140)%600)} 0)`);
  CARS.forEach((c,i)=>{const x=((t*(220+i*80)+i*420)%1600)-260;c.setAttribute('transform',`translate(${i%2?1160-x:x} ${900+i*5}) scale(${0.45+i*0.12})`);});
  A('domeBeam','opacity',0.45+0.1*Math.sin(t*1.3));
  A('diceG','transform',`rotate(${Math.sin(t*2.2)*7+Math.sin(t*5.1)*2} 540 186)`);
  drawChar('',t,GUY,sp===0,0.9);drawChar('_g',t,GIRL,sp===1,0.86);
  ['charL','charG'].forEach((id,k)=>{const lit=0.85+0.15*Math.max(0,Math.sin(((t+0.6)%2.3)/2.3*Math.PI*2+k));
   $(id).style.filter=`brightness(${lit}) drop-shadow(0 -10px 16px rgba(120,200,255,.35)) drop-shadow(0 20px 30px rgba(0,0,0,.45))`;});
  // props
  const S4=t>=T.T3m;
  const [hx,hy]=handPos(GUY,t);A('propR','transform',`translate(${hx} ${hy}) rotate(${-4+Math.sin(t*2)*4}) scale(${0.9+0.15*gs((t-T.regarde-0.15)*4)})`);
  $('phoneP').style.display=(t>=T.regarde-0.1&&t<T.T1b)?'block':'none';
  const [gx,gy]=handPos(GIRL,t);A('propG','transform',`translate(${gx} ${gy}) scale(0.8) rotate(${Math.sin(t*2.4)*5})`);
  $('tapeP').style.display=(S4&&t<T.lui+0.1)?'block':'none';
  // dashboard state
  $('oldCable').style.display=S4?'none':'block';A('newMag','opacity',S4?1:0);A('phOld','opacity',S4?0:(Math.sin(t*6)>-0.2?1:0.3));A('phNew','opacity',S4?1:0);
  $('gpsS').textContent=S4?'✅ Téléphone connecté':'⚠ Téléphone déconnecté';A('gpsS','fill',S4?'#3aff7a':'#ff4a4a');
  const spk=t>=T.etinc-0.05&&t<T.et1+0.3?(Math.sin(t*40)>0.2?1:0.15)*(1-P(t,T.et1-0.2,T.et1+0.3))+0.3*(Math.sin(t*23)>0.85?1:0):0;
  A('sparksG','opacity',spk);A('sparksG','transform',`translate(${Math.sin(t*61)*4} ${Math.cos(t*47)*4})`);
  glass(t,true);sweep(t,true);
 } else {glass(t,false);sweep(t,false);}
 for(let i=0;i<8;i++)$('hrt'+i).style.opacity=0;
 // ===== RAINDROP LENS (T1) =====
 const pr=$('prod');pr.style.display=PROD?'block':'none';
 const dr=$('dropRing');
 if(t>=T.T1a&&t<T.T1b+0.05){const p=P(t,T.T1a,T.T1b);const cx=lerp(420,540,eio(p)),cy=lerp(840,960,eio(p));const r=lerp(30,1250,Math.pow(eio(p),1.6));
  pr.style.clipPath=`circle(${r}px at ${cx}px ${cy}px)`;pr.style.transformOrigin=`${cx}px ${cy}px`;pr.style.transform=`rotate(${180*(1-eio(P(t,T.T1a+0.1,T.T1b)))}deg) scale(${lerp(1.5,1,eio(p))})`;
  S(dr,{x:cx-r,y:cy-r,o:1-P(t,T.T1b-0.12,T.T1b)});dr.style.width=dr.style.height=(2*r)+'px';}
 else{pr.style.clipPath='none';pr.style.transform='none';dr.style.opacity=0;}
 if(PROD){
  const pz=1+0.04*Math.sin(t*0.7)+0.05*gs((t-T.n7)*5)+0.04*gs((t-T.c5)*5);
  $('prodBg').style.transform=`translate(${Math.sin(t*0.5)*20}px,0) scale(${1.05*pz})`;A('pBok','transform',`translate(${(t*30)%200-100} 0)`);
  rainP(t,true);
  // box: big then up to the top
  const up=eio(P(t,T.des-0.15,T.des+0.35));const bin=back(P(t,T.sweet-0.25,T.sweet+0.2));
  const bs=lerp(1,0.62,up)*(1+0.08*gs((t-T.n7)*6))*bin;const by=lerp(560,140,up);
  S($('boxBig'),{x:120,y:by+Math.sin(t*1.6)*8,s:bs,r:Math.sin(t*1.1)*1.5});
  S($('boxRefl'),{x:120,y:by+582*bs/2+291+8+Math.sin(t*1.6)*8,s:bs,o:1-up});
  $('boxShine').style.left=(-200+1200*P(t,T.n7-0.1,T.n7+0.6))+'px';
  const cw=[T.c1,T.c2,T.c3,T.c4,T.c5,T.c6];
  cw.forEach((ct,i)=>{const p=back(P(t,ct-0.1,ct+0.25));const fly=1-eo(P(t,ct-0.1,ct+0.3));
   S($('card'+i),{x:(540-(210+(i%3)*330))*fly,y:(220-(840+Math.floor(i/3)*330))*fly+Math.sin(t*2+i)*6,s:p*(1+0.06*gs((t-ct-0.3)*5)),r:(i%2?3:-3)*(1-p*0.6)+Math.sin(t*1.5+i)*1.2,o:t>ct-0.1?1:0});
   $('card'+i).style.boxShadow=(t>=ct&&t<(cw[i+1]||T.compat))?'0 0 0 8px #ffd60a, 0 18px 36px rgba(0,0,0,.55)':'0 18px 36px rgba(0,0,0,.55)';});
 }else rainP(t,false);
 // ===== TILES (T2) =====
 TL.forEach(el=>{const [r,c]=el.id.slice(2).split('_').map(Number);const d=(r+c)*0.022;
  if(t<T.T2a+d||t>T.T2b+0.1){el.style.opacity=0;return;}
  const pin=eo(P(t,T.T2a+d,T.T2a+d+0.16)),pout=eo(P(t,T.T2m+d,T.T2m+d+0.16));
  const ang=t<T.T2m+d?90*(1-pin):-90*pout;el.style.opacity=Math.abs(ang)<89?1:0;el.style.transform=`rotateY(${ang}deg)`;});
 // ===== SPEEDOMETER =====
 const sd=$('spd');sd.style.display=SPD?'block':'none';
 if(SPD){const sz=1.06+0.05*(1-eo(P(t,T.T2m,T.T2b+0.3)))+0.07*gs((t-T.prix-0.9)*5)+0.03*Math.sin(t*0.9);
  A('spCam','transform',`translate(540 760) scale(${sz}) translate(-540 -760)`);
  const np=eo(P(t,T.prix-0.1,T.prix+0.9));const v=32.99*np+(np>=1?Math.sin(t*30)*0.12*gs((t-T.prix-0.95)*6):0);
  const ang=-225+Math.min(40,v)/40*270;A('needle','transform',`rotate(${ang+90} 540 760)`);
  $('spVal').textContent=(v<10?'0':'')+Math.max(0,32.99*np).toFixed(2).replace('.',',')+' €';
  const a0=-225*Math.PI/180,a1=ang*Math.PI/180,R=405-20;const large=(a1-a0)>Math.PI?1:0;
  A('spArc','d',np>0.01?`M${540+R*Math.cos(a0)} ${760+R*Math.sin(a0)} A ${R} ${R} 0 ${large} 1 ${540+R*Math.cos(a1)} ${760+R*Math.sin(a1)}`:'');}
 // ===== HEADLIGHTS (T3) =====
 headl(t,T.T3a,T.T3m,T.T3b);
 // ===== OVERLAYS =====
 place($('h0'),540,170,first?{s:1,o:1}:popIO(t,0,T.ton-0.1),-3);
 const tz=popIO(t,1.9,T.T1a,0.3);S($('tz'),{x:40,y:300+Math.sin(t*3)*8,s:tz.s*0.62,o:tz.o,r:-5+Math.sin(t*2.4)*3});
 place($('tape'),540,250,popIO(t,T.scotch-0.06,T.et1),2);
 const q1=popIO(t,T.ecout-0.06,T.just,0.3);S($('q1'),{x:300,y:250+Math.sin(t*2.5)*8,s:q1.s,o:q1.o,r:-3});
 place($('h2'),540,1180,popIO(t,T.sweet+0.05,T.des-0.15),-2);
 place($('qq'),860,860,popIO(t,T.n7b-0.05,T.des),8);
 const wo=popIO(t,T.c5+0.1,T.c6,0.25);S($('wow'),{x:700,y:1040,s:wo.s,o:wo.o,r:Math.sin(t*6)*8});
 place($('k1'),540,1590,popIO(t,T.compat-0.06,T.T2a),-2);
 place($('k2'),540,1250,popIO(t,T.livr-0.06,T.T3a),-2);
 place($('k3'),540,1330+0*1,{s:0,o:0});
 const k3=popIO(t,T.livr+0.4,T.T3a);place($('k3'),540,190,k3,2);
 const k4=popIO(t,T.prix+0.3,T.T3a);place($('k4'),540,90,{s:0,o:0});place($('k4'),860,330,k4,4);
 // old charger flies away
 const fl=P(t,T.lui+0.1,T.lui+1.0);const [gx2,gy2]=[740,1000];
 S($('oldFly'),{x:gx2+fl*380,y:gy2-fl*760,s:1+fl*1.2,r:fl*540,o:t>=T.lui+0.1&&fl<1?1:0});
 place($('bye'),540,250,popIO(t,T.degage-0.05,null),-3);
 place($('link'),540,1250,popIO(t,T.lien-0.1,T.T3a),-2);
 const bb=popIO(t,T.lien-0.15,null,0.3);S($('bar'),{y:1560+(1-bb.o)*120,s:bb.s,o:bb.o});
 const tapT=Math.max(0,t-(T.lien+0.3));const tph=(tapT%0.8)/0.8;const fin=popIO(t,T.lien+0.2,null);
 S($('finger'),{x:90,y:1665+(tph<0.3?60-60*(tph/0.3):(tph<0.45?0:60*((tph-0.45)/0.55))),s:fin.s,o:fin.o});
 const rp=((tapT+0.56)%0.8)/0.8;$('ripple').style.opacity=t>T.lien+0.5?(1-rp):0;$('ripple').style.transform=`scale(${0.6+rp*1.2})`;
 const fo=Math.max(0.9*(1-P(t,0,0.25))*(t>0.03?1:0),0.9*P(t,END-0.3,END));
 $('flash').style.opacity=fo;$('flash').style.background='#fffaf2';
 $('grade').style.background=CAR?'radial-gradient(circle at 50% 40%, rgba(40,80,160,0) 45%, rgba(5,10,40,.5) 100%)':
  PROD?'radial-gradient(circle at 50% 40%, rgba(0,0,0,0) 50%, rgba(30,10,60,.45) 100%)':'radial-gradient(circle at 50% 40%, rgba(0,0,0,0) 45%, rgba(0,0,10,.5) 100%)';
 GC.putImageData(GI[Math.floor(t*30)%4],0,0);
 confetti(t);
 const g=G.find(g=>t>=g.s&&t<g.e);const sb=$('subs');const sk=$('spk');
 if(!g||first){sb.innerHTML='';sk.style.opacity=0;}else{let ai=-1;g.forEach((w,i)=>{if(t>=w.s)ai=i;});
  sb.innerHTML='<div class="in">'+g.map((w,i)=>`<span class="${i===ai?'on':''}">${w.w}</span>`).join('')+'</div>';
  const fit=Math.min(1,1000/sb.firstChild.offsetWidth);const sy2=1+0.08*(1-eo(P(t,g.s,g.s+0.12)));
  sb.style.transform=`translateY(1420px) scale(${sy2*fit})`;
  sk.textContent=g.sp?'👩 ELLE':'👨 LUI';sk.style.background=g.sp?'#ff4f9a':'#2f7bff';
  S(sk,{x:540-sk.offsetWidth/2,y:1340,s:1,o:1});}
}
window.render=render;window.init=init;
