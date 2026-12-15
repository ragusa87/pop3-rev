#!/usr/bin/env python3
"""Describe the front-end files of data/fenew and the exe's front-end tables, without dumping art.

  fenew_files.py files  [FENEW_DIR]      per file: kind, size, sprite count, size ranges, pixel value ranges
  fenew_files.py tables [FENEW_DIR]      palette / fade / ghost table properties
  fenew_files.py widgets [EXE] [PAGE..]  front-end page widget records (type, anchor, x/y fraction, style, text)
"""
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FENEW = Path.home() / ".wine/drive_c/Program Files (x86)/Bullfrog/Populous - A l'aube de la création/data/fenew"
DEFAULT_EXE = ROOT / "game" / "D3DPOPTB.EXE"


def psfb(data):
    if data[:4] != b"PSFB":
        return None
    n = struct.unpack_from("<I", data, 4)[0]
    out = []
    for i in range(n):
        w, h, off = struct.unpack_from("<HHI", data, 8 + 8 * i)
        out.append((w, h, off))
    return out


def decode(data, w, h, p):
    px = [None] * (w * h)
    for y in range(h):
        x = 0
        while True:
            r = struct.unpack_from("b", data, p)[0]
            p += 1
            if r == 0:
                break
            if r < 0:
                x += -r
            else:
                for k in range(r):
                    if x + k < w:
                        px[y * w + x + k] = data[p + k]
                x += r
                p += r
    return px


def bank_summary(data):
    entries = psfb(data)
    if entries is None:
        return None
    sizes = {}
    lo, hi = 255, 0
    values = set()
    for w, h, off in entries:
        sizes.setdefault((w, h), 0)
        sizes[(w, h)] += 1
        if w and h:
            for v in decode(data, w, h, off):
                if v is not None:
                    lo, hi = min(lo, v), max(hi, v)
                    values.add(v)
    return entries, sizes, (lo, hi), len(values)


def cmd_files(fenew):
    for f in sorted(fenew.iterdir(), key=lambda p: p.name.lower()):
        data = f.read_bytes()
        s = bank_summary(data)
        if s is None:
            print(f"{f.name:16} {len(data):7}  raw ({data[:4]!r})")
            continue
        entries, sizes, (lo, hi), nv = s
        ws = [w for w, h, _ in entries]
        hs = [h for w, h, _ in entries]
        kinds = ", ".join(f"{w}x{h}*{c}" for (w, h), c in list(sizes.items())[:4])
        more = "" if len(sizes) <= 4 else f" (+{len(sizes) - 4} sizes)"
        print(f"{f.name:16} {len(data):7}  PSFB n={len(entries):3} w {min(ws)}-{max(ws)} h {min(hs)}-{max(hs)}"
              f"  idx {lo}-{hi} ({nv} distinct)  {kinds}{more}")


def find(fenew, name):
    for f in fenew.iterdir():
        if f.name.lower() == name.lower():
            return f.read_bytes()
    return None


def cmd_tables(fenew):
    for s in "01":
        pal = find(fenew, f"fepal{s}.dat")
        rgb = [pal[i * 4:i * 4 + 3] for i in range(256)]
        pads = set(pal[i * 4 + 3] for i in range(256))
        mx = max(max(c) for c in rgb)
        print(f"fepal{s}: 256x4, max component {mx}, pad bytes {sorted(pads)}")
        lum = [sum(c) for c in rgb]
        fade = find(fenew, f"fefade{s}.dat")
        rows = [fade[r * 256:(r + 1) * 256] for r in range(64)]
        ident = [r for r in range(64) if all(rows[r][i] == i for i in range(256))]
        print(f"fefade{s}: 64 rows x 256, identity rows {ident}")
        for r in (0, 16, 31, 32, 33, 48, 63):
            ratios = [lum[rows[r][i]] / lum[i] for i in range(256) if lum[i] > 60]
            ratios.sort()
            print(f"   row {r:2}: median brightness ratio {ratios[len(ratios) // 2]:.2f}")
        ghost = find(fenew, f"feghost{s}.dat")
        g = lambda a, b: ghost[a * 256 + b]
        diag = sum(g(i, i) == i for i in range(256))
        sym = sum(g(a, b) == g(b, a) for a in range(256) for b in range(256))
        errs = {}
        for mix in (0.25, 0.33, 0.5, 0.66, 0.75):
            e = 0
            n = 0
            for a in range(0, 256, 7):
                for b in range(0, 256, 5):
                    t = [rgb[a][k] + (rgb[b][k] - rgb[a][k]) * mix for k in range(3)]
                    o = rgb[g(a, b)]
                    e += sum(abs(o[k] - t[k]) for k in range(3))
                    n += 1
            errs[mix] = e / n
        best = min(errs, key=errs.get)
        print(f"feghost{s}: 256x256, ghost[i][i]==i for {diag}/256, symmetric pairs {sym}/65536,"
              f" mean err by mix (a towards b) {', '.join(f'{m}:{v:.1f}' for m, v in errs.items())} -> best {best}")
        bg = find(fenew, f"febackg{s}.dat")
        print(f"febackg{s}: {len(bg)} bytes = 640x480 ({640 * 480}), distinct indices {len(set(bg))},"
              f" range {min(bg)}-{max(bg)}")


TYPES = {2: ("label", 0x5D7388, 44), 3: ("computed", 0x5D7960, 32), 4: ("goto", 0x5D7A60, 44),
         5: ("action", 0x5D7C70, 44), 6: ("listbox", 0x5D8350, 92), 7: ("table", 0x5D88B0, 92),
         8: ("selector", 0x5D8A80, 56), 9: ("textbox", 0x5D8B60, 68), 10: ("cycle", 0x5D8E48, 60),
         11: ("toggle", 0x5D9190, 56), 12: ("spinner", 0x5D9510, 112), 13: ("slider", 0x5D9580, 56),
         1: ("hook", 0x5D72F8, 16)}


class Exe:
    def __init__(self, path):
        self.d = Path(path).read_bytes()
        pe = struct.unpack_from("<I", self.d, 0x3C)[0]
        nsec = struct.unpack_from("<H", self.d, pe + 6)[0]
        opt = struct.unpack_from("<H", self.d, pe + 20)[0]
        self.base = struct.unpack_from("<I", self.d, pe + 24 + 28)[0]
        self.secs = []
        for i in range(nsec):
            o = pe + 24 + opt + 40 * i
            vs, va, rs, ro = struct.unpack_from("<IIII", self.d, o + 8)
            self.secs.append((self.base + va, max(vs, rs), ro, rs))

    def off(self, va):
        for s, n, ro, rs in self.secs:
            if s <= va < s + n:
                return ro + (va - s) if va - s < rs else None
        return None

    def u32(self, va):
        o = self.off(va)
        return 0 if o is None else struct.unpack_from("<I", self.d, o)[0]

    def i32(self, va):
        o = self.off(va)
        return 0 if o is None else struct.unpack_from("<i", self.d, o)[0]

    def i16(self, va):
        o = self.off(va)
        return 0 if o is None else struct.unpack_from("<h", self.d, o)[0]


def anchor_name(a, j):
    return f"anchor {('L', 'C', 'R')[a] if 0 <= a <= 2 else a}/justify {('L', 'C', 'R')[j] if 0 <= j <= 2 else j}"


def cmd_widgets(exe_path, pages):
    exe = Exe(exe_path)
    for page in pages:
        lst = exe.u32(0x5D9C98 + 32 * page + 8)
        print(f"page {page}: widget list {lst:#x}")
        for i in range(80):
            t = exe.u32(lst + 8 * i)
            p = exe.u32(lst + 8 * i + 4)
            if t == 0x80000000:
                break
            name, base, size = TYPES.get(t, (f"type{t}", 0, 0))
            idx = (p - base) // size if size else -1
            head = f"  {i:2} {name:8} #{idx:2} @{p:#x} flags {exe.u32(p):#x}"
            if t == 1:
                print(f"{head} enter {exe.u32(p + 4):#x} frame {exe.u32(p + 8):#x}")
                continue
            if t in (2, 3, 6, 7):
                xo, ao, so = 4, 0xC, 0x14
            elif t == 13:
                xo, ao, so = 0x1C, 0x24, None
            else:
                xo, ao, so = 0x10, 0x18, 0x20
            x, y = exe.i32(p + xo), exe.i32(p + xo + 4)
            ax, ay, jx, jy = (exe.i16(p + ao + k) for k in (0, 2, 4, 6))
            line = (f"{head} x {x / 65536:+.4f} ({x:#x}) y {y / 65536:.4f} ({y:#x}) "
                    f"h:{anchor_name(ax, jx)} v:{anchor_name(ay, jy)}")
            if so is not None:
                line += f" style {exe.u32(p + so)}"
            if t == 2:
                line += f" colour {exe.u32(p + 0x18)} text {exe.u32(p + 0x1C):#x} wrap {exe.u32(p + 0x20)}x{exe.u32(p + 0x24)}"
            elif t == 3:
                line += f" callback {exe.u32(p + 0x1C):#x}"
            elif t in (6, 7):
                line += (f" row-align {exe.u32(p + 0x18)} box {exe.u32(p + 0x30)}x{exe.u32(p + 0x34)} tiles"
                         f" rows {exe.u32(p + 0x38)}")
            elif t != 13:
                line += f" text {exe.u32(p + 0x24):#x}"
            print(line)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "files"
    if cmd == "widgets":
        exe = argv[2] if len(argv) > 2 and not argv[2].isdigit() else DEFAULT_EXE
        pages = [int(a) for a in argv[2:] if a.isdigit()] or [0, 13]
        cmd_widgets(exe, pages)
        return
    fenew = Path(argv[2]) if len(argv) > 2 else DEFAULT_FENEW
    {"files": cmd_files, "tables": cmd_tables}[cmd](fenew)


if __name__ == "__main__":
    main(sys.argv)
