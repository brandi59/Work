"""Moteur de décors « réalistes » (gratuits, sans IA) pour l'histoire de La Poupée Cousue.

Principe, comme en 3D : chaque décor est dessiné en *albedo* (couleurs à la lumière neutre, formes
modelées par dégradés) avec pycairo, puis éclairé en numpy par une carte de lumière (ambiance, lune,
veilleuse, soleil…), avec occlusion ambiante, textures de bruit (bois, tissu, plâtre), profondeur de
champ (flou de l'arrière-plan), halo des sources et étalonnage. Les décors fixes sont calculés une
fois puis mis en cache (marge M pour les mouvements de caméra).
"""
import math, random
import cairo, cv2
import numpy as np

W, H = 1080, 1920
M = 80
CW, CH = W + 2 * M, H + 2 * M
_CACHE = {}


# --------------------------------------------------------------------------- conversions
def nouvelle(w=CW, h=CH):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    return s, c

def vers_np(s):
    """Surface cairo -> float32 (h, w, 4) BGRA dans [0, 1] (prémultiplié)."""
    s.flush()
    a = np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))
    return a.astype(np.float32) / 255

def vers_surf(f):
    """float32 (h, w, 3|4) [0, 1] -> surface cairo."""
    h, w = f.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    a = np.ndarray((h, w, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))
    if f.shape[2] == 3:
        a[..., :3] = np.clip(f * 255, 0, 255).astype(np.uint8); a[..., 3] = 255
    else:
        a[:] = np.clip(f * 255, 0, 255).astype(np.uint8)
    s.mark_dirty()
    return s

def cache(cle, fn):
    if cle not in _CACHE:
        _CACHE[cle] = fn()
    return _CACHE[cle]

def poser(c, surf, x=0.0, y=0.0, z=1.0, cx=W / 2, cy=H / 2, a=1.0):
    """Pose un décor en cache (taille CW x CH, origine -M) avec zoom z autour de (cx, cy) et décalage."""
    c.save(); c.translate(cx + x, cy + y); c.scale(z, z); c.translate(-cx, -cy)
    c.set_source_surface(surf, -M, -M); c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint_with_alpha(a) if a < 1 else c.paint()
    c.restore()


# --------------------------------------------------------------------------- textures et lumière
def fbm(h, w, echelle=64, octaves=5, seed=0, aniso=(1.0, 1.0)):
    """Bruit fractal lissé dans [-1, 1] (aniso étire le grain : bois, tissu)."""
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    e = float(echelle)
    for _ in range(octaves):
        gh, gw = max(2, int(h / (e * aniso[1])) + 2), max(2, int(w / (e * aniso[0])) + 2)
        g = rng.random((gh, gw)).astype(np.float32) * 2 - 1
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp
        amp *= 0.5; e /= 2
        if e < 1: break
    return out / tot

def radial(h, w, x, y, r, puiss=2.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
    return np.clip(1 - d, 0, 1) ** puiss

def masque_poly(h, w, pts, flou=0):
    m = np.zeros((h, w), np.float32)
    cv2.fillPoly(m, [np.int32(np.round(pts))], 1.0, lineType=cv2.LINE_AA)
    if flou: m = cv2.GaussianBlur(m, (0, 0), flou)
    return m

def couleur(col):
    """(r, g, b) -> tableau BGR."""
    return np.array(col[::-1], np.float32)

def eclairer(alb, lum):
    """albedo BGR * lumière (h, w, 3) -> image ; compression douce des hautes lumières."""
    x = alb * lum
    return x / (1 + 0.35 * np.maximum(x - 0.75, 0))

def bloom(img, seuil=0.7, sigma=30, k=0.6):
    hi = np.clip(img - seuil, 0, None)
    return img + k * (cv2.GaussianBlur(hi, (0, 0), sigma) + 0.5 * cv2.GaussianBlur(hi, (0, 0), sigma * 3))

def etalonner(img, ombres=(0.02, 0.03, 0.06), hautes=(1.0, 0.96, 0.9), contraste=1.08, sat=1.0):
    """Étalonnage ciné : teinte des ombres / hautes lumières (r, g, b), contraste, saturation."""
    lum = img.mean(axis=2, keepdims=True)
    if sat != 1.0: img = lum + (img - lum) * sat
    img = (img - 0.5) * contraste + 0.5
    k = np.clip(lum, 0, 1)
    img = img * (couleur(hautes) * k + (1 - k)) + couleur(ombres) * (1 - k) ** 2
    return np.clip(img, 0, 1)

def vignette(img, k=0.45):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - k * np.clip(((xx - w / 2) / (w * 0.6)) ** 2 + ((yy - h / 2) / (h * 0.6)) ** 2, 0, 1) ** 1.2
    return img * v[..., None]

def vision_nocturne(img, bruit=0.06, seed=0):
    """Image de caméra infrarouge de babyphone : monochrome surexposé, grain, lignes."""
    l = img[..., :3] @ np.float32([0.2, 0.5, 0.3])
    l = np.clip(l * 2.6 + 0.04, 0, 1) ** 0.75
    l = cv2.GaussianBlur(l, (0, 0), 1.1)
    rng = np.random.default_rng(seed)
    l = l + rng.normal(0, bruit, l.shape).astype(np.float32)
    l[::3] *= 0.9
    out = np.stack([l * 0.86, l * 0.98, l * 0.9], -1)
    return np.clip(out, 0, 1)


# --------------------------------------------------------------------------- outils de dessin
def grad_lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, col in stops: g.add_color_stop_rgba(p, *col) if len(col) == 4 else g.add_color_stop_rgb(p, *col)
    return g

def grad_rad(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for p, col in stops: g.add_color_stop_rgba(p, *col) if len(col) == 4 else g.add_color_stop_rgb(p, *col)
    return g

def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()

def ombre_douce(c, pts, a=0.5, flou=6):
    """Ombre portée floue (faux flou : polygones superposés de plus en plus petits)."""
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    for k in range(flou):
        s = 1 + 0.06 * (flou - k)
        poly(c, [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in pts])
        c.set_source_rgba(0, 0, 0, a / flou); c.fill()

def plis(c, x0, y0, x1, y1, n, seed, a=0.18, amp=20):
    """Plis de tissu : bandes sombres et claires ondulées (de (x0,y0) vers le bas)."""
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(x0, x1); w = rnd.uniform(6, 26); d = rnd.uniform(-amp, amp)
        g = grad_lin(c, x - w, 0, x + w, 0, [(0, (0, 0, 0, 0)), (0.5, (0, 0, 0, a) if rnd.random() < 0.6 else (1, 1, 1, a * 0.7)), (1, (0, 0, 0, 0))])
        c.move_to(x - w, y0); c.curve_to(x - w + d, (y0 + y1) / 2, x - w - d, y1 * 0.8 + y0 * 0.2, x - w + d * 0.5, y1)
        c.line_to(x + w + d * 0.5, y1); c.curve_to(x + w - d, y1 * 0.8 + y0 * 0.2, x + w + d, (y0 + y1) / 2, x + w, y0)
        c.close_path(); c.set_source(g); c.fill()
