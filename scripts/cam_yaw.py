"""Read or WRITE the local player's camera yaw (tribe record +0x32, 2048 steps a turn) and print the focus.
Usage: cam_yaw.py            (read)
       cam_yaw.py YAW        (write, 0..2047)"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TRIBES, TSTRIDE, PLAYER = 0x89D1C8, 0xC65, 0x89C6F0


def main():
    pid, translate = find_game()
    with open(f"/proc/{pid}/mem", "r+b", buffering=0) as mem:
        mem.seek(translate(PLAYER))
        t = TRIBES + mem.read(1)[0] * TSTRIDE
        mem.seek(translate(t + 0x24))
        fx, fz = struct.unpack("<HH", mem.read(4))
        mem.seek(translate(t + 0x32))
        yaw = struct.unpack("<H", mem.read(2))[0]
        print(f"focus cell ({fx / 512:.1f}, {fz / 512:.1f}) yaw {yaw}")
        if len(sys.argv) > 1:
            mem.seek(translate(t + 0x32))
            mem.write(struct.pack("<H", int(sys.argv[1]) % 2048))
            print("yaw now", int(sys.argv[1]) % 2048)


if __name__ == "__main__":
    main()
