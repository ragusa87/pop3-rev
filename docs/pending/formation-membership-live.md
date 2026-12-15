# Formation membership, live: braves and warriors on one move order
Source: open-populous docs/todo/tick.md:30 ("select braves and warriors together, give one move order over open
ground, and record which formation controllers each person joins (controller ids and member lists), to confirm the
exact-type-only membership rule and settle two inferred-not-traced points: wildman in state 10, embarked vehicle
passenger")
Status: answered for the mixed-type rule (confirmed live); wildman: none seen in state 10 (level 1, weak evidence);
vehicle passenger: not tested live (no boat on level 1)
Static companion: docs/pending/formation-join-leader.md (Q3 recipe).

## Answer
- **Exact type match, never mixed: confirmed.** 5 warriors and 4 braves selected together (one drag box) and given
  one move order over open ground (target cell (4.5, 101.5), ~5 cells away) made **two controllers on the same
  turn**: class 10 #1532 with required type `+0x2D` = 3 holding the 5 warriors, and #1839 with `+0x2D` = 2 holding
  the 4 braves. No controller ever held two person types in any of the three orders logged.

  | Order (turn) | Selected | Controllers created (turn) | Members |
  |---|---|---|---|
  | 13662 | 6 warriors | #1532 type 3 (13685) | 6 warriors |
  | ~14240, target ~1.5 cells away | 6 warriors + 4 braves | #1532 type 2 (14265), #1839 type 3 (14265) | 4 braves; 1 warrior (the others had already arrived) |
  | 15629 | 5 warriors + 4 braves | #1532 type 3 and #1839 type 2 (both 15652) | 5 warriors; 4 braves |

- **Formations form 23 turns after the order**, in both clean runs (13662 -> 13685, 15629 -> 15652), not at the
  order. This matches the seed condition read statically (`+0x65 >= 24`, formation-join-leader.md Q3) - the
  person's turns-since-order counter must reach 24 before it can seed a formation (link unverified but the delay is
  exact twice). With a short walk the people are already near the target by then, so the formation lives only a
  few turns: members drop one by one as each gets close (n 5 -> 4 -> 3, n 4 -> 2) and the controller is freed when
  1 or 0 remain (seen: "n 2 free 1" then gone), exactly the peel-off described in Q2.
- Person `+0x76` bit 0x20 is set while the person is a member and cleared when it drops (values 0x3A/0x38 inside,
  0x1A/0x18 outside); bit 0x8 ("order wants formation") was set on all of them.
- Controller ids are reused: #1532 was the warriors' controller in run 1 and the braves' in run 2 (thing id reuse,
  nothing more).
- **Wildman in state 10:** the logger also printed any type-1 person of any tribe in state 10: none in ~4 000 turns
  of level 1. Level 1 has few or no wildmen and nothing converted or pushed them, so this is weak evidence; it agrees
  with the static "no path" finding.
- **Vehicle passenger:** not tested (level 1 has no boat hut; building a boat hut and a boat was out of time).

## Evidence
- Save "3" (level 1) continued after the training-hut run (docs/pending/training-hut-live.md), so 8 warriors
  existed; braves = the 4 praying at the near totem. Selection by a drag box (all marked with the yellow selection
  tick), order by a left click on open ground confirmed with the cursor pick (`scripts/pick.py`).
- New read-only logger `scripts/watch_formations.py 0`: every class 10 type 1 thing (state, `+0x2D`, `+0x3B`,
  `+0x68`, `+0x69`, `+0x57`, the 12 member ids at `+0x6A` with each member's type) and every tribe-0 person in state
  10 (type, sub-state, `+0x76`), on change. Raw log: `mesurements/formations_level1_mixed.log`.
- Controller owner byte `+0x2F` read 0 (the tribe) on every controller.

## Port to open-populous (later)
- rev/orders.md "Formation membership: exact type match, never mixed": add "Confirmed live 2026-12-15 (level 1): 5
  warriors + 4 braves on one order made two controllers the same turn, `+0x2D` 3 and 2, never mixed. Formations
  appear 23 turns after the order (seed needs `+0x65` >= 24)."
- todo/tick.md: remove the `[spec]` item at :30 for the mixed-type part; keep a narrowed `[spec]` for the two
  untested edge cases (wildman sampling through push/convert; boat passenger), per formation-join-leader.md Q3.
  If ours creates formations at the order turn, add: "[ ] Formations: a walker can seed one only 24 turns after its
  order (`+0x65` >= 24); short walks never form one."

## Catalog rows (coordinator merges)
functions.tsv amendment for `0x501c00` (formation_find_leader / seed scan): "2026-12-15 live: mixed selection of
warriors and braves -> two controllers (+0x2D 3 and 2) on the same turn, 23 turns after the order, consistent with
the +0x65 >= 24 seed gate."
Script added: `scripts/watch_formations.py`.
