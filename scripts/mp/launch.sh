#!/bin/bash
# Start the game in a two-player container. Usage: launch.sh mp1 /h tcp /nAlice /gTest   |   launch.sh mp2 /j tcp mp1 /nBob
set -euo pipefail
exec </dev/null
S=$1; shift
cd "$(dirname "$0")/../.."
X() { docker compose --profile mp exec "$@"; }
X -T "$S" wine reg add 'HKCU\Software\Wine\Drivers' /v Audio /t REG_SZ /d "" /f >/dev/null
X -T "$S" wine reg add 'HKCU\Software\Wine\Explorer' /v Desktop /d Default /f >/dev/null
X -T "$S" wine reg add 'HKCU\Software\Wine\Explorer\Desktops' /v Default /d 800x600 /f >/dev/null
X -d -w "/home/laurent/.wine/drive_c/Program Files (x86)/Bullfrog/Populous - A l'aube de la création" "$S" \
	wine D3DPOPTB.EXE -allres -framerateMouse "$@"
