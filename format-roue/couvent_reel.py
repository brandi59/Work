"""Décors réalistes de « Le Réceptacle contre La Sœur Damnée » : pensionnat dans un ancien couvent.
Couloir voûté, dortoir, porte de la chambre, portrait ancien, chapelle (nef, bancs, autel, rosace).
Même moteur que reel.py / montagne_reel.py : albedo cairo + lumière numpy, mis en cache.
"""
import math, random
import cairo, cv2
import numpy as np
from reel import (W, H, M, CW, CH, nouvelle, vers_np, vers_surf, cache, fbm, radial, couleur, bloom, grad_lin, grad_rad, poly)

def _couche(fn, cle, post=None):
    def f():
        s, c = nouvelle(); c.translate(M, M); fn(c)
        img = vers_np(s)
        if post: img = post(img)
        return vers_surf(img)
    return cache(cle, f)

def _tex(img, e=20, k=0.15, seed=1, aniso=(1, 1)):
    img[..., :3] *= (1 + k * fbm(CH, CW, e, 4, seed, aniso)[..., None])
    return img

def _L(x, y, r, col, p=1.4):
    return radial(CH, CW, x + M, y + M, r, p)[..., None] * couleur(col)

PIERRE = (0.42, 0.4, 0.37)

def pierres(c, x0, y0, x1, y1, h, seed, a=0.25):
    """Joints de pierre de taille sur un rectangle."""
    rnd = random.Random(seed); y = y0; row = 0
    while y < y1:
        x = x0 - (row % 2) * h
        while x < x1:
            w = h * rnd.uniform(1.4, 2.4)
            c.rectangle(x, y, w, h); c.set_source_rgba(0, 0, 0, a); c.set_line_width(2); c.stroke()
            c.rectangle(x + 2, y + 2, w - 4, h - 4); c.set_source_rgba(1, 1, 1, rnd.uniform(0, 0.05)); c.fill()
            x += w
        y += h; row += 1


# --------------------------------------------------------------------------- couloir voûté (perspective centrale)
VP = (540, 860)       # point de fuite

def _couloir(c):
    vx, vy = VP
    # fond : porte de la chapelle au bout
    c.set_source_rgb(0.02, 0.02, 0.025); c.paint()
    # sol en dalles
    poly(c, [(-M, H + M), (vx - 60, vy + 80), (vx + 60, vy + 80), (W + M, H + M)])
    c.set_source(grad_lin(c, 0, vy, 0, H, [(0, (0.08, 0.075, 0.07)), (1, (0.3, 0.28, 0.25))])); c.fill()
    for k in range(14):   # lignes de dalles qui fuient
        u = k / 13
        c.move_to(-M + u * (CW), H + M); c.line_to(vx - 60 + u * 120, vy + 80); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()
    for k in range(1, 18):
        z = 1 / (1 + k * 0.45); y = vy + 80 + (H + M - vy - 80) * z
        xl = vx - 60 + (-M - vx + 60) * z; xr = vx + 60 + (W + M - vx - 60) * z
        c.move_to(xl, y); c.line_to(xr, y); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()
    # murs
    for sgn in (-1, 1):
        xe = -M if sgn < 0 else W + M
        poly(c, [(xe, -M), (vx + sgn * 60, vy - 220), (vx + sgn * 60, vy + 80), (xe, H + M)])
        c.set_source(grad_lin(c, xe, 0, vx, 0, [(0, (0.32, 0.3, 0.27)), (1, (0.06, 0.055, 0.05))])); c.fill()
    # voûte
    poly(c, [(-M, -M), (W + M, -M), (vx + 60, vy - 220), (vx - 60, vy - 220)])
    c.set_source(grad_lin(c, 0, -M, 0, vy, [(0, (0.22, 0.2, 0.18)), (1, (0.04, 0.04, 0.035))])); c.fill()
    # arcs doubleaux et fenêtres en ogive (côté droit : lune)
    for k in range(9):
        z = 1 / (1 + k * 0.55)
        xl = vx + (-M - vx) * z; xr = vx + (W + M - vx) * z; yt = vy - 220 + (-M - vy + 220) * z; yb = vy + 80 + (H + M - vy - 80) * z
        c.move_to(xl, yb); c.line_to(xl, (yt + yb) / 2); c.curve_to(xl, yt, xr, yt, xr, (yt + yb) / 2); c.line_to(xr, yb)
        c.set_source_rgba(0.45, 0.42, 0.38, 0.9); c.set_line_width(26 * z + 3); c.stroke()
        if k % 2 == 0 and k < 8:   # fenêtre
            z2 = 1 / (1 + (k + 0.5) * 0.55)
            x = vx + (W + M - vx) * z2; ytop = vy - 220 + (-M - vy + 220) * z2 * 0.55; ybas = vy + (H - vy) * z2 * 0.15
            ww = 120 * z2
            c.move_to(x - 4, ybas); c.line_to(x - 4, ytop + ww); c.curve_to(x - 4, ytop, x - ww * 0.4, ytop - ww * 0.4, x - ww * 0.5, ytop - ww * 0.7)
            c.line_to(x - ww * 0.9, ytop + ww * 0.2); c.line_to(x - ww * 0.9, ybas + ww * 0.3); c.close_path()
            c.set_source_rgb(0.35, 0.45, 0.7); c.fill()
    # bougeoirs muraux (gauche)
    for k in (1, 3, 5):
        z = 1 / (1 + k * 0.55); x = vx + (-M - vx) * z * 0.97; y = vy + (H * 0.42 - vy) * z
        c.rectangle(x - 4 * z, y, 8 * z + 2, 60 * z); c.set_source_rgb(0.15, 0.12, 0.08); c.fill()
        c.rectangle(x - 6 * z, y - 30 * z, 12 * z + 2, 30 * z); c.set_source_rgb(0.9, 0.85, 0.7); c.fill()
    # porte de la chapelle au bout
    c.move_to(vx - 50, vy + 80); c.line_to(vx - 50, vy - 70); c.curve_to(vx - 50, vy - 140, vx + 50, vy - 140, vx + 50, vy - 70); c.line_to(vx + 50, vy + 80); c.close_path()
    c.set_source_rgb(0.12, 0.07, 0.04); c.fill()

def couloir():
    def post(img):
        img = _tex(img, 14, 0.22, 3)
        lum = 0.18 + _L(900, 600, 900, (0.45, 0.55, 0.9), 1.3) * 0.9
        for k in (1, 3, 5):
            z = 1 / (1 + k * 0.55); x = VP[0] + (-M - VP[0]) * z * 0.97; y = VP[1] + (H * 0.42 - VP[1]) * z
            lum = lum + _L(x, y - 40 * z, 420 * z + 60, (1, 0.65, 0.3), 1.6) * 1.1
        lum = lum + _L(VP[0], VP[1] - 30, 160, (1, 0.6, 0.3), 1.5) * 0.6   # lueur sous la porte de la chapelle
        img[..., :3] *= lum
        for k in (1, 3, 5):
            z = 1 / (1 + k * 0.55); x = VP[0] + (-M - VP[0]) * z * 0.97; y = VP[1] + (H * 0.42 - VP[1]) * z
            img[..., :3] += _L(x, y - 40 * z, 40 * z + 8, (1, 0.8, 0.5), 1.4) * 1.5
        img[..., :3] = bloom(img[..., :3], 0.6, 22, 0.7)
        return img
    return _couche(_couloir, "c-couloir", post)


# --------------------------------------------------------------------------- dortoir
def lit_fer(c, x, y, s, rnd, fille=False):
    """Lit en fer forgé vu de 3/4, (x, y) = pied avant gauche."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for (px, py) in ((0, 0), (380, 0), (60, -120), (440, -120)):
        c.rectangle(px - 6, py - 160, 12, 160); c.set_source_rgb(0.12, 0.12, 0.13); c.fill()
    c.move_to(60, -280); c.curve_to(150, -330, 350, -330, 440, -280); c.set_source_rgb(0.12, 0.12, 0.13); c.set_line_width(12); c.stroke()
    for k in range(6):
        c.move_to(90 + k * 60, -300); c.line_to(90 + k * 60, -130); c.set_line_width(5); c.stroke()
    poly(c, [(0, -90), (380, -90), (440, -200), (60, -200)])   # matelas + couverture
    c.set_source(grad_lin(c, 0, -200, 0, -90, [(0, (0.75, 0.72, 0.68)), (1, (0.45, 0.42, 0.4))])); c.fill()
    poly(c, [(0, -60), (380, -60), (380, -100), (0, -100)]); c.set_source_rgb(0.35, 0.33, 0.32); c.fill()
    if fille:   # quelqu'un dort : bosse sous la couverture, oreiller
        c.save(); c.translate(230, -170); c.scale(1.6, 0.45); c.arc(0, 0, 100, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgb(0.6, 0.57, 0.53); c.fill()
        c.save(); c.translate(400, -205); c.scale(1.2, 0.5); c.arc(0, 0, 45, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.85, 0.83, 0.8); c.fill()
    c.restore()

def _dortoir(c):
    c.set_source(grad_lin(c, 0, 0, 0, H, [(0, (0.18, 0.17, 0.16)), (1, (0.08, 0.075, 0.07))])); c.paint()
    pierres(c, -M, -M, W + M, 1150, 70, 4, 0.18)
    # parquet
    poly(c, [(-M, 1150), (W + M, 1150), (W + M, H + M), (-M, H + M)]); c.set_source(grad_lin(c, 0, 1150, 0, H, [(0, (0.2, 0.13, 0.08)), (1, (0.32, 0.2, 0.12))])); c.fill()
    for k in range(30):
        c.move_to(540 + (k - 15) * 20, 1150); c.line_to(540 + (k - 15) * 160, H + M); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()
    # grande fenêtre en ogive avec croisillons (lune)
    x0, x1, yb, yt = 380, 700, 1050, 250
    c.move_to(x0, yb); c.line_to(x0, yt + 160); c.curve_to(x0, yt, 540, yt - 60, 540, yt - 60); c.curve_to(540, yt - 60, x1, yt, x1, yt + 160); c.line_to(x1, yb); c.close_path()
    c.set_source(grad_lin(c, 0, yt, 0, yb, [(0, (0.4, 0.5, 0.8)), (1, (0.15, 0.2, 0.35))])); c.fill()
    c.arc(610, 420, 50, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.95, 0.9); c.fill()
    for k in range(1, 4):
        c.move_to(x0 + k * 80, yt); c.line_to(x0 + k * 80, yb)
    for k in range(1, 8):
        c.move_to(x0, yt + k * 100); c.line_to(x1, yt + k * 100)
    c.set_source_rgb(0.05, 0.05, 0.06); c.set_line_width(10); c.stroke()
    c.rectangle(x0 - 30, yb, x1 - x0 + 60, 30); c.set_source_rgb(0.3, 0.28, 0.25); c.fill()
    # crucifix au mur
    c.rectangle(866, 360, 16, 140); c.rectangle(830, 400, 88, 16); c.set_source_rgb(0.25, 0.15, 0.08); c.fill()
    # rangées de lits
    rnd = random.Random(5)
    for (x, y, s) in ((-120, 1310, 0.7), (760, 1310, 0.7), (-300, 1560, 1.0), (790, 1560, 1.0)):
        lit_fer(c, x, y, s, rnd, fille=True)

def dortoir():
    def post(img):
        img = _tex(img, 14, 0.18, 6)
        lum = 0.14 + _L(540, 700, 1100, (0.5, 0.6, 1.0), 1.2) * 1.0
        img[..., :3] *= lum
        # rai de lune au sol
        m = np.zeros((CH, CW), np.float32)
        pts = np.array([[380 + M, 1050 + M], [700 + M, 1050 + M], [980 + M, 1900 + M], [200 + M, 1900 + M]], np.int32)
        cv2.fillPoly(m, [pts], 1.0); m = cv2.GaussianBlur(m, (0, 0), 30)
        img[..., :3] += m[..., None] * couleur((0.3, 0.38, 0.6)) * 0.35
        img[..., :3] = bloom(img[..., :3], 0.6, 20, 0.6)
        return img
    return _couche(_dortoir, "c-dortoir", post)


# --------------------------------------------------------------------------- la porte de la chambre (vue depuis le lit)
PORTE = (300, 260, 780, 1560)     # x0, y0, x1, y1
SERRURE = (700, 960)

def _porte(c):
    c.set_source(grad_lin(c, 0, 0, W, 0, [(0, (0.3, 0.27, 0.24)), (1, (0.18, 0.16, 0.14))])); c.paint()
    pierres(c, -M, -M, W + M, H + M, 80, 9, 0.15)
    x0, y0, x1, y1 = PORTE
    c.rectangle(x0 - 40, y0 - 40, x1 - x0 + 80, y1 - y0 + 40); c.set_source_rgb(0.22, 0.14, 0.08); c.fill()   # chambranle
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(grad_lin(c, x0, 0, x1, 0, [(0, (0.4, 0.25, 0.14)), (0.5, (0.5, 0.32, 0.18)), (1, (0.35, 0.22, 0.12))])); c.fill()
    for k in range(5):   # planches
        c.move_to(x0 + k * (x1 - x0) / 5, y0); c.line_to(x0 + k * (x1 - x0) / 5, y1); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
    for y in (y0 + 180, y1 - 260):   # pentures en fer
        c.rectangle(x0, y - 20, x1 - x0 - 120, 40); c.set_source_rgb(0.1, 0.1, 0.1); c.fill()
        for k in range(5):
            c.arc(x0 + 40 + k * 80, y, 7, 0, 2 * math.pi); c.set_source_rgb(0.2, 0.2, 0.2); c.fill()
    sx, sy = SERRURE   # serrure ancienne + poignée
    c.rectangle(sx - 35, sy - 80, 70, 160); c.set_source_rgb(0.12, 0.11, 0.1); c.fill()
    c.arc(sx, sy - 25, 9, 0, 2 * math.pi); c.move_to(sx - 6, sy - 25); c.line_to(sx - 10, sy + 10); c.line_to(sx + 10, sy + 10); c.line_to(sx + 6, sy - 25)
    c.set_source_rgb(0, 0, 0); c.fill()
    # fente sous la porte (noire, la lueur est ajoutée en animation)
    c.rectangle(x0, y1 - 14, x1 - x0, 14); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
    # sol
    poly(c, [(-M, y1), (W + M, y1), (W + M, H + M), (-M, H + M)]); c.set_source(grad_lin(c, 0, y1, 0, H, [(0, (0.18, 0.12, 0.07)), (1, (0.3, 0.2, 0.12))])); c.fill()
    for k in range(22):
        c.move_to(540 + (k - 11) * 50, y1); c.line_to(540 + (k - 11) * 200, H + M); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()

def porte():
    def post(img):
        img = _tex(img, 9, 0.2, 11, (1, 5))
        lum = 0.12 + _L(980, 300, 1300, (0.45, 0.55, 0.9), 1.2) * 0.7 + _L(100, 1700, 900, (1, 0.6, 0.3), 1.5) * 0.5   # lune + bougie de chevet
        img[..., :3] *= lum
        return img
    return _couche(_porte, "c-porte", post)


# --------------------------------------------------------------------------- portrait ancien
def _portrait(c):
    c.set_source(grad_lin(c, 0, 0, 0, H, [(0, (0.25, 0.2, 0.16)), (1, (0.12, 0.1, 0.08))])); c.paint()
    for k in range(40):   # papier peint damassé
        for j in range(25):
            c.save(); c.translate(-40 + k * 60 + (j % 2) * 30, -40 + j * 90); c.scale(1, 1.6); c.arc(0, 0, 12, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0, 0, 0, 0.12); c.fill()
    x0, y0, x1, y1 = 200, 380, 880, 1300
    c.rectangle(x0 - 60, y0 - 60, x1 - x0 + 120, y1 - y0 + 120)
    c.set_source(grad_lin(c, x0 - 60, y0 - 60, x1 + 60, y1 + 60, [(0, (0.6, 0.45, 0.2)), (0.5, (0.35, 0.25, 0.1)), (1, (0.55, 0.4, 0.18))])); c.fill()
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(grad_rad(c, 540, 840, 50, 600, [(0, (0.72, 0.62, 0.48)), (1, (0.35, 0.28, 0.2))])); c.fill()
    # la religieuse (photo sépia) : voile noir, guimpe blanche, visage
    c.move_to(340, y1); c.curve_to(330, 900, 400, 560, 540, 560); c.curve_to(680, 560, 750, 900, 740, y1); c.close_path(); c.set_source_rgb(0.15, 0.12, 0.09); c.fill()
    c.move_to(445, 760); c.curve_to(445, 640, 635, 640, 635, 760); c.line_to(640, 940); c.curve_to(600, 990, 480, 990, 440, 940); c.close_path()
    c.set_source_rgb(0.85, 0.78, 0.65); c.fill()
    c.save(); c.translate(540, 790); c.scale(1, 1.25); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.68, 0.58, 0.45); c.fill()
    for sgn in (-1, 1):
        c.save(); c.translate(540 + sgn * 26, 775); c.scale(1.3, 1); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.12, 0.09, 0.07); c.fill()
    c.move_to(520, 850); c.curve_to(530, 856, 550, 856, 560, 850); c.set_source_rgb(0.3, 0.22, 0.17); c.set_line_width(3); c.stroke()
    c.rectangle(530, 1080, 20, 90); c.rectangle(505, 1105, 70, 18); c.set_source_rgb(0.75, 0.68, 0.5); c.fill()   # croix
    # plaque
    c.rectangle(380, 1400, 320, 90); c.set_source(grad_lin(c, 380, 0, 700, 0, [(0, (0.7, 0.55, 0.25)), (0.5, (0.9, 0.78, 0.45)), (1, (0.6, 0.45, 0.2))])); c.fill()
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    for txt, y, sz in (("Sœur Marie", 1440, 34), ("1897 – 1952", 1478, 28)):
        c.set_font_size(sz); e = c.text_extents(txt); c.move_to(540 - e.width / 2 - e.x_bearing, y); c.set_source_rgb(0.15, 0.1, 0.05); c.show_text(txt)

def portrait():
    def post(img):
        img = _tex(img, 6, 0.12, 21)
        img[..., :3] *= 0.15 + _L(540, 700, 1000, (1, 0.7, 0.4), 1.3) * 1.3
        return img
    return _couche(_portrait, "c-portrait", post)


# --------------------------------------------------------------------------- chapelle
AUTEL = (540, 1180)
ROSACE = (540, 420, 170)

def _chapelle(c):
    vx, vy = 540, 1080
    c.set_source_rgb(0.04, 0.035, 0.03); c.paint()
    # mur du chœur
    c.rectangle(130, -M, 820, vy + 140); c.set_source(grad_lin(c, 0, -M, 0, vy, [(0, (0.15, 0.14, 0.13)), (1, (0.3, 0.28, 0.25))])); c.fill()
    pierres(c, 130, -M, 950, vy + 140, 60, 14, 0.2)
    # piliers et arcs latéraux
    for sgn in (-1, 1):
        for k in range(4):
            z = 1 / (1 + k * 0.5); x = vx + sgn * (620 * z + 20); yt = vy - 1100 * z; yb = vy + 160 + 900 * z
            c.rectangle(x - 55 * z, yt, 110 * z, yb - yt); c.set_source(grad_lin(c, x - 55 * z, 0, x + 55 * z, 0, [(0, (0.18, 0.17, 0.15)), (1, (0.42, 0.4, 0.36))])); c.fill()
    # rosace (vitrail)
    rx, ry, rr = ROSACE
    c.arc(rx, ry, rr + 22, 0, 2 * math.pi); c.set_source_rgb(0.2, 0.19, 0.17); c.fill()
    cols = [(0.7, 0.1, 0.12), (0.1, 0.25, 0.7), (0.8, 0.6, 0.15), (0.15, 0.5, 0.3)]
    for k in range(12):
        a0 = k * math.pi / 6; a1 = a0 + math.pi / 6
        c.move_to(rx, ry); c.arc(rx, ry, rr, a0, a1); c.close_path(); c.set_source_rgb(*cols[k % 4]); c.fill_preserve()
        c.set_source_rgb(0.03, 0.03, 0.03); c.set_line_width(6); c.stroke()
    c.arc(rx, ry, rr * 0.35, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.75, 0.3); c.fill_preserve(); c.set_source_rgb(0.03, 0.03, 0.03); c.stroke()
    c.arc(rx, ry, rr * 0.7, 0, 2 * math.pi); c.set_line_width(6); c.stroke()
    # grand crucifix au-dessus de l'autel
    c.rectangle(rx - 14, 650, 28, 340); c.rectangle(rx - 110, 720, 220, 26); c.set_source_rgb(0.22, 0.13, 0.07); c.fill()
    # autel en pierre avec nappe
    ax, ay = AUTEL
    c.rectangle(ax - 260, ay - 170, 520, 170); c.set_source(grad_lin(c, ax - 260, 0, ax + 260, 0, [(0, (0.3, 0.29, 0.27)), (1, (0.5, 0.48, 0.44))])); c.fill()
    c.rectangle(ax - 290, ay - 190, 580, 30); c.set_source_rgb(0.85, 0.83, 0.78); c.fill()
    c.rectangle(ax - 200, ay - 160, 400, 120); c.set_source_rgb(0.75, 0.73, 0.68); c.fill()
    # cierges
    for k, dx in enumerate((-230, -170, 170, 230)):
        h = 120 + 30 * (k % 2)
        c.rectangle(ax + dx - 9, ay - 190 - h, 18, h); c.set_source_rgb(0.92, 0.88, 0.75); c.fill()
    # marches + sol dallé en perspective
    poly(c, [(-M, H + M), (ax - 360, ay + 40), (ax + 360, ay + 40), (W + M, H + M)])
    c.set_source(grad_lin(c, 0, ay, 0, H, [(0, (0.15, 0.14, 0.13)), (1, (0.32, 0.3, 0.28))])); c.fill()
    for k in range(3):
        c.rectangle(ax - 330 - k * 40, ay + k * 28, 660 + k * 80, 28); c.set_source_rgb(0.28 - k * 0.03, 0.27 - k * 0.03, 0.25 - k * 0.03); c.fill()
    # bancs de part et d'autre de l'allée
    for k in range(6):
        z = 1 / (1 + (5 - k) * 0.35)
        y = ay + 120 + (H + M - ay - 120) * (1 - z) * 1.3 + k * 30
        for sgn in (-1, 1):
            xa = ax + sgn * (90 + 300 * (1 - z) + k * 40); xb = xa + sgn * (500 + k * 120)
            poly(c, [(xa, y), (xb, y), (xb, y + 40 + 20 * k), (xa, y + 40 + 20 * k)]); c.set_source_rgb(0.2, 0.12, 0.07); c.fill()
            poly(c, [(xa, y - 90 - 20 * k), (xb, y - 90 - 20 * k), (xb, y - 60 - 15 * k), (xa, y - 60 - 15 * k)]); c.set_source_rgb(0.25, 0.15, 0.08); c.fill()

def chapelle():
    def post(img):
        img = _tex(img, 14, 0.2, 31)
        ax, ay = AUTEL
        lum = 0.12 + _L(ax, ay - 300, 900, (1, 0.65, 0.35), 1.3) * 1.3 + _L(ROSACE[0], ROSACE[1], 700, (0.5, 0.45, 0.8), 1.4) * 0.4
        img[..., :3] *= lum
        rx, ry, rr = ROSACE   # le vitrail rayonne
        img[..., :3] += _L(rx, ry, rr * 1.1, (0.35, 0.3, 0.5), 2.0) * 0.6
        for dx in (-230, -170, 170, 230):
            img[..., :3] += _L(ax + dx, ay - 330, 50, (1, 0.8, 0.45), 1.3) * 1.2
        img[..., :3] = bloom(img[..., :3], 0.6, 25, 0.7)
        return img
    return _couche(_chapelle, "c-chapelle", post)

def flammes_cierges(c, t, a=1.0):
    ax, ay = AUTEL
    for k, dx in enumerate((-230, -170, 170, 230)):
        h = 120 + 30 * (k % 2); x = ax + dx; y = ay - 190 - h
        fl = 1 + 0.15 * math.sin(t * 11 + k * 2)
        c.save(); c.translate(x + 2 * math.sin(t * 7 + k), y); c.scale(1, fl)
        c.move_to(0, 0); c.curve_to(-9, -10, -6, -26, 0, -38); c.curve_to(6, -26, 9, -10, 0, 0)
        c.set_source_rgba(1, 0.85, 0.5, a); c.fill(); c.restore()
        c.set_source(grad_rad(c, x, y - 15, 0, 90, [(0, (1, 0.7, 0.35, 0.3 * a)), (1, (1, 0.7, 0.35, 0))])); c.arc(x, y - 15, 90, 0, 2 * math.pi); c.fill()
