# Workflow montage TikTok — @chatvapasss (Spongi)

Contenu : Dragon Ball / JoJo façon « Le savais-tu ? », repris de vidéos anglaises ou espagnoles et traduit en français.

> Dès qu'un lien vidéo est envoyé : lancer tout le workflow automatiquement, sans redemander.

## 1. Texte
1. Recevoir le lien TikTok de la vidéo.
2. Récupérer la transcription via **Tokscript**.
3. Traduire en français et l'envoyer.
4. Garder le texte traduit **tel quel** (pas d'accroche, d'apport perso ni de boucle ajoutés).

## 2. Voix off (Fish Audio) — recette « Bishop/Euphoria » (validée le 17/11, à utiliser pour TOUTES les voix off)
**Génération**
- Voix clonée « Brandon » : `64854779388d437591ac30c617816cc4`, modèle **s2.1-pro**.
- Accroche (2 premières phrases) : générée à part avec la balise `[excited]`.
- Reste du script : un seul appel, **sans balise**.
- Aucun autre réglage (pas de vitesse, pitch ou émotion en plus).
- Pas de retranscription Fish Audio de la voix off.

**Après Fish Audio (ffmpeg)**
- Suppression des blancs : pauses ≥ 60 ms coupées, 25 ms gardés de chaque côté.
- Égalisation : coupe sous 90 Hz, −3,5 dB à 220 Hz, −1,5 dB à 500 Hz, +3,5 dB à 3200 Hz, +4 dB au-dessus de 8500 Hz.
- Débruitage léger, de-esser, compression douce (seuil −22 dB, ratio 2,5).
- Normalisation à −13 LUFS.
- Exemple de chaîne : `highpass=f=90,equalizer=f=220:t=q:w=1:g=-3.5,equalizer=f=500:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=3.5,highshelf=f=8500:g=4,afftdn=nr=8,deesser,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150,loudnorm=I=-13:TP=-1.5:LRA=11`
- Vidéo Diego (17/11) : voix accélérée de 7 % au montage (`atempo=1.07`).

## 3. Montage (autonome, sans AI Producer)
Ne pas demander d'ID de projet : tout se fait à partir du lien TikTok.
1. Télécharger la vidéo source depuis le lien TikTok avec **yt-dlp** :
   `pip install yt-dlp` si besoin, puis `yt-dlp -o source.mp4 -f "best[ext=mp4]/best" <lien>` (dans le scratchpad).
2. Retirer les blancs de l'audio (ffmpeg `silenceremove`).
3. Voix à vitesse naturelle (1.1x max).
4. Monter localement avec **ffmpeg**.
5. **Retirer les sous-titres d'origine (texte incrusté)** au lieu de les couper au recadrage :
   - `pip install opencv-python-headless numpy` si besoin, puis
     `python3 test-sous-titres/desub_auto.py <source.mp4> <source_sans_st.mp4>` (repère seul la zone des sous-titres, ~1 min par minute de vidéo).
   - Vérifier sur plusieurs images qu'il ne reste aucun sous-titre ; sinon refaire une passe ciblée avec `DESUB_RATIO=0.18` (ou ajuster les seuils dans `test-sous-titres/detect.py`).
6. Format 9:16 : image recadrée au centre (sans couper pour les sous-titres), fond flou.
7. Ralentir la vidéo pour qu'elle dure autant que l'audio.
8. Couper le son d'origine, mettre la voix.
9. Exporter en MP4 9:16 et l'envoyer.

**Durée finale : toujours plus de 61 secondes.**

**Fichiers :** ne jamais commiter les vidéos, audios ni miniatures dans le dépôt (`livrables/` et les médias sont ignorés par `.gitignore`). Les envoyer directement à l'utilisateur ; le dépôt ne contient que le workflow et les scripts.

## 4. Sous-titres
- Une ligne de 2–3 mots, grosses capitales très grasses et serrées.
- Blanc, contour noir épais, mot prononcé en jaune.
- Calés gratuitement sur le texte traduit + pauses de la voix.
- Parfaitement synchronisés, mots identiques à la voix, sans clignotement.
- Toujours **dans l'image de l'anime** (pas dans le fond flou), bien visibles sans être trop gros.
- Ne démarrer les sous-titres qu'après la miniature (1re image).

## 5. Bruitages
- **Entre 10 et 15 bruitages maximum par vidéo** : aucun bruitage inutile.
- Un petit « POC » à chaque flèche ou encadrement qui apparaît à l'écran.
- Le reste : quelques transitions bien placées (changement de scène important, révélation).
- Ponctuels, variés, calés précisément sur les images (pas que des woosh).
- Whoosh quand un personnage entre dans l'image.
- Coups / impacts discrets pendant les combats.
- Sons trouvés librement par Claude, même hors bibliothèque AI Producer.
- Volume : celui de la vidéo Gogito SSJ10 v2.

## 6. Miniature
- Remplacer le texte anglais de la 1re image par une miniature en français.
- Si la 1re image a un cadre (ex. carré jaune) : nettoyer les traces du texte d'origine et y écrire le titre de la vidéo en français (police Anton, noir, 2 lignes).
- Vidéos JoJo : fond rose et noir quadrillé sur toute l'image.

## 7. Publication
- Écrire une description TikTok avec 4 hashtags.
- Ne jamais mettre `#whattowatch` (ajouté à la main).

## 8. Format « Roue » (histoires inventées, dossier `format-roue/`)
> Dès que l'utilisateur demande une vidéo roue / une nouvelle histoire / un nouveau tirage : faire **tout le workflow ci-dessous d'un bout à l'autre, sans poser de question**, et n'envoyer que la vidéo finie (plus la description TikTok). Modèle de référence : `histoire_couvent.py` (Le Réceptacle contre la Sœur Damnée, 04/12), validé par l'utilisateur.

### 8.1 Tirage au sort
- `python3 format-roue/tirage.py --noter histoire_<theme>.py` : roue bleue = le **sauveur**, roue rouge = le **cauchemar**. Le script exclut les duos déjà faits et les personnages du dernier duo (`duos_utilises.json`, à commiter).
- `python3 format-roue/tirage.py --liste` montre les personnages (nom, fonction de carte, décor).

### 8.2 Scénario (le point le plus important)
Écrire `SCRIPT` = ~27 phrases courtes (`(texte, scène, options)`), au présent, à la 2e personne (« tu »). Structure obligatoire :
1. **Lieu + règle** : un décor précis et une règle de la créature (« à trois heures, n'ouvre jamais la porte »).
2. **La menace monte** en 4–6 plans : signes (bruits, voix d'un mort, détail impossible), la règle est brisée.
3. **Révélation du cauchemar** (option `{"rev": True}`, carte + nom), puis ce qu'il veut : **te tuer**.
4. **Tu es pris** : personne ne peut t'aider, détail glaçant (ton nom déjà gravé…), l'arme se lève.
5. **Le sauveur arrive au pire moment**, avec une raison cohérente ; révélation (`rev`).
6. **Le dilemme** : un choix qui coûte quelque chose, et c'est **toi** qui décides.
7. **Le duel** en 4–5 plans distincts : coups, effets, retournement (le méchant prend l'avantage), puis le coup final. **Un vainqueur clair**, dit dans la voix (« X a gagné »).
8. **La chute** : tu survis… mais le prix du dilemme revient (twist glaçant, dernière réplique chuchotée).
- Chaque scène découle de la précédente ; les règles posées sont utilisées. Pas de guillemets « » dans `SCRIPT` (ils s'affichent dans les sous-titres).
- Durée cible : roue 11,8 s + histoire ≈ 67 s, donc **61–80 s au total**.

### 8.3 Code (nouveaux fichiers dans `format-roue/`)
- `<theme>_reel.py` : décors réalistes, rendus avec `reel.py` (albédo cairo puis éclairage numpy : `fbm`, `bloom`, brume, particules, profondeur, sources de lumière). Exemples : `couvent_reel.py`, `montagne_reel.py`.
- `<theme>_persos.py` : les deux personnages en grand format, avec des paramètres d'animation (bouche, yeux, bras, arme, état final du perdant : cendres, chute…), éclairés via `geants_reel._eclaire`, et deux cartes de révélation. Exemple : `couvent_persos.py`.
- `histoire_<theme>.py` : copier `histoire_couvent.py` et adapter :
  - `TIRAGE = (bleu, rouge)`, `SCRIPT`, `MANIFESTE`/`VOIX_DIR` ;
  - une fonction `sc_<scène>` par scène et la table `SCENES` ;
  - les instants clés `T_…`, `TRANS`, `avant_plan`, `sons()` (bruitages Freesound via `R._son(id)` / `R._pitch`, voir section 5) ;
  - les révélations avec `H1.sc_revelation`, et la fin sur noir.
- Toujours lancer les tests depuis le scratchpad (jamais d'image écrite dans le dépôt).

### 8.4 Planche de contrôle AVANT la voix
- `cd <scratchpad> && python3 -I /home/user/Work/format-roue/planche.py histoire_<theme> planche.jpg "scene0@0.5,scene1@0.8,…"`, sur toutes les scènes (2–3 instants pour le duel et la fin).
- Corriger le cadrage, les personnages coupés, les scènes trop sombres et le vainqueur peu lisible, puis refaire la planche jusqu'à ce que tout soit bon. **Aucun crédit Fish Audio avant validation.**

### 8.5 Voix off (Fish Audio)
- Voix « Le narrateur » `4f2a0684dd0247dda68f339738c780e6`, modèle **s2.1-pro** : un appel par phrase (`s0`…`sN`), lancés en parallèle.
- Balises de jeu au besoin : `[whispering]` pour les répliques des créatures et la dernière phrase, `[emphasis]` pour les noms révélés, `[soft]` pour les moments de tension, `[excited]` pour le duel, `[pause]`. Écrire les dates en toutes lettres.
- Intro de la roue : réutiliser `i0`, `i1` et `i3` de `voix_couvent.json` ; générer seulement `i2` = « [emphasis] [Sauveur]... contre [Cauchemar]. ».
- Écrire `voix_<theme>.json` (`voix`, `date`, `clips` : `nom`, `texte`, `task_id`). Les clips se téléchargent tout seuls au rendu (`https://platform.r2.fish.audio/tasks/<date>/<task_id>.mp3`) et passent par la chaîne de la section 2.
- Vérifier la durée (`python3 -c "import histoire_<theme> as H; print(H.DUREE)"` + 11,8 s ≤ 80 s). Si c'est trop long, réduire les blancs entre les phrases dans `chronologie()`, `pad` ou `FIN`, et ne jamais régénérer la voix.

### 8.6 Rendu, vérification, envoi
- `cd <scratchpad> && python3 /home/user/Work/format-roue/histoire_<theme>.py <scratchpad>/<theme>.mp4 4`, en arrière-plan (~15 min).
- Vérifier la durée (61–80 s), le volume (−13 LUFS) et une planche de 10 images extraites de la vidéo finale.
- Version légère obligatoire, car l'utilisateur ne peut pas télécharger 128 Mo :
  `ffmpeg -i <theme>.mp4 -c:v libx264 -b:v 2500k -maxrate 3500k -bufsize 7000k -c:a aac -b:a 160k -movflags +faststart /home/user/Work/<theme>.mp4` (~25 Mo, ignoré par git).
  L'envoyer avec SendUserFile `display: "attach"`.
- Commiter et pousser le code, le manifeste de voix et `duos_utilises.json` (jamais les médias).
- Donner la description TikTok : une phrase d'accroche et 4 hashtags (jamais `#whattowatch`).
