"""Fond animé des roues : nébuleuse qui dérive, rayons de lumière tournants, cercles runiques,
particules qui montent, traînées de vitesse, onde de choc. Même DA (bleu / rouge)."""
import math, random
import cairo
import numpy as np

W, HH = 1080, 960  # une demi-roue


def _nebuleuse(seed, col, w=540, h=480):
    """Texture de nuages raccordable (bruit filtré par FFT), RGBA prémultiplié."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None, :]
    for sigma, amp in ((0.012, 1.0), (0.03, 0.5), (0.08, 0.25)):
        spec = np.fft.fft2(rng.random((h, w)))
        filt = np.exp(-(fx ** 2 + fy ** 2) / (2 * sigma ** 2))
        n = np.real(np.fft.ifft2(spec * filt)); n = (n - n.min()) / (n.max() - n.min())
        acc += amp * n
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    a = np.clip((acc - 0.35) / 0.65, 0, 1) ** 1.6
    out = np.zeros((h, w, 4), np.uint8)
    hi = np.array(col) * 0.6 + 0.4
    for k, ch in ((0, 2), (1, 1), (2, 0)):  # BGRA
        out[..., ch] = (np.clip(a * (col[k] * 0.7 + a * hi[k] * 0.5), 0, 1) * 255).astype(np.uint8)
    out[..., 3] = (a * 255).astype(np.uint8)
    # prémultiplication déjà approchée : rgb <= alpha
    out[..., :3] = np.minimum(out[..., :3], out[..., 3:4])
    s = cairo.ImageSurface.create_for_data(out, cairo.FORMAT_ARGB32, w, h)
    return s, out

_TEX = {}

def nebuleuse(col, seed):
    k = (tuple(col), seed)
    if k not in _TEX:
        _TEX[k] = _nebuleuse(seed, col)
    return _TEX[k][0]


def _particules(seed, n=70):
    rnd = random.Random(seed)
    return [(rnd.uniform(0, W), rnd.uniform(0, HH), rnd.uniform(25, 90), rnd.uniform(1.5, 4.5),
             rnd.uniform(0, 6.28), rnd.uniform(0.5, 1.5)) for _ in range(n)]

_PART = {}

GLYPHES = []
_r = random.Random(9)
for _ in range(12):
    GLYPHES.append([(_r.uniform(-1, 1), _r.uniform(-1, 1)) for _ in range(_r.randint(3, 5))])


def fond(c, y0, col, t, vitesse=0.0, choc=None, cy=None):
    """Dessine le fond animé d'une demi-roue. vitesse ∈ [0,1], choc = temps depuis l'arrêt (ou None)."""
    cx, ccy = W / 2, (cy if cy is not None else y0 + 545)
    bleu = col[2] > col[0]
    c.save(); c.rectangle(0, y0, W, HH); c.clip()
    # 1. dégradé de base qui « respire »
    b = 1 + 0.08 * math.sin(t * 1.6)
    g = cairo.LinearGradient(0, y0, 0, y0 + HH)
    if bleu:
        g.add_color_stop_rgb(0, 0.02, 0.06, 0.17); g.add_color_stop_rgb(1, 0.1 * b, 0.27 * b, 0.56 * b)
    else:
        g.add_color_stop_rgb(0, 0.42 * b, 0.03, 0.06); g.add_color_stop_rgb(1, 0.17, 0.01, 0.03)
    c.set_source(g); c.paint()

    # 2. deux couches de nébuleuse en parallaxe
    for seed, sc, vx, vy, a in ((1 if bleu else 2, 2.3, 14, -5, 0.45), (3 if bleu else 4, 1.6, -26, 8, 0.3)):
        tex = nebuleuse(col, seed)
        pat = cairo.SurfacePattern(tex); pat.set_extend(cairo.EXTEND_REPEAT); pat.set_filter(cairo.FILTER_BILINEAR)
        m = cairo.Matrix(); m.scale(1 / sc, 1 / sc)
        m.translate(-(t * vx * (1 + 3 * vitesse)) * sc, -(y0 + t * vy) * sc)
        pat.set_matrix(m)
        c.set_source(pat); c.paint_with_alpha(a * (0.85 + 0.15 * math.sin(t * 2 + seed)))

    # 3. rayons de lumière qui tournent derrière la carte
    inten = 0.10 + 0.22 * vitesse + (0.35 * math.exp(-choc * 2.5) if choc is not None else 0)
    rg = cairo.RadialGradient(cx, ccy, 30, cx, ccy, 700)
    rg.add_color_stop_rgba(0, *[min(1, v + 0.4) for v in col], inten)
    rg.add_color_stop_rgba(1, *col, 0)
    rot = t * (0.18 + 1.2 * vitesse)
    for i in range(14):
        a0 = rot + i * 2 * math.pi / 14
        c.move_to(cx, ccy)
        c.arc(cx, ccy, 900, a0, a0 + 0.13 + 0.05 * math.sin(t * 2 + i))
        c.close_path()
    c.set_source(rg); c.fill()

    # 4. cercles runiques (sens opposés) + glyphes lumineux
    c.set_line_width(2.5)
    for r, sens, nb in ((540, 1, 24), (480, -1, 36)):
        a_rot = sens * t * (0.12 + 0.8 * vitesse)
        c.set_source_rgba(*col, 0.3); c.arc(cx, ccy, r, 0, 2 * math.pi); c.stroke()
        for i in range(nb):
            a = a_rot + i * 2 * math.pi / nb
            x, y = cx + r * math.cos(a), ccy + r * math.sin(a)
            lum = 0.35 + 0.35 * math.sin(t * 3 - i * 0.6)
            c.save(); c.translate(x, y); c.rotate(a + math.pi / 2)
            if r == 540:
                gl = GLYPHES[i % len(GLYPHES)]
                c.move_to(gl[0][0] * 9, gl[0][1] * 9)
                for px, py in gl[1:]: c.line_to(px * 9, py * 9)
            else:
                c.move_to(-6, 0); c.line_to(6, 0)
            c.set_source_rgba(*[min(1, v + 0.3) for v in col], lum); c.stroke(); c.restore()
    # hexagramme intérieur
    c.set_source_rgba(*col, 0.12 + 0.06 * math.sin(t * 2)); c.set_line_width(2)
    for k in range(2):
        for i in range(4):
            a = -t * 0.08 + k * math.pi / 3 + i * 2 * math.pi / 3
            (c.line_to if i else c.move_to)(cx + 420 * math.cos(a), ccy + 420 * math.sin(a))
        c.stroke()

    # 5. étoiles qui scintillent
    rnd = random.Random(int(y0) + 1)
    for _ in range(55):
        x, y = rnd.uniform(0, W), y0 + rnd.uniform(0, HH); ph = rnd.uniform(0, 6.28)
        a = max(0, math.sin(t * rnd.uniform(1.5, 4) + ph)) ** 3
        r = rnd.uniform(1.2, 2.8)
        c.set_source_rgba(1, 1, 1, 0.15 + 0.7 * a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
        if a > 0.7:
            c.set_source_rgba(1, 1, 1, (a - 0.7) * 2); c.set_line_width(1.2)
            c.move_to(x - r * 5, y); c.line_to(x + r * 5, y); c.move_to(x, y - r * 5); c.line_to(x, y + r * 5); c.stroke()

    # 6. particules / braises qui montent
    key = int(y0)
    if key not in _PART: _PART[key] = _particules(key + 5)
    pc = [min(1, v + 0.45) for v in col]
    for x0, yy, sp, sz, ph, wob in _PART[key]:
        y = y0 + (yy - t * sp * (1 + 2 * vitesse)) % HH
        x = (x0 + 25 * math.sin(t * wob + ph) - t * 120 * vitesse) % W
        fl = 0.55 + 0.45 * math.sin(t * 5 + ph)
        gg = cairo.RadialGradient(x, y, 0, x, y, sz * 4)
        gg.add_color_stop_rgba(0, *pc, 0.9 * fl); gg.add_color_stop_rgba(0.3, *col, 0.35 * fl); gg.add_color_stop_rgba(1, *col, 0)
        c.set_source(gg); c.arc(x, y, sz * 4, 0, 2 * math.pi); c.fill()

    # 7. traînées de vitesse pendant le tirage
    if vitesse > 0.04:
        rnd = random.Random(int(t * 30) + key)
        for _ in range(int(30 * vitesse) + 4):
            y = ccy + rnd.uniform(-260, 260); x = rnd.uniform(-200, W)
            L = rnd.uniform(120, 420) * vitesse
            lg = cairo.LinearGradient(x, y, x + L, y)
            lg.add_color_stop_rgba(0, 1, 1, 1, 0); lg.add_color_stop_rgba(1, *pc, 0.5 * vitesse)
            c.set_source(lg); c.rectangle(x, y, L, rnd.uniform(1.5, 4)); c.fill()

    # 8. onde de choc à l'arrêt
    if choc is not None and choc < 1.2:
        for d in (0, 0.18):
            k = (choc - d) / 0.9
            if 0 < k < 1:
                c.set_source_rgba(*pc, 0.8 * (1 - k)); c.set_line_width(14 * (1 - k) + 2)
                c.arc(cx, ccy, 120 + 650 * k, 0, 2 * math.pi); c.stroke()
    c.restore()


def ligne_energie(c, y, t):
    """Séparation centrale : faisceau qui ondule, impulsions qui voyagent, étincelles."""
    for lw, a in ((26, 0.12), (14, 0.25), (6, 1)):
        g = cairo.LinearGradient(0, 0, W, 0)
        g.add_color_stop_rgba(0, 0.4, 0.7, 1, a); g.add_color_stop_rgba(0.5, 1, 1, 1, a); g.add_color_stop_rgba(1, 1, 0.3, 0.35, a)
        c.set_source(g); c.set_line_width(lw * (1 + 0.15 * math.sin(t * 8)))
        c.move_to(0, y)
        for x in range(0, W + 1, 30):
            c.line_to(x, y + 2.5 * math.sin(x * 0.03 + t * 9) * (lw / 26))
        c.stroke()
    for k in range(3):  # impulsions lumineuses gauche -> centre et droite -> centre
        p = ((t * 0.9 + k / 3) % 1)
        for side in (-1, 1):
            x = W / 2 + side * (1 - p) * W / 2
            gg = cairo.RadialGradient(x, y, 0, x, y, 40)
            gg.add_color_stop_rgba(0, 1, 1, 1, 0.9 * p); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(gg); c.arc(x, y, 40, 0, 2 * math.pi); c.fill()
    rnd = random.Random(int(t * 15))
    for _ in range(10):
        x = rnd.uniform(0, W); dy = rnd.uniform(-30, 30)
        c.set_source_rgba(1, 1, 1, rnd.uniform(0.3, 0.9)); c.arc(x, y + dy, rnd.uniform(1, 2.5), 0, 2 * math.pi); c.fill()


def badge_vs(c, x, y, t, titre_fn):
    s = 1 + 0.06 * math.sin(t * 6)
    for k in range(2):  # anneaux qui s'échappent
        p = (t * 0.8 + k * 0.5) % 1
        c.set_source_rgba(1, 1, 1, 0.5 * (1 - p)); c.set_line_width(4 * (1 - p) + 1)
        c.arc(x, y, 75 + 90 * p, 0, 2 * math.pi); c.stroke()
    c.save(); c.translate(x, y); c.rotate(t * 1.5)
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(4); c.set_dash([14, 10])
    c.arc(0, 0, 86, 0, 2 * math.pi); c.stroke(); c.set_dash([]); c.restore()
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, 70, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve()
    c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(8); c.stroke()
    titre_fn(c, "VS", 0, 0, 80, fill=(0.1, 0.1, 0.12))
    c.restore()
