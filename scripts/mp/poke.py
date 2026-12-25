"""Write bytes in this player's running game: poke.py ADDRESS HEXBYTES. Run as root in mpN."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

pid, translate = find_game()
with open(f"/proc/{pid}/mem", "r+b", buffering=0) as mem:
    mem.seek(translate(int(sys.argv[1], 16)))
    mem.write(bytes.fromhex(sys.argv[2]))
