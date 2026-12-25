#!/bin/bash
# Degrade one player's outgoing network, inside that container's network namespace only.
# Usage: netem.sh mp2 loss 20%   |   netem.sh mp2 delay 150ms 30ms   |   netem.sh mp2 off
set -euo pipefail
exec </dev/null
S=$1; shift
T() { docker run --rm --cap-add NET_ADMIN --network "container:pop3-rev-$S-1" --entrypoint tc pop3-rev-sniffer "$@"; }
if [ "$1" = off ]; then T qdisc del dev eth0 root; else T qdisc replace dev eth0 root netem "$@"; fi
T qdisc show dev eth0
