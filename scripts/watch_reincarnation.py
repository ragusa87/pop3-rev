"""Read-only per-turn log of a tribe's shaman death and rebirth: the shaman pointer tribe+0x89D (0 while dead), the
shaman's id/state/life/cell, every shaman spirit (class 10 type 12 with +0x75 == 7) with state/sub-state, +0x68,
height, and the tribe's person count +0x91D and dwords +0x94D / +0x959. Prints on change.

Usage (inside the docker rig): scripts/docker/capture.sh scripts/watch_reincarnation.py TRIBE [--turns N]
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THING_TABLE = 0x89D188, 0x890390
TRIBES, TSTRIDE = 0x89D1C8, 0xC65
POOL, POOL_END = 0x8E0428, 0x8E0428 + 2000 * 0xB3


def main():
    tribe = int(sys.argv[1])
    args = sys.argv[2:]
    turns = int(args[args.index("--turns") + 1]) if "--turns" in args else 3000
    pid, tr = find_game()
    t = TRIBES + tribe * TSTRIDE
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as m:
        def rd(addr, n):
            m.seek(addr)
            return m.read(n)
        last, first, prev = None, None, {}
        lo, hi = tr(POOL), tr(POOL_END)
        while True:
            turn = struct.unpack("<I", rd(tr(TURN), 4))[0]
            if turn == last:
                time.sleep(0.005)
                continue
            last = turn
            first = turn if first is None else first
            sham = struct.unpack("<I", rd(tr(t + 0x89D), 4))[0]
            persons = struct.unpack("<I", rd(tr(t + 0x91D), 4))[0]
            bank, poured = struct.unpack("<i", rd(tr(t + 0x94D), 4))[0], struct.unpack("<i", rd(tr(t + 0x959), 4))[0]
            lines = {"T": f"tribe {tribe} shaman_ptr {sham:#x} persons {persons} +94D {bank} +959 {poured}"}
            if sham and lo <= tr(sham) < hi:
                q = rd(tr(sham), 0xB3)
                x, z = struct.unpack_from("<HH", q, 0x3D)
                lines["S"] = (f"shaman #{(sham - POOL) // 0xB3} type {q[0x2B]} st {q[0x2C]}/{q[0x2D]} "
                              f"life {struct.unpack_from('<H', q, 0x6E)[0]} fC {struct.unpack_from('<I', q, 0xC)[0]:#x} "
                              f"cell {x / 512:.1f},{z / 512:.1f} h {struct.unpack_from('<h', q, 0x41)[0]}")
            ptrs = struct.unpack("<4096I", rd(tr(THING_TABLE), 4096 * 4))
            for i, p in enumerate(ptrs):
                if not p:
                    continue
                try:
                    q = rd(p, 0xB3)
                except OSError:
                    continue
                if q[0x2A] == 10 and q[0x2B] == 12 and q[0x75] == 7 and q[0x68] == tribe and not q[0xC] & 1:
                    lines[f"P{i}"] = (f"spirit #{i} st {q[0x2C]}/{q[0x2D]} h {struct.unpack_from('<h', q, 0x41)[0]}")
            for k, v in lines.items():
                if prev.get(k) != v and not (k == "S" and prev.get(k, "").split(" cell")[0] == v.split(" cell")[0]):
                    print(f"t{turn} {v}", flush=True)
            for k in prev:
                if k not in lines:
                    print(f"t{turn} {k} gone", flush=True)
            prev = lines
            if turn - first >= turns:
                break


if __name__ == "__main__":
    main()
