"""Read-only, per turn: every simple blast (class 7, state 1) and every person within 6 cells of one (kept for 40
turns after), one bulk pool read per turn. Usage (docker rig, as root): python3 watch_blast_flight.py OUT.csv [SECONDS]"""
import sys, struct, time, math
sys.path.insert(0, "/work/.claude/skills/original-game-spec/scripts")
from livemem import find_game
pid, _ = find_game()
mem = open(f"/proc/{pid}/mem", "rb", buffering=0)
BASE, SZ, N = 0x8E0428, 0xB3, 2000
out = open(sys.argv[1], "w", buffering=1)
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 600
out.write("turn,kind,idx,id,tribe,type,state,sub,flagsC,x,z,h,vx,vy,vz,acc43,life,maxlife,radius,push_k,vert_k\n")
last = None; end = time.time() + dur; track = {}
while time.time() < end:
    mem.seek(0x89D188); t = struct.unpack("<I", mem.read(4))[0]
    if t == last: time.sleep(0.005); continue
    last = t
    mem.seek(BASE); pool = mem.read(SZ * N)
    blasts = []
    for i in range(N):
        u = pool[i*SZ:(i+1)*SZ]
        if u[0x2A] == 7 and u[0x2C] == 1:
            x, z, h = struct.unpack_from("<hhh", u, 0x3D)
            r = struct.unpack_from("<i", u, 0x6C)[0]; pk = struct.unpack_from("<h", u, 0x74)[0]; vk = struct.unpack_from("<h", u, 0x78)[0]
            blasts.append((x, z))
            out.write(f"{t},blast,{i},{struct.unpack_from('<H',u,0x24)[0]},{u[0x2F]},{u[0x2B]},{u[0x2C]},{u[0x2D]},,{x},{z},{h},,,,,,,{r},{pk},{vk}\n")
    for i in range(N):
        u = pool[i*SZ:(i+1)*SZ]
        if u[0x2A] != 1: continue
        x, z, h = struct.unpack_from("<hhh", u, 0x3D)
        near = any(math.hypot(((x-bx+32768)%65536)-32768, ((z-bz+32768)%65536)-32768) < 3072 for bx, bz in blasts)
        if near: track[i] = t + 40
        if track.get(i, -1) < t: continue
        vx, vy, vz = struct.unpack_from("<hhh", u, 0x49)
        acc = struct.unpack_from("<hhh", u, 0x43)
        ml, life = struct.unpack_from("<HH", u, 0x6C)
        out.write(f"{t},person,{i},{struct.unpack_from('<H',u,0x24)[0]},{u[0x2F]},{u[0x2B]},{u[0x2C]},{u[0x2D]},0x{struct.unpack_from('<I',u,0xC)[0]:x},{x},{z},{h},{vx},{vy},{vz},{acc[0]}/{acc[1]}/{acc[2]},{life},{ml},,,\n")
