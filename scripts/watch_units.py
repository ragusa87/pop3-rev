"""Read-only: per turn, the listed things' state/sub-state, order kind +0xA7, attack step +0xA8, opponent +0x72,
controller +0x9D, life and position, one line when any of them changes. Usage: watch_units.py SECONDS ID..."""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cheat_hut3 import Game  # noqa: E402


def main():
    secs, ids = float(sys.argv[1]), [int(a) for a in sys.argv[2:]]
    g = Game()
    last, end = None, time.time() + secs
    while time.time() < end:
        t = g.turn()
        parts = []
        for i in ids:
            _, b = g.unit(i)
            if not b:
                parts.append(f"#{i} gone")
                continue
            x, z = struct.unpack_from("<HH", b, 0x3D)
            parts.append(f"#{i} t{b[0x2B]} r{b[0x2F]} {b[0x2C]}/{b[0x2D]} k{b[0xA7]} a{b[0xA8]} "
                         f"opp{struct.unpack_from('<H', b, 0x72)[0]} c{struct.unpack_from('<H', b, 0x9D)[0]} "
                         f"L{struct.unpack_from('<H', b, 0x6E)[0]} ({x / 512:.2f},{z / 512:.2f})")
        line = " | ".join(parts)
        key = line.split(" (")[0] if False else [p.rsplit(" (", 1)[0] for p in parts]
        if key != last:
            print(f"turn {t}: {line}", flush=True)
            last = key
        time.sleep(0.02)


if __name__ == "__main__":
    main()
