#!/bin/bash
# Load the staged "cheating" save (stage_hut3.sh), stop the computer AI (not kept in a save), frame the hut and order
# braves to attack it: Ctrl + click on the followers panel's brave icon (the 5 braves nearest the camera's cell), then
# a click on red's big hut. Then log every turn for
# SECONDS (default 60) to OUT (default mesurements/hut3_attack.log). docs/cheat.md "Hut with 3 people inside, live".
set -euo pipefail
D=$(dirname "$0")
SECONDS_=${1:-60}
OUT=${2:-mesurements/hut3_attack.log}
"$D/load_save.sh" 8
sleep 4
"$D/capture.sh" scripts/cheat_hut3.py ai off
"$D/capture.sh" scripts/cam_focus.py 3 9 >/dev/null
"$D/capture.sh" scripts/cam_yaw.py 1954 >/dev/null
"$D/capture.sh" scripts/cheat_hut3.py watch 639 "$SECONDS_" > "$OUT" &
docker compose exec -T pop3 xdotool keydown ctrl
"$D/click.sh" 22 165
docker compose exec -T pop3 xdotool keyup ctrl
"$D/click.sh" 410 118
wait
