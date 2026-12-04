"""Histoire après la roue : « L'Enfant Scellé contre Le Roi Maudit ».

Version de validation SANS voix off : le texte s'affiche en sous-titres (rythme d'une voix posée),
scènes animées en pycairo dans la DA de la roue, bruitages Freesound CC0.

Usage : python3 histoire.py <sortie.mp4> [nb_processus]
"""
import math, random, os, sys, subprocess, wave
import cairo, cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roue as R
import anime as A
import ambiance as AMB
import selection as SEL
import fond as F
from personnages import OUT, ell, shade, fill_outline, glow, body
from fx import splat, coulure
from typo import titre_fx, texte_simple, GOTH, METAL, SANG_F

W, H, FPS = 1080, 1920, 30
SOUS = "Anton"
JAUNE = (1, 0.86, 0.1)
ORANGE = (1, 0.5, 0.12)
ROUGE = (0.95, 0.12, 0.15)
BLEU_NUIT = (0.35, 0.5, 1)

# --------------------------------------------------------------------------- script
# (texte affiché, scène, options) — options : rev = révélation (titre à la place du sous-titre)
SCRIPT = [
    ("Il est trois heures dix-sept.", "maison", {}),
    ("Tu gardes ta petite sœur chez ta grand-mère.", "maison", {}),
    ("Dehors, les oiseaux se taisent.", "maison", {}),
    ("Ta sœur sort une boîte du grenier.", "grenier", {}),
    ("Dedans, un doigt noir couvert de marques.", "boite", {}),
    ("Elle chuchote : il me parle.", "boite", {}),
    ("Les lampes s'éteignent, une par une.", "salon", {}),
    ("Des marques noires rampent sur sa joue.", "visage", {}),
    ("Le Roi Maudit.", "rev_roi", {"rev": True}),
    ("Quatre yeux s'ouvrent sur son visage.", "visage2", {}),
    ("Une bouche s'ouvre dans sa main. Elle te mord.", "morsure", {}),
    ("Trois coups à la porte.", "porte", {}),
    ("Grand-mère disait : si le bois est chaud, ouvre.", "porte", {}),
    ("Le bois est brûlant.", "porte", {}),
    ("Un garçon, un sceau sur le ventre.", "porte", {}),
    ("L'Enfant Scellé.", "rev_enfant", {"rev": True}),
    ("Le Roi Maudit ricane : toi aussi, tu portes un monstre.", "face", {}),
    ("L'Enfant arrache son sceau.", "sceau", {}),
    ("Neuf queues de feu envahissent la maison.", "renard", {}),
    ("Le Roi Maudit quitte ta sœur pour posséder le renard.", "fumee", {}),
    ("Mais on ne possède pas un démon.", "yeux", {}),
    ("Le renard le dévore.", "machoires", {}),
    ("Silence. Tu as survécu.", "aube", {}),
    ("Ta sœur dort. Les marques ont disparu.", "dort", {}),
    ("Mais la morsure sur ta main…", "twist", {}),
    ("…devient une bouche.", "twist", {}),
    ("Et elle chuchote : plus que dix-neuf.", "twist", {}),
]
# --------------------------------------------------------------------------- voix off (Fish Audio)
VOIX_DIR = os.environ.get("VOIX_DIR", "/tmp/claude-0/s/139923027966/scratchpad/voix/clips")
SILENCE = ("silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.025:stop_periods=-1:"
           "stop_duration=0.06:stop_threshold=-42dB:stop_silence=0.05")
CHAINE = ("highpass=f=90,equalizer=f=220:t=q:w=1:g=-3.5,equalizer=f=500:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=3.5,"
          "highshelf=f=8500:g=4,afftdn=nr=8,deesser,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150,"
          "loudnorm=I=-13:TP=-1.5:LRA=11")

def _clip(nom):
    """Clip de voix sans blancs (télécharge depuis Fish Audio si absent ; voir voix_off.json)."""
    wav = os.path.join(VOIX_DIR, nom + ".wav")
    if not os.path.exists(wav):
        import json
        man = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_off.json")))
        tid = next(c_["task_id"] for c_ in man["clips"] if c_["nom"] == nom)
        os.makedirs(VOIX_DIR, exist_ok=True); mp3 = os.path.join(VOIX_DIR, "raw_" + nom + ".mp3")
        url = None
        for jour in (man["date"],):
            url = f"https://platform.r2.fish.audio/tasks/{jour}/{tid}.mp3"
        subprocess.run(["curl", "-s", "-o", mp3, url], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", SILENCE, "-ac", "1", "-ar", "44100", wav], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

try:
    VOIX = {n: _clip(n) for n in ["i0", "i1", "i2", "i3"] + [f"s{k}" for k in range(27)]}
except Exception as ex:  # pas de voix : version texte seul
    print("voix off indisponible :", ex); VOIX = {}

def _syll(w):
    import re
    return max(1, len(re.findall(r"[aeiouyàâéèêëîïôûùœ]+", w.lower())))

FIN = 1.8           # queue noire finale
MOT = 0.29          # secondes par mot (débit d'une voix posée)


def _mots(s):
    return [w for w in s.replace("…", " ").split() if w.strip(" .,:;!?")]

def chronologie():
    beats, t, prev = [], 0.0, None
    for i, (txt, sc, op) in enumerate(SCRIPT):
        mots = _mots(txt); n = len(mots)
        v = VOIX.get(f"s{i}")
        if v is not None:
            dv = len(v) / 44100; v0 = 0.25 if op.get("rev") else 0.12
            d = max(2.2, dv + 0.9) if op.get("rev") else dv + v0 + 0.26
            # temps de chaque mot dans la voix (syllabes + petites pauses sur la ponctuation)
            pw = [_syll(w) + (0.8 if w[-1] in ".,:;!?…" else 0) for w in mots]; tot = sum(pw); x = v0; mt = []
            for w_, p_ in zip(mots, pw):
                l = dv * p_ / tot; mt.append((x, x + l * (_syll(w_) / p_))); x += l
        else:
            d = 2.2 if op.get("rev") else 0.32 + MOT * n
            if txt.endswith("."): d += 0.08
            v0, mt = 0.1, None
        beats.append(dict(i=i, txt=txt, sc=sc, op=op, t0=t, d=d, v0=v0, mt=mt))
        t += d
    # temps de début de chaque scène + index du beat dans la scène
    s0, k = 0.0, 0
    for i, b in enumerate(beats):
        if i == 0 or b["sc"] != beats[i - 1]["sc"]:
            s0, k = b["t0"], 0
        else:
            k += 1
        b["s0"], b["k"] = s0, k
    return beats, t + FIN

BEATS, DUREE = chronologie()
IMPACTS = []        # instants (temps histoire) des chocs visuels -> aberration chromatique
for b in BEATS:
    if b["op"].get("rev"): IMPACTS.append(b["t0"])
_t = {b["sc"] + str(b["k"]): b for b in BEATS}
IMPACTS += [_t["morsure0"]["t0"] + 0.55 * _t["morsure0"]["d"], _t["sceau0"]["t0"] + 0.45 * _t["sceau0"]["d"],
            _t["renard0"]["t0"], _t["machoires0"]["t0"] + 0.45 * _t["machoires0"]["d"]]


# --------------------------------------------------------------------------- sous-titres
def _groupes(txt):
    mots = _mots(txt); out, cur = [], []
    for w in mots:
        cur.append(w)
        if len(cur) == 3 or (len(cur) == 2 and len("".join(cur)) > 10) or w[-1] in ".,:;!?":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def sous_titre(c, b, bt):
    """Une ligne de 2–3 mots, Anton capitales, contour noir épais, mot courant en jaune."""
    grp = _groupes(b["txt"]); mots = sum(grp, [])
    if b.get("mt"):
        mt = b["mt"]; i = 0
        for k_, (a_, _) in enumerate(mt):
            if bt >= a_ - 0.03: i = k_
    else:
        dm = (b["d"] - 0.35) / len(mots); mt = [(0.1 + k_ * dm, 0) for k_ in range(len(mots))]
        i = min(len(mots) - 1, max(0, int((bt - 0.1) / dm)))
    j = 0
    for g in grp:
        if i < j + len(g): break
        j += len(g)
    debut = mt[j][0]
    pop = 1 + 0.18 * (1 - SEL.ease((bt - debut) / 0.12))
    size = 104
    c.save(); c.select_font_face(SOUS); c.set_font_size(size)
    disp = [w.strip(".,:;…").upper() for w in g]
    esp = 26; larg = [c.text_extents(w).x_advance for w in disp]
    tw = sum(larg) + esp * (len(disp) - 1)
    sc = pop * min(1, 960 / tw)
    c.translate(W / 2, 1420); c.scale(sc, sc)
    e = c.text_extents("".join(disp)); x = -tw / 2
    paths = []
    for w, l in zip(disp, larg):
        c.new_path(); c.move_to(x, e.height / 2); c.text_path(w); paths.append(c.copy_path()); x += l + esp
    c.new_path(); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for p in paths:
        c.append_path(p); c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(34); c.stroke()
    for p in paths:
        c.append_path(p); c.set_source_rgb(0, 0, 0); c.set_line_width(20); c.stroke()
    for k, p in enumerate(paths):
        c.append_path(p); c.set_source_rgb(*(JAUNE if j + k == i else (1, 1, 1))); c.fill()
    c.restore()


# --------------------------------------------------------------------------- helpers de dessin
def cam(c, z, cx=W / 2, cy=H / 2, dx=0, dy=0):
    c.translate(cx + dx, cy + dy); c.scale(z, z); c.translate(-cx, -cy)

def secousse(c, k, f=1.0):
    if k > 0: c.translate(22 * k * f * math.sin(k * 97 + 1), 16 * k * f * math.cos(k * 83))

def degrade(c, haut, bas, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *haut); g.add_color_stop_rgb(1, *bas)
    c.set_source(g); c.paint()

def lueur(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.4, *col, a * 0.4); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def fond_plein(c, col, t, cy=900, choc=None):
    """Fond animé de la roue étendu à tout l'écran (révélations)."""
    old = F.HH; F.HH = H
    try: F.fond(c, 0, col, t, 0.0, choc, cy)
    finally: F.HH = old

def perso(c, draw, tint, t, cx, cy, s, halo=None, ha=0.8, fondu=0.38, sombre=0.0, silhouette=0.0, rim=None):
    """Personnage vectoriel agrandi (boîte 300x320) + halo flou, liseré et fondu au noir vers le bas."""
    P = int(50 * s); sw, sh = int(300 * s) + 2 * P, int(320 * s) + 2 * P
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh); cc = cairo.Context(surf)
    cc.translate(P, P); cc.scale(s, s)
    cc.translate(150, 320); cc.scale(1 + 0.006 * math.sin(t * 2.1), 1 + 0.014 * math.sin(t * 2.1)); cc.translate(-150, -320)
    draw(cc, tint, t); surf.flush()
    arr = np.ndarray((sh, sw, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1))
    f = arr.astype(np.float32)
    a = f[..., 3] / 255
    yy = (np.arange(sh) - P) / (320 * s)
    k = 1 - 0.95 * np.clip((yy - (1 - fondu)) / fondu, 0, 1)
    f[..., :3] *= (k[:, None] * (1 - sombre) * (1 - silhouette))[..., None]
    if rim is not None or silhouette > 0:
        rc = np.array((rim or (1, 0.6, 0.3))[::-1], np.float32) * 255
        e = np.clip(a - cv2.GaussianBlur(a, (0, 0), 3 * s), 0, 1) * 2.4 * k[:, None]
        f[..., :3] += rc * e[..., None] * a[..., None]
    if halo is not None:
        g = cv2.GaussianBlur(a, (0, 0), 16 * s) * ha
        hc = np.array(halo[::-1], np.float32) * 255
        under = np.empty_like(f); under[..., :3] = hc * g[..., None]; under[..., 3] = 255 * g
        f = f + under * (1 - a[..., None])
    arr[:] = np.clip(f, 0, 255).astype(np.uint8); surf.mark_dirty()
    c.set_source_surface(surf, cx - sw / 2, cy - sh / 2); c.paint()


# ------------------------------------------------------------ la petite sœur
PEAU = (0.96, 0.86, 0.8)

def _marques(c, k):
    lignes = [[(112, 128), (100, 150), (108, 172)], [(188, 128), (200, 150), (192, 172)],
              [(150, 92), (140, 106), (150, 118), (160, 106), (150, 92)], [(118, 190), (132, 200), (128, 214)],
              [(182, 190), (168, 200), (172, 214)], [(96, 120), (124, 116)], [(204, 120), (176, 116)]]
    c.set_source_rgb(0.04, 0.0, 0.02); c.set_line_width(5.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for n, pts in enumerate(lignes):
        kk = min(1, max(0, k * len(lignes) - n * 0.7))
        if kk <= 0: continue
        segs = len(pts) - 1; m = kk * segs
        c.move_to(*pts[0])
        for s in range(segs):
            if m <= s: break
            u = min(1, m - s); (x0, y0), (x1, y1) = pts[s], pts[s + 1]
            c.line_to(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
        c.stroke()

def fille_buste(marques=0.0, sourire=0.0, yeux=0.0, dort=0.0, rouge=0.0):
    def draw(c, tint, t):
        c.move_to(78, 150); c.curve_to(66, 36, 234, 36, 222, 150); c.line_to(236, 262)
        c.curve_to(200, 276, 100, 276, 64, 262); c.close_path()
        c.set_source_rgb(0.05, 0.04, 0.08); fill_outline(c, 4)
        body(c, (0.82, 0.62, 0.74), tint, 215, 244)
        c.rectangle(134, 212, 32, 36); c.set_source_rgb(*[v * 0.85 for v in PEAU]); c.fill()
        A.visage(c, 150, 150, 58, 70, PEAU)
        if dort:  # joues
            for s in (-1, 1): glow(c, 150 + s * 34, 178, 18, (1, 0.5, 0.55), 0.45)
        _marques(c, marques)
        # frange
        c.move_to(86, 146); c.curve_to(78, 64, 222, 64, 214, 146)
        for k in range(8, -1, -1):
            c.line_to(86 + k * 16 + 8, 118 + 10 * (k % 2)); c.line_to(86 + k * 16, 132 + 6 * (k % 3 == 0))
        c.close_path(); c.set_source_rgb(0.05, 0.04, 0.08); fill_outline(c, 4)
        cligne = (not dort) and rouge < 0.9 and (t % 3.1) < 0.13
        c.set_source_rgb(0.05, 0.04, 0.08); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for s in (-1, 1):  # mèches qui bougent
            for j in range(3):
                x0 = 150 + s * (62 + j * 6); sw = 6 * math.sin(t * 1.4 + j + s)
                c.move_to(x0, 150); c.curve_to(x0 + s * 6 + sw, 190, x0 + s * 4 - sw, 230, x0 + s * 8 + sw * 1.5, 262 + 6 * j); c.stroke()
        for s in (-1, 1):
            x, y = 150 + s * 25, 154
            if dort or cligne:
                c.arc(x, y - 4, 12, 0.3, math.pi - 0.3); c.set_source_rgb(*OUT); c.set_line_width(3.5); c.stroke()
                continue
            ell(c, x, y, 15, 17); c.set_source_rgb(0.98, 0.96, 0.94); c.fill_preserve()
            c.set_source_rgb(*OUT); c.set_line_width(3.5); c.stroke()
            iris = (0.25 * (1 - rouge) + 0.95 * rouge, 0.15 * (1 - rouge), 0.3 * (1 - rouge) + 0.05)
            if rouge: glow(c, x, y + 2, 24, (1, 0.05, 0.05), 0.6 * rouge)
            c.set_source_rgb(*iris); ell(c, x, y + 2, 10, 12); c.fill()
            c.set_source_rgb(0, 0, 0); c.arc(x, y + 2, 4.5 * (1 - 0.5 * rouge), 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(x - 4, y - 4, 3.5, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*OUT); c.set_line_width(2.5)  # cils
            for j in range(3):
                c.move_to(x + s * (8 + j * 4), y - 14 + j * 3); c.line_to(x + s * (13 + j * 6), y - 20 + j * 3); c.stroke()
        if yeux > 0:
            for s, (x, y) in ((-1, (122, 184)), (1, (178, 184))):
                c.save(); c.translate(x, y); c.scale(1, max(0.05, yeux)); c.translate(-x, -y)
                A.oeil_manga(c, x, y, 0.62, (1, 0.05, 0.05), t, sens=-s, fente=True); c.restore()
        if sourire > 0:
            A.sourire_dents(c, 150, 200, 14 + 22 * sourire, 9 + 9 * sourire, t, 6 + int(6 * sourire), courbe=0.85)
        else:
            c.move_to(140, 202); c.curve_to(146, 206, 154, 206, 160, 202)
            c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    return draw

def fille_pied(c, x, y, s, t, boite_k=1.0, lueur_boite=0.0, penche=0.0, rim=(0.6, 0.7, 1)):
    """Silhouette de la petite sœur en pied (origine aux pieds), qui tient la boîte."""
    c.save(); c.translate(x, y); c.rotate(penche); c.scale(s, s)
    sil = (0.03, 0.025, 0.05)
    c.set_source_rgb(*sil)
    for sx in (-1, 1):
        c.rectangle(sx * 26 - 13, -170, 26, 170); c.fill()
    c.move_to(-60, -440); c.line_to(60, -440); c.line_to(120, -150); c.line_to(-120, -150); c.close_path(); c.fill()
    c.arc(0, -505, 62, 0, 2 * math.pi); c.fill()
    c.move_to(-70, -500); c.curve_to(-80, -600, 80, -600, 70, -500); c.line_to(78, -440); c.line_to(-78, -440); c.close_path(); c.fill()
    c.set_source_rgba(*rim, 0.65); c.set_line_width(4)
    c.arc(0, -505, 64, -2.6, -0.9); c.stroke()
    c.move_to(62, -440); c.line_to(122, -150); c.stroke()
    ell(c, -20, -498, 6, 4); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    if boite_k:
        boite(c, 0, -300, 150, 110, 0, t, lueur=lueur_boite)
        c.set_source_rgb(*sil)
        for sx in (-1, 1):
            c.move_to(sx * 55, -420); c.line_to(sx * 80, -310); c.line_to(sx * 70, -300); c.line_to(sx * 42, -400); c.fill()
    c.restore()


# ------------------------------------------------------------ objets
def ofuda(c, x, y, w, h, ang, t, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang + 0.04 * math.sin(t * 3))
    c.rectangle(-w / 2, -h / 2, w, h); c.set_source_rgba(0.93, 0.87, 0.7, a); c.fill_preserve()
    c.set_source_rgba(0.35, 0.25, 0.1, a); c.set_line_width(2); c.stroke()
    c.set_source_rgba(0.75, 0.05, 0.05, a); c.set_line_width(w * 0.09); c.set_line_cap(cairo.LINE_CAP_ROUND)
    rnd = random.Random(int(w))
    for k in range(5):
        yy = -h / 2 + h * (0.12 + 0.17 * k)
        c.move_to(-w * 0.25, yy); c.line_to(w * 0.25, yy + rnd.uniform(-3, 3)); c.stroke()
        c.move_to(rnd.uniform(-0.1, 0.1) * w, yy - h * 0.05); c.line_to(rnd.uniform(-0.2, 0.2) * w, yy + h * 0.08); c.stroke()
    c.restore()

def boite(c, x, y, w, h, ouvert, t, lueur=0.0, contenu=None):
    """Boîte laquée noire, cordon rouge, sceau de papier. ouvert ∈ [0,1]."""
    d = h * 0.38
    c.save(); c.translate(x, y)
    if lueur: glow(c, 0, -h / 2, w * 1.4, (1, 0.08, 0.05), 0.55 * lueur)
    if ouvert:  # couvercle relevé derrière
        c.save(); c.translate(d * 0.6, -h / 2 - d); c.rotate(0.35 * ouvert)
        c.rectangle(-w / 2 - 6, -h * 0.75, w + 12, h * 0.75)
        g = cairo.LinearGradient(0, -h, 0, 0); g.add_color_stop_rgb(0, 0.25, 0.06, 0.07); g.add_color_stop_rgb(1, 0.08, 0.02, 0.02)
        c.set_source(g); fill_outline(c, max(2, w * 0.02)); c.restore()
    # face avant
    c.rectangle(-w / 2, -h / 2, w, h)
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, 0.2, 0.05, 0.06); g.add_color_stop_rgb(1, 0.05, 0.01, 0.02)
    c.set_source(g); fill_outline(c, max(2, w * 0.02))
    # dessus (ouvert : intérieur rouge)
    c.move_to(-w / 2, -h / 2); c.line_to(-w / 2 + d * 0.6, -h / 2 - d); c.line_to(w / 2 + d * 0.6, -h / 2 - d); c.line_to(w / 2, -h / 2); c.close_path()
    if ouvert:
        c.set_source_rgb(0.3, 0.0, 0.02); fill_outline(c, max(2, w * 0.02))
        if lueur: glow(c, d * 0.3, -h / 2 - d / 2, w * 0.6, (1, 0.15, 0.1), 0.7 * lueur)
        if contenu:
            c.save(); contenu(c); c.restore()
    else:
        c.set_source_rgb(0.28, 0.07, 0.07); fill_outline(c, max(2, w * 0.02))
    # cordon + sceau
    c.set_source_rgb(0.7, 0.05, 0.05); c.set_line_width(w * 0.04)
    c.move_to(-w * 0.15, -h / 2); c.line_to(-w * 0.15, h / 2); c.stroke()
    ofuda(c, w * 0.18, 0, w * 0.2, h * 0.75, 0.05, t)
    for sx in (-1, 1):  # coins dorés
        c.rectangle(sx * w / 2 - (w * 0.08 if sx > 0 else 0), h / 2 - w * 0.08, w * 0.08, w * 0.08)
        c.set_source_rgb(0.85, 0.65, 0.25); c.fill()
    c.restore()

def doigt(c, x, y, s, ang, t, lueur=1.0, tic=0.0):
    """Doigt momifié, noir, couvert de marques gravées qui rougeoient."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    L = 300
    if lueur: glow(c, 0, -L / 2, 260, (1, 0.05, 0.05), 0.35 * lueur)
    segs = [(0, 64, 58), (-105, 58, 52), (-205, 52, 44)]
    for n, (y0, wb, wt) in enumerate(segs):
        c.save()
        if n == 2: c.translate(0, -105); c.rotate(tic * 0.25); c.translate(0, 105)
        y1 = y0 - 105
        c.move_to(-wb / 2, y0); c.curve_to(-wb / 2 - 6, (y0 + y1) / 2, -wt / 2 - 4, y1 + 10, -wt / 2, y1)
        c.line_to(wt / 2, y1); c.curve_to(wt / 2 + 4, y1 + 10, wb / 2 + 6, (y0 + y1) / 2, wb / 2, y0); c.close_path()
        g = cairo.LinearGradient(-wb / 2, 0, wb / 2, 0)
        g.add_color_stop_rgb(0, 0.05, 0.04, 0.04); g.add_color_stop_rgb(0.35, 0.22, 0.18, 0.17); g.add_color_stop_rgb(1, 0.04, 0.03, 0.03)
        c.set_source(g); fill_outline(c, 4)
        c.set_source_rgba(0, 0, 0, 0.7); c.set_line_width(2.5)  # plis de l'articulation
        for k in range(3):
            c.move_to(-wt / 2 + 6, y0 - 8 - k * 6); c.curve_to(-6, y0 - 4 - k * 6, 6, y0 - 12 - k * 6, wt / 2 - 6, y0 - 8 - k * 6); c.stroke()
        p = 0.6 + 0.4 * math.sin(t * 5 + n * 1.7)
        c.set_source_rgba(1, 0.15 + 0.3 * p, 0.1, 0.95 * lueur * p); c.set_line_width(3)
        for k in range(4):  # marques gravées (encoches)
            xx = -wt / 2 + 10 + k * (wt - 20) / 3
            c.move_to(xx, y0 - 40); c.line_to(xx + 3, y0 - 70); c.stroke()
        c.move_to(-wt / 2 + 6, y0 - 76); c.line_to(wt / 2 - 6, y0 - 38); c.stroke()
        if n == 2:  # ongle long et fendu
            c.move_to(-wt / 2 + 4, y1 + 26); c.curve_to(-wt / 2, y1 - 30, -6, y1 - 80, 4, y1 - 96)
            c.curve_to(10, y1 - 60, wt / 2, y1 - 20, wt / 2 - 4, y1 + 26); c.close_path()
            c.set_source_rgb(0.42, 0.38, 0.28); fill_outline(c, 3)
            c.set_source_rgba(0, 0, 0, 0.6); c.move_to(-4, y1 + 10); c.line_to(2, y1 - 60); c.stroke()
        c.restore()
    c.restore()

def main(c, x, y, s, ang, t, peau=(0.93, 0.78, 0.68), ombre=0.0):
    """Main ouverte, paume vers la caméra. Origine au centre de la paume."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    col = tuple(v * (1 - ombre) for v in peau)
    def capsule(bx, by, L, w, a):
        c.save(); c.translate(bx, by); c.rotate(a)
        c.move_to(-w / 2, 0); c.line_to(-w / 2, -L + w / 2); c.arc(0, -L + w / 2, w / 2, math.pi, 0); c.line_to(w / 2, 0); c.close_path()
        shade(c, 0, -L / 2, L * 0.6, col); fill_outline(c, 5)
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
        for k in (0.35, 0.65):
            c.move_to(-w / 2 + 8, -L * k); c.line_to(w / 2 - 8, -L * k); c.stroke()
        c.restore()
    capsule(-80, 70, 190, 64, -0.85)
    for bx, L, a in ((-72, 175, -0.13), (-24, 205, -0.04), (24, 198, 0.04), (70, 160, 0.15)):
        capsule(bx, -55, L, 50, a)
    c.move_to(-100, -70); c.curve_to(-40, -95, 40, -95, 100, -70); c.curve_to(112, 20, 100, 130, 60, 175)
    c.curve_to(20, 195, -40, 195, -75, 170); c.curve_to(-110, 110, -112, 20, -100, -70); c.close_path()
    shade(c, 0, 0, 160, col); fill_outline(c, 5)
    c.set_source_rgba(0.35, 0.15, 0.12, 0.45); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-95, -40); c.curve_to(-40, -10, 30, -30, 95, -60); c.stroke()
    c.move_to(-100, 0); c.curve_to(-40, 30, 20, 10, 70, -10); c.stroke()
    c.move_to(-60, 120); c.curve_to(-30, 40, -40, -20, -20, -70); c.stroke()
    c.restore()

def bouche_paume(c, x, y, s, k, t, a=1.0):
    """Fente qui s'ouvre en bouche dentée. k ∈ [0,1] ouverture."""
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    w, hh = 80, 8 + 70 * k
    c.move_to(-w, 0); c.curve_to(-w * 0.5, -hh, w * 0.5, -hh, w, 0); c.curve_to(w * 0.5, hh, -w * 0.5, hh, -w, 0); c.close_path()
    c.set_source_rgba(0.25, 0.0, 0.02, a); c.fill_preserve()
    c.set_source_rgba(0.55, 0.05, 0.08, a); c.set_line_width(10); c.stroke()
    c.save(); c.move_to(-w, 0); c.curve_to(-w * 0.5, -hh, w * 0.5, -hh, w, 0); c.curve_to(w * 0.5, hh, -w * 0.5, hh, -w, 0); c.clip()
    c.set_source_rgba(0.97, 0.94, 0.82, a)
    n = 9
    for i in range(n):
        u = (i + 0.5) / n; xx = -w + 2 * w * u; dw = w / n
        yt = -hh * math.sin(math.pi * u) * 0.75; yb = hh * math.sin(math.pi * u) * 0.75
        c.move_to(xx - dw, yt - 4); c.line_to(xx, yt + hh * 0.5); c.line_to(xx + dw, yt - 4); c.fill()
        c.move_to(xx - dw, yb + 4); c.line_to(xx, yb - hh * 0.5); c.line_to(xx + dw, yb + 4); c.fill()
    c.restore()
    if k > 0.4: coulure(c, -20, hh * 0.6, 30 + 40 * k, 4, t, 1)
    c.restore()

def porte(c, cx, cy, w, h, t, ouverture=0.0, chaleur=0.0, coup=0.0, derriere=None):
    x0, y0 = cx - w / 2, cy - h / 2
    c.save()
    c.rectangle(x0 - 40, y0 - 40, w + 80, h + 40); c.set_source_rgb(0.08, 0.05, 0.04); c.fill()  # chambranle
    if ouverture > 0:  # ce qu'il y a dehors
        c.save(); c.rectangle(x0, y0, w, h); c.clip()
        if derriere: derriere(c)
        c.restore()
    c.save(); c.translate(x0, y0); c.translate(coup * 8 * math.sin(t * 90), 0)
    c.scale(1 - 0.85 * ouverture, 1)
    c.rectangle(0, 0, w, h)
    g = cairo.LinearGradient(0, 0, w, 0)
    g.add_color_stop_rgb(0, 0.22, 0.12, 0.07); g.add_color_stop_rgb(0.5, 0.3, 0.17, 0.09); g.add_color_stop_rgb(1, 0.16, 0.08, 0.05)
    c.set_source(g); c.fill()
    rnd = random.Random(3)
    for k in range(1, 5):  # planches + fibres
        c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(4); c.move_to(k * w / 5, 0); c.line_to(k * w / 5, h); c.stroke()
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(1.5)
    for k in range(40):
        xx = rnd.uniform(0, w); c.move_to(xx, rnd.uniform(0, h)); c.rel_curve_to(4, 60, -4, 120, 2, rnd.uniform(150, 300)); c.stroke()
    for yy in (h * 0.15, h * 0.82):  # pentures en fer
        c.rectangle(0, yy, w * 0.75, 34); c.set_source_rgb(0.12, 0.12, 0.13); fill_outline(c, 3)
        for k in range(4):
            c.arc(30 + k * w * 0.2, yy + 17, 6, 0, 2 * math.pi); c.set_source_rgb(0.35, 0.33, 0.3); c.fill()
    c.arc(w * 0.85, h * 0.52, 26, 0, 2 * math.pi); c.set_source_rgb(0.15, 0.14, 0.13); c.set_line_width(9); c.stroke()
    if chaleur > 0:  # le bois chauffe : lueur orange qui monte des fentes
        g = cairo.LinearGradient(0, h, 0, 0)
        g.add_color_stop_rgba(0, 1, 0.4, 0.05, 0.75 * chaleur); g.add_color_stop_rgba(1, 1, 0.3, 0.05, 0.15 * chaleur)
        c.set_source(g); c.rectangle(0, 0, w, h); c.fill()
        for k in range(1, 5):
            p = 0.6 + 0.4 * math.sin(t * 9 + k)
            c.set_source_rgba(1, 0.75, 0.3, chaleur * p); c.set_line_width(3 + 3 * chaleur)
            c.move_to(k * w / 5, h); c.line_to(k * w / 5, h - h * chaleur * (0.5 + 0.1 * k)); c.stroke()
    c.rectangle(0, 0, w, h); c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke()
    c.restore()
    if chaleur > 0:  # lumière qui filtre sous et autour de la porte
        p = 0.8 + 0.2 * math.sin(t * 11)
        c.set_source_rgba(1, 0.55, 0.1, chaleur * p); c.set_line_width(10)
        c.rectangle(x0 - 4, y0 - 4, w + 8, h + 4); c.stroke()
        g = cairo.LinearGradient(0, cy + h / 2, 0, cy + h / 2 + 260)
        g.add_color_stop_rgba(0, 1, 0.5, 0.1, 0.7 * chaleur * p); g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        c.set_source(g); c.move_to(x0, cy + h / 2); c.line_to(x0 + w, cy + h / 2); c.line_to(x0 + w + 160, cy + h / 2 + 260)
        c.line_to(x0 - 160, cy + h / 2 + 260); c.close_path(); c.fill()
    c.restore()

def spirale(c, cx, cy, r, t, lueur=0.0, a=1.0):
    """Sceau en spirale sur le ventre, entouré de glyphes."""
    if lueur: glow(c, cx, cy, r * 2.4, (1, 0.55, 0.1), 0.8 * lueur)
    c.save(); c.translate(cx, cy)
    col = (0.05 + 0.95 * lueur, 0.03 + 0.6 * lueur, 0.02 + 0.1 * lueur)
    c.set_source_rgba(*col, a); c.set_line_width(r * 0.07); c.set_line_cap(cairo.LINE_CAP_ROUND)
    th = 0.0; c.move_to(0, 0)
    while th < 4.2 * math.pi:
        rr = r * 0.85 * th / (4.2 * math.pi); c.line_to(rr * math.cos(th + t * 0.5 * lueur), rr * math.sin(th + t * 0.5 * lueur)); th += 0.12
    c.stroke()
    c.arc(0, 0, r, 0, 2 * math.pi); c.stroke()
    c.set_line_width(r * 0.05)
    for k in range(8):
        a0 = k * math.pi / 4
        c.move_to(r * 1.12 * math.cos(a0), r * 1.12 * math.sin(a0)); c.line_to(r * 1.42 * math.cos(a0), r * 1.42 * math.sin(a0)); c.stroke()
        c.arc(r * 1.55 * math.cos(a0 + 0.2), r * 1.55 * math.sin(a0 + 0.2), r * 0.05, 0, 2 * math.pi); c.fill()
    c.restore()

def flammes(c, ox, oy, t, k, n=9, L=1500):
    """Queues de feu géantes qui balaient l'écran depuis (ox, oy)."""
    if k <= 0: return
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = math.pi + (i + 0.5) * math.pi / n + 0.12 * math.sin(t * 1.6 + i * 0.9)
        l = L * k * (0.8 + 0.2 * math.sin(i * 2.1))
        x1, y1 = ox + l * 0.5 * math.cos(a - 0.35), oy + l * 0.5 * math.sin(a - 0.35)
        x2, y2 = ox + l * math.cos(a), oy + l * math.sin(a)
        for lw, col, al in ((170, (0.6, 0.05, 0.0), 0.35), (110, (1, 0.35, 0.05), 0.65), (60, (1, 0.7, 0.2), 0.85), (22, (1, 0.95, 0.75), 0.9)):
            c.move_to(ox, oy)
            c.curve_to(x1, y1, x2 - 120 * math.cos(a + 1.2 + 0.4 * math.sin(t * 3 + i)), y2 - 120 * math.sin(a + 1.2), x2, y2)
            c.set_source_rgba(*col, al); c.set_line_width(lw * (0.6 + 0.4 * k)); c.stroke()
    c.restore()

def creature_fumee(c, x, y, s, t, a=1.0, cri=0.0):
    """Le Roi Maudit sans corps : fumée noire, quatre yeux rouges, bouche."""
    if a <= 0: return
    rnd = random.Random(5)
    c.save(); c.translate(x, y); c.scale(s, s)
    lueur(c, 0, 0, 330, (0.9, 0.1, 0.05), 0.55 * a)
    for k in range(26):
        ang = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, 120); r = rnd.uniform(60, 140)
        xx = d * math.cos(ang) + 20 * math.sin(t * 2 + k); yy = d * math.sin(ang) * 1.3 + 25 * math.cos(t * 1.7 + k)
        g = cairo.RadialGradient(xx, yy, 0, xx, yy, r)
        g.add_color_stop_rgba(0, 0.02, 0.0, 0.02, 0.55 * a); g.add_color_stop_rgba(1, 0.02, 0.0, 0.02, 0)
        c.set_source(g); c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()
    for (ex, ey, r) in ((-42, -40, 15), (42, -40, 15), (-58, -5, 10), (58, -5, 10)):
        lueur(c, ex, ey, r * 4, (1, 0.05, 0.05), 0.7 * a)
        c.set_source_rgba(1, 0.3, 0.2, a); ell(c, ex, ey, r, r * 0.45); c.fill()
    hh = 18 + 40 * cri
    c.move_to(-50, 50); c.curve_to(-20, 50 + hh, 20, 50 + hh, 50, 50); c.curve_to(20, 40, -20, 40, -50, 50)
    c.set_source_rgba(0.45, 0.0, 0.02, a); c.fill()
    c.restore()

def corbeau(c, x, y, s, t, tete=0.0, yeux=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.01, 0.01, 0.02)
    ell(c, 0, 0, 30, 20); c.fill()
    c.move_to(-25, 5); c.line_to(-60, 25); c.line_to(-55, 8); c.close_path(); c.fill()
    hx = 26 - 14 * tete
    c.arc(hx, -18, 15, 0, 2 * math.pi); c.fill()
    c.move_to(hx + (12 if tete < 0.5 else -3), -20); c.line_to(hx + (34 if tete < 0.5 else 0), -14 + (0 if tete < 0.5 else 10))
    c.line_to(hx + (12 if tete < 0.5 else 5), -12); c.close_path(); c.fill()
    for dx in ((4,) if tete < 0.5 else (-5, 5)):
        if yeux: lueur(c, hx + dx, -21, 16, (1, 0.05, 0.05), 0.8 * yeux)
        c.set_source_rgba(1, 0.15 * (1 - yeux) + 0.1, 0.1, 0.3 + 0.7 * yeux); c.arc(hx + dx, -21, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.01, 0.01, 0.02); c.set_line_width(3)
    c.move_to(-5, 18); c.line_to(-5, 30); c.move_to(8, 18); c.line_to(8, 30); c.stroke()
    c.restore()


# --------------------------------------------------------------------------- scènes
def sc_maison(c, e):
    st, k = e["st"], e["k"]
    cam(c, 1.0 + 0.012 * st, 540, 1100, dx=-6 * st)
    degrade(c, (0.02, 0.02, 0.07), (0.12, 0.08, 0.22), 0, 1300)
    rnd = random.Random(2)
    for _ in range(90):
        x, y = rnd.uniform(-60, W + 60), rnd.uniform(0, 1100); p = max(0, math.sin(e["t"] * rnd.uniform(1, 3) + rnd.uniform(0, 6)))
        c.set_source_rgba(1, 1, 1, 0.2 + 0.6 * p ** 3); c.arc(x, y, rnd.uniform(1, 2.6), 0, 2 * math.pi); c.fill()
    lueur(c, 790, 380, 520, (0.55, 0.65, 1), 0.35)
    c.set_source_rgb(0.9, 0.92, 1); c.arc(790, 380, 125, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.5, 0.55, 0.7, 0.25)
    for dx, dy, r in ((-40, -20, 28), (30, 40, 20), (20, -50, 14)): c.arc(790 + dx, 380 + dy, r, 0, 2 * math.pi); c.fill()
    for i, y_, col in ((0, 1120, (0.05, 0.05, 0.13)), (1, 1220, (0.025, 0.025, 0.07))):  # sapins
        rnd = random.Random(10 + i); x = -80 - st * (6 + 10 * i)
        c.set_source_rgb(*col); c.move_to(-200, 1500)
        while x < W + 200:
            hh = rnd.uniform(160, 340) * (1 + 0.3 * i); c.line_to(x, y_); c.line_to(x + 40, y_ - hh); c.line_to(x + 80, y_); x += rnd.uniform(50, 90)
        c.line_to(W + 200, 1500); c.close_path(); c.fill()
    c.set_source_rgb(0.03, 0.025, 0.05)  # maison
    c.rectangle(300, 1080, 480, 360); c.fill()
    c.move_to(260, 1090); c.line_to(540, 880); c.line_to(820, 1090); c.close_path(); c.fill()
    c.rectangle(680, 900, 50, 130); c.fill()
    fl = 0.85 + 0.15 * math.sin(e["t"] * 13) * math.sin(e["t"] * 7)
    for wx, wy, on in ((360, 1170, 1), (620, 1170, 0)):
        if on: lueur(c, wx + 45, wy + 55, 260, (1, 0.6, 0.25), 0.45 * fl)
        c.set_source_rgb(*((1, 0.72, 0.35) if on else (0.06, 0.05, 0.1))); c.rectangle(wx, wy, 90, 110); c.fill()
        c.set_source_rgb(0.03, 0.025, 0.05); c.rectangle(wx + 42, wy, 6, 110); c.rectangle(wx, wy + 52, 90, 6); c.fill()
    degrade_sol = cairo.LinearGradient(0, 1400, 0, H)
    degrade_sol.add_color_stop_rgb(0, 0.04, 0.035, 0.07); degrade_sol.add_color_stop_rgb(1, 0.0, 0.0, 0.01)
    c.set_source(degrade_sol); c.rectangle(-100, 1420, W + 200, H); c.fill()
    AMB.brouillard(c, 1200, 450, (0.5, 0.6, 1), e["t"], a=0.5, vit=18, seed=21)
    # arbre mort au premier plan + corbeaux
    c.save(); c.translate(-st * 14, 0)
    c.set_source_rgb(0.0, 0.0, 0.01); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(70); c.move_to(110, H); c.curve_to(140, 1300, 70, 900, 150, 520); c.stroke()
    c.set_line_width(26); c.move_to(140, 640); c.curve_to(300, 610, 420, 640, 560, 600); c.stroke()
    c.set_line_width(14); c.move_to(420, 630); c.line_to(500, 520); c.move_to(150, 560); c.line_to(60, 420); c.stroke()
    tete = SEL.ease((e["bt"] - 0.3) / 0.4) if k == 2 else 0.0
    for i, cx_ in enumerate((240, 330, 430, 520)):
        corbeau(c, cx_, 590 - 4 * (i % 2), 1.25, e["t"], tete, tete)
    c.restore()
    AMB.cendres(c, e["t"])
    if k == 0:  # l'heure
        a = min(1, e["bt"] / 0.3) * (1 if e["u"] < 0.85 else (1 - e["u"]) / 0.15)
        g = math.sin(e["t"] * 23) > 0.93
        for dx, col in (((-6, (1, 0, 0.3)), (6, (0, 0.8, 1))) if g else ()):
            texte_simple(c, "3:17", W / 2 + dx, 640, 300, font=METAL, fill=col, alpha=0.5 * a)
        texte_simple(c, "3:17", W / 2, 640, 300, font=METAL, fill=(1, 0.2, 0.2), sw=14, glow=(1, 0, 0), alpha=a,
                     scale=1 + 0.04 * (1 - SEL.ease(e["bt"] / 0.3)))

def grenier_fond(c, t, lum=1.0):
    degrade(c, (0.16 * lum, 0.09 * lum, 0.06 * lum), (0.05, 0.03, 0.02))
    for k in range(10):
        x = k * 120 - 40
        g = cairo.LinearGradient(x, 0, x + 120, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(0.5, 1, 0.8, 0.6, 0.04); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
        c.set_source(g); c.rectangle(x, 0, 120, H); c.fill()
    c.set_source_rgb(0.04, 0.025, 0.015)
    c.set_line_width(90); c.move_to(-50, 520); c.line_to(560, 140); c.line_to(1150, 520); c.stroke()
    c.set_line_width(60); c.move_to(-50, 300); c.line_to(W + 50, 300); c.stroke()
    lueur(c, 860, 360, 140, (0.6, 0.7, 1), 0.5)
    c.set_source_rgb(0.65, 0.75, 1); c.arc(860, 360, 70, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.04, 0.025, 0.015); c.set_line_width(10)
    c.move_to(790, 360); c.line_to(930, 360); c.move_to(860, 290); c.line_to(860, 430); c.stroke()
    g = cairo.LinearGradient(860, 360, 400, 1500)
    g.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.22); g.add_color_stop_rgba(1, 0.7, 0.8, 1, 0)
    c.set_source(g); c.move_to(800, 330); c.line_to(920, 390); c.line_to(700, 1600); c.line_to(250, 1500); c.close_path(); c.fill()
    rnd = random.Random(4)
    for _ in range(40):  # poussière dans le rayon
        u = rnd.random(); x = 860 + (450 - 860) * u + rnd.uniform(-120, 120); y = 360 + 1150 * u + 30 * math.sin(t * 0.8 + u * 9)
        c.set_source_rgba(1, 1, 1, 0.25 * max(0, math.sin(t * 1.5 + u * 20))); c.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi); c.fill()
    g = cairo.LinearGradient(0, 1450, 0, H)
    g.add_color_stop_rgb(0, 0.12, 0.07, 0.04); g.add_color_stop_rgb(1, 0.02, 0.01, 0.01)
    c.set_source(g); c.rectangle(0, 1450, W, H); c.fill()
    c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3)
    for k in range(-6, 8):
        c.move_to(540 + k * 40, 1450); c.line_to(540 + k * 220, H); c.stroke()

def sc_grenier(c, e):
    cam(c, 1.0 + 0.02 * e["st"], 540, 1000)
    grenier_fond(c, e["t"])
    c.save(); c.scale(3, 3); C_bougie(c, 70, 520, 40, e["t"]); c.restore()
    lueur(c, 210, 1440, 420, (1, 0.6, 0.25), 0.3)
    yb = 1500 + 30 * (1 - SEL.ease(e["bt"] / 1.2))
    fille_pied(c, 560, yb, 1.45, e["t"], lueur_boite=0.4 + 0.3 * math.sin(e["t"] * 3), rim=(1, 0.65, 0.35))
    AMB.brouillard(c, 1350, 500, (0.8, 0.6, 0.5), e["t"], a=0.3, seed=22)

def C_bougie(c, x, y, h, t):
    from cartes import bougie
    bougie(c, x, y, h, t)

def sc_boite(c, e):
    st, k = e["st"], e["k"]
    cam(c, 1.05 + 0.03 * st, 540, 900)
    grenier_fond(c, e["t"], 0.6)
    c.set_source_rgba(0, 0, 0, 0.55); c.paint()
    lu = 0.6 + 0.4 * math.sin(e["t"] * 4) + (0.5 * k)
    tic = (math.sin(e["t"] * 17) * max(0, math.sin(e["t"] * 2.3)) ** 6) if k == 1 else 0.0
    ouv = SEL.ease(st / 0.6)
    boite(c, 540, 1350, 600, 380, ouv, e["t"], lueur=min(1, lu))
    lev = SEL.ease((st - 0.3) / 0.8)  # le doigt s'élève hors de la boîte
    doigt(c, 560, 1200 - 330 * lev + 12 * math.sin(e["t"] * 1.3), 1.35 * (0.6 + 0.4 * lev), 1.25 + 0.05 * math.sin(e["t"]),
          e["t"], lueur=lu * lev, tic=tic)
    if k == 1:  # volutes rouges qui montent du doigt
        rnd = random.Random(9)
        for i in range(14):
            p = (e["t"] * 0.35 + rnd.random()) % 1
            x = 540 + rnd.uniform(-180, 180) + 60 * math.sin(e["t"] * 2 + i); y = 830 - 600 * p
            lueur(c, x, y, 60 + 60 * p, (0.9, 0.05, 0.08), 0.35 * (1 - p))
    AMB.cendres(c, e["t"])

def sc_salon(c, e):
    u, t = e["u"], e["t"]
    seuils = (0.22, 0.48, 0.74)
    allumees = sum(1 for s in seuils if u < s)
    degrade(c, (0.05, 0.03, 0.06), (0.02, 0.01, 0.02))
    lum = allumees / 3
    for k in range(12):  # papier peint
        c.set_source_rgba(0.12, 0.05, 0.08, 0.25 + 0.5 * lum); c.rectangle(k * 92, 0, 40, 1450); c.fill()
    c.set_source_rgb(0.05, 0.03, 0.03); c.rectangle(0, 1450, W, H); c.fill()
    for i, x in enumerate((240, 540, 840)):
        on = u < seuils[i]
        cli = on and seuils[i] - u < 0.06 and math.sin(t * 60) > 0
        y = 420 + (40 if i == 1 else 0)
        c.set_source_rgb(0.02, 0.02, 0.02); c.set_line_width(4); c.move_to(x, 0); c.line_to(x, y - 40); c.stroke()
        c.move_to(x - 70, y); c.line_to(x - 30, y - 60); c.line_to(x + 30, y - 60); c.line_to(x + 70, y); c.close_path()
        c.set_source_rgb(0.08, 0.06, 0.05); c.fill()
        if on and not cli:
            lueur(c, x, y + 40, 520, (1, 0.75, 0.4), 0.38)
            g = cairo.LinearGradient(0, y, 0, 1500)
            g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.18); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
            c.set_source(g); c.move_to(x - 70, y); c.line_to(x + 70, y); c.line_to(x + 260, 1500); c.line_to(x - 260, 1500); c.close_path(); c.fill()
            c.set_source_rgb(1, 0.92, 0.7); c.arc(x, y + 8, 20, 0, math.pi); c.fill()
        elif not on and u - seuils[i] < 0.08:  # étincelle quand l'ampoule claque
            q = (u - seuils[i]) / 0.08
            for k in range(10):
                a = k * 0.63; r = 20 + 120 * q
                c.set_source_rgba(1, 0.9, 0.6, 1 - q); c.arc(x + r * math.cos(a), y + 10 + r * math.sin(a) + 80 * q * q, 3, 0, 2 * math.pi); c.fill()
    rouge = 1 - lum
    lueur(c, 540, 1180, 700, (0.9, 0.05, 0.08), 0.15 + 0.35 * rouge)
    fille_pied(c, 540, 1560, 1.55, t, lueur_boite=0.3 + 0.7 * rouge, rim=(1, 0.3, 0.3) if rouge > 0.5 else (1, 0.8, 0.5))
    c.set_source_rgba(0, 0, 0, 0.45 * rouge); c.paint()
    AMB.cendres(c, t)

def fond_visage(c, t, rouge):
    degrade(c, (0.06 + 0.2 * rouge, 0.03, 0.06), (0.01, 0.0, 0.02))
    lueur(c, 540, 1300, 900, (0.9, 0.05, 0.1), 0.25 + 0.4 * rouge)
    AMB.brouillard(c, 1150, 600, (0.8, 0.2, 0.3), t, a=0.35, seed=23)

def sc_visage(c, e, sourire=0.0, yeux=0.0):
    op = e["op"]; st, bt = e["st"], e["bt"]
    cam(c, 1.0 + 0.025 * st + (0.05 if e["k"] == 1 else 0), 540, 800)
    marques = SEL.ease(bt / (e["d"] * 0.85)) if op.get("marques") and e["sc"] == "visage" else 1.0
    so = SEL.ease(bt / 1.0) * op.get("sourire", 0) if e["k"] == 0 else op.get("sourire", 0)
    ye = SEL.back_out((bt - 0.4) / 0.6) * op.get("yeux", 0)
    rouge = 0.4 + 0.6 * marques if e["sc"] != "visage" else 0.3 * marques
    fond_visage(c, e["t"], rouge)
    perso(c, fille_buste(marques, so, ye, 0, rouge=1.0 if e["sc"] != "visage" else marques * 0.7), (0.9, 0.3, 0.35),
          e["t"], 540, 900, 3.3, halo=(0.9, 0.1, 0.15), ha=0.5 + 0.4 * rouge, rim=(1, 0.3, 0.3))
    AMB.cendres(c, e["t"])

def sc_revelation(c, e, draw, tint, col, nom, style):
    bt = e["bt"]
    choc = bt
    secousse(c, max(0, 1 - bt / 0.4) ** 2)
    fond_plein(c, col, e["t"], 880, choc)
    z = 1.25 - 0.25 * SEL.back_out(bt / 0.45, 1.6) + 0.02 * bt
    c.save(); cam(c, z, 540, 900)
    perso(c, draw, tint, e["t"], 540, 920, 3.0, halo=col, ha=0.9, rim=tuple(min(1, v + 0.3) for v in col))
    c.restore()
    AMB.flare(c, 540, 600, math.exp(-bt * 3), tuple(min(1, v + 0.3) for v in col))
    SEL.debris(c, 540, 900, bt, col, n=60, seed=3, force=1.4)
    kt = SEL.back_out((bt - 0.15) / 0.4)
    if kt > 0:
        titre_fx(c, nom, W / 2, 1520, 132, style, e["t"], maxw=1000, scale=kt, seed=5)
    if bt < 0.12:
        c.set_source_rgba(1, 1, 1, 0.8 * (1 - bt / 0.12)); c.paint()
    AMB.cendres(c, e["t"])

def sc_mains(c, e):
    k, bt, t = e["k"], e["bt"], e["t"]
    fond_visage(c, t, 0.8)
    if k == 0:  # ta main essaie d'attraper la boîte
        cam(c, 1.0 + 0.02 * e["st"], 540, 900)
        boite(c, 540, 820, 520, 360, 0, t, lueur=0.8)
        for s in (-1, 1):  # ses petites mains sur la boîte
            main(c, 540 + s * 290, 900, 0.55, s * 0.5, t, ombre=0.25)
        p = SEL.ease(bt / (e["d"] * 0.8))
        main(c, 760 - 120 * p, 1900 - 620 * p, 1.05, -0.45, t, peau=(0.85, 0.7, 0.6))
    else:  # sa paume : une bouche s'ouvre, puis mord
        lunge = SEL.ease((bt - 0.55 * e["d"]) / 0.18)
        cam(c, 1.0 + 0.8 * lunge, 540, 1000)
        secousse(c, max(0, 1 - (bt - 0.55 * e["d"]) / 0.4) ** 2 if lunge > 0 else 0)
        main(c, 540, 1080, 2.2, 0.0, t, peau=PEAU, ombre=0.15)
        _marques_paume(c, t)
        bouche_paume(c, 540, 1110, 2.0, SEL.ease((bt - 0.3) / 0.8) * (1 - 0.6 * lunge) + 0.6 * lunge, t)
        if lunge > 0:
            c.save(); c.identity_matrix()
            c.set_source_rgba(0.8, 0.0, 0.03, 0.55 * math.exp(-(bt - 0.55 * e["d"]) * 4)); c.paint()
            rnd = random.Random(12)
            for i in range(9):
                splat(c, rnd.uniform(80, 1000), rnd.uniform(200, 1700), rnd.uniform(25, 60), i, 0.9)
            c.restore()

def _marques_paume(c, t):
    c.set_source_rgba(0.04, 0.0, 0.02, 0.85); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts in (((330, 850), (380, 900), (360, 960)), ((750, 850), (700, 900), (720, 960)), ((470, 1300), (540, 1260), (610, 1300))):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.stroke()

def couloir(c, t, chaud=0.0):
    degrade(c, (0.03, 0.03, 0.06), (0.01, 0.01, 0.02))
    for k in range(9):
        c.set_source_rgba(0.08, 0.08, 0.14, 0.5); c.rectangle(k * 130 - 20, 0, 50, 1500); c.fill()
    g = cairo.LinearGradient(0, 1450, 0, H)
    g.add_color_stop_rgb(0, 0.09, 0.05, 0.03); g.add_color_stop_rgb(1, 0.02, 0.01, 0.01)
    c.set_source(g); c.rectangle(0, 1450, W, H); c.fill()
    c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(3)
    for k in range(-6, 8): c.move_to(540 + k * 70, 1450); c.line_to(540 + k * 260, H); c.stroke()
    if chaud: lueur(c, 540, 1000, 900, (1, 0.4, 0.05), 0.35 * chaud)

def sc_porte(c, e):
    k, bt, t, d = e["k"], e["bt"], e["t"], e["d"]
    coups = (0.3, 0.62, 0.94)
    coup = 0.0
    if k == 0:
        for tc in coups:
            if 0 <= bt - tc < 0.18: coup = 1 - (bt - tc) / 0.18
    chaleur = {0: 0.0, 1: 0.35 * SEL.ease(bt / d), 2: 0.35 + 0.65 * SEL.ease(bt / d), 3: 1.0}[k]
    ouv = SEL.ease(bt / 0.9) if k == 3 else 0.0
    z = 1.0 + 0.02 * e["st"] + 0.08 * coup
    cam(c, z, 540, 1000); secousse(c, coup * 0.5)
    couloir(c, t, chaleur)

    def dehors(cc):
        degrade(cc, (1, 0.7, 0.3), (1, 0.35, 0.05), 500, 1500)
        lueur(cc, 540, 1000, 600, (1, 0.95, 0.7), 0.9)
        perso(cc, A.ninja_renard, (1, 0.45, 0.15), t, 540, 1120, 2.2, silhouette=0.92, rim=(1, 0.8, 0.4), fondu=0.15)
    porte(c, 540, 1000, 560, 1000, t, ouv, chaleur, coup, dehors)
    if k == 0:  # poussière qui tombe à chaque coup
        for tc in coups:
            q = bt - tc
            if 0 <= q < 1.0:
                rnd = random.Random(int(tc * 10))
                for i in range(20):
                    x = rnd.uniform(260, 820); y = 500 + 600 * q * q * rnd.uniform(0.6, 1.4)
                    c.set_source_rgba(0.8, 0.75, 0.7, 0.6 * (1 - q)); c.arc(x, y, rnd.uniform(1.5, 4), 0, 2 * math.pi); c.fill()
    if chaleur > 0.3:  # fumée qui passe sous la porte
        AMB.brouillard(c, 1350, 400, (1, 0.6, 0.3), t, a=0.4 * chaleur, vit=40, seed=24)
    if k == 3:
        AMB.flare(c, 540, 1000, 0.6 * ouv * (0.8 + 0.2 * math.sin(t * 9)), (1, 0.6, 0.2))
    AMB.cendres(c, t)

def sc_face(c, e):
    bt, t = e["bt"], e["t"]
    rire = abs(math.sin(t * 14)) * (0.5 + 0.5 * math.sin(t * 3))
    cam(c, 1.0 + 0.02 * e["st"], 540, 1000)
    c.save(); c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 700); c.line_to(0, 1300); c.close_path(); c.clip()
    fond_plein(c, (0.95, 0.15, 0.2), t, 700); c.restore()
    c.save(); c.move_to(0, 1300); c.line_to(W, 700); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.clip()
    fond_plein(c, (1, 0.5, 0.12), t, 1350); c.restore()
    perso(c, A.roi_fleaux, (1, 0.2, 0.2), t, 330, 640 - 14 * rire, 2.0, halo=(0.9, 0.05, 0.1), rim=(1, 0.4, 0.4))
    perso(c, A.ninja_renard, (1, 0.45, 0.15), t, 740, 1330, 2.0, halo=(1, 0.5, 0.1), rim=(1, 0.8, 0.4))
    AMB.eclair(c, 0, 1300, W, 700, t, (1, 0.8, 0.9), 0.9, seed=2, branches=True)
    if rire > 0.6:  # « HA » qui s'échappent
        rnd = random.Random(int(t * 7))
        texte_simple(c, "HA", 560 + rnd.uniform(-60, 120), 380 + rnd.uniform(-60, 60), 90, font=METAL, fill=(1, 0.2, 0.2), sw=8, alpha=0.8)
    AMB.cendres(c, t)

def ventre(c, t, teinte=(0.93, 0.76, 0.62)):
    degrade(c, (0.1, 0.05, 0.03), (0.02, 0.01, 0.01))
    c.move_to(80, H); c.curve_to(60, 1100, 140, 500, 220, 200); c.line_to(860, 200); c.curve_to(940, 500, 1020, 1100, 1000, H); c.close_path()
    g = cairo.RadialGradient(540, 900, 50, 540, 950, 800)
    g.add_color_stop_rgb(0, *teinte); g.add_color_stop_rgb(1, *[v * 0.35 for v in teinte])
    c.set_source(g); c.fill()
    c.set_source_rgba(0.95, 0.92, 0.85, 0.9); c.set_line_width(30)  # bandages
    for y in (300, 360, 1500, 1570):
        c.move_to(150, y); c.curve_to(400, y + 25, 680, y + 25, 930, y); c.stroke()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(2)
    for y in (300, 360, 1500, 1570):
        c.move_to(150, y + 14); c.curve_to(400, y + 39, 680, y + 39, 930, y + 14); c.stroke()

def sc_sceau(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    td = 0.45 * d; q = bt - td
    secousse(c, max(0, 1 - q / 0.5) ** 2 if q > 0 else 0)
    cam(c, 1.0 + 0.04 * bt + (0.08 * SEL.ease(q / 0.3) if q > 0 else 0), 540, 920)
    ventre(c, t)
    lu = SEL.ease(q / 0.25) if q > 0 else 0.15 * max(0, math.sin(t * 6))
    spirale(c, 540, 920, 210, t, lueur=lu)
    if q < 0:  # la main tire le sceau de papier
        p = SEL.ease(bt / td)
        ofuda(c, 540, 920 - 40 * p, 230, 520, 0.05 + 0.1 * p, t)
        main(c, 540, 560 - 80 * p, 0.9, math.pi, t, peau=(0.93, 0.76, 0.62))
    else:  # papier déchiré qui s'envole
        for s in (-1, 1):
            c.save(); c.rectangle(540 + (0 if s > 0 else -400), 0, 400, H); c.clip()
            ofuda(c, 540 + s * 900 * q, 880 - 700 * q * q - 200 * q, 230, 520, 0.05 + s * 3 * q, t, a=max(0, 1 - q))
            c.restore()
        for k in range(16):  # rayons de chakra
            a = k * math.pi / 8 + t * 0.6
            g = cairo.LinearGradient(540, 920, 540 + 1200 * math.cos(a), 920 + 1200 * math.sin(a))
            g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.7 * lu); g.add_color_stop_rgba(1, 1, 0.4, 0.05, 0)
            c.set_source(g); c.move_to(540, 920)
            c.line_to(540 + 1400 * math.cos(a - 0.06), 920 + 1400 * math.sin(a - 0.06))
            c.line_to(540 + 1400 * math.cos(a + 0.06), 920 + 1400 * math.sin(a + 0.06)); c.close_path(); c.fill()
        if q < 0.12:
            c.set_source_rgba(1, 0.9, 0.7, 0.9 * (1 - q / 0.12)); c.paint()
        SEL.debris(c, 540, 920, q, (1, 0.6, 0.2), n=60, seed=8, force=1.5)

def sc_renard(c, e):
    bt, t = e["bt"], e["t"]
    secousse(c, max(0, 1 - bt / 0.5) ** 2)
    fond_plein(c, (1, 0.45, 0.08), t, 1100, bt)
    flammes(c, 540, 1500, t, SEL.ease(bt / 0.7), L=1700)
    z = 1.2 - 0.2 * SEL.back_out(bt / 0.5, 1.5) + 0.02 * bt
    c.save(); cam(c, z, 540, 1000)
    perso(c, A.renard_neuf_queues, (1, 0.55, 0.15), t, 540, 1000, 3.0, halo=(1, 0.5, 0.05), ha=1.0, rim=(1, 0.9, 0.5))
    c.restore()
    AMB.flare(c, 540, 860, 0.4 + 0.6 * math.exp(-bt * 2), (1, 0.6, 0.2))
    SEL.debris(c, 540, 1000, bt % 1.2, (1, 0.6, 0.2), n=50, seed=int(bt / 1.2), force=1.2)
    if bt < 0.12:
        c.set_source_rgba(1, 0.95, 0.8, 0.85 * (1 - bt / 0.12)); c.paint()
    AMB.cendres(c, t + 5, 0.3)

def sc_fumee(c, e):
    k, bt, t, d = e["k"], e["bt"], e["t"], e["d"]
    degrade(c, (0.35, 0.1, 0.02), (0.05, 0.01, 0.0))
    flammes(c, 1250, 1700, t, 0.75, L=1500)
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    if k == 0:
        p = SEL.ease(bt / d)
        cam(c, 1.0 + 0.04 * bt, 540, 1100)
        lueur(c, 470, 1200, 600, (1, 0.45, 0.1), 0.45)
        fille_pied(c, 470, 1650, 1.6, t, boite_k=0, penche=-0.25 * SEL.ease((bt - d * 0.75) / 0.4), rim=(1, 0.5, 0.2))
        creature_fumee(c, 470, 820 - 200 * p, 0.6 + 0.9 * p, t, a=p)
        rnd = random.Random(3)
        for i in range(12):  # filaments qui sortent du corps
            q = (t * 0.6 + rnd.random()) % 1
            lueur(c, 470 + rnd.uniform(-60, 60), 1000 - 200 * q, 70, (0.02, 0, 0.02), 0.5 * p * (1 - q))
    else:
        p = SEL.ease(bt / (d * 0.85))
        cam(c, 1.0 + 0.05 * bt, 540, 1000)
        perso(c, A.renard_neuf_queues, (1, 0.55, 0.15), t, 820, 1050, 2.6, halo=(1, 0.5, 0.05), rim=(1, 0.9, 0.5))
        x = 250 + (800 - 250) * p; y = 700 + 380 * p - 200 * math.sin(math.pi * p)
        for j in range(6):  # traînée
            creature_fumee(c, x - (j + 1) * 50 * (1 - p * 0.5), y - (j + 1) * 15, 0.9 - j * 0.12, t, a=0.35 * (1 - j / 6) * (1 - p))
        creature_fumee(c, x, y, 1.1 - 0.7 * p, t, a=1 - 0.6 * p ** 4, cri=0.5)
    AMB.cendres(c, t, 0.2)

def sc_yeux(c, e):
    bt, t = e["bt"], e["t"]
    cam(c, 1.0 + 0.12 * SEL.ease(bt / e["d"]), 540, 930)
    g = cairo.RadialGradient(540, 960, 100, 540, 960, 1100)
    g.add_color_stop_rgb(0, 0.85, 0.35, 0.06); g.add_color_stop_rgb(1, 0.2, 0.04, 0.0)
    c.set_source(g); c.paint()
    rnd = random.Random(1); c.set_line_width(4)
    for i in range(260):  # fourrure
        x, y = rnd.uniform(-50, W + 50), rnd.uniform(-50, H + 50); a = rnd.uniform(1.2, 1.9)
        c.set_source_rgba(0.35, 0.08, 0.0, 0.5); c.move_to(x, y); c.line_to(x + 40 * math.cos(a), y + 40 * math.sin(a)); c.stroke()
    plisse = 0.6 + 0.4 * (1 - SEL.ease((bt - 1.0) / 0.6))
    for s in (-1, 1):
        x, y = 540 + s * 260, 930
        c.save(); c.translate(x, y); c.rotate(s * 0.35); c.scale(1, plisse)
        lueur(c, 0, 0, 330, (1, 0.7, 0.1), 0.6)
        ell(c, 0, 0, 220, 110); c.set_source_rgb(1, 0.88, 0.25); c.fill_preserve()
        c.set_source_rgb(*OUT); c.set_line_width(14); c.stroke()
        c.set_source_rgb(0.02, 0, 0); ell(c, 0, 0, 22, 100); c.fill()
        c.save(); ell(c, 0, 0, 220, 110); c.clip()
        for j in range(5):  # reflet des flammes dans l'œil
            c.move_to(-220, 40 + j * 14)
            for xx in range(-220, 221, 20): c.line_to(xx, 40 + j * 14 + 10 * math.sin(xx * 0.05 + t * 9 + j))
            c.set_source_rgba(1, 0.45, 0.05, 0.35); c.set_line_width(6); c.stroke()
        g = cairo.RadialGradient(-30, -20, 10, 0, 0, 230)
        g.add_color_stop_rgba(0, 1, 1, 0.8, 0.0); g.add_color_stop_rgba(1, 0.4, 0.1, 0.0, 0.6)
        c.set_source(g); c.paint()
        c.restore()
        c.set_source_rgb(0.02, 0, 0); ell(c, 0, 0, 22, 100); c.fill()
        lueur(c, 0, 0, 60, (1, 0.1, 0.05), 0.4 + 0.3 * math.sin(t * 8))   # le Roi Maudit, prisonnier dans la pupille
        creature_fumee(c, 2 * math.sin(t * 13), 10 * math.sin(t * 3), 0.17, t, a=0.9, cri=1.0)
        c.set_source_rgba(1, 1, 1, 0.8); ell(c, -70, -40, 26, 16); c.fill()
        c.restore()
        c.set_source_rgb(0.15, 0.02, 0.0); c.set_line_width(24)
        c.move_to(540 + s * 60, 770); c.line_to(540 + s * 480, 690 + 120 * (1 - plisse)); c.stroke()
    AMB.cendres(c, t, 0.2)

def sc_machoires(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    tc = 0.45 * d; q = bt - tc
    k = SEL.ease(bt / tc) if q < 0 else 1.0
    secousse(c, max(0, 1 - q / 0.6) ** 2 if q > 0 else 0.15 * k)
    degrade(c, (0.5, 0.15, 0.02), (0.15, 0.03, 0.0))
    if q < 0.2:
        creature_fumee(c, 540, 960, 2.2, t, a=1.0, cri=1.0)
    for s in (-1, 1):  # mâchoires
        c.save()
        yb = 960 + s * (1100 - 1000 * k)
        c.rectangle(-50, yb if s > 0 else yb - 1300, W + 100, 1300)
        c.set_source_rgb(0.45, 0.04, 0.06); c.fill()
        c.set_source_rgb(0.97, 0.94, 0.85)
        for i in range(8):
            x = i * 150 - 20 + (75 if s > 0 else 0); L = 260 if i % 2 else 200
            c.move_to(x, yb); c.line_to(x + 75, yb - s * L); c.line_to(x + 150, yb); c.close_path(); c.fill_preserve()
            c.set_source_rgb(*OUT); c.set_line_width(5); c.stroke(); c.set_source_rgb(0.97, 0.94, 0.85)
        c.restore()
    if q > 0:
        c.set_source_rgba(1, 0.9, 0.6, max(0, 0.9 - q * 3)); c.paint()
        flammes(c, 540, 960, t, SEL.ease(q / 0.3), n=14, L=1300)
        AMB.flare(c, 540, 960, math.exp(-q * 2.5), (1, 0.6, 0.2))
        SEL.debris(c, 540, 960, q, (1, 0.6, 0.2), n=80, seed=4, force=1.6)

def sc_recolle(c, e):
    bt, t = e["bt"], e["t"]
    trem = 4 + 6 * abs(math.sin(t * 2))
    cam(c, 1.06 + 0.02 * bt, 540, 920, dx=trem * math.sin(t * 41), dy=trem * math.cos(t * 37) * 0.5)
    ventre(c, t, (0.75, 0.68, 0.7))
    c.set_source_rgba(0.2, 0.3, 0.6, 0.35); c.paint()
    spirale(c, 540, 920, 210, t, lueur=0.25 * max(0, 1 - bt))
    p = SEL.ease(bt / 0.9)
    ofuda(c, 540, 920 - 300 * (1 - p), 230, 520, 0.03 * math.sin(t * 30), t)
    for s in (-1, 1):
        main(c, 540 + s * 230, 1000 - 250 * (1 - p), 0.85, s * 0.7, t, peau=(0.75, 0.62, 0.55))

def sc_aube(c, e):
    bt, t = e["bt"], e["t"]
    cam(c, 1.0 + 0.015 * e["st"], 540, 1000)
    degrade(c, (0.12, 0.13, 0.22), (0.03, 0.03, 0.06))
    c.rectangle(560, 340, 380, 520)
    g = cairo.LinearGradient(0, 340, 0, 860)
    g.add_color_stop_rgb(0, 0.55, 0.6, 0.85); g.add_color_stop_rgb(1, 1, 0.7, 0.6)
    c.set_source(g); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.08); c.set_line_width(16)
    c.rectangle(560, 340, 380, 520); c.move_to(750, 340); c.line_to(750, 860); c.move_to(560, 600); c.line_to(940, 600); c.stroke()
    g = cairo.LinearGradient(750, 600, 350, 1650)
    g.add_color_stop_rgba(0, 1, 0.8, 0.7, 0.28); g.add_color_stop_rgba(1, 1, 0.8, 0.7, 0)
    c.set_source(g); c.move_to(560, 340); c.line_to(940, 860); c.line_to(640, 1700); c.line_to(20, 1500); c.close_path(); c.fill()
    c.set_source_rgb(0.05, 0.04, 0.06); c.rectangle(0, 1450, W, H); c.fill()
    # canapé + sœur endormie
    c.set_source_rgb(0.12, 0.08, 0.1); c.rectangle(120, 1250, 760, 260); c.fill(); c.rectangle(100, 1150, 110, 360); c.fill()
    c.set_source_rgb(0.4, 0.42, 0.6)
    c.move_to(230, 1280); c.curve_to(380, 1200, 700, 1210, 860, 1280); c.line_to(860, 1330); c.line_to(230, 1330); c.close_path(); c.fill()
    c.set_source_rgb(0.05, 0.04, 0.08); c.arc(250, 1230, 55, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*PEAU); ell(c, 268, 1240, 32, 36); c.fill()
    # le garçon qui s'en va, dans l'embrasure
    a = 1 - SEL.ease((bt - 0.6) / 1.0)
    c.set_source_rgba(0.6, 0.5, 0.4, 0.5); c.rectangle(60, 520, 220, 640); c.fill()
    if a > 0:
        c.set_source_rgba(0.02, 0.02, 0.03, a)
        c.arc(170, 690, 46, 0, 2 * math.pi); c.fill()
        c.move_to(110, 760); c.line_to(230, 760); c.line_to(250, 1160); c.line_to(90, 1160); c.close_path(); c.fill()
        for i in range(8):
            ang = math.pi + i * math.pi / 7
            c.move_to(170 + 40 * math.cos(ang), 690 + 40 * math.sin(ang)); c.line_to(170 + 80 * math.cos(ang), 690 + 80 * math.sin(ang))
            c.set_line_width(14); c.stroke()
    rnd = random.Random(6)
    for _ in range(50):
        x = rnd.uniform(200, 900); y = rnd.uniform(400, 1600) + 20 * math.sin(t * 0.6 + x)
        c.set_source_rgba(1, 0.9, 0.85, 0.3 * max(0, math.sin(t + x))); c.arc(x, y, rnd.uniform(1.5, 3), 0, 2 * math.pi); c.fill()

def sc_dort(c, e):
    t = e["t"]
    cam(c, 1.0 + 0.02 * e["st"], 540, 900)
    degrade(c, (0.12, 0.13, 0.25), (0.03, 0.03, 0.07))
    lueur(c, 760, 500, 800, (1, 0.75, 0.65), 0.3)
    c.save(); c.translate(540, 920); c.rotate(-0.35); c.translate(-540, -920)
    perso(c, fille_buste(0, 0, 0, dort=1), (0.6, 0.65, 0.9), t, 540, 920, 3.2, halo=(0.7, 0.75, 1), ha=0.4, rim=(1, 0.85, 0.8))
    c.restore()
    c.set_source_rgb(0.35, 0.38, 0.58)  # couverture
    c.move_to(-50, 1250); c.curve_to(300, 1150, 700, 1200, 1150, 1100); c.line_to(1150, H); c.line_to(-50, H); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5)
    for k in range(4):
        c.move_to(-50, 1330 + k * 120); c.curve_to(300, 1240 + k * 120, 700, 1290 + k * 120, 1150, 1190 + k * 120); c.stroke()

def sc_twist(c, e):
    k, bt, t, d = e["k"], e["bt"], e["t"], e["d"]
    st = e["st"]
    cam(c, 1.0 + 0.06 * st, 560, 1000)
    degrade(c, (0.07, 0.06, 0.1), (0.01, 0.01, 0.02))
    lueur(c, 540, 1000, 900, (0.5, 0.05, 0.1), 0.15 + 0.1 * k)
    main(c, 540, 1080, 2.3, 0.15, t, peau=(0.88, 0.74, 0.66), ombre=0.1)
    cx, cy = 700, 1220
    if k == 0:  # traces de morsure
        c.set_source_rgba(0.55, 0.02, 0.05, 0.9)
        for i in range(9):
            a = math.pi * (0.1 + 0.8 * i / 8)
            for r in (70, 52):
                c.arc(cx + r * 1.4 * math.cos(a), cy - 10 + (r * 0.5 if r == 70 else 0) * math.sin(a) * (1 if r == 70 else -1), 6, 0, 2 * math.pi); c.fill()
        coulure(c, cx - 20, cy + 40, 50 + 20 * math.sin(t), 4, t, 1)
    else:
        ferme = SEL.ease(bt / (d * 0.8)) if k == 1 else 1.0
        if k == 1:
            c.set_source_rgba(0.55, 0.02, 0.05, 0.9 * (1 - ferme))
            for i in range(9):
                a = math.pi * (0.1 + 0.8 * i / 8)
                c.arc(cx + 98 * math.cos(a), cy - 10 + 35 * math.sin(a), 6, 0, 2 * math.pi); c.fill()
        ouvre = 0.25 * ferme if k == 1 else 0.25 + 0.35 * abs(math.sin(bt * 5)) * min(1, bt / 0.3)
        c.save(); c.translate(cx, cy); c.scale(1.2, 1); c.translate(-cx, -cy)
        lueur(c, cx, cy, 160, (0.6, 0.0, 0.05), 0.5 * ferme)
        bouche_paume(c, cx, cy, 1.0 * ferme, ouvre, t, a=ferme)
        # lèvres
        if ferme > 0.3:
            c.set_source_rgba(0.55, 0.1, 0.15, ferme); c.set_line_width(10)
            c.move_to(cx - 85, cy); c.curve_to(cx - 40, cy - 30 - 60 * ouvre, cx + 40, cy - 30 - 60 * ouvre, cx + 85, cy); c.stroke()
        c.restore()
        if k == 2 and bt > 0.6 * d - 0.6:  # le chuchotement
            a = min(1, (bt - (0.6 * d - 0.6)) / 0.4)
            rnd = random.Random(int(t * 12))
            texte_simple(c, "plus que dix-neuf…", 520 + rnd.uniform(-3, 3), 560 + rnd.uniform(-3, 3), 92, font=GOTH,
                         fill=(0.95, 0.15, 0.2), sw=8, glow=(0.8, 0, 0.05), alpha=a, maxw=980)
    AMB.cendres(c, t, 0.0)

def sc_fin(c, tf):
    c.set_source_rgb(0, 0, 0); c.paint()
    a = SEL.ease((tf - 0.3) / 0.6)
    if a > 0:
        g = math.sin(tf * 21) > 0.9
        if g: texte_simple(c, "19", W / 2 + 8, 900, 420, font=SANG_F, fill=(0, 0.8, 1), alpha=0.4 * a)
        titre_fx(c, "19", W / 2, 900, 420, "sang", tf, scale=0.9 + 0.1 * a, seed=9)


# =========================================================================== scènes v2 (décors détaillés)
import decors as D
from fx import veines

def _arbre_corbeaux(c, t, s=1.0, ox=0, oy=0, tete=0.0, yeux=0.0):
    c.save(); c.translate(ox, oy); c.scale(s, s)
    c.set_source_rgb(0.0, 0.0, 0.01); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(70); c.move_to(110, H); c.curve_to(140, 1300, 70, 900, 150, 520); c.stroke()
    c.set_line_width(26); c.move_to(140, 640); c.curve_to(300, 610, 420, 640, 560, 600); c.stroke()
    c.set_line_width(14); c.move_to(420, 630); c.line_to(500, 520); c.move_to(150, 560); c.line_to(60, 420); c.stroke()
    c.set_line_width(6)
    for x0, y0, x1, y1 in ((500, 520, 540, 470), (60, 420, 30, 360), (300, 620, 330, 560), (230, 625, 200, 570)):
        c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    for i, cx_ in enumerate((240, 330, 430, 520)):
        tt = min(1, max(0, tete * 1.6 - i * 0.2))
        corbeau(c, cx_, 590 - 4 * (i % 2) + 2 * math.sin(t * 2 + i), 1.25, t, tt, yeux * tt)
    c.restore()

def sc_maison(c, e):
    st, k, bt, t = e["st"], e["k"], e["bt"], e["t"]
    fl = D.eclair_flash(t, (0.35, 5.9))
    if k < 2:
        cam_y = 160 - 70 * min(st, 3)                      # la caméra descend du ciel vers la maison
        z = 1.0 + (0.5 * SEL.ease(bt / e["d"]) if k == 1 else 0.02 * bt)   # beat 2 : on fonce vers la fenêtre
        c.save(); cam(c, z, 375, 1205 + cam_y * 0.6)
        D.maison_nuit(c, t, cam_y, fl)
        if fl > 0.3: D.eclair_ciel(c, 260, -50, 700, t, 3, fl)
        D.fenetres_maison(c, t, cam_y)
        AMB.brouillard(c, 1250, 500, (0.5, 0.6, 1), t, a=0.45, vit=18, seed=21)
        c.restore()
        _arbre_corbeaux(c, t, 1.0, -40 - 20 * st, 0)
        D.pluie(c, t, 0.8, y_sol=1500)
        if k == 0:  # l'heure
            a = min(1, bt / 0.3) * (1 if e["u"] < 0.85 else (1 - e["u"]) / 0.15)
            if math.sin(t * 23) > 0.9:
                for dx, col in ((-8, (1, 0, 0.3)), (8, (0, 0.8, 1))):
                    texte_simple(c, "3:17", W / 2 + dx, 620, 300, font=METAL, fill=col, alpha=0.5 * a)
            texte_simple(c, "3:17", W / 2, 620, 300, font=METAL, fill=(1, 0.2, 0.2), sw=14, glow=(1, 0, 0), alpha=a,
                         scale=1 + 0.06 * abs(math.sin(t * math.pi)) ** 8)
    else:  # gros plan sur les corbeaux qui se retournent
        D.flou_fond(c, lambda cc: (D.maison_nuit(cc, t, 0, fl), D.fenetres_maison(cc, t, 0)), sigma=18, assombrir=0.3)
        tete = SEL.ease((bt - 0.5) / 0.5)
        c.save(); cam(c, 1.0 + 0.03 * bt, 540, 700)
        _arbre_corbeaux(c, t, 2.3, -380, -420, tete, tete)
        c.restore()
        D.pluie(c, t, 1.0, seed=3)
    AMB.cendres(c, t)
    if fl: c.set_source_rgba(0.8, 0.85, 1, 0.25 * fl); c.paint()

def sc_grenier(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    c.save(); cam(c, 1.05 + 0.04 * bt, 540, 1100, dx=-30 * bt / d)
    D.grenier(c, t, dx=10 * math.sin(t * 0.3))
    fl = 1 + 0.12 * math.sin(t * 17) * math.sin(t * 5)
    c.save(); c.translate(700, 1560); c.scale(3, 3); C_bougie(c, 0, 0, 40, t); c.restore()
    lueur(c, 700, 1400, 520 * fl, (1, 0.6, 0.25), 0.3)
    p = SEL.ease(bt / d)  # elle sort de l'ombre et avance vers nous
    fille_pied(c, 330 + 80 * p, 1500 + 160 * p, 1.2 + 0.5 * p, t, lueur_boite=0.5 + 0.4 * math.sin(t * 3), rim=(1, 0.65, 0.35))
    c.restore()
    AMB.brouillard(c, 1400, 500, (0.8, 0.6, 0.5), t, a=0.3, seed=22)
    AMB.cendres(c, t)

_MURMURES = ("ouvre-moi", "libère-moi", "il me parle", "nourris-moi", "un doigt...", "rends-moi")

def sc_boite(c, e):
    st, k, bt, t = e["st"], e["k"], e["bt"], e["t"]
    D.flou_fond(c, lambda cc: D.grenier(cc, t), sigma=16, assombrir=0.55)
    c.save(); c.translate(540, 1100); c.rotate(0.03 * math.sin(st * 0.6)); c.translate(-540, -1100)
    cam(c, 1.0 + 0.05 * st, 540, 1100)
    D.bois(c, -100, 1420, W + 200, 700, (0.16, 0.09, 0.05), 5, sens=1, planches=5)  # sol
    c.set_source_rgba(0, 0, 0, 0.4); c.rectangle(-100, 1420, W + 200, 700); c.fill()
    for x, y, hh, ph in ((170, 1600, 60, 0), (900, 1580, 45, 2), (300, 1720, 30, 4), (800, 1760, 70, 1)):  # bougies
        c.save(); c.translate(x, y); c.scale(2.2, 2.2); C_bougie(c, 0, 0, hh, t + ph); c.restore()
        lueur(c, x, y - hh * 2.2, 260, (1, 0.6, 0.25), 0.25)
    lu = 0.6 + 0.4 * math.sin(t * 4) + 0.5 * k
    tic = (math.sin(t * 17) * max(0, math.sin(t * 2.3)) ** 6) if k == 1 else 0.0
    boite(c, 540, 1420, 600, 380, SEL.ease(st / 0.6), t, lueur=min(1, lu))
    lev = SEL.ease((st - 0.3) / 0.8)
    doigt(c, 560, 1270 - 330 * lev + 12 * math.sin(t * 1.3), 1.35 * (0.6 + 0.4 * lev), 1.25 + 0.05 * math.sin(t), t, lueur=lu * lev, tic=tic)
    c.restore()
    if k == 1:
        rnd = random.Random(9)
        for i in range(14):  # volutes rouges
            p = (t * 0.35 + rnd.random()) % 1
            lueur(c, 540 + rnd.uniform(-200, 200) + 60 * math.sin(t * 2 + i), 1000 - 650 * p, 60 + 70 * p, (0.9, 0.05, 0.08), 0.35 * (1 - p))
        for i, m in enumerate(_MURMURES):  # murmures qui flottent
            p = (t * 0.25 + i / len(_MURMURES)) % 1
            x = 540 + 380 * math.sin(i * 2.3 + t * 0.4); y = 1150 - 800 * p
            texte_simple(c, m, x, y, 46 + 10 * (i % 3), font=GOTH, fill=(1, 0.3, 0.3), glow=(0.8, 0, 0.05), alpha=0.5 * math.sin(math.pi * p))
    AMB.cendres(c, t)

def sc_salon(c, e):
    u, t, bt, d = e["u"], e["t"], e["bt"], e["d"]
    seuils = (0.2, 0.42, 0.64)
    eteintes = sum(1 for s in seuils if u >= s)
    lum = 1 - eteintes / 3
    c.save(); cam(c, 1.02 + 0.08 * SEL.ease(bt / d), 540, 1000)
    D.salon(c, t)
    c.set_source_rgba(0, 0, 0, 0.55 * (1 - lum)); c.paint()
    for k_, (x, y, w, h) in enumerate(D.PORTRAITS):  # les portraits ouvrent les yeux dans le noir
        D.yeux_portrait(c, x, y, w, h, SEL.ease((u - seuils[min(k_, 2)] - 0.05) / 0.12), t)
    for i, x in enumerate((240, 540, 840)):
        on = u < seuils[i]; cli = on and seuils[i] - u < 0.06 and math.sin(t * 60) > 0
        y = 330 + (40 if i == 1 else 0)
        c.set_source_rgb(0.02, 0.02, 0.02); c.set_line_width(4); c.move_to(x, -100); c.line_to(x, y - 40); c.stroke()
        c.move_to(x - 70, y); c.line_to(x - 30, y - 60); c.line_to(x + 30, y - 60); c.line_to(x + 70, y); c.close_path()
        c.set_source_rgb(0.25, 0.15, 0.08); c.fill()
        if on and not cli:
            lueur(c, x, y + 40, 560, (1, 0.75, 0.4), 0.35)
            g = cairo.LinearGradient(0, y, 0, 1600)
            g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.16); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
            c.set_source(g); c.move_to(x - 70, y); c.line_to(x + 70, y); c.line_to(x + 280, 1600); c.line_to(x - 280, 1600); c.close_path(); c.fill()
            c.set_source_rgb(1, 0.92, 0.7); c.arc(x, y + 8, 20, 0, math.pi); c.fill()
        elif not on and u - seuils[i] < 0.08:
            q = (u - seuils[i]) / 0.08
            for k_ in range(12):
                a = k_ * 0.52; r = 20 + 140 * q
                c.set_source_rgba(1, 0.9, 0.6, 1 - q); c.arc(x + r * math.cos(a), y + 10 + r * math.sin(a) + 90 * q * q, 3, 0, 2 * math.pi); c.fill()
    rouge = 1 - lum
    lueur(c, 540, 1250, 700, (0.9, 0.05, 0.08), 0.12 + 0.4 * rouge)
    fille_pied(c, 540, 1640, 1.55, t, lueur_boite=0.3 + 0.7 * rouge, rim=(1, 0.3, 0.3) if rouge > 0.5 else (1, 0.8, 0.5))
    if eteintes == 3:  # ses yeux s'allument dans le noir
        ke = SEL.ease((u - 0.75) / 0.15)
        for s in (-1, 1):
            lueur(c, 540 + s * 24, 1640 - 1.55 * 498, 50, (1, 0.05, 0.05), 0.9 * ke)
            c.set_source_rgba(1, 0.5, 0.4, ke); ell(c, 540 + s * 24, 1640 - 1.55 * 498, 9, 5); c.fill()
    c.restore()
    AMB.cendres(c, t)

def fond_visage(c, t, rouge):
    D.flou_fond(c, lambda cc: D.salon(cc, t), sigma=22, assombrir=0.65)
    c.set_source_rgba(0.6, 0.0, 0.05, 0.25 + 0.35 * rouge); c.paint()
    D.bokeh(c, t, [(1, 0.2, 0.2), (1, 0.5, 0.3), (0.6, 0.1, 0.3)], a=0.18 + 0.15 * rouge)
    AMB.brouillard(c, 1150, 600, (0.8, 0.2, 0.3), t, a=0.35, seed=23)

def sc_visage(c, e):
    op = e["op"]; st, bt, t, d = e["st"], e["bt"], e["t"], e["d"]
    deux = e["sc"] == "visage2"
    marques = 1.0 if deux else SEL.ease(bt / (d * 0.85))
    so = SEL.ease(bt / 0.8) if deux else 0.0
    ye = SEL.back_out((bt - 0.9) / 0.5) if deux else 0.0
    rouge = 1.0 if deux else 0.3 * marques
    fond_visage(c, t, rouge)
    c.save()
    c.translate(540, 900); c.rotate((0.05 if deux else -0.04) * SEL.ease(bt / d)); c.translate(-540, -900)
    cam(c, 1.0 + 0.08 * SEL.ease(bt / d) + (0.06 * max(0, 1 - (bt - 0.9) / 0.3) if deux and bt > 0.9 else 0), 540, 820)
    if deux and 0.9 < bt < 1.3: secousse(c, 1 - (bt - 0.9) / 0.4, 0.6)
    perso(c, fille_buste(marques, so, ye, 0, rouge=1.0 if deux else marques * 0.7), (0.9, 0.3, 0.35),
          t, 540, 900, 3.3, halo=(0.9, 0.1, 0.15), ha=0.5 + 0.4 * rouge, rim=(1, 0.3, 0.3))
    if not deux:  # veines sombres qui remontent le cou
        for i in range(4):
            veines(c, 470 + i * 45, 1350, -math.pi / 2 + (i - 1.5) * 0.25, 260 * marques, 40 + i, col=(0.1, 0.0, 0.05), a=0.7, w=5, depth=3)
    c.restore()
    if math.sin(t * 9.1) * math.sin(t * 3.3) > 0.85:  # glitch
        c.set_source_rgba(1, 0, 0.2, 0.12); c.rectangle(0, 300 + 900 * abs(math.sin(t * 7)), W, 60); c.fill()
    AMB.cendres(c, t)

def sc_morsure(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    fond_visage(c, t, 0.9)
    tl = 0.55 * d
    lunge = SEL.ease((bt - tl) / 0.18)
    c.save()
    cam(c, 1.0 + 0.04 * bt + 0.8 * lunge, 540, 1000)
    secousse(c, max(0, 1 - (bt - tl) / 0.4) ** 2 if lunge > 0 else 0.08 * SEL.ease(bt / tl))
    main(c, 540, 1080, 2.2, 0.06 * math.sin(t * 1.5), t, peau=PEAU, ombre=0.15)
    _marques_paume(c, t)
    bouche_paume(c, 540, 1110, 2.0, SEL.ease((bt - 0.2) / 0.8) * (1 - 0.6 * lunge) + 0.6 * lunge, t)
    c.restore()
    if lunge > 0:
        c.set_source_rgba(0.8, 0.0, 0.03, 0.55 * math.exp(-(bt - tl) * 4)); c.paint()
        rnd = random.Random(12)
        for i in range(10):
            splat(c, rnd.uniform(80, 1000), rnd.uniform(200, 1700), rnd.uniform(25, 70), i, 0.9)
            coulure(c, rnd.uniform(80, 1000), rnd.uniform(0, 400), 120 + 300 * min(1, (bt - tl)), 6, t, 1)

def sc_porte(c, e):
    k, bt, t, d, st = e["k"], e["bt"], e["t"], e["d"], e["st"]
    coups = (0.25, 0.55, 0.85)
    coup = 0.0
    if k == 0:
        for tc in coups:
            if 0 <= bt - tc < 0.18: coup = 1 - (bt - tc) / 0.18
    chaleur = {0: 0.0, 1: 0.35 * SEL.ease(bt / d), 2: 0.35 + 0.65 * SEL.ease(bt / d), 3: 1.0}[k]
    ouv = SEL.ease(bt / 0.9) if k == 3 else 0.0
    z = 1.0 + 0.035 * st + 0.08 * coup + (0.25 * SEL.ease(bt / d) if k == 3 else 0)
    c.save(); cam(c, z, 540, 1000); secousse(c, coup * 0.5)
    D.couloir(c, t)
    if chaleur: lueur(c, 540, 1000, 900, (1, 0.4, 0.05), 0.35 * chaleur)

    def dehors(cc):
        degrade(cc, (1, 0.7, 0.3), (1, 0.35, 0.05), 500, 1500)
        lueur(cc, 540, 1000, 600, (1, 0.95, 0.7), 0.9)
        flammes(cc, 540, 1600, t, 0.5, L=700)
        perso(cc, A.ninja_renard, (1, 0.45, 0.15), t, 540, 1120 - 30 * SEL.ease(bt / d), 2.2, silhouette=0.92, rim=(1, 0.8, 0.4), fondu=0.15)
    porte(c, 540, 1000, 560, 1000, t, ouv, chaleur, coup, dehors)
    if k == 0:
        for tc in coups:
            q = bt - tc
            if 0 <= q < 1.0:
                rnd = random.Random(int(tc * 10))
                for i in range(26):
                    x = rnd.uniform(260, 820); y = 500 + 700 * q * q * rnd.uniform(0.6, 1.4)
                    c.set_source_rgba(0.8, 0.75, 0.7, 0.6 * (1 - q)); c.arc(x, y, rnd.uniform(1.5, 4), 0, 2 * math.pi); c.fill()
    if k == 1:  # souvenir de grand-mère : silhouette sépia en surimpression
        a = 0.35 * math.sin(math.pi * min(1, bt / d))
        c.save(); c.set_source_rgba(0.5, 0.35, 0.2, a * 0.6); c.paint()
        c.set_source_rgba(0.95, 0.85, 0.7, a)
        c.arc(820, 560, 70, 0, 2 * math.pi); c.fill()
        c.move_to(700, 1200); c.curve_to(710, 760, 930, 760, 940, 1200); c.close_path(); c.fill()
        c.arc(820, 470, 40, 0, 2 * math.pi); c.fill()  # chignon
        c.restore()
    if chaleur > 0.3:
        AMB.brouillard(c, 1350, 400, (1, 0.6, 0.3), t, a=0.4 * chaleur, vit=40, seed=24)
        rnd = random.Random(2)
        for i in range(int(30 * chaleur)):  # braises qui passent sous la porte
            p = (t * rnd.uniform(0.3, 0.6) + rnd.random()) % 1
            c.set_source_rgba(1, 0.6, 0.2, 0.8 * (1 - p)); c.arc(260 + 560 * rnd.random() + 80 * math.sin(t + i), 1500 - 900 * p, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    if k == 3:
        AMB.flare(c, 540, 1000, 0.6 * ouv * (0.8 + 0.2 * math.sin(t * 9)), (1, 0.6, 0.2))
    AMB.cendres(c, t)

def sc_face(c, e):
    bt, t = e["bt"], e["t"]
    rire = abs(math.sin(t * 14)) * (0.5 + 0.5 * math.sin(t * 3))
    ent = 1 - SEL.ease(bt / 0.5)
    cam(c, 1.0 + 0.04 * bt, 540, 1000)
    c.save(); c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 700); c.line_to(0, 1300); c.close_path(); c.clip()
    fond_plein(c, (0.95, 0.15, 0.2), t, 700); D.bokeh(c, t, [(1, 0.2, 0.2)], n=12, a=0.2); c.restore()
    c.save(); c.move_to(0, 1300); c.line_to(W, 700); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.clip()
    fond_plein(c, (1, 0.5, 0.12), t, 1350); D.feu_piece(c, t, 0.7); c.restore()
    perso(c, A.roi_fleaux, (1, 0.2, 0.2), t, 330 - 600 * ent, 640 - 14 * rire, 2.0, halo=(0.9, 0.05, 0.1), rim=(1, 0.4, 0.4))
    perso(c, A.ninja_renard, (1, 0.45, 0.15), t, 740 + 600 * ent, 1330, 2.0, halo=(1, 0.5, 0.1), rim=(1, 0.8, 0.4))
    AMB.eclair(c, 0, 1300, W, 700, t, (1, 0.8, 0.9), 0.9, seed=2, branches=True)
    if rire > 0.55:
        rnd = random.Random(int(t * 7))
        for j in range(2):
            texte_simple(c, "HA", 600 + rnd.uniform(-80, 260), 300 + rnd.uniform(-60, 260), 80 + 30 * j, font=METAL, fill=(1, 0.2, 0.2), sw=8, alpha=0.8)
    SEL.debris(c, 540, 1000, bt % 0.9, (1, 0.7, 0.4), n=25, seed=int(bt / 0.9), force=0.8)
    AMB.cendres(c, t)

def sc_renard(c, e):
    bt, t = e["bt"], e["t"]
    secousse(c, max(0, 1 - bt / 0.5) ** 2)
    fond_plein(c, (1, 0.45, 0.08), t, 1100, bt)
    D.feu_piece(c, t, 1.0)
    flammes(c, 540, 1500, t, SEL.ease(bt / 0.7), L=1700)
    z = 1.2 - 0.2 * SEL.back_out(bt / 0.5, 1.5) + 0.04 * bt
    c.save(); cam(c, z, 540, 1000)
    perso(c, A.renard_neuf_queues, (1, 0.55, 0.15), t, 540, 1000, 3.0, halo=(1, 0.5, 0.05), ha=1.0, rim=(1, 0.9, 0.5))
    c.restore()
    AMB.flare(c, 540, 860, 0.4 + 0.6 * math.exp(-bt * 2), (1, 0.6, 0.2))
    SEL.debris(c, 540, 1000, bt % 1.0, (1, 0.6, 0.2), n=50, seed=int(bt), force=1.2)
    if bt < 0.12:
        c.set_source_rgba(1, 0.95, 0.8, 0.85 * (1 - bt / 0.12)); c.paint()
    AMB.cendres(c, t + 5, 0.3)

def sc_fumee(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    D.salon(c, t); c.set_source_rgba(0.1, 0.02, 0.0, 0.55); c.paint()
    D.feu_piece(c, t, 0.9)
    flammes(c, 1250, 1700, t, 0.75, L=1500)
    h1 = d * 0.45
    if bt < h1:
        p = SEL.ease(bt / h1)
        c.save(); cam(c, 1.0 + 0.08 * p, 540, 1100)
        lueur(c, 470, 1200, 600, (1, 0.45, 0.1), 0.45)
        fille_pied(c, 470, 1650, 1.6, t, boite_k=0, penche=-0.3 * SEL.ease((bt - h1 * 0.7) / 0.3), rim=(1, 0.5, 0.2))
        creature_fumee(c, 470, 820 - 200 * p, 0.6 + 0.9 * p, t, a=p)
        rnd = random.Random(3)
        for i in range(14):
            q = (t * 0.6 + rnd.random()) % 1
            lueur(c, 470 + rnd.uniform(-60, 60), 1000 - 220 * q, 70, (0.02, 0, 0.02), 0.5 * p * (1 - q))
        c.restore()
    else:
        p = SEL.ease((bt - h1) / ((d - h1) * 0.85))
        c.save(); cam(c, 1.0 + 0.1 * p, 700, 1000)
        perso(c, A.renard_neuf_queues, (1, 0.55, 0.15), t, 820, 1050, 2.6, halo=(1, 0.5, 0.05), rim=(1, 0.9, 0.5))
        x = 250 + (800 - 250) * p; y = 700 + 380 * p - 200 * math.sin(math.pi * p)
        for j in range(6):
            creature_fumee(c, x - (j + 1) * 50 * (1 - p * 0.5), y - (j + 1) * 15, 0.9 - j * 0.12, t, a=0.35 * (1 - j / 6) * (1 - p))
        creature_fumee(c, x, y, 1.1 - 0.7 * p, t, a=1 - 0.6 * p ** 4, cri=0.5)
        c.restore()
    if abs(bt - h1) < 0.1:
        c.set_source_rgba(0, 0, 0, 1 - abs(bt - h1) / 0.1); c.paint()
    AMB.cendres(c, t, 0.2)

def sc_aube(c, e):
    bt, t, d = e["bt"], e["t"], e["d"]
    c.save(); cam(c, 1.08 - 0.06 * SEL.ease(bt / d), 540, 1100, dx=20 * bt / d)
    D.chambre(c, t)
    c.set_source_rgb(0.4, 0.42, 0.6)  # couverture sur le canapé
    c.move_to(230, 1280); c.curve_to(380, 1200, 700, 1210, 860, 1280); c.line_to(860, 1330); c.line_to(230, 1330); c.close_path(); c.fill()
    c.set_source_rgb(0.05, 0.04, 0.08); c.arc(250, 1230, 55, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*PEAU); ell(c, 268, 1240, 32, 36); c.fill()
    rsp = 1 + 0.02 * math.sin(t * 2)
    c.save(); c.translate(540, 1300); c.scale(1, rsp); c.translate(-540, -1300); c.restore()
    a = 1 - SEL.ease((bt - 0.4) / 1.0)  # le garçon disparaît dans l'embrasure
    if a > 0:
        c.set_source_rgba(0.02, 0.02, 0.03, a)
        x = 170 - 60 * (1 - a)
        c.arc(x, 690, 46, 0, 2 * math.pi); c.fill()
        c.move_to(x - 60, 760); c.line_to(x + 60, 760); c.line_to(x + 80, 1160); c.line_to(x - 80, 1160); c.close_path(); c.fill()
        c.set_line_width(14)
        for i in range(8):
            ang = math.pi + i * math.pi / 7
            c.move_to(x + 40 * math.cos(ang), 690 + 40 * math.sin(ang)); c.line_to(x + 80 * math.cos(ang), 690 + 80 * math.sin(ang)); c.stroke()
    c.restore()
    AMB.brouillard(c, 1450, 500, (1, 0.85, 0.8), t, a=0.2, seed=25)

def sc_dort(c, e):
    t, bt = e["t"], e["bt"]
    D.flou_fond(c, lambda cc: D.chambre(cc, t), sigma=18, assombrir=0.35)
    c.save(); cam(c, 1.0 + 0.04 * bt, 540, 900)
    c.save(); c.translate(540, 920); c.rotate(-0.35); c.translate(-540, -920)
    c.set_source_rgb(0.85, 0.85, 0.92); ell(c, 560, 1080, 420, 150); c.fill()  # oreiller
    perso(c, fille_buste(0, 0, 0, dort=1), (0.6, 0.65, 0.9), t, 540, 920 + 6 * math.sin(t * 1.6), 3.2, halo=(0.7, 0.75, 1), ha=0.4, rim=(1, 0.85, 0.8))
    c.restore()
    c.save(); c.translate(860, 1080); c.rotate(0.3)  # lapin en peluche
    c.set_source_rgb(0.9, 0.88, 0.92)
    for s in (-1, 1):
        ell(c, s * 30, -150, 22, 75); fill_outline(c, 4)
    c.arc(0, -40, 75, 0, 2 * math.pi); fill_outline(c, 4)
    c.set_source_rgb(0.1, 0.08, 0.1)
    for s in (-1, 1): c.arc(s * 25, -50, 7, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(0.35, 0.38, 0.58)
    c.move_to(-50, 1250); c.curve_to(300, 1150, 700, 1200, 1150, 1100); c.line_to(1150, H + 50); c.line_to(-50, H + 50); c.close_path(); c.fill()
    c.save(); c.clip_preserve() if False else None
    c.set_source_rgba(0.55, 0.6, 0.85, 0.5)
    for j in range(5):  # motif étoiles sur la couverture
        for i in range(7):
            x = i * 170 + (85 if j % 2 else 0); y = 1300 + j * 130 - (i * 20)
            for k_ in range(5):
                a = -math.pi / 2 + k_ * 4 * math.pi / 5
                (c.line_to if k_ else c.move_to)(x + 22 * math.cos(a), y + 22 * math.sin(a))
            c.close_path(); c.fill()
    c.restore()
    c.restore()
    D.chambre  # (décor flou déjà posé)

def sc_twist(c, e):
    k, bt, t, d, st = e["k"], e["bt"], e["t"], e["d"], e["st"]
    D.flou_fond(c, lambda cc: D.chambre(cc, t), sigma=20, assombrir=0.75)
    lueur(c, 540, 1000, 900, (0.5, 0.05, 0.1), 0.15 + 0.12 * k)
    c.save(); cam(c, 1.0 + 0.07 * st, 650, 1150)
    trem = 3 * k
    c.translate(trem * math.sin(t * 31), trem * math.cos(t * 27))
    main(c, 540, 1080, 2.3, 0.15, t, peau=(0.88, 0.74, 0.66), ombre=0.1)
    cx, cy = 700, 1220
    if k >= 1:  # veines qui partent de la morsure
        for i in range(6):
            veines(c, cx, cy, -math.pi / 2 + (i - 2.5) * 0.6, 120 + 160 * min(1, st / 4), 70 + i, col=(0.3, 0.0, 0.1), a=0.65, w=4, depth=3)
    if k == 0:
        c.set_source_rgba(0.55, 0.02, 0.05, 0.9)
        for i in range(9):
            a = math.pi * (0.1 + 0.8 * i / 8)
            c.arc(cx + 98 * math.cos(a), cy - 10 + 35 * math.sin(a), 6, 0, 2 * math.pi); c.fill()
            c.arc(cx + 72 * math.cos(a), cy - 10 - 25 * math.sin(a), 6, 0, 2 * math.pi); c.fill()
        coulure(c, cx - 20, cy + 40, 50 + 20 * math.sin(t), 4, t, 1)
    else:
        ferme = SEL.ease(bt / (d * 0.8)) if k == 1 else 1.0
        ouvre = 0.25 * ferme if k == 1 else 0.25 + 0.35 * abs(math.sin(bt * 5)) * min(1, bt / 0.3)
        c.save(); c.translate(cx, cy); c.scale(1.2, 1); c.translate(-cx, -cy)
        lueur(c, cx, cy, 170, (0.6, 0.0, 0.05), 0.5 * ferme)
        bouche_paume(c, cx, cy, 1.0 * ferme, ouvre, t, a=ferme)
        if ferme > 0.3:
            c.set_source_rgba(0.55, 0.1, 0.15, ferme); c.set_line_width(10)
            c.move_to(cx - 85, cy); c.curve_to(cx - 40, cy - 30 - 60 * ouvre, cx + 40, cy - 30 - 60 * ouvre, cx + 85, cy); c.stroke()
        c.restore()
    c.restore()
    if k == 2 and bt > 0.3:
        a = min(1, (bt - 0.3) / 0.4)
        rnd = random.Random(int(t * 12))
        texte_simple(c, "plus que dix-neuf…", 540 + rnd.uniform(-3, 3), 560 + rnd.uniform(-3, 3), 92, font=GOTH,
                     fill=(0.95, 0.15, 0.2), sw=8, glow=(0.8, 0, 0.05), alpha=a, maxw=980)
    AMB.cendres(c, t, 0.0)


SCENES = {
    "maison": sc_maison, "grenier": sc_grenier, "boite": sc_boite, "salon": sc_salon,
    "visage": sc_visage, "visage2": sc_visage, "morsure": sc_morsure, "porte": sc_porte, "face": sc_face,
    "sceau": sc_sceau, "renard": sc_renard, "fumee": sc_fumee, "yeux": sc_yeux, "machoires": sc_machoires,
    "aube": sc_aube, "dort": sc_dort, "twist": sc_twist,
    "rev_roi": lambda c, e: sc_revelation(c, e, A.roi_fleaux, (1, 0.2, 0.2), (0.95, 0.15, 0.2), "LE ROI MAUDIT", "sang"),
    "rev_enfant": lambda c, e: sc_revelation(c, e, A.ninja_renard, (1, 0.45, 0.15), (1, 0.55, 0.12), "L'ENFANT SCELLÉ", "or"),
}


def beat_at(th):
    for b in BEATS:
        if b["t0"] <= th < b["t0"] + b["d"]:
            return b
    return None

def frame(c, th):
    """Image de l'histoire au temps th (0 = début de l'histoire)."""
    b = beat_at(th)
    if b is None:
        sc_fin(c, th - BEATS[-1]["t0"] - BEATS[-1]["d"]); return
    bt = th - b["t0"]
    e = dict(b, bt=bt, u=bt / b["d"], st=th - b["s0"], t=th)
    c.save(); SCENES[b["sc"]](c, e); c.restore()
    avant_plan(c, b, e)
    if th < 0.5:
        c.set_source_rgba(0, 0, 0, 1 - th / 0.5); c.paint()
    if not b["op"].get("rev"):
        sous_titre(c, b, bt)


# --------------------------------------------------------------------------- avant-plan, transitions, pellicule
def _flou_trait(c, pts, w, col, a):
    """Objet flou au premier plan (faux flou : traits superposés de plus en plus fins)."""
    for k in range(6):
        c.move_to(*pts[0])
        for p_ in pts[1:]: c.line_to(*p_)
        c.set_source_rgba(*col, a * 0.22); c.set_line_width(w * (1.6 - k * 0.2)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def avant_plan(c, b, e):
    """Éléments flous très proches de la caméra, qui défilent plus vite que le décor (profondeur)."""
    sc, st, t = b["sc"], e["st"], e["t"]
    noir = (0.0, 0.0, 0.01)
    if sc == "maison" and b["k"] < 2:
        x = 1100 - 160 * st
        _flou_trait(c, [(x, -100), (x - 80, 500), (x - 40, 900)], 90, noir, 0.9)
        _flou_trait(c, [(x - 60, 300), (x - 300, 380)], 40, noir, 0.8)
    elif sc == "porte":
        for s_ in (-1, 1):  # montants de la rampe d'escalier
            x = 540 + s_ * (620 + 90 * st)
            _flou_trait(c, [(x, -100), (x, H + 100)], 120, (0.03, 0.015, 0.01), 0.9)
    elif sc == "salon":
        _flou_trait(c, [(-60, 1500 - 40 * st), (260, 1650 - 40 * st), (420, H + 80)], 160, (0.05, 0.01, 0.01), 0.85)
    elif sc == "grenier":
        x = -120 + 90 * st
        _flou_trait(c, [(x, 260), (x + 260, 900), (x + 200, 1300)], 70, (0.6, 0.6, 0.65), 0.18)  # drap qui pend
    elif sc in ("renard", "machoires", "face"):
        rnd = random.Random(int(t * 3))
        for i in range(3):  # braises énormes, floues, tout près de l'objectif
            p_ = (t * 0.7 + i / 3) % 1
            x = 100 + 880 * ((i * 0.37 + 0.2) % 1) + 60 * math.sin(t + i); y = H + 100 - (H + 300) * p_
            lueur(c, x, y, 90, (1, 0.55, 0.15), 0.35 * math.sin(math.pi * p_))
    elif sc == "aube":
        _flou_trait(c, [(980 - 30 * st, -100), (1000 - 30 * st, H + 100)], 200, (0.25, 0.12, 0.2), 0.7)  # rideau

TYPES_TRANS = ("whip", "glitch", "zoom", "whip", "flash", "glitch")
_scs = []
for b_ in BEATS:
    if b_["k"] == 0 and not b_["op"].get("rev"): _scs.append(b_["sc"])
TRANS = {sc_: TYPES_TRANS[i % len(TYPES_TRANS)] for i, sc_ in enumerate(_scs)}
TRANS_D = 0.24
_RAYURES = np.random.default_rng(1)

def fx_post(arr, th):
    """Transitions entre scènes (fouetté, glitch, zoom, flash) + texture de vieille pellicule."""
    b = beat_at(th)
    if b is not None and b["k"] == 0 and b["i"] > 0 and not b["op"].get("rev"):
        bt = th - b["t0"]
        if bt < TRANS_D:
            p = 1 - bt / TRANS_D; typ = TRANS.get(b["sc"], "whip")
            if typ == "whip":
                sh = 380 * p * p; M_ = np.float32([[1, 0, sh], [0, 1, 0]])
                arr[:] = cv2.warpAffine(arr, M_, (W, H), borderMode=cv2.BORDER_REFLECT)
                k = int(10 + 150 * p); arr[:] = cv2.blur(arr, (k, 1))
            elif typ == "zoom":
                z = 1 + 0.45 * p * p; M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 4 * p, z)
                z1 = cv2.warpAffine(arr, M_, (W, H), borderMode=cv2.BORDER_REFLECT)
                arr[:] = cv2.addWeighted(z1, 0.6, cv2.GaussianBlur(z1, (0, 0), 1 + 14 * p), 0.4, 0)
            elif typ == "glitch":
                rng = np.random.default_rng(int(th * 1000))
                for _ in range(int(14 * p) + 3):
                    y0 = rng.integers(0, H - 40); hh = rng.integers(8, 120); dx = int(rng.integers(-160, 160) * p)
                    arr[y0:y0 + hh] = np.roll(arr[y0:y0 + hh], dx, axis=1)
                d = int(24 * p) + 1
                arr[..., 2] = np.roll(arr[..., 2], d, axis=1); arr[..., 0] = np.roll(arr[..., 0], -d, axis=1)
            elif typ == "flash":
                arr[..., :3] = np.clip(arr[..., :3].astype(np.float32) + 255 * p ** 1.5, 0, 255).astype(np.uint8)
    # pellicule : poussières, rayures, léger scintillement
    rng = np.random.default_rng(int(th * FPS) + 7)
    for _ in range(rng.integers(3, 9)):
        x, y = rng.integers(0, W), rng.integers(0, H); r = int(rng.integers(1, 4))
        v = 0 if rng.random() < 0.6 else 230
        cv2.circle(arr, (int(x), int(y)), r, (v, v, v, 255), -1)
    if rng.random() < 0.35:
        x = int(rng.integers(0, W)); cv2.line(arr, (x, 0), (x + int(rng.integers(-20, 20)), H), (200, 200, 200, 255), 1)
    f = 1 + 0.035 * (rng.random() - 0.5)
    if abs(f - 1) > 0.01:
        arr[..., :3] = np.clip(arr[..., :3] * f, 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------- son
def sons(sr=44100):
    """Bande son de l'histoire seule (stéréo), avant mixage avec la roue."""
    n = int((DUREE + 0.5) * sr); a = np.zeros((n, 2), np.float32)
    def add(t0, sig, g=1.0, pan=0.0):
        i = int(max(t0, 0) * sr); j = int(max(-t0, 0) * sr); sig = sig[j:]
        m = min(len(sig), n - i)
        if m <= 0: return
        a[i:i + m, 0] += sig[:m] * g * (1 - max(pan, 0)); a[i:i + m, 1] += sig[:m] * g * (1 + min(pan, 0))
    S, P = R._son, R._pitch
    T = {b["sc"] + str(b["k"]): b for b in BEATS}
    def at(key, u=0.0): b = T[key]; return b["t0"] + u * b["d"]
    # nappe : drone + battements selon la tension
    drone = S(457046); x = 0.0
    while x < DUREE:
        add(x, drone, 1.3); x += len(drone) / sr - 0.05
    tension = [(at("boite0"), at("rev_roi0")), (at("visage20"), at("porte0")), (at("porte1"), at("porte3")),
               (at("fumee0"), at("machoires0"))]
    for t0, t1 in tension:
        x, iv = t0, 0.8
        while x < t1:
            add(x - 0.173, S(22440), 0.6); x += iv; iv = max(0.42, iv * 0.94)
    add(at("maison0") + 0.05, S(188033), 0.9)
    pl = np.random.default_rng(4).normal(0, 1, int((at("grenier0") + 0.3) * sr)).astype(np.float32)  # pluie
    pl = np.convolve(pl, np.ones(6) / 6, mode="same"); pl *= np.minimum(1, np.arange(len(pl)) / sr / 0.5)
    pl[-int(0.3 * sr):] *= np.linspace(1, 0, int(0.3 * sr))
    add(0, pl * 0.05, 1.0, -0.2); add(0.01, pl[::-1].copy() * 0.05, 1.0, 0.2)
    for te in (0.35, 5.9):                                                          # orage
        add(te - 0.294, S(475094), 0.7)                                      # horloge
    add(at("maison2") + 0.1 - 0.142, S(361470), 0.9, -0.4)                          # un corbeau... puis plus rien
    add(at("maison2") + 0.35 - 0.142, P(S(361470), 0.85), 0.6, 0.4)
    add(at("grenier0"), S(169727), 0.45)
    add(at("boite0") + 0.05, S(181773), 0.35)                                       # couvercle / papier
    add(at("boite0") + 0.1, R.AMB.sub(1.5), 0.5)
    add(at("boite1") + 0.2, S(234044), 1.4)                                         # chuchotement
    for u in (0.22, 0.48, 0.74):                                                     # ampoules qui claquent
        add(at("salon0", u), P(S(558969)[:int(0.9 * sr)], 1.1), 0.55, (u - 0.48) * 1.5)
    add(at("visage0") + 0.2, P(S(234044), 0.8), 1.1)
    for key in ("rev_roi0", "rev_enfant0"):                                          # révélations
        add(at(key) - 0.105, S(157245), 0.9); add(at(key), R.AMB.sub(), 0.8)
        add(at(key) - 1.748, S(648534), 0.8); add(at(key) - 0.294, S(475094), 0.5)
    add(at("rev_roi0") - 0.8, R.AMB.inverse(S(475094), dur=0.8), 0.6)
    add(at("rev_enfant0") + 0.1, S(562292), 0.6)
    add(at("visage20") + 0.2, P(S(234044), 0.65), 1.2)                              # « plus sa voix »
    for j in range(4):                                                               # quatre yeux
        add(at("visage20") + 0.9 + j * 0.12, P(S(245646), 0.5 - 0.04 * j), 0.5, (-0.3, 0.3)[j % 2])
    tm = at("morsure0", 0.55)
    add(tm - 0.363, S(445987), 1.0); add(tm - 0.325, S(222517), 0.8); add(tm, R.AMB.sub(), 0.7)
    add(tm - 0.16, S(323526), 0.6)
    for u in (0.3, 0.62, 0.94):                                                      # trois coups
        add(at("porte0") + u - 0.335, S(629987), 2.4)
    add(at("porte1"), P(S(260554), 0.6), 0.35); add(at("porte2"), P(S(260554), 0.75), 0.6)
    add(at("porte3") - 0.2, S(169727), 0.6); add(at("porte3") + 0.1 - 0.687, S(683096), 1.5)
    add(at("face0"), S(475094), 0.6); add(at("face0") + 0.3, P(S(234044), 0.7), 0.8)
    ts = at("sceau0", 0.45)
    add(ts - 0.864, S(181773), 1.2); add(ts - 0.105, S(157245), 0.8); add(ts, R.AMB.sub(), 0.7)
    add(at("sceau0") + 0.1, R.AMB.montee(ts - at("sceau0") - 0.1), 0.25)
    tr = at("renard0")
    add(tr - 0.274, S(260554), 1.0); add(tr - 0.294, S(475094), 0.9); add(tr, R.AMB.sub(), 0.8)
    add(tr - 0.105, P(S(157245), 0.85), 0.8)
    add(at("fumee0") + 0.3, S(234044)[::-1].copy(), 1.0)
    add(at("fumee0", 0.45) + 0.3 - 0.687, S(683096), 2.0)
    add(at("yeux0") + 0.1, R.AMB.sub(1.8, f0=50, f1=28), 0.6)
    tmc = at("machoires0", 0.45)
    add(tmc - 0.363, P(S(445987), 0.8), 1.2); add(tmc - 1.0, S(471095), 0.7); add(tmc - 0.105, S(157245), 1.0)
    add(tmc - 0.294, S(475094), 0.9); add(tmc, R.AMB.sub(), 0.9); add(tmc - 0.274, S(260554), 0.7)
    add(tmc - 0.8, R.AMB.inverse(S(475094), dur=0.8), 0.6)
    add(at("aube0") + 0.2, P(S(562292), 0.8), 0.4)
    for j in range(3):
        add(at("aube0") + 0.4 + j * 0.9 - 0.173, P(S(22440), 0.9), 0.4)
    add(at("twist1") + 0.2, P(S(445987), 0.6), 0.4)
    add(at("twist2", 0.6) - 0.5, S(234044), 1.6)
    tf = BEATS[-1]["t0"] + BEATS[-1]["d"]
    add(tf + 0.3 - 0.105, S(157245), 0.9); add(tf + 0.3, R.AMB.sub(2.0, f0=55, f1=25), 0.9)
    wh = S(683096)
    for b_ in BEATS:  # chaque changement de scène a son souffle
        if b_["k"] == 0 and b_["i"] > 0 and not b_["op"].get("rev"):
            typ = TRANS.get(b_["sc"], "whip")
            if typ == "glitch": add(b_["t0"] - 0.05, P(S(245646), 1.6), 0.25)
            elif typ == "flash": add(b_["t0"] - 0.1, P(S(648534)[int(1.5 * sr):], 1.2), 0.4)
            else: add(b_["t0"] + 0.05 - 0.687, P(wh, 1.15 if typ == "zoom" else 1.0), 0.9, 0.3 if b_["i"] % 2 else -0.3)
    tic = S(244774)
    x = at("salon0")
    while x < at("salon0", 1.0):  # l'horloge du salon
        add(x, P(tic, 0.55), 0.35, 0.4); x += 0.5
    feu = P(S(260554), 0.7)
    x = at("face0")
    while x < at("machoires0", 1.0):  # crépitement du feu en continu
        add(x, feu, 0.3, 0.2 * math.sin(x)); x += len(feu) / sr * 0.8
    for key in ("rev_roi0", "rev_enfant0"):
        add(at(key) - 1.2, R.AMB.montee(1.2, seed=3), 0.25)
    # silence après la victoire : la nappe s'efface
    tt = np.arange(n) / sr
    t_sil = at("aube0")
    env = 1 - 0.75 * np.clip((tt - t_sil) / 0.3, 0, 1) * np.clip(1 - (tt - at("twist0")) / 0.5, 0, 1)
    a *= env[:, None]
    return a


def audio_complet(path, cb, cr):
    """Roue + histoire, réverbération légère et limiteur."""
    sr = 44100
    tmp = path + ".roue.wav"; R.sfx(tmp, cb, cr)
    w = wave.open(tmp); roue = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    os.remove(tmp)
    h = sons(sr)
    off = int(R.DUR * sr)
    a = np.zeros((off + len(h), 2), np.float32); a[:len(roue)] += roue * 0.9
    wh = R._son(683096); i = off - int(0.687 * sr); a[i:i + len(wh)] += wh[:, None] * 1.6
    hr = h.copy()
    n_ir = int(1.6 * sr); rng = np.random.default_rng(5)
    env = np.exp(-np.arange(n_ir) / sr * 4.0).astype(np.float32)
    L = 1 << int(np.ceil(np.log2(len(hr) + n_ir)))
    for ch in range(2):
        ir = rng.normal(0, 1, n_ir).astype(np.float32) * env; ir /= np.sqrt((ir ** 2).sum())
        hr[:, ch] += 0.2 * np.fft.irfft(np.fft.rfft(h[:, ch], L) * np.fft.rfft(ir, L), L)[:len(h)].astype(np.float32)
    hr /= max(1e-6, np.abs(hr).max())
    a[off:] += np.tanh(hr * 1.6) / np.tanh(1.6) * 0.9
    if VOIX:
        a = mix_voix(a, sr)
    fin = int(0.6 * sr); a[-fin:] *= np.linspace(1, 0, fin)[:, None]
    a /= max(1e-6, np.abs(a).max()) / 0.95
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())


T_INTRO = {"i0": 0.5, "i1": 2.35, "i2": 5.75, "i3": None}

def mix_voix(a, sr):
    """Place la voix (intro sur la roue + histoire), applique la chaîne Bishop/Euphoria, baisse les bruitages sous la voix."""
    v = np.zeros(len(a), np.float32)
    def pose(t0, sig):
        i = int(t0 * sr); n = min(len(sig), len(v) - i); v[i:i + n] += sig[:n]
    for k, t0 in T_INTRO.items():
        pose(t0 if t0 is not None else R.T_IMPACT + 0.4, VOIX[k])
    for b in BEATS:
        pose(R.DUR + b["t0"] + b["v0"], VOIX[f"s{b['i']}"])
    tmp_in, tmp_out = "/tmp/claude-0/s/139923027966/scratchpad/voix/_v.wav", "/tmp/claude-0/s/139923027966/scratchpad/voix/_v2.wav"
    with wave.open(tmp_in, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_in, "-af", CHAINE, "-ar", str(sr), tmp_out], check=True)
    w = wave.open(tmp_out); vt = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    vt = np.pad(vt, (0, max(0, len(a) - len(vt))))[:len(a)]
    env = np.convolve(np.abs(vt), np.ones(int(0.05 * sr)) / int(0.05 * sr), mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.12 * sr)) / int(0.12 * sr), mode="same")
    a = a / max(1e-6, np.abs(a).max()) * 0.42 * duck[:, None] + vt[:, None]
    return np.tanh(a * 1.15) / np.tanh(1.15)


# --------------------------------------------------------------------------- rendu
TOTAL = R.DUR + DUREE
R.IMPACTS = tuple(R.IMPACTS) + tuple(R.DUR + x for x in IMPACTS)

def frame_total(c, t, cb, cr):
    if t < R.DUR: R.frame(c, t, cb, cr)
    else: frame(c, t - R.DUR)

def _segment(args):
    out, f0, f1, cb, cr = args
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-maxrate", "12M", "-bufsize", "24M", out],
                          stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for fi in range(f0, f1):
        t = fi / FPS
        c.save(); c.set_source_rgb(0, 0, 0); c.paint(); frame_total(c, t, cb, cr); c.restore(); surf.flush()
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
        if t >= R.DUR: fx_post(arr, t - R.DUR)
        R.post(arr, fi, t)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait()
    return out

def render(out, cb=8, cr=8, nproc=4):
    from multiprocessing import Pool
    nf = int(TOTAL * FPS); bornes = np.linspace(0, nf, nproc + 1).astype(int)
    segs = [(f"{out}.part{k}.mp4", bornes[k], bornes[k + 1], cb, cr) for k in range(nproc)]
    with Pool(nproc) as p:
        p.map(_segment, segs)
    lst = out + ".txt"
    with open(lst, "w") as f:
        for s in segs: f.write(f"file '{os.path.abspath(s[0])}'\n")
    wav = out + ".wav"; audio_complet(wav, cb, cr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "copy", "-af", "loudnorm=I=-13:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    for s in segs: os.remove(s[0])
    os.remove(lst); os.remove(wav)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "histoire.mp4"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print(f"roue {R.DUR:.1f} s + histoire {DUREE:.1f} s = {TOTAL:.1f} s")
    render(out, 8, 8, n); print("ok ->", out)
