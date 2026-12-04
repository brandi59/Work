"""Planche de contrôle : images clés d'une histoire Roue, rendues sans voix (aucun crédit Fish Audio).

Usage (depuis le scratchpad, jamais depuis le dépôt) :
  python3 -I /home/user/Work/format-roue/planche.py histoire_couvent planche.jpg "couloir0@0.5,nonne1@0.8,duel0@0.5"
Une clé = <scène><n° du plan dans la scène>@<avancement 0..1>. Le module doit définir TIRAGE = (bleu, rouge).
"""
import importlib, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
os.environ.setdefault("SANS_VOIX", "1")
import numpy as np, cairo, cv2
import roue as R

mod, out, keys = sys.argv[1].removesuffix(".py"), sys.argv[2], sys.argv[3].split(",")
P = importlib.import_module(mod); cb, cr = P.TIRAGE
imgs = []
for k in keys:
    key, u = k.split("@"); th = P.at(key, float(u)); t = R.DUR + th
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, P.W, P.H); c = cairo.Context(surf)
    c.set_source_rgb(0, 0, 0); c.paint(); P.frame_total(c, t, cb, cr); surf.flush()
    arr = np.ndarray((P.H, P.W, 4), np.uint8, surf.get_data()).copy()
    P.fx_post(arr, th); P.post_reel(arr, int(t * 30), t)
    im = cv2.resize(arr[..., :3], (270, 480)); cv2.putText(im, k, (5, 18), 0, 0.5, (0, 255, 255), 1); imgs.append(im)
while len(imgs) % 6: imgs.append(np.zeros_like(imgs[0]))
cv2.imwrite(out, np.vstack([np.hstack(imgs[i:i + 6]) for i in range(0, len(imgs), 6)]))
print("planche ->", out)
