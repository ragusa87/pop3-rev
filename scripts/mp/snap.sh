#!/bin/bash
# Screenshot one player's game window. Usage: snap.sh mp1 out.png
set -euo pipefail
exec </dev/null
cd "$(dirname "$0")/../.."
docker compose --profile mp exec -T "$1" bash -ec 'xdotool search --name Populous >/dev/null; eval "$(xdotool search --name Populous getwindowgeometry --shell | head -5)"; import -window root -crop ${WIDTH}x${HEIGHT}+$X+$Y +repage png:-' > "$2"
