"""Couches d'ambiance réalistes (brouillard, cendres, reflets d'objectif, éclairs)
et sons synthétisés (montée de tension, sub-basse, souffle inversé)."""
import math, random
import cairo
import numpy as np

W, H = 1080, 1920


# ------------------------------------------------------------- brouillard
def _tex_brouillard(seed, w=540, h=240):
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(w)[None, :] ** 2 + np.fft.fftfreq(h)[:, None] ** 2
    spec = (rng.normal(size=(h, w)) + 1j * rng.normal(size=(h, w))) / np.maximum(f, 1e-5) ** 1.1
    spec[0, 0] = 0
    n = np.real(np.fft.ifft2(spec)); n = (n - n.min()) / (n.max() - n.min())
    n = np.clip((n - 0.35) / 0.6, 0, 1) ** 1.4
    a = np.zeros((h, w, 4), np.uint8); a[..., :3] = (n * 255)[..., None].astype(np.uint8); a[..., 3] = (n * 255).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, w, h)

_TEX = {}

def brouillard(c, y0, hauteur, col, t, a=0.35, vit=22, seed=1):
    """Nappe de brouillard qui dérive (bande horizontale, fondue en haut)."""
    if seed not in _TEX: _TEX[seed] = _tex_brouillard(seed)
    tex = _TEX[seed]
    c.save(); c.rectangle(0, y0, W, hauteur); c.clip()
    c.push_group()
    for k, (sc, v, aa) in enumerate(((2.2, vit, 1.0), (3.0, -vit * 0.6, 0.7))):
        pat = cairo.SurfacePattern(tex); pat.set_extend(cairo.EXTEND_REPEAT); pat.set_filter(cairo.FILTER_BILINEAR)
        m = cairo.Matrix(); m.scale(1 / sc, 1 / (sc * hauteur / 480)); m.translate(-t * v - k * 300, -y0)
        pat.set_matrix(m); c.set_source(pat); c.paint_with_alpha(aa)
    c.set_operator(cairo.OPERATOR_IN)  # fondu vertical
    g = cairo.LinearGradient(0, y0, 0, y0 + hauteur)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0, 0, 0, 1); g.add_color_stop_rgba(0.75, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    c.set_operator(cairo.OPERATOR_ATOP)  # teinte
    c.set_source_rgba(*[0.55 + 0.45 * v for v in col], 0.6); c.paint()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


# ------------------------------------------------------------- cendres au premier plan
_CENDRES = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(25, 70),
             random.Random(i + 3).uniform(3, 14), random.Random(i + 5).uniform(0, 6.28)) for i in range(38)]

def cendres(c, t, vitesse=0.0):
    """Cendres / braises floues au premier plan (profondeur de champ)."""
    for i, (x0, y0, sp, sz, ph) in enumerate(_CENDRES):
        y = (y0 - t * sp * (1 + 2 * vitesse)) % (H + 80) - 40
        x = (x0 + 40 * math.sin(t * 0.7 + ph) - t * 200 * vitesse) % W
        chaud = i % 3 == 0
        col = (1, 0.55, 0.25) if chaud else (0.85, 0.85, 0.9)
        a = (0.55 if chaud else 0.22) * (0.6 + 0.4 * math.sin(t * 3 + ph))
        r = sz * (1.6 if sz > 10 else 1)
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.5, *col, a * 0.5); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


# ------------------------------------------------------------- reflet d'objectif anamorphique
def flare(c, x, y, k, col, largeur=W):
    """k ∈ [0,1] intensité. Trait horizontal + halo + fantômes."""
    if k <= 0.01: return
    c.save()
    for h_, a in ((70, 0.18), (22, 0.45), (6, 0.9)):
        g = cairo.LinearGradient(x - largeur, y, x + largeur, y)
        g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, a * k); g.add_color_stop_rgba(1, *col, 0)
        c.save(); c.translate(0, y); c.scale(1, h_ / 100); c.translate(0, -y)
        rg = cairo.RadialGradient(x, y, 0, x, y, 100)
        c.set_source(g); c.rectangle(x - largeur, y - 100, 2 * largeur, 200); c.fill(); c.restore()
    g = cairo.RadialGradient(x, y, 0, x, y, 260)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.8 * k); g.add_color_stop_rgba(0.25, *col, 0.35 * k); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, 260, 0, 2 * math.pi); c.fill()
    for d, r, a in ((-0.6, 40, 0.18), (-1.1, 70, 0.1), (0.5, 26, 0.2)):  # fantômes vers le centre
        gx, gy = W / 2 + (x - W / 2) * d, H / 2 + (y - H / 2) * d
        c.set_source_rgba(*col, a * k); c.arc(gx, gy, r, 0, 2 * math.pi); c.fill()
    c.restore()


# ------------------------------------------------------------- éclair
def eclair(c, x0, y0, x1, y1, t, col, a=1.0, seed=0, branches=True):
    rnd = random.Random(int(t * 20) * 31 + seed)
    def chemin(xa, ya, xb, yb, dev, n):
        pts = [(xa, ya)]
        for i in range(1, n):
            u = i / n
            pts.append((xa + (xb - xa) * u + rnd.uniform(-dev, dev), ya + (yb - ya) * u + rnd.uniform(-dev, dev)))
        pts.append((xb, yb)); return pts
    main = chemin(x0, y0, x1, y1, 26, 12)
    trajets = [(main, 1.0)]
    if branches:
        for _ in range(3):
            j = rnd.randrange(2, 10); xa, ya = main[j]
            trajets.append((chemin(xa, ya, xa + rnd.uniform(-90, 90), ya + rnd.uniform(-110, 110), 14, 5), 0.5))
    c.save(); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts, w in trajets:
        for lw, aa, cc in ((22, 0.12, col), (9, 0.35, col), (3, 1, (1, 1, 1))):
            c.move_to(*pts[0])
            for p in pts[1:]: c.line_to(*p)
            c.set_source_rgba(*cc, aa * a); c.set_line_width(lw * w); c.stroke()
    c.restore()


# ------------------------------------------------------------- sons synthétisés
SR = 44100

def montee(dur, sr=SR, seed=0):
    """Montée de tension : bruit filtré dont la bande monte + glissando de sinus."""
    n = int(dur * sr); rng = np.random.default_rng(seed)
    out = np.zeros(n, np.float32); B = 2048
    for i in range(0, n, B // 2):
        u = i / n; fc = 300 * (1 + 18 * u ** 2)
        seg = rng.normal(0, 1, B); S = np.fft.rfft(seg * np.hanning(B))
        f = np.fft.rfftfreq(B, 1 / sr); S *= np.exp(-((np.log2(f + 1) - np.log2(fc)) ** 2) / 0.8)
        s = np.fft.irfft(S, B).astype(np.float32); j = min(B, n - i); out[i:i + j] += s[:j]
    tt = np.arange(n) / sr
    ph = 2 * np.pi * np.cumsum(110 * 2 ** (3 * (tt / dur) ** 1.5)) / sr
    out = out / (np.abs(out).max() + 1e-6) + 0.35 * np.sin(ph) + 0.2 * np.sin(ph * 1.5)
    env = (tt / dur) ** 2.2
    return (out * env / (np.abs(out * env).max() + 1e-6)).astype(np.float32)

def sub(dur=1.4, sr=SR, f0=70, f1=32):
    tt = np.arange(int(dur * sr)) / sr
    f = f1 + (f0 - f1) * np.exp(-tt * 4)
    s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 2.6) * np.minimum(1, tt / 0.004)
    return np.tanh(s * 1.6).astype(np.float32)

def inverse(sig, sr=SR, dur=1.0):
    """Souffle inversé (pré-impact) : fin du signal retournée, avec fondu d'entrée."""
    s = sig[:int(dur * sr)][::-1].copy(); s *= np.linspace(0, 1, len(s)) ** 2
    return s.astype(np.float32)
