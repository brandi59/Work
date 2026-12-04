"""Histoire après la roue : « La Pleureuse contre La Poupée Cousue » — décors réalistes.

Version « combat » : la Poupée Cousue veut te tuer, la Pleureuse arrive et la combat. Voix off : voix_combat.json. Décors : reel.py,
chambre_reel.py, exterieurs_reel.py ; personnages : poupee.py, personnages_reel.py.

Usage : python3 histoire_poupee.py <sortie.mp4> [nb_processus]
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
import ambiance as AMB
import cartes
import decors as D
import reel as RL
import chambre_reel as CR
import exterieurs_reel as X
import poupee as PP
import personnages_reel as PR

W, H, FPS = 1080, 1920, 30
B_POUPEE, R_PLEUREUSE = 2, 5            # index sur les roues : La Pleureuse (bleue), La Poupée Cousue (rouge)

SCRIPT = [
    ("Vide-grenier du dimanche.", "brocante", {}),
    ("Ta mère t'achète une poupée. Deux euros.", "brocante", {}),
    ("La vendeuse chuchote : ne dors jamais près d'elle.", "brocante", {}),
    ("Sa bouche est cousue. Ses yeux aussi.", "gros_plan", {}),
    ("Le soir, tu la poses sur l'étagère.", "chambre", {}),
    ("Deux heures du matin. Elle est sur ton lit.", "lit", {}),
    ("Elle découd sa bouche, point par point.", "points", {}),
    ("Dans sa main : une aiguille et un fil rouge.", "aiguille", {}),
    ("La Poupée Cousue.", "rev_poupee", {"rev": True}),
    ("Elle coud la bouche de ceux qui la voient.", "coud", {}),
    ("Un point. Deux points.", "coud", {}),
    ("Tu ne peux plus crier. Tu étouffes.", "etouffe", {}),
    ("Soudain, l'eau monte sous la porte.", "crue", {}),
    ("La Pleureuse.", "rev_pleureuse", {"rev": True}),
    ("Elle n'a pas sauvé ses enfants.", "pleureuse", {}),
    ("Elle te sauvera, toi.", "pleureuse", {}),
    ("La poupée lance ses fils.", "combat", {}),
    ("Ils s'enroulent autour de sa gorge.", "combat", {}),
    ("La Pleureuse hurle. Les vitres explosent.", "combat", {}),
    ("Les fils cassent.", "combat", {}),
    ("Elle attrape la poupée.", "attrape", {}),
    ("La poupée hurle, avec ta voix.", "cri", {}),
    ("La rivière l'avale.", "noyade", {"pad": 0.7}),
    ("Les fils de ta bouche tombent. Tu respires.", "matin", {}),
    ("Tu as survécu… cette fois.", "matin", {}),
    ("Dimanche suivant, une poupée trempée sur la table.", "brocante2", {}),
    ("Sa bouche est recousue.", "recousue", {}),
]

# --------------------------------------------------------------------------- voix off (Fish Audio, manifeste voix_combat.json)
MANIFESTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_combat.json")
VOIX_DIR = os.environ.get("VOIX_DIR_POUPEE", "/tmp/claude-0/s/139923027966/scratchpad/voix/combat")

def _clip(nom):
    """Clip de voix sans blancs (téléchargé depuis Fish Audio si absent)."""
    wav = os.path.join(VOIX_DIR, nom + ".wav")
    if not os.path.exists(wav):
        import json
        man = json.load(open(MANIFESTE))
        tid = next(c_["task_id"] for c_ in man["clips"] if c_["nom"] == nom)
        os.makedirs(VOIX_DIR, exist_ok=True); mp3 = os.path.join(VOIX_DIR, "raw_" + nom + ".mp3")
        subprocess.run(["curl", "-sf", "-o", mp3, f"https://platform.r2.fish.audio/tasks/{man['date']}/{tid}.mp3"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", H1.SILENCE, "-ac", "1", "-ar", "44100", wav], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

VOIX = {}
if os.path.exists(MANIFESTE) and not os.environ.get("SANS_VOIX"):
    try:
        VOIX = {n: _clip(n) for n in ["i0", "i1", "i2", "i3"] + [f"s{k}" for k in range(len(SCRIPT))]}
    except Exception as ex:  # pas de voix : version muette
        print("voix off indisponible :", ex); VOIX = {}
FIN = 2.4
MOT = H1.MOT
_mots, _syll = H1._mots, H1._syll

def chronologie():
    beats, t = [], 0.0
    for i, (txt, sc, op) in enumerate(SCRIPT):
        mots = _mots(txt); n = len(mots)
        v = VOIX.get(f"s{i}")
        if v is not None:
            dv = len(v) / 44100; v0 = 0.25 if op.get("rev") else 0.12
            d = max(2.2, dv + 0.9) if op.get("rev") else dv + v0 + 0.26
            pw = [_syll(w) + (0.8 if w[-1] in ".,:;!?…" else 0) for w in mots]; tot = sum(pw); x = v0; mt = []
            for w_, p_ in zip(mots, pw):
                l = dv * p_ / tot; mt.append((x, x + l * (_syll(w_) / p_))); x += l
        else:
            d = 2.2 if op.get("rev") else 0.32 + MOT * n
            if txt.endswith("."): d += 0.08
            v0, mt = 0.1, None
        d += op.get("pad", 0.0)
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
T_POPS = [at("points0", u) for u in (0.3, 0.55, 0.8)]          # points de sa bouche qui sautent
T_COUD = [at("coud0", 0.55), at("coud1", 0.1), at("coud1", 0.55)]   # points cousus sur ta bouche
T_FILS = at("combat0", 0.15)                                   # la poupée lance ses fils
T_HURLE = at("combat2", 0.1)                                   # cri de la Pleureuse
T_CASSE = at("combat3", 0.12)                                  # les fils cassent
T_ARRACHE = at("attrape0", 0.35)
T_ECLAIRS = [at("crue0", 0.5), T_HURLE, at("pleureuse0", 0.6)]
T_PLOUF = at("noyade0", 0.62)
IMPACTS = [b["t0"] for b in BEATS if b["op"].get("rev")] + [T_ARRACHE, at("cri0", 0.05), T_PLOUF, T_HURLE, T_CASSE] + T_POPS + T_COUD


# --------------------------------------------------------------------------- outils
ease = SEL.ease
cam = H1.cam

def tremble(c, t, k=1.0):
    """Caméra à l'épaule : petit flottement permanent."""
    c.translate(k * (4 * math.sin(t * 1.3) + 2 * math.sin(t * 3.1)), k * (3 * math.sin(t * 1.7 + 1) + 1.5 * math.sin(t * 2.6)))
    c.rotate(k * 0.003 * math.sin(t * 0.9))

def flou_cache(cle, surf_fn, sigma=22, sombre=0.0):
    def f():
        a = RL.vers_np(surf_fn())[..., :3]
        a = cv2.GaussianBlur(a, (0, 0), sigma) * (1 - sombre)
        return RL.vers_surf(a)
    return RL.cache("flou-" + cle, f)

def poussiere(c, t, zone, n=40, col=(1, 0.95, 0.85), a=0.5, seed=0):
    """Poussière qui flotte dans un rayon de lumière (zone = x0, y0, x1, y1)."""
    x0, y0, x1, y1 = zone; rnd = random.Random(seed)
    for _ in range(n):
        px = rnd.uniform(x0, x1) + 30 * math.sin(t * rnd.uniform(0.2, 0.5) + rnd.uniform(0, 6))
        py = (rnd.uniform(y0, y1) + t * rnd.uniform(-12, 12)) % (y1 - y0) + y0
        r = rnd.uniform(1, 3.2); al = a * (0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + rnd.uniform(0, 6)))
        c.arc(px, py, r, 0, 2 * math.pi); c.set_source_rgba(*col, max(0, al)); c.fill()

def faisceau(c, pts, col, a):
    """Rayon de lune / soleil volumétrique (polygone très doux)."""
    for k in range(5):
        s = 1 + 0.05 * k
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
        RL.poly(c, [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in pts]); c.set_source_rgba(*col, a / 5); c.fill()

def faisceau_lune(c, t, a=0.07):
    x0, y0, x1, y1 = CR.FENETRE
    faisceau(c, [(x0 + 20, y0 + 20), (x1 - 20, y0 + 20), (x1 + 330, 1720), (x0 + 210, 1720)], (0.6, 0.7, 1), a * (1 + 0.1 * math.sin(t * 0.7)))
    poussiere(c, t, (x0 + 50, y0 + 100, x1 + 250, 1600), 50, (0.8, 0.88, 1), 0.45, 4)

def guirlande_anim(c, t, panne=0.0):
    """Scintillement des ampoules de la guirlande (et panne quand la Pleureuse est là)."""
    for i, (gx, gy) in enumerate(CR.guirlande()):
        f = 0.5 + 0.5 * math.sin(t * (2 + i % 3) + i)
        if panne > 0:
            f *= 0 if random.Random(int(t * 12) + i).random() < panne else 1
            c.arc(gx, gy + 8, 12, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0.02, 0.8 * panne); c.fill()
        D.lueur(c, gx, gy + 8, 34, (1, 0.8, 0.5), 0.12 * f)

def gros_plan_poupee(c, t, x, y, s, cle=(1, 0.9, 0.75), cote=-1, fill=(0.18, 0.2, 0.3), rim=(0.7, 0.8, 1), rim_k=0.8, ombre=0.75, **etat):
    """Poupée en gros plan, éclairée en numpy (boîte locale 1240 x 1600)."""
    bw, bh = 1240, 1600
    def dr(cc):
        cc.translate(bw / 2, bh - 60); cc.scale(s / 3.2, s / 3.2)
        PP.poupee_assise(cc, 0, 0, 3.2, t=t, **etat)
    PR.eclairer_perso(c, dr, x - bw / 2, y - bh + 60, bw, bh, cle=cle, cote=cote, fill=fill, rim=rim, rim_k=rim_k, ombre=ombre)


# --------------------------------------------------------------------------- scènes
def sc_brocante(c, e, gris=False):
    t, st, k, bt = e["t"], e["st"], e["k"], e["bt"]
    surf = X.surf_brocante(gris)
    if k == 0:
        z, cx, cy = 1.02 + 0.03 * st, 540, 1050
    elif k == 1:
        z, cx, cy = 1.1 + 0.45 * ease(bt / e["d"]), 540, 1120
    else:
        z, cx, cy = 1.4 + 0.12 * ease(bt / e["d"]), 760, 900
    c.save(); tremble(c, t); cam(c, z, cx, cy)
    RL.poser(c, surf)
    if not gris:
        # pollen / poussière dorée dans le soleil
        poussiere(c, t, (-50, 200, 1130, 1300), 40, (1, 0.92, 0.7), 0.55, 2)
    c.restore()
    if gris:
        D.pluie(c, t, 0.7, 0.12, seed=3)
        c.set_source_rgba(0.6, 0.65, 0.7, 0.08); c.paint()
    else:
        # soleil rasant : voile chaud en haut à gauche
        c.set_source(RL.grad_rad(c, 80, 200, 10, 900, [(0, (1, 0.85, 0.55, 0.12)), (1, (1, 0.85, 0.55, 0))])); c.paint()

def sc_gros_plan(c, e):
    """Sa bouche est cousue. Ses yeux aussi. — gros plan sur la table, fond flou."""
    t, bt = e["t"], e["bt"]
    c.save(); tremble(c, t, 0.6)
    z = 2.6 + 0.12 * bt
    c.save(); cam(c, z, X.DOLL_TABLE[0], X.DOLL_TABLE[1] - 250); RL.poser(c, flou_cache("broc", lambda: X.surf_brocante(), 18)); c.restore()
    zz = 1 + 0.05 * bt
    c.save(); cam(c, zz, 540, 900)
    gros_plan_poupee(c, t, 540, 1720, 3.0, cle=(1.05, 0.95, 0.82), cote=-1, fill=(0.45, 0.42, 0.42), rim=(1, 0.9, 0.7), rim_k=0.5, ombre=0.55)
    c.restore(); c.restore()
    # mise au point sur les yeux puis la bouche : léger vignettage mobile
    fy = 760 if bt < e["d"] * 0.55 else 980

def sc_chambre(c, e):
    """Le soir, tu la poses sur l'étagère : travelling avant vers l'étagère."""
    t, bt, d = e["t"], e["bt"], e["d"]
    p = ease(bt / d)
    c.save(); tremble(c, t, 0.5)
    cam(c, 1.0 + 0.45 * p, 540 + 300 * p, 900)
    RL.poser(c, CR.surface("nuit", "etagere"))
    faisceau_lune(c, t); guirlande_anim(c, t)
    c.restore()

_NV = {}
def ecran_nocturne(variant, t, femme=None):
    """Image du babyphone : la chambre vue d'en haut en infrarouge (600 x 450), bruit qui change à chaque image."""
    if variant not in _NV:
        img = CR.image("nuit", variant)
        crop = img[600 + RL.M:1410 + RL.M, RL.M:RL.M + 1080]
        _NV[variant] = cv2.resize(crop, (600, 450), interpolation=cv2.INTER_AREA)
    base = _NV[variant].copy()
    if femme is not None:   # la Pleureuse (dessinée par image, se balance en pleurant)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 600, 450); cc = cairo.Context(s)
        cc.scale(600 / 1080, 450 / 810); cc.translate(0, -600)
        femme(cc); f = RL.vers_np(s)
        base = base * (1 - f[..., 3:]) + f[..., :3] * 0.55
    nv = RL.vision_nocturne(base, 0.07, int(t * FPS))
    k = int(t * FPS)
    if k % 23 < 2:   # interférence
        y = (k * 37) % 450; nv[y:y + 30] = np.roll(nv[y:y + 30], 25, axis=1) * 1.3
    return RL.vers_surf(np.clip(nv, 0, 1))

def _femme_ir(t, pleure=0.0):
    def f(cc):
        cc.save(); cc.translate(900, 1540); s = 0.82; cc.scale(s, s)
        cc.translate(-250, -1090)
        if pleure:
            cc.translate(0, 6 * abs(math.sin(t * 5)))   # sanglots
        PR.pleureuse(cc, t, bras=0.0, visage=0.25 * pleure)
        cc.restore()
    return f

def sc_babyphone(c, e, femme=False):
    t, k, bt, d, st = e["t"], e["k"], e["bt"], e["d"], e["st"]
    if not femme:
        variant = ("etagere", None, "lit")[k]
        z = (1.0 + 0.04 * bt, 1.18 + 0.05 * bt, 1.25 + 0.25 * ease(bt / d))[k]
        foyer = (540, 800) if k < 2 else (560, 720)
        fem = None
    else:
        variant = "etagere"
        z = 1.15 + 0.04 * st if k == 0 else 1.45 + 0.25 * ease(bt / d)
        foyer = (540, 760) if k == 0 else (760, 650)
        fem = _femme_ir(t, 1.0 if k == 1 else 0.3)
    RL.poser(c, X.chambre_parents())
    c.save(); tremble(c, t, 1.2); cam(c, z, *foyer)
    allume = ease(bt / 0.35) if (k == 0 and not femme) else 1.0
    ecr = ecran_nocturne(variant, t, fem)
    X.babyphone(c, 540, 900, 1.25, ecr, t, "02:13" if not femme else "03:07", allume)
    # lueur de l'écran sur la main / le visage
    D.lueur(c, 540, 820, 700, (0.7, 0.85, 0.75), 0.12 * allume)
    c.restore()

def sc_allume(c, e):
    """Tu allumes : elle est sur l'étagère (immobile)."""
    t, bt, d = e["t"], e["bt"], e["d"]
    on = bt > 0.3
    c.save(); tremble(c, t, 1.4 if bt < 0.6 else 0.6)
    if not on:
        cam(c, 1.0, 540, 900); RL.poser(c, CR.surface("nuit", "etagere")); faisceau_lune(c, t)
        c.restore(); return
    p = ease((bt - 0.9) / 0.5)
    cam(c, 1.0 + 1.2 * p, CR.ETAGERE_POUPEE[0], CR.ETAGERE_POUPEE[1] - 60)
    RL.poser(c, CR.surface("lampe", "etagere"))
    c.restore()
    if bt < 0.45:   # éblouissement de l'allumage
        c.set_source_rgba(1, 0.95, 0.85, 0.7 * (1 - (bt - 0.3) / 0.15)); c.paint()

def sc_fil(c, e):
    """Au réveil, un fil pend de sa bouche."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.5)
    c.save(); cam(c, 2.4, *CR.ETAGERE_POUPEE); RL.poser(c, flou_cache("matin", lambda: CR.surface("matin", "etagere"), 20)); c.restore()
    cam(c, 1.0 + 0.1 * ease(bt / d), 560, 1050)
    gros_plan_poupee(c, t, 540, 1740, 3.0, cle=(1.15, 1.0, 0.82), cote=-1, fill=(0.4, 0.38, 0.38), rim=(1, 0.85, 0.6), rim_k=0.6, ombre=0.6,
                     fil=0.15 + 0.85 * ease(bt / (d * 0.8)))
    c.restore()

def sc_fille(c, e, muette=False, matin=False):
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.6)
    bg = flou_cache("matin2", lambda: CR.surface("matin", None), 24) if matin else flou_cache("nuit", lambda: CR.surface("nuit", "etagere"), 24)
    c.save(); cam(c, 1.8, 500, 1000); RL.poser(c, bg); c.restore()
    z = 1.0 + (0.12 if muette else 0.06) * ease(bt / d)
    cam(c, z, 540, 700)
    sc_ = 2.0
    def dr(cc):
        cc.scale(sc_, sc_)
        if muette:
            PR.fille(cc, t, peur=0.7, main_gorge=ease(bt / 0.8), coutures=ease((bt - 0.6) / 1.4) * 0.9, regard=(0.3 * math.sin(t * 3), 0))
        elif matin:
            st_ = e["st"]
            PR.fille(cc, t, coutures=0.9 * (1 - ease(st_ / 1.0)), bouche=0.5 if 1.3 < st_ < 2.6 else 0.0, sourire=0.9 * ease((st_ - 2.0) / 1.0))
        else:
            PR.fille(cc, t, bouche=0.35 if 0.2 < bt < d - 0.3 else 0.0, regard=(0.4, 0.2))
    if matin:
        PR.eclairer_perso(c, dr, 540 - 300 * sc_, 1940 - 800 * sc_, 600 * sc_, 800 * sc_, cle=(1.15, 1.0, 0.8), cote=-1, fill=(0.55, 0.5, 0.48), rim=(1, 0.9, 0.7), rim_k=0.8, ombre=0.5)
    else:
        PR.eclairer_perso(c, dr, 540 - 300 * sc_, 1940 - 800 * sc_, 600 * sc_, 800 * sc_, cle=(1.0, 0.62, 0.35), cote=1, fill=(0.14, 0.18, 0.32), rim=(0.55, 0.65, 1), rim_k=1.0, ombre=0.85)
    c.restore()
    if muette:
        c.set_source(RL.grad_rad(c, 540, 900, 300, 1100, [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 0.55 * ease(bt / d)))])); c.paint()

def sc_points(c, e):
    """Chaque nuit, un point de couture se défait (trois sauts de fil, saccades)."""
    t, bt, d = e["t"], e["bt"], e["d"]
    nb = sum(1 for tp in T_POPS if e["t"] >= tp)
    choc = max([math.exp(-(e["t"] - tp) * 12) for tp in T_POPS if e["t"] >= tp] + [0])
    c.save(); tremble(c, t, 0.5); H1.secousse(c, choc, 0.6)
    c.save(); cam(c, 2.0, 700, 950); RL.poser(c, flou_cache("nuit-vide", lambda: CR.surface("nuit", None), 22, 0.35)); c.restore()
    cam(c, 1.06 + 0.08 * nb + 0.03 * choc, 540, 1000)
    gros_plan_poupee(c, t, 540, 1740, 3.0, cle=(0.7, 0.78, 1.0), cote=-1, fill=(0.12, 0.1, 0.16), rim=(1, 0.6, 0.35), rim_k=1.2, ombre=0.9,
                     defait=nb / 7, fil=0.6 if nb else 0.3)
    c.restore()
    if choc > 0.05:
        c.set_source_rgba(0.6, 0, 0, 0.18 * choc); c.paint()

def sc_riviere(c, e):
    t, bt, st = e["t"], e["bt"], e["st"]
    ecl = max([math.exp(-(t - te) * 7) * (1 if (t - te) < 0.06 or 0.12 < (t - te) < 0.2 else 0.5) for te in T_ECLAIRS if t >= te] + [0])
    c.save(); tremble(c, t, 0.8); cam(c, 1.04 + 0.04 * st, 540, 900 + 30 * st)
    RL.poser(c, X.riviere())
    X.eau_anim(c, t)
    c.restore()
    D.pluie(c, t, 1.3, 0.2, seed=1)
    if ecl > 0:
        c.set_source_rgba(0.75, 0.82, 1, 0.55 * ecl); c.paint()

def sc_pleureuse(c, e):
    """Elle n'a pas sauvé ses enfants... : gros plan dans la chambre inondée, visage entrevu."""
    t, bt, d, st = e["t"], e["bt"], e["d"], e["st"]
    c.save(); tremble(c, t, 0.7)
    c.save(); cam(c, 1.5, 560, 1000); RL.poser(c, flou_cache("nuit-vide", lambda: CR.surface("nuit", None), 22, 0.35)); c.restore()
    c.set_source_rgba(0, 0.01, 0.03, 0.3); c.paint()
    s = 2.3
    cam(c, 1.0 + 0.06 * st, 540, 600)
    def dr(cc):
        cc.scale(s, s); cc.translate(0, -20)
        PR.pleureuse(cc, t, visage=0.3 + 0.7 * ease((st - 0.3) / 1.4), cri=0.3 * abs(math.sin(t * 2)))
    PR.eclairer_perso(c, dr, 540 - 250 * s, 120, 500 * s, 820 * s, cle=(0.48, 0.56, 0.75), cote=-1, fill=(0.04, 0.05, 0.09), rim=(0.6, 0.75, 1), rim_k=1.2, ombre=0.95)
    c.restore()
    gouttes(c, t)
    te = T_ECLAIRS[2]
    if t >= te and t - te < 0.5:
        c.set_source_rgba(0.75, 0.82, 1, 0.5 * math.exp(-(t - te) * 7)); c.paint()

def gouttes(c, t, n=26):
    """Gouttes qui tombent des cheveux et de la robe trempée (premier plan)."""
    rnd = random.Random(11)
    for k in range(n):
        x = rnd.uniform(60, 1020); v = rnd.uniform(500, 900); y0 = rnd.uniform(-200, 1900)
        y = (y0 + v * t) % 2100 - 100
        c.move_to(x, y); c.line_to(x, y + 26); c.set_source_rgba(0.75, 0.85, 1, 0.35); c.set_line_width(3); c.stroke()

def _femme_chambre(c, t, x, y, s, flip=False, bras=0.0, tend=0.0, poupee_main=False, cle=(0.62, 0.72, 1.0), visage=0.0, cri=0.0):
    def dr(cc):
        cc.scale(s, s)
        if flip: cc.translate(500, 0); cc.scale(-1, 1)
        PR.pleureuse(cc, t, bras=bras, tend=tend, visage=visage, cri=cri)
        if poupee_main:   # la poupée pend au bout de son bras
            cc.save(); cc.translate(470, 520 + 10 * math.sin(t * 6)); cc.rotate(0.4 * math.sin(t * 5)); PP.poupee_assise(cc, 0, 0, 0.62, t=t, cri=0.6, bras=0.8); cc.restore()
    PR.eclairer_perso(c, dr, x - 250 * s, y - 1100 * s, (560 if poupee_main else 500) * s, 1180 * s, cle=cle, cote=-1, fill=(0.06, 0.07, 0.12), rim=(1, 0.65, 0.35), rim_k=0.7, ombre=0.85)

def sc_visite(c, e):
    """La Pleureuse dans la chambre : penchée sur ta fille, puis elle arrache la poupée de l'étagère."""
    t, k, bt, d = e["t"], e["k"], e["bt"], e["d"]
    grab = t >= T_ARRACHE
    c.save(); tremble(c, t, 0.6)
    if k == 0:
        cam(c, 1.12 + 0.04 * bt, 480, 1000)
        RL.poser(c, CR.surface("nuit", "etagere")); faisceau_lune(c, t); guirlande_anim(c, t, 0.7)
        _femme_chambre(c, t, 640, 1560, 0.82, flip=False, bras=0.5 * ease(bt / 0.9), tend=0.4 * ease(bt / 1.0))
    else:
        cam(c, 1.25 + 0.15 * ease(bt / d), 760, 950)
        RL.poser(c, CR.surface("nuit", None if grab else "etagere")); faisceau_lune(c, t); guirlande_anim(c, t, 1.0)
        H1.secousse(c, max(0, 1 - (t - T_ARRACHE) / 0.35) if grab else 0)
        _femme_chambre(c, t, 640 if not grab else 660, 1560, 0.82, flip=True, bras=0.3 + 0.7 * ease(bt / 0.5), tend=0.5, poupee_main=grab)
    c.restore()

# --------------------------------------------------------------------------- nouvelles scènes (version combat)
def eau_chambre(c, t, niv):
    """La chambre inondée : eau noire qui monte du sol, reflets de lune et vaguelettes."""
    if niv <= 0: return
    y0 = H + 60 - niv
    c.move_to(-200, y0)
    for k in range(0, 1500, 40):
        c.line_to(-200 + k, y0 + 6 * math.sin(k * 0.02 + t * 2.4) + 4 * math.sin(k * 0.05 - t * 3.3))
    c.line_to(1400, H + 300); c.line_to(-200, H + 300); c.close_path()
    c.set_source(RL.grad_lin(c, 0, y0, 0, H + 100, [(0, (0.05, 0.09, 0.13, 0.78)), (1, (0.01, 0.02, 0.04, 0.95))])); c.fill()
    for j in range(16):   # reflet de la fenêtre / de la lune
        yy = y0 + 12 + j * 14
        if yy > H: break
        dx = 18 * math.sin(yy * 0.05 + t * 2.8)
        c.rectangle(330 + dx - 90 * (1 - j / 20), yy, 180 * (1 - j / 20), 3); c.set_source_rgba(0.6, 0.72, 1, 0.3 * (1 - j / 16)); c.fill()
    for k in range(10):   # rides
        rr = random.Random(k * 13); x = rr.uniform(0, W); p = (t * 0.7 + k * 0.17) % 1
        c.save(); c.translate(x, y0 + 30 + rr.uniform(0, max(1, niv - 60))); c.scale(1, 0.2); c.arc(0, 0, 30 + 120 * p, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.6, 0.72, 0.95, 0.25 * (1 - p)); c.set_line_width(2); c.stroke()

def sc_lit(c, e):
    """Deux heures du matin. Elle est sur ton lit."""
    t, bt, d = e["t"], e["bt"], e["d"]
    p = ease(bt / d)
    c.save(); tremble(c, t, 0.8)
    cam(c, 1.0 + 0.9 * p, CR.LIT_POUPEE[0], CR.LIT_POUPEE[1] - 80)
    RL.poser(c, CR.surface("nuit", "lit")); faisceau_lune(c, t); guirlande_anim(c, t)
    c.restore()

def sc_aiguille(c, e):
    """Dans sa main : une aiguille et un fil rouge."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.5)
    c.save(); cam(c, 2.0, 700, 950); RL.poser(c, flou_cache("nuit-vide", lambda: CR.surface("nuit", None), 22, 0.35)); c.restore()
    cam(c, 1.08 + 0.14 * ease(bt / d), 640, 1150)
    gros_plan_poupee(c, t, 540, 1740, 3.0, cle=(0.7, 0.78, 1.0), cote=-1, fill=(0.12, 0.1, 0.16), rim=(1, 0.5, 0.35), rim_k=1.2, ombre=0.9,
                     defait=3 / 7, fil=0.6, bras=0.35 * ease(bt / 0.6), aiguille=ease(bt / 0.7))
    c.restore()

def _aiguille_ecran(c, x, y, ang, L=420, fil=1.0):
    """Grande aiguille au premier plan (pointe en x, y), fil rouge derrière."""
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(L, 0); c.curve_to(L + 120, 40, L + 200, -60, L + 380 * fil, 30)
    c.set_source_rgba(0.7, 0.03, 0.03, 0.95); c.set_line_width(7); c.stroke()
    c.move_to(0, 0); c.line_to(L, -9); c.line_to(L, 9); c.close_path()
    c.set_source(RL.grad_lin(c, 0, -9, 0, 9, [(0, (0.4, 0.42, 0.46)), (0.5, (0.97, 0.98, 1)), (1, (0.35, 0.37, 0.4))])); c.fill()
    c.save(); c.translate(L - 30, 0); c.scale(2.6, 1); c.arc(0, 0, 4, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
    c.restore()

def sc_coud(c, e, etouffe=False):
    """Elle coud ta bouche (points qui s'ajoutent), puis tu étouffes."""
    t, bt, d, st = e["t"], e["bt"], e["d"], e["st"]
    nb = sum(1 for tp in T_COUD if t >= tp)
    choc = max([math.exp(-(t - tp) * 10) for tp in T_COUD if t >= tp] + [0])
    c.save(); tremble(c, t, 0.6 + (1.4 * ease(bt / d) if etouffe else 0)); H1.secousse(c, choc, 0.5)
    c.save(); cam(c, 1.8, 500, 1000); RL.poser(c, flou_cache("nuit", lambda: CR.surface("nuit", "etagere"), 24)); c.restore()
    z = 1.0 + (0.08 * st if not etouffe else 0.15 + 0.15 * ease(bt / d))
    cam(c, z, 540, 760 if not etouffe else 1000)
    sc_ = 2.0
    cout = (0.9 + 0.1 * ease(bt / d)) if etouffe else min(0.9, 0.12 + 0.26 * nb)
    def dr(cc):
        cc.scale(sc_, sc_)
        PR.fille(cc, t, peur=1.0, main_gorge=ease(bt / 0.6) if etouffe else 0.0, coutures=cout,
                 regard=(0.35 * math.sin(t * (9 if etouffe else 3)), 0.1))
    PR.eclairer_perso(c, dr, 540 - 300 * sc_, 1940 - 800 * sc_, 600 * sc_, 800 * sc_, cle=(1.0, 0.62, 0.35), cote=1, fill=(0.14, 0.18, 0.32), rim=(0.55, 0.65, 1), rim_k=1.0, ombre=0.85)
    if not etouffe:   # l'aiguille entre et ressort à chaque point
        ph = min([abs(t - tp) for tp in T_COUD] + [9])
        k = math.exp(-ph * 5)
        _aiguille_ecran(c, 585 + 240 * (1 - k), 1300 - 90 * (1 - k), -0.35, fil=1.0)
    c.restore()
    if etouffe:
        c.set_source(RL.grad_rad(c, 540, 900, 250, 1050, [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 0.75 * ease(bt / d)))])); c.paint()
    if choc > 0.05:
        c.set_source_rgba(0.6, 0, 0, 0.2 * choc); c.paint()

def sc_crue(c, e):
    """Soudain, l'eau monte sous la porte : la chambre s'inonde, les lumières vacillent."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.7); cam(c, 1.06 + 0.06 * ease(bt / d), 540, 1000)
    RL.poser(c, CR.surface("nuit", "lit")); faisceau_lune(c, t, 0.05); guirlande_anim(c, t, 0.3 + 0.5 * ease(bt / d))
    c.restore()
    eau_chambre(c, t, 30 + 260 * ease(bt / d))
    te = T_ECLAIRS[0]
    if t >= te and t - te < 0.4:
        c.set_source_rgba(0.75, 0.82, 1, 0.45 * math.exp(-(t - te) * 8)); c.paint()

PL = (310, 1760, 1.0)           # la Pleureuse dans la chambre (pieds, échelle)
PD = (790, 1290, 0.85)          # la poupée au pied du lit, côté caméra (base, échelle)

def _fils(c, t, p, serre=0.0, casse=-1.0):
    """Fils rouges lancés de la main de la poupée vers la gorge de la Pleureuse."""
    hx, hy = PD[0] - 150 * PD[2], PD[1] - 105 * PD[2]
    nx, ny = PL[0] + 5, PL[1] - 1100 * PL[2] + 300 * PL[2]
    rnd = random.Random(5)
    for k in range(9):
        a0 = rnd.uniform(-1, 1); a1 = rnd.uniform(-1, 1)
        c1 = (hx + (nx - hx) * 0.3, hy - 260 * a0 - 120)
        c2 = (hx + (nx - hx) * 0.7, ny - 200 * a1 - 60)
        tx, ty = nx + 24 * math.cos(k * 0.7 + t * 5) * (1 - serre), ny + 14 * math.sin(k * 1.3 + t * 4) * (1 - serre)
        pts = []
        for j in range(41):
            u = j / 40 * p
            x = (1 - u) ** 3 * hx + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u * u * c2[0] + u ** 3 * tx
            y = (1 - u) ** 3 * hy + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u * u * c2[1] + u ** 3 * ty
            pts.append((x + 3 * math.sin(j + t * 20) * (1 - serre), y))
        if casse >= 0:   # fils cassés : chaque moitié se replie
            q = min(1, casse / 0.5); m = len(pts) // 2
            pts = pts[:int(m * (1 - q)) + 1] + [(None, None)] + pts[m + int(m * q):]
        c.new_path(); first = True
        for x, y in pts:
            if x is None: first = True; continue
            if first: c.move_to(x, y); first = False
            else: c.line_to(x, y)
        c.set_source_rgba(0.85, 0.05, 0.05, 0.95); c.set_line_width(4); c.stroke()
    if serre > 0:   # tours de fil serrés autour du cou
        for r in range(5):
            c.save(); c.translate(nx, ny - 8 + r * 7); c.scale(1, 0.28); c.arc(0, 0, 40 - 8 * serre, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.8, 0.04, 0.04, 0.9 * serre); c.set_line_width(4); c.stroke()

def _eclats(c, t, t0):
    """Éclats de vitre projetés depuis la fenêtre."""
    q = t - t0
    if q < 0 or q > 1.4: return
    x0, y0, x1, y1 = CR.FENETRE; rnd = random.Random(9)
    for _ in range(70):
        sx, sy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        vx, vy = (sx - 435) * rnd.uniform(1.5, 4), rnd.uniform(-500, 300)
        x = sx + vx * q; y = sy + vy * q + 1500 * q * q; r = rnd.uniform(6, 22); a = rnd.uniform(0, 6) + q * rnd.uniform(-9, 9)
        c.save(); c.translate(x, y); c.rotate(a)
        c.move_to(-r, -r * 0.3); c.line_to(r * 0.8, -r * 0.6); c.line_to(r * 0.2, r * 0.7); c.close_path(); c.restore()
        c.set_source_rgba(0.8, 0.9, 1, 0.75 * max(0, 1 - q / 1.4)); c.fill()

def sc_combat(c, e):
    """Le combat dans la chambre inondée : fils lancés, gorge serrée, cri qui fait exploser les vitres, fils cassés."""
    t, k, bt, d = e["t"], e["k"], e["bt"], e["d"]
    sec = 0
    if t >= T_HURLE: sec = max(sec, math.exp(-(t - T_HURLE) * 3))
    if t >= T_CASSE: sec = max(sec, math.exp(-(t - T_CASSE) * 6))
    c.save(); tremble(c, t, 0.8); H1.secousse(c, sec, 1.0)
    z = (1.3 + 0.06 * bt, 1.55 + 0.25 * ease(bt / d), 1.45 - 0.15 * ease(bt / 0.4), 1.35)[k]
    foyer = ((560, 1130), (400, 1000), (450, 1060), (600, 1130))[k]
    cam(c, z, *foyer)
    RL.poser(c, CR.surface("nuit", None)); faisceau_lune(c, t, 0.05 if t < T_HURLE else 0.12)
    guirlande_anim(c, t, 0.4 if t < T_HURLE else 1.0)
    # la poupée, debout sur le lit, bras levé
    recul = 30 * math.exp(-(t - T_CASSE) * 4) if t >= T_CASSE else 0
    c.save(); c.translate(recul, -recul * 0.3); c.translate(2 * PD[0], 0); c.scale(-1, 1)
    gros_plan_poupee(c, t, PD[0], PD[1], PD[2], cle=(0.7, 0.75, 0.95), cote=1, fill=(0.1, 0.08, 0.12), rim=(1, 0.4, 0.3), rim_k=1.3, ombre=0.9,
                     defait=5 / 7, fil=0.6, bras=0.9, aiguille=1.0 if k < 3 else 0.0, cri=0.4 if k >= 2 else 0.0)
    c.restore()
    if k == 0: _fils(c, t, ease(bt / 0.7))
    elif k == 1: _fils(c, t, 1.0, serre=ease(bt / 0.8))
    elif k == 2: _fils(c, t, 1.0, serre=1.0 - 0.3 * ease((t - T_HURLE) / 1.2) if t >= T_HURLE else 1.0)
    else: _fils(c, t, 1.0, serre=0.7, casse=t - T_CASSE if t >= T_CASSE else -1)
    hurle = k == 2 and t >= T_HURLE
    _femme_chambre(c, t, PL[0], PL[1] + 6 * math.sin(t * 9) * (k == 1), PL[2], flip=False,
                   bras=(0.2, 0.75, 0.9, 0.5)[k], tend=(0.2, 0.0, 0.3, 0.6)[k], visage=1.0 if k >= 2 else 0.2,
                   cri=1.0 if hurle else (0.4 if k == 1 else 0.0), cle=(0.7, 0.8, 1.1) if hurle else (0.62, 0.72, 1.0))
    _eclats(c, t, T_HURLE)
    if hurle:   # onde de choc depuis sa bouche
        q = t - T_HURLE; hx, hy = PL[0], PL[1] - 1100 * PL[2] + 200 * PL[2]
        for j in range(3):
            r = 80 + 1400 * ((q * 0.9 + j * 0.18) % 1)
            c.arc(hx, hy, r, 0, 2 * math.pi); c.set_source_rgba(0.8, 0.9, 1, 0.35 * (1 - r / 1500)); c.set_line_width(18); c.stroke()
    c.restore()
    eau_chambre(c, t, 250 + (70 * math.sin(t * 6) * math.exp(-(t - T_HURLE) * 2) if t >= T_HURLE else 0))
    if t >= T_HURLE and t - T_HURLE < 0.35:
        c.set_source_rgba(0.85, 0.9, 1, 0.6 * (1 - (t - T_HURLE) / 0.35)); c.paint()
    if t >= T_CASSE and t - T_CASSE < 0.25:
        c.set_source_rgba(0.7, 0, 0, 0.3 * (1 - (t - T_CASSE) / 0.25)); c.paint()

def sc_attrape(c, e):
    """Elle attrape la poupée sur le lit."""
    t, bt, d = e["t"], e["bt"], e["d"]
    grab = t >= T_ARRACHE
    c.save(); tremble(c, t, 0.6)
    cam(c, 1.35 + 0.15 * ease(bt / d), 600, 1130)
    RL.poser(c, CR.surface("nuit", None)); faisceau_lune(c, t, 0.12); guirlande_anim(c, t, 1.0)
    H1.secousse(c, max(0, 1 - (t - T_ARRACHE) / 0.35) if grab else 0)
    if not grab:
        c.save(); c.translate(2 * PD[0], 0); c.scale(-1, 1)
        gros_plan_poupee(c, t, PD[0], PD[1], PD[2], cle=(0.7, 0.75, 0.95), cote=1, fill=(0.1, 0.08, 0.12), rim=(1, 0.4, 0.3), rim_k=1.3, ombre=0.9,
                         defait=5 / 7, fil=0.6, bras=0.3, cri=0.3)
        c.restore()
    x = 330 + 230 * ease(bt / (T_ARRACHE - e["t0"] + 0.01)) if not grab else 560
    _femme_chambre(c, t, x, 1760, 1.0, flip=False, bras=0.4 + 0.6 * ease(bt / 0.4), tend=0.6, poupee_main=grab, visage=0.6)
    c.restore()
    eau_chambre(c, t, 250)

def sc_cri(c, e):
    """La poupée hurle avec la voix de ta fille : bouche arrachée, fils qui volent, main blanche."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); H1.secousse(c, 0.5 + 0.5 * math.sin(t * 40) ** 2, 0.8)
    c.save(); cam(c, 2.0, 700, 950); RL.poser(c, flou_cache("nuit-vide", lambda: CR.surface("nuit", None), 22, 0.35)); c.restore()
    cam(c, 1.1 + 0.12 * ease(bt / d), 540, 950)
    c.rotate(0.04 * math.sin(t * 9))
    gros_plan_poupee(c, t, 540, 1760, 3.0, cle=(0.65, 0.75, 1.0), cote=-1, fill=(0.1, 0.08, 0.12), rim=(1, 0.4, 0.3), rim_k=1.4, ombre=0.9,
                     cri=ease(bt / 0.4), bras=0.6)
    c.restore()
    # longs cheveux mouillés de la Pleureuse, penchée au-dessus de la poupée
    rnd = random.Random(2)
    for k in range(60):
        x0 = rnd.uniform(-60, 1140); L = rnd.uniform(250, 700) * ease(bt / 0.5)
        sw = 20 * math.sin(t * 2 + k)
        c.move_to(x0, -40); c.curve_to(x0 + sw, L * 0.4, x0 - sw, L * 0.7, x0 + sw * 0.5, L)
        g = rnd.uniform(0.0, 0.04); c.set_source_rgba(g, g, g + 0.02, 0.95); c.set_line_width(rnd.uniform(6, 16)); c.stroke()
    c.set_source_rgba(0.5, 0, 0, 0.12 + 0.08 * math.sin(t * 30)); c.paint()

def sc_noyade(c, e):
    """La rivière l'avale : la Pleureuse s'enfonce dans l'eau avec la poupée."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.6); cam(c, 1.25, 600, 1150)
    RL.poser(c, X.riviere()); X.eau_anim(c, t)
    yeau = 1290; desc = min(1, max(0, (bt - 0.2) / (d * 0.62 - 0.2))) ** 2.2 * 900
    if t < T_PLOUF + 0.1:
        c.save(); c.rectangle(-200, -200, 1500, yeau + 200); c.clip()
        _femme_chambre(c, t, 620, yeau + 150 + desc, 0.8, cle=(0.95, 1.0, 1.15), flip=True, bras=0.6, tend=0.3, poupee_main=True)
        c.restore()
    for j in range(4):   # cercles à la surface
        p = ((t - at("noyade0")) * 0.8 + j * 0.25) % 1
        c.save(); c.translate(640, yeau + 5); c.scale(1, 0.18); c.arc(0, 0, 60 + 340 * p, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.75, 0.82, 0.95, 0.4 * (1 - p)); c.set_line_width(4); c.stroke()
    if t >= T_PLOUF:   # gerbe d'eau puis bulles
        q = t - T_PLOUF
        rnd = random.Random(3)
        for _ in range(60):
            vx, vy = rnd.uniform(-260, 260), rnd.uniform(-900, -300)
            x = 640 + vx * q; y = yeau + vy * q + 1300 * q * q
            if y < yeau + 10:
                c.arc(x, y, rnd.uniform(3, 9), 0, 2 * math.pi); c.set_source_rgba(0.8, 0.86, 1, 0.7 * max(0, 1 - q)); c.fill()
        for j in range(8):
            bx = 640 + 40 * math.sin(j * 2.1 + t); by = yeau + 6 - ((t * 0.6 + j * 0.13) % 1) * 8
            c.arc(bx, by, 6 + 3 * math.sin(j), 0, 2 * math.pi); c.set_source_rgba(0.85, 0.9, 1, 0.5); c.set_line_width(2); c.stroke()
    c.restore()
    D.pluie(c, t, 0.9, 0.2, seed=2)

def sc_recousue(c, e):
    """Sa bouche est recousue (fil rouge neuf), poupée trempée sur la table, sous la pluie."""
    t, bt, d = e["t"], e["bt"], e["d"]
    c.save(); tremble(c, t, 0.4)
    c.save(); cam(c, 2.6, X.DOLL_TABLE[0], X.DOLL_TABLE[1] - 250); RL.poser(c, flou_cache("broc-gris", lambda: X.surf_brocante(True), 18)); c.restore()
    cam(c, 1.0 + 0.22 * ease(bt / d), 540, 1020)
    gros_plan_poupee(c, t, 540, 1720, 3.0, cle=(0.85, 0.9, 1.0), cote=-1, fill=(0.3, 0.32, 0.36), rim=(0.9, 0.95, 1), rim_k=0.5, ombre=0.6,
                     trempee=1.0, recousue=True)
    c.restore()
    D.pluie(c, t, 0.5, 0.12, seed=5)

def sc_fin(c, tf):
    """Après la dernière phrase : un œil cousu se découd... puis noir."""
    c.save(); H1.secousse(c, max(0, 1 - tf / 0.3) * 0.5)
    c.save(); cam(c, 2.6, X.DOLL_TABLE[0], X.DOLL_TABLE[1] - 250); RL.poser(c, flou_cache("broc-gris", lambda: X.surf_brocante(True), 18)); c.restore()
    cam(c, 1.22 + 0.9 * ease(tf / 1.2), 600, 780)
    gros_plan_poupee(c, tf + 50, 540, 1720, 3.0, cle=(0.85, 0.9, 1.0), cote=-1, fill=(0.3, 0.32, 0.36), rim=(0.9, 0.95, 1), rim_k=0.5, ombre=0.6,
                     trempee=1.0, recousue=True, regard=ease((tf - 0.2) / 0.5))
    c.restore()
    if tf > 1.5:
        c.set_source_rgba(0, 0, 0, min(1, (tf - 1.5) / 0.35)); c.paint()

POUPEE_CARTE = cartes.pantin
PLEUREUSE_CARTE = cartes.llorona
SCENES = {
    "brocante": sc_brocante, "brocante2": lambda c, e: sc_brocante(c, e, gris=True), "gros_plan": sc_gros_plan,
    "chambre": sc_chambre, "lit": sc_lit, "points": sc_points, "aiguille": sc_aiguille,
    "coud": sc_coud, "etouffe": lambda c, e: sc_coud(c, e, etouffe=True), "crue": sc_crue,
    "pleureuse": sc_pleureuse, "combat": sc_combat, "attrape": sc_attrape, "cri": sc_cri, "noyade": sc_noyade,
    "matin": lambda c, e: sc_fille(c, e, matin=True), "recousue": sc_recousue,
    "rev_poupee": lambda c, e: H1.sc_revelation(c, e, POUPEE_CARTE, (0.85, 0.6, 1), (0.85, 0.2, 0.35), "LA POUPÉE COUSUE", "sang"),
    "rev_pleureuse": lambda c, e: H1.sc_revelation(c, e, PLEUREUSE_CARTE, (0.8, 0.9, 1), (0.35, 0.6, 1), "LA PLEUREUSE", "glace"),
}


def beat_at(th):
    for b in BEATS:
        if b["t0"] <= th < b["t0"] + b["d"]: return b
    return None

def frame(c, th):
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
        H1.sous_titre(c, b, bt)

def avant_plan(c, b, e):
    """Objets flous tout près de l'objectif (profondeur)."""
    sc, st, t = b["sc"], e["st"], e["t"]
    if sc == "brocante":
        x = 1150 - 60 * st   # piquet de parasol au premier plan
        H1._flou_trait(c, [(x, -100), (x - 20, H + 100)], 70, (0.2, 0.15, 0.1), 0.85)
    elif sc in ("chambre", "lit", "crue", "attrape"):
        x = -40 + 40 * st    # montant du lit / rideau au premier plan
        H1._flou_trait(c, [(x, -100), (x + 10, H + 100)], 120, (0.02, 0.02, 0.04), 0.9)
    elif sc == "riviere":
        for k in range(5):   # roseaux au premier plan
            x = 80 + k * 230 + 10 * math.sin(t + k)
            H1._flou_trait(c, [(x, H + 50), (x + 30 * math.sin(t * 0.8 + k), 1500 - 60 * (k % 2))], 30, (0.01, 0.02, 0.02), 0.85)


# --------------------------------------------------------------------------- transitions et pellicule
TYPES_TRANS = ("whip", "zoom", "glitch", "whip", "flash", "zoom")
_scs = []
for b_ in BEATS:
    if b_["k"] == 0 and not b_["op"].get("rev"): _scs.append(b_["sc"])
TRANS = {sc_: TYPES_TRANS[i % len(TYPES_TRANS)] for i, sc_ in enumerate(_scs)}
TRANS.update({"lit": "glitch", "crue": "flash", "combat": "glitch", "cri": "glitch", "etouffe": "glitch", "noyade": "flash", "attrape": "whip"})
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
    # vide-grenier : rumeur de rue, oiseaux, chuchotement de la vendeuse
    boucle(S(93340), 0, at("gros_plan0") + 0.4, 0.35)
    add(0.2, part(S(414710), 0, 6), 0.35, 0.3)
    add(at("brocante2") + 0.25, P(S(234044), 1.15), 0.9, -0.3)
    add(at("gros_plan0") + 0.05, R.AMB.inverse(S(475094), dur=0.6), 0.35)
    # nappe d'angoisse dès la nuit
    drone = S(457046)
    x = at("chambre0")
    while x < at("matin0"):
        add(x, drone, 1.1); x += len(drone) / sr - 0.05
    add(at("lit0") + 0.1, R.AMB.sub(1.2, f0=55, f1=30), 0.6)
    add(at("lit0") + 0.2, R.AMB.inverse(S(475094), dur=0.8), 0.4)
    # points de sa bouche qui sautent
    for tp in T_POPS:
        add(tp - 0.086, P(S(507756), 1.3), 1.4); add(tp, R.AMB.sub(0.6, f0=70, f1=40), 0.5)
    # l'aiguille : reflet métallique
    add(at("aiguille0") + 0.2, P(S(245646), 2.6), 0.3); add(at("aiguille0") + 0.15, R.AMB.montee(0.8, seed=2), 0.2)
    # révélations
    for key in ("rev_poupee0", "rev_pleureuse0"):
        add(at(key) - 0.105, S(157245), 0.9); add(at(key), R.AMB.sub(), 0.8)
        add(at(key) - 1.748, S(648534), 0.8); add(at(key) - 0.294, S(475094), 0.5)
        add(at(key) - 1.2, R.AMB.montee(1.2, seed=3), 0.25)
    # elle coud ta bouche : chaque point = tissu qui se tend + cœur
    for tp in T_COUD:
        add(tp - 0.086, P(S(507756), 0.85), 1.2); add(tp - 0.141, P(part(S(93346), 0, 0.5, 0.05), 1.4), 0.5)
    x = at("coud0")
    for j in range(5):
        add(x + j * 0.7 - 0.173, S(22440), 0.55)
    # tu étouffes : cœur qui s'emballe
    x = at("etouffe0"); j = 0
    while x < at("crue0") - 0.1:
        add(x - 0.173, S(22440), 0.8 + 0.05 * j); x += max(0.28, 0.5 - 0.04 * j); j += 1
    # l'eau monte : ruissellement, orage, pleurs lointains
    add(at("crue0"), P(S(539823), 0.7), 0.7); add(at("crue0") + 0.1, P(S(637823), 0.6), 0.35)
    add(at("crue0") + 0.05, R.AMB.sub(1.4, f0=45, f1=28), 0.6)
    boucle(S(380153), at("crue0"), at("matin0") + 0.2, 0.3)
    add(T_ECLAIRS[0] - 0.294 + 0.25, S(475094), 0.8)
    add(at("crue0") + 0.6, part(S(449439), 0.2, 2.6), 0.45, 0.4)
    add(at("rev_pleureuse0") + 0.1, part(S(449439), 0.2, 2.4), 0.8)
    add(at("pleureuse0") + 0.2, P(part(S(449439), 3.0, 6.0), 0.9), 0.5)
    # combat
    wh = S(683096)
    add(T_FILS - 0.687, P(wh, 1.5), 0.9, -0.3); add(T_FILS - 0.6, P(wh, 1.8), 0.6, 0.3)
    add(at("combat1") + 0.1, P(part(S(93346), 0, 1.6), 0.7), 0.9)   # les fils se serrent
    add(at("combat1") + 0.2, P(S(234044), 0.7), 0.6)                  # souffle étranglé
    add(T_HURLE - 0.1, P(part(S(449439), 0.2, 2.0), 1.25), 1.2)       # le cri
    add(T_HURLE - 0.105, S(157245), 1.0); add(T_HURLE, R.AMB.sub(1.6, f0=50, f1=25), 1.0)
    add(T_HURLE + 0.05, P(S(648534)[int(1.5 * sr):], 1.6), 0.6)       # vitres
    add(T_HURLE + 0.05, P(S(507756), 2.2), 0.8, 0.4)
    for j in range(3):
        add(T_CASSE + j * 0.09 - 0.086, P(S(507756), 1.6 + 0.2 * j), 1.3, (-0.4, 0.4, 0)[j])
    add(T_CASSE, R.AMB.sub(0.8, f0=70, f1=40), 0.6)
    # elle attrape la poupée
    add(T_ARRACHE - 0.141, S(93346), 1.1); add(T_ARRACHE, R.AMB.sub(), 0.8); add(T_ARRACHE - 0.105, S(157245), 0.6)
    # cri : ta voix volée, déformée
    tcr = at("cri0")
    add(tcr, P(S(234044), 1.8), 1.4); add(tcr, P(S(449439), 1.55), 0.8)
    add(tcr, part(S(93346), 0.1, 1.5), 0.9)
    add(tcr - 0.6, R.AMB.montee(0.6, seed=5), 0.4)
    # plongeon et bulles
    add(T_PLOUF - 0.552, S(637823), 1.6); add(T_PLOUF, R.AMB.sub(1.6, f0=50, f1=25), 0.8)
    add(T_PLOUF + 0.4, S(539823), 0.8)
    # matin : grande inspiration, oiseaux
    add(at("matin0") + 0.8, P(S(234044), 0.85), 0.5)
    add(at("matin0"), part(S(414710), 0, 6), 0.6, 0.2)
    add(at("matin0") + 0.1, P(S(562292), 0.8), 0.3)
    boucle(S(380153), at("brocante20"), DUREE, 0.3)
    # chute finale
    add(at("recousue0") + 0.2, R.AMB.sub(1.5, f0=60, f1=30), 0.5)
    tf = BEATS[-1]["t0"] + BEATS[-1]["d"]
    add(tf + 0.2, P(S(507756), 0.8), 1.4); add(tf + 0.3, P(S(234044), 0.9), 1.0)
    add(tf + 1.5 - 0.105, S(157245), 0.9); add(tf + 1.5, R.AMB.sub(2.0, f0=55, f1=25), 0.9)
    # souffles de transition
    for b_ in BEATS:
        if b_["k"] == 0 and b_["i"] > 0 and not b_["op"].get("rev"):
            typ = TRANS.get(b_["sc"], "whip")
            if typ == "glitch": add(b_["t0"] - 0.05, P(S(245646), 1.6), 0.25)
            elif typ == "flash": add(b_["t0"] - 0.1, P(S(648534)[int(1.5 * sr):], 1.2), 0.35)
            else: add(b_["t0"] + 0.05 - 0.687, P(wh, 1.15 if typ == "zoom" else 1.0), 0.8, 0.3 if b_["i"] % 2 else -0.3)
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
    d = "/tmp/claude-0/s/139923027966/scratchpad/voix"; os.makedirs(d, exist_ok=True)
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

def render(out, cb=B_POUPEE, cr=R_PLEUREUSE, nproc=4):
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
    out = sys.argv[1] if len(sys.argv) > 1 else "histoire_poupee.mp4"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print(f"roue {R.DUR:.1f} s + histoire {DUREE:.1f} s = {TOTAL:.1f} s")
    render(out, B_POUPEE, R_PLEUREUSE, n); print("ok ->", out)
