# PREACH_AT_MARKER, CONVERT_AT_MARKER, SEND_ALL_PEOPLE_TO_MARKER (task 25)
Source: open-populous docs/todo/ai.md:23 ("which people each takes (free only? those inside buildings?), whether
they stay or come home, whether the shaman's convert is the spell or a walk among the wildmen, and what
`STATE_PREACH` gates")
Status: answered (static). Two details stay open: what happens to housed or boarded people forced into the rally,
and the exact wait lengths in AI-task ticks.

## Answer

All three opcodes go through `interpret_script` (`0x48CC60`, jump table `0x48E770`). Each reads its one operand
`m` (a marker index, through `0x48F350`) and calls one helper. None of them gives an order directly: each hands
the job to the native AI's task system (10 task slots per tribe, `tribe+0x36 + slot*82`, rev/ai.md "Native AI").

### Shared machinery (needed by all three)
- **Commit, then order** (the AI's own "select, then right-click"): a task puts the people it wants into person
  state 14. The entry `0x4D2B37` sets the selected bits `+0x7A |= 0x81` and speed to 0. The task then queues order
  templates (`0x435730(tribe, kind, extra, pos)`, at most 8, `tribe+0x8C1`). `0x4359B0(tribe, -1, -1, -1)` hands
  them to every selected person: it wipes all of that person's groups, then gives template i in slot i (slot 0
  runs first, then the next). A template is skipped when the person's type is not in that kind's type mask (record
  `0x5A7DC0 + kind*22 + 4`), and a ghost (`+0x11` bit 0x8) needs mask byte +13 bit 0x4 instead.
  `0x418CE0(tribe, 14)` then sends everyone still in state 14 back to their per-type default state (table
  `0x5A7064`: 10 for followers, 0x27 for the shaman when debug flag `0x89D17C` bit 2 is set). This lets the new
  orders run.
- **Per-tribe order lock**: `0x4F5C80` / `0x4F63A0` take a per-tribe lock (`tribe+0x596` bit 0x2, owner slot in
  `tribe+0x5B3`), so only one task at a time runs the commit-and-order sequence. Task type 20 (ATTACK) always gets
  it. `0x4F5D10(tribe, rec, n)` only sets the next sub-state; it is not a timed wait.
- **Marker position**: marker index `m` becomes a packed cell word through the table `0x89B7A5`.

### SEND_ALL_PEOPLE_TO_MARKER m (opcode case `0x48D03F`, helper `0x4E6440`, task 25 handler `0x4CF2E0`)
```text
enqueue: if a task slot is free -> task 25, param_a = m.  No STATE_* gate, no "already running" check
         (two calls in a row queue two rallies, each in its own slot).
task 25:
  0: take the order lock
  3: for EVERY person in the tribe's list (tribe+0x881) except those with +0xC bit 0x100000 (drowning, or
     carbonised by lightning, i.e. dying): force state 14 (committed)
  4: next tick
  5: point = first of 23 tries (i = 0..22) along the outward square spiral round marker m (0x49C890), snapped to
     the 2x2-cell grid ((c & ~1) + 1) * 256 per axis, whose ground kind 0x518200(pos, 0) is 0 (walkable land:
     no building, not coast or sea)
     found:     queue one template: kind 3 (move) to that point; 0x4F6440; 0x4359B0 (everyone committed gets it);
                0x418CE0(tribe, 14)
     not found: no order; 0x4F6440; 0x418CE0(tribe, 14) (everyone is released where they are, groups untouched)
  6: task over (slot freed)
```
- **Who**: literally the whole tribe, with no busy, housed or aboard filter. That includes the shaman (move kind 3's
  type mask is 0xFC = brave, warrior, preacher, spy, firewarrior, shaman) and people already fighting or working:
  each of them is pulled out of its state. Wildmen are not in the list. Ghosts are committed but get no move
  order, since kind 3 has mask byte 13 = 0x40, bit 0x4 clear. So they are only released again.
- **People inside buildings or vehicles**: they are not excluded. A housed person (state 21 with `+0xE` bit 0x80)
  is put into state 14 and given the move order like anyone else. Whether the move then takes it cleanly out of
  its hut or boat is not traced (unverified). A live check would settle it.
- **Stay or come home**: they stay. All of them get the same single move point. The task ends as soon as the
  orders are handed out. Nothing brings them back: no return order, no timer. Once they arrive they fall into
  ordinary idle behaviour at the point, free for whatever task recruits them next (inferred).

### PREACH_AT_MARKER m (case `0x48CE9E`, helper `0x4F4520`, task 11 handler `0x4C8C50`)
```text
enqueue (0x4F4520):
  pos = marker cell
  bail if 0x4F5680(tribe, pos, 1): an own person on that cell is already preaching, or any own preacher's active
       group target is exactly pos  (no duplicate sermon at the same marker)
  preacher = 0x4F7DC0(tribe, type 4..4, no cell filter, nearest mode, anchor pos, flags 0x47)   -> bail if none
  bail if no free task slot, or 0x4627F0(tribe, 11) fails:
       STATE_PREACH bit (tribe+0x59A bit 11) set, AND no task 11 already running in this tribe,
       AND preacher headcount (tribe+0xA2F) > 0, AND more than 4 of the 10 task slots are free
  set_sub_struct(tribe, slot, 11, param_a = preacher id, param_b = pos, param_c = 0, start sub-state = 4)
  record +0 = 0  (selects the two-order form below)
task 11 (entered at sub-state 4):
  every tick: abandon if the preacher is gone or dead, or the task was cancelled
  4: take the order lock, then: cooldown tribe+0x5B1 = 20; commit the preacher (state 14) unless its +0xE bit 0x10
  5: next tick
  6: queue templates: kind 19 (attack at a place) at pos, extra bytes (2, 2) [meaning not traced];
                      then kind 17 (sermon at a place) at pos (exact cell centre)
     0x4F6440; 0x4359B0; 0x418CE0(tribe, 14)  -> slot 0 = kind 19, slot 1 = kind 17
  7: task over
```
- **Who**: one preacher, the nearest eligible one to the marker. `0x4F7DC0` in nearest mode (rev/ai.md, its row)
  keeps the smallest wrap-around distance and stops early on one within 18 cells on both axes. Rules for flags
  0x47:
  - rejected when garrisoned in a drum or guard tower (`0x4F3200`: `+0xE` bit 0x80 on a class-2 type-4 building);
  - rejected when a ghost, or when linked (`+0x9F`) to a unit that is itself busy (`0x4F7720`);
  - rejected when inside a building whose type has flag 0x40 (`0x5A7270`) and that is already at its occupant
    threshold (`0x5A7248`) (`0x4F61F0`, so the AI does not empty a staffed building; reading unverified);
  - accepted when ANY of these holds:
    - at rest (`0x4F25B0`: state flag 0x8 = states 1, 13, 17, 18, 19, 21, 30, and `+0xAF == 0`). State 21 (housed)
      is in that set, so a preacher resting in an ordinary hut CAN be picked;
    - on a melee-ring order, kind 11 or 25 (`0x4F39D0` -> `0x4DF1C0`);
    - already preaching (`0x4DF0E0`: state 10 or 33 on a live kind 17/31/32 order) within `tribe+0x36C` of the AI
      home point (`0x4F55D0`);
    - its "available" bit is set (`+0x14` bit 0, `0x4F6720`);
    - a kind-6 order or `+0x76 & 0x804` (the two remaining OR clauses).
  - The picked preacher's `+0x14` bit 0 is cleared (claimed).
- **What it does**: it walks to the marker on an attack-at-a-place order (19, the generic "Starting a melee"
  handler `0x51A2A0`), then starts a **sermon** there (kind 17, `order_building_approach` `0x43A4D0`, the same
  sermon machine as rev/preach.md "Preacher conversion": raise the book, hold up to 840 turns, the strike scan
  `0x43ABF0` turns every eligible enemy in the 3x3 cells (5x5 in a doorway) into a listener, then the conversion
  roll, state 23).
- **Stay or come home**: it stays. After 840 turns the sermon sub-state 4 frees its listeners only if another
  order is queued; with none queued it goes back to sub-state 2 and preaches again. It stays at the marker until
  something else re-tasks it. Clause 3 above (already preaching near home) only reclaims it if the marker lies
  within `tribe+0x36C` of home.
- **What STATE_PREACH gates**: task 11 as a whole. Bit 11 of the `STATE_*` word is checked in `0x4627F0` both by
  PREACH_AT_MARKER's enqueue and by task 9's own spawn (`0x4C5CF0`, 0x4C5EA3). When
  `INT_ATTR_USE_PREACHER_FOR_DEFENCE` (attribute index 31, byte `0x960809 + tribe*48`) is non-zero, task 9 picks
  task 11 on a 1-in-2 roll, else task 15 (a spare defender). Its task 11 starts at sub-state 2:
  - it picks a random point round the AI home point (`0x4F6020`), radius `(0x9607F8[tribe] - tribe+0x36C) * 4`,
    or 24 when that is 0, up to 23 tries, with the same ground check as task 25 plus `0x4F3EF0`;
  - it takes the nearest eligible preacher to that point (flags 0x44);
  - it gives the same two orders (19, then 17).

  So with STATE_PREACH off a tribe never preaches on its own initiative or by script. With it on and the attribute
  set, idle preachers also go and preach at random spots near home. A preacher's ordinary auto-look
  (`0x51E7B0`) does not depend on STATE_PREACH.

### CONVERT_AT_MARKER m (case `0x48CE5D`, helper `0x4F44B0`, consumed by task 2 `0x4C7370`)
```text
0x4F44B0: tribe+0x5A6 = marker cell; tribe+0x596 |= 0x40.   That's all: no task, no order, no unit picked.
task 2 (MED_MAN_GET_WILD_PEEPS, enqueued by the goal evaluator 0x4E5900 only while
        the STATE bit 2 is on, at least one wildman exists on the map (global 0x89BC76 != 0), and no task 2 runs):
  entry each tick: shaman (0x4F25A0) must exist and pass 0x4F2430, else abandon
  0: target = home point (tribe+0x5A2, or tribe+0x36A once the base anchor exists);
     if tribe+0x596 bit 0x40: target = tribe+0x5A6, CLEAR the bit (one shot), accept as is;
     else target = 0x4F87F0(...) search (failure -> abandon)
  2: 0x4F5D30 snaps the target to a usable cell (spiral search; failure -> abandon);
     go on if the tribe has a boat or a balloon (0x4F6AF0(tribe,1) + (tribe,3) = tribe +0xBA7+0xBA9 / +0xBAB+0xBAD,
     the type 1-2 / 3-4 vehicle counts [unverified reading]) or the shaman can step toward it (0x4F3A70);
     else abandon
  4: take the order lock
  5: shaman must be at rest (0x4F25B0: states 1, 13, 17, 18, 19, 21, 30, +0xAF == 0), else abandon;
     commit her (state 14) unless +0xE bit 0x10; cooldown tribe+0x5B1 = 20
  6: next tick
  7: queue kind 3 (move) to the target; 0x4F6440; 0x4359B0; 0x418CE0(tribe, 14); counter = 0
  8 (every tick until done):
     n = wildmen in the radius-3 square round the target (0x4F79D0)
     counter += number of busy task slots (0x462750)
     if counter > 600: stand down (below), end
     hill-climb: try target +-6 on x, then +-6 on z (marker-coordinate units); keep whichever has the most
       wildmen (n = that count); the target moves there
     if she is NOT at rest and n <= 3:
         if more than 4 wildmen stand in the radius-3 square round HER OWN cell and the cast gates pass:
             cast Convert at the target, give her a move to her own position (stop), end
         else wait
     else (she is at rest, or n > 3):
         n == 0: stand down, end
         else, if the gates pass and dist^2(target, her cell) <= (Convert range in cells)^2 (0x4C2E00 = cast_range/512):
             cast Convert at the target, move to her own position, end
         else wait
  cast gates: 0x4C2D80 (cast readiness), tribe mana (+0x94D) >= Convert's cost (0x5A84F2 = spell 17's record),
              0x4F2100(shaman, 17) (the recent-casts bucket); the cast itself is 0x4F4DE0(tribe, 17, target)
  stand down: unless she is already linked to something referencing her (+0x9F unit's +0x7A == her id), wipe her
              orders (0x436CA0), back to the default state, set her stand position (+0x68/+0x6A) to her own 2x2 cell
              (or that building's door point if she stands on one)
```
- **Spell or walk**: the **Convert spell** (spell id 17), cast through the native AI's spell entry `0x4F4DE0`, the
  same entry SPELL_ATTACK and ATTACK use. It needs mana for Convert's cost and passes the bucket gate. The walk is
  only the approach: a plain move to the marker cell. After that the target drifts toward the densest wildman
  spot in 6-unit steps, and she casts once it is in range.
- **Who**: only the shaman, and only when she is at rest at step 5. If she is busy at that moment the task is
  dropped, and the marker request with it: the bit was already cleared in step 0.
- **Gates**: CONVERT_AT_MARKER does nothing by itself. It works only when `STATE_MED_MAN_GET_WILD_PEEPS` is on and
  some wildman exists, and it takes effect when the next task 2 starts. A later CONVERT_AT_MARKER before that
  overwrites the cell. With the state off, the request just sits in `tribe+0x5A6`.
- **Stay or come home**: she stays. After the cast she is given a move to her own position (she stops). After a
  stand-down her stand point is set where she is. Nothing walks her home.
- **Correction to `0x4C7370`'s row**: its "favour pockets of 3-4 wildmen" reading is muddled. The ">3" test picks
  which of the two cast branches applies (cast at range once at rest, or early while walking only if more than 4
  wildmen surround her). It does not mean dense clusters are skipped.

### Timing
Each task advances at most one sub-state per AI task tick. The lock can hold a task at step 0/4 for several ticks.
How often `maybe_ai_func_1` runs a tribe's tasks was not re-read here (unverified).

## Evidence
- Static, this session:
  - Opcode bodies `0x48CE5D`, `0x48CE9E`, `0x48D03F`.
  - Helpers `0x4F44B0`, `0x4F4520`, `0x4E6440`, `0x4F5680`, `0x4F7DC0` (both modes, flags decoding) and its
    predicates `0x4F3200`, `0x4F7720`, `0x4F61F0`, `0x4F39D0`/`0x4DF1C0`, `0x4F55D0`/`0x4DF0E0`, `0x4F6720`.
  - `0x4627F0`'s jump table (`0x462C4C`): case 11 at `0x462A44`, case 2 at `0x46287F`.
  - Tasks: 25 (`0x4CF2E0`, table `0x4CF498`), 11 (`0x4C8C50`, table `0x4C8FB8`), 2 (`0x4C7370`, table `0x4C7A3C`),
    9's spawn branch `0x4C5E28`-`0x4C5EF7`, goal evaluator `0x4E5900`.
  - Commit machinery: `0x418CE0`, `0x4359B0`, `0x435730`/`0x435780`, `0x4F5C80`, `0x4F63A0`, `0x4F5D10`, state-14
    entry `0x4D2B37`.
  - Order-kind records read from the exe at `0x5A7DC0 + kind*22`: kind 3 mask 0xFC, kind 17 mask 0x10 (preacher
    only), kind 19 mask 0xFC.
  - `tribe+0xA2F` is the preacher headcount (`+0xA27 + type*2`, consistent with `+0xA31` spies in case 13).
    Attribute index 31 = `INT_ATTR_USE_PREACHER_FOR_DEFENCE` (ai-scripts.md attribute table order, base `0x9607EA`).
- Unverified:
  - what a housed or boarded person does with a forced move;
  - the kind-19 extra bytes (2, 2);
  - the `0x4F6AF0` vehicle-count reading;
  - the `0x4F61F0` threshold meaning;
  - AI task tick rate.

  One live run of a level that uses SEND_ALL_PEOPLE_TO_MARKER would settle the housed case: watch `+0x2C`/`+0xE`
  of a hut occupant.

## Port to open-populous (later)
- rev/ai.md "Native AI": new section "Rally, preach and convert at a marker (tasks 25, 11, 2)" with the three
  pseudocode blocks above (without the raw-address lists; keep the commit/lock description short and link
  "Shaman targeting, guards and the base marker" for the shared idiom). Fix the line-106 description of task 25
  ("unconditional mass rally to a nearby point"): it is SEND_ALL_PEOPLE_TO_MARKER's own task. The point is the
  first walkable spiral cell round the marker, not a random point near home. Note task 11 = the PREACH task (also
  task 9's preacher-defence spawn).
- specs/ai-scripts.md "People, buildings and orders", replace the guesses:
  - `CONVERT_AT_MARKER`: not a SPELL_ATTACK errand. It sets a one-shot target for the get-wildmen task (needs
    `STATE_MED_MAN_GET_WILD_PEEPS` and a wildman on the map). The shaman must be at rest, walks there, drifts to
    the densest wildmen and casts Convert when in range, if mana and the bucket allow. She does not walk home.
  - `PREACH_AT_MARKER`: needs `STATE_PREACH`, no other preach task running, a preacher, and more than 4 free task
    slots. Nearest eligible preacher (hut-resting ones included, tower garrison excluded), attack-walk to the
    marker, then a sermon there that repeats indefinitely. No duplicate when one already preaches at that marker.
  - `SEND_ALL_PEOPLE_TO_MARKER`: no state gate. Every person except the dying, shaman included, busy and housed
    included [housed: exe, outcome unverified]: one move to the first walkable cell of a spiral round the marker,
    2x2-snapped. Nobody returns.
  - Table row 1039 `PREACH`: "needed by `PREACH_AT_MARKER`, and lets the AI send idle preachers to preach near home
    when `INT_ATTR_USE_PREACHER_FOR_DEFENCE` != 0".
- todo/ai.md:23: remove the [spec] item. Add implementation items:
  - `ai_send_all_to`: include housed and busy people and the shaman; exclude only the dying; one shared
    2x2-snapped spiral point; ghosts get no order.
  - `ai_preach_at`: replace with task 11 semantics (gates, nearest-eligible rule, attack-walk then sermon, no
    return, duplicate check).
  - `CONVERT_AT_MARKER`: drop the SPELL_ATTACK errand, implement the task-2 override (and task 2 itself, if not
    yet in, under `MED_MAN_GET_WILD_PEEPS`).
  - Task 9's preacher-patrol spawn under `STATE_PREACH` + `USE_PREACHER_FOR_DEFENCE`.

## Catalog rows (coordinator merges)
functions.tsv (replace the existing `named` rows for the first three, and add or replace the others):
```
0x48ce5d	-	other	traced	interpret_script case CONVERT_AT_MARKER (1073): marker index via 0x48F350 -> 0x4F44B0(tribe, m). No task, no order.
0x48ce9e	-	other	traced	interpret_script case PREACH_AT_MARKER (1074): marker index via 0x48F350 -> 0x4F4520(tribe, m) (task 11 enqueue).
0x48d03f	-	other	traced	interpret_script case SEND_ALL_PEOPLE_TO_MARKER (1086): marker index via 0x48F350 -> 0x4E6440(tribe, m) (task 25 enqueue, ungated).
0x4f44b0	-	other	traced	CONVERT_AT_MARKER's helper: tribe+0x5A6 = marker cell (0x89B7A5[m]), tribe+0x596 |= 0x40; task 2 (0x4C7370) state 0 takes it as its target once and clears the bit.
0x4f4520	-	other	traced	PREACH_AT_MARKER's enqueue: skip if 0x4F5680 (already preaching at that cell); nearest preacher 0x4F7DC0(tribe,4,4,-1,1,pos,0x47); free slot; gate 0x4627F0(tribe,11); set_sub_struct(task 11, preacher id, marker pos, 0, start sub-state 4); record+0 = 0.
0x4f5680	-	other	traced	fn(tribe, cell, check_orders) -> bool: an own person on that cell is preaching (0x4DF0E0), or (check_orders) an own preacher's active group target equals the cell. Duplicate-sermon guard for PREACH_AT_MARKER.
0x4e5900	-	other	traced	Goal evaluator for task 2 (MED_MAN_GET_WILD_PEEPS): only while the map's wildman count 0x89BC76 != 0 (0x4F65D0) and 0x4627F0(tribe,2) (state bit 2, no task 2 running) -> set_sub_struct(task 2, all params 0).
0x4cf2e0	-	other	traced	Task 25 = SEND_ALL_PEOPLE_TO_MARKER (param_a = marker index; supersedes the 'random nearby rally / STATE_DEFEND candidate' reading): lock; commit every tribe person except +0xC 0x100000 (dying) to state 14; first of 23 spiral cells round the marker (0x49C890), 2x2-snapped, with ground kind 0 (0x518200) -> kind-3 template, 0x4359B0, 0x418CE0(14); none found -> release only. No return.
0x4c8c50	-	other	traced	Task 11 = PREACH (STATE_PREACH bit 11; supersedes 'wander/escort near anchor'). From PREACH_AT_MARKER: start sub-state 4 with a given preacher + marker pos. From task 9: start sub-state 2, random point round home (radius (0x9607F8-tribe+0x36C)*4 or 24), nearest preacher 0x4F7DC0(...,0x44). Commit preacher; templates kind 19 (extra 0x202) then kind 17 at the point -> attack-walk there, then sermon (0x43A4D0), repeating. No return.
0x4c7370	-	other	traced	(addendum) State 0 takes CONVERT_AT_MARKER's one-shot target (tribe+0x596 bit 0x40 -> tribe+0x5A6, bit cleared). State 5 abandons unless the shaman is at rest (0x4F25B0). State 8 corrected: casts Convert at the drifting target when (at rest or >3 wildmen there) and it is in Convert range (0x4C2E00), or early while walking with <=3 there if >4 wildmen surround her; n==0 at rest or counter>600 -> stand down where she is. After a cast: move to her own position.
0x4f2430	-	other	named	Task 2's shaman validity check (non-zero = abandon); not read.
0x4f3200	-	units	traced	fn(person) -> bool: inside (+0xE bit 0x80) a class-2 type-4 building (drum or guard tower) on its cell. Worker-finder flag 0x40 rejects tower garrisons.
0x4f61f0	-	units	traced	fn(person) -> bool: inside a building whose type has flag 0x40 (0x5A7270) and whose occupant count +0xA6 >= the type byte 0x5A7248. Worker-finder rejects (do not strip a staffed building; meaning unverified).
0x4f7720	-	units	traced	fn(person) -> bool: linked via +0x9F to a live unit that references it back (+0x7A) as a brave, or whose linked unit is busy (state without flag 0x8); worker-finder rejects.
0x4df1c0	-	units	traced	fn(person) -> bool: state 10 or 33 and its active, not-done group kind is 11 or 25 (melee ring / arrive-detach).
0x4f39d0	-	units	traced	fn(person) -> bool: wrapper of 0x4DF1C0.
0x4f55d0	-	units	traced	fn(person) -> bool: preaching (0x4DF0E0), +0xAF == 0, and within tribe+0x36C cells (squared) of the AI home point (tribe+0x5A2, or +0x36A once anchored).
0x4f6720	-	units	traced	fn(person) -> bool: +0x14 bit 0 ('available'; worker-finders clear it on the unit they claim).
0x4df0e0	-	units	traced	is_preaching(person): state 10 or 33 and its active, not-done group kind is 17, 31 or 32 (corrects 'preacher's extra check in income').
0x4f6af0	-	other	traced	fn(tribe, n): n 1-2 -> tribe+0xBA7 + tribe+0xBA9; n 3-4 -> tribe+0xBAB + tribe+0xBAD; else 999. Plausibly boat and balloon counts (unverified). Task 2 gate.
0x4f5c80	-	other	traced	Per-tribe order lock for AI tasks: if tribe+0x596 bit 0x2 is set, proceed only when this slot owns it (tribe+0x5B3); else take it (always for task type 20, else when 0x4F2290 agrees), then set the record's sub-state to n.
0x4f63a0	-	other	traced	Same order lock as 0x4F5C80, returning bool without setting the sub-state.
0x4f5d10	-	other	traced	fn(tribe, record, n): record sub-state (+0x42) = n. No wait.
0x4c2e00	-	spells	traced	fn(caster, spell) -> cast range in cells (cast_range 0x4C2E30 / 512, rounded toward 0).
0x4627f0	-	other	traced	(addendum) case 11 (task 11 PREACH): no task 11 running, preacher count tribe+0xA2F > 0, and more than 4 free slots. case 2: no task 2 running.
0x4c5cf0	-	other	traced	(addendum) Spawn branch 0x4C5E28: only if attribute 31 (INT_ATTR_USE_PREACHER_FOR_DEFENCE, 0x960809 + tribe*48) != 0 and tribe+0x596 bit 0x8 clear. On a 1-in-2 roll, task 11 (gate 0x4627F0(11), params 0, 0, 1, start 2), else task 15 (gate 0x4627F0(15), start 2).
```
