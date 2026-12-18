#!/bin/bash
# Create the container's own Wine prefix (docker-compose.yml mounts it as ~/.wine) as a copy of the host's ~/.wine
# without the game folder, which the compose file mounts from the host prefix instead. A reflink copy on btrfs/xfs
# costs almost no disk. Run once, with the container stopped; then `docker compose up -d` and the first launch
# updates the copy to the container's Wine version once.
set -euo pipefail

SRC="${HOME}/.wine"
DST="${POP3_WINEPREFIX:-${HOME}/.wine-pop3}"
GAME="drive_c/Program Files (x86)/Bullfrog"

if [ -e "$DST" ]; then
	echo "$DST already exists" >&2
	exit 1
fi
cp -a --reflink=auto "$SRC" "$DST"
rm -rf "${DST:?}/${GAME}"
mkdir -p "${DST}/${GAME}"
echo "created $DST"
