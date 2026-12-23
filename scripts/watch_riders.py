"""Read-only: per turn on change, vehicles and people: for a vehicle (class 4) its state, riders +0x9E, seats +0x7A..,
position, speed +0x5F; for a person its state/sub-state, cached order kind +0xA7, vehicle +0x9F, +0x14, position.

  watch_riders.py SECONDS ID [ID...]
Run inside the docker rig: scripts/docker/capture.sh scripts/watch_riders.py ...
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cheat_hut3 import Game  # noqa: E402


def main():
    secs, ids = float(sys.argv[1]), [int(a) for a in sys.argv[2:]]
    g = Game()
    last, prev, end = -1, None, time.time() + secs
    while time.time() < end:
        t = g.turn()
        if t == last:
            time.sleep(0.005)
            continue
        last = t
        parts = []
        for i in ids:
            _, u = g.unit(i)
            if not u or u[0xC] & 1:
                parts.append(f"#{i} gone")
                continue
            x, z, h = struct.unpack_from("<HHH", u, 0x3D)
            if u[0x2A] == 4:
                seats = [struct.unpack_from("<H", u, 0x7A + 2 * k)[0] for k in range(5)]
                parts.append(f"V#{i} st{u[0x2C]}/{u[0x2D]} r{u[0x9E]} seats{seats} spd{struct.unpack_from('<h', u, 0x5F)[0]}"
                             f" ({x / 512:.2f},{z / 512:.2f},{h})")
            else:
                parts.append(f"#{i} s{u[0x2C]}/{u[0x2D]} k{u[0xA7]} veh{struct.unpack_from('<H', u, 0x9F)[0]}"
                             f" f14={struct.unpack_from('<I', u, 0x14)[0]:#x} ({x / 512:.2f},{z / 512:.2f},{h})")
        line = " | ".join(parts)
        if line != prev:
            print(f"t{t} {line}", flush=True)
            prev = line


if __name__ == "__main__":
    main()
