#!/usr/bin/env bash
# Télécharge les bruitages de la roue depuis Freesound (licence CC0) dans ce dossier.
# Les fichiers audio ne sont pas commités (.gitignore) : relancer ce script dans une nouvelle session.
set -e
cd "$(dirname "$0")"
# 244774 spin-tick (door15studio) · 268108 Button Tick (NenadSimic)
# 648534 Transition Hit SFX-001 (AudioPapkin) · 222517 Dramatic Hit (qubodup)
# 169727 Horror Sliding Transition (qubodup) · 323526 Bloody Blade 2 · 118792 Knife Slash A
# 245646 Cartoon Pop (Distorted) · 562292 Heal - Rpg
# 457046 Horror Pulsating Drone Loop · 22440 Single Heartbeat · 683096 Woosh
# 471095 Sword clash 1 · 475094 thunder3 · 157245 boom
# Histoire : 629987 knock · 260554 fire whoosh · 234044 creepy whispering · 361470 crow caw
# 445987 biting on bones · 558969 bulb break · 188033 ticking clock · 181773 tearing paper
# Poupée : 449439 woman crying · 637823 splash · 93340 street ambience · 257958 light switch · 414710 morning birds
# 507756 cloth rip · 93346 fabric rip · 539823 bubbles · 380153 heavy rain
for id in 244774 268108 648534 222517 169727 323526 118792 245646 562292 457046 22440 683096 471095 475094 157245 629987 260554 234044 361470 445987 558969 188033 181773 449439 637823 93340 257958 414710 507756 93346 539823 380153; do
  [ -f "$id.wav" ] && continue
  url=$(curl -s "https://freesound.org/apiv2/sounds/$id/?fields=previews" | python3 -c "import sys,json;print(json.load(sys.stdin)['previews']['preview-hq-mp3'])")
  curl -sL -o "$id.mp3" "$url"
  ffmpeg -v error -y -i "$id.mp3" -ac 1 -ar 44100 "$id.wav" && rm -f "$id.mp3"
done
echo "sons prêts"
