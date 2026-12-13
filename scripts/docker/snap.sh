#!/bin/bash
# Screenshot the game window only: grab the Xvfb root, crop it to the window's current geometry
# (it moves with the Wine desktop size and the in-game resolution).
# Usage: scripts/docker/snap.sh out.png
set -euo pipefail
OUT=$1
G=$(docker compose exec -T pop3 bash -c 'xdotool search --name "Populous" getwindowgeometry --shell | head -5; import -window root /tmp/root.png')
eval "$G"
TMP=$(mktemp --suffix=.png)
docker compose cp pop3:/tmp/root.png "$TMP" >/dev/null 2>&1
python3 -c "from PIL import Image; Image.open('$TMP').crop(($X, $Y, $X + $WIDTH, $Y + $HEIGHT)).save('$OUT')"
rm -f "$TMP"
echo "$OUT: window at $X,$Y ${WIDTH}x$HEIGHT"
