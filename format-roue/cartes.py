"""Cartes « légendes » : cadre gothique à pointes, bordure dorée, losange numéroté, étoiles,
plaque de nom à empattements, décor coloré derrière chaque personnage.

carte(c, perso, idx, roue_col, t) dessine une carte de CARD_W x CARD_H à l'origine.
"""
import math, random
import cairo
from personnages import (OUT, ell, shade, fill_outline, glow, glow_eye, body, lit, mix,
                         mimic, pantin, sans_visage, hurleur, skinwalker, croquemitaine)
from fx import carte_fx, splat, coulure, veines, BLOOD
from typo import texte_simple, nom_carte, GOTH, METAL

CARD_W, CARD_H = 250, 400
SERIF = "Cinzel"


# ================================================================= DÉCORS
def grad(c, top, bot, h=320):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()

def lune(c, x, y, r, col=(0.95, 0.95, 0.85)):
    glow(c, x, y, r * 3, col, 0.35)
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12)
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.15), (0.1, -0.4, 0.1)):
        c.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); c.fill()

def arbre_mort(c, x, y, h, col, seed):
    rnd = random.Random(seed)
    def br(x, y, ang, L, w, d):
        if d == 0: return
        nx, ny = x + math.cos(ang) * L, y + math.sin(ang) * L
        c.move_to(x, y); c.line_to(nx, ny); c.set_line_width(w); c.stroke()
        for s in (-1, 1):
            br(nx, ny, ang + s * rnd.uniform(0.3, 0.7), L * rnd.uniform(0.55, 0.75), w * 0.65, d - 1)
    c.set_source_rgb(*col); c.set_line_cap(cairo.LINE_CAP_ROUND)
    br(x, y, -math.pi / 2, h * 0.4, h * 0.07, 5)

def herbes(c, y, col, seed, n=40, h=30, t=0.0):
    rnd = random.Random(seed); c.set_source_rgb(*col)
    for i in range(n):
        x = i * 300 / n + rnd.uniform(-4, 4); hh = h * rnd.uniform(0.5, 1.3)
        sw = 4 * math.sin(t * 1.5 + i)
        c.move_to(x - 3, y + 5); c.curve_to(x, y - hh * 0.5, x + sw, y - hh * 0.8, x + sw * 1.5, y - hh)
        c.line_to(x + 3, y + 5); c.fill()

def chauves_souris(c, t, col=(0.05, 0.03, 0.02), seed=0):
    rnd = random.Random(seed); c.set_source_rgb(*col)
    for i in range(4):
        x = (rnd.uniform(0, 300) + t * rnd.uniform(15, 35)) % 320 - 10
        y = rnd.uniform(30, 120) + 8 * math.sin(t * 3 + i)
        f = 6 * math.sin(t * 14 + i)
        c.move_to(x, y); c.curve_to(x - 8, y - 6 - f, x - 14, y - f, x - 18, y + 2)
        c.curve_to(x - 12, y, x - 6, y + 3, x, y + 4)
        c.curve_to(x + 6, y + 3, x + 12, y, x + 18, y + 2); c.curve_to(x + 14, y - f, x + 8, y - 6 - f, x, y)
        c.fill()

def bougie(c, x, y, h, t, ph=0):
    c.set_source_rgb(0.92, 0.88, 0.78); c.rectangle(x - 6, y - h, 12, h); c.fill()
    c.set_source_rgba(0.5, 0.0, 0.02, 0.9); c.rectangle(x - 6, y - h, 12, 6); c.fill()
    fl = 1 + 0.15 * math.sin(t * 17 + ph)
    glow(c, x, y - h - 10, 40 * fl, (1, 0.7, 0.3), 0.5)
    c.save(); c.translate(x, y - h - 9); c.scale(1, fl)
    c.move_to(0, -12); c.curve_to(6, -4, 5, 5, 0, 6); c.curve_to(-5, 5, -6, -4, 0, -12)
    c.set_source_rgb(1, 0.85, 0.4); c.fill(); c.restore()

def scene_nuit_lune(c, t):            # La Llorona
    grad(c, (0.25, 0.3, 0.4), (0.06, 0.07, 0.1))
    lune(c, 70, 70, 26)
    for i in range(7):
        arbre_mort(c, 20 + i * 45, 320, 60 + (i * 37) % 40, (0.05, 0.06, 0.08), i)
    c.set_source_rgba(0.6, 0.7, 0.85, 0.15); c.rectangle(0, 250, 300, 70); c.fill()
    herbes(c, 320, (0.03, 0.04, 0.05), 3, 30, 50, t)

def scene_rails(c, t):                # Teke Teke
    grad(c, (0.35, 0.38, 0.45), (0.1, 0.1, 0.13))
    c.set_source_rgb(0.06, 0.06, 0.08)
    c.rectangle(250, 40, 6, 200); c.fill(); c.rectangle(236, 30, 34, 50); c.fill()
    on = int(t * 3) % 2
    glow_eye(c, 253, 45, 7, (1, 0.1, 0.1) if on else (0.3, 0.02, 0.02), t)
    glow_eye(c, 253, 66, 7, (0.3, 0.02, 0.02) if on else (1, 0.1, 0.1), t)
    c.set_source_rgb(0.12, 0.12, 0.14)
    for i in range(6):
        y = 250 + i * 14; c.rectangle(0, y, 300, 6); c.fill()
    c.set_source_rgb(0.5, 0.5, 0.55); c.set_line_width(5)
    c.move_to(0, 262); c.line_to(300, 262); c.stroke(); c.move_to(0, 300); c.line_to(300, 300); c.stroke()

def scene_pierre(c, t):               # Golem
    grad(c, (0.15, 0.45, 0.45), (0.04, 0.15, 0.17))
    c.set_source_rgba(0.6, 1, 1, 0.12); c.set_line_width(2)
    for i in range(8):
        y = i * 42; c.move_to(0, y); c.line_to(300, y); c.stroke()
        for j in range(5):
            x = j * 70 + (35 if i % 2 else 0); c.move_to(x, y); c.line_to(x, y + 42); c.stroke()
    c.set_source_rgba(0.5, 1, 1, 0.35); c.set_line_width(2)  # toile / sceau
    for k in range(8):
        a = k * math.pi / 4; c.move_to(235, 80); c.line_to(235 + 55 * math.cos(a), 80 + 55 * math.sin(a)); c.stroke()
    for r in (18, 34, 50):
        c.arc(235, 80, r, 0, 2 * math.pi); c.stroke()

def scene_foret_brune(c, t):          # Bigfoot
    grad(c, (0.45, 0.3, 0.15), (0.12, 0.07, 0.03))
    for i in range(6):
        c.set_source_rgba(0.08, 0.05, 0.02, 0.6 + 0.07 * i)
        x = i * 55 + 10; c.rectangle(x, 0, 18 + i * 3, 320); c.fill()
    herbes(c, 320, (0.06, 0.04, 0.02), 9, 30, 40, t)

def scene_pont(c, t):                 # Mothman
    grad(c, (0.22, 0.12, 0.32), (0.04, 0.02, 0.08))
    lune(c, 230, 60, 22, (1, 0.85, 0.85))
    c.set_source_rgb(0.03, 0.02, 0.05); c.set_line_width(6)
    c.move_to(0, 200); c.curve_to(100, 150, 200, 150, 300, 200); c.stroke()
    for i in range(9):
        x = i * 36; y = 200 - 50 * math.sin(math.pi * x / 300) + 20
        c.move_to(x, y - 20); c.line_to(x, 240); c.set_line_width(3); c.stroke()
    c.rectangle(0, 238, 300, 12); c.fill()

def scene_neige(c, t):                # Wendigo
    grad(c, (0.55, 0.62, 0.72), (0.15, 0.18, 0.25))
    for i in range(6):
        arbre_mort(c, 15 + i * 55, 320, 70, (0.08, 0.1, 0.13), 20 + i)
    rnd = random.Random(4); c.set_source_rgba(1, 1, 1, 0.8)
    for _ in range(50):
        x = rnd.uniform(0, 300); y = (rnd.uniform(0, 320) + t * rnd.uniform(20, 50)) % 320
        c.arc(x + 5 * math.sin(t + x), y, rnd.uniform(1, 2.5), 0, 2 * math.pi); c.fill()

def scene_rue(c, t):                  # Kuchisake-onna
    grad(c, (0.35, 0.12, 0.2), (0.06, 0.02, 0.05))
    c.set_source_rgb(0.05, 0.02, 0.04); c.rectangle(240, 20, 8, 300); c.fill()
    c.move_to(244, 30); c.line_to(200, 30); c.set_line_width(6); c.stroke()
    fl = 0.4 if math.sin(t * 9) > 0.92 else 1
    glow(c, 205, 40, 90 * fl, (1, 0.75, 0.6), 0.6 * fl)
    c.set_source_rgba(1, 0.8, 0.6, 0.12 * fl)
    c.move_to(195, 40); c.line_to(120, 320); c.line_to(290, 320); c.close_path(); c.fill()

def scene_chambre(c, t):              # L'Homme au chapeau
    grad(c, (0.12, 0.18, 0.35), (0.02, 0.03, 0.08))
    c.set_source_rgba(0.6, 0.75, 1, 0.25)
    c.rectangle(25, 40, 70, 100); c.fill()
    c.set_source_rgb(0.02, 0.03, 0.08); c.rectangle(57, 40, 6, 100); c.fill(); c.rectangle(25, 87, 70, 6); c.fill()
    c.set_source_rgba(0.6, 0.75, 1, 0.08); c.move_to(25, 140); c.line_to(95, 140); c.line_to(200, 320); c.line_to(0, 320); c.fill()

def scene_foret_verte(c, t):          # Baba Yaga
    grad(c, (0.15, 0.4, 0.2), (0.02, 0.1, 0.04))
    lune(c, 45, 55, 18, (0.9, 1, 0.85))
    # isba sur pattes de poulet
    c.set_source_rgb(0.03, 0.06, 0.03)
    c.move_to(215, 60); c.line_to(265, 95); c.line_to(165, 95); c.close_path(); c.fill()
    c.rectangle(175, 95, 80, 55); c.fill()
    c.set_line_width(5); c.move_to(200, 150); c.line_to(193, 185); c.line_to(183, 192); c.move_to(230, 150)
    c.line_to(240, 185); c.line_to(250, 192); c.stroke()
    glow(c, 215, 118, 25, (1, 0.85, 0.3), 0.8 + 0.2 * math.sin(t * 5))
    c.set_source_rgb(1, 0.85, 0.35); c.rectangle(205, 110, 20, 16); c.fill()
    for i in range(5):
        arbre_mort(c, 10 + i * 30, 320, 60, (0.02, 0.06, 0.03), 40 + i)

def scene_citrouille(c, t):           # Cavalier sans tête
    grad(c, (0.85, 0.45, 0.1), (0.3, 0.08, 0.02))
    lune(c, 150, 80, 40, (1, 0.85, 0.5))
    arbre_mort(c, 255, 320, 150, (0.08, 0.03, 0.01), 7)
    chauves_souris(c, t, seed=2)
    c.set_source_rgb(0.08, 0.03, 0.01)
    c.move_to(0, 290); c.curve_to(100, 270, 200, 280, 300, 265); c.line_to(300, 320); c.line_to(0, 320); c.fill()

def scene_miroir(c, t):               # Bloody Mary
    grad(c, (0.55, 0.05, 0.08), (0.15, 0.0, 0.02))
    for x, h, ph in ((35, 50, 0), (55, 35, 1), (250, 55, 2), (270, 38, 3)):
        bougie(c, x, 315, h, t, ph)

def scene_desert(c, t):               # Chupacabra
    grad(c, (0.25, 0.4, 0.25), (0.05, 0.1, 0.06))
    lune(c, 50, 50, 22, (0.85, 1, 0.8))
    c.set_source_rgb(0.04, 0.08, 0.04)
    for x, h in ((230, 120), (275, 80)):  # cactus
        c.rectangle(x, 320 - h, 16, h); c.fill()
        c.rectangle(x - 18, 320 - h * 0.7, 18, 8); c.fill(); c.rectangle(x - 18, 320 - h * 0.9, 8, h * 0.25); c.fill()

def scene_maison(c, t):               # Mimic
    grad(c, (0.4, 0.1, 0.1), (0.08, 0.02, 0.03))
    c.set_source_rgba(0, 0, 0, 0.35)
    for i in range(10):
        c.rectangle(i * 32, 0, 3, 320); c.fill()  # papier peint rayé
    c.set_source_rgba(1, 0.9, 0.7, 0.18); c.rectangle(200, 40, 70, 120); c.fill()

def scene_grenier(c, t):              # Pantin
    grad(c, (0.35, 0.25, 0.4), (0.06, 0.04, 0.08))
    c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(10)
    c.move_to(0, 60); c.line_to(150, 0); c.line_to(300, 60); c.stroke()
    c.set_source_rgba(1, 0.95, 0.8, 0.12)
    c.move_to(140, 0); c.line_to(170, 0); c.line_to(260, 320); c.line_to(60, 320); c.fill()

def scene_brume(c, t):                # Sans-visage
    grad(c, (0.45, 0.47, 0.5), (0.1, 0.1, 0.12))
    for i in range(8):
        c.set_source_rgba(0.05, 0.05, 0.06, 0.35 + 0.08 * (i % 3))
        c.rectangle(i * 40 + 5 * math.sin(i), 0, 12 + (i % 3) * 6, 320); c.fill()

def scene_couloir(c, t):              # Hurleur
    grad(c, (0.3, 0.32, 0.3), (0.04, 0.05, 0.04))
    c.set_source_rgba(0, 0, 0, 0.6)
    c.move_to(0, 0); c.line_to(110, 120); c.line_to(110, 220); c.line_to(0, 320); c.fill()
    c.move_to(300, 0); c.line_to(190, 120); c.line_to(190, 220); c.line_to(300, 320); c.fill()
    fl = 0.3 if (t * 3) % 4 < 0.2 else 1
    glow(c, 150, 30, 70, (0.85, 1, 0.85), 0.5 * fl)


# ============================================================ PERSONNAGES
def cheveux_longs(c, cx, top, w, bot, t, col=(0.02, 0.02, 0.03)):
    sway = 4 * math.sin(t * 1.3)
    c.move_to(cx - w, bot); c.curve_to(cx - w - 15, top + 120, cx - w * 0.9, top, cx, top)
    c.curve_to(cx + w * 0.9, top, cx + w + 15, top + 120, cx + w + sway, bot); c.close_path()
    c.set_source_rgb(*col); c.fill()

def main_griffue(c, x, y, s, ang, col, t=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, cc in ((14, OUT), (8, col)):
        c.set_source_rgb(*cc); c.set_line_width(lw)
        for i in range(4):
            a = -0.5 + i * 0.33; wig = 0.06 * math.sin(t * 4 + i)
            c.move_to(0, 0); c.line_to(math.sin(a) * 35, -math.cos(a) * 35)
            c.line_to(math.sin(a + 0.3 + wig) * 60, -math.cos(a + 0.3 + wig) * 55); c.stroke()
        c.move_to(0, 0); c.line_to(-28, 8); c.line_to(-40, -10); c.stroke()
    c.restore()

def llorona(c, tint, t):
    cheveux_longs(c, 150, 40, 75, 320, t)
    c.move_to(55, 320); c.curve_to(70, 230, 100, 215, 150, 215); c.curve_to(200, 215, 230, 230, 245, 320)
    c.close_path(); shade(c, 150, 260, 110, (0.97, 0.97, 1)); fill_outline(c)
    ell(c, 150, 140, 45, 62); shade(c, 150, 140, 60, (0.96, 0.96, 0.98)); fill_outline(c)
    c.set_source_rgb(0.02, 0.02, 0.03)
    c.move_to(100, 150); c.curve_to(105, 80, 130, 75, 150, 78); c.curve_to(135, 100, 125, 140, 118, 200); c.fill()
    for s in (-1, 1):
        ell(c, 150 + s * 18, 128, 9, 13); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    ell(c, 152, 178, 12, 24); c.set_source_rgb(0.03, 0.0, 0.02); c.fill()
    for s in (-1, 1):
        coulure(c, 150 + s * 18, 140, 30, 3, t + s, 0.8)
    main_griffue(c, 210, 260, 1.0, 0.35, (0.95, 0.95, 0.97), t)

def teke_teke(c, tint, t):
    cheveux_longs(c, 150, 45, 70, 260, t)
    c.move_to(60, 300); c.curve_to(70, 230, 100, 215, 150, 215); c.curve_to(200, 215, 230, 230, 240, 300)
    c.close_path(); shade(c, 150, 255, 100, (0.12, 0.14, 0.3)); fill_outline(c)
    c.move_to(105, 222); c.line_to(150, 270); c.line_to(195, 222); c.set_source_rgb(1, 1, 1); c.set_line_width(10); c.stroke()
    c.move_to(140, 268); c.line_to(125, 290); c.line_to(150, 280); c.line_to(175, 290); c.line_to(160, 268); c.close_path()
    c.set_source_rgb(0.8, 0.05, 0.08); c.fill()
    ell(c, 150, 140, 44, 60); shade(c, 150, 140, 60, (0.95, 0.95, 0.96)); fill_outline(c)
    c.set_source_rgb(0.02, 0.02, 0.03); c.move_to(108, 135); c.curve_to(110, 85, 190, 85, 192, 135)
    c.curve_to(170, 110, 130, 110, 108, 135); c.fill()
    for s in (-1, 1):
        ell(c, 150 + s * 17, 140, 10, 12); c.set_source_rgb(0.01, 0.01, 0.02); c.fill()
        glow(c, 150 + s * 17, 140, 4, (1, 1, 1), 0.8)
    c.set_source_rgb(0.05, 0, 0.02); c.set_line_width(3); c.move_to(135, 180); c.line_to(165, 180); c.stroke()
    # coupée en deux : sang au sol
    c.set_source_rgb(*BLOOD); ell(c, 150, 305, 120, 16); c.fill()
    splat(c, 70, 300, 14, 5); splat(c, 235, 298, 12, 6)
    main_griffue(c, 60, 300, 0.9, -0.4, (0.93, 0.93, 0.95), t)
    main_griffue(c, 240, 300, 0.9, 0.4, (0.93, 0.93, 0.95), t + 1)

def golem(c, tint, t):
    stone = (0.45, 0.55, 0.55)
    c.move_to(40, 320); c.line_to(55, 225); c.line_to(110, 200); c.line_to(190, 200); c.line_to(245, 225)
    c.line_to(260, 320); c.close_path(); shade(c, 150, 260, 120, stone); fill_outline(c)
    c.move_to(95, 70); c.line_to(205, 70); c.line_to(215, 190); c.line_to(85, 190); c.close_path()
    shade(c, 150, 130, 90, mix(stone, (1, 1, 1), 0.1)); fill_outline(c)
    c.set_source_rgba(*OUT, 0.6); c.set_line_width(2)
    for (x0, y0, x1, y1) in ((120, 70, 112, 110), (190, 120, 205, 150), (100, 240, 130, 280), (200, 230, 180, 300)):
        c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    k = 0.7 + 0.3 * math.sin(t * 3)
    for s in (-1, 1):
        c.rectangle(150 + s * 30 - 14, 115, 28, 10); c.set_source_rgb(0.02, 0.05, 0.06); c.fill()
        glow(c, 150 + s * 30, 120, 30 * k, (0.3, 1, 1), 0.8)
        c.set_source_rgb(0.75, 1, 1); c.rectangle(150 + s * 30 - 10, 117, 20, 6); c.fill()
    c.set_source_rgb(0.02, 0.05, 0.06); c.rectangle(125, 160, 50, 8); c.fill()
    # runes
    glow(c, 150, 260, 45 * k, (0.3, 1, 1), 0.7)
    c.set_source_rgb(0.6, 1, 1); c.set_line_width(4)
    c.move_to(150, 235); c.line_to(170, 260); c.line_to(150, 285); c.line_to(130, 260); c.close_path(); c.stroke()
    c.arc(150, 260, 7, 0, 2 * math.pi); c.fill()
    for s in (-1, 1):
        c.move_to(150 + s * 75, 235); c.line_to(150 + s * 85, 260); c.line_to(150 + s * 75, 285); c.stroke()

def fourrure(c, cx, cy, rx, ry, col, n=30, spike=14, seed=0):
    rnd = random.Random(seed)
    for i in range(n + 1):
        a = 2 * math.pi * i / n; r = 1 + (spike / rx) * (rnd.uniform(0.3, 1) if i % 2 else 0)
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        c.line_to(x, y) if i else c.move_to(x, y)
    c.close_path(); shade(c, cx, cy, max(rx, ry), col); fill_outline(c, 4)

def bigfoot(c, tint, t):
    fur = (0.45, 0.28, 0.15)
    fourrure(c, 150, 300, 140, 100, fur, 40, 18, 1)
    fourrure(c, 150, 140, 78, 88, fur, 34, 16, 2)
    ell(c, 150, 155, 48, 52); shade(c, 150, 150, 50, (0.3, 0.2, 0.15)); fill_outline(c, 3)
    c.set_source_rgb(*OUT); c.set_line_width(6)
    c.move_to(110, 125); c.line_to(140, 138); c.move_to(190, 125); c.line_to(160, 138); c.stroke()
    for s in (-1, 1):
        glow_eye(c, 150 + s * 20, 145, 6, (1, 0.75, 0.1), t, s)
    ell(c, 150, 190, 25, 16 + 3 * math.sin(t * 2)); c.set_source_rgb(0.15, 0.0, 0.02); c.fill()
    c.set_source_rgb(0.95, 0.92, 0.8)
    for s in (-1, 1):
        c.move_to(150 + s * 16, 176); c.line_to(150 + s * 11, 194); c.line_to(150 + s * 6, 176); c.fill()
    coulure(c, 140, 200, 25, 3, t, 1)

def mothman(c, tint, t):
    flap = 0.12 * math.sin(t * 2.5)
    for s in (-1, 1):
        c.save(); c.translate(150, 170); c.scale(s, 1); c.rotate(-flap)
        c.move_to(0, 0); c.curve_to(60, -120, 150, -130, 160, -60); c.curve_to(150, 0, 120, 30, 90, 40)
        c.curve_to(120, 80, 90, 140, 0, 60); c.close_path()
        shade(c, 80, -20, 120, (0.12, 0.08, 0.15)); fill_outline(c, 4)
        c.set_source_rgba(0.6, 0.1, 0.15, 0.6)
        ell(c, 100, -50, 22, 16); c.fill(); ell(c, 70, 70, 14, 10); c.fill()
        c.restore()
    c.move_to(110, 320); c.curve_to(100, 200, 120, 120, 150, 110); c.curve_to(180, 120, 200, 200, 190, 320)
    c.close_path(); shade(c, 150, 200, 80, (0.08, 0.06, 0.1)); fill_outline(c)
    ell(c, 150, 110, 38, 44); c.set_source_rgb(0.06, 0.04, 0.08); fill_outline(c)
    c.set_source_rgb(0.06, 0.04, 0.08); c.set_line_width(3)
    for s in (-1, 1):
        c.move_to(150 + s * 12, 70); c.curve_to(150 + s * 30, 30, 150 + s * 45, 30, 150 + s * 55, 45); c.stroke()
    for s in (-1, 1):
        glow(c, 150 + s * 18, 110, 50, (1, 0.05, 0.05), 0.55)
        ell(c, 150 + s * 18, 110, 14, 11); c.set_source_rgb(1, 0.15, 0.1); c.fill()
        c.set_source_rgb(1, 0.8, 0.7); c.arc(150 + s * 18 - 4, 106, 3, 0, 2 * math.pi); c.fill()

def wendigo(c, tint, t):
    skinwalker(c, (0.6, 0.7, 0.85), t)
    c.set_source_rgba(0.05, 0.06, 0.08, 0.9)
    for s in (-1, 1):  # côtes apparentes
        for i in range(4):
            c.move_to(150, 250 + i * 16); c.curve_to(150 + s * 40, 240 + i * 16, 150 + s * 70, 250 + i * 16, 150 + s * 85, 268 + i * 16)
            c.set_line_width(4); c.stroke()

def kuchisake(c, tint, t):
    cheveux_longs(c, 150, 35, 80, 320, t)
    c.move_to(55, 320); c.curve_to(65, 235, 100, 220, 150, 220); c.curve_to(200, 220, 235, 235, 245, 320)
    c.close_path(); shade(c, 150, 270, 110, (0.85, 0.8, 0.7)); fill_outline(c)  # trench-coat beige
    ell(c, 150, 140, 46, 60); shade(c, 150, 140, 60, (0.96, 0.92, 0.9)); fill_outline(c)
    for s in (-1, 1):
        ell(c, 150 + s * 18, 125, 11, 7); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(150 + s * 18, 125, 2.5, 0, 2 * math.pi); c.fill()
    # bouche fendue jusqu'aux oreilles
    c.move_to(108, 160); c.curve_to(125, 180, 175, 180, 192, 160)
    c.curve_to(175, 195, 125, 195, 108, 160); c.close_path(); c.set_source_rgb(0.3, 0.0, 0.03); c.fill()
    c.set_source_rgb(*BLOOD); c.set_line_width(3)
    for s in (-1, 1):
        c.move_to(150 + s * 42, 162); c.line_to(150 + s * 22, 172); c.stroke()
        coulure(c, 150 + s * 38, 166, 26, 3, t + s, 1)
    # masque baissé sous le menton
    c.move_to(110, 195); c.curve_to(125, 215, 175, 215, 190, 195); c.line_to(185, 210); c.curve_to(160, 225, 140, 225, 115, 210)
    c.close_path(); c.set_source_rgb(0.95, 0.95, 0.97); fill_outline(c, 3)
    # ciseaux
    c.save(); c.translate(215, 245); c.rotate(-0.6 + 0.05 * math.sin(t * 3))
    c.set_source_rgb(0.85, 0.88, 0.92)
    for s in (-1, 1):
        c.move_to(0, 0); c.line_to(s * 6, -70); c.line_to(s * 2, -72); c.line_to(-s * 2, 0); c.close_path(); fill_outline(c, 2)
        c.set_source_rgb(0.85, 0.88, 0.92)
    for s in (-1, 1):
        c.arc(s * 10, 14, 9, 0, 2 * math.pi); c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(5); c.stroke()
    coulure(c, 3, -70, 18, 2, t, 1)
    c.restore()

def homme_chapeau(c, tint, t):
    croquemitaine(c, (0.4, 0.5, 0.9), t)
    c.set_source_rgba(1, 0.95, 0.9, 0.9); c.set_line_width(4)
    c.move_to(118, 178); c.curve_to(135, 198, 165, 198, 182, 178); c.stroke()

def baba_yaga(c, tint, t):
    body(c, (0.25, 0.15, 0.12), tint, 240)
    skin = (0.55, 0.62, 0.45)
    ell(c, 150, 150, 52, 64); shade(c, 150, 150, 60, skin); fill_outline(c)
    c.set_source_rgb(0.75, 0.75, 0.72); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)  # mèches grises
    for s in (-1, 1):
        for i in range(4):
            c.move_to(150 + s * (40 + i * 4), 110); c.curve_to(150 + s * (65 + i * 6), 170, 150 + s * (55 + i * 8), 230, 150 + s * (70 + i * 5), 270 + i * 8)
            c.stroke()
    scarf = (0.75, 0.1, 0.1)
    c.move_to(85, 160); c.curve_to(80, 60, 220, 60, 215, 160); c.curve_to(200, 105, 100, 105, 85, 160)
    shade(c, 150, 100, 80, scarf); fill_outline(c, 4)
    c.set_source_rgba(0.95, 0.85, 0.5, 0.6)
    for i in range(6):
        c.arc(100 + i * 20, 100 - 8 * math.sin(i / 5 * math.pi), 3, 0, 2 * math.pi); c.fill()
    for s in (-1, 1):
        glow_eye(c, 150 + s * 20, 140, 6, (1, 0.95, 0.2), t, s)
    c.move_to(150, 140); c.curve_to(160, 170, 175, 185, 158, 192); c.line_to(148, 180); c.close_path()
    shade(c, 155, 170, 20, skin); fill_outline(c, 3)
    c.move_to(128, 200); c.curve_to(140, 212, 160, 212, 172, 200); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke()
    c.set_source_rgb(0.9, 0.85, 0.6)
    for x in (138, 162):
        c.move_to(x - 3, 203); c.line_to(x, 214); c.line_to(x + 3, 204); c.fill()
    main_griffue(c, 75, 280, 1.0, -0.3, skin, t)

def cavalier(c, tint, t):
    body(c, (0.12, 0.08, 0.07), tint, 250, 195)
    c.move_to(95, 190); c.line_to(150, 175); c.line_to(205, 190); c.line_to(185, 230); c.line_to(115, 230); c.close_path()
    c.set_source_rgb(0.1, 0.08, 0.08); fill_outline(c)
    # flamme à la place de la tête
    for k, (col, sc) in enumerate((((1, 0.4, 0.05), 1.0), ((1, 0.75, 0.2), 0.65), ((1, 1, 0.7), 0.35))):
        w = 50 * sc; h = 150 * sc
        wob = 8 * math.sin(t * 9 + k)
        c.move_to(150 - w, 185); c.curve_to(150 - w * 1.2, 185 - h * 0.5, 150 - w * 0.2 + wob, 185 - h * 0.7, 150 + wob, 185 - h)
        c.curve_to(150 + w * 0.3, 185 - h * 0.6, 150 + w * 1.3, 185 - h * 0.5, 150 + w, 185); c.close_path()
        if k == 0: glow(c, 150, 130, 110, (1, 0.5, 0.1), 0.5)
        c.set_source_rgb(*col); c.fill()
    # citrouille
    cx, cy = 95, 268
    glow(c, cx, cy, 70, (1, 0.55, 0.1), 0.5)
    for dx, rx in ((-22, 28), (22, 28), (0, 30)):
        ell(c, cx + dx, cy, rx, 38); shade(c, cx + dx, cy, 40, (1, 0.5, 0.05)); fill_outline(c, 3)
    c.set_source_rgb(0.2, 0.3, 0.05); c.rectangle(cx - 4, cy - 50, 8, 14); c.fill()
    c.set_source_rgb(1, 0.95, 0.5)
    for s in (-1, 1):
        c.move_to(cx + s * 18, cy - 14); c.line_to(cx + s * 8, cy - 2); c.line_to(cx + s * 26, cy - 2); c.close_path(); c.fill()
    c.move_to(cx - 26, cy + 10); c.line_to(cx - 13, cy + 22); c.line_to(cx, cy + 12); c.line_to(cx + 13, cy + 22)
    c.line_to(cx + 26, cy + 10); c.curve_to(cx + 10, cy + 32, cx - 10, cy + 32, cx - 26, cy + 10); c.fill()

def bloody_mary(c, tint, t):
    # cadre doré du miroir
    ell(c, 150, 165, 100, 140); shade(c, 150, 120, 120, (0.85, 0.65, 0.25)); fill_outline(c, 4)
    ell(c, 150, 165, 86, 126); c.set_source_rgb(0.02, 0.01, 0.02); c.fill()
    c.save(); ell(c, 150, 165, 86, 126); c.clip()
    glow(c, 150, 150, 120, (0.6, 0.05, 0.08), 0.5)
    cheveux_longs(c, 150, 70, 55, 300, t, (0.05, 0.01, 0.02))
    c.move_to(85, 300); c.curve_to(95, 245, 120, 235, 150, 235); c.curve_to(180, 235, 205, 245, 215, 300)
    c.close_path(); shade(c, 150, 270, 80, (0.9, 0.9, 0.92)); fill_outline(c, 3)
    ell(c, 150, 165, 36, 50); shade(c, 150, 160, 50, (0.95, 0.95, 0.96)); fill_outline(c, 3)
    for s in (-1, 1):
        ell(c, 150 + s * 14, 158, 9, 13); c.set_source_rgb(0.01, 0.0, 0.01); c.fill()
        glow(c, 150 + s * 14, 158, 4, (1, 0.2, 0.2), 0.9)
        coulure(c, 150 + s * 14, 168, 45, 3.5, t + s, 0.9)
    ell(c, 150, 198, 8, 6); c.set_source_rgb(0.1, 0, 0.02); c.fill()
    c.restore()
    # main contre la vitre + fissures
    main_griffue(c, 185, 270, 0.8, 0.2, (0.95, 0.95, 0.97), t)
    c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(1.5)
    for a in (0.3, 1.2, 2.2, 3.5, 4.4, 5.5):
        c.move_to(110, 100)
        c.line_to(110 + 40 * math.cos(a), 100 + 40 * math.sin(a)); c.line_to(110 + 85 * math.cos(a + 0.15), 100 + 85 * math.sin(a + 0.15))
        c.stroke()
    splat(c, 100, 260, 13, 77)

def chupacabra(c, tint, t):
    skin = (0.62, 0.75, 0.55)
    c.set_source_rgb(0.7, 0.05, 0.08)
    for i in range(7):  # épines dorsales
        x = 70 + i * 26; c.move_to(x - 10, 240); c.line_to(x, 190 - 15 * math.sin(i / 6 * math.pi)); c.line_to(x + 10, 240); c.fill()
    body(c, skin, tint, 250, 225)
    c.move_to(95, 140); c.curve_to(95, 70, 205, 70, 205, 140); c.curve_to(205, 190, 180, 215, 150, 220)
    c.curve_to(120, 215, 95, 190, 95, 140); c.close_path(); shade(c, 150, 130, 70, skin); fill_outline(c)
    for s in (-1, 1):  # oreilles pointues
        c.move_to(150 + s * 50, 110); c.line_to(150 + s * 90, 55); c.line_to(150 + s * 55, 140); c.close_path()
        shade(c, 150 + s * 70, 100, 40, skin); fill_outline(c, 3)
        c.save(); c.translate(150 + s * 26, 125); c.rotate(s * 0.4)
        ell(c, 0, 0, 20, 13); c.restore(); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
        glow(c, 150 + s * 26, 123, 5, (0.6, 1, 0.3), 0.9)
    ell(c, 150, 190, 26, 16 + 4 * math.sin(t * 3)); c.set_source_rgb(0.15, 0.0, 0.02); c.fill()
    c.set_source_rgb(0.95, 0.93, 0.85)
    for i in range(6):
        x = 129 + i * 8.5; c.move_to(x, 178); c.line_to(x + 4, 190); c.line_to(x + 8, 178); c.fill()
    coulure(c, 140, 204, 30, 3, t, 1); coulure(c, 162, 204, 40, 3, t + 1, 0.8)
    for s in (-1, 1):
        veines(c, 150 + s * 30, 160, math.pi / 2 + s * 0.5, 14, 30 + s, col=(0.15, 0.25, 0.1), a=0.6, w=1.8, depth=2)


# =========================================================== CATALOGUE
# (nom, étoiles, personnage, décor, teinte lumière)
BLEUE = [
    ("L'HOMME AU CHAPEAU", 4, homme_chapeau, scene_chambre, (0.45, 0.6, 1)),
    ("TEKE TEKE", 4, teke_teke, scene_rails, (0.8, 0.85, 1)),
    ("LA LLORONA", 4, llorona, scene_nuit_lune, (0.8, 0.9, 1)),
    ("LE GOLEM", 3, golem, scene_pierre, (0.3, 1, 1)),
    ("BIGFOOT", 3, bigfoot, scene_foret_brune, (1, 0.7, 0.35)),
    ("MOTHMAN", 4, mothman, scene_pont, (1, 0.3, 0.4)),
    ("LE WENDIGO", 4, wendigo, scene_neige, (0.85, 0.95, 1)),
    ("KUCHISAKE-ONNA", 4, kuchisake, scene_rue, (1, 0.55, 0.6)),
]
ROUGE = [
    ("BABA YAGA", 4, baba_yaga, scene_foret_verte, (0.6, 1, 0.5)),
    ("LE CAVALIER SANS TÊTE", 4, cavalier, scene_citrouille, (1, 0.6, 0.2)),
    ("BLOODY MARY", 4, bloody_mary, scene_miroir, (1, 0.3, 0.3)),
    ("CHUPACABRA", 3, chupacabra, scene_desert, (0.6, 1, 0.5)),
    ("LE MIMIC", 4, mimic, scene_maison, (1, 0.35, 0.3)),
    ("LE PANTIN", 3, pantin, scene_grenier, (0.85, 0.6, 1)),
    ("LE SANS-VISAGE", 4, sans_visage, scene_brume, (0.85, 0.85, 0.9)),
    ("LE HURLEUR", 3, hurleur, scene_couloir, (0.8, 1, 0.8)),
]


# ================================================================ CARTE
def arche(c, x, y, w, h):
    r = w / 2
    c.new_sub_path(); c.move_to(x, y + h); c.line_to(x, y + r)
    c.arc(x + r, y + r, r, math.pi, 2 * math.pi); c.line_to(x + w, y + h); c.close_path()

def etoile(c, x, y, r):
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        (c.line_to if i else c.move_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path()

def texte_serif(c, s, x, y, size, col=(0.95, 0.92, 0.85), maxw=None):
    c.save(); c.select_font_face(SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(s)
    if maxw and e.width > maxw:
        c.set_font_size(size * maxw / e.width); e = c.text_extents(s)
    c.move_to(x - e.width / 2 - e.x_bearing, y + e.height / 2)
    c.text_path(s); c.set_source_rgb(0, 0, 0); c.set_line_width(3); c.stroke_preserve()
    c.set_source_rgb(*col); c.fill(); c.restore()

def carte(c, perso, idx, roue_col, t, actif=1.0):
    nom, etoiles, draw, decor, teinte = perso
    W, H = CARD_W, CARD_H
    or_ = (0.95, 0.75, 0.3) if etoiles >= 4 else (0.75, 0.78, 0.82)
    # 1. pointes gothiques autour de l'arche
    c.save()
    r = W / 2 + 6
    for i in range(15):
        a = math.pi + i * math.pi / 14
        x0, y0 = W / 2 + r * math.cos(a), r + 2 + r * math.sin(a)
        L = 18 if i % 2 == 0 else 11
        c.move_to(x0 + 7 * math.cos(a + 1.57), y0 + 7 * math.sin(a + 1.57))
        c.line_to(x0 + L * math.cos(a), y0 + L * math.sin(a))
        c.line_to(x0 - 7 * math.cos(a + 1.57), y0 - 7 * math.sin(a + 1.57)); c.close_path()
    for x in (-6, W + 6):
        for k in range(4):
            y = r + 30 + k * 60; s = -1 if x < 0 else 1
            c.move_to(x, y - 7); c.line_to(x + s * 12, y); c.line_to(x, y + 7); c.close_path()
    c.set_source_rgb(0.12, 0.12, 0.15); c.fill()
    # 2. cadre métal sombre
    arche(c, -6, 2, W + 12, H - 2)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, 0.3, 0.3, 0.35); g.add_color_stop_rgb(0.5, 0.1, 0.1, 0.13); g.add_color_stop_rgb(1, 0.25, 0.25, 0.3)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    # 3. bordure dorée
    arche(c, 4, 12, W - 8, H - 22)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, *[min(1, v * 1.2) for v in or_]); g.add_color_stop_rgb(0.5, *[v * 0.55 for v in or_])
    g.add_color_stop_rgb(1, *or_)
    c.set_source(g); c.fill()
    # 4. fenêtre : décor + personnage + effets
    win_x, win_y, win_w, win_h = 12, 20, W - 24, H - 100
    arche(c, win_x, win_y, win_w, win_h); c.save(); c.clip()
    surf = carte_fx(draw, teinte, t, idx, bg_fn=decor, spray=1, dark=0.85, light=0.6, bloom=0.55)
    sx, sy = win_w / 300, win_h / 300
    s = max(sx, sy)
    c.translate(win_x + (win_w - 300 * s) / 2, win_y); c.scale(s, s)
    c.set_source_surface(surf); c.paint()
    c.restore()
    arche(c, win_x, win_y, win_w, win_h); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    # 4b. vitre fissurée (une carte sur trois)
    if idx % 3 == 0:
        rnd = random.Random(idx * 13)
        fx0, fy0 = win_x + rnd.uniform(30, win_w - 30), win_y + rnd.uniform(60, 160)
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(1.4)
        for k in range(7):
            a = k * 2 * math.pi / 7 + rnd.uniform(-0.3, 0.3); x, y = fx0, fy0
            c.move_to(x, y)
            for _ in range(3):
                a += rnd.uniform(-0.4, 0.4); L = rnd.uniform(20, 45)
                x += L * math.cos(a); y += L * math.sin(a); c.line_to(x, y)
            c.stroke()
        for r in (10, 22):
            c.arc(fx0, fy0, r, 0, 2 * math.pi); c.stroke()
    # ombre intérieure de la fenêtre
    for k, a in ((10, 0.35), (5, 0.5)):
        arche(c, win_x, win_y, win_w, win_h); c.set_source_rgba(0, 0, 0, a); c.set_line_width(k); c.stroke()
    # 5. étoiles
    sy = win_y + win_h - 18
    for i in range(etoiles):
        x = W / 2 + (i - (etoiles - 1) / 2) * 24
        etoile(c, x, sy, 10); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke_preserve()
        c.set_source_rgb(1, 0.82, 0.3); c.fill()
    # 6. plaque du nom
    py = win_y + win_h + 4
    c.rectangle(8, py, W - 16, 58)
    g = cairo.LinearGradient(0, py, 0, py + 58)
    g.add_color_stop_rgb(0, 0.16, 0.15, 0.17); g.add_color_stop_rgb(1, 0.05, 0.05, 0.06)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    c.set_source_rgb(*or_); c.set_line_width(2); c.move_to(22, py + 10); c.line_to(W - 22, py + 10); c.stroke()
    c.move_to(22, py + 48); c.line_to(W - 22, py + 48); c.stroke()
    texte_simple(c, nom_carte(nom), W / 2, py + 28, 31, font=GOTH, fill=(0.98, 0.9, 0.72), sw=4, maxw=W - 36)
    # 6b. reflet doré qui balaie la bordure
    ph = ((t * 0.35 + idx * 0.13) % 1.6) - 0.3
    c.save(); arche(c, 4, 12, W - 8, H - 22); arche(c, win_x, win_y, win_w, win_h); c.rectangle(8, py, W - 16, 58)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
    sx0 = ph * (W + H)
    g = cairo.LinearGradient(sx0 - 60, 0, sx0 + 60, 120)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.9, 0.85); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.paint(); c.restore()
    # rivets
    for (x, y) in ((14, H - 86), (W - 14, H - 86), (14, H - 20), (W - 14, H - 20)):
        c.arc(x, y, 4.5, 0, 2 * math.pi); shade(c, x, y, 5, (0.8, 0.75, 0.6)); fill_outline(c, 1.5)
    # 6c. sang qui coule du haut du cadre
    rouge = roue_col[0] > roue_col[2]
    rnd = random.Random(idx * 7 + 3)
    nb = 5 if rouge else 2
    for k in range(nb):
        a = math.pi + rnd.uniform(0.15, 0.85) * math.pi
        r = W / 2 - 4
        x, y = W / 2 + r * math.cos(a), 12 + r + r * math.sin(a)
        L = rnd.uniform(25, 70) * (1 + 0.35 * math.sin(t * rnd.uniform(0.6, 1.2) + k))
        coulure(c, x, y - 3, L, rnd.uniform(2.5, 4.5))
        if rnd.random() < 0.5:
            splat(c, x, y, rnd.uniform(6, 10), idx * 100 + k)
    # 7. losange numéroté
    c.save(); c.translate(W / 2, 6)
    c.rotate(math.pi / 4)
    for sz, col in ((40, OUT), (34, roue_col), (26, mix(roue_col, (0, 0, 0), 0.45))):
        c.rectangle(-sz / 2, -sz / 2, sz, sz); c.set_source_rgb(*col); c.fill()
    c.restore()
    texte_simple(c, f"{idx + 1:02d}", W / 2, 7, 19, font=METAL, fill=(1, 1, 1), sw=3)
    c.restore()
    # 8. cartes non sélectionnées assombries
    if actif < 1:
        arche(c, -6, 2, W + 12, H - 2); c.set_source_rgba(0, 0, 0, 1 - actif); c.fill()


def planche(path, liste, roue_col, t=0.8):
    M = 30
    rows = (len(liste) + 3) // 4
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4 * (CARD_W + M) + M, rows * (CARD_H + M + 20) + M)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, surf.get_height())
    g.add_color_stop_rgb(0, *[v * 0.5 for v in roue_col]); g.add_color_stop_rgb(1, *[v * 0.15 for v in roue_col])
    c.set_source(g); c.paint()
    for i, p in enumerate(liste):
        c.save(); c.translate(M + (i % 4) * (CARD_W + M), M + 20 + (i // 4) * (CARD_H + M + 20))
        carte(c, p, i, roue_col, t + i); c.restore()
    surf.write_to_png(path)


if __name__ == "__main__":
    import sys
    from anime import BLEUE_PLUS, ROUGE_PLUS
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    planche(f"{d}/cartes_bleues.png", BLEUE + BLEUE_PLUS, (0.25, 0.55, 1))
    planche(f"{d}/cartes_rouges.png", ROUGE + ROUGE_PLUS, (0.9, 0.15, 0.2))
