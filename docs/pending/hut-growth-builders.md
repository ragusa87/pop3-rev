# Who fetches wood and builds when a hut grows or is repaired
Source: open-populous docs/todo/buildings.md:116 ("Who fetches and builds when a hut grows or is repaired: its own
occupants automatically, or braves sent by hand")
Status: answered (static; growth's pre-gathering branch and one loop detail unverified, live check below)

## Answer
Short version: **growth is built by the hut's own occupants, dispatched automatically**; **a repair dispatches
nobody**: idle braves nearby take it by themselves after 256 idle turns, or the player sends braves by hand
(right click on the damaged building). In both cases any idle brave of the tribe within range can join, and the
player can always add braves by hand. The computer adds its own periodic sweep.

### Growth (hut size-up, `0x4050C0`, building state 2 only)
```text
every 16 turns (class_counter & 0xF == 0), hut type with a next size (table 0x5A725C), inside > 0:
    grow += 8 * inside
    if grow >= 2400 (type +0x36):
        grow = 2400
        if placement_check(hut) (0x40B4F0):
            remember the 6 occupant ids (+0x86)
            alloc the next size (class 2, type = type +0x34: 1 -> 2, 2 -> 3) on the same spot
            remove the old hut (0x403860: evicts the occupants, unstamps cells; skipped when the old hut has
                +0x14 bit 0x40), delete it (0x4EDCF0)
            new site: stock companion ensured (0x498140, building put in state 1 = under construction),
                stock zeroed then +100 (one load, by fiat) -> 100 of 300
            one command group: order kind 6 "work on" the new site (target the stock companion), flags 0x20
            for each remembered occupant, in slot order:
                stop at the first empty slot or the first one not allowed kind 6 (0x436B90: type mask
                    0x5A7DC4 + 6*22 = 0x4 -> braves only)
                +0xC bit 0x10 (new orders), wipe its orders (0x436CA0), give it the group (0x436D00)
```
- So the people who were inside come out and build the bigger hut themselves; nobody is left inside, and the
  new site neither breeds nor grows (the building's per-turn switch `0x403527` runs door pull / training /
  growth / breeding only in state 2; state 1 runs none of them) until it is built.
- Each of them, on its first turn of kind 6 (`0x495520`), resolves the site's companion and joins its roster
  (`0x4B9CC0(person, companion)`: roster `+0x6A`, count `+0x9A`, up to building type **+0x14**: 6 / 8 / 10 for
  small / medium / large, 16-20 for the others). Then the plan's usual wood-fetch budget applies
  (`0x4B8BB0`: at most `max(1, workers / 2)` out fetching at once; rev/buildings.md "Building construction and
  wear"). A medium site needs 2 more loads (300 - 100).
- Occupants who are not braves cannot take kind 6 and, because the loop stops at the first refusal, also stop
  the dispatch of anyone after them in the slot array (a computer shaman housed in slot 0 would leave the braves
  behind her undispatched) - read from the loop's early exit, (unverified) in play.
- When the site is complete the workers leave the order like any construction (measured on the warrior hut:
  state 17 then idle, 79 turns after completion). Nothing sends them back in: a human tribe's braves are housed
  again only by the hut's door pull (rev/buildings.md "Measured on level 1"), a computer's by its idle housing
  search. (inferred from the absence of any re-entry order; unverified live)

**Pre-gathering before growth** (same function, the `grow >= target` test failed branch):
```text
every 128 turns (class_counter & 0x7F == 0), when grow >= 3/4 of 2400 (1800) and placement_check passes:
    clear +0x14 bit 0x1000
    take the first occupant (6 slots) that is alive and allowed kind 7 (braves only)
    find a tree via the hut's wood-search zone (0x4935C0, zone index kept at hut +0x66; 0x493910)
        no zone: stop; zone search failed (result 3) or zone empty: +0x14 bit 0x1000 (no wood nearby)
    give that occupant three queued groups (secondary slots 0, 1, 2), all flags 0x20:
        kind 7 "gather wood" at the tree, kind 8 "enter building" the hut, kind 6 "work on" the hut
```
So once a hut is three quarters of the way to growing, one of its braves goes out every 128 turns (10.7 s) to cut
a load of wood and comes back in. This is very likely the community's "three pieces start the upgrade, only two
are used" (huts-and-training.md "Huts"): wood fetched ahead of the size-up. Where that wood ends up (kept in the
brave's carry inside the hut and handed to the new site when it is dispatched, or dropped at the door as a pile
the builders then pick up in 3 turns, the 0x4340A0 pile case) is not traced (unverified).

### Repair (a damaged building)
- Any hit (attack wear `0x409300`, burning `0x408B89`, whirlwind/earthquake `0x4980AB`, effects) calls
  `0x498140`: the building keeps (or gets) its stock companion and, if it was in state 2, goes back to **state 1**
  (construction look; its stock already reduced by the damage). The class-2 state-1 entry (`0x4030C0`) evicts
  nobody: the occupants stay inside (inferred: no eviction call on that path; unverified live), and the hut stops
  breeding and growing until repaired (state 1 runs none of those, above).
- **Nobody is dispatched** by the building, the plan or the occupants: the only callers that hand out kind 6 on a
  plan are hut growth (above), `0x43B3C0` (the idle-brave join), the player's pointer action and placement
  queuing, and the computer's own sweeps. The occupants are inside (`+0x9F != 0`) so the idle join never picks them.
- **Idle braves take it by themselves** (`0x4D9BD0`, every turn per person, rev/buildings.md "Measured on
  level 1"): a brave idle for 256 turns in an at-rest state, outside any building, joins the first plan of its
  tribe whose building is missing or in state 1 and whose roster is below type **+0x16** (4 / 6 / 8 for the hut
  sizes, 12 warrior hut...), within 16 cells for a human tribe (48 for a computer); retried every 128 turns. A
  damaged building is in state 1, so this covers repairs exactly like new plans.
- **The player can send braves by hand**: hovering an own building in state 1 (under construction or damaged)
  with a valid companion sets cursor context 0x2|0x40 (+0x80 own) with the companion as target (`0x437010`,
  0x437224); `0x437750` then arms **order kind 6** for it (0x437BC3: ctx 0x2 and 0x80 and not 0x10000 -> kind 6,
  or kind 10 when the building has +0x9C bit 0x8000), kind 6 accepted only when a brave is selected (mask 0x4). A
  click therefore sends the selected braves to repair; they join the roster up to type +0x14 (more than the idle
  join's +0x16 cap), beyond it they only walk there (0x495520 falls back to a plain move). A complete own building
  (state 2) instead arms kind 8 "enter" (or 10), so the same click on an intact hut houses them.
- **Computer tribes** also run `0x4D9B50` per person every ~1024-1279 turns: a brave joins the first own plan
  whose roster is below a quarter of type +0x14; and the AI construct task repairs (open-populous commit "the
  construct task repairs an own building that lost wood first").

## Evidence
- `0x4050C0` read in full (0x4050C0-0x4055EE): the 16-turn growth block, the occupant snapshot (0x405155), the
  kind-6 group (0x4052B7) and the per-occupant loop with its early exit (0x4052C6-0x405303), the 128-turn
  pre-gather block (0x405318-0x4055C9) with the three groups kinds 7/8/6 (0x405561, 0x4055A5).
- Only three callers of `order_set` (0x438730) with kind 6 in the exe: 0x4052B7, 0x405561 (both here) and
  0x43B4BC (`0x43B3C0`); callers of `0x43B3C0`: 0x4D9DD4 (`0x4D9BD0`, idle join) and 0x4D9BB7 (`0x4D9B50`,
  computer-only sweep). Player kinds come through 0x437750 -> 0x444F60 (not order_set call sites).
- Roster join `0x4B9CC0` read (cap = type +0x14, count +0x9A, roster +0x6A), called from `0x495520` at 0x4955A8
  on kind 6's first turn. Type table values read from the exe (0x5A7228, stride 76): +0x14 = 6/8/10/12/20/16/16/
  16/20/2/12/20/16x4 for types 1-16, +0x16 = 4/6/8/9/14/12/12/12/14/2/9/14/12x4 (+0x16 matches the live read in
  rev/buildings.md; both are `BLDG_MAX_BUILD_*` in consts.txt).
- `0x437010` (0x4371C9-0x4372AE) and `0x437750` (0x437BC3-0x437BEE) read for the hover/click; order masks
  0x5A7DC4: kind 6 = 0x4, kind 10 = 0x4, kind 8 = 0xFC.
- Building per-turn state switch 0x403527 (jump table 0x4035F8: state 2 -> 0x40353D door pull/training/vehicle,
  growth, breeding; 3 -> 0x406F40; 4 -> 0x408AB0; 5 -> 0x407060; 6 -> 0x4F1530; state 1 nothing).
- Not traced: what kind 10 does on an own building with +0x9C bit 0x8000 (0x497A30); where pre-gathered wood goes;
  `0x403860`'s skip condition (+0x14 bit 0x40, the "entering jam" flag) during growth.

## Port to open-populous (later)
- rev/buildings.md "Growth": after the pseudocode, add "Who builds it": the old hut is replaced by a construction
  site; its occupants (braves, in slot order, stopping at the first non-brave) come out with a kind-6 order on the
  site and join its roster (cap type +0x14); idle braves within 16 cells may join too (cap +0x16), and the player
  can add more by clicking the site. No breeding or growth until built; the builders are not sent back in.
  Add the 128-turn pre-gathering paragraph (one occupant fetches a load once grow >= 1800; +0x14 bit 0x1000 when
  no tree is reachable).
- rev/buildings.md "Building construction and wear": add a "Repairs" paragraph: damage puts the building in state
  1, occupants stay inside, nobody is dispatched; idle braves join after 256 idle turns (16 cells human / 48
  computer), the player sends braves by clicking the damaged building (kind 6, braves only), the computer also by
  its 1024-turn sweep and its construct task.
- specs/huts-and-training.md rule 6 ("Growing"): replace "kind changes in place, whoever is inside just stays
  inside ... the hut's own people really do stay all the way through" with the original's behaviour: the people
  inside come out and build the next size (they are its workers); the hut does not breed meanwhile. Add the
  pre-gathering as a sub-point. "Open questions": drop "how many braves fetch and build when a hut grows or is
  repaired"; move it to "Answered since".
- todo/buildings.md: remove the [spec] item at line 116. New items (draft):
  - [ ] Hut growth like the original: the occupants (braves, slot order, stop at the first non-brave) leave the
    hut and become the new site's workers (roster cap type +0x14); no breeding/growth while the site is in
    construction; workers not sent back in at completion (rev/buildings.md "Growth").
  - [ ] Pre-gathering: from 3/4 of the growth target, every 128 turns one occupant brave fetches a load of wood
    and comes back in; "no wood nearby" flag when no tree is found (rev/buildings.md "Growth").
  - [ ] Repairs: a damaged building returns to "under construction" (state 1) and stops its building work
    (breeding, growth, door pull, training) until repaired; occupants stay inside; no one is dispatched; idle
    braves join by the idle rule; a click on an own damaged building with braves selected sends them to repair
    (check `Order` mapping for a click on an own damaged building).
  - [ ] Roster caps: hand-sent workers up to type +0x14 (6/8/10 huts, 16 warrior hut...), idle joiners up to
    +0x16 (4/6/8, 12...); past the cap a hand-sent brave just walks to the site.

## Catalog rows (coordinator merges)
functions.tsv:
```
0x4b9cc0	plan_add_worker	buildings	traced	fn(person, plan_companion) -> bool: already on the roster -> true; else first free slot of the roster +0x6A (bounded by building type +0x14 via companion +0x9E: 6/8/10 huts, 16-20 others) gets the person id, count +0x9A += 1, true; roster full -> false. Called by order kind 6's first turn (0x495520 at 0x4955A8): only a joined worker gets +0x89 = plan, else it just walks to the target.
0x436b90	order_kind_allowed	units	traced	fn(unit, kind) -> bool: (1 << unit type) & order-kind record +4 (0x5A7DC4 + kind*22); units with +0x11 bit 0x8 use record +0xD bit 0x4 instead. Kind 6/7/10 = 0x4 (braves only), 3/8/19/28 = 0xFC.
```
Amendments:
- `0x4050c0`: append "Growth dispatch loop stops at the first empty occupant slot or first occupant refused kind 6
  (0x4052C6-0x405303). Old hut removed via 0x403860 (evicts occupants) unless old +0x14 bit 0x40. 128-turn branch
  (grow >= 3/4 target): clears +0x14 bit 0x1000 first; groups kinds 7 (tree), 8 (hut), 6 (hut) in secondary
  slots 0/1/2."
- `0x437750`: append "ctx 0x2 (plan or own state-1 building, target the companion) with 0x80 and without 0x10000
  -> kind 6 (kind 10 if ctx 0x8000 = building +0x9C bit 0x8000), else 0x13 (0x437BC3)."
- `0x408d20`: correct "-> bool": it returns the points (sum of CONV_<type> over non-output occupants within the
  first `slots` words, 0 if below CONV_<output>), used by enter_building 0x40734E as `n = points / CONV_out`.
