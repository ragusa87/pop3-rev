"""Read-only: the player tribe's per-spell charge bytes (struct_56B +0x14 + spell, low nibble charges, high nibble
one-shots), printed for every non-zero spell. Usage: spell_charges.py [TRIBE]"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

S56, TURN = 0x96070A, 0x89D188


def main():
    tribe = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    pid, translate = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        mem.seek(translate(TURN))
        turn = struct.unpack("<I", mem.read(4))[0]
        mem.seek(translate(S56 + tribe * 0x38))
        b = mem.read(0x38)
    print("turn", turn, "learned", hex(struct.unpack_from("<I", b, 0)[0]),
          {s: hex(b[0x14 + s]) for s in range(0, 0x24) if b[0x14 + s]})


if __name__ == "__main__":
    main()
