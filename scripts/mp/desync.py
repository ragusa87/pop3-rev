"""Flip bits of the live random seed (0x89D178), so this player's game drifts from the others. Run as root in mpN."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

pid, translate = find_game()
with open(f"/proc/{pid}/mem", "r+b", buffering=0) as mem:
    mem.seek(translate(0x89D178))
    seed = struct.unpack("<I", mem.read(4))[0]
    mem.seek(translate(0x89D178))
    mem.write(struct.pack("<I", seed ^ 0x5A5A5A5A))
print(f"seed {seed:#x} -> {seed ^ 0x5A5A5A5A:#x}")
