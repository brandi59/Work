"""Personnages réalistes de « Le Réceptacle contre La Sœur Damnée » (créations originales).

- La Sœur Damnée : religieuse en habit noir, guimpe blanche, visage gris creusé, orbites noires
  aux pupilles jaunes, mâchoire qui se décroche quand elle hurle, doigts gris interminables.
- Le Réceptacle : lycéen pâle (veste noire, capuche rouge), bras bandé couvert de sceaux.
  Quand il libère ce qu'il porte : marques noires, seconde paire d'yeux, bras noir griffu, flammes noires.
"""
import math, random
import cairo
import numpy as np
from reel import grad_lin, grad_rad, poly
from geants_reel import _eclaire, lueur

JAUNE = (1.0, 0.82, 0.35)
ROUGE = (1.0, 0.15, 0.12)


# =========================================================================== LA SŒUR DAMNÉE
# boîte 900 x 1600 ; bas de la robe (450, 1560) ; visage (450, 330)
def _doigts(c, x, y, ang, L=150, w=13, n=5, ecart=0.22, courbe=0.25, col=(0.62, 0.62, 0.6)):
    for i in range(n):
        a = ang + (i - (n - 1) / 2) * ecart
        x1, y1 = x + L * 0.55 * math.cos(a), y + L * 0.55 * math.sin(a)
        a2 = a + courbe
        x2, y2 = x1 + L * 0.5 * math.cos(a2), y1 + L * 0.5 * math.sin(a2)
        c.move_to(x, y); c.line_to(x1, y1); c.line_to(x2, y2)
        c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.arc(x1, y1, w * 0.45, 0, 2 * math.pi); c.set_source_rgba(0.3, 0.3, 0.3, 0.5); c.fill()
        c.arc(x2, y2, w * 0.35, 0, 2 * math.pi); c.set_source_rgb(0.15, 0.13, 0.12); c.fill()   # ongle noirci

def _bras(c, epaule, main, w=70, doigts_ang=None, L=170):
    (x0, y0), (x1, y1) = epaule, main
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 30
    c.move_to(x0, y0); c.curve_to(mx, my, mx, my, x1, y1)
    c.set_source_rgb(0.05, 0.05, 0.055); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    a = math.atan2(y1 - y0, x1 - x0) if doigts_ang is None else doigts_ang
    c.save(); c.translate(x1, y1); c.rotate(a); c.scale(1, 0.8); c.arc(0, 0, w * 0.45, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.86, 0.85, 0.82); c.fill()   # manchette blanche
    _doigts(c, x1 + math.cos(a) * w * 0.4, y1 + math.sin(a) * w * 0.4, a, L)

def _tete_nonne(c, t, cri, yeux_noirs=1.0):
    # voile noir
    c.move_to(450, 110); c.curve_to(610, 110, 660, 260, 650, 420); c.curve_to(660, 560, 700, 640, 720, 700)
    c.line_to(180, 700); c.curve_to(200, 640, 240, 560, 250, 420); c.curve_to(240, 260, 290, 110, 450, 110); c.close_path()
    c.set_source(grad_lin(c, 250, 0, 650, 0, [(0, (0.03, 0.03, 0.035)), (0.6, (0.1, 0.1, 0.11)), (1, (0.05, 0.05, 0.06))])); c.fill()
    # guimpe blanche (cadre du visage) et bavette
    c.move_to(450, 170); c.curve_to(570, 170, 600, 280, 595, 380); c.curve_to(590, 470, 560, 520, 600, 600)
    c.line_to(300, 600); c.curve_to(340, 520, 310, 470, 305, 380); c.curve_to(300, 280, 330, 170, 450, 170); c.close_path()
    c.set_source(grad_lin(c, 300, 0, 600, 0, [(0, (0.7, 0.7, 0.68)), (0.6, (0.95, 0.95, 0.92)), (1, (0.78, 0.78, 0.75))])); c.fill()
    c.move_to(330, 560); c.curve_to(380, 610, 520, 610, 570, 560); c.line_to(640, 720); c.curve_to(520, 780, 380, 780, 260, 720); c.close_path()
    c.set_source(grad_lin(c, 260, 0, 640, 0, [(0, (0.72, 0.72, 0.7)), (0.6, (0.93, 0.93, 0.9)), (1, (0.75, 0.75, 0.72))])); c.fill()
    # visage gris, creusé ; la mâchoire descend quand elle hurle
    jaw = 150 * cri
    c.move_to(450, 215); c.curve_to(535, 215, 560, 290, 555, 350); c.curve_to(552, 420, 530, 470 + jaw, 450, 490 + jaw)
    c.curve_to(370, 470 + jaw, 348, 420, 345, 350); c.curve_to(340, 290, 365, 215, 450, 215); c.close_path()
    c.set_source(grad_rad(c, 440, 320, 10, 170, [(0, (0.8, 0.79, 0.76)), (0.7, (0.62, 0.61, 0.6)), (1, (0.42, 0.41, 0.42))])); c.fill()
    for sgn in (-1, 1):   # joues creuses
        c.save(); c.translate(450 + sgn * 70, 400); c.scale(0.5, 1); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, 450 + sgn * 70, 400, 0, 50, [(0, (0.25, 0.24, 0.26, 0.5)), (1, (0.25, 0.24, 0.26, 0))])); c.fill()
    # orbites noires et veines
    rnd = random.Random(4)
    for sgn in (-1, 1):
        ex, ey = 450 + sgn * 45, 320
        c.save(); c.translate(ex, ey); c.rotate(sgn * 0.15); c.scale(1.15, 1.0); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, ex, ey, 10, 46, [(0, (0.0, 0.0, 0.0, yeux_noirs)), (0.7, (0.02, 0.01, 0.02, yeux_noirs)), (1, (0.2, 0.15, 0.2, 0))])); c.fill()
        for k in range(4):   # veines noires sous les yeux
            x, y = ex + rnd.uniform(-20, 20), ey + 28
            c.move_to(x, y)
            for j in range(4):
                x += rnd.uniform(-10, 10); y += rnd.uniform(10, 22); c.line_to(x, y)
            c.set_source_rgba(0.1, 0.05, 0.1, 0.55); c.set_line_width(2.2); c.stroke()
        c.move_to(ex - 8, ey + 30); c.curve_to(ex - 6, ey + 70, ex - 10, ey + 100, ex - 6, ey + 130)   # larme noire
        c.set_source_rgba(0.04, 0.02, 0.03, 0.85); c.set_line_width(4); c.stroke()
    c.move_to(445, 360); c.line_to(440, 395); c.line_to(458, 395); c.set_source_rgba(0.2, 0.18, 0.2, 0.7); c.set_line_width(3); c.stroke()
    # bouche : fente noire, ou gouffre quand elle hurle
    if cri < 0.05:
        c.move_to(410, 440); c.curve_to(430, 446, 470, 452, 495, 432); c.set_source_rgb(0.05, 0.02, 0.03); c.set_line_width(5); c.stroke()
        c.move_to(495, 432); c.line_to(510, 420); c.stroke()   # coin relevé : rictus
    else:
        c.move_to(415, 430); c.curve_to(400, 470 + jaw * 0.6, 420, 470 + jaw, 450, 475 + jaw)
        c.curve_to(480, 470 + jaw, 500, 470 + jaw * 0.6, 485, 430); c.curve_to(470, 420, 430, 420, 415, 430); c.close_path()
        c.set_source_rgb(0.01, 0.0, 0.01); c.fill()
        for k in range(7):   # dents irrégulières
            x = 420 + k * 10
            c.move_to(x, 430); c.line_to(x + 5, 448 + (k % 3) * 6); c.line_to(x + 9, 430); c.set_source_rgb(0.75, 0.72, 0.6); c.fill()

def _nonne(c, t, cri=0.0, bras=0.0, couteau=0.0, penche=0.0, ondule=1.0):
    # robe : longue, bas en lambeaux qui flottent
    c.move_to(300, 600); c.curve_to(240, 800, 180, 1200, 150, 1520)
    for k in range(10):
        x = 150 + k * 66; y = 1540 + 30 * (k % 2) + 20 * ondule * math.sin(t * 2.5 + k * 1.4)
        c.line_to(x, y)
    c.line_to(750, 1520); c.curve_to(720, 1200, 660, 800, 600, 600); c.close_path()
    c.set_source(grad_lin(c, 150, 0, 750, 0, [(0, (0.025, 0.025, 0.03)), (0.55, (0.09, 0.09, 0.1)), (1, (0.04, 0.04, 0.05))])); c.fill()
    for k in range(8):
        x = 250 + k * 55
        c.move_to(x + 20, 720); c.curve_to(x, 1000, x - 10 + 8 * math.sin(t * 2 + k), 1300, x - 20, 1530)
        c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(9); c.stroke()
    # cordon et croix renversée
    c.move_to(330, 760); c.curve_to(400, 800, 500, 800, 570, 760); c.set_source_rgb(0.2, 0.18, 0.15); c.set_line_width(6); c.stroke()
    c.move_to(450, 790); c.line_to(450, 980); c.set_source_rgb(0.25, 0.22, 0.18); c.set_line_width(3); c.stroke()
    c.rectangle(442, 980, 16, 110); c.rectangle(420, 1050, 60, 14); c.set_source_rgb(0.6, 0.5, 0.25); c.fill()
    # bras
    if couteau > 0:   # bras droit levé, couteau au-dessus de la tête
        hx, hy = 620 + 40 * (1 - couteau), 330 - 260 * couteau
        _bras(c, (580, 660), (hx, hy), 64, doigts_ang=-math.pi / 2 - 0.3, L=120)
        c.save(); c.translate(hx, hy - 10); c.rotate(-0.25 + math.pi)
        c.rectangle(-12, -10, 24, 110); c.set_source_rgb(0.15, 0.1, 0.06); c.fill()
        c.move_to(-16, 100); c.line_to(16, 100); c.line_to(6, 380); c.line_to(-2, 400); c.line_to(-16, 100); c.close_path()
        c.set_source(grad_lin(c, -16, 0, 16, 0, [(0, (0.45, 0.47, 0.5)), (0.5, (0.9, 0.92, 0.95)), (1, (0.35, 0.37, 0.4))])); c.fill()
        c.restore()
    else:
        _bras(c, (590, 660), (620 + 80 * bras, 1000 - 300 * bras), 64, L=150 + 60 * bras)
    _bras(c, (310, 660), (280 - 80 * bras, 1000 - 300 * bras), 64, L=150 + 60 * bras)
    # tête (penchée à angle impossible si penche > 0)
    c.save(); c.translate(450, 600); c.rotate(penche); c.translate(-450, -600)
    _tete_nonne(c, t, cri)
    c.restore()

def nonne(c, x, y, s, t, cri=0.0, bras=0.0, couteau=0.0, penche=0.0, yeux=1.0, flotte=True, cle=(0.95, 0.75, 0.5), cote=-1,
          fill=(0.12, 0.13, 0.2), rim=(0.55, 0.65, 1.0), rim_k=0.9, ombre=0.8, flou=0.0, cendres=0.0, flip=False):
    """La Sœur Damnée ; (x, y) = bas de la robe à l'écran."""
    if flotte: y = y - 18 * s * (1 + math.sin(t * 1.2))
    c.save(); c.translate(x, y)
    if flip: c.scale(-1, 1)
    if cendres > 0:   # elle part en cendres de bas en haut
        c.rectangle(-2000, -2100 * s, 4000, 2100 * s - 1600 * s * cendres); c.clip()
    def d(cc):
        cc.translate(0, 450); _nonne(cc, t, cri, bras, couteau, penche)
    _eclaire(c, d, -450 * s, -2010 * s, 900, 2050, s, cle=cle, cote=cote * (-1 if flip else 1), fill=fill, rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
    c.restore()
    if yeux > 0:
        fl = yeux * (0.8 + 0.2 * math.sin(t * 13))
        for sgn in (-1, 1):
            # position des yeux après inclinaison de la tête
            px, py = sgn * 45, 320 + 450 - 2010
            a = penche; cx_, cy_ = 0, 600 + 450 - 2010
            rx = cx_ + (px - cx_) * math.cos(a) - (py - cy_) * math.sin(a); ry = cy_ + (px - cx_) * math.sin(a) + (py - cy_) * math.cos(a)
            if flip: rx = -rx
            ex, ey = x + rx * s, y + ry * s
            if cendres > 0 and ry > -1600 * cendres: continue
            lueur(c, ex, ey, 40 * s, JAUNE, 0.35 * fl)
            c.arc(ex, ey, 5.5 * s, 0, 2 * math.pi); c.set_source_rgba(1, 0.95, 0.6, fl); c.fill()
    if cendres > 0:   # braises et cendres qui s'envolent
        rnd = random.Random(17)
        yb = y - 1600 * s * cendres
        for _ in range(140):
            px = x + rnd.uniform(-300, 300) * s; py = yb + rnd.uniform(-50, 400) * s - cendres * rnd.uniform(200, 900) * s
            r = rnd.uniform(2, 7) * s
            c.arc(px + 40 * math.sin(t * 3 + px), py, r, 0, 2 * math.pi)
            if rnd.random() < 0.3: c.set_source_rgba(1, 0.5, 0.15, 0.8 * (1 - cendres * 0.5))
            else: c.set_source_rgba(0.08, 0.07, 0.07, 0.85)
            c.fill()

def doigts_porte(c, x, y, s, L, t):
    """Doigts gris qui se glissent sous la porte, s'allongent (L de 0 à 1)."""
    for i in range(4):
        xx = x + (i - 1.5) * 60 * s
        l = (90 + 260 * L) * s * (1 - 0.08 * abs(i - 1.5))
        w = 20 * s
        wig = (14 + 10 * L) * s * math.sin(t * 3 + i * 1.7)
        w = w * (1.1 - 0.2 * abs(i - 1.5) / 1.5)
        c.move_to(xx, y); c.curve_to(xx + wig, y + l * 0.3, xx - wig * 1.5, y + l * 0.6, xx + wig * 0.8 + (i - 1.5) * 20 * s * L, y + l)
        c.set_source(grad_lin(c, xx - w, 0, xx + w, 0, [(0, (0.3, 0.3, 0.31)), (0.5, (0.62, 0.62, 0.6)), (1, (0.35, 0.35, 0.36))]))
        c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for j in (0.35, 0.65):   # articulations
            c.move_to(xx - w * 0.4, y + l * j); c.line_to(xx + w * 0.4, y + l * j); c.set_source_rgba(0.2, 0.2, 0.2, 0.6); c.set_line_width(2); c.stroke()
        c.save(); c.translate(xx + wig * 0.8 + (i - 1.5) * 20 * s * L, y + l); c.scale(0.8, 1); c.arc(0, -4 * s, w * 0.35, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.12, 0.1, 0.1); c.fill()


# =========================================================================== LE RÉCEPTACLE
# boîte 800 x 1600 ; pieds (400, 1560) ; visage (400, 300)
PEAU = (0.88, 0.76, 0.68)

def _marques(c, k, seed=3, zone=None):
    """Marques noires du sceau qui s'étendent : traits qui coulent vers le bas, symétriques ; k = 0..1."""
    x0, y0, x1, y1 = zone; cx = (x0 + x1) / 2; w = (x1 - x0) / 2; h = y1 - y0
    n = int(1 + 4 * k)
    for i in range(n):
        for sgn in (-1, 1):
            xa = cx + sgn * w * (0.35 + 0.15 * i); L = h * min(1, k * 1.5) * (0.6 + 0.1 * i)
            c.move_to(xa, y0); c.curve_to(xa + sgn * w * 0.15, y0 + L * 0.35, xa - sgn * w * 0.1, y0 + L * 0.7, xa + sgn * w * 0.12, y0 + L)
            c.set_source_rgba(0.02, 0.0, 0.02, 0.92); c.set_line_width(7 - i); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.move_to(xa, y0 + L * 0.5); c.line_to(xa + sgn * w * 0.2, y0 + L * 0.45); c.set_line_width(3); c.stroke()

def _garcon(c, t, marques=0.0, yeux2=0.0, demon=0.0, sourire=0.0, regard=0.0):
    rnd = random.Random(2)
    # jambes (pantalon noir), chaussures
    for sgn in (-1, 1):
        c.move_to(400 + sgn * 15, 900); c.line_to(400 + sgn * 120, 900); c.line_to(400 + sgn * 105, 1530); c.line_to(400 + sgn * 35, 1530); c.close_path()
        c.set_source(grad_lin(c, 280, 0, 520, 0, [(0, (0.05, 0.05, 0.06)), (1, (0.12, 0.12, 0.14))])); c.fill()
        c.save(); c.translate(400 + sgn * 70, 1545); c.scale(1.5, 0.6); c.arc(0, 0, 45, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.04, 0.04, 0.04); c.fill()
    # veste d'uniforme noire, capuche rouge qui dépasse
    c.move_to(400, 470); c.curve_to(300, 470, 230, 500, 210, 560); c.line_to(185, 960); c.line_to(615, 960); c.line_to(590, 560)
    c.curve_to(570, 500, 500, 470, 400, 470); c.close_path()
    c.set_source(grad_lin(c, 185, 0, 615, 0, [(0, (0.04, 0.04, 0.06)), (0.6, (0.13, 0.13, 0.16)), (1, (0.06, 0.06, 0.08))])); c.fill()
    c.move_to(320, 480); c.curve_to(330, 560, 470, 560, 480, 480); c.curve_to(470, 440, 330, 440, 320, 480); c.close_path()
    c.set_source(grad_lin(c, 320, 0, 480, 0, [(0, (0.45, 0.05, 0.07)), (1, (0.8, 0.12, 0.15))])); c.fill()
    c.move_to(400, 540); c.line_to(400, 960); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(4); c.stroke()
    for k in range(3):
        c.arc(420, 620 + k * 100, 7, 0, 2 * math.pi); c.set_source_rgb(0.5, 0.45, 0.3); c.fill()
    # bras gauche (bandé de sceaux), le long du corps
    c.move_to(220, 560); c.curve_to(180, 700, 170, 820, 175, 930); c.set_source_rgb(0.07, 0.07, 0.09); c.set_line_width(74); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(178, 940); c.line_to(180, 1060); c.set_source_rgb(0.85, 0.82, 0.72); c.set_line_width(56); c.stroke()   # bandages
    for k in range(6):
        y = 950 + k * 20
        c.move_to(152, y); c.line_to(208, y + 8); c.set_source_rgba(0.5, 0.45, 0.35, 0.6); c.set_line_width(2); c.stroke()
        c.move_to(165 + rnd.uniform(0, 20), y + 4); c.line_to(175 + rnd.uniform(0, 20), y + 10); c.set_source_rgb(0.6, 0.05, 0.05); c.set_line_width(2.5); c.stroke()
    c.arc(182, 1090, 26, 0, 2 * math.pi); c.set_source_rgb(*PEAU); c.fill()   # main
    # bras droit : normal, ou bras de démon noir, griffu, levé
    if demon < 0.05:
        c.move_to(580, 560); c.curve_to(620, 700, 630, 820, 625, 930); c.set_source_rgb(0.07, 0.07, 0.09); c.set_line_width(74); c.stroke()
        c.arc(622, 990, 28, 0, 2 * math.pi); c.set_source_rgb(*PEAU); c.fill()
    else:
        L = 1 + 0.6 * demon
        hx, hy = 620 + 120 * demon, 900 - 520 * demon
        c.move_to(580, 560); c.curve_to(650, 620, hx - 40, hy + 150, hx, hy)
        c.set_source_rgb(0.02, 0.01, 0.02); c.set_line_width(70 + 30 * demon); c.stroke()
        for k in range(5):   # griffes
            a = -math.pi / 2 - 0.9 + k * 0.38
            c.move_to(hx, hy); c.curve_to(hx + 60 * L * math.cos(a), hy + 60 * L * math.sin(a), hx + 120 * L * math.cos(a + 0.3), hy + 120 * L * math.sin(a + 0.3),
                                         hx + 160 * L * math.cos(a + 0.5), hy + 160 * L * math.sin(a + 0.5))
            c.set_source_rgb(0.02, 0.01, 0.02); c.set_line_width(18); c.stroke()
        _marques(c, 1.0, 8, (hx - 60, hy, 640, 700))
    # cou + tête
    c.rectangle(365, 400, 70, 90); c.set_source(grad_lin(c, 365, 0, 435, 0, [(0, (0.7, 0.58, 0.52)), (1, PEAU)])); c.fill()
    c.move_to(400, 150); c.curve_to(480, 150, 505, 230, 500, 310); c.curve_to(495, 390, 450, 440, 400, 442)
    c.curve_to(350, 440, 305, 390, 300, 310); c.curve_to(295, 230, 320, 150, 400, 150); c.close_path()
    c.set_source(grad_rad(c, 390, 290, 10, 170, [(0, (0.95, 0.84, 0.77)), (0.7, PEAU), (1, (0.68, 0.55, 0.5))])); c.fill()
    # yeux : cernés, fatigués
    for sgn in (-1, 1):
        ex, ey = 400 + sgn * 42, 290
        c.save(); c.translate(ex, ey + 6); c.scale(1.4, 0.9); c.arc(0, 0, 24, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.35, 0.2, 0.25, 0.4); c.fill()
        c.save(); c.translate(ex, ey); c.scale(1.5, 0.75 + 0.25 * yeux2); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.95, 0.93, 0.9); c.fill()
        ir = ROUGE if yeux2 > 0.5 else (0.25, 0.18, 0.12)
        c.arc(ex + regard * 8, ey, 10, 0, 2 * math.pi); c.set_source_rgb(*ir); c.fill()
        c.arc(ex + regard * 8, ey, 4.5, 0, 2 * math.pi); c.set_source_rgb(0, 0, 0); c.fill()
        c.move_to(ex - 24, ey - 8); c.curve_to(ex - 8, ey - 16, ex + 8, ey - 16, ex + 24, ey - 6); c.set_source_rgb(0.1, 0.06, 0.05); c.set_line_width(4); c.stroke()
        c.move_to(ex - 26, ey - 32 - 6 * yeux2); c.curve_to(ex - 8, ey - 40, ex + 10, ey - 38, ex + 26, ey - 28 + 8 * yeux2 * sgn)   # sourcil
        c.set_source_rgb(0.08, 0.06, 0.06); c.set_line_width(7); c.stroke()
        if yeux2 > 0:   # seconde paire d'yeux, sous les premiers
            fx, fy = 400 + sgn * 52, 345
            c.save(); c.translate(fx, fy); c.scale(1.3, 0.7 * yeux2); c.arc(0, 0, 11, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.95, 0.9, 0.85); c.fill()
            c.save(); c.translate(fx, fy); c.scale(1, yeux2); c.arc(0, 0, 7, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*ROUGE); c.fill()
            c.save(); c.translate(fx, fy); c.scale(0.4, yeux2); c.arc(0, 0, 6, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0, 0, 0); c.fill()
    c.move_to(398, 310); c.curve_to(392, 340, 395, 360, 405, 362); c.set_source_rgba(0.5, 0.35, 0.3, 0.5); c.set_line_width(3); c.stroke()
    # bouche
    if sourire < 0.05:
        c.move_to(375, 395); c.curve_to(390, 398, 410, 398, 425, 395); c.set_source_rgb(0.45, 0.25, 0.25); c.set_line_width(4); c.stroke()
    else:
        w = 40 + 70 * sourire
        c.move_to(400 - w, 380 - 20 * sourire); c.curve_to(400 - w * 0.5, 410 + 25 * sourire, 400 + w * 0.5, 410 + 25 * sourire, 400 + w, 380 - 20 * sourire)
        c.curve_to(400 + w * 0.5, 400 + 5 * sourire, 400 - w * 0.5, 400 + 5 * sourire, 400 - w, 380 - 20 * sourire); c.close_path()
        c.set_source_rgb(0.05, 0.0, 0.02); c.fill()
        for k in range(int(6 + 8 * sourire)):   # dents pointues
            u = (k + 0.5) / (6 + 8 * sourire); x = 400 - w * 0.85 + u * w * 1.7
            yy = 392 + 12 * sourire * (1 - (2 * u - 1) ** 2)
            c.move_to(x - 4, yy - 4); c.line_to(x, yy + 10); c.line_to(x + 4, yy - 4); c.set_source_rgb(0.95, 0.93, 0.88); c.fill()
    # cheveux noirs en mèches
    c.move_to(290, 300); c.curve_to(270, 150, 360, 100, 420, 110); c.curve_to(500, 115, 530, 190, 510, 300)
    c.curve_to(490, 230, 460, 220, 440, 230)
    for k in range(7):
        x = 440 - k * 22; c.line_to(x - 6, 250 + 25 * (k % 2)); c.line_to(x - 12, 228)
    c.curve_to(320, 220, 300, 240, 290, 300); c.close_path(); c.set_source_rgb(0.04, 0.035, 0.04); c.fill()
    # marques noires qui envahissent cou, visage, mains
    if marques > 0:
        _marques(c, marques, 3, (330, 330, 470, 480))
        _marques(c, marques, 4, (300, 180, 500, 330))
        _marques(c, marques, 5, (150, 1050, 215, 1110))

def garcon(c, x, y, s, t, marques=0.0, yeux2=0.0, demon=0.0, sourire=0.0, regard=0.0, flammes=0.0, cle=(0.95, 0.75, 0.5), cote=1,
           fill=(0.12, 0.13, 0.2), rim=(0.55, 0.65, 1.0), rim_k=0.9, ombre=0.8, flou=0.0, flip=False):
    """Le Réceptacle ; (x, y) = pieds à l'écran."""
    if flammes > 0:   # flammes noires et rouges autour de lui (derrière)
        rnd = random.Random(5)
        lueur(c, x, y - 800 * s, 900 * s, (0.7, 0.05, 0.05), 0.35 * flammes)
        for k in range(46):   # volutes de fumée noire qui montent
            ph = (t * rnd.uniform(0.25, 0.5) + rnd.random()) % 1.0
            px = x + rnd.uniform(-380, 380) * s * (1 - 0.4 * ph) + 60 * s * math.sin(t * 2 + k)
            py = y - (ph * 1700) * s
            r = (60 + 140 * ph) * s * rnd.uniform(0.7, 1.2)
            a = 0.55 * flammes * math.sin(ph * math.pi)
            c.set_source(grad_rad(c, px, py, 0, r, [(0, (0.03, 0.0, 0.02, a)), (0.6, (0.05, 0.0, 0.02, a * 0.6)), (1, (0.1, 0, 0, 0))]))
            c.arc(px, py, r, 0, 2 * math.pi); c.fill()
        for k in range(40):   # braises rouges
            ph = (t * rnd.uniform(0.4, 0.9) + rnd.random()) % 1.0
            px = x + rnd.uniform(-350, 350) * s + 40 * s * math.sin(t * 3 + k); py = y - ph * 1600 * s
            c.arc(px, py, rnd.uniform(2, 5) * s, 0, 2 * math.pi); c.set_source_rgba(1, 0.3, 0.1, flammes * (1 - ph)); c.fill()
    c.save(); c.translate(x, y)
    if flip: c.scale(-1, 1)
    def d(cc):
        cc.translate(0, 40); _garcon(cc, t, marques, yeux2, demon, sourire, regard)
    _eclaire(c, d, -400 * s, -1600 * s, 800, 1640, s, cle=cle, cote=cote * (-1 if flip else 1), fill=fill, rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
    if yeux2 > 0.5:
        a = (yeux2 - 0.5) * 2 * (0.8 + 0.2 * math.sin(t * 15))
        for (ex, ey) in ((-42, 290), (42, 290), (-52, 345), (52, 345)):
            lueur(c, (ex if not flip else -ex) * s, (ey + 40 - 1600) * s, 30 * s, ROUGE, 0.35 * a)
    c.restore()


# --------------------------------------------------------------------------- cartes pour les révélations (boîte 300 x 320)
def _net(c, fn):
    k = math.hypot(*c.user_to_device_distance(1, 0))
    c.save(); c.scale(1 / k, 1 / k); fn(k); c.restore()

def carte_nonne(c, tint, t):
    _net(c, lambda k: nonne(c, 150 * k, 335 * k, 0.21 * k, t, cri=0.25, cle=(1, 0.85, 0.7), flotte=False))

def carte_garcon(c, tint, t):
    _net(c, lambda k: garcon(c, 150 * k, 335 * k, 0.205 * k, t, marques=0.6, yeux2=1.0, sourire=0.4, cle=(1, 0.85, 0.75), rim=(1, 0.4, 0.35)))
