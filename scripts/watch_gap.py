"""Read-only: log every person standing in a cell window each time their cell or state changes, with the building id
stamped on the cell (0 = none), and how near the lane's middle they walk. Usage: watch_gap.py X0 X1 Z0 Z1 SECONDS"""
import struct
import sys
import time

from plan_gap import Game

POOL, STRIDE, COUNT = 0x8E0428, 0xB3, 2000


def main():
    x0, x1, z0, z1 = map(int, sys.argv[1:5])
    end = time.time() + float(sys.argv[5])
    g, last = Game(), {}
    while time.time() < end:
        turn = g.read(0x89D188, "I")
        g.mem.seek(g.tr(POOL))
        pool = g.mem.read(STRIDE * COUNT)
        for i in range(COUNT):
            b = pool[i * STRIDE:(i + 1) * STRIDE]
            if b[0x2A] != 1 or b[0xC] & 1 or struct.unpack_from("<H", b, 0x9F)[0]:
                continue
            x, z = struct.unpack_from("<HH", b, 0x3D)
            c = (x // 512, z // 512)
            if (c[0] - x0) % 128 > x1 - x0 or (c[1] - z0) % 128 > z1 - z0:
                continue
            key = (c, b[0x2C])
            if last.get(i) != key:
                last[i] = key
                print(turn, f"unit {i} type {b[0x2B]} tribe {b[0x2F]} state {b[0x2C]}/{b[0x2D]} cell {c} "
                      f"in-cell ({x % 512},{z % 512}) building {g.cell(*c)[1]}", flush=True)
        time.sleep(0.04)


if __name__ == "__main__":
    main()
