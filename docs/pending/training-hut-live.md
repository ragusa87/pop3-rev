# Training hut, live: 8 braves sent into a fresh warrior hut with one order
Source: open-populous docs/todo/buildings.md:118 ("Training huts ...: one at a time or five together in play, and the
100-turn spacing the store rule cannot give - one live log of a fresh warrior hut's cost/store/occupants first")
Status: answered (one at a time, confirmed with 8 trainees on one order; spacing and fill measured; which flag blocks
admission narrowed to a candidate). Not done: the "warrior inside, brave waiting" put-out check.
Static companion: docs/pending/training-hut-admission.md (its predictions are checked here).

## Answer
- **One trainee at a time, always.** 8 braves ordered into an empty, just-built warrior hut on the same turn: the
  hut never held more than 1 (`+0xA6` 0 or 1 on all 472 logged turns, occupant list never more than one id), cost
  `+0x96` only ever 3500 (then 4375 once the tribe had 4+ warriors), never a multiple. Warriors came out exactly
  one every ~100 turns: 10637, 10737, 10837, 10937, 11037, 11137, 11237, 11333.
- **Cycle per trainee, every one of the 8:** leaves -> admission gate `+0xAB` = 12, counts down -> the queue head is
  admitted when it reaches 0 (12 turns after the exit; sub 3 -> 6, gate set to 16) -> walks in (sub 7, 4, 5) about
  20 turns -> inside (sub 12/13) 66-68 turns -> out. 12 + ~20 + ~66 = ~100, as the static file predicted.
- **Fill**: `+0x98` grows by exactly 218 every 4 turns (= 2 x floor(3500/32), both store passes on each income
  turn), 17 steps, clamped at 3500, and the warrior comes out the next turn (stored 3488 at 10632, 3500 at 10636,
  out at 10637). At 4375 the stay is the same 66-68 turns.
- **Why the second one does not go in (narrowed):** while one trains, the head of the queue sits in sub 3 with
  `head +0xA2 == itself`, gate `+0xAB == 0` (from 10586), walk speed `+0x5F == 0`, inside 1 (< 5) - every term of
  the static admission test holds - and it is still **not admitted for 62 turns** (10586-10648). So admission tests
  something more. The only building fields that change exactly with "someone is training" are `+0x14` bit
  **0x800000** (set the turn after the trainee is inside, 10572, clear the turn it leaves, 10637; the same for all
  8) and `+0x9C` bit **0x80** (0x8C while training, 0x408/0x40C between trainees, with 0x2000 at a queue rebuild).
  One of those (most likely, unverified) gates the admission, or the capacity actually read is 1 for this hut.
- **The newcomers who try to walk straight in bounce back to the end of the queue.** Two cases seen:
  1. At the order: two braves reached the door first (sub 4 on turn 10551); one went on (4 -> 5 -> inside 12 at
     10571), the other went 4 -> 8 on the next turn, then 0 (order restarted), 1, 2, 3 and joined the queue at the
     back (rank 6).
  2. An admitted head whose walk-in overlaps another person still entering or just inside: admitted (sub 6) at
     10554 while #1664 was still walking in (`+0xAD` entering = 1), it went 7 -> 4 -> 8 -> 0 -> 1 -> 2 -> 3 and
     re-queued at rank 7 (the back). The same for #1827 (admitted 10570, failed at 4 -> 8 at 10572, the turn #1664
     got inside) and #1603 (admitted 10665, got to sub 5 at 10668, failed 5 -> 8 at 10669, the turn #1675 got
     inside). So sub 4/5 -> 8 ("cannot enter") fires as soon as someone else is inside, and the person restarts its
     order from scratch and goes to the back.
  As a result the order of training was not the queue order: 1664, 1675, 1536, 1542, 1827, 1809, 1603, 1532.
- **The queue ripple** (2 turns per rank): visible on every admission - each queuer's `+0xA9` goes 2, 1, 0 in turn
  and its rank `+0xAA` drops by one, one rank every ~2 turns from the head back (e.g. after 10649: ranks shift at
  10650, 10651, 10653, 10654, 10657).
- **Ids:** 6 of the 8 warriors kept their brave's thing id (type 2 -> 3 on the same record); two came out as new ids
  (1837, 1838) while #1664 and #1532 disappeared - why some keep the record and some do not was not checked.

## Evidence
- Save "3" (SAVGAM04, level 1, ~turn 10 000), a warrior hut plan placed at cell (125,103) by hand, built by the idle
  braves on their own (building #626, type 7, mesh 103). A drag-box over 8 idle braves ending on the hut gave all 8
  the order (10/1, target 626) on turn 10543 - one order, the same turn.
- New read-only logger `scripts/watch_training_hut.py 626 --ids ...`: per turn, the building's inside count,
  occupant words, queue head, gate, entering count/timer, `+0x14`, `+0x9C`, `+0xAC`, cost, stored, and per person
  state/sub, target, next-in-queue, rank, ripple, `+0x14`, `+0x5F`, `+0xC`, cell. Full raw log kept as
  `mesurements/training_hut_level1_8braves.log` (turns 10076-12051).
- Entering count `+0xAD`/timer `+0xAE`: 1/16 counting down to 0/0 while someone walks in (16-turn reset), as the
  static notes say.

## Port to open-populous (later)
- rev/buildings.md "Training buildings" / "The queue at the door": replace the "up to 5 train together" text with:
  "Live (2026-12-15, 8 braves on one order): one trainee at a time. When it leaves, gate 12; the queue head is
  admitted at 0, walks in (~20 turns) and stays 66-68 turns (2 x floor(cost/32) per income turn). A person who
  reaches the door while another is inside or still entering fails (sub 8), restarts its order and joins the back
  of the queue. So with a queue a specialist comes out every ~100 turns, not in queue order." Keep the open point:
  which test enforces it (candidates `+0x14` bit 0x800000 / `+0x9C` bit 0x80 while training).
- specs/huts-and-training.md "Training huts": rule "admission every 16 turns, all trained at once" -> "one at a
  time; the next is admitted 12 turns after the previous comes out; people arriving while one is inside go to the
  back of the queue".
- todo/buildings.md: replace the `[spec]` item with
  - [ ] Training huts: capacity 1 in effect - one trainee inside at a time, next admitted 12 turns after the previous
    leaves, ~20 turns to walk in, store fill 2 x cost/32 per income turn for a human (rev/buildings.md).
  - [ ] Training queue: a trainee that reaches the door while someone is inside or entering restarts its order and
    queues at the back (training order is not queue order).
  - [ ] [spec] Static: which flag holds the queue head (building `+0x14` bit 0x800000 or `+0x9C` bit 0x80 while
    training); and the warrior-inside/brave-waiting put-out check (not done live).

## Catalog rows (coordinator merges)
functions.tsv amendment for `0x434610`: "2026-12-15 live (8 braves): head in sub 3 with head==me, gate 0, speed 0,
inside 1 is NOT admitted while one trains (62 turns); admitted 12 turns after the trainee leaves. Sub 4/5 -> 8 fires
when another person is inside or entering, then sub 0 (restart) and back of the queue. Building +0x14 bit 0x800000
and +0x9C bit 0x80 are set exactly while a trainee is inside."
Script added: `scripts/watch_training_hut.py`.
