# Training huts: one at a time or five together, and the 100-turn spacing
Source: open-populous docs/todo/buildings.md:118 ("Training huts (the code: 5 slots, admission every 16 turns, all
trained at once): one at a time or five together in play, and the 100-turn spacing the store rule cannot give")
Status: partly answered. The 100-turn spacing is explained, and so is the 1 752-turn gap (it was the player's own
clicking). In play a second trainee waits at the door until the first one comes out, but the code, re-read, still
allows 5 inside and converts them together. Which admission test blocks the second one has to be caught live
(recipe below).

## Answer
### What the measurements show (re-read of the existing logs)
`mesurements/train_level1.log` (blue, human, fresh warrior hut, 2026-12-04) logs the building's `stock` field,
which is **+0x96, the training cost** (`scripts/watch_live.py`), plus every person's state/sub-state:

| trainee | ordered (10/1) | queued (10/3) | admitted (10/6) | inside (10/12) | cost set | out | inside -> out |
|---|---|---|---|---|---|---|---|
| #1809 | 10 980 | - (went straight in) | - | 11 012 | 3500 @ 11 012 | 11 077 | 65 |
| #1536 | 12 739 | - (straight in) | - | 12 761 | 3500 @ 12 761 | 12 829 | 68 |
| #1542 | 12 818 | 12 820 | 12 841 | 12 861 | 3500 @ 12 861 | 12 929 | 68 |
| #1603 | 12 858 | 12 860 | 12 941 | 12 961 | 3500 @ 12 961 | 13 029 | 68 |
| next ones | | | | | 4375 @ 13 061 / 13 163 / 13 263 / 13 360 | 13 129 / 13 229 / 13 329 / 13 425 | 68 / 66 / 66 / 65 |

- **The 1 752-turn gap between the first two warriors is the player's**: the second brave was only ordered at
  turn 12 739. It is not a mana effect.
- **One at a time in play**: the cost is always one trainee's (3500, then 4375 once the tribe has 4-7
  warriors, the 125 % band), never 7000+. Each next brave was ordered while the previous one trained. It queued
  (sub 3 at the door point, from 12 820 and from 12 860) and was **admitted exactly 12 turns after the one inside
  came out** (12 829 -> 12 841, 12 929 -> 12 941). 12 turns is the admission gate set when someone leaves
  (`remove_person_from_hut` 0x40778C). With one inside and the 16-turn admission gate long gone, the head of
  the queue was not admitted. Run 1 (ai.md: 4 braves sent together, out at 16 169 / 16 269 / 16 369 / 16 469)
  shows the same thing.
- **The 100-turn spacing** is one cycle with one trainee at a time:
  `12 (leave gate) + ~20 (admitted head walks from the door point inside: 10/6 -> 10/12) + ~66-68 (store fill)
  = ~100`.
- **The fill time, 65-68 turns**, matches the store rule with both passes on every income turn: a human gets
  `min(share, cost/32)` from pass 1 and again from pass 2 when no spell is charging, so up to `2 × cost/32` per
  income turn (every 4 turns). That is 16-17 income turns, about 64-68 turns, **whatever the cost** (3500 or 4375
  give the same time, as measured), as long as the income covers it. The store rule does give the spacing once
  admission is one at a time. The computer (pass 1 only, CP cost 1000, cap 31) gets 33 income turns = 132
  turns: the measured 130 (ai.md).

### What the code says (re-read 2026-12-15)
- **Capacity 5**: the training building types 5-8 have slots (type +0x20) = 5 (byte 0x5A745C for type 7, the same
  in POPTB.EXE; no `constant.dat` entry writes it; no code writes the table). Every capacity test reads that byte:
  the queue decision in sub 1 (0x4349E3), the head's admission in sub 3 (0x434AC1), walking in, sub 4/5 (0x434BCC),
  and `enter_building` (0x4071A5).
- **Admission (sub 3, 0x434AB6)**: `inside (+0xA6) < slots` and `gate +0xAB == 0` and `head +0xA2 == me` and
  `walk speed +0x5F == 0`. Admitted: sub 6, gate = 16. The queue rebuild runs at once (0x4350F2) and unlinks the
  admitted person, since only sub-3 people stay listed (0x409580).
- **The newcomer's choice (sub 1, 0x4349C5)**: it queues if `head != 0` or `inside >= slots` or
  `entering +0xAD >= slots`. Otherwise it walks straight in. #1542 and #1603 queued with one inside, so one of
  these tests was true. With slots 5 that means a non-empty queue, or a stuck +0xAD.
- **Conversion (0x405B80)**: when `stored >= cost`, every occupant not already of the output type within the
  first `slots` occupant words is converted on the same turn (n = points / CONV_out, the `alloc_unit` loop at
  0x40611B). So 5 inside would come out together, at cost × 5 (× band).
- **What the cost uses**: on entry, `n = 0x408D20(building) / CONV_out` (0x40734E). 0x408D20 returns the summed
  CONV points, not a bool as its functions.tsv row says. Every 16 turns it is recomputed with the same sum
  (0x405BE1). Both count every non-output occupant.

So statically a second brave should go in 16 turns after the first, and both should come out together. The logs
contradict this. None of the four admission terms (+0xA6, +0xAB, +0xA2, +0x5F) has a writer that explains it:
every writer of +0xA6 (0x407211 inc, 0x407511 dec), +0xAB (0x4032EC dec, 0x40778C = 12, 0x4350E4 = 16) and +0xA2
(the queue helpers 0x409580/0x409B10/0x434FF9, level load) was checked. **(Open: needs the live check.)**

### The queue's ripple and "people of the hut's kind let the others pass" (re-confirmed)
- **Ripple, 2 turns per rank** (0x434AF9): a queued person whose +0xA9 countdown reaches 0 gives the one behind it
  +0xA9 = 2. It takes rank = (rank of the one ahead + 1), or 0 with nobody ahead, and walks to that spot. A freed
  rank is signalled by building +0x9C bit 0x2000 with the rank in +0xAC (queue rebuild, finished training
  0x4065E4). The person standing at that rank starts the wave (0x43475D -> 0x409C50 -> +0xA9 = 2).
- **Swap in the queue** (0x434F89-0x43509A): every 16 turns, standing at its spot with no ripple running
  (+0xA9 == 0), a person already of the output type swaps places with the one behind if that one is not
  (list links, ranks and spots exchanged, both +0xA9 = 1).
- **New, inside the building** (0x406432-0x4065F0, `training_building_turn`'s "not training" branch): when the
  building is not training (+0x9C bit 0x80 clear) and has someone inside, every 16 turns, if its first occupant
  is already of the output type (or a shaman):
  - if the queue head is neither, that occupant is put out (`0x407490`);
  - if anyone queued is not of the output type, the leading run of output-type people at the head of the queue
    restart their order (sub 0, +0xC bit 0x40000000), a ripple is requested (+0x9D bit 0x20), and the first
    occupant is put out.

  So a specialist who walked into its own training hut (no conversion, n = 0) gives up its place to a brave
  waiting outside within 16 turns. Whether the second "put out" call does anything when the first already ran
  (same occupant id, already gone) is not checked (unverified).

### Constants
- `CONV_TIME_TEMPLE/SPY/WARRIOR/SUPER/RECONV` (type +0x2C, exe 32; consts.txt): still no reader, so they set no
  training duration. `constant.txt`'s `CONV_WARRIOR` 4000 and similar match no exe constant name and are ignored
  (rev/buildings.md "Mana flows into the building"). No duration constant explains 100 turns. The cycle above does.

## Evidence
- Logs re-read: `mesurements/train_level1.log` (B#618 lines, `stock` = +0x96 per `scripts/watch_live.py` line 7,
  person 10/x sub-states), `docs/cheat.md` "Level 1 from save \"3\"" / "Level 1 AI training, live", open-populous
  rev/ai.md "Level 1, live" (run 1: 4 braves sent together, 100 apart; red: 130 / 250 / 286 turns, a second brave
  "queued" while the first trained).
- Code read: 0x434610 in full (sub dispatch table 0x435130: sub 1 0x434948, 2 0x434A4F, 3 0x434AB6, 4/5
  0x434BCC, 6 0x434D8A, 7 0x434DB4, 8 0x434DF5, 9 0x434E26, 10 0x434E67, 11 0x434E77, 12 0x434E89; sub 13 = no
  handler); 0x405B80 (cost, conversion, not-training branch); 0x407150 (enter); 0x408D20; 0x409500, 0x409580,
  0x409B10, 0x409BD0, 0x409C50; building per-turn 0x403280 (gate decrement 0x4032E0, entering-count reset
  0x403362-0x40339C, queue validation 0x4034AD).
- Type table (0x5A7228, stride 76) read from `game/D3DPOPTB.EXE` (sha256 3a5065c7..., the same file as the Wine
  install). Type 7 record bytes at 0x5A743C: +0x1A 800 (WOOD_WARRIOR, confirms the base), +0x20 = 5.

## What a live check should record
Rig: save "3", or any level with an own warrior hut and idle braves; `scripts/watch_live.py`, extended or a small
new watcher (read only). **Select 3 braves together and send them into the empty warrior hut with one click**,
then log every turn from the click until the third warrior is out:
- building: `+0xA6` (inside), the six occupant words `+0x86..+0x91`, `+0xA2` (queue head id), `+0xAB` (admission
  gate), `+0xAD` / `+0xAE` (entering count / reset timer), `+0x14` (bits 0x40 entering jam, 0x1000), `+0x9C`
  (bits 0x80 training, 0x2000 ripple), `+0xAC`, `+0x96` cost, `+0x98` stored;
- each of the 3 braves: state `+0x2C`, sub `+0x2D`, `+0x89` target, `+0x85` next in queue, `+0xAA` rank, `+0xA9`
  ripple countdown, `+0x14` bit 0x20 (listed), `+0x5F` walk speed, `+0xC` bit 0x200000.

Read it this way:
- At the turn the second brave decides (10/1 -> 10/2), which of `head != 0`, `inside >= 5` or `+0xAD >= 5` was
  true.
- While it waits in sub 3 as head, which of the four admission terms fails.
- Whether +0x96 ever shows 2 × 3500 (two inside), which would mean two can train after all, and whether both then
  come out on the same turn.

Second check: send a warrior into the empty warrior hut, then a brave. The warrior should be put out within 16
turns of the brave queueing, and the brave go in.

## Port to open-populous (later)
- rev/buildings.md "Training buildings": replace "Trainees queue outside and go in one by one, at least 16 turns
  apart, until the 5 slots are full: up to 5 people train together..." with: "Measured: one trainee at a time.
  The next waits at the door and goes in 12 turns after the previous one comes out (the leave gate), so with a
  queue a specialist comes out every ~100 turns (12 + ~20 walking in + ~66 store fill). The code reads 5 slots
  and a joint conversion. Which test holds the second one back is not identified (live check pending)."
  "The queue at the door", Capacity bullet: drop "Not seen in game: ... a queue of 5 fills the building in 64
  turns" and point to the measured one-at-a-time. Add the "not training" branch (a specialist inside is put out
  when a brave waits).
- rev/buildings.md "Training speed and shaman stationing": add "Human, measured: 65-68 turns inside per warrior
  at 3500 and at 4375 alike (both passes every income turn: 2 × cost/32 per 4 turns, 16-17 income turns,
  independent of the cost)". Replace the "1 752 turns between the first two (not explained)" in rev/ai.md "Level
  1, live" with "the second brave was only ordered at turn 12 739 (log), so no gap to explain".
- rev/combat.md "Burning, flooding, attacks and moving ground", the **Training huts** paragraph: the measured
  one-at-a-time and 100-turn spacing are explained by admission plus fill time, not by the computer's script
  (the human player shows the same). Point to rev/buildings.md.
- specs/huts-and-training.md "Training huts" rule 4 ("Mana", "at best 256-512 turns"): for a human with enough
  income it is ~64-68 turns (both passes). One at a time, the next goes in 12 turns after the previous comes out.
- todo/buildings.md: replace the [spec] item at line 118 with:
  - [ ] Training huts, one trainee at a time as measured (the next waits in the queue and goes in 12 turns after
    the previous one comes out); keep `capacity` 1 until the live check says otherwise
    (rev/buildings.md "Training buildings").
  - [ ] Queue: specialists already of the hut's kind swap back behind a brave every 16 turns. A specialist
    inside an idle training hut is put out within 16 turns when a brave waits (rev/buildings.md "The queue at
    the door").
  - [ ] [spec] (live) Why the head of the queue is not admitted while one trains, with the code's 5 slots
    (pop3-rev docs/pending/training-hut-admission.md "What a live check should record").

## Catalog rows (coordinator merges)
functions.tsv:
```
0x409500	queue_member_valid	buildings	traced	fn(building, person) -> bool: true when the person is class 1 in state 10 or 14, its current group (primary +0x9B, else secondary [+0xA6]) is kind 8 targeting this building, not flagged done (group +0x1 bit 0x1), and its sub-state is 3. The building tick (0x4034AD, types with flag +0x49 bit 0x8) walks its queue with it and rebuilds (0x409580) when any member fails.
```
Amendments:
- `0x405b80`: append "Not-training branch (0x406432, every 16 turns, someone inside): first occupant already of the
  output type or a shaman -> put out (0x407490) if the queue head is neither; if anyone queued is not of the
  output type, the leading output-type queuers restart (sub 0) and +0x9D bit 0x20 (ripple) is set, then the first
  occupant is put out."
- `0x408d20`: correct the return value (points, not bool; see hut-growth-builders.md).
- `0x434610`: append "Sub dispatch table 0x435130 (subs 1-12). After entering a training building, sub 12 then 13
  (idle pose, no handler). Admission at 0x434AB6: inside < type +0x20, gate +0xAB == 0, head +0xA2 == me, +0x5F
  == 0. Live (train_level1.log): the head is held until the trainee leaves, cause not identified."
