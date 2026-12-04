"""Noms des personnages pensés pour la voix off (Fish Audio, voix Brandon).

NOMS[ancien] = (nom affiché sur la carte, texte à faire lire à la voix)
Dans le texte voix, « ... » crée une courte pause dramatique avant la chute du nom.
"""

NOMS = {
    # ---------------- roue bleue (sauveurs)
    "L'HOMME AU CHAPEAU":  ("Le Visiteur de Trois Heures", "Le Visiteur... de trois heures."),
    "TEKE TEKE":           ("La Fille des Rails", "La Fille... des Rails."),
    "LA LLORONA":          ("La Pleureuse", "La... Pleureuse."),
    "LE GOLEM":            ("Le Colosse d'Argile", "Le Colosse... d'Argile."),
    "BIGFOOT":             ("La Bête des Bois", "La Bête... des Bois."),
    "MOTHMAN":             ("Le Présage", "Le... Présage."),
    "LE WENDIGO":          ("L'Affamé", "L'Affamé."),
    "KUCHISAKE-ONNA":      ("La Bouche Fendue", "La Bouche... Fendue."),
    "LE NINJA RENARD":     ("L'Enfant Scellé", "L'Enfant... Scellé."),
    "LE PIRATE AU CHAPEAU DE PAILLE": ("Le Sourire Élastique", "Le Sourire... Élastique."),
    "LE SORCIER AUX YEUX BANDÉS":     ("L'Aveugle Infini", "L'Aveugle... Infini."),
    "LE GARÇON MAUDIT":    ("Le Réceptacle", "Le... Réceptacle."),
    "LE POURFENDEUR":      ("La Lame Écarlate", "La Lame... Écarlate."),
    "LA GOULE":            ("Le Dévoreur", "Le... Dévoreur."),
    "LA FAUCHEUSE":        ("La Faucheuse", "La... Faucheuse."),
    "LE VAMPIRE":          ("Le Comte Sanglant", "Le Comte... Sanglant."),
    # ---------------- roue rouge (cauchemars)
    "BABA YAGA":           ("La Sorcière aux Os", "La Sorcière... aux Os."),
    "LE CAVALIER SANS TÊTE": ("Le Cavalier Décapité", "Le Cavalier... Décapité."),
    "BLOODY MARY":         ("La Dame du Miroir", "La Dame... du Miroir."),
    "CHUPACABRA":          ("Le Suceur de Sang", "Le Suceur... de Sang."),
    "LE MIMIC":            ("Le Voleur de Voix", "Le Voleur... de Voix."),
    "LE PANTIN":           ("La Poupée Cousue", "La Poupée... Cousue."),
    "LE SANS-VISAGE":      ("L'Homme Sans Visage", "L'Homme... sans Visage."),
    "LE HURLEUR":          ("Le Cri Éternel", "Le Cri... Éternel."),
    "LE ROI DES FLÉAUX":   ("Le Roi Maudit", "Le Roi... Maudit."),
    "LE FLÉAU RECOUSU":    ("Le Tisseur d'Âmes", "Le Tisseur... d'Âmes."),
    "LE DÉMON AUX SIX YEUX": ("Le Démon de la Lune", "Le Démon... de la Lune."),
    "LE TITAN SOURIANT":   ("Le Géant qui Sourit", "Le Géant... qui Sourit."),
    "LE CLOWN":            ("Le Rieur", "Le... Rieur."),
    "LA NONNE":            ("La Sœur Damnée", "La Sœur... Damnée."),
    "LE RENARD À NEUF QUEUES": ("La Bête aux Neuf Queues", "La Bête... aux Neuf Queues."),
    "L'ARAIGNÉE":          ("La Mère Araignée", "La Mère... Araignée."),
}


def renommer(liste):
    """Remplace le nom affiché de chaque carte (tuple nom, étoiles, draw, décor, teinte)."""
    return [(NOMS.get(p[0], (p[0],))[0],) + tuple(p[1:]) for p in liste]


def voix(nom_affiche):
    for aff, v in NOMS.values():
        if aff == nom_affiche:
            return v
    return nom_affiche
