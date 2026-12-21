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

---

# Workflow pubs TikTok Shop (affiliation)

> Dès qu'un produit est envoyé (capture de fiche ou lien) : tout faire automatiquement, sans rien redemander. Les sections 1 à 7 ci-dessus ne s'appliquent pas aux pubs, sauf mention contraire.

## A. Recherche (avant d'écrire)
1. Lire la fiche : nom exact, prix, livraison, promo, caractéristiques.
2. Vérifier les caractéristiques et les prix de comparaison sur des sources fiables (WebSearch) ; ne jamais inventer.
3. Trouver avec **Tokscript** les vidéos TikTok qui performent sur ce produit / cette niche : relever accroches, durée, structure. S'en inspirer pour faire mieux et différent, ne jamais copier un créateur.

## B. Visuels
- Sources autorisées : photos et vidéos de la fiche produit, médias officiels de la marque, animation 2D faite par Claude (HTML/SVG → Playwright → ffmpeg).
- Ne jamais réutiliser les vidéos d'autres créateurs.
- Si l'utilisateur fournit des rushs filmés : les privilégier (format UGC qui vend le mieux).
- **Photos en bonne qualité (demande du 17/12)** : si la capture de la fiche est floue ou petite, chercher soi-même (WebSearch) le même produit en haute définition (site officiel de la marque, revendeurs officiels, médias presse de la marque), vérifier que c'est exactement le même modèle (couleur, contenance, contenu du lot), puis détourer les photos ; ne pas se contenter de la capture.
- **Style par défaut : dessin animé 2D avec personnage(s)** dans un décor lié à l'accroche.
- **Niveau de détail exigé (demande du 13/12)** : personnages et décors beaucoup plus détaillés que les formes plates simples.
  - Personnages : proportions réalistes (cou, épaules, mains avec doigts), ombres et lumières (2-3 tons par couleur), cheveux avec mèches, vêtements avec plis/coutures/motifs, expressions riches (sourcils, paupières, bouche), animations secondaires (clignement, respiration, cheveux qui bougent).
  - Décors : profondeur (premier plan / plan moyen / arrière-plan), textures (bois, tissu, papier peint), objets du quotidien, lumière d'ambiance (lampes, reflets, ombres portées), petits éléments animés (flammes, neige, reflets, poussières).

## C. Texte
- **10 à 20 secondes** (20 s max, autorisé le 14/12), ton « pote qui recommande », pas « pub ».
- **Accroche toujours CHOC** (demande du 13/12) : une phrase provocante, cash et familière, qui interpelle directement le spectateur et le pique sur une situation de sa vie, dans la première seconde. Gros mots et ton vanne autorisés. Sans nom de produit.
  - Exemples validés : « Grosse merde, t'offres encore des chocolats à ta copine pour Noël ? » ; « T'entends ton voisin et il te casse les couilles ? »
  - Claude écrit lui-même tout le texte (accroche + corps + fin), sans attendre de script : phrases courtes, rythme rapide, zéro blabla, chaque mot doit donner envie de rester.
- Un seul argument fort + une preuve, le prix en chute, fin douce (« le lien est en bas »).
- **Prix avec coupons** (demande du 13/12) : toujours parler du prix, et du prix après coupons quand il est plus bas. Ex. prix affiché 40 € → « Moi je l'ai à 25 € avec les coupons, fonce sur l'offre ! »
  - Toujours parler des coupons dans le texte, à chaque vidéo.
  - Phrase type demandée : « Et avec les coupons, tu peux le toucher à 25 balles à la place de 40 ! » (prix après coupons, puis prix affiché).
  - Le prix après coupons vient de l'utilisateur : capture (coupon, panier, paiement) ou simple chiffre écrit avec le produit. Ne jamais l'inventer.
  - S'il n'a pas été donné : demander uniquement ce chiffre, en une ligne, avant de générer la voix.
  - Mention en petit à l'écran : « Prix avec coupons constaté le JJ/MM, selon éligibilité, susceptible d'évoluer ».
- Pas de faux témoignage (« je l'utilise ») si l'utilisateur n'a pas testé : utiliser « POV ».
- Allégations santé : uniquement les allégations autorisées ; comparaison de prix : prix vérifiés, jamais barrés, mention « produits non équivalents / non affilié ».

## C bis. Dynamisme et conversion (demande du 13/12)
- **Rythme** : un changement visuel toutes les 1 à 1,5 s (coupe, zoom, nouvel élément) ; jamais d'image figée.
- **Caméra vivante** : zooms « punch » sur les mots clés, petites secousses aux impacts, transitions rapides (whip, glissé, flash) entre les scènes.
- **Texte cinétique** : mots clés qui claquent à l'écran (prix, bénéfice), en plus des sous-titres.
- **Produit montré tôt** : la vraie photo du produit apparaît avant 3 s.
- **Conversion** :
  - bénéfice concret d'abord, puis preuve sociale réelle de la fiche (ventes, note, classement, boutique officielle) ;
  - révélation du prix animée (prix affiché, puis prix avec coupons qui tombe) ;
  - urgence seulement si elle est vraie (« livré avant Noël », promo limitée affichée sur la fiche) ;
  - appel à l'action visuel : animation d'un doigt qui tape sur le panier orange en bas, avec flèche ;
  - fin qui boucle sur le début pour pousser au revisionnage.

## C ter. Niveau visuel supérieur (demande du 14/12)
- **Fond** : vraie perspective (sol et murs en point de fuite), parallaxe sur 3 plans qui bougent à des vitesses différentes, éclairage cohérent (ombres portées, contre-jour, reflets au sol), flou de profondeur sur l'arrière-plan, textures fines (grain, matière), éléments vivants en continu.
- **Personnage** : corps entier ou plan américain qui bouge (bras articulés coude/poignet, gestes qui pointent, tiennent, attrapent), poses qui changent à chaque phrase, synchro labiale (bouche qui s'ouvre sur la voix), ombrage doux sur visage et vêtements, accessoires, contour légèrement épais façon cartoon pro ; jamais un buste figé.
- **Transitions** : une transition différente à chaque changement de scène (zoom traversant, rideau/volet, glissé avec flou de mouvement, rotation, masque en cercle, coupe sur le son), toujours calée sur un mot ou un bruitage ; jamais deux fois la même d'affilée.

## C quater. Encore un cran au-dessus (demande du 14/12)
- **Texte** : jusqu'à 20 s si le produit le justifie, sinon plus court ; accroche choc lue en moins de 2 s ; aucun mot de remplissage ; une chute qui fait sourire ; dernière phrase qui rappelle l'accroche (boucle).
- **Personnage** : au moins 2 personnages quand l'accroche s'y prête (copine, voisin…) qui réagissent ; bouche à plusieurs formes (O, A, M) ; regard qui suit les objets ; gestes avec anticipation et rebond ; vêtements et cheveux qui suivent le mouvement ; lumière de la scène sur le personnage (contre-jour, ombre au sol).
- **Fond** : étalonnage propre à chaque scène ; rayons de lumière et poussières ; reflets ; objets de premier plan qui passent devant la caméra.
- **Transitions** : raccords d'objet à objet (match cut), balayages avec traînées de vitesse, flash de lumière ; chacune calée sur un bruitage montant (whoosh) ou un impact.

## C quinquies. Jamais deux pubs qui se ressemblent (demande du 15/12)
- **Nouveau décor à chaque vidéo** : lieu différent (extérieur, magasin, rue, cuisine…), jamais la même chambre ni le même salon d'une pub à l'autre.
- **Nouvelles transitions à chaque vidéo** : ne pas reprendre l'enchaînement de la pub précédente (ex. zoom dans un objet + balayage + rideaux).
- **Plus de réalisme** : éclairage d'ambiance, profondeur de champ, brume, reflets au sol, grain léger, tenues adaptées au lieu (bonnet, écharpe dehors…).

## D. Livrables
- **1 seule vidéo** par produit (demande du 13/12), avec une accroche choc.
- Voix : clone « Brandon » (`64854779388d437591ac30c617816cc4`), modèle **s3-pro** avec indications de jeu entre crochets (ex. `[hyped]`, `[playful]`), puis la même chaîne ffmpeg que la section 2.
- Sous-titres : style section 4. Bruitages : 8 à 12, calés sur les animations.
- Look natif TikTok, première image accrocheuse, mentions légales en petit en bas.
- Envoyer le MP4 + une description avec 4 hashtags.

## E. Conformité TikTok Shop (sanction du 17/12)
- La pub medicube animée a été sanctionnée (−4 points) comme « images fixes / diaporama / animation statique ». L'utilisateur choisit de **garder le dessin animé** (17/12) : on continue, mais en réduisant ce qui ressemble à des images fixes.
- **Mouvement permanent** : à chaque image, au moins un personnage bouge (gestes, marche, bouche, expressions) et la caméra bouge ; jamais de plan sans personnage plus de 1 s.
- **Personnages à l'écran tout le temps** : ils tiennent, montrent, ouvrent et utilisent le produit eux-mêmes (le produit dans leurs mains, pas en carte plein écran) ; les scènes « produit seul » et « prix seul » sont remplacées par des scènes où les personnages réagissent.
- **Photos produit** : jamais en plein écran ni immobiles ; toujours petites, en mouvement (rotation, flottement, parallaxe) et intégrées au décor ou dans une main.
- **Pas de diaporama** : pas d'enchaînement de cartes/photos ni de texte animé seul plein écran ; les infos (prix, contenu, livraison) apparaissent en petit autour des personnages.
- **Animation beaucoup plus poussée (demande du 17/12)** :
  - personnages en action physique à chaque réplique : ils marchent, se tournent, sautent, se penchent, s'approchent l'un de l'autre, se bousculent pendant l'embrouille ;
  - au moins 2 à 3 gestes différents par réplique (pointer, croiser les bras, mains sur les hanches, attraper, lancer, taper du pied), avec anticipation et rebond ;
  - corps entier qui bouge (pas seulement bras et tête) : hanches, épaules, jambes, cheveux et vêtements qui suivent ;
  - le produit manipulé en continu : sorti d'un sac, ouvert, secoué, appliqué, tendu à l'autre, arraché des mains ;
  - caméra qui ne s'arrête jamais (travelling, zooms, changements d'angle toutes les 1 à 2 s) ;
  - décor vivant au premier plan et en fond (passants, voitures, animaux, objets qui tombent, lumières qui clignotent).
- Rappeler à l'utilisateur la **pré-vérification** TikTok avant de publier ; le risque de sanction reste possible avec une vidéo 100 % animée.

## F. Format par défaut : pub solo « Inessance » (demande du 21/12)
> Pour chaque produit envoyé, garder ce script et l'adapter au produit, sauf si l'utilisateur demande une pub en dialogue. Modèle et scripts : `pubs-solo/` (branche `claude/pubs-dialogue`).
- **Image** : seulement l'homme à l'écran, il parle face caméra (bouche synchronisée) et tient puis manipule le produit ; pas de femme, pas de dialogue.
- **Voix** : clone « Brandon » seul, s3-pro, un seul appel avec indications de jeu, puis chaîne de la section 2 (atempo 1,06 environ). Durée de 15 à 20 s.
- **Structure du texte** (modèle : « Gros radin, t'as que dix balles pour le cadeau de Noël de ta copine ? Ça tombe bien ! Coffret Mademoiselle Inessance : eau de parfum 50 ml et lait de douche, fabriqué en France. 9,79 € au lieu de 13,99 € ! Et avec les coupons, tu peux le toucher encore moins cher. Livraison gratuite. Fonce, le lien est en bas ! ») :
  1. Accroche choc avec une insulte et une situation de vie liée au produit (« Gros radin… », « Grosse merde… »).
  2. « Ça tombe bien ! »
  3. Nom du produit, puis 2 ou 3 éléments concrets de la fiche (contenu, contenance, origine, point fort).
  4. Prix : « X € au lieu de Y € » uniquement si la fiche l'affiche, sinon le prix seul.
  5. Coupons : la phrase de la section C si l'utilisateur donne un prix, « encore moins cher » s'il n'en donne pas, rien si « pas de coupon ».
  6. Livraison gratuite si elle est vraie, puis « Fonce, le lien est en bas ! ».
- **Changer à chaque vidéo** : le décor (lié à l'accroche), les 3 transitions, l'accessoire de l'accroche (billet, objet du problème…), les poses et les bruitages (10 à 12).
- Pas d'étiquette « LUI / ELLE » ; sous-titres de la section 4 ; mentions légales en petit en bas.
- **Animations encore plus poussées (demande du 21/12)**, à appliquer dès la vidéo suivante :
  - **Jambes et déplacements** : vraies jambes articulées (pas, marche, accroupi, appui sur une jambe) ; il entre dans le cadre, traverse le décor, se retourne de trois quarts ou de profil ; jamais planté au même endroit plus de 2 s.
  - **Physique cartoon** : étirement et écrasement sur les impacts et les gestes brusques, anticipation avant chaque geste, rebond à l'arrivée, flou de mouvement sur les bras et le produit rapides.
  - **Produit en action** : il l'ouvre (couvercle, bouchon), le lance et le rattrape, le fait tourner, le rapproche de la caméra (gros plan dans la main), l'utilise ou le montre en vrai à chaque argument.
  - **Interaction avec le décor** : il s'appuie sur un objet, montre une enseigne, éclabousse une flaque, fait réagir un élément du fond (porte, lumière, passant qui se retourne).
  - **Visage** : regard qui suit le produit et la caméra, sourcils qui jouent sur chaque mot fort, clin d'œil, grimaces marquées sur l'accroche.
  - **Mouvements secondaires** : cheveux, vêtements et accessoires qui suivent avec du retard ; respiration et balancement permanents.
  - **Caméra** : travellings qui suivent ses déplacements, plans rapprochés sur les mains au moment du produit, changements d'axe toutes les 1 à 2 s.
- **Les images collent aux paroles (demande du 21/12)** : chaque phrase montre exactement ce qu'elle dit, avec le résultat visible.
  - Exemple : une brosse lissante rend vraiment les cheveux lisses (les boucles disparaissent sous la brosse et restent lisses ensuite).
  - Une situation qui concerne quelqu'un d'autre (« ta copine… ») est montrée sur cette personne (bulle, image), pas sur le personnage.
- **Pas de sauts (demande du 21/12)** : il ne saute jamais. Il marche, se penche, s'accroupit, se tourne et fait des gestes.

---

# Workflow pubs dialogue (branche `claude/pubs-dialogue`, demande du 16/12)

> Format à part, utilisé seulement quand l'utilisateur demande une pub en dialogue / embrouille (souvent à partir d'un lien de vidéo d'inspiration). Les règles des pubs TikTok Shop (A à D) s'appliquent, sauf ce qui suit. Modèle et scripts : `pubs-dialogue/`.

## Inspiration
- Si un lien est fourni : récupérer la transcription (Tokscript) et analyser la mécanique (accroche, montée de l'embrouille, retournement, présentation du produit à deux voix, chute).
- Reprendre la mécanique, jamais les répliques, les images ni les personnages du créateur.

## Dialogue
- Embrouille de couple entre nos deux personnages (lui / elle), inventée par Claude selon le produit.
- Accroche choc dès la 1re seconde (gros mot autorisé), répliques très courtes du tac au tac.
- Accroche type (demandée) : elle lance « Grosse merde… », il répond « Ohhhh ta gueule ! » avec le visage énervé (zoom sur la tête, rouge, fumée).
- **Insultes (demande du 20/12)** : insultes classiques et cash (grosse merde, gros porc, abruti, ta gueule…) et allusions au cul / au sexe, comme dans les pubs Nuxe, Peel Shot et Yazira. Pas d'argot « jeune » (aura, rizz, crampté, PNJ… jugé nul le 20/12). Sans propos explicite ni insulte sexiste ou raciste.
- Le produit règle l'embrouille ; l'autre personnage pose les questions (« y a quoi dedans ? », « ça coûte combien ? »).
- Infos uniquement tirées de la fiche (contenu, prix, coupons, livraison) ; chute finale qui rappelle le début (boucle).
- Durée : 25 à 30 s maximum.

## Voix
- Lui : clone « Brandon » (`64854779388d437591ac30c617816cc4`). Elle : voix Fish Audio « Pomni » (`8a864774240d4515bd7a230dadb799ed`). Modèle s3-pro, indications de jeu entre crochets.
- Une génération par personnage (le multi-voix en un seul appel mélange les voix), puis découpe et recollage dans l'ordre, 0,12 s entre répliques, chaîne ffmpeg de la section 2, `atempo` ≤ 1,1.
- Volume (demande du 16/12) : la voix d'elle environ 5 dB plus basse que celle de lui, réglée sur la piste finale (après la chaîne ffmpeg), puis tout le mix ramené à −13 LUFS.

## Image
- Nouveau décor et nouvelles transitions à chaque pub (section C quinquies).
- Caméra qui suit celui qui parle (champ / contrechamp), bouche synchronisée seulement sur le personnage qui parle, l'autre réagit.
- Étiquette « 👨 LUI » / « 👩 ELLE » au-dessus des sous-titres ; mot prononcé en jaune.
- Bruitages : 8 à 12 + une ambiance de fond adaptée au décor.
