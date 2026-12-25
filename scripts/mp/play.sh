#!/bin/bash
# Start a session and a match on the default level: start.sh, the joiner's Ready, the host's Start.
# Usage: play.sh [CAPTURE_NAME]
set -euo pipefail
exec </dev/null
cd "$(dirname "$0")"
./start.sh "${1:-mp}"
sleep 14
./click.sh mp2 535 204
sleep 1
./click.sh mp1 170 444
sleep 6
