"""Nouvelles formes de cartes.
- Roue rouge (cauchemars) : CERCUEIL en bois sombre, liseré doré, clous, sceau de cire, sang.
- Roue bleue (sauveurs) : VITRAIL gothique (arche en ogive), pierre à crochets, médaillon, lumière de vitrail.
- Les deux : banderole débordante avec le nom, étoiles, reflet qui balaie le liseré.
"""
import math, random
import cairo
from personnages import OUT, shade, fill_outline, glow, mix
from fx import carte_fx, splat, coulure
from typo import texte_simple, nom_carte, GOTH, METAL
from cartes import CARD_W, CARD_H, etoile

W, H = CARD_W, CARD_H


# ------------------------------------------------------------- silhouettes
def cercueil(c, x, y, w, h):
    pts = ((0.24, 0), (0.76, 0), (1, 0.2), (0.78, 1), (0.22, 1), (0, 0.2))
    c.new_sub_path()
    for i, (u, v) in enumerate(pts):
        (c.line_to if i else c.move_to)(x + u * w, y + v * h)
    c.close_path()

def ogive(c, x, y, w, h):
    """Arche gothique en tiers-point (deux arcs de rayon w qui se rejoignent en pointe)."""
    r = w; ya = y + w * math.sin(math.pi / 3)
    c.new_sub_path(); c.move_to(x, y + h); c.line_to(x, ya)
    c.arc(x + w, ya, r, math.pi, 4 * math.pi / 3)
    c.arc(x, ya, r, 5 * math.pi / 3, 2 * math.pi)
    c.line_to(x + w, y + h); c.close_path()

def forme(c, rouge, x, y, w, h):
    (cercueil if rouge else ogive)(c, x, y, w, h)


# ------------------------------------------------------------------ décor
def fibres_bois(c, rnd):
    c.set_line_width(1.2)
    for _ in range(26):
        x = rnd.uniform(-10, W + 10); c.move_to(x, 0)
        for yy in range(0, H + 1, 40):
            c.line_to(x + 4 * math.sin(yy * 0.03 + x), yy)
        c.set_source_rgba(0, 0, 0, rnd.uniform(0.15, 0.35)); c.stroke()

def crochets(c, t):
    """Petits fleurons de pierre le long de l'ogive."""
    w = W + 12; x0, y0 = -6, -10; ya = y0 + w * math.sin(math.pi / 3)
    for side in (-1, 1):
        cx = x0 + w if side < 0 else x0
        for k in range(1, 7):
            a = (math.pi + k * (math.pi / 3) / 7) if side < 0 else (5 * math.pi / 3 + (7 - k) * (math.pi / 3) / 7)
            px, py = cx + w * math.cos(a), ya + w * math.sin(a)
            n = (math.cos(a), math.sin(a))
            if side > 0: n = (math.cos(a), math.sin(a))
            c.save(); c.translate(px, py); c.rotate(math.atan2(n[1], n[0]))
            c.move_to(0, -6); c.curve_to(10, -8, 16, -2, 14, 4); c.curve_to(8, 2, 4, 4, 0, 6); c.close_path()
            shade(c, 6, 0, 10, (0.7, 0.75, 0.85)); fill_outline(c, 2); c.restore()

def sceau_cire(c, x, y, num, t):
    rnd = random.Random(num * 3)
    c.new_path()
    for i in range(24):
        a = i * 2 * math.pi / 24; r = 25 + rnd.uniform(-3, 3)
        (c.line_to if i else c.move_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); shade(c, x, y, 28, (0.6, 0.03, 0.05)); fill_outline(c, 2.5)
    c.set_source_rgba(0.25, 0.0, 0.02, 0.7); c.set_line_width(2.5); c.arc(x, y, 17, 0, 2 * math.pi); c.stroke()
    for k in range(2):  # cire qui coule
        coulure(c, x - 10 + k * 18, y + 18, 10 + 6 * k, 4)
    c.set_source_rgba(1, 0.6, 0.6, 0.45); c.arc(x - 9, y - 9, 5, 0, 2 * math.pi); c.fill()
    texte_simple(c, f"{num:02d}", x, y + 1, 21, font=METAL, fill=(1, 0.85, 0.8), sw=3, contour=(0.2, 0, 0.02))

def medaillon(c, x, y, num, t, col):
    rot = t * 0.6
    c.new_path()
    for i in range(24):
        a = rot + i * math.pi / 12; r = 30 if i % 2 == 0 else 22
        (c.line_to if i else c.move_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); shade(c, x, y, 30, (0.85, 0.88, 0.95)); fill_outline(c, 2.5)
    glow(c, x, y, 34, col, 0.5)
    c.arc(x, y, 18, 0, 2 * math.pi); shade(c, x, y, 18, mix(col, (0, 0, 0.1), 0.35)); fill_outline(c, 2.5)
    texte_simple(c, f"{num:02d}", x, y + 1, 21, font=METAL, fill=(1, 1, 1), sw=3)

def banderole(c, y, nom, rouge, t):
    """Banderole avec queues fourchues repliées derrière ; ondule légèrement."""
    tissu = (0.55, 0.04, 0.06) if rouge else (0.88, 0.84, 0.72)
    sombre = mix(tissu, (0, 0, 0), 0.5)
    ond = 2.5 * math.sin(t * 2)
    for s in (-1, 1):  # queues
        xa = W / 2 + s * (W / 2 + 4); xb = W / 2 + s * (W / 2 + 34)
        c.move_to(xa, y - 10); c.line_to(xb, y - 4 + ond); c.line_to(xb - s * 12, y + 12 + ond)
        c.line_to(xb, y + 28 + ond); c.line_to(xa, y + 30); c.close_path()
        shade(c, xb, y + 10, 30, sombre); fill_outline(c, 3)
        c.move_to(xa, y + 30); c.line_to(xa - s * 14, y + 22); c.line_to(xa - s * 14, y + 40); c.close_path()
        c.set_source_rgb(*mix(sombre, (0, 0, 0), 0.4)); fill_outline(c, 2)
    x0, x1 = -10, W + 10
    c.move_to(x0, y - 22); c.curve_to(W * 0.3, y - 30 + ond, W * 0.7, y - 30 - ond, x1, y - 22)
    c.line_to(x1, y + 22); c.curve_to(W * 0.7, y + 14 - ond, W * 0.3, y + 14 + ond, x0, y + 22); c.close_path()
    g = cairo.LinearGradient(0, y - 30, 0, y + 22)
    g.add_color_stop_rgb(0, *[min(1, v * 1.25) for v in tissu]); g.add_color_stop_rgb(1, *[v * 0.7 for v in tissu])
    c.set_source(g); fill_outline(c, 3.5)
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(2)
    c.move_to(x0 + 6, y - 16); c.curve_to(W * 0.3, y - 24 + ond, W * 0.7, y - 24 - ond, x1 - 6, y - 16); c.stroke()
    col = (0.98, 0.9, 0.75) if rouge else (0.12, 0.08, 0.06)
    texte_simple(c, nom_carte(nom), W / 2, y - 5, 30, font=GOTH, fill=col, sw=4 if rouge else 0, maxw=W - 10)


# ------------------------------------------------------------------ carte
def carte(c, perso, idx, roue_col, t, actif=1.0):
    nom, etoiles, draw, decor, teinte = perso
    rouge = roue_col[0] > roue_col[2]
    or_ = (0.95, 0.75, 0.3) if etoiles >= 4 else (0.78, 0.8, 0.85)
    rnd = random.Random(idx * 11 + 1)
    ox, oy, ow, oh = (-8, -2, W + 16, H - 30) if rouge else (-6, -10, W + 12, H - 22)
    ix, iy, iw, ih = (ox + 18, oy + 16, ow - 36, oh - 30) if rouge else (ox + 18, oy + 26, ow - 36, oh - 30)
    c.save()

    # 1. halo / lumière derrière la carte
    if not rouge:
        for k in range(10):  # rayons de vitrail
            a = -math.pi / 2 + (k - 4.5) * 0.22 + 0.05 * math.sin(t + k)
            c.move_to(W / 2, 60); c.line_to(W / 2 + 190 * math.cos(a - 0.04), 60 + 190 * math.sin(a - 0.04))
            c.line_to(W / 2 + 190 * math.cos(a + 0.04), 60 + 190 * math.sin(a + 0.04)); c.close_path()
        g = cairo.RadialGradient(W / 2, 60, 10, W / 2, 60, 190)
        g.add_color_stop_rgba(0, *teinte, 0.22 + 0.06 * math.sin(t * 2)); g.add_color_stop_rgba(1, *teinte, 0)
        c.set_source(g); c.fill()
        crochets(c, t)

    # 1b. épaisseur de la carte (tranche en relief) + ombre portée douce
    for k, a in ((16, 0.10), (11, 0.16), (7, 0.25)):
        c.save(); c.translate(k * 0.5, k); forme(c, rouge, ox - k * 0.3, oy, ow + k * 0.6, oh); c.restore()
        c.set_source_rgba(0, 0, 0, a); c.fill()
    for k in range(6, 0, -1):
        c.save(); c.translate(0, k); forme(c, rouge, ox, oy, ow, oh); c.restore()
        c.set_source_rgb(*((0.09, 0.03, 0.02) if rouge else (0.16, 0.17, 0.22))); c.fill()

    # 2. cadre extérieur : bois de cercueil ou pierre
    forme(c, rouge, ox, oy, ow, oh)
    g = cairo.LinearGradient(0, 0, W, H)
    if rouge:
        g.add_color_stop_rgb(0, 0.3, 0.1, 0.07); g.add_color_stop_rgb(0.5, 0.12, 0.03, 0.03); g.add_color_stop_rgb(1, 0.22, 0.07, 0.05)
    else:
        g.add_color_stop_rgb(0, 0.62, 0.66, 0.75); g.add_color_stop_rgb(0.5, 0.3, 0.33, 0.42); g.add_color_stop_rgb(1, 0.55, 0.6, 0.7)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    if rouge: fibres_bois(c, rnd)
    else:
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(1.5)  # joints de pierre
        for yy in range(30, H, 34):
            c.move_to(-10, yy); c.line_to(W + 10, yy); c.stroke()
    c.restore()
    # biseau : arête éclairée en haut à gauche, sombre en bas à droite
    c.save(); forme(c, rouge, ox, oy, ow, oh); c.clip()
    for dx, dy, col_b in ((-3, -3, (1, 1, 1, 0.28 if not rouge else 0.16)), (3, 3, (0, 0, 0, 0.45))):
        c.save(); c.translate(-dx, -dy); forme(c, rouge, ox, oy, ow, oh); c.restore()
        c.set_source_rgba(*col_b); c.set_line_width(7); c.stroke()
    c.restore()
    forme(c, rouge, ox, oy, ow, oh); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke()

    # 3. liseré doré / argent
    forme(c, rouge, ix - 6, iy - 6, iw + 12, ih + 12)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, *[min(1, v * 1.2) for v in or_]); g.add_color_stop_rgb(0.5, *[v * 0.5 for v in or_]); g.add_color_stop_rgb(1, *or_)
    c.set_source(g); c.fill()

    # 4. fenêtre : décor + personnage + effets
    forme(c, rouge, ix, iy, iw, ih); c.save(); c.clip()
    surf = carte_fx(draw, teinte, t, idx, bg_fn=decor, spray=1, dark=0.85, light=0.6, bloom=0.55)
    s = max(iw / 300, ih / 320)
    c.translate(ix + (iw - 300 * s) / 2, iy + (ih - 320 * s) * (0.2 if rouge else 0.6)); c.scale(s, s)
    c.set_source_surface(surf); c.paint()
    c.restore()
    if not rouge:  # plombs du vitrail : seulement dans la pointe de l'ogive, au-dessus des têtes
        c.save(); forme(c, False, ix, iy, iw, ih); c.rectangle(0, iy, W, 58); c.clip()
        c.new_path(); forme(c, False, ix, iy, iw, ih); c.clip()
        c.set_source_rgba(0.04, 0.04, 0.07, 0.6); c.set_line_width(2.5)
        for k in (-2, -1, 0, 1, 2):
            c.move_to(W / 2, iy); c.line_to(W / 2 + k * 40, iy + 58); c.stroke()
        c.move_to(ix, iy + 58); c.line_to(ix + iw, iy + 58); c.stroke()
        for k, col in enumerate(((0.9, 0.2, 0.25), (0.3, 0.6, 1), (1, 0.85, 0.3), (0.3, 0.6, 1))):
            c.move_to(W / 2, iy); c.line_to(W / 2 + (k - 2) * 40, iy + 58); c.line_to(W / 2 + (k - 1) * 40, iy + 58); c.close_path()
            c.set_source_rgba(*col, 0.28 + 0.08 * math.sin(t * 2 + k)); c.fill()
        c.restore()
    # reflet de vitre : grande diagonale douce + lueur qui suit la lumière
    c.save(); forme(c, rouge, ix, iy, iw, ih); c.clip()
    gx = ix + iw * (0.25 + 0.1 * math.sin(t * 0.5 + idx))
    g = cairo.LinearGradient(gx - 70, iy, gx + 40, iy + 90)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.13)
    g.add_color_stop_rgba(0.6, 1, 1, 1, 0.05); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.paint()
    g = cairo.LinearGradient(0, iy + ih * 0.55, 0, iy + ih)  # pied de la fenêtre dans l'ombre
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(g); c.paint()
    c.restore()
    for k, a in ((12, 0.4), (5, 0.55)):  # ombre intérieure
        forme(c, rouge, ix, iy, iw, ih); c.set_source_rgba(0, 0, 0, a); c.set_line_width(k); c.stroke()
    forme(c, rouge, ix, iy, iw, ih); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()

    # 4b. vitre fissurée (une carte sur trois)
    if idx % 3 == 0:
        fx0, fy0 = ix + rnd.uniform(40, iw - 40), iy + rnd.uniform(80, 170)
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(1.4)
        for k in range(7):
            a = k * 2 * math.pi / 7 + rnd.uniform(-0.3, 0.3); x, y = fx0, fy0; c.move_to(x, y)
            for _ in range(3):
                a += rnd.uniform(-0.4, 0.4); L = rnd.uniform(20, 45); x += L * math.cos(a); y += L * math.sin(a); c.line_to(x, y)
            c.stroke()
        for r in (10, 22): c.arc(fx0, fy0, r, 0, 2 * math.pi); c.stroke()

    # 5. reflet qui balaie le liseré
    ph = ((t * 0.35 + idx * 0.13) % 1.6) - 0.3
    c.save(); forme(c, rouge, ix - 6, iy - 6, iw + 12, ih + 12); forme(c, rouge, ix, iy, iw, ih)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
    sx0 = ph * (W + H)
    g = cairo.LinearGradient(sx0 - 60, 0, sx0 + 60, 120)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.9, 0.9); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.paint(); c.restore()

    # 6. clous du cercueil
    if rouge:
        for (u, v) in ((0.24, 0), (0.76, 0), (1, 0.2), (0.78, 1), (0.22, 1), (0, 0.2), (0.5, 0)):
            x, y = ox + u * ow + (8 if u < 0.5 else -8 if u > 0.5 else 0), oy + v * oh + (8 if v < 0.5 else -8)
            c.arc(x, y, 5, 0, 2 * math.pi); shade(c, x, y, 5, (0.75, 0.7, 0.6)); fill_outline(c, 1.5)
            c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(1.2); c.move_to(x - 3, y); c.line_to(x + 3, y); c.stroke()

    # 7. étoiles
    sy = oy + oh - 70
    for i in range(etoiles):
        x = W / 2 + (i - (etoiles - 1) / 2) * 24
        etoile(c, x, sy, 10); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke_preserve()
        c.set_source_rgb(1, 0.82, 0.3); c.fill()

    # 8. sang
    nb = 6 if rouge else 2
    for k in range(nb):
        if rouge:
            u = rnd.choice([rnd.uniform(0.26, 0.74), rnd.uniform(0.02, 0.2)])
            x = ox + (u if u > 0.25 else 0.24 - (0.2 - u) * 1.2) * ow
            y = oy + (0 if u > 0.25 else (0.2 - (u / 0.2) * 0.2 + 0.02) * oh) + 4
        else:
            side = rnd.choice((-1, 1)); a = (5 * math.pi / 3 + rnd.uniform(0.25, 0.85) * math.pi / 3) if side > 0 else (math.pi + rnd.uniform(0.15, 0.75) * math.pi / 3)
            cxo = ox if side > 0 else ox + ow; ya = oy + ow * math.sin(math.pi / 3)
            x, y = cxo + (ow - 3) * math.cos(a), ya + (ow - 3) * math.sin(a)
        L = rnd.uniform(25, 75) * (1 + 0.35 * math.sin(t * rnd.uniform(0.6, 1.2) + k))
        coulure(c, x, y, L, rnd.uniform(2.5, 4.5))
        if rnd.random() < 0.5: splat(c, x, y, rnd.uniform(6, 10), idx * 100 + k)

    # 9. banderole + numéro
    banderole(c, oy + oh + 2, nom, rouge, t + idx)
    if rouge: sceau_cire(c, W / 2, oy + 14, idx + 1, t)
    else: medaillon(c, W / 2, oy + 8, idx + 1, t, roue_col)
    c.restore()

    # 10. cartes non sélectionnées assombries
    if actif < 1:
        forme(c, rouge, ox, oy, ow, oh); c.rectangle(-12, oy + oh - 30, W + 24, 70)
        c.set_source_rgba(0, 0, 0, 1 - actif); c.fill()


def planche(path, liste, roue_col, t=0.8):
    M = 60
    rows = (len(liste) + 3) // 4
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4 * (W + M) + M, rows * (H + M + 30) + M)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, surf.get_height())
    g.add_color_stop_rgb(0, *[v * 0.5 for v in roue_col]); g.add_color_stop_rgb(1, *[v * 0.15 for v in roue_col])
    c.set_source(g); c.paint()
    for i, p in enumerate(liste):
        c.save(); c.translate(M + (i % 4) * (W + M), M + 30 + (i // 4) * (H + M + 30))
        carte(c, p, i, roue_col, t + i); c.restore()
    surf.write_to_png(path)


if __name__ == "__main__":
    import sys
    import cartes as K
    from anime import BLEUE_PLUS, ROUGE_PLUS
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    from noms import renommer
    planche(f"{d}/cartes_bleues.png", renommer(K.BLEUE + BLEUE_PLUS), (0.25, 0.55, 1))
    planche(f"{d}/cartes_rouges.png", renommer(K.ROUGE + ROUGE_PLUS), (0.9, 0.15, 0.2))
