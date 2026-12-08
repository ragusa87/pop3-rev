"""WRITES game code (restorable): log every simple-blast vertical push (0x50BA05) into spare .data at 0xD0B9C0.
Usage (docker rig, as root, with the logging stub assembled to /tmp/cave.bin; the stub source is not kept in the repo): install | dump | clear | restore.
Always run restore afterwards (original bytes 66 01 46 4B 80 7E 2A 01)."""
import sys, struct
sys.path.insert(0, "/work/.claude/skills/original-game-spec/scripts")
from livemem import find_game
pid, _ = find_game()
mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, d): mem.seek(a); mem.write(d)
SITE, CAVE, BUF = 0x50ba05, 0x585b00, 0xd0b9c0
ORIG = bytes.fromhex("6601464b807e2a01")
if sys.argv[1] == "install":
    assert rd(SITE, 8) == ORIG, rd(SITE, 8).hex()
    assert rd(CAVE, 0x80) == b"\0" * 0x80, "cave not empty"
    assert rd(BUF, 0x640) == b"\0" * 0x640, "buffer not empty"
    wr(CAVE, open("/tmp/cave.bin", "rb").read())
    rel = CAVE - (SITE + 5)
    wr(SITE, b"\xe8" + struct.pack("<i", rel) + b"\x90\x90\x90")
    print("installed", rd(SITE, 8).hex())
elif sys.argv[1] == "restore":
    wr(SITE, ORIG); print("restored", rd(SITE, 8).hex())
elif sys.argv[1] == "dump":
    n = struct.unpack("<I", rd(BUF, 4))[0]; print("records", n)
    for i in range(min(n, 99)):
        t, pid_, bid, tick, _, vert, d, vy = struct.unpack("<IHHBBhhh", rd(BUF + 0x10 + 16 * i, 16))
        print(f"turn {t} person {pid_} blast {bid} tick-counter {tick} vert+{vert} d {d} vel_y now {vy}")
elif sys.argv[1] == "clear":
    wr(BUF, b"\0" * 0x640); print("cleared")
