"""Décors réalistes : vide-grenier du village (matin ensoleillé ou dimanche gris), rivière en crue la nuit,
chambre des parents (babyphone). Arrière-plans flous (profondeur de champ) pour l'effet photo.
"""
import math, random
import cairo, cv2
import numpy as np
from reel import (W, H, M, CW, CH, nouvelle, vers_np, vers_surf, cache, fbm, radial, masque_poly, couleur,
                  eclairer, bloom, etalonner, grad_lin, grad_rad, poly, ombre_douce, plis)
import poupee as PP

DOLL_TABLE = (540, 1300)          # bas de la poupée assise sur la table
TABLE_Y = 1180                    # bord avant du plateau


# --------------------------------------------------------------------------- vide-grenier
def _village(c, gris=False):
    """Arrière-plan (sera flouté) : ciel, maisons de pierre, arbres, stands, passants."""
    rnd = random.Random(5)
    if gris:
        c.set_source(grad_lin(c, 0, -M, 0, 900, [(0, (0.55, 0.58, 0.62)), (1, (0.72, 0.74, 0.76))]))
    else:
        c.set_source(grad_lin(c, 0, -M, 0, 900, [(0, (0.42, 0.62, 0.9)), (0.7, (0.75, 0.85, 0.95)), (1, (0.95, 0.9, 0.82))]))
    c.paint()
    for _ in range(9):   # nuages
        x, y = rnd.uniform(-100, 1180), rnd.uniform(-50, 350)
        for k in range(6):
            c.arc(x + k * 45, y + 12 * math.sin(k * 2), rnd.uniform(40, 70), 0, 2 * math.pi)
        c.set_source_rgba(*((0.8, 0.8, 0.82) if gris else (1, 1, 1)), 0.6 if gris else 0.75); c.fill()
    # maisons de pierre
    x = -120
    while x < 1200:
        w = rnd.uniform(220, 330); h = rnd.uniform(380, 520); y0 = 860 - h
        pierre = rnd.choice([(0.82, 0.74, 0.62), (0.75, 0.7, 0.62), (0.86, 0.8, 0.7), (0.7, 0.62, 0.52)])
        c.rectangle(x, y0, w, h); c.set_source_rgb(*pierre); c.fill()
        poly(c, [(x - 20, y0), (x + w / 2, y0 - 140), (x + w + 20, y0)]); c.set_source_rgb(0.55, 0.3, 0.22); c.fill()
        for i in range(2):
            for j in range(2):
                fx, fy = x + 40 + i * (w - 120), y0 + 70 + j * 150
                c.rectangle(fx, fy, 50, 80); c.set_source_rgb(0.2, 0.22, 0.25); c.fill()
                c.rectangle(fx - 22, fy, 18, 80); c.rectangle(fx + 54, fy, 18, 80)
                c.set_source_rgb(*rnd.choice([(0.35, 0.5, 0.45), (0.55, 0.65, 0.75), (0.75, 0.6, 0.4)])); c.fill()
        x += w + rnd.uniform(-10, 30)
    for _ in range(5):   # platanes
        tx = rnd.uniform(-50, 1130)
        c.rectangle(tx - 14, 500, 28, 400); c.set_source_rgb(0.5, 0.45, 0.38); c.fill()
        for k in range(8):
            c.arc(tx + rnd.uniform(-130, 130), rnd.uniform(250, 520), rnd.uniform(70, 120), 0, 2 * math.pi)
        c.set_source_rgb(*((0.3, 0.38, 0.25) if gris else (0.35, 0.52, 0.25))); c.fill()
    # pavés
    c.rectangle(-M, 860, CW, 400); c.set_source(grad_lin(c, 0, 860, 0, 1260, [(0, (0.58, 0.56, 0.54)), (1, (0.45, 0.43, 0.42))])); c.fill()
    if not gris:
        # stands et parasols
        for i in range(6):
            sx = -60 + i * 220 + rnd.uniform(-30, 30); sy = 900 + rnd.uniform(-20, 40)
            c.rectangle(sx, sy, 180, 70); c.set_source_rgb(*rnd.choice([(0.9, 0.88, 0.8), (0.6, 0.3, 0.25), (0.3, 0.4, 0.55)])); c.fill()
            col = rnd.choice([(0.85, 0.2, 0.2), (0.2, 0.5, 0.35), (0.95, 0.75, 0.2), (0.25, 0.4, 0.75)])
            for k in range(8):
                a0 = math.pi + k * math.pi / 8
                c.move_to(sx + 90, sy - 170); c.arc(sx + 90, sy - 110, 150, a0, a0 + math.pi / 8); c.close_path()
                c.set_source_rgb(*(col if k % 2 else (0.97, 0.95, 0.9))); c.fill()
            c.rectangle(sx + 87, sy - 110, 6, 120); c.set_source_rgb(0.3, 0.3, 0.3); c.fill()
        # passants
        for _ in range(14):
            px = rnd.uniform(-40, 1120); py = rnd.uniform(930, 1010); s = rnd.uniform(0.9, 1.25)
            col = rnd.choice([(0.2, 0.3, 0.55), (0.75, 0.25, 0.2), (0.9, 0.85, 0.7), (0.3, 0.3, 0.3), (0.5, 0.6, 0.3), (0.8, 0.6, 0.2)])
            c.arc(px, py - 210 * s, 24 * s, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.68, 0.55); c.fill()
            c.rectangle(px - 34 * s, py - 185 * s, 68 * s, 120 * s); c.set_source_rgb(*col); c.fill()
            c.rectangle(px - 28 * s, py - 70 * s, 56 * s, 90 * s); c.set_source_rgb(0.2, 0.22, 0.3); c.fill()


def _vendeuse(c, gris=False):
    """La vieille vendeuse assise derrière la table (légèrement floue, visage hors-champ en partie)."""
    x, y = 820, 640
    c.move_to(x - 170, 1200); c.curve_to(x - 175, 950, x - 150, 820, x - 60, 790); c.line_to(x + 60, 790)
    c.curve_to(x + 150, 820, x + 175, 950, x + 170, 1200); c.close_path()
    gilet = (0.48, 0.36, 0.42) if not gris else (0.3, 0.3, 0.33)
    c.set_source(grad_lin(c, x - 170, 0, x + 170, 0, [(0, tuple(v * 0.6 for v in gilet)), (0.5, gilet), (1, tuple(v * 0.7 for v in gilet))])); c.fill()
    c.move_to(x - 40, 790); c.line_to(x, 900); c.line_to(x + 40, 790); c.set_source_rgb(0.9, 0.88, 0.82); c.fill()   # col de chemisier
    for k in range(5):
        c.arc(x, 920 + k * 55, 6, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.8, 0.7); c.fill()
    c.rectangle(x - 30, 720, 60, 80); c.set_source_rgb(0.82, 0.66, 0.58); c.fill()   # cou
    c.save(); c.translate(x, 650); c.scale(1, 1.18); c.arc(0, 0, 78, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, x - 20, 640, 10, 100, [(0, (0.92, 0.76, 0.66)), (1, (0.7, 0.52, 0.44))])); c.fill()
    for sgn in (-1, 1):
        c.arc(x + sgn * 28, 640, 7, 0, 2 * math.pi); c.set_source_rgb(0.15, 0.1, 0.08); c.fill()
        c.arc(x + sgn * 28, 640, 22, 0, 2 * math.pi); c.set_source_rgba(0.75, 0.7, 0.6, 0.8); c.set_line_width(3); c.stroke()  # lunettes
    c.move_to(x - 28, 712); c.curve_to(x - 10, 704, x + 10, 704, x + 28, 712); c.set_source_rgb(0.5, 0.3, 0.28); c.set_line_width(4); c.stroke()
    for k in range(40):   # cheveux gris en chignon
        a = math.pi + k * math.pi / 39
        c.move_to(x + 82 * math.cos(a), 640 + 70 * math.sin(a)); c.line_to(x + 88 * math.cos(a) * 0.6, 560 + 30 * math.sin(a))
        c.set_source_rgb(0.75, 0.74, 0.72); c.set_line_width(9); c.stroke()
    c.arc(x, 560, 40, 0, 2 * math.pi); c.set_source_rgb(0.7, 0.69, 0.67); c.fill()


def mains_vendeuse(c, recul=0.0, t=0.0):
    """Mains ridées posées sur la table, qui se retirent (recul 0..1)."""
    for sgn in (-1, 1):
        x = 820 + sgn * 90 + 40 * recul * sgn; y = 1150 - 160 * recul
        tremble = 2 * math.sin(t * 23 + sgn)
        c.save(); c.translate(x + tremble, y)
        c.move_to(-sgn * 40, -380); c.curve_to(-sgn * 40, -260, -sgn * 30, -160, -sgn * 20, -95)
        c.set_source_rgb(0.42, 0.3, 0.36); c.set_line_width(95); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(-sgn * 40, -380); c.curve_to(-sgn * 40, -260, -sgn * 30, -160, -sgn * 20, -95)
        c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(40); c.stroke()
        c.move_to(-sgn * 120, -120); c.curve_to(-sgn * 60, -60, -sgn * 40, -10, -20, 0)
        for k in range(4):
            fx = -20 + k * 14
            c.line_to(fx, 34 + 6 * (k == 1 or k == 2)); c.line_to(fx + 11, 34 + 6 * (k == 1 or k == 2))
        c.line_to(40, 0); c.curve_to(30, -40, -sgn * 20, -110, -sgn * 60, -150); c.close_path()
        c.set_source(grad_lin(c, -30, -100, 40, 30, [(0, (0.82, 0.64, 0.56)), (1, (0.92, 0.75, 0.66))])); c.fill()
        for k in range(5):
            c.move_to(-10 + k * 9, -30); c.curve_to(-6 + k * 9, -10, -12 + k * 9, 0, -8 + k * 9, 10)
            c.set_source_rgba(0.5, 0.3, 0.3, 0.25); c.set_line_width(1.5); c.stroke()
        c.restore()


def _table(c, gris=False):
    """Plateau et nappe à carreaux qui tombe devant, objets de brocante (nets)."""
    y0, y1 = 1020, TABLE_Y
    poly(c, [(60, y0), (1020, y0), (1110, y1), (-30, y1)])
    nappe = (0.95, 0.93, 0.88) if not gris else (0.75, 0.74, 0.72)
    c.set_source_rgb(*nappe); c.fill()
    c.save(); poly(c, [(60, y0), (1020, y0), (1110, y1), (-30, y1)]); c.clip()
    for k in range(-20, 21):
        x0 = 540 + k * 48
        poly(c, [(540 + (x0 - 540) * 0.9, y0), (540 + (x0 - 540) * 0.9 + 21, y0), (x0 + 27 * 1.05, y1), (x0 * 1.05 - 27, y1)])
        c.set_source_rgba(0.75, 0.15, 0.15, 0.45); c.fill()
    for j in range(5):
        y = y0 + (y1 - y0) * (j / 4.5) ** 1.1
        c.rectangle(-40, y, 1200, 10 + 4 * j); c.set_source_rgba(0.75, 0.15, 0.15, 0.45); c.fill()
    c.restore()
    # tombé avant avec plis
    c.move_to(-30, y1); c.line_to(1110, y1); c.line_to(1110, 1700)
    for k in range(14):
        x = 1110 - (k + 1) * 1140 / 14
        c.curve_to(x + 60, 1712, x + 20, 1712, x, 1700 + 6 * math.cos(k * 1.4))
    c.close_path()
    c.set_source(grad_lin(c, 0, y1, 0, 1700, [(0, tuple(v * 0.92 for v in nappe)), (1, tuple(v * 0.75 for v in nappe))])); c.fill_preserve()
    c.save(); c.clip()
    for k in range(25):
        c.rectangle(-30 + k * 48, y1, 24, 520); c.set_source_rgba(0.72, 0.13, 0.13, 0.5); c.fill()
    for j in range(11):
        c.rectangle(-40, y1 + j * 48, 1200, 24); c.set_source_rgba(0.72, 0.13, 0.13, 0.5); c.fill()
    plis(c, -30, y1, 1110, 1720, 22, 3, a=0.25, amp=8)
    c.restore()
    c.rectangle(-M, 1700, CW, 300); c.set_source(grad_lin(c, 0, 1700, 0, 2000, [(0, (0.3, 0.29, 0.28)), (1, (0.22, 0.21, 0.2))])); c.fill()
    # objets
    rnd = random.Random(12)
    # pile de vieux livres
    for k in range(4):
        w, h = 210 - k * 14, 40
        x, y = 60 + k * 6, 1120 - k * h
        ombre_douce(c, [(x, y + h), (x + w, y + h), (x + w + 30, y + h + 16), (x + 30, y + h + 16)], a=0.35) if k == 0 else None
        c.rectangle(x, y, w, h); c.set_source_rgb(*rnd.choice([(0.45, 0.2, 0.15), (0.25, 0.3, 0.4), (0.4, 0.35, 0.2), (0.3, 0.35, 0.25)])); c.fill()
        c.rectangle(x + 4, y + 6, w - 8, h - 12); c.set_source_rgba(0.95, 0.9, 0.8, 0.85); c.fill()
        for j in range(5):
            c.rectangle(x + 6, y + 8 + j * 5, w - 12, 1); c.set_source_rgba(0.6, 0.55, 0.45, 0.5); c.fill()
    # théière en porcelaine sur les livres
    tx, ty = 165, 905
    c.save(); c.translate(tx, ty); c.scale(1, 0.85); c.arc(0, 0, 80, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, tx - 30, ty - 30, 5, 100, [(0, (1, 1, 1)), (0.6, (0.88, 0.9, 0.95)), (1, (0.6, 0.62, 0.7))])); c.fill()
    c.move_to(tx + 70, ty); c.curve_to(tx + 120, ty - 10, tx + 130, ty - 50, tx + 160, ty - 70); c.set_line_width(18); c.stroke()
    c.arc(tx - 85, ty, 32, math.pi * 0.5, math.pi * 1.5); c.set_line_width(12); c.set_source_rgb(0.85, 0.87, 0.92); c.stroke()
    c.save(); c.translate(tx, ty - 66); c.scale(1, 0.4); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()
    c.arc(tx, ty - 80, 10, 0, 2 * math.pi); c.fill()
    for k in range(5):   # motif bleu
        c.arc(tx - 40 + k * 20, ty + 10, 7, 0, 2 * math.pi); c.set_source_rgba(0.2, 0.35, 0.7, 0.7); c.fill()
    # réveil ancien
    rx, ry = 330, 1080
    ombre_douce(c, [(rx - 50, ry + 50), (rx + 60, ry + 50), (rx + 80, ry + 66), (rx - 30, ry + 66)], a=0.4)
    c.arc(rx, ry, 52, 0, 2 * math.pi); c.set_source(grad_rad(c, rx - 15, ry - 15, 4, 60, [(0, (0.95, 0.8, 0.45)), (1, (0.55, 0.38, 0.15))])); c.fill()
    c.arc(rx, ry, 42, 0, 2 * math.pi); c.set_source_rgb(0.96, 0.94, 0.88); c.fill()
    for k in range(12):
        a = k * math.pi / 6
        c.move_to(rx + 34 * math.cos(a), ry + 34 * math.sin(a)); c.line_to(rx + 39 * math.cos(a), ry + 39 * math.sin(a))
        c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(2); c.stroke()
    c.move_to(rx, ry); c.line_to(rx + 18, ry - 20); c.move_to(rx, ry); c.line_to(rx - 4, ry - 30); c.set_line_width(3); c.stroke()
    for sgn in (-1, 1):
        c.arc(rx + sgn * 34, ry - 52, 18, math.pi, 2 * math.pi); c.set_source_rgb(0.75, 0.55, 0.2); c.fill()
    # cadre photo posé à droite
    fx, fy = 860, 960
    ombre_douce(c, [(fx - 80, fy + 140), (fx + 90, fy + 140), (fx + 140, fy + 170), (fx - 40, fy + 170)], a=0.45)
    poly(c, [(fx - 90, fy - 90), (fx + 80, fy - 100), (fx + 95, fy + 140), (fx - 80, fy + 145)]); c.set_source_rgb(0.55, 0.38, 0.2); c.fill()
    poly(c, [(fx - 66, fy - 66), (fx + 58, fy - 74), (fx + 70, fy + 118), (fx - 58, fy + 122)])
    c.set_source(grad_lin(c, 0, fy - 70, 0, fy + 120, [(0, (0.75, 0.68, 0.55)), (1, (0.5, 0.42, 0.32))])); c.fill()
    c.arc(fx, fy, 26, 0, 2 * math.pi); c.set_source_rgba(0.35, 0.28, 0.2, 0.8); c.fill()                    # vieille photo sépia
    c.move_to(fx - 46, fy + 110); c.curve_to(fx - 40, fy + 30, fx + 40, fy + 30, fx + 50, fy + 108); c.fill()
    # bac de vinyles
    vx, vy = 950, 1110
    c.rectangle(vx - 80, vy - 60, 170, 110); c.set_source_rgb(0.45, 0.33, 0.2); c.fill()
    for k in range(6):
        c.rectangle(vx - 74 + k * 3, vy - 150 + k * 12, 158, 100); c.set_source_rgb(*rnd.choice([(0.85, 0.3, 0.2), (0.2, 0.3, 0.5), (0.9, 0.85, 0.7), (0.15, 0.15, 0.15)])); c.fill()
    # étiquette prix « 2 € » en carton, posée contre la poupée
    px, py = 690, 1240
    c.save(); c.translate(px, py); c.rotate(0.12)
    c.rectangle(-46, -64, 92, 64); c.set_source_rgb(0.78, 0.66, 0.48); c.fill()
    c.select_font_face("Anton"); c.set_font_size(44); e = c.text_extents("2 €")
    c.move_to(-e.width / 2 - e.x_bearing, -14); c.set_source_rgb(0.1, 0.08, 0.08); c.show_text("2 €")
    c.restore()


def brocante(gris=False, poupee=True):
    def fabriquer():
        s, c = nouvelle(); c.translate(M, M); _village(c, gris)
        fond = vers_np(s)[..., :3]
        fond = cv2.GaussianBlur(fond, (0, 0), 16)                # profondeur de champ
        if not gris:
            fond = bloom(fond, 0.8, 40, 0.5)
        s2, c2 = nouvelle(); c2.translate(M, M); _vendeuse(c2, gris)
        v = cv2.GaussianBlur(vers_np(s2), (0, 0), 5)
        img = fond * (1 - v[..., 3:]) + v[..., :3]
        s3, c3 = nouvelle(); c3.translate(M, M); _table(c3, gris)
        if poupee: PP.poupee_assise(c3, *DOLL_TABLE, 1.2, trempee=1.0 if gris else 0.0)
        tb = vers_np(s3)
        n = fbm(CH, CW, 30, 4, 3)
        tb[..., :3] *= (1 + 0.06 * n[..., None])
        img = img * (1 - tb[..., 3:]) + tb[..., :3]
        # lumière du jour : soleil rasant de gauche, ou ciel couvert plat
        hh, ww = img.shape[:2]
        if not gris:
            xx = np.linspace(0, 1, ww, dtype=np.float32)[None, :, None]
            L = couleur((1.12, 1.02, 0.9)) * (1.05 - 0.25 * xx) + radial(hh, ww, 200, 600, 1300, 1.5)[..., None] * couleur((0.25, 0.18, 0.08))
            img = eclairer(img, L)
            img = etalonner(img, ombres=(0.03, 0.04, 0.07), hautes=(1.0, 0.95, 0.85), contraste=1.06, sat=1.08)
        else:
            img = eclairer(img, np.float32(0.78))
            img = etalonner(img, ombres=(0.02, 0.04, 0.06), hautes=(0.9, 0.95, 1.0), contraste=1.08, sat=0.6)
        return img
    return fabriquer()

def surf_brocante(gris=False, poupee=True):
    return cache(f"brocante-{gris}-{poupee}", lambda: vers_surf(brocante(gris, poupee)))


# --------------------------------------------------------------------------- rivière en crue, nuit d'orage
MAISON_FEN = [(250, 690, 56, 70), (350, 690, 56, 70), (300, 810, 56, 70)]   # fenêtres éclairées (écran)
EAU_Y = 1060

def _riviere(c):
    rnd = random.Random(9)
    c.set_source(grad_lin(c, 0, -M, 0, EAU_Y, [(0, (0.04, 0.05, 0.08)), (0.6, (0.09, 0.11, 0.16)), (1, (0.14, 0.16, 0.2))])); c.paint()
    for _ in range(26):   # nuages lourds
        x, y = rnd.uniform(-150, 1230), rnd.uniform(-80, 600)
        c.save(); c.translate(x, y); c.scale(1, 0.45); c.arc(0, 0, rnd.uniform(120, 260), 0, 2 * math.pi); c.restore()
        g = rnd.uniform(0.08, 0.2); c.set_source_rgba(g, g + 0.01, g + 0.04, 0.5); c.fill()
    c.set_source(grad_rad(c, 860, 220, 10, 420, [(0, (0.55, 0.6, 0.7, 0.5)), (1, (0.55, 0.6, 0.7, 0))])); c.paint()  # lune voilée
    # rive opposée : arbres et la maison
    c.move_to(-M, EAU_Y)
    for i in range(40):
        x = -M + i * 34; c.line_to(x, 820 - 160 * abs(math.sin(i * 0.9)) - rnd.uniform(0, 90))
    c.line_to(CW, EAU_Y); c.close_path(); c.set_source_rgb(0.03, 0.04, 0.05); c.fill()
    # maison (silhouette) avec toit et cheminée
    poly(c, [(170, 960), (170, 660), (320, 540), (470, 660), (470, 960)]); c.set_source_rgb(0.06, 0.065, 0.075); c.fill()
    c.rectangle(400, 560, 30, 70); c.fill()
    for (x, y, w, h) in MAISON_FEN:
        c.rectangle(x, y, w, h); c.set_source_rgb(0.02, 0.02, 0.02); c.fill()
    # barrière du jardin et roseaux sur la berge
    for k in range(20):
        x = 120 + k * 26
        c.rectangle(x, 930 + 6 * math.sin(k), 8, 90); c.set_source_rgb(0.08, 0.08, 0.08); c.fill()
    c.rectangle(110, 960, 540, 6); c.fill()
    c.set_source_rgb(0.04, 0.05, 0.04); c.set_line_width(4)
    for k in range(120):
        x = rnd.uniform(-60, 1140); y = EAU_Y + rnd.uniform(-10, 20)
        c.move_to(x, y); c.curve_to(x + 4, y - 60, x + rnd.uniform(-20, 20), y - 110, x + rnd.uniform(-30, 30), y - rnd.uniform(110, 190)); c.stroke()
    # eau
    c.rectangle(-M, EAU_Y, CW, CH); c.set_source(grad_lin(c, 0, EAU_Y, 0, H + M, [(0, (0.1, 0.12, 0.15)), (1, (0.03, 0.035, 0.05))])); c.fill()


def riviere():
    def fabriquer():
        s, c = nouvelle(); c.translate(M, M); _riviere(c)
        img = vers_np(s)[..., :3]
        n = fbm(CH, CW, 50, 4, 8)
        img = img * (1 + 0.15 * n[..., None])
        for (x, y, w, h) in MAISON_FEN:   # fenêtres chaudes (émissif) + halo
            img[int(y + M):int(y + h + M), int(x + M):int(x + w + M)] = couleur((1.0, 0.7, 0.35))
            img += radial(CH, CW, x + w / 2 + M, y + h / 2 + M, 160, 2.0)[..., None] * couleur((1, 0.6, 0.3)) * 0.35
            cv2.line(img, (int(x + w / 2 + M), int(y + M)), (int(x + w / 2 + M), int(y + h + M)), (0.1, 0.15, 0.2), 4)
        img = bloom(img, 0.55, 22, 0.8)
        return etalonner(img, ombres=(0.0, 0.02, 0.05), hautes=(0.95, 0.97, 1.0), contraste=1.1, sat=0.85)
    return cache("riviere", lambda: vers_surf(fabriquer()))


def eau_anim(c, t, crue=1.0, eclair=0.0):
    """Reflets ondulants des fenêtres et de la lune + cercles de pluie sur l'eau (par image)."""
    for (x, y, w, h) in MAISON_FEN:
        for j in range(40):
            yy = EAU_Y + 20 + j * 16
            if yy > H: break
            dx = 14 * math.sin(yy * 0.045 + t * 3.1 + x) + 6 * math.sin(yy * 0.11 - t * 4.7)
            ww = w * (1 + 0.5 * math.sin(yy * 0.07 + t * 2))
            for q in range(3):
                c.rectangle(x + w / 2 - ww / 2 + dx + q * 3 * math.sin(yy + t), yy + q * 5, ww * (1 - 0.25 * q), 3)
                c.set_source_rgba(1, 0.68, 0.35, (0.32 - 0.08 * q) * (1 - j / 40)); c.fill()
    for j in range(30):   # reflet de la lune voilée
        yy = EAU_Y + 30 + j * 22
        dx = 30 * math.sin(yy * 0.03 + t * 2.3)
        c.rectangle(860 - 60 + dx, yy, 120 * (1 - j / 40), 5); c.set_source_rgba(0.6, 0.68, 0.8, 0.18 * (1 - j / 30)); c.fill()
    rnd = random.Random(int(t * 30) // 3)
    for k in range(40):   # impacts de pluie
        rr = random.Random(k * 7 + int(t * 10))
        x = rr.uniform(0, W); y = rr.uniform(EAU_Y + 10, H)
        p = (t * 2.5 + k * 0.137) % 1
        persp = 0.3 + 0.9 * (y - EAU_Y) / (H - EAU_Y)
        c.save(); c.translate(x, y); c.scale(1, 0.25); c.arc(0, 0, 50 * p * persp, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.7, 0.78, 0.9, 0.25 * (1 - p)); c.set_line_width(2); c.stroke()
    if eclair > 0:
        c.set_source_rgba(0.75, 0.8, 1, 0.5 * eclair); c.paint()


# --------------------------------------------------------------------------- chambre des parents (babyphone)
def chambre_parents():
    def fabriquer():
        s, c = nouvelle(); c.translate(M, M)
        c.set_source_rgb(0.03, 0.035, 0.05); c.paint()
        # table de nuit, réveil, lampe éteinte, oreiller — très flou
        c.rectangle(-M, 1250, CW, 900); c.set_source_rgb(0.12, 0.09, 0.07); c.fill()
        c.rectangle(700, 900, 260, 200); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()          # réveil
        c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(96)
        c.move_to(712, 1040); c.set_source_rgb(1, 0.12, 0.08); c.show_text("02:00")
        c.move_to(120, 1150); c.curve_to(120, 700, 260, 600, 300, 600); c.curve_to(340, 600, 480, 700, 480, 1150); c.close_path()
        c.set_source_rgb(0.22, 0.2, 0.18); c.fill()                                             # abat-jour
        c.rectangle(-M, 1500, 700, 600); c.set_source_rgb(0.25, 0.27, 0.32); c.fill()          # draps
        img = vers_np(s)[..., :3]
        img = cv2.GaussianBlur(img, (0, 0), 22)
        img += radial(CH, CW, 830 + M, 980 + M, 380, 2)[..., None] * couleur((0.6, 0.06, 0.04)) * 0.5
        return img
    return cache("parents", lambda: vers_surf(fabriquer()))


def babyphone(c, cx, cy, s, ecran, t=0.0, heure="02:00", lumi=1.0):
    """Babyphone vidéo blanc tenu en main. ecran : surface cairo (4:3) déjà en vision nocturne."""
    c.save(); c.translate(cx, cy); c.scale(s, s)
    # main qui tient l'appareil (bas)
    c.move_to(-260, 700); c.curve_to(-280, 520, -300, 380, -250, 300); c.curve_to(-180, 280, -120, 330, -110, 420)
    c.line_to(260, 430); c.curve_to(300, 520, 280, 620, 300, 700); c.close_path()
    c.set_source(grad_lin(c, -300, 0, 300, 0, [(0, (0.35, 0.25, 0.22)), (0.5, (0.55, 0.42, 0.36)), (1, (0.3, 0.22, 0.2))])); c.fill()
    # coque
    def coque():
        r = 60; x0, y0, x1, y1 = -340, -330, 340, 420
        c.new_path(); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.arc(x1 - r, y0 + r, r, 1.5 * math.pi, 0)
        c.arc(x1 - r, y1 - r, r, 0, 0.5 * math.pi); c.arc(x0 + r, y1 - r, r, 0.5 * math.pi, math.pi); c.close_path()
    c.rectangle(230, -470, 40, 160); c.set_source_rgb(0.75, 0.76, 0.78); c.fill()               # antenne
    coque(); c.set_source(grad_lin(c, -340, -330, 340, 420, [(0, (0.95, 0.95, 0.96)), (1, (0.68, 0.7, 0.74))])); c.fill()
    coque(); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(4); c.stroke()
    # écran
    ex, ey, ew, eh = -300, -290, 600, 450
    c.rectangle(ex - 10, ey - 10, ew + 20, eh + 20); c.set_source_rgb(0.05, 0.05, 0.06); c.fill()
    c.save(); c.rectangle(ex, ey, ew, eh); c.clip()
    c.translate(ex, ey); c.scale(ew / ecran.get_width(), eh / ecran.get_height()); c.set_source_surface(ecran, 0, 0); c.paint_with_alpha(lumi)
    c.restore()
    # incrustations de l'écran
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    c.move_to(ex + 18, ey + 38); c.set_source_rgba(1, 1, 1, 0.85 * lumi); c.show_text("CAM 1")
    c.move_to(ex + ew - 110, ey + 38); c.show_text(heure)
    if int(t * 2) % 2 == 0:
        c.arc(ex + 30, ey + eh - 30, 9, 0, 2 * math.pi); c.set_source_rgba(1, 0.1, 0.1, 0.9 * lumi); c.fill()
    c.move_to(ex + 48, ey + eh - 20); c.set_source_rgba(1, 1, 1, 0.85 * lumi); c.show_text("REC")
    for k in range(4):
        c.rectangle(ex + ew - 120 + k * 22, ey + eh - 24 - k * 8, 14, 12 + k * 8); c.set_source_rgba(1, 1, 1, 0.85 * lumi); c.fill()
    # reflet sur la vitre
    c.move_to(ex, ey); c.line_to(ex + 220, ey); c.line_to(ex + 60, ey + eh); c.line_to(ex, ey + eh); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.05); c.fill()
    # haut-parleur, boutons, voyants de son
    for k in range(5):
        c.rectangle(-120 + k * 50, 200, 30, 8); c.set_source_rgb(0.4, 0.42, 0.45); c.fill()
    niveau = 0.5 + 0.5 * math.sin(t * 17) * math.sin(t * 5.3)
    for k in range(5):
        on = k < int(5 * niveau)
        c.arc(-100 + k * 50, 280, 10, 0, 2 * math.pi); c.set_source_rgb(*((0.2, 1, 0.3) if on else (0.25, 0.3, 0.25))); c.fill()
    for k, x in enumerate((-200, 0, 200)):
        c.arc(x, 360, 26, 0, 2 * math.pi); c.set_source(grad_rad(c, x - 6, 354, 2, 28, [(0, (0.95, 0.95, 0.96)), (1, (0.7, 0.72, 0.76))])); c.fill()
    # pouce
    c.move_to(-340, 330); c.curve_to(-300, 260, -220, 250, -190, 300); c.curve_to(-200, 360, -280, 380, -340, 400); c.close_path()
    c.set_source(grad_lin(c, -340, 0, -190, 0, [(0, (0.4, 0.3, 0.26)), (1, (0.6, 0.46, 0.4))])); c.fill()
    c.restore()
