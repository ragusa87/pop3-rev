"""WRITES memory: give people one order group, as inject_order.py does for a spy, for any kind whose record holds a
target word at +6 (kinds whose flag word 0x5A7DC0 + 22 x kind, dword +0xA, has bit 0x40 or 0x2/0x200, e.g. kind 8
"go into a building": the building's id).

  give_order.py KIND TARGET ID [ID...]

Each person: primary group +0x9B = the new group, state 10, sub-state 0, fresh-order bit +0xC 0x40000000.
Run inside the docker rig: scripts/docker/capture.sh scripts/give_order.py ...
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

THINGS, GROUPS, GSTRIDE, LIVE_GROUPS, STRIDE = 0x890390, 0x938830, 10, 0x96AA7A, 0xB3


def main():
    kind, target, ids = int(sys.argv[1], 0), int(sys.argv[2], 0), [int(a) for a in sys.argv[3:]]
    pid, t = find_game()
    mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)

    def rd(a, n):
        mem.seek(a)
        return mem.read(n)

    def wr(a, d):
        mem.seek(a)
        mem.write(d)

    g = rd(t(GROUPS), GSTRIDE * 2048)
    gid = next(i for i in range(1, 2048) if g[i * GSTRIDE:(i + 1) * GSTRIDE] == bytes(GSTRIDE))
    wr(t(GROUPS) + gid * GSTRIDE, bytes([kind, 0]) + struct.pack("<HHHH", len(ids), 0, target, 0))
    live = struct.unpack("<H", rd(t(LIVE_GROUPS), 2))[0]
    wr(t(LIVE_GROUPS), struct.pack("<H", live + 1))
    for i in ids:
        p = struct.unpack("<I", rd(t(THINGS) + 4 * i, 4))[0]
        u = rd(p, STRIDE)
        assert u[0x2A] == 1, f"#{i} is not a person"
        wr(p + 0x9B, struct.pack("<H", gid))
        wr(p + 0x2D, bytes([0]))
        wr(p + 0x2C, bytes([0x0A]))
        wr(p + 0xC, struct.pack("<I", struct.unpack_from("<I", u, 0xC)[0] | 0x40000000))
    print(f"group {gid}: kind {kind} target {target} -> {ids}")


if __name__ == "__main__":
    main()
