"""Décors réalistes de « La Faucheuse contre Le Géant qui Sourit » : lac de montagne, forêt, cimetière,
intérieur de tente. Chaque décor est découpé en COUCHES (avec alpha) pour une caméra à parallaxe :
ciel, montagnes, forêt lointaine, eau, berge, premier plan. Même moteur que reel.py (albedo + lumière
numpy, textures fbm, bloom, étalonnage), calculé une fois et mis en cache.
"""
import math, random
import cairo, cv2
import numpy as np
from reel import (W, H, M, CW, CH, nouvelle, vers_np, vers_surf, cache, fbm, radial, couleur, bloom, etalonner,
                  grad_lin, grad_rad, poly)

LUNE = (790, 330, 62)          # position et rayon de la lune (écran)
HORIZON = 1230                 # ligne d'eau du lac


# --------------------------------------------------------------------------- outils
def _couche(fn, cle, post=None):
    """Dessine fn(c) sur une surface CW x CH (origine écran), applique post(img BGRA) et met en cache."""
    def f():
        s, c = nouvelle(); c.translate(M, M); fn(c)
        img = vers_np(s)
        if post: img = post(img)
        return vers_surf(img)
    return cache(cle, f)

def _texture(img, echelle=30, k=0.12, seed=1):
    n = fbm(CH, CW, echelle, 4, seed)
    img[..., :3] *= (1 + k * n[..., None])
    return img

def sapin(c, x, y, h, col, rnd, rim=None, rim_a=0.0):
    """Sapin réaliste : tronc et étages de branches tombantes irréguliers. (x, y) = pied."""
    w = h * rnd.uniform(0.32, 0.42)
    c.rectangle(x - h * 0.012, y - h * 0.12, h * 0.024, h * 0.12); c.set_source_rgb(*[v * 0.8 for v in col]); c.fill()
    n = int(10 + h / 40)
    for i in range(n):
        u = i / n
        yy = y - h * 0.08 - u * h * 0.92
        ww = w * (1 - u) ** 1.1 * rnd.uniform(0.85, 1.1) + 4
        c.move_to(x, yy - h * 0.09)
        for sgn in (-1, 1):
            pass
        c.move_to(x, yy - h * 0.1)
        c.curve_to(x - ww * 0.3, yy - h * 0.04, x - ww * 0.8, yy - h * 0.01, x - ww, yy + h * 0.02 * rnd.uniform(0.5, 1.5))
        for k in range(5):   # dents de branches
            xx = x - ww + (k + 0.5) * ww * 2 / 5
            c.line_to(xx, yy + h * 0.005 * rnd.uniform(-1, 3))
        c.line_to(x + ww, yy + h * 0.02 * rnd.uniform(0.5, 1.5))
        c.curve_to(x + ww * 0.8, yy - h * 0.01, x + ww * 0.3, yy - h * 0.04, x, yy - h * 0.1)
        c.close_path(); c.set_source_rgb(*[v * rnd.uniform(0.85, 1.1) for v in col]); c.fill()
        if rim:   # liseré de lune sur le côté droit des étages
            c.move_to(x + ww * 0.15, yy - h * 0.075); c.curve_to(x + ww * 0.5, yy - h * 0.03, x + ww * 0.8, yy, x + ww, yy + h * 0.015)
            c.set_source_rgba(*rim, rim_a); c.set_line_width(max(1.2, h * 0.006)); c.stroke()

def ligne_sapins(c, y, h0, h1, n, col, seed, x0=-M, x1=W + M, rim=None, rim_a=0.0):
    rnd = random.Random(seed)
    xs = sorted(rnd.uniform(x0, x1) for _ in range(n))
    for x in xs:
        sapin(c, x, y + rnd.uniform(-10, 25), rnd.uniform(h0, h1), col, rnd, rim, rim_a)


# --------------------------------------------------------------------------- ciel de nuit (commun)
def _ciel(c, y_bas=HORIZON):
    c.set_source(grad_lin(c, 0, -M, 0, y_bas, [(0, (0.012, 0.018, 0.045)), (0.55, (0.03, 0.05, 0.1)), (1, (0.1, 0.14, 0.22))])); c.paint()
    rnd = random.Random(4)
    for _ in range(420):   # étoiles (plus nombreuses en haut)
        x = rnd.uniform(-M, W + M); y = rnd.uniform(-M, y_bas) ** 1.0
        if rnd.random() < y / y_bas: continue
        r = rnd.choice((0.8, 1.0, 1.2, 1.6, 2.2)); a = rnd.uniform(0.3, 1)
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(0.85, 0.9, 1, a); c.fill()
    # voie lactée diffuse
    for k in range(60):
        x = -100 + k * 22 + rnd.uniform(-30, 30); y = 120 + k * 9 + rnd.uniform(-60, 60)
        c.save(); c.translate(x, y); c.rotate(0.4); c.scale(1, 0.3); c.arc(0, 0, rnd.uniform(40, 110), 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.5, 0.55, 0.75, 0.025); c.fill()
    lx, ly, lr = LUNE
    c.set_source(grad_rad(c, lx, ly, lr, lr * 6, [(0, (0.6, 0.68, 0.85, 0.35)), (1, (0.6, 0.68, 0.85, 0))])); c.paint()
    c.arc(lx, ly, lr, 0, 2 * math.pi); c.set_source(grad_rad(c, lx - 15, ly - 15, 5, lr, [(0, (1, 1, 0.97)), (1, (0.85, 0.86, 0.82))])); c.fill()
    for (dx, dy, r) in ((-18, -10, 14), (12, 18, 10), (20, -22, 7), (-8, 26, 6)):   # mers lunaires
        c.arc(lx + dx, ly + dy, r, 0, 2 * math.pi); c.set_source_rgba(0.55, 0.57, 0.6, 0.35); c.fill()
    for k in range(9):   # nuages fins éclairés par la lune
        x = rnd.uniform(-100, 1180); y = rnd.uniform(200, 760)
        for j in range(6):
            c.save(); c.translate(x + j * 60, y + rnd.uniform(-10, 10)); c.scale(1, 0.22); c.arc(0, 0, rnd.uniform(70, 150), 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.35, 0.4, 0.55, 0.06); c.fill()

def ciel():
    def post(img):
        img[..., :3] = bloom(img[..., :3], 0.75, 18, 0.5)
        return img
    return _couche(_ciel, "m-ciel", post)


# --------------------------------------------------------------------------- lac de montagne (couches)
def _montagnes(c):
    rnd = random.Random(12)
    for plan, (base, haut, col, neige) in enumerate(((1120, 640, (0.12, 0.15, 0.22), 0.55), (1180, 820, (0.08, 0.1, 0.15), 0.35))):
        pts = [(-M, base)]
        x = -M; y = base - 200
        while x < W + M:
            x += rnd.uniform(40, 120); y = min(base - 40, max(haut, y + rnd.uniform(-130, 130)))
            pts.append((x, y))
        pts.append((W + M, base)); pts.append((W + M, base + 200)); pts.append((-M, base + 200))
        poly(c, pts); c.set_source(grad_lin(c, 0, haut, 0, base, [(0, col), (1, tuple(v * 1.4 + 0.04 for v in col))])); c.fill()
        # neige sur les crêtes, côté lune (droite)
        for (x0, y0), (x1, y1) in zip(pts[1:-4], pts[2:-3]):
            if y0 < haut + 260 or y1 < haut + 260:
                top = (x0, y0) if y0 < y1 else (x1, y1)
                c.move_to(*top); c.line_to(top[0] + 50, top[1] + 90); c.line_to(top[0] + 12, top[1] + 70); c.line_to(top[0] - 30, top[1] + 95); c.close_path()
                c.set_source_rgba(0.7, 0.76, 0.88, neige); c.fill()
        # brume au pied
        c.rectangle(-M, base - 160, CW, 260)
        c.set_source(grad_lin(c, 0, base - 160, 0, base + 60, [(0, (0.2, 0.24, 0.32, 0)), (1, (0.2, 0.24, 0.32, 0.5))])); c.fill()

def montagnes():
    """Deux chaînes calculées en champ de hauteur numpy : neige sur les crêtes, versants éclairés
    par la lune (à droite), ravines verticales, brume au pied."""
    def f():
        img = np.zeros((CH, CW, 4), np.float32)
        xs = np.arange(CW, dtype=np.float32)
        Y = np.arange(CH, dtype=np.float32)[:, None]
        rng = np.random.default_rng(12)
        for (base, haut, amp, col, sd) in ((1120 + M, 700 + M, 1.0, (0.13, 0.16, 0.24), 1), (1190 + M, 900 + M, 0.8, (0.07, 0.09, 0.13), 2)):
            h = np.zeros(CW, np.float32)
            for k, (fr, am) in enumerate(((1 / 420, 1), (1 / 190, 0.45), (1 / 80, 0.18), (1 / 31, 0.06))):
                ph = rng.uniform(0, 6.28)
                h += am * (1 - np.abs(np.sin(xs * fr * math.pi + ph))) ** 1.0   # crêtes pointues
            h = (h - h.min()) / (h.max() - h.min())
            ligne = base - (base - haut) * h * amp                          # y de la crête
            dans = np.clip(Y - ligne[None, :], 0, 1.5).clip(0, 1)
            pente = np.gradient(ligne)                                     # < 0 : monte vers la droite
            eclaire = np.clip(-pente[None, :] * 0.6 + 0.35, 0.05, 1.2)
            rav = fbm(CH, CW, 30, 4, sd, (1, 2.5))                           # ravines verticales
            prof = (Y - ligne[None, :])
            neige = np.clip(1 - prof / (60 + 160 * h[None, :] ** 2) + 0.3 * rav, 0, 1) * np.clip((h[None, :] - 0.4) * 4, 0, 1)
            neige = neige * np.clip(rav * 1.5 + 0.6, 0, 1)
            c0 = couleur(col)
            roche = c0 * (0.7 + 0.5 * eclaire[..., None]) * (1 + 0.25 * rav[..., None])
            sn = couleur((0.42, 0.47, 0.6)) * (0.35 + 0.45 * eclaire[..., None])
            rgb = roche * (1 - neige[..., None]) + sn * neige[..., None]
            rgb = rgb * 0.75 + couleur((0.1, 0.13, 0.2)) * 0.25 * sd   # perspective aérienne
            br = np.clip((Y - (base - 220)) / 260, 0, 1)                    # brume au pied
            rgb = rgb * (1 - 0.6 * br[..., None]) + couleur((0.2, 0.24, 0.32)) * 0.6 * br[..., None]
            img[..., :3] = img[..., :3] * (1 - dans[..., None]) + rgb * dans[..., None]
            img[..., 3] = np.maximum(img[..., 3], dans)
        img[..., :3] *= img[..., 3:]
        return vers_surf(img)
    return cache("m-montagnes2", f)

def _foret_loin(c):
    ligne_sapins(c, HORIZON + 5, 90, 200, 120, (0.025, 0.04, 0.05), 21, rim=(0.5, 0.6, 0.8), rim_a=0.25)

def foret_loin():
    return _couche(_foret_loin, "m-foret-loin")

def _lac(c):
    """L'eau : reflet du ciel, des montagnes (sombre) et traînée de lune."""
    c.rectangle(-M, HORIZON, CW, CH); c.set_source(grad_lin(c, 0, HORIZON, 0, 1700, [(0, (0.08, 0.11, 0.17)), (1, (0.02, 0.03, 0.05))])); c.fill()
    rnd = random.Random(3)
    for j in range(90):   # traînée de lune
        y = HORIZON + 8 + j * 5.2
        if y > 1640: break
        w = (40 + 3 * j) * rnd.uniform(0.4, 1.2)
        c.rectangle(LUNE[0] - w / 2 + rnd.uniform(-25, 25), y, w, 2.4); c.set_source_rgba(0.75, 0.8, 0.95, 0.5 * (1 - j / 90)); c.fill()
    for j in range(40):   # reflets des sapins (bandes sombres)
        y = HORIZON + j * 3
        c.rectangle(-M, y, CW, 2); c.set_source_rgba(0, 0, 0, 0.25 * (1 - j / 40)); c.fill()

def lac():
    return _couche(_lac, "m-lac")

TENTE = (330, 1660, 1.0)      # pied gauche de la tente sur la berge (x, y, échelle)

def tente(c, x, y, s, lum=1.0):
    """Tente dôme (albedo) : (x, y) = centre du sol."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-190, 0); c.curve_to(-170, -150, -60, -230, 0, -232); c.curve_to(60, -230, 170, -150, 190, 0); c.close_path()
    c.set_source(grad_lin(c, -190, 0, 190, 0, [(0, (0.6, 0.28, 0.1)), (0.55, (0.85, 0.42, 0.14)), (1, (0.45, 0.2, 0.08))])); c.fill()
    for k in (-1, 0, 1):   # arceaux
        c.move_to(-190 + 20 * k, 0); c.curve_to(-100 + 60 * k, -260, 100 + 60 * k, -260, 190 + 20 * k, 0)
        c.set_source_rgba(0.2, 0.08, 0.02, 0.35); c.set_line_width(4); c.stroke()
    c.move_to(-70, 0); c.curve_to(-60, -110, -20, -165, 0, -168); c.curve_to(20, -165, 60, -110, 70, 0); c.close_path()   # porte
    c.set_source_rgb(0.4, 0.18, 0.06); c.fill()
    c.move_to(0, -166); c.line_to(0, 0); c.set_source_rgba(0.15, 0.05, 0.0, 0.6); c.set_line_width(3); c.stroke()
    for sgn in (-1, 1):   # haubans
        c.move_to(sgn * 150, -110); c.line_to(sgn * 300, 10); c.set_source_rgba(0.7, 0.7, 0.65, 0.4); c.set_line_width(2); c.stroke()
    c.restore()

def _berge(c):
    rnd = random.Random(8)
    # rive : herbe sombre, cailloux, sentier
    c.move_to(-M, 1560)
    for k in range(30): c.line_to(-M + k * 45, 1560 + 30 * math.sin(k * 0.7) + rnd.uniform(-15, 15))
    c.line_to(W + M, CH); c.line_to(-M, CH); c.close_path()
    c.set_source(grad_lin(c, 0, 1540, 0, H + M, [(0, (0.08, 0.1, 0.08)), (1, (0.02, 0.025, 0.02))])); c.fill()
    for _ in range(26):   # galets sur la rive
        x = rnd.uniform(-60, 1140); y = rnd.uniform(1570, 1640); r = rnd.uniform(8, 26)
        c.save(); c.translate(x, y); c.scale(1, 0.55); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, x + r * 0.3, y - r * 0.3, 1, r, [(0, (0.4, 0.42, 0.45)), (1, (0.12, 0.13, 0.14))])); c.fill()
    for _ in range(500):   # herbes
        x = rnd.uniform(-M, W + M); y = rnd.uniform(1580, H + M); L = rnd.uniform(15, 50) * (0.5 + (y - 1580) / 400)
        c.move_to(x, y); c.curve_to(x + 3, y - L * 0.5, x + rnd.uniform(-10, 10), y - L * 0.8, x + rnd.uniform(-14, 14), y - L)
        g = rnd.uniform(0.04, 0.12); c.set_source_rgba(g, g * 1.25, g, 0.9); c.set_line_width(rnd.uniform(1.5, 3.5)); c.stroke()
    tente(c, *TENTE)
    # pierres du feu de camp éteint
    for k in range(7):
        a = k / 7 * 2 * math.pi
        c.save(); c.translate(640 + 45 * math.cos(a), 1700 + 14 * math.sin(a)); c.scale(1, 0.6); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.25, 0.25, 0.25); c.fill()

def berge():
    def post(img):
        img = _texture(img, 18, 0.18, 5)
        # lueur chaude de la lanterne dans la tente + éclairage lunaire froid
        x, y, s = TENTE
        lum = 0.55 + 0.25 * radial(CH, CW, LUNE[0] + M, 900 + M, 1600, 1.0)[..., None] * couleur((0.7, 0.8, 1.0))
        lum = lum + radial(CH, CW, x + M, y - 90 + M, 420, 1.6)[..., None] * couleur((1.0, 0.6, 0.25)) * 1.2
        img[..., :3] *= lum
        # la toile de tente est translucide : elle rayonne
        img[..., :3] += radial(CH, CW, x + M, y - 100 + M, 170, 1.4)[..., None] * couleur((1, 0.55, 0.2)) * 0.6 * img[..., 3:]
        return img
    return _couche(_berge, "m-berge", post)

def _premier_plan(c):
    rnd = random.Random(31)
    for x in (-150, 1230):   # grands sapins flous au bord du cadre
        sapin(c, x, H + 120, rnd.uniform(1500, 1800), (0.01, 0.015, 0.02), rnd)

def premier_plan():
    def post(img):
        return cv2.GaussianBlur(img, (0, 0), 6)
    return _couche(_premier_plan, "m-pp", post)


def brume(t, y, a=0.25, seed=0, vit=12):
    """Bande de brume animée (surface 1200 x 500 réutilisée, translatée)."""
    def f():
        n = fbm(500, 1600, 120, 4, seed)
        m = np.clip(n * 0.9 + 0.35, 0, 1) * np.sin(np.linspace(0, math.pi, 500))[:, None] ** 1.5
        img = np.zeros((500, 1600, 4), np.float32)
        img[..., :3] = couleur((0.6, 0.66, 0.78)) * m[..., None]; img[..., 3] = m
        return vers_surf(img)
    return cache(f"brume-{seed}", f)


def paysage_lac(c, t, px=0.0, py=0.0, z=1.0, geant=None, lum_tente=1.0):
    """Compose le lac en parallaxe. px, py : déplacement de caméra (pixels au premier plan) ;
    geant(c) : dessin inséré entre les montagnes et la forêt lointaine."""
    from reel import poser
    for surf, k in ((ciel(), 0.05), (montagnes(), 0.15)):
        poser(c, surf, px * k, py * k, 1 + (z - 1) * (0.3 + k))
    if geant:
        c.save(); c.translate(px * 0.25, py * 0.25); geant(c); c.restore()
    poser(c, foret_loin(), px * 0.3, py * 0.3, 1 + (z - 1) * 0.6)
    poser(c, lac(), px * 0.4, py * 0.4, 1 + (z - 1) * 0.7)
    # scintillement de la lune sur l'eau
    rnd = random.Random(int(t * 8))
    for _ in range(30):
        x = LUNE[0] + rnd.gauss(0, 60) + px * 0.4; y = HORIZON + rnd.uniform(10, 380) + py * 0.4
        c.rectangle(x, y, rnd.uniform(6, 30), 2); c.set_source_rgba(0.9, 0.95, 1, rnd.uniform(0.2, 0.6)); c.fill()
    b = brume(t, 0, seed=1)
    c.save(); c.translate(-260 + (t * 14) % 260 + px * 0.45, HORIZON - 200 + py * 0.45); c.set_source_surface(b, 0, 0); c.paint_with_alpha(0.22); c.restore()
    poser(c, berge(), px * 0.8, py * 0.8, 1 + (z - 1) * 0.9)
    # lanterne qui vacille dans la tente
    x, y, s = TENTE
    fl = lum_tente * (0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7.3))
    c.set_source(grad_rad(c, x + px * 0.8, y - 100 + py * 0.8, 10, 260, [(0, (1, 0.6, 0.25, 0.28 * fl)), (1, (1, 0.6, 0.25, 0))])); c.paint()
    poser(c, premier_plan(), px * 1.3, py * 1.3, 1 + (z - 1) * 1.2)


# --------------------------------------------------------------------------- forêt (fuite)
def _sous_bois(c, seed, n, h0, col, y, rim_a):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(-M - 100, W + M + 100); w = rnd.uniform(*h0)
        c.rectangle(x - w / 2, -M, w, y + M)
        c.set_source(grad_lin(c, x - w / 2, 0, x + w / 2, 0, [(0, col), (0.7, tuple(v * 1.2 for v in col)), (1, tuple(v + rim_a for v in col))])); c.fill()
        for k in range(int(rnd.uniform(2, 6))):   # branches mortes
            yy = rnd.uniform(0, y * 0.7); sgn = rnd.choice((-1, 1)); L = rnd.uniform(40, 140) * w / 40
            c.move_to(x, yy); c.line_to(x + sgn * L, yy - L * 0.4); c.set_source_rgb(*col); c.set_line_width(max(2, w * 0.12)); c.stroke()

def foret_couche(i):
    """Couches de troncs pour la fuite : 0 = lointaine (brumeuse), 1 = moyenne, 2 = proche (floue)."""
    def f(c):
        if i == 0:
            c.set_source(grad_lin(c, 0, 0, 0, H, [(0, (0.04, 0.06, 0.1)), (1, (0.12, 0.15, 0.2))])); c.paint()
            _sous_bois(c, 1, 50, (14, 30), (0.08, 0.1, 0.14), H + M, 0.05)
            for k in range(7):   # rais de lune entre les arbres
                x = 100 + k * 160
                c.move_to(x, -M); c.line_to(x + 60, -M); c.line_to(x + 260, H + M); c.line_to(x + 140, H + M); c.close_path()
                c.set_source_rgba(0.6, 0.7, 0.9, 0.05); c.fill()
        elif i == 1:
            _sous_bois(c, 2, 16, (30, 60), (0.03, 0.035, 0.05), H + M, 0.12)
            rnd = random.Random(5)   # sol : fougères, racines
            c.rectangle(-M, 1620, CW, 400); c.set_source(grad_lin(c, 0, 1620, 0, H + M, [(0, (0.05, 0.06, 0.05)), (1, (0.02, 0.02, 0.02))])); c.fill()
            for _ in range(260):
                x = rnd.uniform(-M, W + M); y = rnd.uniform(1600, H + M); L = rnd.uniform(30, 90)
                c.move_to(x, y); c.curve_to(x + 10, y - L * 0.6, x + rnd.uniform(-30, 30), y - L, x + rnd.uniform(-40, 40), y - L * 1.1)
                c.set_source_rgba(0.05, 0.08, 0.05, 0.9); c.set_line_width(3); c.stroke()
        else:
            _sous_bois(c, 3, 4, (110, 190), (0.01, 0.012, 0.015), H + M, 0.03)
    def post(img):
        img = _texture(img, 14, 0.15, 10 + i)
        if i == 2: img = cv2.GaussianBlur(img, (0, 0), 9)
        return img
    return _couche(f, f"m-foret{i}", post)


# --------------------------------------------------------------------------- cimetière
CHAPELLE = (760, 1180)      # pied de la chapelle (centre)

def _cimetiere(c):
    rnd = random.Random(17)
    # colline et vieil arbre mort
    c.move_to(-M, 1150); c.curve_to(300, 1080, 700, 1120, W + M, 1100); c.line_to(W + M, CH); c.line_to(-M, CH); c.close_path()
    c.set_source(grad_lin(c, 0, 1080, 0, H + M, [(0, (0.07, 0.08, 0.09)), (1, (0.015, 0.02, 0.02))])); c.fill()
    def branche(x, y, a, L, w, d):
        if d == 0 or L < 8: return
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        c.move_to(x, y); c.line_to(x2, y2); c.set_source_rgb(0.03, 0.03, 0.035); c.set_line_width(w); c.stroke()
        for s in (-1, 1):
            branche(x2, y2, a + s * rnd.uniform(0.25, 0.6), L * rnd.uniform(0.62, 0.78), w * 0.65, d - 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    branche(150, 1180, -math.pi / 2 - 0.15, 220, 34, 8)
    # chapelle : nef, clocher, cloche, porte, vitrail
    x, y = CHAPELLE
    poly(c, [(x - 170, y), (x - 170, y - 330), (x, y - 470), (x + 170, y - 330), (x + 170, y)])
    c.set_source(grad_lin(c, x - 170, 0, x + 170, 0, [(0, (0.12, 0.12, 0.13)), (0.6, (0.2, 0.2, 0.21)), (1, (0.28, 0.29, 0.31))])); c.fill()
    for k in range(14):   # pierres
        for j in range(8):
            c.rectangle(x - 170 + j * 43 + (k % 2) * 20, y - 330 + k * 24, 40, 22); c.set_source_rgba(0, 0, 0, rnd.uniform(0.05, 0.2)); c.set_line_width(1.5); c.stroke()
    poly(c, [(x - 60, y - 470), (x - 60, y - 700), (x, y - 780), (x + 60, y - 700), (x + 60, y - 470)])
    c.set_source(grad_lin(c, x - 60, 0, x + 60, 0, [(0, (0.12, 0.12, 0.13)), (1, (0.3, 0.31, 0.33))])); c.fill()
    c.rectangle(x - 34, y - 680, 68, 90); c.set_source_rgb(0.02, 0.02, 0.025); c.fill()   # arche du clocher
    c.move_to(x - 22, y - 610); c.curve_to(x - 22, y - 650, x + 22, y - 650, x + 22, y - 610); c.close_path()
    c.set_source(grad_lin(c, x - 22, 0, x + 22, 0, [(0, (0.35, 0.25, 0.1)), (1, (0.75, 0.6, 0.3))])); c.fill()   # cloche
    c.move_to(x, y - 780); c.line_to(x, y - 840); c.move_to(x - 22, y - 818); c.line_to(x + 22, y - 818)
    c.set_source_rgb(0.15, 0.15, 0.16); c.set_line_width(8); c.stroke()   # croix
    c.move_to(x - 50, y); c.line_to(x - 50, y - 120); c.curve_to(x - 50, y - 180, x + 50, y - 180, x + 50, y - 120); c.line_to(x + 50, y); c.close_path()
    c.set_source_rgb(0.05, 0.035, 0.025); c.fill()
    c.arc(x, y - 260, 34, 0, 2 * math.pi); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    # grille en fer forgé
    for k in range(40):
        xx = -M + k * 34
        c.move_to(xx, 1190); c.line_to(xx, 1080); c.set_source_rgb(0.03, 0.03, 0.035); c.set_line_width(4); c.stroke()
        c.move_to(xx - 6, 1086); c.line_to(xx, 1068); c.line_to(xx + 6, 1086); c.fill()
    c.rectangle(-M, 1110, CW, 5); c.fill()

def tombe(c, x, y, s, kind, rnd):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(rnd.uniform(-0.08, 0.08))
    g = rnd.uniform(0.17, 0.27); col = (g, g, g * 1.04)
    if kind == 0:   # stèle arrondie
        c.move_to(-60, 0); c.line_to(-60, -150); c.curve_to(-60, -215, 60, -215, 60, -150); c.line_to(60, 0); c.close_path()
    elif kind == 1:   # croix
        c.rectangle(-16, -220, 32, 220); c.rectangle(-60, -175, 120, 30)
    else:   # stèle carrée penchée
        c.rectangle(-55, -170, 110, 170)
    c.set_source(grad_lin(c, -60, 0, 60, 0, [(0, tuple(v * 0.45 for v in col)), (0.65, col), (1, tuple(min(1, v * 1.25) for v in col))])); c.fill_preserve()
    c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(2); c.stroke()
    for _ in range(6):   # lichen / taches
        c.arc(rnd.uniform(-50, 50), rnd.uniform(-160, -10), rnd.uniform(4, 14), 0, 2 * math.pi); c.set_source_rgba(0.2, 0.25, 0.15, 0.25); c.fill()
    c.restore()

def _tombes(c, plan):
    rnd = random.Random(40 + plan)
    rangs = ((1230, 0.45, 9), (1330, 0.6, 7), (1470, 0.85, 5)) if plan == 0 else ((1700, 1.25, 3), (1900, 1.7, 3))
    for (y, s, n) in rangs:
        for k in range(n):
            x = -40 + (k + rnd.uniform(0.1, 0.9)) * (W + 80) / n
            if plan == 0 and abs(x - CHAPELLE[0]) < 120 * s and y < 1300: continue
            tombe(c, x, y + rnd.uniform(-15, 15), s, rnd.randrange(3), rnd)
            for _ in range(int(30 * s)):   # herbes au pied
                xx = x + rnd.uniform(-80, 80) * s; L = rnd.uniform(10, 40) * s
                c.move_to(xx, y + 4); c.line_to(xx + rnd.uniform(-8, 8), y - L); c.set_source_rgba(0.05, 0.07, 0.05, 0.9); c.set_line_width(2 * s); c.stroke()

def cimetiere():
    def f(c):
        _cimetiere(c); _tombes(c, 0)
    def post(img):
        img = _texture(img, 16, 0.2, 7)
        lum = 0.5 + 0.7 * radial(CH, CW, LUNE[0] + M + 200, 600 + M, 1700, 1.2)[..., None] * couleur((0.75, 0.82, 1.0))
        img[..., :3] *= lum
        x, y = CHAPELLE   # vitrail faiblement éclairé
        img[..., :3] += radial(CH, CW, x + M, y - 260 + M, 70, 1.5)[..., None] * couleur((1, 0.7, 0.35)) * 0.5
        return img
    return _couche(f, "m-cimetiere", post)

def cimetiere_pp():
    def post(img):
        img = _texture(img, 16, 0.2, 9)
        img[..., :3] *= 0.55
        return cv2.GaussianBlur(img, (0, 0), 4)
    return _couche(lambda c: _tombes(c, 1), "m-cim-pp", post)

def paysage_cimetiere(c, t, px=0.0, py=0.0, z=1.0, geant=None, entre=None):
    """Ciel, chapelle et tombes ; geant(c) derrière la chapelle ; entre(c) devant les tombes, derrière le premier plan."""
    from reel import poser
    poser(c, ciel(), px * 0.05, py * 0.05, 1 + (z - 1) * 0.3)
    if geant:
        c.save(); c.translate(px * 0.3, py * 0.3); geant(c); c.restore()
    poser(c, cimetiere(), px * 0.5, py * 0.5, 1 + (z - 1) * 0.7)
    b = brume(t, 0, seed=2)
    c.save(); c.translate(-300 + (t * 20) % 300 + px * 0.6, 1100 + py * 0.6); c.set_source_surface(b, 0, 0); c.paint_with_alpha(0.3); c.restore()
    if entre:
        entre(c)
    c.save(); c.translate(-200 + (t * 35) % 200 + px * 0.9, 1450 + py * 0.9); c.set_source_surface(brume(t, 0, seed=3), 0, 0); c.paint_with_alpha(0.22); c.restore()
    poser(c, cimetiere_pp(), px * 1.2, py * 1.2, 1 + (z - 1) * 1.1)


# --------------------------------------------------------------------------- intérieur de la tente
def _tente_int(c, jour=False):
    # parois de toile en perspective, faîtière au centre
    base = (0.62, 0.42, 0.26) if not jour else (0.8, 0.6, 0.4)
    poly(c, [(-M, -M), (540, -M), (540, 1250), (-M, H + M)])
    c.set_source(grad_lin(c, -M, 0, 540, 0, [(0, tuple(v * 0.55 for v in base)), (1, base)])); c.fill()
    poly(c, [(540, -M), (W + M, -M), (W + M, H + M), (540, 1250)])
    c.set_source(grad_lin(c, 540, 0, W + M, 0, [(0, base), (1, tuple(v * 0.7 for v in base))])); c.fill()
    for k in range(9):   # coutures et plis de toile
        y = 100 + k * 150
        c.move_to(-M, y + 80); c.curve_to(200, y + 40, 400, y + 10, 540, y); c.curve_to(700, y + 10, 900, y + 40, W + M, y + 80)
        c.set_source_rgba(0.3, 0.12, 0.03, 0.25); c.set_line_width(3); c.stroke()
    c.move_to(540, -M); c.line_to(540, 1250); c.set_source_rgba(0.25, 0.1, 0.02, 0.6); c.set_line_width(8); c.stroke()
    # sol : tapis de sol, duvet, sac à dos
    poly(c, [(-M, H + M), (540, 1250), (W + M, H + M)]); c.set_source_rgb(0.12, 0.14, 0.16); c.fill()
    c.move_to(150, H + M); c.curve_to(250, 1500, 700, 1420, 800, 1500); c.curve_to(900, 1600, 950, 1800, 1000, H + M); c.close_path()
    c.set_source(grad_lin(c, 150, 0, 1000, 0, [(0, (0.08, 0.15, 0.3)), (0.5, (0.15, 0.25, 0.45)), (1, (0.06, 0.1, 0.2))])); c.fill()
    for k in range(6):
        c.move_to(250 + k * 120, 1460 + k * 10); c.curve_to(280 + k * 120, 1600, 260 + k * 130, 1800, 300 + k * 120, H + M)
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5); c.stroke()
    # lanterne accrochée au faîte
    c.move_to(540, 300); c.line_to(540, 420); c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(3); c.stroke()
    c.rectangle(515, 420, 50, 70); c.set_source_rgb(1, 0.85, 0.5); c.fill()
    c.rectangle(510, 410, 60, 12); c.rectangle(510, 488, 60, 12); c.set_source_rgb(0.15, 0.15, 0.15); c.fill()

def tente_interieur(jour=False):
    def post(img):
        img = _texture(img, 10, 0.08, 12)
        n = fbm(CH, CW, 4, 2, 13, (1, 3))   # trame du tissu
        img[..., :3] *= (1 + 0.05 * n[..., None])
        if jour:
            lum = 0.9 + 0.3 * radial(CH, CW, 900 + M, 300 + M, 1500, 1.0)[..., None]
        else:
            lum = 0.25 + 1.4 * radial(CH, CW, 540 + M, 455 + M, 900, 1.4)[..., None] * couleur((1, 0.75, 0.45))
            lum = lum + 0.25 * radial(CH, CW, 1100 + M, 200 + M, 1200, 1.2)[..., None] * couleur((0.5, 0.6, 1.0))
        img[..., :3] *= lum
        if not jour:
            img[..., :3] += radial(CH, CW, 540 + M, 455 + M, 60, 1.5)[..., None] * couleur((1, 0.8, 0.5)) * 1.2
            img[..., :3] = bloom(img[..., :3], 0.7, 25, 0.6)
        return img
    return _couche(lambda c: _tente_int(c, jour), f"m-tente-{jour}", post)
