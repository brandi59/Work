"""Personnages réalistes de « La Faucheuse contre Le Géant qui Sourit » (dessin albedo + éclairage numpy).

- Le Géant qui Sourit (création originale) : crâne chauve, allongé et creusé, peau grise cendrée,
  yeux ronds sans paupières, sourire d'une oreille à l'autre, cent dents. Tête, mains, silhouette.
- La Faucheuse : grande robe noire en lambeaux, capuche, crâne aux yeux cyan, mains d'os, faux.

Chaque fonction publique dessine directement dans le contexte (x, y = point d'ancrage écran, s = échelle).
"""
import math, random
import cairo, cv2
import numpy as np
from reel import grad_lin, grad_rad, poly, vers_np, couleur
from personnages_reel import eclairer_perso

PEAU_G = (0.74, 0.71, 0.68)        # peau du géant (gris cendré)
CYAN = (0.45, 0.95, 1.0)


def _eclaire(c, draw, x, y, w, h, s, **kw):
    """Calque éclairé de taille (w, h)*s posé avec son coin haut-gauche en (x, y)."""
    W_, H_ = int(w * s), int(h * s)
    if W_ < 4 or H_ < 4: return
    def d(cc):
        cc.scale(s, s); draw(cc)
    eclairer_perso(c, d, x, y, W_, H_, **kw)

def lueur(c, x, y, r, col, a):
    c.set_source(grad_rad(c, x, y, 0, r, [(0, (*col, a)), (0.3, (*col, a * 0.45)), (1, (*col, 0))]))
    c.arc(x, y, r, 0, 2 * math.pi); c.fill()


# =========================================================================== LE GÉANT QUI SOURIT
# boîte de la tête : 700 x 1000 ; centre du visage (350, 430) ; menton ~ (350, 760)
def _tete(c, t, ouv=0.0, regard=(0.0, 0.0), pupille=1.0, fendu=0.0, sang=0.0, hurle=0.0):
    rnd = random.Random(7)
    # cou long et maigre + épaules osseuses
    c.move_to(270, 700); c.curve_to(262, 820, 250, 900, 120, 960); c.line_to(-100, 1000); c.line_to(800, 1000); c.line_to(580, 960)
    c.curve_to(450, 900, 438, 820, 430, 700); c.close_path()
    c.set_source(grad_lin(c, 250, 0, 450, 0, [(0, tuple(v * 0.6 for v in PEAU_G)), (0.6, PEAU_G), (1, tuple(v * 0.75 for v in PEAU_G))])); c.fill()
    for sgn in (-1, 1):   # tendons du cou
        c.move_to(350 + sgn * 30, 740); c.curve_to(350 + sgn * 45, 820, 350 + sgn * 70, 900, 350 + sgn * 120, 960)
        c.set_source_rgba(0.3, 0.28, 0.27, 0.35); c.set_line_width(10); c.stroke()
    c.move_to(150, 990); c.curve_to(250, 950, 450, 950, 550, 990); c.set_source_rgba(0.3, 0.28, 0.27, 0.4); c.set_line_width(8); c.stroke()  # clavicules
    jaw = 70 * ouv
    # crâne : œuf allongé, tempes creuses, pommettes saillantes
    c.move_to(350, 40)
    c.curve_to(520, 40, 590, 170, 585, 330)
    c.curve_to(582, 420, 600, 500, 590, 560)          # pommette
    c.curve_to(575, 680 + jaw, 470, 770 + jaw, 350, 775 + jaw)
    c.curve_to(230, 770 + jaw, 125, 680 + jaw, 110, 560)
    c.curve_to(100, 500, 118, 420, 115, 330)
    c.curve_to(110, 170, 180, 40, 350, 40); c.close_path()
    c.set_source(grad_rad(c, 330, 330, 40, 470, [(0, (0.85, 0.82, 0.78)), (0.6, PEAU_G), (1, (0.5, 0.48, 0.47))])); c.fill()
    # creux des tempes et des joues
    for sgn in (-1, 1):
        c.save(); c.translate(350 + sgn * 205, 300); c.scale(0.45, 1); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, 350 + sgn * 205, 300, 0, 70, [(0, (0.4, 0.38, 0.38, 0.45)), (1, (0.4, 0.38, 0.38, 0))])); c.fill()
        c.save(); c.translate(350 + sgn * 170, 600); c.scale(0.5, 1); c.arc(0, 0, 90, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, 350 + sgn * 170, 600, 0, 90, [(0, (0.35, 0.33, 0.33, 0.5)), (1, (0.35, 0.33, 0.33, 0))])); c.fill()
    # veines bleutées sur le crâne
    for k in range(7):
        x = rnd.uniform(160, 540); y = rnd.uniform(90, 260)
        c.move_to(x, y)
        for j in range(5):
            x += rnd.uniform(-25, 25); y += rnd.uniform(10, 30); c.line_to(x, y)
        c.set_source_rgba(0.35, 0.4, 0.55, 0.3); c.set_line_width(rnd.uniform(2, 4)); c.stroke()
    # rides du front (il hausse les sourcils en permanence : air ravi)
    for k in range(4):
        y = 205 + k * 24
        c.move_to(210, y + 10); c.curve_to(290, y - 8 - 6 * hurle, 410, y - 8 - 6 * hurle, 490, y + 10)
        c.set_source_rgba(0.3, 0.27, 0.26, 0.45); c.set_line_width(4); c.stroke()
    # yeux : ronds, sans paupières, cernes sombres
    for sgn in (-1, 1):
        ex, ey = 350 + sgn * 118, 375
        c.save(); c.translate(ex, ey + 8); c.scale(1.25, 1.1); c.arc(0, 0, 78, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, ex, ey + 8, 40, 100, [(0, (0.2, 0.17, 0.18, 0.9)), (1, (0.2, 0.17, 0.18, 0))])); c.fill()
        c.arc(ex, ey, 62, 0, 2 * math.pi)
        c.set_source(grad_rad(c, ex - 15, ey - 20, 5, 62, [(0, (0.97, 0.95, 0.9)), (0.8, (0.88, 0.84, 0.78)), (1, (0.65, 0.55, 0.5))])); c.fill()
        for k in range(9):   # vaisseaux rouges
            a = rnd.uniform(0, 2 * math.pi)
            c.move_to(ex + 60 * math.cos(a), ey + 60 * math.sin(a))
            c.curve_to(ex + 45 * math.cos(a + 0.2), ey + 45 * math.sin(a + 0.2), ex + 38 * math.cos(a - 0.1), ey + 38 * math.sin(a - 0.1),
                       ex + 30 * math.cos(a + 0.1), ey + 30 * math.sin(a + 0.1))
            c.set_source_rgba(0.75, 0.15, 0.12, 0.55); c.set_line_width(1.8); c.stroke()
        px, py = ex + regard[0] * 26, ey + regard[1] * 22
        r = 21 * (0.55 + 0.45 * pupille)
        c.arc(px, py, r * 1.35, 0, 2 * math.pi); c.set_source_rgb(0.22, 0.2, 0.18); c.fill()   # iris gris
        c.arc(px, py, r * 0.75, 0, 2 * math.pi); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
        c.arc(px - 7, py - 8, 5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
        c.arc(ex, ey, 62, 0, 2 * math.pi); c.set_source_rgba(0.15, 0.1, 0.1, 0.6); c.set_line_width(3); c.stroke()
    # nez : deux fentes
    c.move_to(330, 470); c.curve_to(335, 500, 345, 520, 350, 525); c.curve_to(355, 520, 365, 500, 370, 470)
    c.set_source_rgba(0.4, 0.37, 0.36, 0.4); c.set_line_width(5); c.stroke()
    for sgn in (-1, 1):
        c.save(); c.translate(350 + sgn * 16, 525); c.rotate(sgn * 0.5); c.scale(1, 0.45); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.08, 0.05, 0.05); c.fill()
    # LE SOURIRE : d'une oreille à l'autre, coins relevés
    xg, xd, yc, ym = 140, 560, 545, 640          # coins, centre
    # lèvre supérieure (fixe) et inférieure (descend avec la mâchoire)
    haut = [(xg, yc), (250, ym - 30), (350, ym - 22), (450, ym - 30), (xd, yc)]
    bas = [(xd, yc), (455, ym + 20 + jaw * 1.4), (350, ym + 34 + jaw * 1.5), (245, ym + 20 + jaw * 1.4), (xg, yc)]
    def contour():
        c.move_to(*haut[0]); c.curve_to(190, ym - 10, 230, ym - 30, 350, ym - 24); c.curve_to(470, ym - 30, 510, ym - 10, xd, yc)
        c.curve_to(515, ym + 25 + jaw, 460, ym + 45 + jaw * 1.5, 350, ym + 48 + jaw * 1.5)
        c.curve_to(240, ym + 45 + jaw * 1.5, 185, ym + 25 + jaw, xg, yc); c.close_path()
    contour(); c.set_source_rgb(0.08, 0.02, 0.02); c.fill()
    c.save(); contour(); c.clip()
    c.set_source(grad_rad(c, 350, ym + 40, 10, 200, [(0, (0.0, 0.0, 0.0)), (1, (0.25, 0.05, 0.05))])); c.paint()   # gorge noire
    # gencives + dents du haut (nombreuses, serrées, légèrement jaunes)
    c.move_to(xg, yc); c.curve_to(230, ym - 34, 470, ym - 34, xd, yc); c.line_to(xd, yc + 18); c.curve_to(470, ym - 6, 230, ym - 6, xg, yc + 18)
    c.close_path(); c.set_source_rgb(0.42, 0.1, 0.12); c.fill()
    n = 26
    for k in range(n):
        u = (k + 0.5) / n; x = xg + 10 + u * (xd - xg - 20)
        yb = yc + (ym - 22 - yc) * (1 - (2 * u - 1) ** 2) * 1.0
        hh = 30 + 18 * (1 - abs(2 * u - 1)); ww = (xd - xg) / n * 0.92
        c.move_to(x - ww / 2, yb - 6); c.line_to(x - ww / 2, yb + hh - 6); c.curve_to(x - ww / 2, yb + hh + 2, x + ww / 2, yb + hh + 2, x + ww / 2, yb + hh - 6)
        c.line_to(x + ww / 2, yb - 6); c.close_path()
        g = rnd.uniform(0.82, 0.95); c.set_source(grad_lin(c, 0, yb, 0, yb + hh, [(0, (g, g * 0.95, g * 0.8)), (1, (g * 0.85, g * 0.8, g * 0.65))])); c.fill()
        c.move_to(x + ww / 2, yb - 4); c.line_to(x + ww / 2, yb + hh - 8); c.set_source_rgba(0.3, 0.25, 0.2, 0.6); c.set_line_width(1.5); c.stroke()
    # dents du bas (suivent la mâchoire)
    for k in range(n - 2):
        u = (k + 1.5) / n; x = xg + 10 + u * (xd - xg - 20)
        yb = yc + (ym + 40 + jaw * 1.45 - yc) * (1 - (2 * u - 1) ** 2) ** 0.8
        hh = 26 + 14 * (1 - abs(2 * u - 1)); ww = (xd - xg) / n * 0.92
        c.rectangle(x - ww / 2, yb - hh, ww, hh)
        g = rnd.uniform(0.75, 0.9); c.set_source_rgb(g, g * 0.93, g * 0.75); c.fill()
        c.move_to(x + ww / 2, yb - hh); c.line_to(x + ww / 2, yb); c.set_source_rgba(0.3, 0.25, 0.2, 0.6); c.set_line_width(1.5); c.stroke()
    if ouv > 0.2:   # filets de salive
        for k in range(5):
            x = 230 + k * 60 + rnd.uniform(-10, 10)
            c.move_to(x, ym - 5); c.curve_to(x + 5, ym + 20 * ouv, x - 5, ym + 50 * ouv, x + 2, ym + 30 + jaw * 1.3)
            c.set_source_rgba(0.8, 0.75, 0.7, 0.35 * ouv); c.set_line_width(2); c.stroke()
    c.restore()
    # lèvres fines et plis du sourire qui remontent jusqu'aux joues
    contour(); c.set_source_rgba(0.45, 0.32, 0.32, 0.9); c.set_line_width(7); c.stroke()
    for sgn in (-1, 1):
        x0 = 350 + sgn * 210
        c.move_to(x0, yc - 5); c.curve_to(x0 + sgn * 25, yc - 60, x0 + sgn * 20, yc - 110, x0 + sgn * 5, yc - 150)
        c.set_source_rgba(0.3, 0.27, 0.27, 0.55); c.set_line_width(6); c.stroke()
        for k in range(3):   # pattes d'oie du sourire
            c.move_to(350 + sgn * 190, 440 + k * 15); c.line_to(350 + sgn * 235, 425 + k * 22)
            c.set_source_rgba(0.3, 0.27, 0.27, 0.4); c.set_line_width(3); c.stroke()
    # sang noir (doigts tranchés, visage fendu)
    if sang > 0:
        for k in range(6):
            x = 250 + k * 40; L = 40 + 160 * sang * rnd.uniform(0.5, 1)
            c.move_to(x - 5, 690); c.curve_to(x - 5, 690 + L * 0.5, x + 5, 690 + L * 0.5, x + 5, 690 + L); c.line_to(x - 3, 690 + L)
            c.set_source_rgba(0.04, 0.02, 0.03, 0.9); c.set_line_width(9); c.stroke()

def tete_geant(c, x, y, s, t, ouv=0.0, regard=(0.0, 0.0), pupille=1.0, fendu=0.0, sang=0.0, hurle=0.0,
               cle=(0.7, 0.8, 1.0), cote=1, fill=(0.12, 0.14, 0.2), rim=(0.6, 0.75, 1.0), rim_k=0.9, ombre=0.85, flou=0.0, sombre=0.0):
    """Tête du géant ; (x, y) = centre du visage à l'écran."""
    respir = 1 + 0.006 * math.sin(t * 1.6)
    s = s * respir
    def d(cc):
        _tete(cc, t, ouv, regard, pupille, 0.0, sang, hurle)
    if fendu <= 0:
        _eclaire(c, d, x - 350 * s, y - 430 * s, 700, 1000, s, cle=tuple(v * (1 - sombre) for v in cle), cote=cote,
                 fill=tuple(v * (1 - sombre) for v in fill), rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
        return
    # visage fendu en deux : deux moitiés qui glissent le long de la coupe (diagonale)
    for side in (-1, 1):
        c.save()
        off = fendu * 150 * s * side
        c.translate(off, -off * 0.4 + fendu * 120 * s)
        c.translate(x, y); c.rotate(side * fendu * 0.12); c.translate(-x, -y)
        c.move_to(-2000, -2000)
        x0, y0 = x - 330 * s, y - 520 * s; x1, y1 = x + 330 * s, y + 380 * s   # ligne de coupe
        if side < 0: poly(c, [(x0 - 5 * (x1 - x0), y0 - 5 * (y1 - y0)), (x1 + 5 * (x1 - x0), y1 + 5 * (y1 - y0)), (x - 8000 * s, y + 8000 * s)])
        else: poly(c, [(x0 - 5 * (x1 - x0), y0 - 5 * (y1 - y0)), (x1 + 5 * (x1 - x0), y1 + 5 * (y1 - y0)), (x + 8000 * s, y - 8000 * s)])
        c.clip()
        _eclaire(c, d, x - 350 * s, y - 430 * s, 700, 1000, s, cle=cle, cote=cote, fill=fill, rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
        c.restore()
    # lueur cyan dans la coupe + sang noir
    x0, y0 = x - 330 * s, y - 520 * s; x1, y1 = x + 330 * s, y + 380 * s
    c.move_to(x0, y0); c.line_to(x1, y1)
    c.set_source_rgba(*CYAN, 0.6 * max(0, 1 - fendu)); c.set_line_width(30 * s * fendu + 4); c.stroke()
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(0.02, 0.01, 0.02, 0.9); c.set_line_width(18 * s * fendu + 2); c.stroke()


def silhouette_geant(c, x, y, s, t, regard=(0, 0), ouv=0.0, lum=0.35, bras=0.0):
    """Le géant vu de loin : tête et épaules au-dessus des sapins, éclairé par la lune (contre-jour)."""
    # épaules et bras (silhouette sombre)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-70, 160); c.curve_to(-110, 250, -300, 250, -420, 340); c.line_to(-470, 1400); c.line_to(470, 1400); c.line_to(420, 340)
    c.curve_to(300, 250, 110, 250, 70, 160); c.close_path()
    c.set_source(grad_lin(c, -470, 0, 470, 0, [(0, (0.05, 0.05, 0.07)), (0.7, (0.12, 0.12, 0.15)), (1, (0.25, 0.27, 0.33))])); c.fill()
    if bras > 0:   # bras levé, main ouverte vers la caméra
        c.move_to(380, 520); c.curve_to(460, 300 - 300 * bras, 380, 0 - 300 * bras, 300, -200 - 300 * bras)
        c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(110); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    tete_geant(c, x, y - 80 * s, s * 0.55, t, ouv=ouv, regard=regard, cle=(0.6 * lum, 0.7 * lum, 0.95 * lum), fill=(0.05, 0.06, 0.09),
               rim=(0.65, 0.78, 1), rim_k=1.2, ombre=0.9)


# --------------------------------------------------------------------------- la main du géant
def _main(c, ferme, t, doigts_coupes=0, ecarte=0.0):
    """Main gauche, paume vers la caméra, boîte 900 x 1400 ; poignet en bas (450, 1400)."""
    peau = PEAU_G
    # avant-bras et paume
    c.move_to(330, 1400); c.curve_to(320, 1200, 250, 1050, 230, 870); c.curve_to(240, 760, 320, 700, 450, 700)
    c.curve_to(580, 700, 680, 760, 690, 880); c.curve_to(670, 1050, 590, 1200, 580, 1400); c.close_path()
    c.set_source(grad_rad(c, 430, 900, 40, 380, [(0, (0.82, 0.78, 0.74)), (1, tuple(v * 0.7 for v in peau))])); c.fill()
    c.move_to(300, 960); c.curve_to(380, 900, 480, 1000, 520, 1080); c.set_source_rgba(0.35, 0.3, 0.3, 0.4); c.set_line_width(5); c.stroke()
    c.move_to(330, 830); c.curve_to(420, 860, 560, 840, 650, 800); c.set_source_rgba(0.35, 0.3, 0.3, 0.4); c.set_line_width(5); c.stroke()
    # doigts : quatre longs doigts à trois phalanges, pouce
    bases = [(275, 740, -2.05), (385, 705, -1.72), (500, 705, -1.45), (610, 740, -1.15)]
    longs = [(300, 230, 170), (340, 260, 190), (330, 250, 180), (270, 200, 150)]
    for i, ((bx, by, a), L) in enumerate(zip(bases, longs)):
        a += ecarte * (i - 1.5) * 0.15
        coupe = i >= 4 - doigts_coupes
        x, y = bx, by; w = 84 - i * 4
        for j, l in enumerate(L):
            if coupe and j >= 1: break
            a2 = a + ferme * (0.9 + 0.25 * j) * (1 if a < -math.pi / 2 else 1)
            x2, y2 = x + l * math.cos(a2), y + l * math.sin(a2)
            c.move_to(x, y); c.line_to(x2, y2); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgb(*[v * (0.95 - 0.08 * j) for v in peau]); c.set_line_width(w); c.stroke()
            # pli de l'articulation
            nx, ny = -math.sin(a2), math.cos(a2)
            c.move_to(x + nx * w * 0.35, y + ny * w * 0.35); c.line_to(x - nx * w * 0.35, y - ny * w * 0.35)
            c.set_source_rgba(0.3, 0.27, 0.26, 0.35); c.set_line_width(3); c.stroke()
            x, y, a = x2, y2, a2; w *= 0.86
        if coupe:   # moignon : chair noire et sang
            c.arc(x, y, w * 0.45, 0, 2 * math.pi); c.set_source_rgb(0.06, 0.02, 0.03); c.fill()
        else:   # ongle long et jaunâtre
            c.save(); c.translate(x, y); c.rotate(a)
            c.move_to(-30, -w * 0.38); c.line_to(18, -w * 0.3); c.curve_to(34, -w * 0.1, 34, w * 0.1, 18, w * 0.3); c.line_to(-30, w * 0.38); c.close_path()
            c.set_source_rgb(0.72, 0.66, 0.5); c.fill(); c.restore()
    # pouce
    x, y, a = 660, 960, -0.55 + ferme * 0.9
    for l, w in ((180, 74), (140, 62)):
        x2, y2 = x + l * math.cos(a), y + l * math.sin(a)
        c.move_to(x, y); c.line_to(x2, y2); c.set_source_rgb(*[v * 0.9 for v in peau]); c.set_line_width(w); c.stroke()
        x, y = x2, y2; a += ferme * 0.6 - 0.2

def main_geant(c, x, y, s, ang, t, ferme=0.0, doigts_coupes=0, ecarte=0.0, cle=(0.7, 0.8, 1.0), cote=1, fill=(0.12, 0.14, 0.2),
               rim=(0.6, 0.75, 1.0), rim_k=0.9, ombre=0.8, flou=0.0, flip=False):
    """Main du géant, poignet en (x, y), orientée d'un angle ang (0 = doigts vers le haut)."""
    c.save(); c.translate(x, y); c.rotate(ang)
    if flip: c.scale(-1, 1)
    def d(cc):
        cc.translate(300, 300); _main(cc, ferme, t, doigts_coupes, ecarte)
    _eclaire(c, d, -750 * s, -1700 * s, 1500, 1700, s,
             cle=cle, cote=cote * (-1 if flip else 1), fill=fill, rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
    c.restore()


# =========================================================================== LA FAUCHEUSE
# boîte 800 x 1300 ; pieds (400, 1260) ; visage (400, 250)
def _faucheuse(c, t, faux=0.0, main_tend=0.0, sablier=0.0, sans_faux=False):
    rnd = random.Random(11)
    # robe : grande cape noire, bas en lambeaux qui flottent
    c.move_to(400, 90)
    c.curve_to(560, 90, 610, 220, 600, 380)
    c.curve_to(640, 600, 700, 900, 720, 1180)
    for k in range(12):   # lambeaux
        u = k / 11
        x = 720 - u * 640; y = 1180 + 70 * (k % 2) + 25 * math.sin(t * 3 + k * 1.7)
        c.line_to(x + 20 * math.sin(t * 2 + k), y)
    c.line_to(80, 1180)
    c.curve_to(100, 900, 160, 600, 200, 380)
    c.curve_to(190, 220, 240, 90, 400, 90); c.close_path()
    c.set_source(grad_lin(c, 80, 0, 720, 0, [(0, (0.03, 0.03, 0.035)), (0.5, (0.09, 0.09, 0.1)), (1, (0.05, 0.05, 0.06))])); c.fill()
    for k in range(9):   # plis verticaux du tissu
        x = 180 + k * 55 + rnd.uniform(-10, 10)
        c.move_to(x + 30, 420); c.curve_to(x + 10, 700, x - 10 + 8 * math.sin(t * 2 + k), 950, x - 30 + 15 * math.sin(t * 2.5 + k), 1200)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(rnd.uniform(6, 14)); c.stroke()
        c.move_to(x + 42, 420); c.curve_to(x + 22, 700, x + 2 + 8 * math.sin(t * 2 + k), 950, x - 18 + 15 * math.sin(t * 2.5 + k), 1200)
        c.set_source_rgba(0.3, 0.3, 0.33, 0.12); c.set_line_width(4); c.stroke()
    # capuche : pointe, ouverture très sombre
    c.move_to(400, 40); c.curve_to(520, 60, 560, 160, 555, 300); c.curve_to(540, 380, 470, 420, 400, 420)
    c.curve_to(330, 420, 260, 380, 245, 300); c.curve_to(240, 160, 280, 60, 400, 40); c.close_path()
    c.set_source(grad_lin(c, 245, 0, 555, 0, [(0, (0.04, 0.04, 0.045)), (0.6, (0.12, 0.12, 0.13)), (1, (0.07, 0.07, 0.08))])); c.fill()
    c.save(); c.translate(400, 270); c.scale(1, 1.25); c.arc(0, 0, 105, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, 400, 260, 20, 135, [(0, (0.0, 0.0, 0.0)), (0.8, (0.01, 0.01, 0.01)), (1, (0.05, 0.05, 0.05))])); c.fill()
    # crâne dans l'ombre de la capuche
    c.move_to(400, 175); c.curve_to(460, 175, 480, 230, 475, 280); c.curve_to(470, 320, 445, 335, 440, 360)
    c.curve_to(430, 385, 370, 385, 360, 360); c.curve_to(355, 335, 330, 320, 325, 280); c.curve_to(320, 230, 340, 175, 400, 175); c.close_path()
    c.set_source(grad_rad(c, 410, 240, 10, 120, [(0, (0.78, 0.76, 0.7)), (1, (0.35, 0.33, 0.3))])); c.fill()
    for sgn in (-1, 1):   # orbites
        c.save(); c.translate(400 + sgn * 33, 265); c.rotate(sgn * 0.2); c.scale(1, 0.85); c.arc(0, 0, 25, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
    c.move_to(400, 295); c.line_to(390, 320); c.line_to(410, 320); c.close_path(); c.set_source_rgb(0.02, 0.02, 0.02); c.fill()
    for k in range(8):   # dents
        x = 372 + k * 8
        c.rectangle(x, 340, 6.5, 18); c.set_source_rgb(0.75, 0.72, 0.65); c.fill()
    c.move_to(368, 349); c.line_to(434, 349); c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(1.5); c.stroke()
    # bras gauche tendu (offre) : main d'os
    if main_tend > 0:
        ax, ay = 300, 470
        hx, hy = ax - 120 - 80 * main_tend, ay + 120 - 60 * main_tend
        c.move_to(ax, ay - 40); c.curve_to(ax - 60, ay, hx + 40, hy - 40, hx + 30, hy - 20); c.line_to(hx + 40, hy + 30)
        c.curve_to(ax - 40, ay + 120, ax + 20, ay + 90, ax + 20, ay + 60); c.close_path()
        c.set_source_rgb(0.08, 0.08, 0.09); c.fill()
        _main_os(c, hx, hy, -1, t)
        if sablier > 0:
            _sablier(c, hx - 10, hy - 95, sablier, t)
    # mains d'os sur le manche + faux
    if not sans_faux:
        c.save(); c.translate(520, 560); c.rotate(faux)
        c.move_to(0, 660); c.line_to(0, -400); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source(grad_lin(c, -10, 0, 10, 0, [(0, (0.12, 0.08, 0.05)), (0.6, (0.35, 0.25, 0.15)), (1, (0.15, 0.1, 0.06))])); c.set_line_width(22); c.stroke()
        for k in range(10):   # nœuds du bois
            y = -580 + k * 125
            c.move_to(-9, y); c.line_to(9, y + 6); c.set_source_rgba(0.05, 0.03, 0.02, 0.7); c.set_line_width(3); c.stroke()
        # lame courbe
        c.translate(0, 220)
        c.move_to(0, -610); c.curve_to(-120, -720, -360, -720, -520, -560)
        c.curve_to(-360, -640, -150, -620, 6, -540); c.close_path()
        c.set_source(grad_lin(c, 0, -720, 0, -540, [(0, (0.9, 0.92, 0.95)), (0.45, (0.55, 0.58, 0.62)), (1, (0.22, 0.24, 0.27))])); c.fill()
        c.move_to(0, -540); c.curve_to(-150, -620, -360, -640, -520, -560); c.set_source_rgb(0.97, 0.98, 1); c.set_line_width(4); c.stroke()  # fil
        c.rectangle(-16, -630, 32, 80); c.set_source_rgb(0.2, 0.2, 0.22); c.fill()   # virole
        c.translate(0, -220)
        _main_os(c, 0, -150, 1, t); _main_os(c, 0, 120, 1, t + 1)
        c.restore()

def _main_os(c, x, y, sgn, t):
    c.save(); c.translate(x - 34 * sgn, y + 10); c.scale(1, 1.5); c.arc(0, 0, 22, 0, 2 * math.pi); c.restore()   # dos de la main
    c.set_source_rgb(0.62, 0.6, 0.54); c.fill()
    for k in range(4):   # quatre doigts d'os recourbés autour du manche
        yy = y - 26 + k * 17
        c.move_to(x - 30 * sgn, yy); c.curve_to(x - 5 * sgn, yy - 16, x + 22 * sgn, yy - 10, x + 20 * sgn, yy + 8)
        c.set_source_rgb(0.78, 0.75, 0.68); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for (px, py) in ((x - 30 * sgn, yy), (x + 4 * sgn, yy - 12), (x + 21 * sgn, yy - 2)):
            c.arc(px, py, 5.5, 0, 2 * math.pi); c.set_source_rgb(0.88, 0.85, 0.78); c.fill()
    c.move_to(x - 50 * sgn, y + 60); c.line_to(x - 40 * sgn, y + 26); c.set_source_rgb(0.7, 0.67, 0.6); c.set_line_width(16); c.stroke()

def _sablier(c, x, y, p, t):
    """Sablier tenu dans la main : le sable (une vie) qui coule."""
    c.save(); c.translate(x, y)
    for sy in (-1, 1):
        c.move_to(-48, sy * 78); c.curve_to(-48, sy * 20, -6, sy * 12, -5, 0); c.line_to(5, 0); c.curve_to(6, sy * 12, 48, sy * 20, 48, sy * 78); c.close_path()
        c.set_source_rgba(0.75, 0.9, 1, 0.25); c.fill_preserve(); c.set_source_rgba(0.9, 0.95, 1, 0.6); c.set_line_width(2.5); c.stroke()
    h1 = 55 * (1 - p); h2 = 55 * p
    c.move_to(-40 * (h1 / 55) - 4, -h1 - 8); c.line_to(40 * (h1 / 55) + 4, -h1 - 8); c.line_to(4, -6); c.line_to(-4, -6); c.close_path()
    c.set_source_rgb(0.85, 0.75, 0.45); c.fill()
    c.move_to(-44, 76); c.curve_to(-30, 76 - h2, 30, 76 - h2, 44, 76); c.close_path(); c.fill()
    c.move_to(0, -4); c.line_to(0, 74 - h2 * 0.5); c.set_line_width(2); c.stroke()
    for sy in (-1, 1):
        c.rectangle(-58, sy * 78 - 6, 116, 12); c.set_source_rgb(0.25, 0.18, 0.1); c.fill()
    c.restore()

def faucheuse(c, x, y, s, t, faux=0.0, main_tend=0.0, sablier=0.0, yeux=1.0, cle=(0.6, 0.75, 1.0), cote=1, fill=(0.1, 0.12, 0.18),
              rim=(0.5, 0.85, 1.0), rim_k=1.0, ombre=0.85, flou=0.0, flip=False, sans_faux=False, flotte=True):
    """La Faucheuse ; (x, y) = pieds à l'écran. Les yeux brillent en cyan par-dessus l'éclairage."""
    if flotte: y = y - 12 * s * (1 + math.sin(t * 1.4))
    c.save(); c.translate(x, y)
    if flip: c.scale(-1, 1)
    def d(cc):
        cc.translate(300, 250); _faucheuse(cc, t, faux, main_tend, sablier, sans_faux)
    _eclaire(c, d, -700 * s, -1510 * s, 1400, 1600, s,
             cle=cle, cote=cote * (-1 if flip else 1), fill=fill, rim=rim, rim_k=rim_k, ombre=ombre, flou=flou)
    if yeux > 0:   # yeux cyan
        fl = yeux * (0.85 + 0.15 * math.sin(t * 9))
        for sgn in (-1, 1):
            ex, ey = (sgn * 33) * s, (265 - 1260) * s
            lueur(c, ex, ey, 70 * s, CYAN, 0.45 * fl)
            c.arc(ex, ey, 7 * s, 0, 2 * math.pi); c.set_source_rgba(0.85, 1, 1, fl); c.fill()
    if sablier > 0 and main_tend > 0:
        hx = (300 - 120 - 80 * main_tend - 10 - 400) * s; hy = (470 + 120 - 60 * main_tend - 95 - 1260) * s
        lueur(c, hx, hy, 120 * s, (0.9, 0.8, 0.5), 0.25)
    c.restore()

def lame_trace(c, pts, p, col=CYAN, w=40):
    """Traînée lumineuse d'un coup de faux le long d'une courbe (p : avancement 0..1)."""
    n = len(pts)
    if p <= 0: return
    k1 = max(2, int(n * min(1, p))); k0 = max(0, int(n * (p - 0.45)))
    seg = pts[k0:k1]
    if len(seg) < 2: return
    for lw, a in ((w * 2.4, 0.12), (w, 0.35), (w * 0.3, 0.95)):
        c.move_to(*seg[0])
        for q in seg[1:]: c.line_to(*q)
        c.set_source_rgba(*(col if lw > w * 0.5 else (0.95, 1, 1)), a); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def arc_pts(cx, cy, r, a0, a1, n=40, ry=None):
    ry = ry or r
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / (n - 1)), cy + ry * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


# --------------------------------------------------------------------------- cartes pour les révélations (boîte 300 x 320)
def _net(c, fn):
    """Dessine à la résolution réelle de l'écran (évite d'agrandir un calque flou)."""
    k = math.hypot(*c.user_to_device_distance(1, 0))
    c.save(); c.scale(1 / k, 1 / k); fn(k); c.restore()

def carte_faucheuse(c, tint, t):
    _net(c, lambda k: faucheuse(c, 150 * k, 330 * k, 0.24 * k, t, faux=0.12, cle=(0.75, 0.88, 1), flotte=False))

def carte_geant(c, tint, t):
    _net(c, lambda k: tete_geant(c, 150 * k, 165 * k, 0.3 * k, t, regard=(0.0, 0.1), pupille=0.4, cle=(1, 0.9, 0.8), rim=(1, 0.75, 0.45)))
