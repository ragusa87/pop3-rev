# Shaman reincarnation: delay formula and level flag 0x20
Source: open-populous docs/todo/units.md:33 ("Shaman reincarnation: one measured death only... Measure again with a
high and a low mana income and population, and from a drowning spot (332 is derived from the trace, never
measured); find what level flag 0x20 ("no reincarnation time") does, no reader found yet.")
Status: answered statically. Flag 0x20 has no reader in the game exe. The delay is a fixed chain of constants.
The live measurements are still to do (exact predictions below).

## Answer
### Level flag 0x20: no effect in the game
The header flag byte is file byte 98, kept at `0x89B7A3` (header buffer `0x89B741` + 0x62). At level start it is
passed as the 3rd argument of `load_level` (`0x42B230`, through `load_level_3` 0x42B590 from 0x410DAB, 0x43ED65,
0x458428, 0x485A86, 0x4B1ECA). There it is copied to the save-state byte `0x96EAD2`. Every reader of the flag:
```text
0x42B286  load_level arg   & 0x01  -> fog requested (level_flags 0x895DA8 bit 0x2)
0x42B494  load_level arg   & 0x02  -> shaman omni
0x426F60/70, 0x442BCA/DA  0x89B7A3 / 0x96EAD2 & 0x01, & 0x02 (savegame / load_level_rddata, same two bits)
0x42B50A  0x89B7A3 & 0x08 (gates the site intro 0x41C140)
0x479FC3, 0x4C507B, 0x4C50AD  0x89B7A3 & 0x04
writers: level_process_hdr_1 0x4862CC-0x48630C (bits 0x1/0x4/0x8 from the multiplayer options 0x89BC61),
         debug menu 0x443820/0x4438A0/0x443910 (0x96EAD2 bits 0x1/0x2)
```
Nothing reads bit 0x20, directly or through a copy. The only copies (`0x96EAD2`, savegame) are themselves read only
for 0x1/0x2. The flag belongs to the level editor alone ("[editor]" in level-format.md). One hint of what it was
meant for (unverified): in spirit sub-state 4 the shaman branch reloads the 300-turn timer with the same value
(`0x502CE9` and again `0x502CFD` for `+0x75 == 7`). That looks like a shaman-only delay hook, but the exe writes the
same constant there.

### The delay (spirit controller 10/0xC, state 12, sub-states at `0x5029D0`)
```text
turn D     life <= 0 seen by the life step (0x4D43A0) -> person state 3 (ENTER 0x4D5C70: death voice, life 0)
turn D+1   state 3 per turn = death handler 0x4D5CF0 -> spirit created (0x502910), state 12, first sub-state tick
spirit start sub-state: 3 if the dead person is a wildman, or if drowning_check 0x4EEFF0 says "drowning"
    for the body at that moment (in water, not on a deck/land pixel); else 0
sub-state timers (ticks, loaded on entry, constant):
    0: 4      1: 128 (on the ground)    2: 3     3: 32 (climbs +40 height a tick)    4: 300 (hidden)
sub-state 4, at 5 ticks left: shaman spirit, tribe has no shaman (+0x89D == 0) and persons (+0x91D) != 0
    -> levelling effect 7/8 at the site (tribe+0x911)
sub-state 5 (next tick): shaman spirit, tribe still has no shaman -> new shaman (type 7) at the site anchor
    tribe+0x911 (0x4DA0F0, sparkle 7/9), sound 0x6B for the local tribe; spirit deleted
    (tribe already has a shaman -> spirit deleted, no rebirth)
spirit ticks before rebirth = 4+128+3+32+300 = 467 (land)   |   32+300 = 332 (drowning start)
rebirth tick = the 468th (land) / 333rd (drowned) spirit tick
```
Measured once (level 1, on land): life poked to 0 at turn 18 366, reborn at 18 834 = 468 turns. That fits:
death state + 467 spirit ticks, the rebirth tick included. From a drowning spot the prediction is **333 turns**
after the death state (death state + 332), not 332. A drowned shaman also spends the drowning state first (person
state 2, a fixed 16-turn sink before life hits 0, rev/people.md "Drowning"). So from going under to rebirth it is
about 16 + 1 + 333 ≈ 350 turns (the ±1 depends on the poke/step order).

### What mana, population and drowning change
- **Mana / mana income:** nothing. The only mana code on a shaman's death is `0x4D5FE0`. Her tribe loses
  `mana × [0x5AA4E8] / 256`, and the killer's tribe, if another tribe, gains `mana × [0x5AA4EC] / 256`. The mana
  used is `+0x959` + `0x41AE60(tribe)` for the local human, `+0x94D` otherwise. The spirit never reads mana.
- **Population:** does not change the length. Population is read in two places. The levelling effect 5 ticks before
  the rebirth needs at least one living person in the tribe. And the tribe-out check (`0x418E30`, every 16 turns)
  takes the tribe out when it has no person. Its cleanup deletes the shaman spirit, so **a shaman who was the last
  person is never reborn**: the tribe is out within 16 turns of her death.
- **Drowning:** starts the spirit at sub-state 3 (skips 4+128+3 = 135 ticks): 332 instead of 467.
- **Other:** reincarnation off (`+0x93D` bit 0x10000) or multiplayer lives running out: no spirit at all (see
  no-reincarnation-elimination.md). Another shaman already in the tribe at sub-state 5: no rebirth. The level flag
  0x20: nothing.

### What a live session should measure (exact predictions)
1. Land death, high vs low mana (poke the tribe's mana, `+0x94D`/`+0x959`): rebirth 468 turns after the life poke in
   both cases.
2. Land death, large vs small population (e.g. 30 people vs 2): 468 in both cases.
3. Drowning-spot death (poke life to 0 while she stands in shallow water, or let her drown): spirit `+0x2D` starts at
   3. Rebirth 333 turns after the death state (watch person state 3 → spirit 10/0xC `+0x2D`, then the new type-7
   unit).
4. Shaman as the last person (kill all the others first): tribe out at the next turn divisible by 16, spirit gone,
   no rebirth.
5. A level with flag 0x20 set (none shipped; set byte 98 bit 0x20 of a copied header, or poke `0x89B7A3` |= 0x20 before
   load): 468 as usual.
Tools: `livemem.py` watch on the spirit's `+0x2C/+0x2D/+0x6E` (timer) and `+0x41`. `kill_units.py T 7` for the poke.

## Evidence
- Static, this session: `0x5029D0` all sub-states (timers at 0x5029F9 = 4, 0x502A87 = 0x80, 0x502AF4 = 3,
  0x502BAD = 0x20, 0x502CE9/0x502CFD = 0x12C; levelling at 0x502D03-0x502D51; rebirth 0x502D7E-0x502E5B),
  `0x502910` (start sub-state, `+0x75` = 7 shaman / 1 other, `+0x74` type, `+0x68` tribe), `0x4D5CF0`, `0x4D5C70`, the
  generic person ENTER `0x4D28F8` (`+0x2D` = 0, so the death handler runs on the first state-3 tick), `0x4D5FE0`,
  `0x418E30`, every reader of `0x89B7A3`/`0x96EAD0-3` and of the `0x89B741` header buffer at +0x62.
- This agrees with the 2026-12-08 trace (rev/people.md, controller_states.csv 12), with two refinements: the
  drowned figure is 333 turns from the death state (332 spirit ticks), and the last-person rule. Also confirms
  trace-backlog's "no reader" note for flag 0x20 independently.
- Unverified: the ±1 turn order of life step vs. poke, and 4/5 above, until measured live.

## Port to open-populous (later)
- rev/people.md "Shaman reincarnation timing": replace "The delay is fixed: 467 turns (39 s) after death, 332 (28 s)
  from a drowning spot" with the tick chain above. Land: rebirth on the 468th turn after the death state (467 spirit
  ticks, measured). Drowning spot: 333 (332 ticks, predicted). Mana and population do not change it, but a shaman who
  was her tribe's last person is never reborn (the tribe goes out within 16 turns and her spirit is deleted). The
  levelling needs at least one living person. Replace "Level flag 0x20 ("no reincarnation time") has no reader
  found" with "Level flag 0x20 is never read by the game (editor-only); bits read are 0x1, 0x2, 0x4, 0x8".
- specs/level-format.md level flags table: 0x20 "no reincarnation time [editor], no effect in the game (no reader)".
- todo/units.md:33 [spec] item: replace with a plain live-check item (not [spec]): "Shaman reincarnation, live: drowning
  spot (expect 333 turns from the death state), high/low mana and population (expect 468 regardless), last person
  (expect no rebirth, tribe out at the next 16-turn check)."
- todo/level-data.md "Level flags": 0x20 confirmed unused by the original. Nothing to implement.

## Catalog rows (coordinator merges)
functions.tsv:
```
0x5029d0	-	sprites_anim	verified	Add: timers loaded on sub-state entry (4/128/3/32/300 at 0x5029F9/0x502A87/0x502AF4/0x502BAD/0x502CE9); sub-state 4 reloads 300 again for a shaman spirit (0x502CFD, same value, vestigial shaman-only hook); rebirth on the 468th spirit tick (land) / 333rd (drowned start); no mana, population or level-flag input (population only gates the levelling effect at 5 ticks left).
0x42b230	load_level	other	traced	3rd argument = header flag byte 98 (0x89B7A3): copied to 0x96EAD2; only bits 0x1 (fog) and 0x2 (omni) are read; bit 0x20 ("no reincarnation time") has no reader anywhere in the exe.
0x4d5fe0	-	units	traced	Shaman death mana: tribe loses mana*[0x5AA4E8]/256 (mana = +0x959 + 0x41AE60(tribe) for the local human, else +0x94D); a different killer tribe (+0xB0) gains mana*[0x5AA4EC]/256 (if 0x5AA4EC != 0); soul swirl 0x481DA0 / 0x482070 cinematics.
```
