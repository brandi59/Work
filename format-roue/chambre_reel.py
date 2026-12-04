"""Chambre d'enfant réaliste (nuit au clair de lune + veilleuse, ou matin ensoleillé).

Perspective à un point de fuite. Tout est dessiné en albedo, puis éclairé en numpy (reel.py).
Coordonnées écran (0..W, 0..H) ; la surface en cache déborde de M de chaque côté.
"""
import math, random
import cairo, cv2
import numpy as np
from reel import (W, H, M, CW, CH, nouvelle, vers_np, vers_surf, cache, fbm, radial, masque_poly, couleur,
                  eclairer, bloom, etalonner, grad_lin, grad_rad, poly, ombre_douce, plis)

VP = (540.0, 760.0)
BX0, BX1, BY0, BY1 = 150.0, 930.0, 330.0, 1180.0     # mur du fond

def P(x, y, s):
    """Point (x, y) du plan du mur du fond, ramené à la profondeur s (1 = mur, >1 = vers la caméra)."""
    return (VP[0] + (x - VP[0]) * s, VP[1] + (y - VP[1]) * s)

# objets dont les scènes ont besoin
ETAGERE_POUPEE = P(842, 905, 1.06)        # assise sur l'étagère du milieu
LIT_POUPEE = P(705, 1000, 1.30)           # assise au pied du lit
PIED_LIT = P(880, 1180, 1.75)             # où se tient la Pleureuse
FENETRE = (250, 450, 620, 880)
VEILLEUSE = P(842, 655, 1.04)


# --------------------------------------------------------------------------- albedo
def _murs(c):
    S = 4.0
    pl = [P(BX0, BY0, S), P(BX1, BY0, S), (BX1, BY0), (BX0, BY0)]
    poly(c, pl); c.set_source_rgb(0.62, 0.6, 0.58); c.fill()                         # plafond
    papier = (0.66, 0.72, 0.8)
    for pts in ([P(BX0, BY0, S), (BX0, BY0), (BX0, BY1), P(BX0, BY1, S)],
                [(BX1, BY0), P(BX1, BY0, S), P(BX1, BY1, S), (BX1, BY1)],
                [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]):
        poly(c, pts); c.set_source_rgb(*papier); c.fill()
    # motif du papier peint : petites étoiles et fines rayures (mur du fond + murs latéraux)
    rnd = random.Random(3)
    c.save(); poly(c, [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]); c.clip()
    for x in np.arange(BX0, BX1, 52):
        c.rectangle(x, BY0, 2, BY1 - BY0); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    for y in np.arange(BY0 + 20, BY1, 70):
        for x in np.arange(BX0 + 26 + (35 if int(y) % 140 < 70 else 0), BX1, 70):
            _etoile(c, x, y, 7, (0.95, 0.88, 0.6, 0.55))
    c.restore()
    for cote in (0, 1):
        xb = BX0 if cote == 0 else BX1
        c.save(); poly(c, [P(xb, BY0, S), (xb, BY0), (xb, BY1), P(xb, BY1, S)]); c.clip()
        for s in np.exp(np.linspace(0, math.log(S), 18)):
            a = P(xb, BY0, s); b = P(xb, BY1, s)
            c.move_to(*a); c.line_to(*b); c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(2 * s); c.stroke()
        c.restore()
    # soubassement en lambris blanc
    yb = BY1 - 230
    for pts in ([(BX0, yb), (BX1, yb), (BX1, BY1), (BX0, BY1)],
                [P(BX0, yb, S), (BX0, yb), (BX0, BY1), P(BX0, BY1, S)],
                [(BX1, yb), P(BX1, yb, S), P(BX1, BY1, S), (BX1, BY1)]):
        poly(c, pts); c.set_source_rgb(0.9, 0.89, 0.86); c.fill()
    for x in np.arange(BX0 + 20, BX1 - 60, 120):
        c.rectangle(x, yb + 30, 96, 160); c.set_source_rgba(0, 0, 0, 0.08); c.set_line_width(3); c.stroke()
        c.rectangle(x + 2, yb + 32, 96, 160); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(1.5); c.stroke()
    for (y_, h_, col) in ((yb - 6, 12, (0.95, 0.94, 0.92)), (BY1 - 30, 30, (0.93, 0.92, 0.9))):
        poly(c, [P(BX0, y_, S), (BX0, y_), (BX1, y_), P(BX1, y_, S), P(BX1, y_ + h_, S), (BX1, y_ + h_), (BX0, y_ + h_), P(BX0, y_ + h_, S)])
        c.set_source_rgb(*col); c.fill()
    # plancher : lames qui filent vers le point de fuite
    poly(c, [(BX0, BY1), (BX1, BY1), P(BX1, BY1, S), P(BX0, BY1, S)]); c.set_source_rgb(0.5, 0.33, 0.2); c.fill()
    rnd = random.Random(7)
    lame = 46
    for i, x in enumerate(np.arange(-3000, 4000, lame)):
        k = 1 + rnd.uniform(-0.16, 0.16)
        poly(c, [(x, BY1), (x + lame, BY1), P(x + lame, BY1, S), P(x, BY1, S)])
        c.set_source_rgba(0.52 * k, 0.34 * k, 0.2 * k, 1); c.fill()
        c.move_to(x, BY1); c.line_to(*P(x, BY1, S)); c.set_source_rgba(0.12, 0.06, 0.03, 0.55); c.set_line_width(1.2); c.stroke()
        s0 = 1.0
        while s0 < S:
            s0 *= rnd.uniform(1.25, 1.7)
            a = P(x, BY1, s0); b = P(x + lame, BY1, s0)
            c.move_to(*a); c.line_to(*b); c.set_source_rgba(0.12, 0.06, 0.03, 0.4); c.set_line_width(1.0 * s0); c.stroke()


def _etoile(c, x, y, r, col):
    c.move_to(x, y - r)
    for k in range(1, 10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgba(*col); c.fill()


def _fenetre(c, jour=False):
    x0, y0, x1, y1 = FENETRE
    # embrasure (profondeur du mur)
    poly(c, [(x0 - 18, y0 - 18), (x1 + 18, y0 - 18), (x1 + 18, y1 + 30), (x0 - 18, y1 + 30)]); c.set_source_rgb(0.92, 0.91, 0.88); c.fill()
    poly(c, [(x1 + 18, y1 + 30), (x0 - 18, y1 + 30), (x0 - 30, y1 + 52), (x1 + 30, y1 + 52)]); c.set_source_rgb(0.96, 0.95, 0.93); c.fill()  # rebord
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source_rgb(0.85, 0.84, 0.82); c.fill()

def _ciel(c, jour=False):
    """Ce qu'on voit par la fenêtre (couche émissive)."""
    x0, y0, x1, y1 = FENETRE
    c.save(); c.rectangle(x0 + 10, y0 + 10, x1 - x0 - 20, y1 - y0 - 20); c.clip()
    if jour:
        c.set_source(grad_lin(c, 0, y0, 0, y1, [(0, (0.75, 0.85, 1.0)), (1, (1.0, 0.92, 0.75))])); c.paint()
        for i in range(5):
            c.arc(x0 + 60 + i * 80, y1 - 40 - 30 * (i % 2), 70, 0, 2 * math.pi); c.set_source_rgba(0.45, 0.6, 0.35, 0.8); c.fill()
    else:
        c.set_source(grad_lin(c, 0, y0, 0, y1, [(0, (0.05, 0.08, 0.2)), (1, (0.12, 0.16, 0.3))])); c.paint()
        c.set_source(grad_rad(c, x1 - 90, y0 + 110, 0, 200, [(0, (0.7, 0.8, 1, 0.6)), (1, (0.7, 0.8, 1, 0))])); c.paint()
        c.arc(x1 - 90, y0 + 110, 34, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.97, 1); c.fill()
        rnd = random.Random(2)
        for _ in range(40):
            c.arc(rnd.uniform(x0, x1), rnd.uniform(y0, y1 - 150), rnd.uniform(0.6, 1.6), 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, rnd.uniform(0.3, 0.8)); c.fill()
        # cimes et branches
        c.move_to(x0, y1)
        for i in range(12):
            c.line_to(x0 + i * 34, y1 - 120 - 60 * math.sin(i * 1.7) ** 2)
        c.line_to(x1, y1); c.close_path(); c.set_source_rgb(0.02, 0.03, 0.06); c.fill()
        c.set_source_rgb(0.02, 0.03, 0.06); c.set_line_cap(cairo.LINE_CAP_ROUND)
        def br(x, y, a, l, w, d):
            if d == 0 or l < 8: return
            x2, y2 = x + l * math.cos(a), y + l * math.sin(a)
            c.move_to(x, y); c.line_to(x2, y2); c.set_line_width(w); c.stroke()
            br(x2, y2, a - 0.45 + rnd.uniform(-0.2, 0.2), l * 0.72, w * 0.65, d - 1)
            br(x2, y2, a + 0.35 + rnd.uniform(-0.2, 0.2), l * 0.66, w * 0.65, d - 1)
        br(x0 - 10, y0 + 260, -0.35, 140, 16, 6)
        c.arc(x0 + 300, y1 - 70, 5, 0, 2 * math.pi); c.set_source_rgb(1, 0.75, 0.4); c.fill()      # fenêtre au loin
    c.restore()

def _croisillons(c):
    x0, y0, x1, y1 = FENETRE
    col = (0.93, 0.92, 0.9)
    for r in ((x0, y0, x1 - x0, 14), (x0, y1 - 14, x1 - x0, 14), (x0, y0, 14, y1 - y0), (x1 - 14, y0, 14, y1 - y0),
              ((x0 + x1) / 2 - 7, y0, 14, y1 - y0), (x0, (y0 + y1) / 2 - 6, x1 - x0, 12)):
        c.rectangle(*r); c.set_source_rgb(*col); c.fill()
    c.move_to((x0 + x1) / 2 + 30, (y0 + y1) / 2 + 30); c.line_to((x0 + x1) / 2 + 30, (y0 + y1) / 2 + 60)
    c.set_source_rgb(0.75, 0.7, 0.6); c.set_line_width(6); c.stroke()     # poignée

def _rideaux(c):
    x0, y0, x1, y1 = FENETRE
    for cote in (0, 1):
        xa = x0 - 110 if cote == 0 else x1 + 10; xb = x0 + 30 if cote == 0 else x1 + 110
        c.move_to(xa, y0 - 50); c.line_to(xb, y0 - 50)
        c.curve_to(xb - (20 if cote == 0 else -20), y0 + 300, xb + (10 if cote == 0 else -10), y1, xb + (25 if cote == 0 else -25), y1 + 160)
        c.line_to(xa - (10 if cote == 0 else -10), y1 + 170); c.close_path()
        c.set_source(grad_lin(c, xa, 0, xb, 0, [(0, (0.86, 0.66, 0.64)), (0.5, (0.94, 0.78, 0.74)), (1, (0.8, 0.58, 0.56))])); c.fill_preserve()
        c.save(); c.clip(); plis(c, xa - 10, y0 - 50, xb + 10, y1 + 180, 9, 10 + cote, a=0.22, amp=10); c.restore()
    c.rectangle(x0 - 140, y0 - 62, x1 - x0 + 280, 12); c.set_source_rgb(0.45, 0.32, 0.22); c.fill()   # tringle
    for x in (x0 - 146, x1 + 134):
        c.arc(x + 6, y0 - 56, 12, 0, 2 * math.pi); c.set_source_rgb(0.4, 0.28, 0.18); c.fill()


def _lit(c):
    xa, xb = 175, 780
    top_b, top_f = 990, 990            # hauteur du matelas (plan du mur)
    s0, s1 = 1.02, 1.45
    # tête de lit contre le mur, côté gauche (barreaux)
    hx = P(xa, 760, 1.02)
    poly(c, [P(xa - 10, 760, 1.02), P(xa + 40, 760, 1.02), P(xa + 40, BY1, 1.02), P(xa - 10, BY1, 1.02)]); c.set_source_rgb(0.93, 0.92, 0.9); c.fill()
    # cadre avant + pieds
    fa, fb = P(xa, top_f + 50, s1), P(xb, top_f + 50, s1)
    poly(c, [fa, fb, P(xb, BY1 - 20, s1), P(xa, BY1 - 20, s1)])
    c.set_source(grad_lin(c, 0, fa[1], 0, P(xa, BY1, s1)[1], [(0, (0.93, 0.92, 0.9)), (1, (0.8, 0.79, 0.77))])); c.fill()
    for x in (xa, xb - 40):
        poly(c, [P(x, top_f, s1), P(x + 40, top_f, s1), P(x + 40, BY1, s1), P(x, BY1, s1)]); c.set_source_rgb(0.95, 0.94, 0.92); c.fill()
    ombre_douce(c, [P(xa, BY1, s1), P(xb, BY1, s1), P(xb, BY1, s1 + 0.12), P(xa, BY1, s1 + 0.12)], a=0.5)
    # matelas + couette (dessus + tombé avant avec plis)
    pa, pb, pc, pd = P(xa + 30, top_b, s0), P(xb, top_b, s0), P(xb, top_f, s1), P(xa + 30, top_f, s1)
    c.move_to(*pa); c.line_to(*pb); c.line_to(*pc); c.line_to(pc[0], pc[1] + 120)
    for i in range(9):
        x = pc[0] - (pc[0] - pd[0]) * (i + 1) / 9
        c.line_to(x + 18, pc[1] + 120 + 14 * math.sin(i * 2.3)); c.line_to(x, pc[1] + 132 + 10 * math.cos(i * 1.7))
    c.line_to(pd[0], pd[1] + 110); c.close_path()
    c.set_source(grad_lin(c, 0, pa[1], 0, pd[1] + 130, [(0, (0.82, 0.86, 0.95)), (0.45, (0.74, 0.8, 0.92)), (0.5, (0.62, 0.68, 0.82)), (1, (0.55, 0.6, 0.75))]))
    c.fill_preserve(); c.save(); c.clip()
    plis(c, pd[0], pd[1], pc[0], pc[1] + 140, 16, 4, a=0.2, amp=6)
    rnd = random.Random(9)
    for _ in range(60):  # petits motifs de la couette (étoiles)
        x = rnd.uniform(pd[0], pc[0]); y = rnd.uniform(pa[1], pc[1] + 120)
        _etoile(c, x, y, 6, (1, 0.95, 0.75, 0.6))
    c.restore()
    # oreiller
    ox, oy = P(xa + 120, top_b - 18, 1.12)
    c.save(); c.translate(ox, oy); c.scale(1, 0.42); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, ox - 30, oy - 20, 10, 140, [(0, (0.98, 0.97, 0.96)), (1, (0.82, 0.82, 0.84))])); c.fill()

def fille_endormie(c):
    """Petite fille qui dort : cheveux sur l'oreiller, bosse sous la couette."""
    ox, oy = P(175 + 120, 990 - 18, 1.12)
    # corps sous la couette
    c.move_to(ox + 30, oy + 20); c.curve_to(ox + 150, oy - 60, ox + 380, oy - 40, ox + 470, oy + 40)
    c.curve_to(ox + 380, oy + 70, ox + 150, oy + 70, ox + 30, oy + 20)
    c.set_source(grad_lin(c, 0, oy - 60, 0, oy + 60, [(0, (0.86, 0.9, 0.98)), (1, (0.66, 0.72, 0.86))])); c.fill()
    # tête : visage de profil caché, cheveux châtains étalés
    c.save(); c.translate(ox - 5, oy - 18)
    c.move_to(-70, 10)
    for i in range(14):
        a = math.pi + i * math.pi / 13
        c.line_to(70 * math.cos(a) + 8 * math.sin(i * 2.1), 46 * math.sin(a) - 4)
    c.curve_to(80, 20, 40, 40, 0, 36); c.curve_to(-40, 40, -90, 30, -70, 10)
    c.set_source(grad_rad(c, -10, -20, 4, 90, [(0, (0.45, 0.28, 0.17)), (1, (0.22, 0.12, 0.07))])); c.fill()
    c.set_line_width(1.6)
    rnd = random.Random(4)
    for _ in range(40):
        a = rnd.uniform(math.pi, 2 * math.pi); r = rnd.uniform(20, 66)
        c.move_to(r * 0.3 * math.cos(a), r * 0.3 * math.sin(a)); c.line_to(r * math.cos(a), r * 0.7 * math.sin(a))
        c.set_source_rgba(0.6, 0.4, 0.25, 0.4); c.stroke()
    # joue + oreille, visage tourné vers le mur
    c.save(); c.translate(40, 10); c.scale(1, 0.8); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, 44, 2, 2, 34, [(0, (0.98, 0.82, 0.74)), (1, (0.85, 0.65, 0.58))])); c.fill()
    c.restore()
    # main qui dépasse
    c.save(); c.translate(ox + 90, oy + 22); c.rotate(-0.2); c.scale(1, 0.55); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.96, 0.8, 0.72); c.fill()


def _etagere(c, poupee=True):
    xa, xb = 765, 920
    yt = 600
    s0, s1 = 1.0, 1.1
    # côtés et fond
    poly(c, [P(xa, yt, s0), P(xb, yt, s0), P(xb, BY1, s0), P(xa, BY1, s0)]); c.set_source_rgb(0.86, 0.84, 0.8); c.fill()
    poly(c, [P(xa, yt, s1), P(xa, yt, s0), P(xa, BY1, s0), P(xa, BY1, s1)]); c.set_source_rgb(0.93, 0.92, 0.9); c.fill()
    poly(c, [P(xb, yt, s0), P(xb, yt, s1), P(xb, BY1, s1), P(xb, BY1, s0)]); c.set_source_rgb(0.95, 0.94, 0.92); c.fill()
    rnd = random.Random(11)
    for k, y in enumerate((yt, 720, 905 + 30, 1060, BY1 - 10)):
        poly(c, [P(xa, y, s0), P(xb, y, s0), P(xb, y, s1), P(xa, y, s1)]); c.set_source_rgb(0.96, 0.95, 0.93); c.fill()
        a, b = P(xa, y, s1), P(xb, y, s1)
        c.rectangle(a[0], a[1], b[0] - a[0], 9); c.set_source_rgb(0.9, 0.89, 0.86); c.fill()
        if k in (1, 3):   # livres
            x = xa + 8
            while x < xb - 20:
                w = rnd.uniform(8, 16); h = rnd.uniform(70, 110)
                col = rnd.choice([(0.7, 0.25, 0.2), (0.25, 0.4, 0.6), (0.85, 0.7, 0.3), (0.35, 0.55, 0.35), (0.6, 0.45, 0.6)])
                p0 = P(x, y + (0 if k == 1 else 0), 1.08); c.rectangle(p0[0], p0[1] - h, w * 1.08, h)
                c.set_source(grad_lin(c, p0[0], 0, p0[0] + w, 0, [(0, tuple(v * 0.75 for v in col)), (0.4, col), (1, tuple(v * 0.7 for v in col))])); c.fill()
                c.rectangle(p0[0], p0[1] - h * 0.8, w * 1.08, 4); c.set_source_rgba(1, 0.9, 0.6, 0.5); c.fill()
                x += w + 1.5
    # ours en peluche en bas
    bx, by = P(820, BY1 - 10, 1.06)
    for (dx, dy, r) in ((0, -40, 34), (0, -88, 26), (-20, -108, 10), (20, -108, 10)):
        c.arc(bx + dx, by + dy, r, 0, 2 * math.pi)
        c.set_source(grad_rad(c, bx + dx - r * 0.3, by + dy - r * 0.3, 1, r * 1.2, [(0, (0.75, 0.55, 0.35)), (1, (0.45, 0.3, 0.18))])); c.fill()
    # veilleuse champignon sur le haut
    vx, vy = VEILLEUSE
    c.rectangle(vx - 8, vy - 10, 16, 22); c.set_source_rgb(0.95, 0.9, 0.8); c.fill()
    c.save(); c.translate(vx, vy - 12); c.scale(1, 0.7); c.arc(0, 0, 30, math.pi, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 0.75, 0.45); c.fill()


def guirlande():
    """Ampoules de la guirlande (coordonnées écran) : le long du haut du mur du fond, en chaînette."""
    pts = []
    for k in range(17):
        u = k / 16; x = BX0 + 20 + (BX1 - BX0 - 40) * u
        y = BY0 + 40 + 70 * (1 - (2 * ((u * 2) % 1) - 1) ** 2)
        pts.append((x, y))
    return pts

def _fil_guirlande(c):
    p = guirlande()
    c.move_to(BX0 + 10, BY0 + 36)
    for i in range(len(p) - 1):
        c.curve_to(p[i][0] + 10, p[i][1] + 6, p[i + 1][0] - 10, p[i + 1][1] + 6, *p[i + 1])
    c.set_source_rgb(0.15, 0.13, 0.1); c.set_line_width(2); c.stroke()
    for x, y in p:
        c.rectangle(x - 3, y - 2, 6, 8); c.set_source_rgb(0.2, 0.2, 0.2); c.fill()

def _mobile(c):
    """Mobile étoiles et lune suspendu au plafond."""
    x0, y0 = 690, 120
    c.move_to(x0, y0 - 200); c.line_to(x0, y0); c.set_source_rgb(0.3, 0.3, 0.3); c.set_line_width(1.5); c.stroke()
    c.move_to(x0 - 90, y0); c.line_to(x0 + 90, y0); c.set_line_width(3); c.set_source_rgb(0.75, 0.6, 0.4); c.stroke()
    for k, (dx, l) in enumerate(((-90, 90), (-30, 140), (30, 70), (90, 120))):
        c.move_to(x0 + dx, y0); c.line_to(x0 + dx, y0 + l); c.set_source_rgb(0.3, 0.3, 0.3); c.set_line_width(1); c.stroke()
        if k == 1:
            c.arc(x0 + dx, y0 + l + 22, 22, 0.6, 5.2); c.arc_negative(x0 + dx + 12, y0 + l + 18, 18, 4.6, 1.2)
            c.set_source_rgb(0.95, 0.85, 0.5); c.fill()
        else:
            _etoile(c, x0 + dx, y0 + l + 18, 20, (0.95, 0.85, 0.5, 1))

def _tapis_jouets(c):
    cx, cy = 520, 1520
    for k, (r, col) in enumerate(((380, (0.6, 0.2, 0.18)), (350, (0.75, 0.55, 0.35)), (300, (0.55, 0.18, 0.16)), (200, (0.82, 0.68, 0.45)), (120, (0.5, 0.15, 0.13)))):
        c.save(); c.translate(cx, cy); c.scale(1, 0.32); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill()
    rnd = random.Random(5)
    c.save(); c.translate(cx, cy); c.scale(1, 0.32)
    for _ in range(500):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 375)
        c.arc(r * math.cos(a), r * math.sin(a), 3, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.08); c.fill()
    c.restore()
    for (x, y, s, col, l) in ((380, 1560, 46, (0.8, 0.2, 0.2), "A"), (440, 1600, 44, (0.2, 0.45, 0.8), "B"), (300, 1640, 50, (0.95, 0.75, 0.2), "C")):
        ombre_douce(c, [(x - s * 0.5, y + s * 0.5), (x + s * 0.7, y + s * 0.5), (x + s * 0.9, y + s * 0.7), (x - s * 0.3, y + s * 0.7)], a=0.6)
        poly(c, [(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)]); c.set_source_rgb(*col); c.fill()
        poly(c, [(x - s / 2, y - s / 2), (x - s / 2 + 12, y - s / 2 - 10), (x + s / 2 + 12, y - s / 2 - 10), (x + s / 2, y - s / 2)]); c.set_source_rgb(*[min(1, v * 1.25) for v in col]); c.fill()
        poly(c, [(x + s / 2, y - s / 2), (x + s / 2 + 12, y - s / 2 - 10), (x + s / 2 + 12, y + s / 2 - 10), (x + s / 2, y + s / 2)]); c.set_source_rgb(*[v * 0.7 for v in col]); c.fill()
        c.select_font_face("Anton"); c.set_font_size(s * 0.7); e = c.text_extents(l)
        c.move_to(x - e.width / 2 - e.x_bearing, y + e.height / 2); c.set_source_rgb(1, 1, 1); c.show_text(l)


# --------------------------------------------------------------------------- lumière
def _lumiere(mode, h=CH, w=CW):
    o = M  # décalage écran -> surface
    vx, vy = VEILLEUSE[0] + o, VEILLEUSE[1] + o
    x0, y0, x1, y1 = [v + o for v in FENETRE]
    if mode == "nuit":
        L = np.zeros((h, w, 3), np.float32) + couleur((0.07, 0.085, 0.15))
        # tache de lune sur le lit et le plancher (avec l'ombre des croisillons)
        tache = [(x0 + 60, 1060 + o), (x1 + 40, 1060 + o), (x1 + 330, 1720 + o), (x0 + 210, 1720 + o)]
        m = masque_poly(h, w, tache, 0)
        mx = (tache[0][0] + tache[1][0] + tache[2][0] + tache[3][0]) / 4
        cv2.line(m, (int(mx - 60), 1060 + o), (int(mx + 60), 1720 + o), 0.0, 14)
        cv2.line(m, (x0 + 140, 1360 + o), (x1 + 200, 1360 + o), 0.0, 12)
        m = cv2.GaussianBlur(m, (0, 0), 7)
        L += m[..., None] * couleur((0.5, 0.6, 0.85)) * 0.62
        L += radial(h, w, x0 + 180, y0 + 220, 900, 2.2)[..., None] * couleur((0.22, 0.3, 0.55))
        # veilleuse
        L += radial(h, w, vx, vy, 700, 2.0)[..., None] * couleur((1.1, 0.55, 0.22)) * 1.2
        L += radial(h, w, vx, vy, 170, 1.5)[..., None] * couleur((1.3, 0.8, 0.45))
    elif mode == "lampe":   # plafonnier allumé
        L = np.zeros((h, w, 3), np.float32) + couleur((0.42, 0.38, 0.33))
        L += radial(h, w, 540 + o, 150 + o, 1500, 1.4)[..., None] * couleur((0.85, 0.72, 0.55))
        L += radial(h, w, vx, vy, 500, 2.0)[..., None] * couleur((0.6, 0.3, 0.12))
    else:
        L = np.zeros((h, w, 3), np.float32) + couleur((0.5, 0.47, 0.44))
        tache = [(x0 + 120, 1040 + o), (x1 + 80, 1040 + o), (x1 + 480, 1800 + o), (x0 + 330, 1800 + o)]
        m = masque_poly(h, w, tache, 0)
        mx = sum(p[0] for p in tache) / 4
        cv2.line(m, (int(mx - 80), 1040 + o), (int(mx + 100), 1800 + o), 0.0, 14)
        m = cv2.GaussianBlur(m, (0, 0), 6)
        L += m[..., None] * couleur((1.25, 0.98, 0.7))
        L += radial(h, w, x0 + 180, y0 + 200, 1100, 1.6)[..., None] * couleur((0.6, 0.5, 0.38))
    # occlusion ambiante : coins et pied des murs
    ao = np.ones((h, w), np.float32)
    lignes = [((BX0, BY0), (BX0, BY1)), ((BX1, BY0), (BX1, BY1)), ((BX0, BY1), (BX1, BY1)), ((BX0, BY0), (BX1, BY0)),
              ((BX0, BY1), P(BX0, BY1, 4)), ((BX1, BY1), P(BX1, BY1, 4)), ((BX0, BY0), P(BX0, BY0, 4)), ((BX1, BY0), P(BX1, BY0, 4))]
    mm = np.zeros((h, w), np.float32)
    for a, b in lignes:
        cv2.line(mm, (int(a[0] + o), int(a[1] + o)), (int(b[0] + o), int(b[1] + o)), 1.0, 10)
    ao -= 0.45 * cv2.GaussianBlur(mm, (0, 0), 28)
    return L * ao[..., None]


def chambre(mode="nuit", poupee="etagere", fille=True, extra=None):
    """Décor complet éclairé (surface cairo CW x CH). poupee : 'etagere', 'lit' ou None.
    extra(c) : dessin supplémentaire en albedo (ex. la Pleureuse immobile au pied du lit)."""
    def fabriquer():
        s, c = nouvelle(); c.translate(M, M)
        _murs(c); _fil_guirlande(c); _fenetre(c); _rideaux(c); _etagere(c); _lit(c); _mobile(c)
        if fille: fille_endormie(c)
        _tapis_jouets(c)
        import poupee as PP
        if poupee == "etagere": PP.poupee_assise(c, *ETAGERE_POUPEE, 0.34)
        elif poupee == "lit": PP.poupee_assise(c, *LIT_POUPEE, 0.5)
        if extra: extra(c)
        alb = vers_np(s)[..., :3]
        # textures : grain du plâtre, du bois, du tissu
        n = fbm(CH, CW, 40, 5, 1); n2 = fbm(CH, CW, 6, 3, 2)
        alb = alb * (1 + 0.07 * n[..., None] + 0.05 * n2[..., None])
        img = eclairer(alb, _lumiere(mode))
        # couche émissive : ciel par la fenêtre (le verre reste un peu reflet), croisillons dessinés par-dessus
        e, ce = nouvelle(); ce.translate(M, M); _ciel(ce, mode == "matin"); em = vers_np(e)
        img = img * (1 - em[..., 3:]) + em[..., :3] * (0.9 if mode == "nuit" else 1.15)
        s2, c2 = nouvelle(); c2.translate(M, M); _croisillons(c2); cr = vers_np(s2)
        lum_crois = {"nuit": 0.12, "lampe": 0.7}.get(mode, 0.75)
        img = img * (1 - cr[..., 3:]) + cr[..., :3] * lum_crois
        vx, vy = VEILLEUSE[0] + M, VEILLEUSE[1] + M
        if mode == "nuit":
            img += radial(CH, CW, vx, vy - 18, 40, 1.2)[..., None] * couleur((1, 0.7, 0.4)) * 1.4
        for i, (gx, gy) in enumerate(guirlande()):   # guirlande lumineuse
            col = ((1, 0.75, 0.4), (1, 0.85, 0.55), (1, 0.6, 0.35))[i % 3]
            k = 1.0 if mode == "nuit" else 0.35
            img += radial(CH, CW, gx + M, gy + M + 8, 16, 1.0)[..., None] * couleur(col) * 1.6 * k
            img += radial(CH, CW, gx + M, gy + M + 8, 90, 2.0)[..., None] * couleur(col) * 0.25 * k
        img = bloom(img, 0.65 if mode == "nuit" else 0.8, 26, 0.7)
        if mode == "nuit":
            img = etalonner(img, ombres=(0.01, 0.02, 0.05), hautes=(1.0, 0.95, 0.88), contraste=1.1, sat=0.92)
        elif mode == "lampe":
            img = etalonner(img, ombres=(0.03, 0.02, 0.02), hautes=(1.0, 0.93, 0.8), contraste=1.08, sat=0.95)
        else:
            img = etalonner(img, ombres=(0.04, 0.03, 0.02), hautes=(1.0, 0.95, 0.85), contraste=1.05, sat=1.05)
        return img
    return fabriquer()


def surface(mode="nuit", poupee="etagere", fille=True, extra=None, cle=None):
    k = cle or f"chambre-{mode}-{poupee}-{fille}"
    return cache(k, lambda: vers_surf(chambre(mode, poupee, fille, extra)))

def image(mode="nuit", poupee="etagere", fille=True, extra=None, cle=None):
    """Version numpy (pour la vision nocturne du babyphone)."""
    k = (cle or f"chambre-{mode}-{poupee}-{fille}") + "-np"
    return cache(k, lambda: chambre(mode, poupee, fille, extra))
