"""Personnages « roue du destin » dessinés en code (pycairo), style cartoon plat horrifique.

Chaque fonction dessine un buste dans un cadre local de 300 x 300 (origine en haut à gauche),
la tête vers y≈130, les épaules qui sortent par le bas.
`tint` (r,g,b) = lumière d'ambiance de la roue (bleue ou rouge), `t` = temps (yeux qui brillent, etc.).
"""
import math
import cairo

OUT = (0.04, 0.03, 0.06)  # contour


# ------------------------------------------------------------------ helpers
def mix(a, b, k):
    return tuple(a[i] * (1 - k) + b[i] * k for i in range(3))

def lit(col, tint, k=0.35):
    """Teinte une couleur par la lumière de la roue."""
    return mix(col, tuple(min(1, col[i] * 0.4 + tint[i] * 0.6) for i in range(3)), k)

def ell(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def shade(c, x, y, r, col, dark=0.55):
    """Dégradé radial (lumière haut-gauche) sur le chemin courant."""
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.45, r * 0.1, x, y, r * 1.25)
    g.add_color_stop_rgb(0, *[min(1, v * 1.12) for v in col])
    g.add_color_stop_rgb(1, *[v * dark for v in col])
    c.set_source(g)

def fill_outline(c, lw=5):
    c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(lw)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def glow(c, x, y, r, col, a=0.9):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.35, *col, a * 0.45)
    g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def glow_eye(c, x, y, r, col, t, phase=0.0):
    k = 0.85 + 0.15 * math.sin(t * 4 + phase)
    glow(c, x, y, r * 4 * k, col, 0.55)
    c.set_source_rgb(*[min(1, v * 1.2 + 0.3) for v in col]); ell(c, x, y, r, r * 0.9); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(x - r * 0.25, y - r * 0.25, r * 0.3, 0, 2 * math.pi); c.fill()

def body(c, col, tint, w=230, top=225, neck=None):
    """Épaules / buste."""
    col = lit(col, tint)
    c.move_to(150 - w / 2, 320)
    c.curve_to(150 - w / 2, top + 10, 150 - w / 4, top, 150, top)
    c.curve_to(150 + w / 4, top, 150 + w / 2, top + 10, 150 + w / 2, 320)
    c.close_path(); shade(c, 150, top + 50, w / 2, col); fill_outline(c)

def teeth_row(c, x0, x1, y, h, n, down=True, col=(0.95, 0.93, 0.85)):
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * w
        c.move_to(x, y); c.line_to(x + w / 2, y + (h if down else -h)); c.line_to(x + w, y); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(1.5); c.stroke()

def drip(c, x, y, l, w, col):
    c.move_to(x - w, y); c.line_to(x - w * 0.6, y + l); c.arc(x, y + l, w * 0.6, math.pi, 0)
    c.line_to(x + w, y); c.close_path(); c.set_source_rgb(*col); c.fill()


# =============================================================== CAUCHEMARS
def mimic(c, tint, t):
    """Visage pâle, sourire démesuré plein de dents, petits yeux noirs."""
    body(c, (0.18, 0.16, 0.2), tint, 240)
    skin = lit((0.88, 0.86, 0.84), tint, 0.25)
    ell(c, 150, 135, 92, 108); shade(c, 150, 135, 100, skin); fill_outline(c)
    # joues creuses
    for s in (-1, 1):
        g = cairo.RadialGradient(150 + s * 55, 160, 5, 150 + s * 55, 160, 40)
        g.add_color_stop_rgba(0, 0.2, 0.15, 0.2, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); ell(c, 150 + s * 55, 160, 40, 45); c.fill()
    # yeux : orbites noires, pupille blanche minuscule
    for s in (-1, 1):
        ell(c, 150 + s * 36, 100, 22, 26); c.set_source_rgb(0.03, 0.02, 0.04); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(150 + s * 36 + 3 * math.sin(t * 2), 102, 4, 0, 2 * math.pi); c.fill()
    # sourire jusqu'aux oreilles
    c.move_to(72, 150); c.curve_to(95, 225, 205, 225, 228, 150)
    c.curve_to(200, 175, 100, 175, 72, 150); c.close_path()
    c.set_source_rgb(0.12, 0.02, 0.04); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke()
    for i in range(14):  # dents pointues haut / bas
        x = 82 + i * 10.5
        yt = 150 + 22 * math.sin(math.pi * (x - 72) / 156)
        yb = 150 + 60 * math.sin(math.pi * (x - 72) / 156)
        c.move_to(x, yt - 2); c.line_to(x + 5, yt + 14); c.line_to(x + 10, yt - 2); c.close_path()
        c.move_to(x, yb + 2); c.line_to(x + 5, yb - 12); c.line_to(x + 10, yb + 2); c.close_path()
    c.set_source_rgb(0.95, 0.92, 0.82); c.fill()
    drip(c, 130, 200, 18 + 4 * math.sin(t * 1.5), 3, (0.55, 0.02, 0.05))
    drip(c, 178, 196, 12, 2.5, (0.55, 0.02, 0.05))

def dame_blanche(c, tint, t):
    """Cheveux noirs mouillés sur le visage, un œil qui fixe."""
    sway = 4 * math.sin(t * 1.2)
    body(c, (0.9, 0.9, 0.92), tint, 220)
    skin = lit((0.82, 0.86, 0.9), tint, 0.3)
    ell(c, 150, 130, 70, 88); shade(c, 150, 130, 80, skin); fill_outline(c)
    # bouche ouverte qui hurle (en partie cachée)
    ell(c, 162, 182, 12, 20); c.set_source_rgb(0.05, 0.02, 0.04); c.fill()
    # cheveux : mèches longues
    hair = (0.03, 0.03, 0.05)
    c.move_to(70, 320); c.curve_to(55, 200, 60, 40, 150, 38); c.curve_to(240, 40, 245, 200, 230, 320)
    c.line_to(205, 320); c.curve_to(215, 220, 200, 150, 185, 90)
    c.curve_to(170, 150, 175, 230, 168 + sway, 320)
    c.line_to(150, 320); c.curve_to(150, 220, 145, 140, 150, 95)
    c.curve_to(130, 150, 120, 240, 110 + sway, 320); c.close_path()
    c.set_source_rgb(*hair); c.fill()
    c.set_source_rgba(*lit((0.4, 0.45, 0.55), tint), 0.35); c.set_line_width(2)
    for x in (95, 120, 205, 222):  # reflets mouillés
        c.move_to(x, 70); c.curve_to(x - 10, 150, x + 5, 230, x - 5 + sway, 310); c.stroke()
    # l'œil qui fixe entre deux mèches
    ell(c, 168, 125, 16, 11); c.set_source_rgb(*skin); c.fill()
    glow_eye(c, 172, 118, 9, (1, 1, 1) if tint[0] < 0.6 else (1, 0.85, 0.8), t)
    c.set_source_rgb(0.05, 0.02, 0.02); c.arc(172, 118, 4, 0, 2 * math.pi); c.fill()

def sans_visage(c, tint, t):
    """Tête lisse sans visage, costume, ombres tentaculaires."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        a = -0.9 + i * 0.36
        c.set_source_rgba(0.02, 0.02, 0.03, 0.85); c.set_line_width(14 - i)
        c.move_to(150, 260)
        c.curve_to(150 + 160 * math.sin(a), 200 + 40 * math.sin(t + i), 150 + 130 * math.sin(a * 1.4),
                   90 + 30 * math.cos(t * 1.3 + i), 150 + 170 * math.sin(a), 40)
        c.stroke()
    c.restore()
    body(c, (0.05, 0.05, 0.07), tint, 200, 230)
    c.move_to(150, 232); c.line_to(130, 320); c.line_to(170, 320); c.close_path()
    c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
    c.move_to(150, 245); c.line_to(142, 320); c.line_to(158, 320); c.close_path()
    c.set_source_rgb(0.55, 0.0, 0.05); c.fill()
    skin = lit((0.92, 0.92, 0.94), tint, 0.25)
    ell(c, 150, 130, 58, 92); shade(c, 150, 130, 80, skin, 0.45); fill_outline(c)
    # léger creux d'orbites (pas d'yeux)
    for s in (-1, 1):
        g = cairo.RadialGradient(150 + s * 22, 120, 2, 150 + s * 22, 120, 20)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.arc(150 + s * 22, 120, 20, 0, 2 * math.pi); c.fill()

def croquemitaine(c, tint, t):
    """Silhouette noire au chapeau, yeux rouges, longs doigts."""
    body(c, (0.03, 0.03, 0.04), tint, 250, 210)
    ell(c, 150, 145, 72, 80); c.set_source_rgb(0.02, 0.02, 0.03); fill_outline(c)
    # chapeau
    ell(c, 150, 85, 110, 18); c.set_source_rgb(0.02, 0.02, 0.03); fill_outline(c)
    c.move_to(95, 85); c.line_to(105, 10); c.line_to(195, 10); c.line_to(205, 85); c.close_path()
    c.set_source_rgb(0.02, 0.02, 0.03); fill_outline(c)
    c.rectangle(102, 62, 96, 12); c.set_source_rgb(0.35, 0.02, 0.05); c.fill()
    for s in (-1, 1):
        glow_eye(c, 150 + s * 26, 140, 9, (1, 0.12, 0.08), t, s)
    # sourire fin dans l'ombre
    c.set_source_rgba(1, 0.2, 0.15, 0.7); c.set_line_width(3)
    c.move_to(118, 180); c.curve_to(135, 195, 165, 195, 182, 180); c.stroke()
    # doigts crochus
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(4):
        y = 205 + i * 18 + 3 * math.sin(t * 3 + i)
        c.set_source_rgb(0.02, 0.02, 0.03); c.set_line_width(9)
        c.move_to(40, 300); c.curve_to(50, y + 20, 70 + i * 6, y, 95 + i * 4, y - 15); c.stroke()

def hurleur(c, tint, t):
    """Visage étiré qui fond, orbites ovales, bouche qui hurle."""
    body(c, (0.75, 0.75, 0.78), tint, 210, 240)
    skin = lit((0.86, 0.85, 0.82), tint, 0.3)
    st = 1 + 0.03 * math.sin(t * 2)
    c.save(); c.translate(150, 140); c.scale(1, st); c.translate(-150, -140)
    c.move_to(150, 25); c.curve_to(225, 25, 220, 150, 200, 210)
    c.curve_to(185, 255, 115, 255, 100, 210); c.curve_to(80, 150, 75, 25, 150, 25); c.close_path()
    shade(c, 150, 130, 110, skin); fill_outline(c)
    for s in (-1, 1):
        c.save(); c.translate(150 + s * 32, 105); c.rotate(s * 0.25)
        ell(c, 0, 0, 18, 32); c.restore(); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
        glow_eye(c, 150 + s * 32, 112, 4, (1, 0.9, 0.4), t, s)
    ell(c, 150, 190, 22, 42); c.set_source_rgb(0.05, 0.0, 0.02); c.fill()
    c.restore()
    for x, l in ((112, 30), (190, 22), (150, 40)):
        drip(c, x, 228, l + 6 * math.sin(t + x), 4, lit((0.8, 0.79, 0.76), tint, 0.3))

def pantin(c, tint, t):
    """Poupée de porcelaine fêlée, larmes noires, sourire cousu."""
    body(c, (0.35, 0.05, 0.08), tint, 220)
    c.move_to(110, 232); c.line_to(150, 262); c.line_to(190, 232); c.set_source_rgb(0.95, 0.95, 0.95)
    c.set_line_width(10); c.stroke()
    hair = lit((0.35, 0.18, 0.1), tint, 0.3)
    ell(c, 150, 110, 98, 92); shade(c, 150, 100, 100, hair); fill_outline(c)
    skin = lit((0.96, 0.92, 0.9), tint, 0.2)
    ell(c, 150, 140, 75, 82); shade(c, 150, 140, 80, skin, 0.6); fill_outline(c)
    # frange
    c.move_to(75, 120); c.curve_to(90, 60, 210, 60, 225, 120); c.curve_to(190, 95, 110, 95, 75, 120)
    shade(c, 150, 90, 80, hair); c.fill()
    for s in (-1, 1):
        ell(c, 150 + s * 30, 135, 19, 21); c.set_source_rgb(0.01, 0.01, 0.02); c.fill()
        glow(c, 150 + s * 30, 133, 6, (1, 1, 1), 0.6)
        drip(c, 150 + s * 30, 150, 38 + 10 * math.sin(t * 0.8 + s), 4, (0.02, 0.02, 0.03))
    # joues
    for s in (-1, 1):
        glow(c, 150 + s * 50, 170, 18, (0.9, 0.3, 0.35), 0.5)
    # bouche cousue
    c.set_source_rgb(0.25, 0.02, 0.05); c.set_line_width(3)
    c.move_to(122, 188); c.curve_to(140, 198, 160, 198, 178, 188); c.stroke()
    for i in range(6):
        x = 126 + i * 10
        c.move_to(x, 186); c.line_to(x + 2, 201); c.stroke()
    # fêlure
    c.set_source_rgb(*OUT); c.set_line_width(2)
    c.move_to(195, 85); c.line_to(185, 110); c.line_to(198, 125); c.line_to(182, 150); c.stroke()

def skinwalker(c, tint, t):
    """Crâne de cerf, bois, yeux blancs, corps de fourrure sombre."""
    body(c, (0.12, 0.1, 0.09), tint, 260, 215)
    c.set_source_rgb(0.08, 0.07, 0.06)
    for i in range(12):  # fourrure
        x = 30 + i * 21
        c.move_to(x, 235); c.line_to(x + 10, 205 + 6 * math.sin(i)); c.line_to(x + 20, 235); c.fill()
    bone = lit((0.88, 0.84, 0.74), tint, 0.25)
    # bois
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for s in (-1, 1):
        for lw, col in ((13, OUT), (7, bone)):
            c.set_source_rgb(*col); c.set_line_width(lw)
            c.move_to(150 + s * 35, 70); c.curve_to(150 + s * 70, 40, 150 + s * 80, 20, 150 + s * 115, 5)
            c.move_to(150 + s * 62, 48); c.line_to(150 + s * 60, 10)
            c.move_to(150 + s * 90, 28); c.line_to(150 + s * 125, 40)
            c.stroke()
    # crâne allongé
    c.move_to(150, 55); c.curve_to(205, 55, 200, 120, 180, 170); c.curve_to(170, 205, 160, 235, 150, 238)
    c.curve_to(140, 235, 130, 205, 120, 170); c.curve_to(100, 120, 95, 55, 150, 55); c.close_path()
    shade(c, 150, 120, 90, bone); fill_outline(c)
    for s in (-1, 1):
        ell(c, 150 + s * 25, 115, 15, 19); c.set_source_rgb(0.02, 0.02, 0.02); c.fill()
        glow_eye(c, 150 + s * 25, 117, 5, (0.95, 0.95, 0.85), t, s)
    c.set_source_rgb(0.02, 0.02, 0.02)
    for s in (-1, 1):
        ell(c, 150 + s * 6, 210, 4, 8); c.fill()
    c.set_line_width(2); c.set_source_rgb(*OUT)
    c.move_to(150, 140); c.line_to(150, 190); c.stroke()

def placard(c, tint, t):
    """Une porte entrouverte, deux yeux rouges dans le noir, des doigts sur le bord."""
    c.rectangle(55, 20, 190, 300); c.set_source_rgb(0.01, 0.01, 0.015); c.fill()
    open_k = 0.5 + 0.1 * math.sin(t * 0.7)
    door = lit((0.3, 0.22, 0.16), tint, 0.4)
    c.move_to(245, 20); c.line_to(245 - 190 * (1 - open_k), 32); c.line_to(245 - 190 * (1 - open_k), 308)
    c.line_to(245, 320); c.close_path(); shade(c, 200, 160, 150, door); fill_outline(c)
    c.rectangle(55, 20, 190, 300); c.set_source_rgb(*OUT); c.set_line_width(8); c.stroke()
    blink = (t % 3.2) < 0.12
    for s in (-1, 1):
        if not blink:
            glow_eye(c, 110 + s * 22, 140, 8, (1, 0.1, 0.05), t)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(4):
        y = 175 + i * 16
        c.set_source_rgb(*OUT); c.set_line_width(11)
        c.move_to(245 - 190 * (1 - open_k) - 4, y); c.line_to(245 - 190 * (1 - open_k) + 14, y + 3); c.stroke()
        c.set_source_rgb(*lit((0.75, 0.72, 0.7), tint, 0.3)); c.set_line_width(6)
        c.move_to(245 - 190 * (1 - open_k) - 4, y); c.line_to(245 - 190 * (1 - open_k) + 14, y + 3); c.stroke()


# ================================================================= SAUVEURS
def ange(c, tint, t):
    flap = 6 * math.sin(t * 2)
    wing = lit((0.95, 0.95, 1), tint, 0.3)
    for s in (-1, 1):
        for k in range(3):
            c.move_to(150 + s * 50, 230)
            c.curve_to(150 + s * (120 + k * 15), 200 - k * 40 - flap, 150 + s * 150, 120 - k * 25 - flap,
                       150 + s * (140 - k * 20), 60 + k * 30 - flap)
            c.curve_to(150 + s * 100, 120, 150 + s * 80, 180, 150 + s * 50, 230)
            shade(c, 150 + s * 110, 150, 100, mix(wing, (1, 1, 1), k * 0.2)); fill_outline(c, 3)
    body(c, (0.95, 0.95, 0.98), tint, 200)
    skin = lit((0.95, 0.85, 0.78), tint, 0.25)
    ell(c, 150, 140, 62, 70); shade(c, 150, 140, 70, skin); fill_outline(c)
    hair = lit((1, 0.9, 0.55), tint, 0.25)
    c.move_to(88, 140); c.curve_to(85, 60, 215, 60, 212, 140); c.curve_to(190, 100, 110, 100, 88, 140)
    shade(c, 150, 100, 70, hair); fill_outline(c, 3)
    glow(c, 150, 55, 70, (1, 0.95, 0.6), 0.4)
    c.set_source_rgb(1, 0.95, 0.6); c.set_line_width(7); ell(c, 150, 55 + 3 * math.sin(t * 2), 48, 12); c.stroke()
    for s in (-1, 1):
        glow_eye(c, 150 + s * 22, 145, 8, (0.6, 0.85, 1), t)
    c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(138, 178); c.curve_to(145, 184, 155, 184, 162, 178); c.stroke()

def chasseur(c, tint, t):
    cloak = lit((0.22, 0.28, 0.22), tint, 0.35)
    body(c, (0.22, 0.28, 0.22), tint, 250, 215)
    c.move_to(60, 250); c.curve_to(50, 100, 100, 30, 150, 30); c.curve_to(200, 30, 250, 100, 240, 250)
    c.close_path(); shade(c, 150, 120, 120, cloak); fill_outline(c)
    ell(c, 150, 145, 58, 68); c.set_source_rgb(0.03, 0.03, 0.04); c.fill()
    # foulard
    c.move_to(95, 175); c.curve_to(120, 200, 180, 200, 205, 175); c.line_to(210, 230); c.curve_to(170, 245, 130, 245, 90, 230)
    c.close_path(); shade(c, 150, 200, 70, lit((0.45, 0.15, 0.12), tint, 0.3)); fill_outline(c, 4)
    for s in (-1, 1):
        glow_eye(c, 150 + s * 22, 145, 7, (0.95, 0.8, 0.35), t, s)
    # arbalète en travers
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*OUT); c.set_line_width(14); c.move_to(40, 300); c.line_to(260, 240); c.stroke()
    c.set_source_rgb(*lit((0.5, 0.35, 0.2), tint, 0.3)); c.set_line_width(8); c.move_to(40, 300); c.line_to(260, 240); c.stroke()

def sorciere(c, tint, t):
    body(c, (0.2, 0.1, 0.3), tint, 230)
    hair = lit((0.15, 0.12, 0.2), tint, 0.3)
    c.move_to(80, 260); c.curve_to(60, 180, 75, 110, 150, 105); c.curve_to(225, 110, 240, 180, 220, 260)
    c.close_path(); shade(c, 150, 180, 100, hair); fill_outline(c)
    skin = lit((0.9, 0.82, 0.75), tint, 0.3)
    ell(c, 150, 160, 58, 66); shade(c, 150, 160, 65, skin); fill_outline(c)
    # lunettes rondes lumineuses
    for s in (-1, 1):
        glow(c, 150 + s * 25, 160, 30, (0.85, 0.95, 1), 0.5)
        c.arc(150 + s * 25, 160, 18, 0, 2 * math.pi); c.set_source_rgb(0.92, 0.97, 1); fill_outline(c, 4)
    c.move_to(140, 160); c.line_to(160, 160); c.stroke()
    c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(135, 198); c.curve_to(145, 205, 160, 205, 168, 196); c.stroke()
    # chapeau
    hat = lit((0.2, 0.1, 0.3), tint, 0.3)
    ell(c, 150, 112, 105, 20); shade(c, 150, 112, 100, hat); fill_outline(c)
    c.move_to(100, 110); c.curve_to(120, 60, 140, 20, 200 + 5 * math.sin(t), 8); c.curve_to(175, 40, 185, 80, 200, 110)
    c.close_path(); shade(c, 150, 70, 80, hat); fill_outline(c)
    c.rectangle(108, 96, 88, 10); c.set_source_rgb(0.85, 0.65, 0.2); c.fill()

def moine(c, tint, t):
    robe = lit((0.45, 0.32, 0.2), tint, 0.35)
    body(c, (0.45, 0.32, 0.2), tint, 250, 215)
    c.move_to(70, 250); c.curve_to(60, 100, 100, 35, 150, 35); c.curve_to(200, 35, 240, 100, 230, 250)
    c.close_path(); shade(c, 150, 120, 110, robe); fill_outline(c)
    skin = lit((0.85, 0.72, 0.6), tint, 0.3)
    ell(c, 150, 150, 52, 62); shade(c, 150, 150, 60, skin); fill_outline(c)
    for s in (-1, 1):  # yeux fermés en prière
        c.set_source_rgb(*OUT); c.set_line_width(4)
        c.arc(150 + s * 20, 145, 9, 0.2, math.pi - 0.2); c.stroke()
    # barbe
    c.move_to(110, 175); c.curve_to(120, 240, 180, 240, 190, 175); c.curve_to(170, 195, 130, 195, 110, 175)
    shade(c, 150, 200, 50, lit((0.85, 0.85, 0.85), tint, 0.3)); fill_outline(c, 3)
    # croix lumineuse
    k = 0.8 + 0.2 * math.sin(t * 3)
    glow(c, 150, 270, 60 * k, (1, 0.9, 0.5), 0.7)
    c.set_source_rgb(1, 0.95, 0.7); c.rectangle(143, 245, 14, 55); c.fill(); c.rectangle(128, 258, 44, 12); c.fill()

def robot(c, tint, t):
    metal = lit((0.6, 0.65, 0.72), tint, 0.3)
    body(c, (0.45, 0.5, 0.58), tint, 230)
    c.set_source_rgb(*OUT); c.set_line_width(6); c.move_to(150, 60); c.line_to(150, 25); c.stroke()
    glow(c, 150, 22, 20, (1, 0.3, 0.3), 0.8 if int(t * 2) % 2 else 0.3)
    c.new_path()
    c.move_to(80, 70); c.line_to(220, 70); c.line_to(225, 200); c.line_to(75, 200); c.close_path()
    shade(c, 150, 130, 100, metal); fill_outline(c)
    c.rectangle(95, 100, 110, 55); c.set_source_rgb(0.03, 0.05, 0.08); fill_outline(c, 4)
    for s in (-1, 1):
        glow(c, 150 + s * 28, 127, 30, (0.3, 1, 0.9), 0.6)
        c.set_source_rgb(0.7, 1, 0.95); c.rectangle(150 + s * 28 - 14, 122, 28, 10); c.fill()
    for i in range(5):
        c.set_source_rgb(0.15, 0.17, 0.2); c.rectangle(110 + i * 17, 172, 10, 16); c.fill()

def squelette(c, tint, t):
    body(c, (0.15, 0.2, 0.35), tint, 230)
    bone = lit((0.95, 0.95, 0.92), tint, 0.25)
    ell(c, 150, 125, 85, 80); shade(c, 150, 125, 90, bone); fill_outline(c)
    c.rectangle(105, 175, 90, 40); shade(c, 150, 190, 60, bone); fill_outline(c)
    for s in (-1, 1):
        ell(c, 150 + s * 35, 120, 26, 28); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
        glow_eye(c, 150 + s * 35 + 3 * math.sin(t), 122, 6, (1, 1, 1), t)
    c.set_source_rgb(0.02, 0.02, 0.03); c.move_to(150, 150); c.line_to(142, 168); c.line_to(158, 168); c.close_path(); c.fill()
    c.set_source_rgb(*OUT); c.set_line_width(3)
    c.move_to(112, 195); c.line_to(188, 195); c.stroke()
    for i in range(7):
        c.move_to(115 + i * 12, 182); c.line_to(115 + i * 12, 208); c.stroke()

def poupee(c, tint, t):
    body(c, (0.85, 0.8, 0.9), tint, 210)
    hair = lit((0.5, 0.35, 0.3), tint, 0.3)
    ell(c, 150, 125, 95, 95); shade(c, 150, 115, 100, hair); fill_outline(c)
    skin = lit((0.96, 0.9, 0.86), tint, 0.2)
    ell(c, 150, 150, 72, 72); shade(c, 150, 150, 75, skin); fill_outline(c)
    c.move_to(78, 140); c.curve_to(95, 75, 205, 75, 222, 140); c.curve_to(200, 112, 100, 112, 78, 140)
    shade(c, 150, 100, 80, hair); c.fill()
    look = 4 * math.sin(t * 1.5)
    for s in (-1, 1):
        ell(c, 150 + s * 28, 150, 17, 20); c.set_source_rgb(0.02, 0.02, 0.04); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(150 + s * 28 + look - 4, 143, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*OUT); c.set_line_width(4)
    c.arc(150, 168, 30, 0.35, math.pi - 0.35); c.stroke()

def ombre(c, tint, t):
    glow(c, 150, 160, 130, tint, 0.25)
    body(c, (0.03, 0.03, 0.05), tint, 220)
    ell(c, 150, 135, 66, 78); c.set_source_rgb(0.02, 0.02, 0.04); fill_outline(c)
    c.select_font_face("Anton"); c.set_font_size(110)
    k = 0.6 + 0.4 * math.sin(t * 2.5)
    for lw, a in ((14, 0.15 * k), (0, 1)):
        c.move_to(122, 185); c.text_path("?")
        c.set_source_rgba(0.75, 0.45, 1, a if lw else 0.85 * k + 0.15)
        if lw:
            c.set_line_width(lw); c.stroke()
        else:
            c.fill()


SAUVEURS = [("L'ANGE", ange), ("LE CHASSEUR", chasseur), ("LA SORCIÈRE", sorciere), ("LE MOINE", moine),
            ("LE ROBOT", robot), ("LE SQUELETTE", squelette), ("LA POUPÉE", poupee), ("???", ombre)]
CAUCHEMARS = [("LE MIMIC", mimic), ("LA DAME BLANCHE", dame_blanche), ("LE SANS-VISAGE", sans_visage),
              ("LE CROQUEMITAINE", croquemitaine), ("LE HURLEUR", hurleur), ("LE PANTIN", pantin),
              ("LE SKINWALKER", skinwalker), ("L'HOMME DU PLACARD", placard)]


def planche(path, liste, tint, t=0.6):
    """Planche de contrôle 4 x 2."""
    S = 300
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S * 4, S * 2 + 80)
    c = cairo.Context(surf); c.set_source_rgb(0.05, 0.05, 0.08); c.paint()
    for i, (nom, fn) in enumerate(liste):
        x, y = (i % 4) * S, (i // 4) * (S + 40)
        c.save(); c.rectangle(x, y, S, S); c.clip()
        g = cairo.RadialGradient(x + S / 2, y + S / 2, 10, x + S / 2, y + S / 2, S * 0.7)
        g.add_color_stop_rgb(0, *[v * 0.35 for v in tint]); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
        c.set_source(g); c.paint()
        c.translate(x, y); fn(c, tint, t); c.restore()
        c.set_source_rgb(1, 1, 1); c.select_font_face("Anton"); c.set_font_size(26)
        e = c.text_extents(nom); c.move_to(x + S / 2 - e.width / 2, y + S + 30); c.show_text(nom)
    surf.write_to_png(path)


if __name__ == "__main__":
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    planche(f"{d}/planche_cauchemars.png", CAUCHEMARS, (1, 0.25, 0.25))
    planche(f"{d}/planche_sauveurs.png", SAUVEURS, (0.3, 0.55, 1))
