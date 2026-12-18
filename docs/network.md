# Multiplayer network protocol (game side)

What `D3DPOPTB.EXE` itself puts on the wire, and how it plays with a matchmaking service. Static reading only
(build `3a5065c7…`, the v1.03 zip; no live capture yet). The transport below the game, `weanetr.dll` (class
`MLDPlay`, a DirectPlay-style session library, `docs/weanetr-dll.md`), is not in the install and was not read: what
it adds around each payload (headers, reliability, its own system messages) is unknown. Everything here is the
**payload** the game hands to `MLDPlay::SendData` and gets back in its receive callback.

## Layers

| Layer | Where | What |
|---|---|---|
| Matchmaker / lobby launch | `AreWeLobbied` (`0x413DB0`), `SendMSResults` (`0x4164B0`), registry `Matchmaker URL` (`0x4A489E`) | an external program starts the game already in a session; the game reports a result string at the end |
| Session | `CreateSession`/`EnumerateSessions`/`JoinSession`/`SetupConnection`/`CreateNetworkAddress` (`0x498AC0`-`0x499100`) | the Multiplayer pages 4-12 (`docs/frontend-navigation.md`): service list, sessions table, IP/port, modem, serial |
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
| 10 | player list changed: `0x416190` re-reads `GetPlayerInfo` (clients only) |
| 12 | sets `0x8956DF` = 3 (connection state; meaning not read) |
| 14 | sets `0x8956DF` = 8 |

After any game message, on the host: when every active player's "heard this turn" flag (`0x89569E[p]`) is set,
the host's own is set and `0x486C80(0)` releases the turn stall.

## Game message framing

- Byte 0 = message id (1..27). Bit 0x80 set = the rest is compressed: the receiver decompresses bytes 1.. with
  `0x527820` into a fixed buffer (`0x5FCA08`) and clears the bit.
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
2. **Client**: sends id 2 (its command) to the host, then waits until the host's bundle for that turn arrives
   (`0x414A20`); only then the turn advances.
3. **Host**: collects the clients' id 2 messages per player in turn order (`0x414490`), fills a player silent for
   60 s (`0xEA60` ms) with command 0x1C / argument 4 (drop), builds the turn (`0x4142C0`) and broadcasts the
   bundle (`0x4143C0`, id 1), which carries this turn **and the two before it**: a lost bundle is covered by the
   next two. Sent bundles are kept in a 200-entry ring (`0x5FCE18`) for resends.
4. Laggards: the host sends id 0x0C to any player it has not heard from for this turn, at most every 100 ms,
   and substitutes a placeholder command for them (`0x415660`).
5. Missing turn: a client that holds turns more than 3 ahead of the one it needs sends id 0x0B (resend turn N)
   to the host, at most once per `1000 / turns-per-second` ms (byte `0x89D161`); the host answers with the stored
   bundle, or id 0x0C when it is no longer in the ring.
6. Sync check: a received record with a non-zero sync byte goes through `0x414BF0` (not read: compare with the
   local value; a mismatch presumably starts the resync, ids 10/9).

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
| 0x01 | TURN_BUNDLE | H->* | 0xBD | `+1` u32 turn T, `+5` u32 (stored at `0x6841F8`, role not read), `+9` 3 blocks of 60 bytes (turn T, T-1, T-2), each 4 players x 15-byte command | inserts the missing turns into the pending list (`0x4148A0`) |
| 0x02 | PLAYER_CMD | C->H | 0x15 | `+1` u8 player, `+2` u32 turn, `+6` 15-byte command | host queues it per player by turn (`0x414490`) |
| 0x03 | EMPTY_BUNDLE | H->* | - | `+1` u32 turn; all commands empty | as 0x01 with no commands |
| 0x04 | SPARSE_BUNDLE | H->* | - | `+1` u32 turn, `+9` u8 player, `+10` u8 mask of the 3 turn blocks present, then one 15-byte command per set bit | expanded to a full bundle, then as 0x01 |
| 0x05 | - | - | - | - | ignored (no handler) |
| 0x06 | GAME_SETUP | H->* | 0x55 | `+1` u16 level, `+0x43` u32 x2 (options, `0x89BC2A`), `+0x4B` u8 flags (`0x89BC61`), `+0x4C` u8 (`0x89BC60`), `+0x4D` u32 per-player bytes (`0x8956B7`) | re-reads the player list, takes the settings, sets `0x894CF9` = 5 (likely "start the game"); repeated by the host's waiting loop (`0x4A58A8`) |
| 0x07 | LOADED | C->H | 1 | - | marks the sender as heard; sets the snapshot state `0x599C20` = 2; repeated by a client's waiting loop |
| 0x08 | LOBBY_SETTINGS | H->* | 0x55 | as 0x06, plus `+0x51` u32 (`0x8956BB`) | only on the lobby page: applies level, options, Fog of War flag, refreshes the controls (`0x4164A0`) |
| 0x09 | SNAPSHOT_CHUNK | H->C | 0x199 | `+1` u32 byte offset, `+5` u32 chunk index, `+9` 400 bytes of the game state | copied into the state block at `0x89D178`; done when all 0x863 chunks are in |
| 0x0A | SNAPSHOT_REQUEST | C->H | - | - | host serialises (`0x4434E0`) and streams the whole state block (0xD1964 = 858 468 bytes, 2147 chunks) as id 0x09 (`0x415750`) |
| 0x0B | RESEND_TURN | C->H | 5 | `+1` u32 turn | host resends that bundle from its ring, else 0x0C |
| 0x0C | NO_TURN / HURRY | H->C | 1 | - | sets `0x89C661` bit 0x20 (meaning not read; same bit as 0x0E) |
| 0x0D | HOLD_AT | H->* | 5 | `+1` u32 turn | clients stall (`0x486C80(1)`), set `0x89C661` bit 0x40, remember the turn (`0x8956A6`) |
| 0x0E | AT_HOLD | C->H | 1 | - | host marks the sender as arrived (`0x8956A2`); all arrived -> `0x89C661` bit 0x20 |
| 0x0F | PING | any | 2 | `+1` u8 sequence | host answers 0x11 (latency table), a client answers 0x10 with the same sequence |
| 0x10 | PONG | C->H | 2 | `+1` u8 sequence | round trip into a 16-sample average per player (`0x413010`), kept 5 s at most |
| 0x11 | LATENCIES | H->C | 9 | `+1` u16 x4 average ping per player | stored at `0x8956AF` (lobby display) |
| 0x12 | START_RECORD | H->* | 0x55 | as 0x06 | as 0x06, and records the game (`0x89C669` bit 0x400000) |
| 0x13 | START_PLAYBACK | H->* | 0x55 | as 0x06 | as 0x06, playback flag (`0x89C669` bit 0x800000) |
| 0x14 | STOP_RECORD | H->* | 1 | - | closes the record/playback files, clears both flags |
| 0x15 | ALIVE | C->H | 1 | - | marks the sender heard (`0x445580`, sent when a turn stalls) |
| 0x16 | SET_SLOT_A | C->H | 2 | `+1` u8 value | host stores it in `0x8956BB[sender]`, rebroadcasts the 4 bytes as 0x18 |
| 0x17 | SET_SLOT_B | C->H | 2 | `+1` u8 value | host stores it in `0x8956B7[sender]`, rebroadcasts as 0x19 |
| 0x18 | SLOTS_A | H->* | 5 | `+1` u8 x4 | `0x8956BB` |
| 0x19 | SLOTS_B | H->* | 5 | `+1` u8 x4 | `0x8956B7` |
| 0x1A | SLOT_A_DONE | C->H | 5 | - | `0x8956BB[sender]` = 2 (sent from the lobby frame `0x457EF0`) |
| 0x1B | PLAYER_NOTICE | any->* | 2 | `+1` u8 player | a chat-log line from a fixed text (`0x973040`) with that player's name |

The two per-player lobby byte tables `0x8956B7`/`0x8956BB` (one byte per player, set by 0x16/0x17, carried in
0x06/0x08) are lobby choices (likely tribe colour and team/ready); which is which was not read.

## Matchmaker

The game has no matchmaking client of its own:

- **Out**: page 4's "Play on Internet Matchup Service" button (`0x40D590`, in the action-button array at
  `0x5D7E28`, entry 10, callback at `+0x28` = `0x5D7E50`) sets `0x59991C` and quits. On exit (`main_3`, `0x4A4868`), with that flag set, the game reads the
  string value `Matchmaker URL` under its registry key (`Populous: The Beginning`) and opens it with
  `ShellExecuteA("open", url)`: the service was a web page / external client.
- **In**: at start-up `0x499800` calls `AreWeLobbied` (`0x413DB0`) with the receive callback, the application
  GUID, and the player name buffers (`0x8957B9`/`0x8957F9`). It returns 0x20 when not launched by a lobby;
  otherwise the session is already joined (DirectPlay-lobby style), 0x1000 meaning this machine hosts, and the
  returned player number becomes the local player (`0x894CF5`/`0x89C6F0`). The game then goes straight to the
  lobby page.
- **Result**: at the end of a game (tribe-out check `0x418E30`), when `0x89C664` bit 0x2 is set and not yet sent
  (`0x8956E0`), `SendMSResults` gets a text `"<game type>\t<number>"` (format `%s\t%d`, `0x599EFC`). With `v` the
  byte `0x5FCBF8` clamped to 1-4: normally the type is entry `v` of the table at `0x599C4C` (1 "Allied", 2-4
  "N Player Game") and the number `v-1`; when the caller's first argument is set, the type is "Allied" and the
  number `(v-1)/arg2` (0 when `arg2` is 0 or equals `v`). What `v` counts was not read. The receiving end is
  `weanetr.dll` (presumably forwarding it to the service).

What this means for a replacement service: any program that starts the game through the lobby path (or a
`weanetr.dll` stand-in that implements `AreWeLobbied`) gets a game in an already-joined session; the game never
needs the original servers itself. The game's own traffic is only the payloads above.

## Other network bits

- `0x499780`: `WSAStartup` / `gethostname` / `gethostbyname` / `inet_ntoa` / `WSACleanup` once, to show the local
  host name and IP (`0x894A4D`/`0x894ACD`) on the IP page.
- `GetCurrentMs` (`MLDPlay`) is the clock for all timeouts above.

## Open

- `weanetr.dll` itself (framing, reliability, the matchmaker protocol behind `AreWeLobbied`/`SendMSResults`):
  needs the DLL.
- `0x414BF0` (sync byte check), `0x4142C0` (bundle build, choice between ids 1/3/4), `0x486C80` (turn stall),
  the `+5` u32 of id 0x01, events 12/14: not read.
- Which lobby choice `0x8956B7`/`0x8956BB` hold; what 0x89C664 bit 0x2 means exactly (lobbied game?).
- No live capture: a two-instance session under Wine with a logging `weanetr.dll` shim would confirm the table.
