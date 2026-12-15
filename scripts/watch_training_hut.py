"""Read-only per-turn log of one training building and every person heading for it or inside it.
Building: +0xA6 inside, occupant words +0x86..+0x91, +0xA2 queue head, +0xAB admission gate, +0xAD/+0xAE entering
count/reset timer, +0x14, +0x9C, +0xAC, +0x96 cost, +0x98 stored. Persons (any with +0x89 == the building, or
listed as occupant, or given with --ids): type, state/sub, +0x89, +0x85, +0xAA rank, +0xA9 ripple, +0x14, +0x5F,
+0xC, cell. Prints the lines that changed each turn, plus the raw tribe dword +0x965 (mana, unverified) every 16 turns.

Usage (inside the docker rig):
  scripts/docker/capture.sh scripts/watch_training_hut.py BUILDING_ID [--turns N] [--ids ID,ID,...]
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THING_TABLE = 0x89D188, 0x890390
TRIBES, TSTRIDE = 0x89D1C8, 0xC65


def main():
    bid = int(sys.argv[1])
    args = sys.argv[2:]
    turns = int(args[args.index("--turns") + 1]) if "--turns" in args else 3000
    extra = {int(i) for i in args[args.index("--ids") + 1].split(",")} if "--ids" in args else set()
    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as m:
        def rd(addr, n):
            m.seek(addr)
            return m.read(n)
        last_turn, first, prev = None, None, {}
        while True:
            turn = struct.unpack("<I", rd(tr(TURN), 4))[0]
            if turn == last_turn:
                time.sleep(0.005)
                continue
            last_turn = turn
            first = turn if first is None else first
            ptrs = struct.unpack("<4096I", rd(tr(THING_TABLE), 4096 * 4))
            b = rd(ptrs[bid], 0xB3)
            occ = struct.unpack_from("<6H", b, 0x86)
            tribe = b[0x2F]
            lines = {"B": (f"B#{bid} inside {b[0xA6]} occ {list(occ)} head {struct.unpack_from('<H', b, 0xA2)[0]} "
                           f"gate {b[0xAB]} entering {b[0xAD]}/{b[0xAE]} f14 {struct.unpack_from('<I', b, 0x14)[0]:#x} "
                           f"f9c {struct.unpack_from('<H', b, 0x9C)[0]:#x} ac {b[0xAC]} "
                           f"cost {struct.unpack_from('<H', b, 0x96)[0]} stored {struct.unpack_from('<I', b, 0x98)[0]}")}
            for i, p in enumerate(ptrs):
                if not p or i == bid:
                    continue
                try:
                    q = rd(p, 0xB3)
                except OSError:
                    continue
                if q[0x2A] != 1 or q[0x2F] != tribe:
                    continue
                target = struct.unpack_from("<H", q, 0x89)[0]
                if target != bid and i not in occ and i not in extra:
                    continue
                x, z = struct.unpack_from("<HH", q, 0x3D)
                lines[i] = (f"P#{i} t{q[0x2B]} st {q[0x2C]}/{q[0x2D]} tgt {target} next {struct.unpack_from('<H', q, 0x85)[0]} "
                            f"rank {q[0xAA]} rip {q[0xA9]} f14 {struct.unpack_from('<I', q, 0x14)[0]:#x} "
                            f"spd {q[0x5F]} fC {struct.unpack_from('<I', q, 0xC)[0]:#x} cell {x / 512:.1f},{z / 512:.1f}")
            for k, v in lines.items():
                if prev.get(k) != v:
                    print(f"t{turn} {v}", flush=True)
            for k in prev:
                if k not in lines:
                    print(f"t{turn} P#{k} no longer tracked", flush=True)
            prev = lines
            if turn % 16 == 0:
                mana = struct.unpack("<i", rd(tr(TRIBES + tribe * TSTRIDE + 0x965), 4))[0]
                print(f"t{turn} tribe+0x965 {mana}", flush=True)
            if turn - first >= turns:
                break


if __name__ == "__main__":
    main()
