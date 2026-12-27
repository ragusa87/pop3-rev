"""Read-only: how the running game shades the faces of its 3D models, against the traced rule (docs/lighting.md).

Reads the queued model faces (type-6 polygons: shade, depth bucket, owner thing) and the Direct3D triangle queue
(vertex colours, state flags), and prints per depth band the shade each face had before the depth darkening, which
should stay within ShadeStart .. ShadeStart + ShadeRange at any depth.
Usage (as root in the rig): python3 scripts/face_shade.py [SNAPSHOTS]"""
import collections
import os
import re
import signal
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "original-game-spec", "scripts"))

BUCKETS, BUCKET_COUNT, POOL_NEXT = 0x75D50C, 0xE01, 0x75D508
SUN, GAMMA, SHADES = 0x937AA8, 0x89D16F, 0x89BC8E
QUEUE_VERTICES, TRIANGLE, QUAD = 0xA68F68, 0x58F510, 0x58F518
DARK_FROM = -3328
RECORD = re.compile(b"|".join(re.escape(struct.pack("<I", kind)) for kind in (TRIANGLE, QUAD)))
QUEUE_ALIGN = 0
SCENE_MIN_BYTES = 0x8000


def bucket_depth(bucket):
    """Mean camera depth of a face's three points, from its bucket (0 = the focus point, 256 a cell)."""
    return bucket * 16 * 256 / 85 / 3 - 0x15000 / 3


def darkening(depth):
    return max(0, int((depth - DARK_FROM) / 256))


def vertex_colours(shade):
    """(grey diffuse, orange specular strength 0..256) of a shade."""
    return (shade * 8, 0) if shade < 32 else (255, min(5 * shade - 160, 256))


def queued_faces(heads, read_poly):
    for bucket, address in enumerate(heads):
        seen = 0
        while address and seen < 4000:
            poly = read_poly(address)
            if poly is None:
                break
            if poly[0] == 6:
                yield bucket, struct.unpack_from("<I", poly, 0x16)[0], struct.unpack_from("<H", poly, 0x42)[0]
            address = struct.unpack_from("<I", poly, 2)[0]
            seen += 1


def queued_triangles(data):
    """(flags, [(diffuse, specular), ...]) of each triangle or quad record of the Direct3D queue."""
    for match in RECORD.finditer(data):
        at, count = match.start(), {TRIANGLE: 3, QUAD: 4}[struct.unpack("<I", match.group())[0]]
        if at % 4 == QUEUE_ALIGN and at + 0x20 * (count + 1) <= len(data):
            yield (struct.unpack_from("<I", data, at + 0xC)[0],
                   [struct.unpack_from("<II", data, at + 0x20 * (i + 1) + 0x10) for i in range(count)])


def main():
    from livemem import find_game
    snapshots = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    pid, translate = find_game()
    mem = open(f"/proc/{pid}/mem", "rb", buffering=0)

    def read(address, size):
        mem.seek(translate(address))
        return mem.read(size)

    def u32(address):
        return struct.unpack("<I", read(address, 4))[0]

    sun = struct.unpack("<3h3B", read(SUN, 9))
    shades = read(SHADES, 1024)
    print("sunX sunZ sunBase ShadeStart ShadeRange Inclination", sun)
    print("shade table min/max", min(shades), max(shades), "gamma", struct.unpack("<h", read(GAMMA, 2))[0])

    faces, flags, tinted = {}, collections.Counter(), collections.Counter()
    kept, deadline = 0, time.time() + 40
    while kept < snapshots and time.time() < deadline:
        os.kill(pid, signal.SIGSTOP)
        try:
            heads = struct.unpack(f"<{BUCKET_COUNT}I", read(BUCKETS, 4 * BUCKET_COUNT))
            end = u32(POOL_NEXT)
            live = [h for h in heads if h]
            low = min(live, default=0)
            pool = read(low, min(end - low, 0x400000)) if live and end > low else b""
            queue = u32(QUEUE_VERTICES) - 0x20002E
            scene = len(pool) >= SCENE_MIN_BYTES
            triangles = read(queue + 0x2A, 0x1FF82A - 0x2A) if scene else b""
        finally:
            os.kill(pid, signal.SIGCONT)
        time.sleep(0.011)
        if not scene:
            continue
        kept += 1

        def poly(address):
            at = address - low
            return pool[at:at + 0x46] if 0 <= at <= len(pool) - 0x46 else None

        for bucket, shade, thing in queued_faces(heads, poly):
            faces[bucket, shade, thing] = faces.get((bucket, shade, thing), 0) + 1
        for state, colours in queued_triangles(triangles):
            flags[state] += 1
            if any(spec & 0xFFFFFF for _, spec in colours):
                tinted[state] += 1

    print("snapshots of the 3D scene:", kept)
    print("triangle queue, state flags -> count (bit 0x8 = specular on):", {hex(k): v for k, v in sorted(flags.items())})
    print("  of which carry a specular colour:", {hex(k): v for k, v in sorted(tinted.items())})
    bands = collections.defaultdict(list)
    for (bucket, shade, thing), _ in faces.items():
        if shade < 0x1000000:
            depth = bucket_depth(bucket)
            bands[int(depth // 512)].append((shade, shade + darkening(depth), thing))
    print("depth in cells | faces | things | shade min..max | before darkening min..max | predicted darkening")
    for band, rows in sorted(bands.items()):
        s, before = [r[0] for r in rows], [r[1] for r in rows]
        print(f"{band * 2:4d}..{band * 2 + 2:<4d} {len(rows):6d} {len({r[2] for r in rows}):4d}   {min(s):3d}..{max(s):<3d}"
              f"   {min(before):3d}..{max(before):<3d}   {darkening(band * 512)}..{darkening(band * 512 + 511)}")


if __name__ == "__main__":
    main()
