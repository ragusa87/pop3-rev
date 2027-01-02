"""WRITES memory (held plan, camera): try a hut plan at cells around a building and print what the game's own ghost check
says of each, to measure the gap it keeps between footprints (docs/cheat.md "How close two huts stand, live").

  plan_gap.py cells X0 X1 Z0 Z1     building ids stamped on a cell window (read-only)
  plan_gap.py try ID [SLOT] [FACING]  ghost of panel slot SLOT (0 = small hut) around building ID, camera swept under a
                                    still pointer resting over the land
  plan_gap.py aim X Z [SLOT] [FACING] hold the plan over one cell, left there for a click

Usage (docker rig): scripts/docker/capture.sh scripts/plan_gap.py ...
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

CELLS, THINGS, PLAYER = 0x8A03E4, 0x890390, 0x89C6F0
TRIBES, TSTRIDE = 0x89D1C8, 0xC65
INPUT_MODE, SLOT, SLOTS, GHOST = 0x89C6E7, 0x895DE0, 0x5A8858, 0x895DD4
REASONS = {0x400000: "far", 0x800000: "CLOSE", 0x1000000: "water", 0x2000000: "coast", 0x4000000: "site",
           0x8000000: "damaged", 0x10000000: "steep", 0x20000000: "obstacle", 0x40000000: "fog"}


class Game:
    def __init__(self):
        pid, self.tr = find_game()
        self.mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)

    def read(self, addr, fmt, live=False):
        self.mem.seek(addr if live else self.tr(addr))
        v = struct.unpack("<" + fmt, self.mem.read(struct.calcsize("<" + fmt)))
        return v[0] if len(v) == 1 else v

    def write(self, addr, fmt, *v):
        self.mem.seek(self.tr(addr))
        self.mem.write(struct.pack("<" + fmt, *v))

    def cell(self, x, z):
        flags, _, _, owner = self.read(CELLS + 16 * (z % 128 * 128 + x % 128), "IHHH")
        return flags, owner & 0x3FF


def show(g, x0, x1, z0, z1):
    print("x    " + " ".join(f"{x % 128:4}" for x in range(x0, x1 + 1)))
    for z in range(z0, z1 + 1):
        print(f"{z % 128:4} " + " ".join(f"{o or '.':>4}" for o in (g.cell(x, z)[1] for x in range(x0, x1 + 1))))


def attempt(g, target, tribe):
    """Brings the target cell under the pointer by moving the camera; the ghost's cell and its refusal reasons."""
    focus = TRIBES + tribe * TSTRIDE + 0x24
    for _ in range(12):
        ghost = g.read(GHOST, "BB")
        d = [(t * 2 - (p & 0xFE) + 128) % 256 - 128 for t, p in zip(target, ghost)]
        if d == [0, 0]:
            time.sleep(0.1)
            return g.read(TRIBES + tribe * TSTRIDE + 0x93D, "I")
        now = g.read(focus, "HH")
        g.write(focus, "HH", *((n + k * 256) % 65536 for n, k in zip(now, d)))
        time.sleep(0.1)
    return None


def main():
    g = Game()
    if sys.argv[1] == "cells":
        show(g, *map(int, sys.argv[2:6]))
        return
    tribe = g.read(PLAYER, "B")
    if sys.argv[1] == "aim":
        target, rest = tuple(map(int, sys.argv[2:4])), sys.argv[4:]
    else:
        ident, rest = int(sys.argv[2]), sys.argv[3:]
        p = g.read(THINGS + 4 * ident, "I")
        target = tuple(v // 512 for v in g.read(p + 0x3D, "HH", live=True))
        print("building", ident, "cell", target)
    slot, facing = (int(a) for a in (rest + ["0", "0"][len(rest):]))
    g.write(SLOT, "B", slot)
    g.write(SLOTS + 18 * slot + 2, "B", facing)
    g.write(INPUT_MODE, "B", 7)
    offsets = [(0, 0)] if sys.argv[1] == "aim" else (
        [(d, 0) for d in range(-5, 6)] + [(0, d) for d in range(-5, 6)] + [(d, d) for d in range(-5, 6)])
    for dx, dz in offsets:
        r = attempt(g, ((target[0] + dx) % 128, (target[1] + dz) % 128), tribe)
        gx, gz = (v // 2 for v in g.read(GHOST, "BB"))
        off = tuple((a - b + 64) % 128 - 64 for a, b in zip((gx, gz), target))
        print("plan at", (gx, gz), "offset", off, "not reached" if r is None or off != (dx, dz) else
              ",".join(n for b, n in REASONS.items() if r & b) or "OK")


if __name__ == "__main__":
    main()
