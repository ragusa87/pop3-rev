#!/bin/bash
# Load a saved game from the in-game pause menu (game window 640x480, French menus): Escape, "Charger partie",
# the save list row ROW (1-based, as listed: rows 20 px apart from y 174), "Charger". Usage: load_save.sh ROW
# From the main menu instead: click.sh 320 213, then the same row and button.
set -euo pipefail
ROW=$1
D=$(dirname "$0")
docker compose exec -T pop3 xdotool key Escape
sleep 1.5
"$D/click.sh" 320 205
sleep 2
"$D/click.sh" 95 $((174 + 20 * (ROW - 1)))
sleep 1
"$D/click.sh" 320 375
