"""Read-only, per turn: the player shaman's position, height, state and cast range (0x4C2E30 formula) against each
target thing id - distance, in/out of range - plus each target's state. One line per turn in which anything changed.
Usage (docker rig): scripts/docker/capture.sh scripts/watch_cast_range.py SPELL ID [ID ...] [--turns N] [--out F]"""
import math
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402
from blast_range import BANDS, SHAMAN, SPELL_RANGE, THINGS, TRIBE0, TURN, dist, scaled_range  # noqa: E402


def main():
    args, opts = [], {}
    it = iter(sys.argv[1:])
    for a in it:
        if a.startswith("--"):
            opts[a] = next(it)
        else:
            args.append(int(a))
    turns = int(opts.get("--turns", 10**9))
    out = open(opts["--out"], "a", buffering=1) if "--out" in opts else sys.stdout
    spell, ids = args[0], args[1:]
    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def rd(addr, fmt):
            mem.seek(addr)
            return struct.unpack(fmt, mem.read(struct.calcsize(fmt)))
        base = rd(tr(SPELL_RANGE + spell * 62), "<i")[0]
        bands = rd(tr(BANDS), "<8i")
        last_turn, last_line, start = None, None, None
        while True:
            t = rd(tr(TURN), "<I")[0]
            if t == last_turn:
                time.sleep(0.01)
                continue
            last_turn = t
            start = t if start is None else start
            if t - start > turns:
                return
            sp = rd(tr(TRIBE0 + SHAMAN), "<I")[0]
            if not sp:
                line = "no shaman"
            else:
                st, st2 = rd(sp + 0x2C, "<BB")
                sx, sz, sh = rd(sp + 0x3D, "<HHh")
                inside = rd(sp + 0xE, "<B")[0] & 0x80
                r, pct = scaled_range(base, sh, bands)
                line = f"shaman st {st}/{st2} ({sx},{sz}) cell ({sx / 512:.2f},{sz / 512:.2f}) h {sh} in {inside:#x} range {r}"
                ptrs = rd(tr(THINGS), "<4096I")
                for i in ids:
                    p = ptrs[i]
                    if not p:
                        line += f" | #{i} gone"
                        continue
                    c, ty, s1, s2 = rd(p + 0x2A, "<BBBB")
                    x, z, h = rd(p + 0x3D, "<HHh")
                    life = rd(p + 0x6E, "<h")[0]
                    d = dist((sx, sz), (x, z))
                    line += (f" | #{i} {c}/{ty} st {s1}/{s2} life {life} ({x},{z}) h {h} d {d} = {d / 512:.2f}c "
                             f"{'IN' if d <= r else 'OUT'} {(r - d) / 512:+.2f}")
            if line != last_line:
                print(f"t{t} {line}", file=out, flush=True)
                last_line = line


if __name__ == "__main__":
    main()
