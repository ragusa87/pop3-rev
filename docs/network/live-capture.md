# Live capture: two games in Docker

What two real instances say to each other, captured 2026-12-25 (build `3a5065c7…`, patched `WEANETR.DLL`
`962446352a4c…`, wine in Docker, host and one joiner on one bridge network). It checks the static tables of
[udp-transport.md](udp-transport.md) and [udp-game-messages.md](udp-game-messages.md), corrected where it disagreed.

## The rig

| command | does |
|---|---|
| `just mp` | containers `mp1` (host), `mp2` (joiner) and `sniffer`; creates each player's Wine prefix and game copy once (`~/.wine-pop3-mp1`, `-mp2`, reflinks), so the host install and its saves are not touched |
| `just mp-lobby NAME [PLAYERS]` | (re)starts 2 (default) to 4 games (`mp1` host, `mp2`-`mp4`) in one lobby, capture in `captures/NAME.pcap` (gitignored) |
| `just mp-play NAME` | same, then Ready + Start: a running match about 25 s later |
| `just mp-decode NAME` | one line per packet, turns uncompressed; `--summary` counts, `--hex N` |
| `just stop` | stops every Populous container, the single-player rig included |

VNC: `localhost:5901` and `:5902`. `scripts/mp/click.sh mp1 X Y`, `snap.sh mp1 out.png`; `netem.sh mp2 loss 20%`
(or `delay 150ms`, `off`) degrades one player's outgoing packets; `desync.py` (as root in a player's container)
flips bits of that game's random seed; `state.sh 4` prints every player's turn, seed, flags, alliances and tribes side by
side; `freeze.sh mp1 14` stops a game for 14 s; `poke.py ADDRESS HEX` (as root) writes its memory. The sniffer sits in the host's network namespace: the session is a star, so it
sees everything, but a packet dropped by `netem` on `mp1` never reaches it.

**`/externip` is required** on the host with this DLL, even on a LAN: without it the session reply advertises
address 0.0.0.0, the joiner gets the reply, sends no join request, and falls back to the main menu.

## A session on the wire

1. Joiner: query (5) from a throwaway port; host: reply (6). Joiner, from a second ephemeral port kept for the whole
   session: join request (7). Host: accept (8), player table (11). Joiner: system ack (12). 6 ms in all.
2. Lobby, every 2 s: the host pings and resends the settings (0x08); the client pings, gets the latencies (0x11).
   The client sends 0x15 (alive) every 6 s, in the lobby and in the game.
3. Start: 0x06; the client answers 0x07 (LOADED, 3 copies) under a second later; the turns begin. No more pings.
4. Game: one bundle (0x01) per turn from the host, 12 turns/s. The client sends 0x02 only when it has something.
5. End: below.

Cost for 2 players, idle: host 12 packets/s, 1.2 KB/s with IP/UDP headers; client 0.6 packets/s.

## Turns

- **The host never waits.** Turn rate stayed at 11.3-12 turns/s with 20% loss from the client, then 30% from the host.
- A client command normally comes back in the bundle of the very turn it was stamped with, 30-110 ms later.
- A slot with no new command repeats the player's last record with its command id set to 0, so its turn field stays old.
- **Bundles are redundant, but the receiver wastes it**: with an empty pending list (a client that is up to date) it
  keeps only the newest turn of a bundle; the two older ones are read only when something is already pending.
  So a lost bundle is repaired only when **both** bundles after it arrive; otherwise it takes a resend (all 21 turns
  asked for with 0x0B fit that rule).
- The host answers 0x0B for turn N with its stored bundle **N+2**, which holds N, N+1 and N+2.

## Sync check and recovery

- Every 32 turns each player's record carries the low byte of the random seed. A seed byte of 0 means no check that
  time. 84 of 84 checked turns agreed, 30% packet loss included.
- The bundle's `+5` field is the last turn on which everyone agreed.
- **Checkpoints**: on turn 10, then every 256 turns, each machine by itself saves the whole state (0xD1964 bytes) as
  `SAVE/GAMNT12.DAT` (+ `.VER`). When a sync turn at or after it is agreed, the file is renamed `GAMN012.DAT`: the
  last good checkpoint. Nothing is sent for this. `SAVE/sync.log` is the game's own (empty here) log.
- **A mismatch**: the host puts command 0x29 (A = 12, the slot; B = the attempt) in its own slot of the bundle.
  Everyone reloads their own checkpoint 12 and the turn counter carries on from where it was. Then 0x06 and 0x07 are
  exchanged as at the start. Forced live: detected at the next sync turn, playing again 0.4 s later, sync equal since.
  What was played since the checkpoint is lost, up to about 21 s, plus the time to the next agreed sync turn.
- Mismatches less than 5 s apart count up the attempt; above 4 the sync check is switched off for the rest of the game.
- The 858 KB snapshot (0x09/0x0A) was never used, not even for this desync.

## Leaving

| who | on the wire | the other player |
|---|---|---|
| client quits by the menu | leave (10), host answers destroy (9) at once | the host wins the level |
| host quits by the menu | 0x0D with a turn a little ahead; the client answers 0x0E; then destroy (9, for the host) every 1 s and "you are host" (15) every 0.5 s, 4 s long | the client becomes host and wins; no type 14 seen with nobody left to tell |
| client's machine dies | nothing; the host plays on at full speed, and exactly 60 s after the last packet heard puts command 0x1C (A = 4) in that player's slot, every turn from then on | the host wins the level |

A game started by `/h` or `/j` closes when its player quits.

## Three and four players

- 4 players, two sides: tribes 0-3 in slot order, relation masks 3, 3, 12, 12. One client quit, then the host: the
  "you are host" went to the first remaining player only, and the fourth followed it (turns went on, no gap).
- The two left were allied both ways: both won at the next check.
- P from a joiner: all paused on the same turn (net turn goes on, game turn stops); another joiner unpaused.
- F9 from one joiner, F8 from another: all four reloaded that save, turn ~510 -> ~390.
- Host leaves the lobby: next player gets host controls, ready 0.
- Lobby slot gap (0, 2, 3): player table clicks go by slot, not by drawn row (`0x410730`), so the last player cannot get
  ready; sides are read by tribe number from the slot table (`0x516EB0`), so they land on the wrong tribes.
- Both of 2 players on one side: both won by turn 97 (first check at turn 32).
- Client frozen 21 s: caught up in under 3 s, asking for a few turns (0x0B), no 0x0C. Host frozen 14 s: clients show the
  connection dialog after 10 s, then resume. Host killed: both clients left the game 60 s later, no new host.

## Oddities worth knowing

- **Uninitialised memory leaks**: unused bytes of fixed-size packets are sent as they are. The first system ack of every
  joiner carried its process environment, Windows user name and profile path included; GAME_SETUP and join packets
  carry stack bytes. Zero these fields in any reimplementation, and never rely on them.
- Compressed messages are sent one byte short: the last byte of the zlib checksum is always missing. A decoder must
  not insist on the checksum.
- For types other than 3 and 4 the header's sender, destination and length fields hold leftovers.

## Not covered

NAT, one of several clients dropped by silence in detail, spectating a resync that fails repeatedly, messages 0x03, 0x04, 0x09, 0x0A, 0x0C, 0x12-0x14, packet
types 1, 2, 13, 14, 16, and the TCP result report.
