# Discovery cinematic: what its frame counts are counted in
Source: open-populous docs/todo/worship.md:30 ("Discovery cinematic leftovers: the frame rate its frame counts mean
(ours guesses 30 a second, `BUILDING_FLIGHT` / `SPELL_FLIGHT`; [spec] live check) ... the panel kept open 4 more
turns; the fallback start when the vault is out of view")
Status: answered (frame rate, panel hold, fallback start); sound 0xCE stop, burst trails/heading and the mana swirl
not looked at live

## Answer
- **The cinematic counts drawn frames, confirmed live.** Its stage counters step once per rendered frame,
  unrelated to the 12/s game turn: 1.16 frames a turn in one run, 1.56 in the next, and two steps inside one turn
  or none in another turn both happen. There is no fixed rate to match: the original plays it at whatever the
  machine draws. In seconds: building 126 frames, spell about 40 frames (both runs below), so at 30 fps the
  building takes about 4.2 s (50 turns) and the spell about 1.3 s (16 turns). Ours (`BUILDING_FLIGHT` 50 turns,
  `SPELL_FLIGHT` 15 turns, i.e. "30 fps") is one valid choice; 30 fps is a reasonable target since the original's
  own flyby clock assumes 8-24 fps and clamps (cheat.md "Level 7 RC, live"), so nothing in the exe pins a rate.
- **Landing turn depends on that rate (spell confirmed, building consistent).** The discovery waits 82 turns
  (`+0x7A`) unless the cinematic's flight gets to the button first and cuts it to 1:
  - spell run: discovery cloned at turn 1715, cinematic started 1721 (6-turn `+0x7F` hide), arrival stage at 1734,
    the discovery granted and deleted at **1746** (31 turns, not 82): the cut works for the spell path.
  - building run: cloned at 291, cinematic 297-407 at 12 fps; the discovery was granted and deleted at **373 =
    291 + 82**, while the flight only reached the button around turn 397. At 12 fps the building cinematic is
    slower than the 82-turn fallback, so the reward landed before the flight arrived. At 30 fps it would arrive
    around turn 46 and the cut would apply (whether the building path's cut through `0x988AE3` really works was not
    checked, since this run was too slow to reach it in time).
  For ours (lockstep, turn-based): landing at start + flight turns is right as long as flight turns + 6 < 82;
  keep the 82-turn cap as the fallback (both of ours are well under it).
- **"Panel kept open 4 more turns" does not happen in normal play.** The end of either cinematic sets `0x98F74C` =
  4 (seen at the last building frame, turn 406), and it then **stays 4** for the rest of the session (still 4 at
  turn 2405, through the next cinematic). It is only counted down by `process_rddata` during recorded-command
  playback (functions.tsv `0x4b3920`). So nothing visible follows the cinematic in a live game: drop that item from
  ours (or tie it to replay playback, if we ever have it).
- **Out-of-view start = the minimap's centre, confirmed live** both times (the camera was away from the vault):
  the cinematic's start point (struct `+0/+2`) was (100, 96) at 1280x960 and (125, 120) at 1600x1200 - the centre
  of the minimap widget in the top-left corner at those sizes. Matches the corrected functions.tsv `0x481900` row,
  not the "middle of the side panel" in our current text.
- Side observation: in the building run a screenshot taken during stage 2 (about turn 325) already showed the
  Build tab selected with the warrior hut tile, i.e. the side panel switched before stage 4 (unverified which call
  does it; the static trace puts it at stage 4).

| Run | Cinematic | Frame steps | Turns | Wall time | fps | frames/turn |
|---|---|---|---|---|---|---|
| 1, 1280x960 | building (warrior hut, level 1 vault) | 126 | 109 (297-406) | 10.5 s | 12.0 | 1.16 |
| 1 | sparkle burst with it | 24 | 19 | 1.8 s | 13.0 | 1.26 |
| 2, 1600x1200 | spell (level 1's Lightning discovery) | 39 | 25 (1721-1746) | 2.1 s | 18.5 | 1.56 |
| 2 | sparkle burst with it | 24 | 15 | 1.25 s | 19.2 | 1.60 |

Building stage frames seen: stage 1 to 19, stage 2 to 23, stage 3 to 31, stage 4 counted 1-41 then jumped to 91
and ran to 101 (the "all faces flying, end about 10 frames later" exit), matching the init's (2,18) (4,22) (5,30)
(6,100) table. Spell: stage 1 one frame, stage 2 (13 frames to the centre) turns 1721-1730, stage 3 (4 frames)
1730-1734, stage 4 from 1734, ended at frame 161 at 1747.

## Evidence
- Level 1 via `set_star_map_level.py 1`. Discoveries started without playing, by firing the level's own dormant
  discovery triggers (`+0x6D` bit 2): #1839 (vault, targets #1838: building, reward 7 = warrior hut) and #1821
  (targets #1820: spell kind 11, reward 3). Each clone appeared with `+0x7A` = 82, `+0x7F` = 6, its glow deleted
  6 turns later as the cinematic started, exactly as functions.tsv `0x4facf0` says.
- New read-only logger `scripts/watch_cinematic_rate.py`: samples every ~1 ms the three cinematic structs
  (building 0x986BA0, spell 0x98C5A8, swirl/burst 0x988A88; live byte `+0xE`, stage index `+0xF`, frame-in-stage
  `+0x4`, start/current point `+0/+2`) with the turn 0x89D188 and 0x98F74C. Struct layout read from 0x4839F0
  (`+0x4` frame, `+0xF` stage index, `+0x11` stage count, `+0x13` advance flag, stage table `+0x15` + 4*i: kind
  byte, duration word at `+0x17`) and the live bytes from 0x480EA0 (0x986BAE, 0x98C5B6, 0x988A96).
  `scripts/watch_discovery.py` logged the discovery countdowns. Raw logs: `live/cine1.log`, `live/cine2.log`,
  `live/disc1.log`, `live/disc2.log` in the session scratchpad.
- The rig's frame rate (software-rendered Wine/Xvfb) is low, 12-19 fps; a real machine of the time would differ.
  That is the point: the count is per frame.
- Not checked live: sound 0xCE's stop (audio is disabled in the rig), the burst trails and heading, the mana
  swirl (0x4815A0).

## Port to open-populous (later)
- rev/worship.md "Discovery cinematic: the reward flies to the panel": add "Checked live 2026-12-15: the stage
  counters step once per drawn frame (1.16 and 1.56 frames a turn in two runs); the out-of-view start is the
  minimap's centre; the spell flight's arrival cuts the 82-turn countdown (granted 31 turns after the clone); a
  building run at 12 fps was slower than 82 turns and the reward landed at 82, before the flight arrived; 0x98F74C
  = 4 at the end is never counted down outside recorded-command playback, so there is no visible 4-turn panel
  hold in play." Replace "the centre of a panel widget rectangle (which one is not traced)" with "the centre of the
  minimap".
- specs/worship.md "Pyramids of knowledge": replace "[ours: the exe counts drawn frames, taken at a guessed 30 a
  second]" by "[exe: drawn frames, no fixed rate - confirmed live; ours plays them at 30 a second]"; replace
  "(the middle of the side panel when the vault is out of view)" by "(the minimap's centre when the vault is out of
  view) [exe, live]"; remove "the panel kept open 4 more turns after" from the not-done list.
- todo/worship.md: in the "Discovery cinematic leftovers" item remove the `[spec]` frame-rate check (keep 30/s,
  answered), remove "the panel kept open 4 more turns" (not in normal play), and change "the fallback start when
  the vault is out of view" to "start from the minimap's centre when the vault is out of view (ours: middle of
  the side panel)".

## Catalog rows (coordinator merges)
functions.tsv, append to existing rows:
- `0x4839f0`: "2026-12-15 live: stage counter +0x4 / index +0xF step once per drawn frame (1.16-1.56 a turn
  seen); at 12 fps the building flight arrives after the 82-turn grant."
- `0x484320`: "2026-12-15 live: arrival cut confirmed, discovery granted 31 turns after its clone."
- `0x481900`: "2026-12-15 live: out-of-view start (100,96) at 1280x960, (125,120) at 1600x1200 = minimap centre."
- `0x4b3920`: "2026-12-15 live: 0x98F74C stays 4 after a discovery cinematic in normal play (only playback counts it
  down)."
Script added: `scripts/watch_cinematic_rate.py`.
