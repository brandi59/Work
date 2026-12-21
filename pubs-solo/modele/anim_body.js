const GC=$('grain').getContext('2d');const GI=[];for(let k=0;k<4;k++){const im=GC.createImageData(540,960);let s=1234+k*777;for(let i=0;i<im.data.length;i+=4){s=(s*16807)%2147483647;const v=(s/2147483647)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255;}GI.push(im);}
const CV=$('cv').getContext('2d');const STC=$('steamc').getContext('2d');const SW=$('swirl').getContext('2d');const DC=$('dust').getContext('2d');const MI=$('mist').getContext('2d');
function sparkles(t){for(const s of SPK){const dt=t-s.t;if(dt<0||dt>0.9)continue;for(let k=0;k<8;k++){const a=k*0.785+s.t;const r=20+dt*160;const x=s.x+Math.cos(a)*r,y=s.y+Math.sin(a)*r;const sz=(1-dt/0.9)*22;
 CV.save();CV.translate(x,y);CV.rotate(dt*4);CV.fillStyle=k%2?'#fff6b0':'#ffffff';CV.beginPath();for(let j=0;j<8;j++){const q=j%2?sz*0.3:sz;CV.lineTo(Math.cos(j*0.785)*q,Math.sin(j*0.785)*q);}CV.fill();CV.restore();}}}
const SNOW=Array.from({length:110},(_,i)=>({x:rr()*1200-60,y:rr()*1920,s:1.5+rr()*4.5,v:0.6+rr()*1.4,p:rr()*6}));
const STS=[...document.querySelectorAll('.st')],TBS=[...document.querySelectorAll('.tb')],LCS=[...document.querySelectorAll('.lc')],PPS=[...document.querySelectorAll('.pp')],FBS=[...document.querySelectorAll('.fb')],WNS=[...document.querySelectorAll('.wn')];
const CHUNK=Array.from({length:40},(_,i)=>({a:rr()*6.28,v:300+rr()*700,s:8+rr()*26}));
function init(words){
 W=words.map(([w,s,e,brk,sp])=>({w,s:s+OFF,e:e+OFF,brk:!!brk,sp}));
 window.G=[];let cur=[];
 W.forEach((w,i)=>{cur.push(w);const len=cur.map(x=>x.w).join(' ').length;const next=W[i+1];
   const nextLen=next?len+1+next.w.length:99;if(w.brk||cur.length>=3||nextLen>17){G.push(cur);cur=[];}});
 if(cur.length)G.push(cur);
 G.forEach((g,i)=>{g.s=g[0].s;g.sp=0;const last=g[g.length-1];g.e=i+1<G.length?Math.min(G[i+1][0].s,last.e+0.4):last.e+0.8;if(i+1<G.length&&G[i+1][0].s-g.e<0.25)g.e=G[i+1][0].s;});
 const f=(w,n=0)=>{const m=W.filter(x=>x.w===w);if(!m[n])throw new Error('mot '+w);return m[n].s;};
 window.T={radin:f('radin,'),dix:f('10'),balles:f('balles'),cadeau:f('cadeau'),copine:f('copine ?'),ca:f('Ça'),coffret:f('Coffret'),ines:f('Inessance'),eau:f('eau'),parfum:f('parfum'),ml:f('50'),lait:f('lait'),fab:f('fabriqué'),france:f('France'),
  p979:f('9,79 €'),au:f('au'),p13:f('13,99 €'),et:f('Et'),coupons:f('coupons,'),moins:f('moins'),livraison:f('Livraison'),fonce:f('Fonce,'),lien:f('lien'),last:W[W.length-1].e};
 END=window.END=+Math.min(30,T.last+0.6).toFixed(2);
 T.T1a=T.ca-0.32;T.T1m=T.ca-0.02;T.T1b=T.ca+0.36;
 T.T2a=T.p979-0.4;T.T2m=T.p979-0.08;T.T2b=T.p979+0.3;
 T.T3a=T.livraison-0.32;T.T3m=T.livraison-0.04;T.T3b=T.livraison+0.3;
 const L0=[-8,12,0,'open'],HIPS=[38,-85,0,'fist'],UP=[20,-150,-30,'fist'],SHR=[40,-120,10,'open'],HOLD=[60,-100,0,'fist'],PT=[85,-20,0,'point'],PTU=[25,-120,0,'point'],OPEN=[60,-135,0,'open'],PUMPF=[100,-80,0,'fist'],HEART=[150,-110,0,'open'];
 GUY=[{t:0,dx:-30,tilt:-8,lx:0,r:HOLD,l:PT,ex:'smug'},
  {t:T.radin,dx:30,tilt:10,lx:0,r:HOLD,l:PT,ex:'smug'},
  {t:T.dix,dx:-20,tilt:-10,lx:14,r:[45,-120,-20,'fist'],l:SHR,ex:'cringe'},
  {t:T.cadeau,dx:20,tilt:6,lx:10,r:HOLD,l:OPEN,ex:'awk'},
  {t:T.copine,dx:60,tilt:-12,lx:0,r:HOLD,l:HIPS,ex:'smug'},
  {t:T.ca-0.05,dx:0,tilt:8,lx:0,r:UP,l:OPEN,ex:'wow'},
  {t:T.coffret,dx:-50,tilt:-6,lx:16,r:HOLD,l:PTU,ex:'proud'},
  {t:T.eau,dx:30,tilt:8,lx:16,r:HOLD,l:OPEN,ex:'love'},
  {t:T.ml,dx:60,tilt:-8,lx:0,r:HOLD,l:PTU,ex:'happy'},
  {t:T.lait,dx:10,tilt:10,lx:10,r:HOLD,l:SHR,ex:'smile'},
  {t:T.fab,dx:-50,tilt:-6,lx:0,r:HOLD,l:HEART,ex:'proud'},
  {t:T.france,dx:-30,tilt:4,lx:0,r:HOLD,l:PUMPF,ex:'happy'},
  {t:T.p979-0.05,dx:0,tilt:-10,lx:0,r:HOLD,l:OPEN,ex:'wow'},
  {t:T.au,dx:50,tilt:8,lx:-10,r:HOLD,l:PT,ex:'smug'},
  {t:T.p13,dx:70,tilt:-6,lx:0,r:HOLD,l:SHR,ex:'cringe'},
  {t:T.et,dx:20,tilt:10,lx:10,r:HOLD,l:PTU,ex:'wink'},
  {t:T.coupons,dx:-30,tilt:-8,lx:0,r:HOLD,l:PUMPF,ex:'happy'},
  {t:T.moins,dx:-60,tilt:12,lx:0,r:HOLD,l:HIPS,ex:'smug'},
  {t:T.livraison,dx:0,tilt:-6,lx:0,r:HOLD,l:OPEN,ex:'happy'},
  {t:T.fonce,dx:40,tilt:10,lx:0,r:HOLD,l:PT,ex:'wow'},
  {t:T.lien,dx:10,tilt:-4,lx:0,r:HOLD,l:[10,-40,0,'point'],ex:'smile'},
  {t:T.last+0.1,dx:-20,tilt:8,lx:0,r:HOLD,l:HIPS,ex:'wink'}];
 GIRL=[{t:0,r:L0,l:L0,ex:'smile'}];
 window.HOPS=[[T.radin,0,26],[T.dix,0,20],[T.ca,0,34],[T.ml,0,18],[T.france,0,22],[T.p979,0,36],[T.coupons,0,26],[T.fonce,0,28]];
 window.SPK=[];
 const c=window.SFX=[];const cue=(t,name,gain)=>c.push({t:+Math.max(0,t).toFixed(3),name,gain});
 cue(0,'impact',-7);cue(T.dix-0.05,'pophi',-8);cue(T.T1a,'tear',-6);cue(T.coffret-0.05,'bells',-9);cue(T.eau,'spray',-7);cue(T.france-0.05,'sparkle',-9);
 cue(T.T2a,'whoosh',-5);cue(T.T2m,'splat',-6);cue(T.p979+0.05,'chaching',-7);cue(T.coupons-0.05,'pop',-8);cue(T.T3a,'magicwhoosh',-6);cue(T.lien-0.05,'pop',-9);
 return END;
}
function handPos(L,t){const po=poseAt(L,t);const wob=Math.sin(t*2.1)*3;const [a1,a2,a3]=po.r;const d1=dirR(a1+wob*0.5),d2=dirR(a1+wob*0.5+a2),d3=dirR(a1+wob*0.5+a2+a3+wob);
 return [410+(240*d1[0]+210*d2[0]+36*d3[0]),830+(240*d1[1]+210*d2[1]+36*d3[1]),po];}
function hop(t){let d=0;for(const [h,w,a] of HOPS){const p=(t-h)/0.32;if(p>0&&p<1)d-=a*Math.sin(Math.PI*p);}return d;}
function render(t){
 const first=t<0.03;
 const shot=t<T.T1m?'A':(t<T.T2m?'B':(t<T.T3m?'C':'D'));
 const SC=0.9;
 let fx,fy,z,rot=0;
 if(shot==='A'){fx=540;fy=760;z=1.2+0.05*P(t,0,T.T1a)+0.14*gs((t-T.radin-0.1)*5)+0.1*gs((t-T.dix-0.1)*5);rot=-1.5+Math.sin(t*1.3)*1;}
 else if(shot==='B'){fx=lerp(480,620,P(t,T.T1m,T.T2a));fy=lerp(1000,900,P(t,T.T1m,T.T2a));z=1.0+0.14*gs((t-T.coffret-0.15)*3)+0.08*gs((t-T.ml)*5)+0.1*gs((t-T.france)*4);rot=2+Math.sin(t*1.1)*1.2;}
 else if(shot==='C'){fx=lerp(600,500,P(t,T.T2m,T.T3a));fy=820;z=1.3+0.14*gs((t-T.p979-0.15)*4)+0.1*gs((t-T.coupons)*5)-0.05*P(t,T.T2m,T.T3a);rot=-2+Math.sin(t*1.4)*1;}
 else {fx=540;fy=lerp(860,960,P(t,T.T3m,END));z=1.12-0.06*P(t,T.T3m,END)+0.1*gs((t-T.fonce)*5);rot=Math.sin(t*1.2)*1.2;}
 const shk=[0,T.radin,T.dix,T.T1m,T.T2m,T.p979,T.coupons,T.T3m,T.fonce].reduce((a,k)=>a+(t>=k?Math.max(0,1-(t-k)/0.3):0),0);
 const sx=Math.sin(t*97)*12*shk,sy=Math.cos(t*83)*9*shk;const drift=Math.sin(t*0.7)*22,dy2=Math.cos(t*0.5)*10;
 const cam=(k,zz)=>`translate(${sx+drift*k}px,${sy+dy2*k}px) translate(${fx}px,${fy}px) rotate(${rot*k}deg) scale(${zz}) translate(${-fx}px,${-fy}px)`;
 $('rBg').style.transform=cam(0.35,z*0.92);$('chars').style.transform=cam(1,z);$('rF').style.transform=cam(2.2,z*1.12);
 const ox=sx+drift,oy=sy+dy2;
 const scr=(x,y,dx,dy)=>{const px=540+(x-540)*SC+dx,py=1920+(y-1920)*SC+dy;const X=(px-fx)*z,Y=(py-fy)*z;const a=rot*Math.PI/180;return [X*Math.cos(a)-Y*Math.sin(a)+fx+ox,X*Math.sin(a)+Y*Math.cos(a)+fy+oy];};
 // living decor
 STS.forEach((s,i)=>s.setAttribute('opacity',0.4+0.6*Math.abs(Math.sin(t*1.7+i))));
 TBS.forEach((s,i)=>s.setAttribute('opacity',((t*3+i*0.37)%1)<0.7?1:0.35));
 LCS.forEach((s,i)=>s.setAttribute('opacity',((t*2+i*0.5)%2)<1.5?1:0.45));
 FBS.forEach((s,i)=>s.setAttribute('fill',((t*2+i)%3)<1?'#ff7ad0':((t*2+i)%3)<2?'#ffd060':'#6ad0ff'));
 WNS.forEach((s,i)=>{if(i%9===0)s.setAttribute('opacity',(Math.sin(t*0.8+i)>0.7)?0.15:0.85);});
 A('wheel','transform',`rotate(${t*9})`);A('tstar','opacity',0.75+0.25*Math.sin(t*6));
 A('garl','transform',`translate(${Math.sin(t*0.9)*10} ${Math.sin(t*1.3)*6})`);
 A('steamM','transform',`translate(${Math.sin(t*1.5)*10} ${-((t*40)%60)})`);
 PPS.forEach((p,i)=>{const dir=i%2?1:-1;const sp=40+i*14;const x=dir>0?((t*sp+i*360)%1700)-300:1400-((t*sp+i*360)%1700);const y=980+(i%3)*26;const bob=Math.abs(Math.sin(t*6+i))*6;p.setAttribute('transform',`translate(${x} ${y-bob}) scale(${dir} 1)`);});
 A('fcup','transform',`translate(${Math.sin(t*0.6)*40} ${Math.sin(t*0.9)*10})`);A('crois','transform',`translate(${Math.sin(t*0.5)*30} 0)`);
 // characters
 const gHop=hop(t);
 const po=drawChar('',t,GUY,!!W.find(w=>t>=w.s-0.02&&t<w.e+0.05),SC);
 const pv=poseAt(GUY,t+0.05);const walk=Math.min(1,Math.abs((pv.dx||0)-(po.dx||0))/4);const step=-Math.abs(Math.sin(t*14))*16*walk;
 const r=$('rig');r.setAttribute('transform',`translate(0 ${gHop+step}) rotate(${Math.sin(t*14)*2*walk+Math.sin(t*1.6)*1.2} 540 1900) `+r.getAttribute('transform'));
 $('charL').style.filter=`drop-shadow(18px -8px 26px rgba(255,200,120,.55)) drop-shadow(-10px 0 18px rgba(120,160,255,.35)) drop-shadow(0 30px 24px rgba(10,10,30,.45))`;
 A('flush','opacity',0);A('bags','opacity',0);A('mask','opacity',0);
 // props
 const [hx,hy]=handPos(GUY,t);
 let pR=1,rR=Math.sin(t*2)*6,bill=t<T.T1m;
 if(shot==='A'){rR=Math.sin(t*2)*6+(t>T.dix-0.1&&t<T.cadeau?Math.sin(t*16)*12:0);}
 if(shot==='B'){pR=back(P(t,T.T1m,T.T1m+0.3));rR=Math.sin(t*2)*5+(t>T.coffret-0.1&&t<T.coffret+0.5?Math.sin(t*20)*8:0)+(t>T.eau-0.05&&t<T.eau+0.5?Math.sin(t*26)*10:0);}
 if(shot==='C'){rR=Math.sin(t*3)*7+(Math.abs(t-T.p979-0.1)<0.3?Math.sin(t*30)*10:0)+(t>T.coupons-0.1&&t<T.coupons+0.5?Math.sin(t*18)*14:0);}
 if(shot==='D'){rR=Math.sin(t*2.6)*8;}
 {const pc=$('propR').children;pc[0].setAttribute('opacity',bill?0:1);pc[1].setAttribute('opacity',bill?1:0);}
 A('propR','transform',`translate(${hx} ${hy}) rotate(${rR}) scale(${pR*(bill?0.6:0.8)}) translate(0 -20)`);
 CV.clearRect(0,0,1080,1920);STC.clearRect(0,0,1080,1920);
 // snow
 DC.clearRect(0,0,1080,1920);DC.fillStyle='#ffffff';for(const d of SNOW){const y=(d.y+t*d.v*90)%1980-30;const x=(d.x+Math.sin(t*0.9+d.p)*40);DC.globalAlpha=0.5+0.4*Math.sin(d.p+t);DC.beginPath();DC.arc(x,y,d.s,0,6.3);DC.fill();}DC.globalAlpha=1;
 // hook: flies coming out of the 10 € bill
 if(t>T.dix-0.1&&t<T.T1a){const k=P(t,T.dix-0.1,T.dix+0.2)*(1-P(t,T.T1a-0.3,T.T1a));const [a,b]=scr(hx,hy-160,po.dx||0,gHop);
  CV.globalAlpha=k;CV.font='54px "Noto Color Emoji"';for(let i=0;i<3;i++){const an=t*4+i*2.1;CV.fillText('🪰',a+Math.cos(an)*110-27,b-40+Math.sin(an*1.3)*50);}
  CV.font='70px "Noto Color Emoji"';CV.fillText('💸',a+120,b-160-((t*120)%80));CV.globalAlpha=1;}
 // perfume mist
 if(shot==='B'&&t>T.eau-0.1&&t<T.lait+0.4){const [a,b]=scr(hx,hy-250,po.dx||0,gHop);const p=P(t,T.eau-0.1,T.eau+1.3);
  for(let i=0;i<80;i++){const ang=-2.4+((i*0.618)%1)*1.2;const d=(40+((i*37)%100)*4)*eo(Math.min(1,p*2));const x=a+Math.cos(ang)*d,y=b+Math.sin(ang)*d+p*60;
   CV.globalAlpha=(1-p)*(0.5+0.5*Math.sin(i+t*10));CV.fillStyle=i%3?'rgba(255,210,230,.9)':'#ff9ac8';CV.beginPath();CV.arc(x,y,3+(i%4)*3,0,6.3);CV.fill();}CV.globalAlpha=1;
  if(t>T.ml-0.1){const q=P(t,T.ml-0.1,T.ml+1);CV.font='66px "Noto Color Emoji"';for(let i=0;i<4;i++){CV.globalAlpha=1-q;CV.fillText(['🌸','💕','✨','🌸'][i],a-180+i*95,b-q*220-(i%2)*40);}CV.globalAlpha=1;}}
 // hearts on "fabriqué en France"
 for(let i=0;i<8;i++){const h=$('hrt'+i);const st=T.fab+i*0.08;const p=P(t,st,st+1.1);const on=(t>st&&t<T.T2a);const [a,b]=scr(hx,hy-200,po.dx||0,gHop);
  S(h,{x:a-120+Math.sin(i*2.1)*200+Math.sin(t*3+i)*20,y:b-p*420-i*16,s:on?0.6+0.4*Math.sin(p*3):0,o:on?1-p:0});}
 SPK.length=0;{const [a,b]=scr(hx,hy-150,po.dx||0,gHop);SPK.push({t:T.T1m+0.05,x:a,y:b});SPK.push({t:T.coffret,x:a,y:b});SPK.push({t:T.france,x:a,y:b});SPK.push({t:T.p979+0.1,x:a,y:b});}
 sparkles(t);
 // ===== TRANSITIONS =====
 SW.clearRect(0,0,540,960);MI.clearRect(0,0,540,960);
 // T1 gift-wrap wipe
 if(t>=T.T1a&&t<T.T1b){const p=P(t,T.T1a,T.T1b);const x0=lerp(-200,1950,eio(p));
  MI.save();MI.translate(270,480);MI.rotate(-0.35);MI.translate(-270,-480);
  MI.fillStyle='#c8102e';MI.fillRect(x0-1350,-500,1350,1960);
  MI.fillStyle='rgba(255,255,255,.9)';for(let yy=-480;yy<1460;yy+=70)for(let xx=-1400;xx<2000;xx+=70){const X=xx+((yy/70)%2)*35;if(X>x0-1350&&X<x0-10){MI.beginPath();MI.arc(X,yy,9,0,6.3);MI.fill();}}
  MI.fillStyle='#1e7a3a';for(let yy=-480;yy<1460;yy+=140){MI.fillRect(x0-1350,yy+30,1340,10);}
  MI.fillStyle='#ffd060';MI.fillRect(x0-700,-500,60,1960);MI.fillRect(x0-1350,450,1350,60);
  MI.fillStyle='rgba(0,0,0,.35)';MI.fillRect(x0-14,-500,14,1960);MI.fillStyle='#ffe6ea';MI.beginPath();MI.moveTo(x0,-500);MI.quadraticCurveTo(x0+60,480,x0,1460);MI.lineTo(x0-8,1460);MI.lineTo(x0-8,-500);MI.fill();
  MI.restore();
  if(Math.abs(t-T.T1m)<0.2){const k=1-Math.abs(t-T.T1m)/0.2;MI.save();MI.translate(270,480);MI.scale(k,k);MI.fillStyle='#ffd060';MI.strokeStyle='#a07010';MI.lineWidth=6;
   for(const s of [-1,1]){MI.beginPath();MI.ellipse(s*70,0,80,44,s*0.4,0,6.3);MI.fill();MI.stroke();}MI.beginPath();MI.arc(0,0,30,0,6.3);MI.fill();MI.stroke();MI.restore();}}
 // T2 snowball hit
 if(t>=T.T2a&&t<T.T2b){if(t<T.T2m){const p=eo(P(t,T.T2a,T.T2m));const x=lerp(-40,270,p),y=lerp(900,480,p)-Math.sin(p*Math.PI)*200,rad=lerp(20,700,Math.pow(p,2.2));
   const gr=MI.createRadialGradient(x-rad*0.3,y-rad*0.3,rad*0.1,x,y,rad);gr.addColorStop(0,'#ffffff');gr.addColorStop(0.7,'#e6efff');gr.addColorStop(1,'#a8bce0');MI.fillStyle=gr;MI.beginPath();MI.arc(x,y,rad,0,6.3);MI.fill();
   MI.fillStyle='rgba(255,255,255,.8)';for(let i=0;i<10;i++){MI.beginPath();MI.arc(x-(i*30+30)*(1+p),y+(i%3)*20*(1+p),6+i,0,6.3);MI.fill();}}
  else {const p=P(t,T.T2m,T.T2b);MI.globalAlpha=1-eio(p);MI.fillStyle='#f4f8ff';MI.beginPath();
   for(let k=0;k<=40;k++){const a=k/40*6.283;const rr2=(900-p*700)*(0.75+0.25*Math.sin(a*7+1));MI.lineTo(270+Math.cos(a)*rr2,480+Math.sin(a)*rr2);}MI.fill();
   MI.globalAlpha=1-p;for(const c of CHUNK){const d=c.v*p;MI.fillStyle='#ffffff';MI.beginPath();MI.arc(270+Math.cos(c.a)*d*0.5,480+Math.sin(c.a)*d*0.5+p*p*200,c.s*(1-p*0.5),0,6.3);MI.fill();}MI.globalAlpha=1;}}
 // T3 light garland sweep + golden flash
 if(t>=T.T3a&&t<T.T3b){const p=P(t,T.T3a,T.T3b);const y0=lerp(-250,1250,eio(p));
  SW.save();SW.globalCompositeOperation='lighter';
  for(let row=0;row<3;row++){const yy=y0-row*260;for(let i=0;i<=12;i++){const x=-20+i*48;const y=yy+90*Math.sin(Math.PI*i/12);const col=['#ffd060','#ff4a4a','#6ad0ff','#9aff8a'][(i+row)%4];
    const g2=SW.createRadialGradient(x,y,0,x,y,90);g2.addColorStop(0,col);g2.addColorStop(0.25,col+'aa');g2.addColorStop(1,col+'00');SW.fillStyle=g2;SW.fillRect(x-90,y-90,180,180);}
   SW.strokeStyle='rgba(30,30,30,.8)';SW.lineWidth=4;SW.globalCompositeOperation='source-over';SW.beginPath();for(let i=0;i<=24;i++){const x=-20+i*24;SW.lineTo(x,yy+90*Math.sin(Math.PI*i/24)-14);}SW.stroke();SW.globalCompositeOperation='lighter';}
  SW.restore();}
 // ===== overlays =====
 place($('h0'),540,200,first?{s:1,o:1}:popIO(t,0,T.T1a-0.05),-3);
 const c0=popIO(t,T.dix-0.05,T.T1a-0.05,0.28);S($('c0'),{x:60,y:330+Math.sin(t*3)*6,s:c0.s*0.85,o:c0.o,r:-3});
 const tz=popIO(t,T.coffret-0.05,T.T2a,0.3);S($('tz'),{x:780,y:250+Math.sin(t*3)*8,s:tz.s*0.78,o:tz.o,r:6+Math.sin(t*2.4)*4});
 const chip=(id,a,b,x,y,r,sc=0.78)=>{const p=popIO(t,a,b,0.28);S($(id),{x,y:y+Math.sin(t*3+x+y)*6,s:p.s*sc,o:p.o,r});};
 chip('k0',T.eau-0.06,T.T2a-0.05,30,260,-3);chip('k1',T.lait-0.06,T.T2a-0.05,30,345,3);chip('k2',T.fab-0.06,T.T2a-0.05,30,430,-2);
 {const pa=popIO(t,T.au-0.05,T.T3a,0.28);S($('p33'),{x:80,y:420+Math.sin(t*3)*5,s:pa.s*0.62,o:pa.o,r:-4});}
 {const p=P(t,T.p979-0.08,T.p979+0.22);const fall=t<T.p979-0.08?0:(1-back(p));const po2=t>T.T3a?eo(P(t,T.T3a,T.T3a+0.15)):0;const on=t<T.p979-0.08?0:1;
  S($('p27'),{x:80,y:250-fall*500+Math.sin(t*3)*6,s:on*(1-po2)*(1+0.1*gs((t-T.p979-0.25)*8)),o:on*(1-po2),r:-3});}
 chip('k5',T.et-0.05,T.T3a,40,510,2,0.74);
 chip('k6',T.livraison-0.05,null,60,300,-3,0.85);
 place($('link'),540,420,popIO(t,T.lien-0.05,null),-2);
 const bbr=popIO(t,T.lien-0.15,null,0.3);S($('bar'),{y:1560+(1-bbr.o)*120,s:bbr.s,o:bbr.o});
 const tapT=Math.max(0,t-(T.lien+0.3));const tph=(tapT%0.8)/0.8;const fin=popIO(t,T.lien+0.2,null);
 S($('finger'),{x:90,y:1665+(tph<0.3?60-60*(tph/0.3):(tph<0.45?0:60*((tph-0.45)/0.55))),s:fin.s,o:fin.o});
 const rpp=((tapT+0.56)%0.8)/0.8;$('ripple').style.opacity=t>T.lien+0.5?(1-rpp):0;$('ripple').style.transform=`scale(${0.6+rpp*1.2})`;
 const fla=Math.max(0.9*(1-P(t,0,0.25))*(t>0.03?1:0),0.55*gs((t-T.T3m)*9),0.9*P(t,END-0.3,END));
 $('flash').style.opacity=fla;$('flash').style.background=Math.abs(t-T.T3m)<0.4?'#fff0b0':'#ffffff';
 $('grade').style.background=`radial-gradient(circle at 50% 40%, rgba(255,200,130,${shot==='C'?.22:.16}) 0%, rgba(0,0,0,0) 50%, rgba(10,14,50,${shot==='B'?.38:.32}) 100%)`;
 GC.putImageData(GI[Math.floor(t*30)%4],0,0);
 const g=G.find(g=>t>=g.s&&t<g.e);const sb=$('subs');
 if(!g||first){sb.innerHTML='';}else{let ai=-1;g.forEach((w,i)=>{if(t>=w.s)ai=i;});
  sb.innerHTML='<div class="in">'+g.map((w,i)=>`<span class="${i===ai?'on':''}">${w.w}</span>`).join('')+'</div>';
  const fit=Math.min(1,1000/sb.firstChild.offsetWidth);const sy2=1+0.08*(1-eo(P(t,g.s,g.s+0.12)));
  sb.style.transform=`translateY(1380px) scale(${sy2*fit})`;}
 $('spk').style.opacity=0;
}
window.render=render;window.init=init;
