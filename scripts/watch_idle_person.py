"""Live, read-only log of why a person at rest gets no errand: the fields the idle helper (0x4D9BD0) and the native
AI's worker picks test, and its tribe's buildings, on change (the idle counter only when it stops growing by 1).

Usage (docker rig, before or after the level loads):
  scripts/docker/capture.sh scripts/watch_idle_person.py --ids 1810 --tribe 1 [--turns N] [--secs N]
"""
import argparse
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))
from livemem import find_game  # noqa: E402

TURN, THINGS, TRIBES, TRIBE_SIZE = 0x89D188, 0x890390, 0x89D1C8, 0xC65


def rd(mem, addr, fmt):
    mem.seek(addr)
    return struct.unpack(fmt, mem.read(struct.calcsize(fmt)))


def person(raw):
    u16 = lambda o: struct.unpack_from("<H", raw, o)[0]
    u32 = lambda o: struct.unpack_from("<I", raw, o)[0]
    return {"st": raw[0x2C], "life": u16(0x6E), "cell": (u16(0x3D) >> 9, u16(0x3F) >> 9), "f0C": hex(u32(0xC)),
            "f10": hex(u32(0x10)), "f14": hex(u32(0x14)), "f76": hex(u16(0x76)), "in9F": u16(0x9F), "claimAF": raw[0xAF],
            "slots8B": raw[0x8B:0x9D].hex()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ids", required=True)
    p.add_argument("--tribe", type=int, default=1)
    p.add_argument("--turns", type=int, default=10**9)
    p.add_argument("--secs", type=float, default=60)
    a = p.parse_args()
    ids, end = [int(i) for i in a.ids.split(",")], time.time() + a.secs
    pid = None
    while not pid and time.time() < end:
        pid, tr = find_game()
        time.sleep(0 if pid else 0.2)
    if not pid:
        sys.exit("no game")
    prev, idle, blds, last, first = {}, {}, None, None, None
    with open(f"/proc/{pid}/mem", "rb", buffering=0) as mem:
        tribe = tr(TRIBES + a.tribe * TRIBE_SIZE)
        while time.time() < end:
            turn = rd(mem, tr(TURN), "<I")[0]
            if turn == last:
                time.sleep(0.004)
                continue
            last, first = turn, turn if first is None else first
            if turn == first or turn % 256 == 0:
                print(f"t{turn} tribe {a.tribe} tasks {rd(mem, tribe + 0x59A, '<I')[0]:#x} flags {rd(mem, tribe + 0x596, '<I')[0]:#x}"
                      f" global {rd(mem, tr(0x89D17C), '<I')[0]:#x}", flush=True)
            for i in ids:
                ptr = rd(mem, tr(THINGS) + 4 * i, "<I")[0]
                if not ptr:
                    continue
                raw = rd(mem, ptr, "179s")[0]
                now, n = person(raw), struct.unpack_from("<H", raw, 0x87)[0]
                if now != prev.get(i):
                    old = prev.get(i, {})
                    print(f"t{turn} #{i} " + " ".join(f"{k}={v}" for k, v in now.items() if old.get(k) != v) + f" idle={n}", flush=True)
                    prev[i] = now
                if i in idle and n < idle[i]:
                    print(f"t{turn} #{i} idle {idle[i]} -> {n}", flush=True)
                idle[i] = n
            now, ptr = [], rd(mem, tribe + 0x885, "<I")[0]
            while ptr and len(now) < 50:
                raw = rd(mem, ptr, "179s")[0]
                now.append((struct.unpack_from("<H", raw, 0x24)[0], raw[0x2B], raw[0x2C], raw[0xA6],
                            (struct.unpack_from("<H", raw, 0x3D)[0] >> 9, struct.unpack_from("<H", raw, 0x3F)[0] >> 9)))
                ptr = struct.unpack_from("<I", raw, 8)[0]
            if now != blds:
                print(f"t{turn} buildings (id, type, state, occupants, cell) {now}", flush=True)
                blds = now
            if turn - first >= a.turns:
                break


if __name__ == "__main__":
    main()
