"""Animations au moment où une carte est choisie :
halo coloré, griffures rouges, crânes qui surgissent, étincelles, étiquette « 09 - NOM », titre final mixte."""
import math, random
import cairo
from personnages import OUT
from fx import splat
from formes import forme
from typo import chemin
from cartes import CARD_W as W, CARD_H as H

ANTON = "Anton"


def ease(t):
    t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

def back_out(t, s=2.4):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1


def _silhouette(c, rouge):
    if rouge: forme(c, True, -8, -2, W + 16, H - 30)
    else: forme(c, False, -6, -10, W + 12, H - 22)


def halo_carte(c, rouge, col, k, t):
    """Halo lumineux autour de la carte choisie (repère local de la carte)."""
    if k <= 0: return
    pul = 0.75 + 0.25 * math.sin(t * 7)
    c.save(); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, a in ((70, 0.10), (46, 0.18), (26, 0.3), (12, 0.55)):
        _silhouette(c, rouge); c.set_source_rgba(*col, a * k * pul); c.set_line_width(lw); c.stroke()
    c.restore()


def liseré(c, rouge, col, k, t):
    """Contour lumineux par-dessus la carte."""
    if k <= 0: return
    _silhouette(c, rouge)
    c.set_source_rgba(*[min(1, v + 0.35) for v in col], 0.9 * k * (0.7 + 0.3 * math.sin(t * 9))); c.set_line_width(4); c.stroke()


def griffes(c, choc, t, debut=0.15):
    """Trois griffures rouges qui lacèrent la carte, puis restent incandescentes."""
    for n in range(3):
        p = ease((choc - debut - n * 0.07) / 0.16)
        if p <= 0: continue
        off = (n - 1) * 42
        x0, y0, x1, y1 = W * 0.88 + off, H * 0.08 + off * 0.3, W * 0.12 + off, H * 0.66 + off * 0.3
        mx, my = (x0 + x1) / 2 + 18, (y0 + y1) / 2 - 10
        def pt(u):
            return ((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1)
        N = 24; pts = [pt(p * i / N) for i in range(N + 1)]
        a = 1.0 if choc < debut + 0.6 else 0.75 + 0.25 * math.sin(t * 6 + n)
        for lw, col, al in ((34, (1, 0.0, 0.05), 0.18), (20, (1, 0.05, 0.1), 0.45), (11, (1, 0.15, 0.15), 1), (4, (1, 0.85, 0.8), 1)):
            c.new_path()
            for i, (x, y) in enumerate(pts):
                (c.line_to if i else c.move_to)(x, y)
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*col, al * a)
            # griffure effilée : plus fine aux extrémités
            c.set_line_width(lw * (0.55 + 0.45 * math.sin(math.pi * min(1, p)))); c.stroke()
        if p >= 1:
            splat(c, x1, y1, 7, 900 + n, 0.9)
    # flash blanc au moment de l'impact
    fl = 1 - min(1, max(0, (choc - debut) / 0.15))
    if 0 < fl < 1:
        _silhouette(c, True); c.set_source_rgba(1, 0.9, 0.9, 0.55 * fl); c.fill()


def crane(c, x, y, s, t, k, ph=0.0):
    """Crâne rouge brillant qui surgit (k = progression de l'apparition)."""
    if k <= 0: return
    sc = s * back_out(k)
    y += 6 * math.sin(t * 3 + ph)
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(t * 2 + ph)); c.scale(sc, sc)
    g = cairo.RadialGradient(0, 0, 5, 0, 0, 70)
    g.add_color_stop_rgba(0, 1, 0.1, 0.1, 0.6); g.add_color_stop_rgba(1, 1, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, 70, 0, 2 * math.pi); c.fill()
    # mâchoire
    c.move_to(-20, 14); c.line_to(20, 14); c.line_to(18, 36); c.curve_to(10, 42, -10, 42, -18, 36); c.close_path()
    gg = cairo.LinearGradient(0, 14, 0, 42); gg.add_color_stop_rgb(0, 0.95, 0.2, 0.2); gg.add_color_stop_rgb(1, 0.5, 0.0, 0.03)
    c.set_source(gg); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3.5); c.stroke()
    # crâne
    c.move_to(-30, 18); c.curve_to(-40, -10, -30, -36, 0, -36); c.curve_to(30, -36, 40, -10, 30, 18)
    c.curve_to(20, 26, -20, 26, -30, 18); c.close_path()
    gg = cairo.RadialGradient(-10, -18, 4, 0, 0, 45)
    gg.add_color_stop_rgb(0, 1, 0.55, 0.5); gg.add_color_stop_rgb(0.5, 0.95, 0.15, 0.15); gg.add_color_stop_rgb(1, 0.5, 0.0, 0.03)
    c.set_source(gg); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3.5); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.55); c.arc(-14, -24, 6, 0, 2 * math.pi); c.fill()
    for sx in (-1, 1):  # orbites
        c.save(); c.translate(sx * 13, -2); c.rotate(sx * 0.25); c.scale(11, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.05, 0.0, 0.0); c.fill()
        c.set_source_rgba(1, 1, 1, 0.85); c.arc(sx * 13 - 3, -5, 3, 0, 2 * math.pi); c.fill()
    c.move_to(0, 8); c.line_to(-5, 16); c.line_to(5, 16); c.close_path(); c.set_source_rgb(0.05, 0, 0); c.fill()
    c.rectangle(-14, 22, 28, 12); c.set_source_rgb(0.98, 0.95, 0.9); c.fill()
    c.set_source_rgb(*OUT); c.set_line_width(1.8)
    for i in range(1, 5):
        c.move_to(-14 + i * 5.6, 22); c.line_to(-14 + i * 5.6, 34); c.stroke()
    c.set_line_width(2.5); c.move_to(18, -30); c.line_to(10, -18); c.line_to(16, -10); c.stroke()  # fêlure
    c.restore()


def etincelles(c, cx, cy, choc, t, col):
    """Étincelles sacrées qui jaillissent puis scintillent autour de la carte choisie (repère global)."""
    rnd = random.Random(5)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(150, 260); sp = rnd.uniform(0.6, 1.2)
        k = ease(choc * sp / 0.6)
        x = cx + math.cos(a) * d * k; y = cy + math.sin(a) * d * k * 1.25 - choc * 30 * sp
        tw = max(0, math.sin(t * rnd.uniform(4, 8) + i)) ** 2
        r = (6 + 10 * tw) * (1 if choc > 0.1 else choc / 0.1)
        g = cairo.RadialGradient(x, y, 0, x, y, r * 2.5)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.9); g.add_color_stop_rgba(0.3, *col, 0.5); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(x, y, r * 2.5, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(1.6)
        c.move_to(x - r, y); c.line_to(x + r, y); c.move_to(x, y - r); c.line_to(x, y + r); c.stroke()


def ligne_mixte(c, parts, x, y, size, maxw, scale=1.0, sw=10):
    """Texte sur une ligne en plusieurs couleurs : parts = [(texte, couleur, halo)]."""
    c.save(); c.translate(x, y); c.scale(scale, scale)
    c.select_font_face(ANTON); c.set_font_size(size)
    largeurs = [c.text_extents(s).x_advance for s, _, _ in parts]
    tot = sum(largeurs)
    if tot > maxw:
        size *= maxw / tot; c.set_font_size(size); largeurs = [w * maxw / tot for w in largeurs]; tot = maxw
    e = c.text_extents("".join(p[0] for p in parts))
    xx = -tot / 2; chemins = []
    for (s, col, halo), w in zip(parts, largeurs):
        c.new_path(); c.move_to(xx, -e.y_bearing - e.height / 2); c.text_path(s)
        chemins.append((c.copy_path(), col, halo)); xx += w
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for p, col, halo in chemins:
        if halo:
            for lw, a in ((30, 0.1), (18, 0.2)):
                c.new_path(); c.append_path(p); c.set_source_rgba(*halo, a); c.set_line_width(lw + sw); c.stroke()
    for p, col, halo in chemins:
        c.new_path(); c.append_path(p); c.set_source_rgb(0, 0, 0); c.set_line_width(sw); c.stroke()
    for p, col, halo in chemins:
        c.new_path(); c.append_path(p); c.set_source_rgb(*col); c.fill()
    c.restore()
