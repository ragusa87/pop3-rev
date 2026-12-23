"""WRITES memory: give N people one guard-ring order (kind 11) at a cell, then log the ring per turn.

  guard_ring.py [--post] CELL_X CELL_Z SECONDS ID [ID...]

--post: place a real guard post instead: the people are selected (+0x7A bit 0x80) and tribe_cmd 0x62 (cell at +8) is
written into their tribe's staging record (0x897997 + 15 x tribe, opcode at +0xC), as the click would queue it.
Without it, the raw group below (incomplete: the ring controller appears but never counts the guards).

The order is written the way the AI's template writer (0x435780) lays out kind 11: kind 0x0B, flags 0, a reference
count, the cell as a packed (x, z) half-cell byte pair at +6, the extra bytes (6, 6) at +8 (task 15 passes 0x606).
Each person gets it as its primary group (+0x9B), state 10, fresh-order bit +0xC 0x40000000 (as inject_order.py).
Then, one line per turn: every ring controller (class 10 type 0xA) within 8 cells of the cell (radius +0x74,
angle +0x26, state +0x2D, timers +0x79/+0x7A, count +0x70) and each person (state, +0xAE slot, distance and
bearing from the controller, its point +0x4F/+0x51).

Run inside the docker rig: scripts/docker/capture.sh scripts/guard_ring.py ...
"""
import math
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THINGS = 0x89D188, 0x890390
GROUPS, GSTRIDE, LIVE_GROUPS = 0x938830, 10, 0x96AA7A
POOL, STRIDE, N = 0x8E0428, 0xB3, 2000
STAGING = 0x897997


def main():
    args = sys.argv[1:]
    post = args[0] == "--post"
    if post:
        args = args[1:]
    cx, cz, secs = int(args[0]), int(args[1]), float(args[2])
    ids = [int(a) for a in args[3:]]
    pid, t = find_game()
    mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)

    def rd(a, n):
        mem.seek(a)
        return mem.read(n)

    def wr(a, d):
        mem.seek(a)
        mem.write(d)

    def u16(b, o):
        return struct.unpack_from("<H", b, o)[0]

    def s16(b, o):
        return struct.unpack_from("<h", b, o)[0]

    def unit(i):
        p = struct.unpack("<I", rd(t(THINGS) + 4 * i, 4))[0]
        return p, rd(p, STRIDE)

    cell = (cx * 2) | ((cz * 2) << 8)
    if post:
        tribe = None
        for i in ids:
            p, u = unit(i)
            tribe = u[0x2F]
            wr(p + 0x7A, bytes([u[0x7A] | 0x80]))
        st = t(STAGING) + 15 * tribe
        wr(st + 4, struct.pack("<II", 0, cell))
        wr(st + 0xC, bytes([0x62]))
        print(f"selected {ids}, staged tribe_cmd 0x62 cell ({cx},{cz}) word {cell:#06x} for tribe {tribe}", flush=True)
    else:
        inject(rd, wr, unit, t, ids, cx, cz, cell)
    watch(rd, unit, t, ids, cx, cz, secs, u16, s16)


def inject(rd, wr, unit, t, ids, cx, cz, cell):
    def u16(b, o):
        return struct.unpack_from("<H", b, o)[0]
    g = rd(t(GROUPS), GSTRIDE * 2048)
    gid = next(i for i in range(1, 2048) if g[i * GSTRIDE:(i + 1) * GSTRIDE] == bytes(GSTRIDE))
    ga = t(GROUPS) + gid * GSTRIDE
    wr(ga, bytes([0x0B, 0]) + struct.pack("<HHH", len(ids), 0, cell) + bytes([6, 6]))
    wr(t(LIVE_GROUPS), struct.pack("<H", u16(rd(t(LIVE_GROUPS), 2), 0) + 1))
    for i in ids:
        p, u = unit(i)
        assert u[0x2A] == 1, f"#{i} is not a person"
        wr(p + 0x9B, struct.pack("<H", gid))
        wr(p + 0x2D, bytes([0]))
        wr(p + 0x2C, bytes([0x0A]))
        f = struct.unpack_from("<I", u, 0xC)[0]
        wr(p + 0xC, struct.pack("<I", f | 0x40000000))
    print(f"group {gid} kind 11 cell ({cx},{cz}) word {cell:#06x} -> {ids}", flush=True)


def watch(rd, unit, t, ids, cx, cz, secs, u16, s16):

    ox, oz = cx * 512 + 256, cz * 512 + 256
    last, prev, t0 = -1, None, time.time()
    while time.time() - t0 < secs:
        turn = struct.unpack("<I", rd(t(TURN), 4))[0]
        if turn == last:
            time.sleep(0.005)
            continue
        last = turn
        pool = rd(t(POOL), STRIDE * N)
        ctl = []
        for k in range(N):
            r = pool[k * STRIDE:(k + 1) * STRIDE]
            if r[0xC] & 1 or r[0x2A] != 10 or r[0x2B] != 0xA:
                continue
            x, z = u16(r, 0x3D), u16(r, 0x3F)
            if abs(x - ox) < 4096 and abs(z - oz) < 4096:
                ctl.append((u16(r, 0x24), x, z, u16(r, 0x74), u16(r, 0x26), r[0x2D], r[0x79], r[0x7A], r[0x70]))
        parts = [f"C#{c[0]} ({c[1]},{c[2]}) R{c[3]} a{c[4]} st{c[5]} t{c[6]}/{c[7]} n{c[8]}" for c in ctl]
        ref = (ctl[0][1], ctl[0][2]) if ctl else (ox, oz)
        for i in ids:
            _, u = unit(i)
            x, z = u16(u, 0x3D), u16(u, 0x3F)
            dx, dz = s16(struct.pack("<H", (x - ref[0]) & 0xFFFF), 0), s16(struct.pack("<H", (z - ref[1]) & 0xFFFF), 0)
            d = int(math.hypot(dx, dz))
            b = int(math.atan2(dx, dz) * 1024 / math.pi) & 0x7FF
            parts.append(f"#{i} s{u[0x2C]}/{u[0x2D]} k{u[0xA7]} slot{u[0xAE]} d{d} b{b} pt({s16(u, 0x4F)},{s16(u, 0x51)})")
        line = " | ".join(parts)
        if line != prev:
            print(f"t{turn} {line}", flush=True)
            prev = line
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
