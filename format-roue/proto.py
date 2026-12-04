"""Prototype format « roue du destin » + scène animée style cartoon plat.

Rendu image par image avec pycairo, envoyé à ffmpeg.
Usage : python3 proto.py <sortie.mp4>
"""
import math, random, subprocess, sys, wave
import cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
ANTON = "Anton"
OUT = sys.argv[1] if len(sys.argv) > 1 else "proto.mp4"
random.seed(4)

# ---------------------------------------------------------------- utilitaires
def ease_out(t, p=3.2):
    t = min(max(t, 0), 1)
    return 1 - (1 - t) ** p

def back_out(t, s=2.2):
    t = min(max(t, 0), 1) - 1
    return t * t * ((s + 1) * t + s) + 1

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def arch(c, x, y, w, h):
    r = w / 2
    c.new_sub_path()
    c.move_to(x, y + h)
    c.line_to(x, y + r)
    c.arc(x + r, y + r, r, math.pi, 2 * math.pi)
    c.line_to(x + w, y + h)
    c.close_path()

def text(c, s, x, y, size, fill=(1, 1, 1), stroke=(0, 0, 0), sw=0, align="c", scale=1.0, alpha=1.0):
    c.save()
    c.select_font_face(ANTON)
    c.set_font_size(size)
    ext = c.text_extents(s)
    c.translate(x, y)
    c.scale(scale, scale)
    dx = {"c": -ext.width / 2 - ext.x_bearing, "l": 0}[align]
    c.move_to(dx, ext.height / 2)
    c.text_path(s)
    if sw:
        c.set_source_rgba(*stroke, alpha)
        c.set_line_width(sw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgba(*fill, alpha)
    c.fill()
    c.restore()

def glow_text(c, s, x, y, size, col, scale=1.0):
    for k, a in ((26, 0.08), (16, 0.12), (8, 0.2)):
        text(c, s, x, y, size, fill=col, stroke=col, sw=k, scale=scale, alpha=a)
    text(c, s, x, y, size, fill=(1, 1, 1), scale=scale)

# --------------------------------------------------------------- personnages
sys.path.insert(0, __import__("os").path.dirname(__file__))
from personnages import SAUVEURS, CAUCHEMARS
from fx import carte_fx

def face(c, cx, cy, s, kind, col):
    """Visage placeholder (remplacé par des images générées en production)."""
    c.set_source_rgb(*col)
    c.arc(cx, cy, s, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.08)
    if kind % 3 == 0:      # yeux ronds + sourire
        for dx in (-0.38, 0.38):
            c.arc(cx + dx * s, cy - 0.1 * s, 0.2 * s, 0, 2 * math.pi); c.fill()
        c.set_line_width(0.07 * s)
        c.arc(cx, cy + 0.15 * s, 0.4 * s, 0.2, math.pi - 0.2); c.stroke()
    elif kind % 3 == 1:    # yeux fendus + bouche ouverte
        for dx in (-0.35, 0.35):
            c.save(); c.translate(cx + dx * s, cy - 0.15 * s); c.scale(1, 0.4)
            c.arc(0, 0, 0.22 * s, 0, 2 * math.pi); c.restore(); c.fill()
        c.save(); c.translate(cx, cy + 0.4 * s); c.scale(0.6, 1)
        c.arc(0, 0, 0.3 * s, 0, 2 * math.pi); c.restore(); c.fill()
    else:                  # orbites vides lumineuses
        for dx in (-0.35, 0.35):
            c.arc(cx + dx * s, cy - 0.1 * s, 0.24 * s, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.25, 0.2)
        for dx in (-0.35, 0.35):
            c.arc(cx + dx * s, cy - 0.1 * s, 0.07 * s, 0, 2 * math.pi); c.fill()

# --------------------------------------------------------------------- roue
CARD_W, CARD_H, GAP = 250, 330, 24
ACCENT_FX = {(0.25, 0.6, 1): (0.3, 0.55, 1), (1, 0.25, 0.3): (1, 0.18, 0.15)}
STEP = CARD_W + GAP

def wheel_half(c, y0, names, accent, title_top, title_big, offset, hue_bg, t, winner):
    # fond
    g = cairo.LinearGradient(0, y0, 0, y0 + H / 2)
    g.add_color_stop_rgb(0, *[v * 0.5 for v in hue_bg])
    g.add_color_stop_rgb(1, *hue_bg)
    c.set_source(g); c.rectangle(0, y0, W, H / 2); c.fill()
    # grand cercle runique
    c.save()
    c.set_source_rgba(*accent, 0.25); c.set_line_width(3)
    c.arc(W / 2, y0 + 560, 470, 0, 2 * math.pi); c.stroke()
    for i in range(12):
        a = i * math.pi / 6 + t * 0.15
        x, y = W / 2 + 470 * math.cos(a), y0 + 560 + 470 * math.sin(a)
        c.move_to(x - 10, y); c.line_to(x + 10, y); c.move_to(x, y - 14); c.line_to(x + 8, y + 10)
        c.stroke()
    c.restore()
    # étoiles
    rnd = random.Random(int(y0))
    for _ in range(40):
        x, y = rnd.uniform(0, W), y0 + rnd.uniform(0, H / 2)
        a = 0.3 + 0.3 * math.sin(t * 3 + x)
        c.set_source_rgba(1, 1, 1, a); c.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi); c.fill()
    # titres
    text(c, title_top, W / 2, y0 + 120, 64, fill=(0.85, 0.85, 0.9), stroke=(0, 0, 0), sw=8)
    glow_text(c, title_big, W / 2, y0 + 230, 150, accent)
    # cartes
    cy = y0 + 395
    n = len(names)
    for k in sorted(range(-4, 5), key=lambda k: -abs(k - (offset / STEP - math.floor(offset / STEP)))):
        idx_f = offset / STEP
        base = math.floor(idx_f)
        i = base + k
        x = W / 2 + (i - idx_f) * STEP - CARD_W / 2
        dist = abs(x + CARD_W / 2 - W / 2) / STEP
        sc = max(0.78, 1 - 0.1 * dist)
        c.save()
        c.translate(x + CARD_W / 2, cy + CARD_H / 2); c.scale(sc, sc); c.translate(-CARD_W / 2, -CARD_H / 2)
        arch(c, 0, 0, CARD_W, CARD_H)
        g = cairo.RadialGradient(CARD_W / 2, CARD_H * 0.45, 10, CARD_W / 2, CARD_H * 0.45, CARD_H * 0.7)
        g.add_color_stop_rgb(0, *[v * 0.4 for v in accent]); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        name, draw = names[i % n]
        k = CARD_W / 300
        c.save(); c.scale(k, (CARD_H - 50) / 320)
        c.set_source_surface(carte_fx(draw, ACCENT_FX[accent], t + i * 1.7, i % n)); c.paint(); c.restore()
        c.restore()
        arch(c, 0, 0, CARD_W, CARD_H)
        c.set_source_rgba(*accent, 0.9); c.set_line_width(5); c.stroke()
        c.set_source_rgba(0, 0, 0, 0.75); c.rectangle(6, CARD_H - 62, CARD_W - 12, 50); c.fill()
        text(c, name, CARD_W / 2, CARD_H - 37, 30 if len(name) < 12 else (24 if len(name) < 16 else 20), fill=(0.95, 0.95, 0.95))
        text(c, str(i % n + 1), 26, CARD_H - 85, 24, fill=(0.85, 0.85, 0.9), sw=5)
        # assombrit les cartes éloignées du centre
        if dist > 0.5:
            arch(c, 0, 0, CARD_W, CARD_H); c.set_source_rgba(0, 0, 0, min(0.55, 0.25 * dist)); c.fill()
        c.restore()
    # cadre de sélection + flèches
    fx, fy = W / 2 - CARD_W / 2 - 24, cy - 24
    pulse = 1 if not winner else 0.6 + 0.4 * math.sin(t * 14)
    c.set_source_rgba(*accent, pulse); c.set_line_width(7)
    c.rectangle(fx, fy, CARD_W + 48, CARD_H + 48); c.stroke()
    for y, d in ((fy - 20, 1), (fy + CARD_H + 68, -1)):
        c.move_to(W / 2 - 24, y - 18 * d); c.line_to(W / 2 + 24, y - 18 * d); c.line_to(W / 2, y + 12 * d)
        c.close_path(); c.fill()

def scene_wheel(c, t, dur):
    spin = 4.2
    p = ease_out(t / spin)
    off_top = p * STEP * (len(SAUVEURS) * 3 + 2)       # s'arrête sur la carte 3
    p2 = ease_out(max(t - 0.6, 0) / spin)
    off_bot = p2 * STEP * (len(CAUCHEMARS) * 3 + 0)    # s'arrête sur la carte 1
    wheel_half(c, 0, SAUVEURS, (0.25, 0.6, 1), "LA ROUE BLEUE", "SAUVEUR", off_top,
               (0.05, 0.12, 0.28), t, t > spin)
    wheel_half(c, H / 2, CAUCHEMARS, (1, 0.25, 0.3), "LA ROUE ROUGE", "CAUCHEMAR", off_bot,
               (0.32, 0.04, 0.06), t, t > spin + 0.6)
    # ligne + VS
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.5, 0.75, 1); g.add_color_stop_rgb(1, 1, 0.45, 0.45)
    c.set_source(g); c.rectangle(0, H / 2 - 5, W, 10); c.fill()
    s = 1 + 0.06 * math.sin(t * 6)
    c.save(); c.translate(W / 2, H / 2); c.scale(s, s)
    c.arc(0, 0, 95, 0, 2 * math.pi); c.set_source_rgb(0.08, 0.08, 0.1); c.fill_preserve()
    c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
    text(c, "VS", 0, 0, 110, fill=(1, 1, 1))
    c.restore()
    # sous-titre bas
    if t > spin + 0.8:
        k = back_out((t - spin - 0.8) / 0.35)
        text(c, "LA ROUE BLEUE A CHOISI TON SAUVEUR.", W / 2, H - 120, 58, fill=(1, 1, 1),
             sw=12, scale=k)

# --------------------------------------------------------- scène téléphone
def capsule(c, x, y, w, h, ang, col):
    c.save(); c.translate(x, y); c.rotate(ang)
    rrect(c, -w / 2, -h / 2, w, h, h / 2)
    c.set_source_rgb(*col); c.fill_preserve()
    c.set_source_rgb(0.12, 0.1, 0.18); c.set_line_width(7); c.stroke()
    c.restore()

def scene_phone(c, t, dur):
    # fond nuit + forêt floue
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.12, 0.14, 0.22); g.add_color_stop_rgb(1, 0.2, 0.22, 0.3)
    c.set_source(g); c.paint()
    rnd = random.Random(7)
    for _ in range(14):   # troncs
        x = rnd.uniform(0, W); w = rnd.uniform(30, 90)
        c.set_source_rgba(0.05, 0.05, 0.08, 0.35); c.rectangle(x + math.sin(t * 0.3) * 8, 0, w, H * 0.7); c.fill()
    for _ in range(18):   # bokeh
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(30, 120)
        y -= t * rnd.uniform(10, 30)
        col = rnd.choice([(0.4, 0.55, 0.9), (0.6, 0.7, 0.4), (0.9, 0.9, 0.7)])
        rg = cairo.RadialGradient(x, y, 0, x, y, r)
        rg.add_color_stop_rgba(0, *col, 0.25); rg.add_color_stop_rgba(1, *col, 0)
        c.set_source(rg); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for i in range(6):    # lucioles
        x = 150 + i * 160 + 30 * math.sin(t * 1.3 + i)
        y = 500 + 120 * math.sin(t * 0.9 + i * 2)
        c.set_source_rgba(1, 1, 0.75, 0.5 + 0.5 * math.sin(t * 5 + i)); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()
    # tremblement des mains (peur)
    sx = 6 * math.sin(t * 23) + 3 * math.sin(t * 37)
    sy = 4 * math.sin(t * 19) + 8 * math.sin(t * 1.5)
    intro = ease_out(t / 0.6)
    oy = (1 - intro) * 500
    c.save(); c.translate(sx, sy + oy)
    skin = (0.66, 0.62, 0.82)
    # bras
    for side in (-1, 1):
        c.move_to(W / 2 + side * 140, 1560); c.line_to(W / 2 + side * 360, 1560)
        c.line_to(W / 2 + side * 520, H + 50); c.line_to(W / 2 + side * 200, H + 50); c.close_path()
        c.set_source_rgb(*skin); c.fill_preserve(); c.set_source_rgb(0.12, 0.1, 0.18); c.set_line_width(7); c.stroke()
    # téléphone
    px, py, pw, ph = W / 2 - 300, 600, 600, 980
    halo = cairo.RadialGradient(W / 2, py + 400, 50, W / 2, py + 400, 700)
    halo.add_color_stop_rgba(0, 0.4, 0.55, 1, 0.25); halo.add_color_stop_rgba(1, 0.4, 0.55, 1, 0)
    c.set_source(halo); c.paint()
    rrect(c, px, py, pw, ph, 60); c.set_source_rgb(0.12, 0.13, 0.18); c.fill()
    rrect(c, px + 30, py + 35, pw - 60, ph - 70, 40)
    sg = cairo.LinearGradient(0, py, 0, py + ph)
    sg.add_color_stop_rgb(0, 0.17, 0.27, 0.55); sg.add_color_stop_rgb(1, 0.1, 0.15, 0.35)
    c.set_source(sg); c.fill()
    glow_text(c, "2:30", W / 2, py + 220, 210, (0.6, 0.75, 1))
    text(c, "SAMEDI", W / 2, py + 360, 56, fill=(0.75, 0.85, 1))
    if t > 1.2:
        text(c, "PAS DE RÉSEAU", W / 2, py + 560, 64, fill=(1, 0.38, 0.32), scale=back_out((t - 1.2) / 0.3))
    if t > 1.8:
        on = (int(t * 2.5) % 2 == 0)
        text(c, "4%", W / 2 - 40, py + 680, 54, fill=(1, 0.38, 0.32))
        rrect(c, W / 2 + 20, py + 660, 120, 42, 10); c.set_source_rgb(0.08, 0.08, 0.12); c.fill()
        if on:
            c.set_source_rgb(1, 0.3, 0.25); c.rectangle(W / 2 + 30, py + 668, 16, 26); c.fill()
    # doigts
    for side in (-1, 1):
        for k in range(4):
            capsule(c, W / 2 + side * 335, py + 330 + k * 120, 140, 66, side * -0.7, skin)
    c.restore()
    # titre
    if t > 0.3:
        k = back_out((t - 0.3) / 0.35)
        text(c, "IL EST 2H30.", W / 2, 270, 150, fill=(1, 1, 1), sw=18, scale=k)

# -------------------------------------------------------------------- rendu
SCENES = [(scene_wheel, 6.0), (scene_phone, 4.5)]

def render():
    total = sum(d for _, d in SCENES)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "sfx.wav",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac",
                           "-shortest", OUT], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    start = 0
    for fn, dur in SCENES:
        for f in range(int(dur * FPS)):
            t = f / FPS
            c.save(); fn(c, t, dur); c.restore()
            # fondu enchaîné court entre scènes
            if start > 0 and t < 0.25:
                c.set_source_rgba(0, 0, 0, 1 - t / 0.25); c.paint()
            ff.stdin.write(surf.get_data())
        start += dur
    ff.stdin.close(); ff.wait()

# ------------------------------------------------------------ bruitages (synthèse)
def sfx():
    sr = 44100
    total = sum(d for _, d in SCENES)
    a = np.zeros(int(sr * total))
    def add(t0, sig):
        i = int(t0 * sr); a[i:i + len(sig)] += sig[: len(a) - i]
    def tick(f=2400):
        n = int(0.025 * sr); tt = np.arange(n) / sr
        return 0.35 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260)
    def boom():
        n = int(0.6 * sr); tt = np.arange(n) / sr
        return 0.8 * np.sin(2 * np.pi * (70 - 40 * tt) * tt) * np.exp(-tt * 7)
    # un tic à chaque carte qui passe dans le cadre (roue du haut puis du bas)
    for spin_delay, cards, f in ((0, len(SAUVEURS) * 3 + 2, 2600), (0.6, len(CAUCHEMARS) * 3, 1700)):
        for k in range(1, cards + 1):
            # inverse de ease_out : temps où l'offset atteint k cartes
            p = k / cards
            t = 4.2 * (1 - (1 - p) ** (1 / 3.2))
            add(t + spin_delay, tick(f))
        add(4.2 + spin_delay, boom())
    add(6.0 + 0.3, boom() * 0.6)
    add(6.0 + 1.2, tick(900) * 2)
    a = np.clip(a, -1, 1)
    with wave.open("sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    sfx()
    render()
    print("ok ->", OUT)
