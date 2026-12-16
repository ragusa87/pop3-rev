# Front-end menus, part 2: rendering and sound (specific to the original)

How the original menus look and sound: background, palette tables, fonts, shadow, highlight, cursor, widget art,
music. The navigation logic (pages, items, focus, keys) is in `frontend-navigation.md`; nothing here changes
behaviour, so a reimplementation can swap all of it for its own look.

Static analysis of `D3DPOPTB.EXE` plus the `data/fenew/` files (PSFB sprite banks, see `CONTEXT.md` section 6).
The front end runs at 640x480, 8-bit palette. W/H below = screen size.

## Frame composition (`draw_main_menu` `0x459100`)
Back to front:
1. Copy the static 640x480 background (no animation, no scrolling).
2. Widgets (`fe_draw_page` `0x45B6E0`): list/edit boxes and slider tracks are drawn now; **every text is only queued**.
3. Shadow pass (`render_menu_text` `0x4FE070`): every queued text with the shadow flag, drawn with its shadow font.
4. Logo shadow (`felgsd*`), same light rule as text shadows.
5. Cursor glow (`fecursor`), mouse mode only.
6. Main text pass (`0x4FDBC0`): the queued texts in their own font colours.
7. Logo (`felgsp*`), opaque, centred at x = W/2, centre y = 60; except in Japanese, its second sprite (an 11x6 mark)
   right after it.

The pause and star-map menus (pages 16/21) are drawn by the same code over the running 3D view instead of the
background, with two differences: sliders use `igmslidr.spr` drawn opaque, and the text, drawn from the game's own
sprite banks, fades in once instead of pulsing: phase `0x5D5DD8` reset to 0 when the pause menu opens (`0x4FDBB0`,
from `open_pause_menu`), alpha `0x5D570C` = sin(phase) * 255 >> 16 (table `0x5DDDE8`), phase += 1000/fps per frame
and capped at 512 (a quarter turn, 0.512 s). Per font index: 1/6 x 2/3, 4/9 x 1/3, others x 1 (jump tables
`0x4FE02C`/`0x4FE040`). Drawn with flag 0x8 in `0x5DA074`, which `0x4F9612` turns into vertex colour
`alpha << 24 | 0xFFFFFF` when the bank is `0x974560` (else draw flag 0x12). Alpha left at 0x55 after the pass.

## Background and palette tables
- Table `0x5D71F0`: 12 slots of 16 bytes `{febackgN, fepalN, fefadeN, feghostN}`; only sets 0 and 1 ship.
  `load_fe(n)` (`0x459940`) loads all four:
  - `febackgN.dat`: raw 640x480 8-bit image.
  - `fepalN.dat`: 256 x 4 bytes (RGB + pad). Set 0 also takes the Windows reserved colours 0-9 and 246-255 from the
    system palette.
  - `fefadeN.dat`: 64 rows x 256: `out = fade[level][dest]`. Row 32 = unchanged, row 0 about 38 % brightness,
    row 63 about 228 %. Sprites drawn "through fade" hold light levels, not colours.
  - `feghostN.dat`: 256 x 256: `out = ghost[src][dest]`, about a 50/50 mix: the see-through boxes and slider track.
- Which set: set 1 for the start-up splash (page 20, also loaded on the first front-end entry), set 0 for the menus
  (loaded when the splash ends, and directly when the game was started from a multiplayer lobby). Not random, not
  per page.
- No fade between pages: a page switch is instant. Fades only happen around movies (`play_fmv`).
- `febackgc.dat` replaces set 1's image for Japanese under flag `0x59D124` (not in this install, flag not identified).

## Fonts
- Font table `0x5D5B08` (48-byte records, loaded by `init_font_array` `0x4FD7C0`): file per code page (WE default,
  EE for language 7, RU for 8), a linked shadow font, max glyph size.

| Index | File | Role |
|---|---|---|
| 0 | `feft15` | small font, a one-colour mask recoloured per text (see below) |
| 1 / 6 | `feft20` / `feft33` | **idle** text |
| 2 / 7 | `fehi20` / `fehi33` | **highlighted** text |
| 3 / 8 | `felo20` / `felo33` | **plain label** (not "disabled") |
| 4 / 9 | `feti20` / `feti33` | **titles** |

Every colour is the sprite's own palette indices through `fepalN.dat`; the exe tints none of them (the colour words
seen on screen are in "Live checks" below). Except `feft15`: a queued text record is `{x u16, y u16, font u8,
colour u8, shadow u8, string}`; in the front end (`0x4FDE14`) font 0 with colour != 0xFF is drawn by the coloured
glyph driver `0x591698` (`0x52C300` -> renderer +0x3C) in palette index `colour`, else by the plain one `0x591688`.
`0x4FE4B0` (widget texts) always queues 0xFF (0x89C6F4 instead on the system-font path with flag 0x20).
`0x4FE350` (list box rows, from `0x45B6E0`: rows of 0x214 bytes, string at +0, colour byte +0x20C, one byte per
wrapped line) queues the row's byte. The save list fill (`0x4C4040`) stores the slot number 0-9 as a dword at
+0x20C, i.e. `fepal0` entries 0-9 (black to dark blue): not readable, so either another writer or the renderer's
+0x3C ignores it - open, a live read of a save row's +0x20C and a screenshot would settle it.
| 5 / 10 | `fesd20` / `fesd33` | shadow maps (blurred darkening levels 0-31) |
| 11 | `fett` | small 9-12 px font, not used by menu widgets |

- Chinese/Japanese (languages 9-11) use system bitmap fonts (`font12j`/`16j`/`24j.fon`, `gbfnt`, `b5fnt`) instead:
  12/16 px for the small font, 16 px for the 20 set, 24 px for the 33 set.
- The widget's size field (`+20`) is a style index into `0x5D5D78` (24-byte rows `{idle, hi, lo, title, shadow}`):
  0 = `feft15` for every state, 1 = the 20 px set, 2 = the 33 px set. Almost every item uses 2; the dense
  multiplayer lobby (page 8) and a few multiplayer boxes use 1.
- Each file holds 224 glyphs for characters 0x20-0xFF (glyph = char - 0x20). 33 set: widths 1-29, heights 27-30;
  20 set: heights 18-21; `feft15`: height 15.
- Text width = sum of glyph widths, no extra spacing; height = tallest glyph.
- Placement: `px = (x_fraction * W) >> 16`, then the anchor adds 0, W/2 or W-1; the text is then left-, centre- or
  right-aligned on that point. Same vertically with H. Labels wrap inside a 640 px box.

## Which colour a text gets (`0x4FE4B0`, flags)
First match wins:
1. flag 0x02 -> highlighted font; 0x04 -> title font; 0x08 -> label (lo) font.
2. mouse mode, flag 0x10, mouse inside the text's box (and no slider drag) -> **highlighted**.
3. keyboard mode, flag 0x20 -> **highlighted**, and the light moves to the text's centre.
4. otherwise the idle font. Flag 0x01 adds the shadow.

What widgets pass:
- Buttons, cycles, toggles: 0x11 (shadow + hover-highlight), 0x31 when keyboard-focused. A disabled cycle/toggle:
  0x09 (label colour, never highlights).
- Labels: shadow + label colour; record `+18`: 1 highlighted, 2 label, 3 title.
- Text box: always highlighted while being edited.

So the hovered (mouse) or focused (keyboard) item only switches to the highlighted font. There is no glow sprite
behind items and no fade in the front end (the alpha path is the in-game branch only).

## The shadow and the light
- Every shadowed glyph has a matching shadow glyph (`sd` font) drawn **through the fade table** (it darkens what is
  under it) at the glyph position pushed **away from a light point** by 1/32 of the distance, per axis:
  `shadow_pos = glyph_pos - ((light - glyph_centre) >> 5)` (arithmetic shift, per glyph).
- The light is the mouse position (previous frame) in mouse mode, or the centre of the keyboard-focused item in
  keyboard mode (`0xA69070/74`). Moving the mouse therefore makes all shadows swing around the cursor, longer for
  texts far from it (a text 320 px away gets a 10 px shadow).
- The logo shadow (`felgsd*`) follows the same rule.
- The shadow does not depend on the item being highlighted: highlighting only changes the glyph colour.

## Cursor
- The pointer is `fepointe.spr` (26x27 arrow), set as the hardware cursor (`0x4FCA00`, hotspot 0,0 = tip). It is
  shown in mouse mode and hidden in keyboard mode.
- Under it, `fecursor.spr` (8 frames of 128x128, light levels 32-63) is drawn centred on the mouse through the fade
  table: a brightening lightning-spark glow on the background, 100 ms per frame, looping. Drawn over boxes and under
  the text. Mouse mode only.

## Widget art
- **Boxes** (list boxes, tables, text boxes, selectors): `feboxes.spr` tiles 0-10 (16x16), a whole-tile 9-slice
  drawn see-through via the ghost table (`0x459580`, size `0x459420`, padding 6): top-left 1, top edge alternating 3
  and 2, top-right 4, left 10, fill 0, right 5, bottom-left 6, bottom edge alternating 8 and 7, bottom-right 9.
  Tiles 11-27 are not referenced in the traced code.
- **Slider**: `feslider.spr` = track 308x19 (see-through), knob 23x22, highlighted knob 23x22.
  `knob_x = track_x + ((track_w - knob_w) * value) >> 16`. Highlighted knob when hovered or focused; while dragged it
  is also drawn 1 px right and down (pressed).
- **Cycle and toggle**: one text, `"<Label> : <Value>"`. Toggle values by record `+2C`: 1 Yes/No (texts 0xEB/0xEC),
  2 On/Off (0xE9/0xEA), 3 High/Low (0x109/0x10A).
- **Text box caret**: `_` after the text, blinking every 250 ms.
- **Options tabs**: the active tab is a label drawn in the label (lo) font, not the title font, instead of a button (`frontend-navigation.md`).
- Leftover files never referenced by the exe: `Feglowsp.spr`, `Feboxsp.spr`, `Felgsp1.spr`, `Felgsd1.spr`.

## Logo
`felgsp<lang>.spr` (sprite 0 = logo, sprite 1 = 11x6 mark) with its shadow `felgsd<lang>.spr`; language picks en
(also the default), fr, sp, tc, ch, ja (`0x459CCC`). English logo 279x101, shadow 294x111.

## Sound and music
- No hover, click or back sound in the menus: the only sound played by front-end code is `0xE0` (a player joined a
  multiplayer slot, `0x457E90`). The table's `selectfe` (`0x66`) is never played (orphan, `sound.tsv`).
- Music: the `idea11` drone whenever the mode is 7 (`music_start` `0x48B500`, `audio.md`). Restarted on front-end
  init; stopped by movies (`play_fmv`) and when a game starts.

## Asset list (`data/fenew/`)
| File | Sprites | Size | Pixels |
|---|---|---|---|
| `fecursor.spr` | 8 | 128x128 | light levels (fade) |
| `Fepointe.spr` | 1 | 26x27 | palette |
| `Feboxes.spr` | 28 | 0-10 16x16, 11-18 16x12, 19-27 4x4 | palette, ghost-blended |
| `feslider.spr` / `igmslidr.spr` | 3 | 308x19, 23x22, 23x22 | palette (igm: game colours) |
| `felgsp*.spr` / `FELGsd*.spr` | 2 / 1 | logo + mark / shadow | palette / darkening 0-30 |
| `Feft/Fehi/Felo/Feti/FEsd 33,20 *.spr` | 224 | see Fonts | palette / darkening |
| `Feft15*.spr`, `Fett*.spr` | 224 | h 15 / h 9-12 | mask / palette |
| `febackg0/1.dat`, `fepal0/1.dat`, `fefade0/1.dat`, `feghost0/1.dat` | - | 640x480 / 1 KB / 16 KB / 64 KB | |

## Live checks (2026-12-04, French install, Docker/Wine rig, no audio)
- Idle items: dark olive glyphs with a soft dark shadow. Hovered item: the same glyphs filled with a vertical
  near-white to pale-khaki gradient (the `hi` font). Active Options tab: gold with a dark outline, shadow kept.
- Shadows follow the cursor, offset about (glyph - cursor) / 32 px, computed per glyph (two halves of one word
  differ): cursor far left -> +7..+10 px in x, far right -> -8..-11 px; 163 px above -> +5 px down, 372 px above ->
  +11 px. Title and logo shadows move the same way. **The hovered item shows no visible shadow**: the cursor sits on
  it, so the offset is about 0 and the shadow hides under the glyphs (no separate rule needed).
- The background never changes (12 frames over 18 s identical); its warm spotlight is painted in the image.
- Keyboard Up/Down moves the same highlight; the pointer and its glow disappear and the shadows point away from the
  focused item.
- Cursor: gold arrowhead pointing up-left with animated white sparks (about 8 frames), same shape over items. It is
  re-centred to (320,240) after a demo or a game. The level and the star map use a different blue-white arrow.
- Pages switch with no transition (new page already shown 250 ms after the click).
- Load list: see-through dark box with a thin light-gold border, small font, rows 20 px apart, selected row white,
  no hover highlight on rows, no scroll bar with 8 saves.
- Slider: recessed dark bar, bevelled gold thumb. A click on the track moved the thumb about 72 px toward the click,
  not to the click point: consistent with the 1/16 step being applied every frame while the button is held (the
  click test reads "button down", not "pressed") - not confirmed.
- Credits roll on a near-black background (11,15,11), large pale-gold headings, small gold names. Rolling Demo: a
  level flyover with a blinking "DÉMO" tag bottom-right and no HUD.
- Music not checked (audio off in the rig).
