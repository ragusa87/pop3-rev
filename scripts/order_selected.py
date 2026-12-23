"""WRITES memory: order people the way a player's click does: select exactly them (+0x7A bit 0x80, cleared on the
rest of their tribe), then stage tribe_cmd 0x57 (the pointer-action commit, ring slot 0; commands.tsv 0x5c) in the
tribe's staging record (0x897997 + 15 x tribe): arg1 = kind | target << 16, arg2 = a packed position (optional).

  order_selected.py KIND TARGET ID [ID...]          e.g. 8 556 1314: go into building #556
  order_selected.py KIND X,Z ID [ID...]             a cell instead (e.g. kind 3, move): arg2 = the packed half-cell
                                                    bytes (2X, 2Z), target 0

Run inside the docker rig: scripts/docker/capture.sh scripts/order_selected.py ...
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cheat_hut3 import Game  # noqa: E402

STAGING, TRIBES, TSTRIDE = 0x897997, 0x89D1C8, 0xC65


def main():
    kind, ids = int(sys.argv[1], 0), [int(a) for a in sys.argv[3:]]
    cell = None
    if "," in sys.argv[2]:
        cx, cz = (int(v) for v in sys.argv[2].split(","))
        cell, target = (2 * cx) | ((2 * cz) << 8), 0
    else:
        target = int(sys.argv[2], 0)
    g = Game()
    _, u = g.unit(ids[0])
    tribe = u[0x2F]
    head = struct.unpack("<I", g.read(g.t(TRIBES) + tribe * TSTRIDE + 0x881, 4))[0]
    p = head
    while p:
        r = g.read(p, 0xB3)
        i = struct.unpack_from("<H", r, 0x24)[0]
        sel = i in ids
        if bool(r[0x7A] & 0x80) != sel:
            g.write(p + 0x7A, bytes([(r[0x7A] | 0x80) if sel else (r[0x7A] & 0x7F)]))
        p = struct.unpack_from("<I", r, 0x8)[0]
    if cell is not None:
        pos = cell
    else:
        _, tgt = g.unit(target)
        pos = struct.unpack_from("<I", tgt, 0x3D)[0] if tgt else 0
    st = g.t(STAGING) + 15 * tribe
    g.write(st + 4, struct.pack("<II", kind | (target << 16), pos))
    g.write(st + 0xC, bytes([0x57]))
    print(f"tribe {tribe}: selected {ids}, staged 0x57 kind {kind} target {target} pos {pos:#x}")


if __name__ == "__main__":
    main()
