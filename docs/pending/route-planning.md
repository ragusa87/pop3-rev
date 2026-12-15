# Move-order route planning, route following and the failed-route cache
Source: open-populous docs/todo/units.md:78 ("How the original plans a move order's route, and what a walker on a
planned route does when a step is refused (its turn order's "failed-route cache"); ours replans from there")
Status: partly answered (planner outline, route storage, following, replan triggers and the failed-route cache
traced statically; the wall-follower's own leave rule, the smoothing pass 0x422DF0 and the boat-leg details are
open leads)

## Answer

### In one paragraph
The original does **not** run A*. A move order's route is planned once, when the order starts, by a **greedy
line walker with two-way wall following** (a "bug" planner) on the 256 x 256 grid of half-cells (the walkable
quarter-cell grid), first over gentle ground only (spread <= 210) and, if that fails, over all walkable ground
(spread <= 384). The trail is shortened (skips of up to 4 points where a straight 4-connected line is clear),
turned into at most **23 waypoints** (cell centres) and stored in a **shared, refcounted route record** (400
records); a unit holds only a record id and a waypoint index, and a unit sent from (almost) the same cell to the
same goal reuses an existing record instead of searching. Each turn, after the walk step, the unit advances to
the next waypoint once it is within 224 units per axis of the current one. **A refused walk step never replans**:
the physics side-steps (`walk_sidestep` 0x4E9720) and keeps the same route and waypoint. The only replans are
explicit requests (unit `+0xC` bit 0x80000000), served first thing in the person's next turn: reaching the last
stored waypoint while the destination is in another cell (a route cut at 23 waypoints is continued this way), a
boat leg that has gone, or a failed boarding. A search that fails stores its (from cell, to cell) pair in an
**8-slot failed-route cache** for **16 turns**; any search between the same two cells in that time fails at once,
without searching. A failed plan leaves the unit heading straight at its destination with the "no route" flag set,
which the order code turns into person state 33 (Stranded).

### Who plans, and when
```text
set_walk_route(unit, dest)                                    # 0x4E9D80, the only route-planning walk start
    vehicle terrain fix 0x4EC3F0 (not route related)
    plan(unit, dest)                                          # 0x4E9E80
    steer target (+0x57) = current waypoint (+0x53); set re-steer (+0xC 0x1000), clear heading mode (+0xC 0x80)

plan(unit, dest):                                              # 0x4E9E80
    unit.final_dest (+0x4F) = dest
    clear "no route" (+0x10 bit 0x10000000)
    plans_routes = unit +0xC bit 0x2000000 set                # see "Which orders plan" below
                   and not (in a vehicle (+0x9F != 0) with +0x13 bit 0x2)
                   and global 0x895DA6 bit 0x40 clear          # a global "no route planning" switch (unverified role)
                   and one-shot skip flag 0x9557C0 clear       # cleared when seen; no writer found
    per-tribe budget: searches this turn (word 0x9557B6[tribe], +1 per core search, all four zeroed every turn by
        main_loop_inner 0x4EC738) must not exceed the per-controller cap (byte 0x89CE5D for tribe controller type 1,
        0x89CE5F for type 2, tribe +0xC1F); the cap is 0 = unlimited, set to 0 at every level load and never
        written elsewhere -> in practice no budget
    not planning, or over budget -> no route: release the old record, current waypoint (+0x53) = final_dest
    from = unit position, to = dest, both in cell units
    from and to in the footprint of the same building -> no route (walk straight)
    from cell in a building footprint (cell flag 0x200) -> from = that building's door point (0x4044B0)
    to cell in a building footprint and 0x518070(to) -> to = its door point, "adjusted" = 1
    in a vehicle -> from = the vehicle's position
    else from cell / to cell on a shore shape (coast table 0x5AA328 bits 0x3C) -> moved one cell (512 units) along
        a direction derived from 0x4655F0 (+180 deg); the to-side sets "adjusted" (direction meaning unverified:
        presumably off the water)
    adjusted -> final_dest = adjusted to; +0x10 |= 0x4000000
    id = find_shared_route(unit, from, to) or search_route(unit, from, to)    # 0x4EA550, 0x4EA970
    found -> clear the replan request (+0xC bit 0x80000000); release the old record; take id (refcount +1,
             in-use count 0x9557B0, last id 0x9557AE); waypoint index (+0x67) = 0; +0x53 = waypoint 0's centre;
             0x4EA300 (vehicle/passenger flag +0xC 0x8000000); then one follow step 0x4EADC0 at once
    none  -> release the old record; +0x53 = final_dest (heads straight at it); "no route" stays set if the
             search set it
```

**Which orders plan.** On (re)entering an order, 0x432DF0 copies the order kind's flag word (22-byte kind table
0x5A7DC0, dword at +0xA) bit 0x1000 into the unit: bit set -> `+0xC` bit 0x2000000 cleared (no planning), else set.
Read from the exe table: kinds **11** (melee ring / guard post), **12** (no-op), **19** and **21** (attack, generic and
auto-scan) have bit 0x1000, so attackers and guard posts steer straight at their target (side-stepping only);
every other kind (move 3, enter building 8, the work kinds, ...) plans. Also set directly by kind 30 (0x43DAA0),
person state 38 (0x4DF670) and 0x4F1500; cleared by the angel (0x4DBA69), pre-fight (0x518C2F) and the attack-order
start (0x51B271).

### (a) The planner
```text
find_shared_route(unit, from, to):                                        # 0x4EA550
    the unit's current record is pinned (flag 0x4) -> keep it
    scan the in-use records (refcount > 0, not pinned, not the unit's own), from the last assigned id downwards:
        start == from and goal == to (both cells)                          -> reuse
        goal == to, the record has no boat leg / vehicle goal (flags & 3 == 0), the unit is not in a vehicle,
        and |start - from| <= 1 cell on each axis (torus-wrapped)          -> reuse (walks from waypoint 0)
    none -> 0

search_route(unit, from, to, mode):                                       # 0x4EA970
    failed-route cache hit (from cell, to cell) -> set "no route", return 0             # see (d)
    find a free record (refcount 0) among 400, starting after the hint 0x9557AC (circular); none -> return 0
        (no "no route" flag, no cache entry: the unit simply walks straight)
    vehicle routing (tribe +0x93D bit 0x20, unit not +0x10 bit 0x8, not +0x15 bit 0x20, not in a vehicle):
        trip with 0x450590(from, to) > 100 (a squared distance in byte units, so about 5 cells; scale unverified)
        -> look for an own vehicle with a free seat within 0x800 of the start (0x466920) and plan to it first
    else / that failed: ground search 0x420840 (mode 0; boat legs allowed when the tribe has +0x93D bit 0x20)
    failed and vehicle routing: try a vehicle 0x800..0x2800 away the same way
    success -> record.start/goal = the search's endpoints, flags bit 0x2 = goal is a vehicle, bit 0x1 = some
               waypoint is on water; count = min(waypoints, 23); copy them; return the record id
    failure -> cache (from, to) for 16 turns, set "no route", return 0
```

```text
ground_search(mode, unit, from, to, out, boats_ok) -> 0 found, 1 failed            # 0x420840
    (functions.tsv's "1 if a route was found" is inverted: 1 is the failure)
    start/goal marked land or water (coast table bit 0x1; a water start counts as "on a boat" only if a boat is
        there, 0x4665C0)
    from == to (same cell) -> found, no waypoints
    a land walker whose goal is water (coast bit 0x2) -> failed
    path-list cap 0x9557BE = 200 points (0xC8, set at every level load for both controller types)
    goal images: the torus is 256 byte units wide; 0x420DD0 makes 2 or 4 copies of the goal shifted by
        0, +-0x100 per axis, the shorter way round first
    for each goal image:                                                   # stop at the first success
        for each terrain pass (boats: may add a "boarding" pass)
            for bitmap in [shallow (0x96CABA, spread <= WALK_ALT_DIFF2_SHALLOW 210),
                           normal  (0x96AABA, spread <= WALK_ALT_DIFF2 384)]:
                core_search() -> found / failed
    found -> drop repeated points, shortcut pass 0x421B70, pass 0x422DF0 (not traced), emit waypoints 0x421960
```
So the planner prefers a route over gentle ground; it falls back to the full walkable map only when the gentle one
has no route. That is its only "cost"; there is no per-step cost and no shortest-path guarantee.

```text
core_search():                                                            # 0x421130
    grid: half-cells (the 256 x 256 quarter-cell grid of the walkable bitmap), positions unwrapped (+0x1400)
    steps: 4-connected, (0,+1) (+1,0) (0,-1) (-1,0) (table 0x59BD90, 10-byte entries)
    iteration budget 1500 (0x59BD8C = 0x5DC): +1 per straight step, +2 per wall-follow round
    goal area: the goal cell's 3 x 3 neighbourhood of half-cell points (0x420F80) is used for the boat case;
        otherwise the goal point itself (within 1 on each axis when on water)
    loop:
        next straight step toward the goal: a 4-connected Bresenham staircase (0x421F30: two step directions
            chosen by an error term)
        step open (0x422020 verdict 0) -> append to the trail; trail full (200) -> fail; at goal -> found
        step blocked -> start two wall followers at once, one turning left and one turning right
            (directions (d-1)&3 and (d+1)&3); advance both one step per round (0x4222D0) until one reports it
            left the wall (state 1) or both are stuck (state 2) or the budget is spent
            the winning follower's trail is de-duplicated, shortcut (0x421B70) and appended (0x4229A0); then
            the straight walk resumes from its end
    budget spent -> fail
```
Leave-the-wall rule inside 0x4222D0 is not traced (open lead).

**What is blocking** (per half-cell step, 0x422020; a per-search one-cell verdict cache avoids re-testing a cell):
```text
walkable bitmap bit clear (current pass: shallow or normal)   -> 3 blocked (steep, flag 0x4 no-access, flag 0x80000)
land walker (search point mode 0):
    unit +0x10 bits 0x10007 clear: cell flag 0x200 (building footprint) -> 1 blocked
    unit +0x10 bits 0x10007 set:   building cell -> 0x517F10 decides (not traced)
    water cell: shore shape with boats allowed and an own boat there (0x4663C0) -> "board here"
                otherwise -> 4 blocked
on water (mode 1): land cell -> 5 unless boats allowed and the boat can land there (0x464F90) -> "land here";
                   sea cells -> 0x465510 (not traced) else 6
```
Only the building footprint (flag 0x200) blocks, not the ring around it, so a one-cell lane between two buildings
is walkable; diagonal moves do not exist, so two blocked cells touching at a corner seal the gap.

**Waypoints** (0x421960): the trail points become waypoints (start, goal, then up to 200 points, a 4-byte entry
each: x, z in half-cell units, mode byte 0 land / 1 water); two consecutive points 128 or more apart (a torus
seam jump) get their midpoint inserted. For order kinds with flag bit 0x4000 a route ending on a boat landing has
its last one or two points trimmed and the unit gets +0x10 bit 0x4000000 (not traced further). The record keeps
the first 23.

**Shortcut pass** (0x421B70): from each point, try to jump 4, then 3, then 2 points ahead: if the straight
4-connected staircase from the point to that later one (0x421CB0, same step rule and same blocking test) is open
and both are in the same mode, the points in between are dropped; repeat until nothing changes. A local window,
not a full line-of-sight straightening.

### (b) Stored route
Shared pool at 0x955C29, record id 1..400, record = 0x955C29 + 0x6D * id (id 0 = no route; the 400 records span
0x955C96..0x960679):
```text
+0x00 i16  refcount (units using it); 0 = free
+0x02 u8   flags: 0x1 has a water waypoint, 0x2 goal is a vehicle, 0x4 pinned (set by 0x4EA400 for the stranded
           escape 0x4D9650; a pinned record keeps its flags when its refcount drops to 0 and is kept by its
           owner's next plan); zeroed when the refcount reaches 0 unless pinned
+0x04 4 B  start (x, z, mode, -)       +0x08 4 B goal (x, z, mode, -)
+0x0C 23 x 4 B waypoints (x, z, mode, -), x/z in half-cell units; used as the cell centre
           ((v & 0xFE) + 1) << 8 (0x4EA4C0)
+0x6C u8   waypoint count (0..23)
pool counters: 0x9557B0 records in use, 0x9557AE last assigned id, 0x9557AC next-free hint
```
On the unit: `+0x63` i16 record id, `+0x67` i8 waypoint index, `+0x4F` final destination, `+0x53` current
waypoint (world position), `+0x57` steering target, `+0x65` side-step streak (zeroed by every plan).
Releasing (0x4EA460, also inline in many places): id and index to 0, refcount -1. Called on heading changes
(burning, state 23), building entry, and every place listed under 0x4EA460's callers.

### (c) Per-turn following
`0x4EADC0`, called at the end of every person physics turn (0x4E786E, after the walk step) and by the vehicle
movement pass (0x4E8818); skipped without a record or with `+0xE` bit 0x8:
```text
target = centre of waypoint[index] (the record start if count == 0)
radius (per axis, |d| <= radius):
    on foot, current waypoint on land, next on land (or last)      -> 224 (0xE0)
    on foot, next waypoint on water / current on water / vehicle goal -> 576 (0x240) and a boarding action
    in a vehicle: landing waypoint -> 576 + disembark action; water waypoint -> 224 (576 before a landing)
not yet within radius:
    every 16 turns (class_counter & 0xF == 0), on foot: if a boat leg's boat has gone (0x4EBAB0)
        -> replan request (+0xC bit 0x80000000)
within radius, plain land step:
    last waypoint (index (+1 when looking ahead) >= count - 1):
        final destination in the same cell -> release the record; +0x53 = +0x57 = final destination
                                              (steer to the exact point); re-steer
        else                                -> replan request (route kept)       # route cut at 23, or partial
    else: index += 1; +0x53 = +0x57 = centre of waypoint[index]; re-steer (+0xC 0x1000), heading mode off
within radius, boarding/landing waypoint: board the boat there (0x4663C0/0x4664C0 + board_vehicle 0x4657D0)
    or disembark; failure -> replan request
passengers of a vehicle copy its record id/index/target or are given a replan request (0x4EB3A3..)
```

### (d) A refused step, replans and the failed-route cache
- **Refused walk step** (person physics 0x4E6D00, step check `step_cell_verdict` 0x5178D0 verdicts 1-4: building,
  flag 0x4, steep quarter, water): `walk_sidestep` 0x4E9720 tries side headings (2 passes x 11 tries at +-170,
  +-340 ... +-1020 of 2048); the first legal one is taken for a timed detour, after which the unit re-steers to
  `+0x57`, the same waypoint. None legal: it stands (and starts the steep slide if on a steep quarter). **The route,
  record and waypoint index are untouched; no search runs.**
- **Replan request** (`+0xC` bit 0x80000000): served at the top of every person turn, in 0x4D42A0 (called first
  by `unit_processing_class_1_person` 0x4D32BB): bit set -> clear it; unless in heading mode (`+0xC` bit 0x80),
  `set_walk_route(unit, final destination +0x4F)` from where the unit stands. Set by: the follower (last
  waypoint not in the destination's cell; boat leg gone; boarding failed), and vehicle code for passengers
  (0x463FCC, 0x466897, 0x4E8804). A ground change sets no replan request.
- **Failed plan**: `+0x10` bit 0x10000000 ("no route") stays set and the unit heads straight at the destination.
  `order_execute` reads it every turn (0x4325F4) and the (re)commit helper 0x432260 then puts the unit in person
  state 33, Stranded (0x4324A2), unless `+0xE` bit 0x10 (rev/people.md "Stranded").
- **Failed-route cache**: 8 slots of 10 bytes at 0x955BD9 (cleared at level start, 0x4EC6AC):
  ```text
  +0 i16 timer   +2 u8 from x   +3 u8 from z   +6 u8 to x   +7 u8 to z      (x/z in byte units, even = a cell)
  lookup (every search_route, before anything else): a slot with timer != 0 and the same from cell and to cell
      -> fail at once: "no route" set, no search, no record
  insert (when the whole search_route failed, vehicle retries included): the slot with the smallest timer
      (an expired one first; ties: the lowest slot) gets timer 16 and the pair
  expiry: 0x4EC390, every turn (rev/turn.md step 25): each non-zero timer -1 -> an entry lives 16 turns (1.33 s)
  key: the two cells only (after the door / shore adjustments) - not the unit, tribe or mobility
  ```
  Its effect: when a whole group is sent to a point that cannot be reached, only the first member searches; the
  others (same from cell) fail instantly for 16 turns; and a stranded unit's escape attempts or a replanning unit
  at the same spot do not re-run a failing search every turn. It does not cache successes (the shared records do
  that).

### What it means for ours (open-populous)
Our "replan cell by cell after a refused step" is `[ours]`: the original keeps its route and side-steps. If we
want the original's feel: plan once per order (gentle ground first), follow waypoints with a 224-per-axis box,
continue a long route from its last stored waypoint, and cache failed (from cell, to cell) pairs for 16 turns.
Sharing one route among units sent from the same cell to the same goal is the original's version of the "group
moves could share a flow field" item. Attack and guard-post orders do not plan at all in the original.

## Evidence
- Static reading of `D3DPOPTB.EXE` (objdump): 0x4E9D80, 0x4E9E80 (whole), 0x4EA300, 0x4EA3B0/0x4EA400 (assign,
  pinned), 0x4EA460, 0x4EA4C0, 0x4EA550 (whole), 0x4EA6B0/0x4EA920 (probe helper), 0x4EA970 (whole), 0x4EADC0
  (first ~600 of 900 lines, the land and boarding branches; vehicle branches skimmed), 0x4EBAB0, 0x4EC390,
  0x4EC738 (budget reset), 0x420840 (whole), 0x420DD0, 0x420F80, 0x421130 (whole), 0x421960, 0x421B70, 0x421CB0,
  0x422020 (whole), 0x4D42A0 tail, 0x4D32B0 head, 0x4E6D00 step/sidestep section, 0x432DF0 (kind flag),
  0x432470..0x4324B5 and 0x4325F4 (no-route reads), load sites 0x42B60E/0x42C1E8/0x42C89F (caps 200 and 0).
- Data read from the exe: 0x59BD8C = 1500; step table 0x59BD90 = (0,1),(1,0),(0,-1),(-1,0); kind flag table
  0x5A7DC0 (kinds 11, 12, 19, 21 have bit 0x1000); WALK_ALT_DIFF2 384 at 0x5AA450 and WALK_ALT_DIFF2_SHALLOW 210 at
  0x5AA454 (consts.txt).
- Cross-checks: `build_walk_bitmap` 0x422A60 builds both bitmaps; this resolves its "0x96CABA: no reader found"
  (the route search's first pass and 0x422AB1 are its readers).
- Corrections to existing rows: 0x420840 returns 1 on FAILURE (0 found), works on half-cells, and is a greedy
  + wall-follow search, not a cell-level flood/A*; 0x4EA970's "claims a free path record" is a lookup only (the
  record is taken by the caller incrementing its refcount).
- (unverified) / open leads:
  - the wall follower 0x4222D0 (when it leaves the wall, states 1/2/3, its 0xA3E/0xA34/0xA42 fields) and
    0x4229A0 (append of the follower trail); 0x422DF0 (second post-pass, calls 0x419480 when 0x96EABF);
  - 0x421DA0 (lost-unit recovery reachability check, uses WALK_ALT_DIFF2) and 0x494D10 (the only other caller of
    0x420840);
  - boat legs: 0x4663C0/0x4664C0/0x4665C0 (boat at a cell), 0x464F90 (can land), 0x465510, 0x466920 (own vehicle
    with a free seat near a point), tribe +0x93D bit 0x20 (reads as "routes may use vehicles"), the trim for kind
    flag 0x4000 and +0x10 bit 0x4000000;
  - 0x517F10 (building cell for units with +0x10 bits 0x10007), 0x518070 (when a building target snaps to its
    door), 0x4655F0 (shore nudge direction);
  - the distance unit of the "trip longer than 100" test in 0x4EA970 (0x450590 is a squared byte-unit distance,
    so 100 would be 10 byte units = 5 cells - to confirm);
  - 0x895DA6 bit 0x40 and 0x9557C0 (no writer found for either in direct addressing);
  - completeness of "nothing else replans": readers of `+0xC` bit 0x80000000 were searched by pattern (`test byte
    +0xF,0x80`, `test reg,0x80000000`, sign tests); only 0x4D42A0 serves it. Indirect or unusual tests could be
    missed. Live check worth doing: block a walker's route mid-way with a building and watch `+0x63`/`+0x67`/
    `+0xC` (expect: same id and index, side-steps, no replan).

## Port to open-populous (later)
- rev/people.md: new section "Route planning and following [exe]" after "Walkable slope" with (a)-(d) above
  (behaviour level; addresses as in the rest of the file). In "Walkable slope", replace "A second bitmap with
  WALK_ALT_DIFF2_SHALLOW (210) is built too; no reader was found." with "The route search reads it first: a route
  over quarters with spread <= 210 is preferred, the 384 map is used only when that finds none (rev/people.md
  "Route planning and following")."
- rev/turn.md "Order of work inside a turn" step 25: "failed-route cache countdown (8 slots, (from cell, to cell),
  16 turns; rev/people.md "Route planning and following")"; and note the person turn starts with serving a
  replan request (0x4D42A0).
- rev/orders.md "Order kinds": add a column or note: kinds 11, 12, 19, 21 walk without a route (kind flag 0x1000).
- specs/units.md "Pathfinding": replace the `[ours]` sentence with the original's rule: a refused step never
  replans in the original (side-step, same waypoint); a route is replanned only from its last stored waypoint
  (23-waypoint cap) or when a boat leg fails; failed (from, to) cell pairs are cached for 16 turns. Keep our A* as
  `[ours]` (the original is a greedy wall-follow planner that prefers gentle ground); mention that the original
  shares one route among units from the same cell to the same goal.
- todo/units.md: remove the `[spec]` item at line 78. New items (draft):
  - [ ] Refused step: follow the original - side-step and keep the route instead of replanning; replan only when
    the last stored waypoint is reached away from the target (rev/people.md "Route planning and following").
  - [ ] Failed-route cache: remember a failed (from cell, to cell) search for 16 turns, 8 entries, oldest replaced;
    a hit fails at once (unit Stranded) without searching.
  - [ ] Route prefers gentle ground: search over quarters with spread <= 210 first, 384 only as a fallback.
  - [ ] Attack (kinds 19/21) and guard-post (11) orders steer straight with side-steps, no route (check against
    our attacker `approach`).
  - [ ] Group move sharing: reuse a planned route for a unit starting within one cell of another's start with the
    same goal (relates to the flow-field item).

## Catalog rows (coordinator merges)
functions.tsv (replace the existing rows for 0x420840, 0x4EA970, 0x4E9D80 with these; add the rest):
```
0x420840	-	units	traced	`fn(mode, unit, from, to, out, boats_ok) -> 0 found / 1 failed` (correction: 1 is FAILURE). Ground route search: same cell -> found; land walker with a water goal -> failed; for each torus goal image (0x420DD0, 2 or 4, shorter way first) and each bitmap (shallow 0x96CABA spread<=210 first, then 0x96AABA <=384) runs the core 0x421130; found -> de-dup, shortcut 0x421B70, 0x422DF0, waypoints 0x421960 (0x9557D0: start, goal, points, count at +0x408). Path-list cap 0x9557BE = 200
0x420dd0	-	units	traced	route search init: unwrapped endpoints (+0x1400), goal image offsets per axis (0/+-0x100, shorter way round first) -> 2 or 4 images (0x6513D5)
0x420f80	-	units	traced	route search per goal image: goal = to + image offset; fills the 3x3 half-cell goal neighbourhood 0x651370 (used for boat landings)
0x421130	-	units	traced	route search core: greedy 4-connected staircase toward the goal (0x421F30), blocked step -> two wall followers (left/right, 0x4222D0) until one leaves the wall; trail 0x650944 (cap 200); budget 1500 (0x59BD8C, +1 per step, +2 per follower round); 0 found, 1/2 failed; counts searches per tribe 0x9557B6
0x421960	-	units	traced	route search output: trail -> waypoints at 0x9557D8 (x, z, mode), count 0x955BD8; inserts a midpoint across a torus seam jump (>= 128); trims a boat-landing ending for order kinds with flag 0x4000 (sets 0x6513DB -> unit +0x10 0x4000000)
0x421b70	-	units	traced	route shortcut pass: from each trail point try to jump 4/3/2 points ahead when the straight staircase (0x421CB0) is open and same mode; repeats until stable
0x421cb0	-	units	traced	fn(a, b, mode) -> 1 if the 4-connected staircase line from a to b is open (0x422020 on every step)
0x421f30	-	units	traced	route search: set up a 4-connected Bresenham staircase toward a point (two step directions 0x6513C0/0x6513C4, error terms 0x6513C8/CC/D0)
0x422020	-	units	traced	route search step test on the HALF-CELL grid (byte units; bitmap bit x + z*256): bitmap clear -> 3; land walker: building cell (0x200) -> 1 (units with +0x10 0x10007: 0x517F10), water -> 4 unless an own boat to board (0x4663C0, boats allowed); on water: land -> 5 unless the boat can land (0x464F90); caches the last cell's verdict per search
0x4222d0	-	units	named	route search wall follower step, fn(side 0/1); states 3 following, 1 left the wall, 2 stuck (leave rule not traced)
0x4d42a0	-	units	traced	(add to the existing row) tail: serves the replan request - if +0xC bit 0x80000000: clear it and, unless heading mode (+0xC 0x80), set_walk_route(unit, +0x4F) from the current position. First call of every person turn (0x4D32BB)
0x4e9d80	set_walk_route	units	traced	the only route-planning walk start: 0x4EC3F0, plan 0x4E9E80, +0x57 = current waypoint, re-steer 0x1000, heading mode off
0x4e9e80	plan_walk_route	units	traced	sets +0x4F, clears no-route; plans only with +0xC 0x2000000 (per order kind, 0x432DF0) and no global/one-shot skip; per-tribe per-turn cap (0x89CE5D/F, always 0 = unlimited); door/shore endpoint adjustment; shared record 0x4EA550 else search 0x4EA970; found -> takes the record, index 0, +0x53 = waypoint 0, one follow step; none -> +0x53 = +0x4F (straight)
0x4ea300	-	vehicles	traced	after a plan: +0xC bit 0x8000000 set for a passenger whose vehicle route has a waypoint on land (meaning not traced)
0x4ea3b0	-	units	traced	take route record id for a unit: refcount +1, index 0, clear pinned
0x4ea400	-	units	traced	same as 0x4EA3B0 but marks the record pinned (flag 0x4); used by the stranded escape 0x4D9650
0x4ea4c0	-	units	traced	fn(id, index, out): centre of waypoint[index] ((v&0xFE)+1)<<8, or of the record start when index >= count
0x4ea550	-	units	traced	shared-route lookup: keeps a pinned current record; else an in-use record with the same start and goal cells, or the same goal, no boat/vehicle flags, unit not in a vehicle and start within 1 cell
0x4ea970	-	units	traced	route planner: failed-route cache (8 x 10 B at 0x955BD9, (from, to) cells) hit -> no-route bit, 0; free record (400 x 0x6D at 0x955C29+0x6D*id, refcount 0) else 0 without caching; vehicle routing for tribe +0x93D 0x20 (0x466920 within 0x800, then 0x800-0x2800); ground search 0x420840 (1 = failure); success fills start, goal, flags (0x1 water point, 0x2 vehicle goal), min(n,23) waypoints; failure caches the pair with timer 16 and sets +0x10 0x10000000
0x4eadc0	-	units	traced	route follower, end of every person physics turn (0x4E786E) and vehicle pass (0x4E8818): within 224 per axis (576 at boat legs) of waypoint[index] -> next waypoint; last one: destination in the same cell -> release, steer to +0x4F; else replan request +0xC 0x80000000; every 16 turns checks boat legs (0x4EBAB0); boarding/landing at water waypoints
0x4ebab0	-	vehicles	traced	fn(unit) -> 0 if a remaining water waypoint (or the vehicle goal) of its route has no boat any more (0x4663C0)
0x4ec390	-	units	traced	failed-route cache countdown: each non-zero timer -1 every turn; entries (timer 16) expire after 16 turns
0x422a60	build_walk_bitmap	units	traced	(correction to the existing row) 0x96CABA (WALK_ALT_DIFF2_SHALLOW 210) IS read: the route search's first pass (0x420B54); 0x96AABA (384) is the fallback pass and the step check
0x432df0	-	units	traced	(add to the existing row) also sets unit +0xC bit 0x2000000 (plan routes) unless the kind flag word (0x5A7DC0+0xA) has bit 0x1000: kinds 11, 12, 19, 21 walk without a route
```
