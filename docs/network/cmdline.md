# Multiplayer command line

How a lobby program starts `D3DPOPTB.EXE` straight into a joined multiplayer session. Read in `WEANETR.DLL`
(addresses are DLL addresses, base 0x10000000) and in the exe's start-up. The session itself is UDP 7575
([udp-transport.md](udp-transport.md)); only `/d` points at a TCP server ([tcp-matchmaker.md](tcp-matchmaker.md)).

## Who reads it

At start-up the exe (`0x499800` -> `AreWeLobbied` wrapper `0x413DB0`) calls `MLDPlay::AreWeLobbied` (export
0x10010D60) with its receive callback, the application GUID `3a180340-08da-11d1-8aa4-00a0c930178c` and the player
name buffers (`0x8957B9`/`0x8957F9`). That export tries two providers in turn (vtable slot 4 of each):

1. **DirectPlay lobby** (DPlay provider, 0x10012040): the standard DirectPlay lobby connection settings, present
   when a DirectPlay lobby client ran the game (`RunApplication`). How a 1998 lobby service started it.
2. **Bullfrog command line** (BullfrogNET, 0x1000C230), when DirectPlay says no: `GetCommandLineA`, below.

Return value: 0x20 = not lobbied (normal start, intro and menus); otherwise lobbied, the session is already created
or joined, and 0x1000 means **this machine is the host**. The returned player number becomes the local player
(`0x894CF5`/`0x89C6F0`). A lobbied start sets `0x8956AA`, skips the splash and intro and opens the lobby page
(page 8, `0x458A39`); see [lobby.md](lobby.md).

## Switches

Substring search over the whole command line; switches can come in any order. `/n`, `/g`, `/l`, `/d` values start
right after the two switch characters (no space) and end at the next `/` (or the end).

| switch | value | effect / where stored |
|---|---|---|
| `/h tcp` | - | **host**: creates the session (BullfrogNET, UDP 7575), sleeps 3 s, returns 0x1000 |
| `/j tcp <addr>` | host address (dotted IP or name), up to the next space | **join**: session query (packet type 5) unicast to `<addr>`:7575, then join request (type 7) |
| `/n<text>` | login id / player name | provider `+0x562`, lobby info `+0x80`; also prefixed to the result text sent with `/d` |
| `/g<text>` | session (game) name | provider `+0x4E2`, lobby info `+0x00` |
| `/l<text>` | lobby text (role not read) | provider `+0x522`, lobby info `+0x40` |
| `/d<text>` | Matchmaker server for the result: `host:port`, or the literal `IP` = read `Server IP`/`Server Port` from the registry | provider `+0x572`, lobby info `+0x90` |
| `/externip a.b.c.d` | this machine's public IPv4 (one separator character after the switch, skipped) | provider `+0x5C6` (`inet_addr`) |
| `/boundip a.b.c.d` | local IPv4 to bind (one separator character skipped) | provider `+0x5B3`; also used as `/externip` when that is absent |

Neither `/h tcp` nor `/j tcp` present: not lobbied (0x20). Lobbied, the connection is set up with the TCP/IP
service GUID (`BFSPGUID_TCPIP`) and the lobby info's service name is the literal `LOBBY`.

Only `tcp` was seen after `/h` and `/j`; other service words were not looked for.

### The NAT switches are a later patch

`/boundip`, and the code that puts the `/externip` address into the session descriptor and the join packets
(0x1001D724-0x1001D7C0), sit after the import thunks, in what was padding, reached by `jmp`s patched over the
original code with `nop`s left behind (0x1000C5C1, and two more `jmp`s into 0x1001D79A/0x1001D7AB). That looks
like a **later binary patch** (NAT support: advertise the public address, bind one interface), not Bullfrog's
build. Who made it is not known from the file. A stock `WEANETR.DLL` would ignore both switches.

## Examples

Host (the machine whose UDP 7575 is reachable from the others):

```
D3DPOPTB.EXE /h tcp /nAlice /gAlice's game /externip 203.0.113.5
```

Each other player:

```
D3DPOPTB.EXE /j tcp 203.0.113.5 /nBob
```

Add `/d<server:port>` to have the result reported to a Matchmaker server at the end
([tcp-matchmaker.md](tcp-matchmaker.md)). Values ending at the next `/` means a name or game name cannot contain `/`.

## Open

- **`/externip` is not optional for a host with this DLL**: [live-capture.md](live-capture.md) "The rig".
- `/l` meaning; whether the joiner waits or retries when the host is not up yet (the join request repeats every
  500 ms for 15 s, [udp-transport.md](udp-transport.md)).
- The DirectPlay lobby path in detail.
