#!/bin/bash
# Click at a game-window-local point for one player (see scripts/docker/click.sh). Usage: click.sh mp1 X Y [BUTTON]
set -euo pipefail
exec </dev/null
S=$1; X=$2; Y=$3; B=${4:-1}
cd "$(dirname "$0")/../.."
C() { docker compose --profile mp exec -T "$@"; }
C "$S" bash -ec "eval \"\$(xdotool search --name Populous getwindowgeometry --shell | sed 's/^/W/')\"; xdotool mousemove \$((WX + $X)) \$((WY + $Y))"
C -u root "$S" python3 /work/scripts/cursor_resync.py "$X" "$Y" >/dev/null
C "$S" bash -c "xdotool mousemove_relative 1 0; sleep 0.4; xdotool mousedown $B; sleep 0.1; xdotool mouseup $B"
