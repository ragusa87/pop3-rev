#!/bin/bash
# Create the two players' Wine prefixes as reflink copies of the container prefix, each with its own game folder.
set -euo pipefail
GAME="drive_c/Program Files (x86)/Bullfrog"
for n in 1 2; do
	DST="$HOME/.wine-pop3-mp$n"
	[ -e "$DST" ] && continue
	cp -a --reflink=auto "$HOME/.wine-pop3" "$DST"
	mkdir -p "$DST/$GAME"
	cp -a --reflink=auto "$HOME/.wine/$GAME/Populous - A l'aube de la création" "$DST/$GAME/"
	echo "created $DST"
done
