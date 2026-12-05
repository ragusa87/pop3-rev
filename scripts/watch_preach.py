"""Live, read-only per-turn log of preacher sermons: every blue preacher, every red warrior/brave and every person in
state 23 (id, type, tribe, state.sub, +0x70 conversion timer, +0x89 striker, +0x5F speed, half-cell pos, life), the
tutorial's script vars red $1/$59/$22, and GONE/NEW lines for persons (a conversion = GONE + NEW same type, same spot,
same turn). Used for docs/cheat.md "Preacher converting 3 warriors, tutorial".

Usage (inside the docker rig): scripts/docker/capture.sh -u scripts/watch_preach.py > mesurements/x.log
"""
import sys, struct, time
sys.path.insert(0, "/work/.claude/skills/original-game-spec/scripts")
from livemem import find_game
TURN, THINGS, N = 0x89D188, 0x890390, 0x1000
VAR = lambda n, t=1: 0x9607B2 + 4*(n + 3138*t)
pid, _ = find_game()
m = open(f"/proc/{pid}/mem", "rb", buffering=0)
def rd(a, f):
    m.seek(a); return struct.unpack(f, m.read(struct.calcsize(f)))
last = None; prev = {}
while True:
    t = rd(TURN, "<I")[0]
    if t == last:
        time.sleep(0.01); continue
    last = t
    ptrs = rd(THINGS, f"<{N}I")
    cur = {}
    for i, p in enumerate(ptrs):
        if not p: continue
        try:
            m.seek(p); b = m.read(0xB3)
        except OSError: continue
        cls, typ, st, sub = b[0x2A], b[0x2B], b[0x2C], b[0x2D]
        if cls != 1: continue
        tribe = struct.unpack_from("<b", b, 0x2F)[0]
        x, z = struct.unpack_from("<HH", b, 0x3D)
        t70 = struct.unpack_from("<h", b, 0x70)[0]
        r89 = struct.unpack_from("<H", b, 0x89)[0]
        spd = struct.unpack_from("<h", b, 0x5F)[0]
        life = struct.unpack_from("<h", b, 0x6E)[0]
        cur[i] = (typ, tribe, st, sub, t70, r89, spd, x >> 8, z >> 8, life)
    pre = [k for k, v in cur.items() if v[0] == 4 and v[1] == 0]
    interesting = {k: v for k, v in cur.items() if (v[0] == 4 and v[1] == 0) or v[2] == 23 or (v[1] == 1 and v[0] in (3, 2) ) }
    for k in set(prev) - set(cur):
        if prev[k][0] in (2, 3, 4): print(f"t{t} GONE id{k} {prev[k]}", flush=True)
    for k in set(cur) - set(prev):
        if prev and cur[k][0] in (2, 3, 4): print(f"t{t} NEW id{k} {cur[k]}", flush=True)
    s1, s59, s22 = rd(VAR(1), "<i")[0], rd(VAR(59), "<i")[0], rd(VAR(22), "<i")[0]
    line = " | ".join(f"id{k} ty{v[0]} tr{v[1]} st{v[2]}.{v[3]} t70={v[4]} r89={v[5]} spd={v[6]} c=({v[7]},{v[8]}) hp{v[9]}" for k, v in sorted(interesting.items()))
    print(f"t{t} $1={s1} $59={s59} $22={s22} || {line}", flush=True)
    prev = cur
