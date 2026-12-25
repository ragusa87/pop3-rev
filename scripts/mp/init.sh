#!/bin/bash
# Create the players' Wine prefixes (2 by default, up to 4) as reflink copies of the container prefix, each with its own game folder.
# Usage: init.sh [PLAYERS]
set -euo pipefail
GAME="drive_c/Program Files (x86)/Bullfrog"
for n in $(seq "${1:-2}"); do
	DST="$HOME/.wine-pop3-mp$n"
	[ -e "$DST" ] && continue
	cp -a --reflink=auto "$HOME/.wine-pop3" "$DST"
	mkdir -p "$DST/$GAME"
	cp -a --reflink=auto "$HOME/.wine/$GAME/Populous - A l'aube de la création" "$DST/$GAME/"
	echo "created $DST"
done
