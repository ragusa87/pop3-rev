"""Read-only: what is under the game cursor - cell (0x87CABE, half-cell units) and thing id (0x87CAC2) with its
class/type/tribe. Usage: pick.py"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

PICK_CELL, PICK_THING, THINGS = 0x87CABE, 0x87CAC2, 0x890390


def main():
    pid, translate = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        mem.seek(translate(PICK_CELL))
        c = struct.unpack("<H", mem.read(2))[0]
        mem.seek(translate(PICK_THING))
        tid = struct.unpack("<H", mem.read(2))[0]
        info = ""
        if tid:
            mem.seek(translate(THINGS + tid * 4))
            p = struct.unpack("<I", mem.read(4))[0]
            mem.seek(p + 0x2A)
            cls, typ, st, _, _, tribe = struct.unpack("<6B", mem.read(6))
            info = f" class {cls} type {typ} state {st} tribe {tribe}"
        print(f"cell ({(c & 0xFF) / 2:.1f},{(c >> 8) / 2:.1f}) thing {tid}{info}")


if __name__ == "__main__":
    main()
