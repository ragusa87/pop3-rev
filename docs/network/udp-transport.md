# UDP transport: `WEANETR.DLL` (BullfrogNET)

Everything the players' machines exchange, in the in-game lobby and in the game, is UDP on port 7575 through this
DLL. The game's own payloads inside it are in [udp-game-messages.md](udp-game-messages.md); how a lobby program
makes it create or join the session is in [cmdline.md](cmdline.md). Static reading of the user's v1.03 install
(2026-12-18); addresses are `WEANETR.DLL` addresses (base 0x10000000).

## `WEANETR.DLL` layout

`MLDPlay` (the exported class, 43 exports) holds one **service provider** object, picked by `SetupConnection`
(the service GUID) or by the lobby check. All providers derive from `NetworkServiceProvider` (shared code
0x10001000-0x10007FFF: player table, guaranteed-delivery queue, system messages, a send/deliver thread):

| provider | vtable | object size | transport |
|---|---|---|---|
| BullfrogNET | `0x1001E060` | 0x5CA | WinSock **UDP**, default port **7575** (0x1D97); "TCP / IP" in the UI, `BFSPGUID_TCPIP` |
| ModemNET | - | - | TAPI modem (`WinTapi.cpp`), own serial framing with a checksum; also the serial-cable service |
| IPX | - | - | `BFSPGUID_IPX` / `BFAID_IPX` exported; not read |
| DPlay | `0x1001E120` | 0x4C4 | Microsoft DirectPlay (`DPLAYX` ordinal 4, the lobby-create entry), used for DirectPlay lobby launches |

A TCP listen socket (0x1000B05D) is a **debug log server** ("DEBUG SERVER ..."), not game traffic.

The 6 exported GUIDs (`BFAID_INet`, `BFAID_IPX`, `BFAID_MODEM`, `BFSPGUID_IPX`, `BFSPGUID_MODEM`,
`BFSPGUID_TCPIP`) are data at 0x10029F80-0x10029FD0.

## BullfrogNET packets (UDP 7575)

Mapped by a delegated pass over the disassembly (2026-12-18), header and type-8 builder re-checked by hand.

Topology: a star. A client sends everything to the host's address; the host delivers to itself when the
destination is everyone, the host or its own slot, re-sends to every peer for "everyone", else forwards
(0x1000E190). Join-time packets (5-8) go direct.

### Header (13 bytes)

| off | size | field |
|---|---|---|
| 0 | 1 | magic `0xBF`; anything shorter than 13 bytes or with another first byte is dropped (0x1000E5A5) |
| 1 | 1 | packet type, below |
| 2 | 1 | 0 |
| 3 | 4 | sender slot (provider `+0x232`); the `from` the game's callback gets |
| 7 | 4 | destination slot; `0xFFFFFFFF` everyone, `0xFFFFFFFE` the host |
| 0xB | 2 | body length (total - 13); set for types 3, 4, 13, 16 only |

Integers little-endian. A slot is the index in the 32-entry player table; a player **id** is
`(slot << 16) | counter` (host counter `+0x468`).

### Types

| type | name (ours where no debug string) | direction | size | reliability | builder -> handler |
|---|---|---|---|---|---|
| 1 | add player | host -> other clients | 0x9C: `+0x11` system sequence, `+0x15` max players, `+0x19` players, `+0x2D` app GUID, `+0x3D` session GUID, `+0x4D` player record | system channel | 0x10001910 -> 0x10002DD8, event 1 |
| 2 | session lost | (no builder found) | - | - | logged only |
| 3 | **game data** (`SendDataDatagram`) | any, via host | body = the game's payload | **none** | 0x100034F0 -> 0x1000E190, event 4 |
| 4 | chat (`SendChat`) | any, via host | body = UTF-16 text with its NUL | none | 0x10003740 -> event 6 |
| 5 | session query | client -> 255.255.255.255 or a given host | 0x1D: `+0xD` app GUID | repeated every 250 ms while enumerating | 0x1000DE90 -> host 0x1000E609 |
| 6 | session reply | host -> querier | 0xB1: `+0xD` 0xA4-byte session descriptor | - | 0x1000E663 -> 0x1000FC05 |
| 7 | join request | client -> host | 0xA1: `+0x11` app GUID, `+0x21` session GUID, `+0x31` client GUID, `+0x41` name (16 UTF-16), `+0x61` password (64 bytes) | repeated every 500 ms, 15 s | 0x1000CFEC -> 0x1000ED00 |
| 8 | join accept | host -> joiner | 0x61: GUIDs echoed, `+0x41` new player id, `+0x45` host id, `+0x49` max, `+0x4D` players | the joiner repeats 7 until it arrives | 0x1000EF8F -> 0x1000F807 |
| 9 | destroy player | host -> clients | 0x61: `+0x4D` player GUID, `+0x5D` player id | system channel | 0x10001AF7 -> event 2 |
| 10 | leave request | client -> host | 0x61, as 9 | every 1 s, up to 4 s, until its 9 comes back | 0x1000D757 -> 0x1000F0A0 |
| 11 | player table | host -> new joiner | 0x1BC: up to 5 player records per packet | system channel | 0x10002BD0 -> 0x1000305D |
| 12 | system ack | client -> host | 0xD9: acker id, 50 sequence slots (only the first is ever filled) | - | 0x10002A82 -> 0x10003240 |
| 13 | guaranteed data fragment | any, relayed by id | up to 0x1F1: ids, message id, sequence, total/fragment length, 8-fragment window, up to 420 data bytes | resent every 500 ms, 60 s | 0x10003D9F -> 0x10004360, event 5 |
| 14 | new host | new host -> all | 0xB4: old host id, counts, GUIDs, new host's record, id counter | system channel | 0x10001B77 -> 0x10003101 |
| 15 | you are host | leaving host -> first other player | 0xB4, as 14 | every 500 ms for 4 s | 0x1000D52C -> 0x1000E7B7, event 10 |
| 16 | guaranteed ack | receiver -> sender | 0x2D: acker, sender, message id, sequence, window, 8 flags | - | 0x10004737 -> 0x10004900 |

Player record, 0x4F bytes: name (16 UTF-16), `+0x20` id, `+0x2C`/`+0x30` guaranteed sequences, `+0x34` flags
(low nibble in use, 0x10 host), `+0x35` slot, `+0x36` IPv4, `+0x3A` port, `+0x3C` player GUID.

Session descriptor (0xA4, in type 6): `+0x04` session GUID, `+0x14` app GUID, `+0x24` max, `+0x28` players, `+0x3C`
flags (0x10 closed, 0x200 password, 0x4 host migration allowed), `+0x40..` four user dwords, `+0x50` host
address (port big-endian, 4 other bytes, IPv4 at `+0x56`), `+0x64` session name (32 UTF-16). The password stays on the host.

### Behaviour

- **Discovery**: a separate socket sends type 5 to the broadcast address, or unicast to a given name/IP (resolved
  by `gethostbyname`); 10 s (broadcast) / 20 s (unicast) overall; a listed session not heard for 8 s is dropped.
  A host answers only in a session with the same application GUID; closed sessions (flag 0x10) are hidden.
- **Join**: the host takes the first free slot, sends type 8 to the joiner, type 1 to the others, type 11 (the
  table) to the joiner, and raises event 1 locally. Every refusal (closed, wrong password, full) is silent: no reply.
- **System channel** (1, 9, 11, 14): one sequence per destination slot, resent every 1000 ms, abandoned after
  60 000 ms ("CLIENT HAS NOT RESPONDED ..."; the player is not removed); delivered in order, acked by 12.
- **Guaranteed data** (13/16): only when `SendData`'s flags have bit 0x2. **The game never sets it** (every call
  passes 0), so all game messages are type 3, unreliable, relayed by the host: the redundancy in
  [udp-game-messages.md](udp-game-messages.md) "Lockstep model" (3 turns per bundle, `0x0B` resend) is the game's own.
- **Host leaving**: closes the session, sends 9 about itself; with migration allowed sends 15 to the first other
  player, which becomes host, raises event 2 for the old host and event 10, and broadcasts 14.
- No keep-alive or ping in the DLL; the game's own `0x0F`/`0x10` serve.

### Callback events (`fn(from, data, size, event, ctx)`)

| event | meaning | from |
|---|---|---|
| 1 | player added (0x2A bytes: name, id) | type 1 / host join |
| 2 | player removed (4-byte id) | types 9, 10, 15 |
| 4 | game data | type 3 |
| 5 | guaranteed-channel report | types 13/16 |
| 6 | chat | type 4 |
| 10 | this machine is now the host | type 15 |
| 12, 14 | connection states | ModemNET and DPlay providers only |

### Addresses and NAT

- The host records a joiner's address (player record `+0x36` IPv4, `+0x3A` port) in the join handler
  (0x1000ED00) from an address structure the receive call filled (0x100108B0, buffer at provider `+0x470`), so,
  as far as read, it answers to where the join request came from, not to an address written in the packet. Not
  checked against a NAT in practice.
- Clients send everything to the host and the host relays (star), so a client only needs outbound UDP; the
  **host** must receive unsolicited UDP on 7575 (port forward or open NAT). Inferred from the topology, not tested.
- The address a host advertises (session descriptor `+0x50`) is its own view of itself: behind NAT a private
  address. The patched `/externip` / `/boundip` code ([cmdline.md](cmdline.md)) puts the public address there. Without either switch the patched DLL
  sends 0.0.0.0 and nobody can join, not even on a LAN (tested 2026-12-25).

## Open

- The DPlay provider's lobby path (0x10012040) in detail; the IPX provider.
- Type 2's sender, the `+0xD` dword of types 1/7, event 5's "kind" values.
- Whether a client behind NAT keeps working when the host sends to it first (host migration, type 15).
