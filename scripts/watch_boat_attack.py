"""Read-only: follow one tribe's vehicles and everyone who rides one, per turn, printing what changed.

  watch_boat_attack.py TRIBE SECONDS

Vehicles (class 4 of TRIBE): state/sub-state, riders +0x9E, seats +0x7A.., speed +0x5F, cell. Riders (anyone whose
+0x9F names one of them, kept once seen): type, state/sub-state, cached order kind +0xA7, vehicle +0x9F, cell. A line
is printed per unit whenever its tuple (position rounded to a quarter cell) changes.
Run inside the docker rig: scripts/docker/capture.sh scripts/watch_boat_attack.py 1 600
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cheat_hut3 import Game  # noqa: E402


def main():
    tribe, secs = int(sys.argv[1]), float(sys.argv[2])
    g = Game()
    riders, prev, last, end = set(), {}, -1, time.time() + secs
    while time.time() < end:
        t = g.turn()
        if t == last:
            time.sleep(0.005)
            continue
        last = t
        units = {}
        for i in range(1, 2000):
            _, u = g.unit(i)
            if u and not u[0xC] & 1 and u[0x2A] in (1, 4):
                units[i] = u
        vehicles = [i for i, u in units.items() if u[0x2A] == 4 and u[0x2F] == tribe]
        for i, u in units.items():
            if u[0x2A] == 1 and struct.unpack_from("<H", u, 0x9F)[0] in vehicles:
                riders.add(i)
        for i in vehicles + sorted(riders):
            u = units.get(i)
            if u is None:
                key = "gone"
            else:
                x, z = struct.unpack_from("<HH", u, 0x3D)
                cell = (round(x / 128) / 4, round(z / 128) / 4)
                if u[0x2A] == 4:
                    seats = [struct.unpack_from("<H", u, 0x7A + 2 * k)[0] for k in range(5)]
                    key = f"V st{u[0x2C]}/{u[0x2D]} r{u[0x9E]} seats{seats} spd{struct.unpack_from('<h', u, 0x5F)[0]} {cell}"
                else:
                    key = (f"P t{u[0x2B]} s{u[0x2C]}/{u[0x2D]} k{u[0xA7]} veh{struct.unpack_from('<H', u, 0x9F)[0]} "
                           f"{cell}")
            if prev.get(i) != key:
                print(f"t{t} #{i} {key}", flush=True)
                prev[i] = key


if __name__ == "__main__":
    main()
