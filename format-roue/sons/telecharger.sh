#!/usr/bin/env bash
# Télécharge les bruitages de la roue depuis Freesound (licence CC0) dans ce dossier.
# Les fichiers audio ne sont pas commités (.gitignore) : relancer ce script dans une nouvelle session.
set -e
cd "$(dirname "$0")"
# 244774 spin-tick (door15studio) · 268108 Button Tick (NenadSimic)
# 648534 Transition Hit SFX-001 (AudioPapkin) · 222517 Dramatic Hit (qubodup)
# 169727 Horror Sliding Transition (qubodup) · 323526 Bloody Blade 2 · 118792 Knife Slash A
# 245646 Cartoon Pop (Distorted) · 562292 Heal - Rpg
for id in 244774 268108 648534 222517 169727 323526 118792 245646 562292; do
  [ -f "$id.wav" ] && continue
  url=$(curl -s "https://freesound.org/apiv2/sounds/$id/?fields=previews" | python3 -c "import sys,json;print(json.load(sys.stdin)['previews']['preview-hq-mp3'])")
  curl -sL -o "$id.mp3" "$url"
  ffmpeg -v error -y -i "$id.mp3" -ac 1 -ar 44100 "$id.wav" && rm -f "$id.mp3"
done
echo "sons prêts"
