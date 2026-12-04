"""16 nouveaux personnages (versions horreur d'animés + légendes) et leurs décors.
Même convention que personnages.py : buste dans un cadre 300 x 320, draw(c, tint, t)."""
import math, random
import cairo
from personnages import OUT, ell, shade, fill_outline, glow, glow_eye, body, mix
from fx import splat, coulure, veines, BLOOD
from cartes import grad, lune, arbre_mort, bougie, herbes, main_griffue, cheveux_longs


# ---------------------------------------------------------------- helpers
def pointes(c, cx, cy, rx, ry, n, L, col, a0=math.pi, a1=2 * math.pi, seed=0, t=0.0):
    """Chevelure en pointes (style manga) sur l'arc a0..a1."""
    rnd = random.Random(seed)
    c.move_to(cx + rx * math.cos(a0), cy + ry * math.sin(a0))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        l = L * rnd.uniform(0.7, 1.3); sw = 0.05 * math.sin(t * 2 + i)
        c.line_to(cx + (rx + l) * math.cos(a + sw), cy + (ry + l) * math.sin(a + sw))
        a2 = a0 + (a1 - a0) * (i + 1) / n
        c.line_to(cx + rx * 0.92 * math.cos(a2), cy + ry * 0.92 * math.sin(a2))
    c.line_to(cx, cy + ry * 0.3); c.close_path()
    shade(c, cx, cy - ry * 0.5, rx + L, col); fill_outline(c, 4)

def visage(c, cx, cy, rx, ry, col, menton=0.25):
    c.move_to(cx - rx, cy - ry * 0.2)
    c.curve_to(cx - rx, cy - ry * 1.1, cx + rx, cy - ry * 1.1, cx + rx, cy - ry * 0.2)
    c.curve_to(cx + rx, cy + ry * 0.6, cx + rx * menton, cy + ry, cx, cy + ry)
    c.curve_to(cx - rx * menton, cy + ry, cx - rx, cy + ry * 0.6, cx - rx, cy - ry * 0.2)
    c.close_path(); shade(c, cx, cy, max(rx, ry), col); fill_outline(c)

def oeil_manga(c, x, y, s, iris, t, sens=1, fente=False, sang=True):
    """Œil manga écarquillé : blanc injecté, iris lumineux, pupille minuscule ou fendue."""
    c.save(); c.translate(x, y)
    c.move_to(-16 * s, 2 * s); c.curve_to(-8 * s, -12 * s, 10 * s, -12 * s, 17 * s, -2 * s * sens)
    c.curve_to(10 * s, 10 * s, -8 * s, 10 * s, -16 * s, 2 * s); c.close_path()
    c.set_source_rgb(0.97, 0.94, 0.9); c.fill_preserve()
    c.save(); c.clip()
    if sang:
        for k in range(5):
            veines(c, (-16 if k % 2 else 16) * s, (k - 2) * 3 * s, 0 if k % 2 else math.pi, 8 * s, k + int(x),
                   col=(0.75, 0.05, 0.08), a=0.8, w=1.2, depth=2)
    glow(c, 0, 0, 14 * s, iris, 0.9)
    c.set_source_rgb(*iris); c.arc(0, 0, 7.5 * s, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.02, 0.0, 0.0)
    if fente:
        ell(c, 0, 0, 1.6 * s, 6.5 * s); c.fill()
    else:
        c.arc(0, 0, 2.2 * s * (1 + 0.2 * math.sin(t * 6)), 0, 2 * math.pi); c.fill()
    c.restore()
    c.move_to(-16 * s, 2 * s); c.curve_to(-8 * s, -12 * s, 10 * s, -12 * s, 17 * s, -2 * s * sens)
    c.set_source_rgb(*OUT); c.set_line_width(3.5 * s); c.stroke()
    c.restore()

def sourire_dents(c, cx, cy, w, h, t, n=12, col=(0.95, 0.92, 0.82), courbe=0.6):
    c.move_to(cx - w, cy - h * 0.3); c.curve_to(cx - w * 0.5, cy + h * courbe * 1.6, cx + w * 0.5, cy + h * courbe * 1.6, cx + w, cy - h * 0.3)
    c.curve_to(cx + w * 0.5, cy + h * 0.25, cx - w * 0.5, cy + h * 0.25, cx - w, cy - h * 0.3); c.close_path()
    c.set_source_rgb(0.15, 0.0, 0.03); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    c.set_source_rgb(*col)
    for i in range(n):
        u = (i + 0.5) / n; x = cx - w + 2 * w * u
        yt = cy - h * 0.3 + h * 0.55 * math.sin(math.pi * u)
        yb = cy - h * 0.3 + h * courbe * 1.2 * math.sin(math.pi * u)
        dw = w / n
        c.move_to(x - dw, yt); c.line_to(x, yt + h * 0.35); c.line_to(x + dw, yt); c.fill()
        c.move_to(x - dw, yb); c.line_to(x, yb - h * 0.3); c.line_to(x + dw, yb); c.fill()

def tatouages(c, lignes, col=(0.05, 0.02, 0.03), w=4):
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts in lignes:
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.stroke()

def aura(c, cx, cy, r, col, t, n=18, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        a = i * 2 * math.pi / n + 0.2 * math.sin(t * 2 + i)
        L = r * (1.2 + 0.35 * math.sin(t * 6 + rnd.uniform(0, 6)))
        c.move_to(cx + r * 0.6 * math.cos(a - 0.2), cy + r * 0.6 * math.sin(a - 0.2))
        c.line_to(cx + L * math.cos(a), cy + L * math.sin(a))
        c.line_to(cx + r * 0.6 * math.cos(a + 0.2), cy + r * 0.6 * math.sin(a + 0.2)); c.close_path()
    g = cairo.RadialGradient(cx, cy, r * 0.4, cx, cy, r * 1.6)
    g.add_color_stop_rgba(0, *col, 0.9); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.fill()


# ================================================================ DÉCORS
def scene_village(c, t):
    grad(c, (0.6, 0.15, 0.05), (0.08, 0.02, 0.02))
    lune(c, 150, 70, 45, (1, 0.35, 0.2))
    c.set_source_rgb(0.05, 0.01, 0.01)
    for x, h in ((0, 90), (55, 130), (110, 70), (190, 120), (250, 95)):
        c.move_to(x, 320); c.line_to(x, 320 - h); c.line_to(x + 30, 320 - h - 25); c.line_to(x + 60, 320 - h); c.line_to(x + 60, 320); c.fill()

def scene_navire(c, t):
    grad(c, (0.15, 0.2, 0.3), (0.02, 0.03, 0.06))
    lune(c, 230, 60, 25, (0.95, 0.95, 0.8))
    c.set_source_rgb(0.02, 0.03, 0.05); c.set_line_width(5)
    c.move_to(60, 320); c.line_to(60, 30); c.stroke(); c.move_to(20, 60); c.line_to(110, 60); c.stroke()
    c.set_source_rgba(0.85, 0.85, 0.8, 0.15)
    c.move_to(65, 70); c.curve_to(110 + 10 * math.sin(t), 120, 110, 180, 65, 220); c.fill()
    c.set_source_rgba(0.05, 0.1, 0.15, 0.9)
    c.move_to(0, 285)
    for x in range(0, 301, 20): c.line_to(x, 285 + 8 * math.sin(x * 0.05 + t * 2))
    c.line_to(300, 320); c.line_to(0, 320); c.fill()

def scene_domaine(c, t):  # extension du territoire : vide infini
    grad(c, (0.02, 0.02, 0.08), (0.0, 0.0, 0.02))
    rnd = random.Random(3)
    for _ in range(90):
        x, y = rnd.uniform(0, 300), rnd.uniform(0, 320); r = rnd.uniform(0.6, 2)
        c.set_source_rgba(0.7, 0.85, 1, rnd.uniform(0.3, 1)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for k in range(4):
        p = (t * 0.3 + k / 4) % 1
        c.set_source_rgba(0.4, 0.7, 1, 0.35 * (1 - p)); c.set_line_width(2)
        c.arc(150, 140, 40 + 200 * p, 0, 2 * math.pi); c.stroke()

def scene_ecole(c, t):
    grad(c, (0.25, 0.08, 0.12), (0.04, 0.01, 0.03))
    c.set_source_rgba(0, 0, 0, 0.55)
    for i in range(4):
        c.rectangle(i * 80 + 10, 30, 60, 90); c.fill()
    c.set_source_rgba(1, 0.2, 0.25, 0.2 + 0.1 * math.sin(t * 5))
    for i in range(4):
        c.rectangle(i * 80 + 14, 34, 52, 82); c.fill()

def scene_foret_bambou(c, t):
    grad(c, (0.1, 0.25, 0.15), (0.01, 0.05, 0.03))
    for i in range(9):
        x = i * 36 + 5 * math.sin(t * 0.8 + i)
        c.set_source_rgba(0.02, 0.08, 0.04, 0.7 + 0.03 * i); c.rectangle(x, 0, 14, 320); c.fill()
        for y in range(20, 320, 60):
            c.rectangle(x - 2, y, 18, 4); c.fill()
    lune(c, 240, 55, 22, (1, 0.95, 0.85))

def scene_ghoul(c, t):
    grad(c, (0.15, 0.15, 0.17), (0.02, 0.02, 0.03))
    c.set_source_rgba(0, 0, 0, 0.6)
    for i in range(12):
        x = i * 28; c.rectangle(x, 0, 2, 320); c.fill()
    c.set_source_rgba(0.6, 0.0, 0.05, 0.6)
    for i in range(3):
        splat(c, 40 + i * 110, 60 + 50 * (i % 2), 18, 300 + i, 0.6)

def scene_cimetiere(c, t):
    grad(c, (0.3, 0.33, 0.4), (0.04, 0.05, 0.07))
    lune(c, 150, 60, 35)
    c.set_source_rgb(0.05, 0.05, 0.07)
    for x, h in ((20, 50), (80, 70), (200, 60), (255, 45)):
        c.move_to(x, 320); c.line_to(x, 320 - h); c.arc(x + 20, 320 - h, 20, math.pi, 0); c.line_to(x + 40, 320); c.fill()
    herbes(c, 320, (0.02, 0.02, 0.03), 8, 40, 25, t)

def scene_chateau(c, t):
    grad(c, (0.4, 0.02, 0.06), (0.05, 0.0, 0.01))
    lune(c, 220, 70, 35, (1, 0.8, 0.75))
    c.set_source_rgb(0.03, 0.0, 0.01)
    c.rectangle(20, 120, 50, 200); c.fill(); c.move_to(10, 120); c.line_to(45, 60); c.line_to(80, 120); c.fill()
    c.rectangle(230, 160, 45, 160); c.fill(); c.move_to(222, 160); c.line_to(252, 105); c.line_to(283, 160); c.fill()

def scene_temple(c, t):
    grad(c, (0.5, 0.05, 0.05), (0.06, 0.0, 0.0))
    c.set_source_rgba(0, 0, 0, 0.6)
    c.rectangle(20, 30, 260, 14); c.fill(); c.rectangle(0, 20, 300, 8); c.fill()
    c.rectangle(45, 44, 14, 280); c.fill(); c.rectangle(241, 44, 14, 280); c.fill()
    for i, x in enumerate((25, 275)):
        bougie(c, x, 318, 40, t, i)

def scene_ruelle_bleue(c, t):
    grad(c, (0.15, 0.25, 0.35), (0.02, 0.04, 0.06))
    c.set_source_rgba(0, 0, 0, 0.5)
    c.move_to(0, 0); c.line_to(90, 100); c.line_to(90, 320); c.line_to(0, 320); c.fill()
    c.move_to(300, 0); c.line_to(210, 100); c.line_to(210, 320); c.line_to(300, 320); c.fill()

def scene_lune_rouge(c, t):
    grad(c, (0.25, 0.05, 0.1), (0.03, 0.0, 0.02))
    lune(c, 150, 90, 70, (0.85, 0.1, 0.1))
    c.set_source_rgba(0, 0, 0, 0.7)
    for i in range(6):
        y = 30 + i * 8; c.rectangle(0, 200 + y, 300, 3); c.fill()

def scene_murs(c, t):  # Titan : remparts
    grad(c, (0.75, 0.55, 0.35), (0.2, 0.1, 0.05))
    c.set_source_rgb(0.3, 0.2, 0.12); c.rectangle(0, 200, 300, 120); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25)
    for i in range(10):
        c.rectangle(i * 32, 200, 2, 120); c.fill()
    for i in range(3):
        c.rectangle(0, 225 + i * 30, 300, 2); c.fill()

def scene_cirque(c, t):
    grad(c, (0.3, 0.05, 0.05), (0.04, 0.01, 0.01))
    for i in range(8):
        c.move_to(150, -20); c.line_to(i * 45 - 20, 320); c.line_to(i * 45 + 2, 320); c.close_path()
        c.set_source_rgba(0.9, 0.85, 0.8, 0.12 if i % 2 else 0.04); c.fill()
    on = int(t * 4) % 2
    for i in range(10):
        c.set_source_rgba(1, 0.85, 0.4, 0.9 if (i + on) % 2 else 0.25); c.arc(15 + i * 30, 15, 5, 0, 2 * math.pi); c.fill()

def scene_chapelle(c, t):
    grad(c, (0.2, 0.18, 0.22), (0.03, 0.02, 0.04))
    c.set_source_rgba(1, 0.3, 0.3, 0.2)
    c.move_to(110, 300); c.line_to(110, 80); c.arc(150, 80, 40, math.pi, 0); c.line_to(190, 300); c.fill()
    c.set_source_rgba(0, 0, 0, 0.7); c.rectangle(146, 60, 8, 100); c.fill(); c.rectangle(125, 85, 50, 8); c.fill()
    for i, x in enumerate((30, 270)): bougie(c, x, 318, 50, t, i)

def scene_foret_rouge(c, t):
    grad(c, (0.55, 0.1, 0.02), (0.08, 0.01, 0.0))
    for i in range(6): arbre_mort(c, 10 + i * 55, 320, 80, (0.05, 0.0, 0.0), 60 + i)
    c.set_source_rgba(0.3, 0, 0, 0.5); c.rectangle(0, 270, 300, 50); c.fill()

def scene_toiles(c, t):
    grad(c, (0.2, 0.15, 0.25), (0.02, 0.01, 0.04))
    c.set_source_rgba(0.9, 0.9, 1, 0.3); c.set_line_width(1.2)
    for cx, cy in ((40, 40), (270, 60)):
        for k in range(10):
            a = k * math.pi / 5; c.move_to(cx, cy); c.line_to(cx + 120 * math.cos(a), cy + 120 * math.sin(a)); c.stroke()
        for r in range(15, 120, 18):
            c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()


# ============================================================ PERSONNAGES
def ninja_renard(c, tint, t):
    """Ninja orange possédé par le démon renard."""
    aura(c, 150, 150, 120, (1, 0.25, 0.05), t, seed=1)
    body(c, (0.95, 0.45, 0.08), tint, 240, 228)
    c.set_source_rgb(0.08, 0.08, 0.12); c.rectangle(130, 226, 40, 95); c.fill()  # col noir
    pointes(c, 150, 120, 72, 62, 11, 38, (0.98, 0.82, 0.25), seed=3, t=t)
    visage(c, 150, 140, 58, 72, (0.95, 0.8, 0.65))
    # bandeau frontal + plaque métal rayée
    c.rectangle(90, 92, 120, 20); c.set_source_rgb(0.1, 0.12, 0.25); fill_outline(c, 3)
    c.rectangle(122, 88, 56, 28); shade(c, 150, 95, 40, (0.8, 0.82, 0.88)); fill_outline(c, 3)
    c.set_source_rgb(*OUT); c.set_line_width(2.5)
    c.move_to(140, 100); c.curve_to(150, 92, 160, 100, 150, 106); c.curve_to(144, 104, 146, 98, 152, 99); c.stroke()
    c.move_to(125, 112); c.line_to(176, 92); c.set_line_width(3); c.stroke()  # rayure de déserteur
    for s in (-1, 1):
        oeil_manga(c, 150 + s * 24, 140, 0.95, (1, 0.1, 0.05), t, sens=-s, fente=True)
    for s in (-1, 1):  # moustaches devenues entailles
        for k in range(3):
            y = 165 + k * 9
            c.move_to(150 + s * 30, y); c.line_to(150 + s * 52, y - 4 + k * 2)
            c.set_source_rgb(0.45, 0.0, 0.03); c.set_line_width(4); c.stroke()
            coulure(c, 150 + s * 42, y, 12 + k * 6, 2, t + k, 1.2)
    sourire_dents(c, 150, 192, 26, 16, t, 8)
    coulure(c, 140, 200, 30, 3, t, 1)

def pirate_paille(c, tint, t):
    """Pirate au chapeau de paille, sourire de caoutchouc étiré."""
    body(c, (0.75, 0.08, 0.1), tint, 240, 228)
    c.move_to(150, 230); c.line_to(130, 320); c.line_to(170, 320); c.close_path(); shade(c, 150, 270, 40, (0.85, 0.65, 0.5)); c.fill()
    visage(c, 150, 150, 56, 66, (0.9, 0.72, 0.58))
    c.set_source_rgb(0.03, 0.03, 0.04)
    pointes(c, 150, 120, 58, 40, 9, 16, (0.05, 0.05, 0.06), a0=math.pi * 0.95, a1=math.pi * 2.05, seed=5, t=t)
    # chapeau de paille
    ell(c, 150, 92, 105, 22); shade(c, 150, 90, 100, (0.95, 0.8, 0.4)); fill_outline(c, 4)
    c.move_to(95, 92); c.curve_to(95, 35, 205, 35, 205, 92); c.close_path(); shade(c, 150, 60, 60, (0.95, 0.82, 0.45)); fill_outline(c, 4)
    c.rectangle(96, 72, 108, 14); c.set_source_rgb(0.75, 0.05, 0.08); c.fill()
    c.set_source_rgba(0.5, 0.35, 0.1, 0.6); c.set_line_width(1.5)
    for i in range(8): c.move_to(100 + i * 13, 40); c.line_to(97 + i * 14, 92); c.stroke()
    # yeux vides noirs, pupilles blanches
    for s in (-1, 1):
        ell(c, 150 + s * 22, 140, 15, 17); c.set_source_rgb(0.01, 0.01, 0.02); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(150 + s * 22 + 2 * math.sin(t * 3), 142, 3, 0, 2 * math.pi); c.fill()
        coulure(c, 150 + s * 22, 155, 25, 3, t + s, 1)
    # cicatrice sous l'œil gauche, rouverte
    c.set_source_rgb(0.5, 0.0, 0.03); c.set_line_width(3)
    c.move_to(118, 160); c.line_to(132, 160); c.move_to(122, 156); c.line_to(122, 164); c.move_to(128, 156); c.line_to(128, 164); c.stroke()
    # sourire de caoutchouc étiré au-delà du visage
    st = 1 + 0.08 * math.sin(t * 2.5)
    c.save(); c.translate(150, 188); c.scale(st, 1); sourire_dents(c, 0, 0, 62, 26, t, 14); c.restore()
    splat(c, 205, 270, 15, 401)

def sorcier_bande(c, tint, t):
    """Sorcier aux cheveux blancs, bandeau noir sur les yeux qui saigne."""
    g = cairo.RadialGradient(150, 140, 20, 150, 140, 160)
    g.add_color_stop_rgba(0, 0.4, 0.75, 1, 0.6); g.add_color_stop_rgba(1, 0.4, 0.75, 1, 0)
    c.set_source(g); c.paint()
    body(c, (0.06, 0.07, 0.12), tint, 240, 225)
    c.move_to(110, 228); c.line_to(150, 320); c.line_to(190, 228); c.close_path(); c.set_source_rgb(0.04, 0.05, 0.09); fill_outline(c, 3)
    visage(c, 150, 145, 52, 68, (0.95, 0.88, 0.82))
    pointes(c, 150, 105, 64, 46, 12, 40, (0.97, 0.97, 1), a0=math.pi * 0.9, a1=math.pi * 2.1, seed=7, t=t)
    c.rectangle(94, 120, 112, 30); c.set_source_rgb(0.03, 0.03, 0.05); fill_outline(c, 3)
    # œil bleu qui transperce le bandeau
    oeil_manga(c, 172, 134, 0.75, (0.3, 0.8, 1), t, fente=False, sang=False)
    for x in (128, 172):
        coulure(c, x, 150, 45 if x < 150 else 30, 4, t + x, 1)
    c.set_source_rgb(*OUT); c.set_line_width(3)
    c.move_to(132, 192); c.curve_to(145, 200, 160, 200, 172, 188); c.stroke()
    splat(c, 110, 270, 14, 402)

def garcon_maudit(c, tint, t):
    """Lycéen possédé : yeux supplémentaires, marques noires."""
    body(c, (0.05, 0.06, 0.12), tint, 240, 228)
    c.rectangle(115, 228, 70, 22); c.set_source_rgb(0.85, 0.1, 0.15); fill_outline(c, 3)  # capuche rouge
    visage(c, 150, 148, 55, 68, (0.92, 0.76, 0.66))
    pointes(c, 150, 110, 58, 44, 13, 24, (0.95, 0.55, 0.6), a0=math.pi * 0.92, a1=math.pi * 2.08, seed=9, t=t)
    for s in (-1, 1):
        oeil_manga(c, 150 + s * 23, 140, 0.85, (0.9, 0.1, 0.1), t, sens=-s)
        oeil_manga(c, 150 + s * 28, 165, 0.55, (0.9, 0.1, 0.1), t + 1, sens=-s)  # 2e paire
    tatouages(c, [[(97, 118), (125, 126)], [(203, 118), (175, 126)], [(138, 100), (150, 112), (162, 100)],
                  [(103, 180), (122, 186)], [(197, 180), (178, 186)]], w=5)
    sourire_dents(c, 150, 196, 30, 18, t, 10)
    coulure(c, 165, 204, 28, 3, t, 1)

def pourfendeur(c, tint, t):
    """Pourfendeur de démons en haori à damier, cicatrice au front."""
    body(c, (0.1, 0.1, 0.1), tint, 250, 228)
    c.save(); c.move_to(25, 320); c.curve_to(30, 240, 70, 230, 110, 228); c.line_to(110, 320); c.close_path()
    c.move_to(275, 320); c.curve_to(270, 240, 230, 230, 190, 228); c.line_to(190, 320); c.close_path(); c.clip()
    for i in range(12):
        for j in range(5):
            c.set_source_rgb(0.1, 0.45, 0.3) if (i + j) % 2 else c.set_source_rgb(0.03, 0.03, 0.03)
            c.rectangle(i * 25, 225 + j * 20, 25, 20); c.fill()
    c.restore()
    visage(c, 150, 148, 54, 66, (0.92, 0.78, 0.68))
    pointes(c, 150, 110, 58, 44, 10, 22, (0.35, 0.05, 0.05), a0=math.pi * 0.9, a1=math.pi * 2.1, seed=11, t=t)
    c.set_source_rgb(0.55, 0.05, 0.05); ell(c, 128, 112, 14, 10); c.fill()  # cicatrice
    coulure(c, 128, 118, 40, 3.5, t, 0.9)
    for s in (-1, 1):
        c.rectangle(150 + s * 62 - 5, 150, 10, 26); c.set_source_rgb(0.95, 0.95, 0.95); fill_outline(c, 2)
        c.set_source_rgb(0.85, 0.1, 0.1); c.arc(150 + s * 62, 163, 4, 0, 2 * math.pi); c.fill()
    for s in (-1, 1):
        oeil_manga(c, 150 + s * 22, 142, 0.85, (0.75, 0.05, 0.1), t, sens=-s, fente=True)
    c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(135, 192); c.line_to(165, 192); c.stroke()
    # lame rouge en travers
    c.save(); c.translate(150, 300); c.rotate(-0.5)
    c.rectangle(-150, -5, 300, 10); c.set_source_rgb(0.75, 0.1, 0.12); fill_outline(c, 2); c.restore()
    splat(c, 90, 250, 16, 403)

def goule(c, tint, t):
    """Goule aux cheveux blancs, masque à fermeture éclair, œil rouge."""
    for s in (-1, 1):  # tentacules rouges (kagune)
        c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(2):
            ph = t * 1.5 + k + s
            c.move_to(150 + s * 40, 260)
            c.curve_to(150 + s * 120, 230 + 20 * math.sin(ph), 150 + s * 90, 80, 150 + s * (115 + 20 * k), 30 + 10 * math.sin(ph))
            c.set_source_rgb(*OUT); c.set_line_width(22 - 6 * k); c.stroke_preserve()
            c.set_source_rgb(0.75, 0.05, 0.1); c.set_line_width(16 - 6 * k); c.stroke()
        c.restore()
    body(c, (0.05, 0.05, 0.06), tint, 230, 228)
    visage(c, 150, 145, 52, 66, (0.93, 0.9, 0.88))
    pointes(c, 150, 108, 58, 44, 13, 26, (0.96, 0.96, 0.98), a0=math.pi * 0.85, a1=math.pi * 2.15, seed=13, t=t)
    # œil gauche humain fermé, œil droit kakugan (sclère noire, iris rouge)
    c.set_source_rgb(*OUT); c.set_line_width(3); c.arc(128, 140, 9, 0.3, math.pi - 0.3); c.stroke()
    ell(c, 172, 140, 16, 11); c.set_source_rgb(0.02, 0.0, 0.0); c.fill()
    glow(c, 172, 140, 26, (1, 0.05, 0.05), 0.8); c.set_source_rgb(1, 0.15, 0.1); c.arc(172, 140, 6, 0, 2 * math.pi); c.fill()
    veines(c, 185, 140, 0, 16, 404, col=(0.3, 0.0, 0.05), a=0.9, w=2.2, depth=3)
    veines(c, 180, 128, -1.0, 14, 405, col=(0.3, 0.0, 0.05), a=0.9, w=2, depth=2)
    # masque bas : dents à fermeture éclair
    c.move_to(105, 160); c.curve_to(110, 215, 190, 215, 195, 160); c.line_to(150, 165); c.close_path()
    c.set_source_rgb(0.08, 0.08, 0.1); fill_outline(c, 3)
    c.set_source_rgb(0.95, 0.95, 0.9)
    for i in range(10):
        x = 115 + i * 7.5; c.rectangle(x, 182, 5, 10); c.fill()
    coulure(c, 150, 205, 28, 3.5, t, 1)

def faucheuse(c, tint, t):
    c.move_to(60, 320); c.curve_to(50, 120, 100, 30, 150, 30); c.curve_to(200, 30, 250, 120, 240, 320); c.close_path()
    shade(c, 150, 120, 120, (0.08, 0.08, 0.1)); fill_outline(c)
    ell(c, 150, 140, 48, 58); c.set_source_rgb(0.01, 0.01, 0.02); c.fill()
    visage(c, 150, 145, 36, 46, (0.85, 0.85, 0.8), menton=0.5)
    for s in (-1, 1):
        ell(c, 150 + s * 14, 138, 10, 12); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
        glow_eye(c, 150 + s * 14, 139, 3.5, (0.5, 0.9, 1), t, s)
    c.set_source_rgb(0.01, 0.01, 0.01); c.move_to(150, 152); c.line_to(145, 162); c.line_to(155, 162); c.fill()
    c.set_source_rgb(*OUT); c.set_line_width(2)
    for i in range(6): c.move_to(134 + i * 6.4, 170); c.line_to(134 + i * 6.4, 182); c.stroke()
    # faux
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*OUT); c.set_line_width(12); c.move_to(240, 320); c.line_to(255, 20); c.stroke()
    c.set_source_rgb(0.35, 0.25, 0.15); c.set_line_width(7); c.move_to(240, 320); c.line_to(255, 20); c.stroke()
    c.move_to(255, 25); c.curve_to(200, 0, 130, 10, 90, 60); c.curve_to(140, 30, 200, 35, 252, 48); c.close_path()
    shade(c, 200, 30, 80, (0.85, 0.88, 0.92)); fill_outline(c, 3)
    coulure(c, 120, 40, 35, 3, t, 1); coulure(c, 165, 25, 22, 2.5, t + 1, 1.2)
    main_griffue(c, 235, 210, 0.7, 0.1, (0.85, 0.85, 0.8), t)

def vampire(c, tint, t):
    for s in (-1, 1):  # grand col
        c.move_to(150, 230); c.line_to(150 + s * 120, 160); c.line_to(150 + s * 100, 250); c.close_path()
        c.set_source_rgb(0.5, 0.0, 0.05); fill_outline(c, 3)
    body(c, (0.04, 0.03, 0.05), tint, 240, 228)
    visage(c, 150, 145, 50, 68, (0.93, 0.93, 0.96), menton=0.15)
    c.move_to(98, 130); c.curve_to(100, 60, 200, 60, 202, 130); c.line_to(150, 100); c.close_path()
    shade(c, 150, 90, 60, (0.05, 0.05, 0.08)); fill_outline(c, 3)
    for s in (-1, 1):
        oeil_manga(c, 150 + s * 21, 140, 0.8, (1, 0.05, 0.1), t, sens=-s, fente=True)
    ell(c, 150, 190, 22, 14 + 3 * math.sin(t * 2)); c.set_source_rgb(0.2, 0.0, 0.02); c.fill()
    c.set_source_rgb(1, 1, 1)
    for s in (-1, 1):
        c.move_to(150 + s * 16, 178); c.line_to(150 + s * 11, 202); c.line_to(150 + s * 6, 178); c.fill()
    flaq = [(140, 30), (160, 45), (150, 55)]
    for x, l in flaq: coulure(c, x, 200, l, 3.5, t + x, 0.9)
    splat(c, 120, 280, 18, 406)

def roi_fleaux(c, tint, t):
    """Le roi des fléaux : quatre yeux, marques noires, sourire cruel, kimono blanc."""
    aura(c, 150, 150, 125, (0.7, 0.0, 0.05), t, n=22, seed=2)
    body(c, (0.92, 0.9, 0.88), tint, 240, 228)
    c.move_to(110, 228); c.line_to(150, 290); c.line_to(190, 228); c.set_source_rgb(*OUT); c.set_line_width(5); c.stroke()
    visage(c, 150, 148, 56, 68, (0.92, 0.76, 0.66))
    pointes(c, 150, 108, 60, 44, 14, 28, (0.95, 0.5, 0.58), a0=math.pi * 0.9, a1=math.pi * 2.1, seed=15, t=t)
    for s in (-1, 1):
        oeil_manga(c, 150 + s * 22, 138, 0.9, (1, 0.05, 0.05), t, sens=-s, fente=True)
        oeil_manga(c, 150 + s * 30, 162, 0.6, (1, 0.05, 0.05), t + 2, sens=-s, fente=True)
    tatouages(c, [[(140, 95), (150, 108), (160, 95)], [(96, 128), (128, 120)], [(204, 128), (172, 120)],
                  [(98, 150), (118, 152)], [(202, 150), (182, 152)], [(150, 205), (150, 215)],
                  [(112, 186), (124, 196)], [(188, 186), (176, 196)]], w=5)
    sourire_dents(c, 150, 194, 34, 20, t, 12, courbe=0.8)
    # bouche sur la joue
    c.save(); c.translate(196, 182); c.rotate(-0.5); sourire_dents(c, 0, 0, 12, 8, t, 5); c.restore()
    flaque = [(135, 40), (150, 55), (168, 35)]
    for x, l in flaque: coulure(c, x, 205, l, 3.5, t + x, 0.9)
    main_griffue(c, 70, 290, 0.9, -0.3, (0.92, 0.76, 0.66), t)
    tatouages(c, [[(55, 290), (75, 280)], [(60, 305), (80, 296)]], w=4)

def fleau_coutures(c, tint, t):
    """Fléau au visage recousu, yeux vairons."""
    body(c, (0.08, 0.1, 0.15), tint, 230, 228)
    cheveux_longs(c, 150, 70, 62, 260, t, (0.35, 0.42, 0.55))
    visage(c, 150, 150, 52, 66, (0.82, 0.85, 0.88))
    c.move_to(98, 130); c.curve_to(110, 80, 150, 75, 200, 115); c.curve_to(170, 100, 130, 100, 98, 130)
    shade(c, 150, 100, 60, (0.35, 0.42, 0.55)); c.fill()
    # coutures
    c.set_source_rgb(0.15, 0.05, 0.08); c.set_line_width(2.5)
    for (x0, y0, x1, y1) in ((105, 120, 145, 215), (195, 110, 170, 200)):
        c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
        for k in range(8):
            u = k / 7; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            c.move_to(x - 6, y - 2); c.line_to(x + 6, y + 2); c.stroke()
            if k % 3 == 1: coulure(c, x, y + 2, 10 + k, 1.8, t + k, 1.3)
    c.save(); c.move_to(105, 120); c.line_to(145, 215); c.line_to(60, 215); c.line_to(60, 100); c.close_path(); c.clip()
    c.set_source_rgba(0.35, 0.3, 0.45, 0.35); c.paint(); c.restore()
    oeil_manga(c, 128, 142, 0.8, (0.3, 0.6, 1), t, sens=1)
    oeil_manga(c, 172, 142, 0.8, (0.6, 0.9, 1), t, sens=-1)
    sourire_dents(c, 150, 192, 34, 18, t, 12, courbe=0.9)

def demon_six_yeux(c, tint, t):
    body(c, (0.25, 0.05, 0.25), tint, 240, 228)
    cheveux_longs(c, 150, 55, 70, 300, t, (0.05, 0.02, 0.05))
    visage(c, 150, 150, 54, 70, (0.9, 0.75, 0.68))
    c.move_to(96, 120); c.curve_to(110, 70, 190, 70, 204, 120); c.line_to(150, 95); c.close_path(); c.set_source_rgb(0.05, 0.02, 0.05); c.fill()
    for row, (y, s) in enumerate(((120, 0.6), (145, 0.85), (172, 0.65))):
        for sd in (-1, 1):
            oeil_manga(c, 150 + sd * (24 + row * 2), y, s, (1, 0.8, 0.1), t + row, sens=-sd, fente=True)
    c.set_source_rgb(0.5, 0.0, 0.05); c.set_line_width(4)
    for sd in (-1, 1):  # marques de flammes
        c.move_to(150 + sd * 50, 105); c.curve_to(150 + sd * 30, 115, 150 + sd * 45, 135, 150 + sd * 30, 150); c.stroke()
    c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(135, 200); c.curve_to(145, 205, 155, 205, 165, 200); c.stroke()
    coulure(c, 150, 203, 40, 3, t, 1)
    # lame couverte d'yeux
    c.save(); c.translate(240, 320); c.rotate(-0.25)
    c.rectangle(-8, -300, 16, 300); c.set_source_rgb(0.4, 0.05, 0.25); fill_outline(c, 3)
    for k in range(5):
        oeil_manga(c, 0, -60 - k * 50, 0.35, (1, 0.8, 0.1), t + k, sang=False)
    c.restore()

def titan_souriant(c, tint, t):
    """Titan au sourire figé, yeux écarquillés."""
    body(c, (0.85, 0.65, 0.55), tint, 270, 235)
    c.set_source_rgba(0.5, 0.25, 0.2, 0.5); c.set_line_width(3)
    for s in (-1, 1):
        c.move_to(150 + s * 40, 260); c.curve_to(150 + s * 60, 280, 150 + s * 80, 290, 150 + s * 110, 300); c.stroke()
    c.move_to(80, 150); c.curve_to(75, 30, 225, 30, 220, 150); c.curve_to(218, 215, 185, 245, 150, 248)
    c.curve_to(115, 245, 82, 215, 80, 150); c.close_path(); shade(c, 150, 140, 110, (0.9, 0.72, 0.6)); fill_outline(c)
    c.move_to(78, 130); c.curve_to(80, 30, 220, 30, 222, 130); c.curve_to(200, 70, 160, 60, 150, 80)
    c.curve_to(140, 60, 100, 70, 78, 130); shade(c, 150, 70, 80, (0.95, 0.82, 0.45)); fill_outline(c, 3)
    for s in (-1, 1):
        ell(c, 150 + s * 32, 125, 22, 20); c.set_source_rgb(0.98, 0.97, 0.94); fill_outline(c, 3)
        c.set_source_rgb(0.25, 0.15, 0.08); c.arc(150 + s * 30 + 2 * math.sin(t), 125, 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0, 0, 0); c.arc(150 + s * 30 + 2 * math.sin(t), 125, 2.5, 0, 2 * math.pi); c.fill()
    c.move_to(140, 135); c.curve_to(145, 160, 140, 170, 150, 172); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    # sourire immense à lèvres serrées, dents visibles
    c.move_to(85, 180); c.curve_to(110, 225, 190, 225, 215, 180); c.curve_to(190, 200, 110, 200, 85, 180)
    c.set_source_rgb(0.98, 0.96, 0.9); fill_outline(c, 3)
    c.set_source_rgb(*OUT); c.set_line_width(1.5)
    for i in range(1, 14):
        x = 85 + i * 9.3; c.move_to(x, 190 + 8 * math.sin(math.pi * i / 14)); c.line_to(x, 205 + 8 * math.sin(math.pi * i / 14)); c.stroke()
    for x, l in ((120, 35), (175, 50)): coulure(c, x, 207, l, 4, t + x, 0.8)
    splat(c, 110, 290, 20, 407); splat(c, 205, 275, 14, 408)
    main_griffue(c, 225, 300, 1.3, 0.35, (0.85, 0.65, 0.55), t)

def clown(c, tint, t):
    for s in (-1, 1):
        for k in range(4):
            ell(c, 150 + s * (70 + k * 6), 110 + k * 22, 26, 22); shade(c, 150 + s * 75, 120, 30, (0.85, 0.2, 0.1)); fill_outline(c, 3)
    body(c, (0.9, 0.88, 0.85), tint, 230, 228)
    for i in range(5):
        ell(c, 150 + (i - 2) * 30, 238, 18, 12); c.set_source_rgb(0.85, 0.1, 0.1) if i % 2 else c.set_source_rgb(0.95, 0.95, 0.95); fill_outline(c, 2)
    visage(c, 150, 140, 58, 74, (0.97, 0.96, 0.95))
    for s in (-1, 1):
        c.move_to(150 + s * 22, 100); c.line_to(150 + s * 26, 120); c.line_to(150 + s * 22, 165); c.line_to(150 + s * 18, 120); c.close_path()
        c.set_source_rgb(0.6, 0.05, 0.1); c.fill()
        oeil_manga(c, 150 + s * 22, 128, 0.8, (1, 0.85, 0.1), t, sens=-s)
    glow(c, 150, 158, 16, (1, 0.1, 0.1), 0.5); c.set_source_rgb(0.9, 0.05, 0.05); c.arc(150, 158, 11, 0, 2 * math.pi); fill_outline(c, 3)
    c.move_to(100, 170); c.curve_to(110, 230, 190, 230, 200, 170); c.curve_to(180, 205, 120, 205, 100, 170)
    c.set_source_rgb(0.8, 0.05, 0.1); c.fill()
    sourire_dents(c, 150, 188, 34, 20, t, 12)
    for x, l in ((130, 40), (170, 30)): coulure(c, x, 205, l, 3.5, t + x, 1)
    # ballon rouge
    c.set_source_rgb(*OUT); c.set_line_width(1.5); c.move_to(250, 320); c.line_to(255, 95); c.stroke()
    bx = 255 + 5 * math.sin(t); glow(c, bx, 70, 40, (1, 0.1, 0.1), 0.4)
    ell(c, bx, 70, 24, 28); shade(c, bx, 70, 28, (0.9, 0.05, 0.08)); fill_outline(c, 3)

def nonne(c, tint, t):
    c.move_to(60, 320); c.curve_to(50, 120, 100, 35, 150, 35); c.curve_to(200, 35, 250, 120, 240, 320); c.close_path()
    shade(c, 150, 120, 120, (0.05, 0.05, 0.06)); fill_outline(c)
    c.move_to(95, 140); c.curve_to(95, 70, 205, 70, 205, 140); c.line_to(205, 230); c.line_to(95, 230); c.close_path()
    c.set_source_rgb(0.92, 0.92, 0.9); fill_outline(c, 3)
    visage(c, 150, 150, 46, 62, (0.85, 0.85, 0.82), menton=0.4)
    for s in (-1, 1):
        ell(c, 150 + s * 19, 138, 13, 15); c.set_source_rgb(0.01, 0.01, 0.01); c.fill()
        glow_eye(c, 150 + s * 19, 140, 4, (1, 0.9, 0.5), t, s)
        veines(c, 150 + s * 19, 150, math.pi / 2 + s * 0.4, 14, 409 + s, col=(0.2, 0.15, 0.2), a=0.8, w=2, depth=3)
    ell(c, 150, 186, 18, 12 + 2 * math.sin(t * 2)); c.set_source_rgb(0.05, 0.0, 0.02); c.fill()
    c.set_source_rgb(0.95, 0.92, 0.8)
    for i in range(6):
        x = 136 + i * 5.5; c.move_to(x, 177); c.line_to(x + 2.5, 186); c.line_to(x + 5, 177); c.fill()
    coulure(c, 145, 197, 40, 3.5, t, 0.9); coulure(c, 158, 196, 25, 3, t + 1, 1.1)
    # croix renversée
    glow(c, 150, 275, 40, (1, 0.2, 0.2), 0.6)
    c.set_source_rgb(0.85, 0.75, 0.4); c.rectangle(146, 245, 8, 60); c.fill(); c.rectangle(132, 285, 36, 8); c.fill()

def renard_neuf_queues(c, tint, t):
    for i in range(9):  # queues
        a = math.pi + (i + 0.5) * math.pi / 9 + 0.08 * math.sin(t * 2 + i)
        c.move_to(150, 230)
        c.curve_to(150 + 120 * math.cos(a), 230 + 80 * math.sin(a), 150 + 160 * math.cos(a + 0.2), 230 + 180 * math.sin(a + 0.2),
                   150 + 150 * math.cos(a + 0.4), 230 + 200 * math.sin(a + 0.4))
        c.set_source_rgb(*OUT); c.set_line_width(30); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve()
        c.set_source_rgb(0.85, 0.25, 0.05); c.set_line_width(24); c.stroke()
    body(c, (0.85, 0.3, 0.05), tint, 250, 235)
    # tête de renard
    c.move_to(150, 230); c.curve_to(95, 220, 70, 170, 75, 120); c.line_to(60, 40); c.line_to(115, 85)
    c.curve_to(135, 78, 165, 78, 185, 85); c.line_to(240, 40); c.line_to(225, 120); c.curve_to(230, 170, 205, 220, 150, 230)
    c.close_path(); shade(c, 150, 130, 110, (0.92, 0.35, 0.06)); fill_outline(c)
    c.set_source_rgb(0.3, 0.02, 0.02)
    for s in (-1, 1):
        c.move_to(150 + s * 75, 55); c.line_to(150 + s * 50, 95); c.line_to(150 + s * 62, 92); c.close_path(); c.fill()
        c.save(); c.translate(150 + s * 32, 130); c.rotate(s * 0.4)
        ell(c, 0, 0, 22, 11); c.restore(); c.set_source_rgb(0.98, 0.9, 0.3); c.fill()
        glow(c, 150 + s * 32, 130, 30, (1, 0.6, 0.1), 0.7)
        c.set_source_rgb(0, 0, 0); ell(c, 150 + s * 32, 130, 2.5, 10); c.fill()
        c.set_source_rgb(0.05, 0.0, 0.0); c.set_line_width(5)
        c.move_to(150 + s * 15, 115); c.line_to(150 + s * 55, 112); c.stroke()
    # gueule ouverte
    gap = 18 + 6 * math.sin(t * 2)
    c.move_to(95, 170); c.curve_to(120, 175 + gap, 180, 175 + gap, 205, 170); c.curve_to(180, 195 + gap * 1.5, 120, 195 + gap * 1.5, 95, 170)
    c.set_source_rgb(0.2, 0.0, 0.02); c.fill()
    c.set_source_rgb(0.97, 0.95, 0.85)
    for i in range(9):
        x = 102 + i * 11; c.move_to(x, 172); c.line_to(x + 5, 190); c.line_to(x + 10, 172); c.fill()
    for x, l in ((120, 40), (150, 55), (180, 35)): coulure(c, x, 200 + gap, l, 4, t + x, 1)

def araignee(c, tint, t):
    for s in (-1, 1):
        for k in range(4):
            a = -0.9 + k * 0.45 + 0.08 * math.sin(t * 4 + k)
            x1, y1 = 150 + s * 70, 210 + k * 10
            x2, y2 = 150 + s * (130 + k * 5), 150 + k * 40 - 70 * math.cos(a)
            x3, y3 = 150 + s * (150 - k * 4), 320
            c.move_to(x1, y1); c.line_to(x2, y2); c.line_to(x3, y3)
            c.set_source_rgb(*OUT); c.set_line_width(10); c.stroke_preserve()
            c.set_source_rgb(0.18, 0.1, 0.22); c.set_line_width(6); c.stroke()
    body(c, (0.2, 0.1, 0.25), tint, 200, 228)
    cheveux_longs(c, 150, 60, 66, 280, t, (0.03, 0.01, 0.04))
    visage(c, 150, 148, 48, 64, (0.9, 0.85, 0.9))
    for (x, y, s) in ((132, 138, 0.7), (168, 138, 0.7), (140, 118, 0.4), (160, 118, 0.4), (124, 120, 0.3), (176, 120, 0.3)):
        ell(c, x, y, 9 * s / 0.7, 9 * s / 0.7); c.set_source_rgb(0.02, 0.0, 0.02); c.fill()
        glow(c, x, y, 10 * s / 0.7, (0.8, 0.1, 0.9), 0.8)
        c.set_source_rgb(1, 0.6, 1); c.arc(x - 2, y - 2, 2 * s / 0.7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.1, 0.0, 0.05)
    for s in (-1, 1):  # chélicères
        c.move_to(150 + s * 6, 178); c.curve_to(150 + s * 16, 190, 150 + s * 14, 205, 150 + s * 6, 212); c.line_to(150 + s * 4, 180); c.fill()
    coulure(c, 150, 200, 40, 3, t, 1)


# =========================================================== CATALOGUE
BLEUE_PLUS = [
    ("LE NINJA RENARD", 4, ninja_renard, scene_village, (1, 0.45, 0.15)),
    ("LE PIRATE AU CHAPEAU DE PAILLE", 4, pirate_paille, scene_navire, (0.85, 0.9, 1)),
    ("LE SORCIER AUX YEUX BANDÉS", 4, sorcier_bande, scene_domaine, (0.45, 0.8, 1)),
    ("LE GARÇON MAUDIT", 4, garcon_maudit, scene_ecole, (1, 0.3, 0.35)),
    ("LE POURFENDEUR", 4, pourfendeur, scene_foret_bambou, (0.6, 1, 0.7)),
    ("LA GOULE", 4, goule, scene_ghoul, (1, 0.25, 0.25)),
    ("LA FAUCHEUSE", 3, faucheuse, scene_cimetiere, (0.6, 0.85, 1)),
    ("LE VAMPIRE", 3, vampire, scene_chateau, (1, 0.3, 0.35)),
]
ROUGE_PLUS = [
    ("LE ROI DES FLÉAUX", 4, roi_fleaux, scene_temple, (1, 0.2, 0.2)),
    ("LE FLÉAU RECOUSU", 4, fleau_coutures, scene_ruelle_bleue, (0.6, 0.8, 1)),
    ("LE DÉMON AUX SIX YEUX", 4, demon_six_yeux, scene_lune_rouge, (1, 0.75, 0.2)),
    ("LE TITAN SOURIANT", 4, titan_souriant, scene_murs, (1, 0.75, 0.45)),
    ("LE CLOWN", 3, clown, scene_cirque, (1, 0.75, 0.35)),
    ("LA NONNE", 3, nonne, scene_chapelle, (1, 0.4, 0.35)),
    ("LE RENARD À NEUF QUEUES", 4, renard_neuf_queues, scene_foret_rouge, (1, 0.55, 0.15)),
    ("L'ARAIGNÉE", 3, araignee, scene_toiles, (0.85, 0.4, 1)),
]
