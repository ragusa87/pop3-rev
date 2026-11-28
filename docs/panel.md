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
  - 7: an alternative 9-slot spells page. Nothing found opens it.
- **Widget definitions** are 66-byte records. `open_panel` (`0x44C650`) takes one of 10 instance slots (`0x68425E`,
  62 bytes each). `0x44CA80` turns each definition into a live 0x71-byte widget in the pool at `0x68452C`.
  - Definition fields:
    - `+4` kind: 0 decoration, 1 plain, 2 minimap, 3 toggle, 5 radio tab, 9 end of list.
    - `+C` starts on.
    - `+D` / `+11` / `+15` left-click / right-click / hover callbacks.
    - `+19/+1B` draw x,y; `+1D/+1F` hit x,y; `+21/+23` w,h.
    - `+25` sprite id, `+29` draw callback, `+2D` text id, `+2F` sub-panel id, `+33` draw parameter (often a 9-slice
      table), `+37` slot or type, `+3B` per-frame update, `+3F` help id.
    - `+41` flags: 1 single-player only, 2 multiplayer only, 8 disabled.
  - The live widget keeps its rect as 16.16 fractions of the screen (x/640, y/480), converted back to pixels by
    `0x44A1F0` and `0x44A210`. The panel therefore scales with resolution, with x and y scaled separately. Its width is
    100/640 of the screen.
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
| Tabs: Build / Spells / Followers | `0x4A18C0` | body 9-slices 740 / 749 / 758; icons 676 / 678 / 680, +1 when hovered | x 0/32/64, y 86, 34x27 |
| Info and followers backing | `0x4A1BE0` | 9-slice 701-705, fill 706, bottom edge 559/562/560 | y 110 and 149, 100x64 |
| Globe toggle (tribe `+0x93D` bit 0x80, tribe_cmd 0x5F) | `0x4A1A30`, click `0x4A1680` | frames 767 / 776 / 785; icon 875-878 | 6,122 24x18 |
| Shaman box | `0x49FE70` | frames 713 / 722; live figure via `0x450E60` | 33,114 30x35 |
| "?" query button | `0x49D1D0`, click `0x49D150` | frames 1005 / 1014 / 996; glyph 105, or 106 when the screen is wider than 800 px | 64,114 13x12 |
| Shaman life bar (vertical) | `0x4A0050` | thin frame 1014-1021, palette fill | 64,126 10x22 |
| Tribe colour buttons | `0x49D2A0` (single-player), `0x49D3E0` (multiplayer) | 9-slices: blue 879, red 906, yellow 933, green 960 (each +9 hover, +18 selected); pointer table `0x5CD270` | 78, y 114/126/138, 20x11 |
| Followers row (all + 5 types) | `0x4A0800` / `0x4A0510` | frames 1005 / 1014 / 996; figures 666-675 (+1 hover); counts drawn as font text `%02d`/`%03d` | y 153, x step 16, 15x36 |
| Mana bar | `0x49E8B0` | frame 1014-1021; 1 px stripes every 2 px, palette 0x82 / 0xE7 (table `0x5CD2A8`) | 4,190 92x13 |
| Page parchment | `0x4A1720` | 712, tiled; frame 707-711 plus 559/562/560 | 0,204 100x277 |
| Spell tiles | `0x49DAF0`, frame pick `0x4A1DD0` | gold 9-slices: normal 821, pressed 839, hovered 830; grey set (normal 510, pressed 528, hovered 519) when the spell is held only through gifted charges, see "Spell tile states" | 31x43, x 2/34/66, rows step 44; single-player top row has 2 tiles at x 18/50 |
| Spell glyphs | `0x49DAF0`, via spell table `0x5A80E0` (stride 0x3E) | 354-371 dark (castable), 372-389 faded (no charge), 390-407 bright; Shield 408-410, Bloodlust 411-413 | 28x25 |
| Charge pips | `0x49DAF0` | 54 charge held, 55 empty; 65 replaces 54 under `0x89D17C & 0x20`; 66-68 other states | 4x6, one per max charge |
| Charge progress bar under a tile | `0x49DAF0` | frame 1014-1021, palette fill | |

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
| 4 | discoverable | the "?" |

- **Learned** means the spell's bit is set in the per-player learned mask `0x96070A` (stride 0x38). That is the
  permanent knowledge.
- **Gifted charges** are the high nibble of the per-spell charge byte. A spell can hold charges without being learned:
  a totem's one-shot gift.
- **Grey tile:** the draw routine picks the grey frame set when the slot holds a spell (`+0x4F`), is not "?", and the
  learned bit is clear (`0x49DDAA`). So a grey tile is a spell held only through gifted charges, as opposed to one
  known for good. Not yet seen live.
- **Computer-player branch:** when `0x89D17C` bit 0x20 is set, the state is 3 if the spell has a charge and the CP
  max-charges table allows it, else 0.
- **`+0x57`:** a word from the spell table, `+0x16` or `+0x18` depending on the same flag; 834 for a "?". Probably
  the tooltip string id (the Build buttons use 900 for their "?").

## Hover
`0x44B130` picks the topmost widget under the pointer and sets its `+0xC` (hovered). It then calls the widget's hover
callback. Frame pickers (`0x4A1DD0`) draw the pressed table while a mouse button is held on the widget, the hover
table while `+0xC` is set, and the normal table otherwise. When the widget is disabled (`+0x8` = 0), the global
sprite flag `0x5DA074` bit 8 darkens it.

Hover callbacks publish what is under the pointer to the rest of the game. The root panel's tick (`0x49D040`) clears
all three bytes every frame.

| Widget | Callback | Byte | Read by |
|---|---|---|---|
| Spell tile | `0x49E7D0` | `0x5CAE78` = hovered spell (only for a real, non-"?" spell) | `render_halo_shaman` (`0x475AB3`): the spell's range halo around the shaman in the 3D view. `draw_persons_and_buildings_globe` (`0x41D8AA`): its range circle on the minimap, in the tribe colour, radius from `0x4C2E30`, drawn by `0x41F370`. While a spell is armed (pointer mode `0x89C6E7` = 0xD) both draw the armed spell (`0x89CE81`) instead. Spells with flag bit 0x80 at spell table `+0x1B` get no halo. |
| Tribe colour button | `0x49D5F0` | `0x5CAE80` = that tribe (0xFF none) | cursor-context bit 0x2000 (`0x437010`); the armed-action check `0x4385DA` targets that tribe (the spy disguise picks its tribe this way); the mouse handler `0x4AA433` lets the click reach `process_cmd` instead of the panel swallowing it |
| Build button | `0x49DA20` | `0x5CAE74` = hovered building type | cursor-context bit 0x400000; `0x4385FC` makes it a pointer target; `0x4AA44E` passes the click through when `0x98E909` bit 4 is set |

The tribe colour buttons stand for the other tribes in tribe-index order, with your own tribe skipped. Their update
callback `0x49D630` hides a button whose tribe is not in play (`0x419480`).

## Other pages
- **Build page:** list `0x5CC458`, 9 buttons of 46x52 at x 3/49, y 3 + 54·row. Reading order (left to right, top to bottom): hut 1,
  drum tower 4, warrior 7, temple 5, spy 6, firewarrior 8, boat hut 13, airship hut 15, guard post 17 (building type
  ids; sprites 1028, 1029, 1030, 1032, 1033, 1031, 1034, 1035, 1036). Hover `0x49DA20`, left click `0x49D9B0`, right click `0x49DA00`.
- **Followers page:** list `0x5CC6F0`.
  - A 6x4 grid of 15x34 cells. Column 0 holds the row icons 639/641/643/645, drawn by `0x4A0200`. The cells hold
    counts, drawn by `0x4A0E70`.
  - Two more rows at y 190 and 231 (draw `0x4A1580`): first icon 653 (boat), then 647.
  - Clicks: `0x4A1240`/`0x4A1340` for the grid, `0x4A13C0`/`0x4A14B0` for the bottom rows.

## Corrections to the open-populous sprite notes
`open-populous` `docs/specs/sprites.md` has three things wrong or missing:
- The panel's spell icons are the 354-407 groups, not 1057-1074. Those are only used by the discovery cinematic and
  the reward icons.
- 879-1022 are the pieces of the coloured and gold button 9-slices.
- 701-874 are the panel and tile 9-slice pieces.

## Not the in-game panel
`data\plspanel.spr` belongs to the star-map screen (loader `0x47E3E0`). `plsspace.spr` and `EDIT0-0.DAT` are not
used by the in-game panel either.

## Open
- **Count digits:** which font file draws them (runtime font table `0x87CBD0[4..7]`, probably `font4..7-0.dat`), and
  how they are recoloured.
- **Followers cells:** in the screenshot they look like parchment, not flat gold 1005. One draw condition is unread.
- **Charge pips:** how each pip's sprite is chosen from its state.
- **Unread flags:** widget flags `+0x59` / `+0x14`, and what tribe_cmd 0x49 does from the multiplayer colour buttons.
- **Panel 7:** what opens it.
- **Strip at (97,194):** a 6x287 strip that nothing draws.
- **Unused sprites:** 1023-1025, 1450-1465 and 1603-1614 look like UI pieces, but nothing on this panel draws them.
- **Minimap contents:** in `trace-backlog.md`, "Minimap (aerial view) rendering".
