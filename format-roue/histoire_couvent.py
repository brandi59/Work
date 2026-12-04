"""Histoire après la roue : « Le Réceptacle contre La Sœur Damnée » — décors réalistes.

Pensionnat dans un ancien couvent. Règle : à trois heures, n'ouvre jamais la porte. La Sœur Damnée frappe,
entre, et te traîne jusqu'à l'autel de la chapelle. Le nouveau, celui qui ne parle jamais, porte un démon
scellé dans son corps : pour te sauver il doit le libérer, et c'est toi qui dis « fais-le ». Il gagne le duel…
mais ce qu'il portait ne se rendort pas.

Voix off : voix_couvent.json. Décors : couvent_reel.py ; personnages : couvent_persos.py.
Usage : python3 histoire_couvent.py <sortie.mp4> [nb_processus]
"""
import math, random, os, sys, subprocess, wave
import cairo, cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roue as R
_IMP = tuple(R.IMPACTS)
import histoire as H1                      # outils communs : sous-titres, révélations, caméra
R.IMPACTS = _IMP
import selection as SEL
import reel as RL
import couvent_reel as CV
import couvent_persos as CP
import geants_reel as G
import personnages_reel as PR

W, H, FPS = 1080, 1920, 30
B_RECEPTACLE, R_SOEUR = 11, 13            # index sur les roues : Le Réceptacle (bleue), La Sœur Damnée (rouge)
TIRAGE = (B_RECEPTACLE, R_SOEUR)

SCRIPT = [
    ("Pensionnat Sainte-Agathe. Un ancien couvent.", "couloir", {}),
    ("Une seule règle : à trois heures, n'ouvre jamais la porte.", "dortoir", {}),
    ("Trois heures. Toc. Toc. Toc.", "porte", {"pad": 0.3}),
    ("Ouvre-moi. C'est Sœur Marie.", "porte", {}),
    ("Sœur Marie est morte en 1952.", "portrait", {"pad": 0.2}),
    ("Sous la porte, des doigts gris s'allongent.", "doigts", {}),
    ("La serrure tourne toute seule.", "serrure", {}),
    ("La Sœur Damnée.", "rev_nonne", {"rev": True}),
    ("Elle cherche une âme pour remplacer la sienne.", "nonne", {}),
    ("Cette nuit… c'est toi.", "nonne", {"pad": 0.2}),
    ("Tu hurles. Les autres dorment… les yeux ouverts.", "yeux", {}),
    ("Elle te traîne jusqu'à la chapelle.", "traine", {}),
    ("Sur l'autel, ton nom est déjà gravé.", "autel", {}),
    ("Elle lève son couteau.", "couteau", {"pad": 0.2}),
    ("Lâche-la. Le nouveau. Celui qui ne parle jamais.", "nouveau", {}),
    ("Le Réceptacle.", "rev_garcon", {"rev": True}),
    ("Un démon est scellé dans son corps.", "sceau", {}),
    ("Si je le libère, je ne pourrai peut-être plus l'arrêter.", "choix", {}),
    ("Tu n'as qu'une seconde. Tu murmures : fais-le.", "choix", {}),
    ("Il arrache ses bandages. Les marques noires le dévorent.", "eveil", {}),
    ("Deux autres yeux s'ouvrent sous les siens.", "eveil", {}),
    ("La nonne hurle. Les bancs volent.", "duel", {}),
    ("Son couteau lui traverse l'épaule. Il sourit.", "perce", {}),
    ("Sa main noire la saisit à la gorge.", "saisit", {}),
    ("La Sœur Damnée part en cendres. Le Réceptacle a gagné.", "victoire", {}),
    ("Mais ses quatre yeux ne se referment pas.", "fin", {}),
    ("Merci… de m'avoir libéré.", "fin", {"pad": 0.3}),
]

# --------------------------------------------------------------------------- voix off (Fish Audio, manifeste voix_couvent.json)
MANIFESTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_couvent.json")
VOIX_DIR = os.environ.get("VOIX_DIR_COUVENT", "/tmp/claude-0/s/139923027966/scratchpad/voix/couvent")

def _clip(nom):
    """Clip de voix sans blancs (téléchargé depuis Fish Audio si absent)."""
    wav = os.path.join(VOIX_DIR, nom + ".wav")
    if not os.path.exists(wav):
        import json
        man = json.load(open(MANIFESTE))
        cl = next(c_ for c_ in man["clips"] if c_["nom"] == nom)
        os.makedirs(VOIX_DIR, exist_ok=True); mp3 = os.path.join(VOIX_DIR, "raw_" + nom + ".mp3")
        subprocess.run(["curl", "-sf", "-o", mp3, f"https://platform.r2.fish.audio/tasks/{cl.get('date', man['date'])}/{cl['task_id']}.mp3"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", H1.SILENCE, "-ac", "1", "-ar", "44100", wav], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

VOIX = {}
if os.path.exists(MANIFESTE) and not os.environ.get("SANS_VOIX"):
    try:
        VOIX = {n: _clip(n) for n in ["i0", "i1", "i2", "i3"] + [f"s{k}" for k in range(len(SCRIPT))]}
    except Exception as ex:  # pas de voix : version muette
        print("voix off indisponible :", ex); VOIX = {}
FIN = 2.2
MOT = H1.MOT
_mots, _syll = H1._mots, H1._syll

def chronologie():
    beats, t = [], 0.0
    for i, (txt, sc, op) in enumerate(SCRIPT):
        mots = _mots(txt); n = len(mots)
        v = VOIX.get(f"s{i}")
        if v is not None:
            dv = len(v) / 44100; v0 = 0.25 if op.get("rev") else 0.12
            d = max(2.2, dv + 0.75) if op.get("rev") else dv + v0 + 0.16
            pw = [_syll(w) + (0.8 if w[-1] in ".,:;!?…" else 0) for w in mots]; tot = sum(pw); x = v0; mt = []
            for w_, p_ in zip(mots, pw):
                l = dv * p_ / tot; mt.append((x, x + l * (_syll(w_) / p_))); x += l
        else:
            d = 2.2 if op.get("rev") else 0.32 + MOT * n
            if txt.endswith("."): d += 0.08
            v0, mt = 0.1, None
        d += 0.6 * op.get("pad", 0.0)
        beats.append(dict(i=i, txt=txt, sc=sc, op=op, t0=t, d=d, v0=v0, mt=mt))
        t += d
    s0, k = 0.0, 0
    for i, b in enumerate(beats):
        if i == 0 or b["sc"] != beats[i - 1]["sc"]: s0, k = b["t0"], 0
        else: k += 1
        b["s0"], b["k"] = s0, k
    return beats, t + FIN

BEATS, DUREE = chronologie()
T = {b["sc"] + str(b["k"]): b for b in BEATS}
def at(key, u=0.0):
    b = T[key]; return b["t0"] + u * b["d"]

# instants clés
T_TOC = [at("porte0", u) for u in (0.35, 0.55, 0.75)]
T_PIEDS = at("porte1", 0.1)
T_PHOTO = at("portrait0", 0.6)
T_CLIC = at("serrure0", 0.55)
T_PENCHE = at("nonne1", 0.2)
T_CRI1 = at("nonne1", 0.75)
T_HURLE = at("yeux0", 0.05)
T_LEVE = at("couteau0", 0.3)
T_LACHE = at("nouveau0", 0.04)
T_ARRACHE = at("eveil0", 0.15)
T_YEUX2 = at("eveil1", 0.3)
T_CRI2 = at("duel0", 0.1)
T_BANCS = [at("duel0", u) for u in (0.45, 0.62, 0.8)]
T_PERCE = at("perce0", 0.25)
T_SAISIT = at("saisit0", 0.3)
T_CENDRES = at("victoire0", 0.12)
IMPACTS = [b["t0"] for b in BEATS if b["op"].get("rev")] + T_TOC + [T_PHOTO, T_CLIC, T_CRI1, T_HURLE, T_LACHE, T_ARRACHE, T_YEUX2, T_CRI2,
                                                                   T_PERCE, T_SAISIT] + T_BANCS

NUIT = dict(cle=(0.55, 0.65, 0.95), fill=(0.06, 0.07, 0.12), rim=(0.6, 0.7, 1.0), rim_k=1.0)
BOUGIE = dict(cle=(1.0, 0.72, 0.45), fill=(0.08, 0.08, 0.14), rim=(0.55, 0.65, 1.0), rim_k=0.9)

# --------------------------------------------------------------------------- outils
ease = SEL.ease
cam = H1.cam

def tremble(c, t, k=1.0):
    """Caméra à l'épaule : petit flottement permanent."""
    c.translate(k * (4 * math.sin(t * 1.3) + 2 * math.sin(t * 3.1)), k * (3 * math.sin(t * 1.7 + 1) + 1.5 * math.sin(t * 2.6)))
    c.rotate(k * 0.003 * math.sin(t * 0.9))

def choc(c, t, instants, k=1.0, dur=0.45):
    """Secousse décroissante après chacun des instants donnés."""
    for ti in instants:
        dt = t - ti
        if 0 <= dt < dur:
            H1.secousse(c, (1 - dt / dur) ** 2 * k)

def bump(t, ti, dur=0.4):
    dt = t - ti
    return max(0.0, 1 - dt / dur) if dt >= 0 else 0.0

def poussiere(c, t, zone, n=40, col=(1, 0.95, 0.85), a=0.5, seed=0, vy=12):
    x0, y0, x1, y1 = zone; rnd = random.Random(seed)
    for _ in range(n):
        px = rnd.uniform(x0, x1) + 30 * math.sin(t * rnd.uniform(0.2, 0.5) + rnd.uniform(0, 6))
        py = (rnd.uniform(y0, y1) + t * rnd.uniform(-vy, vy)) % (y1 - y0) + y0
        r = rnd.uniform(1, 3.2); al = a * (0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + rnd.uniform(0, 6)))
        c.arc(px, py, r, 0, 2 * math.pi); c.set_source_rgba(*col, max(0, al)); c.fill()

def debris(c, x, y, dt, n=40, seed=0, force=1.0, col=(0.25, 0.24, 0.23), taille=(6, 26), g=1800):
    """Éclats (pierre, terre) projetés depuis (x, y), dt secondes après le choc."""
    if dt < 0 or dt > 2.5: return
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05); v = rnd.uniform(400, 1500) * force
        px = x + math.cos(a) * v * dt; py = y + math.sin(a) * v * dt + 0.5 * g * dt * dt
        r = rnd.uniform(*taille); rot = rnd.uniform(0, 6) + dt * rnd.uniform(-8, 8)
        c.save(); c.translate(px, py); c.rotate(rot)
        poly_ = [(r * math.cos(k * 2.1 + rnd.uniform(0, 0.6)), r * 0.7 * math.sin(k * 2.1)) for k in range(3)]
        RL.poly(c, poly_); g_ = rnd.uniform(0.7, 1.3); c.set_source_rgb(*[v_ * g_ for v_ in col]); c.fill(); c.restore()

def nuage_poussiere(c, x, y, dt, r0=200, col=(0.45, 0.45, 0.5), a=0.6, seed=0):
    if dt < 0: return
    rnd = random.Random(seed); k = 1 - math.exp(-dt * 2.5)
    for j in range(14):
        ang = rnd.uniform(math.pi, 2 * math.pi); d = r0 * k * rnd.uniform(0.4, 1.6)
        px, py = x + math.cos(ang) * d * 1.6, y + math.sin(ang) * d * 0.5
        rr = r0 * (0.4 + 0.9 * k) * rnd.uniform(0.6, 1.1)
        al = a * math.exp(-dt * 0.8)
        c.set_source(RL.grad_rad(c, px, py, 0, rr, [(0, (*col, al)), (1, (*col, 0))])); c.arc(px, py, rr, 0, 2 * math.pi); c.fill()

def sang_noir(c, x, y, dt, n=30, seed=0, force=1.0, dir_=(0, -1)):
    if dt < 0 or dt > 2: return
    rnd = random.Random(seed)
    a0 = math.atan2(dir_[1], dir_[0])
    for _ in range(n):
        a = a0 + rnd.uniform(-1.0, 1.0); v = rnd.uniform(300, 1300) * force
        px = x + math.cos(a) * v * dt; py = y + math.sin(a) * v * dt + 900 * dt * dt
        r = rnd.uniform(4, 14) * (1 - dt / 2)
        c.arc(px, py, r, 0, 2 * math.pi); c.set_source_rgba(0.03, 0.01, 0.02, 0.95); c.fill()

def flash(c, t, ti, col=(1, 1, 1), dur=0.18, a=0.9):
    k = bump(t, ti, dur)
    if k > 0: c.set_source_rgba(*col, a * k); c.paint()

def desaturer(c, k=1.0, teinte=(0.55, 0.62, 0.75)):
    """Temps arrêté : tout ce qui est déjà dessiné passe en gris bleuté."""
    if k <= 0: return
    c.save(); c.set_operator(cairo.OPERATOR_HSL_SATURATION); c.set_source_rgba(0.5, 0.5, 0.5, k); c.paint()
    c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*teinte, 0.35 * k); c.paint(); c.restore()

def degrade_vignette(c, col=(0, 0, 0), a=0.7, r0=500, r1=1250):
    c.set_source(RL.grad_rad(c, W / 2, H / 2, r0, r1, [(0, (*col, 0)), (1, (*col, a))])); c.paint()

SOMBRE = dict(cle=(0.42, 0.48, 0.65), fill=(0.03, 0.035, 0.06), rim=(0.6, 0.75, 1.0), rim_k=1.1)

def cadrer(c, z, px, py, sx, sy):
    """Caméra : le point (px, py) de la scène apparaît en (sx, sy) à l'écran, zoom z."""
    c.translate(sx, sy); c.scale(z, z); c.translate(-px, -py)

def poser_tile(c, surf, dx, dy=0.0):
    """Pose une couche horizontalement répétée (défilement continu)."""
    dx = dx % RL.CW
    for k in (-1, 0):
        c.save(); c.translate(dx + k * RL.CW, dy); c.set_source_surface(surf, -RL.M, -RL.M); c.paint(); c.restore()


# --------------------------------------------------------------------------- scènes
def bougie_tremble(c, t, a=0.12):
    """Vacillement chaud de la lumière des bougies sur toute l'image."""
    f = 0.5 + 0.5 * math.sin(t * 9) * math.sin(t * 5.3 + 1)
    c.set_source_rgba(0, 0, 0, a * f); c.paint()

def lueur_sous_porte(c, a, pieds=0.0, t=0.0):
    x0, y0, x1, y1 = CV.PORTE
    c.rectangle(x0, y1 - 14, x1 - x0, 14); c.set_source_rgba(1, 0.7, 0.35, a); c.fill()
    c.set_source(RL.grad_lin(c, 0, y1, 0, y1 + 260, [(0, (1, 0.6, 0.3, 0.35 * a)), (1, (1, 0.6, 0.3, 0))])); c.rectangle(x0 - 100, y1, x1 - x0 + 200, 260); c.fill()
    if pieds > 0:   # deux ombres de pieds qui coupent la lumière
        for xf in (480 + 4 * math.sin(t * 2), 600 + 4 * math.sin(t * 2 + 1)):
            c.rectangle(xf - 35, y1 - 14, 70, 14); c.set_source_rgba(0, 0, 0, pieds); c.fill()
            c.move_to(xf - 35, y1); c.line_to(xf - 70, y1 + 260); c.line_to(xf + 70, y1 + 260); c.line_to(xf + 35, y1); c.close_path()
            c.set_source_rgba(0, 0, 0, 0.5 * pieds); c.fill()

def sc_couloir(c, e):
    st, t = e["st"], e["t"]
    tremble(c, t, 0.6)
    cam(c, 1.02 + 0.05 * st, CV.VP[0], CV.VP[1])
    RL.poser(c, CV.couloir())
    poussiere(c, t, (100, 300, 980, 1700), 50, (1, 0.85, 0.6), 0.35, 2, 5)
    c.identity_matrix(); bougie_tremble(c, t)
    degrade_vignette(c, a=0.65)

def sc_dortoir(c, e):
    st, t = e["st"], e["t"]
    tremble(c, t, 0.5)
    cam(c, 1.04 + 0.03 * st, 540, 900)
    RL.poser(c, CV.dortoir())
    poussiere(c, t, (380, 400, 900, 1700), 40, (0.75, 0.85, 1), 0.4, 4, 4)
    c.identity_matrix()
    degrade_vignette(c, a=0.65)

def sc_porte(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, T_TOC, 0.7, 0.35); tremble(c, t, 0.5)
    z = 1.0 + 0.04 * st + (0.25 * ease(u) if k == 1 else 0)
    cam(c, z, 540, 1300 if k == 1 else 1000)
    RL.poser(c, CV.porte())
    a = ease(min(1, st / 1.2)) * (0.85 + 0.15 * math.sin(t * 7))
    lueur_sous_porte(c, a, ease((t - T_PIEDS) / 0.4) if t > T_PIEDS else 0.0, t)
    for ti in T_TOC:   # la porte vibre sous chaque coup
        dt = t - ti
        if 0 <= dt < 0.6:
            rnd = random.Random(int(ti * 100))
            for _ in range(14):
                x = rnd.uniform(300, 780); y = 260 + 900 * dt * dt * rnd.uniform(0.5, 1.5) + rnd.uniform(-10, 40)
                c.arc(x, y, rnd.uniform(1.5, 3), 0, 2 * math.pi); c.set_source_rgba(0.85, 0.8, 0.7, 0.6 * (1 - dt / 0.6)); c.fill()
    c.restore()
    degrade_vignette(c, a=0.7)

def sc_portrait(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_PHOTO], 0.5, 0.4); tremble(c, t, 0.4)
    cam(c, 1.05 + 0.5 * ease(u), 540, 800)
    RL.poser(c, CV.portrait())
    if t > T_PHOTO:   # sur la photo, ses yeux deviennent noirs et la bouche s'étire
        a = ease((t - T_PHOTO) / 0.15)
        for sgn in (-1, 1):
            c.save(); c.translate(540 + sgn * 26, 776); c.scale(1.3, 1.1); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0, 0, 0, a); c.fill()
            G.lueur(c, 540 + sgn * 26, 776, 14, CP.JAUNE, 0.6 * a)
        c.save(); c.translate(540, 870); c.scale(1, 1.8); c.arc(0, 0, 16 * a, 0, 2 * math.pi); c.restore(); c.set_source_rgba(0.03, 0.01, 0.01, a); c.fill()
        c.set_source_rgba(0.05, 0.04, 0.03, 0.35 * a); c.paint()
    c.restore()
    degrade_vignette(c, a=0.7)

def sc_doigts(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.6)
    x0, y0, x1, y1 = CV.PORTE
    cadrer(c, 2.3, 540, y1, 540, 820)
    RL.poser(c, CV.porte())
    lueur_sous_porte(c, 0.9, 0.0, t)
    CP.doigts_porte(c, 540, y1 - 4, 1.0, ease(u / 0.9), t)
    c.identity_matrix()
    degrade_vignette(c, a=0.75)

def sc_serrure(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_CLIC], 0.6, 0.4); tremble(c, t, 0.5)
    sx, sy = CV.SERRURE
    ouvre = ease((t - T_CLIC - 0.2) / 0.8) if t > T_CLIC + 0.2 else 0
    cadrer(c, 2.6 - 1.4 * ouvre, sx, sy, 540, 820)
    RL.poser(c, CV.porte())
    lueur_sous_porte(c, 0.9, 0.0, t)
    # le pêne tourne : plaque qui pivote
    a = -1.6 * ease((t - T_CLIC + 0.4) / 0.4) if t > T_CLIC - 0.4 else 0
    c.save(); c.translate(sx, sy - 10); c.rotate(a)
    c.rectangle(-8, -40, 16, 50); c.set_source_rgb(0.35, 0.3, 0.22); c.fill(); c.restore()
    if ouvre > 0:   # la porte s'entrouvre : noir, deux yeux jaunes
        x0, y0, x1, y1 = CV.PORTE
        g = (x1 - x0) * 0.22 * ouvre
        c.rectangle(x1 - g, y0, g, y1 - y0); c.set_source_rgb(0.0, 0.0, 0.0); c.fill()
        for sgn in (-1, 1):
            G.lueur(c, x1 - g / 2 + sgn * 18, 560, 30, CP.JAUNE, 0.5 * ouvre)
            c.arc(x1 - g / 2 + sgn * 18, 560, 4, 0, 2 * math.pi); c.set_source_rgba(1, 0.95, 0.6, ouvre); c.fill()
    c.restore()
    degrade_vignette(c, a=0.7)

def sc_nonne(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_CRI1], 1.2, 0.6); tremble(c, t, 0.7)
    x0, y0, x1, y1 = CV.PORTE
    if k == 0:   # dans l'encadrement, elle avance en flottant
        cam(c, 1.15 + 0.15 * u, 540, 900)
        RL.poser(c, CV.porte())
        c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source_rgb(0, 0, 0); c.fill()
        CP.nonne(c, 540, y1 + 40 + 120 * u, 0.75 + 0.2 * u, t, bras=0.3 * u, **NUIT)
    else:        # la tête se penche à un angle impossible... puis elle hurle
        pen = 1.25 * ease((t - T_PENCHE) / 0.6) if t > T_PENCHE else 0.0
        cri = ease((t - T_CRI1) / 0.15) if t > T_CRI1 else 0.0
        c.set_source_rgb(0, 0, 0); c.paint()
        cadrer(c, 1.5 + 0.25 * u, 540 + 140 * pen / 1.25, 760 + 60 * pen / 1.25, 540, 700)
        CP.nonne(c, 540, 1950, 1.0, t, penche=pen * (1 - 0.6 * cri), cri=cri, bras=0.6 * cri, **NUIT)
    c.restore()
    degrade_vignette(c, a=0.7)

def _fille_yeux(c, t, x, y, s, rot):
    """Une pensionnaire endormie… les yeux grands ouverts (couchée sur l'oreiller)."""
    c.save(); c.translate(x, y); c.rotate(rot)
    PR.eclairer_perso(c, lambda cc: (cc.scale(s, s), PR.fille(cc, t=5.0, regard=(0.0, 0.0), cligne=False, peur=0.0)),
                      -300 * s, -330 * s, 600 * s, 800 * s, cle=(0.55, 0.65, 0.95), cote=1, fill=(0.05, 0.06, 0.1), rim=(0.6, 0.7, 1), rim_k=0.8, ombre=0.85)
    for sgn in (-1, 1):   # pupilles minuscules, fixes
        c.arc(sgn * 48 * s, -10 * s, 5 * s, 0, 2 * math.pi); c.set_source_rgb(0, 0, 0); c.fill()
    c.restore()

def sc_yeux(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_HURLE], 0.8, 0.5); tremble(c, t, 0.8)
    c.set_source_rgb(0.03, 0.035, 0.05); c.paint()
    # oreiller, puis la fille, puis la couverture
    cam(c, 1.0 + 0.25 * ease(u), 540, 800)
    c.save(); c.translate(560, 800); c.scale(2.6, 1.2); c.arc(0, 0, 230, 0, 2 * math.pi); c.restore()
    c.set_source(RL.grad_rad(c, 520, 760, 50, 600, [(0, (0.55, 0.58, 0.68)), (1, (0.12, 0.13, 0.17))])); c.fill()
    _fille_yeux(c, t, 540, 820, 1.25, -1.45)
    c.move_to(-100, 1150); c.curve_to(300, 1050, 800, 1080, 1200, 1150); c.line_to(1200, 2100); c.line_to(-100, 2100); c.close_path()
    c.set_source(RL.grad_lin(c, 0, 1050, 0, 1900, [(0, (0.3, 0.32, 0.4)), (1, (0.06, 0.06, 0.09))])); c.fill()
    for k in range(6):
        c.move_to(-50 + k * 220, 1130); c.curve_to(k * 220, 1400, -60 + k * 230, 1700, k * 220, 2000); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(8); c.stroke()
    c.restore()
    c.set_source(RL.grad_lin(c, 0, 0, 1080, 0, [(0, (0.4, 0.5, 0.9, 0.12)), (1, (0, 0, 0, 0))])); c.paint()
    degrade_vignette(c, a=0.7)

def sc_traine(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save()
    # tu es traîné sur le dos dans le couloir : la caméra glisse, secouée ; elle flotte à reculons devant toi
    c.translate(10 * math.sin(t * 17), 8 * math.sin(t * 23))
    c.translate(540, 960); c.rotate(0.06 * math.sin(t * 3)); c.translate(-540, -960)
    cam(c, 1.05 + 0.35 * u, CV.VP[0], CV.VP[1])
    RL.poser(c, CV.couloir())
    c.identity_matrix()
    CP.nonne(c, 560, 2150, 1.05, t, bras=0.25, flotte=False, **BOUGIE)
    c.restore()
    bougie_tremble(c, t, 0.15)
    degrade_vignette(c, a=0.7)

def sc_autel(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.5)
    # la pierre de l'autel, de près : des noms gravés… le dernier se grave tout seul
    c.set_source(RL.grad_rad(c, 540, 800, 100, 1200, [(0, (0.42, 0.4, 0.37)), (1, (0.1, 0.095, 0.09))])); c.paint()
    rnd = random.Random(3)
    for _ in range(400):
        c.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 5), 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, rnd.uniform(0.05, 0.2)); c.fill()
    cam(c, 1.0 + 0.12 * ease(u), 540, 900)
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    noms = ("AGNÈS · 1953", "CLAIRE · 1971", "MATHILDE · 1988", "LÉA · 2006")
    for i, n in enumerate(noms):
        c.set_font_size(66); ex = c.text_extents(n); x = 540 - ex.width / 2 - ex.x_bearing; y = 380 + i * 130
        c.move_to(x + 3, y + 3); c.text_path(n); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
        c.move_to(x, y); c.text_path(n); c.set_source_rgba(0.05, 0.04, 0.03, 0.85); c.fill()
        c.move_to(x - 20, y - 22); c.line_to(x + ex.width + 20, y - 18); c.set_source_rgba(0.05, 0.04, 0.03, 0.7); c.set_line_width(5); c.stroke()   # barré
    # « TOI » qui se grave, lettre par lettre, avec poussière
    p = ease((u - 0.25) / 0.5) if u > 0.25 else 0
    txt = "TOI"
    c.set_font_size(190); ex = c.text_extents(txt); x = 540 - ex.width / 2 - ex.x_bearing; y = 1120
    c.save(); c.rectangle(x - 10, y - 220, (ex.width + 20) * p, 260); c.clip()
    c.move_to(x + 5, y + 5); c.text_path(txt); c.set_source_rgba(1, 1, 1, 0.15); c.fill()
    c.move_to(x, y); c.text_path(txt); c.set_source_rgba(0.35, 0.02, 0.02, 0.95); c.fill()
    c.restore()
    if 0 < p < 1:
        poussiere(c, t * 4, (x + (ex.width) * p - 40, y - 200, x + ex.width * p + 40, y + 20), 30, (0.7, 0.68, 0.62), 0.9, 6, 60)
    c.identity_matrix()
    flammes_bord = 0.12 + 0.06 * math.sin(t * 9)
    c.set_source(RL.grad_lin(c, 0, 0, 0, H, [(0, (1, 0.6, 0.3, flammes_bord)), (1, (0, 0, 0, 0))])); c.paint()
    degrade_vignette(c, a=0.75)

def sc_couteau(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_LEVE], 0.4, 0.4); tremble(c, t, 0.8)
    # vu de l'autel où tu es allongé : elle se dresse au-dessus de toi, couteau levé, la rosace derrière
    cadrer(c, 1.0, 540, 800, 540, 900)
    RL.poser(c, CV.chapelle(), 0, 180, 1.0)
    CV.flammes_cierges(c, t)
    lev = ease((t - T_LEVE) / 0.5) if t > T_LEVE else 0.0
    CP.nonne(c, 540, 2000, 1.05, t, couteau=max(0.01, lev), cri=0.15 * lev, flotte=False, **BOUGIE)
    c.restore()
    bougie_tremble(c, t, 0.12)
    degrade_vignette(c, a=0.7)

def sc_nouveau(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_LACHE], 0.6, 0.4); tremble(c, t, 0.5)
    # au bout du couloir, contre-jour : le nouveau
    cam(c, 1.0 + 0.1 * u, CV.VP[0], CV.VP[1])
    RL.poser(c, CV.couloir())
    c.identity_matrix()
    c.set_source(RL.grad_rad(c, 540, 1000, 50, 700, [(0, (0.6, 0.7, 1, 0.25)), (1, (0.6, 0.7, 1, 0))])); c.paint()
    CP.garcon(c, 540, 1850, 0.95 + 0.08 * u, t, regard=0.0, cle=(0.35, 0.4, 0.6), fill=(0.03, 0.035, 0.06), rim=(0.7, 0.8, 1.0), rim_k=1.6)
    c.restore()
    bougie_tremble(c, t, 0.1)
    degrade_vignette(c, a=0.65)

def sc_sceau(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.5)
    c.set_source_rgb(0.02, 0.02, 0.03); c.paint()
    # gros plan sur son bras bandé : les sceaux rougeoient, quelque chose pousse dessous
    s = 3.0
    cadrer(c, 1.0, 540 + (180 - 400) * s, 1850 - (1600 - 1000 - 40) * s, 540 + 120 * ease(u), 900)
    CP.garcon(c, 540, 1850, s, t, **BOUGIE)
    c.identity_matrix()
    pulse = 0.5 + 0.5 * math.sin(t * 6)
    G.lueur(c, 540 + 120 * ease(u), 900, 260, CP.ROUGE, 0.25 + 0.2 * pulse * ease(u))
    degrade_vignette(c, a=0.7)

def sc_choix(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.6)
    c.set_source_rgb(0.02, 0.02, 0.03); c.paint()
    if k == 0:   # son visage : il hésite
        s = 2.6
        cadrer(c, 1.0 + 0.05 * u, 540, 1850 - (1600 - 300 - 40) * s, 540, 700)
        CP.garcon(c, 540, 1850, s, t, regard=-0.4, **BOUGIE)
    else:        # le couteau au-dessus de toi qui commence à descendre… « fais-le »
        p = ease((u - 0.5) / 0.5) if u > 0.5 else 0
        cadrer(c, 1.6 + 0.4 * p, 540, 500, 540, 760)
        RL.poser(c, CV.chapelle(), 0, 180, 1.0)
        CV.flammes_cierges(c, t)
        CP.nonne(c, 540, 2050 + 120 * p, 1.15, t, couteau=1.0 - 0.4 * p, cri=0.15 + 0.6 * p, flotte=False, **BOUGIE)
    c.identity_matrix()
    bougie_tremble(c, t, 0.1)
    degrade_vignette(c, a=0.7)

def sc_eveil(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_ARRACHE, T_YEUX2], 1.0, 0.6); tremble(c, t, 0.9)
    RL.poser(c, CV.chapelle(), 0, 0, 1.15)
    CV.flammes_cierges(c, t, 0.6)
    c.set_source_rgba(0, 0, 0, 0.45); c.paint()
    if k == 0:   # les bandages tombent, les marques envahissent la peau, les flammes noires naissent
        m = ease((t - T_ARRACHE) / 1.4) if t > T_ARRACHE else 0
        cam(c, 1.1 + 0.15 * u, 540, 900)
        CP.garcon(c, 540, 1900, 1.05, t, marques=m, flammes=m, **BOUGIE)
        dt = t - T_ARRACHE
        if dt > 0:   # lambeaux de bandages qui s'envolent
            rnd = random.Random(7)
            for j in range(10):
                x = 360 + rnd.uniform(-40, 40) + dt * rnd.uniform(-400, 400); y = 800 - dt * rnd.uniform(200, 600) + 300 * dt * dt
                c.save(); c.translate(x, y); c.rotate(dt * rnd.uniform(-6, 6) + j)
                c.rectangle(-40, -8, 80, 16); c.set_source_rgba(0.85, 0.82, 0.72, max(0, 1 - dt / 2)); c.fill(); c.restore()
    else:        # gros plan : deux autres yeux s'ouvrent sous les siens
        y2 = ease((t - T_YEUX2) / 0.3) if t > T_YEUX2 else 0
        s = 2.6
        cadrer(c, 1.0 + 0.1 * u, 540, 1900 - (1600 - 320 - 40) * s, 540, 720)
        CP.garcon(c, 540, 1900, s, t, marques=1.0, yeux2=max(0.01, y2) if y2 > 0 else 0.0, flammes=1.0, **BOUGIE)
    c.restore()
    if k == 1: flash(c, t, T_YEUX2, (1, 0.2, 0.15), 0.25, 0.6)
    degrade_vignette(c, (0.15, 0, 0), 0.7)

def sc_duel(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_CRI2] + T_BANCS, 1.0, 0.45); tremble(c, t, 0.8)
    cam(c, 1.05, 540, 1000)
    RL.poser(c, CV.chapelle())
    CV.flammes_cierges(c, t, 0.5 if t > T_CRI2 else 1.0)
    c.set_source_rgba(0, 0, 0, 0.25); c.paint()
    cri = ease((t - T_CRI2) / 0.15) if t > T_CRI2 else 0
    CP.nonne(c, 300, 1500, 0.62, t, cri=cri, bras=0.8 * cri, **BOUGIE)
    CP.garcon(c, 800, 1780, 0.66, t, marques=1, yeux2=1, flammes=1, demon=0.4, sourire=0.3, flip=True, **BOUGIE)
    for j, tb in enumerate(T_BANCS):   # bancs arrachés qui volent vers lui… et se brisent
        dt = t - tb + 0.35
        if 0 < dt < 0.9:
            p = min(1, dt / 0.35)
            x = 300 + 450 * p; y = 1300 - 300 * math.sin(p * math.pi) + 80 * j
            c.save(); c.translate(x, y); c.rotate(dt * 9 + j)
            c.rectangle(-170, -22, 340, 44); c.set_source_rgb(0.22, 0.13, 0.07); c.fill()
            c.rectangle(-170, -60, 340, 18); c.set_source_rgb(0.28, 0.16, 0.08); c.fill(); c.restore()
            if p >= 1: debris(c, 760, y, dt - 0.35, 25, 10 + j, 0.6, (0.25, 0.15, 0.08), (6, 20))
    c.restore()
    degrade_vignette(c, a=0.6)

def sc_perce(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_PERCE], 1.3, 0.5); tremble(c, t, 0.8)
    c.set_source_rgb(0.02, 0.015, 0.02); c.paint()
    s = 1.9
    cadrer(c, 1.0, 540, 1900 - (1600 - 520) * s, 540, 860)
    sou = ease((t - T_PERCE - 0.5) / 0.6) if t > T_PERCE + 0.5 else 0
    CP.garcon(c, 540, 1900, s, t, marques=1, yeux2=1, flammes=1, sourire=sou, **BOUGIE)
    c.identity_matrix()
    if t > T_PERCE - 0.12:   # le couteau, planté dans l'épaule
        p = min(1, (t - T_PERCE + 0.12) / 0.12)
        sx, sy = 870, 1000
        c.save(); c.translate(sx + 300 * (1 - p), sy - 300 * (1 - p)); c.rotate(0.6)
        c.rectangle(-26, -260, 52, 220); c.set_source_rgb(0.14, 0.09, 0.05); c.fill()
        c.move_to(-30, -40); c.line_to(30, -40); c.line_to(10, 160 * (1 - p) + 40); c.line_to(-30, -40); c.close_path()
        c.set_source(RL.grad_lin(c, -30, 0, 30, 0, [(0, (0.45, 0.47, 0.5)), (0.5, (0.9, 0.92, 0.95)), (1, (0.35, 0.37, 0.4))])); c.fill()
        c.restore()
        # sa main grise qui tient le manche
        CP._doigts(c, sx + 300 * (1 - p) + 120, sy - 300 * (1 - p) - 150, math.pi + 0.3, 110, 16, 4, 0.18, 1.2)
        sang_noir(c, sx, sy, t - T_PERCE, 30, 4, 0.6, (1, 0.2))
    c.restore()
    degrade_vignette(c, (0.12, 0, 0), 0.65)

def sc_saisit(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); choc(c, t, [T_SAISIT], 1.4, 0.6); tremble(c, t, 0.9)
    RL.poser(c, CV.chapelle(), 0, 100, 1.2)
    c.set_source_rgba(0, 0, 0, 0.5); c.paint()
    lev = ease((t - T_SAISIT) / 0.7) if t > T_SAISIT else 0
    cadrer(c, 1.0, 540, 560, 540, 700 - 120 * lev)
    CP.nonne(c, 540, 2400 - 200 * lev, 1.25, t, cri=0.4 + 0.6 * lev, bras=0.4 + 0.6 * lev, flotte=False, **BOUGIE)
    if t > T_SAISIT - 0.25:   # la main noire du démon, griffes autour de sa gorge
        p = min(1, (t - T_SAISIT + 0.25) / 0.25)
        gx, gy = 540, 1290 - 200 * lev
        hx = 1300 - (1300 - gx - 60) * p
        c.move_to(1400, gy + 300); c.curve_to(1200, gy + 200, hx + 200, gy + 60, hx + 60, gy)
        c.set_source_rgb(0.02, 0.0, 0.02); c.set_line_width(150); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for k in range(5):
            a = math.pi + (k - 2) * 0.32
            c.move_to(hx + 60, gy); c.curve_to(hx + 60 + 120 * math.cos(a), gy + 120 * math.sin(a), hx + 60 + 220 * math.cos(a + 0.6 * p), gy + 220 * math.sin(a + 0.6 * p),
                                             hx + 60 + 250 * math.cos(a + 1.0 * p), gy + 250 * math.sin(a + 1.0 * p))
            c.set_source_rgb(0.02, 0.0, 0.02); c.set_line_width(34 - 3 * abs(k - 2)); c.stroke()
        G.lueur(c, hx, gy, 400, CP.ROUGE, 0.3 * p)
    c.restore()
    degrade_vignette(c, (0.1, 0, 0), 0.65)

def sc_victoire(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); tremble(c, t, 0.6)
    cam(c, 1.08 + 0.04 * u, 540, 1000)
    RL.poser(c, CV.chapelle())
    CV.flammes_cierges(c, t, 0.4)
    c.set_source_rgba(0, 0, 0, 0.3); c.paint()
    cd = ease((t - T_CENDRES) / 2.4) if t > T_CENDRES else 0
    CP.nonne(c, 380, 1550, 0.62, t, cri=1.0, bras=1.0, cendres=max(0.001, cd), **BOUGIE)
    CP.garcon(c, 800, 1860, 0.85, t, marques=1, yeux2=1, flammes=1, demon=1.0, sourire=0.6, flip=True, **BOUGIE)
    c.restore()
    degrade_vignette(c, (0.1, 0, 0), 0.6)

def sc_fin(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.5)
    c.set_source_rgb(0.015, 0.01, 0.015); c.paint()
    s = 2.2 + (0.6 * ease(u) if k == 1 else 0.15 * u)
    cadrer(c, 1.0, 540, 1900 - (1600 - 320 - 40) * s, 540, 760)
    CP.garcon(c, 540, 1900, s, t, marques=1, yeux2=1, flammes=0.6, sourire=(0.25 if k == 0 else 0.4 + 0.6 * ease(u / 0.6)), regard=0.0,
              cle=(0.8, 0.45, 0.35), fill=(0.05, 0.02, 0.03), rim=(1, 0.3, 0.25), rim_k=1.2)
    c.identity_matrix()
    degrade_vignette(c, (0.1, 0, 0), 0.75)

def sc_noir(c, tf):
    """Après la dernière phrase : il ne reste que ses quatre yeux rouges dans le noir… qui s'éteignent un à un."""
    c.set_source_rgb(0, 0, 0); c.paint()
    yeux = ((-50, 0), (50, 0), (-62, 70), (62, 70))
    for i, (dx, dy) in enumerate(yeux):
        a = 1.0 if tf < 0.8 + i * 0.3 else max(0, 1 - (tf - 0.8 - i * 0.3) / 0.15)
        G.lueur(c, 540 + dx * 1.4, 800 + dy * 1.4, 50, CP.ROUGE, 0.5 * a)
        c.arc(540 + dx * 1.4, 800 + dy * 1.4, 9, 0, 2 * math.pi); c.set_source_rgba(1, 0.4, 0.3, a); c.fill()

SCENES = {
    "couloir": sc_couloir, "dortoir": sc_dortoir, "porte": sc_porte, "portrait": sc_portrait, "doigts": sc_doigts, "serrure": sc_serrure,
    "nonne": sc_nonne, "yeux": sc_yeux, "traine": sc_traine, "autel": sc_autel, "couteau": sc_couteau, "nouveau": sc_nouveau,
    "sceau": sc_sceau, "choix": sc_choix, "eveil": sc_eveil, "duel": sc_duel, "perce": sc_perce, "saisit": sc_saisit,
    "victoire": sc_victoire, "fin": sc_fin,
    "rev_nonne": lambda c, e: H1.sc_revelation(c, e, CP.carte_nonne, (1, 0.9, 0.6), (0.8, 0.6, 0.15), "LA SŒUR DAMNÉE", "sang"),
    "rev_garcon": lambda c, e: H1.sc_revelation(c, e, CP.carte_garcon, (1, 0.6, 0.6), (0.85, 0.1, 0.12), "LE RÉCEPTACLE", "sang"),
}

def beat_at(th):
    for b in BEATS:
        if b["t0"] <= th < b["t0"] + b["d"]: return b
    return None

def frame(c, th):
    b = beat_at(th)
    if b is None:
        sc_noir(c, th - BEATS[-1]["t0"] - BEATS[-1]["d"]); return
    bt = th - b["t0"]
    e = dict(b, bt=bt, u=bt / b["d"], st=th - b["s0"], t=th)
    c.save(); SCENES[b["sc"]](c, e); c.restore()
    avant_plan(c, b, e)
    if th < 0.5:
        c.set_source_rgba(0, 0, 0, 1 - th / 0.5); c.paint()
    if not b["op"].get("rev"):
        H1.sous_titre(c, b, bt)

def avant_plan(c, b, e):
    """Objets flous tout près de l'objectif (profondeur)."""
    sc, st, t = b["sc"], e["st"], e["t"]
    if sc in ("dortoir",):
        x = -30 + 30 * st   # montant de lit en fer au premier plan
        H1._flou_trait(c, [(x, -100), (x + 10, H + 100)], 70, (0.01, 0.01, 0.015), 0.9)
    elif sc in ("duel", "victoire", "eveil"):
        x = 1040 + 15 * math.sin(t * 0.4)   # pilier au premier plan
        H1._flou_trait(c, [(x, -100), (x + 10, H + 100)], 110, (0.01, 0.008, 0.01), 0.9)


# --------------------------------------------------------------------------- transitions et pellicule
TYPES_TRANS = ("whip", "zoom", "glitch", "whip", "flash", "zoom")
_scs = []
for b_ in BEATS:
    if b_["k"] == 0 and not b_["op"].get("rev"): _scs.append(b_["sc"])
TRANS = {sc_: TYPES_TRANS[i % len(TYPES_TRANS)] for i, sc_ in enumerate(_scs)}
TRANS.update({"dortoir": "zoom", "porte": "zoom", "portrait": "glitch", "doigts": "zoom", "serrure": "zoom", "nonne": "glitch", "yeux": "flash",
              "traine": "whip", "autel": "zoom", "couteau": "glitch", "nouveau": "flash", "sceau": "zoom", "choix": "zoom", "eveil": "flash",
              "duel": "whip", "perce": "glitch", "saisit": "whip", "victoire": "flash", "fin": "zoom"})
TRANS_D = 0.24

def fx_post(arr, th):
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
    # grain photo léger (pas de rayures : rendu plus réaliste que la pellicule)
    rng = np.random.default_rng(int(th * FPS) + 7)
    f = 1 + 0.02 * (rng.random() - 0.5)
    if abs(f - 1) > 0.006:
        arr[..., :3] = np.clip(arr[..., :3] * f, 0, 255).astype(np.uint8)


def post_reel(arr, fi, t):
    """Post-traitement de l'histoire : bloom discret, vignettage, grain fin, aberration sur les chocs."""
    img = arr[..., :3].astype(np.float32)
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - 205, 0, None) * 0.9
    img += cv2.resize(cv2.GaussianBlur(br, (0, 0), 10), (W, H))
    img = img * (0.25 + 0.75 * R._VIG) + R._GRAIN[fi % len(R._GRAIN)] * 0.7
    k = int(round(9 * min(1.0, R.impact(t))))
    if k:
        img[..., 2] = np.roll(img[..., 2], k, axis=1); img[..., 0] = np.roll(img[..., 0], -k, axis=1)
    arr[..., :3] = np.clip(img, 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------- son
def sons(sr=44100):
    n = int((DUREE + 0.5) * sr); a = np.zeros((n, 2), np.float32)
    def add(t0, sig, g=1.0, pan=0.0):
        i = int(max(t0, 0) * sr); j = int(max(-t0, 0) * sr); sig = sig[j:]
        m = min(len(sig), n - i)
        if m <= 0: return
        a[i:i + m, 0] += sig[:m] * g * (1 - max(pan, 0)); a[i:i + m, 1] += sig[:m] * g * (1 + min(pan, 0))
    S, P = R._son, R._pitch
    def part(sig, t0, t1, fondu=0.3):
        x = sig[int(t0 * sr):int(t1 * sr)].copy(); f = int(fondu * sr)
        if len(x) > 2 * f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        return x
    def boucle(sig, t0, t1, g, pan=0.0, fondu=0.4):
        x = t0
        while x < t1:
            seg = part(sig, 0, min(len(sig) / sr, t1 - x + 0.05), min(fondu, (t1 - x) / 3)); add(x, seg, g, pan); x += len(sig) / sr - 0.3
    wh = S(683096)
    # nappe d'angoisse et horloge du couvent
    boucle(S(457046), 0, at("eveil0"), 0.6)
    boucle(S(188033), at("dortoir0"), at("porte0") + 0.3, 0.45)
    add(at("couloir0") + 0.6, S(361470), 0.3, 0.4)
    # trois coups
    for ti in T_TOC:
        add(ti - 0.03, part(S(629987), 0, 0.6, 0.02), 1.4); add(ti, R.AMB.sub(0.5, f0=60, f1=35), 0.5)
    add(at("porte1") + 0.15, P(S(234044), 1.05), 0.9, -0.2)     # chuchotement derrière la porte
    # la photo
    add(T_PHOTO - 0.12, P(S(169727), 1.3), 0.8); add(T_PHOTO, R.AMB.sub(1.0, f0=60, f1=30), 0.6)
    # les doigts : tissu, craquements d'os
    add(at("doigts0") + 0.2, P(S(445987), 1.2), 0.6); add(at("doigts0") + 0.1, R.AMB.montee(1.8, seed=2), 0.3)
    # la serrure
    add(T_CLIC - 0.05, P(part(S(257958), 0, 0.5, 0.02), 0.6), 1.2); add(T_CLIC + 0.3, P(S(181773), 0.45), 0.5)
    # révélations
    for key in ("rev_nonne0", "rev_garcon0"):
        add(at(key) - 0.105, S(157245), 0.9); add(at(key), R.AMB.sub(), 0.8)
        add(at(key) - 1.748, S(648534), 0.8); add(at(key) - 0.294, S(475094), 0.5)
        add(at(key) - 1.2, R.AMB.montee(1.2, seed=3), 0.25)
    # elle penche la tête (os qui craquent), puis hurle
    add(T_PENCHE, P(S(445987), 0.9), 0.9)
    add(T_CRI1 - 0.05, P(part(S(449439), 0.2, 2.2), 1.3), 1.2); add(T_CRI1 - 0.105, S(222517), 0.8); add(T_CRI1, R.AMB.sub(1.2, f0=50, f1=25), 0.8)
    # tu hurles, personne ne bouge ; cœur
    add(T_HURLE, R.AMB.inverse(S(475094), dur=0.4), 0.4)
    x = at("yeux0") + 0.3
    while x < at("autel0"):
        add(x - 0.173, S(22440), 0.75); x += 0.5
    # traînée sur le sol
    add(at("traine0"), P(part(S(93346), 0, 2.4), 0.5), 0.9); add(at("traine0") + 0.3, P(S(234044), 0.8), 0.5, 0.3)
    # gravure de ton nom
    add(at("autel0", 0.25), P(part(S(181773), 0, 1.4), 1.3), 0.8)
    # le couteau se lève
    add(T_LEVE - 0.1, P(S(245646), 2.4), 0.5); add(T_LEVE, R.AMB.montee(1.0, seed=6), 0.4)
    # « Lâche-la. »
    add(T_LACHE - 0.105, S(222517), 0.9); add(T_LACHE, R.AMB.sub(1.0, f0=55, f1=30), 0.6)
    # le sceau qui pulse
    for j in range(4): add(at("sceau0") + 0.2 + j * 0.55 - 0.173, P(S(22440), 0.8), 0.9)
    add(at("choix1", 0.5), R.AMB.montee(1.2, seed=8), 0.5)
    # l'éveil : bandages arrachés, flammes noires, voix démoniaque
    add(T_ARRACHE - 0.086, P(S(507756), 0.9), 1.3); add(T_ARRACHE + 0.1, P(S(260554), 0.6), 1.0)
    boucle(P(S(260554), 0.5), T_ARRACHE + 0.6, at("fin0"), 0.4)
    add(T_ARRACHE + 0.3, P(S(234044), 0.55), 0.8)
    add(T_YEUX2 - 0.105, S(157245), 1.0); add(T_YEUX2, R.AMB.sub(1.6, f0=45, f1=22), 1.0); add(T_YEUX2, P(S(445987), 0.8), 0.6)
    # duel
    add(T_CRI2 - 0.05, P(part(S(449439), 0.2, 2.6), 1.35), 1.3); add(T_CRI2, P(S(558969), 0.8), 0.7)
    for j, tb in enumerate(T_BANCS):
        add(tb - 0.35, P(wh, 1.2), 0.6, 0.3 * (j - 1)); add(tb - 0.105, S(157245), 0.8); add(tb, P(S(558969), 0.6), 0.7)
    add(T_PERCE - 0.05, S(323526), 1.2); add(T_PERCE, R.AMB.sub(0.8, f0=60, f1=30), 0.7)
    add(T_PERCE + 0.6, P(S(234044), 0.5), 0.8)                    # il rit
    add(T_SAISIT - 0.25, P(wh, 0.8), 0.8); add(T_SAISIT - 0.105, S(157245), 1.0); add(T_SAISIT, P(S(445987), 0.7), 1.0)
    add(T_SAISIT + 0.1, P(part(S(449439), 0.2, 2.0), 1.5), 0.9)
    # cendres
    add(T_CENDRES, P(S(260554), 0.8), 1.0); add(T_CENDRES + 0.1, R.AMB.inverse(S(475094), dur=1.2), 0.6)
    add(T_CENDRES + 0.4, P(part(S(449439), 1.0, 3.0), 1.6), 0.5)
    # la fin : grave, chuchotement démoniaque
    add(at("fin0"), R.AMB.sub(2.5, f0=50, f1=30), 0.6)
    add(at("fin1") - 0.2, P(S(234044), 0.5), 0.7)
    tf = BEATS[-1]["t0"] + BEATS[-1]["d"]
    add(tf + 0.1, P(S(234044), 0.45), 0.8); add(tf + 1.9 - 0.105, S(157245), 0.9); add(tf + 1.9, R.AMB.sub(2.0, f0=50, f1=25), 0.9)
    # souffles de transition
    for b_ in BEATS:
        if b_["k"] == 0 and b_["i"] > 0 and not b_["op"].get("rev"):
            typ = TRANS.get(b_["sc"], "whip")
            if typ == "glitch": add(b_["t0"] - 0.05, P(S(245646), 1.6), 0.25)
            elif typ == "flash": add(b_["t0"] - 0.1, P(S(648534)[int(1.5 * sr):], 1.2), 0.35)
            else: add(b_["t0"] + 0.05 - 0.687, P(wh, 1.15 if typ == "zoom" else 1.0), 0.7, 0.3 if b_["i"] % 2 else -0.3)
    return a


def audio_complet(path, cb, cr):
    sr = 44100
    tmp = path + ".roue.wav"; R.sfx(tmp, cb, cr)
    w = wave.open(tmp); roue = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    os.remove(tmp)
    h = sons(sr)
    off = int(R.DUR * sr)
    a = np.zeros((off + len(h), 2), np.float32); a[:len(roue)] += roue * 0.9
    wh = R._son(683096); i = off - int(0.687 * sr); a[i:i + len(wh)] += wh[:, None] * 1.6
    hr = h.copy()
    n_ir = int(1.4 * sr); rng = np.random.default_rng(5)
    env = np.exp(-np.arange(n_ir) / sr * 4.5).astype(np.float32)
    L = 1 << int(np.ceil(np.log2(len(hr) + n_ir)))
    for ch in range(2):
        ir = rng.normal(0, 1, n_ir).astype(np.float32) * env; ir /= np.sqrt((ir ** 2).sum())
        hr[:, ch] += 0.16 * np.fft.irfft(np.fft.rfft(h[:, ch], L) * np.fft.rfft(ir, L), L)[:len(h)].astype(np.float32)
    hr /= max(1e-6, np.abs(hr).max())
    a[off:] += np.tanh(hr * 1.6) / np.tanh(1.6) * 0.9
    if VOIX:
        a = mix_voix(a, sr)
    fin = int(0.6 * sr); a[-fin:] *= np.linspace(1, 0, fin)[:, None]
    a /= max(1e-6, np.abs(a).max()) / 0.95
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())


def mix_voix(a, sr):
    """Voix off (intro sur la roue + histoire), chaîne Bishop/Euphoria, bruitages baissés sous la voix."""
    v = np.zeros(len(a), np.float32)
    def pose(t0, sig):
        i = int(t0 * sr); n = min(len(sig), len(v) - i); v[i:i + n] += sig[:n]
    for k, t0 in H1.T_INTRO.items():
        pose(t0 if t0 is not None else R.T_IMPACT + 0.4, VOIX[k])
    for b in BEATS:
        pose(R.DUR + b["t0"] + b["v0"], VOIX[f"s{b['i']}"])
    d = "/tmp/claude-0/s/139923027966/scratchpad/voix/couvent"; os.makedirs(d, exist_ok=True)
    tmp_in, tmp_out = d + "/_pv.wav", d + "/_pv2.wav"
    with wave.open(tmp_in, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_in, "-af", H1.CHAINE, "-ar", str(sr), tmp_out], check=True)
    w = wave.open(tmp_out); vt = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    vt = np.pad(vt, (0, max(0, len(a) - len(vt))))[:len(a)]
    env = np.convolve(np.abs(vt), np.ones(int(0.05 * sr)) / int(0.05 * sr), mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.12 * sr)) / int(0.12 * sr), mode="same")
    a = a / max(1e-6, np.abs(a).max()) * 0.42 * duck[:, None] + vt[:, None]
    return np.tanh(a * 1.15) / np.tanh(1.15)


# --------------------------------------------------------------------------- rendu
TOTAL = R.DUR + DUREE

def frame_total(c, t, cb, cr):
    if t < R.DUR: R.frame(c, t, cb, cr)
    else: frame(c, t - R.DUR)

def _segment(args):
    out, f0, f1, cb, cr = args
    R.IMPACTS = tuple(_IMP) + tuple(R.DUR + x for x in IMPACTS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-maxrate", "14M", "-bufsize", "28M", out],
                          stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for fi in range(f0, f1):
        t = fi / FPS
        c.save(); c.set_source_rgb(0, 0, 0); c.paint(); frame_total(c, t, cb, cr); c.restore(); surf.flush()
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
        if t >= R.DUR: fx_post(arr, t - R.DUR); post_reel(arr, fi, t)
        else: R.post(arr, fi, t)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait()
    return out

def render(out, cb=B_RECEPTACLE, cr=R_SOEUR, nproc=4):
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
    out = sys.argv[1] if len(sys.argv) > 1 else "histoire_couvent.mp4"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print(f"roue {R.DUR:.1f} s + histoire {DUREE:.1f} s = {TOTAL:.1f} s")
    render(out, B_RECEPTACLE, R_SOEUR, n); print("ok ->", out)
