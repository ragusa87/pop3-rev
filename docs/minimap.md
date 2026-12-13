# Minimap and planet view

The game has two map views, drawn by separate code:
- **Panel minimap:** a flat 2D map in the round window at the top of the side panel (`docs/panel.md`, widget kind 2
  at 0,0 100x96).
- **Planet view:** the full-screen 3D globe, opened by right-clicking the minimap or pressing Enter (draw mode 2, `0x89C6C1` == 2).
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
  `0x4BDD40`, only when the landscape mode `0x5D45A8` is 3).
- **Landscape mode `0x5D45A8`:** 3 is normal play (`0x4BD230`, per-cell texture cache allocated). 2 is set while the
  debug item "Island Level" is on, or for level number 0x36 (`0x4BD170`, no texture cache). 1 is set when leaving the
  game view (`0x4BD440`). So in normal play exploration always refreshes the image.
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
  - The quad's corners are screen (0,0) to (w,h); the rect's x/y are ignored, which works because the widget sits at
    the screen's top-left. Texture address mode is WRAP, point filtering, opaque (flags 0xA0).
  - **Corners at 45°:** the image fills only the top-left w x h of the T x T texture. At 45° the corners sample about
    0.09w outside the image on each side; WRAP lands in the unused part of the texture, not on the far edge of the
    map, so the corners show undefined texels. Inside the click circle every sample stays inside the image at any
    angle, so the round frame hides this as long as its corners are opaque.

### Dots (`0x4202D0`)
One pass over the global thing list `0x890324`. Each dot is placed by its cell relative to the camera cell, so dots
scroll and turn with the map. With fog on, things on unexplored cells are skipped. By class:

| Thing | Mark |
|---|---|
| Wildman | 1 px, palette 0xBF |
| Tribe person | 2x2 px, tribe colour byte 1 (`0x5A89C8` + tribe·5 + 1); skipped when `+0x13` bit 0x40 is set (a trigger target) |
| Shaman | filled disc (hfx 1500+size, size 3, or 2 at low detail) in tribe colour, ringed in near-black |
| Building | 2x2 px, tribe colour byte 2 |
| Discovery (general type 2) | 1 px near-black |
| Fight (controller type 8) | hfx 59 (crossed swords), centred, blinking (`0x89D184` bit 0x4) |
| Anything else (vehicles, trees, scenery, effects) | nothing |

- **Enemy dots** are always drawn, except when `level_flags_2` bit 0x100 (persons) or 0x200 (buildings) is set.
  Then an enemy thing needs `0x4F1370`: its cell must lie in one of your towers' sight discs or in your settlement
  area. Both bits are debug-menu items, "Plan View Hide Enemy People" (0x100) and "Plan View Hide Enemy
  Buildings" (0x200), names read from `LANGUAGE/lang00.dat`. Only the menu sets them: off in normal play.
- **Trigger targets:** `+0x13` bit 0x40 marks a thing listed by a trigger (scenery 6/6). It is set at level load
  (`load_level2`) and never cleared. Those flagged things are dormant templates. When the trigger fires
  (`0x4FB270`, loop at `0x4FBAB3`), it creates a new thing of the same class, type and tribe at the template's
  position (`alloc_unit`, fields copied by `0x4EDE10`). The copy has no flag, so released units do get dots.
  Confirmed live by the user.
- **Placement** (base-image pixels, before the quad's 5/6 magnification): bytes `tx = (pos.x >> 8) & 0xFE`,
  `tz = (pos.z >> 8) & 0xFE` (2 per cell), camera bytes from the player tribe `+0x24/+0x26` the same way;
  `px = ((tx - cx + 0x80) & 0xFF) * w >> 8`, `py = h - (((tz - cz + 0x80 + 6) & 0xFF) * h >> 8)`, with `w, h` the
  widget's pixel size from `0x44B770`. 2x2 marks are four `0x527D10` plots (one pixel each, renderer vtable) at
  (px, py), (px+1, py+1), (px+1, py), (px, py+1). The shaman disc is `0x5255B0` filled (size `(2 >> detail
  0x89C67D) + 1`), then a ring of the same size in `0x89C6F5`. The `+6` (3 cells toward +z) is only in the marks:
  the base-image copy `0x420100` has none; whether the base rows are offset to match is unchecked.
- Fog skip: with `0x895DA8` bit 0x4 on, a thing on a cell without bit 0x8 (`0x8A03E4` cell flags, explored) gets
  no mark. The enemy-hiding debug bits are read from `0x895DA5` bits 0x1 / 0x2 (`level_flags_2` 0x100 / 0x200).
- **No icons on the panel minimap:** apart from the fight swords and the shaman's disc, everything is a coloured
  pixel.

### View marker (`0x523560`)
At the widget centre (the camera focus):
- a 32-segment circle outline of radius w/16+2 px (about 8 px) in your tribe colour;
- a filled white triangle with its tip at r+4 and its base at radius r, angles A±0x50.

The triangle is a north needle, not a view-direction arrow:
- Its tip is at screen direction (right, up) = (−sin yaw, cos yaw).
- The map is drawn forward-up: screen up on the minimap is world (sin yaw, cos yaw), the camera's forward direction
  (the click mapping and the texture rotation agree, and `0x4E6A70` moves the camera forward along it).
- So the tip always points to world +z. It points straight up only at yaw 0, and turns the other way as the camera
  turns. Static reading; a live check would confirm the forward sign.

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
  - Pressed in the planet view, it zooms back in. Enter (ui_cmd 0x15) does the same as this right click.
  - It is blocked while `level_flags` bit 0x8 is set: the debug-menu item "Island Level", which also turns the
    sea off and switches the landscape to mode 2. Off in normal play.

The info-strip globe toggle (tribe `+0x93D` bit 0x80) does not change the minimap. It limits the followers-panel
unit picks to 24 cells around the camera (`0x4518C0`, medium confidence).

## Planet view (full-screen globe)
`draw_globe` (`0x41CEE0`): stars (`0x42EDB0`), the sphere mesh (`0x42EA10`), then the things.
- `0x41EBF0` empties 10 per-frame buckets.
- `draw_persons_and_buildings_globe` (`0x41D730`) fills them: tower discs and the spell ring, then a walk over the
  cells round the globe centre, then icons from the thing list.
- `draw_polygons_globe` (`0x41E5B0`) draws the buckets.

### Sphere and projection
- **Disc:** centre x = `0x59CD7C` + (W − `0x59CD7C`)/2, y = H/2; radius R = 0.4·H. There is no zoom.
- **Map position to screen** (`0x42DAE0`, used by the mesh and by every icon, disc and ring). Height is ignored.
  - d = map offset from the globe centre in cells, taken as signed 16-bit, so the map wraps.
  - screen = centre + d·80R/(|d|² + 1600), then y is flipped.
  - This is the flat map wrapped onto a sphere by inverse stereographic projection with a 40-cell scale, seen head-on:
    r = R·sin θ with |d| = 40·tan(θ/2).
  - The rim is at 40 cells. Only offsets under 40 cells are drawn (`0x42DAA0`): an 80-cell-wide front hemisphere.
  - Map +x is right and +z is up: the globe is always north-up and does not follow the camera yaw.
- **Inverse** (`0x42DE90`), for the cursor: ρ = |screen − centre|/80R. The pointer is off the sphere when
  1 − 6400ρ² < 0; otherwise |d| = (1 − √(1 − 6400ρ²))/(2ρ) cells, along the pointer's direction.
- **Mesh** (`0x42EA10`): a 4-cell grid over the whole 128x128 map, each quad split into two triangles with the
  diagonal alternating like a checkerboard. A triangle is kept when any corner is within 40 cells.
  `0x42DF80` splits triangles further where `0x42D940` marked cells: 80 points round the rim and a 10x10-cell
  patch near the centre. The sphere is smooth: no relief.
- **Texture:** the globe texture `0x5D45B0`, 16 pages of 256x256, 8 texels per cell. Each cell's 8x8 block
  (`0x4BEE20`, fog variant `0x4BF1B0`) interpolates the corner heights and slope light with the terrain noise,
  through the land colour table, so the globe shows the real terrain colours. A cell is regenerated when it changes
  (`0x4BDFF0`). Mesh mode `0x59C96C` is forced to 0 (8 texels per cell); modes 1/2 are unused here.
- **Fog** (`0x4BF1B0`, used instead of `0x4BEE20` while fog is on, `level_flags` bit 0x4):
  - Each corner of the cell gets a fade level: 32 when that cell is explored (cell flag 0x8), else 0.
  - The level is interpolated across the 8x8 block like the heights, then floored.
  - Each texel is then remapped through the fade table `0x96EAE0`, loaded from `fade0-X.dat`: 64 rows of 256 colours,
    row 32 is the identity and row 0 the darkest, about a quarter of normal brightness.
  - So unexplored land and sea are near-black on the globe, and the edge of the explored area fades over one cell.
    Icons on unexplored cells are hidden too (see "Visibility").
- **Lighting**, per vertex, from its screen position n = (screen − centre)/R with y down:
  - L = 0.8·√(1.05 − |n|²) − 0.4·n_y + 0.4·n_x;
  - shade = max(0.4L, −0.2) + max(2(|n|² − 0.9), 0) + 0.2·L⁴ + 0.4, times 64 (corrected 2026-12-08: the
    multiplier is 64, not 16), clamped to 20..63 (32 = neutral); vertex grey = min(8 * shade, 255), plus a specular
    (8 * shade - 352)^2 / 200 above shade 44 when the device allows; during a morph shade += (32 - shade) * t / 256.
  - Specular detail (`0x42E6C0`, 2026-12-13): g = 8·shade; specular is neutral grey (R = G = B), computed only when
    g > 255, non-zero above g = 352, integer `(g − 352)² / 200` capped 255: 11 at shade 50, 20 at 52, 115 at 63 (re-read 2026-12-13: g = the 16.16 shade >> 13, clamped at 0).
    Written only when the device-caps flag (`0xAFC2F4`+0x6DC) is set. Diffuse is opaque grey min(g, 255).
  - So the light comes from the upper right, the rim brightens like an atmosphere, and there is a small highlight.
- **Stars** (`0x42EDB0`): 1000 points from a fixed seed (123456789), so the same sky every time.
  - Positions are kept out of the central square and spread radially (`0x42DBF0`).
  - Colours come from 8 whites, greys and blues (`0x59C970`).
  - They are spread over 16 layers that scroll at 1/8 to about 1/2 of the globe's spin, giving parallax. They never
    move on their own.

### Rotation and input
- **Camera link:** each frame the globe centre is written into the camera focus (`0x41ECC0`). Spinning the globe
  moves the camera, and leaving the view zooms in wherever the globe centre is.
- **No auto-rotation.** The globe starts centred on the camera focus with no spin.
- **Left drag** (`0x41CE30` → `0x42D1F0`/`0x42D240`): a press on the sphere grabs it, and the surface follows the
  pointer at 25/R cells per pixel.
  - The spin speed is this frame's move, capped at 4 cells per frame.
  - On release the speed is kept, with no friction: a flick keeps the globe turning until the next press (static
    reading).
- **Right click on the sphere** (`0x41D2E0`) jumps to that point:
  - The globe spins the shortest way to the clicked cell in N frames (N below).
  - Half-way, the morph back to the flat map starts. Then the camera zooms back in there.
- **Leaving without moving:** right click on the minimap or Enter (`0x418890` → `0x41D450`).
- **Instant toggle:** Shift+Enter or Ctrl+Enter (ui_cmd 0xC5, `0x41D4B0`) switches with no animation.
- The cursor cell under the pointer is set from the inverse projection, so other cursor-cell users see the
  globe point.

### Transition (`0x418950`, state `0x89CE36`)
N = ¾ of the frame rate, rounded down to even, clamped to 8..32 frames (`0x417470`): about 0.75 s.
- **0xB**, started by right click or Enter:
  - pauses the music and stops all sounds;
  - saves the camera preset slot and yaw;
  - starts a linear blend of the 3D camera to preset slot 4 of the current row (the highest view, `0x417510`) and a
    yaw ease to 0, both over N frames. Facing +z matches the north-up globe.
- **0xC:** when the blend ends, switches to draw mode 2 and starts the morph.
- **Morph:** every projected point is blended between the sphere and a flat map centred on the globe centre:
  `p = ((256 − t)·sphere + t·flat)/256`.
  - In: t goes 256 → 0 over 6 frames, flat scale 21 px per cell.
  - Out: t goes 0 → 256, flat scale 18 px per cell. It runs over 6 frames, or N/2 after a jump.
  - The terrain shading also fades to neutral at t = 256.
- **0xE**, when the out-morph ends: back to draw mode 0, then the camera blends back to the saved preset and the
  yaw eases back to the saved yaw over N frames.
- **0xF** waits for that blend. **0x10** resumes the music.
- The game is not paused by any of this; no pause bit is set (static reading).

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
  - Persons inside a building (`+0xC` bit 0x800000, set on entering a hut or tower by `0x4D80E0`) are not drawn.
  - A trigger target (`+0x13` bit 0x40) gets no icon while it is not linked into the map (`+0xE` bit 0x2 clear).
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
- **Your own towers:** a filled 32-triangle disc in shade 2 (`0x41F160`), alpha-blended at about 19%:
  - `0x41F510` uses the low nibble of the colour byte as alpha (×16), and shade 2 is 0x?3 for every tribe, so
    alpha = 0x30.
  - It is queued as translucent (flag 0x40): blending on, z-write off, dest INVSRCALPHA.
  - The building footprint cells (`0x42D390`) and enemy discs use the same packing, so they are 19% too.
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
- Cell flag 0x80 is the building-placement ghost: the footprint under the pointer while placing a building
  (`0x4B9190` mode 0, erased by mode 1). It is drawn in the viewer's colour.
- Cell flag 0x100 is a ghost cell where the building cannot go; it blinks light grey.
- Cell flag 0x400 is a laid-out building plan (`0x4B9190` mode 2, by the player's place-building command or the AI
  site search). The plan id is in `cell+0x8`; the cell is drawn in the plan owner's colour.
- No selection highlight, flags or discovery markers are drawn.

## Live check (2026-11-28, Docker rig, level 1)
Camera yaw was set by `scripts/cam_yaw.py`; things were edited with `scripts/poke_thing.py`.
- **Minimap rotation:** the map turns with the yaw (0, 256, 512, 1024, 1536 tried).
- **White triangle:** turns with the map, so it is a north needle, not the view direction. Confirmed.
- **Corners at 45°:** only the circle shows; the rocky frame covers everything outside it. Confirmed.
- **Planet view basics:** one Enter opens it and another closes it. The panel and its minimap stay on screen. The
  globe radius is about 190 px and its centre is x 370, y 240 at 640x480 (0.4·H, panel 100 px). Confirmed.
- **Planet view drawing:** trees as green triangles, prayer heads as white icons, the reincarnation site as a ringed
  disc. Followers are small blue shapes, the shaman is a bigger disc, red's buildings show icons on red footprints.
  Matches the trace.
- **Spin after a drag:** a 60 px left drag made the globe keep turning at a steady 30 cells/s with no slowdown over
  15 s. A plain left click stopped it. Writing the camera focus has no effect in the planet view, because the
  globe overwrites it each frame; it does work in the 3D view, and re-entering then centres the globe there.
- **Tower disc:** one of my huts was temporarily set to type 4 (tower). It showed a faint, see-through blue disc.
  Footprints show as see-through squares in the same way.
  - **Measured (second session):** the same globe pixels were captured with the disc on and off (hut type
    toggled 1/4, three pairs, the globe still). Pixels stable across repeats were fitted per channel as
    on = (1 − α)·off + α·C, keeping only the ring 15-45 px from the disc centre, without the icon and footprint
    (about 5500 pixels per channel).
  - Result: **α ≈ 0.16** (R 0.156, G 0.169, B 0.150; the same on the inner and outer ring), C ≈ RGB(35, 55, 224).
    The static reading gives 48/255 ≈ 0.19, so the measurement is close but a little lower; Wine's blending may
    differ slightly.
  - **Radius:** 46 px at the globe centre (9.6 px a cell), about 4.8 cells, bigger than an empty tower's 2. The hut's
    residents probably count as garrison (a brave's DT_RADIUS is 4, plus the height bonus). Not traced.
- **Orange line:** in the Wine rig, a 1 px orange-brown line runs from the minimap centre to the right edge of the
  circle, the same at every yaw. It is not in the user's own screenshot. Explained below ("Frame artefact").
- **Minimap in the planet view (user check):** shown but not clickable.
- **Released trigger units (user check):** they appear on the minimap (see "Trigger targets").
- **Side effect:** starting a new game rewrote `SAVE/SAVGAM00.HDR` and deleted `SAVGAM00.L23`. Both were restored
  from a backup taken before launch.

### Frame artefact (the orange line)
- The round frame is drawn after the map and the view marker, by the 9-slice drawer (`0x4A1F50`, table `0x5CAB30`).
  At 640x480 the widget is 100x96 and the corners are 50x49 (top) and 50x50 (bottom), drawn at native size, so the
  edges have no room and only the four corner sprites are drawn.
- The bottom-right corner (sprite 693) sits at (50, 46). The line in the rig screenshot is exactly its top row:
  y 46, x 50 to 99, so it starts at the widget centre and stops at the frame's rock on the right.
- That sprite row is transparent except its last 3 pixels, so the line is not in the image. Its colours
  (AD5521, BD7510, 8C4521) are palette 0x96-0x98, the rock browns of the frame sprites.
- So the quad samples one texel row outside the sprite's own rectangle in its texture page: a half-texel offset or
  atlas bleed on the sprite quad (`0x5162E0` -> `0x4F95A0`). It is screen-space because the frame does not rotate.
- The other overlay draws are ruled out: the circle (`0x516790`) draws 32 closed segments and skips its first,
  uninitialised point; lines and the triangle are thin quads (`0x516500`), not line primitives.
- Likely a Wine/D3D texel-centre difference, not in the original on Windows. Our reimplementation should not draw it.
  Medium-high confidence (geometry and colours match; the atlas layout was not read).

## Resolved 2026-12-13
- **Hut residents and the tower disc:** `0x40B450` reads the building's occupant list `+0x86`, which a hut's
  residents and a tower's garrison share; the poked hut's brave gave 4 cells plus the height bonus (measured 4.8).
  Nothing hut-specific.
- **Minimap dot offset:** the base image (`0x4206E0`) samples z = row·256/h with no offset, and the wrap copy
  (`0x420100`) has none either, so the dots' `+6` really puts them 3 cells toward +z of their cell (static).
- **Globe arrow keys' fast modifier:** Shift (`0x4AE200` tests LShift/RShift in `0x984591[k]`), ×4.
- **Effects on the globe:** type 2 "sprite circles" is a ring sprite shrinking 16 → 2 by 2 a turn, gone after 8
  turns, in the UI text colour `0x89C6F4` (`0x509C41`/`0x50BC90`/`0x50BC10`). No code allocates it by literal type;
  only data-driven allocators can (level things, the `0x96A730` template table, clone).

## Open
- Which levels actually contain an effect of type 2 (scan the level files' things for class 7 type 2).
