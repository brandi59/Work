"""Scène « roue du destin » avec les cartes légendes (cartes.py).

Usage : python3 roue.py <sortie.mp4> [index_bleu] [index_rouge]
"""
import math, random, subprocess, sys, wave, os
import cairo, cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartes import CARD_W, CARD_H
from formes import carte
import cartes, anime
from noms import renommer
BLEUE = renommer(cartes.BLEUE + anime.BLEUE_PLUS)
ROUGE = renommer(cartes.ROUGE + anime.ROUGE_PLUS)
from fond import fond, ligne_energie, badge_vs
from typo import titre_fx, texte_simple, GOTH, METAL
import selection as SEL
import ambiance as AMB

W, H, FPS = 1080, 1920, 30
SPIN = 4.3
T_FINAL = SPIN + 0.6 + 1.4          # titre « X VS Y » sur la roue
T_TRANS = T_FINAL + 1.0             # les cartes quittent la roue
T_ARRIVE = T_TRANS + 0.8            # face-à-face en place
T_CLASH = T_ARRIVE + 0.35           # les cartes s'entrechoquent
T_IMPACT = T_CLASH + 0.17
DUR = T_IMPACT + 3.2
IMPACTS = (SPIN, SPIN + 0.6, T_IMPACT)
STEP = 236
BLEU, ROUGE_C = (0.25, 0.55, 1), (0.95, 0.15, 0.2)


def ease_out(t, p=3.2):
    t = min(max(t, 0), 1); return 1 - (1 - t) ** p

def back_out(t, s=2.2):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def titre(c, s, x, y, size, font="Anton", fill=(1, 1, 1), sw=0, glow=None, spacing=0, scale=1.0):
    c.save(); c.select_font_face(font); c.set_font_size(size)
    widths = [c.text_extents(ch).x_advance for ch in s]
    tw = sum(widths) + spacing * (len(s) - 1)
    c.translate(x, y); c.scale(scale, scale)
    c.new_path(); xx = -tw / 2
    e = c.text_extents(s)
    for ch, w in zip(s, widths):
        c.move_to(xx, e.height / 2); c.text_path(ch); xx += w + spacing
    path = c.copy_path()
    if glow:
        for k, a in ((30, 0.07), (18, 0.12), (9, 0.22)):
            c.new_path(); c.append_path(path); c.set_source_rgba(*glow, a); c.set_line_width(k)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    if sw:
        c.new_path(); c.append_path(path); c.set_source_rgb(0, 0, 0); c.set_line_width(sw)
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.new_path(); c.append_path(path); c.set_source_rgb(*fill); c.fill()
    c.restore()


def demi_roue(c, y0, liste, col, petit, grand, offset, t, gagne, vitesse=0.0, sans_choisie=False):
    cy = y0 + 345
    choc = (t - gagne) if gagne else None
    # zoom « coup de poing » à l'arrêt
    if choc is not None and choc < 0.4:
        z = 1 + 0.05 * (1 - choc / 0.4) ** 2
        c.translate(W / 2, cy + CARD_H / 2); c.scale(z, z); c.translate(-W / 2, -cy - CARD_H / 2)
    # secousse de caméra à l'arrêt
    if choc is not None and choc < 0.45:
        k = (1 - choc / 0.45) ** 2
        c.translate(14 * k * math.sin(choc * 90), 10 * k * math.cos(choc * 70))
    fond(c, y0, col, t, vitesse, choc, cy + CARD_H / 2)
    # titres
    ki = t - (0.0 if col is BLEU else 0.12)       # entrée : les titres s'écrasent à l'écran
    kt = 1.0 if ki > 0.5 else (1.7 - 0.7 * SEL.back_out(ki / 0.35, 1.8) if ki > 0 else 0)
    if kt:
        texte_simple(c, petit, W / 2, y0 + 108, 64, font=GOTH, fill=(0.93, 0.93, 0.97), sw=9, glow=col, spacing=6,
                     scale=min(kt, 1.3), alpha=min(1, max(ki, 0) / 0.15))
        titre_fx(c, grand, W / 2, y0 + 212, 118, "glace" if col is BLEU else "sang", t, maxw=1000, seed=int(y0), scale=kt)
    # cartes (les plus éloignées d'abord)
    rouge = col is not BLEU
    n = len(liste); f = offset / STEP; base = math.floor(f)
    sel = round(f) % n
    dim = 1 - 0.85 * SEL.ease(choc / 0.4) if choc is not None else 1.0
    grossit = 1 + 0.1 * SEL.back_out(choc / 0.45) if choc is not None else 1.0
    ks = sorted(range(-4, 5), key=lambda k: -abs(base + k - f))
    flou = vitesse > 0.08               # flou de mouvement réel pendant le tirage
    if flou:
        cible = c
        tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H // 2); c = cairo.Context(tmp); c.translate(0, -y0)
    for k in ks:
        i = base + k; d = i - f
        choisie = choc is not None and abs(d) < 0.01
        if choisie and sans_choisie:
            continue
        th = d * 0.43                         # roue en cylindre : les cartes tournent autour d'un axe
        if abs(th) > 1.5:
            continue
        sc = (1 - 0.1 * min(abs(d), 2)) * (grossit if choisie else 1)
        x = W / 2 + 560 * math.sin(th)
        sx = 0.35 + 0.65 * math.cos(th)
        c.save(); c.translate(x, cy + CARD_H / 2 + 12 * min(abs(d), 2)); c.scale(sc * sx, sc)
        c.transform(cairo.Matrix(1, -0.12 * math.sin(th), 0, 1, 0, 0))
        c.translate(-CARD_W / 2, -CARD_H / 2)
        actif = max(0.35, 1 - 0.5 * min(abs(d), 1.4))
        if choisie:
            SEL.halo_carte(c, rouge, liste[sel][4], min(1, choc / 0.25), t)
        else:
            actif = max(0.1, actif * dim)
        carte(c, liste[i % n], i % n, col, t + i * 1.3, actif=actif)
        if choisie:
            SEL.liseré(c, rouge, liste[sel][4], min(1, choc / 0.25), t)
            if rouge:
                SEL.griffes(c, choc, t)
        c.restore()
    if flou:
        tmp.flush(); arr = np.ndarray((H // 2, W, 4), np.uint8, tmp.get_data())
        kb = int(6 + 80 * vitesse); arr[:] = cv2.blur(arr, (kb, 1)); tmp.mark_dirty()
        c = cible; c.set_source_surface(tmp, 0, y0); c.paint()
    AMB.brouillard(c, cy + CARD_H - 150, 260, col, t, a=0.42, vit=30 + 300 * vitesse, seed=int(y0) + 1)
    if choc is not None:
        ccx, ccy = W / 2, cy + CARD_H / 2
        SEL.debris(c, ccx, ccy, choc, col, seed=int(y0))
        AMB.flare(c, ccx, ccy - 60, math.exp(-choc * 3.5), [min(1, v + 0.3) for v in col])
        if rouge:  # crânes qui surgissent autour de la carte
            for j, (dx, dy, sz) in enumerate(((-205, -150, 0.95), (175, -175, 1.15), (300, -95, 0.85))):
                SEL.crane(c, ccx + dx, ccy + dy, sz, t, (choc - 0.35 - j * 0.15) / 0.3, j)
        else:
            SEL.etincelles(c, ccx, ccy, choc, t, liste[sel][4])
        # étiquette « 09 - NOM »
        ke = SEL.back_out((choc - 0.2) / 0.35)
        fin = 0.0
        if ke > 0 and fin < 1:
            SEL.ligne_mixte(c, [(f"{sel + 1:02d}", METAL, SEL.BLANC, 0.9), ("  ", GOTH, SEL.BLANC, 1),
                                (liste[sel][0], GOTH, SEL.SANG if rouge else SEL.GLACE, 1.0)],
                            W / 2, y0 + (858 if not rouge else 832), 62, 900, scale=ke, sw=9, t=t)
    # cadre de sélection à coins + flèches
    pulse = 1 if not gagne else 0.55 + 0.45 * math.sin(t * 14)
    x0, x1, y1, y2 = W / 2 - CARD_W / 2 - 28, W / 2 + CARD_W / 2 + 28, cy - 30, cy + CARD_H + 26
    L = 55
    c.set_source_rgba(*[min(1, v + 0.2) for v in col], pulse); c.set_line_width(9)
    c.set_line_cap(cairo.LINE_CAP_SQUARE)
    for (x, y, dx, dy) in ((x0, y1, 1, 1), (x1, y1, -1, 1), (x0, y2, 1, -1), (x1, y2, -1, -1)):
        c.move_to(x + dx * L, y); c.line_to(x, y); c.line_to(x, y + dy * L); c.stroke()
    for y, d in ((y1 - 18, 1), (y2 + 22, -1)):
        c.move_to(W / 2 - 20, y - 14 * d); c.line_to(W / 2 + 20, y - 14 * d); c.line_to(W / 2, y + 10 * d)
        c.close_path(); c.fill()
    if gagne:  # éclat lumineux derrière le gagnant
        k = min(1, (t - gagne) / 0.25)
        g = cairo.RadialGradient(W / 2, cy + CARD_H / 2, 20, W / 2, cy + CARD_H / 2, 400)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.35 * (1 - k)); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.rectangle(0, y0, W, H / 2); c.fill()


def frame_roue(c, t, cible_b, cible_r, sans_choisie=False):
    tours = 2
    off_b = ease_out(t / SPIN) * STEP * (len(BLEUE) * tours + cible_b)
    off_r = ease_out((t - 0.6) / SPIN) * STEP * (len(ROUGE) * tours + cible_r)
    v = lambda tt: (1 - min(max(tt / SPIN, 0), 1)) ** 2.2 if tt > 0 else 0.0
    c.save(); demi_roue(c, 0, BLEUE, BLEU, "La Roue Bleue", "SAUVEUR", off_b, t, SPIN if t > SPIN else 0, v(t), sans_choisie); c.restore()
    c.save(); demi_roue(c, H / 2, ROUGE, ROUGE_C, "La Roue Rouge", "CAUCHEMAR", off_r, t,
                        SPIN + 0.6 if t > SPIN + 0.6 else 0, v(t - 0.6), sans_choisie); c.restore()
    ligne_energie(c, H / 2, t)
    badge_vs(c, W / 2, H / 2, t, lambda c, s, x, y, sz, fill: texte_simple(c, s, x, y, sz * 0.95, font=METAL, fill=fill))
    AMB.cendres(c, t, v(t))
    if t > T_FINAL:
        k = back_out((t - T_FINAL) / 0.4)
        nb = BLEUE[cible_b % len(BLEUE)][0]; nr = ROUGE[cible_r % len(ROUGE)][0]
        SEL.ligne_mixte(c, [(nb, GOTH, SEL.GLACE, 1.0), ("  VS  ", METAL, SEL.BLANC, 0.85), (nr, GOTH, SEL.SANG, 1.0)],
                        W / 2, H - 48, 80, 1030, scale=k, sw=11, t=t)


def frame(c, t, cible_b, cible_r):
    if t < T_TRANS:
        frame_roue(c, t, cible_b, cible_r)
    else:
        duel(c, t, cible_b, cible_r)


def duel(c, t, cb, cr):
    """Face-à-face : les deux cartes quittent la roue et s'affrontent autour du VS."""
    p = SEL.ease((t - T_TRANS) / 0.8)
    ci = t - T_IMPACT
    if 0 <= ci < 0.45:  # secousse à l'impact
        k = (1 - ci / 0.45) ** 2; c.translate(18 * k * math.sin(ci * 95), 12 * k * math.cos(ci * 77))
    CY = 930
    zz = 1 + 0.045 * SEL.ease((t - T_ARRIVE) / (DUR - T_ARRIVE))   # lente poussée de caméra
    c.translate(W / 2, CY); c.scale(zz, zz); c.translate(-W / 2, -CY)
    c.save(); fond(c, 0, BLEU, t, 0.0, ci if ci >= 0 else None, CY); c.restore()
    c.save(); fond(c, H / 2, ROUGE_C, t, 0.0, ci if ci >= 0 else None, CY); c.restore()
    if p < 1:  # la roue s'efface
        c.push_group(); frame_roue(c, t, cb, cr, sans_choisie=True); c.pop_group_to_source(); c.paint_with_alpha(1 - p)
    texte_simple(c, "La Roue Bleue", W / 2, 108, 64, font=GOTH, fill=(0.93, 0.93, 0.97), sw=9, glow=BLEU, spacing=6)
    titre_fx(c, "SAUVEUR", W / 2, 212, 118, "glace", t, maxw=1000, seed=0)
    ligne_energie(c, H / 2, t)
    # choc : les cartes foncent l'une vers l'autre puis rebondissent
    if T_CLASH <= t < T_IMPACT: bump = 60 * SEL.ease((t - T_CLASH) / 0.17)
    elif t >= T_IMPACT: bump = 60 * (1 - SEL.back_out(ci / 0.5, 1.6))
    else: bump = 0
    pos = {}
    for side, liste, idx, col, y_dep in ((-1, BLEUE, cb, BLEU, 345 + CARD_H / 2), (1, ROUGE, cr, ROUGE_C, H / 2 + 345 + CARD_H / 2)):
        n = len(liste); perso = liste[idx % n]; rouge = side > 0
        tx = W / 2 + side * 282 - side * bump
        x = W / 2 + (tx - W / 2) * p + side * 90 * math.sin(math.pi * p)
        y = y_dep + (CY - y_dep) * p + 6 * math.sin(t * 2 + side) * p
        sc = 1.1 + 0.22 * p
        rot = side * 0.3 * math.sin(math.pi * p) + 0.025 * side * math.sin(t * 1.6) * p
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); c.translate(-CARD_W / 2, -CARD_H / 2)
        SEL.halo_carte(c, rouge, perso[4], 1, t)
        carte(c, perso, idx % n, col, t + idx * 1.3, actif=1.0)
        SEL.liseré(c, rouge, perso[4], 1, t)
        if rouge: SEL.griffes(c, 5.0, t)
        c.restore()
        pos[side] = (x, y, perso, col)
    if ci >= 0:  # arc électrique entre les deux cartes après le choc
        fl = 0.5 + 0.5 * math.sin(t * 37) * math.sin(t * 13)
        ae = max(0.0, 1 - ci / 0.5) + 0.55 * fl * (ci > 0.5)
        for j, dy in enumerate((-120, 0, 130)):
            if ae > 0.15 and (j == 1 or ci < 0.6 or fl > 0.6):
                AMB.eclair(c, pos[-1][0] + 160, CY + dy, pos[1][0] - 160, CY + dy * 0.6, t, (0.75, 0.6, 1), ae, seed=j)
    badge_vs(c, W / 2, H / 2, t, lambda c, s, x, y, sz, fill: texte_simple(c, s, x, y, sz * 0.95, font=METAL, fill=fill))
    AMB.brouillard(c, 1150, 420, (0.8, 0.3, 0.35), t, a=0.5, vit=26, seed=11)
    # textes du face-à-face
    ka = SEL.back_out((t - T_ARRIVE) / 0.35)
    if ka > 0:
        for side, lab, sty, gl in ((-1, "Sauveur", SEL.GLACE, BLEU), (1, "Cauchemar", SEL.SANG, ROUGE_C)):
            x, y, perso, col = pos[side]
            texte_simple(c, lab, x, y - 318, 54, font=GOTH, fill=(0.95, 0.95, 1) if side < 0 else (1, 0.85, 0.85),
                         sw=7, glow=gl, spacing=5, scale=ka)
            SEL.ligne_mixte(c, [(perso[0], GOTH, sty, 1.0)], x, y + 330, 70, 500, scale=ka, sw=10, t=t)
        x, y, _, _ = pos[1]
        SEL.crane(c, x + 150, y - 255, 1.25, t, (t - T_ARRIVE) / 0.3, 1)
    if ci >= 0:  # étincelles + flash de l'impact
        SEL.debris(c, W / 2, CY, ci, (1, 0.7, 0.4), n=70, seed=7, force=1.3)
        AMB.flare(c, W / 2, CY, math.exp(-ci * 2.5), (0.8, 0.6, 1))
        fl = math.exp(-ci * 10)
        c.set_source_rgba(1, 0.95, 0.9, 0.55 * fl); c.paint()
        kc = SEL.back_out((ci - 0.3) / 0.4)
        if kc > 0:
            titre_fx(c, "SURVIVRAS-TU ?", W / 2, 1680, 104, "sang", t, maxw=1000, scale=kc, seed=42)
    AMB.cendres(c, t + 3)


# --------------------------------------------------------------- post-traitement
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = (1 - 0.42 * np.clip(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2, 0, 1) ** 1.3)[..., None]
_GRAIN = [np.random.default_rng(k).normal(0, 7, (H, W, 1)).astype(np.float32) for k in range(6)]

_x = np.arange(256, dtype=np.float32) / 255
_LUT = (255 * np.clip((_x - 0.5) * 1.12 + 0.5 - 0.02, 0, 1) ** 1.05).astype(np.float32)

def impact(t):
    return sum(math.exp(-(t - ti) * 7) for ti in IMPACTS if t >= ti)

def post(arr, fi, t):
    """Vignettage, grain de film, aberration chromatique sur les impacts."""
    img = arr[..., :3].astype(np.float32)
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)        # bloom global
    br = np.clip(small - 170, 0, None) * 1.6
    img += cv2.resize(cv2.GaussianBlur(br, (0, 0), 9) + cv2.GaussianBlur(br, (0, 0), 3) * 0.5, (W, H))
    img = _LUT[np.clip(img, 0, 255).astype(np.uint8)]                               # étalonnage contrasté
    img = img * _VIG + _GRAIN[fi % len(_GRAIN)]
    if t < 0.35: img *= (t / 0.35) ** 0.7                                            # ouverture au noir
    k = int(round(9 * min(1.0, impact(t))))
    if k:
        img[..., 2] = np.roll(img[..., 2], k, axis=1); img[..., 0] = np.roll(img[..., 0], -k, axis=1)
    arr[..., :3] = np.clip(img, 0, 255).astype(np.uint8)


SONS = os.environ.get("SONS_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons"))

def _son(fid):
    w = wave.open(os.path.join(SONS, f"{fid}.wav"))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

def _pitch(sig, k):
    """Change la hauteur (et la durée) d'un facteur k."""
    n = int(len(sig) / k)
    return np.interp(np.arange(n) * k, np.arange(len(sig)), sig).astype(np.float32)

def sfx(path, cible_b, cible_r):
    """Bruitages Freesound (CC0) : tic de roue, glissement de départ, impacts à l'arrêt. Stéréo."""
    sr = 44100; a = np.zeros((int(sr * DUR), 2), np.float32)
    if not os.path.exists(os.path.join(SONS, "244774.wav")):
        subprocess.run([os.path.join(SONS, "telecharger.sh")], check=True)
    def add(t0, sig, g=1.0, pan=0.0):
        i = int(max(t0, 0) * sr); j = int(max(-t0, 0) * sr); sig = sig[j:]
        n = min(len(sig), len(a) - i)
        if n <= 0: return
        a[i:i + n, 0] += sig[:n] * g * (1 - max(pan, 0)); a[i:i + n, 1] += sig[:n] * g * (1 + min(pan, 0))
    tic_a, tic_b = _son(244774), _son(268108)
    tic = np.zeros(max(len(tic_a), len(tic_b)), np.float32)
    tic[:len(tic_a)] += tic_a * 0.8; tic[:len(tic_b)] += tic_b * 0.55
    rnd = random.Random(1)
    add(0.0, _son(169727), 0.55)                                   # départ : glissement horrifique
    for delay, cards, hauteur, pan in ((0, len(BLEUE) * 2 + cible_b, 1.08, -0.35), (0.6, len(ROUGE) * 2 + cible_r, 0.82, 0.35)):
        for k in range(1, cards + 1):
            tk = SPIN * (1 - (1 - k / cards) ** (1 / 3.2)) + delay
            g = 0.35 + 0.35 * (k / cards) ** 2                     # les derniers tics plus présents
            add(tk, _pitch(tic, hauteur * rnd.uniform(0.97, 1.03)), g, pan)
    hit_b = _son(648534); add(SPIN - 1.748, hit_b, 0.9, -0.15)     # impact aligné sur l'arrêt bleu
    hit_r = _son(222517); add(SPIN + 0.6 - 0.325, hit_r, 0.95, 0.15)  # impact aligné sur l'arrêt rouge
    stop_r = SPIN + 0.6
    add(SPIN + 0.05, _son(562292), 0.7, -0.2)                       # étincelles sacrées (bleu)
    add(stop_r + 0.15 - 0.16, _son(323526), 0.9, 0.2)               # griffures (rouge)
    for j, d in enumerate((0.22, 0.29)):
        add(stop_r + d - 0.16, _pitch(_son(118792), 0.9 + 0.1 * j), 0.6, 0.25)
    pop = _son(245646)
    for j in range(3):                                              # crânes qui surgissent
        add(stop_r + 0.35 + j * 0.15, _pitch(pop, 0.62 - 0.06 * j), 0.75, (-0.4, 0.2, 0.5)[j])
    add(T_FINAL - 0.2, _pitch(_son(169727), 1.3)[int(0.6 * sr):], 0.5)  # souffle sur le titre final
    # --- ambiance (baisse sous les impacts), cœur, graves, face-à-face
    drone = _son(457046); fin = 0.0; amb = np.zeros(len(a), np.float32)
    while fin < DUR:
        i = int(fin * sr); n = min(len(drone), len(amb) - i); amb[i:i + n] += drone[:n]; fin += len(drone) / sr - 0.05
    tt_ = np.arange(len(a)) / sr
    duck = 1 - 0.7 * np.clip(sum(np.where(tt_ >= ti, np.exp(-(tt_ - ti) * 3), 0) for ti in IMPACTS + (0.05,)), 0, 1)
    a[:, 0] += 1.6 * amb * duck * 1.05; a[:, 1] += 1.6 * np.roll(amb, 600) * duck * 0.95   # léger élargissement stéréo
    add(0.05 - 0.105, _son(157245), 0.7); add(0.05, AMB.sub(1.2), 0.6)                  # entrée : coup sourd
    add(SPIN - 1.7, AMB.montee(1.7), 0.32, -0.2); add(SPIN + 0.6 - 1.7, AMB.montee(1.7, seed=1), 0.28, 0.2)
    for ti, g in ((SPIN, 0.55), (SPIN + 0.6, 0.65), (T_IMPACT, 0.9)):
        add(ti, AMB.sub(), g)
    add(T_IMPACT - 0.8, AMB.inverse(_son(475094), dur=0.8), 0.7)                        # aspiration avant le choc
    for j in range(5):                                                                  # crépitements électriques
        add(T_IMPACT + 0.55 + j * 0.42, _pitch(_son(118792), 1.6 + 0.15 * j), 0.18, (-0.3, 0.3)[j % 2])
    tt, iv = 2.3, 0.72                                               # le cœur s'emballe pendant le ralentissement
    while tt < SPIN - 0.15:
        add(tt - 0.173, _son(22440), 0.75); tt += iv; iv = max(0.36, iv * 0.86)
    boom = _son(157245)
    for ti, g in ((SPIN, 0.6), (SPIN + 0.6, 0.7), (T_IMPACT, 1.0)):
        add(ti - 0.105, boom, g)
    wh = _son(683096)                                                # les cartes s'envolent
    add(T_TRANS + 0.35 - 0.687, wh, 2.2, -0.6); add(T_TRANS + 0.4 - 0.687, _pitch(wh, 0.88), 2.2, 0.6)
    add(T_IMPACT - 1.0, _son(471095), 0.85)                          # choc des lames
    add(T_IMPACT - 0.294, _son(475094), 1.0)                         # tonnerre
    for j, d in enumerate((0.9, 1.45, 2.0)):                         # battements sous « Survivras-tu ? »
        add(T_IMPACT + d - 0.173, _pitch(_son(22440), 0.92), 0.8 - 0.1 * j)
    # --- réverbération (salle sombre) + limiteur doux
    n_ir = int(1.8 * sr); rng = np.random.default_rng(3)
    env = np.exp(-np.arange(n_ir) / sr * 3.8).astype(np.float32)
    L = 1 << int(np.ceil(np.log2(len(a) + n_ir)))
    for ch in range(2):
        ir = rng.normal(0, 1, n_ir).astype(np.float32) * env; ir /= np.sqrt((ir ** 2).sum())
        wet = np.fft.irfft(np.fft.rfft(a[:, ch], L) * np.fft.rfft(ir, L), L)[:len(a)]
        a[:, ch] += 0.22 * wet.astype(np.float32)
    fin_d = int(0.8 * sr); a[-fin_d:] *= np.linspace(1, 0, fin_d)[:, None]
    a /= max(1e-6, np.abs(a).max())
    a = np.tanh(a * 1.8) / np.tanh(1.8) * 0.95
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())


def render(out, cible_b=2, cible_r=2):
    wav = out + ".wav"; sfx(wav, cible_b, cible_r)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for fi in range(int(DUR * FPS)):
        c.save(); frame(c, fi / FPS, cible_b, cible_r); c.restore(); surf.flush()
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()); post(arr, fi, fi / FPS)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "roue.mp4"
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 8   # L'Enfant Scellé
    r = int(sys.argv[3]) if len(sys.argv) > 3 else 8   # Le Roi Maudit
    render(out, b, r); print("ok ->", out)
