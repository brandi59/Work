"""Scène « roue du destin » avec les cartes légendes (cartes.py).

Usage : python3 roue.py <sortie.mp4> [index_bleu] [index_rouge]
"""
import math, random, subprocess, sys, wave, os
import cairo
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

W, H, FPS = 1080, 1920, 30
DUR, SPIN = 8.5, 4.3
T_FINAL = SPIN + 0.6 + 1.4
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


def demi_roue(c, y0, liste, col, petit, grand, offset, t, gagne, vitesse=0.0):
    cy = y0 + 345
    choc = (t - gagne) if gagne else None
    # secousse de caméra à l'arrêt
    if choc is not None and choc < 0.45:
        k = (1 - choc / 0.45) ** 2
        c.translate(14 * k * math.sin(choc * 90), 10 * k * math.cos(choc * 70))
    fond(c, y0, col, t, vitesse, choc, cy + CARD_H / 2)
    # titres
    texte_simple(c, petit, W / 2, y0 + 108, 64, font=GOTH, fill=(0.93, 0.93, 0.97), sw=9, glow=col, spacing=6)
    titre_fx(c, grand, W / 2, y0 + 212, 118, "glace" if col is BLEU else "sang", t, maxw=1000, seed=int(y0))
    # cartes (les plus éloignées d'abord)
    rouge = col is not BLEU
    n = len(liste); f = offset / STEP; base = math.floor(f)
    sel = round(f) % n
    dim = 1 - 0.85 * SEL.ease(choc / 0.4) if choc is not None else 1.0
    grossit = 1 + 0.1 * SEL.back_out(choc / 0.45) if choc is not None else 1.0
    ks = sorted(range(-4, 5), key=lambda k: -abs(base + k - f))
    for k in ks:
        i = base + k; d = i - f
        choisie = choc is not None and abs(d) < 0.01
        sc = (1 - 0.16 * min(abs(d), 1.5)) * (grossit if choisie else 1)
        x = W / 2 + d * STEP
        c.save(); c.translate(x, cy + CARD_H / 2 + 12 * min(abs(d), 2)); c.scale(sc, sc)
        c.translate(-CARD_W / 2, -CARD_H / 2)
        actif = max(0.4, 1 - 0.45 * min(abs(d), 1.4))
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
    if choc is not None:
        ccx, ccy = W / 2, cy + CARD_H / 2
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


def frame(c, t, cible_b, cible_r):
    tours = 2
    off_b = ease_out(t / SPIN) * STEP * (len(BLEUE) * tours + cible_b)
    off_r = ease_out((t - 0.6) / SPIN) * STEP * (len(ROUGE) * tours + cible_r)
    v = lambda tt: (1 - min(max(tt / SPIN, 0), 1)) ** 2.2 if tt > 0 else 0.0
    c.save(); demi_roue(c, 0, BLEUE, BLEU, "La Roue Bleue", "SAUVEUR", off_b, t, SPIN if t > SPIN else 0, v(t)); c.restore()
    c.save(); demi_roue(c, H / 2, ROUGE, ROUGE_C, "La Roue Rouge", "CAUCHEMAR", off_r, t,
                        SPIN + 0.6 if t > SPIN + 0.6 else 0, v(t - 0.6)); c.restore()
    ligne_energie(c, H / 2, t)
    badge_vs(c, W / 2, H / 2, t, lambda c, s, x, y, sz, fill: texte_simple(c, s, x, y, sz * 0.95, font=METAL, fill=fill))
    if t > T_FINAL:
        k = back_out((t - T_FINAL) / 0.4)
        nb = BLEUE[cible_b % len(BLEUE)][0]; nr = ROUGE[cible_r % len(ROUGE)][0]
        SEL.ligne_mixte(c, [(nb, GOTH, SEL.GLACE, 1.0), ("  VS  ", METAL, SEL.BLANC, 0.85), (nr, GOTH, SEL.SANG, 1.0)],
                        W / 2, H - 48, 80, 1030, scale=k, sw=11, t=t)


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
    fade = int(0.6 * sr); a[-fade:] *= np.linspace(1, 0, fade)[:, None]
    a /= max(1e-6, np.abs(a).max()) / 0.89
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
        ff.stdin.write(surf.get_data())
    ff.stdin.close(); ff.wait(); os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "roue.mp4"
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 8   # L'Enfant Scellé
    r = int(sys.argv[3]) if len(sys.argv) > 3 else 8   # Le Roi Maudit
    render(out, b, r); print("ok ->", out)
