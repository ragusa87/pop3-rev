# The in-game lobby (page 8)

The multiplayer lobby page inside `D3DPOPTB.EXE`, the step between "session joined" and "game running". All its
traffic is the game's own UDP messages ([udp-game-messages.md](udp-game-messages.md)). Page and widget records
as in `docs/frontend-navigation.md` (page table `0x5D9C98`, 32-byte records; page 8's widget list at `+08`).

## How you get there

- **Lobbied start** ([cmdline.md](cmdline.md)): `AreWeLobbied` returns a session, `0x8956AA` is set, the splash and
  intro (`0x523170`) are skipped and `ui_sprites_init` (`0x458A39`) switches to page 8 at once, clearing the ready
  table `0x8956BB`. A normal start calls `0x414130`/`0x413F90` (network start-up) instead and shows the menus.
- **By hand**: Multiplayer pages 4-7 (service, sessions table, Create/Join, IP and port) end on page 8.
- **After a game**: back to page 8 (`0x458A3C`), same session, same players.

`0x89569D` = 1 on the host (session creator, or `AreWeLobbied` returned 0x1000); `0x894CF5` = the local player's
slot (0-3); the player table is 4 records of 0x2A bytes at `0x894CFE` (low nibble of the first byte = slot in
use; name at `0x894D04`).

## Controls

Widget index in page 8's list, type as in `docs/frontend-navigation.md` (2 label, 3 box, 5 button, 6 list,
7 multi-column table, 9 text entry, 10 cycle, 11 toggle). Labels by text number (`docs/specs/language.md` of
open-populous); the names in "Role" are ours.

| # | type | text | callbacks | Role |
|---|---|---|---|---|
| 4 | 7 table | - | free rows `0x410440`, click `0x410730` | **player table**: one row per player; columns below |
| 6 | 6 list | - | `0x40F680` (refresh), select `0x40F6C0` | **level list** (box 20 x 9 tiles, 7 rows shown) |
| 7, 8 | 5 button | 442, 227 | `0x40FA00` | **Level List** / OK: open / close the level list (flips bit 0x80 of the page's hook record); host only |
| 11, 12 | 5 button | 441, 227 | `0x40FA10` | open / close the **restrictions** panel (bit 0x100); opening refills the list, closing sends the settings (0x08) |
| 13 | 5 button | 444 | `0x4101F0` | **reset restrictions** to the level's own: reads the level header (`0x486910`) into the masks, sends 0x08 |
| 15 | 6 list | - | init `0x40F4F0` | **chat log** (8 rows of 0x214 bytes; clears `0x894E2A` and `0x894EAA`) |
| 16 | 9 entry | - | `0x40F560` (empty) | **chat input**, buffer `0x894E2A`, 63 characters |
| 17 | 7 table | - | fill `0x410250`, click `0x410340` | **restrictions list**: 25 rows (`0x40FE40` gives each row's text), one per spell or building |
| 18 | 10 cycle | 377 | get `0x40FB40`, set `0x40FBB0` | **special spells**, 5 values: off, or one of flags 0x02 Teleport / 0x08 Armageddon / 0x04 Bloodlust / 0x10 random of `0x89BC61` (exclusive) |
| 19 | 11 toggle | 379 | get `0x40FC60`, set `0x40FC80` | flag 0x01 of `0x89BC61` = **fog of war** |
| 20 | 10 cycle | 388 | get `0x40FD10`, set `0x40FD60` | **shaman** lives, 4 values: flag 0x20 of `0x89BC61` with `0x89BC60` = 1, 4 or 10; or off = unlimited |
| 21 | 11 toggle | 446 | get `0x40FCB0`, set `0x40FCD0` | flag 0x40 of `0x89BC61` = **force 640x480** (setting it also copies `0x89D15E` to `0x749CF0`, refreshes via `0x4C4F40`) |
| 22 | 10 cycle | 435 | get `0x40FDD0` (always 0), set `0x40FDE0` (empty) | Start Mana (off, 25, 50, 75%): **never shown** (the frame hook hides every widget and never brings this one back) |
| 23 | 11 toggle | 440 | get `0x40FDF0`, set `0x40FE10` | flag 0x80 of `0x89BC61` = **forge world** |
| 1, 2, 3 | label / text | 479, 481 | `0x40FA50` | status while creating / connecting; connection state text (`0x8956DF`) |
| 5 | 3 text | - | `0x40FA90` | name of the chosen level |
| 10 | 3 text | - | `0x40D7C0` | this machine's address, on the TCP/IP services only |
| 24 | 5 button | 328 | `0x4C3970` (the page's back handler) | **Back**: leave the session |
| 25 | 5 button | 318 | `0x40F7C0` | **Start** (host only) |

Labels 9 and 14 (titles of the two panels) not listed. `docs/frontend-navigation.md` has the page's layout.
The option names above were matched live (2026-12-25) by clicking each control and reading the 0x08 it sent; an
earlier reading had fog of war on flag 0x40.

Cycle 18 is locked when the selected level's header has flag 0x10 (byte `+0x62` of the header buffer): selecting
such a level sets `0x749D08` bit 0x1, the cycle reads as off, and trying to change it sends a fixed text through
`MLDPlay` (`0x40FC19`) instead.

### What is shown (`0x40EC80`, every frame)

It hides all widgets, then shows some by state; bits of the hook record `0x5D7358`:

| state | shown |
|---|---|
| 0x10 creating (host), 0x20 connecting | status text, Back |
| restrictions panel, 0x100 | 4, 14, 17, 12, and on the host 13 (Reset); no chat, no Back |
| level list, 0x80, host | 4, 9, 6, 8, chat |
| main | 4, 5, 11, 18-21, 23, 24, chat; on the host 7, and 25 (Start) when a level is chosen |

On a client, widgets 17-21 and 23 get flag 0x10 (disabled): clicks on them did nothing live.

### Level list (`0x4C3990`, `0x4C3A00`)

`0x4C3990` reads the headers of levels 1-253 once (player count = header byte 88). `0x4C3A00` keeps those numbered 80
and up whose count equals the players connected (`0x96EABF`), selects the first one and loads its masks: run again by
the player table's fill (`0x410490`) each time the count changes. No match: level -1, no Start. Release: 5 levels
each for 2, 3 and 4 players.

**Adding a level** (tested live, 2026-12-25): put `levl2NNN.hdr`, `.ver`, `.dat` in `levels/` on **every** machine before
starting the host's game, NNN 080-253, header byte 88 = players; `.ver` version 10 or more. Names are a fixed table by
number (`0x4C3C40`): 134 is free and has one; other free numbers give a blank row that clicks do not select. Nothing is
transferred: a client without the header sends 0x1A every 500 ms and cannot get ready; copying the files over while
the lobby is open is enough. Only the header's existence is checked (`0x486840`), not the content.

### Restrictions

`0x89BC2A` (u32) and `0x89BC2E` (u32) are two availability bit masks. Each row of the restrictions list has a
kind and a bit number (`0x40FF50`): kind 11 rows flip a bit of `0x89BC2A`, kind 2 rows a bit of `0x89BC2E`. 11 and 2
are the game's spell and building object types, so `0x89BC2A` = spells allowed, `0x89BC2E` = buildings allowed. 25 rows:
17 spells (bits 2, 17, 19, 9, 5, 6, 12, 3, 7, 4, 11, 15, 14, 10, 8, 13, 16), then 8 buildings (1, 4, 7, 5, 6, 8, 13, 15). Selecting a level or Reset loads both from the level's header; every click sends
0x08.

## Who changes what

- **Settings** (level, both masks, `0x89BC61` flags, `0x89BC60`): every setter writes the globals and calls
  `0x416440`, which broadcasts **0x08 LOBBY_SETTINGS** (0x55 bytes) to everyone. Clients apply a received 0x08
  only while on this page. A client's controls are disabled; as far as read, nothing on the receiving side checks
  that the sender is the host.
- **Ready** (`0x8956BB[slot]`): clicking the ready column of **your own** row (column 3, `0x41078D`) needs the
  selected level to be loadable here (`0x486840(level)` = 1), then sends **0x16** to the host with the toggled
  value; the host also flips its own entry directly. The host stores a client's value and rebroadcasts all four as
  0x18.
- **Per-player choice** (`0x8956B7[slot]`, 0..2): clicking column 1 of your own row (`0x410755`) cycles it, sends
  **0x17**; host stores and rebroadcasts as 0x19. It is the team ("Camp"): 1 neutral (the default), 2 evil, 0 good (inferred). At the start of
  the game players with the same side are allied, neutral ones with nobody (`0x516EB0`).
- **Level missing**: a client whose selected level is not loadable (`0x486840` != 1) sends **0x1A** to the host
  every 500 ms (`0x457EF0`); the host sets that player's ready state to **2**. Selecting another level resets
  every 2 back to 0 (`0x40F79A`). So ready is 0 = not ready, 1 = ready, 2 = cannot load the level (2 inferred
  from where 0x1A is sent).
- **Pings**: every 2 s (`0x457DE5`) the host pings every other player (0x0F) and, when `0x96EABF` changed,
  resends 0x08; a client pings the host. Results (0x11) fill the latency table `0x8956AF` shown in the table.
- **Chat**: typed text goes as a transport chat packet (BullfrogNET type 4, callback event 6), not as a game
  message; while on this page (`0x88F000` == 2) it lands in the sender's chat box.

## Start (`0x40F7C0`, host only)

Does nothing unless `0x89569D` (host). Then:

1. The first slot in use whose ready state is not 1: the host sends **0x1B PLAYER_NOTICE** with that slot
   (straight through `MLDPlay`, broadcast) and adds the same line to its own chat log (fixed text `0x973040` with
   a player's name). Start stops there. Live: the host's own line shows the **host's** name (it uses the local slot),
   the clients' line the right one.
2. All ready: clears `0x89C665` bit 0x80000 and `0x895DA8` bit 0x8, sets the lobby state `0x894CF9` = 5, builds the
   replay file name (`0x4FFFE0`, `0x5999E0`/`0x5999EC`). Message id: 0x12 START_RECORD when recording
   (`0x89C66B` bit 0x40, opens the file), 0x13 START_PLAYBACK when playing back (bit 0x80), else **0x06
   GAME_SETUP**.
3. Broadcasts that 0x55-byte message: level, spells and buildings masks, `0x89BC61`, `0x89BC60`, the choice
   table and the ready table.
4. `0x4998A0`, stamps the start time (`0x8956CF`, `MLDPlay` clock) and sets `0x89D17C` bit 0x1.

Clients receiving 0x06 take the settings and set `0x894CF9` = 5 too; the network lobby loop (`0x40EC80`) then
starts the level (`0x89C661` bit 0x8 = multiplayer, `0x40F16D`). Loading and the first turns: 0x07 LOADED, then
lockstep ([udp-game-messages.md](udp-game-messages.md)).

## Back (`0x4C38B0`)

Leaves the session through `MLDPlay` (`0x4C38C6`), clears the lobby state and the host flag. A lobbied game
(`0x8956AA`) sets `0x89C6F2` bit 0x1, clears `0x8956AA` and requests mode 7 (`0x442A60`), i.e. it does not go back
to the menus. Otherwise, with the network service still selected (`0x5998D0` == 1), it restarts networking
(`0x414130`, `0x413F90`), defaults the level to 1 when none, and switches to the caller page (`0x5D468C`).

## When a player leaves (live, 3 players)

- Host: the first other player becomes host with all its controls, ready 0; the lobby goes on.
- A middle slot: stays empty until someone joins. The table is drawn without the gap, but `0x410730` compares the clicked
  **row** with the player's **slot**: later players must click one row lower, and the last has no row to click.
  The sides (`0x8956B7`) stay by slot while tribes are renumbered, so `0x516EB0` gives them to the wrong tribes.
- Host only: a click on any row's Ready cell flips the host's own flag (`0x4107C0`, static).

## Open

- Whether the options survive a game or a new session.
- The host resends the settings every 2 s anyway; `0x96EABF` is the number of players (`0x415FB0` counts it).
