"""Histoire après la roue : « La Faucheuse contre Le Géant qui Sourit » — décors réalistes.

Tu campes seul au bord d'un lac de montagne. Le Géant qui Sourit tue ceux qui croisent son regard : tu l'as
croisé. Il te rattrape dans un cimetière ; la cloche sonne, le temps s'arrête, la Faucheuse te propose un
marché (quelqu'un que tu aimes mourra à ta place). Tu acceptes : duel, la Faucheuse gagne. À l'aube, le prix.

Voix off : voix_geant.json. Décors : montagne_reel.py ; personnages : geants_reel.py.
Usage : python3 histoire_geant.py <sortie.mp4> [nb_processus]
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
import montagne_reel as MR
import geants_reel as G
import typo

W, H, FPS = 1080, 1920, 30
B_FAUCHEUSE, R_GEANT = 14, 11            # index sur les roues : La Faucheuse (bleue), Le Géant qui Sourit (rouge)
TIRAGE = (B_FAUCHEUSE, R_GEANT)

SCRIPT = [
    ("Camping seul en montagne, au bord d'un lac.", "lac", {}),
    ("Deux heures du matin. Le sol tremble.", "tente", {}),
    ("Boum. Boum. Des pas. Énormes.", "tente", {}),
    ("Une ombre géante passe sur ta tente.", "ombre", {}),
    ("Tu sors. Au-dessus des sapins… un visage.", "geant", {}),
    ("Il sourit.", "geant", {"pad": 0.3}),
    ("Le Géant qui Sourit.", "rev_geant", {"rev": True}),
    ("Il tue tous ceux qui croisent son regard.", "regard", {}),
    ("Et tu viens de le croiser.", "regard", {"pad": 0.2}),
    ("Tu cours. Lui ne court pas… il marche.", "fuite", {}),
    ("Sa main arrache les sapins derrière toi.", "arbres", {}),
    ("Tu tombes dans un vieux cimetière.", "cimetiere", {}),
    ("Ses doigts se referment sur toi.", "pris", {}),
    ("Son sourire s'ouvre.", "bouche", {"pad": 0.2}),
    ("La cloche sonne. Le temps s'arrête.", "cloche", {"pad": 0.2}),
    ("La Faucheuse.", "rev_faucheuse", {"rev": True}),
    ("Elle te propose un marché.", "offre", {}),
    ("Elle te sauve… mais quelqu'un que tu aimes mourra à ta place.", "offre", {}),
    ("Tu hésites… puis tu acceptes.", "accepte", {}),
    ("Le temps reprend. La faux tranche ses doigts.", "tranche", {}),
    ("Le géant hurle et se jette sur elle.", "charge", {}),
    ("Il l'écrase contre la chapelle.", "ecrase", {}),
    ("Elle se relève. Elle ne peut pas mourir.", "releve", {}),
    ("Un seul coup. Le sourire se fend en deux.", "coup", {}),
    ("Le géant s'effondre. La Faucheuse a gagné.", "victoire", {}),
    ("À l'aube, ton téléphone sonne.", "aube", {}),
    ("Ta mère est morte cette nuit. À deux heures.", "appel", {"pad": 0.3}),
]

# --------------------------------------------------------------------------- voix off (Fish Audio, manifeste voix_geant.json)
MANIFESTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_geant.json")
VOIX_DIR = os.environ.get("VOIX_DIR_GEANT", "/tmp/claude-0/s/139923027966/scratchpad/voix/geant")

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
FIN = 2.6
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
T_TREMBLE = at("tente0", 0.55)
T_BOUM = [at("tente1", 0.05), at("tente1", 0.3), at("tente1", 0.62)]
T_SOURIT = at("geant1", 0.1)
T_CROISE = at("regard1", 0.25)                  # ses pupilles se fixent sur toi
T_PAS = [at("fuite0", u) for u in (0.08, 0.5, 0.92)]
T_ARRACHE = at("arbres0", 0.45)
T_CHUTE = at("cimetiere0", 0.3)
T_DONG = at("cloche0", 0.08)
T_GEL = at("cloche0", 0.5)
T_ACCORD = at("accepte0", 0.62)
T_TRANCHE = at("tranche0", 0.42)
T_CHARGE = at("charge0", 0.35)
T_ECRASE = at("ecrase0", 0.3)
T_YEUX = at("releve0", 0.55)
T_COUP = at("coup0", 0.3)
T_FEND = at("coup0", 0.55)
T_SOL = at("victoire0", 0.5)
T_SONNE = at("aube0", 0.25)
IMPACTS = [b["t0"] for b in BEATS if b["op"].get("rev")] + T_BOUM + [T_CROISE, T_ARRACHE, T_CHUTE, T_DONG, T_TRANCHE, T_CHARGE, T_ECRASE,
                                                                      T_COUP, T_FEND, T_SOL]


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

def ombre_portee_geant():
    """Silhouette floue du géant (profil) projetée sur la toile de la tente."""
    def f():
        s, c = RL.nouvelle(1400, 1800)
        c.translate(700, 650)
        c.move_to(0, -560); c.curve_to(250, -560, 330, -350, 320, -120); c.curve_to(330, 0, 300, 120, 240, 220)   # crâne, profil
        c.line_to(300, 250); c.line_to(250, 300); c.curve_to(200, 380, 120, 420, 60, 430)                        # sourire, menton
        c.curve_to(60, 600, 40, 700, 500, 800); c.line_to(600, 1150); c.line_to(-600, 1150); c.line_to(-500, 800)
        c.curve_to(-60, 700, -80, 600, -120, 430); c.curve_to(-300, 300, -330, 0, -320, -120); c.curve_to(-330, -350, -250, -560, 0, -560); c.close_path()
        c.set_source_rgb(0, 0, 0); c.fill()
        a = RL.vers_np(s); a = cv2.GaussianBlur(a, (0, 0), 28)
        return RL.vers_surf(a)
    return RL.cache("ombre-geant", f)

def main_humaine(c, x, y, s, ang, tend=0.0, peau=(0.92, 0.72, 0.6)):
    """Ta main (manche de doudoune) qui se tend ; (x, y) = poignet."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(-70, 0); c.line_to(-90, 700); c.line_to(90, 700); c.line_to(70, 0); c.close_path()
    c.set_source(RL.grad_lin(c, -90, 0, 90, 0, [(0, (0.08, 0.12, 0.2)), (0.5, (0.18, 0.25, 0.4)), (1, (0.06, 0.08, 0.14))])); c.fill()
    for k in range(4):
        c.move_to(-85, 120 + k * 150); c.curve_to(-30, 150 + k * 150, 30, 150 + k * 150, 85, 120 + k * 150)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(5); c.stroke()
    c.save(); c.translate(0, -60); c.scale(1, 1.15); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore()
    c.set_source(RL.grad_rad(c, -20, -70, 10, 90, [(0, tuple(min(1, v * 1.08) for v in peau)), (1, tuple(v * 0.7 for v in peau))])); c.fill()
    for i in range(4):   # doigts tendus, légèrement tremblants
        a = -math.pi / 2 + (i - 1.5) * 0.18 * (1 - 0.5 * tend)
        x0, y0 = (i - 1.5) * 34, -110
        L = (120, 140, 132, 105)[i]
        x1, y1 = x0 + L * math.cos(a), y0 + L * math.sin(a)
        c.move_to(x0, y0); c.line_to(x1, y1); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgb(*[v * (0.95 - 0.03 * i) for v in peau]); c.set_line_width(34); c.stroke()
        c.arc(x1, y1, 10, 0, 2 * math.pi); c.set_source_rgba(1, 0.9, 0.85, 0.4); c.fill()
    c.move_to(60, -40); c.line_to(120, -110); c.set_source_rgb(*[v * 0.9 for v in peau]); c.set_line_width(38); c.stroke()
    c.restore()

def main_os(c, x, y, s, ang, t):
    """Main d'os de la Faucheuse, ouverte ; (x, y) = poignet."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(-35, 400); c.curve_to(-50, 200, -60, 60, -55, 0); c.line_to(55, 0); c.curve_to(60, 60, 50, 200, 35, 400); c.close_path()
    c.set_source(RL.grad_lin(c, -60, 0, 60, 0, [(0, (0.02, 0.02, 0.025)), (0.6, (0.1, 0.1, 0.11)), (1, (0.04, 0.04, 0.05))])); c.fill()
    os_ = (0.8, 0.77, 0.7)
    for i in range(4):
        a = -math.pi / 2 + (i - 1.5) * 0.2
        x0, y0 = (i - 1.5) * 24, -60
        c.move_to((i - 1.5) * 10, 0); c.line_to(x0, y0); c.set_source_rgb(*os_); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for j, L in enumerate((60, 45, 32)):
            x1, y1 = x0 + L * math.cos(a), y0 + L * math.sin(a)
            c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*os_); c.set_line_width(10 - 2 * j); c.stroke()
            c.arc(x0, y0, 7 - j, 0, 2 * math.pi); c.set_source_rgb(0.92, 0.9, 0.84); c.fill()
            x0, y0 = x1, y1; a += 0.1
    c.move_to(30, -10); c.line_to(80, -60); c.line_to(105, -95); c.set_source_rgb(*os_); c.set_line_width(10); c.stroke()
    c.restore()

def telephone(c, x, y, s, t, ecran, vibre=0.0):
    """Smartphone posé (vu de dessus) ; ecran : 'appel' ou 'message'."""
    c.save(); c.translate(x + vibre * 6 * math.sin(t * 90), y); c.rotate(-0.06); c.scale(s, s)
    def rr(x0, y0, w, h, r):
        c.new_sub_path(); c.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0); c.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
        c.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()
    rr(-200, -400, 400, 800, 50); c.set_source_rgb(0.03, 0.03, 0.035); c.fill()
    rr(-186, -386, 372, 772, 40)
    c.set_source(RL.grad_lin(c, 0, -386, 0, 386, [(0, (0.1, 0.12, 0.2)), (1, (0.03, 0.04, 0.08))])); c.fill()
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    def txt(s_, yy, size, col=(1, 1, 1), a=1.0):
        c.set_font_size(size); ext = c.text_extents(s_); c.move_to(-ext.width / 2 - ext.x_bearing, yy); c.set_source_rgba(*col, a); c.show_text(s_)
    txt("05:47", -300, 30, (0.8, 0.85, 0.95))
    if ecran == "appel":
        txt("Appel entrant", -200, 30, (0.75, 0.8, 0.9))
        txt("Papa", -130, 64)
        for k, (cx, col) in enumerate(((-100, (0.9, 0.2, 0.2)), (100, (0.2, 0.8, 0.35)))):
            r = 46 * (1 + (0.08 * math.sin(t * 8) if k == 1 else 0))
            c.arc(cx, 280, r, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    else:
        rr(-170, -240, 340, 250, 26); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
        c.set_font_size(26); c.move_to(-150, -200); c.set_source_rgb(0.8, 0.85, 0.95); c.show_text("Papa")
        for k, l in enumerate(("Maman est partie", "cette nuit.", "À 2h00. Rappelle-moi.")):
            c.set_font_size(32); c.move_to(-150, -145 + k * 48); c.set_source_rgb(1, 1, 1); c.show_text(l)
    c.restore()
    D_ = 160 * s
    c.set_source(RL.grad_rad(c, x, y, 0, 600 * s, [(0, (0.5, 0.6, 1, 0.18)), (1, (0.5, 0.6, 1, 0))])); c.paint()


# --------------------------------------------------------------------------- scènes
def sc_lac(c, e):
    st, t = e["st"], e["t"]
    tremble(c, t, 0.6)
    MR.paysage_lac(c, t, px=30 - 40 * st / 3, py=60 + 25 * st / 3, z=1.12 - 0.03 * st)
    poussiere(c, t, (0, 1300, W, 1800), 25, (1, 0.85, 0.5), 0.5, 3, 6)   # lucioles près de la tente

def porte_tente(c, t, jour=False, a=1.0):
    """Porte moustiquaire ouverte sur la paroi droite : la nuit (ou l'aube) dehors, la lune."""
    c.save()
    c.move_to(640, 1230); c.curve_to(650, 700, 760, 420, 900, 380); c.curve_to(1000, 360, 1060, 420, 1080, 520); c.line_to(1080, 1330); c.close_path()
    c.clip_preserve()
    if jour:
        c.set_source(RL.grad_lin(c, 0, 380, 0, 1300, [(0, (0.95, 0.75, 0.55)), (0.6, (0.75, 0.6, 0.55)), (1, (0.3, 0.32, 0.3))]))
    else:
        c.set_source(RL.grad_lin(c, 0, 380, 0, 1300, [(0, (0.04, 0.06, 0.14)), (0.7, (0.08, 0.1, 0.18)), (1, (0.02, 0.03, 0.04))]))
    c.paint_with_alpha(a)
    if not jour:
        G.lueur(c, 920, 560, 120, (0.75, 0.8, 1), 0.5 * a); c.arc(920, 560, 26, 0, 2 * math.pi); c.set_source_rgba(0.95, 0.96, 0.92, a); c.fill()
    rnd = random.Random(2)   # crête de sapins dehors
    c.move_to(640, 1300)
    for k in range(16):
        x = 640 + k * 30; c.line_to(x, 1050 - rnd.uniform(0, 140)); c.line_to(x + 15, 1120)
    c.line_to(1080, 1300); c.close_path(); c.set_source_rgba(0.01, 0.015, 0.02, a); c.fill()
    for k in range(40):   # maille de la moustiquaire
        c.move_to(600 + k * 14, 300); c.line_to(600 + k * 14, 1400); c.move_to(600, 300 + k * 28); c.line_to(1100, 300 + k * 28)
    c.set_source_rgba(0, 0, 0, 0.18 * a); c.set_line_width(1.2); c.stroke()
    c.restore()
    c.move_to(640, 1230); c.curve_to(650, 700, 760, 420, 900, 380); c.curve_to(1000, 360, 1060, 420, 1080, 520)
    c.set_source_rgba(0.15, 0.08, 0.03, 0.9 * a); c.set_line_width(10); c.stroke()   # fermeture éclair

def sc_tente(c, e):
    k, bt, st, t = e["k"], e["bt"], e["st"], e["t"]
    choc(c, t, [T_TREMBLE], 0.35, 0.8); choc(c, t, T_BOUM, 1.0, 0.5)
    tremble(c, t, 0.4)
    cam(c, 1.06 + 0.02 * st, 540, 900)
    RL.poser(c, MR.tente_interieur())
    porte_tente(c, t)
    # la lanterne se balance après chaque choc
    sw = sum(bump(t, ti, 1.6) * math.sin((t - ti) * 7) for ti in T_BOUM + [T_TREMBLE]) * 0.25
    c.save(); c.translate(540, 300); c.rotate(sw); c.translate(-540, -300)
    c.move_to(540, 300); c.line_to(540, 420); c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(3); c.stroke()
    G.lueur(c, 540, 455, 200, (1, 0.75, 0.4), 0.35 + 0.05 * math.sin(t * 13))
    c.restore()
    # ombre mouvante de la lanterne qui balance sur la toile
    if abs(sw) > 0.01:
        c.set_source_rgba(0, 0, 0, min(0.35, abs(sw) * 2)); c.rectangle(0 if sw > 0 else 540, 0, 540, H); c.fill()
    # poussière et gouttes de rosée qui tombent de la toile à chaque pas
    for ti in T_BOUM:
        dt = t - ti
        if 0 <= dt < 1.2:
            rnd = random.Random(int(ti * 10))
            for _ in range(30):
                x = rnd.uniform(100, 980); y = 100 + rnd.uniform(0, 300) + 900 * dt * dt * rnd.uniform(0.6, 1.2)
                c.arc(x, y, rnd.uniform(1.5, 4), 0, 2 * math.pi); c.set_source_rgba(0.9, 0.85, 0.7, 0.6 * (1 - dt / 1.2)); c.fill()
    degrade_vignette(c, a=0.65)

def sc_ombre(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.5)
    cam(c, 1.08 + 0.05 * u, 540, 900)
    RL.poser(c, MR.tente_interieur())
    porte_tente(c, t, a=0.6)
    # la lanterne faiblit : la toile s'éclaire de lune, l'ombre passe
    c.set_source_rgba(0.02, 0.03, 0.08, 0.55); c.paint()
    c.set_source(RL.grad_rad(c, 800, 500, 100, 1300, [(0, (0.45, 0.55, 0.85, 0.35)), (1, (0.2, 0.25, 0.4, 0.1))])); c.paint()
    p = ease(u / 0.95)
    x = 1500 - 1500 * p; y = 150 + 30 * math.sin(p * 6)
    c.save(); c.translate(x - 700, y - 650); c.set_source_surface(ombre_portee_geant(), 0, 0); c.paint_with_alpha(0.85); c.restore()
    # l'œil : reflet de lune au travers de la toile, là où passe le visage
    if 0.3 < p < 0.8:
        G.lueur(c, x + 140, y - 230, 60, (0.8, 0.85, 1), 0.25 * math.sin((p - 0.3) / 0.5 * math.pi))
    degrade_vignette(c, a=0.75)

def sc_geant(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.8)
    if k == 0:
        # tu sors : on lève les yeux, au-dessus des sapins de l'autre rive... un visage
        p = ease(u / 0.85)
        py = 380 - 380 * p
        MR.paysage_lac(c, t, px=0, py=py, z=1.15,
                       geant=lambda cc: G.silhouette_geant(cc, 560, 720, 1.5, t, regard=(0.0, 0.5), lum=0.25 + 0.25 * p))
        degrade_vignette(c, a=0.55)
    else:
        # il sourit : zoom brutal sur le visage, les yeux s'allument de reflets
        z = 1.0 + 1.9 * ease(min(1, bt / 0.5)) + 0.08 * bt
        cam(c, z, 560, 600)
        MR.paysage_lac(c, t, px=0, py=0, z=1.15, geant=lambda cc: G.silhouette_geant(cc, 560, 720, 1.5, t, regard=(0.0, 0.6), lum=0.55))
        c.identity_matrix()
        degrade_vignette(c, (0.05, 0, 0), 0.7)

def sc_regard(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    if k == 0:
        # il cherche : ses pupilles balaient la nuit
        rg = (math.sin(t * 1.3) * 0.9, 0.25 + 0.2 * math.sin(t * 0.7))
        tremble(c, t, 0.8)
        z = 1.9 + 0.08 * bt
        c.set_source_rgb(0.03, 0.04, 0.07); c.paint()
        cam(c, z, 540, 760)
        G.tete_geant(c, 540, 837, 1.4, t, regard=rg, pupille=1.0, cle=(0.7, 0.8, 1.0), fill=(0.08, 0.09, 0.14))
    else:
        # et tu viens de le croiser : les pupilles se fixent sur toi et se rétractent
        p = ease((t - T_CROISE) / 0.15) if t > T_CROISE else 0
        rg = (0.7 * (1 - p), 0.3 * (1 - p))
        c.save(); choc(c, t, [T_CROISE], 1.2, 0.5); tremble(c, t, 1.0)
        z = 1.9 + 0.9 * ease((t - T_CROISE) / 0.6) if t > T_CROISE else 1.9
        c.set_source_rgb(0.03, 0.04, 0.07); c.paint()
        cam(c, z, 540, 760)
        G.tete_geant(c, 540, 837, 1.4, t, regard=rg, pupille=1 - 0.8 * p, cle=(0.75, 0.8, 1.0), fill=(0.08, 0.09, 0.14))
        c.restore()
        degrade_vignette(c, (0.35, 0, 0), 0.5 * p + 0.2)
    degrade_vignette(c, a=0.6)

def sc_fuite(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    # course : travelling latéral, la caméra rebondit à chaque foulée
    bob = abs(math.sin(t * 9)) * 26; rol = 0.02 * math.sin(t * 9)
    c.translate(0, -bob); c.translate(540, 960); c.rotate(rol); c.translate(-540, -960)
    v = 1400
    poser_tile(c, MR.foret_couche(0), -v * 0.15 * st)
    # le géant marche, lentement, mais garde la même distance (à chaque pas, sa tête plonge)
    pas = (st * 1.1) % 1.0; ph = 0.5 - 0.5 * math.cos(pas * 2 * math.pi)
    G.silhouette_geant(c, 620 + 30 * math.sin(st * 0.7), 600 + 40 * ph, 1.25, t, regard=(-0.6, 0.4), lum=0.8)
    c.set_source_rgba(0.35, 0.42, 0.55, 0.1); c.paint()   # brume entre les plans
    poser_tile(c, MR.foret_couche(1), -v * 0.8 * st)
    poser_tile(c, MR.foret_couche(2), -v * 1.9 * st)
    c.identity_matrix()
    degrade_vignette(c, a=0.7)

def sc_arbres(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save()
    choc(c, t, [T_ARRACHE], 1.4, 0.7); tremble(c, t, 1.0)
    RL.poser(c, MR.foret_couche(0)); RL.poser(c, MR.foret_couche(1), 0, 0, 1.05)
    # le sapin arraché : la main descend, se referme, l'arrache avec ses racines
    lift = ease((t - T_ARRACHE) / 0.7) if t > T_ARRACHE else 0
    descente = ease(u / 0.35)
    hy = -500 + 900 * descente - 1400 * lift
    c.save(); c.translate(560, 1900 - 1500 * lift); c.rotate(-0.25 * lift)
    rnd = random.Random(9)
    MR.sapin(c, 0, 0, 1500, (0.05, 0.07, 0.07), rnd, rim=(0.6, 0.7, 0.95), rim_a=0.6)
    if lift > 0:   # racines
        for k in range(9):
            a = math.pi / 2 + (k - 4) * 0.25
            c.move_to(0, 0); c.curve_to(30 * math.cos(a), 60, 120 * math.cos(a), 150, 220 * math.cos(a), 150 + 80 * math.sin(k))
            c.set_source_rgb(0.08, 0.06, 0.05); c.set_line_width(14 - k % 3 * 3); c.stroke()
    c.restore()
    G.main_geant(c, 560, hy, 1.1, math.pi, t, ferme=0.2 + 0.7 * ease((t - (T_ARRACHE - 0.25)) / 0.25), flip=True, **SOMBRE)
    debris(c, 560, 1880, t - T_ARRACHE, 50, 3, 1.2, (0.12, 0.1, 0.08))
    nuage_poussiere(c, 560, 1880, t - T_ARRACHE, 260, (0.3, 0.3, 0.33), 0.5)
    c.restore()
    degrade_vignette(c, a=0.6)

def sc_cimetiere(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save()
    # tu trébuches : la caméra bascule et heurte le sol
    p = ease(min(1, (t - e["t0"]) / max(0.01, T_CHUTE - e["t0"])))
    choc(c, t, [T_CHUTE], 1.3, 0.6)
    c.translate(540, 960); c.rotate(-0.35 * p + 0.12 * (1 - p)); c.translate(-540, -960)
    c.translate(0, 220 * p)
    lev = ease((t - T_CHUTE - 0.4) / 1.0) if t > T_CHUTE + 0.4 else 0
    tete = lambda cc: G.tete_geant(cc, 760 + 80 * math.sin(t * 0.5), 880 - 380 * lev, 0.75, t, regard=(0.0, 0.6), cle=(0.4, 0.45, 0.6),
                                   fill=(0.04, 0.05, 0.08), rim=(0.6, 0.75, 1), rim_k=1.3) if lev > 0 else None
    MR.paysage_cimetiere(c, t, px=0, py=-60, z=1.1, geant=tete)
    c.restore()
    degrade_vignette(c, a=0.65)

def sc_pris(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save(); tremble(c, t, 1.2)
    # vu du sol : le ciel, son visage qui se penche, ses doigts qui se referment autour de toi
    RL.poser(c, MR.ciel(), 0, 250, 1.1)
    G.tete_geant(c, 540, 520 + 60 * ease(u), 0.9 + 0.25 * ease(u), t, regard=(0, 0.75), pupille=0.4, cle=(0.65, 0.75, 1.0), fill=(0.05, 0.06, 0.1))
    f = ease(u / 0.9)
    for sgn in (-1, 1):
        G.main_geant(c, 540 + sgn * 220, 2500, 1.9, sgn * (0.35 - 0.25 * f), t, ferme=0.15 + 0.75 * f, flip=sgn < 0, **SOMBRE)
    c.restore()
    degrade_vignette(c, a=0.6 + 0.3 * f)

def sc_bouche(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    ouv = ease(u / 0.8)
    c.save(); tremble(c, t, 1.0)
    c.set_source_rgb(0.02, 0.03, 0.05); c.paint()
    cam(c, 1.25 + 0.5 * ease(u), 540, 935)
    G.tete_geant(c, 540, 620, 1.5, t, ouv=ouv, regard=(0, 0.5), pupille=0.3, cle=(0.65, 0.75, 1.0), fill=(0.05, 0.06, 0.1))
    c.restore()
    c.set_source(RL.grad_rad(c, 540, 1100, 100, 900, [(0, (0, 0, 0, 0.5 * ouv)), (1, (0, 0, 0, 0))])); c.paint()   # haleine noire
    degrade_vignette(c, a=0.7)

def _bouche_figee(c, t, gris=1.0, flou=0.0):
    c.set_source_rgb(0.02, 0.03, 0.05); c.paint()
    c.save(); cam(c, 1.75, 540, 935)
    G.tete_geant(c, 540, 620, 1.5, 0.0, ouv=1.0, regard=(0, 0.5), pupille=0.3, cle=(0.65, 0.75, 1.0), fill=(0.05, 0.06, 0.1), flou=flou)
    c.restore()
    desaturer(c, gris)

def sc_cloche(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    if t < T_GEL:
        # la cloche de la chapelle sonne toute seule
        c.save(); choc(c, t, [T_DONG], 0.8, 0.6)
        x, y = MR.CHAPELLE
        cam(c, 3.0, x, y - 600)
        MR.paysage_cimetiere(c, t)
        sw = 0.35 * math.sin((t - T_DONG) * 6) * math.exp(-max(0, t - T_DONG) * 1.2) if t > T_DONG else 0
        c.save(); c.translate(x, y - 650); c.rotate(sw)
        c.move_to(-22, 40); c.curve_to(-22, 0, 22, 0, 22, 40); c.close_path(); c.set_source_rgb(0.75, 0.6, 0.3); c.fill()
        c.restore()
        for j in range(3):   # ondes du son
            dt = t - T_DONG - j * 0.12
            if dt > 0:
                c.arc(x, y - 630, 40 + 500 * dt, 0, 2 * math.pi); c.set_source_rgba(0.8, 0.9, 1, max(0, 0.35 - 0.4 * dt)); c.set_line_width(6); c.stroke()
        c.restore()
        degrade_vignette(c, a=0.6)
    else:
        # le temps s'arrête : tout se fige, la salive reste suspendue, les couleurs meurent
        g = ease((t - T_GEL) / 0.35)
        _bouche_figee(c, t, g)
        poussiere(c, 0.0, (0, 0, W, H), 60, (0.85, 0.9, 1), 0.5 * g, 8)
        flash(c, t, T_GEL, (0.8, 0.9, 1), 0.25, 0.6)

def sc_offre(c, e):
    k, bt, u, st, t = e["k"], e["bt"], e["u"], e["st"], e["t"]
    _bouche_figee(c, t, 1.0, 6.0)
    c.set_source_rgba(0, 0, 0.02, 0.45); c.paint()
    tremble(c, t, 0.5)
    if k == 0:
        # elle flotte devant la bouche figée, tend la main : le sablier apparaît
        z = 1.0 + 0.04 * bt
        cam(c, z, 540, 900)
        G.faucheuse(c, 520, 1900, 1.25, t, main_tend=ease(u / 0.6), sablier=0.02 * ease((u - 0.4) / 0.4) if u > 0.4 else 0.0, faux=0.08)
    else:
        # gros plan : le sablier dans sa main d'os, le sable commence à couler... une vie
        p = ease(u)
        cadrer(c, 1.6 + 0.15 * p, 326, 860, 540, 820)
        G.faucheuse(c, 520, 1900, 1.25, t, main_tend=1.0, sablier=0.02 + 0.25 * p, faux=0.08)
    c.identity_matrix()
    degrade_vignette(c, a=0.6)

def sc_accepte(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    _bouche_figee(c, t, 1.0, 8.0)
    c.set_source_rgba(0, 0, 0.02, 0.3); c.paint()
    tremble(c, t, 0.9)
    # ta main tremble, hésite... puis serre la main d'os
    hes = 0.5 + 0.5 * math.sin(t * 5)
    p = ease((u - 0.35) / 0.3) if u > 0.35 else 0.0
    xm = 760 - 120 * p + (1 - p) * 20 * hes
    cadrer(c, 1.5, 500, 1100, 540, 900)
    main_os(c, 230, 1150, 1.5, 1.35, t)
    main_humaine(c, xm, 1350 + 40 * (1 - p), 1.2, -1.2, tend=p)
    if t > T_ACCORD:
        c.identity_matrix()
        dt = t - T_ACCORD
        G.lueur(c, 520, 1030, 500 * min(1, dt * 3), G.CYAN, 0.6 * math.exp(-dt * 2))
        flash(c, t, T_ACCORD, (0.7, 0.95, 1), 0.3, 0.8)
    c.identity_matrix()
    degrade_vignette(c, a=0.65)

def sc_tranche(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    # le temps reprend (couleurs) ; vu de l'intérieur du poing : la faux tranche les doigts
    c.save()
    choc(c, t, [T_TRANCHE], 1.6, 0.6); tremble(c, t, 1.1)
    chute = ease((t - T_TRANCHE - 0.2) / 0.8) if t > T_TRANCHE + 0.2 else 0
    c.translate(0, -900 * chute); c.translate(540, 960); c.rotate(0.4 * chute); c.translate(-540, -960)
    RL.poser(c, MR.ciel(), 0, 250, 1.1)
    G.tete_geant(c, 540, 640, 1.15, t, ouv=0.9, regard=(0, 0.75), pupille=0.3, cle=(0.65, 0.75, 1.0), fill=(0.05, 0.06, 0.1),
                 hurle=1.0 if t > T_TRANCHE else 0.0)
    coupes = 4 if t > T_TRANCHE else 0
    for sgn in (-1, 1):
        G.main_geant(c, 540 + sgn * 220, 2500, 1.9, sgn * 0.1, t, ferme=0.9, flip=sgn < 0, doigts_coupes=coupes, **SOMBRE)
    if t > T_TRANCHE:   # doigts tranchés qui volent
        dt = t - T_TRANCHE; rnd = random.Random(4)
        for j in range(8):
            a = rnd.uniform(-2.6, -0.5); v = rnd.uniform(500, 1100)
            x = 540 + rnd.uniform(-450, 450) + math.cos(a) * v * dt; y = 1200 + math.sin(a) * v * dt + 1400 * dt * dt
            c.save(); c.translate(x, y); c.rotate(rnd.uniform(0, 6) + dt * rnd.uniform(-9, 9))
            c.move_to(-110, 0); c.line_to(110, 0); c.set_source(RL.grad_lin(c, 0, -35, 0, 35, [(0, (0.42, 0.42, 0.46)), (0.5, (0.3, 0.3, 0.33)), (1, (0.12, 0.12, 0.14))]))
            c.set_line_width(70); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.move_to(-20, -32); c.line_to(-20, 32); c.set_source_rgba(0.08, 0.08, 0.1, 0.6); c.set_line_width(4); c.stroke()
            c.save(); c.translate(105, 0); c.scale(0.6, 1); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.42, 0.4, 0.32); c.fill()
            c.arc(-110, 0, 30, 0, 2 * math.pi); c.set_source_rgb(0.12, 0.02, 0.03); c.fill()
            c.restore()
        sang_noir(c, 540, 1300, dt, 60, 2, 1.3)
    c.restore()
    if t < T_TRANCHE + 0.3:
        G.lame_trace(c, [(x_, 1250 + 180 * math.sin(x_ / 300)) for x_ in range(-100, 1200, 30)], (t - T_TRANCHE + 0.12) / 0.18, w=46)
    if bt < 0.25:   # retour des couleurs
        desaturer(c, 1 - bt / 0.25)
    flash(c, t, T_TRANCHE, (0.8, 0.98, 1), 0.2, 0.7)
    degrade_vignette(c, a=0.55)

def sc_charge(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save()
    choc(c, t, [T_CHARGE], 1.0, 0.8); tremble(c, t, 1.0)
    p = ease((t - T_CHARGE) / 0.5) if t > T_CHARGE else 0.0
    def geant(cc):
        G.tete_geant(cc, 700 - 120 * p, 760 + 200 * p, 0.95 + 0.9 * p, t, ouv=0.6 + 0.4 * ease(u / 0.3), hurle=1.0, regard=(-0.5, 0.4),
                     sang=0.6, cle=(0.6, 0.7, 0.95), fill=(0.04, 0.05, 0.09), rim=(0.6, 0.75, 1))
        if p > 0:
            G.main_geant(cc, 880, 2200, 1.6 * (0.7 + 0.5 * p), -0.6 + 0.2 * p, t, ferme=0.1, doigts_coupes=4, **SOMBRE)
    cam(c, 1.05 + 0.1 * p, 540, 1100)
    MR.paysage_cimetiere(c, t, geant=geant, entre=lambda cc: G.faucheuse(cc, 330, 1780, 0.85, t, faux=-0.35, flip=False))
    c.restore()
    degrade_vignette(c, a=0.6)

def sc_ecrase(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    x, y = MR.CHAPELLE
    c.save()
    choc(c, t, [T_ECRASE], 2.0, 0.9); tremble(c, t, 0.9)
    cam(c, 1.7, x, y - 250)
    MR.paysage_cimetiere(c, t)
    p = ease((t - (T_ECRASE - 0.3)) / 0.3) if t > T_ECRASE - 0.3 else 0
    if t < T_ECRASE:   # projetée contre le mur
        G.faucheuse(c, x - 600 + 560 * p, y - 40, 0.55, t, faux=-0.6, flotte=False)
    else:
        # fissures dans la pierre
        rnd = random.Random(2)
        for j in range(9):
            a = rnd.uniform(0, 2 * math.pi); px, py = x, y - 180
            c.move_to(px, py)
            for _ in range(5):
                px += math.cos(a) * rnd.uniform(20, 60); py += math.sin(a) * rnd.uniform(20, 60); a += rnd.uniform(-0.6, 0.6); c.line_to(px, py)
            c.set_source_rgba(0, 0, 0, 0.9); c.set_line_width(4); c.stroke()
    # le poing (main fermée) qui s'abat
    G.main_geant(c, x + 600 - 380 * p, y - 800 + 620 * p, 0.8, -1.9 + 0.3 * p, t, ferme=1.0, doigts_coupes=4, **SOMBRE)
    debris(c, x, y - 180, t - T_ECRASE, 60, 5, 0.9, (0.3, 0.3, 0.32), (5, 22))
    nuage_poussiere(c, x, y - 100, t - T_ECRASE, 260, (0.4, 0.4, 0.45), 0.7)
    c.restore()
    flash(c, t, T_ECRASE, (1, 1, 1), 0.15, 0.8)
    degrade_vignette(c, a=0.6)

def sc_releve(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    x, y = MR.CHAPELLE
    c.save(); tremble(c, t, 0.7)
    cam(c, 1.5 + 0.1 * u, x, y - 300)
    MR.paysage_cimetiere(c, t)
    # elle émerge des gravats, se redresse ; les yeux se rallument
    p = ease(u / 0.6)
    c.save(); c.translate(x - 20, y + 20); c.rotate(-1.2 * (1 - p)); c.translate(-(x - 20), -(y + 20))
    G.faucheuse(c, x - 20, y + 20 + 80 * (1 - p), 0.62, t, faux=-0.2 * (1 - p), yeux=0.15 + 1.6 * ease((t - T_YEUX) / 0.2) if t > T_YEUX else 0.15,
                cle=(0.5, 0.65, 0.95), flotte=False)
    c.restore()
    # gravats et poussière qui retombent
    rnd = random.Random(6)
    for j in range(26):
        px = x + rnd.uniform(-260, 260); py = y + rnd.uniform(-40, 30)
        c.save(); c.translate(px, py); c.rotate(rnd.uniform(0, 3)); c.rectangle(-rnd.uniform(10, 30), -rnd.uniform(8, 20), rnd.uniform(20, 60), rnd.uniform(16, 40))
        g = rnd.uniform(0.15, 0.3); c.set_source_rgb(g, g, g * 1.05); c.fill(); c.restore()
    nuage_poussiere(c, x, y, 1.0 + bt, 300, (0.4, 0.4, 0.45), 0.5, 3)
    if t > T_YEUX:
        G.lueur(c, x - 20, y - 300, 400, G.CYAN, 0.35 * math.exp(-(t - T_YEUX) * 2))
    c.restore()
    degrade_vignette(c, a=0.6)

def sc_coup(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    c.save()
    choc(c, t, [T_COUP], 1.5, 0.5); choc(c, t, [T_FEND], 1.0, 0.8); tremble(c, t, 0.8)
    c.set_source_rgb(0.02, 0.03, 0.05); c.paint()
    RL.poser(c, MR.ciel(), 0, 200, 1.2)
    f = ease((t - T_FEND) / 0.7) if t > T_FEND else 0.0
    cam(c, 1.25 - 0.15 * f, 540, 800)
    G.tete_geant(c, 540, 800, 1.3, t, ouv=0.7, hurle=1, regard=(0.3, 0.2), pupille=0.3, sang=0.5, fendu=max(0.001, f) if t > T_COUP else 0.0,
                 cle=(0.65, 0.75, 1.0), fill=(0.05, 0.06, 0.1))
    if t > T_COUP:
        sang_noir(c, 540, 800, t - T_COUP, 50, 7, 1.2, (1, -0.4))
    c.restore()
    # la faux traverse l'écran en diagonale, la silhouette de la Faucheuse passe devant
    pc = (t - T_COUP + 0.15) / 0.2
    G.lame_trace(c, [(1180 - i * 34, 220 + i * 46) for i in range(40)], pc, w=60)
    if -0.3 < t - T_COUP < 0.25:
        q = (t - T_COUP + 0.3) / 0.55
        G.faucheuse(c, 1300 - 1600 * q, 2300 - 700 * q, 1.6, t, faux=-1.2 + 2.0 * q, cle=(0.3, 0.35, 0.5), flou=4, flotte=False)
    flash(c, t, T_COUP, (0.8, 1, 1), 0.15, 0.8)
    degrade_vignette(c, a=0.55)

def sc_victoire(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    x, y = MR.CHAPELLE
    c.save(); choc(c, t, [T_SOL], 1.8, 1.0); tremble(c, t, 0.6)
    t_bas = at("victoire0", 0.18)
    p = ease(min(1, max(0, (t - t_bas) / (T_SOL - t_bas)))) ** 1.6
    def geant(cc):
        if p < 1:   # il bascule en arrière et disparaît derrière la colline
            cc.save(); cc.translate(760, 1500); cc.rotate(0.5 * p); cc.translate(-760, -1500)
            G.tete_geant(cc, 760, 640 + 760 * p * p, 1.0, t, ouv=0.4, fendu=0.35 + 0.3 * p, cle=(0.6, 0.68, 0.9), fill=(0.06, 0.07, 0.11), rim=(0.6, 0.75, 1), rim_k=1.5)
            cc.restore()
    cam(c, 1.05 + 0.04 * u, 540, 1100)
    MR.paysage_cimetiere(c, t, geant=geant,
                         entre=lambda cc: (nuage_poussiere(cc, 760, 1180, t - T_SOL, 420, (0.35, 0.36, 0.42), 0.7, 4),
                                           G.faucheuse(cc, 420, 1800, 0.95, t, faux=0.15, yeux=1.3, cle=(0.25, 0.3, 0.45), rim=(0.6, 0.9, 1), rim_k=1.6)))
    c.restore()
    degrade_vignette(c, a=0.6)

def sc_aube(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.4)
    cam(c, 1.05 + 0.04 * st, 540, 1200)
    RL.poser(c, MR.tente_interieur(True))
    porte_tente(c, t, True)
    vib = 1.0 if t > T_SONNE else 0.0
    telephone(c, 560, 900, 1.05, t, "appel", vib * (0.5 + 0.5 * math.sin(t * 7) > 0.3))
    c.identity_matrix()
    c.set_source_rgba(1, 0.9, 0.75, 0.08); c.paint()
    degrade_vignette(c, a=0.4)

def sc_appel(c, e):
    bt, u, st, t = e["bt"], e["u"], e["st"], e["t"]
    tremble(c, t, 0.7)
    cam(c, 1.0 + 0.6 * ease(u), 560, 1000)
    RL.poser(c, MR.tente_interieur(True))
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    telephone(c, 560, 1000, 1.25, t, "message")
    c.identity_matrix()
    degrade_vignette(c, a=0.6)

def sc_fin(c, tf):
    """Après la dernière phrase : sur ton duvet, le sablier. Le sable s'est arrêté. Puis noir."""
    c.save(); tremble(c, tf + 80, 0.5)
    cam(c, 1.2 + 0.25 * ease(tf / 2.0), 540, 1250)
    RL.poser(c, MR.tente_interieur(True))
    c.set_source_rgba(0.02, 0.03, 0.08, 0.55); c.paint()
    G.lueur(c, 540, 1150, 500, (0.9, 0.8, 0.5), 0.25)
    c.save(); c.translate(540, 1150); c.scale(2.6, 2.6); G._sablier(c, 0, 0, 1.0, tf); c.restore()
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.0); c.paint()
    if tf > 0.9:   # deux yeux cyan s'allument dans l'ombre de l'entrée
        a = min(1, (tf - 0.9) / 0.3)
        for sgn in (-1, 1):
            G.lueur(c, 540 + sgn * 40, 620, 70, G.CYAN, 0.5 * a); c.arc(540 + sgn * 40, 620, 8, 0, 2 * math.pi); c.set_source_rgba(0.85, 1, 1, a); c.fill()
    if tf > 1.9:
        c.set_source_rgba(0, 0, 0, min(1, (tf - 1.9) / 0.4)); c.paint()

SCENES = {
    "lac": sc_lac, "tente": sc_tente, "ombre": sc_ombre, "geant": sc_geant, "regard": sc_regard, "fuite": sc_fuite, "arbres": sc_arbres,
    "cimetiere": sc_cimetiere, "pris": sc_pris, "bouche": sc_bouche, "cloche": sc_cloche, "offre": sc_offre, "accepte": sc_accepte,
    "tranche": sc_tranche, "charge": sc_charge, "ecrase": sc_ecrase, "releve": sc_releve, "coup": sc_coup, "victoire": sc_victoire,
    "aube": sc_aube, "appel": sc_appel,
    "rev_geant": lambda c, e: H1.sc_revelation(c, e, G.carte_geant, (1, 0.8, 0.6), (0.85, 0.25, 0.2), "LE GÉANT QUI SOURIT", "sang"),
    "rev_faucheuse": lambda c, e: H1.sc_revelation(c, e, G.carte_faucheuse, (0.8, 0.95, 1), (0.3, 0.8, 1), "LA FAUCHEUSE", "glace"),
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
    if sc in ("lac", "geant") and b["k"] == 0:
        for k in range(4):   # herbes hautes au premier plan
            x = 60 + k * 320 + 15 * math.sin(t * 0.9 + k)
            H1._flou_trait(c, [(x, H + 60), (x + 40 * math.sin(t * 0.7 + k), 1560 - 70 * (k % 2))], 26, (0.01, 0.015, 0.015), 0.85)
    elif sc in ("cimetiere", "charge", "victoire"):
        x = 1020 + 20 * math.sin(t * 0.3)   # grille rouillée au premier plan
        H1._flou_trait(c, [(x, -100), (x + 10, H + 100)], 60, (0.01, 0.01, 0.015), 0.9)


# --------------------------------------------------------------------------- transitions et pellicule
TYPES_TRANS = ("whip", "zoom", "glitch", "whip", "flash", "zoom")
_scs = []
for b_ in BEATS:
    if b_["k"] == 0 and not b_["op"].get("rev"): _scs.append(b_["sc"])
TRANS = {sc_: TYPES_TRANS[i % len(TYPES_TRANS)] for i, sc_ in enumerate(_scs)}
TRANS.update({"tente": "zoom", "ombre": "glitch", "geant": "whip", "regard": "zoom", "fuite": "whip", "arbres": "glitch", "cimetiere": "whip",
              "pris": "glitch", "bouche": "zoom", "cloche": "flash", "offre": "zoom", "accepte": "zoom", "tranche": "flash", "charge": "whip",
              "ecrase": "glitch", "releve": "zoom", "coup": "whip", "victoire": "flash", "aube": "flash", "appel": "zoom"})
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
    # nuit au lac : vent léger, criquets absents... un corbeau
    boucle(S(457046), 0, at("cloche0") + 0.3, 0.55)
    add(1.0, S(361470), 0.35, 0.5)
    # le sol tremble, les pas énormes
    add(T_TREMBLE, R.AMB.sub(1.4, f0=40, f1=25), 0.7)
    for ti in T_BOUM:
        add(ti - 0.105, P(S(157245), 0.6), 1.1); add(ti, R.AMB.sub(0.9, f0=45, f1=22), 1.0)
    # l'ombre passe : souffle énorme, tissu qui frémit
    add(at("ombre0") + 0.2, P(wh, 0.45), 0.9); add(at("ombre0") + 0.3, P(part(S(93346), 0, 1.5), 0.6), 0.4)
    for j in range(2):
        add(at("ombre0") + 0.2 + j * 1.0, P(S(157245), 0.55), 0.6)
    # le visage au-dessus des sapins ; il sourit
    add(at("geant0") + 0.3, R.AMB.montee(1.6, seed=4), 0.3)
    add(T_SOURIT - 0.294, S(475094), 0.5); add(T_SOURIT - 0.105, S(222517), 0.9); add(T_SOURIT, R.AMB.sub(1.2, f0=50, f1=28), 0.7)
    add(T_SOURIT + 0.1, P(S(234044), 0.6), 0.6)   # rire chuchoté grave
    # révélations
    for key in ("rev_geant0", "rev_faucheuse0"):
        add(at(key) - 0.105, S(157245), 0.9); add(at(key), R.AMB.sub(), 0.8)
        add(at(key) - 1.748, S(648534), 0.8); add(at(key) - 0.294, S(475094), 0.5)
        add(at(key) - 1.2, R.AMB.montee(1.2, seed=3), 0.25)
    # son regard : cœur, puis le verrou des pupilles
    x = at("regard0")
    for j in range(4): add(x + j * 0.75 - 0.173, S(22440), 0.5)
    add(T_CROISE - 0.12, P(S(169727), 1.2), 0.9); add(T_CROISE, R.AMB.sub(1.0, f0=60, f1=30), 0.8)
    x = T_CROISE + 0.3; j = 0
    while x < at("fuite0"):
        add(x - 0.173, S(22440), 0.8); x += 0.45; j += 1
    # la fuite : pas du géant lents et lourds, ton souffle
    for ti in T_PAS:
        add(ti - 0.105, P(S(157245), 0.55), 0.9); add(ti, R.AMB.sub(0.7, f0=45, f1=25), 0.8)
    add(at("fuite0"), P(part(S(234044), 0, 2.5), 1.3), 0.35)
    # les sapins arrachés
    add(T_ARRACHE - 0.2, P(S(558969), 0.5), 0.7); add(T_ARRACHE - 0.141, P(S(507756), 0.5), 1.2)
    add(T_ARRACHE - 0.105, S(157245), 0.8); add(T_ARRACHE, R.AMB.sub(1.2, f0=50, f1=25), 0.8)
    add(T_ARRACHE + 0.1, P(S(181773), 0.5), 0.6)
    # chute dans le cimetière, corbeaux
    add(T_CHUTE - 0.1, P(S(222517), 0.8), 0.8); add(at("cimetiere0") + 0.8, S(361470), 0.6, -0.4)
    # ses doigts se referment ; le sourire s'ouvre
    add(at("pris0") + 0.1, P(part(S(93346), 0, 1.8), 0.55), 0.8); add(at("pris0"), R.AMB.montee(1.5, seed=6), 0.3)
    add(at("bouche0") + 0.05, P(S(445987), 0.55), 0.8); add(at("bouche0") + 0.2, P(S(234044), 0.5), 0.8)
    # la cloche : DONG, puis silence (le temps s'arrête)
    add(T_DONG - 0.05, P(S(648534), 0.45), 1.3); add(T_DONG, R.AMB.sub(2.5, f0=65, f1=60), 0.5)
    add(T_GEL - 0.3, R.AMB.inverse(S(475094), dur=0.4), 0.5)
    boucle(S(188033), T_GEL + 0.1, T_ACCORD, 0.5)        # tic-tac du sablier
    # le marché
    add(at("offre0") + 0.4, P(S(234044), 0.75), 0.5, -0.3)
    add(at("offre1") + 0.3, P(S(562292), 0.6), 0.4)
    add(T_ACCORD - 0.1, S(222517), 0.9); add(T_ACCORD, R.AMB.sub(1.4, f0=55, f1=28), 0.8)
    # le temps reprend : la faux tranche les doigts
    add(at("tranche0") + 0.05, R.AMB.inverse(S(475094), dur=0.3), 0.5)
    add(T_TRANCHE - 0.35, P(wh, 1.4), 0.8); add(T_TRANCHE - 0.05, S(323526), 1.2); add(T_TRANCHE - 0.05, S(118792), 0.9)
    add(T_TRANCHE + 0.1, P(S(449439), 0.5), 0.9)          # le géant hurle (cri grave)
    add(T_TRANCHE + 0.05, P(S(637823), 1.4), 0.4)
    # il charge
    add(T_CHARGE - 0.2, P(part(S(449439), 0.2, 2.6), 0.45), 1.1); add(T_CHARGE - 0.105, S(157245), 0.9)
    add(T_CHARGE - 0.5, P(wh, 0.7), 0.8)
    # il l'écrase contre la chapelle
    add(T_ECRASE - 0.105, S(157245), 1.2); add(T_ECRASE, R.AMB.sub(1.8, f0=45, f1=22), 1.1)
    add(T_ECRASE - 0.02, P(S(558969), 0.7), 0.9); add(T_ECRASE + 0.05, P(S(648534)[int(1.5 * sr):], 0.7), 0.7)
    add(T_ECRASE + 0.3, P(S(445987), 0.8), 0.5)
    # elle se relève : os qui craquent, yeux qui s'allument
    add(at("releve0") + 0.2, P(S(445987), 1.1), 0.7); add(T_YEUX - 0.05, P(S(260554), 1.3), 0.7); add(T_YEUX, R.AMB.sub(1.0, f0=70, f1=40), 0.5)
    # le coup final
    add(T_COUP - 0.6, R.AMB.montee(0.6, seed=8), 0.4); add(T_COUP - 0.3, P(wh, 1.3), 0.9)
    add(T_COUP - 0.05, S(323526), 1.3); add(T_COUP - 0.05, S(471095), 0.7)
    add(T_FEND - 0.141, P(S(507756), 0.6), 1.0); add(T_FEND, R.AMB.sub(1.4, f0=50, f1=25), 0.9)
    # il s'effondre
    add(at("victoire0") + 0.1, P(part(S(449439), 0.2, 2.0), 0.4), 0.8)
    add(T_SOL - 0.105, P(S(157245), 0.7), 1.4); add(T_SOL, R.AMB.sub(2.2, f0=40, f1=20), 1.2)
    add(T_SOL + 0.5, S(361470), 0.5, 0.4)
    # l'aube : oiseaux, le téléphone vibre
    add(at("aube0"), part(S(414710), 0, 7), 0.5, 0.2)
    for j in range(4):
        add(T_SONNE + j * 0.9, P(part(S(268108), 0, 0.5, 0.02), 0.5), 0.8)
        add(T_SONNE + j * 0.9 + 0.15, P(part(S(268108), 0, 0.5, 0.02), 0.5), 0.8)
    # le message : grave qui s'installe
    add(at("appel0") + 0.2, R.AMB.sub(2.5, f0=55, f1=30), 0.5)
    add(at("appel0") + 0.3, S(457046)[:int(4 * sr)], 0.4)
    tf = BEATS[-1]["t0"] + BEATS[-1]["d"]
    add(tf + 0.2, P(S(188033), 0.8)[:int(0.9 * sr)], 0.6)    # tic-tac qui s'arrête
    add(tf + 0.9, P(S(234044), 0.7), 0.9)
    add(tf + 1.9 - 0.105, S(157245), 0.9); add(tf + 1.9, R.AMB.sub(2.0, f0=55, f1=25), 0.9)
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
    d = "/tmp/claude-0/s/139923027966/scratchpad/voix/geant"; os.makedirs(d, exist_ok=True)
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

def render(out, cb=B_FAUCHEUSE, cr=R_GEANT, nproc=4):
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
    out = sys.argv[1] if len(sys.argv) > 1 else "histoire_geant.mp4"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print(f"roue {R.DUR:.1f} s + histoire {DUREE:.1f} s = {TOTAL:.1f} s")
    render(out, B_FAUCHEUSE, R_GEANT, n); print("ok ->", out)
