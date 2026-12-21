const GC=$('grain').getContext('2d');const GI=[];for(let k=0;k<4;k++){const im=GC.createImageData(540,960);let s=1234+k*777;for(let i=0;i<im.data.length;i+=4){s=(s*16807)%2147483647;const v=(s/2147483647)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255;}GI.push(im);}
const CV=$('cv').getContext('2d');const STC=$('steamc').getContext('2d');const SW=$('swirl').getContext('2d');const DC=$('dust').getContext('2d');const MI=$('mist').getContext('2d');
function sparkles(t){for(const s of SPK){const dt=t-s.t;if(dt<0||dt>0.9)continue;for(let k=0;k<8;k++){const a=k*0.785+s.t;const r=20+dt*160;const x=s.x+Math.cos(a)*r,y=s.y+Math.sin(a)*r;const sz=(1-dt/0.9)*22;
 CV.save();CV.translate(x,y);CV.rotate(dt*4);CV.fillStyle=k%2?'#fff6b0':'#ffffff';CV.beginPath();for(let j=0;j<8;j++){const q=j%2?sz*0.3:sz;CV.lineTo(Math.cos(j*0.785)*q,Math.sin(j*0.785)*q);}CV.fill();CV.restore();}}}
const SNOW=Array.from({length:110},(_,i)=>({x:rr()*1200-60,y:rr()*1920,s:1.5+rr()*4.5,v:0.6+rr()*1.4,p:rr()*6}));
const CHUNK=[];
const DUST=Array.from({length:50},(_,i)=>({x:rr()*900,y:rr()*1500+200,s:1+rr()*3,v:0.2+rr()*0.5,p:rr()*6}));
const ICONS=['🧤','📎','👝'];
function init(words){
 W=words.map(([w,s,e,brk,sp])=>({w,s:s+OFF,e:e+OFF,brk:!!brk,sp}));
 window.G=[];let cur=[];
 W.forEach((w,i)=>{cur.push(w);const len=cur.map(x=>x.w).join(' ').length;const next=W[i+1];
   const nextLen=next?len+1+next.w.length:99;if(w.brk||cur.length>=3||nextLen>17){G.push(cur);cur=[];}});
 if(cur.length)G.push(cur);
 G.forEach((g,i)=>{g.s=g[0].s;g.sp=0;const last=g[g.length-1];g.e=i+1<G.length?Math.min(G[i+1][0].s,last.e+0.4):last.e+0.8;if(i+1<G.length&&G[i+1][0].s-g.e<0.25)g.e=G[i+1][0].s;});
 const f=(w,n=0)=>{const m=W.filter(x=>x.w===w);if(!m[n])throw new Error('mot '+w);return m[n].s;};
 window.T={merde:f('merde,'),copine:f('copine'),cheveux:f('cheveux'),petard:f('pétard'),matins:f('matins…'),toi:f('toi'),engueuler:f('engueuler ?'),ca:f('Ça'),brosse:f('Brosse'),landot:f('Landot,'),boutique:f('boutique'),passes:f('passes'),brosse2:f('brosse'),lisse:f('lisse'),
  ecran:f('Écran'),chaleur:f('chaleur,'),gant:f('gant,'),pinces:f('pinces'),pochette:f('pochette'),plus:f('plus'),et:f('Et'),coupons:f('coupons,'),toucher:f('toucher'),p36:f('36'),balles:f('balles'),p43:f('43 !'),livraison:f('Livraison'),fonce:f('Fonce,'),lien:f('lien'),last:W[W.length-1].e};
 END=window.END=+Math.min(30,T.last+0.6).toFixed(2);
 T.T1a=T.ca-0.34;T.T1m=T.ca-0.04;T.T1b=T.ca+0.34;
 T.T2a=T.et-0.36;T.T2m=T.et-0.06;T.T2b=T.et+0.3;
 T.T3a=T.livraison-0.34;T.T3m=T.livraison-0.06;T.T3b=T.livraison+0.3;
 const L0=[-8,12,0,'open'],HIPS=[38,-85,0,'fist'],UP=[20,-150,-30,'fist'],SHR=[40,-120,10,'open'],HOLD=[60,-100,0,'fist'],PT=[85,-20,0,'point'],PTU=[25,-120,0,'point'],OPEN=[60,-135,0,'open'],PUMPF=[100,-80,0,'fist'],HAIR=[160,65,0,'fist'],HAIR2=[166,55,-10,'fist'],SHOW=[110,-70,-10,'fist'],FACE=[150,-110,0,'open'],CATCH=[150,-40,0,'open'];
 GUY=[{t:0,dx:0,tilt:-3,lx:0,r:HOLD,l:PT,ex:'angry'},
  {t:T.merde,dx:0,tilt:2,lx:0,r:SHOW,l:PT,ex:'smug'},
  {t:T.cheveux,dx:0,tilt:-2,lx:14,r:HOLD,l:FACE,ex:'cringe'},
  {t:T.petard,dx:0,tilt:3,lx:18,r:UP,l:SHR,ex:'panic'},
  {t:T.matins,dx:0,tilt:-2,lx:0,r:HOLD,l:HIPS,ex:'awk'},
  {t:T.toi,dx:0,tilt:-3,lx:-10,r:SHR,l:SHR,ex:'cringe'},
  {t:T.engueuler,dx:0,tilt:2,lx:0,r:HOLD,l:PT,ex:'smug'},
  {t:T.ca-0.05,dx:0,tilt:2,lx:0,r:UP,l:OPEN,ex:'wow'},
  {t:T.brosse,dx:0,tilt:-2,lx:16,r:SHOW,l:PTU,ex:'proud'},
  {t:T.boutique,dx:0,tilt:1,lx:0,r:HOLD,l:PUMPF,ex:'happy'},
  {t:T.passes,dx:0,tilt:-1,lx:0,r:HAIR,l:HIPS,ex:'smug'},
  {t:T.lisse,dx:0,tilt:2,lx:0,r:HAIR2,l:OPEN,ex:'love'},
  {t:T.ecran,dx:0,tilt:-2,lx:16,r:SHOW,l:PTU,ex:'wow'},
  {t:T.gant,dx:0,tilt:1,lx:-12,r:HOLD,l:OPEN,ex:'happy'},
  {t:T.pochette,dx:0,tilt:-2,lx:0,r:HOLD,l:PUMPF,ex:'proud'},
  {t:T.et,dx:0,tilt:2,lx:0,r:HOLD,l:PTU,ex:'wink'},
  {t:T.coupons+0.1,dx:0,tilt:-2,lx:0,r:HOLD,l:OPEN,ex:'wow'},
  {t:T.p36,dx:0,tilt:2,lx:0,r:HOLD,l:PUMPF,ex:'happy'},
  {t:T.p43,dx:0,tilt:-3,lx:0,r:HOLD,l:HIPS,ex:'smug'},
  {t:T.livraison,dx:0,tilt:-2,lx:0,r:HOLD,l:OPEN,ex:'happy'},
  {t:T.fonce,dx:0,tilt:2,lx:0,r:HOLD,l:PT,ex:'wow'},
  {t:T.lien,dx:0,tilt:-1,lx:0,r:HOLD,l:[10,-40,0,'point'],ex:'smile'},
  {t:T.last+0.1,dx:0,tilt:2,lx:0,r:HOLD,l:HIPS,ex:'wink'}];
 GIRL=[{t:0,r:L0,l:L0,ex:'smile'}];
 window.HOPS=[];
 window.CAMK=[{t:0,fx:540,fy:760,z:1.22,r:-1.5},{t:T.T1m,fx:540,fy:960,z:1.02,r:2},{t:T.T2m,fx:540,fy:820,z:1.28,r:-2},{t:T.T3m,fx:540,fy:900,z:1.1,r:0}];
 window.SPK=[];
 const c=window.SFX=[];const cue=(t,name,gain)=>c.push({t:+Math.max(0,t).toFixed(3),name,gain});
 cue(0,'impact',-7);cue(T.petard-0.05,'zap',-9);cue(T.T1a,'whoosh',-5);cue(T.brosse-0.05,'sparkle',-9);cue(T.passes,'dryer',-10);
 cue(T.gant-0.05,'pop',-9);cue(T.T2a,'magicwhoosh',-6);cue(T.pinces-0.05,'pop',-9);cue(T.pochette-0.05,'pophi',-9);cue(T.p36-0.05,'chaching',-7);cue(T.T3a,'box',-6);cue(T.lien-0.05,'pop',-9);
 return END;
}
function handPos(L,t){const po=poseAt(L,t);const wob=Math.sin(t*2.1)*1;const [a1,a2,a3]=po.r;const d1=dirR(a1+wob*0.5),d2=dirR(a1+wob*0.5+a2),d3=dirR(a1+wob*0.5+a2+a3+wob);
 return [410+(240*d1[0]+210*d2[0]+36*d3[0]),830+(240*d1[1]+210*d2[1]+36*d3[1]),po];}
function hop(t){let d=0;for(const [h,w,a] of HOPS){const p=(t-h)/0.32;if(p>0&&p<1)d-=a*Math.sin(Math.PI*p);}return d;}
function camAt(t){let i=0;while(i+1<CAMK.length&&t>=CAMK[i+1].t)i++;const c=CAMK[i],p=CAMK[Math.max(0,i-1)];const e=i?eio(P(t,c.t-0.05,c.t+0.3)):1;const o={};for(const k of ['fx','fy','z','r'])o[k]=lerp(p[k],c[k],e);return o;}
function sqAt(t){let s=0,air=0;for(const [h,w,a] of HOPS){const d=(t-h)/0.32;if(d>-0.45&&d<0)s-=0.09*Math.sin(Math.PI*(d+0.45)/0.45);else if(d>=0&&d<1){s+=0.07*Math.sin(Math.PI*d);air=Math.max(air,Math.sin(Math.PI*d));}else if(d>=1&&d<1.35)s-=0.1*Math.sin(Math.PI*(d-1)/0.35);}return [s,air];}
const LG=null;
function legs(t,po,walk,crouch,air){const sp=(po.sp==null?1:po.sp);let h='';
 h+=`<ellipse cx="540" cy="${1990+crouch*0}" rx="${260*(1-air*0.4)}" ry="26" fill="#000" opacity="${0.28*(1-air*0.5)}"/>`;
 for(const s of [-1,1]){const hx=540+s*68,hy=1425;const ph=t*9+(s>0?Math.PI:0);const lift=walk*Math.max(0,Math.sin(ph))+air*0.7;
  const ax=hx+s*(18*sp+crouch*40)+walk*Math.cos(ph)*10,ay=1955-lift*120-crouch*95;const mx=(hx+ax)/2,my=(hy+ay)/2;const d=Math.hypot(ax-hx,ay-hy);const bend=Math.sqrt(Math.max(0,265*265-(d/2)*(d/2)));
  const kx=mx+s*bend*0.75,ky=my-bend*0.15;
  const quad=(x1,y1,w1,x2,y2,w2)=>{const a=Math.atan2(y2-y1,x2-x1)+Math.PI/2;const c=Math.cos(a),n=Math.sin(a);return `M${x1-c*w1} ${y1-n*w1} L${x1+c*w1} ${y1+n*w1} L${x2+c*w2} ${y2+n*w2} L${x2-c*w2} ${y2-n*w2}Z`;};
  h+=`<path d="${quad(hx,hy,68,kx,ky,58)}" fill="url(#jean)" stroke="#1a2a44" stroke-width="5"/><path d="${quad(kx,ky,56,ax,ay,48)}" fill="url(#jean)" stroke="#1a2a44" stroke-width="5"/><circle cx="${kx}" cy="${ky}" r="54" fill="url(#jean)"/><path d="M${kx-30} ${ky} q30 12 60 0" stroke="#2a4470" stroke-width="4" fill="none"/>`;
  const fr=s*lift*18;h+=`<g transform="translate(${ax} ${ay}) rotate(${fr})"><path d="M-58 -6 Q-66 40 -20 44 L${s*70} 44 Q${s*84} 10 ${s*56} -10Z" fill="#fafafa" stroke="#2a1a14" stroke-width="5"/><path d="M-62 34 L${s*78} 34" stroke="#d04050" stroke-width="7"/><path d="M-20 4 h30 M-14 16 h30" stroke="#888" stroke-width="3"/></g>`;}
 LG.innerHTML=h;}
function render(t){
 const first=t<0.03;
 const shot=t<T.T1m?'A':(t<T.T2m?'B':(t<T.T3m?'C':'D'));
 const SC=0.9,LIFT=0;
 const po0=poseAt(GUY,t);const pv=poseAt(GUY,t+0.06);const vel=((pv.dx||0)-(po0.dx||0));const walk=Math.min(1,Math.abs(vel)/3);
 const [sq,air]=sqAt(t);const gHop=hop(t)*1.4;const crouch=0;
 const cm=camAt(t);let fx=cm.fx,fy=cm.fy,z=cm.z,rot=cm.r+Math.sin(t*1.3)*0.8;
 z+=0.12*gs((t-T.merde-0.1)*5)+0.1*gs((t-T.petard)*5)+0.12*gs((t-T.brosse-0.15)*3)+0.1*gs((t-T.lisse)*4)+0.12*gs((t-T.p36-0.1)*5)+0.08*gs((t-T.fonce)*5);fy+=lerp(0,-60,P(t,T.T1m,T.T2a))*(t>T.T1m&&t<T.T2m?1:0);
 const shk=[0,T.merde,T.petard,T.T1m,T.ca+0.3,T.T2m,T.p36+0.3,T.T3m,T.fonce+0.3].reduce((a,k)=>a+(t>=k?Math.max(0,1-(t-k)/0.3):0),0);
 const sx=Math.sin(t*97)*12*shk,sy=Math.cos(t*83)*9*shk;const drift=Math.sin(t*0.7)*18,dy2=Math.cos(t*0.5)*8;
 const cam=(k,zz)=>`translate(${sx+drift*k}px,${sy+dy2*k}px) translate(${fx}px,${fy}px) rotate(${rot*k}deg) scale(${zz}) translate(${-fx}px,${-fy}px)`;
 $('rBg').style.transform=cam(0.4,z*0.9+0.08);$('chars').style.transform=cam(1,z);$('rF').style.transform=cam(2.2,z*1.12);
 const ox=sx+drift,oy=sy+dy2;
 const DY=gHop+crouch*95*SC-LIFT;
 const scr=(x,y)=>{const px=540+(x-540)*SC+(po0.dx||0),py=1920+(y-1920)*SC+DY;const X=(px-fx)*z,Y=(py-fy)*z;const a=rot*Math.PI/180;return [X*Math.cos(a)-Y*Math.sin(a)+fx+ox,X*Math.sin(a)+Y*Math.cos(a)+fy+oy];};
 // living decor
 A('clockS','transform',`rotate(${Math.floor(t)*6})`);
 const sw=[T.merde,T.ca,T.p36].reduce((a,k)=>a+(t>k?Math.exp(-(t-k)*1.5)*Math.sin((t-k)*7)*10:0),0);A('pend','transform',`rotate(${sw+Math.sin(t*1.1)*2} 540 -40)`);
 const tp=t>T.ca?Math.max(0,Math.sin(Math.PI*Math.min(1,(t-T.ca)/0.6)))*120:0;A('toast','transform',`translate(0 ${-tp}) rotate(${tp*0.2})`);
 const cj=t>T.merde?Math.max(0,Math.sin(Math.PI*Math.min(1,(t-T.merde)/0.45)))*70:0;A('catB','transform',`translate(0 ${-cj})`);A('catTail','transform',`rotate(${Math.sin(t*3)*14} 60 -30)`);
 A('catEyes','transform',`translate(${lerp(-6,6,cl(((po0.dx||0)+80)/160))} 0) translate(-20 -146) scale(1 ${((t%3.7)>3.55)?0.1:(cj>5?1.4:1)}) translate(20 146)`);
 A('steamM','transform',`translate(${Math.sin(t*1.5)*8} ${-((t*36)%50)})`);A('mled','opacity',(t%1.2)<0.6?1:0.3);A('beams','opacity',0.65+0.2*Math.sin(t*0.9));
 A('fcup','transform',`translate(${Math.sin(t*0.6)*40} ${Math.sin(t*0.9)*10})`);A('crois','transform',`translate(${Math.sin(t*0.5)*30} 0)`);
 // character
 const talk=!!W.find(w=>t>=w.s-0.02&&t<w.e+0.05);
 const po=drawChar('',t,GUY,talk,SC);
 const sxs=1,sys=1;
 const r=$('rig');r.setAttribute('transform',`translate(${po.dx||0} ${DY}) translate(540 1920) scale(${SC}) translate(-540 -1920) translate(540 1990) rotate(0) scale(${sxs} ${sys}) translate(-540 -1990)`);
 A('torso','transform',`translate(540 1430) rotate(0) scale(1 ${1+Math.sin(t*2.4)*0.012}) translate(-540 -1430)`);
 A('bhair','transform',`rotate(${Math.sin(t*1.7)*1} 540 400)`);
 const brow=[T.merde,T.petard,T.ca,T.lisse,T.p36,T.fonce].reduce((a,k)=>a+gs((t-k-0.05)*7),0);
 ['bL','bR'].forEach(id=>{const e=$(id);e.setAttribute('transform',`translate(0 ${-16*brow}) `+(e.getAttribute('transform')||''));});
 $('charL').style.filter=`drop-shadow(-16px -10px 24px rgba(255,236,190,.6)) drop-shadow(0 26px 22px rgba(60,40,20,.3))`;
 A('flush','opacity',0);A('bags','opacity',0);A('mask','opacity',0);
 // props
 const [hx,hy]=handPos(GUY,t);
 let pR=1,rR=Math.sin(t*2)*6,comb=t<T.T1m,thr=0,spin=0;
 if(shot==='A'){rR=Math.sin(t*2)*6+(t>T.petard-0.1&&t<T.matins?Math.sin(t*18)*14:0);}
 if(shot==='B'){pR=back(P(t,T.T1m,T.T1m+0.3));spin=eio(P(t,T.brosse-0.1,T.brosse+0.4))*360;
  const br=t>T.passes-0.1&&t<T.ecran-0.1;rR=br?45+Math.sin(t*14)*16:Math.sin(t*2)*5+(t>T.ecran-0.1&&t<T.gant?-30:0);}
 if(shot==='C'){const p=P(t,T.coupons,T.p36-0.05);thr=0;spin=eio(P(t,T.p36-0.15,T.p36+0.3))*360;rR=Math.sin(t*3)*6;}
 if(shot==='D'){rR=Math.sin(t*2.6)*8;}
 {const pc=$('propR').children;pc[0].setAttribute('opacity',comb?0:1);pc[1].setAttribute('opacity',comb?1:0);}
 A('propR','transform',`translate(${hx} ${hy-thr}) rotate(${rR+spin}) scale(${pR*(comb?0.9:1.05)}) translate(0 -10)`);
 // hair gets smoother while brushing
 const smooth=eio(P(t,T.passes-0.05,T.lisse+0.25));A('hsRect','height',smooth*340);A('curls','opacity',1-smooth);A('hair','opacity',smooth>0.98?0:1);
 {const gp=P(t,T.lisse,T.lisse+0.6);A('glint','opacity',gp>0&&gp<1?0.6*Math.sin(Math.PI*gp):0);A('glint','transform',`translate(${gp*140} 0)`);}
 // eyes follow the brush
 if(shot==='B'||shot==='C'){const lx=cl((hx-540)*0.05,-14,14),ly=cl((hy-thr-560)*0.02,-8,8);['irL','puL','irR','puR'].forEach(id=>A(id,'transform',`translate(${lx} ${ly})`));}
 CV.clearRect(0,0,1080,1920);STC.clearRect(0,0,1080,1920);
 // dust in the sun beams
 DC.clearRect(0,0,1080,1920);DC.fillStyle='#fff6d0';for(const d of DUST){const y=(d.y-t*d.v*30+1920)%1920;const x=(d.x+Math.sin(t*0.5+d.p)*30+t*8)%1080;DC.globalAlpha=0.3+0.4*Math.sin(d.p+t*2);DC.beginPath();DC.arc(x,y,d.s,0,6.3);DC.fill();}DC.globalAlpha=1;
 // hook gags: thought bubble with the girlfriend's frizzy hair, then the angry face aimed at him
 if(t>T.copine-0.1&&t<T.T1a){const k=popIO(t,T.copine-0.1,T.T1a-0.1,0.3);const [hx0,hy0]=scr(540,420);const a=Math.min(880,hx0+300),b=Math.max(560,hy0-120);
  CV.save();CV.translate(a,b);CV.scale(k.s,k.s);CV.globalAlpha=k.o;
  CV.fillStyle='#fff';CV.strokeStyle='#2a1a14';CV.lineWidth=6;for(const [x,y,r] of [[-150,120,16],[-110,90,24]]){CV.beginPath();CV.arc(x,y,r,0,6.3);CV.fill();CV.stroke();}
  CV.beginPath();CV.arc(0,0,130,0,6.3);CV.fill();CV.stroke();
  const angry=t>T.toi-0.05;
  if(!angry){CV.strokeStyle='#6a3a1a';CV.lineWidth=6;CV.lineCap='round';for(let i=0;i<20;i++){const an=-Math.PI*1.05+i/19*Math.PI*1.1;const r0=58,r1=96+((i*37)%20)+Math.sin(t*22+i)*8;CV.beginPath();for(let s2=0;s2<=4;s2++){const rr3=lerp(r0,r1,s2/4);CV.lineTo(Math.cos(an)*rr3+(s2%2?7:-7),Math.sin(an)*rr3-10);}CV.stroke();}
   CV.font='120px "Noto Color Emoji"';CV.textAlign='center';CV.fillText('👩‍🦱',0,40);CV.font='54px "Noto Color Emoji"';CV.fillText('⚡',95,-70+Math.sin(t*14)*6);}
  else {CV.font='120px "Noto Color Emoji"';CV.textAlign='center';CV.fillText('🤬',Math.sin(t*40)*5,40);CV.font='60px "Noto Color Emoji"';CV.fillText('💢',90,-60);}
  CV.restore();}
 // brushing: steam + sparkles on hair
 if(t>T.passes&&t<T.ecran){const [a,b]=scr(540,360);for(let i=0;i<10;i++){const ph=((t*1.6+i/10)%1);CV.globalAlpha=(1-ph)*0.6;CV.fillStyle='#fff';CV.beginPath();CV.arc(a-120+i*26+Math.sin(t*4+i)*10,b-ph*160,10+ph*22,0,6.3);CV.fill();}CV.globalAlpha=1;}
 // temperature display gag
 if(t>T.ecran-0.05&&t<T.gant){const k=popIO(t,T.ecran-0.05,T.gant-0.1,0.25);const [a,b]=scr(hx+60,hy-260);CV.save();CV.translate(a+120,b);CV.scale(k.s,k.s);CV.globalAlpha=k.o;
  CV.fillStyle='#1a1a22';CV.beginPath();CV.roundRect(-90,-50,180,100,20);CV.fill();CV.fillStyle='#ff7ab0';CV.font='bold 60px Anton';CV.textAlign='center';CV.fillText(Math.round(lerp(140,200,P(t,T.ecran,T.chaleur+0.4)))+'°',0,22);CV.restore();}
 // accessories (real product photos) fly out of his hand to their spot
 {const [a,bb]=scr(700,1150);const SL=[[870,800,-8],[870,1060,10],[1010,930,-4]];
  [T.gant,T.pinces,T.pochette].forEach((t0,k)=>{const e=$('acc'+k);const p=P(t,t0-0.08,t0+0.32);const out=P(t,T.T2m-0.1,T.T2m+0.05);
   if(p<=0||out>=1){e.style.opacity=0;return;}const q=back2(p);const w=e.offsetWidth,h=e.offsetHeight;
   const x=lerp(a,SL[k][0],eo(p))-w/2,y=lerp(bb,SL[k][1],eo(p))-Math.sin(Math.PI*p)*60-h/2+Math.sin(t*2.5+k)*8;
   S(e,{x,y,s:Math.max(0.2,q)*(1-out),o:cl(p*4)*(1-out),r:SL[k][2]+Math.sin(t*2+k)*5+(1-p)*90});});}
 // motion trail on throw
 if(false){const [a,b]=scr(hx,hy-thr*1);CV.strokeStyle='rgba(255,140,200,.6)';CV.lineWidth=18;CV.lineCap='round';CV.beginPath();CV.moveTo(a,b);const [a2,b2]=scr(hx,hy-Math.sin(Math.PI*P(t-0.08,T.coupons,T.p36-0.05))*420);CV.lineTo(a2,b2);CV.stroke();}
 SPK.length=0;{const [a,b]=scr(hx,hy-150);SPK.push({t:T.T1m+0.05,x:a,y:b});SPK.push({t:T.brosse,x:a,y:b});SPK.push({t:T.lisse,x:a,y:b-150});SPK.push({t:T.p36,x:a,y:b});}
 sparkles(t);
 for(let i=0;i<8;i++){const h=$('hrt'+i);const st=T.lisse+i*0.08;const p=P(t,st,st+1.1);const on=(t>st&&t<T.ecran+0.4);const [a,b]=scr(540,420);S(h,{x:a-120+Math.sin(i*2.1)*200,y:b-p*380-i*14,s:on?0.6+0.4*Math.sin(p*3):0,o:on?1-p:0});}
 // ===== TRANSITIONS =====
 SW.clearRect(0,0,540,960);MI.clearRect(0,0,540,960);
 // T1 giant toast flies through
 if(t>=T.T1a&&t<T.T1b){const p=P(t,T.T1a,T.T1b);const y=lerp(1300,-1300,eio(p));MI.save();MI.translate(270,y+480);MI.rotate((p-0.5)*0.5);
  MI.fillStyle='#a8641e';MI.beginPath();MI.roundRect(-380,-520,760,1040,180);MI.fill();MI.fillStyle='#f0c070';MI.beginPath();MI.roundRect(-340,-480,680,960,150);MI.fill();
  MI.fillStyle='rgba(200,130,50,.5)';for(let i=0;i<40;i++){MI.beginPath();MI.arc(((i*97)%600)-300,((i*61)%880)-440,6+(i%4)*3,0,6.3);MI.fill();}
  MI.fillStyle='#ffe066';MI.beginPath();MI.roundRect(-120,-60,240,150,30);MI.fill();MI.restore();}
 // T2 coffee steam puffs
 if(t>=T.T2a&&t<T.T2b){const p=P(t,T.T2a,T.T2b);const k=p<0.55?eo(p/0.55):1-eio((p-0.55)/0.45);
  for(let i=0;i<26;i++){const x=((i*83)%620)-40,y0=1000-((i*47)%300);const y=y0-k*700-p*200;const r=(120+(i%5)*40)*k+20;const g=MI.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(255,250,240,${0.95*k})`);g.addColorStop(1,'rgba(255,250,240,0)');MI.fillStyle=g;MI.fillRect(x-r,y-r,r*2,r*2);}
  MI.fillStyle=`rgba(255,248,236,${0.9*Math.max(0,1-Math.abs(p-0.5)*4)})`;MI.fillRect(0,0,540,960);}
 // T3 fridge door swing
 if(t>=T.T3a&&t<T.T3b){const p=P(t,T.T3a,T.T3b);const o=p<0.5?eio(p*2):1-eio((p-0.5)*2);const w=540*o;
  const g=SW.createLinearGradient(0,0,w,0);g.addColorStop(0,'#d8e2ea');g.addColorStop(0.6,'#ffffff');g.addColorStop(1,'#a8b4bc');SW.fillStyle=g;SW.fillRect(0,0,w,960);
  SW.fillStyle='#9aa6b0';SW.fillRect(w-46,300,16,300);SW.strokeStyle='#8a96a0';SW.lineWidth=4;SW.beginPath();SW.moveTo(0,340);SW.lineTo(w,340);SW.stroke();
  SW.fillStyle=`rgba(190,230,255,${0.5*Math.max(0,1-Math.abs(p-0.5)*4)})`;SW.fillRect(w,0,540-w,960);}
 // ===== overlays =====
 place($('h0'),540,200,first?{s:1,o:1}:popIO(t,0,T.T1a-0.05),-3);
 const chip=(id,a,b,x,y,r,sc=0.78)=>{const p=popIO(t,a,b,0.28);S($(id),{x,y:y+Math.sin(t*3+x+y)*6,s:p.s*sc,o:p.o,r});};
 chip('c0',T.petard-0.06,T.T1a-0.05,40,330,-3,0.8);chip('c1',T.toi-0.06,T.T1a-0.05,40,420,3,0.74);
 const tz=popIO(t,T.brosse-0.05,T.T2a,0.3);S($('tz'),{x:780,y:250+Math.sin(t*3)*8,s:tz.s*0.78,o:tz.o,r:6+Math.sin(t*2.4)*4});
 chip('k0',T.boutique-0.06,T.T2a-0.05,30,260,-3,0.74);chip('k1',T.passes-0.06,T.T2a-0.05,30,345,3,0.74);chip('k2',T.ecran-0.06,T.T2a-0.05,30,430,-2,0.74);chip('k3',T.gant-0.06,T.T2a-0.05,30,515,2,0.74);
 {const pa=popIO(t,T.coupons-0.05,T.T3m,0.28);S($('p33'),{x:60,y:260+Math.sin(t*3)*5,s:pa.s*0.6,o:pa.o,r:-4});}
 {const p=P(t,T.p36-0.08,T.p36+0.22);const fall=t<T.p36-0.08?0:(1-back(p));const po2=t>T.T3m?eo(P(t,T.T3m,T.T3m+0.15)):0;const on=t<T.p36-0.08?0:1;
  S($('p27'),{x:80,y:340-fall*500+Math.sin(t*3)*6,s:on*(1-po2)*(1+0.1*gs((t-T.p36-0.25)*8))*0.9,o:on*(1-po2),r:-3});}
 chip('k6',T.livraison-0.05,null,60,300,-3,0.85);
 place($('link'),540,420,popIO(t,T.lien-0.05,null),-2);
 const bbr=popIO(t,T.lien-0.15,null,0.3);S($('bar'),{y:1560+(1-bbr.o)*120,s:bbr.s,o:bbr.o});
 const tapT=Math.max(0,t-(T.lien+0.3));const tph=(tapT%0.8)/0.8;const fin=popIO(t,T.lien+0.2,null);
 S($('finger'),{x:90,y:1665+(tph<0.3?60-60*(tph/0.3):(tph<0.45?0:60*((tph-0.45)/0.55))),s:fin.s,o:fin.o});
 const rpp=((tapT+0.56)%0.8)/0.8;$('ripple').style.opacity=t>T.lien+0.5?(1-rpp):0;$('ripple').style.transform=`scale(${0.6+rpp*1.2})`;
 const fla=Math.max(0.9*(1-P(t,0,0.25))*(t>0.03?1:0),0.9*P(t,END-0.3,END));
 $('flash').style.opacity=fla;$('flash').style.background='#ffffff';
 $('grade').style.background=`radial-gradient(circle at 40% 15%, rgba(255,236,180,${shot==='C'?.26:.2}) 0%, rgba(0,0,0,0) 55%, rgba(80,50,30,${shot==='B'?.26:.22}) 100%)`;
 GC.putImageData(GI[Math.floor(t*30)%4],0,0);
 const g=G.find(g=>t>=g.s&&t<g.e);const sb=$('subs');
 if(!g||first){sb.innerHTML='';}else{let ai=-1;g.forEach((w,i)=>{if(t>=w.s)ai=i;});
  sb.innerHTML='<div class="in">'+g.map((w,i)=>`<span class="${i===ai?'on':''}">${w.w}</span>`).join('')+'</div>';
  const fit=Math.min(1,1000/sb.firstChild.offsetWidth);const sy2=1+0.08*(1-eo(P(t,g.s,g.s+0.12)));
  sb.style.transform=`translateY(1380px) scale(${sy2*fit})`;}
 $('spk').style.opacity=0;
}
window.render=render;window.init=init;
