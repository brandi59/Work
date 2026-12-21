import math,random
random.seed(1225)
R=random.uniform
VX,VY=540,820
def chalet(side,depth,col,sign,goods):
    # front facade facing center, placed along the perspective
    s=1/(1+depth*0.9);w=420*s;h=380*s
    x=VX+side*(560*s+40)-w/2;y=VY+150*s-h
    gl='' .join(f'<circle class="bl" cx="{x+w*(i+.5)/9:.0f}" cy="{y+6+6*math.sin(i):.0f}" r="{7*s+2:.1f}" fill="{["#ffd060","#ff5050","#60d0ff","#80ff90"][i%4]}"/>' for i in range(9))
    gd=''.join(f'<circle cx="{x+w*(0.2+0.12*i):.0f}" cy="{y+h*0.62:.0f}" r="{16*s:.1f}" fill="{c}" stroke="#2a1608" stroke-width="2"/>' for i,c in enumerate(goods))
    return f'''<g><path d="M{x-24*s:.0f} {y+4} L{x+w/2:.0f} {y-110*s:.0f} L{x+w+24*s:.0f} {y+4}Z" fill="#5a2e16" stroke="#2a1608" stroke-width="4"/>
<path d="M{x-28*s:.0f} {y+2} L{x+w/2:.0f} {y-114*s:.0f} L{x+w+28*s:.0f} {y+2} L{x+w+20*s:.0f} {y-16*s:.0f} Q{x+w*0.75:.0f} {y-60*s:.0f} {x+w/2:.0f} {y-96*s:.0f} Q{x+w*0.25:.0f} {y-60*s:.0f} {x-20*s:.0f} {y-16*s:.0f}Z" fill="#f4f8ff"/>
<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="url(#plank)" stroke="#2a1608" stroke-width="4"/>
<rect x="{x+w*0.08:.0f}" y="{y+h*0.18:.0f}" width="{w*0.84:.0f}" height="{h*0.5:.0f}" fill="url(#warm)" stroke="#2a1608" stroke-width="4"/>
<rect x="{x+w*0.08:.0f}" y="{y+h*0.18:.0f}" width="{w*0.84:.0f}" height="{h*0.08:.0f}" fill="{col}"/>
{''.join(f'<path d="M{x+w*0.08+w*0.84*i/6:.0f} {y+h*0.26:.0f} q{w*0.07:.0f} {h*0.06:.0f} {w*0.14:.0f} 0" fill="{col}"/>' for i in range(6))}
<text x="{x+w/2:.0f}" y="{y+h*0.13:.0f}" text-anchor="middle" font-family="Anton" font-size="{40*s:.0f}" fill="#fff3c0">{sign}</text>
{gd}<rect x="{x:.0f}" y="{y+h*0.68:.0f}" width="{w:.0f}" height="{h*0.08:.0f}" fill="#7a4420" stroke="#2a1608" stroke-width="3"/>{gl}</g>'''
stars=''.join(f'<circle class="st" cx="{R(-200,1280):.0f}" cy="{R(-250,350):.0f}" r="{R(1,3.2):.1f}" fill="#fff"/>' for _ in range(90))
blds=''
for i in range(16):
    x=-260+i*105;h=R(260,520);blds+=f'<rect x="{x}" y="{760-h:.0f}" width="100" height="{h:.0f}" fill="#1a1d3a"/><path d="M{x} {760-h:.0f} L{x+50} {700-h:.0f} L{x+100} {760-h:.0f}Z" fill="#1a1d3a"/>'
    for yy in range(int(790-h),720,55):
        for xx in (x+18,x+58):
            if random.random()<0.55: blds+=f'<rect class="wn" x="{xx}" y="{yy}" width="24" height="32" fill="#ffcf6a" opacity="{R(.5,.95):.2f}"/>'
tree=''
for k in range(7):
    y0=260+k*80;w=60+k*48
    tree+=f'<path d="M540 {y0-60} L{540+w} {y0+70} Q540 {y0+50} {540-w} {y0+70}Z" fill="{"#1d5a32" if k%2 else "#226a3a"}" stroke="#0e2e18" stroke-width="4"/><path d="M{540-w*0.8:.0f} {y0+60} Q540 {y0+40} {540+w*0.8:.0f} {y0+60}" stroke="#f4f8ff" stroke-width="6" opacity=".7" fill="none"/>'
tbl=''.join(f'<circle class="tb" cx="{540+R(-1,1)*(50+((y-220)/560)*330):.0f}" cy="{y:.0f}" r="9" fill="{random.choice(["#ffd060","#ff4a4a","#6ad0ff","#ff8ad0","#fff"])}"/>' for y in [R(240,800) for _ in range(46)])
cob=''
for j in range(14):
    yy=VY+120+ (j**1.7)*14
    cob+=f'<path d="M-400 {yy:.0f} L1480 {yy:.0f}" stroke="#1c1e2e" stroke-width="{2+j*0.4:.1f}" opacity=".55"/>'
for i in range(-12,13):
    cob+=f'<path d="M{VX+i*30} {VY+110} L{VX+i*330} 2400" stroke="#1c1e2e" stroke-width="3" opacity=".45"/>'
gar=''
for k,(y,a) in enumerate([(120,90),(300,70),(470,55)]):
    pts=[(x,y+a*math.sin(math.pi*(x+300)/1680)) for x in range(-300,1400,60)]
    gar+=f'<path d="M{" L".join(f"{x} {yy:.0f}" for x,yy in pts)}" stroke="#141414" stroke-width="4" fill="none"/>'
    gar+=''.join(f'<g class="lc"><circle cx="{x}" cy="{yy+12:.0f}" r="{11-k*2}" fill="{["#ffd060","#ff4a4a","#6ad0ff","#9aff8a"][(i+k)%4]}"/><circle cx="{x}" cy="{yy+12:.0f}" r="{34-k*6}" fill="{["#ffd060","#ff4a4a","#6ad0ff","#9aff8a"][(i+k)%4]}" opacity=".22"/></g>' for i,(x,yy) in enumerate(pts))
people=''
for i,(c,h) in enumerate([("#8a1a2a",1),("#1a3a6a",0.9),("#3a5a2a",1.05),("#5a3a7a",0.95),("#c86a1a",1)]):
    people+=f'<g class="pp" data-i="{i}"><g transform="scale({0.42*h:.2f})"><ellipse cx="0" cy="10" rx="50" ry="10" fill="#000" opacity=".35"/><rect x="-18" y="-120" width="14" height="120" rx="6" fill="#222"/><rect x="4" y="-120" width="14" height="120" rx="6" fill="#222"/><path d="M-40 -110 L40 -110 L34 -260 Q0 -280 -34 -260Z" fill="{c}"/><circle cx="0" cy="-300" r="34" fill="#e8b48a"/><path d="M-36 -306 Q0 -370 36 -306Z" fill="{["#e02a2a","#fff","#2a8a4a","#ffd060","#2a2a8a"][i]}"/><circle cx="0" cy="-352" r="10" fill="#fff"/><rect x="-40" y="-264" width="80" height="16" fill="{["#fff","#e02a2a","#ffd060","#2a8a4a","#fff"][i]}"/></g></g>'
room=f'''<div class="layer" id="rBg"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a24"/><stop offset=".6" stop-color="#1e2350"/><stop offset="1" stop-color="#4a3a6a"/></linearGradient>
<pattern id="plank" width="40" height="400" patternUnits="userSpaceOnUse"><rect width="40" height="400" fill="#8a4e24"/><rect x="38" width="2" height="400" fill="#4a2410"/><path d="M12 0 q4 100 0 200 t 0 200" stroke="#7a4018" stroke-width="2" fill="none"/></pattern>
<linearGradient id="warm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe6a0"/><stop offset="1" stop-color="#ff9a40"/></linearGradient>
<linearGradient id="flr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3a54"/><stop offset="1" stop-color="#22223a"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".7"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>
<radialGradient id="moonG" cx=".5" cy=".5" r=".5"><stop offset=".3" stop-color="#fffbe8"/><stop offset=".45" stop-color="#fff6c8" stop-opacity=".35"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient>
<filter id="bl3"><feGaussianBlur stdDeviation="3"/></filter><filter id="bl8"><feGaussianBlur stdDeviation="8"/></filter></defs>
<rect x="-400" y="-400" width="1880" height="1400" fill="url(#sky)"/>{stars}
<circle cx="860" cy="60" r="160" fill="url(#moonG)"/><circle cx="860" cy="60" r="50" fill="#fffbe8"/>
<g filter="url(#bl3)" id="city">{blds}</g>
<g id="ferris" transform="translate(150 430)" filter="url(#bl3)" opacity=".8"><g id="wheel"><circle r="230" fill="none" stroke="#ff9ad0" stroke-width="6"/>{''.join(f'<path d="M0 0 L{230*math.cos(a*math.pi/6):.0f} {230*math.sin(a*math.pi/6):.0f}" stroke="#ffc0e0" stroke-width="3"/><circle class="fb" cx="{230*math.cos(a*math.pi/6):.0f}" cy="{230*math.sin(a*math.pi/6):.0f}" r="14" fill="#ffd060"/>' for a in range(12))}</g><path d="M-60 330 L0 0 L60 330" stroke="#ffc0e0" stroke-width="8" fill="none"/></g>
<g id="tree" filter="url(#bl3)"><rect x="520" y="820" width="40" height="40" fill="#3a2010"/>{tree}{tbl}<path id="tstar" d="M540 150 L556 196 L604 196 L566 224 L580 270 L540 242 L500 270 L514 224 L476 196 L524 196Z" fill="#ffd060" stroke="#fff3a0" stroke-width="4"/></g>
<path d="M-400 {VY+110} L1480 {VY+110} L1480 2400 L-400 2400Z" fill="url(#flr)"/>
<g id="refl" opacity=".35" filter="url(#bl8)"><ellipse cx="540" cy="1000" rx="200" ry="60" fill="#ffd060"/><ellipse cx="80" cy="1080" rx="160" ry="40" fill="#ff9a40"/><ellipse cx="1000" cy="1080" rx="160" ry="40" fill="#ff9a40"/></g>
{cob}
<g id="crowd">{people}</g>
{chalet(-1,0.9,"#c8102e","VIN CHAUD",["#7a1020","#c8102e","#ffd060"])}{chalet(1,0.9,"#1e6a3a","PAIN D'ÉPICES",["#c88a3a","#a0602a","#e0a050"])}
{chalet(-1,0.25,"#2a5ab0","BOULES",["#ff4a4a","#ffd060","#6ad0ff","#ff8ad0"])}{chalet(1,0.25,"#b02a7a","CRÊPES",["#f0c070","#e0a040","#fff"])}
<g id="steamM" opacity=".6">{''.join(f'<circle cx="{150+i*18}" cy="{700-i*24}" r="{20+i*5}" fill="#fff" opacity=".22" filter="url(#bl8)"/>' for i in range(6))}</g>
<circle cx="120" cy="840" r="220" fill="url(#glow)"/><circle cx="960" cy="840" r="220" fill="url(#glow)"/>
<g id="garl">{gar}</g>
</svg></div>'''
fg=f'''<div class="layer" id="rF"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs><filter id="fB10"><feGaussianBlur stdDeviation="12"/></filter></defs>
<g filter="url(#fB10)">
<g id="fcup">{''.join(f'<circle cx="{x}" cy="{-30+40*math.sin(x/140)}" r="34" fill="{["#ffd060","#ff4a4a","#6ad0ff","#9aff8a"][i%4]}" opacity=".85"/>' for i,x in enumerate(range(-200,1300,150)))}</g>
<g id="crois"><path d="M-200 1820 L1300 1820 L1300 2100 L-200 2100Z" fill="#f4f8ff"/>{''.join(f'<rect x="{x}" y="1700" width="34" height="200" rx="8" fill="#6a3a18"/><ellipse cx="{x+17}" cy="1700" rx="30" ry="14" fill="#fff"/>' for x in range(-150,1300,130))}<rect x="-200" y="1740" width="1500" height="26" fill="#6a3a18"/><path d="M-200 1740 q 60 -18 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0" fill="#fff"/></g>
</g></svg></div>'''
SAND='<g></g>'
PUMP='<g><image href="assets/coffret.png" x="-150" y="-300" width="300" height="312"/></g>'
SER='''<g transform="rotate(-8) translate(0 -150)"><rect x="-150" y="-80" width="300" height="160" rx="14" fill="#c7a46a" stroke="#5a4020" stroke-width="6"/><rect x="-136" y="-66" width="272" height="132" rx="8" fill="none" stroke="#8a6a3a" stroke-width="3"/><circle cx="-70" cy="0" r="44" fill="#e8d0a0" stroke="#8a6a3a" stroke-width="4"/><text x="-70" y="18" text-anchor="middle" font-family="Anton" font-size="52" fill="#6a4a20">10</text><text x="70" y="-14" text-anchor="middle" font-family="Anton" font-size="44" fill="#6a4a20">10 €</text><text x="70" y="40" text-anchor="middle" font-family="Anton" font-size="26" fill="#6a4a20">EURO</text><path d="M20 30 q20 -14 40 0 t40 0" stroke="#8a6a3a" stroke-width="3" fill="none"/></g>'''
