#!/bin/bash
# (Re)start the games in one session, host mp1 and joiners mp2 to mp4, with a fresh capture in captures/NAME.pcap.
# /externip is required: without it the DLL advertises 0.0.0.0 and the joiner drops to the main menu.
# Usage: start.sh [NAME] [PLAYERS]
set -euo pipefail
exec </dev/null
cd "$(dirname "$0")/../.."
export CAPTURE=${1:-mp}
C() { docker compose --profile mp "$@"; }
NAMES=(_ Alice Bob Carol Dave)
N=${2:-2}
for s in $(seq -f mp%g "$N"); do C exec -T $s wineserver -k || true & done; wait
C up -d --force-recreate --no-deps sniffer
H=$(C exec -T mp1 getent hosts mp1 | awk '{print $1}')
scripts/mp/launch.sh mp1 /h tcp /nAlice /gTest /externip "$H"
for _ in $(seq 60); do
	C exec -T mp1 grep -qi ':1D97 ' /proc/net/udp && break
	sleep 0.5
done
for i in $(seq 2 "$N"); do
	J=$(C exec -T "mp$i" getent hosts "mp$i" | awk '{print $1}')
	scripts/mp/launch.sh "mp$i" /j tcp "$H" "/n${NAMES[$i]}" /externip "$J"
	echo "joiner mp$i $J"
	[ "$i" = "$N" ] || sleep 6
done
echo "host $H, capture captures/$CAPTURE.pcap"
