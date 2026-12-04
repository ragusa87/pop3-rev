"""Live, read-only per-turn change log of things around a point (or everywhere), for spell/construction measurements.

Logs, every simulation turn:
- persons (class 1): a line whenever state, sub-state, type, tribe, life, carried wood (+0x78), flags +0xC,
  draw object (+0x33 u16, = VSTART x 8 for persons) or BLOWN-ness change; and EVERY turn while airborne (BLOWN bit
  +0xC 0x80000, or more than 64 above its cell's corner height) with pos/height/velocity +0x49/+0x4B/+0x4D.
- buildings (class 2) and wood-stock companions (class 9): state, sub-state, stage +0x78, stock +0x96, draw class.
- every other non-tree thing (effects 7, scenery 5 non-tree, shots 8, ...): born / died / state change, with
  class/type/state/pos/height/draw object and the stored target point +0x57/+0x59.
- cell ground heights within RADIUS cells of the centre: every change against the previous turn.

Usage (inside the docker rig):
  scripts/docker/capture.sh scripts/watch_live.py --center X Z --radius R [--turns N] [--tribes 0,1]
      [--ids 1,2,3] [--out mesurements/foo.log]
--ids restricts person lines to those thing ids (other classes still logged by radius).
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN = 0x89D188
THINGS, NTHINGS = 0x890390, 4096
CELLS = 0x8A03F0
POOL, POOL_END = 0x8E0428, 0x8E0428 + 2000 * 0xB3
BLOWN = 0x80000


def wrap_d(a, b):
    d = (a - b) % 65536
    return d - 65536 if d > 32768 else d


def ground(cells, x, z):
    cx, cz = (x >> 9) & 127, (z >> 9) & 127
    return struct.unpack_from("<H", cells, (cz * 128 + cx) * 16 + 8)[0]


def main():
    args = sys.argv[1:]
    opt = {a: args[i + 1] for i, a in enumerate(args) if a.startswith("--") and i + 1 < len(args)}
    cx, cz = (int(float(v) * 512) for v in (args[args.index("--center") + 1], args[args.index("--center") + 2])) \
        if "--center" in args else (None, None)
    radius = float(opt.get("--radius", 200)) * 512
    max_turns = int(opt.get("--turns", 10**9))
    tribes = {int(t) for t in opt["--tribes"].split(",")} if "--tribes" in opt else None
    ids = {int(t) for t in opt["--ids"].split(",")} if "--ids" in opt else None
    out = open(opt["--out"], "a", buffering=1) if "--out" in opt else sys.stdout

    def near(x, z):
        return cx is None or (abs(wrap_d(x, cx)) <= radius and abs(wrap_d(z, cz)) <= radius)

    pid, tr = find_game()
    print(f"# attached pid {pid}; args {' '.join(args)}", file=out)
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def rd(a, n):
            mem.seek(tr(a))
            return mem.read(n)

        last_turn, first, prev, prev_h = None, None, {}, None
        while True:
            turn = struct.unpack("<I", rd(TURN, 4))[0]
            if turn == last_turn:
                time.sleep(0.004)
                continue
            last_turn = turn
            first = turn if first is None else first
            if turn - first > max_turns:
                break
            cells = rd(CELLS, 128 * 128 * 16)
            ptrs = struct.unpack(f"<{NTHINGS}I", rd(THINGS, NTHINGS * 4))
            now = {}
            for i, p in enumerate(ptrs):
                if not POOL <= p < POOL_END:
                    continue
                try:
                    mem.seek(p)
                    b = mem.read(0xB3)
                except OSError:
                    continue
                if len(b) < 0xB3 or b[0xC] & 1:
                    continue
                cls, typ, st, sub, tribe = b[0x2A], b[0x2B], b[0x2C], b[0x2D], b[0x2F]
                if cls == 5 and typ <= 8:
                    continue
                if cls not in (1, 2, 5, 6, 7, 8, 9, 10):
                    continue
                x, z, h = struct.unpack_from("<HHh", b, 0x3D)
                if not near(x, z):
                    continue
                if cls == 1 and ((tribes and tribe not in tribes) or (ids and i not in ids)):
                    continue
                flags = struct.unpack_from("<I", b, 0xC)[0]
                if cls == 1:
                    vel = struct.unpack_from("<hhh", b, 0x49)
                    life = struct.unpack_from("<h", b, 0x6E)[0]
                    g = ground(cells, x, z)
                    air = bool(flags & BLOWN) or h > g + 64
                    obj = struct.unpack_from("<H", b, 0x33)[0]
                    key = (typ, tribe, st, sub, life, b[0x78], flags, obj, air)
                    now[i] = key
                    if prev.get(i) != key or air:
                        print(f"{turn} P#{i} t{typ} tr{tribe} st {st}/{sub} life {life} wood {b[0x78]} fl {flags:#x} "
                              f"obj {obj} vstart {obj / 8:g} pos ({x},{z}) h {h} g {g} vel {vel} t70 {struct.unpack_from('<h', b, 0x70)[0]}"
                              f"{' AIR' if air else ''}", file=out)
                elif cls in (2, 9):
                    key = (typ, st, sub, b[0x78], struct.unpack_from("<h", b, 0x96)[0], b[0x3A], b[0x2F])
                    now[i] = key
                    if prev.get(i) != key:
                        print(f"{turn} B#{i} c{cls} t{typ} tr{tribe} st {st}/{sub} stage {b[0x78]} stock {key[4]} "
                              f"draw {b[0x3A]} pos ({x},{z}) h {h}", file=out)
                else:
                    key = (cls, typ, st, sub)
                    now[i] = key
                    if prev.get(i) != key:
                        tag = "born" if i not in prev else "chg"
                        print(f"{turn} {tag} #{i} {cls}/{typ:#x} st {st}/{sub} tr {tribe} pos ({x},{z}) h {h} "
                              f"obj {b[0x33]} draw {b[0x3A]} life6c {struct.unpack_from('<h', b, 0x6C)[0]} "
                              f"t57 {struct.unpack_from('<HH', b, 0x57)}", file=out)
            for i in prev.keys() - now.keys():
                print(f"{turn} gone #{i} {prev[i]}", file=out)
            prev = now
            if cx is not None:
                r = int(radius // 512)
                hs = {}
                for dz in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        c = (((cz >> 9) + dz) & 127, ((cx >> 9) + dx) & 127)
                        hs[c] = struct.unpack_from("<H", cells, (c[0] * 128 + c[1]) * 16 + 8)[0]
                if prev_h is not None:
                    diff = [f"({c[1]},{c[0]}):{prev_h[c]}->{v}" for c, v in hs.items() if prev_h[c] != v]
                    if diff:
                        print(f"{turn} H " + " ".join(diff), file=out)
                prev_h = hs


if __name__ == "__main__":
    main()
