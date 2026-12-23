#!/bin/bash
# Stage "red's big hut with 3 people inside, 6 blue braves 4 cells north of it" on level 1 from the save "3" (list row
# 4) and save it over the "cheating" slot (row 8, SAVE/SAVGAM08). The game must be running in a level (any save).
# docs/cheat.md "Hut with 3 people inside, live".
set -euo pipefail
D=$(dirname "$0")
C="$D/capture.sh scripts/cheat_hut3.py"
"$D/load_save.sh" 4
sleep 6
$C ai off
$C thin 639 3 --clear-outside
sleep 4
docker compose exec -T pop3 xdotool key Escape
sleep 1.5
$C teleport 0 6 3 8 2
"$D/capture.sh" scripts/cam_focus.py 3 15 >/dev/null
$C list | grep -E 'turn|hut #639'
"$D/click.sh" 320 235
sleep 1.5
"$D/click.sh" 95 314
sleep 1
"$D/click.sh" 320 353
sleep 2
"$D/click.sh" 320 175
