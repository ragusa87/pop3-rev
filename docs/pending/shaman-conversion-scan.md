# The shaman's own look (the "preacher scan" during some orders)
Source: open-populous docs/todo/combat.md:14 ("which orders make her run the preacher's conversion scan ('shaman
-> 0x51E7B0 only during some orders'), and what it does for her")
Status: answered (static). The radius for a player-given order is open: it depends on a group flag that was not
traced for the player path.

## Answer

The shaman has **no melee look at all**. In the per-person auto-attack check (`0x4D4690`) she never reaches the
melee scan `0x51E5E0`. Her type has its own branch (`0x4D479E`):
```text
on her rhythm (person table +0x2F for the shaman = 3: class_counter & 3 == 0, every 4 turns), not busy (0x4D44E0),
radius 0x51FF60 != 0, global 0x895DA7 bit 0x2 clear, not a ghost (a ghost takes 0x51E6F0 instead):
  if her current order's kind (cached +0xA7) is 4, 19 or 28:  run 0x51E7B0
  else: nothing
```
- **The orders**:
  - **19, attack a place**: the player clicks a cell where an enemy stands still, or an AI template.
  - **28, attack this person**: the player clicks an enemy person.
  - **4**: handler `0x433800`, issuer not found. Likely the "doing" half paired with move kind 3, so in practice
    rare or never (unverified).

  Not during a plain move (3), a self-issued attack (21), casting, guarding or idling.
- **What `0x51E7B0` does for her**: the function has two modes. Mode B (sit down ordinary followers, building
  visits) needs `self+0x2B == 4`, i.e. a preacher. For the shaman both mode flags stay clear, and she runs only the
  first scan, `0x51F030` mode A. That scan **converts nobody**. It is an enemy-priest spotter:
```text
r = 0x51FF60(self) rounded down to even   (same square as the melee scan: (r+1) x (r+1) cells round her cell,
                                           row by row, first match wins)
match = a class-1 person of type 4 (preacher) or 7 (shaman) that is
        not in a fight (+0x9D == 0), not +0xC bit 0x800000, its state not flagged 0x4 in 0x5A6F7A (state table byte 1),
        alive (+0x6E > 0), visible (+0xC bit 0x10000 clear), of another tribe and not allied (0x9608B6),
        neither disguised as the other's tribe (0x4DE7B0 both ways), +0x11 bit 0x10 clear,
        and not claimed (+0x9F == 0)
found -> she gives herself an attack order: kind 21 at her own cell with radius r, flag 0x20, as her PRIMARY
         group (group_assign slot -1 releases her current attack order), sets +0xC bit 0x10, and runs the
         ghost-double hand-off 0x520480; kind 21 then runs the ordinary attack handler 0x51A2A0
         ("Starting a melee") round that cell
```
  The looker-type table inside `0x51F030` allows every looker type except the angel against a preacher or shaman.
  The shaman case falls through to "OK". The "same-tribe person in state 23" out-parameter (arg 6) is off for her.
- **Net**: while the shaman is on an attack order (kind 19 or 28), every 4 turns she checks her surroundings for an
  enemy preacher or shaman that is free (not fighting, not claimed). If she finds one, she drops her order and
  attacks it instead (self-issued kind 21 round her own cell). She never preaches, never seats listeners and
  never starts a conversion roll, and she ignores ordinary enemies with this look. It is a target switch toward
  enemy priests while attacking.
- **Radius**: `0x51FF60` reads byte +3 of the active group's order record (`0x5A7DC0 + kind*22 + 3`):
  - 1 -> full sight `+0x18`;
  - 2 -> sight at work `+0x19`;
  - 3 -> sight at work + 2;
  - anything else -> 0.

  This applies only in state 10, with group flag `+0x1` bit 0x20 clear. Otherwise (bit 0x20 set, or not in
  state 10) it is full sight. For the shaman, sight is 3 and sight at work is 1 (person table `0x5A7078`/`0x5A7079`
  + 50*type). Kinds 4, 19 and 28 all have byte +3 = 2. So:
  - group flag 0x20 clear: r = 1 -> 0, **her own cell only**;
  - group flag 0x20 set: r = 3 -> 2, a **3x3-cell** square.

  `order_set` ORs its `extra_flags` into group `+0x1`. Self-issued auto-attacks pass 0x20, and the AI templates
  (`0x4359B0`) pass 0. The player's order passes template byte +1 from `0x444F60` (`0x435CB0` -> `0x438730`), which
  was not traced. So the radius for a player-given attack is open (unverified).

### Side finding (combat.md "Auto-attack" radius table looks wrong)
The bytes read from the exe this session for byte +3 per kind (base validated by the type masks at +4: kind 3 =
0xFC, kind 7 = 0x04 braves, kind 33 = 0x80 shaman):
```text
0-2: 0   3-10: 2   11: 1   12-15: 2   16-18: 1   19-20: 2   21: 1   22-24: 2   25: 1   26: 2   27: 3   28-29: 2
30-32: 1   33: 3   34: 2   35: 3   36-38: 0   39: 4 (-> 0)
```
rev/combat.md "Auto-attack" says something else: "0 or 4 -> no scan: kinds 0-5, 7-21 odd, 23, 25-31 odd, 33, 35,
37, 39...; 2 -> kinds 6-20 even, 24-30 even, 38; 1 -> kinds 22, 32, 34, 36". It also has no value 3, which
`0x51FF60` handles (+2 on sight at work). That table disagrees with the bytes and should be re-checked and
replaced. Coordinator: worth a second pair of eyes; the read is `0x5A7DC3 + kind*22`, exactly the address
`0x51FFCC` uses.

### Also corrected
- functions.tsv `0x51F030`'s "mode A ... in half sight radius" is not right: `0x51E7B0` passes the radius rounded
  down to even, not halved. The "half" only comes from the 2-units-per-map-cell stepping, the same as the melee scan.
- `0x51E7B0`'s row says several 0x4D4690 branches call it "when ... its cached order-kind is 0x1c/0x13/0x4". That
  branch is the shaman's own (type 7) branch, not a generic one. Preachers reach it from their own branch (type 4,
  skipped only on a kind 17/31/32 order with `+0x76` bit 0x40). No other type reaches it.

## Evidence
- Static, this session:
  - `0x4D4690`-`0x4D47C5` (full per-type dispatch);
  - `0x51E7B0` (whole function);
  - `0x51F030` mode A (`0x51F05C`-`0x51F28A`) and the start of mode B;
  - `0x51FF60` (radius selection);
  - exe tables `0x5A7DC0` (order records) and `0x5A7078`/`0x5A7079`/`0x5A708F` (person sight and rhythm);
  - `order_set` `0x438730` (flags ORed into group +1);
  - `0x435CB0` -> `order_set` flag = template byte +1.
  - Kinds 19/28 = attack cell / attack person: rev/orders.md "Order validation".
- Unverified: the issuer of kind 4; the player-order group flag (radius own cell vs 3x3); live confirmation (a
  player shaman sent to attack, with an enemy preacher walking next to her: she should switch to it; an ordinary
  enemy next to her should not cause a switch).

## Port to open-populous (later)
- rev/combat.md "Auto-attack": replace `shaman -> 0x51E7B0 only during some orders` with "shaman: only while her
  current order is attack-a-place (19), attack-a-person (28) or kind 4; then 0x51E7B0's first scan only: the first
  free enemy preacher or shaman in the square -> self-issued attack (21) round her cell, replacing her order; never
  a conversion; no melee scan ever". Replace the radius table with the byte list above (after the coordinator's
  check).
- specs/combat.md "Spotting": replace "the shaman's look during some orders is TODO". Proposed text: "The shaman
  looks only while carrying out an attack order (on a cell or a person). Every 4 turns (phase 0) she checks for a
  free enemy preacher or shaman (not fighting, not listening, alive, visible, not allied, not a disguised spy)
  in the square round her and, on a hit, attacks it instead (an attack round her own cell). She ignores ordinary
  enemies with this look, never preaches, and never looks when idle or walking. Radius: her own cell [exe for AI
  orders], or 3x3 if the player order carries the self-issued flag [unverified]."
- todo/combat.md:14: remove the [spec] item. Add an implementation item: "Shaman look (`spotting`): during
  Attack orders only, scan for a free enemy preacher or shaman (own cell, see combat.md "Spotting"), retarget to
  it; she still never looks otherwise".

## Catalog rows (coordinator merges)
functions.tsv (addenda to existing rows):
```
0x4d4690	-	combat	traced	(addendum 2026-12-15) per-type branches: preacher 0x4D4723 -> 0x51E7B0 (skipped on a kind 17/31/32 group with +0x76 bit 0x40); firewarrior -> 0x51FCD0 reloaded? then 0x51E9A0; shaman 0x4D479E -> 0x51E7B0 only while cached order kind +0xA7 is 4, 19 or 28, else no look; ghosts -> 0x51E6F0; others -> 0x51E5E0. Gates: rhythm (0x5A708F + 50*type), 0x51FF60 != 0, 0x895DA7 bit 0x2 clear, 0x4D44E0.
0x51e7b0	preacher_auto_scan	combat	traced	(addendum) For a shaman (the only other caller type, kinds 4/19/28): mode A only. The first free enemy preacher or shaman in the (r+1)^2 square (r = 0x51FF60 rounded to even) -> self-issued kind 21 at her own cell, radius r, flag 0x20, as primary group; +0xC |= 0x10; 0x520480. Never converts.
0x51f030	-	combat	traced	(correction) Mode A (arg8 = 0) radius = the caller's r rounded to even, not halved. Matches a type-4/7 person not in a fight (+0x9D), not +0xC 0x800000, state without 0x5A6F7A bit 0x4, alive, visible, enemy and not allied, no disguise match either way, +0x11 bit 0x10 clear, +0x9F == 0 -> returns 2. Arg6 also reports a same-tribe state-23 person through arg7 (preacher only).
0x51ff60	-	combat	traced	(addendum) Byte 0x5A7DC3 + kind*22 (active group, state 10, group +1 bit 0x20 clear; firewarriors use cached +0xA7): 1 sight +0x18, 2 sight_at_work +0x19, 3 sight_at_work + 2, else 0; otherwise full sight. Values per kind are in docs/pending/shaman-conversion-scan.md (rev/combat.md's table disagrees).
0x433800	-	units	named	order kind 4 handler; issuer not found (no literal order_set or template with kind 4).
```

Coordinator check (2026-12-15): the byte list above was re-read independently from the exe (`0x5A7DC3 + kind*22`,
kinds 0-40) and matches exactly; rev/combat.md "Auto-attack"'s kind/radius table is the one to replace.
