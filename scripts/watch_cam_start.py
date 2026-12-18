"""Live, read-only: the local player's camera focus (tribe +0x24), yaw (+0x32) and zoom step (0x89CE3F target,
0x89CE40 current) every turn, printed on change, until the turn counter stops for --stall seconds (a modal
dialog) or --turns is reached. Usage: watch_cam_start.py [--turns N] [--stall S] [--out FILE]"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TRIBES, TSTRIDE, PLAYER, TURN, ZOOM = 0x89D1C8, 0xC65, 0x89C6F0, 0x89D188, 0x89CE3F


def main():
    args = sys.argv[1:]
    opt = {a: args[i + 1] for i, a in enumerate(args) if a.startswith("--") and i + 1 < len(args)}
    max_turns, stall = int(opt.get("--turns", 10**9)), float(opt.get("--stall", 3))
    out = open(opt["--out"], "a", buffering=1) if "--out" in opt else sys.stdout
    pid, tr = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def rd(a, n):
            mem.seek(tr(a))
            return mem.read(n)
        last, last_turn, since, prev = None, None, time.time(), None
        while True:
            turn = struct.unpack("<I", rd(TURN, 4))[0]
            if turn != last_turn:
                last_turn, since = turn, time.time()
            elif time.time() - since > stall and turn > 0:
                print(f"# turn counter stopped at {turn}", file=out)
                return
            if turn > max_turns:
                return
            t = TRIBES + rd(PLAYER, 1)[0] * TSTRIDE
            fx, fz = struct.unpack("<HH", rd(t + 0x24, 4))
            yaw = struct.unpack("<H", rd(t + 0x32, 2))[0]
            zt, zc = rd(ZOOM, 2)
            key = (fx, fz, yaw, zt, zc)
            if key != prev:
                print(f"turn {turn} focus ({fx / 512:.2f}, {fz / 512:.2f}) yaw {yaw} zoom {zt}/{zc}", file=out)
                prev = key
            time.sleep(0.01)


main()
