"""Couche « horreur » : sang, veines, éclairage dramatique, bloom, brouillard, grain.

carte_fx(draw, tint, t, seed) -> cairo.ImageSurface opaque 300 x 320 (intérieur d'une carte).
"""
import math, random
import cairo, cv2
import numpy as np
from personnages import (SAUVEURS, CAUCHEMARS, ell, glow, drip, mimic, dame_blanche, sans_visage,
                         croquemitaine, hurleur, pantin, skinwalker, placard, ange, chasseur, sorciere,
                         moine, robot, squelette, poupee, ombre)

CW, CH = 300, 320
BLOOD_D = (0.32, 0.0, 0.02)
BLOOD = (0.62, 0.02, 0.05)
BLOOD_HI = (0.95, 0.25, 0.25)


# ----------------------------------------------------------------- sang
def splat(c, x, y, r, seed, a=1.0):
    """Éclaboussure : tache centrale, pointes, gouttelettes satellites, reflet humide."""
    rnd = random.Random(seed)
    c.set_source_rgba(*BLOOD, a)
    for _ in range(7):
        c.arc(x + rnd.uniform(-r, r) * 0.45, y + rnd.uniform(-r, r) * 0.45, r * rnd.uniform(0.35, 0.6), 0, 2 * math.pi)
        c.fill()
    for _ in range(9):
        ang = rnd.uniform(0, 2 * math.pi); L = r * rnd.uniform(1.0, 2.0); w = r * rnd.uniform(0.08, 0.18)
        c.move_to(x + math.cos(ang + 1.57) * w, y + math.sin(ang + 1.57) * w)
        c.line_to(x + math.cos(ang) * L, y + math.sin(ang) * L)
        c.line_to(x - math.cos(ang + 1.57) * w, y - math.sin(ang + 1.57) * w); c.fill()
        c.arc(x + math.cos(ang) * L * 1.15, y + math.sin(ang) * L * 1.15, w * 0.9, 0, 2 * math.pi); c.fill()
    for _ in range(14):
        ang = rnd.uniform(0, 2 * math.pi); d = r * rnd.uniform(1.3, 3.0)
        c.arc(x + math.cos(ang) * d, y + math.sin(ang) * d, r * rnd.uniform(0.04, 0.12), 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*BLOOD_D, 0.6 * a)
    c.arc(x + r * 0.1, y + r * 0.15, r * 0.3, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*BLOOD_HI, 0.55 * a)
    c.arc(x - r * 0.2, y - r * 0.2, r * 0.12, 0, 2 * math.pi); c.fill()

def coulure(c, x, y, l, w, t=0.0, speed=0.0):
    """Coulée de sang ondulée qui s'affine, goutte ronde au bout, reflet humide."""
    L = l * (1 + 0.25 * math.sin(t * speed)) if speed else l
    wob = lambda k: 2.2 * math.sin(k * 5 + x)
    pts_l, pts_r = [], []
    for i in range(11):
        k = i / 10
        ww = w * (1 - 0.55 * math.sin(k * math.pi * 0.9))
        pts_l.append((x - ww + wob(k), y + L * k)); pts_r.append((x + ww * 0.8 + wob(k), y + L * k))
    c.move_to(*pts_l[0])
    for p in pts_l[1:]: c.line_to(*p)
    for p in reversed(pts_r): c.line_to(*p)
    c.close_path(); c.set_source_rgb(*BLOOD); c.fill()
    bx = x + wob(1)
    c.arc(bx, y + L + w * 0.3, w * 1.05, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*BLOOD_D, 0.7); c.set_line_width(max(1, w * 0.35))
    c.move_to(x + w * 0.3 + wob(0), y)
    for i in range(1, 11): c.line_to(x + w * 0.3 + wob(i / 10), y + L * i / 10)
    c.stroke()
    c.set_source_rgba(*BLOOD_HI, 0.7); c.arc(bx - w * 0.35, y + L, w * 0.3, 0, 2 * math.pi); c.fill()

def flaque_bouche(c, x0, x1, y, t, n=5, l=40, w=4, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(0.1, 0.9)) / n
        coulure(c, x, y, l * rnd.uniform(0.4, 1.2), w * rnd.uniform(0.6, 1.3), t, rnd.uniform(0.6, 1.6))

def veines(c, x, y, ang, L, seed, col=(0.25, 0.05, 0.25), a=0.55, w=2.2, depth=3):
    rnd = random.Random(seed)
    def br(x, y, ang, L, w, d):
        if d == 0 or L < 4: return
        nx, ny = x + math.cos(ang) * L, y + math.sin(ang) * L
        c.move_to(x, y)
        c.curve_to(x + math.cos(ang + 0.4) * L * 0.4, y + math.sin(ang + 0.4) * L * 0.4,
                   nx - math.cos(ang - 0.4) * L * 0.3, ny - math.sin(ang - 0.4) * L * 0.3, nx, ny)
        c.set_source_rgba(*col, a); c.set_line_width(w); c.stroke()
        for s in (-1, 1):
            br(nx, ny, ang + s * rnd.uniform(0.3, 0.8), L * rnd.uniform(0.5, 0.7), w * 0.65, d - 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND); br(x, y, ang, L, w, depth)

def larmes_sang(c, x, y, t, l=55, w=5):
    coulure(c, x, y, l, w, t, 0.9)


# ------------------------------------------------- détails par personnage
def x_mimic(c, t):
    veines(c, 150, 60, -1.2, 26, 1); veines(c, 110, 75, -2.2, 22, 2); veines(c, 195, 80, -0.6, 22, 3)
    for s in (-1, 1):  # yeux injectés
        veines(c, 150 + s * 36, 100, 0 if s > 0 else math.pi, 18, 4 + s, col=(0.6, 0.0, 0.05), a=0.7, w=1.6, depth=2)
        larmes_sang(c, 150 + s * 36, 122, t, 50 + 8 * s, 4)
    splat(c, 205, 200, 16, 7); splat(c, 98, 210, 11, 8)
    flaque_bouche(c, 100, 200, 198, t, 6, 45, 4.5, 9)

def x_dame_blanche(c, t):
    splat(c, 120, 270, 22, 11); splat(c, 195, 290, 16, 12)
    for i, x in enumerate((115, 140, 165)):  # trace de main ensanglantée sur la robe
        coulure(c, x, 250, 35 + 10 * i, 5, t, 0.7)
    coulure(c, 162, 200, 60, 6, t, 0.6)

def x_sans_visage(c, t):
    splat(c, 150, 280, 20, 21); splat(c, 120, 170, 9, 22, 0.9)
    coulure(c, 150, 150, 50, 3.5, t, 0.8)
    for s in (-1, 1):
        coulure(c, 150 + s * 22, 128, 45, 3.5, t + s, 1.1)

def x_croquemitaine(c, t):
    for i in range(4):
        y = 205 + i * 18 + 3 * math.sin(t * 3 + i)
        coulure(c, 95 + i * 4, y - 15, 22 + 6 * i, 3.5, t + i, 1.2)
    splat(c, 205, 270, 20, 31)
    # sourire qui saigne
    coulure(c, 135, 190, 30, 3, t, 1); coulure(c, 165, 190, 40, 3, t, 0.8)

def x_hurleur(c, t):
    for s in (-1, 1):
        larmes_sang(c, 150 + s * 32, 130, t + s, 70, 5)
    flaque_bouche(c, 135, 165, 225, t, 3, 60, 6, 41)
    splat(c, 110, 280, 18, 42)

def x_pantin(c, t):
    splat(c, 190, 95, 12, 51); splat(c, 120, 270, 18, 52)
    flaque_bouche(c, 125, 175, 194, t, 4, 30, 3.5, 53)

def x_skinwalker(c, t):
    splat(c, 150, 220, 15, 61)
    flaque_bouche(c, 140, 160, 230, t, 3, 55, 5, 62)
    for s in (-1, 1):
        coulure(c, 150 + s * 62, 46, 30, 3, t, 0.9)   # sang sur les bois
    splat(c, 75, 280, 22, 63)

def x_placard(c, t):
    # main ensanglantée sur le chambranle + traînée
    c.save(); c.translate(80, 250)
    c.set_source_rgba(*BLOOD, 0.9); ell(c, 0, 0, 16, 20); c.fill()
    for i in range(4):
        c.move_to(-12 + i * 8, -10); c.line_to(-16 + i * 9, -42 + abs(i - 1.5) * 6)
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    coulure(c, 80, 265, 45, 6, t, 0.8); coulure(c, 92, 262, 30, 4, t, 1.1)
    splat(c, 230, 300, 14, 71)

def x_ange(c, t):  # ange déchu, ailes tachées
    splat(c, 70, 150, 14, 81, 0.85); splat(c, 225, 120, 10, 82, 0.8)
    coulure(c, 172, 160, 30, 3, t, 0.7)

def x_chasseur(c, t):
    splat(c, 190, 260, 16, 91); splat(c, 90, 210, 10, 92, 0.8)

def x_sorciere(c, t):
    splat(c, 205, 260, 13, 101, 0.8)

def x_moine(c, t):
    for s in (-1, 1):
        coulure(c, 150 + s * 20, 150, 40, 3.5, t + s, 0.8)  # il pleure du sang en priant

def x_robot(c, t):
    splat(c, 190, 90, 12, 121, 0.85); coulure(c, 190, 100, 50, 4, t, 0.9)

def x_squelette(c, t):
    splat(c, 110, 80, 12, 131, 0.85); coulure(c, 185, 205, 35, 4, t, 1)

def x_poupee(c, t):
    for s in (-1, 1):
        larmes_sang(c, 150 + s * 28, 166, t + s, 40, 4)
    splat(c, 190, 280, 15, 141)

def x_ombre(c, t):
    pass

EXTRAS = {mimic: x_mimic, dame_blanche: x_dame_blanche, sans_visage: x_sans_visage, croquemitaine: x_croquemitaine,
          hurleur: x_hurleur, pantin: x_pantin, skinwalker: x_skinwalker, placard: x_placard,
          ange: x_ange, chasseur: x_chasseur, sorciere: x_sorciere, moine: x_moine, robot: x_robot,
          squelette: x_squelette, poupee: x_poupee, ombre: x_ombre}


# ------------------------------------------------------------- éclairage
_Y, _X = np.mgrid[0:CH, 0:CW].astype(np.float32)
_R = np.sqrt((_X - CW / 2) ** 2 + (_Y - CH * 0.45) ** 2) / (CH * 0.75)
VIGNETTE = np.clip(1.15 - _R ** 1.6, 0.15, 1)[..., None]
UPRAMP = np.clip((_Y - CH * 0.35) / (CH * 0.65), 0, 1)[..., None] ** 1.5
_rng = np.random.default_rng(3)
FOG = cv2.GaussianBlur(_rng.random((CH, CW * 2), np.float32), (0, 0), 18)
FOG = (FOG - FOG.min()) / (FOG.max() - FOG.min())

GRAIN = [np.random.default_rng(k).normal(0, 0.025, (CH, CW, 1)).astype(np.float32) for k in range(12)]

def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)

def flicker(t, seed):
    """Lumière qui grésille (néon défaillant)."""
    v = 0.9 + 0.1 * math.sin(t * 7.3 + seed) * math.sin(t * 2.1 + seed * 2)
    if (math.sin(t * 13 + seed * 5) > 0.985):
        v *= 0.45
    return v

def carte_fx(draw, tint, t, seed=0, bg_fn=None, spray=None, dark=0.7, light=1.0, bloom=1.0):
    tint = np.array(tint, np.float32)
    # 1. personnage + sang (le spray ne tombe que sur le personnage : OPERATOR_ATOP)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
    c = cairo.Context(s)
    draw(c, tuple(tint), t)
    ex = EXTRAS.get(draw)
    if ex:
        ex(c, t)
    c.set_operator(cairo.OPERATOR_ATOP)
    rnd = random.Random(seed * 7 + 1)
    for _ in range(spray if spray is not None else (3 if draw in [f for _, f in CAUCHEMARS] else 1)):
        x, y = rnd.uniform(60, 240), rnd.uniform(60, 300)
        splat(c, x, y, rnd.uniform(5, 9), rnd.randint(0, 9999), 0.8)
    s.flush()
    buf = np.ndarray((CH, CW, 4), np.uint8, s.get_data()).astype(np.float32) / 255
    a = buf[..., 3:4]
    col = buf[..., 2::-1].copy()  # RGB prémultiplié

    # 2. fond : dégradé teinté, faisceau de lumière du haut, brouillard qui dérive
    bg = np.zeros((CH, CW, 3), np.float32)
    bg += tint * 0.22 * np.clip(1.1 - _R, 0, 1)[..., None]
    beam = np.clip(1 - np.abs(_X - CW / 2 - 25 * math.sin(t * 0.4 + seed)) / (40 + _Y * 0.45), 0, 1) * np.clip(1 - _Y / CH, 0, 1)
    bg += (tint * 0.5 + 0.2) * 0.35 * beam[..., None]
    off = int((t * 18 + seed * 37) % CW)
    fog = FOG[:, off:off + CW][..., None]
    bg += tint * 0.18 * fog + 0.04 * fog
    if bg_fn is not None:  # décor dessiné (scène) à la place du fond généré
        sb = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
        cb = cairo.Context(sb); bg_fn(cb, t); sb.flush()
        decor = np.ndarray((CH, CW, 4), np.uint8, sb.get_data())[..., 2::-1].astype(np.float32) / 255
        bg = decor * 0.85 + bg * 0.35
    # 3. contre-jour : halo derrière la silhouette
    halo = blur(a[..., 0], 22)[..., None]
    bg = bg * (1 - a) + tint * 0.9 * halo * (1 - a)

    # 4. personnage : plus sombre, contraste, éclairage par en dessous + liseré lumineux
    col = col * dark
    # volume : occlusion sur les bords de la silhouette
    col *= (0.5 + 0.5 * np.clip(blur(a[..., 0], 9) * 1.4, 0, 1))[..., None]
    # ombre portée du personnage sur le décor
    sh = np.roll(np.roll(a[..., 0], 10, axis=0), 8, axis=1)
    bg *= (1 - 0.55 * blur(sh, 8))[..., None]
    col = np.clip((col - 0.5 * a) * 1.18 + 0.5 * a, 0, None)
    col += (tint * 0.55 + np.array([0.15, 0.0, 0.0], np.float32)) * UPRAMP * a * 0.55
    edge = np.clip(a[..., 0] - blur(a[..., 0], 5), 0, 1)[..., None] * 2.2
    rim = np.clip(tint * 1.1 + 0.35, 0, 1)
    col += rim * edge * a * 0.9 * light
    out = bg * (1 - a) + col

    # 5. bloom (yeux, halos, reflets) + brouillard devant
    lum = out.max(axis=2, keepdims=True)
    bright = np.clip((lum - 0.72) / 0.25, 0, 1) * out
    out += (blur(bright, 16) * 1.1 + blur(bright, 4) * 0.45) * bloom
    out += (tint * 0.12 + 0.03) * np.clip(fog - 0.45, 0, 1) * 1.6 * UPRAMP

    # 6. vignette, scintillement, grain
    out *= VIGNETTE * flicker(t, seed)
    out += GRAIN[(int(abs(t) * 30) + seed) % len(GRAIN)]
    out = np.clip(out, 0, 1)
    # aberration chromatique légère
    out[..., 0] = np.roll(out[..., 0], 1, axis=1); out[..., 2] = np.roll(out[..., 2], -1, axis=1)
    res = np.empty((CH, CW, 4), np.uint8)
    res[..., :3] = (out[..., ::-1] * 255).astype(np.uint8); res[..., 3] = 255
    surf = cairo.ImageSurface.create_for_data(res, cairo.FORMAT_ARGB32, CW, CH)
    return surf


def planche(path, liste, tint, t=0.6):
    S, CHh = CW, CH
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S * 4, (CHh + 44) * 2)
    c = cairo.Context(surf); c.set_source_rgb(0.03, 0.03, 0.05); c.paint()
    for i, (nom, fn) in enumerate(liste):
        x, y = (i % 4) * S, (i // 4) * (CHh + 44)
        c.set_source_surface(carte_fx(fn, tint, t, i), x, y); c.paint()
        c.set_source_rgb(1, 1, 1); c.select_font_face("Anton"); c.set_font_size(26)
        e = c.text_extents(nom); c.move_to(x + S / 2 - e.width / 2, y + CHh + 32); c.show_text(nom)
    surf.write_to_png(path)


if __name__ == "__main__":
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    planche(f"{d}/planche_cauchemars.png", CAUCHEMARS, (1, 0.18, 0.15))
    planche(f"{d}/planche_sauveurs.png", SAUVEURS, (0.3, 0.55, 1))
