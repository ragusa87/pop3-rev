#!/bin/bash
# State of every running player, side by side (state.py). Usage: state.sh [PLAYERS]
set -uo pipefail
exec </dev/null
cd "$(dirname "$0")/../.."
for i in $(seq "${1:-2}"); do
	echo "mp$i $(docker compose --profile mp exec -T -u root "mp$i" python3 /work/scripts/mp/state.py 2>&1 | tail -4)"
done
