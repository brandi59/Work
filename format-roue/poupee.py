"""La Poupée Cousue, dessinée de façon réaliste : tête en lin, cheveux de laine, yeux et bouche cousus.

poupee_assise(c, x, y, s, **etat) : poupée entière assise (x, y = bas du corps au centre).
tete(c, x, y, s, **etat) : tête seule (gros plans), centrée en (x, y), rayon 100*s.
etat : defait (0..1 points de la bouche défaits), fil (0..1 longueur du fil qui pend), cri (0..1 bouche
       arrachée ouverte), trempee (0..1), recousue (fil rouge neuf), regard (0..1 un œil se découd).
"""
import math, random
import cairo
from reel import grad_lin, grad_rad, poly

LIN = (0.86, 0.79, 0.68)
LAINE = (0.42, 0.16, 0.1)
ROBE = (0.42, 0.52, 0.66)


def _laine(c, pts, w, col, a=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*[v * 0.55 for v in col], a); c.set_line_width(w * 1.25); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.set_line_width(w); c.stroke_preserve()
    c.set_source_rgba(*[min(1, v * 1.5) for v in col], a * 0.5); c.set_line_width(w * 0.35); c.stroke()

def _point(c, x0, y0, x1, y1, col, w):
    """Un point de couture en fil (avec petite ombre et reflet)."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0 + 1.2 * w, y0 + 1.2 * w); c.line_to(x1 + 1.2 * w, y1 + 1.2 * w); c.set_source_rgba(0.1, 0.05, 0.03, 0.35); c.set_line_width(w * 1.3); c.stroke()
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(w * 0.3); c.stroke()
    for (x, y) in ((x0, y0), (x1, y1)):   # trous d'aiguille
        c.arc(x, y, w * 0.6, 0, 2 * math.pi); c.set_source_rgba(0.15, 0.08, 0.05, 0.6); c.fill()


def tete(c, x, y, s, defait=0.0, fil=0.0, cri=0.0, trempee=0.0, recousue=False, regard=0.0, t=0.0, cheveux=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    rnd = random.Random(1)
    lin = tuple(v * (1 - 0.35 * trempee) for v in LIN)
    laine = tuple(v * (1 - 0.3 * trempee) for v in LAINE)
    # cheveux arrière : mèches de laine qui tombent derrière le visage jusqu'aux nattes
    if cheveux:
        for k in range(26):
            sgn = -1 if k % 2 else 1; f = (k // 2) / 13
            x0 = sgn * (20 + 70 * f); y0 = -118 + 40 * f * f
            _laine(c, [(x0, y0), (sgn * (100 + 8 * f), -40 + 20 * f), (sgn * (98 + 4 * math.sin(k)), 40)], 12, tuple(v * (0.7 + 0.3 * f) for v in laine))
        for sgn in (-1, 1):
            for k in range(8):
                yy = 46 + k * 21
                c.save(); c.translate(sgn * (96 + 3 * math.sin(k * 1.3)), yy); c.rotate(sgn * 0.5 * (k % 2 - 0.5))
                c.scale(1, 0.85); c.arc(0, 0, 21 - k * 1.1, 0, 2 * math.pi); c.restore()
                c.set_source(grad_rad(c, sgn * 96 - 6, yy - 6, 2, 24, [(0, tuple(min(1, v * 1.5) for v in laine)), (1, tuple(v * 0.45 for v in laine))])); c.fill()
                c.move_to(sgn * 96 - 14, yy - 4); c.curve_to(sgn * 96, yy + 4, sgn * 96, yy + 4, sgn * 96 + 14, yy - 2)
                c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(2); c.stroke()
            yb = 46 + 8 * 21
            c.save(); c.translate(sgn * 96, yb - 8); c.scale(1, 0.5); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(0.7, 0.15, 0.15); c.fill()
            for j in range(6):
                _laine(c, [(sgn * 96 + (j - 2.5) * 3, yb - 4), (sgn * 96 + (j - 2.5) * 5, yb + 22 + 4 * (j % 2))], 4, laine)
    # visage en lin
    c.save(); c.scale(1, 1.08); c.arc(0, 0, 100, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, -30, -40, 10, 140, [(0, tuple(min(1, v * 1.12) for v in lin)), (0.7, lin), (1, tuple(v * 0.62 for v in lin))])); c.fill_preserve()
    c.save(); c.clip()
    for _ in range(260):   # trame du tissu, taches, salissures
        x_ = rnd.uniform(-110, 110); y_ = rnd.uniform(-120, 120)
        c.move_to(x_, y_); c.line_to(x_ + rnd.uniform(-14, 14), y_)
        c.set_source_rgba(0.3, 0.22, 0.12, 0.05); c.set_line_width(1); c.stroke()
    for (sx, sy, sr, sa) in ((40, 60, 30, 0.12), (-55, -20, 18, 0.08), (20, -70, 22, 0.06)):
        c.set_source(grad_rad(c, sx, sy, 1, sr, [(0, (0.4, 0.28, 0.15, sa)), (1, (0.4, 0.28, 0.15, 0))])); c.paint()
    if trempee:
        c.set_source(grad_lin(c, 0, -110, 0, 110, [(0, (0.1, 0.08, 0.05, 0.25 * trempee)), (1, (0.1, 0.08, 0.05, 0.05))])); c.paint()
    c.restore()
    # couture verticale au milieu du crâne et autour du visage
    for k in range(14):
        a = math.pi * 1.1 + k * math.pi * 0.8 / 13
        x0, y0 = 100 * math.cos(a), 108 * math.sin(a)
        _point(c, x0 * 0.97, y0 * 0.97, x0 * 0.9, y0 * 0.9 + 3, (0.35, 0.25, 0.18), 2.2)
    # joues délavées
    for sgn in (-1, 1):
        c.set_source(grad_rad(c, sgn * 52, 34, 2, 30, [(0, (0.85, 0.35, 0.35, 0.35 * (1 - trempee * 0.5))), (1, (0.85, 0.35, 0.35, 0))])); c.paint()
    # frange de laine : fines mèches irrégulières
    if cheveux:
        rr = random.Random(8)
        for k in range(34):
            xx = -96 + k * 5.8 + rr.uniform(-2, 2)
            bas = -48 + rr.uniform(-10, 8) + 6 * math.cos(k * 0.7)
            col = tuple(v * rr.uniform(0.8, 1.15) for v in laine)
            _laine(c, [(xx * 0.45, -116), (xx * 0.9, -86), (xx + rr.uniform(-4, 4), bas)], rr.uniform(6, 9), col)
    # yeux cousus (croix)
    noir = (0.07, 0.05, 0.05)
    for sgn in (-1, 1):
        ex, ey = sgn * 40, -8
        c.set_source(grad_rad(c, ex, ey, 2, 22, [(0, (0.2, 0.12, 0.08, 0.25)), (1, (0.2, 0.12, 0.08, 0))])); c.paint()
        defaite = regard > 0 and sgn == 1
        _point(c, ex - 14, ey - 13, ex + 14, ey + 13, noir, 4.2)
        if defaite:   # une branche de la croix se découd : fil qui se soulève et laisse voir un œil
            ou = min(1, regard)
            c.save(); c.translate(ex, ey); c.scale(1, 0.55 * ou + 0.05); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(0.02, 0.01, 0.01); c.fill()
            c.arc(ex + 3, ey - 1, 3.2 * ou, 0, 2 * math.pi); c.set_source_rgba(0.9, 0.9, 0.85, ou); c.fill()
            c.move_to(ex + 14, ey - 13); c.curve_to(ex + 24, ey - 30, ex + 30, ey - 22 + 30 * ou, ex + 26, ey + 30 * ou)
            c.set_source_rgb(*noir); c.set_line_width(3); c.stroke()
        else:
            _point(c, ex + 14, ey - 13, ex - 14, ey + 13, noir, 4.2)
    # nez : petit point
    c.arc(0, 22, 4, 0, 2 * math.pi); c.set_source_rgba(0.45, 0.3, 0.2, 0.6); c.fill()
    # bouche
    my = 58; mw = 46
    rouge = (0.82, 0.08, 0.08) if recousue else (0.38, 0.08, 0.07)
    if cri > 0:
        ho = 50 * cri
        c.move_to(-mw, my)
        c.curve_to(-mw * 0.6, my - ho * 0.5, mw * 0.6, my - ho * 0.5, mw, my)
        c.curve_to(mw * 0.7, my + ho, -mw * 0.7, my + ho, -mw, my); c.close_path()
        c.set_source(grad_rad(c, 0, my + ho * 0.4, 2, 50, [(0, (0.02, 0, 0)), (1, (0.25, 0.03, 0.03))])); c.fill()
        for k in range(7):   # fils arrachés qui pendent
            xx = -mw + k * mw / 3
            c.move_to(xx, my - ho * 0.3 * math.sin(k / 6 * math.pi))
            c.curve_to(xx + 6 * math.sin(t * 9 + k), my + 10, xx - 8, my + 20, xx + 4 * math.sin(t * 7 + k), my + 28 + 16 * (k % 3))
            c.set_source_rgb(*rouge); c.set_line_width(2.6); c.stroke()
            c.arc(xx, my - ho * 0.28 * math.sin(k / 6 * math.pi) - 4, 3, 0, 2 * math.pi); c.set_source_rgba(0.5, 0.05, 0.05, 0.8); c.fill()
    else:
        c.move_to(-mw, my); c.curve_to(-20, my + 6, 20, my + 6, mw, my)
        c.set_source_rgb(0.18, 0.08, 0.06); c.set_line_width(3); c.stroke()
        n = 7
        for k in range(n):
            xx = -mw + 8 + k * (2 * mw - 16) / (n - 1)
            parti = k >= n - int(round(defait * n))
            if parti:
                c.arc(xx, my - 11, 2.2, 0, 2 * math.pi); c.arc(xx, my + 13, 2.2, 0, 2 * math.pi)
                c.set_source_rgba(0.12, 0.05, 0.04, 0.8); c.fill()
                continue
            _point(c, xx - 2, my - 12, xx + 2, my + 14, rouge, 3.6)
        if fil > 0:   # le dernier point s'est défait : le fil pend
            xx = -mw + 8 + (n - 1) * (2 * mw - 16) / (n - 1)
            L_ = 140 * fil
            c.move_to(xx + 2, my + 14)
            c.curve_to(xx + 14 + 4 * math.sin(t * 2), my + 14 + L_ * 0.4, xx - 6, my + 14 + L_ * 0.7, xx + 6 + 6 * math.sin(t * 1.6), my + 14 + L_)
            c.set_source_rgb(*rouge); c.set_line_width(3); c.stroke()
    if trempee > 0:   # gouttes
        for k in range(6):
            gx = -70 + k * 28; gy = 70 + 30 * math.sin(k * 2.3) + ((t * 60 + k * 37) % 70) * trempee
            c.save(); c.translate(gx, gy); c.scale(0.7, 1); c.arc(0, 0, 5, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.85, 0.9, 1, 0.55 * trempee); c.fill()
            c.arc(gx - 1.5, gy - 2, 1.5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.8 * trempee); c.fill()
    c.restore()


def corps(c, s, trempee=0.0, bras=0.0, aiguille=0.0):
    """Corps assis : robe vichy, col blanc, bras ballants, jambes en collants rayés (origine = bas, centre)."""
    robe = tuple(v * (1 - 0.35 * trempee) for v in ROBE)
    # jambes vers l'avant
    for sgn in (-1, 1):
        x = sgn * 34
        c.save(); c.translate(x, -24); c.scale(1, 0.55)
        for k in range(5):
            c.arc(0, 30 + k * 16, 22, 0, 2 * math.pi)
            c.set_source_rgb(*((0.92, 0.9, 0.86) if k % 2 == 0 else (0.62, 0.15, 0.15))); c.fill()
        c.restore()
        c.save(); c.translate(x, 28); c.scale(1.1, 0.6); c.arc(0, 0, 24, 0, 2 * math.pi); c.restore()
        c.set_source(grad_rad(c, x - 6, 22, 2, 26, [(0, (0.3, 0.15, 0.1)), (1, (0.08, 0.04, 0.03))])); c.fill()
    # robe
    c.move_to(-58, -150); c.curve_to(-70, -90, -98, -40, -100, -8); c.curve_to(-50, 6, 50, 6, 100, -8)
    c.curve_to(98, -40, 70, -90, 58, -150); c.close_path()
    c.set_source(grad_lin(c, -100, 0, 100, 0, [(0, tuple(v * 0.6 for v in robe)), (0.4, robe), (1, tuple(v * 0.55 for v in robe))])); c.fill_preserve()
    c.save(); c.clip()
    for k in range(-12, 12):   # vichy
        c.rectangle(k * 16, -160, 7, 180); c.set_source_rgba(1, 1, 1, 0.13); c.fill()
    for k in range(12):
        c.rectangle(-110, -160 + k * 16, 220, 7); c.set_source_rgba(1, 1, 1, 0.13); c.fill()
    for k in range(5):
        x = -70 + k * 35
        c.move_to(x, -100); c.curve_to(x - 6, -60, x + 8, -30, x - 4, 0); c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(6); c.stroke()
    c.restore()
    # col
    for sgn in (-1, 1):
        c.move_to(0, -150); c.curve_to(sgn * 20, -160, sgn * 60, -150, sgn * 58, -128); c.curve_to(sgn * 40, -118, sgn * 12, -126, 0, -138)
        c.set_source_rgb(*[v * (1 - 0.3 * trempee) for v in (0.94, 0.92, 0.88)]); c.fill()
    # bras ballants en tissu
    for sgn in (-1, 1):
        lev = bras if sgn == 1 else 0
        c.save(); c.translate(sgn * 56, -140); c.rotate(sgn * (0.25 - 1.6 * lev))
        c.move_to(-14, 0); c.curve_to(-18, 40, -14, 80, -12, 100); c.curve_to(-4, 112, 10, 112, 14, 100); c.curve_to(16, 70, 18, 30, 14, 0); c.close_path()
        c.set_source(grad_lin(c, -16, 0, 16, 0, [(0, tuple(v * 0.7 for v in LIN)), (0.5, LIN), (1, tuple(v * 0.6 for v in LIN))])); c.fill()
        for k in range(5):
            _point(c, -12, 15 + k * 18, -16, 22 + k * 18, (0.35, 0.25, 0.18), 1.6)
        if sgn == 1 and aiguille > 0:   # grande aiguille tenue dans la main, fil rouge
            c.save(); c.translate(0, 104); c.rotate(-0.5)
            c.move_to(0, 10); c.curve_to(30, 80 * aiguille, -40, 120 * aiguille, 20, 190 * aiguille)
            c.set_source_rgba(0.75, 0.05, 0.05, aiguille); c.set_line_width(3); c.stroke()
            c.move_to(-3, -10); c.line_to(0, -150 * aiguille); c.line_to(3, -10); c.close_path()
            c.set_source(grad_lin(c, -4, 0, 4, 0, [(0, (0.45, 0.47, 0.5)), (0.5, (0.95, 0.96, 1)), (1, (0.4, 0.42, 0.45))])); c.fill()
            c.save(); c.translate(0, 0); c.scale(1, 2.2); c.arc(0, 0, 3.2, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(0.55, 0.57, 0.6); c.set_line_width(1.5); c.stroke()
            c.restore()
        c.restore()


def poupee_assise(c, x, y, s, t=0.0, **etat):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.translate(0, 20); c.scale(1, 0.22); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, 0, 20, 10, 130, [(0, (0, 0, 0, 0.55)), (1, (0, 0, 0, 0))])); c.fill()
    corps(c, s, etat.get("trempee", 0.0), etat.pop("bras", 0.0), etat.pop("aiguille", 0.0))
    tete(c, 0, -235, 0.95, t=t, **etat)
    c.restore()
