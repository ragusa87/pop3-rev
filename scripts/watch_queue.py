"""Read-only: a training/queue building's admission fields and its queue, per turn on change: occupants +0xA6,
entering +0xAD, gate +0xAB, queue head +0xA2, +0x9C, +0x14, and each listed person's state/sub-state, rank +0xAA,
next +0x85, +0x14 bit 0x20, +0x70 timer; plus extra person ids given. Usage: watch_queue.py SECONDS BUILDING [ID...]"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cheat_hut3 import Game  # noqa: E402


def main():
    secs, bid, extra = float(sys.argv[1]), int(sys.argv[2]), [int(a) for a in sys.argv[3:]]
    g = Game()
    last, end = None, time.time() + secs
    while time.time() < end:
        t = g.turn()
        _, b = g.unit(bid)
        if not b:
            print(f"turn {t}: building gone", flush=True)
            return
        head = struct.unpack_from("<H", b, 0xA2)[0]
        occ = [w for w in struct.unpack_from("<6H", b, 0x86) if w]
        s = (f"in {b[0xA6]} [{','.join(map(str, occ))}] enter {b[0xAD]} gate {b[0xAB]} head {head} "
             f"9C={b[0x9C]:#x} 14={struct.unpack_from('<I', b, 0x14)[0]:#x} st {b[0x2C]}/{b[0x2D]}")
        ids, seen, q = [], set(), head
        while q and q not in seen and len(ids) < 20:
            seen.add(q)
            ids.append(q)
            _, p = g.unit(q)
            q = struct.unpack_from("<H", p, 0x85)[0] if p else 0
        for i in ids + [e for e in extra if e not in ids]:
            _, p = g.unit(i)
            if p:
                x, z = struct.unpack_from("<HH", p, 0x3D)
                s += (f" | #{i} t{p[0x2B]} {p[0x2C]}/{p[0x2D]} k{p[0xA7]} rank{p[0xAA]} "
                      f"q{(struct.unpack_from('<I', p, 0x14)[0] >> 5) & 1} spd{struct.unpack_from('<h', p, 0x5F)[0]} T{struct.unpack_from('<h', p, 0x70)[0]} "
                      f"({x / 512:.1f},{z / 512:.1f})")
        key = s
        if key != last:
            print(f"turn {t}: {s}", flush=True)
            last = key
        time.sleep(0.02)


if __name__ == "__main__":
    main()
