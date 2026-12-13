"""Read-only: every live building's owner, type and occupant word-list (+0x86, 6 words, resolved via the thing
table: valid = +0xC bit 0x1 clear and class +0x2A != 0), with each occupant's class/type, plus the +0xA6 byte.
Usage (inside the docker rig):  scripts/docker/capture.sh scripts/list_hut_occupants.py
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

THING_TABLE = 0x890390
POOL, POOL_END = 0x8E0428, 0x8E0428 + 2000 * 0xB3

pid, translate = find_game()
with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
    mem.seek(translate(THING_TABLE))
    ptrs = struct.unpack("<4096I", mem.read(4096 * 4))
    lo, hi = translate(POOL), translate(POOL_END)

    def thing(i):
        p = ptrs[i] if 0 < i < 4096 else 0
        if not lo <= p < hi:
            return None
        mem.seek(p)
        return mem.read(0xB3)

    for i in range(4096):
        b = thing(i)
        if not b or b[0x2A] != 2 or b[0xC] & 1:
            continue
        occ = []
        for w in struct.unpack_from("<6H", b, 0x86):
            o = thing(w) if w else None
            if o and not o[0xC] & 1 and o[0x2A]:
                occ.append(f"{w}:c{o[0x2A]}t{o[0x2B]}")
        x, z = struct.unpack_from("<HH", b, 0x3D)
        print(f"#{i} type {b[0x2B]} tribe {b[0x2F]} state {b[0x2C]} cell {x // 512},{z // 512} "
              f"+0xA6 {b[0xA6]} occupants {len(occ)} {' '.join(occ)}")
