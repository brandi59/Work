"""Tirage au sort du format Roue : un sauveur (roue bleue) et un cauchemar (roue rouge).

Exclut les duos déjà utilisés (duos_utilises.json) et les personnages du dernier duo,
pour que deux vidéos d'affilée ne se ressemblent pas.

Usage :
  python3 tirage.py                   # tire un duo et l'affiche
  python3 tirage.py --noter FICHIER   # tire un duo et l'enregistre (FICHIER = histoire_xxx.py)
  python3 tirage.py --liste           # liste les personnages des deux roues
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roue as R

ICI = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(ICI, "duos_utilises.json")


def charger():
    return json.load(open(FICHIER, encoding="utf-8"))


def tirer(rng=random):
    data = charger(); duos = {(d["bleu"], d["rouge"]) for d in data["duos"]}
    dernier = data["duos"][-1] if data["duos"] else None
    choix = [(b, r) for b in range(len(R.BLEUE)) for r in range(len(R.ROUGE))
             if (b, r) not in duos and not (dernier and (b == dernier["bleu"] or r == dernier["rouge"]))]
    return rng.choice(choix)


if __name__ == "__main__":
    if "--liste" in sys.argv:
        for i, c in enumerate(R.BLEUE): print(f"bleue {i:2d}  {c[0]}  ({c[2].__name__})")
        for i, c in enumerate(R.ROUGE): print(f"rouge {i:2d}  {c[0]}  ({c[2].__name__})")
        sys.exit()
    b, r = tirer(random.SystemRandom())
    print(f"Sauveur  (bleue {b}) : {R.BLEUE[b][0]}  — carte {R.BLEUE[b][2].__name__}, décor {R.BLEUE[b][3].__name__}")
    print(f"Cauchemar (rouge {r}) : {R.ROUGE[r][0]}  — carte {R.ROUGE[r][2].__name__}, décor {R.ROUGE[r][3].__name__}")
    if "--noter" in sys.argv:
        hist = sys.argv[sys.argv.index("--noter") + 1]
        data = charger(); data["duos"].append({"bleu": b, "rouge": r, "histoire": hist})
        json.dump(data, open(FICHIER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("duo enregistré dans duos_utilises.json")
