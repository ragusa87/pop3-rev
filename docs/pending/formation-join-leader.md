# Formation joining, leader, and membership edge cases (wildman, vehicle passenger)
Source: open-populous docs/todo/tick.md:23, :26, :30
- :23 "what the slot distance check (<= 64 difference) compares when a walker joins an existing formation, and which
  slot a newcomer takes (ours: the free one nearest to it)"
- :26 "is the leader stored on the controller or a slot (the tip), and when it drops out is a new one picked (how),
  does the block stop, or dissolve?"
- :30 (static part only) "whether a wildman can ever be in state 10 long enough to be a candidate at all, and whether
  an embarked vehicle passenger is ever reachable by the ring scan"

Status: Q1 answered, Q2 answered (static, from the disassembly), Q3 partly answered (static: wildman no path found;
passenger IS reachable by the ring scan, which corrects the earlier inference; whether a passenger passes every
gate needs the live check below)

Controller fields used below (class 10 type 1, formation): `+0x57` target point (the creating leader's own order
target `+0x53`, copied once), `+0x5D` fixed heading, `+0x5F` speed, `+0x2D` required person type, `+0x68` member
count, `+0x69` first free slot index, `+0x6A` 12 member ids (word, slot order), `+0x82` 12 slot offsets
(signed byte pair, x16 world units, rotated by the heading, current shape), `+0x3B` shape (0 grid, 1 wedge).
There is **no leader field**.

## Q1. Joining an existing formation: the "<= 64" check and the newcomer's slot

### Answer
`find_formation_for_unit` (0x501AB0) walks the tribe's formation-controller list (`tribe+0x88D`) and takes the
**first** controller passing all of:
```text
controller active (+0x2A != 0)
controller.required_type (+0x2D) == joiner.type (+0x2B)
|controller.x - joiner.x| < 2104  and  |controller.z - joiner.z| < 2104      (controller point, not a member)
angle_diff(joiner.heading +0x5D, controller.heading) < 113 / 2048
f = controller.first_free (+0x69);  f < 11
slot_point = controller.point + slot_offset[f] * 16          (the offset as currently built: grid or wedge, rotated)
d_slot = dist2(controller.target, slot_point)                (0x450450: squared distance, wrap-aware)
d_self = dist2(joiner.own_order_target +0x53, joiner.pos)
d_slot - d_self <= 64
```
So the "<= 64 difference" compares **two squared distances to the destination**: how far the slot the newcomer
would get is from the formation's target, against how far the newcomer itself currently is from its own target.
64 is in squared world units (8 units of slack at most), so in practice the rule is: **a walker only joins if the
slot it would take is no farther from the destination than it already is** - a walker already ahead of that slot
never falls back to join a formation behind it; a straggler behind (or level with) the slot joins and then hurries
up to it (SPEED x 1.5, "Formations, guard posts and sidestepping"). The formation's target and the joiner's target
are compared as two separate points (normally the same group order target).

**Slot taken: the lowest-numbered free slot (`+0x69`), never the nearest one.** The joiner's id is written at
`+0x6A[f]`, the count `+0x68` goes up, `+0x69` is recomputed as the next empty index (0x502060 logic, inline), the
joiner gets `+0x76 |= 0x20`, `+0xC |= 0x200000`, and a one-off `+0x5F = controller speed / 2`. Because slot 0 is
always occupied while the formation lives (Q2) and holes are always pushed to the back of their column by the
compaction (Q2), the lowest free index is the front-most row with a gap, row-major: in the grid, row by row, each
row ordered centre, then the heading-512 side, then the heading+512 side (0x501700); in the wedge, the same index
order maps to table 0x5D6BC8 (index: 0 tip (0,0); 1 (-1,-1); 2 (+1,-1); 3 (-2,-2); 4 (+2,-2); 5 (-3,-3); 6 (+3,-3);
7 (0,-3); 8 (-1,-3); 9 (+1,-3); 10 (-2,-3); 11 (+2,-3), units of 128). Index 11 is never given out (the `< 11`
test), so at most 11 members.

**At creation** (`add_unit_to_formation` 0x5018C0 then `formation_enlist_marked` 0x501E90) slots are also handed
out by index, not by proximity: the leader is written first, so it is always slot 0; then the ring 0-3 scan is
re-walked **around the seed unit** (the walker whose join attempt triggered the creation) and every marked
candidate is put in the next free index in scan order (ring by ring outward, the MWSEARCH cell order; within a
cell, that cell's unit chain order). The seed itself, sitting in ring 0, usually gets slot 1 unless it is the
leader or other marked units precede it in its own cell's chain.

### Evidence
- 0x501AB0 read end to end: `+0x2D` vs `+0x2B` compare, the two `0x838` axis tests, `0x4E9B70` heading diff `< 0x71`,
  `+0x69 < 0xB`, slot point built from `+0x3D` + `+0x82[f]` x16, `0x450450(+0x57, slot)` minus the
  pre-computed `0x450450(+0x53, +0x3D)` of the joiner, `<= 0x40` passes.
- 0x450450 read: squared distance, each axis wrapped at 0x8000.
- Join write: 0x501A4B-0x501A94 (slot `+0x6A[+0x69]`, count, first-free rescan, flags, speed/2).
- Create: 0x501990-0x501A2C (leader into `+0x6A[+0x69]` of a fresh controller = slot 0), then 0x501A3B calls
  0x501E90(controller, leader, seed); 0x501E90 clears the leader's mark first, then rescans rings around the seed
  (`[esp+0x20]` = third argument) and enlists each `+0x14` bit 0x10 unit into `+0x6A[+0x69]` while `+0x69 < 11`,
  clearing the mark either way.
- Grid order: 0x501700 per row writes centre, `heading-0x200` side, `heading+0x200` side, row step 0x12 (288 units).
  Wedge table bytes dumped from 0x5D6BC8.

## Q2. The leader: where it is kept, re-pick, stop or dissolve

### Answer
**The leader is not stored anywhere: it is whoever occupies member slot 0 (`+0x6A[0]`, the grid's front centre /
the wedge's tip).** The controller keeps only the slot list; the choice "closest to its own target" happens once, at
creation (`formation_find_leader` 0x501C00: true distance 0x4503F0 from each candidate to its own order target, a
strictly smaller distance replaces the best, so ties go to the first in scan order), and only decides who is put in
slot 0 first.

**When the leader (or any member) drops, there is no re-pick by distance; the slot list is compacted and whoever
lands in slot 0 leads.** In `process_formation_unit` (0x501000), after the drop pass, if the member count went down
this turn:
```text
for each column c in 0..2 (slots c, c+3, c+6, c+9):        # front to back
    for each row r in 0..3: if slot(r,c) empty, move the first occupied slot behind it in the same column up into it
    recompute first_free
if slot 0 still empty:                                      # centre column emptied completely
    take slot 1 if occupied, else slot 2: move it into slot 0, then compact that member's old column (0x501FF0)
re-target every member to controller.point + its (new) slot offset
```
So the new leader is the member directly behind the old one in slot 0's column (slot 3, else 6, else 9); only when
that column is empty does the front member of the next column (slot 1, else slot 2) step across. In the wedge the
same index logic applies, so slot 3 = the left arm's second position moves to the tip. Every member behind a hole
moves up one row in its column, not only the leader's column.

**The block does not dissolve and keeps its own course**: the controller's point, fixed heading `+0x5D`, target
`+0x57` and speed `+0x5F` (all set from the first leader at creation) are untouched by the re-pick - the new leader's
own type/speed/target are not re-read. It dissolves only when 1 or 0 members remain (every member released, cooldown
24, controller freed).

**It does stop briefly.** The point only advances when the slot-0 member is within 72 of it on both axes. After a
re-pick the new leader is a row behind (288 in the grid; 128-256 per axis in the wedge), so that turn: members
already within 72 of their slot get speed 0 (wait), members away from their slot (the new leader and everyone just
moved up a row) walk at their own SPEED x 1.5 straight at the new slot; once the new leader reaches the point the
march resumes at the controller speed. The pause is about one row's distance at 1.5 x SPEED.

In practice the leader drops most often by coming within 568 of its own target, so a formation peels off from the
front: each new slot-0 member is dropped in turn as it gets close, and the block shrinks until one member is left
and it dissolves.

### Evidence
- 0x501000 read end to end. Leader-in-place: 0x5013E2-0x50141D reads `+0x6A[0]` and compares its position to the
  controller point (`< 0x48` each axis); point advance 0x5015FA uses `0x4E6A70(point, +0x5D, slot0.+0x5F)` (that
  member's speed was set to the controller speed in the member pass the same turn).
- Compaction: 0x5012E9 (only if `+0x68` < count at turn start), three column passes 0x5012FA-0x501347 with stride 6
  bytes = 3 slots per row, then 0x501349-0x50137B (slot 1/2 into slot 0, `0x501FF0(controller, column)`), then the
  re-target loop 0x501383-0x5013E0 (`0x4E9E50(member, slot point)`).
- Controller fields written at creation (0x5018C0): `+0x57`, `+0x5D`, `+0x2D`, `+0x5F`, slot list; nothing else
  writes them in 0x501000 (no leader id, no speed/heading recompute).
- Dissolve: 0x501218 `+0x68 <= 1` -> 0x501676 releases each member (cooldown `+0xAB` = 24, `leave_formation`,
  re-aim at its own `+0x53`), frees the controller (0x4EDCF0) when the count reaches 0.

## Q3. Wildman in state 10; vehicle passenger and the ring scan (static)

### Answer
**Wildman: no static path found that puts a type-1 person in state 10.** Both formation entry points require state
10: `add_unit_to_formation` has exactly one caller, `order_execute`'s shared tail (0x432A4E, the state-10 handler),
and the ring scan only marks candidates with `+0x2C == 10`. Every way a person's state is set was checked:
- literal state-10 writes (`mov [x+0x2C],0xA`): only three in the exe, none on a person (0x4791E0 on the unit
  linked at `+0x94` of a building an effect creates, 0x50288E a guard-control controller on itself, 0x50CEA0 an
  effect init);
- no register is loaded with 10 before a state write, no `set_state(x, 10)` call;
- every table-driven person state comes from the per-type default table 0x5A7064 (50-byte stride: wildman 8,
  brave..shaman 10, angel 28; 0x402E30 only swaps the shaman to 0x27 under a flag), so a wildman "returning to its
  default" always gets 8;
- the saved-previous-state restores (`+0x7D`) can only give back a state the wildman already had.
A wildman stops being type 1 when converted, before it ever gets the brave default 10. So a wildman as such is never
a formation candidate (still `(unverified live)`; saved-game loading restores whole records and is not a source).

**Vehicle passenger: reachable by the ring scan - this corrects the "inferred, not traced" sentence in rev/orders.md
"Formation membership".** `board_vehicle` (0x4657D0) never unlinks the person from its cell's unit chain and does
not change its state, and `vehicle_seat_sync` (0x465EA0) moves every passenger to its seat through 0x4EE580, which
unlinks the unit from the old cell's chain and links it at the head of the new cell's chain whenever the cell
changes. So a seated passenger is always in the chain of the cell the vehicle is over, which is exactly what the
ring 0-3 scan (cell array 0x8A03E4, head at cell+6, next at unit+0x20) walks. Whether it is then marked depends on
the scan's own gates: active (`+0x2A == 1`), same tribe and type, state 10, a live order in its current group slot,
not in a formation, `+0x76` bit 0x8 (the current order kind "wants formation" - kind 22 does, the
`order_execute` tail copies it every run), and its own heading-to-target within 113 of the seed's. A seated
passenger keeps its state and order (boarding changes neither), and kind 22 has the bit set, so statically **a
passenger can be marked and enlisted** `(unverified)`. The passenger can also be a seed itself only if its own
`+0x5F` is nonzero, `+0xD` bit 0x8 clear and `+0x65 >= 24` - not traced for a seated person. Once enlisted, the
vehicle's seat sync re-places it every vehicle turn, so it cannot follow its slot; it would most likely be dropped
on a later controller turn by the "> 2048 from its slot" or heading rule `(unverified)`.
`order_execute` itself has an aboard (`+0x9F`) branch near its entry (0x432629, 0x4326D0: an order kind whose
flags byte +0xC bit 0x4 is set checks the vehicle via 0x466F30 and may disembark via 0x466C80) - not traced further.

**What a live check should record** (unit records at 0x8E0428 + id x 0xB3B, id table 0x890390):
1. Wildman: on a level with wild people, sample every type-1 person's `+0x2C` and `+0x76` every turn for several
   minutes, including through a Blast/Swamp push, a failed and a successful Convert, and an AI Convert; record any
   turn where a type-1 has `+0x2C == 10`, or `+0x76` bit 0x20.
2. Passenger: board 2+ braves of one tribe into a boat (or balloon) parked on the shore; then walk 3+ other braves
   of the same tribe on one move order past the vehicle within 3 cells, heading the same way as the passengers'
   own target. Each turn record, for every passenger: `+0x2C`, `+0xA7` (current order kind), `+0x76` (bits 0x8,
   0x20, 0x80), `+0x14` bit 0x10, `+0x9F`, `+0x5F`, `+0x65`, `+0x3D`/`+0x3F`; and for every class-10 type-1
   controller of that tribe (`tribe+0x88D` list): its id, `+0x68`, the 12 ids at `+0x6A`, and on which turn a
   passenger id appears/disappears there. Repeat once with the passengers themselves given a move order (driver
   case: the passenger as seed).

### Evidence
- Callers: `grep "call   0x5018c0"` -> 0x432A4E only; 0x501C00 state test at 0x501D68.
- State writes: scripted scan of dis.txt for `[x+0x2C]` writes (literal and register-sourced, 105 register writes
  classified by their source instruction); default table bytes dumped at 0x5A7064 + 50*type for types 0-8.
- 0x4657D0 read end to end (no unlink call; `+0x9F`, `+0x76` bit 0x80, seat slot, count, tribe copy).
- 0x465EA0 -> 0x466145 `call 0x4EE580(passenger, seat pos)`; 0x4EE580 read: on a cell change, unlink via `+0x20`
  next / `+0x22` prev / cell+6 head, relink at the new cell's head, `+0xC |= 0x20000`.
- 0x501C00 and 0x501E90 read end to end (gates listed above; the scan reads the cell chain directly, no aboard test).
- Remaining (unverified): passenger `+0x76` bit 0x8 / `+0x5F` / `+0x65` while seated; the `order_execute` aboard
  branch; the drop of an enlisted passenger.

## Port to open-populous (later)
- rev/orders.md "Formations, guard posts and sidestepping": replace "slot distance check (<= 64 difference)" with
  "the first free slot (lowest index) is no farther from the formation's target than the joiner is from its own
  (squared distances, 64 slack)"; add "slots are given by index: a joiner takes the lowest free index; at creation the
  leader takes slot 0 and the rest follow in ring-scan order around the triggering walker"; add the leader paragraph:
  "the leader is the occupant of slot 0, not stored; on any drop each column closes up front-to-back, an empty slot 0
  is filled from slot 1 then 2 (and that column closes up); point, heading, target and speed stay those of the
  first leader; the point waits until the new leader is within 72; dissolve only at <= 1 member".
- rev/orders.md "Formation membership: exact type match, never mixed": wildman sentence -> "no path found that sets
  a wildman to state 10 (all person state writes checked); a wildman is never a candidate"; passenger sentence ->
  replace the "off the per-cell list" inference with "a seated passenger stays in the cell chain (seat sync relinks
  it with the vehicle), so the ring scan reaches it; it is marked if its own gates pass (state 10 and its order kept
  on boarding, kind 22 wants formation) - unverified live".
- specs/units.md "Formations": `[ours]` "free one nearest to it" -> the original takes the lowest free slot index
  and only joins when that slot is no farther from the target than the walker; `[guess]` leader line -> "the leader is
  slot 0; when it leaves, the member behind it in the centre column steps up (else the front of the next column), the
  formation keeps its first leader's point/heading/speed and waits for the new leader to reach the point".
- todo/tick.md: remove the `[spec]` items at :23 and :26; add implementation items:
  - "Formation slots by index (units.md "Formations"): a joiner takes the lowest free slot, only if that slot is no
    farther from the formation's target than the joiner is from its own; at creation slots follow the ring-scan order
    after the leader in slot 0; slot 11 never used."
  - "Formation leader = slot 0 (units.md "Formations"): drop the stored leader id and closest-to-target re-pick;
    after a drop close each column up, fill slot 0 from slot 1 then 2; keep point/heading/speed; the point waits for
    the new leader (within 72)."
  - :30 item: narrow to the two live checks above (wildman sampling; passenger enlistment recording), noting the
    static result that passengers ARE reachable; decide later whether ours should let a seated passenger be swept in.

## Catalog rows (coordinator merges)
functions.tsv (replace/extend existing rows):
```
0x501ab0	find_formation_for_unit	units	traced	Join an existing formation: first controller in tribe list +0x88D with +0x2A set, +0x2D == joiner +0x2B, |dx|,|dz| < 2104 (controller point), angle_diff(joiner +0x5D, controller +0x5D) < 113, first free index f (+0x69) < 11, and dist2(controller target +0x57, point + slot[f]*16) - dist2(joiner +0x53, joiner pos) <= 64 (0x450450 squared, wrap-aware): the slot must be no farther from the target than the joiner is. Caller 0x5018C0 then writes the joiner into slot f (lowest free index, never nearest)
0x501000	process_formation_unit	units	traced	(add) No leader field: the leader is the slot-0 occupant (+0x6A[0]); leader-in-place = slot 0 within 72 of the point. After a drop: each column (slots c,c+3,c+6,c+9) closes up front to back, an empty slot 0 takes slot 1 else 2 (then 0x501FF0 closes that column), all members re-targeted; point/heading/target/speed unchanged
0x501e90	formation_enlist_marked	units	traced	fn(controller, leader, seed): clears the leader's mark, rescans rings 0-3 around the SEED and enlists each marked unit (+0x14 bit 0x10) into the lowest free slot in scan order while < 11 (leader already slot 0), speed = controller/2; with controller 0 only clears the marks
0x501c00	formation_find_leader	units	traced	(add) leader = strictly smallest true distance (0x4503F0) to its own +0x53, first in scan order on ties; ring scan walks the cell chains directly (0x8A03E4 cell+6, unit +0x20), no aboard test
0x4ee580	-	units	traced	fn(unit, &pos): commit a position; when the cell changes, unlink from the old cell's unit chain (+0x20 next, +0x22 prev, head at cell+6 of 0x8A03E4) and link at the new cell's head, +0xC |= 0x20000. Used by vehicle_seat_sync for passengers and the thrown-object physics step
0x4657d0	board_vehicle	vehicles	traced	(add) confirmed: no cell-chain unlink and no state change, and vehicle_seat_sync relinks the passenger via 0x4EE580, so a seated passenger is reachable by cell-chain scans (formation ring scan 0x501C00 included)
0x402e30	-	units	traced	fn(person) -> default state: per-type table 0x5A7064 (50-byte stride: wildman 8, brave..shaman 10, angel 28); with 0x89D17C bit 0x2 a shaman gets 0x27 instead
```
