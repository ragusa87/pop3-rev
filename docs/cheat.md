# Cheating the original game, for testing

Not implementation work: this is a toolbox for playing the real `D3DPOPTB.EXE`/`POPTB.EXE` with
spells unlocked and charged, to visually check a traced mechanic (e.g. Firestorm, Erosion) against
the real game instead of only reading disassembly. Two kinds of edits:

- **File edits** (level `.hdr`, `SAVE/CONFIG00.DAT`): persist to disk, need the game restarted to
  take effect, low risk if backed up first.
- **Live memory edits**: instant, need the game already running and `sudo` (ptrace), never
  persisted - gone the moment the game restarts unless re-applied, and some fields get overwritten
  by the game's own logic shortly after (see "Open problems").

Always back up before writing a file: `cp -n original backup_claude/original` (the `-n` makes it a
no-op, not an overwrite, if already backed up).

## Level file: unlock every spell

`levels/levlNNNN.hdr` (616 bytes), offset 0, `u32` `SpellsAvailable`, bit N = spell model N
(level-format.md). Setting it to `0xFFFFFFFF` marks every spell "known" from the start:

```python
import struct
p = ".../levels/levl2001.hdr"   # level 1
b = bytearray(open(p, "rb").read())
struct.pack_into("<I", b, 0, 0xFFFFFFFF)
open(p, "wb").write(b)
```

- This mask is level-global, not per-tribe: the AI opponent(s) get every spell too.
- Bits 18 (armageddon), 20 (bloodlust), 21 (teleport) are the exe's "hidden" spells, normally never
  offered (rev/spells.md "Charges and mana"); forcing them on did **not** cause the one crash
  seen this session (that turned out to be an unrelated `ddraw` DLL override, see below) but keep it
  in mind if something misbehaves specifically with one of those three.
- "Known" still needs mana to actually charge a spell; this alone doesn't grant instant charges
  (see "Live memory: fill every charge").

## Save file: force a resolution index

`SAVE/CONFIG00.DAT` (177 bytes), offset 0, one `BYTE`, `RESOLUTION`. The in-game options menu only
exposes a handful of indices; writing an index past what the UI offers (e.g. `24`) selects a higher
resolution the menu doesn't expose:

```python
p = ".../SAVE/CONFIG00.DAT"
b = bytearray(open(p, "rb").read())
b[0] = 24
open(p, "wb").write(b)
```

Confirmed working (reported by the user).

**The whole file** (`load_config00` 0x49A9D0 / `write_config00` 0x49AD20, list 0x5A9A60): 59 settings back to
back, no header, no key; a "bit" entry stores the whole flags dword and loading keeps only its bit. It holds
**no campaign progress**: won/unlocked levels are in `SAVGAM00.HDR` (next section). Offset, size, target,
default:

```text
  0  1  0x749cf0  default 0x0  screen_resolution_index
  1  4  0x89c661 bit 0x2000  default 0x2000
  5  4  0x89c671 bit 0x10  default 0x0
  9  4  0x895da4 bit 0x20  default 0x0
 13  4  0x895da4 bit 0x40  default 0x0
 17  4  0x89c661 bit 0x4  default 0x0
 21  2  0x89c6c1  default 0x0  draw_mode
 23  1  0x895dac  default 0x0
 24  2  0x89c6c3  default 0x0
 26  4  0x89c671 bit 0x8  default 0x0
 30  4  0x895da4 bit 0x80  default 0x0
 34  1  0x89c6ec  default 0x0  vconfig_index_start (zoom preset)
 35  4  0x895da4 bit 0x100  default 0x100
 39  4  0x895da4 bit 0x200  default 0x200
 43  1  0x895db0  default 0x1
 44  1  0x895db1  default 0x1
 45  4  0x895da4 bit 0x400  default 0x400
 49  2  0x895dad  default 0x4  mouse-drag sensitivity
 51  1  0x895dd0  default 0x20  bl320_sprite_default_width
 52  4  0x895da4 bit 0x800  default 0x0
 56  4  0x895da4 bit 0x1000  default 0x1000
 60  4  0x895da4 bit 0x2000  default 0x0
 64  4  0x895da4 bit 0x4000  default 0x0
 68  4  0x895da4 bit 0x8000  default 0x8000
 72  4  0x895da4 bit 0x10000  default 0x0
 76  4  0x895da4 bit 0x1  default 0x0
 80  4  0x89ce45  default 0xfffffce0  z_pos_camera
 84  1  0x89ce41  default 0xf  maybe_fog
 85  4  0x89ce49  default 0xfffff998
 89  1  0x89ce42  default 0x2c
 90  1  0x89ce3f  default 0xe
 91  1  0x89ce40  default 0x2
 92  4  0x89c69d  default 0x6
 96  4  0x895da4 bit 0x200000  default 0x0
100  4  0x895da4 bit 0x10000000  default 0x10000000
104  1  0x895dbf  default 0x1
105  1  0x937aaf  default 0xf  sunlight ShadeRange
106  1  0x937aae  default 0x1c  sunlight ShadeStart
107  4  0x59bd8c  default 0x5dc
111  1  0x89d161  default 0xc
112  1  0x89d162  default 0x14
113  4  0x89bc6a  default 0x0  language (font_type)
117  4  0x89bc6e  default 0x14  font index
121  4  0x895da8 bit 0x400  default 0x400
125  4  0x895da8 bit 0x800  default 0x800
129  1  0x895db4  default 0x7f  probably a volume
130  1  0x895db5  default 0x37  probably a volume
131  4  0x895da8 bit 0x20000  default 0x20000
135  4  0x895da8 bit 0x40000  default 0x0
139  4  0x895da8 bit 0x80000  default 0x0
143  4  0x895da8 bit 0x100000  default 0x0
147  4  0x895da8 bit 0x200000  default 0x0
151  2  0x89d16f  default 0x100
153  4  0x895da8 bit 0x400000  default 0x0
157  4  0x895da8 bit 0x800000  default 0x0
161  4  0x895da8 bit 0x1000000  default 0x0
165  4  0x895da8 bit 0x2000000  default 0x0
169  4  0x895da4 bit 0x80000000  default 0x0
173  4  0x895da8 bit 0x4000000  default 0x0
```

## Save file: campaign progress (won / unlocked levels)

`SAVE/SAVGAM00.HDR` (5016 bytes) is the running campaign; every `SAVGAMnn.HDR` has the same layout. Level slot
`i` (= campaign level i+1) has a flags word at file offset `0x60 + i*0xA4`: `0x1` won, `0x4` reached (shown on
the star map's level strip), `0x2` saved during it. Byte 5014 = current level slot. Loading any save copies its
header over `SAVGAM00.HDR` at once, so the campaign progress becomes the save's. Full layout and rules:
open-populous rev/levels.md "Campaign progress and the settings file". Unlock up to level N (from the
code, **not tried live**; back up `SAVE/` first):

```python
p = ".../SAVE/SAVGAM00.HDR"
b = bytearray(open(p, "rb").read())
N = 10
for i in range(N):
    o = 0x60 + i * 0xA4
    b[o] |= 0x1 if i < N - 1 else 0x4
open(p, "wb").write(b)
```

## Hidden developer settings menu (BYRNE cheat + hold O)

Not a file/memory edit - a feature already built into the game, reachable with only the keyboard.
Source: [`ystartgo/Populous_3_Tool`](https://github.com/ystartgo/Populous_3_Tool) (third-party,
player-discovered); this session cross-checked it against `D3DPOPTB.EXE`'s own disassembly (see
`commands.tsv`'s `tribe_cmd 0x17` row and `functions.tsv`'s `0x443520` row for the full static
trace) and found a strong, consistent match - treat the exact item *names* below as that
third-party's testimony, not independently read from the game (the actual strings live in a
runtime-only table this session couldn't read statically; see "Open problems" at the end of this
section for how a future live session could confirm them directly).

**They're hidden developer settings left in the game, which you can change once cheat mode is
on.** To use them: turn on cheats (`Tab+F11`, type `BYRNE`, press Enter), then hold the `O` key.
While holding it, use `↑`/`↓` to scroll through the settings and `←`/`→` to change the selected
one.

Most of the ~72-76 entries (this session's own static count of the exe's table found 76; the
source above describes about 72 - possibly a different game build, or a few the source didn't list
individually) are technical switches the developers used for testing, such as turning off texture
drawing, sync checks, or pathfinding ("jnav"/"jav") values. These are the ones a regular player (or
`open-populous`) is most likely to care about. The number is the 1-based position you'd reach by
holding `O` and pressing `↓` that many times from the first entry - this session confirmed it lines
up exactly with 1 + the 0-based record index in the exe's own `0x5a8ab8` table (`commands.tsv`'s
own per-item breakdown), and several of these specific matches are corroborated by a real,
non-null "apply" callback firing exactly where you'd expect one (texture mode, AI on/off, fog of
war, auto-vehicles, the attack-area overlay, flip rotation all have one; a plain visual toggle like
sky/sea/lens-flare correctly has none):

- **Gameplay**: Fog of war (48), Computer Player off (29, turns off the enemy AI), Auto use
  vehicles (49), Maintain minimum population (50), Human shaman omnipresence (66), Autocast spell
  (68)
- **Controls and camera**: Camera Zoom on (40), Flip Rotation (70), Swap Rotate/Move (72), Auto
  Deselect (71), Continuous raise/lower (51, for terrain)
- **Visuals**: Sky On (21), Sea On (43), Lens Flare (64), Animating Water (25), Footsteps (24), Use
  32x32 Hires Textures (23)
- **Info overlays**: Show attack areas (57), Show flat areas darkened (55, shows ground you can
  build on)
- **Fun**: Island Level (44) raises or lowers the sea level

A word of caution: many of the remaining options (like No Draw, No poly draw, or the sync checks)
can blank the screen or make the game unstable. If something goes wrong, set the option back or
restart the level.

**Open problems** (worth a future live session): read the runtime string table at `0x972ba8` while
the menu is open to get the literal name text for all 76 entries directly from the game instead of
via the third-party source above; confirm the exact `O`+arrow-key input remap this session didn't
trace (likely rerouting the normal camera-scroll arrow keys into the `ui_cmd 0x49`-`0x4e` stepper
cluster while `O` is held); and resolve the 72-vs-76 count discrepancy (could just confirm this
session's build has 4 extra entries past what the source's build/version had).

## Wine/Wayland: keyboard not registering in-game

Likely cause: the game runs true fullscreen, which plays badly with a Wayland compositor's input
grab model. `pop3-rev/scripts/desk_wine.sh` already has the fix - it toggles Wine's "emulate a
virtual desktop" setting (`HKEY_CURRENT_USER\Software\Wine\Explorer`, `Desktop`=`Default` /
`Explorer\Desktops`, `Default`=`800x600`, see `export.reg`), which runs the game in an ordinary
windowed surface instead of exclusive fullscreen:

```
bash pop3-rev/scripts/desk_wine.sh 1   # enable (800x600 window)
bash pop3-rev/scripts/desk_wine.sh     # disable (back to fullscreen)
```

Confirmed working for the keyboard issue. If a compositor still misbehaves, the other lever is
forcing XWayland instead of Wine's native Wayland driver: `WAYLAND_DISPLAY= wine ...`.

## Live memory: fill every charge

All of these need the game running and a `sudo python3 <script>` (ptrace); `find_game()` below is
shared boilerplate (copied in each script rather than imported, so each is self-contained to hand
to the user).

```python
import os, struct, sys

def find_game():
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = f.read().lower()
        except OSError:
            continue
        if not cmd.startswith(b"c:\\"):
            continue
        if b"d3dpoptb.exe" in cmd:
            return int(pid), (lambda addr: addr)
        if b"poptb.exe" in cmd:
            sys.path.insert(0, "/home/laurent/compile/pop3-rev/.claude/skills/original-game-spec/scripts")
            from addrmap import AddrMap
            return int(pid), AddrMap.load().to_poptb
    return None, None
```

### Relevant addresses (D3DPOPTB.EXE; `addrmap.py` translates for POPTB.EXE)

| Address | Field |
|---|---|
| `0x89C6F0` | player tribe index (`u8`) |
| `0x89D188` | turn counter (`u32`), +12/s while simulating, 0 if paused/in a menu |
| `0x89D1C8 + tribe*0xC65` | tribe record base |
| `+0x94D` | `bank` (`u32`), clamped to `MAX_MANA` (1 000 000) |
| `+0x951` | `reservoir` |
| `+0x955` | `incoming` (`u32`): mana earned this cycle, not yet distributed |
| `+0x959` | `needed` (`u32`): sum of `charge[spell]` over available spells |
| `+0x969 + 4*spell` | `charge[spell]` (`u32`, spells 1-21): mana still needed for that spell's *next* charge |
| `0x96070A + tribe*0x38` | `struct_56B` (56 bytes = 14 dwords, see "Open problems") |
| `+0x00` | learned-spell bitmask (`u32`?, width/polarity not confirmed live) |
| `+0x10` | blocked-spell bitmask (same caveat) |
| `+0x14 + spell` | charge byte (low nibble = charges, high nibble = gifted one-shots) - **did not visibly drive the panel** when poked directly this session, see below |

### What worked

Mana income is the real mechanism, and it's what actually moves the panel: write a huge `incoming`
for the player's tribe, and the game's own per-turn distribution (every 16 turns / 1.33 s) pays off
every learned, **unpaused** spell's `charge[spell]` for real, filling it up to its cap the normal
way (confirmed: user saw it work, and successfully cast a spell afterwards).

```python
TRIBE_BASE, INCOMING_OFF, PLAYER_TRIBE_ADDR = 0x89D1C8, 0x955, 0x89C6F0
pid, translate = find_game()
with open(f"/proc/{pid}/mem", "r+b", buffering=0) as mem:
    mem.seek(translate(PLAYER_TRIBE_ADDR)); tribe = mem.read(1)[0]
    addr = translate(TRIBE_BASE + tribe * 0xC65 + INCOMING_OFF)
    mem.seek(addr); mem.write(struct.pack("<I", 6_000_000))
```

Caveat the user hit: a newly-"known" spell (via the `.hdr` edit above) starts **paused** - the
in-game right-click-a-spell-icon "toggle charging" shortcut (shortcuts.md) must be used once per
spell before income reaches it at all (`spells.md`: "`charge(mana)` shares mana... between the
spells taking it (known, not full, **not paused**)"). Without that, `incoming` just piles up
unused.

### What didn't (reliably) work

- Writing `struct_56B`'s `+0x14+spell` charge byte directly: the panel kept showing 0 progress
  regardless, even though the byte itself stuck (re-read later and still held the written value) -
  whatever the panel actually reads is not simply this byte, or not only this byte.
- Clearing the blocked bitmask (`+0x10`) directly: worked once (spells castable right after), then
  the same spells were blocked again later without anything obvious re-triggering it from the
  user's side. Not root-caused. A continuously-running clear-loop (every ~1 s) is the pragmatic
  workaround while this stays unexplained:

  ```python
  # every ~1s: if struct_56B+0x10 != 0, zero it; if tribe.incoming < 500_000, top it back up to 6_000_000
  ```

### Open problems (not resolved this session)

- **`struct_56B` may be reloaded from the level file itself**, not just computed at runtime: a
  function Ghidra calls `load_level_4` (`0x410D80`) does `mov edi, 0x96070A; call 0x485E60; mov
  ecx, 0xE; rep movs dword es:[edi], ds:[esi]` - a 14-dword (56-byte, i.e. exactly `struct_56B`'s
  size) block copy *from the mapped level file* into this address. If the game re-runs this (or an
  equivalent per-tribe resync) at some point after load - plausible candidates: `0x4ECAC0`
  (`tribe_recount_and_mana_income`, "rebuilds unit lists, income") or a scripted/periodic event -
  that would explain "the unblock worked once, but not anymore": the live clear gets stomped by a
  fresh copy from the level's own on-disk data, which (unlike the `.hdr`'s `SpellsAvailable`) was
  never patched. **Not confirmed**: no caller of `0x410D80` was found by a direct `call` search (it
  may be reached through a function-pointer table, like the per-thing-type level loaders
  level-format.md describes - thing type 4 is "vehicle", so this name may also simply be wrong, per
  the usual Ghidra-naming caveat). Whether this struct's on-disk source lives in the level's `.dat`
  and at what offset is untraced; finding it (or disproving the resync theory with a live watch
  across a cast attempt) is the next step.
- Whether `+0x14+spell`'s charge byte is read by the UI at all, and if not, what is, is unresolved.
- A `watch_cast.py`-style poll (print `bank`/`incoming`/a spell's charge byte/blocked bit only on
  change, at ~5 Hz, while the user attempts a cast) was set up to settle whether a cast attempt even
  touches this data - result pending.

## Live memory: measuring a Blast (read-only)

Goal: check rev/README.md's "Blast push and flight" hand estimates ("not measured") against
the real game, by watching a pushed person's position/velocity/life turn by turn - same
`find_game()`/`/proc/pid/mem` approach as above, but read-only (no `sudo` write needed, though
`ptrace` read still needs it in practice) and synced to the turn counter (`0x89D188`) rather than
wall-clock polling, since turns run at ~12/s and polling on a fixed sleep risks missing or
double-counting one. Script: `pop3-rev/scripts/measure_blast.py` (kept, unlike the rest of this
doc's scratch snippets, since it's read-only and reusable for the next trial).

### Unit record (confirmed live this session)
`unit_array` 0x8E0428, 0xB3 bytes/record, 2000 slots. Shared by every unit class (person, effect,
etc. - `unit_class` +0x2A picks the interpretation):
- `flags` +0xC (u32): bit `0x2000` airborne, bit `0x80000` blown (set by a blast push).
- `pos` (6 bytes, confirmed from the person physics step's disassembly, 0x4e6d1d-0x4e6d7b): `x`
  (i16, low word of the dword at +0x3D), `z` (i16, high word of that dword, i.e. +0x3F), `height`
  (i16, +0x41) - same x/z-packed-plus-height convention as the tribe's reincarnation site
  (+0x911/+0x915). A live blown unit's `height` moves by exactly its `vel.y` every turn, `x`/`z` by
  `vel.x`/`vel.z` - clean confirmation. Six bytes follow (+0x43-+0x48, before velocity at +0x49)
  that tracked the same values as velocity in one trial; not explained, not needed for this.
- `vel` (as already documented): `x` +0x49, vertical +0x4B, `z` +0x4D, each i16.
- `life`/`max_life`: u16 at +0x6E/+0x6C.
- For the blast effect itself (not the person it pushes): `unit_class` +0x2A == 7 (effect),
  `state` +0x2C == 1 (simple blast); same `pos` fields give its centre, to compute the real
  distance `d` to a pushed person.

### What's confirmed
Scanning the pool each turn for `unit_class == 1` and `flags & 0x80000` and logging `pos`/`vel`/
`life`: vertical velocity drops by exactly **-32/turn** (matches "Gravity 32 per turn" exactly);
horizontal velocity (`x` and `z`) each drop by exactly **-2/turn** while airborne (matches "Air
drag 2 per turn"); landing is visible as a sharp jump in horizontal velocity (friction) and
`height` clamping instead of continuing its fall. All of this matches "Person physics" exactly,
live, across both a short single push and longer multi-turn flights.

Session 2026-10-21 (4 trials, 7 pushed persons, ~100 logged turns): the same two numbers (-32,
-2) hold with **zero exceptions** across every trial while airborne, and are independently
confirmed from the EXE on disk - no running game needed - by reading the movement-profile table
(`0x5A7B90`, 26 bytes/row, "Walking speed"/"Unit record"): row 2 (brave, per
rev/README.md's own "profile 2" note) is `(256, 170, 64, 110, 192, 512, 192, 512, 384, 32,
28, 72, 1)` - word 9 (+0x12) = **32** (gravity), word 10 (+0x14) = **28** (ground friction), words
4/6 (+0x8/+0xC) = **192** (horizontal velocity cap, both axes) - all matching "Person physics"
exactly (`scripts/measure_blast.py`'s own docstring has the one-liner to reproduce this read).

One live reading looked like a mismatch and turned out not to be: two different persons in the
same trial both saturated their horizontal velocity at exactly **-190**, not -192. Resolved by
the table confirmation above, not a correction: the push, its 192 clamp, and that same turn's -2
air drag all happen before the turn ends, so the earliest sample this script can ever read back
is already `192 - 2 = 190` - the uncapped/undragged value is never actually observable this way.
This is the general shape of the problem below.

Session 2026-10-21, second trial (`blast_log2.csv`, a real multi-unit skirmish rather than a clean
isolated cast, 10 persons, ~200 logged rows): closes the -190/-192 question for good - the same
cap is seen **untouched** this time (two units, vel_x = 192 and vel_z = 192 on different axes,
before that turn's drag brought them to 189/190 the next sample). It also directly confirms two
numbers from "Blast push and flight"/"Person physics" that v1 couldn't reach, because this time
several persons stayed blown across more than one of the blast's own turns, so the damage ticks
landed inside the logged window instead of before it:
- **`BLAST_DAMAGE_PERSON` = exactly -50** life, 5 separate turns across 3 persons - including while
  still rising (vel.y > 0), not just once grounded.
- **`FALL_OUT_OF_WW_DAMAGE` = exactly -700** life, 3 separate landings (persons 1666, 1694, 1320) -
  applied the turn *after* `height` first reaches the ground, not the same turn.

### Still open
The distance-dependent part of "Blast push and flight" itself (`f = (R - d) / R`, the slope rule,
the 3-turn cumulative push) is still not checked. What's missing is specifically the *first*
tick that turns a standing person into a blown one - the sustained direct-damage/fall-damage
ticks above are visible precisely because they land while a person is already blown, but:
- the first blown sample is already after that turn's full push-and-physics update (see the
  -190/-192 case above), so it never shows the raw, pre-clamp push;
- a person pushed on more than one of the blast's 3 ticks has already moved between ticks, so its
  position at first sample is not its distance `d` *at cast time* - back-computing `d` from where
  we first see it systematically overstates the real distance, which made an early by-hand fit of
  the formula look like it needed a "double push" when it didn't;
- the very first `BLAST_DAMAGE_PERSON` tick, the one dealt before the person is pushed hard enough
  to fly, is still invisible to a blown-only filter.

v2 of `measure_blast.py` logs every person every turn unconditionally (not just blown ones), which
fixes all three - but **a running Python process doesn't pick up an on-disk script edit**: the
second trial above was still produced by v1 (it has zero not-blown rows), almost certainly because
the logger had already been started before the v2 edit landed.

### Session 2026-10-21, third trial (`blast_log3.csv`, v2, 192 persons, ~165k rows)
A genuine restart of the logger, so it actually ran v2 this time. Live gameplay (a real skirmish, not
an isolated staged trial), 14 separate Blast casts caught cleanly (3-row `kind=blast` clusters each).
For every nearby person, this is the first time a *pre-cast* position/velocity/life sample exists, so
the push itself could finally be checked:

- **New timing fact, not previously documented here**: a pushed person's position and velocity stay
  completely frozen through the blast's own 3 active turns - even one sitting exactly at the impact
  point the whole time shows zero change - and only jump on the turn *right after* the blast effect
  itself disappears. The engine commits the push (and the blown flags) as a single step once the
  effect ends, not incrementally per tick; that single jump already reflects whatever accumulated
  internally.
- **Push direction**: comparing each person's pre-cast position (relative to the blast centre) against
  its post-jump velocity direction, across ~15 clean detections the push points outward from the
  centre to within 0-10° - confirms "angle = direction from the centre to the unit, no randomness"
  exactly.
- **Push magnitude**: plausible, not pinned down. Horizontal push vs. predicted `140 × f` ranges
  0.9x-2.3x across detections - inside the slope rule's own documented range (x1.06 flat, up to x2
  falling-away), consistent but not provable without also logging ground height. Vertical push vs.
  predicted `98 × f`, in the cleanest same-spot (`f = 1`) cases, clusters at two repeating values 98
  apart rather than one smooth value - a real, reproducible pattern, left unexplained.

Next step for an exact fit: a controlled single-unit flat-ground trial (now that v2 actually captures
pre-cast state), ideally also reading the unit's local ground height each turn to separate the slope
rule from the base coefficient.

### Session 2026-10-21, fourth trial (`blast_log4.csv`) - the controlled trial, plus a disassembly find
A genuinely clean trial this time: 15 units, flat ground (height 128 at every impact point), 3 casts,
every turn logged (0-340, no gaps). Re-running the same pre-cast/post-jump analysis on it:

- **Horizontal `140 × f` confirmed tightly on flat ground**: the cleanest single-push detections (angle
  matched to within 0-1°) land at ratio 0.97-1.04 against `140 × f` - essentially exact, with the small
  excess consistent with the slope rule's own flat-ground floor (×1.0625 from `clamp(0,1,16)/16`).
  Detections at ~2.0-2.1x are consistent with the same person qualifying for two of the blast's three
  ticks (the doc's own "cumulative... pushed again" - see below for why that's now better understood).
- **Vertical: measured `132`, not `98`, at `f = 1` - reproduced exactly across two independent sessions**
  (this trial and the third one, different persons, different casts): a person sitting exactly at the
  impact point gets a `+132` vertical kick, not `+98`. Away from `f = 1` the vertical readings get
  noisy (one unit's vel.y oscillates on its own, unrelated to any blast, between 0 and -64 - a false
  detection to watch for), so `132` at `f=1` is the one number here that's both clean and reproduced.
- **Horizontal and vertical don't scale together on a "double hit"**: the ~2x horizontal cases above
  still show roughly 1x vertical, at first looking contradictory. It isn't - see the disassembly below:
  the slope rule only multiplies the horizontal `len`, never the vertical term, so a bigger slope
  multiplier (not a second hit) can easily explain a 2x horizontal ratio with an unchanged vertical one.

**Disassembly of the push itself** (reached from the shared simple-blast turn handler `0x50b740`,
traced this session): at `0x50b9a6`-`0x50b9bf` it computes `d` via `call 0x4503f0` (distance, matches
the doc's own citation) between the blast's position (`edi+0x3d`) and the candidate person's
(`esi+0x3d`), where `edi` is the blast instance and `esi` the person being considered. Then, at
`0x50b9ca`-`0x50b9d2`: `ebp = clamp(d, 0, R)` where **`R` is read from `DWORD [edi+0x6c]`** - the
same field the doc already calls "radius", not a hardcoded `1280`. At `0x50b9d8`-`0x50b9ec`:
`eax = movsx WORD [edi+0x74]` (a per-instance i16, the "140" from the doc) `* (R - d) / R`, then
`call 0x4e93f0` with `(len, &blast_pos, &person_vel)` - this is the slope-rule-and-apply routine,
writing the adjusted push straight into the person's `vel.x`/`vel.z` (`esi+0x49`). At `0x50b9f4`-
`0x50ba05`: the same `(R - d) / R` again times **`movsx WORD [edi+0x78]`** (the "98"), added directly
to `vel.y` (`esi+0x4b`) with a plain `add`, no slope call - confirms the slope rule is horizontal-only.

**The upshot: "140", "98" and "R" are not universal constants baked into this code - they're fields on
the blast instance itself, set by whichever spell created it** (Blast, Firestorm's fireball, Volcano's).
`measure_blast.py` v3 now reads `+0x6c`/`+0x74`/`+0x78` straight off the `kind=blast` row every turn, so
the next trial gets the exact ground truth directly instead of inferring it from a person's velocity
delta under an assumed `R`. (98/140 ARE confirmed real values elsewhere in the doc, just for a different
caller: a destroyed boat's land explosion passes `0x50B6F0` the literal params `3, 2, 5, 0x62, 0x8C, 1, 0` -
`0x62`/`0x8C` = 98/140 decimal. So the "132" measured live for the Blast spell's own cast is a different
call site genuinely configured differently, not a doc error.)

### Landing in water: a person drowns, confirmed 3 times
Both `blast_log3.csv` and `blast_log4.csv` had a pushed person's flight end over water. All three instances
(persons 1827, 1831 in the fourth trial; 1272 in the third) show the identical sequence:
1. Ordinary blown flight (gravity -32/turn, drag -2/turn, as established) until `height` reaches the water
   surface (`0`, locally).
2. One turn later, flags +0xC bit `0x80000` (blown) clears, and a sinking sub-state kicks in: flags gain
   bits `0x2`, `0x10000`, `0x100000`, `0x40000000`.
3. `height` now drops by a **fixed -16/turn for exactly 16 turns**, regardless of the unit's actual stored
   velocity (which stays frozen, unused) - identical in all 3 instances, down to the exact turn count.
4. At `height = -256`, life is forced to **exactly 0** (a clean kill, not a subtraction) and flag bit `0x2`
   clears again.

Independent of this: the ordinary hard-landing fall damage (`FALL_OUT_OF_WW_DAMAGE` 700, needs vel.y ≤ -200
the turn `height` first hits 0) can also apply on the way in - person 1827 took both (-700, then drowned 17
turns later); 1831 and 1272 touched down too gently for that (vel.y -188 both times, below the -200
trigger) but still drowned on the same schedule regardless - drowning here looks unconditional on impact
speed, unlike the fall damage. Bit `0x2` very likely exists to exempt a sinking unit from the OTHER,
generic per-turn drowning check ("Drowning") while its own dedicated sink-and-die sequence runs - that
other check's own "not drowning if bit 0x2" reads backwards until you realize it means "already handled
elsewhere," not "safe."

## RESOLVED (live session, game now available in-container): the Reincarnation Centre's 8 pillars rise STAGGERED, not together - the static trace was wrong, or incomplete

The dispute above is settled in the user's favour. Live poll (`scripts/watch_pillars.py`, run via
the Docker rig - see "Docker headless rig" below - against a freshly-loaded level 1, launched
straight into via the `-LEVEL 1` command-line switch to skip menu/FMV nondeterminism) of the local
tribe's 8-entry pillar-slot array (`tribe_struct+0xA0D`) and each resolved pillar's own `+0x2C`
state / `+0x41` height (i16), polled every 0.02s (turns run ~12/s, so several samples per turn):

```
turn=37 slot7 spawns (id=1626), height=-112
turn=40 slot6 spawns (id=1550), height=-112   (slot7 already at -64, 3 turns into its own rise)
turn=41 slot5 spawns (id=1498), height=-112
turn=44 slot4 spawns (id=1662), height=-112
turn=45 slot3 spawns (id=1686), height=-112
turn=48 slot2 spawns (id=1602), height=-154
turn=49 slot1 spawns (id=1528), height=-112
turn=52 slot0 spawns (id=1736), height=-148
```

Each pillar's own height then climbs independently (consistent with the static trace's "+16/turn
for 16 turns" once it has spawned) - confirmed NOT in lockstep: at any given turn in this window,
up to 3 different pillars are mid-rise at 3 different heights simultaneously, visibly staggered.
Net: **spawn order is slot 7 down to slot 0 (reverse of what a naive "loop 0..7" read would
predict), arriving at intervals that alternate +3/+1 turns (37, 40, 41, 44, 45, 48, 49, 52) - total
span 15 turns (~1.25s) for all 8 to start**, not "all in the same tick" as `0x41c140`'s static
trace (`docs/functions.tsv`) concluded. Screenshot at turn 77 (a scripted tutorial pause a few
turns after the last pillar finished) visually confirms a fully-formed, normal-looking stone
circle, consistent with the player-facing effect being "they all rise close together" even though
they demonstrably do not start in the same tick.

**RE-TRACED, a later static session: `0x41c140` itself was never the function that ran.** Re-read
it instruction-by-instruction - it is exactly what the prior static trace said (a single
uninterrupted loop, all 8 pillars in one tick, no delay mechanism anywhere in it) - but it
unconditionally sets global `0x89D17C` bit `0x20` as its very first action on any real run, and
nothing in the exe clears that bit except its own sibling `0x41C520`'s very end. Since the bit
stayed clear through the entire live-observed window (turn 0 through 61, polled continuously),
`0x41c140` provably never executed during that playthrough - "contradicted by live data" was really
"wrong function identified," not an error in reading `0x41c140`.

The real mechanism, found by following the live data instead: class-7 effect **TYPE 7**'s own init
(`0x50C690`, already named `move_rs_pillar`/"move rs pillar" by an earlier session that had
correctly read its queue-based, one-slot-at-a-time replace logic but hadn't yet connected it to
level-start, having filed it as "maintenance/relocation, not part of the intro" - that call is now
withdrawn) pops ONE pending `(slot, x, z)` job off the generic scratch stack `0x892443` per spawn
and places/replaces exactly one of the 8 pillars - a genuinely staggered, re-triggerable mechanism,
unlike `0x41c140`'s own tight loop. **Still open**: who spawns these type-7 effects one at a time,
1-3 turns apart, matching the observed 37/40/41/44/45/48/49/52 sequence, and who pushes the 8
matching jobs onto the scratch stack beforehand - no literal `push 0x7`/`push 0x7` (type/class) call
site exists anywhere in the exe for this, so the type is computed in a register at every real call
site, same as the Angel-of-Death statue's own register-typed spawn (AGENTS.md's own cited
precedent).

**Lead chased, same session - dead end, but narrowed the search**: `SET_REINCARNATION`'s native
`interpret_script` opcode handler was found (`0x48DC26`, case 0x88 of dispatch `switchD_0048cc8d` -
`ai-scripts.md`'s id 1164 confirmed real: `1164-0x404=0x88`, matches exactly). Its ON-case only
sets a land-reservation bit (`tribe+0x93D` bit `0x10000`) and calls `0x44FF80`, which computes the
site's 8 ring cells + center and stamps/claims them in the map's 0x4000-entry land-zone table
(`0x8A03E4`), additionally directional-searching and flattening ground for the human tribe
(`0x450610` mode 3/4, destroys blocking scenery per cell). **Neither function ever touches the
pillar-queue stack `0x892443` or calls `alloc_unit` with a type-7 effect** - so `SET_REINCARNATION`
reserves/flattens the land but does not itself spawn pillars.

**FULLY RESOLVED, same session, by live-verifying the `SET_REINCARNATION` dead end and then reading
`0x41c140`'s own call site (`load_level`) in full.** `scripts/watch_rc_flags.py` (new, committed)
polled `tribe+0x93D` alongside the pillar array on a fresh `-LEVEL 1` load: `SET_REINCARNATION`'s own
bit `0x10000` never fired (confirming the dead end live, not just statically), but bit `0` (the
"prepare rs land" ground-flatten effect's own busy flag, see below) went high at turn 14 and low at
turn 35 - almost exactly the first pillar's turn-37 appearance, 2 turns later. That timing match was
the thread that unravelled the whole mechanism:

- `load_level` calls `0x41C140` only when `BYTE[ds:0x89C661] bit 0x8 AND BYTE[ds:0x89B7A3] bit 0x8`
  are BOTH set (`0x42B501`-`0x42B513`) - an alternate/rarer path, neither bit set in the observed
  session, which is why it never ran.
- The ORDINARY path, a few instructions earlier in the SAME function and reached unconditionally for
  every active tribe (`0x42B446`-`0x42B47F`): `set_tribe_start_pos` (`0x419790`) -> `clear_tribe_1`
  (`0x419810` - derives the RC anchor from the shaman's own position, calls `0x44FF80` to reserve its
  land) -> `process_tribe_1` (`0x419880` - issues the shaman **order-kind 18**, `order_execute`'s own
  dispatch table `0x432D18`, previously flagged "not traced").
- Order-kind 18's handler (`0x433A10`, newly traced) is the shaman's own 4-state "(re)build the RC"
  task: states 0-1 walk to the site; **state 2** box-clears the ground and spawns the **"prepare rs
  land" effect** (class 7 type 8, `0x50C780`/`0x50C840`) - its ~20-tick run is exactly `tribe+0x93D`
  bit 0's observed turn 14-34/35 window; **state 3**, once the ground-flatten finishes, fires one
  **`class-8/type-1` "standard shot" projectile per pillar slot**, a tick apart, each carrying a
  generic impact-spec (`+0x7C=7`/`+0x7D=7`/`+0x80=`slot/`+0x82,0x84=`target position).
- The shot's own arrival triggers the GENERIC class-8 impact handler `0x4BB290` (shared by every shot
  in the game - fireballs, volcano shots, etc., each with their OWN different impact-spec), which
  stages `(slot, x, z)` onto the scratch stack `0x892443` and spawns `alloc_unit(class=7, type=7)` -
  landing in `0x50C690`'s already-documented "move rs pillar" slot-replace logic.
- Each shot's own flight time (varying by distance from the shaman to each of the 8 ring slots) is
  exactly what produces the observed staggered 1-3-tick gaps between pillar appearances - no
  per-turn poller, no hidden scheduler, just ordinary projectile travel time.

Net: `0x41c140`'s own code was correct and unchanged throughout this whole investigation; it's simply
the alternate/rarer of two level-load paths, and the ordinary one (`process_tribe_1` -> shaman order
18 -> shots -> generic shot-impact handler) is what actually builds the Reincarnation Centre on a
normal level load. Full write-up: `docs/functions.tsv` rows `0x41c140`/`0x50c690`/`0x432d18`/`0x4bb290`
(all extended), new rows `0x48dc26`, `0x44ff80`, `0x450610`, `0x419790`, `0x419810`, `0x419880`,
`0x433a10`.

**Tool**: `scripts/watch_pillars.py` (committed, reusable) - run via
`scripts/docker/capture.sh scripts/watch_pillars.py --every 0.02` inside the Docker rig (see
"Docker headless rig" below), started before the level loads (it retries `find_game()` until the
process appears, then logs unconditionally from turn 0). Resolves each pillar's thing-id through
the generic id->pointer table confirmed in `dis.txt` as `mov reg, DWORD PTR [reg*4+0x890390]`
(a flat array of live runtime pointers, one per thing-id, not a stride-based index into
`unit_array` - worth noting generically, this wasn't spelled out this precisely before).

## Docker headless rig (new this session - the game is now runnable in-container, not just inspectable live by the user)

A full headless Wine + Xvfb + x11vnc + openbox rig already exists (`docker-compose.yml`,
`docker/Dockerfile`, `docker/entrypoint.sh`, `scripts/docker/*.sh`) - `cap_add: SYS_PTRACE` gives
root-inside-container real ptrace access to `/proc/<pid>/mem`, no host `sudo` prompt needed.
Previously documented as existing (`docs/camera.md`) but this session is the first to actually
drive it end-to-end for a new investigation:

- `docker compose up -d` (from the repo root) starts it; `docker compose ps -a` to check state -
  if a stopped container shows `Exited (1)` on restart, it's almost always a stale
  `/tmp/.X99-lock` left in its writable layer from a prior run ending uncleanly; `docker compose rm
  -f pop3 && docker compose up -d` clears it (safe - the Wine prefix and this repo are both
  separately bind-mounted, nothing is lost).
- **Mouse-cursor relative-mode drift (the game's own rendered cursor position silently decoupling from the
  real X11 pointer position `xdotool` controls, making precision clicks on small HUD icons unreliable or
  impossible) is a known, GENERAL issue with this game/engine - not specific to this Docker rig, Xvfb, or
  headless setups.** It happens outside Docker too, on Wayland or with multiple displays. **The reliable fix
  is a game restart** (kill wine, relaunch), not trying to re-calibrate an already-drifted session via more
  mouse moves - confirmed after two separate live sessions each burned significant budget fighting this
  before learning the fix. Restart BEFORE attempting any precision click, not after the drift is already
  causing problems.
- `scripts/docker/launch_game.sh` / `start_level1.sh` launch the exe. **The main menu's
  highlighted/default item is NOT reliably "NOUVELLE PARTIE"** even on a cold wine process - it
  persists the last-used item across full process restarts (some menu-state file in the shared,
  host-bind-mounted Wine prefix), so a fresh container can land on e.g. "MULTIJOUEUR" instead.
  Don't assume the documented key sequence's defaults still hold; screenshot
  (`docker compose exec pop3 bash -c "import -display :99 -window root /tmp/x.png"` then
  `docker cp` it out) to check the actual highlighted item before pressing Return.
- **"Tight-loop key presses drop a third to half of them" (this doc's own earlier claim) could not
  be reproduced in a later, much more rigorous session** - ~10 trials of `xdotool key Up`/`Down`
  against the in-level pause menu's 7-item list, varying delay from 1.5s down to 1ms between
  presses (individual `docker compose exec` calls, a single `bash -c` shell `for` loop, and
  `xdotool key --repeat N --delay D` with no process-spawn overhead at all) all landed on the
  exact expected item, every time but one. **Found instead: this menu's Up/Down focus cycle is
  CIRCULAR over 8 stops** (the 7 visible items plus "RETOUR" below them - wraps from the last
  item to "RETOUR" to the first item and back, confirmed with a 5-press batch landing exactly at
  `(start - 5) mod 8`) - a prior session assuming simple clamping at the list's ends would
  misread a wrapped result as "missing" presses, which may explain some or all of the originally
  reported drops without any real input-reliability problem. **One anomaly did occur once** (3
  `Up` presses at 1.5s from "OPTIONS" landed 2 steps in the WRONG direction instead of 3 steps
  up) and was never reproduced despite many follow-up attempts with the same timing - possibly
  specific to the first keypress right after a menu first opens/gains focus, but a repeat of
  that exact scenario (close pause menu, reopen, immediately send presses) landed in a different,
  confounding "NIVEAU RATE" (level failed)/Escape-toggle state instead of a clean reopen, so this
  was not conclusively isolated. **Net practical guidance, updated**: single presses with a
  screenshot to confirm are still the safest default, but don't assume a batch's "wrong" landing
  spot means dropped keys before checking whether the control simply wraps around - and a single
  unreproduced miss doesn't mean every batch needs re-verifying one key at a time.
- **Simplest fix, once found this session: the exe takes an undocumented `-LEVEL N` command-line
  switch** (confirmed via `strings D3DPOPTB.EXE`, alongside the already-known `-allres` etc.) -
  `wine D3DPOPTB.EXE -allres -LEVEL 1` skips straight to the level-select star map with that level
  already focused (one `Return` away from actually loading it), bypassing the unreliable menu
  navigation above entirely and making repeated fresh-level captures deterministic. Still shows the
  Bullfrog/EA legal splash first (any keypress dismisses it).
- Which level is the tutorial: the main menu's Tutorial is level 79 (`levels/levl2079`); campaign level 1 only has
  scripted help messages of its own. The tutorial's script is **`levels/cpscr057.dat`**, not a `cpscr079` (none
  shipped): `levl2079.hdr` gives blue no script (byte 99 = 0) and red script 57 (byte 89), and red's script runs the
  whole tutorial (messages, flybys, totem triggers, the hut steps). Dump it with open-populous
  `cargo run -p pop3-ai-script --example ai_script_info -- <levels>/cpscr057.dat --source`.
- The in-level scripted help (level 1) pauses the simulation turn counter (`0x89D188`, confirmed static
  while a modal dialog is up) on scripted checkpoints (e.g. "I've built my reincarnation site..." at
  turn 77 in this session's run) - if a poll looks "stuck," check for a dialog via screenshot before
  assuming the poller is broken.
- Screenshot recipe: `docker compose exec pop3 bash -c "import -display :99 -window root
  /tmp/x.png"` (ImageMagick, already in the image) then `docker cp pop3-rev-pop3-1:/tmp/x.png
  <local path>` - the container's `$DISPLAY` is `:99`, not the host's.

## Scripts this session (scratchpad, not preserved across sessions)

Written to `/tmp/claude-1000/-home-laurent-compile-pop3-rev/<session>/scratchpad/`: `max_charges.py`
(the `struct_56B` poke that didn't stick), `max_charges2.py`/`unblock.py` (the `incoming`/`blocked`
pokes that did, transiently), `diag.py`/`diag2.py` (read-only state dumps), `watch_unblock.py`
(continuous re-clear loop), `watch_cast.py` (poll during a live cast attempt). Scratchpad paths are
session-specific and get cleaned up; the snippets above are the parts worth keeping.

## `process_cmd` breakpoint method: Escape confirmed as `ui_cmd 0x9b`, and a likely resolution of the long-chased Space/alarm mystery (later session, 2026-11-08)

Picking up `docs/trace-backlog.md`'s own "a live memory check is very likely faster than continuing
static analysis" recommendation for the unresolved "Space: bell alarm" keybind - this session set up
the Docker rig fresh (`game/D3DPOPTB.EXE` wasn't present; copied in from the host's own
`~/.wine/drive_c/Program Files (x86)/Bullfrog/.../D3DPOPTB.EXE`, sha256 `3a5065c7...` - matches
AGENTS.md's second known-good build) and drove it to a running level 1 (`start_level1.sh`'s own fixed
sleeps weren't enough this run - needed 4 Escapes, not the scripted 1, to clear a longer intro FMV;
screenshot-and-adjust, as the script's own comments already warn).

**Method - a GDB hardware-breakpoint-free software breakpoint at `process_cmd`'s own argument load,
NOT a watchpoint on a global**: `process_cmd`/`0x4AAB80`'s raw `ui_cmd` id argument is loaded into
`ebx` at `0x4AAB9A` (`mov ebx,[esp+0x350]`); breaking one instruction later, at `0x4AABA1`, catches
`ebx` already populated on EVERY call to `process_cmd`, for ANY key/command, before any dispatch -
far more direct than guessing which global a given keybind's handler might write. `docker compose exec
-u root pop3 gdb -q -nx`, scripted via a short Python wrapper (attach, `break *0x4aaba1`, a `commands`
block that `printf`s `$ebx` and auto-`continue`s), run interactively (not `-batch`) so the wrapper can
send `SIGINT` to GDB itself (not the tracee) after sending test keys via `xdotool`, then
`delete breakpoints`/`detach`/`quit` cleanly from the resulting prompt.

**Result**: pressing **Escape** - both inside the tutorial's own modal "OK" dialog and in plain
gameplay with no dialog up - hits the breakpoint with **`CMD raw_id=0x9b`**, live-confirming
`commands.tsv`'s existing `ui_cmd 0x9b` row (previously only "named," flagged as an open question
whether it's a real second entry into the cancel/close state machine `0x9c`'s row already documents).
This is the first live (not purely static) keybind confirmation in this catalog's history - worth
updating `commands.tsv`'s own `input` column for `0x9b` to `Escape (live-confirmed)`.

**Initial attempt made it look like a much bigger blocker than Space alone**: `b`/`space`/`g`/`Tab`/
`Return`-in-gameplay/`p`, sent via both `xdotool key` and held `keydown`/`keyup`, first produced ZERO
breakpoint hits, while Escape and dialog-Return worked every time. **User correction: this is a focus
problem, not a broken input path - keep the game window focused the whole time, not just activated
once.** That was the key: the active window (checked via `xdotool getactivewindow getwindowname`) kept
reading back as `Wine Desktop` (the real top-level X window in Wine's virtual-desktop mode; "Populous,
The Beginning", id `23068687`, is a child of it, not independently focusable via `xdotool
windowactivate`/`windowfocus` - those calls report success but don't stick). Minimizing OTHER X11
interactions between focus being naturally correct (right after live menu/dialog navigation, which
inherently proves input is reaching the game) and sending the test key - no screenshots, no window
queries in between - made `b` reliably produce **`ebx=0xbf`**, confirming the long-standing static
guess for shortcuts.md's "B: help the tower" keybind, live, for the first time. A background loop
calling `xdotool windowactivate`/`windowfocus` continuously on the CHILD window id did NOT help and if
anything made things worse (every single key dropped while it ran) - likely fighting Wine's own
internal focus bookkeeping rather than helping it. **Net practical recipe**: do the minimum number of
X11 calls between a known-good input moment (menu/dialog navigation) and the test keypress; avoid
touching window focus explicitly on the child id at all.

Even with that fixed, delivery stayed flaky - consistent with this repo's older finding ("Docker
headless rig" above) that `xdotool key Down`/`Up` bursts silently drop a third to half their presses;
isolated single keys here had a roughly 1-in-4-to-5 hit rate, not 100%. A big WIN from this, though:
during one interleaved `b`/`space`/`b`/`space` run, ONE hit came back as **`ebx=0x59`** - a raw id
`commands.tsv` had never seen before. Resolved its handler address with the exe-raw-byte-table method
(`docs/trace-backlog.md`'s own "Notifications" section documents the technique) without needing
another live session: `0x59` -> `0x4AABD1` (the shared fallthrough shim) -> second table -> **`0x4ABD0D`**.
Static tracing of that handler (and its callees) turned up a complete, previously uncatalogued
mechanism - see `docs/functions.tsv` (`0x4da2a0`/`0x4f0e00`/`0x417ca0`/`0x417d80`/`0x4abd0d`) and
`docs/commands.tsv` (`ui_cmd 0x59`) for the full write-up: a per-person per-turn detector
(`0x4DA2A0`) stages "a hostile is threatening one of my people, here's where" into three new globals
(`0x8922DC`/`0x89C6A5`/`0x89C6A1`); a per-turn validator (`0x4F0E00`, called from `main_loop_inner`
right next to the already-documented fight-notification writes) expires it and periodically plays
**sound `0x23`** while it's live (very plausibly the actual alarm sound); and `0x4ABD0D` - `ui_cmd
0x59`'s own handler - consumes the staged position and jumps the camera there via a newly-traced
camera-recenter pipeline. This is the most complete, best-corroborated candidate yet for the
long-chased "Space: camera to the tower/fight under attack" keybind - though the live key-binding
itself is PROBABLE rather than certain (one hit, in an interleaved test, never cleanly reproduced in
isolation - `b` was tested 11 times total and never once produced `0x59`, making it the more
parsimonious source, but a cleaner reproduction - ideally with a real pending in-game attack - would
settle it definitively). The earlier "arrow key pans the camera" read from an even earlier session may
still be a false positive (a scripted tutorial camera move coincident with the keypress) - not
re-checked this session, now a lower priority given the focus fix above would make it easy to re-test
cleanly.

**Hazard found the hard way, three times: do NOT let this GDB session get killed uncleanly while
attached, and don't assume a clean-looking detach always leaves the game healthy.** Three times this
session the wine process crashed outright (Wine's own "Program Error"/WineDbg popup, `Exception
c0000005`) - twice after a GDB session ended via `subprocess.run(..., timeout=N)` (which `SIGKILL`s GDB
on timeout) rather than a clean `delete`+`detach`, and once for an undiagnosed reason after a session
that reported a clean detach. A `SIGKILL`ed GDB leaves its software breakpoint's `0xCC` byte physically
patched into the tracee's memory forever (no tracer left alive to restore it) - the NEXT time any
thread executes that address, it traps with no debugger attached and Wine's crash handler fires. Fix
used successfully every time after: a tiny standalone restore script
(`mem.seek(0x4aaba1); mem.write(bytes([0x8d]))` - `0x8d` being this exact build's own original opcode
byte at that address, confirmed by reading `game/D3DPOPTB.EXE` at file offset `0x4aaba1-0x401000+0x400`)
run as a cheap insurance step after EVERY GDB session regardless of how it ended or how clean the
detach looked. Generalizes: any future live session setting a software breakpoint in this exe should
keep a same-recipe restore script on hand and run it unconditionally, and should expect an occasional
hard crash requiring a full level reload even when nothing looks wrong.

## Continued digging on the keyboard/input-reliability question (later session) - a non-interactive GDB automation recipe, a real crash-on-resume, and the mystery narrowed but not closed

Picked up this file's and `docs/trace-backlog.md`'s open "input reliability" thread with two angles:
pure menu-navigation timing experiments (see `docs/trace-backlog.md`'s own write-up of those - net
result: the in-level pause menu's Up/Down turned out to be a CIRCULAR 8-stop cycle, which fully
explains at least some of the "dropped keys" reports as unaccounted wraparound, not real drops), and
redoing this section's own `process_cmd`-breakpoint method headlessly (no interactive terminal) to get
real ground truth on single gameplay hotkeys rather than screenshot-inferred guesses.

**A working non-interactive automation recipe for this method, worked out the hard way**: run
`gdb -q -nx` as root with its stdin attached to a named FIFO (`mkfifo /tmp/gdbin; gdb -q -nx
< /tmp/gdbin > /tmp/gdbout 2>&1 &`), then feed it commands with `cat > /tmp/gdbin <<'EOF' ... EOF`
from separate `docker compose exec` calls. **Critical gotcha**: GDB treats EOF on stdin (which happens
the instant a `cat`/`echo` writer closes, if no other writer is currently connected) as "quit", with any
confirmation prompt auto-answered yes since input isn't a terminal - so a batch of commands that ends
WITHOUT a `continue` (i.e. one that returns to an idle prompt waiting for the next line) will
immediately self-quit the instant that write call's file descriptor closes. **Fix**: always end a batch
with `continue` (or any command that puts the inferior back in a running, non-prompt-waiting state)
before letting the writer close - confirmed this works across several batches (`attach` + `break` +
`commands` block + `continue` all sent as one write processed cleanly, inferior kept running after the
writer closed). A separate, STANDALONE one-line batch like `info breakpoints` with no trailing
`continue` reproduced the EOF-quit immediately, confirming the mechanism. **Reassuring follow-on
finding**: this EOF-triggered quit is NOT the same hazard as this section's own documented
`SIGKILL`-on-timeout warning above - `kill -INT <gdb_pid>` (used to interrupt a running inferior, the
documented way to get back to a prompt) successfully stopped the inferior as intended, and the
breakpoint byte at `0x4aaba1` was confirmed still `0x8d` (the correct original byte, not the `0xCC`
software-breakpoint marker) immediately afterward even though gdb's own process had already exited by
the time the next command was sent - i.e. the EOF-quit that followed the interrupt was a CLEAN quit
(detaches and un-patches breakpoints like a normal `quit` would), not an orphaning one. Only a hard
`SIGKILL` (e.g. from a timeout) skips this cleanup, per the existing warning above - worth keeping
both cases straight for next time, and still worth running the file-offset-byte restore script as cheap
insurance regardless, exactly as already recommended.

**A real, reproducible crash found this session**: with the breakpoint armed and the inferior
`continue`-d, a single mouse click (`xdotool mousemove ... click 1`) cleanly hit the breakpoint -
`HIT ebx=0x66` (already-catalogued `commands.tsv` row: packed cursor-coordinate dispatch, i.e. this
really was the click, not a stray keyboard event accidentally in the same combined `xdotool` call) -
but the very next `continue` crashed the process outright: GDB reported `SIGSEGV` at a corrupted
address (`0xffff800f004aaba1` - note the garbage high bits glued onto the real `0x004aaba1`, looking
exactly like a sign-extension bug in resuming a 32-bit breakpoint under this process's reported
architecture), and Wine's own "Program Error" dialog appeared for `D3DPOPTB.EXE`. This happened on the
FIRST hit of a fresh session, not after many hits or a long run, and every `attach` this session printed
a slightly different architecture-mismatch warning (`i386:x86-64 is not compatible with reported target
architecture i386` one run, `...i386:x64-32` another) - consistent with GDB's own WoW64/target-arch
detection being unstable in this specific Wine build/container combination, and a very plausible
root cause for BOTH the occasional crashes this file already warned about AND at least some of the
previously-reported "a key worked once but then nothing" flakiness: if resuming from a hit has a real
chance of corrupting execution, every session using this method should expect it and treat a sudden
unresponsive game (screenshot stops changing, no further hits) as "probably crashed," check for the
Wine error dialog before assuming input itself is being dropped.

**Still unresolved**: a second, fresh session (clean relaunch, breakpoint re-armed, confirmed set via
`info breakpoints`) produced ZERO hits across several individual `Escape` and one `Return` press while a
tutorial modal dialog ("J'ai créé mon haut lieu de réincarnation...") was up on screen, each checked
individually with the game screenshot confirming it was alive and rendering the whole time (not
crashed, not stuck) - a real non-crash, non-EOF-quit case of keyboard input simply not reaching this
breakpoint, differing from the EARLIER documented session where Escape hit reliably "both inside the
tutorial's own modal OK dialog and in plain gameplay." Not root-caused this session - candidates worth
checking next time: (a) the window-focus hazard this file already documents (many intervening
`docker compose exec`/screenshot calls happened between presses, exactly the pattern previously blamed
for dropped input), (b) modal dialogs specifically may route Escape/Return through a DIFFERENT code
path than `process_cmd`'s main argument-load point entirely (plausible - never confirmed either way),
or (c) a residual effect of the architecture-mismatch warning making this build's breakpoint
unreliable in ways beyond just the resume-crash already found. A concrete next step: re-run the exact
same single-key test immediately after a confirmed-good input moment (e.g. right after the mouse click
that DID hit, in the same session, before any other X11 calls) rather than after a fresh attach with no
prior confirmed-good interaction.

**Resolved immediately after, by elimination**: with GDB fully detached (confirmed via `pgrep`, no
`gdb -q` process left) and nothing else changed, the SAME `Return` keypress that had just failed
silently several times in a row dismissed the still-open tutorial dialog on the very first try. This
points at GDB's mere presence - ptrace-attached to this ~40-thread Wine process, independent of whether
the armed breakpoint ever fires - as the actual cause of that session's input not arriving, rather than
focus loss or a dialog-specific code path (both still-plausible alternatives from the paragraph above,
but this is a cleaner, simpler explanation that fits everything observed: the one click that DID hit
happened right after attaching, before the inferior had been continuously running+ptraced for long, and
every later keypress in that same attached session failed). **Practical takeaway for next time**: treat
any `process_cmd`-breakpoint GDB session as actively degrading input delivery for its ENTIRE duration,
not just something to worry about around the breakpoint hit/resume itself - keep such sessions as short
as possible (attach, get the one data point needed, detach immediately), and don't trust a run of
"no hits" from a long-attached session as evidence about the GAME's own input handling at all; it may
just be evidence that GDB itself is in the way. This also reframes the EARLIER documented
"1-in-4-to-5 hit rate even with good focus" finding from the very first session that used this method -
worth re-measuring that with much shorter attach windows per keypress, now that this confound is known.

## The RC intro's "shaman fires a beam at the stone" visual, traced end to end - and a static mis-read caught by a read-only live poll (later session, 2026-11-08)

Prompted by a user question: "the shaman faces the stone that goes up and there's an animation
between the shaman and the stone, can you trace it?" - the "it rises" half (ground-flatten, 8
staggered pillars, the shaman's own order-kind 18) was already fully documented
(`docs/functions.tsv` `0x433a10`/`0x41c140`/`0x50c690`); the "beam between them" half had never
been chased - the shaman's own state 3 was known to "fire a class-8/type-1 standard shot per
pillar slot," but neither that shot's own per-type init (`init_unit_type_8`'s type-1 case) nor its
per-turn flight handler had ever been opened (the latter was a bare one-line stub: "which exact
behaviour maps to this address is not preserved from the source").

**Resolved the jump table and the two functions statically first**: read `init_unit_type_8`'s own
8-entry table (`0x4bada8`) by pulling its raw dwords directly from the exe file (the same
file-offset trick `docs/trace-backlog.md`'s "Notifications" section already documents for
`process_cmd`'s own tables - `VMA - 0x401000 + 0x400`), confirming type 1 -> `0x4BAB30`. Traced it
and its sibling per-turn flight function (`0x4BAF00`, states 1/2's shared handler) instruction by
instruction - but came away with a mechanically-plausible-looking reading that was actually WRONG in
an important way: a block that copies one field into the object's own current-position field
(`+0x3D`) on its first tick looked, read cold, like it SNAPPED the shot's position straight to its
destination immediately, which would mean no real flight at all (just an instant pop).

**Rather than trust that read, settled it with a cheap, read-only live poll instead of more
disassembly staring** - no breakpoints, no synthetic key presses, so none of this session's earlier
crash risk applied: a short script (scratch-only, not committed) scans the flat thing-id table
(`0x890390`) each tick for any live class-8/type-1 object and dumps its position/destination/launch
fields, run during an ordinary level-1 load (the RC rebuild fires automatically, no player input
needed at all). **The live data overturned the static "snap" reading outright**: across 8 distinct
shot ids (one per pillar ring slot, matching `tribe+0xA0D`'s own 8 slots) sampled turn to turn, each
shot's own `+0x3D` position genuinely moved, turn over turn, from a SHARED launch point toward its
own distinct destination - e.g. one shot's position moved from `(5888,55040,86)` to `(5732,55040,88)`
between two consecutive turns, a real step toward its own destination `(4352,55040,...)`, not an
instant jump. The live data also cleanly resolved which of the two position-like fields
(`+0x70`/`+0x76`) is which - the 8 shots' own `+0x76` values traced out a perfect 8-point ring
(radius ~1536 units) around one shared centre point, which is exactly what all 8 shots' own `+0x70`
held in common - i.e. **`+0x76` is each shot's own individual destination (a ring slot), `+0x70` is
the shared launch point (the shaman's own position/RC anchor)**, the reverse of what a naive
"written first, so it must be the origin" read of the init code suggests.

**The visual itself**: each turn a shot hasn't yet arrived, its flight handler samples up to 20
small jittered points along its own path and spawns a **class-7/type-4 "lightning elem" effect** at
each one - the exact same falling-bolt-chain-link object the Lightning spell's own visible bolt is
built from (`process_lightning_elem`/`0x50BD70`, already documented). So the player-visible effect
really is a beam of sorts: a rapid burst of brief lightning-bolt segments snapping from the shaman
to the target ring slot, resolving (per the live data) within 1-2 turns - matching the
already-documented "staggered 1-3-turn gaps between pillar appearances" from a much earlier session.
Full write-up: `docs/functions.tsv` rows `0x4bab30` (new), `0x4baf00` (rewritten from the old stub),
`0x433a10` (cross-reference added).

**Methodological takeaway**: a static disassembly read that "looks" unambiguous can still be wrong
about which of two similar-looking fields is which, especially for a function explicitly flagged by
an earlier session as having lost its own field semantics; a short, READ-ONLY live poll (no
breakpoints, no synthetic input - just `/proc/pid/mem` reads, the same safe technique
`watch_pillars.py` already established) is cheap insurance worth reaching for whenever a static trace
produces a mechanically-plausible-but-narratively-odd conclusion (here: "the projectile instantly
teleports to its target," which would be a strange thing for this engine to actually do given the
many OTHER shot types that visibly fly).

## Reproducible mouse-click recipe for loading a specific save, and the real root cause of the cursor-drift bug (later session, 2026-11-11)

**Root cause, refined across the session (an earlier draft of this section blamed a
DirectInput-exclusive MOUSE - wrong)**: `WINEDEBUG=+dinput` shows the exe acquiring two DirectInput
devices (`DISCL_FOREGROUND|DISCL_NONEXCLUSIVE` and `DISCL_EXCLUSIVE|DISCL_FOREGROUND`), but
**neither is the mouse** - a prior session already identified the second device (`0xd05e58`) as the
joystick, and the mouse is handled through ordinary win32 events. The key fact: **the game keeps
its OWN internal cursor position (an accumulator fed by mouse events), and its menu hit-testing,
hover highlighting and cursor sprite all follow that internal position, not the live X11 pointer.**
A large pointer warp (one big `xdotool mousemove`, or a fresh VNC connection's first pointer event)
desyncs this accumulator from the real pointer; small continuous deltas (real mouse motion, small
`mousemove_relative` steps) track fine. Confirmed from a `WINEDEBUG=+cursor,+win,+message` capture:
a click was delivered as `WM_LBUTTONDOWN` at the exact intended window-local coordinate
(`X11DRV_ButtonPress ... pos (320,220)`) **and the menu still did not react**, because the game
hit-tested against its own (shifted) internal cursor, not the message coordinate. The
`MouseWarpOverride=disable` / `Managed=N` registry keys under `HKCU\Software\Wine\X11 Driver` did
NOT fix this (reverted; not part of the recipe).

**The internal cursor position was found by live memory scan (scan for (x,y) dword pairs, nudge the
pointer by a known delta via small relative steps, keep pairs that moved exactly that delta) - five
dword-pair globals, all holding the same window-local (x,y), plus two related neighbours:**

| Address | Holds |
|---|---|
| `0xD0597C` | internal cursor (x,y) - in the same region as the DirectInput device structs (`0xd05e58` joystick), likely the primary accumulator |
| `0xA69030`, `0xA69070` | same value - game-side copies (`0xA69078`, right after, is the offset pair `0x4AA1C0` subtracts in its 0x200/0x180 mode) |
| `0x749C90`, `0x749DF4` | same value - further copies |
| `0xA69038` | cursor + a small constant offset (~26,27) - hotspot or previous-position |
| (heap, e.g. `0x364fe7c`) | wine's X11-side position - tracks the REAL pointer, useful as ground truth |

**The instant fix (no game restart needed): write the real pointer's window-local position into
those five dwords** - `scripts/cursor_resync.py` (committed) does exactly that, run inside the
container as root with the mouse held still:

```
docker compose exec -u root pop3 python3 /repo/scripts/cursor_resync.py
```

Live-confirmed: the rendered cursor snaps to the real pointer immediately (hover highlight updates
too) and STAYS in sync through subsequent small-step movement. Re-run it whenever drift reappears
(after any big warp - including right after connecting over VNC: connect, put the mouse inside the
game window, hold still, resync, then move normally).

**If writing memory is not an option, the workaround is: never send one large absolute `xdotool
mousemove`; move in small `xdotool mousemove_relative -- dx dy` steps (≈±10 to ±40 px per step,
short `sleep` between steps).** This tracked 1:1 across an entire menu→load-list→row-select→load
sequence. A single large relative jump also desyncs - break big moves into several small steps.
Watch the window edges: the real pointer can exit the 640x480 window while the rendered cursor
appears stuck inside (motion stops being delivered once the pointer leaves the window rect), and
cursor-at-edge also triggers in-game camera scrolling.

**Reproducible click/step recipe to load a specific save from the main menu**, captured this
session at window position `728,455`, size `640x480` (confirmed via `xdotool getwindowgeometry`;
re-check if the window ever opens at a different position/resolution). The main menu's highlighted
item persists across restarts (see "Docker headless rig" above) so the exact first move needed
varies; the shape of the recipe is: small relative steps toward the target, screenshot to confirm
the right item is highlighted, click (explicit `mousedown 1`/sleep ~0.15s/`mouseup 1`, not plain
`xdotool click 1` - that was observed to silently no-op at least once this session), screenshot to
confirm the click landed, repeat for the next target:

| Step | Target | Approx. local offset (x,y) from window top-left |
|---|---|---|
| 1 | Main menu "CHARGER PARTIE" | `(320, 220)` |
| 2 | Load-list row 1 (default-highlighted save) | `(90, 174)` |
| 3 | Load-list row spacing | `+18` per row down (row *N* ≈ `(90, 174 + 18*(N-1))`) |
| 3b | 2nd-last row in this save list (row 7 of 8) | `(90, 290)` |
| 4 | "CHARGER" button (under the list) | `(320, 410)` |

Selecting a specific list row sometimes still lands one row off on the first click (the list box's
clickable text also starts a little right of its left border - click inside the text, e.g. local
x≈90, not right at the border edge x≈60, which visually hovers but doesn't select) - nudge with one
more small relative step (`±18` in y) and re-click if the highlighted row isn't the intended one
yet. This off-by-one-row hiccup persisted even with the small-step technique and is a separate,
minor issue from the large-jump desync above.

## RC shot trail corrected: it's a small sparkle, NOT a lightning bolt (later session, 2026-11-08)

The previous session's own "it's a chain of lightning-bolt segments" conclusion was wrong - caught by
the user, who had already implemented it in open-populous and compared it against the real game.
Re-traced statically first, then confirmed with actual screenshots.

**Static re-read found a real error in the earlier trace**: `0x50BEB0` (called from `process_lightning_elem`/
`0x50BD70` once a falling piece's own lifetime expires) does NOT spawn a new chained object - it was
misread. It operates on the SAME `self`: sets its state back to 4 (falling) and calls `unit_set_object`/
`0x4EE700(&self+0x33, kind, offset)`, where `offset` is the object's own CURRENT sprite index plus 4 and
`kind` (1, or 0x1D once a threshold byte is hit) selects a row in the draw-class table `0x5A6AF8`. So this
is one single object that falls under physics and periodically advances its own sprite frame/draw-class -
not a chain of multiple pieces each spawning the next. Table row 1 (the normal case) is a near-empty,
minimal entry - nothing in it suggests a dramatic zigzag bolt shape.

**Live screenshots settled it beyond doubt.** Set up the same Docker rig, loaded level 1, and this time
captured the exact turn window (37-52) tightly - a small script polling `simulation_turn` directly and
firing `import` screenshots only while turn was in range, avoiding the earlier sessions' problem of
screenshots landing well before or after the shot-firing window. Zoomed crops of turns 37 and 41 show
the effect clearly: a single tiny, tribe-coloured (blue, matching the local tribe) 4-point sparkle/glint,
floating near the shot's current position - visually indistinguishable in style from the small gold
sparkles the ground-levelling ring effect already uses nearby, just a different tint. **No bolt, no
zigzag, no jagged line, nothing connecting the shaman and the stone at all** - the "connection" a player
perceives is just "a few twinkles drift from near her to near the slot, then the stone appears," not a
rendered beam of any kind.

**Corrected**: `docs/functions.tsv` rows `0x50bd70` (now named `process_lightning_elem`, rewritten to
describe the real single-object sprite-advance mechanism), `0x4baf00` (the "lightning elem"/"crackling
arc" language replaced with "falling spark"/"tiny sparkle"), and `docs/unit_types`'s own class-7/type-4
row (renamed from "lightning elem" to "falling spark" with a note on the correction). The object is still
genuinely SHARED with Lightning's own falling-bolt-chain (confirmed, same function), but its actual
on-screen appearance is a generic small sparkle, not anything lightning-shaped - the old name was an
unverified guess (almost certainly inherited from "this is the same object Lightning's code uses" without
ever checking what it draws), not a finding, and no future session should assume a "lightning" label in
this catalog means the game actually draws a bolt.

**Methodological note, sharpening the previous session's own one**: a live screenshot beats both a static
disassembly read AND a live memory-poll of struct fields when the question is specifically "what does
this look like" - the earlier position-tracking poll correctly proved the object moves, but said nothing
about its shape/colour, which is exactly the kind of claim this session's static trace got wrong by
inferring it from a type NAME in `docs/unit_types` (itself unverified) rather than the actual sprite/
draw-class data. Tight-window screenshot timing (poll `simulation_turn` in-process, fire `import` only
while in the target range) is the fix for the earlier sessions' own "screenshots landed outside the
window" problem - worth reusing for any future "what does X actually look like" question.

## Spy disguise player path, cracked end to end live - and the breakpoint methodology that finally worked (session 2026-11-11)

**The question** (open across many sessions): what actually happens when the player, with a spy
selected, clicks the per-tribe HUD square (the red/yellow/green stack above the spy's population
icon, one square per other tribe - its own hover/click tooltip is "Icône tribale <name> : voir
l'encyclopédie...") to order a disguise. Static analysis had the application primitive
(`0x4DE760`) and a suspected order kind (16) but never the player-facing trigger.

**The answer, live-confirmed** (the user drove the game over VNC; all three captures agree):

1. HUD tribe-square click (spy selected) arms a per-tribe action byte (`0x89da88` table, values
   5-7 observed) + pending flag `0x895e9b`, and lands as **`ui_cmd 0x7e`** in `process_cmd`.
2. `ui_cmd 0x7e` calls **`0x4AA8B0`**, which queues
   `set_tribe_command(player_tribe, (0x37|0x57)+idx, cached_click_pos)` ->
   **`tribe_cmd 0x5c/0x5d/0x5e`** (flagged variants of bases 0x3c-0x3e).
3. `process_tribe_cmd`'s shared case (`0x43EDEA`) -> second-level dispatcher **`0x444F60`**
   (opcodes 0x1E-0x5E) -> stages `tribe+0x8C1` (`0x435780`) -> `0x435C40`+**`0x435CB0`** builds
   ONE command group (**order kind 0x10**, target tribe in `group+0x6`) and assigns it to every
   selected unit's **secondary** order slot `+0x8B[0]` via `group_assign 0x436d00` (slot write
   live-captured at `0x436d4e`; ordering 4 spies at once produced one shared group id in all four).
4. Next sim turn: `order_execute` kind-16 inline case (`0x43281b`) calls
   **`0x4DE760(spy, tribe)`** -> `+0xB2 = tribe<<6 | 63` and the familiar countdown. Captured
   mid-write at `0x4de799` (`+0xB2` read back `0x3F` with the game frozen between the two write
   steps, `0xFF` after resume, `0xC0` once the countdown elapsed).

Catalog rows: `commands.tsv` `tribe_cmd 0x5c/0x5d/0x5e`, `ui_cmd 0x7e/0x7f`; `functions.tsv`
`0x4aa8b0`, `0x444f60`, `0x435780`, `0x435cb0`, plus updated `0x4de760`/`0x432d18`. Open ends in
`trace-backlog.md`: the ARM half (the square click's own handler - `0x895e9b` setters cluster
around `0x438100`-`0x4382xx`), the exact idx->kind-0x10 mapping, the 0x37-vs-0x57 base variant
meaning, which of 0x5c/0x5d/0x5e maps to which tribe/action, and `ui_cmd 0x7f`'s own role.

**Methodology - what finally made live capture reliable (and what didn't):**

- **The resume-after-hit crash is NOT avoided by `hbreak` or by `set architecture i386`** - a
  hardware breakpoint at `0x4de760` with an auto-`continue` commands block still SIGSEGV'd the
  game on the first resume, exactly like the software-breakpoint sessions. BUT the hit's own
  `printf` lands in the log BEFORE the crash, so "arm, let it hit once, read the log, restart the
  game" yields one clean data point per run even when every resume dies. Two of this session's
  captures were exactly that.
- **The pattern that avoids the crash entirely: a hardware WATCHPOINT with NO `continue` in its
  commands block.** The game freezes at the faulting write; read everything calmly (`info
  registers`, `x/80xw $esp` - raw return addresses in the 0x4xxxxx range give the full call chain,
  since `bt` stays broken under the architecture mismatch); resume manually only when ready, or
  `delete` + `detach` without ever resuming past a trap. No crash occurred in any of this
  session's watchpoint stops, across several fire/resume cycles.
- **Watch the data, not the code**: watching the spy's own `+0xB2` (disguise byte) and `+0x8B`
  (secondary order slot) caught both halves of the mechanism with zero noise, where breakpoints on
  shared code (`0x4de760`, `process_cmd`) caught mostly background/AI hits. A first watchpoint on
  `+0x9B` (primary slot) that NEVER fired while the disguise still applied is itself what proved
  player orders land in the secondary slots.
- **Expect one false fire per order lifetime**: the order's own completion CLEARS the watched slot
  (write at `0x43668a`, from `order_execute`'s shared tail) - resume past it before the real test.
- **FIFO-gdb improvements over the documented recipe**: keep a persistent dummy writer
  (`exec sleep 100000 > /tmp/gdbin &`) holding the FIFO open, so each command batch's writer
  closing no longer EOF-quits gdb - this made multi-phase sessions (re-arm, resume, re-read)
  practical. `kill -INT <gdb pid>` remains the way to get a prompt while the inferior runs.
- **`winedbg --auto` from a prior crash dialog holds ptrace on the game** and blocks `/proc/mem`
  writes (EIO) until killed. Separately, even with NO tracer attached, direct `/proc/<pid>/mem`
  WRITES returned EIO on a page that mapped `rwxp` and read fine (cause not identified - reads
  never failed); `gdb -batch -p <pid> -ex 'set {int}ADDR = VAL' -ex detach` is the reliable
  fallback writer, used for cursor resyncs while investigating.
- The cursor-desync fix (own section above) held up as the enabler for the user's VNC driving:
  resync after connecting, and after any big warp.

### Follow-up, 2026-11-12 (static): the ARM half and every remaining detail of the disguise chain

All five open leads from the session above are now resolved or sharply narrowed, statically (no live
session needed - the capture data was enough to anchor the reads):

- **The opcode trio 0x5c/0x5d/0x5e does NOT encode the action or the tribe** (corrects the first
  write-up): the commit opcode is `base + slot` where slot = the tribe's pending-order staging-ring
  cursor (`tribe+0x8C0`, count `tribe+0x8BF`, records `tribe+0x8C1`+slot*10, advance fn `0x4358F0`).
  The ORDER KIND (0x10) and the target tribe id travel in the tribe_cmd's own argument fields.
- **The ARM half**: hovering a HUD tribe square runs widget callback `0x49D5F0` - square ordinal
  (`widget+0x63`) -> the Nth NON-player tribe id (own tribe skipped) -> global `0x5cae80` (0xFF =
  none). Per frame, `0x437010` rebuilds the cursor-context bitmask `0x895e7a` (`0x5cae80 != 0xFF`
  -> bit 0x2000) and `tribe+0xC23` = bitmask of SELECTED person types (`1 << type(+0x2B)` for every
  person with selected-flag `+0x7A` bit 0x80). `0x437750` then picks the armed action: candidate
  kind 0x10 (disguise) requires context bit 0x2000 AND a selected type matching the kind's
  compat mask (`0x5a7dc4 + kind*22`) - **kind 0x10's mask is 0x20 = 1<<5: spy (type 5) only**.
  `0x4380F0` validates it against the context each frame into `0x895e9b` ("a click would act").
- **ui_cmd 0x7e vs 0x7f**: a variant pair (0x7e -> opcode base 0x57, 0x7f -> 0x37), driven by
  input-modifier state bits (`0x98e908/9`); the 0x57 family suppresses staged-flags bit 0x80
  downstream - plausibly queue-vs-replace. Which real button/modifier maps to which: unconfirmed.
- **Pitfall worth remembering**: reading .data-section constants from the exe with the .text
  formula (`VMA - 0x401000 + 0x400`) silently returns wrong bytes - kind 0x10's compat mask first
  read as 0x100 (nonsense) instead of 0x20 (spy). Use the PE section table to map VMAs to file
  offsets for anything outside .text.

Full rows: functions.tsv `0x437010`/`0x437750`/`0x4380f0`/`0x4358f0`/`0x49d5f0` (new),
`0x4aa8b0`/`0x444f60`/`0x435780`/`0x435cb0` (corrected/extended); commands.tsv `tribe_cmd
0x5c-0x5e`, `ui_cmd 0x7e/0x7f` (rewritten). Still open: which input maps to 0x7e vs 0x7f, the
per-code jump table inside `0x4380F0` (armed codes 1-0x22), and the player arson path (unchanged).

## Spy arson, live (2026-11-12): injecting an order the player cannot give, and what the fire really does

**Question** (user): how exactly does a spy set a building on fire - where it stands, the match, the
effect, the duration, the damage, and whether it gets revealed. Arson (order kind 15) is provably not
player-armable (see the disguise sections above), so the live trace had to **inject the order into
memory**: `scripts/inject_order.py` (committed). `auto X Z TRIBE SECONDS` mode finds the nearest live
building of TRIBE to (X,Z) and the nearest live tribe-0 spy (wrap-aware distances - the map wraps at
65536), asserts both records are what they should be, disguises the spy as TRIBE (settled), writes a
kind-15 group and assigns it, then logs every turn: the spy's state/substate/disguise, a byte-level diff
of the building record, and every new class-5/7/8 object within 3000 units.

**Order injection recipe** (what made it work after two failed tries):
- group record (`0x938830 + id*10`): `+0` kind, `+1` flags, **`+2` reference count (u16) - set it to 1
  and increment the live-group counter `0x96AA7A`**; a refcount of 0 underflows when the order is
  released (the most likely cause of the first attempt's crash). `+6/+8` = target, encoded per the kind's
  record (kind 15: a cell-centered position, `(x & 0xFE00) | 0x100`).
- unit: `+0x9B` = group id, `+0x2C` = 10 (carrying out an order), `+0x2D` = 0, **and set `+0xC` bit
  `0x40000000` (the "order (re)starting" flag the handlers test on entry) - without it the unit sits in
  state 10 forever**, doing nothing.
- re-validate the target unit right before writing: in an active war, spies die and their slots get
  reused within minutes (one attempt wrote onto a tribe-3 preacher that had taken a dead spy's slot -
  reverted). The script now asserts class/type/tribe first.
- pick a target the spy can reach without crossing a third tribe: a first run disguised as tribe 2
  walked the long way round through tribe 3's village, got attacked (disguise dropped to the real tribe
  the moment the fight began) and died.

**Results** (all now in `functions.tsv` `0x439d30`/`0x408ab0`/`0x498140`/`0x40a6b0`, `effect_states.csv`
29, `sound.tsv` 0x36/0x53, and rev/orders.md "Spy disguise and infiltration"/"Burning building"):
spy stands on a flagged wall cell of the footprint (~830 units from the hut's center), aims 10 turns,
winds up 24 turns holding the firebrand prop, throws (sound 0x36, a cosmetic ember with a 64-turn life),
8 turns later the order ignites the hut (attacker = the spy's REAL tribe), 24-turn withdrawal. The hut:
4 flame objects, occupants out at T+7, smoke and embers, ONE -100 wood hit at T+47 (a stock companion is
created at full cost first: big hut 300 -> 200, build stage 4 -> 2), burn ends T+126 in "needs wood"
state - damaged, not destroyed. The spy kept its disguise through the whole order; it was revealed ~160
turns later while idling at the scene.

**Correction made the same day**: both class-7 dispatch tables (`0x50A59C` init by type, `0x50AFD4` per
turn by state) are indexed **value-1**. Reading them as value-indexed made the firebrand look like it
shared lightning's strike-point state - the live object's state 29 is what exposed the off-by-one.

### Follow-up: what actually un-disguised the spy (watchpoint capture, same day)

The first arson run's spy lost its disguise ~160 turns after the fire while idle, unhurt and with no
order, which left two candidates open. A second run (save reloaded, same disguise, same target) with a
freezing hardware watchpoint on the spy's `+0xB2` caught the reveal in the act: the call chain on the
frozen stack was `main_loop_outer -> process_tribe_1 -> process_tribe_2 -> maybe_ai_func_1 (tribe 3's AI
goal tick) -> 0x4C5CF0 (AI task branch dispatcher) -> 0x4F8E10 (spy discovery roll) -> 0x4F35B0 (area
reveal sweep) -> 0x4DE7F0 (reveal)`, with tribe 3's record as the argument. **It is the imitated tribe's
computer AI running a discovery check - not combat, not an enemy spy, not an order.** This time it struck
mid-windup: the unmasked spy was attacked, knocked back to the start of its order, retried twice and was
killed, and the hut never caught fire. The roll is random and can fire any time the spy is in that
tribe's area (here before ignition, in run 1 ~13 s after it).
Reusable pattern: `watch *(unsigned char*)(spy+0xB2)` with a commands block that prints `$pc` and
`x/96xw $esp` but does NOT `continue` - the game freezes at the write, read the return addresses, then
`delete`/`detach`. No crash across all of today's watchpoint stops.

## Drowning splash, live (2026-11-16): pushing a person into the sea by memory, and a Ghidra case-label trap

**Question** (user): how is the drowning splash done. Static trace first (person state 2's ENTER
case `0x4D295F` spawns one class-7 type-0x41 effect plus sound 0x11), then a live check on save
"25bis" (load-list row 7) in the Docker rig.

**Push recipe (no spell cast needed)**: Blast's own per-person push (`0x50B740`, plain non-scorching
path) only ORs `+0xC |= 0x2000 | 0x80000` and adds a velocity; writing the same into a live person
(`+0x49/+0x4B/+0x4D` = horizontal ~190 toward the nearest water cell, +100 up) reproduced a real blow.
Water cells: map cell `0x8A03F0 + (cz*128 + cx)*16`, byte+0 low nibble indexes table `0x5AA328`
(stride 14), bit 0x2 = water, bit 0x1 = land. The camera can be moved by writing the local tribe's
`tribe_struct+0x24` (focus x,z) and `+0x32` (yaw); yaw 1024 put the sea in the foreground there.
Script: scratchpad `blast.py` (logs the person and every class-7 type-0x41 object per turn).

**Result**: the person (tribe 0 firewarrior) flew 6 turns, landed in the sea, went to person state 2;
**that same turn** one type-0x41 effect appeared at its exact x/z, height 0, owner tribe 0, **state
52**, lifetime 16, counting down 16..1 and gone exactly 16 turns later (the person drowned in the same
16 turns, -16 height/turn to -256). Screenshots show orange droplets around the unit at impact, then
thin vertical streaks on the water, then the spirit rising.

**Trap caught by the live check**: the live state 52 contradicted the static write-up (state 53).
For the class-7 switches (`switchD_00509c2e` init-by-type, `switchD_0050a769` per-turn-by-state),
Ghidra's `caseD_N` labels are the decremented INDEX (value-1), while for the person ENTER switch
(`switchD_004d290b`) they are the VALUE - confirmed by reading the raw jump tables. Always read the
raw table entry (`table + (value-1)*4`) for class-7 types/states rather than trusting `caseD_N`.

**Side note**: `scripts/cursor_resync.py` used to attach to wine's `start.exe` launcher (its cmdline also
contains `D3DPOPTB.EXE`), so it reported success without touching the game. Fixed: it now skips `start.exe` and
requires the exe to be mapped in the process; live-checked (drifted cursor snapped onto the real pointer).

## Whirlwind, live (2026-11-18)

**Question**: check the static Whirlwind trace (open-populous rev/spell-effects.md "Whirlwind mechanics"), especially
what it looks like: the funnel segments' height scale `+0x6A` (no writer found statically) and the colour classes.

**Rig**: Docker rig, `launch_game.sh`, save "25bis". Menu by keys: focus starts wherever it was left (QUITTER this
time; one Up from MULTIJOUEUR opened "Quitter ?"); Up x6 from QUITTER reaches CHARGER PARTIE. In the load list the
keys only move focus to RETOUR, so rows need the mouse: a small helper that `mousemove`s to the window-local point,
runs `cursor_resync.py X Y`, nudges by 1 px and does `mousedown`/`mouseup` hit every target first or second try
(25BIS text at local (105, 292), CHARGER (320, 375)). Spell panel: "TORNADE" is the striped-funnel icon, row 3 left,
local (20, 322); the spiral icon is another spell. `keep_mana_topped_up.py` keeps the charges coming (~20 s).
`scripts/watch_whirlwind.py` logged every turn; `scripts/ww_to_sea.py` moved a fresh tornado (and its homing point)
onto the nearest open-sea cell and the local camera with it. Both helpers must match the game process by a cmdline
starting with `c:\` - the `wine ... D3DPOPTB.EXE` launcher also has the exe name in its cmdline (first version of
`ww_to_sea.py` attached to it and silently read garbage).

**Results** (all match the static trace unless said):
- 223 logged turns per tornado: sub-state 0 for 200, then 24 dissipating; segments 16 until the switch, then one
  fewer per turn, 0 for the last 7 turns. Speed 120. Re-steer intervals 1-7 turns while homing. 8 dust puffs alive.
- Segments: heights 1350..0 step 90, `+0x68` 512/(i+1), sprites staggered 1142, 1141, ... (frame - i), draw class
  34, and **`+0x6A` = 256 on every segment** (writer still unknown).
- Colour: class 4 on dark land the whole first run. Moved onto the sea: class 5 entered at the bottom and climbed
  one segment per turn (8 S + 8 land after 8 turns), back down to 4 when it drifted ashore. Live palette at
  `0x87EFF8` gives the same tints as the files (-2 #FF2500, -1 #DB8707, 3/4/5 #FFFFFF). On screen the funnel is
  the sprite's own gold either way (average funnel pixel RGB 210/160/65 over land and over sea): **no visible
  colour change over sea in the D3D build**. Bright land (-2/-1) not crossed.
- Lift: 7 spies lifted in the first run, n climbing 1 per turn to 18, heights on the formula (n=4: +341 vs 303±37,
  n=18: ~+1395 vs 1364±37). **New**: a thrown victim still in the bottom segment's cell is caught again (new
  `rand & 7` start) and, since the spiral never lowers it, stays at the throw's height; one spy was caught four
  times, 1560 → 1860 → 2058 → 2334, airborne 107 turns.
- Two wood piles carried, n 0 → 19 in 20 turns.
- Homing kept the sea tornado within about one cell of its target for 100 turns; then it left almost straight.
- Sprites (decoded from `hfx0-0.dat` afterwards): funnel 1136-1151 and dust 1152-1159 are tint-2 alpha sprites,
  cream in every `al0-X`, yet gold on screen: tint 2 at full strength through `alpha.dat` (the table at 0x87F000)
  is palette 155, #E7B33F, which matches the measured 210/160/65 after blending. So the D3D path colours alpha
  sprites through `alpha.dat`, and the per-segment colour class only adds the vertex tint of 0x516270.

## Level 7 RC, live (2026-11-24)

Live, read-only measurement of the Reincarnation Centre build on a genuine level 7 ("L'ennemi invisible"),
asked for by the user (`docs/trace-backlog.md` "Reincarnation Centre animation, full live timing pass on level
7"). Raw per-turn log: `mesurements/rc_level7.log` (`scripts/watch_rc_intro.py`: pillars, `tribe+0x93D`, camera
focus/yaw, flyby event clock `0x969BE0`, every class-7 effect born/dying, every person within 2560 of the site).

**Loading a chosen campaign level** (what finally worked, after several dead ends):
1. Launch normally (`-allres`, no `-LEVEL`), click "Nouvelle partie" with the mouse recipe (move, then
   `scripts/cursor_resync.py 320 152`, 1 px nudge, mousedown/up - a focus click elsewhere lands on
   "Multijoueur"), Escape the FMV. The star map opens on "01".
2. `scripts/docker/capture.sh scripts/set_star_map_level.py 7` - the label switches to "07 : L'ennemi
   invisible" at once.
3. Return (retry: about one in two presses lands). Census check: level 7 has the player's shaman alone, yellow
   with 10 braves + shaman, 59 wildmen; an intro dialog pauses the turn counter at turn 4 until Return.

Dead ends, so nobody retries them: `-LEVEL N` only stores N in `0x89D16E` and the bit it sets in `0x89D17C`
is cleared before the star map; poking `0x89C6DD` (current level) after the star map writes it loads the map of
level 1 under level 7's name (instantly "won", and counted as a win); poking `0x89B73F` (campaign slot) or the
slot table `0x89A059` is overwritten by the star map; patching the new-game init `0x42A0BF` or `0x40F6DA` (a
save-list function, not the star map) does nothing. A GDB write watchpoint on `0x89C6DD` gave the real writer:
`0x48596B` in `0x4858F0`, the campaign start routine, called from the star map at `0x411102` with the
selected planet's record field.

**Results** (turns from the level's own counter, 12 a second):

| What | Turns |
|---|---|
| intro dialog (pauses the counter) | 4 |
| flyby clock starts / camera moves | 11 / 12 |
| levelling busy (`tribe+0x93D` bit 0), sparkle ring alive | 14-35 / 15-35 |
| wildmen -> braves (6 around the site) | 17 (2), 20 (3), 21 (1) |
| pillars appear (slot 7 .. 0) | 38, 41, 42, 45, 46, 49, 50, 53 |
| `tribe+0x93D` bit 0x2 set | 53 |
| last pillar up (16 turns each) | 68 (slot 2: 64, slot 1: 65) |
| camera leaves the site (2nd flyby keyframe) | 63 |
| flyby back at the site | ~300 |

- Same rhythm as level 1 (levelling 14-35, pillars 37..52), one turn later for the pillars.
- Pillar heights: first seen at ground - 240, +16 a turn, end at their own cell's ground (128, 127, 116, 105).
- Sparkles: 32 x 7/0x3C at radius 320 at turn 15 (state 11, die with the levelling at 35); 32 x 7/0x3D a turn
  dropped at radius 0 (turn 15), 320, 480, ... 1920, then 2048 from turn 27 (6-turn life). Yellow's site gets
  its own 32 + 32.
- Conversion: the wildman object disappears and a NEW brave (new id) appears at the same spot, person state 10
  for one turn then 19; two 7/0x3A conversion flashes (tribe 0 and tribe 255) per wildman, 8 turns each.
  Wildmen on the +x side went first: the levelling tests cells at their corner.
- Flyby: level 7's yellow script (cpscr021) starts it on its first 8-turn tick with no turn gate, keyframe 1 =
  the site. Fitted keyframe start `s` -> turn ~ 11 + 1.29 s (4 position keyframes, +-3 turns): the flyby clock
  ran slower than one unit per turn in this rig (cause not checked).
- Screenshots: `rc_*.png` in the session scratchpad only (turns 117-306, flyby with "Tour d'horizon" caption).

**Follow-up, same day: the three open points closed statically.**
- Sparkle frames: hfx 1288-1303 (alpha, tint 2 gold) is a 16-frame twinkle, big four-point flare shrinking
  to a dot and growing back; the small sparkle plays 1294-1299 (the dot part). Both loop one frame per drawn
  frame (`0x4EE7B0` kind 1, end-of-loop action 7 = plain loop).
- `tribe+0x93D` bit 0x2 = "site built": set by the shaman's build order when its last pillar shot goes
  (`0x433A10` state 3). Its only reader is the "remove the player's shaman" switch (`0x41C0B0`/`0x4438A0`, bit
  0x80000): the human tribe's shaman is deleted at once if her site is built, else when the build ends. What
  enables that mode (level option byte `0x89B7A3` bit 0x2) is only filled by block copies - not found.
- The flyby clock counts DRAWN FRAMES (`0x449320` runs from `draw_main`). At flyby start it measures the fps
  over 6 frames, clamps it to 8..24 and multiplies every keyframe start/duration by fps/10: script flyby times
  are tenths of a second. This run calibrated 23 fps (table x2.3, read live) but then drew ~21 fps (1.75 frames
  per turn), hence 1.29 turns per unit. Above 24 fps flybys play faster than intended.

## Wildman eating, level 17, live (2026-11-26)

Question from an open-populous session: the eat sounds (0x03/0xBE) are only played by person state 15, but the
docs had a wildman eating beside its tree in state 5 - does a wildman at a tree make the eat sound at all?

Level 17 loaded with the star-map recipe ("Level 7 RC, live"). `scripts/watch_wildman_states.py --turns 2500`
logged every wildman state change (raw log: `mesurements/wildman_states_level17.log`).

- Wildmen at a tree go 8 -> 5 -> 15 -> 8, the tree still in `+0x72` the whole time: 285 transitions 5 -> 15, all
  pointing at a tree (scenery types 1-3). State 5 is the walk (median 56 turns, max 128 = its give-up timer),
  state 15 the meal (median 73, max 99 = 50 + rand(50)). No non-wildman was ever in state 15.
- Static: state 5's handler (0x4D6970) returns 15 once within 120 units of the tree on both axes; state 15
  (0x4D6BE0) plays 0x03 or 0xBE every turn no sound is attached. So the eat sound does play at a tree, back to back.
- Side finding: the wildman's tree-search radius byte (0x5A7069 row 1 = 0x5A709B) is 12, the same byte the shore
  search reads; the docs said 18.
- Audio is disabled in this rig, so the sound itself was not heard, only the state that plays it reached.
- Save side effect: even a clean star-map start of level 17 rewrote one byte of `SAVE/SAVGAM00.HDR` (offset
  5014, 0 -> 16, i.e. the 0-based level). Back up `SAVE/` before a live session and restore it afterwards; the
  container stop did not rewrite it again.

## Convert spell, level 17, live (2026-11-26)

Question: how is the Convert ring drawn, how wide is it, does it make wildmen move, how long does it last.
Level 17 loaded with the star-map recipe ("Level 7 RC, live"); no player input: the computer shamans cast it on
their own. `scripts/watch_convert.py` logged every 7/0x49 effect, the 7/0x3C sparkles born while one lives and
the people within 4 cells (raw log: `mesurements/convert_level17.log`, three casts, turns 257, 496 and 3098).

- Life 22 at birth (computer caster; 18 for a human per the init), -1 a turn, back to 18 on each conversion,
  deleted exactly 18 turns after the last one. Conversions on effect counters 48/56/64 and 24: every 8 turns.
- Conversions up to (-2.91, +0.11), (+2.78, +2.02), (+2.93, -2.20) cells away: the 7 x 7 computer square. A
  wildman eating at a tree (person state 15) was converted; the new brave is a new id, state 10 then 19.
- Sparkles: 4 new a turn, every one born 1279-1281 world units from the cast cell's centre, life 4-7, 21-24
  alive at once, effect state 47 (static countdown), height = ground - 24 (-24 over the sea).
- No wildman walked towards the effect. One wildman was in person state 8 sub-state 3 (the "on a coast cell"
  branch of the effect) and was converted 7 turns later on the same spot.
- Save side effect again: `SAVGAM00.HDR` changed; restored from the scratchpad copy after `docker compose down`.

## Vault reward icon, level 1, live (2026-11-27)
**Rig**: `launch_game.sh`, New Game by mouse (`cursor_resync.py 320 152`), Escape, `set_star_map_level.py 1`,
Return; `scripts/watch_discovery.py` (read only) logs every discovery 6/2, glow 6/8 and vault 2/18 on change.
- Level 1's vault (#628, building 18) at (767, 64242), ground height 75.
- The visible icon is a **discovery marker** 6/0x0A (#1837) at (768, 64256), height 1147, state 8, sprite 1077
  (building 7's panel glyph), draw class 0, +0x74 = 7, +0x7A = 2 (kind building), +0x78 = 1809 (its glow).
- Its glow 6/8 (#1809): same x/z, height 1067 (marker - 80), state 9, sprite 1417, draw class 0x2B.
- The discovery behind it (#1838) is dormant: state 0, height 875 (ground + 800), kind 2, reward 7,
  availability 1. The two other discoveries of the level (kind 11, availability 3) have no marker.
- Nothing changed over the 40 turns watched (no bob, no turn). Seen in the game (tutorial flyover): a yellow blob
  high over the vault; the glyph itself was too small to see at that distance.
- Not seen live: the vault firing (the shaman was not sent there). `SAVE/` was unchanged afterwards.

## Building construction drawing, level 1, live (2026-11-27)
**Rig**: as "Vault reward icon" above; Escape ends the tutorial flyover. `scripts/list_buildings.py` (read only),
`scripts/poke_building_stage.py` (WRITES memory).
- Level 1 at turn 76: 5 buildings, all built (state 2, draw class 5, stage 4, no wood-stock companion: `+0x82` 0).
- Forced the two blue huts (#625 mesh 131, #626 mesh 107) to draw class 10 (construction renderer) with stage
  0, 1, 2, 3, then back to draw class 5 / stage 4, one screenshot each. The look changes with the stage only:
  stage 0 a bare wooden frame; 1 the frame plus roof ribs; 2 walls and door start; 3 walls whole, roof still
  ribs; draw class 5 the finished thatched hut. Confirms per-face stage flags (`facs` byte 59) drive it.
- Later (turn 3389) #626 had grown into a medium hut (#619, mesh 108). `SAVE/` unchanged.

## Level 1 AI training, live (2026-11-27)
Question (open-populous TODO "trace the computer tribes on levels 1 and 2"): when and how many units red trains
on level 1, and whether bridging to red's island triggers its attack. Results:
open-populous rev/ai.md "Level 1, live: when red trains, and what the bridge really triggers".

**Rig**: `launch_game.sh`, New Game by mouse, Escape, Return (star map opens on level 1).
`scripts/watch_ai_training.py` (read only) logs every person born/removed/retyped, red's person-state changes, a
per-tribe census on change, the first 64 script variables of each script slot on change (red = slot 1) and the
banks every 64 turns. Raw logs: `mesurements/ai_level1.log` (run 1, played, ends with the level won at turn
26 140) and `mesurements/ai_level1_retrain.log` (run 2, red's warriors killed with `scripts/kill_units.py` at
turns 145 and 2485). Decoded script: own scratch printer over open-populous `pop3-ai-script` (not committed).

**Addresses used** (D3D build):
- Script variables: `0x95F7B2 + slot*12552 + 0x1000`, one i32 per `$N` (matched against the values red's script
  sets early on). Slot 0 holds something else (non-script values).
- Red's `INT_ATTR_*` values: one byte per attribute at `0x96081A` (index = attribute - 1000), found by pattern
  search on the values the script sets. All `PREF_*_PEOPLE` and `PREF_*_TRAINS` 0.
- Cursor pick: `0x87CABE` u16 = cell under the cursor (low byte = 2·x, high byte = 2·z, so a half-cell grid), and
  `0x87CAC2` u16 = the thing id under it (0 for ground). `0x87CABC` bit 0 = cursor over a cell.
- Camera focus: tribe record `+0x24` (x, z u16), the same field `ww_to_sea.py` writes: `scripts/cam_focus.py X Z`.
- Cell records `0x8A03F0`, 16 bytes per cell, `+8` u16 ground height: `scripts/terrain_map.py` prints land/sea.

**Playing it with xdotool** (what worked):
- `click.sh` = `mousemove` to the window point, `cursor_resync.py X Y`, 1 px nudge, **wait ~0.5 s**, then
  mousedown/up. Without the wait an order click on the ground is often dropped (the shaman ignored three move
  orders, then took one with a hover first).
- Aim with the pick address, not the picture: hover, read `0x87CABE`, adjust. A move to an unwalkable cell puts
  the unit in person state 33 (blocked), which looks like praying beside a totem.
- The left panel jumps back to Spells whenever a prayer grants a new charge (with a large 3D icon of the spell
  over the view). While braves keep praying at a head, it flips every few seconds: do tab click → icon → plan in
  one quick sequence with small relative mouse steps (a big pointer warp also drops the held plan). The building
  plan's footprint is yellow when valid, red when not.
- Land Bridge from the shaman standing at the shore cell (state 19, not 33); the cursor shows a forbidden sign out
  of range.
- Killing by memory: `kill_units.py TRIBE TYPE [--housed]` sets life `+0x6E` to 0; the exe's per-turn life step
  then runs the normal death (state 3) on the next turn.
- Careful with Lightning near red's shaman: she dies, and with level 1's reincarnation off every red person dies
  the same turn and the level is won.
- `SAVE/` unchanged by both runs (backed up and restored anyway).

## Level 1 to Lightning, by xdotool: save "3" (2026-12-04)
Steps to bring level 1 to "warrior hut unlocked, 4 Lightning charges" and save it in the slot named "3"
(`SAVE/SAVGAM04.*`, its level file becomes `.L00`). About 7 000 turns (10 min). Cells are (x, z), 512 world units.

**Rig**: `docker compose up -d` (if it exits at once: `--force-recreate`, stale X lock). `launch_game.sh`; on a
fresh container Wine's first boot pops a "rundll32.exe could not be started" dialog in the root window: click its
"No" (root (1164, 790)) and the game starts. Game window at root (728, 455): helpers in the session scratchpad
(not kept) were `shot.sh` (root grab, crop `640x480+728+455`), `click.sh X Y` (window-local: `mousemove`,
`cursor_resync.py X Y`, 1 px nudge and back, 0.5 s wait, mousedown/up) and `hover.sh` (same, no click), plus the
new `scripts/pick.py` (cell and thing under the cursor). zsh: pass `"X Y"` pairs with `${=p}`.

1. Splash: Return. The Return also started a new game: Escape skipped the FMV and the star map showed "01". Return.
2. Escape ends the "Tour d'horizon" flyover; a second Escape opens the pause menu, click "Continuer" (320, 175).
   A tutorial dialog ("J'ai créé mon haut lieu...") pauses the turn counter: OK at (232, 147). The flyover caption
   stays until about turn 400.
3. **Near totem** = the head (5/9) at cell (1.5, 111.5) on blue's island (the other one, (9.5, 123.5), is on the
   vault island). `cam_focus.py 4 109`: braves stand in front of the stones around (130-280, 290-350), the head is at
   about (515, 222). Per brave: click it, then click the head's cell. Five braves went (one click missed); praying
   is person state 10 sub 2/3. The first Land Bridge charge arrived about 40 s later, the second soon after (the
   big spinning bridge icon over the view); spell 12's byte at `0x96070A + 0x14 + 12` went 0x54 → 0xa4 → 0xf4.
4. **Shaman to the shore**: `cam_focus.py 6 118` shows the strait (blue island top left, vault island right).
   Shaman portrait (34, 130) selects her, then click cell (3, 115) at about (290, 212). She stands at (3.6, 115.2),
   state 19.
5. **Land Bridge**: spell icon (16, 362), then the vault island's coast, cell (3, 119) at about (470, 230). The
   bridge rose between (2-5, 115-119) at once.
6. **Fight the brave**: red's lone brave #1810 stands behind the vault at (127.5, 125.5). `cam_focus.py 2 124`,
   portrait, click (380, 220) (cell (0, 123)): the shaman walked over the bridge and killed it on her own on the way.
7. **Pyramid**: portrait, click the vault's door cell (1, 125) at (455, 240). She prays in state 10/2 for about
   20 s, then the vault sinks and the warrior hut is unlocked.
8. **Second totem** (Lightning): `cam_focus.py 4 109`, click a praying brave (e.g. at (455, 212)), `cam_focus.py
   2 124`, click the head's cell (9, 123) at (185, 410). Then portrait, click (185, 410) again. Gotcha: the portrait
   TOGGLES the selection - clicking it while she is already selected deselects her and the next ground click does
   nothing. Shaman and brave pray at (9.9, 122.7); Lightning (spell 3) byte 0x22, 0x33, 0x44 every ~190 turns, then
   both go idle (19/8, 19/9): 4 charges.
9. **Save**: Escape, "Sauvegarder partie" (320, 235), the row "3" (95, 234), "OK" (320, 353). The cursor then
   rests on "Quitter la partie": click "Continuer" (320, 175), do not press Return.

State in the save (turn ~7 100): blue shaman at (9.9, 122.7) beside the second head, one brave with her, the land
bridge blue → vault island, vault gone, red untouched on its island (x 125-12, z 5-16, people around (2-5, 10-14)) with 2 warriors.

## Level 1 from save "3": warrior hut build, training, Lightning on red (2026-12-04)
Continues the save above. Logger: new `scripts/watch_live.py` (read only; per turn, around a centre: every person's
state/sub-state/life/wood/flags/draw object, every turn while airborne with position and `+0x49/+0x4B/+0x4D`; every
building, wood stock, effect and non-tree scenery born/changed/gone; ground height changes). Its `AIR` tag compares
with the cell's corner height, so people on a raised Land Bridge show as `AIR` too: ignore those. The draw object
`+0x33` is a u16 = VSTART x 8 (first logs printed only its low byte: 152 = VSTART 19, 8 = VSTART 97).

### Warrior hut built by 6 braves (`mesurements/build_level1_part0.log` + `build_level1.log`)
Plan placed at turn 9198 on cell (124.5, 103.5) (yellow footprint only there: the reincarnation-site area and the
coast were red). Nobody was ordered: **6 idle braves standing near the site took the plan by themselves**; the 6
housed braves stayed inside. Per brave, person state 10 (order) sub-states:
- 19 idle → 19/1, 19/2, 19/4 at 9254-9258 (56-60 turns after the plan), then **10/1 walk** (9254-9262), arriving at
  9324-9330 (about 65 turns).
- **10/8 levelling**: anim cycles 48 → 96 (VSTART 12, the jump) → 48 → 40, one jump every ~25 turns per brave; each
  footprint cell was set straight to 64 by one jump (seen: (125,105) 57 → 64, (125,103) 82 → 64, (125,104) 47 → 64,
  (125,102) 62 → 64; three more in the gap of the logs). Levelling ran 9326-9476.
- One brave (#1532) skipped levelling and went to **10/7 wood**: at a tree (125.5, 100.5), axe (VSTART 11) about
  19 turns, wood 0 → 100 (VSTART 10/9 holding/walking with wood).
- **10/2, 10/3** after levelling (9454-9484: building work at the plan), **10/9** at 9573 for all six together
  (and again at 9813), 10/2 again from 9605 when the building record appeared.
- Building: plan `9/1` (#628) state 1 stock 100 from placement; at 9605 it turned to state 2 and a class-2 building
  #618 (type 7) appeared, state 1, stage 0, draw class 10 (construction look). Stock +100 per delivered load: 200
  (9653), 300 (9667), 400 (9688), 500 (9707), 600 (9763), 700 (9765), 800 (9798). Stage 1 at 9653, 2 at 9688, 3 at
  9763, built (state 2, stage 4, draw class 5) at 9798: **600 turns (50 s) from placement**, 193 from the building
  record. Deliveries: brave at a wood pile (5/0x0B, four already lay at (124.5-125.5, 101.5-102)) or a tree, 10/7
  with wood 100, walks to the plan, 10/2 with VSTART 10 for ~7 turns then wood 0 and VSTART 11 (hammering, axe).
- All six left the order at 9877 (state 17, then 19 idle), 79 turns after the building was done.

### Training (`mesurements/train_level1.log`)
8 braves clicked into the new hut one by one (click brave, click the hut's cell; the house and its occupant icons
above it do NOT send housed people: housed braves stayed in). Warriors came out at 11077, then 12829, 12929, 13029,
13129, 13229, 13329, 13425: **100 turns apart** after the second (as in the earlier run), but 1752 turns between the
first and the second (not explained; hut mana is the likely cause). The brave's record goes and a warrior record
appears on the same turn, often under another thing id.
**Guard the shaman**: clicking the shaman with a warrior selected only selects her. What works: click the warrior,
then **G** (`ui_cmd 0xc1`); every one went to state 10/1 at once and walked to her. The panel's "idle warriors" cell
did not select them (the panel flips back to Spells whenever a head prayer grants a charge).

### Red, before the attack
11 braves (6 idle all in cell (2, 10) at (2.3-2.7, 10.2-10.8), 4 housed in the large hut, 1 more later), warrior
#1813 walking around (5.6, 9.9) ↔ (3.4, 8.8), a second warrior housed, shaman idle at (4.5, 14.5).
Second Land Bridge: the vault island ends at cells (2-3, 1-2) (heights 15-70); red's island starts at z 7, so the
gap is 4 cells. Shaman to (3, 1), bridge cast on (2, 7): heights rose +1 a turn. The bridge alone made red do nothing
but the free warrior's patrol (as in the earlier run).

### Lightning, run 1: on the 6-brave group (`mesurements/lightning_level1.log`, turns 20002-20492)
Cast by clicking ON brave #1530; shaman at (3.6, 1.1), target (1280, 5516), 9.6 cells.
| turn | what |
|---|---|
| 20002 | spell shot 8/1 born at the shaman (h 90) |
| 20003-20006 | 72 effects 7/0x04 born along the straight line shaman → target (20 a turn), height rising 2 per element |
| 20006 | lightning bolt 7/0x11 at the target, h = ground + 1024; the shot is gone |
| 20007 | strike 7/0x1E and a flash 7/0x20 (state 36) at the bolt; **the 6 braves: state 44/1, life 0, flag 0x100000** |
| 20008 | simple blast 7/0x01 on the ground; ground fire 5/0x0A at the cell centre; 8 strands 7/0x2A (state 39) from h 473 to 1369, 128 apart, renewed each turn for 3 turns |
| 20008 | victims 44/2: draw VSTART 97 (carbonized) for this one turn |
| 20009 | 44/3: thrown, BLOWN set (flags 0x401a1000), life -100, VSTART 5 for one turn, then VSTART 19 (tumbling) |
| 20009-20024 | each airborne victim leaves one smoke 7/0x03 and one flame 7/0x0A a turn at its position (+16) |
| 20024 | 44/17 → state 3 (death), life 0 |
| 20025 | all 6 removed; 6 corpse controllers 10/0x0C (state 12) born where they were |

- **Flight**: horizontal speed up to 190 a turn per axis (the axis furthest from the strike gets 190, the other
  scaled), -2 a turn; vertical start +88..+132, -32 a turn; positions moved by about twice the logged velocity a
  turn. Peak heights 1100-1980 (ground ~345). Run 1 threw all six toward -z (the caster's side) and 0-4 cells sideways
  by their x offset: 5 landed in the sea between the islands (h 0) 12-16 turns after the strike, one (#1530, right
  under the bolt) was still at h 982 when it turned to state 3.
- **Life**: 0 at the strike, then -100/-150/-200/-250 while flying; a -700 drop on touching down for some (2 of 5),
  none for others. Irrelevant anyway: the state-44 count kills at sub-state 18 whatever happens.
- **Touch down** (in water here): velocity damped to about 30 % then 0, BLOWN cleared, VSTART 5; **no drowning
  state** (person state 2 never entered): state 44 just runs out. No splash effect was logged.
- **Corpses**: died in the water → controller born at 12/3, h 40; 12/4 at +31 turns (h 1280: spirit up), 12/5 and
  gone at +332. Died in the air / on the bridge → 12/0, 12/1 at +3, 12/2 at +131 (h of the ground), 12/3, 12/4 at
  +166, gone at +467.
- No ground height changed. Smoke from the ground fire every ~10 turns.
- **Red's reaction**: 18 turns after the strike its housed people came out (state 14, then 10/1) and, together with
  the warrior, gathered round red's shaman at (4.5, 14.5) - right in front of the warrior hut's door - and stayed
  there. No counter-attack on blue. New braves kept being born into the large hut.

### Lightning, run 2: the warrior hut (`mesurements/lightning_level1_run2.log`)
Cast with the cursor over the warrior hut #627 (6.4, 12.5); the shaman first walked 3 cells onto the bridge to get
in range (12 cells was too far, ~9 fine). The bolt fell at (2977, 5416), inside the hut's footprint, not on the
door. Nobody died (the red group was a cell away). Hut: state 4 (burning) at once and 6 ground fires 5/0x0A around
it (each within 1-1.5 cells of the hut centre); stage 4 → 3 at +47 turns and a wood stock 9/1 with 700 appeared;
state 1 (needs wood, draw class 10, the construction look) at +126. On screen: flames on the walls, then the roof
burnt away to the frame. One red brave was sent out of the large hut and back several times (states 10/1, 10/4,
10/5, 21) during the fire.

### Lightning, run 3: from save "3", aiming south of the group (`mesurements/lightning_level1_run3.log`)
Camera turned (yaw 1954) so the cursor could reach ground in cell (2, 10) south of the braves' feet (from the other
side their sprites cover it and the cursor picks a brave). Shaman at (3.2, 1.2). **The bolt 7/0x11 fell at
(1459, 3607) h 1110, 3.5 cells SHORT of the target**, and the strands slanted from there down to (1387, 4970) near
the target - yet the same 6 braves in cell (2, 10) died. So the kill and the throw follow the target point, not the
visible bolt (in run 1 the two coincided). Throws again toward -z/-x, again into the sea: 2 touched down at turn 14
(life -900), one at 16, #1530 again in the air at death. Same 44/1 ... 44/17 → 3 timing, same VSTART 6 → 97 → 37
(one turn) → 19 sequence, same corpse controllers. Lightning charges: 4 → 3 a cast.

Still not seen: a lightning victim landing on dry ground (needs a group standing with land on the caster's side),
and a kill in a cell holding red's shaman (wins the level: everyone of red dies).

### Lightning, runs 4-6: strike points around the group (save "3" reloaded each time)
Each run: `prep.sh` (scratchpad, not kept) reloads "3", starts `watch_live.py` (now also printing an effect's
stored target `+0x57/+0x59` as `t57`), walks the shaman to (3.3, 1.2) and bridges to red; then one Lightning.
Aiming: the cursor picks a person when over its sprite, so the ground point is chosen from the side where the
sprites do not cover it (yaw 930 sees the group's north side below their feet, yaw 1954 its south side).
Logs `mesurements/lightning_level1_r4.log`, `_r5.log`, `_r6.log`.

| run | target (t57) | where | killed | bolt drawn at |
|---|---|---|---|---|
| 4 | (1035, 5356) | cell (2, 10), its west edge | the 6 | (1227, 3832), over red's cliff |
| 5 | (1184, 5714) | cell (2, 11), just north | none | (1329, 4184) |
| 6 | (1427, 4940) | cell (2, 9), just south | none | (1507, 3406) |

- **Push direction: straight away from the target point on both axes.** Run 5 (target north): everyone went
  −z and x-outward. Run 4 (target west): everyone +x, inland.
- **The "always −z" of runs 3/4/6 is a bounce off red's large hut** (#639, centre (2.5, 12.5)): every person
  thrown north stopped at z 5624-5630 (just under the cell line z = 11, 5632) on the next turn and came back with
  its z velocity reversed (e.g. run 6 #1616: z 5236 → 5562 with +162, then 5624 and −190). One thrown higher (run
  6 #1668, over 1000) passed over it. Run 1 (no bounce) was straight outward too.
- **Struck body on dry ground** (run 4 #1668): it hit the ground at (4112, 5173), slid 3 turns with the horizontal
  speed damped (158 → 130 → 115 → 85 → 57), then lay still until its death turn; nothing else happens. The others
  of run 4 flew 5-6 cells inland and died in the air (state 44 ends at 17 turns), falling on as corpses.
- **Living people thrown by the strike's blast** (runs 5, 6): state 19 at once, 17 the next turn (as Blast's
  victims), VSTART 37 then 19 while flying, life −100 on each of the 3 blast turns. Landing:
  - in the sea (5 of 12): person state 2 (drowning, VSTART 52) and dead 16 turns later at −256, the usual drowning;
  - on land with a hard fall: dead on touching down (4 of 12, e.g. run 6 #1616 hitting a slope at −280 vertical);
  - softer landing (3 of 12): state 19 sub 0 → 2 → 4 → 5, standing again; life then heals.
- The drawn bolt fell short in every ground-aimed cast from the tip (runs 3-6, 3-4 cells short, over the cliff
  edge at z 7-8); only run 1, aimed at a brave, had the bolt on the target. Likely the shot stops where its
  straight path meets the cliff (not traced). The kill, fire and blast never moved with it.
- `SAVE/`: slot "3" (SAVGAM04) untouched by the reloads, but `SAVGAM00.HDR` (campaign header) was rewritten
  (last at a reload); the pre-session copy is in the session scratchpad.

## Preacher converting 3 warriors, tutorial (2026-12-05)

Question: how long does the tutorial's preacher take to convert its 3 warriors, and is the tutorial speeding it up
(open-populous felt too slow).

**Rig**: Docker, `game/D3DPOPTB.EXE` (sha256 `3a5065c7...`). Main menu "Didacticiel" (mouse click, 320,183). To skip
straight to the preacher step, poked the red script variable that steps the tutorial (PopScript `$N` of tribe `t` lives at
`0x9607B2 + 4*(N + 3138*t)`, confirmed by red's initial values; which variable and value were read from the script
on stdout, not written down). That runs the step's own code (its information message), but its `TRIGGER_THING` did
not wake the step's units: the preacher and warriors stay dormant (state 0, height 0) as targets of trigger 6/6
`#1836`.
`TRIGGER_THING` only ORs bit 0x2 into the trigger's `+0x6D` (`0x4FBF40`), so I did the same on `#1836` by hand: the
live preacher `#1524` and warriors `#1801/#1829/#1837` appeared at once (the warriors a few cells from the preacher). Preacher selected by click, then a click on a warrior.

**Log** (`mesurements/preach_tutorial.log`, per turn: every class-1 thing's type/tribe/state.sub/+0x70/+0x89/speed):
- t1863 the preacher stops next to them; t1864 all three enter state 23 with +0x89 = the preacher, timers
  208 / 187 / 192.
- Sub-states 1 -> 5 over the next ~15 turns, then 5 until the end.
- Converted (GONE old id, NEW id same type, tribe 0, same spot, same turn) at t2053 / t2058 / t2074: 189 / 194 / 210
  turns after the strike = timer + 2. Last one 17.6 s after the preacher arrived.

**Why so fast**: live `0x5AA500` = 200 and `0x5AA504` = 3 - the shipped `levels/constant.dat` sets
`PREACHEE_CONV_FREQ 200`, `PREACHEE_CONV_CHANCE 3` (the exe's built-in 500 / 5 never apply). And `0x89C668` = 0x4
(tutorial flag): the first timer is not halved (200 ± 12 instead of 100 ± 6) but the roll always succeeds
(`0x4D84F0`). Normal play: about 3 rolls, ~500 turns (42 s) per conversion. open-populous `sermon.rs` uses 500 / 250 /
5 (~2 250 turns). Written up in open-populous rev/preach.md "Preacher conversion", combat.md, TODO.md.

### How this was traced (method, reusable)

1. **Find the step in the script, not by playing.** Dumped the tutorial script (see "Which level is the tutorial")
   to stdout with open-populous `ai_script_info --source`, and the texts by splitting `language/lang00.dat`
   (UTF-16LE, NUL-separated). `CREATE_MSG_INFORMATION n` shows text `n + 515`, which locates the step's branch and
   the variable value that enters it (read, then discarded).
2. **Answer "does the tutorial change it" statically first.** The conversion roll (`0x4D83B0`) and the timer setter
   (`0x4D8300`) both test `0x89C668 & 0x4`; functions.tsv's `setup_tutorial` row already said that bit is the tutorial
   flag. `grep 0x5aa500 dis.txt` (the setup.sh disassembly) gives every reader of `PREACHEE_CONV_FREQ`: just those
   two functions.
3. **Jump to the step by poking a script variable.** The script-variable write primitive `0x48C650` gives the
   address `0x9607B2 + 4*(var + 3138*tribe)`; dumping red's block right after the tutorial started matched the script's
   initial values, which proved the mapping. Writing the step's value runs the step's own code on the next
   16-turn tick.
4. **When the step's units don't appear, look at the triggers.** `list_things.py` near the expected spot showed the
   preacher and warriors dormant (state 0, height 0) and trigger things (class 6 type 6) next to them; reading each
   trigger's 10 target ids at `+0x72` showed which one held them (`#1836`). The script's `TRIGGER_THING` handler
   (`0x48D983`, calling `0x4FBF40`) only ORs `0x2` into the trigger's `+0x6D`, so writing that bit by hand fired it.
   (The marker table at `0x89B7A5` is u16 cells, 2x / 2z packed; the operand goes through the field resolver
   `0x48F350` first, which is why marker "156" did not land on `#1836` - not chased.)
5. **Log every turn from memory, then act.** Started `scripts/watch_preach.py` before giving the order: it waits for
   the turn counter `0x89D188` to change and dumps the person fields that matter (state 23, `+0x70` timer, `+0x89`
   striker, `+0x5F` speed) plus GONE/NEW ids, since a conversion is a new person, not a tribe flip.
6. **Give the order like a player.** Camera with `cam_focus.py`, screenshot (`import -display :99 ... -crop
   640x480+728+455`), then for each click: `xdotool mousemove`, `cursor_resync.py X Y`, 1 px nudge, `pick.py` to
   check the thing under the cursor (preacher `#1524`, then a warrior), wait ~0.5 s, mousedown/up.
7. **Read the constants live, then find where they come from.** `0x5AA500`/`0x5AA504` read 200 / 3, not the exe's
   500 / 5; `consts.py` (setup.sh) decodes `levels/constant.dat`, whose `P3CONST_PREACHEE_CONV_FREQ = 200` and
   `_CHANCE = 3` lines explain it. Lesson: the exe's static constant table (`consts.txt`) only holds pre-load
   defaults - check `constant.txt` (or a live read) before quoting a tuning number.
8. Back up `SAVE/` before launching, `docker compose down` after (the tutorial left it unchanged).

## Tutorial Blast range, live (2026-12-05)

Question: in the tutorial's Blast step the shaman is moved up a ridge and must blast the second-last red brave;
open-populous computes range 7.46 cells against 7.78 to the brave and falls short. Is the original different?

**Scene** (the tutorial's Blast step): four red braves (#1776, #1775, #1774, #1773) on small islands. When the first
two are gone the script moves the shaman with `MOVE_SHAMAN_TO_MARKER` (`0x4F2890`: plain move to the marker cell
centre) onto the ridge below blue's Guard Tower #623 (h 872); another marker is used one brave earlier.

**Live reads** (`scripts/blast_range.py`, tutorial at turn 19-831):
- `SP_W_RANGE_BLAST` 3072 (`levels/constant.dat`; the exe's own default 2048 never applies).
- `ALT_BAND_0..7_SPELL_INCR` stored as 204/230/256/281/307/332/358/384 = percent × 256 / 100, truncated.
- Ground corners round marker 123 (cell table `0x8A03E4 + z*0x800 + x*0x10`, height `+0x4`): (27,9) 568, (28,9) 563,
  (27,10) 568, (28,10) 616; the cell's diagonal flag (`+0x0` bit 0x1) is set, so `calc_point_height` at the centre
  gives 565.

**Result**: at h 565 the range is 317/256 × 3072 = 3804 = 7.43 cells; #1774 is 3999 = 7.81 cells away. The
original is short by 0.38 cells too: open-populous's range numbers are right.

**How the original still hits it** (static, same session):
- The target point is `0x87CAE2`, set by the cursor pick `0x46E250`: the hovered unit's exact position, else the
  exact ground point under the cursor (`0x473C90`, ray against the cell triangle, not snapped).
- Clicking the brave is out of range (-2 from `0x4C24F0`, animated out-of-range cursor). The shaman then walks to
  cast (already seen live with Lightning: refused at 12 cells, she walked 3 closer). Walking down the ridge loses
  range more slowly than it loses distance: in range about one cell closer ((26.5,9.5) +0.08 cell, (26,10) +0.56,
  bilinear estimate from the live corners).
- Or click the ground in front of the brave, within range: the blast hurts within 2 cells on its first turn and
  pushes within 2.5, so a centre 0.4-0.5 cell short still throws the brave into the sea.
- Design check: from inside the Guard Tower (h 872, band 6: 379/256, +1/3) the range is 6064 against 6014 to the
  last brave #1773, in by 0.1 cell - the "last brave is slightly out of range, use the Guard Tower" message.

### Second run: the cast itself, live (same day)

**Playing it**: kill the braves in order (marker 10, 11, 12) and the script moves the shaman up for you, so the
part can be completed from the ground:
- marker 10 gone, 11 and 12 left -> `MOVE_SHAMAN_TO_MARKER 122` ((24.46,6.10), h 358, range 3300);
- marker 11 gone too -> `MOVE_SHAMAN_TO_MARKER 123`: she stands at (27.37,9.36), h 566, range 3804 = 7.43 cells,
  the marker-12 brave at 4012 = 7.84 cells, out by 0.41;
- click the brave with Blast held: she walks to cast and blasts it into the sea;
- the last brave (marker 13) is then the Guard Tower lesson (message "slightly out of range").

**Walk-to-cast, per turn** (`mesurements/blast_tutorial_range.log`, `scripts/watch_cast_range.py 2 <ids>`):

| turn | shaman | pos (cells) | h | range | dist to brave | margin |
|---|---|---|---|---|---|---|
| 5628 | idle 19/8 | 27.37, 9.36 | 566 | 3804 | 4012 (7.84) | -0.41 |
| 5638 | 38/0 (click ~10 turns before) | 27.46, 9.45 | 565 | 3804 | 4003 | -0.39 |
| 5641 | 38/0 | 27.28, 9.79 | 569 | 3816 | 3813 | +0.01 |
| 5644 | 38/2 | 27.03, 10.08 | 566 | 3804 | 3616 | +0.37 |
| 5645 | 22 (stop), then cast | 27.00, 10.23 | 558 | 3780 | 3548 (6.93) | +0.45 |

- She does not stop on the range boundary: in range at t5641 but walks 3 more turns, ending 0.45 cell inside,
  0.9 cell from her start. Height barely changes on this slope (565 -> 558), so the range stays ~7.4 cells.
- Brave hit at t5657 (shot flight), blown 1.5 cells into the sea, dead (state 3) at t5661. Charges 3 -> 2.
- **Corrected 2026-12-08** (re-reading the log for the open-populous comparison): the brave dies from the hit, not
  by drowning: life 891 at t5656, -1 at t5657, because the tutorial flag makes Blast's blast lethal (damage = life
  + 1, radius 512, vertical 30). It flew (11520,7936) -> (11692,6634), about -382 z per turn for 3 turns, heights
  174/230/172/0: 2.56 cells, almost straight toward -z (push angle 0x400 when the centre is on the person). State 17
  t5658-5660, state 3 at t5661. The click turn was not logged: "~10 turns before" t5638 is an estimate.
- Person state 38 is this walk-to-cast (person_states.tsv row corrected).

**Hovered unit = target**: with the cursor on the brave, `0x87CAE2` read (11520,7936), the brave's exact position,
while `0x87CABE` (the cell `pick.py` prints) read (27,22): the GROUND behind the sprite. `0x46E250` first stores the
ground cell under the cursor in `0x87CABE`, then, for a hovered thing, overwrites the target point `0x87CAE2` and the
working cell `0x87CAB8/B9` with the thing's own position and cell. So clicking a unit aims at its feet, never at the
ground seen behind it; clicking empty ground aims at the exact sub-cell point.

**Fast-forward recipe (the cheats that got there, ~15 min instead of playing the tutorial)**:
1. Messages Off: `0x89C66C` |= 1 stops the tutorial dialogs pausing the sim (also blocks `MOVE_SHAMAN_TO_MARKER`,
   clear it before the step that needs it).
2. **Triggers clone their targets**: a firing trigger (`0x4FB270`) creates a NEW thing per target id (`0x4ED8A0`
   create, `0x4EDE10` copy, `0x4ED700` init) - the state-0 originals stay as templates. So after firing, look for
   the new live copy (new id, same cell), e.g. #1786's copy was #1448, the braves #1547/#1648/#1647/#1798.
   `+0x68` trigger type (0 = proximity within `+0x69` cells, 3 = prayer totem), `+0x6D` bit 0x1 = enabled, bit 0x2
   = fire now (keep bit 0x1: write 3).
3. Shaman to the islands: there is no land path from her start; the tutorial uses totems. Pray at obelisk #1656
   (115.5,20.5) (select her, click it), which clones totem #1804 as #1587 at (118.5,15.5); firing #1587 fires the
   teleport effect (7/88, effect state 73) -> she lands at (36.6,115.6).
4. Fire #1832 (16.5,124.5) -> copy #1448 of #1786; fire #1448 -> the 3 island braves; fire #1838 -> marker 13 brave.
5. Red's script variables set to the step's values (`0x9607B2 + 4*(N+3138)`; read from the script on stdout).
6. Blast charges: the LOW nibble of `0x96071E + spell + 0x38*tribe` (spell 2 -> `0x960720` = 3);
   `GIVE_ONE_SHOT` is `0x4C2CD0`, +1 there. The high nibble does nothing for this.
7. Spells tab locked in the tutorial: `TURN_PANEL_ON 1` only sets widget `0x26` `+0x8` = 1 and `0x27`/`0x28` = 0
   in the list at `0x68452C` (record `0x71` bytes, start index `0x6842D8`, next `+0x6D`); poke that, then click
   the tab to redraw.
8. Kill a brave by life `+0x6E` = 0 (only takes effect while the sim runs - check no dialog is up).
9. Clicks: `hov.sh`-style move -> `cursor_resync.py X Y` -> 1 px nudge -> wait 0.6 s -> mousedown/up; confirm with
   `pick.py` before clicking. Return with no dialog open toggles the planet view.

## Mana income cadence and human bank, live (2026-12-08)
Level 1, container rig (`scripts/docker/start_level1.sh`; a first container start runs `wineboot` for minutes, so
the scripted keys can land on the main menu - re-send Return/Escape/Return; the opening message dialog pauses the
game until Return). Player tribe 0x89D1C8, sampled with `livemem.py` through `scripts/docker/capture.sh`:
- `+0x94D` (bank) stayed 0 the whole time: a human tribe never banks.
- `+0x969 + 4*spell` (poured) counts up: Blast's (+0x971) went 1340 -> 7066 over turns 76-316, and `+0x959` equals
  it (the only spell charging).
- It grows by exactly `+0x95D` (last_income, 105 at the end) every 4 turns (turns 301, 306, 308, 313, 316). The
  income gate (0x4ECADD) tests the turn against dword 0x5AA44C, live value 3; that slot is not among the exe's
  named constants, so `constant.dat`'s `MANA_UPDATE_FREQ` 15 never reaches it: income every 4 turns, not 16.

## Sea quarters are walkable, live (2026-12-08)
Level 1, read once from `/proc/<pid>/mem` (map cells 0x8A03E4, 16 bytes, coast shape = `+0xC` low nibble; walkable
bitmap 0x96AABA, pointer 0x96AA74 points at it): no cell has `+0` flag bit 0x4 (sea included), and 65 528 of the
65 536 quarter bits are set, all 62 864 open-sea quarters (shape 1) among them. So 0x5178D0's "flag 0x4" verdict
never covers the sea, and a person blown into the sea settles there (friction 72) and drowns, rather than drifting
on until it reaches land.

## Shaman reincarnation, live (2026-12-08)
Level 1, container rig. The player's shaman pointer is tribe +0x89D (0x89DA65 for tribe 0), the reliable signal:
it goes 0 at death and points at the new shaman when she is reborn. Poked her life (+0x6E) to 0 at turn 18365;
person state 3 at turn 18366. The "shaman was killed" dialog pauses the turn counter; Return did not close it, a
mouse click on OK did (`xdotool mousemove 234 188`, `scripts/cursor_resync.py 233 180`, 1 px nudge,
mousedown/mouseup). Reborn at turn 18834: **468 turns** after state 3, matching the traced spirit chain
4 + 128 + 3 + 32 + 300 = 467 turns (controller_states.csv state 12), plus the death turn itself.

Group-number key (ui_cmd 0xB7/0xB8, scan code 0x33 = `,`): `xdotool keydown comma` held 2-3 s, five tries, while
reading 0x89D168..D16D: always 0. Inconclusive (this rig drops most keys, see the input notes); the keymap records
94/95 (0x5D6250/0x5D625C: `33 b7 .. 09` press, `33 b8 .. 0c 40` release) support the static reading.

## Discovered Bloodlust in single player, live (2026-12-08)
Level 16 via `set_star_map_level.py 16` (saves backed up first). Level start: learned mask 0x96070A = 0xFFC9F7FC,
bits 18/20/21 cleared despite the header. The two Bloodlust discoveries (6/2, +0x74 = 20, +0x80 = 3 "once") sit
behind triggers 1833 (cell 231,5) and 1836 (93,69); setting trigger 1833's `+0x6D |= 2` fired it. After the opening
dialog (closed by a mouse click on OK, window (233,180)), charge byte 0x960732 = 0x11 by turn 42, learned bit still
clear. The bottom-left spell tile changed from "?" to the Bloodlust face with a red one-shot gem; clicking it
(window (17,452)) showed the yellow range markers, clicking near the followers (420,225) cast it: byte 0, tile "?"
again, 3 of 7 tribe-0 persons with +0x14 bit 0x80000. So the hidden-spell gate 0x4C2CA0 does not block a
discovered hidden spell.

## Wildman respawn below the cap, live (2026-12-08)
Level 16, normal state: wildmen now 0x89BC76 = 34, tribe persons (+0x91D) 7/59/41/27 = 134, wildmen at load
0x96AA7E = 104, +0x921 = 6 for each of the 4 active tribes: 34 + 134 = 168 is far above the cap 104 + 24 = 128, so
the spirit's sub-state 5 (0x4DA9E0) never spawns a wildman in shipped play. With 0x96AA7E poked to 500 and one brave
killed, the wildman count rose about 15 times over 860 turns (first +1 at 50 turns, from earlier deaths whose spirits
reached sub-state 5) while the computer tribes' fights kept killing people; at the normal cap it only fell. Which
increment came from the poked brave's own 467-turn spirit was not isolated (too many overlapping deaths).

## Level 15 imprisoned shaman and sky settings, live (2026-12-08)
Level 15 via `set_star_map_level.py 15`, read at turn 4: the player's shaman (tribe 0, pointer 0x89DA65 =
0x92BA4F) is person state 42 (imprisoned), `+0x89` = 586 (the prison's id), as traced (0x419880 -> state 42 when
she stands on a prison at load). Same session, D3D build defaults: sky mode 0x5D54D0 = 2 (backdrop + both lens
layers), `level_flags_2` 0x895DA4 = 0xB0809712 so "Sky On" (bit 0x8000) is set (the moving skylens sky is drawn),
render-block +0x54 (0x88F058) = 1 so the fog "in view" count walks the camera's view quadrilateral, not a disc;
render-block +0x4 (0x88F008) = 50.

## Blast flight shape, re-read from blast_log4.csv (2026-12-08)
Asked because open-populous throws people nearly straight up. Re-reading the controlled flat-ground trial: during
the blast's 3 turns the person's position and velocity do not change; the turn after, it rises by twice its launch
velocity, then flies normally. Launch vertical fits `2 * 98 * f - 32` (f = (1280 - d) / 1280): d 0 -> rise 328,
launch 164, vel 132 next turn (units 1827, 1831, both exactly on the blast centre); d 151 -> 280/140/108 (unit
1829); d 512 -> 168/84/52. Sideways: the old walking velocity (e.g. -54,-54) plus the push, capped 192 per axis
(-52,-190 after drag). Flight on the centre: about 40 degrees, peak 536 above ground at turn 5, down after about 11
turns, about 2200 units away. Tutorial brave (vert_k 30): rose 56 = 2 * 28 on its commit turn, a 3-turn hop.
Written up in rev/spells.md "Blast push and flight", "Measured flight".

## Blast at several offsets, live (level 16, 2026-12-08)
Asked to blast around a unit at a few distances. Level 16 via `set_star_map_level.py 16`, Blast charges poked
(`0x960720` low nibble), wildmen 1672-1674 given life 1000, `scripts/watch_blast_flight.py` logging
(`mesurements/blast_level16_offsets.csv`). Three casts (blast turns 828-830, 2280-2282, 3195-3197), R 1280, push 140,
vert 98 every time:
- On brave 1770 (d 0): the same as the October trial: +328 on the launch turn, vel (-38, 132, -190): the old x
  velocity kept, z pushed toward -z (angle 0x400 on the exact centre), a curve to 728 up.
- On ground cell (19,9), braves at d 642 / 836 / 1012: each got exactly one push 140*f sideways (vel deltas
  (1,-71), (-28,-40), (-28,-3) against predicted (0,-70), (-28,-39), (-29,-5)) and 98*f up, then two gravity steps
  on the launch turn (vel.y -48 / -30 / -44 = old + 98f - 64): never airborne, a 90-250 unit slide, standing again
  next turn. Shaman at 1.41-2.14 cells and braves beyond the radius untouched.
- Walking wildman 1674 at d 787: one push, no lift (its walk overrides part of the slide).
Corrects the "2 * 98 * f - 32" fit in "Blast flight shape" above: it is n * 98 * f - 64 after the launch turn, n = 2
within about a cell (d 0, 151, 512), 1 beyond; the launch turn runs two physics steps (rise 196 + 132 = 328 at d 0).
What decides n is not traced. The blast centre is the clicked point (one cast landed at (9958,5032), not a cell
centre). Written up in rev/spells.md "Blast push and flight", "Measured flight".

## Blast push rule, traced with a patched logging stub (2026-12-08)
Asked by the open-populous session: what makes one push vs two. gdb breakpoints crash on resume in this rig, so
instead a one-off loader wrote a 89-byte logging stub (own code; neither is kept in the repo, since the stub
re-runs the two instructions it overwrites) into the zero padding after `.text` (0x585B00) and redirects the vertical-push `add` at 0x50BA05 to it; the
stub logs (turn, person id, blast id, tick counter +0x68, vertical add, clamped d, vel.y) into the zero padding after
`.data` (0xD0B9C0). Restored afterwards (original bytes checked). Level 16, two casts on a brave
(`mesurements/blast_push_records.txt`): the brave on the centre pushed TWICE in the last tick (+98 +98); an enemy
(1060) pushed on all three ticks, twice on the tick it stood on the centre; others once on the last tick. Cause:
the ring iterator 0x49A3F0 (mode 2) re-emits each ring's first cell when it moves to the next ring, so (0,0), (0,1),
(0,2)... are processed twice; friendly people (own, allied, wildmen) are pushed only on the last tick and only for
the first 5 friendly pushes (BLAST_FRIEND_AFFECT, duplicates counted) - which also explains the October units at
1024/1145 that were never pushed. 5 ms sampling (`mesurements/blast_push_hf.log`): the push turn moves the person
twice (no intermediate state), later turns once. Spec: rev/spells.md "Blast push and flight", "Who is
pushed, how often, and the launch".

## Blast: which turns move a pushed person twice, live (2026-12-08)
Asked after the open-populous tutorial rerun. Level 16, Blast on brave 1770, life poked to 0 the moment it was launched
(`mesurements/blast_dead_flyer.log`): after the launch turn (+328 up, -382 z) it moved once per turn (-188, -186...)
although dead, so death does not double. With the patched-run push records (enemy 1060 pushed on all three ticks, at
0, 382, 764 from the centre) and the tutorial brave (an enemy, -382 z on each of 3 turns): a person moves two steps
on every turn it is pushed, one otherwise. The ring iterator's repeat happens only when it moves to the next ring:
the last ring of a tick is not walked twice. Spec: rev/reference.md "Who is pushed, how often, and the launch".

## MWSEARCH.DAT format, checked (2026-12-08)
32 header records (u16 byte offset from byte 128, u16 count), then signed byte pairs (dx, dz); 3205 cells. Verified
against the whole file: ring r = all (dx, dz) with floor(sqrt(dx^2 + dz^2)) == r, ordered by atan2(dx, dz) in
0..2*pi (clockwise from +z), no exceptions. Person-table arrival bytes (0x5A708E + type*50): shaman 5, every other
person 12, so move-order arrival tolerance 216 / 440 per axis.

## Alpha table fallback in the rig (2026-12-08)
In the Wine/Docker rig the game never loads the level's `data/al0-X.dat` alpha table: `data/alpha.dat` in the game
folder was rewritten at 22:53, the moment level 1 loaded, which only the generated-table fallback (`0x4107F0` ->
`0x4108B0`) does; the base folder string `0xD05318` stayed empty and the game's cwd is `/work`. The base folder is the
first word of the command line, cut at the first space, and this install path has spaces. So every alpha colour
measured live here (the gold whirlwind funnel 210/160/65, the gold tint 2 #E7B33F, near-black blue shield rings) is the
fallback's, not the original's look (al0-0: tint 2 cream #E5DCD6, funnel brown over land, cyan-grey over sea). To see
the real look, launch with a quoted or space-free path, or from inside the game folder.

## Cell flags 0x4, 0x80000 and the diagonal bit, live (tutorial, 2026-12-08)
Tutorial (level 79), cell table read once: 174 cells carry flag 0x4, 1 carries 0x80000, 15153 carry the diagonal
bit 0x1. The 174 flag-0x4 cells are exactly the non-zero bytes of `levl2079.dat` at offset 65536 (the
`NoAccessSquares` section of these older-layout files; load_level2 ORs 0x4 into every cell whose byte is non-zero,
the level clear removes it). Flag 0x80000 is the per-cell blocking-object flag (scenery types with flag +0x16 bit
0x10: prayer head 9 and an active portal 14). The diagonal bit matched, on every cell, "the corner farthest from the
4-corner average is (x,z) or (x+1,z+1)"; the opposite-pair hypothesis matched only 14009. Spec: rev/people.md
"Walkable slope".
Same check on levels 2, 9 and 18 (`set_star_map_level.py`, cell table read at start): diagonal rule 16384/16384 on
each; flag 0x4 = the file's NoAccessSquares on each (level 2: 40 cells, 9 and 18: none); flag 0x80000 cells = the
cells of the prayer heads in state 10 (level 2: 2, level 9: 4, level 18: 3). In the tutorial only 1 of 9 heads
flags its cell: the other 8 are state-0 templates (trigger clone targets, not linked to a cell).

## Planet view side by side with open-populous, high resolution (level 1, 2026-12-13)
How the comparison shots in rev/ui.md "Planet view, dialog and panel details" (live look 2026-12-13) were taken.

Original, in the Docker rig:
1. Back up `SAVE/` first (a new game rewrites it; the options also write `CONFIG00.DAT`).
2. `docker compose up -d`. If the container exits at once with "Server is already active for display 99", a
   stale `/tmp/.X99-lock` survived a restart: `docker compose up -d --force-recreate`. A fresh container then
   shows Wine's rundll32 "could not be started" dialog that blocks every `wine` call (even `wine reg add`):
   click No (root 1164,791) once.
3. The menus always run at 640 x 480; the game switches to the Options resolution only once a level runs. So:
   `DESKTOP=1600x1200` for the Wine desktop (`start_level1.sh` takes it, or `wine reg add
   "HKCU\Software\Wine\Explorer\Desktops" /v Default /d 1600x1200 /f` by hand), launch with `-allres`, then
   in the main menu Options > Affichage click "Résolution d'écran" (window 320,153) to cycle: 640x480, 800x600,
   960x540, 1024x768, 1152x864, 1280x720, 1280x768, 1280x960, 1280x1024, 1440x900, 1440x960, 1600x900,
   1600x1200 (12 clicks); Retour at (320,468).
4. Nouvelle partie, Escape skips the intro video, Return on the star map starts level 1. Wait for the "Tour
   d'horizon" flyby to end (about a minute; its message dialog pauses it until Return), else the globe key does
   nothing.
5. Open the globe: Return, or right click on the minimap (`click.sh 125 110 3` at 1600 x 1200) when Return
   does not reach the game (focus, see "process_cmd breakpoint method"). Move the pointer off the globe with
   small `mousemove_relative` steps so no tooltip covers it.
6. `scripts/docker/snap.sh out.png` crops the game window out of the Xvfb root (the window moves with the
   desktop size: 728,455 at 800 x 600 desktop and 640 x 480, 328,155 at 1600 x 1200). `scripts/docker/click.sh X
   Y [button]` clicks window-local points with the cursor resync (menus need the mouse, keys drop).
7. `scripts/docker/capture.sh scripts/read_focus.py` prints the camera focus = the globe centre in cells.

Ours, same framing: in open-populous, `AERIAL=1 SHOT_FRAME=60 FOCUS=<the read focus> SHOT_RESOLUTION=1600x1200
HEADLESS=1 SCREENSHOT=out.png cargo run -p game-client -- <game>/levels/levl2001.dat` (also at 640x480).
Unit positions differ (the original is a minute in), so compare the frame, shading and mark shapes only.

Measuring: the globe's centre and radius from the sea pixels along a row and a column (both 925,600 r 479 at
1600 x 1200; 370,240 r 191 at 640 x 480); shading as 13 x 13 averages at the same fractions of R from the centre;
mark shapes by classifying each pixel near a mark (near-black / tribe blue / white / other) and printing the grid.
Stars: count lit pixels in empty corners.

## Planet view hut icons by owner, live (level 1, 2026-12-13)
Check of the hut icons in rev/ui.md "Planet view, dialog and panel details": occupants shown on the player's own
huts only. Same session as the section above, level 1 about 10 000 turns in, 1600 x 1200.
- `scripts/list_hut_occupants.py` (read-only) printed: player (tribe 0) large huts #621 at cell 2,103 and #623 at
  126,107, 5 braves each; red (tribe 1) large hut #639 at 2,12 with 5 (a warrior and 4 braves; `+0xA6` = the
  count, matching the resolved `+0x86` list).
- Globe: the player's huts drew sprite 148 (five white dots), red's hut drew 143 (the dark grid, no dots).
  Sprites 143-148 decoded from `hfx0-0.dat` (PSFB, palette `pal0-0.dat`) to match the icons by eye: 143 the
  empty grid, then one more dot per occupant up to 148.
- Red's hut was past the 40-cell hemisphere. Poking the camera focus (`cam_focus.py`) does nothing in the planet
  view (the globe centre overwrites it every frame); a left drag does: mousedown on the sphere, 70 x 8 px
  relative steps down with 30 ms pauses, hold 0.8 s before mouseup so no spin is left (moved the centre from
  z 97 to 126, about 0.05 cells per pixel = 25 / R).
- `cursor_resync.py` used to reject points outside 640 x 480; it now checks the window's real size, so
  `click.sh` works at 1600 x 1200 too.

## d7vk under Wine, live (2026-12-15)
Full trial in `docs/pending/d7vk-trial.md, in git history`.
- d7vk v2.5 (`x32/ddraw.dll`) runs `D3DPOPTB.EXE` (menus, intro, star map, a level); it reports the game as D3D5.
- Same speed and look as Wine's wined3d in the container (17.6 vs 17.5 fps, both software-rendered); a real GPU is untested.
- Crashes in d7vk's ddraw.dll (offset 0xB1C64) only with the game folder's `dxvk.conf` `ddraw.forceLegacyPresent = True`.
- Install: d7vk's `ddraw.dll` beside the exe with `WINEDLLOVERRIDES="ddraw=n,b"`; never over `syswow64/ddraw.dll` (it then loads itself and hangs).
- Host, real GPU (2026-12-15, COSMIC/Wayland via XWayland, Wine 11.23, d7vk 2.4 and 2.5), retail `D3DPOPTB.EXE`:
  no config = cursor trails (the game restores the pixels under its cursor from the front buffer, which d7vk
  discards). Working `dxvk.conf`: `ddraw.emulateFrontBuffer = True` (fixes the trails), `ddraw.forceLegacyPresent
  = True` (fewer white flashes, some flicker left), `ddraw.forceMultiThreaded = True` (without it
  forceLegacyPresent crashes at the level's first frame, same null read in both versions). GOG `D3DPopTB.exe`
  (GOG's own `ddraw.dll` wrapper swapped for d7vk) runs clean with no config.
- Resolution: the level resolution is a saved INDEX into the renderer's mode list (`SAVE/CONFIG00.DAT`, Options >
  Affichage), not `res.ini`; the list differs between d7vk and wined3d, so switching renderer changes the
  resolution. The in-game list stops at 1600 wide (1600x900 with d7vk on a 1920x1080 screen). Menu clicks miss in
  a stretched Wine desktop window; fullscreen without the Wine virtual desktop (registry `Explorer\Desktop` value
  removed) fills the screen at 1600x900.
- Retail vs GOG exe: under BOTH renderers the retail exe cuts the terrain at a flat horizon while objects past it
  (huts, trees, people, stone heads) float in the sky; the GOG exe draws the far land. An exe-variant difference,
  untraced (`docs/trace-backlog.md`).
- **Cause of the cursor trails, and the real fix: launch with `-framerateMouse`.** The GOG exe differs from the
  retail one by 2 bytes only: `FRAMERATEMOUSE` (global `0x5D54D8`, set to 1 by the `-framerateMouse` switch in
  `read_reg_video` `0x4A5310`) defaults to 1, plus an executable flag on the second `CSEG` section. With the flag 0,
  `0x4FC9A0` installs a timer callback (`0x4FD590`) that redraws the cursor straight onto the screen between
  frames - the front-buffer blits d7vk cannot follow. With it 1 the cursor is drawn per frame. GOG's launcher
  passes no arguments. Always launch with `-allres -framerateMouse` (AGENTS.md "Launching the game"); the
  three `dxvk.conf` workarounds above are then expected to be unneeded (saved as `dxvk.conf.working-3opts` in the
  game folder in case).
- **Best playable setup (host, 2026-12-15):** d7vk 2.5 `ddraw.dll` beside the exe, `dxvk.conf` with only
  `ddraw.backBufferResize = True`, no Wine virtual desktop (fullscreen), launched `-allres -framerateMouse`.
  In a level: clean cursor, true fullscreen (black side borders), any in-game resolution scaled to the screen
  (e.g. 1024x576 on 1920x1080). Left over: in the 640x480 menus the cursor is drawn off its real position
  (outside the scaled game frame), so menus are easiest with the keyboard.
- **Far terrain: a renderer bug, and the best renderer (host, 2026-12-15).** The flat-horizon cut (terrain stops,
  objects beyond float in the sky) happens with BOTH exes (retail and GOG, which are code-identical) and BOTH
  d7vk and Wine's built-in d3d7, whatever the settings (`CONFIG00.DAT` detail bytes, GOG's `alpha.dat`, GOG's data
  folder, the CSEG executable flag: all tried, no change). GOG's own wrapper (DXWrapper, its `ddraw.dll` +
  `dxcfg.ini`, which converts to D3D9 itself) draws the far terrain on either exe: the cut is in how d7vk/wined3d
  handle something the game asks for. GOG's dll ("GOG.com DirectX 1-7 wrapper" 1.1.0.4861) is a full DirectDraw/D3D1-7
  implementation: it exports the DirectDraw entry points, imports no ddraw.dll, only d3d9.dll (Direct3DCreate9), and
  embeds a D3DX shader assembler, so it emulates the D3D5 fixed-function pipeline with its own D3D9 shaders; its D3D9
  output then runs fine on Wine's d3d9. Which D3D5 state/vertex detail the terrain needs is untraced. **Best setup: retail exe + GOG's `ddraw.dll` and
  `dxcfg.ini` beside it + `-allres -framerateMouse`** - cursor clean in menus and levels, scaled with borders, far
  terrain drawn. Retail folder now has d7vk kept as `ddraw.dll.d7vk`.

## Level 1 hands-off: when braves go into huts (2026-12-18)

Fresh level 1, no player action except OK on the scripted help dialogs (the first one stops the turn counter at
turn 77). Logger `scripts/watch_housing.py` (a brave counts as housed when its id is in a building's occupant
list `+0x86`); logs `mesurements/level1_housing.log` (stops at the first one) and `level1_housing_all.log`
(turns 1773-3218, everything). Turns, not seconds: the headless rig ran about 12 turns a second.
- The six starting braves stand at the reincarnation site in person state 19 sub-state 9 from turn 2 to turn 3074,
  then all six switch to state 10 on the same turn and walk off. None of them was housed by turn 3218; at turn 3526
  two of them (#1827, #1830) were in the medium hut that replaced the first small hut (#619, same cell).
- The first brave housed is a NEW brave (#1603): it appears at turn 105 next to small hut #626 (state 10, then 17),
  stands up (state 19 sub 0-5), takes an order at turn 142 and is inside at turn 160 (state 21, flags `0x40805000`).
  A second new brave (#1663, turn 108) does the same with hut #625.
- Housed braves come back out and go in again (#1603: out at turn 2686, in at 2806, out at 2813).
- The new braves' way in is the hut's door pull (`0x4055F0`, re-read the same day): #1603 stood idle by the door
  from turn 124 and got the enter order on its 17th idle turn (turn 142); #1663 waited 33 idle turns, the next
  16-turn scan. The idle helper `0x4D9BD0` searches for a house only when the tribe's controller byte
  (`0x89DDE7` + 3173 x tribe) is 1; read live: tribe 0 = 2 (human), tribe 1 = 1 (computer), 2 and 3 = 0. So the six
  at the reincarnation site, 5 to 7 cells from the huts, are never housed on their own.
- Rerun with the idle counter `+0x87` and plans logged (`mesurements/level1_housing_join.log`, same turns as the
  first run: deterministic). The six knelt to the shaman all along (state 19 sub 9), the counter still running: it hit
  256 at turn 259, no plan in reach, reset to 128, so a check every 128 turns. The first small hut grew at turn 3053
  (growth plan #618, its 2 occupants as workers, medium hut #619 under construction); at the next check, turn 3073,
  all six joined it (workers 8). Hut #619 complete at 3138; its builders stood idle by the door and the door pull took
  them in one per scan (4 inside by 3309). Same story for the second hut (plan at 3404, complete 3506).
- `0x89D17C` bits are script switches (interpreter case table, see functions.tsv `0x48cc60`): `SET_AUTO_BUILD OFF`
  = bit 0x4 (no plan join, any tribe), `SET_AUTO_HOUSE OFF` = bit 0x8 (no door pull, any hut), `TURN_PUSH OFF` = bit
  0x40. Level 1 read 0x40.

## Level 1 starting charges (2026-12-18)
Fresh level 1, `scripts/watch_mana.py` attached before the level loaded (`mesurements/level1_start_charges.log`).
Blast (spell 2): 0 charges at turn 0 with 30 000 incoming, 3 charges at turn 1 (the start mana poured at 10 000 a
charge), then filled by income only: the fourth charge at turn 428. Nothing tops it up to 4 at the start.
`watch_mana.py` read the learned mask as bit (spell - 1) and so labelled Blast "spell3" with the wrong charge byte;
fixed to bit spell (the mask read 0xffc00004 on tribe 0, Blast learned).

## Level 1 breeding (2026-12-18, from `mesurements/level1_housing_join.log`)
Both small huts start empty. New braves appear at the doors at turns 105 (first hut) and 108 (second): exactly 27
empty breeding steps of 2 from `target - 54`, the just-completed start, so a level's starting huts are not cold.
Each newborn stands idle by the door and is pulled in (occupied at turns 160 and 178). Next births: first hut 1321,
2273, 3208 (grown to medium at 3138), 3924; second hut 1532, 3614.


## Hut with 3 people inside, live (2026-12-23)
A save to test attacks on an occupied building: level 1 from save "3", red's big hut (#639, cell (2, 12)) holding
3 people (warrior #1812, braves #1497 and #1687), red with no one else outside but its shaman (killing her ends
level 1), 6 blue braves (#1532 #1536 #1542 #1603 #1664 #1675) standing at cells (3-4, 8), 4 cells north of the
hut. Saved over the slot "cheating" (`SAVE/SAVGAM08.*`, the old one backed up in `game/save_backup/`).

**Make it** (Docker rig, game running in any level): `scripts/docker/stage_hut3.sh`. It loads save "3" (list row 4,
`scripts/docker/load_save.sh`), runs `scripts/cheat_hut3.py ai off` (the cheat menu's Computer Player Off,
`level_flags_2` 0x895DA4 bit 0x100000), `thin 639 3 --clear-outside` (life 0 for the 2 extra occupants and red's
people outside: a housed person killed this way dies cleanly, the hut's count drops), pauses (Escape), `teleport 0 6
3 8 2` (relinks each brave in the cell thing lists as the exe's position commit 0x4EE580 does: cell +6 head,
person +0x20 next / +0x22 prev; height from the 4 corner heights at cell +4), points the camera and saves to row 8.

**Use it**: `scripts/docker/attack_hut3.sh [SECONDS] [LOG]`: loads "cheating", switches the AI off again (the flag
is NOT kept in a save: a load restores 0xB0809712), frames the hut (`cam_focus.py 3 9`, `cam_yaw.py 1954`: braves
in the middle, the big hut at window (410, 118), the Dakini warriors' hut to its right), Ctrl + clicks the followers
panel's brave icon (the 5 braves nearest the camera's cell; a plain click takes one) and clicks the hut, while
`cheat_hut3.py watch 639` logs every turn: the hut's occupants and every person within 6 cells, state/sub-state,
order kind `+0xA7`, life, position. Act within ~15 s of the load: even with the AI off the hut breeds a brave about
250 turns in, which walks out and starts a fight; with the AI on (a plain load) red's warrior is sent out at
~turn 7720 (order kind 11).

Dead ends: setting red's controller byte (`tribe+0xC1F`) to 2 ("human") freezes the turn counter (the turn waits
for that tribe's input); braves teleported 2-3 cells from the hut's south side were spotted at once (below).

**What it shows** (`mesurements/hut3_*.log`):
- The occupants spot enemies themselves, from inside. A housed person has `+0x9F` = 0 (only `+0xE` bit 0x80 marks
  it inside), so the auto-attack gate 0x4D44E0 lets its scan run; centred on the cell where it is stored (here
  (2.1, 13.5)), 2 cells round it for a brave or warrior. A hit is an ordinary self-issued attack (kind 21), and a
  housed person starting an order leaves the building at once (0x43D510 -> 0x409ED0, unless the kind keeps it in).
- Blue braves teleported to (1-2, 15) (`hut3_close_braves.log`): the next turn 3 of them gave themselves an attack
  on the hut (kind 21, sub-state 3: idle braves' own scan matches enemy buildings), and the 3 occupants came out
  one per turn (turns 7306-7309, each on its own scan phase), all on kind 21, before any brave reached the hut.
- At (3-4, 8) (`hut3_far_braves.log`): nothing for 250 turns, the hut keeps its 3.
- 5 braves ordered to attack the hut (`hut3_attack_5braves.log`, `hut3_attack_1brave.log` the same with 1): they
  walk in at about 1.3 cells a second; when the leaders reach z 11 (2 cells from the occupants' (2, 13) cell), all 3
  occupants come out in 3 turns (7407: #1497, out on kind 8 and back in the next turn, unexplained; 7409: #1497 and
  #1812 on kind 21; 7410: #1687). Nobody is pulled out: the occupants challenge the attackers (pre-fight 29, the
  attacker in sub-state 1, the occupant in 2), and the challenged braves are thrown back from (2.1, 13.5) to about
  (2.1, 8.8) over ~15 turns (pre-fight sub-state 3, the "target at its building" throw), then ordinary fights (25)
  from turn 7443.
So against occupants who can fight, the door's 16-turn shake and the one-per-32-turns pull-out never happen: the
people inside come out on their own first. The pull-out is for occupants who do not see the attacker (not tried).

### Follow-up: the open questions, by cheating (same day)
New in `cheat_hut3.py`: `scans off|on` (the cheat "Auto Guarding Off", `level_flags_2` bit 0x2000000: nobody's
auto-attack look runs; explicit orders still do; not kept in a save) and a richer `watch` (the hut's `+0x9C`,
wear `+0x9E`, class counter; each person's attack step `+0xA8` and fight/pre-fight controller).
`attack_hut3.sh` takes `SCANS=off` and `WEAK=N` (the 3 occupants' life set to N so the attackers win).
- **Blind occupants** (`SCANS=off`, `hut3_attack_noscan.log`, `hut3_attack_noscan_win.log` with `WEAK=60`): the
  traced pull-out, exactly. Attackers reach the walk-in point (2.1, 13.5) and shake (step 37) with wear staying 0;
  first pull 17 turns after the first arrival (both runs), second 10 turns later by another attacker (the hut's
  eviction bit back on its 32-turn tick), third 32 turns after that; the empty hut then hacked at spots ~0.5 cell
  round the walk-in point. The pulled occupant goes straight out along the door line at a steady ~130 units a turn
  for 17-19 turns, to (2.1, 8.9): ~4.7 cells, not the traced 100 decaying in 6 turns. A winning attacker is back on
  step 30 (to the door) 1-2 turns after its duel; a winning pulled occupant stays outside idle (state 19).
- **Lightning on a hovered hut** (shaman teleported to (3, 7), spells tab, the zigzag icon at panel (48, 362), the
  hut clicked): the cursor shows the spell badge on the hut; cast pose at turn 7780, the hut burning (state 4) at
  7788, its people out at 7795, the hut down to a plan (state 1) at 7914.
- **Guards** (shaman teleported to (4, 7), Ctrl + click the brave icon, `g`, then the shaman walked to (2.3, 10.5);
  `hut3_guards.log`, `hut3_guards_win.log` with the occupants at life 60): `g` took at the first press (5 braves on
  kind 30). Near the hut every guard gave itself an attack (kind 21) on it or on the occupants, and went back to
  kind 30 2 turns after its target was gone or its fight won. With full-strength occupants every guard and the
  shaman died (a "the shaman was killed" dialog then pauses the turn counter: OK at (232, 180)); the occupants that
  won took kind 8 and walked back into their hut.

### More open questions by cheating (same day)
- **Shaman's priest look** (`priest_look_*.log`, `scripts/watch_units.py SECONDS ID...`: per-turn state, order kind,
  attack step, opponent, controller): "cheating" loaded, AI off, blue's shaman teleported to (4, 9), portrait
  click (33, 130), then the Dakini hut at window (560, 135): she hacks it from its walk-in point. Paused, red's
  shaman teleported onto her cell (`teleport 1 1 6 13 7`), resumed: she switched (kind 21, pre-fight, duel) 48
  turns later, on her first look between hacking spots (none while she hacks). She lost; the "shaman killed"
  dialog pauses the game (OK at (232, 180)).
- **Guard post** (not achieved): the build tab is the house icon (16, 97), the guard post the bottom icon
  (22, 450) with followers selected; a ground click did not place one (a prayer charge flipped the panel to the
  spells tab meanwhile). The ring and scatter rest on the static trace (open-populous rev/orders.md).
- **Training queue** (`train_queue*.log`, `scripts/watch_queue.py SECONDS BUILDING [ID...]`): save "clemence" (row
  2, level with a blue warriors' hut #610 and no braves): the 4 warriors poked to braves (`poke_thing.py ID 0x2b 1
  2`), teleported to (85, 119), camera `cam_focus.py 85.6 121`, Ctrl + brave icon, the hut at (435, 205). One
  trainee at a time; the head waits with every admission term true but one: the live building table's slot
  count (type `+0x20`, 0x5A745C for the warriors' hut) is 1 for types 5-8 (the exe file says 5). Poked warriors
  came out as type 1 (an artefact of the poke, not the original's output). Turning into braves also loses their
  flags: use real braves when the output type matters.

### Orders by command injection, guard post ring and give-way, live (2026-12-23)
Two new helpers stage a player command in the tribe's staging record (`0x897997` + 15 x tribe: args at +4/+8, opcode
at +0xC, picked up the next turn by `process_tribe_cmd`) after selecting exactly the wanted people (`+0x7A` bit 0x80):
`scripts/guard_ring.py --post X Z SECONDS ID...` (tribe_cmd 0x62, guard post at cell (X, Z), then a per-turn log of
the ring controller and the guards) and `scripts/order_selected.py KIND TARGET ID...` (tribe_cmd 0x57, the pointer
action: arg1 = kind | target << 16, arg2 = the target's position). Both worked first time. Writing an order group
straight into a person (`give_order.py`, `guard_ring.py` without `--post`, the `inject_order.py` way) does not: a
kind-8 group was dropped at once (`+0x9B` back to 0), and a raw kind-11 group made a ring controller that never
counted its guards.
- **Guard post ring** (save "cheating", AI and auto-guarding off, post at cell (6, 9);
  `mesurements/guard_post_3_braves.log`, `guard_post_6_braves.log`): the controller (class 10 type 0xA) appears on
  the next turn at the post's cell centre, radius `+0x74` 608, and counts the guards at once (they were 3-4 cells
  away). Points = centre + 608 x (sin, cos) of angle `+0x26` + i x 2048 / n: 3 guards 120° apart. Hold 6 turns
  (timer `+0x79` 5..0), turn 6 turns at +45 a turn, every cycle (3 guards: nothing else in 960 turns). 6 guards,
  1 736 turns: shrink 9 times (608 -> 152 by 57 a turn in 8 turns, still +45 a turn), grow right after (8 turns
  back to 608), dance 8 times (15 turns: the slot index `+0x79` 0..6 every 2 turns, `+0x7A` 2/1, angle frozen);
  each followed by a 6-turn turn. About 6 % each per roll, as the 2-in-32 reading says. Points move only while the
  ring turns (once a turn). The guards do not keep up: their distance from the post ran 40-960 (mostly 500-700),
  more than 100 from their own point 86 % of the time, cutting across the ring when the point got far round. The
  guard's `+0x2D` stayed 0 all along (the dance pose is not in that byte).
- **A specialist gives way in an idle training hut** (save "25bis", row 7, blue warriors' hut #556;
  `mesurements/training_hut_give_way.log`): warrior #1314 sent in (`order_selected.py 8 556 1314`), inside at
  22838 with no training (`+0x9C` 0xC). Brave #931 (housed elsewhere) sent at 22950: in the queue at 22966; the
  warrior put out at 22974 (8 turns later, within the 16-turn check; gate 12). He kept his go-in order and queued
  behind the brave (sub 3, rank 1, 22979). Gate 0 at 22986, brave admitted 22987, a head swap and a failed walk-in
  of the warrior (sub 8 at 23005: someone entering), brave inside 23009, trained 68 turns, out 23077 as a warrior;
  the first warrior admitted 23090, back inside 23116. So: put out within 16 turns, then back in after the training.
- **A balloon rider given an order** (save "laurent2", row 3, blue balloon #1626 with rider #1666;
  `scripts/watch_riders.py`, `mesurements/balloon_rider_move.log`, `balloon_rider_attack.log`): a move (kind 3) to
  land cell (29, 38), full land all the way (terrain record 0): the rider stayed aboard (`+0x9F` kept, `+0x14`
  0x40104, bit 0x80 never set), drove the balloon there (speed up to 110), the order ended (state 30) aboard, the
  balloon hovering past the point. An attack at a place (kind 19) on cell (33, 38): he drove it 10 turns, then got
  off 1.8 cells short of the cell centre (within 1040 per axis: the flight state's put-off 0x4EB9A0, his order kind
  lacking the stay-aboard flag), walked on, and with no enemy there took a board order (kind 22) back to the
  balloon 3 turns later and stopped aboard. So the old "a rider gets off as his order starts" is wrong (live);
  attack orders put riders off near their destination.
- **An AI boat attack, level 18** (new game, star map poke `set_star_map_level.py 18`, `SAVE/` backed up first;
  `scripts/watch_boat_attack.py 1 880`, `mesurements/level18_red_boat_attack.log`): red's boat attacks were started
  early by poking the script variable that gates them (dword `0x9607B2 + 4 x (N + 3138 x tribe)`, "Preacher converting
  3 warriors, tutorial"; which one was read from the script on stdout, not written down) at turn 1488. Red's first boat (#1452) came out of its boat hut at 1350, a
  brave crew member (#1473) left aboard. Attack on boat #1452: two preachers then a spy got in one at a time (kind
  22, 2156 / 2209 / 2342); the pilot (the brave already aboard) got a move (kind 3) at 2352, crossed in 282 turns,
  slowed and parked (state 3 -> 1) at (125.5, 9.5) by blue's shore at 2655. At 2676-2679 the riders got their
  attack orders aboard (spy kind 19, preachers kind 17); the boat then moved on 2 cells to the shore in 14 turns
  (the pilot's seat followed it) and all three were off on the same 2 turns (2691-2692) about 2 cells inland, the
  pilot still aboard. 3 turns later the pilot got a move and drove the boat home (at red's base by 3023): red runs
  `STATE_FETCH_FAR_VEHICLE` (task 19), not the attack's retreat (no retreat had happened; the spy died at 2816).
  The boat was then owned by blue (`+0x2F` 0, `+0xA1` 1): the disguised spy's tribe, taken when he drove it.

## Level 1: the guard by the pyramid (2026-12-25)
`scripts/docker/start_level1.sh`, Escape / Return through the intro and the star map, OK on the first dialog
(`click.sh 232 147`), then `scripts/docker/capture.sh scripts/watch_idle_person.py --ids 1810 --tribe 1 --secs 90`.
- Red's lone brave (#1810) by the pyramid: state 10 at turn 0, 19 at turn 1, held (14) at turn 2 with `+0xAF` = 99,
  back to 19 at turn 5. `+0xAF` stayed 99 and the idle counter `+0x87` stayed 0 to turn 738 (end of the run); it never
  left its cell. Red's housing switch was on (task mask 0x12066b) and its large hut had free places (0 to 4 people up
  to turn 737, 5 at turn 738).
- Starting a new game deleted `SAVGAM00.L23` and rewrote `SAVGAM00.HDR`: back `SAVE/` up first, restore after.

## Magical Shield, live (2026-12-29)
Level 25, save list row 7 (`load_save` clicks from the main menu), `cheat_hut3.py ai off`, then `scripts/shield_check.py trial`:
one process that picks the cell with the most idle people, brings it under the pointer, shields every other person, casts
with a real click and logs each turn. The player has no shaman there and needs none (tribe `+0x93F` bit 0x8): any spell,
anywhere the camera looks. Logs: `mesurements/shield_*.txt`.
- **Real shield cast** (spell 19): six people get `+0x14` bit 0x8000 and `+0xA5` = 180, one off every 8 turns. The trials
  below write the same two fields.
- **Hypnotism** on six red braves in one cell, 4 shielded: all six gone 5 turns after the effect, six new blue braves with the
  same life, flag `+0x10` 0x4000, no shield.
- **Whirlwind** on six of the player's warriors, 3 shielded: the other 3 in state 24 on the first turn, the shielded never.
  Same on six enemy braves shielded as the effect appeared (`--after`).
- **Whirlwind at a cell with shielded enemies**: the shot (tribe 0) arrives, a shot of tribe 2 leaves, 3 turns later the
  whirlwind appears 8.06 cells away, owned by tribe 0.
- **Traps**: a click over a building casts on the building's centre, so check the cast point `0x87CAE2`, not only the cell
  `0x87CABE`; separate `docker exec` calls are too slow, people walk off. Loading a save rewrites slot 0
  (`SAVGAM00.HDR` and a copy of the loaded level): back `SAVE/` up first.

## How close two huts stand, live (2027-01-02)
Level 1, new game (`start_level1.sh`, or click "Nouvelle partie" when its keys fire too early). `scripts/plan_gap.py` holds
a plan by memory (input mode `0x89C6E7` = 7, panel slot `0x895DE0`), moves the camera under a still pointer and reads the
game's own ghost check (ghost cell `0x895DD4`, tribe reason bits `+0x93D`). Logs: `mesurements/plan_gap_*`.
- **Stamped cells** (cell record `+8`, `plan_gap.py cells`): a small hut, a large hut and a warrior hut each hold exactly
  3 x 3 cells, no ring. In the level file, red's large hut and warrior hut stand 4 cells apart: one free column.
- **Small hut plan round a small hut**: Too Close at 1, 2 and 3 cells on x and z (and diagonally), accepted at 4.
- **Packed block**: plans at (2, 107) and (126, 103) beside the huts at (126, 107) and (2, 103), all four 4 cells apart.
  Both were built; the free lanes x = 0 and z = 105 are one cell wide.
- **Walking**: people use the lanes while the site is building and after. Five braves ordered across (order kind 3) went
  down x = 0 and along z = 105, several in the same lane at once, without stepping on a hut's cells there.
- **Traps**: the plan goes to the cell corner nearest the pointer (the ghost cell), not the cell under it. A stale X lock
  stops the container at once: `docker compose up -d --force-recreate pop3`.
