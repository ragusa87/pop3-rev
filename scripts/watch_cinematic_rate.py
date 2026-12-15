"""Read-only: per drawn frame log of the screen cinematics (building 0x986BA0, spell 0x98C5A8, swirl 0x988A88):
live byte +0xE, stage index +0xF, frame-in-stage +0x4, screen position +0/+2, against the game turn 0x89D188 and wall time, plus the
panel-hold counter 0x98F74C. Prints every change, then frames-per-turn and fps per cinematic.

Usage (inside the docker rig): scripts/docker/capture.sh scripts/watch_cinematic_rate.py [SECONDS]
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, PANEL_HOLD = 0x89D188, 0x98F74C
STRUCTS = {"building": 0x986BA0, "spell": 0x98C5A8, "swirl": 0x988A88}


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 600
    pid, tr = find_game()
    t0 = time.time()
    last = None
    runs = {}
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as m:
        while time.time() - t0 < seconds:
            m.seek(tr(TURN))
            turn = struct.unpack("<I", m.read(4))[0]
            m.seek(tr(PANEL_HOLD))
            hold = struct.unpack("<i", m.read(4))[0]
            state = [turn, hold]
            for name, base in STRUCTS.items():
                m.seek(tr(base))
                b = m.read(0x20)
                frame = struct.unpack_from("<i", b, 4)[0]
                px, py = struct.unpack_from("<hh", b, 0)
                live, stage, count = b[0xE], struct.unpack_from("<h", b, 0xF)[0], struct.unpack_from("<h", b, 0x11)[0]
                state += [live, stage, frame, px, py]
                if live:
                    r = runs.setdefault(name, {"t0": time.time(), "turn0": turn, "frames": 0, "key": None})
                    key = (stage, frame)
                    if key != r["key"]:
                        r["frames"] += 1
                        r["key"] = key
                        r["t1"], r["turn1"] = time.time(), turn
            if state != last:
                print(f"{time.time() - t0:9.3f} turn {turn} hold {hold} " + " ".join(
                    f"{n}:live{state[2 + 5 * i]} st{state[3 + 5 * i]} f{state[4 + 5 * i]} @{state[5 + 5 * i]},{state[6 + 5 * i]}" for i, n in enumerate(STRUCTS)),
                    flush=True)
                last = state
            time.sleep(0.001)
    for name, r in runs.items():
        dt, dturn = r["t1"] - r["t0"], r["turn1"] - r["turn0"]
        print(f"{name}: {r['frames']} frame steps over {dt:.2f} s and {dturn} turns: "
              f"{r['frames'] / max(dt, 1e-9):.1f} fps, {r['frames'] / max(dturn, 1):.2f} frames a turn")


if __name__ == "__main__":
    main()
