#!/bin/bash
# Click at a game-window-local point: warp the X pointer there, write it into the game's own cursor
# (cursor_resync.py), nudge 1 px, wait, then press. Usage: scripts/docker/click.sh X Y [BUTTON]  (1 left, 3 right)
set -euo pipefail
X=$1; Y=$2; B=${3:-1}
eval "$(docker compose exec -T pop3 bash -c 'xdotool search --name "Populous" getwindowgeometry --shell | head -5' | sed 's/^/W/')"
docker compose exec -T pop3 xdotool mousemove $((WX + X)) $((WY + Y))
docker compose exec -T -u root pop3 python3 /work/scripts/cursor_resync.py "$X" "$Y" >/dev/null
docker compose exec -T pop3 bash -c "xdotool mousemove_relative 1 0; sleep 0.5; xdotool mousedown $B; sleep 0.1; xdotool mouseup $B"
