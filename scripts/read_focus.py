"""READ-ONLY: print the local player's camera focus (tribe record +0x24) in cells, e.g. to aim open-populous's
FOCUS=x,z at the same point. Run in the container: scripts/docker/capture.sh scripts/read_focus.py"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TRIBES, TSTRIDE, PLAYER = 0x89D1C8, 0xC65, 0x89C6F0

pid, translate = find_game()
with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
    mem.seek(translate(PLAYER))
    tribe = TRIBES + mem.read(1)[0] * TSTRIDE
    mem.seek(translate(tribe + 0x24))
    x, z = struct.unpack("<HH", mem.read(4))
print(f"focus cells {x / 512:.2f} {z / 512:.2f}")
