# Reincarnation off: does the tribe die with its shaman?
Source: open-populous docs/todo/ai.md:16 ("A tribe with reincarnation off loses every person with its shaman
(outcome.md "Automatic elimination"): which routine does it, does it also follow a multiplayer tribe out of lives,
and what happens to those inside buildings?")
Status: answered (static, plus a re-read of the existing level-1 log). **There is no such routine: the premise is
wrong.** The level-1 "measurement" behind it was a single Lightning strike that carbonized all 7 red people.

## Answer
### What a shaman's death does when reincarnation is off
Death handler (person state 3, `0x4D5CF0`), shaman branch only (`+0x2B == 7`):
```text
make_spirit = true
if tribe+0x93D bit 0x10000 (reincarnation OFF):                 make_spirit = false
if multiplayer (0x89C661 bit 0x8) and lives = tribe+0xC5B != 0:
    lives -= 1                                                  # also when reincarnation is already off
    if lives == 0 and reincarnation still on:
        sink the site's pillars (pillar-op queue 0x892443 + effect 7/0x4D, one stone at a time)
        0x44FF80(tribe+0x911, -1, 0)                            # same site call as SET_REINCARNATION OFF
        tribe+0x93D |= 0x10000                                  # reincarnation off for good
        make_spirit = false
if make_spirit: spirit controller 10/0xC (see reincarnation-timing-flag20.md)
then, always: mana loss/gain (0x4D5FE0), death messages, kill stats, person teardown (0x4D4B50)
```
Nothing else. No code reads the "reincarnation off" bit to kill, damage or re-state the tribe's other people.
Its only readers (exhaustive grep of `+0x93F` bit 0x1 / `0x89DB07`, and of `+0x93D` / `+0x2C` from the site
sub-struct `tribe+0x911`):
- `0x4D5D31`, `0x4D5D88`: the death handler above (no spirit).
- `0x4D5EC7`: gates the "your shaman died" advisor message 0x251 (tribe 0 only).
- `0x41B8E7`: elimination cleanup `0x41B8B0` skips the pillar sink if it already happened.
- `0x41CD37`: `GIVE_UP_AND_SULK`'s regroup target (`0x41CC20`): with no shaman and no reincarnation there is no
  site to fall back on, so no order is given.
- `0x433BD2`: the shaman's rebuild-the-site task (order kind 18) refuses.
- `0x4781FC`: a per-tribe sweep in an unidentified game mode (`0x4781D0`), sinks the pillars too.

So with reincarnation off the tribe simply plays on without a shaman. Its other people keep living, working and
fighting. It loses only when its last person dies (below).

### When a tribe is out (`0x418E30`, every 16 turns)
Runs when `turn & 15 == 0` and turn > 16, not every turn. The count is `tribe+0x91D` = live persons. It is rebuilt
every turn by `0x4ECAC0` from the global unit list: every class-1 unit of the tribe except wildmen, Angels of Death
and ghosts. People inside buildings and in vehicles are still units, so they count. Spirits (class 10) do not.
Buildings play no part (the old functions.tsv note "building count via 0x89E74A" is wrong: that address is tribe 1's
`+0x91D`).
```text
every 16 turns:
  for each active tribe already out (+0x949 != 0, < 96): +0x949 += 16          # defeat timer, max 97
  single player:
    if local tribe already out: stop
    local tribe: persons == 0                -> lost
                 +0x93D bit 0x20000 (TRIGGER_LEVEL_LOST) -> every own person takes damage = its life
                     (shield ignored, +0x14 bits 0x8000/0x80000 cleared), then lost
    opponents 1..num_tribes-1: persons == 0 and not yet out -> out (+0x949 = 1), cleanup 0x41B8B0
    all opponents out, or local +0x93D bit 0x40000 (TRIGGER_LEVEL_WON) -> won
  multiplayer: any active tribe with persons == 0 -> out (+0x949 = 1, 0x41B8B0; if local: lost, whole map
      revealed); then alliance check over the survivors (0x9608B6 masks) -> won
```
Cleanup `0x41B8B0` (when a tribe goes out): sinks its pillars (unless already sunk), puts its buildings on the fast
decay clock, sets its Angels of Death to life 2, and deletes its shaman spirit (10/0xC with `+0x75 == 7`). So a tribe
whose last unit is a dead shaman waiting to come back goes out at the next 16-turn check, and she never comes back.

### Multiplayer tribe out of lives
The same as reincarnation off, nothing more. On the death that brings the lives counter to 0 there is no spirit,
reincarnation goes off for good and the pillars sink. The rest of the tribe plays on until its last person dies.
Lives: `tribe+0xC5B` = the multiplayer lives option (`0x89BC60`, frontend choices 0/1/4/10, written per tribe by
`level_process_hdr_1` 0x486240 when option bit `0x89BC61` & 0x20 is set, else 0). 0 = unlimited: the decrement is
skipped. With L lives the shaman comes back L - 1 times: the L-th death gives no spirit.

### People inside buildings and vehicles
Not affected, because nothing kills the tribe. Only two routines kill a whole tribe at once, and neither is
triggered by a shaman's death:
- TRIGGER_LEVEL_LOST (local tribe only, above).
- `0x4996B0` (Ghidra "clear_tribe_commands", really "remove a tribe": called from `process_tribe_cmd` 0x43EABC and
  0x4454D8/0x445544, multiplayer player leaving, unverified). For another tribe it gives every person damage equal
  to its life (shield ignored) and marks the tribe inactive (`+0xC20 = 0`). For the local tribe it only sets
  `0x89C661` bit 0x800000.

Both walk the tribe's person list (`+0x881`), which `0x4ECAC0` builds from all its class-1 units, housed ones
included. The housed state (21) lacks flag 0x1 in the per-state table `0x5A6F79`, so the life step still runs for
them. They die where they are, inside (static; not checked live).

### What the level-1 run really showed
`mesurements/ai_level1.log`: all 7 red people (5 braves, 1 warrior, the shaman, standing together around
(2100-2500, 7200-7600)) went from state 10/19 to **person state 44 (lightning-carbonized)** on the same turn,
26 122. That state is set only by `process_lightning_bolt`. Their sub-state then rose by 1 each turn, and at sub 18 all
7 entered state 3 on turn 26 139. The "braves 10 cells away" were thrown there by the strike, as state 44 does (up
to ~190 units a turn). Red had no one else, so it went out and the level was won. That run says nothing about the
shaman taking her tribe with her.

## Evidence
- Static, this session: `0x4D5CF0` (whole shaman branch), `0x4D5FE0`, `0x4D4B50`, `0x48DC26`, `0x418E30` (whole),
  `0x41B8B0` (existing row), `0x4ECAC0` (recount), `0x4996B0`, `0x49A1C0`/`0x49A1F0` (opcode cases 0x8E/0x8D =
  1170/1169), `0x486240`, `0x4D43A0`, the per-state flag table `0x5A6F79`, every reader of `+0x93F`/`0x89DB07`, and
  the callers of the person-damage routine `0x4DA080` (12 calls; none tied to a shaman's death).
- **Correction to functions.tsv `0x48DC26`**: ON and OFF are swapped there. Token 0x3FE is `ON` (1022, ai-scripts.md)
  and clears `+0x93D` bit 0x10000. 0x3FF is `OFF` (1023): it sets the bit and calls `0x44FF80(site, -1, 0)`. So bit
  0x10000 (= byte `+0x93F` bit 0x1) means "reincarnation OFF". This fits the death handler and rev/people.md's
  "+0x93F bit 0x1".
- The level-1 log lines are at `mesurements/ai_level1.log` 7117-7249.
- Unverified: whether housed people and vehicle passengers get their per-turn update while inside (the static case
  says yes for state 21). What `0x4781D0`'s game mode is.
- Live check worth doing: on a level with `SET_REINCARNATION OFF` for an opponent, kill only its shaman
  (`kill_units.py T 7`). Expected: its other people live on, and the tribe goes out only after the last of them dies,
  at a turn that is a multiple of 16.

## Port to open-populous (later)
- specs/outcome.md "Automatic elimination": replace the paragraph "A tribe whose reincarnation is off loses every
  person the turn its shaman dies (`GameMap::die_with_shaman`)... People inside a building die where it stands
  [ours]" with: "A tribe whose reincarnation is off (or a multiplayer tribe out of lives) only stops getting its
  shaman back. Its other people play on, and it is out when its last person dies. The level-1 run that suggested
  otherwise was one Lightning strike that carbonized all 7 red people." Also add the 16-turn cadence and the
  persons-only count (housed and vehicle passengers count, buildings do not, spirits do not). Add that a tribe left
  with only a dead shaman waiting to come back is out at the next check and her spirit is removed.
- rev/ai.md "Level 1, live: when red trains, and what the bridge really triggers": correct the bullet "Killing red's
  shaman ends the level at once...": all 7 red people were in the strike (person state 44 on turn 26 122, state 3
  on 26 139). The level ended because red had no one left.
- rev/people.md "Shaman reincarnation timing": add the lives rule (L lives = L - 1 rebirths, 0 = unlimited) and
  that reincarnation off kills no one.
- todo/ai.md:16: remove the [spec] item. New implementation items:
  - `GameMap::die_with_shaman` has no original counterpart. Remove it: a tribe whose reincarnation is off (or that is
    out of lives) keeps its people when the shaman dies.
  - Elimination is checked every 16 turns (turn % 16 == 0, after turn 16), not every tick. A tribe is out when it
    has no living person (housed and vehicle passengers count, buildings do not). Going out removes its shaman's
    pending spirit.

## Catalog rows (coordinator merges)
functions.tsv (corrections / additions):
```
0x48dc26	set_reincarnation_handler	units	traced	CORRECTION: token 0x3FE = ON (1022) clears tribe+0x93D bit 0x10000; 0x3FF = OFF (1023) sets it and calls 0x44FF80(tribe+0x911,-1,0). Bit 0x10000 (= byte +0x93F bit 0x1) = reincarnation OFF, read by the death handler 0x4D5CF0 (no spirit).
0x418e30	-	units	traced	Tribe-out / level-end check, every 16 turns (turn&15==0, turn>16). Count = tribe+0x91D live persons (0x89E74A is tribe 1's +0x91D, not a building count). SP: local out at 0 persons, or +0x93D bit 0x20000 (TRIGGER_LEVEL_LOST: every own person damaged by its own life, shield ignored); opponent with 0 persons -> +0x949=1 + 0x41B8B0; won when all opponents out or local +0x93D bit 0x40000 (TRIGGER_LEVEL_WON). MP (0x89C661 bit 0x8): any active tribe at 0 persons out (local: lost, map revealed 0x450610(1,0)), then alliance check. +0x949 then +16 per run up to 97.
0x4996b0	clear_tribe_commands	other	traced	Really "remove a tribe" (callers process_tribe_cmd 0x43EABC, 0x4454D8, 0x445544; multiplayer player leaving, unverified): other tribe -> every person (+0x881) damaged by its own life (0x4DA080, shield ignored, +0x14 bits 0x8000/0x80000 cleared), +0xC20=0 (inactive); local tribe -> 0x89C661 bit 0x800000; clears its command slots (0x89D18C + tribe*15).
0x49a1f0	-	other	traced	TRIGGER_LEVEL_LOST (opcode 1169, case 0x8D): local tribe +0x93D |= 0x20000, read by 0x418E30.
0x49a1c0	-	other	traced	TRIGGER_LEVEL_WON (opcode 1170, case 0x8E): local tribe +0x93D |= 0x40000, read by 0x418E30.
0x4d5cf0	-	units	traced	Death, shaman branch: no spirit if +0x93D bit 0x10000 (reincarnation off); multiplayer lives +0xC5B decremented on each shaman death if nonzero (even with reincarnation off); reaching 0 (reincarnation still on) sinks the pillars (queue 0x892443 + effect 7/0x4D), calls 0x44FF80(site,-1,0), sets +0x93D bit 0x10000, no spirit. Never kills the rest of the tribe.
0x486240	level_process_hdr_1	other	traced	Also: per tribe, lives +0xC5B = (0x89BC61 bit 0x20) ? 0x89BC60 (frontend 0/1/4/10) : 0; header flag byte 0x89B7A3 bits 0x1/0x4/0x8 rewritten from 0x89BC61 bits 0x1/0x40/0x80.
0x4ecac0	init_tribe_struct	other	traced	Every turn: tribe+0x91D = count of the tribe's class-1 units in the global list except wildmen (type 1), angels (type 8) and ghosts (+0x11 bit 0x8, counted in +0x9ED); housed and vehicle people included; +0x89D = the shaman found; +0x881 person list rebuilt.
0x4f1b90	-	units	traced	START_REINC_NOW (opcode 1203, case 0xAF, always tribe 0): clears +0x93D bit 0x10000 (reincarnation on), then process_tribe_1 (rebuild-site order).
```
