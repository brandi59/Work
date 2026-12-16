import re, random
random.seed(21)
R=open('base_personnages.html').read()
css=R[R.index('<style>')+7:R.index('</style>')]
ci=R.index('<div class="layer" id="charL"><svg width="1080" height="1920" viewBox="0 0 1080 1920">')
cj=R.index('<!-- ================= SCENE 3')
ch=R[ci:cj]; ch=ch[ch.index('<defs>'):]; ch=ch[:ch.index('<g id="fly">')]
def suf(s,x):
    s=re.sub(r'id="([A-Za-z0-9]+)"',lambda m:f'id="{m.group(1)}{x}"',s)
    s=re.sub(r'url\(#([A-Za-z0-9]+)\)',lambda m:f'url(#{m.group(1)}{x})',s)
    return s
from girl import make_girl
guy=ch; girl=suf(make_girl(ch),'_g')
rnd=random.uniform

# ================= CAR BACKGROUND (behind characters) =================
city=''.join(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{900-y:.0f}" fill="{c}"/>' for x,y,w,c in [(rnd(-200,1180),rnd(260,560),rnd(90,200),random.choice(['#0c1226','#101834','#0a0f1f'])) for _ in range(22)])
wins=''.join(f'<rect x="{rnd(-200,1200):.0f}" y="{rnd(300,860):.0f}" width="14" height="18" fill="{random.choice(["#ffd27a","#ffe9b0","#8ab8ff"])}" opacity="{rnd(.4,.9):.2f}"/>' for _ in range(120))
bokeh=''.join(f'<circle cx="{rnd(-200,1280):.0f}" cy="{rnd(420,900):.0f}" r="{rnd(18,60):.0f}" fill="{random.choice(["#ff9a2a","#ffd27a","#ff3a3a","#5ab4ff","#fff6d8"])}" opacity="{rnd(.25,.6):.2f}"/>' for _ in range(40))
carBg=f'''<div class="layer" id="carBg"><svg width="1080" height="1920" viewBox="0 0 1080 1920">
<defs>
 <linearGradient id="skyC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060a1c"/><stop offset="1" stop-color="#1c2448"/></linearGradient>
 <linearGradient id="seatC" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1a1c24"/><stop offset=".5" stop-color="#2c2f3a"/><stop offset="1" stop-color="#16181f"/></linearGradient>
 <linearGradient id="roofC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2c34"/><stop offset="1" stop-color="#16171d"/></linearGradient>
 <radialGradient id="domeC" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#fff1c8" stop-opacity=".55"/><stop offset="1" stop-color="#fff1c8" stop-opacity="0"/></radialGradient>
 <filter id="cbB6"><feGaussianBlur stdDeviation="6"/></filter><filter id="cbB18"><feGaussianBlur stdDeviation="18"/></filter>
</defs>
<g id="cbFar" filter="url(#cbB6)">
 <rect x="-300" y="-300" width="1680" height="1300" fill="url(#skyC)"/>{city}{wins}
 <rect x="-300" y="880" width="1680" height="200" fill="#0e1018"/>
 <g id="cbBokeh" filter="url(#cbB18)">{bokeh}</g>
 <g id="cbCars"></g>
</g>
<g id="cbCabin">
 <path d="M-300 -300 L 1380 -300 L 1380 360 Q 540 250 -300 360Z" fill="url(#roofC)"/>
 <path d="M-300 360 Q 540 250 1380 360 L 1380 420 Q 540 320 -300 420Z" fill="#0c0d12"/>
 <path d="M-300 420 L 90 400 L 40 1300 L -300 1300Z" fill="#14151b"/><path d="M1380 420 L 990 400 L 1040 1300 L 1380 1300Z" fill="#14151b"/>
 <rect x="-300" y="880" width="1680" height="1100" fill="#0e0f14"/>
 <path d="M-40 940 Q 540 880 1120 940 L 1120 1400 L -40 1400Z" fill="url(#seatC)"/>
 <path d="M-40 940 Q 540 880 1120 940" stroke="#3a3d4a" stroke-width="6" fill="none"/>
 {''.join(f'<path d="M{x} 960 L {x} 1380" stroke="#0a0b10" stroke-width="5" opacity=".7"/>' for x in range(60,1100,90))}
 <rect x="150" y="560" width="190" height="190" rx="50" fill="url(#seatC)" stroke="#0a0b10" stroke-width="6"/><rect x="760" y="560" width="190" height="190" rx="50" fill="url(#seatC)" stroke="#0a0b10" stroke-width="6"/>
 <rect x="215" y="750" width="16" height="80" fill="#5a5d68"/><rect x="262" y="750" width="16" height="80" fill="#5a5d68"/><rect x="825" y="750" width="16" height="80" fill="#5a5d68"/><rect x="872" y="750" width="16" height="80" fill="#5a5d68"/>
 <path d="M440 -300 L 640 -300 L 600 330 L 480 330Z" fill="url(#domeC)" id="domeBeam" opacity=".6"/>
 <rect x="490" y="300" width="100" height="34" rx="12" fill="#fff6dc" id="domeLamp"/>
</g>
</svg></div>'''

# ================= CAR FOREGROUND (dashboard, wheel, pillars) =================
carF=f'''<div class="layer" id="carF"><svg width="1080" height="1920" viewBox="0 0 1080 1920">
<defs>
 <linearGradient id="dashC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e3038"/><stop offset=".25" stop-color="#1c1d24"/><stop offset="1" stop-color="#0a0a0e"/></linearGradient>
 <linearGradient id="dashTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4d58"/><stop offset="1" stop-color="#22242c"/></linearGradient>
 <radialGradient id="glowB" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3ac8ff" stop-opacity=".55"/><stop offset="1" stop-color="#3ac8ff" stop-opacity="0"/></radialGradient>
 <radialGradient id="sparkG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff8c0"/><stop offset=".4" stop-color="#ffb02a" stop-opacity=".8"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient>
 <linearGradient id="wheelC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a3c46"/><stop offset=".5" stop-color="#15161c"/><stop offset="1" stop-color="#2a2c34"/></linearGradient>
 <pattern id="leatherP" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.4" fill="#000" opacity=".35"/><circle cx="12" cy="11" r="1.2" fill="#fff" opacity=".05"/></pattern>
 <clipPath id="phoneClip"><rect x="-62" y="-118" width="124" height="236" rx="16"/></clipPath>
</defs>
<path d="M-60 -60 L 130 -60 L 40 1320 L -60 1320Z" fill="#0b0c10"/><path d="M1140 -60 L 950 -60 L 1040 1320 L 1140 1320Z" fill="#0b0c10"/>
<path d="M130 -60 L 150 -60 L 60 1320 L 40 1320Z" fill="#3a3d48" opacity=".6"/><path d="M950 -60 L 930 -60 L 1020 1320 L 1040 1320Z" fill="#3a3d48" opacity=".6"/>
<rect x="-60" y="-60" width="1200" height="90" fill="#0b0c10"/>
<g id="mirrorG"><rect x="530" y="20" width="20" height="90" fill="#16171d"/><rect x="380" y="90" width="320" height="96" rx="30" fill="#1c1d24" stroke="#000" stroke-width="5"/><rect x="396" y="104" width="288" height="68" rx="22" fill="#3a4466"/><path d="M420 112 L 500 112 L 440 166Z" fill="#fff" opacity=".2"/>
 <g id="diceG"><path d="M540 186 L 540 300" stroke="#e8e8e8" stroke-width="4"/>
 <g transform="translate(510 300) rotate(-12)"><rect x="-34" y="0" width="68" height="68" rx="14" fill="#ff3a7a" stroke="#6a0a2a" stroke-width="5"/>{''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff"/>' for x,y in [(-16,16),(16,52),(0,34)])}</g>
 <g transform="translate(576 316) rotate(14)"><rect x="-30" y="0" width="60" height="60" rx="12" fill="#fff" stroke="#999" stroke-width="5"/>{''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#ff3a7a"/>' for x,y in [(-14,14),(14,14),(-14,46),(14,46)])}</g></g></g>
<g id="dashG">
 <path d="M-80 1260 Q 540 1150 1160 1260 L 1160 2000 L -80 2000Z" fill="url(#dashC)"/>
 <path d="M-80 1260 Q 540 1150 1160 1260 L 1160 1300 Q 540 1190 -80 1300Z" fill="url(#dashTop)"/>
 <path d="M-80 1260 Q 540 1150 1160 1260 L 1160 2000 L -80 2000Z" fill="url(#leatherP)"/>
 <path d="M-80 1262 Q 540 1152 1160 1262" stroke="#7a7e8c" stroke-width="4" fill="none" opacity=".6"/>
 <path d="M-80 1420 Q 540 1340 1160 1420" stroke="#000" stroke-width="5" fill="none" opacity=".6"/>
 <ellipse cx="540" cy="1690" rx="420" ry="90" fill="url(#glowB)"/>
 <g transform="translate(540 1690) scale(.8)"><rect x="-200" y="-90" width="400" height="200" rx="22" fill="#05070c" stroke="#3a3d48" stroke-width="6"/>
  <rect x="-186" y="-76" width="372" height="172" rx="14" fill="#0a1a2e"/><text id="gpsT" x="0" y="-14" font-family="M" font-weight="900" font-size="34" fill="#6ad8ff" text-anchor="middle">GPS</text>
  <text id="gpsS" x="0" y="40" font-family="M" font-weight="900" font-size="30" fill="#ff4a4a" text-anchor="middle">⚠ Téléphone déconnecté</text>
  <path d="M-150 70 L -60 20 L 40 50 L 150 0" stroke="#3ac8ff" stroke-width="6" fill="none" opacity=".6"/></g>
 {''.join(f'<g transform="translate({x} 1350)"><rect x="-70" y="-26" width="140" height="52" rx="14" fill="#0a0b10" stroke="#3a3d48" stroke-width="4"/>{"".join(f"<rect x=\"{-56+i*16}\" y=\"-16\" width=\"8\" height=\"32\" fill=\"#2a2c34\"/>" for i in range(8))}</g>' for x in [180,900])}
 <rect x="-80" y="1700" width="1240" height="300" fill="#000" opacity=".35"/>
</g>
<g id="phoneMount" transform="translate(560 1130)">
 <rect x="-14" y="110" width="28" height="80" fill="#16171d"/><rect x="-80" y="-130" width="160" height="260" rx="24" fill="#0a0a0e" stroke="#000" stroke-width="5"/>
 <g clip-path="url(#phoneClip)"><rect x="-62" y="-118" width="124" height="236" fill="#121420"/>
  <g id="phOld"><rect x="-30" y="-40" width="60" height="30" rx="6" fill="none" stroke="#ff3a3a" stroke-width="5"/><rect x="30" y="-32" width="6" height="14" fill="#ff3a3a"/><rect x="-26" y="-36" width="6" height="22" fill="#ff3a3a"/>
   <text x="0" y="40" font-family="Anton" font-size="46" fill="#ff3a3a" text-anchor="middle">1%</text></g>
  <g id="phNew" opacity="0"><rect x="-30" y="-40" width="60" height="30" rx="6" fill="none" stroke="#3aff7a" stroke-width="5"/><rect x="30" y="-32" width="6" height="14" fill="#3aff7a"/><rect x="-26" y="-36" width="52" height="22" fill="#3aff7a"/>
   <text x="0" y="40" font-family="Anton" font-size="40" fill="#3aff7a" text-anchor="middle">100%</text><text x="0" y="80" font-family="Noto Color Emoji" font-size="34" text-anchor="middle">⚡</text></g>
 </g>
 <path d="M-50 -120 L -10 -120 L -60 40Z" fill="#fff" opacity=".12"/>
</g>
<g id="oldCable">
 <path d="M560 1262 C 560 1320, 500 1330, 470 1420 C 450 1490, 520 1560, 480 1700" stroke="#f2f2f2" stroke-width="16" fill="none" stroke-linecap="round"/>
 <path d="M560 1262 C 560 1320, 500 1330, 470 1420 C 450 1490, 520 1560, 480 1700" stroke="#c8c8c8" stroke-width="5" fill="none" stroke-dasharray="3 22"/>
 {''.join(f'<rect x="{x-24}" y="{y-12}" width="48" height="24" rx="3" fill="#b8bcc4" stroke="#6a6e78" stroke-width="3" transform="rotate({r} {x} {y})"/>' for x,y,r in [(548,1300,20),(482,1395,-60),(470,1470,10),(497,1555,-20),(490,1640,30)])}
 <path d="M462 1386 L 502 1404" stroke="#3a2a14" stroke-width="5"/>
 <g id="sparksG">{''.join(f'<g transform="translate(482 1395)"><circle r="70" fill="url(#sparkG)"/><path d="M0 0 L {dx} {dy}" stroke="#ffe27a" stroke-width="6" stroke-linecap="round"/></g>' for dx,dy in [(60,-50),(-50,-70),(70,30),(-70,20),(20,-90)])}</g>
</g>
<g id="newMag" opacity="0" transform="translate(560 1262)"><path d="M0 0 C 0 60, -60 70, -90 160 C -110 230, -40 300, -80 440" stroke="#ffffff" stroke-width="14" fill="none" stroke-linecap="round"/><circle cx="0" cy="-6" r="30" fill="#f4f4f4" stroke="#bbb" stroke-width="5"/></g>
<g id="wheelG" transform="translate(300 1420)">
 <ellipse cx="0" cy="30" rx="290" ry="290" fill="#000" opacity=".35"/>
 <circle r="270" fill="none" stroke="url(#wheelC)" stroke-width="64"/><circle r="270" fill="none" stroke="url(#leatherP)" stroke-width="64"/>
 <circle r="300" fill="none" stroke="#000" stroke-width="4"/><circle r="238" fill="none" stroke="#000" stroke-width="4"/>
 <path d="M-240 20 L -80 40 M 240 20 L 80 40 M 0 80 L 0 250" stroke="#1c1d24" stroke-width="70" stroke-linecap="round"/>
 <circle r="92" fill="#22242c" stroke="#000" stroke-width="5"/><circle r="40" fill="#3a3d48"/><path d="M-200 -140 Q 0 -300 200 -140" stroke="#fff" stroke-width="10" fill="none" opacity=".15"/>
</g>
</svg></div>'''

# ================= PRODUCT SCENE (inside the raindrop) =================
pbok=''.join(f'<circle cx="{rnd(-100,1180):.0f}" cy="{rnd(-100,2000):.0f}" r="{rnd(40,140):.0f}" fill="{random.choice(["#ff9a2a","#ffd27a","#ff3a6a","#3a8aff","#fff6d8","#ff5ab8"])}" opacity="{rnd(.15,.45):.2f}"/>' for _ in range(50))
labels=['Écouteurs sans fil','Chargeur magnétique','Chargeur secteur','Câble de charge','Montre connectée','Bracelet en plus']
cards=''
for i,l in enumerate(labels):
    cx=210+(i%3)*330; cy=840+(i//3)*330
    cards+=f'''<div class="card" id="card{i}" style="left:{cx-145}px;top:{cy-150}px"><img src="assets/it{i}.jpg"><div class="cl">{l}</div></div>'''
prod=f'''<div class="layer" id="prod">
<div class="layer" id="prodBg"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>
 <linearGradient id="pbgG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1030"/><stop offset=".6" stop-color="#1a1440"/><stop offset="1" stop-color="#05060e"/></linearGradient>
 <filter id="pdB30"><feGaussianBlur stdDeviation="30"/></filter>
 <radialGradient id="spotP" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#fff6dc" stop-opacity=".5"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></radialGradient>
 <linearGradient id="wetG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1c28"/><stop offset="1" stop-color="#07080c"/></linearGradient></defs>
 <rect x="-200" y="-200" width="1480" height="2400" fill="url(#pbgG)"/>
 <g id="pBok" filter="url(#pdB30)">{pbok}</g>
 <path d="M300 -200 L 780 -200 L 1080 1500 L 0 1500Z" fill="url(#spotP)" id="pSpot"/>
 <rect x="-200" y="1380" width="1480" height="800" fill="url(#wetG)"/>
 {''.join(f'<rect x="{x}" y="1390" width="{w}" height="{rnd(200,500):.0f}" fill="{c}" opacity=".12" filter="url(#pdB30)"/>' for x,w,c in [(rnd(0,1000),rnd(30,80),random.choice(["#ff9a2a","#3a8aff","#ff3a6a","#fff"])) for _ in range(14)])}
</svg></div>
<canvas id="rainP" width="1080" height="1920"></canvas>
<div class="abs" id="boxBig"><img src="assets/box.jpg"><div class="shine" id="boxShine"></div></div>
<div class="abs" id="boxRefl"><img src="assets/box.jpg"></div>
{cards}
</div>'''

# ================= PRICE SCENE (speedometer) =================
ticks=''
import math
for v in range(0,41,2):
    a=math.radians(-225+v/40*270)
    r1=330 if v%10==0 else 350; r2=380
    ticks+=f'<line x1="{540+r1*math.cos(a):.1f}" y1="{760+r1*math.sin(a):.1f}" x2="{540+r2*math.cos(a):.1f}" y2="{760+r2*math.sin(a):.1f}" stroke="{"#ff3a3a" if v>=35 else "#e8f4ff"}" stroke-width="{10 if v%10==0 else 5}"/>'
    if v%10==0:
        ticks+=f'<text x="{540+270*math.cos(a):.1f}" y="{760+270*math.sin(a)+22:.1f}" font-family="Anton" font-size="62" fill="#e8f4ff" text-anchor="middle">{v}</text>'
price=f'''<div class="layer" id="spd"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>
 <radialGradient id="gaugeG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0c1830"/><stop offset=".85" stop-color="#060a14"/><stop offset="1" stop-color="#1a2a48"/></radialGradient>
 <radialGradient id="gglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3ac8ff" stop-opacity=".4"/><stop offset="1" stop-color="#3ac8ff" stop-opacity="0"/></radialGradient>
 <linearGradient id="clusterG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16181f"/><stop offset="1" stop-color="#050507"/></linearGradient>
 <linearGradient id="chromeG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f6f8"/><stop offset=".5" stop-color="#7a7e88"/><stop offset="1" stop-color="#d8dce2"/></linearGradient>
 <filter id="spB4"><feGaussianBlur stdDeviation="4"/></filter></defs>
<g id="spCam">
 <rect x="-200" y="-200" width="1480" height="2400" fill="url(#clusterG)"/>
 <pattern id="carbonP" width="24" height="24" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="#1a1c22"/><rect x="12" y="12" width="12" height="12" fill="#1a1c22"/></pattern>
 <rect x="-200" y="-200" width="1480" height="2400" fill="url(#carbonP)" opacity=".6"/>
 <circle cx="540" cy="760" r="560" fill="url(#gglow)"/>
 <circle cx="540" cy="760" r="430" fill="url(#chromeG)"/><circle cx="540" cy="760" r="405" fill="url(#gaugeG)"/>
 <path id="spArc" d="" stroke="#ff8a2a" stroke-width="22" fill="none" stroke-linecap="round" style="filter:drop-shadow(0 0 12px #ff7a00)"/>
 {ticks}
 <text x="540" y="560" font-family="M" font-weight="900" font-size="36" fill="#6ad8ff" text-anchor="middle" letter-spacing="4">€ · PRIX</text>
 <g id="needle"><path d="M540 760 L 530 760 L 540 400 L 550 760Z" fill="#ff3a3a" style="filter:drop-shadow(0 0 10px #ff2a2a)"/></g>
 <circle cx="540" cy="760" r="54" fill="#22242c" stroke="url(#chromeG)" stroke-width="10"/>
 <rect x="330" y="900" width="420" height="150" rx="20" fill="#05070c" stroke="#2a3a5a" stroke-width="5"/>
 <text x="540" y="1010" font-family="Anton" font-size="110" fill="#1a2030" text-anchor="middle">88,88 €</text>
 <text id="spVal" x="540" y="1010" font-family="Anton" font-size="110" fill="#ffd60a" text-anchor="middle" style="filter:drop-shadow(0 0 12px #ffb000)">00,00 €</text>
 <text x="540" y="1120" font-family="M" font-weight="900" font-size="38" fill="#e8f4ff" text-anchor="middle">avec l'offre de bienvenue</text>
 <g transform="translate(140 300)"><circle r="44" fill="#05070c" stroke="#2a3a5a" stroke-width="4"/><text y="16" font-family="Noto Color Emoji" font-size="44" text-anchor="middle" id="iconFuel">⛽</text></g>
 <g transform="translate(940 300)"><circle r="44" fill="#05070c" stroke="#2a3a5a" stroke-width="4"/><text y="16" font-family="Noto Color Emoji" font-size="44" text-anchor="middle">🔋</text></g>
</g></svg></div>'''

# ================= TILES =================
tiles=''.join(f'<div class="tile" id="tl{r}_{c}" style="left:{c*180}px;top:{r*192}px"></div>' for r in range(10) for c in range(6))

html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}
#carBg,#carF,#chars,#prod,#spd{{transform-origin:0 0}}
.card{{position:absolute;width:290px;height:300px;background:#fff;border-radius:26px;box-shadow:0 18px 36px rgba(0,0,0,.55);overflow:hidden;transform-origin:50% 50%}}
.card img{{position:absolute;left:10px;top:10px;width:270px;height:210px;object-fit:cover;border-radius:18px}}
.card .cl{{position:absolute;left:0;right:0;bottom:12px;text-align:center;font-family:M;font-weight:900;font-size:30px;color:#111;line-height:1.05;padding:0 8px}}
#boxBig{{width:840px;height:582px;border-radius:30px;overflow:hidden;border:10px solid #fff;box-shadow:0 24px 50px rgba(0,0,0,.6);transform-origin:50% 50%}}
#boxBig img{{width:100%;height:100%;object-fit:cover}}
#boxRefl{{width:840px;height:300px;overflow:hidden;opacity:.18;transform-origin:50% 0;-webkit-mask-image:linear-gradient(#000,transparent)}}#boxRefl img{{width:840px;height:582px;transform:scaleY(-1);object-fit:cover}}
.shine{{position:absolute;top:0;width:140px;height:100%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);transform:skewX(-18deg)}}
.tile{{position:absolute;width:180px;height:192px;background:linear-gradient(135deg,#1c1e28,#0a0b10);border:3px solid #ff8a2a;box-sizing:border-box;backface-visibility:hidden;opacity:0}}
#tiles{{perspective:900px}}
#glass,#rainP,#lens,#hl,#sweepL{{position:absolute;left:0;top:0;pointer-events:none}}
#dropRing{{position:absolute;border-radius:50%;pointer-events:none;box-shadow:inset 0 0 40px 10px rgba(255,255,255,.6),inset -30px -40px 60px rgba(0,0,0,.35),0 0 30px rgba(255,255,255,.4);border:4px solid rgba(255,255,255,.5)}}
.bub{{transform-origin:0 100%}}
.bub .bin{{position:relative;background:#fff;border:6px solid #2a1a14;border-radius:50px;padding:12px 28px;font-family:M;font-weight:900;font-size:46px;color:#111;white-space:nowrap;box-shadow:0 10px 24px rgba(0,0,0,.35)}}
#spk{{font-family:M;font-weight:900;font-size:34px;color:#fff;padding:8px 22px;border-radius:30px;white-space:nowrap;border:4px solid #000}}
#grain{{position:absolute;left:0;top:0;width:1080px;height:1920px;mix-blend-mode:overlay;opacity:.15;pointer-events:none}}
#grade{{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}}
#tz{{transform-origin:0 0;width:300px;height:240px;border-radius:26px;overflow:hidden;border:8px solid #fff;box-shadow:0 14px 30px rgba(0,0,0,.45);background:#fff}}
#tz img{{width:100%;height:100%;object-fit:cover}}#tz .lb{{position:absolute;left:0;right:0;bottom:0;background:#fe2c55;color:#fff;font-family:M;font-weight:900;font-size:28px;text-align:center;padding:4px 0}}
#oldFly{{font-family:'Noto Color Emoji';font-size:120px}}
</style><script src="env.js"></script></head><body><div id="stage">
<div class="layer" id="car">
{carBg}
<div class="layer" id="chars">
<div class="layer" id="charL"><svg width="1080" height="1920" viewBox="0 0 1080 1920">{guy}</svg></div>
<div class="layer" id="charG"><svg width="1080" height="1920" viewBox="0 0 1080 1920">{girl}</svg></div>
<div class="layer" id="hearts"></div>
</div>
<canvas id="sweepL" width="1080" height="1920"></canvas>
{carF}
<canvas id="glass" width="1080" height="1920"></canvas>
</div>
{prod}
{price}
<div class="layer" id="tiles">{tiles}</div>
<canvas id="lens" width="1080" height="1920"></canvas>
<div class="abs" id="dropRing"></div>
<canvas id="hl" width="1080" height="1920"></canvas>
<div id="grade"></div>
<div class="abs tt red" id="h0" style="font-size:80px">Grosse merde 💀</div>
<div class="abs tt" id="tape" style="font-size:52px">🩹 Scotché + étincelles ⚡</div>
<div class="abs bub" id="q1"><div class="bin">🎧❓ Un seul écouteur…</div></div>
<div class="abs" id="tz"><img src="assets/box.jpg"><div class="lb">😎 La solution</div></div>
<div class="abs tt blk" id="h2" style="font-size:66px">Sweet Box Mini · 7 en 1</div>
<div class="abs tt" id="qq" style="font-size:150px;padding:10px 40px">❓</div>
<div class="abs chip" id="k1" style="font-size:44px"><div class="i" style="background:#e0f0ff">📱</div>Compatible iOS & Android</div>
<div class="abs tt" id="wow" style="font-size:120px;padding:6px 30px;background:transparent;box-shadow:none">😳</div>
<div class="abs chip" id="k2" style="font-size:44px"><div class="i" style="background:#e0f5e8">🚚</div>Livraison gratuite</div>
<div class="abs chip" id="k3" style="font-size:44px"><div class="i" style="background:#e8eeff">🇫🇷</div>Expédié depuis la France</div>
<div class="abs chip" id="k4" style="font-size:44px"><div class="i" style="background:#fff3c0">📦</div>187 vendus</div>
<div class="abs" id="oldFly">🔌</div>
<div class="abs tt" id="bye" style="font-size:64px">👋 Bye le scotch !</div>
<div class="abs tt" id="link" style="font-size:68px">Le lien est en bas 👇</div>
<div class="abs" id="bar"><div class="in"><div class="cart">🛒<div id="ripple"></div></div><div class="tx">Sweet Box Mini 7 en 1<small>32,99 € avec l'offre de bienvenue</small></div><div class="buy">Acheter</div></div></div>
<div class="abs" id="finger">👆</div>
<canvas id="cv" width="1080" height="1920"></canvas>
<div class="abs" id="flash"></div>
<canvas id="grain" width="540" height="960"></canvas>
<div class="abs" id="spk">👩 ELLE</div>
<div class="abs" id="subs"></div>
<div class="abs disc">32,99 € avec l'offre de bienvenue (nouveaux clients), constaté le 16/12, selon éligibilité. Livraison gratuite, estimée du 21 au 26 déc. Contenu et compatibilité selon la fiche. Lien affilié TikTok Shop.</div>
</div><script src="anim.js"></script></body></html>'''
open('ad.html','w').write(html)
print(len(html))
