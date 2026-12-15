# Effect 91 "statue to AoD": what level 5's winged death totem gives
Source: open-populous docs/todo/triggers.md:18 ("Level 5's winged death totem: what effect 91 ("statue to angel of
death", `Reward::Unhandled` today) does when its trigger fires.")
Status: answered (statically; nothing measured live). Shatter duration in turns and two side details open, see Evidence.

## Answer

**In one sentence:** when a shaman finishes praying at the winged death totem, the totem breaks apart over a few
seconds while an Angel of Death of **the praying tribe** hovers over it, then the angel rises out of it, calls up
four more angels in a V formation, and all five go hunting. That is five angels with the full spell lifetime, given
to whichever tribe's shaman completed the prayer.

### 1. How the trigger releases it (trigger fire loop 0x4FBAB3-0x4FBBCA in 0x4FB270)
The effect is a **dormant template** in the level (class 7, type 0x5B, placed on the totem's cell, flagged as a
trigger target by `load_level2` 0x485074, state 0 so it never ticks). Firing clones each target:
```text
tribe = trigger.driving_tribe (+0xA0) if CreatePlayerOwned (+0x71) and driving_tribe != 0xFF, else template.tribe
new = alloc_unit(template.class, template.type, tribe, template.pos)    # runs the type-0x5B init, below
copy_unit(new, template)      # 0x4EDE10: whole record copied, but new keeps its own id, list links, position,
                              # class_counter (+0x2E) and STATE (+0x2C); so new.state = 76 from the init
if CreatePlayerOwned and driving_tribe != 0xFF: new.tribe = tribe
run_unit_turn(new)            # 0x4ED700: the effect's first per-turn tick runs at once, on the firing turn
```
Trigger type 5 counts **shamans only** (rev/worship.md "Level triggers"), so the driving tribe is the tribe whose
shaman filled the gauge. Type-0x5B init (0x479840): if the multiplayer-game flag (0x89C661 bit 0x8) is set it
deletes itself (no statue angel in multiplayer); otherwise state 76 (0x4C), sub-state 0, "state entered" flag
(+0xC bit 0x40000000).

### 2. The effect, state 76 per turn (0x479890), every turn before its own sub-state step
```text
angel  = live unit for id +0x74, else +0x74 = 0
statue = live unit for id +0x72, else +0x72 = 0
if no angel:
    if no statue:
        walk the occupant chain of the effect's own cell (cell map 0x8A03EA) for scenery (class 5) type 9
        (a prayer head) whose look byte +0x97 == 5 (the winged death head); claim it: +0x72 = its id
    spawn at  statue ? (statue x, z, statue height + 600) : the effect's own position
    angel = alloc_unit(1 person, 8 angel of death, effect.tribe, that point)
    heading = (statue ? statue facing : 0) + 1024 (half a turn: faces away from the totem's front)
    angel facing/heading fields = heading; angel outer sub-state (+0x2D) = 10; "state entered" flag; +0x74 = its id
    if no statue: effect sub-state = 4 (cleanup runs this same turn: a lone angel and the effect ends)
if statue: statue's mesh record objs0[statue model].f1 = 10      # write-only byte, no reader in the exe
if class_counter & 3 == 0: play sound 0xC5 on the effect          # every 4 turns, whatever the sub-state
if angel and sub-state in 1..3:
    sub-state 1: every other turn (class_counter even) amplitude +0x6C += 3, clamped 0..170;
                 angel heading = statue facing + 1024 + rand(0..amp-1) - amp/2      # a widening sway
    sub-state 2, 3: angel heading = +22 on even class_counter turns, -22 (2026) on odd ones
```
Note the angel is re-spawned whenever it is gone: if it is killed while the effect lives, a fresh one appears.

Own sub-states (+0x2D, jump table 0x479CBC):
| Sub | Turns | What happens |
|---|---|---|
| 0 | the firing turn | sway amplitude = 5 -> 1 |
| 1 | until the totem is gone | first turn: the head's drawable becomes draw class 10, object 157 (0x4A66C0(head, 10, 157); its `morph_index` copied to the head's +0x3B), 3 stages to go (head +0x78 and effect +0x76 set to 4 then 3). Every turn: shatter 3 faces (turns with class_counter & 3 == 0) or 2 faces of the current stage into flying debris (0x407860 mode 1, stage bit = head +0x78, physics randomised, a smoke puff each). A turn that shatters nothing ends the stage (next stage, progress reset); after the 3rd stage -> 2 |
| 2 | 1 | pause -> 3 |
| 3 | 24 (2 s) | on entry: sound 0xB2 once, angel inner step (+0xA8) = 4 (start the rise). Counts down -> 4 |
| 4 | same turn | angel inner step = 2 (end the rise), head +0x7C = 1, objs0 f1 = 5, the effect deletes itself |

### 3. The angel, person state 28 (0x4DB980)
It is a **real, fully initialised angel**: `alloc_unit` runs `init_unit_class` (0x4ED580, unless the one-shot skip
flag 0x89CE37 is set; the statue code does not set it) -> `init_unit_type_1` type 8 (0x4D25FC): `init_person`
(0x4D5920) puts it in state 28 from the default-state table 0x5A7064, whose enter hook (switchD_004d290b caseD_1c,
0x4D2E3B) sets outer sub-state 0, kill count +0xB2 = 0 and duration +0x97 = `AOD_DURATION` (0x5AA5A4, 2500); the
type-8 case plays **sound 0xD8** (the angel's spawn voice) and sets a random facing. The statue code then overwrites
the facing and sets the outer sub-state to 10. So it hunts like a cast angel and ends like one (2500 turns or
`AOD_KILL_COUNT` kills, rev/angel-of-death.md "end, kills..."). It never does the cast angel's "appear" (raw 1)
and its fly-to-the-player's-camera approach (raw 9).

Outer sub-states it goes through (raw +0x2D values; the switch at 0x4DBBC3 indexes raw - 1, so Ghidra's `caseD_a`
is raw 11 and `caseD_b` is raw 12):
```text
raw 10: the prologue (0x4DBA54) promotes 0, 10 and 13 by one on the angel's next tick (speed zeroed)
raw 11 climb-out (0x4DCCBE), on entry: height = ground under it + 600 (also its height target +0x6A),
       inner step +0xA8 = 5, flight mode +0x67 = 7, glide pose frozen on key frame 112 (0x40CC30(companion,74,74,1))
    inner 5: hold (no handler) - while the totem shatters
    inner 4 (set by the effect's sub 3): companion drawable = glide (draw class 4, object 69), rise 64 at once,
             climb speed +0x99 = 32 -> inner 3
    inner 3: climb speed /= 4 (at least 4), height += speed  -> rises 8 then 4 a turn for the effect's 24 turns
    inner 2 (set by the effect's sub 4): -> inner 1
    inner 1: on entry flight mode 1, cruise height +0x83 = 600, climb +0x99 = 4; 18 turns, then raw 12
raw 12 squadron launch (0x4DCE7D), this angel the leader:
    entry: formation slot +0x7C = 1, flight mode 1, cruise 600, clears global 0x89D17C bit 0x80
    inner 0: 16 turns
    inner 1: create_aod(self, 2) and create_aod(self, 3): two wingmen; 8 turns
    inner 2: each turn wingmen 2 and 3 slide 116 sideways (slot 2 to its heading - 512, slot 3 to + 512); 8 turns
    inner 3: 16 turns
    inner 4: wingman 2 spawns slot 4, wingman 3 spawns slot 5 (create_aod(parent, slot)); 8 turns
    inner 5: slots 4 and 5 slide 116 a turn sideways the same way; 8 turns
    inner 6: 16 turns; with 8 left, slots 2-5 go to raw 17; at 0, leader heading += 512 (a quarter turn),
             raw 4: the ordinary hunt
raw 17 escort release (0x4DD2C5): waits slot x 16 turns (32/48/64/80), then a random heading and raw 4 (hunt)
```
`create_aod` (0x4DD700) allocates a new angel (same tribe, the parent's position; sound 0xD8 from its init),
copies the **parent's whole record** onto it (0x4EDE10: so the wingman carries the parent's remaining duration and
kill count), sets slot +0x7C, raw 13 (promoted to 14, which has no handler: the wingman just hovers until raw 17),
and runs state 28 once at once; its ground-shadow companion is copied from the parent's too.

### 4. Timeline at 12 turns a second (from the firing turn T)
- T: the effect appears, claims the winged death head, an angel of the praying tribe appears 600 above it facing
  away (sound 0xD8), then hovers, swaying more and more widely; sound 0xC5 every 4 turns.
- Sub-state 1: the totem breaks up stage by stage, 2-3 pieces a turn (length set by object 157's faces, see
  Evidence).
- +1 turn pause, then sound 0xB2 and 24 turns (2 s) of the angel rising slowly out of the head (8, then 4 a turn).
- The effect ends (head flagged done). The angel cruises 18 turns (1.5 s), then over 72 turns (6 s) calls up its
  squadron: 2 wingmen, 32 turns later 2 more, each pair spreading sideways into a V.
- The leader starts hunting 72 turns (6 s) after the launch began; wingmen 2-5 are released 32, 48, 64 and 80
  turns after the last phase's midpoint, i.e. 24, 40, 56 and 72 turns after the leader.
- From then on: five ordinary hunting angels of the praying tribe (the player's if blue's shaman prayed).

### Level 5, as behaviour
The level's winged death totem is a race between the two shamans: whoever's shaman prays there first gets a
squadron of five Angels of Death rising out of the shattering totem (the computer sends its own shaman when its
countdown runs out). Acceptance check: pray at the totem with the player's shaman; the totem shatters, one angel of
the player's colour rises from it, four more join it, and all five hunt the enemy.

## Evidence
- Read this session, from `game/D3DPOPTB.EXE` (`objdump` over exact ranges, since `dis.txt`'s linear sweep is
  misaligned at 0x479840): 0x479840-0x479C58 (init, per turn), jump table 0x479CBC = {0x479B31, 0x479B4A, 0x479BEA,
  0x479C28, 0x479C7D}; 0x4FBAB3-0x4FBBCA (trigger clone loop); 0x4EDE10 (template copy: keeps +0x0/+0x4 links,
  +0x20/+0x22, +0x24 id, +0x2C state, +0x2E class_counter, +0x3D..+0x42 position and a few flag bits, copies the
  rest); 0x4ED8A0 (alloc_unit calls 0x4ED580 when 0x89CE37 == 0, then clears it); 0x4D23D0/0x4D25FC (type-8 init,
  sound 0xD8); 0x4D5B2C (default state from 0x5A7064, enter via 0x4ED640); 0x4D28F0-0x4D290B (enter switch on state,
  caseD_1c = 0x4D2E3B: +0x2D = 0, +0xB2 = 0, +0x97 = [0x5AA5A4] = 2500 read from the exe); 0x4DBA54 (prologue
  promotion of 0/10/13); 0x4DBBB4 (outer switch raw - 1, table 0x4DD678: raw 11 -> 0x4DCCBE, raw 12 -> 0x4DCE7D,
  raw 13-15 -> no handler, raw 17 -> 0x4DD2C5); 0x4DCCBE-0x4DCE7D with inner table 0x4DD6CC = {1: 0x4DCD4D,
  2: 0x4DCDAA, 3: 0x4DCDBB, 4: 0x4DCDEC}; 0x4DCE7D-0x4DD1F6 with inner table 0x4DD6DC = {0/3: 0x4DCEE5,
  1: 0x4DCF26, 2/5: 0x4DCF75, 4: 0x4DD065, 6: 0x4DD130}; 0x4DD2C5-0x4DD35A; 0x4DD700-0x4DD799 (create_aod).
- **Corrects** `docs/person_states.tsv` row 28's old "statue angel never gets `AOD_DURATION`, retires after ~17
  ticks, never hunts" (repeated in `docs/trace-backlog.md` "Angel of Death" and `docs/effect_states.csv` row 76):
  that reading assumed `alloc_unit` does no per-class init; it does (0x4ED580), and state 28's enter hook sets the
  duration. Also corrects the same row's "caseD_b is unreachable from the statue path": raw 12 (caseD_b) is
  reached exactly by the climb-out's inner step 1, so the squadron is the statue angel's own sequel. The 2026-12-08
  sweep's "then the angel climbs out and hunts" (rev/worship.md gift table) was right but missed the squadron.
- **Corrects** "unclaimed head (+0x97 == 0)" in functions.tsv 0x479890's first text: the scan compares +0x97 with
  5 (the look byte, winged death), as the 2026-12-08 note already says. It does not check whether another effect
  claimed it.
- Sound 0xC5 is played every 4 turns for the effect's whole life (the check precedes the sub-state switch), not only
  while shattering.
- Open (unverified):
  - How many turns the shatter takes: it ends when each of 3 face groups (stage bits 3, 2, 1) of object 157 is
    exhausted at 2-3 faces a turn, plus one empty turn per stage. Countable from the mesh data (objs0/facs0
    object 157, its per-face stage bits as 0x407860 selects them); not counted.
  - What draw class 10 renders, and whether object 157 is the winged death head's breakable twin.
  - The head's +0x7C = 1: meaning not traced. If the level's trigger is used up by this firing (its script reads
    the head's trigger count as 0 afterwards), the trigger is deleted and its head would sink (rev/worship.md
    "Worship: totem re-arm..."): how that sinking overlaps the shatter is not traced.
  - Whether the new angel is processed on the firing turn or from the next (list insertion order), and whether
    the climb-out angel moves horizontally (speed is zeroed at the promotion; flight mode 7 not read).
  - The template's own state at load: assumed 0 (not ticking) because the per-turn loop skips state 0 and
    0x479840 skips the state change for a unit with +0xE bit 0x10 set; the loader's exact flags for an effect
    target were not re-read.

## Port to open-populous (later)
- rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison", row 91: replace with
  "claims the look-5 (winged death) head on its cell; spawns a fully initialised angel of the effect's tribe (the
  praying tribe with `CreatePlayerOwned`) 600 above it, facing away; the totem shatters 2-3 faces a turn while the
  angel sways (sound 0xC5 every 4 turns), then sound 0xB2 and 24 turns of the angel rising; then the angel cruises
  18 turns and launches a 5-angel squadron (raw 12) before hunting; no head on the cell: a lone angel at the
  effect, effect ends; multiplayer: nothing". Point to the new section below.
- rev/angel-of-death.md: new section "The statue angel and its squadron (effect 91)" with sections 2-4 above
  (pseudocode, tables, timeline). In "Angel of Death flight pose..." replace "(How the set-piece itself is spawned
  is still open, ...)" with "a level places it as a dormant trigger target; firing clones it (rev/worship.md)".
  In "Angel of Death mechanics" drop "The still-untraced class-7 type 0x5b ... remains unexplained" and the
  "Still unexplained, separate session" paragraph (line ~118). In "end, kills...", "create_aod only spawns
  squadron wingmen" can add "(the squadron is launched only by the statue angel, raw 12)".
- rev/open-questions.md line ~114-116: remove the statue items it lists as open; add the four open points above.
- specs/level-format.md "Level 5's winged death totem": replace "What effect 91 does when given is not in the
  docs." with a behaviour sentence: "Effect 91 shatters the totem and gives the praying tribe a squadron of five
  angels of death (rev/angel-of-death.md "The statue angel and its squadron")".
- specs/spells.md "Angel of Death" row: "spawning one from ... level 5's winged-death totem" -> "the statue
  squadron (rev/angel-of-death.md "The statue angel and its squadron")".
- todo/triggers.md: remove the `[spec]` item at line 18. Add:
  - [ ] Effect 91 "statue to AoD" (rev/angel-of-death.md "The statue angel and its squadron"): a trigger gift that
    claims the winged death head on its cell, spawns an angel of the effect's tribe 600 above it, shatters the
    totem in 3 stages at 2-3 faces a turn (sound 0xC5 every 4 turns), 1 + 24 turns of rise (sound 0xB2), then the
    angel's 18-turn cruise and squadron launch; skipped in multiplayer. Replaces `Reward::Unhandled { kind: 7,
    model: 91 }` (`totem.rs`, `map.rs`, `worship.rs`).
- todo/spells.md "Angel of Death": first item ("Spawn an angel from the other sources ... level 5's winged-death
  totem") -> point it to the triggers.md item; add:
  - [ ] Statue angel states: climb-out (glide pose frozen on key frame 112, rise 8 then 4 a turn while told to,
    18-turn cruise) and the squadron launch (16/8/8/16/8/8/16-turn phases, wingmen copied from their parent at
    slots 2-5, sliding 116 a turn sideways, released slot x 16 turns after the midpoint of the last phase); the
    wing-loop item's "climb-out freeze ... waits for the statue set-piece" now has its set-piece.
- todo/worship.md "Gift effects" item: drop the 91 clause once the triggers.md item exists, or point there.

## Catalog rows (coordinator merges)
functions.tsv (new or replacing text):
```
0x479890	-	spells	traced	Effect state 76 per turn ("statue to AoD", effect 91), re-read 2026-12-15: re-resolves angel +0x74 / head +0x72; no angel: claims the scenery-9 head with look +0x97 == 5 on its own cell, alloc_unit(1, 8, effect tribe) at head + 600 (else at the effect, then sub 4 at once), facing head facing + 1024, raw +0x2D 10; re-spawns the angel whenever it is gone. Sound 0xC5 every 4 turns all its life. Sub 1 sway +-amp/2 (amp +3 every other turn, max 170); subs 2-3 heading +-22. Subs (0x479CBC): 0 amp 5; 1 head drawable (10, 157), 3 shatter stages at 2-3 faces a turn (0x407860); 2 one turn; 3 sound 0xB2, angel +0xA8 = 4, 24 turns; 4 angel +0xA8 = 2, head +0x7C = 1, delete. The angel is fully initialised (2500 duration) and goes on to the raw-12 squadron.
0x4dccbe	-	spells	traced	State 28 raw 11 (climb-out, Ghidra caseD_a): entry height = ground + 600, +0xA8 = 5 (hold), flight mode 7, frozen glide key frame 112; +0xA8 4: glide body, +64, climb 32 -> 3; 3: climb /4 a turn (min 4); 2 -> 1; 1: mode 1, cruise 600, 18 turns, then raw 12. Entered only from the statue effect 0x479890.
0x4dce7d	-	spells	traced	State 28 raw 12 (squadron launch, Ghidra caseD_b), reached only from raw 11's last step (the statue angel): slot 1, clears 0x89D17C bit 0x80; inner (0x4DD6DC) 0: 16 turns; 1: create_aod slots 2, 3, 8 turns; 2: they slide 116 a turn at heading -+512, 8 turns; 3: 16 turns; 4: slot 2 spawns 4, slot 3 spawns 5, 8 turns; 5: 4/5 slide, 8 turns; 6: 16 turns, slots 2-5 -> raw 17 at 8 left, then leader heading +512, raw 4 hunt.
0x4dd2c5	-	spells	traced	State 28 raw 17 (escort release): waits +0x7C (slot) x 16 turns, then a random heading, raw 4 (hunt).
0x4d2e3b	-	spells	traced	State 28 enter hook (switchD_004d290b caseD_1c): +0x2D = 0, kill count +0xB2 = 0, duration +0x97 = AOD_DURATION (0x5AA5A4, 2500). Reached for every type-8 alloc via init_person's default state, so every angel (cast, statue, wingman before its copy) gets it.
0x4fbab3	-	worship	traced	Trigger fire loop (in 0x4FB270): for each target, tribe = driving tribe +0xA0 if CreatePlayerOwned and != 0xFF else the template's; alloc_unit(class, type, tribe, template pos) + 0x4EDE10 copy (new keeps id, links, position, class_counter, state), tribe re-set, then 0x4ED700 runs its first tick at once; a once-discovery gets countdown 82, delay 6, sound 0x70.
```
person_states.tsv row 28: replace the "statue angel never gets AOD_DURATION ... never a functional hostile unit"
passage and "caseD_b ... genuinely unreachable from that specific spawn path" with: "The statue angel (0x479890) is
fully initialised by alloc_unit (duration 2500); raw 10 -> 11 climb-out -> raw 12 squadron launch (leader) -> raw 4
hunt; wingmen raw 13 -> 14 (no handler, hover) -> 17 -> 4. Switch index is raw - 1 (caseD_a = raw 11, caseD_b =
raw 12)."

effect_states.csv row 76: replace the final open note with "The angel is fully initialised (2500 duration), climbs
out and launches a 5-angel squadron (person state 28 raw 12) that hunts; no head on the cell: a lone angel, effect
ends at once. Sound 0xC5 every 4 turns all its life."

sound.tsv:
- 0xD8: add trigger note "also each statue angel and each squadron wingman (alloc_unit -> type-8 init)".
- 0xC5: "statue-to-AoD: every 4 turns for the effect's whole life (0x479A45)", replacing "stage 1 ... while the
  totem shatters".
- 0xB2: 0x479C53 = statue effect sub 3 entry, the start of the angel's rise.

trace-backlog.md "Angel of Death": mark the "Statue to AoD effect, follow-up session" bullet corrected (the angel
hunts, via the squadron), pointing at this file.
