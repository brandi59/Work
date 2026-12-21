import math,random
random.seed(808)
R=random.uniform
VX,VY=540,900
cab=lambda x,y,w,h:f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="url(#woodK)" stroke="#5a3a1a" stroke-width="5"/><rect x="{x+14}" y="{y+14}" width="{w-28}" height="{h-28}" rx="4" fill="none" stroke="#a87a4a" stroke-width="4"/><rect x="{x+w/2-30}" y="{y+h-34}" width="60" height="10" rx="5" fill="#c8c8d0" stroke="#666" stroke-width="2"/></g>'
room=f'''<div class="layer" id="rBg"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>
<pattern id="tile" width="80" height="40" patternUnits="userSpaceOnUse"><rect width="80" height="40" fill="#cfe6e4"/><rect x="2" y="2" width="76" height="36" rx="4" fill="#e6f4f2"/><rect x="-38" y="22" width="76" height="16" fill="none"/><path d="M4 6 h20" stroke="#fff" stroke-width="3" opacity=".8"/></pattern>
<pattern id="woodK" width="60" height="300" patternUnits="userSpaceOnUse"><rect width="60" height="300" fill="#d8a86a"/><path d="M20 0 q8 80 0 150 t0 150 M44 0 q-6 90 2 160 t-2 140" stroke="#c08a50" stroke-width="3" fill="none"/></pattern>
<pattern id="chk" width="160" height="160" patternUnits="userSpaceOnUse"><rect width="160" height="160" fill="#f2ece0"/><rect width="80" height="80" fill="#3a4a5a"/><rect x="80" y="80" width="80" height="80" fill="#3a4a5a"/></pattern>
<linearGradient id="wallK" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9c8"/><stop offset="1" stop-color="#f6d6a8"/></linearGradient>
<linearGradient id="skyK" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd0ff"/><stop offset="1" stop-color="#ffe4c0"/></linearGradient>
<linearGradient id="ctr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f4f6"/><stop offset="1" stop-color="#c8c8d0"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff6d0" stop-opacity=".55"/><stop offset="1" stop-color="#fff6d0" stop-opacity="0"/></linearGradient>
<linearGradient id="fridgeG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e6eef4"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="#b8c4cc"/></linearGradient>
<filter id="bl4"><feGaussianBlur stdDeviation="4"/></filter><filter id="bl12"><feGaussianBlur stdDeviation="12"/></filter></defs>
<rect x="-400" y="-400" width="1880" height="1500" fill="url(#wallK)"/>
<rect x="-400" y="560" width="1880" height="420" fill="url(#tile)"/>
<g transform="translate(250 110)"><rect x="0" y="0" width="420" height="400" rx="8" fill="url(#skyK)" stroke="#fff" stroke-width="18"/>
 <g filter="url(#bl4)"><rect x="20" y="210" width="90" height="190" fill="#c8a8a0"/><path d="M10 210 L65 160 L120 210Z" fill="#8a4a3a"/><rect x="140" y="170" width="120" height="230" fill="#e8d8c0"/><path d="M130 170 L200 110 L270 170Z" fill="#6a3a3a"/><rect x="290" y="220" width="110" height="180" fill="#b8c8d8"/>
 <path d="M0 330 Q60 300 120 330 T240 330 T420 320 L420 400 L0 400Z" fill="#fff"/><circle cx="330" cy="70" r="46" fill="#fff6c0"/></g>
 <g id="snowW"></g><path d="M210 0 V400 M0 200 H420" stroke="#fff" stroke-width="12"/>
 <path d="M-30 -10 Q 80 120 40 420 L-40 420Z" fill="#e85a5a" stroke="#a83030" stroke-width="4"/><path d="M450 -10 Q 340 120 380 420 L460 420Z" fill="#e85a5a" stroke="#a83030" stroke-width="4"/>
 <rect x="-50" y="-30" width="520" height="22" rx="10" fill="#7a4a24"/></g>
<g id="clock" transform="translate(860 200)"><circle r="78" fill="#fff" stroke="#2a2a2a" stroke-width="10"/>{''.join(f'<path d="M{60*math.sin(a*math.pi/6):.0f} {-60*math.cos(a*math.pi/6):.0f} L{68*math.sin(a*math.pi/6):.0f} {-68*math.cos(a*math.pi/6):.0f}" stroke="#2a2a2a" stroke-width="5"/>' for a in range(12))}
 <path d="M0 0 L{40*math.sin(8.25*math.pi/6):.0f} {-40*math.cos(8.25*math.pi/6):.0f}" stroke="#2a2a2a" stroke-width="9" stroke-linecap="round"/><path d="M0 0 L{58*math.sin(math.pi/2):.0f} {-58*math.cos(math.pi/2):.0f}" stroke="#2a2a2a" stroke-width="6" stroke-linecap="round"/><path id="clockS" d="M0 10 L0 -62" stroke="#e02a2a" stroke-width="3"/><circle r="7" fill="#e02a2a"/></g>
{cab(-120,60,170,330)}{cab(60,60,170,330)}
<g transform="translate(720 0)">{cab(0,320,0,0) if False else ''}</g>
<g id="fridge" transform="translate(800 380)"><rect x="0" y="0" width="330" height="760" rx="26" fill="url(#fridgeG)" stroke="#8a96a0" stroke-width="6"/><path d="M0 260 H330" stroke="#8a96a0" stroke-width="5"/><rect x="24" y="80" width="14" height="140" rx="7" fill="#9aa6b0"/><rect x="24" y="300" width="14" height="200" rx="7" fill="#9aa6b0"/>
 <g transform="translate(90 330) rotate(-6)"><rect width="150" height="190" fill="#fff" stroke="#ddd" stroke-width="3"/><path d="M20 150 L50 80 L80 130 L110 60 L130 150Z" fill="#7ad07a"/><circle cx="110" cy="40" r="16" fill="#ffd060"/><circle cx="75" cy="4" r="10" fill="#e02a2a"/></g>
 <circle cx="80" cy="60" r="16" fill="#ff7ab0"/><rect x="200" y="40" width="40" height="40" rx="8" fill="#6ad0ff"/><circle cx="260" cy="150" r="14" fill="#ffd060"/></g>
<path d="M-400 960 L800 960 L800 1010 L-400 1010Z" fill="url(#ctr)" stroke="#9a9aa6" stroke-width="4"/>
<rect x="-400" y="1010" width="1200" height="330" fill="url(#woodK)" stroke="#5a3a1a" stroke-width="5"/>
{''.join(f'<g><rect x="{x}" y="1030" width="250" height="290" rx="6" fill="none" stroke="#a87a4a" stroke-width="5"/><rect x="{x+105}" y="1050" width="40" height="10" rx="5" fill="#c8c8d0"/></g>' for x in (-380,-110,160,430))}
<g id="toaster" transform="translate(120 960)"><g id="toast"><rect x="-56" y="-120" width="50" height="70" rx="14" fill="#e8b060" stroke="#8a5a20" stroke-width="4"/><rect x="6" y="-120" width="50" height="70" rx="14" fill="#e8b060" stroke="#8a5a20" stroke-width="4"/></g>
 <rect x="-90" y="-90" width="180" height="90" rx="30" fill="#e85a5a" stroke="#8a2a2a" stroke-width="5"/><rect x="-60" y="-94" width="50" height="10" rx="4" fill="#3a1a1a"/><rect x="10" y="-94" width="50" height="10" rx="4" fill="#3a1a1a"/><path d="M-70 -70 Q0 -80 70 -70" stroke="#fff" stroke-width="5" opacity=".5" fill="none"/><rect x="90" y="-60" width="12" height="24" rx="4" fill="#3a1a1a"/></g>
<g transform="translate(520 960)"><rect x="-70" y="-200" width="140" height="200" rx="18" fill="#2a2a32" stroke="#111" stroke-width="5"/><rect x="-50" y="-180" width="100" height="40" rx="6" fill="#4a90d0"/><circle cx="30" cy="-160" r="8" fill="#3aff8a" id="mled"/><rect x="-30" y="-110" width="60" height="16" fill="#555"/><path d="M-30 -60 L30 -60 L24 -8 L-24 -8Z" fill="#fff" stroke="#888" stroke-width="3"/>
 <g id="steamM" opacity=".7">{''.join(f'<circle cx="{(i%2)*14-7}" cy="{-80-i*30}" r="{14+i*4}" fill="#fff" opacity=".35" filter="url(#bl4)"/>' for i in range(5))}</g></g>
<g transform="translate(330 960)"><path d="M-80 -10 Q0 30 80 -10 L70 -60 L-70 -60Z" fill="#6ad0c0" stroke="#2a8a7a" stroke-width="4"/><circle cx="-34" cy="-72" r="26" fill="#ff8a3a"/><circle cx="10" cy="-80" r="24" fill="#e02a2a"/><circle cx="44" cy="-68" r="22" fill="#ffd060"/><path d="M10 -104 q6 -14 18 -14" stroke="#2a8a2a" stroke-width="5" fill="none"/></g>
<g id="cat" transform="translate(-60 960)"><g id="catB"><ellipse cx="0" cy="-60" rx="70" ry="60" fill="#f0a040" stroke="#7a4a10" stroke-width="5"/><path d="M-40 -60 q20 -10 0 -30 M0 -40 q20 -10 0 -30" stroke="#c87a20" stroke-width="6" fill="none"/>
 <g id="catTail"><path d="M60 -30 Q140 -40 130 -130" stroke="#f0a040" stroke-width="22" fill="none" stroke-linecap="round"/></g>
 <circle cx="-20" cy="-140" r="46" fill="#f0a040" stroke="#7a4a10" stroke-width="5"/><path d="M-58 -160 L-56 -210 L-26 -178Z M18 -160 L16 -210 L-14 -178Z" fill="#f0a040" stroke="#7a4a10" stroke-width="5"/>
 <g id="catEyes"><ellipse cx="-36" cy="-146" rx="8" ry="11" fill="#2a2a2a"/><ellipse cx="-4" cy="-146" rx="8" ry="11" fill="#2a2a2a"/></g><path d="M-26 -126 q6 6 12 0" stroke="#7a4a10" stroke-width="4" fill="none"/><path d="M-60 -124 h-30 M-60 -116 h-30 M20 -124 h30 M20 -116 h30" stroke="#7a4a10" stroke-width="2"/></g></g>
<path d="M-400 1340 L1480 1340 L1480 2400 L-400 2400Z" fill="url(#chk)"/>
<path d="M-400 1340 L1480 1340 L1480 1420 L-400 1420Z" fill="#000" opacity=".12"/>
<g id="beams" opacity=".8"><path d="M270 120 L670 120 L1200 1900 L-200 1900Z" fill="url(#beam)"/></g>
<ellipse cx="460" cy="1600" rx="360" ry="90" fill="#fff6c0" opacity=".25" filter="url(#bl12)"/>
<g id="pend"><path d="M540 -40 V180" stroke="#2a2a2a" stroke-width="4"/><path d="M470 240 Q540 160 610 240Z" fill="#2a6a5a" stroke="#14382e" stroke-width="4"/><ellipse cx="540" cy="242" rx="24" ry="10" fill="#fff6c0"/></g>
</svg></div>'''
fg=f'''<div class="layer" id="rF"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs><filter id="fB10"><feGaussianBlur stdDeviation="12"/></filter></defs>
<g filter="url(#fB10)">
<g id="fcup"><path d="M-160 1380 L120 1380 L120 1420 L-160 1420Z" fill="#8a5a2a"/><rect x="-140" y="1420" width="30" height="520" fill="#8a5a2a"/><rect x="70" y="1420" width="30" height="520" fill="#8a5a2a"/><path d="M-150 1380 L-150 1180 Q-20 1140 110 1180 L110 1380" stroke="#8a5a2a" stroke-width="30" fill="none"/></g>
<g id="crois"><path d="M900 1720 L1080 1720 L1060 1900 L920 1900Z" fill="#fff"/><ellipse cx="990" cy="1720" rx="90" ry="20" fill="#6a3a1a"/><path d="M1080 1760 q50 10 40 60 q-10 30 -50 30" stroke="#fff" stroke-width="18" fill="none"/></g>
</g></svg></div>'''
SAND='<g></g>'
PUMP='<g><image href="assets/brush.png" x="-60" y="-400" width="120" height="400"/></g>'
SER='''<g transform="rotate(-80) translate(0 -150)"><rect x="-26" y="-140" width="52" height="280" rx="12" fill="#2a2a2a" stroke="#000" stroke-width="4"/>''' + ''.join(f'<rect x="26" y="{-130+i*20}" width="{40 if i not in (2,3,7,10) else 12}" height="8" rx="3" fill="#2a2a2a"/>' for i in range(13)) + '</g>'
