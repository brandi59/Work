"""Scène « roue du destin » avec les cartes légendes (cartes.py).

Usage : python3 roue.py <sortie.mp4> [index_bleu] [index_rouge]
"""
import math, random, subprocess, sys, wave, os
import cairo
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartes import carte, BLEUE, ROUGE, CARD_W, CARD_H

W, H, FPS = 1080, 1920, 30
DUR, SPIN = 7.0, 4.3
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


def demi_roue(c, y0, liste, col, petit, grand, offset, t, gagne):
    # fond : dégradé, grand cercle, étoiles
    g = cairo.LinearGradient(0, y0, 0, y0 + H / 2)
    if col is BLEU:
        g.add_color_stop_rgb(0, 0.03, 0.08, 0.2); g.add_color_stop_rgb(1, 0.12, 0.3, 0.6)
    else:
        g.add_color_stop_rgb(0, 0.45, 0.04, 0.07); g.add_color_stop_rgb(1, 0.2, 0.01, 0.03)
    c.set_source(g); c.rectangle(0, y0, W, H / 2); c.fill()
    c.save(); c.rectangle(0, y0, W, H / 2); c.clip()
    c.set_source_rgba(*col, 0.22); c.set_line_width(2)
    c.arc(W / 2, y0 + 500, 520, 0, 2 * math.pi); c.stroke()
    c.arc(W / 2, y0 + 500, 470, 0, 2 * math.pi); c.stroke()
    for i in range(16):
        a = i * math.pi / 8 + t * 0.12
        x, y = W / 2 + 495 * math.cos(a), y0 + 500 + 495 * math.sin(a)
        c.save(); c.translate(x, y); c.rotate(a)
        c.move_to(-8, -8); c.line_to(8, 0); c.line_to(-8, 8); c.stroke(); c.restore()
    rnd = random.Random(int(y0) + 1)
    for _ in range(45):
        x, y = rnd.uniform(0, W), y0 + rnd.uniform(0, H / 2)
        c.set_source_rgba(1, 1, 1, 0.25 + 0.25 * math.sin(t * 3 + x)); c.arc(x, y, rnd.uniform(1.2, 3), 0, 2 * math.pi); c.fill()
    c.restore()
    # titres
    titre(c, petit, W / 2, y0 + 118, 54, fill=(0.88, 0.88, 0.92), sw=8, spacing=14)
    titre(c, grand, W / 2, y0 + 218, 140, fill=(1, 1, 1), glow=col)
    # cartes (les plus éloignées d'abord)
    cy = y0 + 345
    n = len(liste); f = offset / STEP; base = math.floor(f)
    ks = sorted(range(-4, 5), key=lambda k: -abs(base + k - f))
    for k in ks:
        i = base + k; d = i - f
        sc = 1 - 0.16 * min(abs(d), 1.5)
        x = W / 2 + d * STEP
        c.save(); c.translate(x, cy + CARD_H / 2 + 12 * min(abs(d), 2)); c.scale(sc, sc)
        c.translate(-CARD_W / 2, -CARD_H / 2)
        carte(c, liste[i % n], i % n, col, t + i * 1.3, actif=max(0.4, 1 - 0.45 * min(abs(d), 1.4)))
        c.restore()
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
    tours = 3
    off_b = ease_out(t / SPIN) * STEP * (len(BLEUE) * tours + cible_b)
    off_r = ease_out((t - 0.6) / SPIN) * STEP * (len(ROUGE) * tours + cible_r)
    demi_roue(c, 0, BLEUE, BLEU, "LA ROUE BLEUE", "SAUVEUR", off_b, t, SPIN if t > SPIN else 0)
    demi_roue(c, H / 2, ROUGE, ROUGE_C, "LA ROUE ROUGE", "CAUCHEMAR", off_r, t, SPIN + 0.6 if t > SPIN + 0.6 else 0)
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.5, 0.75, 1); g.add_color_stop_rgb(0.5, 1, 1, 1); g.add_color_stop_rgb(1, 1, 0.4, 0.45)
    c.set_source(g); c.rectangle(0, H / 2 - 5, W, 10); c.fill()
    s = 1 + 0.06 * math.sin(t * 6)
    c.save(); c.translate(W / 2, H / 2); c.scale(s, s)
    c.arc(0, 0, 70, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve()
    c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(8); c.stroke()
    titre(c, "VS", 0, 0, 80, fill=(0.1, 0.1, 0.12))
    c.restore()
    if t > SPIN + 0.9:
        k = back_out((t - SPIN - 0.9) / 0.35)
        titre(c, "LA ROUE ROUGE A CHOISI", W / 2, H - 125, 66, sw=12, scale=k)
        titre(c, "TON CAUCHEMAR.", W / 2, H - 55, 66, fill=(1, 0.2, 0.25), sw=12, scale=k)


def sfx(path, cible_b, cible_r):
    sr = 44100; a = np.zeros(int(sr * DUR))
    def add(t0, sig):
        i = int(t0 * sr); a[i:i + len(sig)] += sig[: max(0, len(a) - i)]
    def tick(f):
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 220)
    def boom(f0=70, g=0.8):
        n = int(0.8 * sr); tt = np.arange(n) / sr
        return g * np.sin(2 * np.pi * (f0 - 40 * tt) * tt) * np.exp(-tt * 6)
    for delay, cards, f in ((0, len(BLEUE) * 3 + cible_b, 2600), (0.6, len(ROUGE) * 3 + cible_r, 1700)):
        for k in range(1, cards + 1):
            add(SPIN * (1 - (1 - k / cards) ** (1 / 3.2)) + delay, tick(f))
        add(SPIN + delay, boom())
    add(SPIN + 0.9, boom(55, 0.6))
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())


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
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 2   # LA LLORONA
    r = int(sys.argv[3]) if len(sys.argv) > 3 else 2   # BLOODY MARY
    render(out, b, r); print("ok ->", out)
