"""One line of multiplayer state from this player's running game. Run as root in mpN."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TRIBES, TRIBE_SIZE = 0x89D1C8, 0xC65


def main():
    pid, translate = find_game()
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        def read(address, fmt):
            mem.seek(translate(address))
            return struct.unpack("<" + fmt, mem.read(struct.calcsize("<" + fmt)))

        flags = read(0x89C661, "I")[0]
        print(f"net {read(0x89D184, 'I')[0]} turn {read(0x89D188, 'I')[0]} flags {flags:08x}"
              f" mp {flags >> 3 & 1} pause {flags >> 1 & 1} won {flags >> 25 & 1} lost {flags >> 26 & 1}"
              f" host {read(0x89569D, 'B')[0]} me {read(0x89C6F0, 'b')[0]} players {read(0x96EABF, 'B')[0]}"
              f" allies {read(0x9608B6, '4B')} seed {read(0x89D178, 'I')[0]:08x}")
        print("  lobby: level", read(0x89C6DD, "h")[0], "options %02x lives %d" % (*read(0x89BC61, "B"), *read(0x89BC60, "B")),
              "sides", read(0x8956B7, "4B"), "ready", read(0x8956BB, "4B"), "state", read(0x894CF9, "B")[0])
        print("  tribes:", " | ".join(
            "in %d people %d out %d lives %d" % (*read(t + 0xC20, "B"), *read(t + 0x91D, "I"), *read(t + 0x949, "I"),
                                                 *read(t + 0xC5B, "B"))
            for t in range(TRIBES, TRIBES + 4 * TRIBE_SIZE, TRIBE_SIZE)))


main()
