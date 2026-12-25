#!/bin/bash
# Freeze one player's game for SECONDS (a dead line, both ways). Usage: freeze.sh mp2 SECONDS
set -euo pipefail
exec </dev/null
cd "$(dirname "$0")/../.."
docker compose --profile mp exec -T "$1" bash -c "pkill -STOP -x D3DPOPTB.EXE && sleep $2; pkill -CONT -x D3DPOPTB.EXE"
