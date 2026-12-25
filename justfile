mp := "docker compose --profile mp"

# Start the multiplayer rig, 2 to 4 players (containers and sniffer, not the games)
mp players="2":
    ./scripts/mp/init.sh {{players}}
    mkdir -p captures
    {{mp}} up -d $(seq -f mp%g {{players}}) sniffer

# Stop every Populous container (single-player rig, two-player rig, sniffer)
stop:
    {{mp}} stop -t 3

# The games in one lobby, captured in captures/NAME.pcap
mp-lobby name="mp" players="2": (mp players)
    ./scripts/mp/start.sh {{name}} {{players}}

# Both games in a running match, captured in captures/NAME.pcap
mp-play name="mp": mp
    ./scripts/mp/play.sh {{name}}

# Print a capture, one line per packet (add --summary or --hex N)
mp-decode name="mp" *args="":
    python3 scripts/mp/decode.py captures/{{name}}.pcap {{args}}
