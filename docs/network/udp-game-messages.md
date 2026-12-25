# UDP: the game messages (`D3DPOPTB.EXE`)

What `D3DPOPTB.EXE` itself puts on the wire, in the in-game lobby and in the game. Static reading only (build
`3a5065c7…`, the v1.03 zip; checked live 2026-12-25, [live-capture.md](live-capture.md)). Everything here is the **payload** the game hands to
`MLDPlay::SendData` and gets back in its receive callback. The transport below it, `WEANETR.DLL` (UDP port 7575,
13-byte `0xBF` header, host-relayed), is in [udp-transport.md](udp-transport.md). Every game message goes out as
that transport's type-3 datagram: UDP, unreliable, so the redundancy below is the game's. The lobby page that
sends ids 0x06, 0x08, 0x16-0x1B is in [lobby.md](lobby.md); the matchmaker hooks are in
[tcp-matchmaker.md](tcp-matchmaker.md) and [cmdline.md](cmdline.md).

## Layers

| Layer | Where | What |
|---|---|---|
| Matchmaker / lobby launch | `AreWeLobbied` (`0x413DB0`), `SendMSResults` (`0x4164B0`), registry `Matchmaker URL` (`0x4A489E`) | an external program starts the game already in a session ([cmdline.md](cmdline.md)); the game reports a result string at the end, over TCP ([tcp-matchmaker.md](tcp-matchmaker.md)) |
| Session | `CreateSession`/`EnumerateSessions`/`JoinSession`/`SetupConnection`/`CreateNetworkAddress` (`0x498AC0`-`0x499100`) | the Multiplayer pages 4-12 (`docs/frontend-navigation.md`): service list, sessions table, IP/port, modem, serial; then the lobby page 8 ([lobby.md](lobby.md)) |
| Game messages | send wrapper `0x4160D0`, receive callback `0x413280` | 27 message ids, first payload byte, below |
| Lockstep turns | `0x43E480` (per turn), `0x4143C0`/`0x414810`/`0x414A20` | one 15-byte command per player per turn, relayed by the host |

`MLDPlay` object: 0x1C6 bytes, pointer `0x599C38`. Application GUID handed to `AreWeLobbied`/`SetupConnection`:
`3a180340-08da-11d1-8aa4-00a0c930178c` (`0x599C10`).

## Receive callback `0x413280`

Registered by `StartupNetwork` (`0x413F90`, normal start) or `AreWeLobbied` (`0x413DB0`, lobby start), stdcall,
5 arguments: `(from_player, data, size, event, context)`. Every call first stamps "last heard from" for
`from_player` (`0x8956BF[from]`, `GetCurrentMs`). Then it switches on `event` (an `MLDPlay` event code):

| event | meaning (game side) |
|---|---|
| 4 | a game message (`data` = payload below); ignored when `from_player` is the local player |
| 6 | chat text (UTF-16; non-ASCII folded to spaces unless the language uses wide text) into the 8-line chat log `0x894EAA`, or, while in the lobby page state (`0x88F000`==2), into the sender's lobby chat box |
| 10 | this machine became the host (host migration, [udp-transport.md](udp-transport.md)): a non-host re-reads `GetPlayerInfo` (`0x416190`) |
| 12 | sets `0x8956DF` = 3 (connection state; raised by the modem and DirectPlay providers only) |
| 14 | sets `0x8956DF` = 8 (same) |

Events 1 (player added), 2 (player removed) and 5 (guaranteed-channel report) are not handled here; the game
re-reads the player list instead.

After any game message, on the host: when every active player's "heard this turn" flag (`0x89569E[p]`) is set,
the host's own is set and `0x486C80(0)` releases the turn stall.

## Game message framing

- Byte 0 = message id (1..27). Bit 0x80 set = the rest is compressed: the receiver decompresses bytes 1.. with
  `0x527820` into a fixed buffer (`0x5FCA08`) and clears the bit. The compressed part is a 28-byte header (`BILZ`,
  u32 uncompressed size, u32 compressed size header included, u32 15, u32 9, 8 zero bytes), then a zlib stream. The
  game sends one byte too few: the last checksum byte is always missing.
- The sender (`0x4160D0`, `fn(dest, buf, len, flags, out)`) tries compression (`0x527700`) only for ids 1, 2, 4
  and 5 (id 3 and ids above 5 always go raw), and only keeps it when it returned a size > 0.
- `dest`: a player number, `0xFFFFFFFF` = everyone, `0xFFFFFFFE` = the host (clients use it for everything they
  report). Two messages skip the wrapper and call `SendData` directly (id 0x1B, `0x40F8B9`).
- Integers little-endian, packed (no alignment).

## Lockstep model

Star topology, host-authoritative relay. `0x89569D` = 1 on the host (session creator, or `AreWeLobbied`
returning 0x1000).

1. Each turn (`0x43E480`, turn counter `0x89D184`, multiplayer when `0x89C661` bit 0x8), the local player pops one
   command from their own ring (`0x8979D3`, 100 entries) into their slot of the active table (`0x89D18C`, 4 slots
   x 15 bytes). Every 32nd turn (`turn & 0x1F == 0`) the slot's last byte carries a sync value (`0x89D178`), else 0.
2. **Client**: sends id 2 (its command) to the host only when it has a command or a sync byte (`0x414810`; idle:
   once every 32 turns), then waits until the host's bundle for that turn arrives
   (`0x414A20`); only then the turn advances.
3. **Host**: collects the clients' id 2 messages per player in turn order (`0x414490`), fills a player silent for
   60 s (`0xEA60` ms) with command 0x1C / argument 4 (drop), builds the turn (`0x4142C0`) and broadcasts the
   bundle (`0x4143C0`, id 1), without waiting for anyone. It carries this turn **and the two before it**, but an
   up-to-date client (empty pending list) only stores the newest (`0x4148A0`): a lost bundle is repaired only when
   both bundles after it arrive. Sent bundles are kept in a 200-entry ring (`0x5FCE18`) for resends.
4. Laggards: the host sends id 0x0C to any player it has not heard from for this turn, at most every 100 ms,
   and substitutes a placeholder command for them (`0x415660`).
5. Missing turn: a client that holds turns more than 3 ahead of the one it needs sends id 0x0B (resend turn N)
   to the host, at most once per `1000 / turns-per-second` ms (byte `0x89D161`); the host answers with the stored
   bundle of turn N+2 (which holds N), or id 0x0C when it is no longer in the ring.
6. Sync check: a received record with a non-zero sync byte is stored by `0x414BF0` in a list by turn; `0x414F20` compares the players once per turn.
   All equal: the host records the turn as agreed. Different: everyone reloads the last agreed checkpoint
   ([live-capture.md](live-capture.md) "Sync check and recovery"). The value is the low byte of the random seed.

Turn rate: `0x89D161` turns per second (5-20; the spinner is hidden in this build).

The same 4x15-byte turn records are written to / read from the replay file (`0x8956D3`) when recording
(`0x89C66B` bit 0x40) or playing back (bit 0x80): a multiplayer game and a recorded demo share one format.

### Command record (15 bytes, one per player per turn)

The payload is the `tribe_cmd` record `process_tribe_cmd` dispatches (`docs/commands.tsv`): on the wire

| off | size | field |
|---|---|---|
| 0 | 4 | argument A |
| 4 | 4 | argument B |
| 8 | 1 | command id (`tribe_cmd` opcode; 0 = nothing this turn; 0x1C arg 4 = player dropped) |
| 9 | 1 | extra byte |
| 10 | 4 | turn number |
| 14 | 1 | sync byte (non-zero every 32 turns) |

In memory (`0x89D18C`) the turn number moves to the front: `{turn, A, B, id, extra, sync}`.

## Message ids

`H` host, `C` client, `*` broadcast. Sizes are the length passed to the send wrapper (before compression).

| id | name (ours) | dir | size | payload after the id byte | receiver |
|---|---|---|---|---|---|
| 0x01 | TURN_BUNDLE | H->* | 0xBD | `+1` u32 turn T, `+5` u32 last turn whose sync bytes all agreed (`0x6841F8`), `+9` 3 blocks of 60 bytes (turn T, T-1, T-2), each 4 players x 15-byte command | inserts the missing turns into the pending list (`0x4148A0`) |
| 0x02 | PLAYER_CMD | C->H | 0x15 | `+1` u8 player, `+2` u32 turn, `+6` 15-byte command | host queues it per player by turn (`0x414490`) |
| 0x03 | EMPTY_BUNDLE | H->* | - | `+1` u32 turn; all commands empty | as 0x01 with no commands |
| 0x04 | SPARSE_BUNDLE | H->* | - | `+1` u32 turn, `+9` u8 player, `+10` u8 mask of the 3 turn blocks present, then one 15-byte command per set bit | expanded to a full bundle, then as 0x01 |
| 0x05 | - | - | - | - | ignored (no handler) |
| 0x06 | GAME_SETUP | H->* | 0x55 | `+1` u16 level, `+0x43` u32 spells mask (`0x89BC2A`), `+0x47` u32 buildings mask (`0x89BC2E`), `+0x4B` u8 flags (`0x89BC61`), `+0x4C` u8 (`0x89BC60`), `+0x4D` u8 x4 choice table (`0x8956B7`), `+0x51` u8 x4 ready table (`0x8956BB`); sent by the lobby's Start ([lobby.md](lobby.md)) | re-reads the player list, takes the settings, sets `0x894CF9` = 5 (start the game); repeated by the host's waiting loop (`0x4A58A8`) |
| 0x07 | LOADED | C->H | 1 | - | marks the sender as heard; sets the snapshot state `0x599C20` = 2; repeated by a client's waiting loop |
| 0x08 | LOBBY_SETTINGS | H->* | 0x55 | as 0x06; sent on every lobby setting change | only on the lobby page: applies level, options, Fog of War flag, refreshes the controls (`0x4164A0`) |
| 0x09 | SNAPSHOT_CHUNK | H->C | 0x199 | `+1` u32 byte offset, `+5` u32 chunk index, `+9` 400 bytes of the game state | copied into the state block at `0x89D178`; done when all 0x863 chunks are in |
| 0x0A | SNAPSHOT_REQUEST | C->H | - | - | host serialises (`0x4434E0`) and streams the whole state block (0xD1964 = 858 468 bytes, 2147 chunks) as id 0x09 (`0x415750`) |
| 0x0B | RESEND_TURN | C->H | 5 | `+1` u32 turn | host resends that bundle from its ring, else 0x0C |
| 0x0C | NO_TURN / HURRY | H->C | 1 | - | sets `0x89C661` bit 0x20 = leave the game at the next frame (`0x4A4CC1` -> `0x445430(1)`); same bit as 0x0E |
| 0x0D | HOLD_AT | H->* | 5 | `+1` u32 turn | clients stall (`0x486C80(1)`), set `0x89C661` bit 0x40, remember the turn (`0x8956A6`) |
| 0x0E | AT_HOLD | C->H | 1 | - | host marks the sender as arrived (`0x8956A2`); all arrived -> `0x89C661` bit 0x20 |
| 0x0F | PING | any | 2 | `+1` u8 sequence | host answers 0x11 (latency table), a client answers 0x10 with the same sequence |
| 0x10 | PONG | C->H | 2 | `+1` u8 sequence | round trip into a 16-sample average per player (`0x413010`), kept 5 s at most |
| 0x11 | LATENCIES | H->C | 9 | `+1` u16 x4 average ping per player | stored at `0x8956AF` (lobby display) |
| 0x12 | START_RECORD | H->* | 0x55 | as 0x06 | as 0x06, and records the game (`0x89C669` bit 0x400000) |
| 0x13 | START_PLAYBACK | H->* | 0x55 | as 0x06 | as 0x06, playback flag (`0x89C669` bit 0x800000) |
| 0x14 | STOP_RECORD | H->* | 1 | - | closes the record/playback files, clears both flags |
| 0x15 | ALIVE | C->H | 1 | - | marks the sender heard (`0x445580`, sent when a turn stalls) |
| 0x16 | SET_READY | C->H | 2 | `+1` u8 value | host stores it in `0x8956BB[sender]`, rebroadcasts the 4 bytes as 0x18 |
| 0x17 | SET_CHOICE | C->H | 2 | `+1` u8 value | host stores it in `0x8956B7[sender]`, rebroadcasts as 0x19 |
| 0x18 | READY_TABLE | H->* | 5 | `+1` u8 x4 | `0x8956BB` |
| 0x19 | CHOICE_TABLE | H->* | 5 | `+1` u8 x4 | `0x8956B7` |
| 0x1A | READY_STATE_2 | C->H | 5 | - | `0x8956BB[sender]` = 2 (sent from the lobby frame `0x457EF0`) |
| 0x1B | PLAYER_NOTICE | any->* | 2 | `+1` u8 player | a chat-log line from a fixed text (`0x973040`) with that player's name; the host sends it when Start is pressed while that player is not ready ([lobby.md](lobby.md)) |

The two per-player lobby byte tables (one byte per player, set by 0x16/0x17, carried in 0x06/0x08):
`0x8956BB` is the **ready** state (0 no, 1 yes, 2 see [lobby.md](lobby.md)), `0x8956B7` a per-player choice
cycling 0-2: the team ("Camp"; 1 neutral, 2 evil, so 0 good). Both read from the lobby page's handlers ([lobby.md](lobby.md)).

## Other network bits

- `0x499780`: `WSAStartup` / `gethostname` / `gethostbyname` / `inet_ntoa` / `WSACleanup` once, to show the local
  host name and IP (`0x894A4D`/`0x894ACD`) on the IP page.
- `GetCurrentMs` (`MLDPlay`) is the clock for all timeouts above.

## Open

- Who sends ids 0x03 and 0x04 (`0x4142C0` always builds 0x01, the only one captured); when the snapshot (0x0A) is
  requested; events 12/14.
