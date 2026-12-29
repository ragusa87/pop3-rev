# AGENTS.md

Read `CONTEXT.md` first for a big-picture overview before diving into the exe, memory, or docs.

## Where the exe lives
The game executable (`D3DPOPTB.EXE`, the Direct3D build every address in this repo is traced against) lives in
**`game/` at this repo's own root** - gitignored, never committed (the
clean-room boundary below), but persistent on disk across sessions in the same container, unlike a session's own
scratchpad. `setup.sh` (used by both skills) now checks there FIRST, before falling back to a couple of known
local Wine install paths and a bounded filesystem search - run it with no `GAME=` override and it should just
find it. If `game/D3DPOPTB.EXE` is missing (a brand-new container with no persistent disk from a prior session,
or it was never placed there): ask the user to re-upload the game zip (`Populous_-_A_laube_de_la_cr_ation.zip` or
similar, containing `D3DPopTB.exe`/`popTB.exe`/`HW_SW_Select.exe`), extract it, and copy `D3DPopTB.exe` to
`game/D3DPOPTB.EXE` (uppercase - case matters) yourself so it persists from then on, rather than re-deriving a
scratchpad-only copy that won't survive the next session. Also worth checking for the SOFTWARE-renderer sibling,
`POPTB.EXE` (same code, different link order, same `game/` dir) - never analysed directly (`sl.py`/`dis.txt`
assume the Direct3D build), but useful for live-memory checks when it runs better; `docs/poptb_map.tsv` maps
addresses between the two builds.

**Known-good `D3DPOPTB.EXE` builds, by sha256** - none of these match `Makefile`'s own pinned hash, safe to keep
using anyway; each was spot-checked against known addresses rather than trusted on hash alone, so a hash not
listed here needs its own spot-check before being trusted the same way:
- `5234beab740375608ca35bdcd436626f1a6a5677230e1ce7be0fab8f4ef93da5` - spot-checked byte-identical to
  `backup/backup.xml` at several independent landmarks across sessions.
- `3a5065c7420b3fcde208bf220bc86dfbac95e025ab2492caf9c7ea5308dfbe4f` (md5 `6b053fd57e8a90d7717e179fc83f80ad`) -
  **a different build from the one above** (user-confirmed: "the Ghidra analysis is not my version", probably
  v1.03; a GOG release is a third variant the user may upload later, not yet seen in this repo). Spot-checked by
  rebuilding `dis.txt` from it and re-reading 5 addresses already written up from the OTHER build
  (`0x40BD20`/`0x408ED0`/`0x51A2A0`/`0x40BAE0`/`0x407810`, see rev/ui.md "Watchtower sentry scan and
  alarm") - every one disassembled to the exact instruction sequence the existing analysis already describes, so
  this build is at least code-identical in the regions traced so far even though its own hash differs. Don't
  assume that extends to the WHOLE exe (e.g. a patched intro/copy-protection stub) without a landmark check in
  whatever region a future session newly touches.
- GOG's `D3DPopTB.exe` (`815ba8a5…`) differs from `3a5065c7…` by exactly 2 bytes: the `FRAMERATEMOUSE` flag
  (`0x5D54D8`) defaults to 1, and the second `CSEG` section is marked executable (a DEP fix). Same code otherwise,
  so every address here holds for it.

## Launching the game
Always pass **`-allres -framerateMouse`** (`wine D3DPOPTB.EXE -allres -framerateMouse`; the repo's launch scripts do).
Without `-framerateMouse` the retail exe redraws its cursor from a timer straight onto the screen, outside the
frame: cursor trails and flicker under d7vk, and a cursor that is not part of the rendered frame. With it the
cursor is drawn once per frame, which is what the GOG build does by default. `-allres` unlocks the resolutions
above 640x480 (the in-game list stops at 1600 wide).

**Renderer**: best is GOG's DXWrapper (`ddraw.dll` + `dxcfg.ini` from the GOG install, placed beside the retail
exe, `WINEDLLOVERRIDES="ddraw=n,b"`): correct cursor, scaling with borders, and the far terrain drawn. Under d7vk
AND Wine's built-in d3d7 (the Docker rig) the terrain is cut at a flat horizon while objects beyond it still draw
- a renderer bug, not the original's look: never take that horizon from a rig screenshot as behaviour. Details:
`docs/cheat.md` "d7vk under Wine, live".

## Role: document only
Agents working from this repo analyse the original game and document it. They never implement anything:
- No code changes in `open-populous` (`crates/`, tests, tools): no fixes, even when asked to "fix" a difference.
- Start from the open questions: `just spec-queue` in `open-populous` prints every `[spec]` backlog item in full
  (`open-populous/docs/specs/rev/open-questions.md` holds what the analysis itself left open).
- Write the findings to the analysis, `open-populous/docs/specs/rev/<topic>.md` (`README.md` there lists each
  file's sections; cite them as `rev/<file>.md "Section"`), the matching spec, and the matching
  `open-populous/docs/todo/<slug>.md` (the items describing what our code should change; an answered `[spec]` item
  is removed). The implementation is done in a separate session.
- No commits in `open-populous`: report what changed in each file.

## Commits in this repo
- Commit and push `pop3-rev` work as you go, one commit per logical step (catalog rows, a doc section, a script),
  in the style of the existing history (a short subject line, no body, no co-author line). This overrides the
  global "avoid pushing" rule for this repo only.
- Don't interrupt the work to ask for routine confirmations: keep tracing, documenting, committing and pushing.
- The exception is an unverified guess (an inferred role, a field name, a behaviour never confirmed by the
  disassembly or live memory): commit it locally marked as a guess, and ask the user to validate it before pushing.
  Keep working on other things while waiting for the answer.

## Docs in this repo
- `docs/functions.tsv`: standalone catalog of exe addresses (one row per function: address, name, feature_area,
  status, role), built incrementally by the `exe-function-map` skill. Never points into `open-populous`.
- `docs/person_states.tsv`, `docs/effect_states.csv`, `docs/controller_states.csv`, `docs/scenery_states.csv`:
  catalogs of the `+0x2C` per-turn **state** number for each "stateful" unit class - class 1 (person), class 7
  (effect), class 10 (internal controller), class 5 (scenery, added when ground fire was traced) respectively.
  These are SEPARATE numbering spaces: the same number means a different thing in each file (e.g. person state 24
  is Whirlwind's own lift state, effect state 24 is erosion, controller states only go up to 18, scenery state 5
  is a tree/plant that has just caught fire while person state 5 is an unrelated "idle near a reference unit")
  - always say which class/file a bare "state N" comes from. Update the matching file whenever a state's handler
  or role is traced or corrected, the same way `functions.tsv` rows are kept current; `rev/README.md`'s own
  state write-ups should point at these files rather than re-listing every state inline.
- `docs/unit_types`: per-class unit/person/building/etc. type ids and names (a different axis from the state
  catalogs above - `+0x2B` type vs. `+0x2C` state).
- `docs/sound.tsv`: catalog of ALL 229 sound ids (`0x00`-`0xE4`) of the exe's sound table `0x5ACF60`, keyed by the
  `id` argument to `0x48A050` (`play_sound(unit, id, flags)`; `0x48A770(id, unit)` is the matching STOP). Columns:
  `sound_id  name  priority  volume  sync_frame  feature_area  status  trigger  role`. `name` is the sample family
  the id plays, with its 0-based `Soundd2.sdt` entry range (an id picks one variant at random; ids flagged in the
  table use `popfightnew.sdt` instead, `fight:` prefix). `priority` (hex), `volume` (0-127) and `sync_frame`
  (`-` = none) are the record's own bytes, read from the exe. `status` uses the `functions.tsv` vocabulary plus `orphan` (in the
  table, never played). `trigger` = call-site address(es), `role` = exactly when it plays. An id can have several
  unrelated triggers; never assume one id means one thing. The machinery (table layout, flags, ambience bed,
  battle loop, music/drums, CD audio, orphans, open leads) is in `docs/audio.md`.
- `docs/commands.tsv`: catalog of the game's two player/AI-command dispatch layers, each its own raw-id numbering
  space (always say which `layer` a bare id belongs to, same rule as the state catalogs below): `ui_cmd` is
  `process_cmd`'s own id (a player action - keypress, UI click - read as this function's single argument,
  dispatched via its own remap/jump table) and `tribe_cmd` is `process_tribe_cmd`'s own id (a QUEUED per-tribe
  command, the `cmd_pop` 15-byte opcode+2-args record, drained once per tribe per turn by `process_tribes_cmd` in
  every game mode - not campaign/AI-script-specific, a mistake an earlier session made and corrected). A `ui_cmd`
  case typically ends by calling `set_tribe_command` to queue a `tribe_cmd`, so the two layers chain but are not
  the same numbers. Columns: `layer  id  name  input  feature_area  status  trigger  role` - `input` is the
  known keybind/click (`ui_cmd` only, `-` for `tribe_cmd`, cross-check `open-populous/docs/specs/shortcuts.md`
  for the player-reported side), `trigger` is the case's own entry address plus which dispatch table/index it
  came from, same `status`/`feature_area` vocabulary as `functions.tsv`. Built the same incremental,
  one-session-at-a-time way as the other catalogs. **Check `backup.xml`'s own `SYMBOL` entries before
  reverse-engineering a dispatch table by hand**: Ghidra's analysis already names every switch case it found as
  `caseD_<hex id>` under a `switchD_<switch address>::` namespace (`grep "switchD_<addr>" backup/backup.xml`) -
  this is the literal raw id for that case, for free, and caught a real mistake this session (`0x479DD0` looked
  like a second entry point of `set_tribe_command`/0x479CF0 from its disassembly alone, but `backup.xml` names it
  as a separate function, `set_data_to_rddata_chunk`). A later session worked through the three labeled switches
  `commands.tsv` didn't yet cover (`switchD_0043e93d`/`switchD_004ab6f3`/`switchD_004adda9`, found inside
  `process_tribe_cmd`/`process_cmd`/`FUN_004adbb0` respectively) - results are in `commands.tsv` (tribe_cmd
  0xc/0x1c, ui_cmd 0x9c) and `functions.tsv` (`0x4adbb0`'s own row, the mouse-drag-to-camera pipeline it turned
  out to be part of). Several sub-cases and callees (`0x4e6a70`, `0x479f00`, the per-game-mode cases of
  `switchD_004adda9` itself) are still open leads, not exhausted - `process_cmd`/`process_tribe_cmd` almost
  certainly have further unlabeled switches past these; the `grep "switchD_<addr>"` trick remains the way to find
  the next one's raw case ids for free instead of hand-decoding a jump table.
- `docs/panel.md`: in-game side panel - GUI panel/widget tables, 9-slice drawer, every element mapped to its draw function and `hfx0-0.dat` sprites.
- `docs/frontend-navigation.md`: front-end menus, logic only - the 22-page table, 13 widget types and their record
  layouts, the full menu tree (main, options tabs, load/save, pause and star-map menus, multiplayer), focus/keys/mouse
  rules, what each item does. `docs/frontend-rendering.md`: the original's look and sound for the same menus
  (background/palette/fade/ghost tables, fonts and colour states, light-following text shadow, cursor glow, box and
  slider art, music).
- `docs/encyclopedia.md`: the in-game Encyclopaedia (book button / F1 / "?" mode): topics = language texts
  983-1070 with a small markup, discovery gating, context topic on open, history, picture box per topic, layout.
- `docs/messages.md`: message icons (narrative/objective/information/alerts, 32 slots, kinds, `SET_MSG_*` script
  flags) and the modal message dialog (types OK / OK+Delete / OK+Save+Exit, pause, layout, grow animation).
- `docs/minimap.md`: panel minimap (flat rotating map texture, dots, view marker, clicks) and the full-screen planet view (icons, fight marker, watchtower discs, visibility rules).
- `docs/cheat.md`: narrative log of live-memory sessions (blast pushes, damage constants, etc.), not a catalog.
- `docs/network/`: the multiplayer network section (`README.md` the index), split by protocol. UDP 7575:
  `udp-transport.md` (`WEANETR.DLL`/BullfrogNET packets, join, host migration, NAT) and `udp-game-messages.md` (the
  exe's 27 message ids, host-relayed lockstep, 15-byte command record). TCP: `tcp-matchmaker.md` (`MSAPI.DLL`
  Matchmaker Service client, result reporting, the exe's matchmaker hooks). `cmdline.md` (lobby launch switches
  `/h`, `/j`, `/n`, `/d`, `/externip`...), `lobby.md` (the in-game lobby page 8), `matchmaker-irc.md` (the external
  IRC matchmaker, reported behaviour vs what the game requires), `live-capture.md` (the two-player Docker rig,
  `just mp-play`, and what a real session showed on the wire).
- `docs/thebeginning.uk.md`: the community versions (1.5 Enhanced Edition, Multiverse Launcher), what is new and how
  they work. **Not the original game**: keep every 1.5/Multiverse finding in that file, never in the catalogs or specs.
  1.5 appears to be built from Bullfrog's source, with unknown permission: see "Clean-room boundary".
- `docs/network_dll_functions.csv`: address catalog of `WEANETR.DLL` and `MSAPI.DLL` (both based at 0x10000000;
  the `dll` column says which), same `status` vocabulary as `functions.tsv`; never mix these addresses into it.
- `docs/weanetr-dll.md`: import catalog for `weanetr.dll`, the exe's external multiplayer-networking library
  (`MLDPlay` class, DirectPlay-flavoured) - all 21 imports with demangled C++ signatures and IAT addresses, found
  via `strings`/`objdump -x`/`pefile`/`llvm-undname` on the exe alone (no live memory, no Wine) when a UI question
  turned out to hinge on an externally-visible action (network send). Same "check the DLL imports first" method
  is worth trying again whenever a question is about what clicking something actually DOES (network, file I/O)
  rather than how the UI looks, especially in an environment without Wine/a display for a live check.
- `docs/camera.md`: working log for the camera/flyby investigation (raw addresses, candidate tribe_struct
  fields, confidence levels, dead ends, tools) - the fuller record behind what's written into `open-populous`
  `docs/specs/rev/camera.md` "Camera flyby state (tribe_struct)".
- `docs/lighting.md`: gamma setting and ramp, model face shading (sun side, depth darkening, measured), sky layers.
- `docs/trace-backlog.md`: queued tracing targets for a future session, one topic at a time (currently Angel of
  Death and native-AI/AI-scripting follow-ups) - each item names the concrete exe lead to chase, found by reading
  what `open-populous`'s own TODO.md/specs left open after building on a prior session's findings here. Check
  this file before starting a fresh investigation from scratch; add to it (with the same "what to chase, and
  where" shape) whenever `open-populous`'s own docs surface a new open question this repo should resolve, rather
  than letting it go untracked.
- `backup/backup.xml`: the Ghidra export both skills read function names/ranges from. **It holds much more than that**
  (found by an agent session, previously unused): full `STRUCTURE`/`MEMBER` type definitions for this exact game
  (`unit_struct`, `tribe_struct`, `unit_type_person`, `sprite_bank`, `vstart_struct`/`vfra_struct`/`vele_struct`,
  `objs0_struct`/`pnts0_struct`/`facs0_struct`, and more - grep `<STRUCTURE NAME=` to list them), plus ~19k
  `REGULAR_CMT` comments (almost all Ghidra boilerplate - "Function Signature Data Type" - but a few dozen are
  real human notes, mostly about terrain/sprites). These are worth checking before re-deriving a field from
  scratch: `unit_struct`'s members already confirmed `class_counter`/`unit_type`/`tribe_index`/`state`/`state_2`
  exactly as independently derived, and caught a real mistake - `tribe_struct+0x881` is named `person_units`
  (buildings are a separate list at `+0x885`), not the "building list" several functions.tsv rows had called it.
  Also check its `SYMBOL` entries before hand-decoding ANY jump table (not just for `commands.tsv`): Ghidra names
  every switch case it recognised as `caseD_<hex id>` under a `switchD_<switch address>::` namespace, so
  `grep "switchD_<addr>" backup/backup.xml` can hand you a dispatch table's literal case ids directly, instead of
  reading the jump table's raw bytes and a remap table by hand (`jt.py`'s own method, still needed for tables
  Ghidra didn't recognise as a switch, or whenever `backup.xml` has no entry at that switch address).
  Caveats: coverage is sparse/generic past the first ~0x98 bytes of `unit_struct` (exactly where most per-state
  fields like `+0x70`/`+0xAA`/`+0xAC`/`+0xAD` live), and a member's name can reflect a DIFFERENT unit class's
  usage of that shared offset than the one being checked (this exe reuses offsets across classes/types
  constantly, as the rest of this file's docs already track) - treat names here as a strong cross-check lead, not
  infallible ground truth. Current toolchain is `objdump` disassembly (via the two skills' own `sl.py`/`setup.sh`)
  plus this static XML export - no live Ghidra instance in this environment (not installed as of this note,
  though available via `pacman -S ghidra`/`yay -S ghidra` on this machine, headless analyzer included in the same
  package). A live instance (headless scripting, or an MCP server such as AUR's `ghidra-mcp`) would give a real
  decompiler view and a complete cross-reference graph instead of grep-over-`dis.txt` (which misses indirect
  calls and jump-table-driven calls) - worth setting up if this investigation continues much further.

## Clean-room boundary
The goal is a clean-room reimplementation: behaviour reimplemented without copying the
original's expression of it, so the result isn't a derivative work. Never produce or commit a
literal decompiled/transliterated C or C++ translation of the disassembly anywhere — not in
`pop3-rev`, not in `open-populous`, not even as a scratch/convenience artifact. Every output
stays at the level of behavioural description: pseudocode of control flow, exact
formulas/constants, data layouts, named functions and their one-line role. This applies to the
function catalog (`pop3-rev/docs/functions.tsv`), the state catalogs
(`person_states.tsv`/`effect_states.csv`/`controller_states.csv`), the sound catalog
(`sound.tsv`), the command catalog (`commands.tsv`, all via the `exe-function-map` skill) and the implementable spec
(`rev/README.md`, via the `original-game-spec` skill) alike.

**The community version 1.5 (`pop3.exe`) is off-limits for implementation.** It appears to be built from Bullfrog's
alpha source (an inference; how it was obtained is unknown). Do not disassemble it to learn how the game works, use it
as evidence for 1.03, or copy its internal names, constants or script API into the catalogs, the specs or
`open-populous`. Its player-visible features, as its authors' site describes them, may be referred to. Details:
`docs/thebeginning.uk.md`.

**Level content is the original's expression too.** The AI scripts (`cpscrNNN.dat`), the levels (`levl2NNN.dat`:
markers, triggers, placements) and the language texts are Bullfrog's creative content, read by `open-populous`
from the user's own install at run time and never shipped. So never transcribe them: no script listing or
line-by-line pseudocode of a script's sequence (its `EVERY` rhythms, thresholds, variable logic, marker order), no
dumped marker/trigger tables, no quoted texts - not in the docs, not as a scratch file (dump a script to stdout,
read it, discard it). What to write instead:
- **The engine side, fully**: what each script command, query, trigger or effect does in the exe (pseudocode,
  constants, gates, timing), so that ours runs the original's own files the same way. A script is evidence for
  which commands matter, the spec is the command.
- **A level only as behaviour**, in a sentence: what the player sees ("the computer erodes the player's start
  island with a chain of Erosions"), plus an acceptance check stated the same way. No counts, delays or
  coordinates taken from the script or level file.
