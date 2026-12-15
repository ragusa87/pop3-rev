# Shaman reincarnation time, live: land deaths at two populations, a drowning, and the last person
Source: open-populous docs/todo/units.md:33 ("Shaman reincarnation: one measured death only (level 1, killed on
land). Measure again with a high and a low mana income and population, and from a drowning spot (332 is derived from
the trace, never measured); find what level flag 0x20 does")
Status: answered for population, drowning and the last-person case (all match the static predictions exactly); mana
not varied (see below); flag 0x20 not tested live (static: no reader, docs/pending/reincarnation-timing-flag20.md)

## Answer
All turns are the level's own counter (12 a second). "Death" = the turn the shaman is first seen in person state 3.

| Run | Conditions | Death (state 3) | Spirit created / start sub-state | Reborn (new shaman at the site) | Death -> rebirth |
|---|---|---|---|---|---|
| A | land, tribe 20 persons | 16679 | 16680 / 0 | 17147 | **468** |
| B | land, 20 persons, a second time | 17522 | 17523 / 0 | 17990 | **468** |
| C | land, **1 other person** left (a single brave) | 18364 | 18365 / 0 | 18832 | **468** |
| D | **drowned** (blown into open sea) | 19563 | 19564 / **3** | 19896 | **333** |
| E | land, **she was the last person** | 20248 | 20249 / 0 | never: spirit deleted at 20256 | - |

- **Land: 468 turns from the death state to the rebirth, every time** (and the earlier 2026-12-08 measurement was
  468 too). Population does not change it (20 vs 1 other person). Spirit sub-state lengths seen in run A: 0 from
  16680, 1 from 16683 (128), 2 from 16811 (3), 3 from 16814 (32, climbing +40 height a turn), 4 from 16846 (300),
  5 at 17146, new shaman at 17147: 4 + 128 + 3 + 32 + 300 = 467 spirit ticks + the death turn.
- **Drowning: 333 turns from the death state** (the static prediction, not 332). The spirit starts directly in
  sub-state 3 (first height 40, +40 a turn). Before that the shaman sinks in person state 2 for 16 turns (state 2 at
  19547, height -16 a turn to -256, state 3 at 19563), so **from going under to rebirth: 349 turns**.
- **Last person: never reborn.** With every other tribe member killed first (persons 1), her death left persons 0;
  the spirit was deleted 7 turns later at turn **20256 = 16 x 1266**, the next turn divisible by 16 (the tribe-out
  check), and all the tribe's buildings disappeared with it. No rebirth, as predicted.
- **Mana: not varied, and not variable this way for a human.** The human tribe's stored mana is the sum of the
  per-spell poured values (`+0x959` = `+0x969 + 4*spell`, cheat.md "Mana income cadence"); it was 0 in every run
  (all spells at full charge on this save). A poke of `+0x959` to 400 000 was reset to 0 by the game within 3 turns
  (it is recomputed each turn), so no high-mana run was possible without first emptying spell charges. Statically
  the spirit never reads mana (reincarnation-timing-flag20.md); 468 at zero mana agrees with the earlier run.
- **Drowning needs open water.** A first push left her standing at height 0-1 on a sea cell right next to the beach
  (cells at height 0 but in the walkable shore quarters, cheat.md "Sea quarters are walkable"): no drowning, idle
  (19/8) for 500+ turns. Only a second push 3 cells further out (cell 15.7, 106.3) started the drowning state 2.

## Evidence
- Save "3" (level 1, reincarnation on), continuing after the training and formation runs.
- New read-only logger `scripts/watch_reincarnation.py 0`: per turn the shaman pointer `tribe+0x89D` (0x89DA65), the
  shaman's id/type/state/life/flags/cell/height, every shaman spirit (class 10 type 12 with `+0x75` == 7 and
  `+0x68` == tribe: state/sub-state/height) and `tribe+0x91D` persons, `+0x94D`, `+0x959`. Raw log:
  `mesurements/reincarnation_level1.log`.
- Kills by `scripts/kill_units.py` (life `+0x6E` = 0; state 3 the next turn). Run C: all warriors and 10 of 11
  braves killed first (persons 2). Run E: every non-shaman killed (persons 1). Drowning: a blow written into the
  shaman (`+0x49` = 190, `+0x4B` = 120, `+0xC` |= 0x82000), the cheat.md "Drowning splash" recipe.
- The "shaman was killed" dialog paused the counter only on the first death of the session (closed by clicking
  OK at window (232,180)); it does not change turn counts.
- Flag 0x20: no shipped level has it; not set by poke this session (out of time).

## Port to open-populous (later)
- rev/units.md (or wherever "Shaman reincarnation" lives): replace "one measured death" with: "Measured live
  (2026-12-15, level 1): 468 turns from the death state to the rebirth on land, three times, with 20 or 1 other
  person in the tribe; 333 turns after a drowning (spirit starts at sub-state 3; 349 turns from going under); a
  shaman who was the last person is never reborn (spirit deleted at the next turn divisible by 16, tribe out)."
- todo/units.md: remove the `[spec]` item at :33 (mana: not read by the spirit, static; flag 0x20: no reader,
  static). If ours differs, add: "[ ] Shaman reincarnation: 468 turns on land, 333 from a drowning death (spirit
  starts climbing at once), none when she was the tribe's last person."

## Catalog rows (coordinator merges)
controller_states.csv, state 12 (spirit) row: append "2026-12-15 live: land 468 (x3, population 20 or 1), drowned
333 (start sub-state 3), last person: deleted at the next turn %16 == 0, no rebirth."
Script added: `scripts/watch_reincarnation.py`.
