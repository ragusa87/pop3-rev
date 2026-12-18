"""Live, read-only: per-turn log of one tribe's braves until one enters a building (shows up in a building's
occupant word-list +0x86), or a wall-clock timeout; --all keeps logging past the first one. Also logs the
tribe's buildings and plans (class 9: workers +0x9A) whenever their type, state or head count changes, and each
brave's idle counter +0x87 on its lines. Logs each brave's state/sub-state/flags change with the turn.
Usage (inside the docker rig):
  scripts/docker/capture.sh scripts/watch_housing.py [--tribe 0] [--timeout 120] [--all] [--out mesurements/foo.log]
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN = 0x89D188
THINGS, NTHINGS = 0x890390, 4096
POOL, POOL_END = 0x8E0428, 0x8E0428 + 2000 * 0xB3
BRAVE = 2


def snapshot(rd, lo, hi):
    ptrs = struct.unpack(f"<{NTHINGS}I", rd(THINGS, NTHINGS * 4))
    things = {}
    for i, p in enumerate(ptrs):
        if lo <= p < hi:
            b = rd(p, 0xB3, raw=True)
            if b[0x2A] and not b[0xC] & 1:
                things[i] = b
    return things


def main():
    args = sys.argv[1:]
    opt = {a: args[i + 1] for i, a in enumerate(args) if a.startswith("--") and i + 1 < len(args)}
    tribe = int(opt.get("--tribe", 0))
    timeout = float(opt.get("--timeout", 120))
    keep_going = "--all" in args
    out = open(opt["--out"], "a", buffering=1) if "--out" in opt else sys.stdout

    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def rd(a, n, raw=False):
            mem.seek(a if raw else tr(a))
            return mem.read(n)

        start, first_turn, last_turn, prev = time.time(), None, None, {}
        print(f"# pid {pid} tribe {tribe} timeout {timeout}s", file=out)
        while time.time() - start < timeout:
            turn = struct.unpack("<I", rd(TURN, 4))[0]
            if turn == last_turn:
                time.sleep(0.005)
                continue
            last_turn = turn
            first_turn = turn if first_turn is None else first_turn
            t = time.time() - start
            things = snapshot(rd, tr(POOL), tr(POOL_END))
            housed = {}
            for i, b in things.items():
                if b[0x2A] == 2:
                    for w in struct.unpack_from("<6H", b, 0x86):
                        if w:
                            housed[w] = i
            for i, b in things.items():
                if b[0x2A] in (2, 9) and b[0x2F] == tribe:
                    x, z = struct.unpack_from("<HH", b, 0x3D)
                    bkey = (b[0x2A], b[0x2B], b[0x2C], b[0x9A] if b[0x2A] == 9 else b[0xA6])
                    if prev.get(("b", i)) != bkey:
                        what = "plan" if b[0x2A] == 9 else "building"
                        extra = f"workers {b[0x9A]}" if b[0x2A] == 9 else f"occupants {b[0xA6]}"
                        print(f"turn {turn} (+{turn - first_turn}) t={t:6.1f}s {what} #{i} type {b[0x2B]} "
                              f"state {b[0x2C]} {extra} cell {x / 512:.1f},{z / 512:.1f}", file=out)
                        prev[("b", i)] = bkey
            for i, b in things.items():
                if b[0x2A] != 1 or b[0x2B] != BRAVE or b[0x2F] != tribe:
                    continue
                flags = struct.unpack_from("<I", b, 0xC)[0]
                x, z = struct.unpack_from("<HH", b, 0x3D)
                key = (b[0x2C], b[0x2D], flags, housed.get(i))
                idle = struct.unpack_from("<H", b, 0x87)[0]
                if prev.get(i) != key:
                    print(f"turn {turn} (+{turn - first_turn}) t={t:6.1f}s brave #{i} state {b[0x2C]} sub {b[0x2D]} "
                          f"flags {flags:#x} idle {idle} cell {x / 512:.1f},{z / 512:.1f} in_building {housed.get(i)}", file=out)
                    prev[i] = key
                if i in housed and not keep_going:
                    bb = things[housed[i]]
                    print(f"# FIRST HOUSED: brave #{i} into building #{housed[i]} (type {bb[0x2B]}) at turn {turn} "
                          f"(+{turn - first_turn} turns, {t:.1f}s)", file=out)
                    return
        print(f"# TIMEOUT after {timeout}s: turns {first_turn}..{last_turn}", file=out)


main()
