# In-game side panel: structure and assets

The left side panel is built by a small data-driven GUI and drawn from `hfx0-0.dat` sprites, not from one big image.
Everything here is static analysis. A rebuild from the exe's own tables matches a 1.33x screenshot almost pixel for
pixel, but no live check has been done. Function rows are in `functions.tsv` (feature_area `frontend`).

## GUI machinery
- **Panel definitions** live at `0x5CD080`, in 62-byte records. Each holds: id, open timer, a widget list for
  single-player and another for multiplayer (`0x89C661` bit 8 picks), the rect x/y/w/h in 640x480 pixels, and
  callbacks (background draw `+0x1E`, init `+0x22`, tick `+0x26`).
  - 1: the root side panel, (0,0,100,480), widget list `0x5CAEA0`.
  - 2: the Spells page, (0,204,100,277), 17 slots in single-player and 18 in multiplayer.
  - 3: the Build page, 9 buttons of 46x52 in 2 columns.
  - 4: the Followers page.
  - 6: the chat recipient bar.
  - 7: an alternative 9-slot spells page (list `0x5CC1C0`), never opened. Panels open only through `open_panel`:
    the root id `0x68C6C5` (only ever set to 1), the chat bar (6), and a widget's sub-panel field. No widget in any
    list (`0x5CAEA0`, `0x5CB830`, `0x5CBCD8`, `0x5CC458`, `0x5CC6F0`, `0x5CB558`, `0x5CC1C0`) names panel 7. Dead
    data.
- **Widget definitions** are 66-byte records. `open_panel` (`0x44C650`) takes one of 10 instance slots (`0x68425E`,
  62 bytes each). `0x44CA80` turns each definition into a live 0x71-byte widget in the pool at `0x68452C`.
  - Definition fields:
    - `+4` kind: 0 decoration, 1 plain, 2 minimap, 3 toggle, 5 radio tab, 9 end of list.
    - `+C` starts on.
    - `+D` / `+11` / `+15` left-click / right-click / hover callbacks.
    - `+19/+1B` draw x,y; `+1D/+1F` hit x,y; `+21/+23` w,h.
    - `+25` sprite id, `+29` draw callback, `+2D` text id, `+2F` sub-panel id, `+33` draw parameter (often a 9-slice
      table), `+37` slot or type, `+3B` per-frame update, `+3F` help id.
    - `+41` flags: 1 single-player only, 2 multiplayer only, 8 disabled. 4 sets live `+0x14`: a click plays sound
      0x6A (only for tags outside 2..0x21; tags 2..0xA play 0x60, 0xD..0x21 play 0x73, switch `0x44C407`). 0x10 / 0x20
      / 0x40 set live `+0x59` = 1 / 2 / 3, the tooltip format (see "Tooltips and help").
  - The live widget keeps its rect as 16.16 fractions of the screen (x/640, y/480), converted back to pixels by
    `0x44A1F0` and `0x44A210`. The panel therefore scales with resolution, with x and y scaled separately. Its width is
    100/640 of the screen, its height the full screen. Truncation (fraction, then pixels) can drop a pixel: the build
    buttons land at x 2 / 48, y 206 at 640x480. Sprites scale by width/640 on both axes (cached ratio `0x5CA948`,
    recomputed when the width `0x89C6CF` changes); 9-slice pieces and the sparkle 350 (`0x5162E0`) stay native.
- **Each frame:**
  - `0x44B130` handles input: tick and update callbacks, hit-test, hover, and clicks with auto-repeat.
  - `0x44AC00` draws: each panel's background callback, then each visible widget's draw callback.
- **Tabs** are kind-5 radio widgets. A click (`0x49D140`, then `0x44B890`) turns off the sibling tab that is on and
  closes its page, then opens the clicked tab's sub-panel. Spells is on by default.
  - `0x44BB30`, `0x44BB50` and `0x44BB60` are virtual clicks on the tab widgets tagged 0x26 (Spells), 0x27 (Build) and
    0x28 (Followers).
- **9-slice drawer `0x4A1F50`:** a frame table is 9 u16 sprite ids, ordered TL, T, TR, L, fill (0 means none), R, BL,
  B, BR. Corners are drawn as plain sprites. Edges and fill are tiled quads. The tables sit at `0x5CA950`–`0x5CAE78`.
  - Icon sprites are scaled by screen width / 640. Frame corners are drawn at their native size.

## Elements, top to bottom
All sprites below are in `hfx0-0.dat`. Coordinates are in 640x480 units, relative to the panel. Where a widget has
three looks, they are listed as normal / hover or pressed / selected.

| Element | Draw | Assets | Rect |
|---|---|---|---|
| Minimap globe | `0x49D070`, globe render `0x523560` | 9-slice 690-697; corners 86-89 when the screen is 512 px wide or less | 0,0 100x96 |
| Strip behind the tabs | `0x4A1C60` | 700, tiled | 0,90 100x32 |
| Tabs: Build / Spells / Followers | `0x4A18C0`, frame pick `0x4A1E90` | body 9-slices, shared by all three: 740 closed (`0x5CAB60`), 758 open (`0x5CAB78`, live `+0x2A`), 749 hovered or held (`0x5CAB90`); icons 676 / 678 / 680, +1 only while a mouse button is held (`+0x18`/`+0x1C`), never for the open tab | x 0/32/64, y 86, 34x27 |
| Info and followers backing | `0x4A1BE0` | 9-slice 701-705, fill 706, bottom edge 559/562/560 | y 110 and 149, 100x64 |
| Commandee toggle, globe icon (tribe `+0x93D` bit 0x80, tribe_cmd 0x5F) | `0x4A1A30`, click `0x4A1680`, update `0x4A16F0` (live `+0x2A` = the flag) | frames 767 off / 785 on (wins over hover/held, `0x4A1F0B`) / 776 hovered or held while off; icon 875 off (large square) / 877 on (small square), +1 held | 6,122 24x18 |
| Shaman box | `0x49FE70` | frames 713, 722 hovered; inside (inset 2 / 3) fill `0x89C6F5` (black), `0x89C6F4` (white) while held, `0x89C700` while the shaman is in person state 25/29, life >= max life (`+0x6C`) - 225, and bit 0x4 of the drawn-frame counter `0x897981` (`main_3` 0x4A4710): a 4-on 4-off blink; then the live figure via `0x450E60` | 33,114 30x35 |
| "?" query button | `0x49D1D0`, click `0x49D150` | frames 1005 / 1014 / 996; glyph 105, or 106 when the screen is wider than 800 px | 64,114 13x12 |
| Shaman life bar (vertical) | `0x4A0050` | thin frame 1014-1021 (`0x5CA9E0`); inset 2: `0x89C6F5` (black), then `0x89C6F4` (white) from the bottom, height x life `+0x6E` / max `+0x6C` | 64,126 10x22 |
| Tribe colour buttons | `0x49D2A0` (single-player), `0x49D3E0` (multiplayer) | 9-slices: blue 879, red 906, yellow 933, green 960 (each +9 hover, +18 selected); pointer table `0x5CD270` | 78, y 114/126/138, 20x11 |
| Followers row: all, brave, warrior, firewarrior, preacher, spy | `0x4A0800` / `0x4A0510`, update `0x4A1170` | frames 1005 / 1014 / 996; figures 666 / 668 / 670 / 672 / 674 (+1 while pressed); counts as font text, see "Followers row"; the "all" cell holds a housing bar instead of a figure | y 153, x step 16, 15x36 |
| Mana bar | `0x49E8B0` | frame 1014-1021; inset 2 `0x89C6F5` (black), then 1 px lines every 2 px (`0x516810`); table `0x5CD2A8`, 6-byte records {cached x, x fraction /256, empty, filled}: {200, 0xAF, 0x82}, {256, 0xE1, 0xE7}, raw level-palette indices; flash (`0x89C66D` bit 1, blink `0x89798B` = 0) all lines `0x89C6F6`; none under `0x89D17C` bit 0x20 | 4,190 92x13 |
| Page parchment | `0x4A1720` | 712, tiled; frame 707-711 plus 559/562/560 | 0,204 100x277 |
| Spell tiles | `0x49DAF0`, frame pick `0x4A1DD0` | gold 9-slices: normal 821, pressed 839, hovered 830; grey set (normal 510, pressed 528, hovered 519) when the spell is held only through gifted charges, see "Spell tile states" | 31x43, x 2/34/66, rows step 44; single-player top row has 2 tiles at x 18/50 |
| Spell glyphs | `0x49DAF0`, via spell table `0x5A80E0` (stride 0x3E) | 354-371 dark (castable), 372-389 faded (no charge, or tile disabled), 390-407 bright (mouse button held on the tile); Shield 408-410, Bloodlust 411-413 | 28x25 |
| Charge pips | `0x49DAF0` | see "Charge pips" | 4x6, one per max charge |
| Charge progress bar under a tile | `0x49DAF0` | frame 1014-1021, palette fill | |

The first widget of the root list (tag 0x25, 6x287 at 97,194) has no draw, click, hover or update callback and no
text. Its only effect is the hit-test: while the pointer is on it, it is the hovered widget, so the pointer counts as
over the GUI (`0x684214`) and clicks are swallowed instead of reaching the 3D view. It covers the right edge of the
page area, 3 px past the panel's 100 px width. No code looks up tag 0x25.

Parts not visible on the Spells tab:
- Build tiles: frames 794 / 812 / 803.
- Chat panel frames: 487-500.
- Frames not yet placed: 557, 565, 573, 581, 591, 599, 607.

## Spell tile states
Each frame, the tile's update callback (`0x49E800`) asks `0x4C3110` for the state of the spell in its slot. The
answer goes in widget `+0x5A`:

| State | Condition | Look |
|---|---|---|
| 0 | not learned, no charge | empty slot, unless the spell is discoverable (`0x4C31E0`, mask `0x96AA82`): then state 4 |
| 1 | learned, no charge | gold tile, faded glyph (372+) |
| 3 | at least one charge, learned or not | tile with dark glyph (354+) |
| 4 | discoverable | the "?" 1056 over a gold frame, both translucent: the update callback leaves the widget disabled (`+0x8` = 0) and `0x49E505` sets blend flag 8 for the glyph too |

- **Learned** means the spell's bit is set in the per-player learned mask `0x96070A` (stride 0x38). That is the
  permanent knowledge.
- **Gifted charges** are the high nibble of the per-spell charge byte. A spell can hold charges without being learned:
  a totem's one-shot gift.
- **Grey tile:** the draw routine picks the grey frame set when the slot holds a spell (`+0x4F`), is not "?", and the
  learned bit is clear (`0x49DDAA`). So a grey tile is a spell held only through gifted charges, as opposed to one
  known for good. Not yet seen live.
- **Computer-player branch:** when `0x89D17C` bit 0x20 is set, the state is 3 if the spell has a charge and the CP
  max-charges table allows it, else 0.
- **`+0x57`:** the tooltip text id, from the spell table `+0x16` (814-833, "Blast: {}select. |}toggle on/off.") or,
  under the same flag, `+0x18` (set only for Erode 969, Flatten 970, Land Bridge 971, without the toggle part, 0
  for the others); 834 "This spell is not available yet." for a "?". The Build buttons use 900 for theirs.

## Charge pips
One pip per max charge (`0x4C2D50`). Their x positions come from a row table built at run time (`0x98DB0B` + max*5).
For pip i (from 0):

| Case | Sprite |
|---|---|
| i < charges (low nibble), and i < gifted charges (high nibble) or `0x89D17C` bit 0x20 | 65 (red) |
| i < charges, otherwise | 54 (blue) |
| i >= charges, grey tile | 66, or 67 while a mouse button is held on the tile |
| i >= charges, gold tile | 55, or 68 while a mouse button is held on the tile |

Charging progress and pause do not change the pips. Progress is the bar under the tile.

## Followers row
- **Update** (`0x4A1170`, shaman box and the five type cells): count = tribe `+0xA27`[type]. A count above 0 makes
  the cell visible and enabled. A count of 0 leaves it visible but disabled. The shaman box is hidden outright while
  tribe `+0x93F` bit 0x8 is set.
- **Why the empty cells look like parchment:** a disabled cell draws its 1005 frame with blend flag `0x5DA074` bit 8,
  which is translucent, and draws no figure or count. Over the parchment backing (706) only a faint outline is left.
  In the screenshot only braves exist, so only the "all" and brave cells are solid.
- **Count text:** `%02d` below 100, else `%03d`. It is centred, 10 px above the cell bottom. The font is
  `0x87CBD0`[n], loaded from `data\f00t<n>-0.dat` (file table at `0x5A3D70`, not the older `font*-0.dat` files):
  - n = 4 when the count is below 100 and the screen is at least 640x480: digits 6x10 ("1" is 2 px wide).
  - n = 6 otherwise: the same digits 4 px wide.
  - n + 1 (f00t5, f00t7) while the Commandee toggle (tribe `+0x93D` bit 0x80) is on: the same glyphs in a cyan
    tint. The counts then come from a second array, tribe `+0xA39`.
- **The two count arrays** are rebuilt every pass by `init_tribe_struct` (`0x4ECAC0`), 9 words by person type:
  - `+0xA27`: every person of the tribe, except wildmen and ghost-army units.
  - `+0xA39`: only for your own tribe, only while the Commandee toggle is on: the same persons, but only those within
    24 cells (squared distance 0x2400000, wrapping round the map, `0x450450`) of your camera focus (tribe
    `+0x24`/`+0x26`).
  - So with the toggle on, the row shows the followers near the view, and the picks are limited to the same 24 cells
    (`0x4518C0`). The followers page has the same pair of grids (`+0xAA5` and `+0xB11`).
  - No recolouring: the white and gold of the digits is in the font. The text colour byte `0x98489C` is set to 0.
- **"All" cell** (`0x4A0800`): the total is the sum of the five type counts, with the same font rule. It also draws a
  vertical housing bar (thin frame 1014-1021, inset 4 px). The bar is split at population / capacity into palette
  colours `0x89C6F4` and `0x89C6F7`. Capacity (`0x41B330`) is the huts times their per-type room, plus tribe `+0x921`,
  capped at 200. Population (`0x41B380`) is the type counts times a per-type weight, plus 1. When the tribe is full,
  the bar is one colour that blinks (`0x89C6F6` / `0x89C6F7`).

## Hover
`0x44B130` picks the topmost widget under the pointer and sets its `+0xC` (hovered). It then calls the widget's hover
callback. Frame pickers (`0x4A1DD0`) draw the pressed table while a mouse button is held on the widget, the hover
table while `+0xC` is set, and the normal table otherwise. When the widget is disabled (`+0x8` = 0), the global
sprite flag `0x5DA074` bit 8 draws it translucent.

Hover callbacks publish what is under the pointer to the rest of the game. The root panel's tick (`0x49D040`) clears
all three bytes every frame.

| Widget | Callback | Byte | Read by |
|---|---|---|---|
| Spell tile | `0x49E7D0` | `0x5CAE78` = hovered spell (only for a real, non-"?" spell) | `render_halo_shaman` (`0x475AB3`): the spell's range halo around the shaman in the 3D view. `draw_persons_and_buildings_globe` (`0x41D8AA`): its range circle on the minimap, in the tribe colour, radius from `0x4C2E30`, drawn by `0x41F370`. While a spell is armed (pointer mode `0x89C6E7` = 0xD) both draw the armed spell (`0x89CE81`) instead. Spells with flag bit 0x80 at spell table `+0x1B` get no halo. |
| Tribe colour button | `0x49D5F0` | `0x5CAE80` = that tribe (0xFF none) | cursor-context bit 0x2000 (`0x437010`); the armed-action check `0x4385DA` targets that tribe (the spy disguise picks its tribe this way); the mouse handler `0x4AA433` lets the click reach `process_cmd` instead of the panel swallowing it |
| Build button | `0x49DA20` | `0x5CAE74` = hovered building type | cursor-context bit 0x400000; `0x4385FC` makes it a pointer target; `0x4AA44E` passes the click through when `0x98E909` bit 4 is set |

The tribe colour buttons stand for the other tribes in tribe-index order, with your own tribe skipped. Their update
callback `0x49D630` hides a button whose tribe is not in play (`0x419480`).

**Alliances:** in multiplayer only, a left click on a colour button with Shift or Alt held queues tribe_cmd 0x49 for
that tribe (`0x49D540`). The command toggles the target's bit in your relation mask `0x9608B6`: set means allied. It is one-sided and announces "%s has allied with %s" or "%s has broken an alliance
with %s" (strings 292, 293). Details in `commands.tsv`.

The key test (`0x49D540`) reads two per-key tables indexed by DirectInput scan code, written by the keyboard
handler `0x4A9D90`: `0x984591` + code is set on press and cleared on release, `0x984691` + code is set on release and
cleared on press. A key counts as held when the first is set and the second is not. The bytes read are LShift 0x2A
(`0x9845BB`), RShift 0x36 (`0x9845C7`), LAlt 0x38 (`0x9845C9`) and RAlt 0xB8 (`0x984649`); the twins 0x100 higher
are their release flags.

## Tooltips and help
- **Text:** every string comes from the language file `language\lang%02d.dat`. It is UTF-16, the strings are
  separated by a 0 and numbered from 0, and string N is the text id N (runtime table `0x972BA8`). `{}` and `|}` in
  the strings stand for the left and right mouse buttons.
- **Panel ids:**
  - 753 Map, 754 / 755 / 756 Buildings / Spells / Follower panel, 758 Commandee Toggle, 759 Shaman, 761 "Total
    Followers (%d of %d)", 762-766 Braves, Warriors, Firewarriors, Preachers, Spies ("{}select one.
    Ctrl+{}select 5. Shift+{}select all."), 952 / 953 "%s Tribe Icon" / "%s's Tribe Icon" (single-player /
    multiplayer), 965 Context Sensitive Help, 966 Spell Charge Rate (mana bar), 968 "The health of the Shaman.".
  - Spells 814-833, see "Spell tile states".
- **When it shows** (`0x44D470`, called for the hovered widget): the pointer stays on the same widget for the
  measured frame rate in frames (about a second, at least 12). Then, if the widget has a text id and tooltips are on,
  the text is formatted by the widget's `+0x59`:
  - 0: as is.
  - 1: with the int `+0x63`.
  - 2: with the name of that tribe (colour buttons).
  - 3: with population - 1 and capacity - 1 (the "all" cell).
  A follower cell or shaman box with a count of 0 has no tooltip.
- **Where:** `render_land_ui_1` (`0x44A2F0`) draws the text at the pointer + (8, 20). It uses f00t3 when the screen is
  taller than 600 px, else f00t4. Tooltips are an option: options byte `0x895DA9` bit 0x8, applied at level start
  (`0x44CF70` on, `0x44CF80` off).
- **Help ids** (`+0x3F`): in query mode ("?" button), clicking a widget opens the Encyclopaedia at that id
  (`0x45ED10`). 1046 The Control Panel (the default), 1047 Map, 1049 Commandee Toggle, 1050 Shaman, 1051 Query Button,
  1052 Enemy Tribes Icons, 1053 Total Followers, 1054 / 1055 / 1056 Buildings / Spells / Followers Panel.

## Other pages
- **Build page:** list `0x5CC458`, page origin (0,204), 9 buttons of 46x52 at x 3/49, y 3 + 54·row (screen y 207 +
  54·row); no widget right of the last one. Reading order (left to right, top to bottom): hut 1, drum tower 4,
  warrior 7, temple 5, spy 6, firewarrior 8, boat hut 13, airship hut 15, type 17 (camp-fire picture; "guard" in
  `unit_types`). Each record's `+0x25` is its absolute idle sprite: 1028, 1029, 1030, 1032, 1033, 1031, 1034, 1035,
  1036 (the cursor's order, not the slot's; exe id = file entry, the frame corners 794-797 confirm it), +18 while
  pressed, +9 discoverable (gold, "?" 1055 over it), centred in the box (sizes 35-38 x 43-47 by building). Frame
  794 set (mid gold, raised) idle, 803 set (lighter fill, raised) hovered, 812 set (lighter, sunken) with the white
  picture while a button is held: a render from these rules matches in-game hover and press screenshots. Always visible, but a disabled button (unknown or discoverable) draws its frame with blend flag `0x5DA074`
  bit 8 and no frame shows on screen (screenshot: only parchment colours), while its pictures (gold 1037+k, "?")
  stay opaque. Hover `0x49DA20`, left click `0x49D9B0`,
  right click `0x49DA00`, both only when enabled.
- **Followers page:** see "Followers page" below.

## Followers page
Panel 4, widget list `0x5CC6F0`: 36 cells of 15x34, all kind 1, help id 1056 (the Encyclopaedia's "Followers
Panel" entry, which names the rows). Coordinates are relative to the page (0,204). Hovering the tab shows text 756
"Follower Panel: Shows your Followers and their tasks."; that is the text over the info strip in a screenshot
taken with the pointer on the tab.

- **Layout.** Six columns at x 0/16/32/48/64/80: the row's own icon cell, then brave, warrior, firewarrior,
  preacher, spy. They line up with the followers row above. There is no header row. Four rows at y 6/47/88/129,
  then a boat row at y 190 and a balloon row at y 231.
- **Rows** (text ids, English): 777-782 "Currently selected ...", 783-788 "Idle ...", 789-794 "Housed ...",
  795-800 "Busy ...", 801-806 "Total Boats Occupied" / "Boats With Braves" ..., 807-812 the same for balloons.
  The grid rows hold text "{}select. Ctrl+{}select 5. Shift+{}select all. |}zoom.". The Selected row's text is
  "{}deselect. Shift+{}deselect all. |}zoom.".
- **Cell slot** (`+0x63`): grid cells use type x 5 + row (row 0-3, type 0 for the icon column, else 2 brave,
  3 warrior, 6 firewarrior, 4 preacher, 5 spy). Vehicle cells use row x 8 + type (row 0 boat, 1 balloon).
- **Icon column** (draw `0x4A0200`, no update callback, so always on): frame 1005 / 1014 / 996 (same tables as the
  followers row), icon 639 / 641 / 643 / 645 (+1 while pressed) for Selected / Idle / Housed / Busy, and below
  it the row total, the sum over the five types. The same font rule as the followers row applies: f00t4 or f00t6
  by size, +1 (cyan) and the second grid under the Commandee toggle. A total of 0 draws no number.
- **Type cells** (update `0x4A11E0`, draw `0x4A0E70` through the shared cell drawer `0x4A0BF0`): always visible.
  They are enabled, and get their tooltip, only while the tribe has at least one of that type (`+0xA27`[type]).
  Otherwise they are translucent with no tooltip. Each draws its frame, then a figure centred in it: hfx 1084
  Selected, 1085 Idle, 1086 Housed, 1087 Busy (`0x21D8` / 8 + row + 1). On top goes the count, if not 0.
- **Vehicle rows** (update `0x4A14E0`, draw `0x4A1580`): the icon cell shows 653 (boat) or 647 (balloon), +1
  while pressed. The type cells show figure 655 (boat) or 1088 (balloon). A whole row is visible only while the
  local tribe's `+0x941` bit 0x100 (boats) or 0x200 (balloons) is set. No setter was found by static search: no
  direct write to `+0x941` sets either bit. The "all" cell is always enabled. The type cells are enabled while the
  tribe has that type. A count of 0 shows no tooltip.
- **The grids.** These are rebuilt every pass by `init_tribe_struct` (`0x4ECAC0`), for the local tribe only:
  - `+0xAA5`: 9 types x 6 words. For each person: word [type][category]++, where category comes from `0x4513E0`
    (below). Then, if the person is selected (`+0x7A` bit 0x80), word [type][1]++. The page shows words 1-4.
  - `+0xB11`: the same, but only for persons within 24 cells of the camera focus. Read while the Commandee toggle
    is on.
  - Vehicles: `+0xBD7` (boats) and `+0xBFB` (balloons), 9 words each, plus `+0xBE9` / `+0xC0D` within 24 cells.
    For each vehicle the local tribe owns (`+0xA1`) that has passengers (`+0x9E`): word 0++, and word [t]++ for
    each person type t with at least one passenger aboard. So the cells count **vehicles**, not people. Boat or
    balloon is vehicle type table `0x5A794D` bit 1. Passenger slots are `+0x7A`.., their count is `0x5A7940`[type].
- **Row category** (`0x4513E0(person)`): 1 Selected, 2 Idle, 3 Housed, 4 Busy, 5 aboard a vehicle, 0 counted in
  no row. The rules, in order:
  - Aboard a vehicle (`+0x9F` set): 5, except that a state whose table byte is 1 stays 1.
  - State 10 (carrying out an order): byte 0 of the order-kind record (`0x5A7DB8` + kind x 22) for the current
    order kind `+0xA7`. All real kinds 3-34 give 4 (Busy), except 12, 18, 20 and 24, which give 0.
  - State 21 with `+0xE` bit 0x80 (inside a building): byte `+0x32` of the building type record (`0x5A7228`,
    stride 0x4C) for the building on the person's cell. Huts 1-3: 3 (Housed). Wall/gate 10-12: 3. Tower, temple,
    spy, warrior, firewarrior and reconversion huts (4-9), boat and balloon huts (13-16), library and prison
    (18-19): 4 (Busy). Guard post 17: 0. State 21 otherwise falls to the table below (3).
  - Every other state: byte 0 of the person-state record `0x5A6F78` + state x 5.
    - 2 Idle: states 1, 4, 13, 17, 18, 19, 24, 26, 30, 33, 41.
    - 4 Busy: states 10, 20, 23, 25, 29, 31, 35, 36, 38, 39, 40, 43.
    - 3 Housed: state 21.
    - 1: states 11, 12, 14 (see open point).
    - 0: the rest (0, 2, 3, 5-9, 15, 16, 22, 27, 28, 32, 34, 37, 42, 44).
  - Then a preacher (type 4) outside any building, without `+0x76` bit 0x40, whose live order is kind 17, 31 or
    32 (`0x4DF0E0`, state 10 or 33) counts as 2 (Idle).
  - **Open:** category 1 is the Selected word. Persons in states 11/12/14 therefore add to the Selected row's count
    even when not selected. A selected one in those states counts twice. Not checked live.
- **Left click** (`0x4A1240`, grid; ignored while `0x89C6C1` == 2). It calls `0x450F30(variant, 0, type,
  row + 1)`. The command carries type << 16 | row + 1 and the camera cell.
  - Plain: tribe_cmd 0x7D (one).
  - Ctrl (scan 0x1D / 0x9D): 0x72 (five).
  - Shift: 0x55 for a type cell, 0x54 for the icon column (all types).
  - In 0x7D and 0x72 a nonzero row sends the pick to `0x4518C0(tribe, type, row, cell, 0, 0)`: the nearest
    person (to the camera cell, within 24 cells under the Commandee toggle) of that type and category. Row 1
    instead takes the nearest *selected* one. 0x7D then toggles that person: a selected one is deselected,
    which gives the Selected row's "click = deselect".
  - 0x54 / 0x55 walk every person of the tribe (0x55: of that type) and select each one of that category,
    within the Commandee range, that `can_select(unit, 1)` accepts. Passengers of a picked person's vehicle come
    along. With row 1 they deselect every selected one instead.
- **Right click** (`0x4A1340`): `0x4DE810(type, row + 1, shift held)`. The camera jumps to the next person of
  that type and row after the last one it showed, in `person_units` order, wrapping round, with a `0x4518C0`
  fallback ("zoom to and cycle through"). What Shift changes is unread.
- **Vehicle rows:** left click `0x4A13C0` calls `0x451080(variant, 0, 1 boat / 3 balloon, type)`. Plain gives
  tribe_cmd 0x81, Shift 0x7F, Ctrl 0x80. The handlers are not read; 0x80 and 0x81 share a case. Right click
  `0x4A14B0` calls `0x4DEB40(1 or 3, type)`, not read.

## Corrections to the open-populous sprite notes
`open-populous` `docs/specs/sprites.md` has three things wrong or missing:
- The panel's spell icons are the 354-407 groups, not 1057-1074. Those are only used by the discovery cinematic and
  the reward icons.
- 879-1022 are the pieces of the coloured and gold button 9-slices.
- 701-874 are the panel and tile 9-slice pieces.

## Not the in-game panel
`data\plspanel.spr` belongs to the star-map screen (loader `0x47E3E0`). `plsspace.spr` and `EDIT0-0.DAT` are not
used by the in-game panel either.

## Other UI sprites near the panel's range
- 1450-1462: the info/message window frame (`draw_hfx_sprites`, `0x523D40`). Corners 1450-1453; top and bottom edges
  alternate 1454/1455 and 1456/1457; left and right edges 1458/1459 and 1460/1461; 1462 sets the tile size.
- 1594-1614: inline pictures in the Encyclopaedia and info-window text (table `0x59BDC0`, read by `0x425400`).
  1603-1614 are a 12-step bar.
- 1023-1025 and 1463-1465: no user found, either as a sprite offset from the bank base `0x59DF14` or as a value in a
  data table. The 1023-1025 values in `0x59D7F4` are Encyclopaedia entry ids, not sprites.

## Open
- **Minimap contents:** see `docs/minimap.md`.

## Spell tile order and tooltip names (2026-12-08)
- Spell tiles show an order array (`0x9FCFE0`, built by `0x4C2FE0`): entry 0 is the hidden spell set by `0x4C2FC0`
  (a discovered Bloodlust/Armageddon/Teleport), else 0; entries 1.. are every spell whose record `+0` is not 0,
  bubble-sorted by cost (`+4`) ascending. Not the learned mask. The single-player page has slots 0-16, multiplayer
  0-17, so Armageddon (cost 999999, entry 18) shows only through entry 0. Open: with the shipped costs entry 17 is
  Volcano, also off the single-player page - needs a live dump.
- Colour-button tooltip: text 952 with the tribe name at `0x8A035C + 34*tribe` (the n-th tribe skipping the local
  one); single player fills them with 287 Player, 296 Dakini, 298 Chumara, 297 Matak (`0x42BF20`), multiplayer
  with the players' names.

