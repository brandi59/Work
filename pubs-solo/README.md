# Pub solo (format par défaut depuis le 21/12)

Modèle validé : coffret Inessance v2, avec l'homme seul et la voix off « Brandon ».

Fichiers dans `modele/` (code seulement, aucun média) :
- `decor.py` : décor SVG (marché de Noël) et accessoires (`PUMP` = produit détouré, `SER` = billet de 10 €).
- `head.py` + `tail.py` → `build.py` → `ad.html`.
- `anim_head.js` + `anim_body.js` → `anim.js`.
- `voice.py` : chaîne ffmpeg, atempo, enveloppe de la bouche, horaires des mots par whisper.
- `words1.json` : mots horodatés `[mot, début, fin, coupure, 0]`.
- `render.js` (Playwright, 30 i/s) puis `mix.py` (voix, musique −19 dB, ambiance −21 dB, bruitages).

Assemblage :
`cat head.py tail.py > build.py && python3 build.py && (cat anim_head.js; echo 'let GUY=[],GIRL=[];'; cat anim_body.js) > anim.js`

Aperçu : `node render.js 1 t1,t2`. Rendu : `node render.js 1 && python3 mix.py 1 <nom>`.

Mix final réglé à environ −14 LUFS (ici `volume=-1.2dB`).
