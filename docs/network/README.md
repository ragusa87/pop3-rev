# Multiplayer network

How *Populous: The Beginning* (v1.03, `D3DPOPTB.EXE` build `3a5065c7…`) plays over a network, and what a
matchmaking service has to do to start a game now that the original servers are gone. Static reading of the exe and
of the two DLLs of the user's install (2026-12-18), checked by a live capture of two games
(2026-12-25, [live-capture.md](live-capture.md)).

## TCP and UDP: the split

| Protocol | Port | Between | Carries | File |
|---|---|---|---|---|
| **UDP** | 7575 (0x1D97) | the players' machines (star through the host) | everything in a game and in the in-game lobby: BullfrogNET packets (`WEANETR.DLL`) wrapping the game's own messages | [udp-transport.md](udp-transport.md), [udp-game-messages.md](udp-game-messages.md) |
| **TCP** | from `/d` or the registry | one game machine -> the Matchmaker Service server | the end-of-game result only (`MSAPI.DLL`, one-letter commands) | [tcp-matchmaker.md](tcp-matchmaker.md) |
| (TCP) | - | `WEANETR.DLL` debug log server | debug text, not game traffic | [udp-transport.md](udp-transport.md) |
| IRC (TCP) | - | the external matchmaker front end and its chat server | rooms, chat, host/joiner choice, NAT check: **outside the game** | [matchmaker-irc.md](matchmaker-irc.md) |

The game itself never opens a TCP connection for play. The DirectPlay, IPX, modem and serial providers of
`WEANETR.DLL` exist too; only the TCP/IP one (BullfrogNET, UDP) is described here.

## The whole path

1. **External lobby** ([matchmaker-irc.md](matchmaker-irc.md)): players meet in the matchmaker's room; it decides
   who hosts and starts `D3DPOPTB.EXE` on every machine with command-line switches.
2. **Command line** ([cmdline.md](cmdline.md)): `/h tcp` (host) or `/j tcp <ip>` (join), name, results server.
   `WEANETR.DLL`'s `AreWeLobbied` creates or joins the UDP session before the game shows anything.
3. **In-game lobby** ([lobby.md](lobby.md)): the game skips its intro and menus and opens the multiplayer lobby page
   (page 8): level, restrictions and options (set by the host), ready flags, chat. The host presses Start.
4. **Game** ([udp-game-messages.md](udp-game-messages.md)): host-relayed lockstep, one 15-byte command per player
   per turn, over unreliable UDP datagrams; the host never waits for a client.
5. **Result** ([tcp-matchmaker.md](tcp-matchmaker.md)): at the end the game hands a short text to `WEANETR.DLL`,
   which sends it to the Matchmaker server over TCP (only when a `/d` address was given). Then back to the lobby page.

Started without a lobby, the same session is made by hand on the Multiplayer pages 4-7
(`docs/frontend-navigation.md`) and ends in the same lobby page.

## Files

- [udp-transport.md](udp-transport.md): `WEANETR.DLL` (class `MLDPlay`), its providers, the BullfrogNET packet
  header and the 16 packet types, join, host migration, callback events.
- [udp-game-messages.md](udp-game-messages.md): the exe's payloads (27 message ids), the lockstep model, the
  15-byte command record.
- [tcp-matchmaker.md](tcp-matchmaker.md): `MSAPI.DLL` (Matchmaker Service client), its commands and wire format,
  how the result is sent; the exe's own matchmaker hooks.
- [cmdline.md](cmdline.md): the multiplayer command line (`/h`, `/j`, `/n`, `/g`, `/l`, `/d`, `/externip`,
  `/boundip`).
- [lobby.md](lobby.md): the in-game lobby page: controls, who may change what, ready flags, the Start sequence.
- [live-capture.md](live-capture.md): the two-player Docker rig (`just mp`) and what the capture showed: turn timing,
  packet loss, desync recovery, leaving.
- [compatibility.md](compatibility.md): could another program play with the original: the protocol yes, a shared match
  only with an exact copy of the simulation.
- [network-play.html](network-play.html): interactive diagrams of the above (open in a browser): conversations step by
  step, bundle layout, checkpoint timeline, message list. A summary: the `.md` files are the reference.
- [matchmaker-irc.md](matchmaker-irc.md): the external IRC matchmaker (community tool), what it does as reported,
  and what the game requires of it (host election, port 7575, NAT).
- [matchmaker-results.md](matchmaker-results.md): how that matchmaker knows who won, to rank players: it reads the
  game's memory (win/lose bits), then posts the result to its web server.
- [popmm-patches.md](popmm-patches.md): every change that matchmaker makes to the game in memory at launch (cheats off,
  chat during a pause, frame rate, resolution, anti-cheat).
- [../thebeginning.uk.md](../thebeginning.uk.md): the community versions (1.5, Multiverse), kept apart from the original.

Addresses: plain ones are in `D3DPOPTB.EXE` (catalogued in `docs/functions.tsv`); DLL addresses say which DLL (both
based at 0x10000000) and are catalogued in `docs/network_dll_functions.csv` (columns `dll`, `address`, `name`,
`kind` code/export/site/patch/data, `area`, `status` named/traced/verified, `role`). The DLLs live in the gitignored `game/` beside the exe:

| file | sha256 | role |
|---|---|---|
| `WEANETR.DLL` | `962446352a4c7ce6…` | class `MLDPlay`, all sessions and transports; timestamp 912436194 (Dec 1998) |
| `MSAPI.DLL` | `3e3dfb64154e9ac7…` | Matchmaker Service client (MFC, WinSock TCP), loaded by `WEANETR.DLL` only to send results |

## Open (all files)

- What the capture did not cover: [live-capture.md](live-capture.md) "Not covered".
- See each file's "Open" list.
