"""WRITES memory: live checks of Magical Shield (docs/cheat.md "Magical Shield, live").

  shield_check.py groups [TRIBE]        outdoor people of each enemy tribe, by cell cluster
  shield_check.py charge SPELL [N]      give the player N charges (default 4)
  shield_check.py shield ID [ID ...]    what the spell's own apply step 0x5156F0 writes: +0x14 bit 0x8000 and the timer +0xA5
  shield_check.py watch SECONDS X Z R [--out F]
        per turn, on change: every person within R cells of (X, Z) (state, tribe, life, flags) and every
        spell unit, shot, hypnotism effect and whirlwind in play
  shield_check.py trial SPELL ICON_X ICON_Y SECONDS OUT [--after] [--own] [--bare]
        one full trial with real clicks: picks the enemy cell with the most idle people, brings it under the
        pointer, shields every other person there (--after: only once the spell's effect is in play, as a shielded
        person in the target cell deflects a whirlwind's shot), casts,
        --own: the player's own people instead (never a deflection); --bare: shields nobody.
        ICON is any spell icon with a charge (the aimed spell is then written over it). Logs as `watch`

Run inside the docker rig: scripts/docker/capture.sh scripts/shield_check.py ...
"""
import os
import struct
import subprocess
import sys
import time
from collections import defaultdict

from cheat_hut3 import Game, where

CHARGES, SHIELD, HYPNO = 0x96071E, 0x8000, 0x4000
SHIELD_COUNT, PICKED_CELL, CAMERA, CAST_POINT = 0x5AA4F8, 0x87CABE, 0x89D1C8 + 0x24, 0x87CAE2
AIMED_SPELL = 0x89CE81
POINTS = [(440, 300), (300, 350), (520, 380), (250, 250), (560, 250), (400, 200)]
EFFECTS = {0x10: "hypnotism", 0x14: "whirlwind", 0x3B: "hypno-flash"}


def field(b, off, fmt="<I"):
    return struct.unpack_from(fmt, b, off)[0]


def cell(b):
    return field(b, 0x3D, "<H") / 512, field(b, 0x3F, "<H") / 512


def wrap(d):
    return (d + 64) % 128 - 64


def describe(i, b):
    marks = ("S" if field(b, 0x14) & SHIELD else "") + ("H" if field(b, 0x10) & HYPNO else "")
    x, z = cell(b)
    if "S" in marks:
        marks += str(b[0xA5])
    return (f"#{i} t{b[0x2B]} tribe{b[0x2F]} st{b[0x2C]}/{b[0x2D]} life{field(b, 0x6E, '<h')} [{marks}] "
            f"({x:.2f},{z:.2f}) h{field(b, 0x41, '<h')}")


def groups(g, only=None):
    clusters = defaultdict(list)
    for i, _, b in g.units(1):
        if b[0x2F] in (0, 255) or (only is not None and b[0x2F] != only):
            continue
        if field(b, 0x9F, "<H") or b[0x2B] in (1, 7, 8) or b[0x2C] in (3, 21):
            continue
        x, z = cell(b)
        clusters[b[0x2F], int(x) // 3, int(z) // 3].append((i, b))
    print("turn", g.turn())
    for _, members in sorted(clusters.items(), key=lambda kv: -len(kv[1]))[:12]:
        print(len(members), "|", "; ".join(describe(i, b) for i, b in members[:8]))


def charge(g, spell, n):
    a = g.t(CHARGES + spell)
    old = g.read(a, 1)[0]
    g.write(a, bytes([(old & 0xF0) | n]))
    print(f"spell {spell}: {old:#x} -> {(old & 0xF0) | n:#x}")


def shield(g, ids):
    for i in ids:
        p, b = g.unit(i)
        g.write(p + 0x14, struct.pack("<I", field(b, 0x14) | SHIELD))
        g.write(p + 0xA5, g.read(g.t(SHIELD_COUNT), 1))
        print("shielded", describe(i, g.unit(i)[1]))


def unshield(g, ids):
    for i in ids:
        p, b = g.unit(i)
        g.write(p + 0x14, struct.pack("<I", field(b, 0x14) & ~SHIELD))


def xdo(*args):
    env = dict(os.environ, DISPLAY=":99")
    return subprocess.run(["xdotool", *map(str, args)], env=env, capture_output=True, text=True).stdout


def point(g, x, y):
    geo = dict(l.split("=") for l in xdo("search", "--name", "Populous", "getwindowgeometry", "--shell").split()[:5])
    xdo("mousemove", int(geo["X"]) + x, int(geo["Y"]) + y)
    subprocess.run(["python3", "scripts/cursor_resync.py", str(x), str(y)], capture_output=True)
    xdo("mousemove_relative", 1, 0)
    time.sleep(0.3)


def click(g, x, y):
    point(g, x, y)
    xdo("mousedown", 1)
    time.sleep(0.1)
    xdo("mouseup", 1)
    time.sleep(0.2)


def picked_cell(g):
    return [c // 2 for c in g.read(g.t(PICKED_CELL), 2)]


def busiest_cell(g, own):
    cells = defaultdict(list)
    for i, _, b in g.units(1):
        if b[0x2F] != 255 and (b[0x2F] == 0) == own and b[0x2B] in (2, 3, 4, 6) and b[0x2C] == 19 and not field(b, 0x9F, "<H"):
            x, z = cell(b)
            cells[int(x), int(z)].append(i)
    return max(cells.items(), key=lambda kv: len(kv[1]))


def aim(g, target):
    """Shift the camera focus (player tribe +0x24) until a click would cast on TARGET, from a screen point where no
    building covers it (the cast point snaps to a hovered building's centre)."""
    for x, y in POINTS:
        point(g, x, y)
        focus = [target[0] * 512 + 256, target[1] * 512 + 256]
        for _ in range(8):
            g.write(g.t(CAMERA), struct.pack("<HH", *(int(f) % 65536 for f in focus)))
            time.sleep(0.15)
            got = picked_cell(g)
            if got == list(target):
                break
            focus = [f + wrap(t - c) * 512 for f, t, c in zip(focus, target, got)]
        aimed = [v >> 9 for v in struct.unpack("<HH", g.read(g.t(CAST_POINT), 4))]
        if aimed == list(target):
            return True
    return False


def trial(g, spell, icon, seconds, out, after, own, bare):
    charge(g, spell, 4)
    click(g, *icon)
    g.write(g.t(AIMED_SPELL), bytes([spell]))
    target, ids = busiest_cell(g, own)
    aimed = aim(g, target)
    ids = [i for i in ids if g.unit(i)[1] and [int(c) for c in cell(g.unit(i)[1])] == list(target)]
    chosen = [] if bare else ids[::2]
    print("target", target, "aimed", aimed, "in cell", ids, "to shield", chosen, "turn", g.turn(), file=out)
    if not aimed:
        sys.exit("no clear view of the target cell")
    if after:
        unshield(g, ids)
    else:
        shield(g, chosen)
    xdo("mousedown", 1)
    time.sleep(0.1)
    xdo("mouseup", 1)
    watch(g, seconds, *target, 4, out, chosen if after else ())


def watch(g, seconds, cx, cz, r, out, late=()):
    end, turn, last = time.time() + seconds, None, {}
    while time.time() < end:
        t = g.turn()
        if t == turn:
            time.sleep(0.01)
            continue
        turn, now = t, {}
        for cls in (1, 7, 8, 11):
            for i, _, b in g.units(cls):
                x, z = cell(b)
                near = abs(wrap(x - cx)) <= r and abs(wrap(z - cz)) <= r
                if cls == 1 and near:
                    now[i] = describe(i, b)
                elif cls == 7 and b[0x2B] in EFFECTS:
                    if late:
                        shield(g, late)
                        late = ()
                    now[i] = f"  {EFFECTS[b[0x2B]]} #{i} tribe{b[0x2F]} ({x:.1f},{z:.1f})"
                elif cls in (8, 11):
                    now[i] = f"  {'shot' if cls == 8 else 'spell'} #{i} t{b[0x2B]} tribe{b[0x2F]} ({x:.1f},{z:.1f})"
        lines = [v for i, v in now.items() if last.get(i) != v] + [f"gone {last[i]}" for i in last if i not in now]
        if lines:
            print(t, *lines, sep="\n  ", file=out, flush=True)
        last = now


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    g = Game()
    if cmd == "groups":
        groups(g, int(args[0]) if args else None)
    elif cmd == "charge":
        charge(g, int(args[0]), int(args[1]) if len(args) > 1 else 4)
    elif cmd == "shield":
        shield(g, map(int, args))
    elif cmd == "trial":
        trial(g, int(args[0]), (int(args[1]), int(args[2])), float(args[3]), open(args[4], "w"), "--after" in args, "--own" in args, "--bare" in args)
    elif cmd == "watch":
        out = open(args[args.index("--out") + 1], "w") if "--out" in args else sys.stdout
        watch(g, float(args[0]), float(args[1]), float(args[2]), float(args[3]), out)


if __name__ == "__main__":
    main()
