#!/bin/bash
# (Re)start both games in one session, host mp1 and joiner mp2, with a fresh capture in captures/NAME.pcap.
# /externip is required: without it the DLL advertises 0.0.0.0 and the joiner drops to the main menu.
# Usage: start.sh [NAME]
set -euo pipefail
exec </dev/null
cd "$(dirname "$0")/../.."
export CAPTURE=${1:-mp}
C() { docker compose --profile mp "$@"; }
for s in mp1 mp2; do C exec -T $s wineserver -k || true & done; wait
C up -d --force-recreate --no-deps sniffer
H=$(C exec -T mp1 getent hosts mp1 | awk '{print $1}')
J=$(C exec -T mp2 getent hosts mp2 | awk '{print $1}')
scripts/mp/launch.sh mp1 /h tcp /nAlice /gTest /externip "$H"
for _ in $(seq 60); do
	C exec -T mp1 grep -qi ':1D97 ' /proc/net/udp && break
	sleep 0.5
done
scripts/mp/launch.sh mp2 /j tcp "$H" /nBob /externip "$J"
echo "host $H, joiner $J, capture captures/$CAPTURE.pcap"
