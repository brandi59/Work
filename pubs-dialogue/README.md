# Pubs TikTok Shop en dialogue

Format « embrouille de couple » : nos deux personnages (lui et elle) se disputent, puis le produit règle le problème.
Les règles sont dans `CLAUDE.md`, section « Workflow pubs dialogue ».

## Modèle (`modele/`)
Pub de référence : Sweet Box Mini 7 en 1 (voiture la nuit sous la pluie, 29,9 s).

| Fichier | Rôle |
|---|---|
| `base_personnages.html` | Dessin vectoriel des personnages (rig : bras articulés, yeux, bouche) et styles communs (sous-titres, barre d'achat, puces). |
| `girl.py` | Transforme le personnage masculin en personnage féminin (`make_girl`). |
| `build.py` | Génère `ad.html` : décors, scènes, transitions, éléments à l'écran. **À réécrire à chaque pub** (nouveau décor, nouvelles transitions). |
| `anim_head.js` | Outils d'animation, expressions (`EX`), poses, synchro labiale, accessoires tenus en main. |
| `anim_body.js` | Timeline de la pub : poses par réplique, caméra qui suit celui qui parle, transitions, bruitages (`SFX`). **À réécrire à chaque pub.** |
| `words1.json` | Mots de la voix calés au temps : `[mot, début, fin, coupure, locuteur]` (locuteur 0 = lui, 1 = elle). |
| `render.js` | Rendu Playwright image par image (30 i/s) : `node render.js 1` ou aperçus `node render.js 1 0.5,3.2,8`. |
| `mix.py` | Mixage voix + musique + pluie/ambiance + bruitages, export MP4 : `python3 mix.py 1 <nom_du_fichier>`. |

## Étapes
1. Dossier de travail dans le scratchpad, avec `fonts/` (Anton, Montserrat 600/800/900), `sfx/`, `assets/` (recadrages de la fiche), `audio/`.
2. Voix : une génération par personnage (jamais les deux voix dans un seul appel), répliques séparées par `[long pause]`, puis découpe, recollage dans l'ordre avec 0,12 s entre les répliques, chaîne ffmpeg de la section 2, `atempo` ≤ 1,1.
3. Transcription locale (faster-whisper) pour caler `words1.json`, puis `env.js` (enveloppe pour la bouche).
4. `python3 build.py`, puis `(cat anim_head.js; echo 'let GUY=[],GIRL=[];'; cat anim_body.js) > anim.js`.
5. Aperçus, corrections, rendu complet, mixage, vérification des transitions (10 i/s) et du volume (≈ −13 LUFS).

Les vidéos, audios et images ne sont jamais commités (voir `.gitignore`).
