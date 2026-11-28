"""Read or WRITE one field of a live thing (unit/building/...) by thing id, through the thing pointer table 0x890390.
Usage: poke_thing.py ID OFFSET SIZE [VALUE]   (OFFSET hex like 0x2b, SIZE 1/2/4; no VALUE = read)"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

THINGS = 0x890390
FMT = {1: "<B", 2: "<H", 4: "<I"}


def main():
    tid, off, size = int(sys.argv[1]), int(sys.argv[2], 16), int(sys.argv[3])
    pid, translate = find_game()
    with open(f"/proc/{pid}/mem", "r+b", buffering=0) as mem:
        mem.seek(translate(THINGS + tid * 4))
        addr = struct.unpack("<I", mem.read(4))[0]
        mem.seek(translate(addr + off))
        print(f"thing {tid} @ {addr:#x} +{off:#x} = {struct.unpack(FMT[size], mem.read(size))[0]:#x}")
        if len(sys.argv) > 4:
            mem.seek(translate(addr + off))
            mem.write(struct.pack(FMT[size], int(sys.argv[4], 0)))
            print("now", sys.argv[4])


if __name__ == "__main__":
    main()
