"""Read-only: Blast cast-range check, live. Prints the live range constants, the given markers' cells, the player
shaman's position/height and her range by the 0x4C2E30 formula, and every person within 12 cells of her with its
distance (cells) and whether it is in range. Usage: blast_range.py [SPELL=2] [MARKER ...]"""
import math
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THINGS, MARKERS = 0x89D188, 0x890390, 0x89B7A5
SPELL_RANGE, BANDS = 0x5A80EE, 0x5AA538
TRIBE0, TRIBE_STRIDE, SHAMAN = 0x89D1C8, 0xC65, 0x89D


def dist(a, b):
    d = [min(abs(a[i] - b[i]), 0x10000 - abs(a[i] - b[i])) for i in (0, 1)]
    return math.isqrt(d[0] ** 2 + d[1] ** 2)


def scaled_range(base, h, bands):
    band = max(0, min(7, h >> 7))
    if band < 7:
        frac = ((h - band * 128) << 8) >> 7
        pct = bands[band] + (frac * (bands[band + 1] - bands[band]) >> 8)
    else:
        pct = bands[7]
    return pct * base >> 8, pct


def main():
    spell = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    markers = [int(a) for a in sys.argv[2:]]
    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def rd(addr, fmt):
            mem.seek(tr(addr))
            return struct.unpack(fmt, mem.read(struct.calcsize(fmt)))
        print("turn", rd(TURN, "<I")[0])
        base = rd(SPELL_RANGE + spell * 62, "<i")[0]
        bands = rd(BANDS, "<8i")
        print("base range", base, "bands (x/256)", bands)
        for m in markers:
            v = rd(MARKERS + 2 * m, "<H")[0]
            print(f"marker {m}: cell ({(v & 0xFF) / 2:.1f},{(v >> 8) / 2:.1f})")
        sp = rd(TRIBE0 + SHAMAN, "<I")[0]
        if not sp:
            print("no shaman")
            return
        mem.seek(sp + 0x3D)
        sx, sz, sh = struct.unpack("<HHh", mem.read(6))
        mem.seek(sp + 0xE)
        inside = mem.read(1)[0] & 0x80
        r, pct = scaled_range(base, sh, bands)
        print(f"shaman at ({sx},{sz}) cell ({sx / 512:.2f},{sz / 512:.2f}) h {sh} band% {pct * 100 / 256:.1f} "
              f"range {r} = {r / 512:.2f} cells (+1/3 if in a built drum tower; +0xE&0x80={inside})")
        ptrs = rd(THINGS, "<4096I")
        for i, p in enumerate(ptrs):
            if not p:
                continue
            try:
                mem.seek(p + 0x2A)
                cls, typ, st, st2, _, tribe = struct.unpack("<6B", mem.read(6))
                mem.seek(p + 0x3D)
                x, z, h = struct.unpack("<HHh", mem.read(6))
            except OSError:
                continue
            if cls != 1 or p == sp:
                continue
            d = dist((sx, sz), (x, z))
            if d > 12 * 512:
                continue
            print(f"#{i} type {typ} tribe {tribe} state {st}/{st2} at ({x},{z}) cell ({x / 512:.2f},{z / 512:.2f}) "
                  f"h {h} dist {d} = {d / 512:.2f} cells {'IN' if d <= r else 'OUT'} (margin {(r - d) / 512:+.2f})")


if __name__ == "__main__":
    main()
