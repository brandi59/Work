"""Décors détaillés de l'histoire (pycairo) : maison dans la forêt, grenier encombré, salon ancien,
couloir, chambre à l'aube. Les parties fixes sont dessinées une fois puis mises en cache (surfaces
plus grandes que l'écran pour permettre travellings et parallaxe). Effets animés : pluie, éclairs,
nuages, bokeh, portraits dont les yeux s'allument, horloge à balancier, toiles d'araignée.
"""
import math, random
import cairo
import numpy as np
from personnages import OUT, ell, shade, fill_outline, glow

W, H = 1080, 1920
M = 80                                    # marge des décors en cache
_CACHE = {}


def cache(cle, fn, w=W + 2 * M, h=H + 2 * M):
    if cle not in _CACHE:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.translate(M, M); fn(c); s.flush()
        _CACHE[cle] = s
    return _CACHE[cle]

def poser(c, cle, fn, dx=0.0, dy=0.0, a=1.0):
    c.set_source_surface(cache(cle, fn), -M + dx, -M + dy)
    c.paint_with_alpha(a) if a < 1 else c.paint()

def lueur(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.4, *col, a * 0.4); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def degrade(c, haut, bas, y0=-M, y1=H + M, x0=-M, x1=W + M):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *haut); g.add_color_stop_rgb(1, *bas)
    c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()

def bois(c, x, y, w, h, base, seed, sens=0, planches=6, nuance=0.25):
    """Surface en planches de bois avec veinage. sens 0 = planches verticales, 1 = horizontales."""
    rnd = random.Random(seed)
    c.save(); c.rectangle(x, y, w, h); c.clip()
    n = planches; L = (w if sens == 0 else h) / n
    for i in range(n):
        k = 1 + rnd.uniform(-nuance, nuance)
        col = tuple(min(1, v * k) for v in base)
        if sens == 0: c.rectangle(x + i * L, y, L, h); g = cairo.LinearGradient(x + i * L, 0, x + (i + 1) * L, 0)
        else: c.rectangle(x, y + i * L, w, L); g = cairo.LinearGradient(0, y + i * L, 0, y + (i + 1) * L)
        g.add_color_stop_rgb(0, *[v * 0.7 for v in col]); g.add_color_stop_rgb(0.5, *col); g.add_color_stop_rgb(1, *[v * 0.6 for v in col])
        c.set_source(g); c.fill()
        c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(1.4)
        for _ in range(int(L / 9)):
            if sens == 0:
                xx = x + i * L + rnd.uniform(3, L - 3); c.move_to(xx, y)
                c.curve_to(xx + rnd.uniform(-6, 6), y + h * 0.3, xx + rnd.uniform(-6, 6), y + h * 0.7, xx + rnd.uniform(-4, 4), y + h)
            else:
                yy = y + i * L + rnd.uniform(3, L - 3); c.move_to(x, yy)
                c.curve_to(x + w * 0.3, yy + rnd.uniform(-5, 5), x + w * 0.7, yy + rnd.uniform(-5, 5), x + w, yy + rnd.uniform(-3, 3))
            c.stroke()
        for _ in range(rnd.randint(0, 2)):  # nœuds
            kx = x + (i + 0.5) * L if sens == 0 else rnd.uniform(x, x + w)
            ky = rnd.uniform(y, y + h) if sens == 0 else y + (i + 0.5) * L
            for r in (10, 6, 3):
                ell(c, kx, ky, r * 1.6, r); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
        c.set_source_rgba(0, 0, 0, 0.7); c.set_line_width(3)
        if sens == 0: c.move_to(x + i * L, y); c.line_to(x + i * L, y + h)
        else: c.move_to(x, y + i * L); c.line_to(x + w, y + i * L)
        c.stroke()
    c.restore()

def papier_peint(c, x, y, w, h, fond, motif, seed=0):
    """Papier peint damassé (motif fleuri répété) usé, avec taches."""
    c.save(); c.rectangle(x, y, w, h); c.clip()
    c.set_source_rgb(*fond); c.paint()
    for j in range(int(h / 150) + 2):
        for i in range(int(w / 120) + 2):
            cx, cy = x + i * 120 + (60 if j % 2 else 0), y + j * 150
            c.save(); c.translate(cx, cy)
            c.set_source_rgba(*motif, 0.55)
            for s in (-1, 1):
                c.move_to(0, -50); c.curve_to(s * 40, -40, s * 40, 0, 0, 10); c.curve_to(s * 30, 5, s * 35, 40, 0, 55)
                c.curve_to(s * 12, 30, s * 8, -10, 0, -50); c.fill()
            ell(c, 0, 0, 8, 12); c.fill()
            c.restore()
    rnd = random.Random(seed)
    for _ in range(14):  # taches d'humidité
        xx, yy, r = rnd.uniform(x, x + w), rnd.uniform(y, y + h), rnd.uniform(40, 160)
        g = cairo.RadialGradient(xx, yy, 0, xx, yy, r)
        g.add_color_stop_rgba(0, 0.1, 0.06, 0.02, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()
    for _ in range(4):  # papier qui se décolle
        xx = rnd.uniform(x, x + w); yy = rnd.uniform(y, y + h * 0.5)
        c.move_to(xx, yy); c.line_to(xx + 40, yy); c.line_to(xx + 30, yy + 70); c.close_path()
        c.set_source_rgba(0, 0, 0, 0.45); c.fill()
    c.restore()

def cadre(c, x, y, w, h, contenu=None, or_=(0.6, 0.45, 0.2)):
    c.rectangle(x - 18, y - 18, w + 36, h + 36)
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgb(0, *[min(1, v * 1.3) for v in or_]); g.add_color_stop_rgb(0.5, *[v * 0.5 for v in or_]); g.add_color_stop_rgb(1, *or_)
    c.set_source(g); fill_outline(c, 3)
    c.rectangle(x - 6, y - 6, w + 12, h + 12); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(4); c.stroke()
    c.save(); c.rectangle(x, y, w, h); c.clip()
    if contenu: contenu(c)
    c.restore()

def ancetre(c, x, y, w, h, seed):
    """Portrait d'ancêtre peint à l'huile, sombre."""
    rnd = random.Random(seed)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, 0.18, 0.14, 0.1); g.add_color_stop_rgb(1, 0.05, 0.04, 0.03)
    c.set_source(g); c.rectangle(x, y, w, h); c.fill()
    cx = x + w / 2
    c.move_to(cx - w * 0.45, y + h); c.curve_to(cx - w * 0.4, y + h * 0.62, cx + w * 0.4, y + h * 0.62, cx + w * 0.45, y + h)
    c.set_source_rgb(0.06, 0.05, 0.05); c.fill()
    ell(c, cx, y + h * 0.42, w * 0.2, h * 0.17); c.set_source_rgb(0.55, 0.45, 0.38); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.07)
    if rnd.random() < 0.5:
        c.move_to(cx - w * 0.22, y + h * 0.35); c.curve_to(cx - w * 0.25, y + h * 0.15, cx + w * 0.25, y + h * 0.15, cx + w * 0.22, y + h * 0.35)
        c.line_to(cx + w * 0.25, y + h * 0.6); c.line_to(cx + w * 0.2, y + h * 0.4); c.line_to(cx - w * 0.2, y + h * 0.4); c.line_to(cx - w * 0.25, y + h * 0.6); c.fill()
    else:
        c.rectangle(cx - w * 0.2, y + h * 0.16, w * 0.4, h * 0.14); c.fill(); c.rectangle(cx - w * 0.3, y + h * 0.28, w * 0.6, h * 0.03); c.fill()
    c.set_source_rgba(0, 0, 0, 0.7)
    for s in (-1, 1): ell(c, cx + s * w * 0.07, y + h * 0.42, w * 0.035, h * 0.018); c.fill()
    c.set_source_rgba(1, 0.95, 0.8, 0.06); c.move_to(x, y); c.line_to(x + w * 0.5, y); c.line_to(x, y + h * 0.4); c.fill()

def yeux_portrait(c, x, y, w, h, k, t):
    """Les yeux du portrait s'allument (k ∈ [0,1])."""
    if k <= 0: return
    cx = x + w / 2
    for s in (-1, 1):
        lueur(c, cx + s * w * 0.07, y + h * 0.42, w * 0.18, (1, 0.05, 0.05), 0.8 * k)
        c.set_source_rgba(1, 0.4, 0.3, k); ell(c, cx + s * w * 0.07 + 2 * math.sin(t * 2), y + h * 0.42, w * 0.025, h * 0.012); c.fill()

def toile(c, x, y, r, sens=(1, 1), a=0.35):
    c.save(); c.translate(x, y); c.scale(*sens)
    c.set_source_rgba(0.85, 0.85, 0.9, a); c.set_line_width(1.5)
    for k in range(7):
        ang = k * (math.pi / 2) / 6
        c.move_to(0, 0); c.line_to(r * math.cos(ang), r * math.sin(ang)); c.stroke()
    for j in range(1, 7):
        rr = r * j / 7
        for k in range(6):
            a0, a1 = k * (math.pi / 2) / 6, (k + 1) * (math.pi / 2) / 6
            c.move_to(rr * math.cos(a0), rr * math.sin(a0))
            am = (a0 + a1) / 2
            c.curve_to(rr * 0.85 * math.cos(am), rr * 0.85 * math.sin(am), rr * 0.85 * math.cos(am), rr * 0.85 * math.sin(am), rr * math.cos(a1), rr * math.sin(a1))
            c.stroke()
    c.restore()


# ===================================================================== MAISON DANS LA FORÊT
def _foret_loin(c):
    for i, (y_, col, hmin, hmax) in enumerate(((1080, (0.07, 0.07, 0.17), 150, 300), (1170, (0.045, 0.045, 0.11), 220, 420))):
        rnd = random.Random(10 + i); x = -M - 40
        c.set_source_rgb(*col); c.move_to(-M, 1600)
        while x < W + M + 60:
            hh = rnd.uniform(hmin, hmax); ww = rnd.uniform(30, 55)
            c.line_to(x, y_)
            for k in range(5):  # sapin en étages
                yy = y_ - hh * k / 5; c.line_to(x + ww * (k / 5) * 0.5, yy - hh / 10); c.line_to(x + ww * (0.25 + k / 10), yy - hh / 5)
            c.line_to(x + ww / 2, y_ - hh)
            for k in range(5, 0, -1):
                yy = y_ - hh * k / 5; c.line_to(x + ww - ww * (0.25 + k / 10) + ww / 2, yy - hh / 5); c.line_to(x + ww, yy - hh / 10)
            c.line_to(x + ww * 1.5, y_); x += rnd.uniform(40, 80)
        c.line_to(W + M, 1600); c.close_path(); c.fill()

def _maison(c):
    base = (0.11, 0.08, 0.09)
    c.save()
    # corps + bardage horizontal
    c.rectangle(270, 1060, 540, 400); c.clip()
    bois(c, 270, 1060, 540, 400, base, 7, sens=1, planches=16, nuance=0.15)
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.35); c.rectangle(270, 1060, 540, 400); c.fill()
    # toit en bardeaux
    c.move_to(220, 1075); c.line_to(540, 850); c.line_to(860, 1075); c.close_path()
    c.set_source_rgb(0.05, 0.04, 0.05); c.fill()
    c.save(); c.move_to(220, 1075); c.line_to(540, 850); c.line_to(860, 1075); c.close_path(); c.clip()
    rnd = random.Random(2)
    for j in range(12):
        yy = 860 + j * 19
        for i in range(-2, 30):
            xx = 200 + i * 30 + (15 if j % 2 else 0)
            c.rectangle(xx, yy, 28, 18); c.set_source_rgb(*[v * rnd.uniform(0.7, 1.3) for v in (0.08, 0.06, 0.07)]); c.fill()
    c.restore()
    c.set_source_rgb(0.02, 0.02, 0.02); c.set_line_width(10); c.move_to(220, 1075); c.line_to(540, 850); c.line_to(860, 1075); c.stroke()
    # cheminée en briques
    c.rectangle(660, 880, 60, 150); c.set_source_rgb(0.18, 0.08, 0.07); c.fill()
    c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(2)
    for j in range(10):
        c.move_to(660, 880 + j * 15); c.line_to(720, 880 + j * 15); c.stroke()
    # fenêtre du grenier (ronde)
    c.arc(540, 980, 42, 0, 2 * math.pi); c.set_source_rgb(0.03, 0.03, 0.05); c.fill_preserve(); c.set_source_rgb(0.02, 0.02, 0.02); c.set_line_width(8); c.stroke()
    # porche
    c.move_to(420, 1290); c.line_to(660, 1290); c.line_to(700, 1250); c.line_to(380, 1250); c.close_path(); c.set_source_rgb(0.04, 0.03, 0.04); c.fill()
    for x in (400, 680):
        c.rectangle(x - 8, 1290, 16, 170); c.set_source_rgb(0.06, 0.05, 0.05); c.fill()
    c.rectangle(500, 1320, 80, 140); c.set_source_rgb(0.03, 0.02, 0.02); c.fill()
    c.arc(566, 1395, 5, 0, 2 * math.pi); c.set_source_rgb(0.5, 0.4, 0.2); c.fill()
    for i in range(4):  # marches
        c.rectangle(470 - i * 10, 1460 + i * 14, 140 + i * 20, 14); c.set_source_rgb(0.07 - i * 0.01, 0.05, 0.05); c.fill()
    # rocking-chair sur le porche
    c.set_source_rgb(0.02, 0.02, 0.02); c.set_line_width(6)
    c.move_to(615, 1370); c.line_to(625, 1440); c.move_to(650, 1370); c.line_to(655, 1440); c.move_to(605, 1450); c.curve_to(630, 1460, 650, 1460, 675, 1445); c.stroke()
    c.rectangle(612, 1330, 44, 40); c.stroke()
    # clôture penchée
    rnd = random.Random(5)
    c.set_source_rgb(0.03, 0.03, 0.04)
    for i in range(16):
        x = -40 + i * 75 + rnd.uniform(-6, 6); hh = rnd.uniform(90, 140); ang = rnd.uniform(-0.12, 0.12)
        if 330 < x < 760: continue
        c.save(); c.translate(x, 1560); c.rotate(ang)
        c.move_to(-11, 0); c.line_to(-11, -hh); c.line_to(0, -hh - 18); c.line_to(11, -hh); c.line_to(11, 0); c.fill(); c.restore()
    c.rectangle(-M, 1490, 410, 12); c.rectangle(770, 1490, 400, 12); c.rectangle(-M, 1530, 410, 10); c.rectangle(770, 1530, 400, 10); c.fill()
    # boîte aux lettres + puits
    c.rectangle(860, 1440, 12, 150); c.fill(); c.rectangle(830, 1410, 75, 40); c.fill()

def _sol_nuit(c):
    g = cairo.LinearGradient(0, 1440, 0, H + M)
    g.add_color_stop_rgb(0, 0.05, 0.05, 0.09); g.add_color_stop_rgb(1, 0.0, 0.0, 0.01)
    c.set_source(g); c.rectangle(-M, 1440, W + 2 * M, H); c.fill()
    c.move_to(470, 1515); c.line_to(610, 1515); c.line_to(820, H + M); c.line_to(260, H + M); c.close_path()  # chemin de terre
    c.set_source_rgba(0.09, 0.08, 0.1, 0.8); c.fill()
    rnd = random.Random(8)
    for _ in range(110):  # pierres / touffes
        x, y = rnd.uniform(-M, W + M), rnd.uniform(1500, H + M)
        s = 0.5 + (y - 1500) / 400
        ell(c, x, y, 9 * s, 4 * s); c.set_source_rgba(0.12, 0.12, 0.16, 0.7); c.fill()

def maison_nuit(c, t, cam_y=0.0, eclair=0.0):
    """Extérieur nuit, en couches (ciel, lune, forêts, maison, sol)."""
    degrade(c, (0.02, 0.02, 0.07), (0.13, 0.09, 0.24), -M, 1300)
    rnd = random.Random(2)
    for _ in range(120):
        x, y = rnd.uniform(-M, W + M), rnd.uniform(-M, 1100); p = max(0, math.sin(t * rnd.uniform(1, 3) + rnd.uniform(0, 6)))
        c.set_source_rgba(1, 1, 1, 0.15 + 0.6 * p ** 3); c.arc(x, y, rnd.uniform(0.8, 2.4), 0, 2 * math.pi); c.fill()
    lueur(c, 790, 380, 560, (0.55, 0.65, 1), 0.35)
    c.set_source_rgb(0.9, 0.92, 1); c.arc(790, 380, 125, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.5, 0.55, 0.7, 0.25)
    for dx, dy, r in ((-40, -20, 28), (30, 40, 20), (20, -50, 14), (-60, 50, 12)): c.arc(790 + dx, 380 + dy, r, 0, 2 * math.pi); c.fill()
    nuages(c, t, 160, 600, (0.25, 0.25, 0.4), 0.8, vit=25)
    if eclair > 0:
        c.set_source_rgba(0.75, 0.8, 1, 0.55 * eclair); c.paint()
    poser(c, "foret_loin", _foret_loin, dx=-t * 4, dy=cam_y * 0.3)
    poser(c, "maison", _maison, dy=cam_y * 0.6)
    poser(c, "sol_nuit", _sol_nuit, dy=cam_y * 0.8)

def fenetres_maison(c, t, cam_y=0.0, rouge=0.0):
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7)
    for wx, wy, on in ((330, 1150, 1), (630, 1150, 0)):
        wy += cam_y * 0.6
        col = (1, 0.72 - 0.5 * rouge, 0.35 - 0.25 * rouge)
        if on: lueur(c, wx + 45, wy + 55, 300, col, 0.5 * fl)
        c.set_source_rgb(*(col if on else (0.06, 0.05, 0.1))); c.rectangle(wx, wy, 90, 110); c.fill()
        if on:  # silhouette dans la fenêtre
            c.set_source_rgba(0.1, 0.05, 0.05, 0.85); c.arc(wx + 50, wy + 55, 16, 0, 2 * math.pi); c.fill()
            c.rectangle(wx + 30, wy + 70, 40, 40); c.fill()
        c.set_source_rgb(0.02, 0.02, 0.02); c.rectangle(wx + 42, wy, 6, 110); c.rectangle(wx, wy + 52, 90, 6); c.fill()
        c.set_line_width(8); c.rectangle(wx, wy, 90, 110); c.stroke()
    lueur(c, 375, 1500 + cam_y * 0.8, 220, (1, 0.7, 0.35), 0.18 * fl)  # lumière au sol


def nuages(c, t, y0, h, col, a, vit=20):
    from ambiance import brouillard
    brouillard(c, y0, h, col, t, a=a, vit=vit, seed=31)

def pluie(c, t, k=1.0, ang=0.18, seed=0, y_sol=None):
    """Pluie : traits fins en 2 profondeurs + éclaboussures au sol."""
    if k <= 0: return
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for couche, (n, vit, L, lw, a) in enumerate(((140, 2300, 55, 1.4, 0.25), (45, 3200, 110, 2.6, 0.35))):
        rnd = random.Random(seed + couche)
        c.set_line_width(lw); c.set_source_rgba(0.75, 0.8, 1, a * k)
        for _ in range(n):
            x0, y0 = rnd.uniform(-200, W + 200), rnd.uniform(0, H + 200)
            y = (y0 + t * vit) % (H + 200) - 100; x = x0 - y * math.tan(ang) * 0.3
            c.move_to(x, y); c.line_to(x - L * math.sin(ang), y - L * math.cos(ang))
        c.stroke()
    if y_sol is not None:
        rnd = random.Random(seed + 9)
        for i in range(40):
            p = (t * 3 + rnd.random()) % 1; x = rnd.uniform(0, W); y = y_sol + rnd.uniform(0, H - y_sol)
            c.set_source_rgba(0.8, 0.85, 1, 0.35 * (1 - p) * k); c.set_line_width(1.5)
            c.save(); c.translate(x, y); c.scale(1, 0.3); c.arc(0, 0, 4 + 14 * p, 0, 2 * math.pi); c.restore(); c.stroke()
    c.restore()

def eclair_flash(t, instants):
    """Intensité d'un flash d'orage (double flash) aux instants donnés."""
    k = 0.0
    for ti in instants:
        d = t - ti
        if 0 <= d < 0.6:
            k = max(k, math.exp(-d * 9) + 0.6 * math.exp(-max(0, d - 0.15) * 12) * (d > 0.15))
    return min(1, k)

def eclair_ciel(c, x, y0, y1, t, seed, a):
    if a <= 0.05: return
    rnd = random.Random(seed)
    pts = [(x, y0)]
    for i in range(1, 9):
        pts.append((x + rnd.uniform(-60, 60), y0 + (y1 - y0) * i / 8))
    for lw, aa, col in ((26, 0.15, (0.6, 0.7, 1)), (10, 0.4, (0.8, 0.85, 1)), (3, 1, (1, 1, 1))):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*col, aa * a); c.set_line_width(lw); c.stroke()


# ===================================================================== GRENIER
def _grenier(c):
    bois(c, -M, -M, W + 2 * M, 1500 + M, (0.2, 0.12, 0.07), 3, sens=0, planches=11)
    c.set_source_rgba(0, 0, 0, 0.3); c.paint()
    # charpente
    c.set_source_rgb(0.06, 0.035, 0.02)
    for (x0, y0, x1, y1, w) in ((-M, 560, 560, 120, 80), (560, 120, W + M, 560, 80), (-M, 320, W + M, 320, 55), (300, 320, 300, 1500, 40), (820, 320, 820, 1500, 40)):
        c.set_line_width(w); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    c.set_source_rgba(1, 0.8, 0.6, 0.08); c.set_line_width(6)
    c.move_to(-M, 530); c.line_to(560, 90); c.stroke()
    # lucarne ronde
    lueur(c, 860, 360, 160, (0.6, 0.7, 1), 0.45)
    c.set_source_rgb(0.6, 0.7, 0.95); c.arc(860, 360, 72, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.03, 0.02); c.set_line_width(12); c.arc(860, 360, 72, 0, 2 * math.pi); c.stroke()
    c.move_to(790, 360); c.line_to(930, 360); c.move_to(860, 290); c.line_to(860, 430); c.stroke()
    # bric-à-brac : malles, chaise renversée, mannequin, drap, cadres
    c.rectangle(40, 1250, 250, 200); c.set_source_rgb(0.12, 0.07, 0.05); fill_outline(c, 4)
    c.rectangle(40, 1250, 250, 40); c.set_source_rgb(0.18, 0.1, 0.06); fill_outline(c, 4)
    for x in (70, 250): c.rectangle(x, 1250, 14, 200); c.set_source_rgb(0.3, 0.25, 0.15); c.fill()
    c.rectangle(80, 1130, 180, 120); c.set_source_rgb(0.1, 0.06, 0.04); fill_outline(c, 4)
    # mannequin de couture
    c.set_source_rgb(0.25, 0.2, 0.17); c.move_to(880, 1000); c.curve_to(820, 1020, 820, 1180, 860, 1240)
    c.line_to(960, 1240); c.curve_to(1000, 1180, 1000, 1020, 940, 1000); c.close_path(); fill_outline(c, 4)
    c.rectangle(904, 960, 12, 40); c.fill(); c.rectangle(904, 1240, 12, 200); c.set_source_rgb(0.06, 0.04, 0.03); c.fill()
    for dx in (-60, 0, 60): c.move_to(910, 1440); c.line_to(910 + dx, 1490); c.set_line_width(8); c.stroke()
    # drap qui recouvre un meuble
    c.move_to(560, 1500); c.curve_to(560, 1200, 600, 1080, 680, 1060); c.curve_to(760, 1080, 790, 1200, 800, 1500); c.close_path()
    g = cairo.LinearGradient(560, 0, 800, 0); g.add_color_stop_rgb(0, 0.35, 0.35, 0.4); g.add_color_stop_rgb(0.6, 0.55, 0.55, 0.6); g.add_color_stop_rgb(1, 0.25, 0.25, 0.3)
    c.set_source(g); fill_outline(c, 3)
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k in range(4): c.move_to(600 + k * 45, 1500); c.curve_to(610 + k * 40, 1300, 640 + k * 25, 1150, 670 + k * 8, 1080); c.stroke()
    # tableaux posés contre le mur
    cadre(c, 380, 1270, 130, 170, lambda cc: ancetre(cc, 380, 1270, 130, 170, 3))
    # toiles d'araignée
    toile(c, -M + 80, 360, 230); toile(c, W + M - 80, 340, 210, (-1, 1)); toile(c, 300, 340, 120, (1, 1), 0.25)
    # plancher
    bois(c, -M, 1500, W + 2 * M, H + M - 1500, (0.13, 0.08, 0.05), 9, sens=1, planches=6)
    c.set_source_rgba(0, 0, 0, 0.35); c.rectangle(-M, 1500, W + 2 * M, H); c.fill()
    # trappe ouverte + échelle
    c.rectangle(110, 1560, 330, 200); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
    c.set_source_rgb(0.2, 0.12, 0.07)
    for x in (170, 380): c.rectangle(x, 1560, 22, 360); c.fill()
    for j in range(6): c.rectangle(170, 1600 + j * 60, 232, 14); c.fill()

def grenier(c, t, dx=0, dy=0, lum=1.0):
    poser(c, "grenier", _grenier, dx, dy)
    g = cairo.LinearGradient(860, 360, 400, 1500)
    g.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.25 * lum); g.add_color_stop_rgba(1, 0.7, 0.8, 1, 0)
    c.set_source(g); c.move_to(800 + dx, 330 + dy); c.line_to(920 + dx, 390 + dy); c.line_to(720 + dx, 1650 + dy); c.line_to(260 + dx, 1550 + dy); c.close_path(); c.fill()
    rnd = random.Random(4)
    for _ in range(70):  # poussière dans le rayon
        u = rnd.random(); x = 860 + (480 - 860) * u + rnd.uniform(-140, 140) + dx; y = 360 + 1200 * u + 40 * math.sin(t * 0.8 + u * 9) + dy
        c.set_source_rgba(1, 1, 1, 0.3 * max(0, math.sin(t * 1.5 + u * 20))); c.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi); c.fill()
    # la toile bouge un peu au courant d'air
    c.save(); c.translate(dx, dy)
    c.set_source_rgba(0.85, 0.85, 0.9, 0.3); c.set_line_width(1.5)
    sw = 18 * math.sin(t * 1.3)
    c.move_to(410, 330); c.curve_to(420 + sw, 420, 400 + sw, 480, 430 + sw * 1.4, 560); c.stroke()
    c.arc(430 + sw * 1.4, 568, 9, 0, 2 * math.pi); c.set_source_rgb(0.02, 0.02, 0.02); c.fill()
    c.restore()


# ===================================================================== SALON
PORTRAITS = [(110, 520, 150, 200), (820, 500, 160, 210), (380, 470, 110, 140)]

def _salon(c):
    papier_peint(c, -M, -M, W + 2 * M, 1280 + M, (0.16, 0.05, 0.07), (0.3, 0.1, 0.12), seed=1)
    bois(c, -M, 1100, W + 2 * M, 180, (0.18, 0.09, 0.05), 4, sens=0, planches=14)  # lambris
    c.rectangle(-M, 1090, W + 2 * M, 18); c.set_source_rgb(0.08, 0.04, 0.02); c.fill()
    for (x, y, w, h), sd in zip(PORTRAITS, (1, 2, 4)):
        cadre(c, x, y, w, h, lambda cc, x=x, y=y, w=w, h=h, sd=sd: ancetre(cc, x, y, w, h, sd))
    # horloge comtoise (caisse)
    c.rectangle(890, 760, 130, 520); g = cairo.LinearGradient(890, 0, 1020, 0)
    g.add_color_stop_rgb(0, 0.12, 0.06, 0.03); g.add_color_stop_rgb(0.5, 0.25, 0.13, 0.06); g.add_color_stop_rgb(1, 0.1, 0.05, 0.02)
    c.set_source(g); fill_outline(c, 4)
    c.arc(955, 830, 52, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.8, 0.65); fill_outline(c, 4)
    c.rectangle(915, 920, 80, 280); c.set_source_rgb(0.04, 0.02, 0.01); fill_outline(c, 3)
    # cheminée + manteau
    c.rectangle(380, 900, 330, 380); c.set_source_rgb(0.2, 0.18, 0.17); fill_outline(c, 4)
    c.rectangle(350, 880, 390, 40); c.set_source_rgb(0.12, 0.07, 0.04); fill_outline(c, 4)
    c.move_to(440, 1280); c.line_to(440, 1060); c.curve_to(440, 990, 650, 990, 650, 1060); c.line_to(650, 1280); c.close_path()
    c.set_source_rgb(0.02, 0.01, 0.01); c.fill()
    for x in (410, 700): c.rectangle(x - 12, 840, 24, 40); c.set_source_rgb(0.85, 0.8, 0.7); c.fill()  # bougies éteintes
    # plancher + tapis
    bois(c, -M, 1280, W + 2 * M, H + M - 1280, (0.12, 0.07, 0.04), 6, sens=1, planches=7)
    c.move_to(80, 1420); c.line_to(1000, 1420); c.line_to(1160, 1900); c.line_to(-80, 1900); c.close_path()
    c.set_source_rgb(0.3, 0.06, 0.07); c.fill_preserve(); c.set_source_rgb(0.55, 0.4, 0.15); c.set_line_width(10); c.stroke()
    c.set_source_rgba(0.6, 0.45, 0.2, 0.5); c.set_line_width(5)
    c.move_to(140, 1470); c.line_to(940, 1470); c.line_to(1070, 1850); c.line_to(10, 1850); c.close_path(); c.stroke()
    # fauteuil à gauche
    c.move_to(-40, 1500); c.curve_to(-40, 1180, 60, 1150, 120, 1160); c.curve_to(200, 1170, 230, 1300, 220, 1500); c.close_path()
    c.set_source_rgb(0.22, 0.05, 0.07); fill_outline(c, 4)
    c.rectangle(-40, 1380, 290, 120); c.set_source_rgb(0.18, 0.04, 0.05); fill_outline(c, 4)

def salon(c, t, dx=0, dy=0):
    poser(c, "salon", _salon, dx, dy)
    # balancier de l'horloge
    c.save(); c.translate(955 + dx, 925 + dy); c.rotate(0.22 * math.sin(t * math.pi))
    c.set_source_rgb(0.7, 0.55, 0.25); c.set_line_width(5); c.move_to(0, 0); c.line_to(0, 200); c.stroke()
    c.arc(0, 215, 24, 0, 2 * math.pi); c.fill(); c.restore()
    c.save(); c.translate(955 + dx, 830 + dy); c.set_source_rgb(0.05, 0.03, 0.02); c.set_line_width(4)  # aiguilles 3h17
    c.move_to(0, 0); c.line_to(30, 0); c.move_to(0, 0); c.line_to(17, 40); c.stroke(); c.restore()


# ===================================================================== COULOIR
def _couloir(c):
    papier_peint(c, -M, -M, W + 2 * M, 1450 + M, (0.06, 0.07, 0.12), (0.12, 0.14, 0.22), seed=3)
    # perspective : murs latéraux plus sombres
    for s in (-1, 1):
        x0 = 0 if s < 0 else W
        c.move_to(x0 - s * M, -M); c.line_to(540 + s * 330, 420); c.line_to(540 + s * 330, 1520); c.line_to(x0 - s * M, H + M); c.close_path()
        c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    for s in (-1, 1):  # cadres sur les murs latéraux (en fuite)
        for k, (yy, hh) in enumerate(((560, 220), (640, 150))):
            xa = 540 + s * (480 - k * 90); xb = 540 + s * (400 - k * 90)
            c.move_to(xa, yy); c.line_to(xb, yy + 20); c.line_to(xb, yy + hh - 10); c.line_to(xa, yy + hh + 10); c.close_path()
            c.set_source_rgb(0.4, 0.3, 0.12); fill_outline(c, 3)
        c.move_to(540 + s * 520, 900); c.line_to(540 + s * 440, 920); c.line_to(540 + s * 440, 1500); c.line_to(540 + s * 520, 1560); c.close_path()
        c.set_source_rgb(0.08, 0.05, 0.04); fill_outline(c, 3)  # portes latérales
    # console + lampe éteinte + vase
    c.rectangle(110, 1300, 150, 30); c.set_source_rgb(0.15, 0.08, 0.04); fill_outline(c, 3)
    for x in (125, 245): c.rectangle(x - 6, 1330, 12, 170); c.set_source_rgb(0.1, 0.05, 0.03); c.fill()
    c.move_to(150, 1300); c.curve_to(130, 1240, 170, 1220, 160, 1180); c.line_to(200, 1180); c.curve_to(190, 1220, 230, 1240, 210, 1300)
    c.set_source_rgb(0.3, 0.32, 0.4); fill_outline(c, 3)
    for k in range(4):
        c.move_to(180, 1180); c.line_to(150 + k * 20, 1100); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(3); c.stroke()
    # sol + tapis en perspective
    g = cairo.LinearGradient(0, 1450, 0, H + M)
    g.add_color_stop_rgb(0, 0.09, 0.05, 0.03); g.add_color_stop_rgb(1, 0.02, 0.01, 0.01)
    c.set_source(g); c.rectangle(-M, 1450, W + 2 * M, H); c.fill()
    c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(3)
    for k in range(-8, 10): c.move_to(540 + k * 60, 1450); c.line_to(540 + k * 260, H + M); c.stroke()
    c.move_to(400, 1500); c.line_to(680, 1500); c.line_to(900, H + M); c.line_to(180, H + M); c.close_path()
    c.set_source_rgb(0.22, 0.05, 0.06); c.fill_preserve(); c.set_source_rgb(0.5, 0.35, 0.15); c.set_line_width(6); c.stroke()

def couloir(c, t, dx=0, dy=0):
    poser(c, "couloir", _couloir, dx, dy)


# ===================================================================== CHAMBRE À L'AUBE
def _chambre(c):
    papier_peint(c, -M, -M, W + 2 * M, 1450 + M, (0.16, 0.17, 0.27), (0.22, 0.24, 0.36), seed=5)
    # fenêtre
    c.rectangle(540, 300, 420, 600)
    g = cairo.LinearGradient(0, 300, 0, 900)
    g.add_color_stop_rgb(0, 0.45, 0.5, 0.8); g.add_color_stop_rgb(0.6, 0.95, 0.65, 0.6); g.add_color_stop_rgb(1, 1, 0.8, 0.55)
    c.set_source(g); c.fill()
    lueur(c, 760, 860, 160, (1, 0.9, 0.6), 0.8)  # soleil levant
    c.set_source_rgb(0.12, 0.1, 0.2)  # forêt lointaine dans la fenêtre
    rnd = random.Random(3); c.move_to(540, 900)
    for i in range(22): x = 540 + i * 20; c.line_to(x, 830 - rnd.uniform(0, 60)); c.line_to(x + 10, 840)
    c.line_to(960, 900); c.close_path(); c.fill()
    c.set_source_rgb(0.06, 0.05, 0.09); c.set_line_width(18)
    c.rectangle(540, 300, 420, 600); c.move_to(750, 300); c.line_to(750, 900); c.move_to(540, 600); c.line_to(960, 600); c.stroke()
    c.rectangle(510, 900, 480, 30); c.set_source_rgb(0.15, 0.12, 0.18); fill_outline(c, 3)
    # rideaux
    for x0, s in ((470, -1), (1030, 1)):
        c.move_to(x0, 260); c.curve_to(x0 - s * 20, 700, x0 + s * 30, 1000, x0 - s * 10, 1300); c.line_to(x0 + s * 90, 1300)
        c.curve_to(x0 + s * 100, 900, x0 + s * 80, 600, x0 + s * 90, 260); c.close_path()
        c.set_source_rgb(0.35, 0.18, 0.25); fill_outline(c, 3)
    c.rectangle(440, 240, 640, 24); c.set_source_rgb(0.3, 0.22, 0.12); c.fill()
    # porte entrouverte à gauche
    c.rectangle(60, 520, 240, 760); c.set_source_rgb(0.45, 0.38, 0.32); c.fill()
    c.rectangle(40, 500, 280, 780); c.set_source_rgb(0.08, 0.06, 0.08); c.set_line_width(16); c.stroke()
    # étagère + peluches
    c.rectangle(80, 380, 320, 18); c.set_source_rgb(0.2, 0.14, 0.1); c.fill()
    for x, col in ((130, (0.75, 0.7, 0.75)), (220, (0.6, 0.45, 0.35)), (320, (0.55, 0.6, 0.75))):
        c.arc(x, 345, 30, 0, 2 * math.pi); c.set_source_rgb(*col); fill_outline(c, 3)
        for s in (-1, 1): c.arc(x + s * 22, 318, 11, 0, 2 * math.pi); c.set_source_rgb(*col); fill_outline(c, 3)
    # sol + canapé
    bois(c, -M, 1450, W + 2 * M, H + M - 1450, (0.12, 0.09, 0.08), 2, sens=1, planches=6)
    c.set_source_rgba(0.05, 0.05, 0.15, 0.35); c.rectangle(-M, 1450, W + 2 * M, H); c.fill()
    c.rectangle(110, 1150, 120, 360); c.set_source_rgb(0.18, 0.12, 0.16); fill_outline(c, 4)
    c.rectangle(130, 1250, 800, 260); c.set_source_rgb(0.22, 0.15, 0.2); fill_outline(c, 4)
    c.rectangle(830, 1180, 120, 330); c.set_source_rgb(0.18, 0.12, 0.16); fill_outline(c, 4)

def chambre(c, t, dx=0, dy=0):
    poser(c, "chambre", _chambre, dx, dy)
    g = cairo.LinearGradient(750, 600, 350, 1650)
    g.add_color_stop_rgba(0, 1, 0.8, 0.7, 0.3); g.add_color_stop_rgba(1, 1, 0.8, 0.7, 0)
    c.set_source(g); c.move_to(540 + dx, 300 + dy); c.line_to(960 + dx, 900 + dy); c.line_to(700 + dx, 1800 + dy); c.line_to(-20 + dx, 1500 + dy); c.close_path(); c.fill()
    rnd = random.Random(6)
    for _ in range(60):
        x = rnd.uniform(200, 950) + dx; y = rnd.uniform(400, 1700) + 25 * math.sin(t * 0.6 + x) + dy
        c.set_source_rgba(1, 0.92, 0.85, 0.35 * max(0, math.sin(t + x))); c.arc(x, y, rnd.uniform(1.5, 3), 0, 2 * math.pi); c.fill()
    for i in range(3):  # oiseaux au loin
        x = (600 + t * 60 + i * 70) % 420 + 540 + dx; y = 450 + i * 30 + 8 * math.sin(t * 4 + i) + dy
        f = 8 * math.sin(t * 12 + i)
        c.move_to(x - 12, y - f); c.line_to(x, y); c.line_to(x + 12, y - f)
        c.set_source_rgb(0.1, 0.08, 0.15); c.set_line_width(3); c.stroke()


# ===================================================================== BOKEH
def bokeh(c, t, cols, n=26, seed=0, a=0.35):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(-50, W + 50) + 30 * math.sin(t * 0.3 + i); y = rnd.uniform(-50, H + 50) + 20 * math.cos(t * 0.25 + i)
        r = rnd.uniform(25, 110); col = cols[i % len(cols)]
        aa = a * (0.5 + 0.5 * math.sin(t * rnd.uniform(0.5, 1.5) + i))
        g = cairo.RadialGradient(x, y, r * 0.7, x, y, r)
        g.add_color_stop_rgba(0, *col, aa * 0.6); g.add_color_stop_rgba(0.9, *col, aa); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def flou_fond(c, fn, sigma=14, assombrir=0.4):
    """Dessine un décor puis le floute (profondeur de champ pour les gros plans)."""
    import cv2
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2); cc = cairo.Context(s); cc.scale(0.5, 0.5); fn(cc); s.flush()
    a = np.ndarray((H // 2, W // 2, 4), np.uint8, s.get_data())
    a[:] = (cv2.GaussianBlur(a, (0, 0), sigma / 2) * (1 - assombrir)).astype(np.uint8); a[..., 3] = 255; s.mark_dirty()
    c.save(); c.scale(2, 2); c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()

def feu_piece(c, t, k=1.0):
    """Le salon envahi par les flammes : lueurs orange, langues de feu au sol, fumée."""
    c.set_source_rgba(1, 0.35, 0.05, 0.25 * k); c.paint()
    rnd = random.Random(7)
    for i in range(14):
        x = i * 85 - 30 + rnd.uniform(-20, 20); hh = (220 + 160 * math.sin(t * 3 + i * 1.7)) * k
        for lw, col, a in ((70, (0.8, 0.15, 0.0), 0.5), (40, (1, 0.5, 0.1), 0.7), (16, (1, 0.9, 0.5), 0.9)):
            c.move_to(x, H + 40); c.curve_to(x + 30 * math.sin(t * 5 + i), H - hh * 0.4, x - 40 * math.sin(t * 4 + i), H - hh * 0.8, x + 10 * math.sin(t * 6 + i), H - hh)
            c.set_source_rgba(*col, a * k); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    lueur(c, 540, H, 900, (1, 0.45, 0.05), 0.5 * k)
