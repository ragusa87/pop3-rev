"""Read-only per-turn log of formation controllers (class 10 type 1) and the persons of one tribe in state 10:
controller id, owner tribe +0x2F, required type +0x2D, shape +0x3B, member count +0x68, first free +0x69, the 12
member ids +0x6A (with each member's type), target +0x57; for each person: type, state/sub, +0x76, cell.
Prints on change. Also prints every type-1 (wildman) person found in state 10.

Usage (inside the docker rig): scripts/docker/capture.sh scripts/watch_formations.py TRIBE [--turns N]
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THING_TABLE = 0x89D188, 0x890390


def main():
    tribe = int(sys.argv[1])
    args = sys.argv[2:]
    turns = int(args[args.index("--turns") + 1]) if "--turns" in args else 2000
    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as m:
        def rd(addr, n):
            m.seek(addr)
            return m.read(n)
        last, first, prev = None, None, {}
        while True:
            turn = struct.unpack("<I", rd(tr(TURN), 4))[0]
            if turn == last:
                time.sleep(0.005)
                continue
            last = turn
            first = turn if first is None else first
            ptrs = struct.unpack("<4096I", rd(tr(THING_TABLE), 4096 * 4))
            recs = {}
            for i, p in enumerate(ptrs):
                if not p:
                    continue
                try:
                    recs[i] = rd(p, 0xB3)
                except OSError:
                    pass
            lines = {}
            for i, q in recs.items():
                if q[0xC] & 1:
                    continue
                if q[0x2A] == 10 and q[0x2B] == 1:
                    ids = struct.unpack_from("<12H", q, 0x6A)
                    mem = " ".join(f"{j}:t{recs[j][0x2B]}" if j in recs else f"{j}:?" for j in ids if j)
                    lines[f"C{i}"] = (f"C#{i} tribe {q[0x2F]} st {q[0x2C]} reqtype {q[0x2D]} shape {q[0x3B]} "
                                      f"n {q[0x68]} free {q[0x69]} target {struct.unpack_from('<HH', q, 0x57)} "
                                      f"members [{mem}]")
                elif q[0x2A] == 1 and q[0x2C] == 10 and (q[0x2F] == tribe or q[0x2B] == 1):
                    x, z = struct.unpack_from("<HH", q, 0x3D)
                    lines[f"P{i}"] = (f"P#{i} tribe {q[0x2F]} t{q[0x2B]} st {q[0x2C]}/{q[0x2D]} "
                                      f"f76 {q[0x76]:#x} cell {x / 512:.1f},{z / 512:.1f}")
            for k, v in lines.items():
                old = prev.get(k)
                if old is None or (k[0] == "C" and old != v) or (k[0] == "P" and old.split(" cell")[0] != v.split(" cell")[0]):
                    print(f"t{turn} {v}", flush=True)
            for k in prev:
                if k not in lines:
                    print(f"t{turn} {k} gone", flush=True)
            prev = lines
            if turn - first >= turns:
                break


if __name__ == "__main__":
    main()
