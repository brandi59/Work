"""Typographie horreur : titres qui saignent (Nosifer), gothique (Pirata One), métal (Metal Mania).

titre_fx(c, texte, x, y, taille, style, t, maxw) : remplissage sang / glace, contour épais, halo,
reflet qui balaie les lettres, glitch RGB ponctuel, coulées de sang animées sous les lettres.
"""
import math, random
import cairo

SANG_F = "Nosifer"
GOTH = "Pirata One"
METAL = "Metal Mania"

STYLES = {
    "sang":  dict(haut=(1, 0.25, 0.22), bas=(0.38, 0.0, 0.03), halo=(1, 0.05, 0.08), contour=(0.08, 0, 0.01)),
    "glace": dict(haut=(1, 1, 1), bas=(0.45, 0.72, 1), halo=(0.3, 0.6, 1), contour=(0.02, 0.04, 0.1)),
    "or":    dict(haut=(1, 0.95, 0.7), bas=(0.75, 0.45, 0.1), halo=(1, 0.7, 0.2), contour=(0.1, 0.05, 0)),
}


def chemin(c, s, font, size, spacing=0, maxw=None):
    """Construit le chemin du texte centré sur (0,0) ; renvoie (path, largeur, hauteur)."""
    c.select_font_face(font); c.set_font_size(size)
    adv = [c.text_extents(ch).x_advance for ch in s]
    tw = sum(adv) + spacing * (len(s) - 1)
    if maxw and tw > maxw:
        size *= maxw / tw; c.set_font_size(size)
        adv = [a * maxw / tw for a in adv]; spacing *= maxw / tw; tw = maxw
    e = c.text_extents(s)
    c.new_path(); xx = -tw / 2
    for ch, a in zip(s, adv):
        c.move_to(xx, -e.y_bearing - e.height / 2)
        c.text_path(ch); xx += a + spacing
    p = c.copy_path(); c.new_path()
    return p, tw, e.height


def texte_simple(c, s, x, y, size, font=GOTH, fill=(1, 1, 1), sw=0, contour=(0, 0, 0), glow=None,
                 spacing=0, maxw=None, scale=1.0, alpha=1.0):
    c.save(); c.translate(x, y); c.scale(scale, scale)
    p, _, _ = chemin(c, s, font, size, spacing, maxw)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if glow:
        for k, a in ((26, 0.08), (14, 0.15), (7, 0.25)):
            c.new_path(); c.append_path(p); c.set_source_rgba(*glow, a * alpha); c.set_line_width(k + sw); c.stroke()
    if sw:
        c.new_path(); c.append_path(p); c.set_source_rgba(*contour, alpha); c.set_line_width(sw); c.stroke()
    c.new_path(); c.append_path(p); c.set_source_rgba(*fill, alpha); c.fill()
    c.restore()


def titre_fx(c, s, x, y, size, style, t, maxw=None, font=SANG_F, coulures=True, scale=1.0, seed=0):
    st = STYLES[style]
    c.save(); c.translate(x, y); c.scale(scale, scale)
    p, tw, th = chemin(c, s, font, size, 0, maxw)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    # glitch RGB ponctuel (quelques images par seconde)
    g = math.sin(t * 11.3 + seed) * math.sin(t * 3.7 + seed * 2)
    if g > 0.82:
        off = 10 * (g - 0.82) / 0.18
        for dx, col in ((-off, (1, 0, 0.2)), (off, (0, 0.9, 1))):
            c.save(); c.translate(dx, 0); c.new_path(); c.append_path(p); c.set_source_rgba(*col, 0.6); c.fill(); c.restore()

    # halo pulsant
    pul = 0.8 + 0.2 * math.sin(t * 4 + seed)
    for k, a in ((44, 0.06), (28, 0.12), (16, 0.22)):
        c.new_path(); c.append_path(p); c.set_source_rgba(*st["halo"], a * pul); c.set_line_width(k); c.stroke()
    # contour épais + ombre portée
    c.save(); c.translate(5, 7); c.new_path(); c.append_path(p); c.set_source_rgba(0, 0, 0, 0.6); c.fill(); c.restore()
    c.new_path(); c.append_path(p); c.set_source_rgb(*st["contour"]); c.set_line_width(12); c.stroke()

    # remplissage en dégradé
    lg = cairo.LinearGradient(0, -th * 0.6, 0, th * 0.7)
    lg.add_color_stop_rgb(0, *st["haut"]); lg.add_color_stop_rgb(0.55, *[(a + b) / 2 for a, b in zip(st["haut"], st["bas"])])
    lg.add_color_stop_rgb(1, *st["bas"])
    c.new_path(); c.append_path(p); c.set_source(lg); c.fill_preserve()
    # reflet brillant qui balaie les lettres + texture
    c.save(); c.clip()
    ph = ((t * 0.45 + seed * 0.3) % 1.8 - 0.4) * tw * 1.4 - tw * 0.7
    sg = cairo.LinearGradient(ph - 70, -th, ph + 70, th)
    sg.add_color_stop_rgba(0, 1, 1, 1, 0); sg.add_color_stop_rgba(0.5, 1, 1, 1, 0.75); sg.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(sg); c.paint()
    hl = cairo.LinearGradient(0, -th * 0.6, 0, -th * 0.1)  # brillance du haut (effet humide / givré)
    hl.add_color_stop_rgba(0, 1, 1, 1, 0.35); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(hl); c.paint()
    rnd = random.Random(seed + 7)
    for _ in range(40):  # grain / taches
        c.set_source_rgba(0, 0, 0, rnd.uniform(0.05, 0.2))
        c.arc(rnd.uniform(-tw / 2, tw / 2), rnd.uniform(-th, th), rnd.uniform(1, 5), 0, 2 * math.pi); c.fill()
    c.restore()
    c.new_path()

    # coulées de sang animées sous les lettres
    if coulures and style == "sang":
        rnd = random.Random(seed + 3)
        for k in range(9):
            xx = rnd.uniform(-tw * 0.45, tw * 0.45)
            cyc = (t * rnd.uniform(0.25, 0.45) + rnd.random()) % 1
            L = 15 + 70 * cyc; w = rnd.uniform(3, 6)
            a = 1 if cyc < 0.85 else (1 - cyc) / 0.15
            c.set_source_rgba(0.55, 0.0, 0.03, a)
            c.move_to(xx - w, th * 0.35); c.line_to(xx - w * 0.6, th * 0.35 + L)
            c.arc(xx, th * 0.35 + L, w * 0.75, math.pi, 0); c.line_to(xx + w, th * 0.35); c.close_path(); c.fill()
            c.set_source_rgba(1, 0.4, 0.4, 0.6 * a); c.arc(xx - w * 0.25, th * 0.35 + L, w * 0.25, 0, 2 * math.pi); c.fill()
    elif style == "glace":  # éclats de givre qui scintillent
        rnd = random.Random(seed + 5)
        for k in range(10):
            xx, yy = rnd.uniform(-tw / 2, tw / 2), rnd.uniform(-th * 0.6, th * 0.4)
            a = max(0, math.sin(t * rnd.uniform(2, 4) + k)) ** 4
            if a > 0.05:
                r = 14 * a
                c.set_source_rgba(1, 1, 1, a); c.set_line_width(2)
                c.move_to(xx - r, yy); c.line_to(xx + r, yy); c.move_to(xx, yy - r); c.line_to(xx, yy + r); c.stroke()
    c.restore()


def nom_carte(s):
    """'LE NINJA RENARD' -> 'Le Ninja Renard' (petits mots en minuscule)."""
    if s != s.upper():
        return s  # déjà écrit en casse soignée (noms.py)
    petits = {"AU", "AUX", "DE", "DU", "DES", "À", "ET"}
    out = []
    for i, w in enumerate(s.split(" ")):
        if i and w in petits:
            out.append(w.lower()); continue
        parts = w.split("'")
        parts = [pp[:1] + pp[1:].lower() for pp in parts]
        if len(parts) > 1 and parts[0].lower() == "l":
            parts[0] = "L" if i == 0 else "l"
        out.append("'".join(parts).replace("-o", "-O"))
    return " ".join(out)
