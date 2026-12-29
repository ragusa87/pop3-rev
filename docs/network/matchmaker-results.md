# How the matchmaker knows who won

The community matchmaker (Populous Reincarnated `Matchmaker.exe` 2.3.3.0, installer `popmm.exe` sha256
`faf559f9e939bf53…`) ranks players. Static reading of that program (2026-12-27, UPX-unpacked, Delphi; method names
come from its own type information) and of the game exes. Not run live. Addresses marked **MM** are in the unpacked
`Matchmaker.exe` (base 0x400000), **SW** in `POPTB.EXE`, **D3D** in `D3DPOPTB.EXE`.

## Short answer

The game never tells it. The matchmaker **starts the game as its own child process and reads its memory** while it
runs (`ReadProcessMemory`), looking at the two bits the game itself sets when the local player wins or loses. Each
player's matchmaker then posts its own player's result to the web server (`end_game.php`). The original result path
(`/d`, `SendMSResults`, TCP, [tcp-matchmaker.md](tcp-matchmaker.md)) is not used: no `/d` switch is ever passed.

The matchmaker also accepts a report over local UDP from 1.5 builds that support it: "The stats feed" below.

## Launch (MM `LaunchGame` 0xA51DDC, `LaunchGameProcess` 0xA1AB18)

The classic game started is `poptb.exe` (the software build), by `CreateProcessW`, which gives the matchmaker a
process handle with full access:

```
"poptb.exe" /h tcp             /boundip 127.0.0.1 /externip 127.0.0.1 /screenres 800 600 0 /n<name>   (host)
"poptb.exe" /j tcp 127.0.0.1   /boundip 127.0.0.1 /externip 127.0.0.1 /screenres 800 600 0 /n<name>   (joiner)
```

plus `/allres`, `/frameratemouse` by option. **Every address is the local machine**, for joiners too: the game only
talks to its own matchmaker, which must carry the packets between the players (inferred from the arguments and the
"relay" names; its own wire format was not read). The process is created suspended,
patched in memory by `popmm.dll`, then resumed: [popmm-patches.md](popmm-patches.md).

## What it reads (MM read helper 0xA17FF4, address table 0xAFE820)

The table is hard-coded for one exe, `POPTB.EXE`. The D3D column is the same variable through `docs/poptb_map.tsv`.

| table index | SW | D3D | what | size |
|---|---|---|---|---|
| 0 | 0x884C88 | 0x89C6F0 | local player number | 1 |
| 1 | 0x884BF9 | 0x89C661 | `game_flags_1`: **0x2000000 = local player won, 0x4000000 = lost**, 0x8000000 = game started | 4 |
| 2 | 0x884C75 | 0x89C6DD | level number | 1 |
| 3 | 0x948E4E | 0x9608B6 | alliance masks, one byte per tribe | 8 |
| 5 | 0x95235E | 0x969DC6 | end-of-game statistics, 0x30 bytes per tribe (same table as `0x41B550`) | 0x30 |
| 6 | 0x886187 | 0x89DBEF | persons per kind (u16, tribe stride 0xC65); kinds 2-7 summed = population | 12 |
| 11 | 0x7F918C | 0x683B84 | turn counter (12 per second: length = turns / 12) | 4 |

The win and lose bits are written by the game's level-end check (D3D `0x418E30`, SW `0x423C60`, every 16 turns). In
multiplayer: a tribe with nobody left has lost; the survivors have won when they are all allied with each other, or
when one is left. So the matchmaker does not judge the game: it copies the game's own verdict.

## The loop (MM 0xA1AE18, a timer)

1. Reads the flags and the turn counter on every tick. State: 0 before the game starts, 1 playing, 2 decided
   (either result bit set), 3 spectator.
2. Reads everything else on a change of state and every 30 s.
3. After turn 1440 (2 minutes) it posts `start_game.php` (players, tribes, alliances, level, `unrated`), and the
   server answers with a game id.
4. On the change from 1 to 2 it posts the result **at once**, without waiting for the game to close.
5. If the process ends first (exit code), it posts then, with the reason below.

The player-list icons are only an estimate from the same data: "Winning" / "Losing" when the player's side has more
than 20 people more / fewer than the others, "Even match" between, "Dead" at population 0 or lost.

## The verdict sent (`status`, MM 0xA197C0)

First match wins:

| `status` | when |
|---|---|
| 10 | flag 0x2000000: **won** |
| 2 | flag 0x4000000: **lost** |
| 5 | not decided, process exit code 2, or a flag returned when the relay stops (meaning not read) |
| 4 | not decided, exit code 0 or 1: the player left or the matchmaker closed the game |
| 8 | the matchmaker closed the game after its cheat check failed |
| 6 | not decided, any other exit code (a crash) |

**Nearly won counts as won**: a status 4 or 5 becomes 10 when the player still has more than 50 people, both sides
have the same number of players, and the enemies' population is under 10% of the player's side.

No result is sent for: offline games, fewer than 2 players, the cheat mode, spectators, relay spectators.

## What is posted (`end_game.php`, MM `SendGame` 0xA1B574)

`username`, `game_id`, `tribe`, `status`, `saved`, `resync` (the game went out of sync), `length`, `allies`,
`fights_won`, `fights_lost`, `followers_killed`, `buildings_destroyed`, `shaman_kills`, `followers_lost`,
`buildings_lost`, `shaman_deaths`, `pop0`-`pop7`, and a checksum against casual forgery. A failed post is retried.

Each player reports only for themselves, so the server gets one report per player and can compare them. **The
ranking formula is not in the client**: it only shows the rank and the reply it is given. How the server treats
missing or contradictory reports, or a status 4, cannot be known from here.

Trust rests on the client, hence its checks: it compares the game's code in memory with a reference during play,
looks for a changed player number, and closes the game (status 8) on a mismatch.

## The stats feed (some 1.5 builds)

Read in the matchmaker only: the public 1.5 build 4479 has neither the switch nor the messages
([../thebeginning.uk.md](../thebeginning.uk.md)).

1.5 is started with `/statsport <port>`; the matchmaker listens there on UDP and gets JSON objects
instead of reading memory. `type` is `status`, `match_start`, `telemetry` (population, followers, buildings, spells
per player) or `match_end`. `match_end` carries `result` = `won` / `lost`, `game_turn`, `my_allies`,
`final_population` and the same statistics; it sets the same flags and goes through the same verdict code.

## For a reimplementation

A game of our own needs no memory layout: print or send the verdict itself. The `match_end` message is the closest
model, sent when the level-end check decides, not at exit.

## Open

- The relay between the matchmakers, and what stops it with a flag (status 5).
- The server side: rating formula, handling of disagreeing or missing reports.
