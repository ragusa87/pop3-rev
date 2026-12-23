"""WRITES memory: stage "an enemy hut with N people inside, my fighters next to it" in a running level, to save it.

  cheat_hut3.py list
      the occupied huts and every person, with ids
  cheat_hut3.py thin HUT KEEP [--clear-outside]
      kill (life +0x6E = 0) the hut's housed people past the first KEEP, braves first; with --clear-outside also
      every other person of the hut's tribe standing outside, its shaman excepted (killing her can end the level).
      The deaths happen on the next turns: run it with the game running.
  cheat_hut3.py teleport TRIBE COUNT X Z [TYPE]
      move COUNT of TRIBE's people (TYPE, default any but the shaman; never housed ones) to cell (X, Z), spread
      over its 4 quarters and the next cells east. Relinks each one in the cell thing lists the way the exe's
      position commit (0x4EE580) does. Run it with the game PAUSED (pause menu up): it refuses while turns advance.

  cheat_hut3.py ai off|on
      the cheat menu's "Computer Player Off" (level_flags_2 0x895DA4 bit 0x100000, read by process_tribe_1): every
      computer tribe's AI stops; people keep their own per-turn behaviour. (Do not set a tribe's controller byte
      +0xC1F to 2 instead: the turn then waits for that "human" tribe's input forever.)
  cheat_hut3.py scans off|on
      the cheat menu's "Auto Guarding Off" (level_flags_2 bit 0x2000000, tested by the auto-attack check 0x4D4690):
      nobody looks for enemies on its own; explicit orders still run. Not kept in a save either.
  cheat_hut3.py watch HUT SECONDS [X Z]
      one line per turn on change: the hut's occupants, and every person within 6 cells of cell (X, Z)
      (default: the hut) with state/sub-state, order kind (+0xA7), life

Run inside the docker rig: scripts/docker/capture.sh scripts/cheat_hut3.py ...  (docs/cheat.md "Hut with 3 people")
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN = 0x89D188
LEVEL_FLAGS_2, AI_OFF, SCANS_OFF = 0x895DA4, 0x100000, 0x2000000
THINGS = 0x890390
CELLS = 0x8A03E4
POOL, POOL_END = 0x8E0428, 0x8E0428 + 2000 * 0xB3


class Game:
    def __init__(self):
        pid, self.t = find_game()
        if not pid:
            sys.exit("game not running")
        self.mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)
        self.mem.seek(self.t(THINGS))
        self.ptrs = struct.unpack("<4096I", self.mem.read(4096 * 4))

    def read(self, addr, n):
        self.mem.seek(addr)
        return self.mem.read(n)

    def write(self, addr, data):
        self.mem.seek(addr)
        self.mem.write(data)

    def turn(self):
        return struct.unpack("<I", self.read(self.t(TURN), 4))[0]

    def unit(self, i):
        p = self.ptrs[i] if 0 < i < 4096 else 0
        if not self.t(POOL) <= p < self.t(POOL_END):
            return None, None
        b = self.read(p, 0xB3)
        if b[0xC] & 1 or not b[0x2A]:
            return None, None
        return p, b

    def units(self, cls):
        for i in range(4096):
            p, b = self.unit(i)
            if b and b[0x2A] == cls:
                yield i, p, b

    def cell_addr(self, x, z):
        return self.t(CELLS) + (((z >> 9) & 127) * 128 + ((x >> 9) & 127)) * 16

    def corner_height(self, cx, cz):
        return struct.unpack("<H", self.read(self.t(CELLS) + ((cz & 127) * 128 + (cx & 127)) * 16 + 4, 2))[0]

    def ground(self, x, z):
        """Bilinear ground height at a world point from the 4 corner heights (close enough for a standing person)."""
        cx, cz, fx, fz = x >> 9, z >> 9, (x & 511) / 512, (z & 511) / 512
        h00, h10 = self.corner_height(cx, cz), self.corner_height(cx + 1, cz)
        h01, h11 = self.corner_height(cx, cz + 1), self.corner_height(cx + 1, cz + 1)
        return int(h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz)

    def move(self, i, x, z):
        """The exe's position commit: unlink from the old cell's chain (+0x20 next, +0x22 prev, head at cell +6),
        link at the new cell's head, +0xC |= 0x20000, then the position."""
        p, b = self.unit(i)
        nxt, prv = struct.unpack_from("<HH", b, 0x20)
        ox, oz = struct.unpack_from("<HH", b, 0x3D)
        if prv:
            self.write(self.ptrs[prv] + 0x20, struct.pack("<H", nxt))
        else:
            self.write(self.cell_addr(ox, oz) + 6, struct.pack("<H", nxt))
        if nxt:
            self.write(self.ptrs[nxt] + 0x22, struct.pack("<H", prv))
        new = self.cell_addr(x, z)
        head = struct.unpack("<H", self.read(new + 6, 2))[0]
        self.write(p + 0x20, struct.pack("<HH", head, 0))
        if head:
            self.write(self.ptrs[head] + 0x22, struct.pack("<H", i))
        self.write(new + 6, struct.pack("<H", i))
        flags = struct.unpack_from("<I", b, 0xC)[0] | 0x20000
        self.write(p + 0xC, struct.pack("<I", flags))
        h = self.ground(x, z)
        self.write(p + 0x3D, struct.pack("<HHH", x, z, h))
        self.write(p + 0x4F, struct.pack("<HHH", x, z, h))
        self.write(p + 0x49, struct.pack("<hhh", 0, 0, 0))
        return h


def where(b):
    x, z, h = struct.unpack_from("<HHH", b, 0x3D)
    return f"({x / 512:.1f},{z / 512:.1f}) h {h}"


def occupants(g, b):
    out = []
    for w in struct.unpack_from("<6H", b, 0x86):
        _, o = g.unit(w) if w else (None, None)
        if o and o[0x2A] == 1:
            out.append((w, o))
    return out


def cmd_list(g):
    print("turn", g.turn())
    for i, _, b in g.units(2):
        occ = occupants(g, b)
        if occ:
            print(f"hut #{i} type {b[0x2B]} tribe {b[0x2F]} at {where(b)} +0xA6 {b[0xA6]} inside "
                  + " ".join(f"#{w}:t{o[0x2B]}" for w, o in occ))
    for i, _, b in g.units(1):
        print(f"#{i} type {b[0x2B]} tribe {b[0x2F]} state {b[0x2C]}/{b[0x2D]} life {struct.unpack_from('<H', b, 0x6E)[0]} "
              f"at {where(b)}")


def cmd_thin(g, hut, keep, clear_outside):
    _, b = g.unit(hut)
    occ = sorted(occupants(g, b), key=lambda wo: wo[1][0x2B] != 2)
    victims = [w for w, _ in occ[:max(0, len(occ) - keep)]]
    if clear_outside:
        housed = {w for w, _ in occ}
        victims += [i for i, _, o in g.units(1)
                    if o[0x2F] == b[0x2F] and o[0x2B] != 7 and i not in housed and o[0x2C] not in (3, 21)]
    for v in victims:
        p, o = g.unit(v)
        g.write(p + 0x6E, struct.pack("<H", 0))
        print(f"killed #{v} type {o[0x2B]} state {o[0x2C]} at {where(o)}")


def cmd_teleport(g, tribe, count, cx, cz, typ):
    t0 = g.turn()
    time.sleep(0.4)
    if g.turn() != t0:
        sys.exit("turns are advancing: pause the game first (Escape)")
    movers = [(i, b) for i, _, b in g.units(1)
              if b[0x2F] == tribe and b[0x2C] not in (3, 21) and (b[0x2B] == typ if typ else b[0x2B] != 7)][:count]
    for k, (i, b) in enumerate(movers):
        x = ((cx + k // 4) % 128) * 512 + (128 if k % 2 == 0 else 384)
        z = (cz % 128) * 512 + (128 if k % 4 < 2 else 384)
        h = g.move(i, x, z)
        print(f"moved #{i} type {b[0x2B]} from {where(b)} to ({x / 512:.2f},{z / 512:.2f}) h {h}")


def cmd_ai(g, off, bit=AI_OFF):
    a = g.t(LEVEL_FLAGS_2)
    old = struct.unpack("<I", g.read(a, 4))[0]
    new = old | bit if off else old & ~bit
    g.write(a, struct.pack("<I", new))
    print(f"level_flags_2 {old:#x} -> {new:#x}")


def cmd_watch(g, hut, seconds, cx, cz):
    last_turn, last = None, None
    end = time.time() + seconds
    while time.time() < end:
        t = g.turn()
        if t == last_turn:
            time.sleep(0.02)
            continue
        last_turn = t
        _, b = g.unit(hut)
        parts = [f"hut {b[0xA6] if b else 'gone'} in"
                 + (" " + ",".join(f"#{w}" for w, _ in occupants(g, b)) if b else "")
                 + (f" 9C={b[0x9C]:#x} wear={struct.unpack_from('<H', b, 0x9E)[0]} cc={b[0x2E]} "
                    f"wood={struct.unpack_from('<H', b, 0x74)[0]}" if b else "")]
        if b and cx is None:
            cx, cz = struct.unpack_from("<HH", b, 0x3D)
            cx, cz = cx // 512, cz // 512
        for i, _, o in g.units(1):
            x, z = struct.unpack_from("<HH", o, 0x3D)
            dx, dz = (x // 512 - cx + 64) % 128 - 64, (z // 512 - cz + 64) % 128 - 64
            if abs(dx) <= 6 and abs(dz) <= 6 and o[0x2C] != 21:
                ctl = ""
                if o[0x2C] in (25, 29):
                    cid = struct.unpack_from("<H", o, 0x9D)[0]
                    _, c = g.unit(cid) if cid else (None, None)
                    if c:
                        ctl = f" c{cid}:{c[0x2B]}/{c[0x2C]}/{c[0x2D]} m{c[0x26]}"
                parts.append(f"#{i} t{o[0x2B]} r{o[0x2F]} {o[0x2C]}/{o[0x2D]} k{o[0xA7]} a{o[0xA8]}{ctl} "
                             f"L{struct.unpack_from('<H', o, 0x6E)[0]} ({x / 512:.1f},{z / 512:.1f})")
        line = " | ".join(parts)
        if line != last:
            print(f"turn {t}: {line}", flush=True)
            last = line


def main():
    g = Game()
    a = sys.argv[1:]
    if not a or a[0] == "list":
        cmd_list(g)
    elif a[0] == "thin":
        cmd_thin(g, int(a[1]), int(a[2]), "--clear-outside" in a)
    elif a[0] == "teleport":
        cmd_teleport(g, int(a[1]), int(a[2]), int(a[3]), int(a[4]), int(a[5]) if len(a) > 5 else 0)
    elif a[0] == "ai":
        cmd_ai(g, a[1] == "off")
    elif a[0] == "scans":
        cmd_ai(g, a[1] == "off", SCANS_OFF)
    elif a[0] == "watch":
        cmd_watch(g, int(a[1]), float(a[2]), int(a[3]) if len(a) > 4 else None, int(a[4]) if len(a) > 4 else None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
