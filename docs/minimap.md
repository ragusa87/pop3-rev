# Minimap and planet view

The game has two map views, drawn by separate code:
- **Panel minimap:** a flat 2D map in the round window at the top of the side panel (`docs/panel.md`, widget kind 2
  at 0,0 100x96).
- **Planet view:** the full-screen 3D globe, opened by right-clicking the minimap (draw mode 2, `0x89C6C1` == 2).
  The icons, the fight marker and the watchtower discs live here.

Everything here is static analysis; nothing is checked live yet. Function rows are in `functions.tsv`.

## Panel minimap

### Image
- **Not a sphere.** It is a top-down image of the whole 128x128 map, shown in a round window. Clicks are hit-tested
  against a circle.
- **Base image** (`0x4206E0`, buffer `0x64F474`): one byte per widget pixel. Each pixel takes the nearest map cell
  (`x = col*256/w`, `z = row*256/h`, rows stored bottom-up). The colour comes from `bigf0`:
  - Sea point (cell `+0xA` == 0): `bigf0[(height+120)*256 + 64]`, a flat sea colour.
  - Land: `bigf0[min(height+140, 0x47F)*256 + light]`, where light is the cell's slope/sun byte `+0xD`
    (recomputed by `0x4BDD40`).
  - No displacement noise and no cliff texture, unlike the 3D terrain.
  - With fog on (`level_flags` `0x895DA8` bit 0x4), unexplored cells (cell flag 0x8 clear) are drawn in near-black
    (`0x89C6F5`).
- **When the base image is rebuilt:** only when the dirty bit (`0x64F470` bit 0x2, set by `0x4206D0`) is set. That
  happens on level load, on any height change (`notify_area_bitmask` `0x44F2F0`), and on exploration (`reveal` ->
  `0x4BDD40`, only when `0x5D45A8` == 3).
- **Every frame:**
  - `0x420100` copies the base image into a 256x256 work texture, wrapped so the camera focus is at the centre.
  - `0x4202D0` draws the dots into that texture and uploads it. The texture is the smallest power of two above the
    widget's pixel size: 128 at 640x480 (`init_minimap` `0x4B64E0`).
  - `set_texture_minimap` (`0x41FCE0`) draws one textured quad. Its UVs are the widget's corners turned by the camera
    yaw and scaled by 5/6:
    - `u = ((dx·cos a + dy·sin a)·5/6 + w/2)/T`
    - `v = ((−dx·sin a + dy·cos a)·5/6 + h/2)/T`
    - `a = 0x7FF − yaw` (tribe `+0x32`; 2048 steps per turn)
  - So the map is centred on the camera focus, turns with the camera, and is magnified 1.2x: about 107 of the 128
    cells span the widget. There is no zoom control.

### Dots (`0x4202D0`)
One pass over the global thing list `0x890324`. Each dot is placed by its cell relative to the camera cell, so dots
scroll and turn with the map. With fog on, things on unexplored cells are skipped. By class:

| Thing | Mark |
|---|---|
| Wildman | 1 px, palette 0xBF |
| Tribe person | 2x2 px, tribe colour byte 1 (`0x5A89C8` + tribe·5 + 1); skipped when `+0x13` bit 0x40 is set |
| Shaman | filled disc (hfx 1500+size, size 3, or 2 at low detail) in tribe colour, ringed in near-black |
| Building | 2x2 px, tribe colour byte 2 |
| Discovery (general type 2) | 1 px near-black |
| Fight (controller type 8) | hfx 59 (crossed swords), centred, blinking (`0x89D184` bit 0x4) |
| Anything else (vehicles, trees, scenery, effects) | nothing |

- **Enemy dots** are always drawn, except when `level_flags_2` bit 0x100 (persons) or 0x200 (buildings) is set.
  Then an enemy thing needs `0x4F1370`: its cell must lie in one of your towers' sight discs or in your settlement
  area. Both bits are probably debug-menu items; their names are not identified.
- **No icons on the panel minimap:** apart from the fight swords and the shaman's disc, everything is a coloured
  pixel.

### View marker (`0x523560`)
At the widget centre (the camera focus):
- a 32-segment circle outline of radius w/16+2 px (about 8 px) in your tribe colour;
- a filled white triangle with its tip at r+4 and its base at radius r, angles A±0x50.

The triangle's angle uses the same yaw term as the map, so it looks fixed relative to the map. Which screen direction
it shows is still to be checked live.

While a spell tile is hovered or a spell is armed, a pulsing range circle is drawn around the shaman. Strictly,
that circle belongs to the planet view's draw (`0x41D8AA`, see below), not this pass.

### Clicks
- **Left click** (`0x451150`), only inside the circle of radius min(w,h)/2 − 2:
  - The pixel offset from the centre is scaled by 0.83 and turned by the yaw.
  - The target is the camera cell + 2 × that offset.
  - It posts command 0x4D. `0x43DE90` then plays sound 0xDE and moves the camera there instantly (`0x417CA0`),
    keeping the yaw.
  - The pointer is put back at the widget centre (`0x49D010`).
- **Hold and move:** after 5 frames held, the GUI repeats the click every frame. With the pointer recentred each
  time, this drags the view.
- **Right click** (`0x418890`, shared with `process_cmd`):
  - It first cancels an armed action: mode 9 sends command 0x6C, mode 7 drops building placement.
  - It then starts transition 0xB (`0x418950`), which zooms out to the planet view.
  - A right click in the planet view goes back.
  - It is blocked while `0x895DA8` bit 0x8 is set (meaning unknown).

The info-strip globe toggle (tribe `+0x93D` bit 0x80) does not change the minimap. It limits the followers-panel
unit picks to 24 cells around the camera (`0x4518C0`, medium confidence).

## Planet view (full-screen globe)
`draw_globe` (`0x41CEE0`): stars (`0x42EDB0`), the sphere mesh (`0x42EA10`), then the things.
- `0x41EBF0` empties 10 per-frame buckets.
- `draw_persons_and_buildings_globe` (`0x41D730`) fills them: tower discs and the spell ring, then a walk over the
  cells round the globe centre, then icons from the thing list.
- `draw_polygons_globe` (`0x41E5B0`) draws the buckets.

### What is drawn
- **People: shapes, not icons** (`0x41F680`). The fill is tribe shade 0 (wildmen dark grey, spies by the spy colour
  rules), with a near-black outline:
  - wildman, brave: 5 px disc + ring (hfx 1503/1522)
  - warrior: diamond
  - preacher: plus sign
  - spy: upward triangle
  - firewarrior: 9x9 square
  - shaman: 7 px disc
  - Angel of Death: 11 px disc
  - Your own ghost-army units (`+0x11` bit 0x8) are drawn translucent.
- **Buildings:** every footprint cell is coloured in the owner's shade 2 (`0x41EDB0`). A finished building
  (state 2) with a footprint cell drawn this frame also gets an icon:
  - **Huts:** hfx 134 / 138 / 143 plus the occupant count, but only for your own huts. Enemy huts always show the
    empty icon.
  - **Drum tower:** 120 when empty, else by the last garrison slot: brave 163, warrior 116, preacher 118, spy 119,
    firewarrior 117, shaman 133. This corrects `sprites.md`, which calls 116-119 "training huts".
  - **Other buildings:** temple 166, spy hut 167, warrior hut 164, firewarrior hut 165, boat hut 168, airship hut
    169, camp fire 1083, vault 121, prison 149, anything else 1076.
- **Vehicles:** icons only. Boats are 125 + tribe, balloons 129 + tribe.
- **Scenery:**
  - Trees and wood piles: a black triangle under a green one.
  - Reincarnation pillar: a grey disc with two tribe-colour rings.
  - Prayer heads: stone totem or winged-death totem 123, stone head 124, totem pole 122. hfx 150 is not used.
- **Creatures:** a small square. **Effects:** a ring (type 2), their own current sprite (types 3, 4 and 10), or six
  black squares (type 0x1B).
- **Never drawn:** discoveries, shots, spells, shapes.
- **Sizes:** icons are full size within 1/√2 of the globe radius (0.4 × screen height), then shrink to half size at
  the rim. At a render width of 320 or less, people, trees, creatures and type-0x1B effects become single pixels.

### Fight marker
- It is the Fight controller itself (class 10 type 8, made by `start_fight` at the target, tribe 0xFF). Its init
  (`0x5185D0`) flags it hidden, and that flag routes it to the marker bucket.
- It shows as hfx 59, bottom-centred, and follows the fight's centre person.
- It blinks 4 turns on, 4 off (class_counter bit 0x4).
- It lasts exactly as long as the fight. There is one marker per fight, with no merging by area; late joiners enter
  an existing fight. Pre-fights are not shown.
- It ignores the visibility test, so it shows through fog and for every tribe.
- The panel minimap shows the same swords (see above).

### Watchtower perimeter
- **Your own towers:** a filled 32-triangle disc (probably translucent) in shade 2 (`0x41F160`).
  - Radius = `tower_detection_radius` × 512 world units. This is the same radius as the sentry scan (`0x40BD20`) and
    the coverage map (`0x502090`): the occupant's DT_RADIUS (brave 4, warrior 7, preacher 5, spy 5, firewarrior 8,
    shaman 3 cells) plus a height bonus, or 2 cells when the tower is empty.
  - On top, a solid circle outline (`0x41F370`) for the occupant in garrison slot 0, in shade 0: a preacher's 0x500
    (2.5 cells), or a firewarrior's range × 256 (11 cells, or 15 at a tower door).
- **Enemy towers** (`0x41EFB0`): a fixed 2-cell disc in the owner's colour, whatever the garrison, once the cell is
  explored.
- **Spell range:** a pulsing outline (alpha 64-192) round your shaman, radius from `0x4C2E30`, for the hovered
  (`0x5CAE78`) or armed spell, unless its flag byte has bit 0x80.

### Visibility (`can_show_unit_icon` `0x4F1280`)
- Your own things are always shown.
- For any other tribe, allies included:
  - hidden on unexplored cells while fog is on (cell flag 0x8, global for the local player);
  - hidden inside the sight disc of that tribe's spy-garrisoned towers (cell `+0xF` bit 1<<tribe). A spy in a tower
    hides its own side from other players' globes (medium confidence);
  - a person riding a vehicle that carries a spy is hidden.
- The Angel of Death and fight markers ignore all of this.
- Building icons need a drawn footprint cell, so spy towers hide buildings too. Vehicles escape that rule.

### Cell overlays
- Cell flag 0x80 is drawn in the viewer's colour, blinking light grey when 0x100 is also set. The meaning of both
  flags is unknown.
- Cell flag 0x400 colours the owner of the thing on that cell.
- No selection highlight, flags or discovery markers are drawn.

## Open
- Which direction the minimap's white triangle shows (live check).
- Placement of the minimap quad and corner sampling at 45° (`0x42FE70`/`0x509B10`).
- Unknown flags: `0x5D45A8` == 3, `0x895DA8` bit 0x8, `level_flags_2` bits 0x100/0x200, cell flags 0x80/0x100/0x400,
  person `+0xC` bit 0x800000, icon skip `+0x13` bit 0x40.
- Whether the tower disc is really translucent.
- The planet view's own sphere projection and camera (`0x42EA10`, `0x418950` transition states).
