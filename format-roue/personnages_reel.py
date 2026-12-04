"""Personnages au rendu plus réaliste : la petite fille (gros plan) et la Pleureuse (femme en blanc trempée).

Les personnages sont dessinés en couleurs « albedo » puis éclairés en numpy (eclairer_perso) :
lumière principale latérale, contre-jour coloré, ombre portée du côté opposé.
"""
import math, random
import cairo, cv2
import numpy as np
from reel import grad_lin, grad_rad, poly, vers_np, couleur

PEAU = (0.96, 0.8, 0.7)
CHEV = (0.36, 0.22, 0.13)


# --------------------------------------------------------------------------- éclairage d'un calque personnage
def eclairer_perso(c, draw, x, y, w, h, cle=(1, 0.9, 0.8), cote=-1, fill=(0.2, 0.25, 0.4), rim=(0.6, 0.7, 1), rim_k=1.0, ombre=0.8, flou=0.0):
    """Dessine draw(cc) (origine = coin haut-gauche d'une boîte w x h) dans un calque, l'éclaire et le pose en (x, y)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w), int(h)); cc = cairo.Context(s); draw(cc)
    f = vers_np(s); a = f[..., 3]
    hh, ww = a.shape
    xx = np.linspace(-1, 1, ww, dtype=np.float32)[None, :] * cote
    lumi = np.clip(0.5 + 0.5 * xx, 0, 1) ** 1.3          # côté éclairé -> 1
    dist = cv2.GaussianBlur(a, (0, 0), max(2, w * 0.03))
    rimm = np.clip(a - cv2.GaussianBlur(a, (0, 0), max(2, w * 0.012)), 0, 1) * np.clip(-xx * 1.5 + 0.3, 0, 1)
    L = (couleur(fill)[None, None] * (1 - ombre * (1 - lumi))[..., None] + couleur(cle)[None, None] * lumi[..., None] * (0.4 + 0.6 * dist[..., None]))
    rgb = f[..., :3] * L + couleur(rim)[None, None] * rimm[..., None] * a[..., None] * 1.6 * rim_k
    out = np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)
    if flou > 0:
        out = cv2.GaussianBlur(out, (0, 0), flou)
    s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w), int(h))
    arr = np.ndarray((hh, ww, 4), np.uint8, s2.get_data(), strides=(s2.get_stride(), 4, 1))
    arr[:] = np.clip(out * 255, 0, 255).astype(np.uint8); s2.mark_dirty()
    c.set_source_surface(s2, x, y); c.paint()


# --------------------------------------------------------------------------- la petite fille (buste)
def fille(c, t=0.0, bouche=0.0, main_gorge=0.0, coutures=0.0, sourire=0.0, peur=0.0, regard=(0.0, 0.0), cligne=True, poupee=False):
    """Buste dans une boîte 600 x 800, visage centré vers (300, 330)."""
    rnd = random.Random(3)
    # cheveux arrière
    c.move_to(110, 330); c.curve_to(70, 120, 200, 40, 300, 40); c.curve_to(400, 40, 530, 120, 490, 330)
    c.curve_to(520, 520, 560, 640, 540, 800); c.line_to(60, 800); c.curve_to(40, 640, 80, 520, 110, 330)
    c.set_source(grad_lin(c, 0, 40, 0, 800, [(0, tuple(v * 1.1 for v in CHEV)), (1, tuple(v * 0.6 for v in CHEV))])); c.fill()
    # pyjama (épaules)
    c.move_to(80, 800); c.curve_to(90, 640, 170, 590, 300, 585); c.curve_to(430, 590, 510, 640, 520, 800); c.close_path()
    c.set_source(grad_lin(c, 80, 0, 520, 0, [(0, (0.7, 0.75, 0.9)), (0.5, (0.85, 0.88, 0.98)), (1, (0.65, 0.7, 0.85))])); c.fill_preserve()
    c.save(); c.clip()
    for k in range(30):
        x_ = rnd.uniform(80, 520); y_ = rnd.uniform(600, 800)
        c.arc(x_, y_, 9, 0, 2 * math.pi); c.set_source_rgba(1, 0.85, 0.55, 0.7); c.fill()
    c.restore()
    c.move_to(240, 590); c.curve_to(270, 630, 330, 630, 360, 590); c.set_source_rgb(0.95, 0.95, 1); c.set_line_width(10); c.stroke()
    # cou
    c.rectangle(255, 470, 90, 130); c.set_source(grad_lin(c, 255, 0, 345, 0, [(0, (0.8, 0.62, 0.54)), (1, (0.9, 0.72, 0.64))])); c.fill()
    # visage
    c.move_to(300, 120)
    c.curve_to(400, 120, 425, 220, 418, 320); c.curve_to(410, 430, 360, 505, 300, 508)
    c.curve_to(240, 505, 190, 430, 182, 320); c.curve_to(175, 220, 200, 120, 300, 120)
    c.set_source(grad_rad(c, 270, 300, 20, 260, [(0, (1, 0.86, 0.78)), (0.7, PEAU), (1, (0.85, 0.66, 0.58))])); c.fill()
    for sgn in (-1, 1):   # joues
        c.set_source(grad_rad(c, 300 + sgn * 70, 385, 2, 50, [(0, (0.95, 0.5, 0.5, 0.35 * (1 - peur))), (1, (0.95, 0.5, 0.5, 0))])); c.paint()
    # yeux
    cl = 0.0
    if cligne:
        ph = (t * 0.33) % 1
        cl = max(0, 1 - abs(ph - 0.5) / 0.03) if ph > 0.47 else 0
    for sgn in (-1, 1):
        ex, ey = 300 + sgn * 62, 320
        c.save(); c.translate(ex, ey); c.scale(1, 0.62 + 0.15 * peur); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.97, 0.95, 0.93); c.fill()
        c.save(); c.translate(ex, ey); c.scale(1, 0.62 + 0.15 * peur); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore(); c.clip()
        ix, iy = ex + regard[0] * 10, ey + regard[1] * 6
        c.arc(ix, iy, 20, 0, 2 * math.pi); c.set_source(grad_rad(c, ix, iy, 4, 21, [(0, (0.35, 0.25, 0.15)), (0.8, (0.5, 0.36, 0.2)), (1, (0.2, 0.12, 0.07))])); c.fill()
        c.arc(ix, iy, 9 - 2 * peur, 0, 2 * math.pi); c.set_source_rgb(0.02, 0.01, 0.01); c.fill()
        c.arc(ix - 7, iy - 7, 5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
        c.rectangle(ex - 40, ey - 40, 80, 16); c.set_source_rgba(0.3, 0.15, 0.1, 0.25); c.fill()   # ombre de la paupière
        if cl > 0:
            c.rectangle(ex - 40, ey - 40, 80, 80 * cl); c.set_source_rgb(*PEAU); c.fill()
        c.reset_clip()
        c.move_to(ex - 36, ey - 2); c.curve_to(ex - 20, ey - 26 - 6 * peur, ex + 20, ey - 26 - 6 * peur, ex + 36, ey - 4)
        c.set_source_rgb(0.2, 0.12, 0.08); c.set_line_width(3.5); c.stroke()                   # cils
        c.move_to(ex - 34, ey - 52 - 10 * peur); c.curve_to(ex - 10, ey - 64 - 12 * peur, ex + 20, ey - 62 - 8 * peur, ex + 36, ey - 50 + (sgn * 6 * peur))
        c.set_source_rgba(*CHEV, 0.9); c.set_line_width(7); c.stroke()                           # sourcils
    # nez
    c.move_to(300, 345); c.curve_to(295, 380, 290, 395, 300, 400)
    c.set_source_rgba(0.6, 0.38, 0.3, 0.4); c.set_line_width(3); c.stroke()
    for sgn in (-1, 1):
        c.arc(300 + sgn * 9, 398, 4, 0, 2 * math.pi); c.set_source_rgba(0.5, 0.3, 0.25, 0.35); c.fill()
    # bouche
    my = 448
    ouv = bouche * (0.5 + 0.5 * abs(math.sin(t * 11))) if bouche > 0 else 0
    if ouv > 0.05:
        c.save(); c.translate(300, my); c.scale(1, 0.35 + ouv); c.arc(0, 0, 22, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.35, 0.08, 0.08); c.fill()
    lev = (0.75, 0.42, 0.42)
    c.move_to(268, my); c.curve_to(285, my - 8 + 10 * sourire, 315, my - 8 + 10 * sourire, 332, my)
    c.curve_to(315, my + 12, 285, my + 12, 268, my)
    if sourire:
        c.move_to(262, my - 4 * sourire); c.curve_to(280, my + 14 * sourire, 320, my + 14 * sourire, 338, my - 4 * sourire)
    c.set_source_rgb(*lev); c.set_line_width(4); c.stroke()
    if coutures > 0:   # traces de points de couture qui apparaissent sur ses lèvres
        for k in range(5):
            xx = 276 + k * 12
            c.move_to(xx, my - 12); c.line_to(xx + 1, my + 13)
            c.set_source_rgba(0.55, 0.06, 0.06, coutures * 0.85); c.set_line_width(3); c.stroke()
            for yy in (my - 13, my + 14):
                c.arc(xx, yy, 2, 0, 2 * math.pi); c.set_source_rgba(0.4, 0.05, 0.05, coutures); c.fill()
    # frange et mèches devant
    for k in range(22):
        x0 = 190 + k * 10
        c.move_to(300 + (x0 - 300) * 0.3, 70); c.curve_to(x0, 110, x0 + 8 * math.sin(k), 170, x0 + 6 * math.sin(k * 1.3), 200 + 18 * math.sin(k * 2.1))
        c.set_source_rgba(*[v * (0.8 + 0.3 * (k % 3) / 2) for v in CHEV], 1); c.set_line_width(14); c.stroke()
    for sgn in (-1, 1):
        for k in range(6):
            x0 = 300 + sgn * (110 + k * 8)
            c.move_to(x0, 150); c.curve_to(x0 + sgn * 20, 300, x0 + sgn * (10 + 4 * math.sin(t * 1.3 + k)), 450, x0 + sgn * 30, 640 + 20 * k)
            c.set_source_rgba(*[v * 0.9 for v in CHEV], 1); c.set_line_width(12); c.stroke()
    if main_gorge > 0:   # main posée sur la gorge (doigts à l'horizontale sur le cou)
        y_ = 560 + 120 * (1 - main_gorge)
        c.move_to(330, 800); c.curve_to(330, 700, 350, y_ + 60, 345, y_ + 40)
        for k in range(4):
            yy = y_ + k * 17
            c.line_to(250 - 6 * abs(k - 1.5), yy); c.curve_to(238, yy + 2, 238, yy + 14, 250 - 6 * abs(k - 1.5), yy + 15)
        c.line_to(330, y_ + 80); c.curve_to(380, y_ + 120, 390, 700, 400, 800); c.close_path()
        c.set_source(grad_lin(c, 240, 0, 400, 0, [(0, (0.98, 0.82, 0.74)), (1, (0.8, 0.6, 0.52))])); c.fill()
        for k in range(1, 4):
            c.move_to(252, y_ + k * 17); c.line_to(320, y_ + k * 17 + 2); c.set_source_rgba(0.5, 0.3, 0.25, 0.35); c.set_line_width(2); c.stroke()


# --------------------------------------------------------------------------- la Pleureuse
BLANC = (0.88, 0.89, 0.9)

def pleureuse(c, t=0.0, bras=0.0, tend=0.0, visage=0.0, trempee=1.0, cri=0.0):
    """Femme en blanc, pieds en bas. Boîte 500 x 1100 (pieds vers (250, 1090)).
    bras : 0 le long du corps, 1 tendu vers l'avant (main à droite) ; visage : 0 caché, 1 entrevu."""
    rnd = random.Random(7)
    sw = 6 * math.sin(t * 1.3)
    # robe trempée, collée au corps, ourlet déchiré
    c.move_to(200, 300); c.curve_to(150, 420, 150, 600, 140, 760); c.curve_to(120, 900, 90, 1000, 80, 1090)
    for k in range(12):
        x = 80 + k * 30
        c.line_to(x + 12, 1100 - 14 * (k % 2) + 8 * math.sin(t * 2 + k)); c.line_to(x + 30, 1088 + 10 * math.sin(k * 1.9))
    c.line_to(430, 1090); c.curve_to(400, 960, 360, 860, 350, 760); c.curve_to(345, 600, 340, 420, 300, 300); c.close_path()
    c.set_source(grad_lin(c, 120, 0, 420, 0, [(0, tuple(v * 0.62 for v in BLANC)), (0.45, BLANC), (1, tuple(v * 0.55 for v in BLANC))])); c.fill_preserve()
    c.save(); c.clip()
    for k in range(16):   # plis verticaux, tissu mouillé
        x = 130 + k * 19 + rnd.uniform(-6, 6)
        c.move_to(x, 330); c.curve_to(x + rnd.uniform(-10, 10) + sw, 600, x + rnd.uniform(-20, 20), 850, x + rnd.uniform(-24, 24) + sw, 1100)
        c.set_source_rgba(0, 0, 0, rnd.uniform(0.08, 0.2)); c.set_line_width(rnd.uniform(4, 12)); c.stroke()
        c.move_to(x + 7, 330); c.curve_to(x + 7 + sw, 600, x + 3, 850, x + 6 + sw, 1100)
        c.set_source_rgba(1, 1, 1, 0.15); c.set_line_width(2); c.stroke()
    c.set_source(grad_lin(c, 0, 760, 0, 1100, [(0, (0.3, 0.35, 0.4, 0)), (1, (0.25, 0.3, 0.35, 0.45 * trempee))])); c.paint()
    c.restore()
    # bras
    peau = (0.8, 0.84, 0.88)
    for sgn in (-1, 1):
        lev = bras if sgn == 1 else bras * 0.2
        bx, by = 250 + sgn * 70, 330
        ang = sgn * 0.12 - sgn * lev * 1.2 if sgn == 1 else -0.12
        L = 380
        ex, ey = bx + L * math.sin(ang) + (sgn * tend * 60), by + L * math.cos(ang) - tend * 40
        c.move_to(bx, by); c.curve_to(bx + (ex - bx) * 0.3, by + (ey - by) * 0.4, ex - 8, ey - 60, ex, ey)
        c.set_source_rgb(*peau); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(bx, by); c.curve_to(bx + (ex - bx) * 0.3, by + (ey - by) * 0.4, ex - 8, ey - 60, ex, ey)
        c.set_source_rgba(1, 1, 1, 0.3); c.set_line_width(8); c.stroke()
        # main aux longs doigts
        for k in range(4):
            a = math.atan2(ey - by, ex - bx) + (k - 1.5) * 0.18
            c.move_to(ex, ey); c.line_to(ex + 70 * math.cos(a) - 5 * k * tend, ey + 70 * math.sin(a))
            c.set_source_rgb(*[v * 0.95 for v in peau]); c.set_line_width(8); c.stroke()
    # épaules, buste
    c.move_to(170, 300); c.curve_to(190, 250, 310, 250, 330, 300); c.line_to(330, 420); c.line_to(170, 420); c.close_path()
    c.set_source(grad_lin(c, 170, 0, 330, 0, [(0, tuple(v * 0.7 for v in BLANC)), (0.5, BLANC), (1, tuple(v * 0.6 for v in BLANC))])); c.fill()
    # tête
    c.save(); c.translate(250 + sw * 0.3, 190); c.scale(1, 1.25); c.arc(0, 0, 62, 0, 2 * math.pi); c.restore()
    c.set_source(grad_rad(c, 240, 180, 10, 90, [(0, (0.92, 0.94, 0.96)), (1, (0.62, 0.66, 0.72))])); c.fill()
    if visage > 0:  # visage entrevu entre les mèches : orbites sombres, bouche ouverte
        for sgn in (-1, 1):
            c.save(); c.translate(250 + sgn * 24, 180); c.scale(1, 0.7); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.05, 0.05, 0.08, visage); c.fill()
            c.arc(250 + sgn * 24, 180, 3, 0, 2 * math.pi); c.set_source_rgba(0.9, 0.95, 1, visage); c.fill()
        c.save(); c.translate(250, 240); c.scale(1, 1.2 + cri); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.04, 0.02, 0.03, visage); c.fill()
        for sgn in (-1, 1):   # larmes
            c.move_to(250 + sgn * 24, 192); c.curve_to(250 + sgn * 26, 220, 250 + sgn * 22, 240, 250 + sgn * 25, 275)
            c.set_source_rgba(0.1, 0.12, 0.15, 0.7 * visage); c.set_line_width(3); c.stroke()
    # longs cheveux noirs mouillés qui tombent devant le visage
    ecart = 0.55 * visage
    for k in range(70):
        u = k / 69
        x0 = 192 + 116 * u
        if visage > 0 and abs(u - 0.5) < 0.32:   # les mèches s'écartent et laissent voir le visage
            x0 += (-1 if u < 0.5 else 1) * 62 * visage * (1 - abs(u - 0.5) / 0.32 * 0.5)
        bas = 420 + 260 * math.sin(u * math.pi) + rnd.uniform(-40, 60)
        xe = x0 + (u - 0.5) * 80 + sw + 6 * math.sin(t * 1.1 + k)
        c.move_to(250 + (x0 - 250) * 0.4, 128)
        c.curve_to(x0, 150, x0 + rnd.uniform(-8, 8), (150 + bas) / 2, xe, bas)
        g = rnd.uniform(0.02, 0.07)
        c.set_source_rgba(g, g, g + 0.01, 0.95); c.set_line_width(rnd.uniform(4, 9)); c.stroke()
    for k in range(10):   # reflets humides
        x0 = 205 + k * 10
        c.move_to(x0, 160); c.curve_to(x0 + 4, 220, x0 - 3, 280, x0 + 2, 330)
        c.set_source_rgba(0.6, 0.7, 0.85, 0.12); c.set_line_width(2); c.stroke()
    # gouttes qui tombent des cheveux et de la robe
    for k in range(8):
        gx = 200 + k * 16; gy = 500 + ((t * 420 + k * 97) % 600)
        c.save(); c.translate(gx, gy); c.scale(0.6, 1); c.arc(0, 0, 4, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.75, 0.85, 1, 0.6 * trempee); c.fill()
