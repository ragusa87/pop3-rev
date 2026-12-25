"""Decode a BullfrogNET capture (tcpdump -i any pcap, LINUX_SLL2 or Ethernet) one line per packet.

Usage: decode.py captures/mp.pcap [--summary] [--hex N]
Formats: docs/network/udp-transport.md, docs/network/udp-game-messages.md.
"""
import argparse
import collections
import struct
import zlib

NET = {1: "add_player", 2: "session_lost", 3: "game", 4: "chat", 5: "query", 6: "reply", 7: "join_req",
       8: "join_accept", 9: "destroy", 10: "leave", 11: "player_table", 12: "sys_ack", 13: "guar", 14: "new_host",
       15: "you_are_host", 16: "guar_ack"}


def packets(path):
    data = open(path, "rb").read()
    magic = struct.unpack_from("<I", data)[0]
    end, frac = {0xA1B2C3D4: ("<", 1e6), 0xA1B23C4D: ("<", 1e9)}[magic]
    link = struct.unpack_from(end + "I", data, 20)[0]
    skip = {276: 20, 113: 16, 1: 14}[link]
    pos = 24
    while pos + 16 <= len(data):
        sec, sub, size, _ = struct.unpack_from(end + "4I", data, pos)
        frame = data[pos + 16:pos + 16 + size]
        pos += 16 + size
        ip = frame[skip:]
        if len(ip) < 28 or ip[0] >> 4 != 4 or ip[9] != 17:
            continue
        ihl = (ip[0] & 15) * 4
        sport, dport, ulen = struct.unpack_from(">3H", ip, ihl)
        src, dst = (".".join(map(str, ip[o:o + 4])) for o in (12, 16))
        yield sec + sub / frac, f"{src}:{sport}", f"{dst}:{dport}", ip[ihl + 8:ihl + ulen]


def parse(p):
    """(net type, sender slot, destination slot, body) or None when not a BullfrogNET packet."""
    if len(p) < 13 or p[0] != 0xBF:
        return None
    return p[1], *struct.unpack_from("<iI", p, 3), p[13:]


def unpack(body):
    """Game payload uncompressed, id bit 0x80 cleared. The game sends 1 byte too few, so the zlib checksum is cut."""
    if not body or not body[0] & 0x80:
        return body
    assert body[1:5] == b"BILZ", body[:32].hex(" ")
    return bytes([body[0] & 0x7F]) + zlib.decompressobj().decompress(body[29:])


def command(rec):
    a, b, cmd, extra, turn, sync = struct.unpack("<IIBBIB", rec)
    return f"[t{turn} cmd={cmd:02x} a={a:x} b={b:x} x={extra:x} s={sync:02x}]" if any(rec) else "-"


def describe(body):
    """Readable form of a turn message, None for any other id."""
    m = unpack(body)
    if m[0] == 2:
        return f"p{m[1]} turn={struct.unpack_from('<I', m, 2)[0]} {command(m[6:21])}"
    if m[0] == 1 and len(m) >= 0xBD:
        turn, extra = struct.unpack_from("<II", m, 1)
        rows = [" ".join(command(m[9 + 60 * k + 15 * i:24 + 60 * k + 15 * i]) for i in range(4)) for k in range(3)]
        return f"turn={turn} x={extra:x} " + " | ".join(rows)
    return None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("pcap")
    a.add_argument("--summary", action="store_true")
    a.add_argument("--hex", type=int, default=48)
    o = a.parse_args()
    t0, count = None, collections.Counter()
    for t, src, dst, p in packets(o.pcap):
        t0 = t0 or t
        q = parse(p)
        if q is None:
            name, body = "other", p
        else:
            name, body = NET.get(q[0], str(q[0])), q[3]
            if q[0] == 3 and body:
                name += f":{body[0] & 0x7F:02x}{'z' if body[0] & 0x80 else ''}"
        count[(src, dst, name, len(p))] += 1
        if not o.summary:
            slots = f"{q[1]:x}>{q[2]:x}" if q else "-"
            print(f"{t - t0:9.3f} {src} > {dst} {name} {slots} len={len(p)} "
                  f"{q and q[0] == 3 and describe(body) or body[:o.hex].hex(' ')}")
    if o.summary:
        for k, n in sorted(count.items()):
            print(n, *k)


if __name__ == "__main__":
    main()
