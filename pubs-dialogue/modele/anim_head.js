const OFF=0.25;let END=17,W=[];
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const P=(t,a,b)=>cl((t-a)/(b-a));
const eo=p=>1-Math.pow(1-p,3);
const eio=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const back=p=>{const c1=1.9,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2)};
const back2=p=>{const c1=1.2,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2)};
const gs=x=>Math.exp(-x*x);
const lerp=(a,b,p)=>a+(b-a)*p;
const $=id=>document.getElementById(id);
const A=(id,k,v)=>{const e=$(id);if(e)e.setAttribute(k,v);};
const NS='http://www.w3.org/2000/svg';
function S(el,{x=0,y=0,s=1,r=0,o=1}){el.style.transform=`translate(${x}px,${y}px) rotate(${r}deg) scale(${s})`;el.style.opacity=o;}
function popIO(t,t0,t1,d=0.3){const pi=back(P(t,t0,t0+d));const po=t1?eo(P(t,t1,t1+0.18)):0;return {s:Math.max(0,pi*(1-po)),o:cl(P(t,t0,t0+0.06))*(1-po)};}
function place(el,cx,y,p,r=0){S(el,{x:cx-el.offsetWidth/2,y,s:p.s,o:p.o,r});}
let sd=41;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647;
function mk(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);parent.appendChild(e);return e;}
// hearts
for(let i=0;i<8;i++){const d=document.createElement('div');d.className='abs';d.id='hrt'+i;d.style.fontFamily='Noto Color Emoji';d.style.fontSize=(46+(i*17)%30)+'px';d.textContent=['💗','💕','💖','❤️'][i%4];$('hearts').appendChild(d);}
// ---------- characters ----------
const SK='fill="#f3c29a" stroke="#2a1a14" stroke-width="5"';
const HAND={
 open:`<path d="M-26 -4 L26 -4 L32 58 Q0 74 -32 58Z" ${SK}/><rect x="-31" y="48" width="15" height="52" rx="7" ${SK}/><rect x="-14" y="52" width="15" height="60" rx="7" ${SK}/><rect x="3" y="52" width="15" height="58" rx="7" ${SK}/><rect x="20" y="48" width="13" height="46" rx="6" ${SK}/><ellipse cx="36" cy="22" rx="11" ry="26" transform="rotate(-35 36 22)" ${SK}/><path d="M-20 30 Q0 40 20 30" stroke="#d0946a" stroke-width="4" fill="none"/>`,
 fist:`<path d="M-28 -4 L28 -4 L34 50 Q34 78 0 80 Q-34 78 -34 50Z" ${SK}/><path d="M-30 52 Q-22 60 -14 52 Q-6 60 2 52 Q10 60 18 52 Q26 60 32 52" stroke="#2a1a14" stroke-width="4" fill="none"/><ellipse cx="30" cy="26" rx="11" ry="22" transform="rotate(-20 30 26)" ${SK}/>`,
 point:`<path d="M-28 -4 L28 -4 L34 50 Q34 78 0 80 Q-34 78 -34 50Z" ${SK}/><rect x="-10" y="56" width="18" height="78" rx="9" ${SK}/><path d="M-30 56 Q-24 64 -14 58 M10 58 Q20 64 30 56" stroke="#2a1a14" stroke-width="4" fill="none"/><ellipse cx="30" cy="26" rx="11" ry="22" transform="rotate(-20 30 26)" ${SK}/>`};
const CH={'':{h:{R:'',L:''}},'_g':{h:{R:'',L:''}}};
['','_g'].forEach(x=>{$('lids'+x).innerHTML=`<path id="cL${x}" d="M460 532 Q492 548 524 532" stroke="#2a1a14" stroke-width="6" fill="none" stroke-linecap="round"/><path id="cR${x}" d="M556 532 Q588 548 620 532" stroke="#2a1a14" stroke-width="6" fill="none" stroke-linecap="round"/>`;});
// props in guy's right hand
const pr=mk('g',{id:'propR'},$('rig'));
pr.innerHTML=`<g id="phoneP"><g transform="rotate(-4) translate(-95 -230)"><rect x="8" y="12" width="190" height="340" rx="30" fill="#000" opacity=".3"/><rect x="0" y="0" width="190" height="340" rx="30" fill="#111" stroke="#000" stroke-width="6"/><rect x="12" y="14" width="166" height="312" rx="20" fill="#fff"/><image href="assets/box.jpg" x="12" y="80" width="166" height="116" preserveAspectRatio="xMidYMid slice"/><rect x="12" y="14" width="166" height="54" rx="10" fill="#fe2c55"/><text x="95" y="52" font-family="M" font-weight="900" font-size="26" fill="#fff" text-anchor="middle">TikTok Shop</text><text x="95" y="236" font-family="Anton" font-size="34" fill="#111" text-anchor="middle">SWEET BOX</text><text x="95" y="280" font-family="Anton" font-size="34" fill="#fe2c55" text-anchor="middle">7 EN 1</text><path d="M30 20 L 80 20 L 30 120Z" fill="#fff" opacity=".18"/></g></g>`;
const pg=mk('g',{id:'propG'},$('rig_g'));
pg.innerHTML=`<g id="tapeP" transform="rotate(10)"><path d="M0 0 C 40 60, -40 120, 20 200 C 60 250, 10 300, 40 360" stroke="#f2f2f2" stroke-width="16" fill="none" stroke-linecap="round"/><rect x="-36" y="-70" width="72" height="80" rx="12" fill="#f4f4f4" stroke="#999" stroke-width="5"/><rect x="-22" y="-110" width="12" height="44" fill="#c8ccd2"/><rect x="10" y="-110" width="12" height="44" fill="#c8ccd2"/>${[[6,60,20],[10,150,-30],[22,240,15],[30,320,-10]].map(([x,y,r])=>`<rect x="${x-26}" y="${y-13}" width="52" height="26" rx="3" fill="#b8bcc4" stroke="#6a6e78" stroke-width="3" transform="rotate(${r} ${x} ${y})"/>`).join('')}</g>`;
const EX={angry:{sm:-.5,by:10,bt:-16,eo:1.1,ch:.35,sw:0},smug:{sm:.55,by:-4,bt:8,eo:.7,ch:.2,sw:0},innocent:{sm:.6,by:-18,bt:-6,eo:1.15,ch:.6,sw:0},proud:{sm:.6,by:-6,bt:0,eo:1,ch:.3,sw:0},awk:{sm:-.25,by:-4,bt:14,eo:1,ch:.2,sw:1},cringe:{sm:-.6,by:4,bt:18,eo:.5,ch:.5,sw:1},
 smile:{sm:.8,by:-10,bt:0,eo:1,ch:.35,sw:0},wow:{sm:.5,by:-22,bt:-4,eo:1.2,ch:.7,sw:0},wink:{sm:.95,by:-8,bt:0,eo:1,ch:.5,sw:0,wink:1},
 panic:{sm:-.3,by:-26,bt:16,eo:1.35,ch:0,sw:1,op:.85,ro:1},love:{sm:.9,by:-14,bt:-6,eo:.55,ch:.9,sw:0},happy:{sm:.85,by:-12,bt:0,eo:1,ch:.6,sw:0}};
function mouthD(sm,op,ro){const w=46+sm*10-ro*20,cy=650,cyc=cy-sm*12+ro*4;const up=cy-4-op*4-ro*6;const lo=cy+8+op*58+Math.max(0,sm)*16-Math.max(0,-sm)*10;
 return `M${540-w} ${cyc} Q540 ${up-(sm<0?-6:0)} ${540+w} ${cyc} Q540 ${lo} ${540-w} ${cyc}Z`;}
const dirR=th=>{const r=th*Math.PI/180;return [-Math.sin(r),Math.cos(r)];};
function poseAt(L,t){let i=0;while(i+1<L.length&&t>=L[i+1].t)i++;const cur=L[i],prev=L[Math.max(0,i-1)];
 const pl=i===0?1:P(t,cur.t-0.1,cur.t+0.3);const p=back2(pl),pe=eio(pl);
 const o={};['dx','dy','tilt','lx'].forEach(k=>o[k]=lerp(prev[k]||0,cur[k]||0,pe));
 o.r=cur.r.map((v,j)=>j<3?lerp(prev.r[j],v,p):(pl>.5?v:prev.r[j]));o.l=cur.l.map((v,j)=>j<3?lerp(prev.l[j],v,p):(pl>.5?v:prev.l[j]));
 o.ex=cur.ex;o.exP=prev.ex;o.exp=pe;return o;}
function drawChar(x,t,L,talk,sc){
 const po=poseAt(L,t);const breath=Math.sin(t*2.4+(x?1.3:0));
 A('rig'+x,'transform',`translate(${po.dx} ${(po.dy||0)+breath*2}) translate(540 1920) scale(${sc}) translate(-540 -1920)`);
 A('torso'+x,'transform',`translate(540 1430) scale(${1+breath*0.008} ${1+breath*0.012}) translate(-540 -1430)`);
 const hr=po.tilt+(talk?Math.sin(t*3.3)*2.5:Math.sin(t*1.5+(x?2:0))*1.5);
 A('head'+x,'transform',`translate(0 ${breath*3}) rotate(${hr} 540 720)`);
 A('bhair'+x,'transform',`rotate(${-hr*0.5+Math.sin(t*1.7)*1.5} 540 400)`);
 const [a1,a2,a3,hR]=po.r,[b1,b2,b3,hL]=po.l;const wob=Math.sin(t*2.1+(x?1:0))*3;
 A('aR1'+x,'transform',`rotate(${a1+wob*0.5})`);A('aR2'+x,'transform',`translate(0 240) rotate(${a2})`);const hs=x?' scale(0.8)':'';A('aR3'+x,'transform',`translate(0 210) rotate(${a3+wob})${hs}`);
 A('aL1'+x,'transform',`rotate(${b1-wob*0.5})`);A('aL2'+x,'transform',`translate(0 240) rotate(${b2})`);A('aL3'+x,'transform',`translate(0 210) rotate(${b3-wob})${hs}`);
 ['R','L'].forEach((s,k)=>{const h=k?hL:hR;if(CH[x].h[s]!==h){$('hand'+s+x).innerHTML=HAND[h];CH[x].h[s]=h;}});
 const ea=EX[po.exP],eb=EX[po.ex],p=po.exp;const E={};for(const k of ['sm','by','bt','eo','ch','sw','op','ro'])E[k]=lerp(ea[k]||0,eb[k]||0,p);
 const blink=((t+(x?1.1:0))%3.2)>3.05;const eOpen=blink?0.08:E.eo;const wink=p>.5&&eb.wink&&(t-T.lien)%1.6<0.9;
 const eg=$('eyes'+x).children;eg[0].setAttribute('transform',`translate(0 530) scale(1 ${eOpen}) translate(0 -530)`);eg[1].setAttribute('transform',`translate(0 530) scale(1 ${wink?0.06:eOpen}) translate(0 -530)`);
 A('cL'+x,'opacity',blink?1:0);A('cR'+x,'opacity',blink||wink?1:0);
 const lx=po.lx+Math.sin(t*0.9)*2;['irL','puL','irR','puR'].forEach(id=>A(id+x,'transform',`translate(${lx} 0)`));
 A('bL'+x,'transform',`translate(0 ${E.by}) rotate(${-E.bt} 492 482)`);A('bR'+x,'transform',`translate(0 ${E.by}) rotate(${E.bt} 588 482)`);
 A('chL'+x,'opacity',E.ch);A('chR'+x,'opacity',E.ch);A('sweat'+x,'opacity',E.sw);A('sweat'+x,'transform',`translate(0 ${(t*40)%30})`);
 let op=E.op||0,ro=E.ro||0;
 if(talk){const i=Math.round((t-OFF)*30);op=cl((ENV[i]||0)*0.9);const w=W.find(w=>t>=w.s&&t<w.e);
  if(w){const v=(w.w.toLowerCase().match(/[aeiouyéèàùô]+/)||[''])[0];ro=/o|u/.test(v)?0.8:0;if(/^[mbp]/i.test(w.w)&&t-w.s<0.06)op=0;}}
 else if(op===0)op=E.sm>0.5?0.15:0.05;
 const md=mouthD(E.sm,op,ro);A('mOut'+x,'d',md);A('mClipP'+x,'d',md);A('teeth'+x,'y',640-E.sm*8);A('tongue'+x,'cy',662+op*50);
 return po;}
