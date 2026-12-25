mp := "docker compose --profile mp"

# Start the two-player rig (containers and sniffer, not the games)
mp:
    ./scripts/mp/init.sh
    mkdir -p captures
    {{mp}} up -d mp1 mp2 sniffer

# Stop every Populous container (single-player rig, two-player rig, sniffer)
stop:
    {{mp}} stop -t 3

# Both games in one lobby, captured in captures/NAME.pcap
mp-lobby name="mp": mp
    ./scripts/mp/start.sh {{name}}

# Both games in a running match, captured in captures/NAME.pcap
mp-play name="mp": mp
    ./scripts/mp/play.sh {{name}}

# Print a capture, one line per packet (add --summary or --hex N)
mp-decode name="mp" *args="":
    python3 scripts/mp/decode.py captures/{{name}}.pcap {{args}}
