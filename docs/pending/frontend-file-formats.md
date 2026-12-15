# What the original menu look needs from the files (data/fenew formats, fonts, widget placement)
Source: open-populous docs/todo/menu.md:16 ("[spec] What the original look needs from the files: data/fenew's file
names per set, background size/encoding, palette, fade and blend table layouts; font files per state and size and
their format; logo and spark-glow cursor files and frames; box tiles and slider sprites; each main-menu and options
widget's anchor and x fraction")
Status: answered (CJK bitmap fonts `*.fon`/`gbfnt16.bit` not decoded, see the end)

## Answer

Every file is under `data/fenew/` of the install. The exe asks for lowercase names (`data\fenew\feft20we.spr`), but
the install's files are mixed case (`FEFT20WE.spr`, `Fehi20we.spr`, `Febackg1.dat`...), so lookups must ignore case
(`pop3_format::find_file` already does that, given the `data/fenew` directory). All multi-byte values are
little-endian. The screen is 640x480 with one 256-colour palette. W/H below = 640/480.

### Two file families, both already readable by pop3-format
| Family | Files | Layout | Existing loader |
|---|---|---|---|
| PSFB sprite bank | every `*.spr` | `PSFB`, u32 count, count x (u16 w, u16 h, u32 absolute offset), RLE rows (0 = end of row, n>0 = n literal bytes, n<0 = skip -n) | `pop3_format::sprites::SpriteBank::parse`, unchanged. Checked on all 57 `.spr` files of the install: they all parse. |
| Raw tables | `febackgN.dat`, `fepalN.dat`, `fefadeN.dat`, `feghostN.dat` | headerless, fixed sizes below | same layouts as the theme files: `pal0-X.dat` (`Theme::parse`'s palette part), `fade0-X.dat` (`Theme::with_fade`), `ghost0-X.dat` (`GhostTable::parse`) |

The pixels of a PSFB sprite mean one of three things, by file (below): a **palette index** (drawn opaque), a **light
level** = a row of the fade table (drawn "through fade"), or a palette index **blended** with the screen through
the ghost table. The exe reads these blend pixels as a *signed* byte (`movsx`, `0x459D60`/`0x459E70`), so only
values 0-127 work; every shipped blend sprite stays under 128 (light levels 0-63, box tiles 12-97, slider 0-124).

### Background sets (`load_fe` `0x459940`, table `0x5D71F0`)
12 slots of four names `{febackgN.dat, fepalN.dat, fefadeN.dat, feghostN.dat}`, N = `0`-`9`, `a`, `b`. Only N = 0
and N = 1 ship. **Set 1** = the start-up splash (page 20), **set 0** = every menu page.

| File | Size | Layout |
|---|---|---|
| `febackgN.dat` | 307 200 = 640 x 480 | raw 8-bit palette indices, row-major, top row first, no header, no compression. Copied to the screen as-is each frame (`0x459100`, 0x280 bytes per row). Set 0 uses indices 11-115, set 1 0-239. |
| `fepalN.dat` | 1024 = 256 x 4 | `{R, G, B, 0}` per entry, **8-bit** components (max 255; not 6-bit VGA), pad byte always 0. Same layout as the theme `pal0-X.dat`. |
| `fefadeN.dat` | 16 384 = 64 x 256 | brightness table: `out = fade[level * 256 + dest]`, level 0-63. Row 32 is the identity; row 0 is about 0.38x brightness, row 16 0.71x, row 48 1.37x, row 63 2.2x (median ratios measured over the palette). Same layout as the theme `fade0-X.dat` (also identity at row 32). |
| `feghostN.dat` | 65 536 = 256 x 256 | blend table: `out = ghost[src * 256 + dest]`. Fully **symmetric** (`ghost[a][b] == ghost[b][a]` for all 65 536 pairs), best fit **mix 0.5** (mean RGB error 17 vs 42-64 for 0.33/0.66). So, unlike the theme `ghost0-X.dat` (`ghost::MIX` = 0.66, operand order unknown), operand order does not matter. `GhostTable::parse` reads it unchanged; only the `MIX` constant does not apply. |

Palette caveat: under Windows the exe replaces entries 0-9 and 246-255 of set 0 with the system palette. No menu
pixel uses those entries (the background uses 11-115, every front-end sprite 0 or 11-236), so a reimplementation
uses `fepalN.dat` as-is. Entries 0-2, 108, 128, 238 and 240-253 are black in the file.

### Fonts (`init_font_array` `0x4FD7C0`, table `0x5D5B08`, 12 records of 48 bytes)
Record: six file pointers `+00..+14` (one per code-page column: WE, EE, RU, then three CJK columns), `+18` = 1
for a shadow font (drawn through fade), `+1C` = index of the font's shadow font (-1 = none).

| Index | Role | WE / EE / RU file | CJK columns | Glyph cells (WE) | Pixels |
|---|---|---|---|---|---|
| 0 | small text (style 0) | `feft15we/ee/ru.spr` | `font12j.fon` | 3-13 x 15 | **one value (0)**: a mask, recoloured per text |
| 1 | idle, 20 set | `feft20we/ee/ru.spr` | `font16j.fon`, `gbfnt16.bit` x2 | 4-19 x 18-20 | palette (12-88) |
| 2 | highlighted, 20 | `fehi20*.spr` | same | same cells as 1 | palette (24-124) |
| 3 | label (lo), 20 | `felo20*.spr` | same | same | palette (0-124) |
| 4 | title, 20 | `feti20*.spr` | same | 4-19 x 18-21 | palette (31-96) |
| 5 | shadow, 20 | `fesd20*.spr` | same | same as 1 for 213/224 glyphs | light levels 0-31 |
| 6 | idle, 33 set | `feft33*.spr` | `font24j.fon` | 6-29 x 27-30 | palette (12-88) |
| 7 | highlighted, 33 | `fehi33*.spr` | same | identical cells to 6 | palette (24-124) |
| 8 | label (lo), 33 | `felo33*.spr` | same | same | palette |
| 9 | title, 33 | `feti33*.spr` | same | same | palette (37-96) |
| 10 | shadow, 33 | `fesd33*.spr` | same | same as 6 for 223/224 glyphs | light levels 0-31 |
| 11 | tiny (unused by widgets) | `fettwe/ee/ru.spr` | `font12j.fon` | 2-13 x 10 | palette |

Indices 1-4 and 6-9 link to shadow font 5 / 10, index 0 and 11 to none.

- Each `.spr` font is a 224-sprite PSFB bank: glyph = character code - 0x20 (codes 0x20-0xFF). Read it with
  `SpriteBank` as-is.
- Glyphs are **full cells, top-aligned**: every glyph of a set has nearly the same height (33 set: 27-30, ink of `A`
  on rows 8-22 of a 28-row cell), so a glyph is drawn with its top-left corner at the pen position, and the pen then
  advances by the glyph's width (no extra spacing). Text height = the tallest glyph.
- The shadow glyph is the same cell size as the main glyph, its ink blurred over a wider area (rows 4-26 for `A`),
  drawn at the main glyph's top-left plus the light offset (rendering doc "The shadow and the light").
- **Style** (the widget's style field) picks a row of `0x5D5D78` (24 bytes: idle, highlighted, lo, title, shadow,
  mask-flag): style 0 = font 0 for every state (mask flag 1), style 1 = fonts 1/2/3/4/5, style 2 = fonts 6/7/8/9/10.
  Every main-menu and options item is style 2 (33 set); the load/save list rows and the version string are style 1.
- **Which state font** (`fe_queue_text` `0x4FE4B0`, first match): flag 0x02 highlighted, 0x04 title, 0x08 lo; else
  highlighted when hovered (mouse mode, flag 0x10) or focused (keyboard mode, flag 0x20); else idle. A label's
  colour field (`+18`) gives: 0 or 2 -> lo, 1 -> highlighted, 3 -> title (`0x45B741`: 1 -> 0x03, 2 -> 0x09,
  3 -> 0x05, then |0x08). So the active options tab (colour 2) is drawn in the **lo** font, not the title font.
- Code page column: WE by default, EE for language 7, RU for 8 (rendering doc). The CJK columns use
  `font12j.fon`/`font16j.fon`/`font24j.fon` (shipped) and `gbfnt16.bit` (not in this install; the exe also names `gbfnt24.bit`, `b5fnt16/24.bit` and `.idx` files, loaded elsewhere): not decoded here.

### Logo (`0x459B70`, table `0x5D72C0`, 6 pairs `{felgsp<l>.spr, felgsd<l>.spr}`)
- Language (`0x89BC6A`) -> file suffix (`0x459CCC` byte map over languages 1-11): 1 `fr`, 4 `sp`, 9 `tc`, 10 `ch`,
  11 `ja`, everything else (0, 2, 3, 5-8) `en`.
- `felgsp<l>.spr`: 2 sprites, palette pixels. Sprite 0 = the logo (en 279x101, fr 318x102, sp 279x102, tc 284x88,
  ch 294x77, ja 148x105), sprite 1 = an 11x6 mark. `felgsd<l>.spr`: 1 sprite, light levels 0-30 (en 294x111).
- Placement: logo top-left = `(W/2 - w/2, 60 - h/2)`, same rule for the shadow with its own size. Each frame the
  shadow is drawn through fade at `base - ((light - (base + size/2)) >> 5)` per axis, then the logo opaque at its
  base, then (except language 11) sprite 1 at `(logo_x + logo_w, logo_y)`.
- `Felgsp1.spr`/`Felgsd1.spr` (303x111/303x112) and `Feglowsp.spr` (one 128x128 palette sprite) are never loaded.

### Cursor
- `fepointe.spr`: 1 sprite 26x27, palette pixels (16-123): the hardware pointer, hotspot (0,0).
- `fecursor.spr`: 8 sprites, all 128x128, light levels 32-63 (only brightens). Frame = counter advanced every
  100 ms (`0x459100`, wraps at the sprite count), drawn through fade with its top-left at
  `(mouse_x - 64, mouse_y - 64)` (half the width on both axes), mouse mode only.

### Boxes (`feboxes.spr`, 28 sprites)
- Tiles 0-10: 16x16, palette indices 12-97, drawn **through the ghost table** (`0x459E70`). 9-slice (`0x459420` size,
  `0x459580` draw), whole tiles only: top row 1, then alternating 3 / 2 (even column 3, odd column 2), last 4; middle
  rows 10, fill 0, last 5; bottom row 6, alternating 8 / 7, last 9.
- Tiles 11-18 (16x12) and 19-27 (4x4) are not used by the traced code. `Feboxsp.spr` (19 sprites, tiles 0-18 only)
  is never loaded.
- Inner padding: 6 px (`0x749DC0`).
- A list box's size is given **in tiles**: record `+30` = columns, `+34` = rows; row pitch =
  `(rows * 16 - 2 * 6) / visible_rows` (`+38`). Load page list: 30 x 12 tiles = 480 x 192 px, 9 visible rows ->
  20 px rows (matches the live "rows 20 px apart"). Save page list: 30 x 11 tiles, 8 rows -> 20 px.

### Slider (`feslider.spr`, 3 sprites)
- 0 = track 308x19, drawn through the ghost table; 1 = knob 23x22; 2 = highlighted knob 23x22 (both opaque,
  palette pixels).
- Knob top-left = `(track_x + ((308 - 23) * value) >> 16, track_y)`, value 0..0x10000 clamped; the knob hangs
  3 px below the track. Sprite 2 when the mouse is over the knob (mouse mode) or the slider is focused; while
  dragged, sprite 2 at +1, +1.
- `igmslidr.spr`: same 3 sizes, game-palette indices 130-247, used instead inside the pause / star-map menus.

### Widget placement (all types)
`px = (frac_x * W) >> 16` then `+ 0`, `+ W/2` or `+ W - 1` for anchor left / centre / right; same with H for y.
Then the item's box (text extent, or the sprite / box size) is justified on that point: left (0), centre (subtract
half the width), right (subtract the width); same vertically (0 = the box's top at y). Field offsets:

| Types | x / y fraction (i32 16.16) | anchor x, y (i16 each) | justify x, y (i16 each) | style |
|---|---|---|---|---|
| 4, 5, 8-12 (buttons, selector, text box, cycle, toggle, spinner) | `+10` / `+14` | `+18` / `+1A` | `+1C` / `+1E` | `+20`, text `+24` |
| 2 label, 3 computed text | `+04` / `+08` | `+0C` / `+0E` | `+10` / `+12` | `+14`; label colour `+18`, text `+1C`, wrap width `+20` (640), line step `+24` (30) |
| 6, 7 list box, table | `+04` / `+08` | `+0C` / `+0E` | `+10` / `+12` | `+14`; row text alignment `+18`; size in tiles `+30`/`+34`; visible rows `+38` |
| 13 slider | `+1C` / `+20` | `+24` / `+26` | `+28` / `+2A` | none (no text) |

(This corrects `frontend-navigation.md`'s header table, which reads `+18`/`+1C` as the x/y anchors and the list box's
`+30`/`+34` as row height and visible rows.)

**Every main-menu and options widget**: x fraction 0, x anchor **centre**, x justify **centre** (the item is
centred on x = 320), y anchor **top**, y justify **top** (y = the text's top row), style 2. The exceptions:

| Widget | x fraction | y fraction | px (x, top) |
|---|---|---|---|
| Main menu: New Game, Tutorial, Load Game, Multiplayer, Options, Rolling Demo, Credits, Coming Soon, Quit (in this order) | 0 | set on page enter (`0x4C3290`): `0x4AAA + k * 0x1000`, k = 0..8 | centred on 320, top 139 + 30k (139...379; the static fractions `0x4555 + k*0x1000` are overwritten) |
| Main menu: version string (computed text, style 1, lo colour + shadow, left/top) | `0x400` | `0xF555` | left 10, top 460 |
| Options: every shown control of the active tab (spinner, cycles, toggles, selectors, sliders, the gamma label) | 0 | each frame (`0x4C4840`): `(y << 16) / 480`, y = 140 then +30 per shown control in list order | centred on 320, top 139 + 30k (truncation turns 140 into 139) |
| Options tabs Game / Sound / Graphics: button, and the label that replaces the active one | `-0x3C00`, `0`, `+0x3C00` (-150, 0, +150 px) | `0xE000` | centred on 170 / 320 / 470, top 420 |
| Options: Direct3D Options (button or label) | 0 | `0xD000` | centred on 320, top 390 |
| Back (every page that has one) | 0 | `0xF2AA` | centred on 320, top 454 |

In the options restack, only labels (`+08`), action buttons, selectors, cycles, toggles, spinners (`+14`) and
sliders (`+20`) take a 30 px row; go-to buttons, computed texts, text boxes and lists keep their place. A slider row
holds only the track (centred, top at the row); its name is the toggle in the row above (Sound / Music).
Other pages for reference: page 1 and page 2 title label at `0x5555` (160), their Yes/No at 190/220; load page
title `0x4555` (130), list top 160, Load button `0xC000` (360).

## Evidence
- Data files: `scripts/fenew_files.py files` (all 57 `.spr` parse as PSFB; count, size range, pixel value range per
  file) and `tables` (palette pad bytes and range, fade identity row and brightness ratios, ghost symmetry and mix
  fit, background size and index range), run on the French install's `data/fenew`. Glyph cell / ink rows and
  ft-vs-sd cell equality checked with the same module. Nothing transcribed.
- Exe (sha256 `3a5065c7...`): file names read from `0x5D71F0` (sets), `0x5D5B08` (fonts), `0x5D72C0` (logos),
  `0x59D29C..0x59D2FC` (`fecursor`, `fepointe`, `feboxes`, `feslider`, `igmslidr`, loaded by `ui_sprites_init`
  `0x458790`); `load_fe` buffer sizes 0x4B000 / 0x400 / 0x4000 / 0x10000 into `0x749D28` / `0x749D18` /
  `0x749D1C` / `0x749D20`.
- Blits: `0x459D60` `out = [0x749D1C + (src << 8) + dest]` (fade), `0x459E70` `out = [0x749D20 + (src << 8) + dest]`
  (ghost), both with a sign-extended source byte.
- Placement: `fe_place_text` `0x4FE730` (args: x frac, y frac, anchor pair, justify pair, text, style, flags), label
  case `0x45B741`, list case `0x45BA3B`, slider case `0x45D498`, slider draw `0x459810`, box size `0x459420`.
  Widget records dumped with `scripts/fenew_files.py widgets 0 13 1 2 3 14 16 20`.
- Layout hooks: `0x4C3290` (page 0 **on-enter** hook, not per-frame: the page record has enter `0x4C3290`, frame 0;
  it also clears the hidden bits of every widget), `0x4C4840` (options per-frame: start 0x8C, step 0x1E, type map
  `0x4C4C04`, fixed rows 0xE000 / 0xD000 / 0xF2AA).
- Logo / cursor: `0x459B70` (language map `0x459CCC`, position W/2 and 0x3C), `0x459100` (shadow offset `>> 5`, cursor
  frame every 0x64 ms, mark skipped when language == 11).
- (unverified) the exact recolour of the style-0 mask font (not used by any main-menu or options widget); CJK
  `.fon`/`.bit` formats (headers start with the cell size 12 / 16, not decoded); the in-game slider track's
  `0x5DA074 |= 0x10` flag (probably the game renderer's see-through mode; the rendering doc says opaque).

## Port to open-populous (later)
- rev/menus.md "Front-end menus" / "Original look": add a "Files" paragraph: set 0 = menus, set 1 = splash; image
  640x480 raw indices; palette 256 x RGBx 8-bit; fade 64 x 256 (row 32 identity), ghost 256 x 256 symmetric 50 %;
  fonts = 224-glyph PSFB banks per state (ft idle, hi highlighted, lo label, ti title, sd shadow levels) in 20 and 33
  line sets plus the 15-line mask font, glyph = char - 0x20, top-aligned full cells; logo `felgsp/felgsd<lang>`;
  cursor `fepointe` + 8 x 128x128 `fecursor` levels; `feboxes` tiles 0-10 through ghost; `feslider` track / knob /
  hot knob. Then the placement rule (fraction, anchor, justify) and the table of main-menu and options positions
  above (139 + 30k, tabs at 170/320/470 top 420, Direct3D 390, Back 454). Correct "the active options tab is a gold
  label" to "drawn in the label (lo) font".
- specs/sprites.md (or wherever `SpriteBank` is described): note that the front-end `.spr` files are PSFB banks too
  and that some hold fade levels or ghost-blended indices instead of colours.
- docs/plans/main-menu.md "Later slices": `pop3_format::fenew` can be a thin module over existing parsers:
  `SpriteBank::parse` for every `.spr`, the theme palette layout (1024 bytes RGBx) for `fepalN`, a 64 x 256 fade
  table (same as `Theme::with_fade`), `GhostTable::parse` for `feghostN` (ignore `MIX`), the raw 307 200-byte image;
  file lookup case-insensitive in `data/fenew`.
- todo/menu.md: remove the `[spec]` item at line 16. Implementation items to add under "Original menu look":
  - "`pop3_format::fenew`: load set 0/1 (image, palette, fade, ghost), the 11 menu fonts for the language's code
    page, logo + shadow by language, `fepointe`, `fecursor`, `feboxes`, `feslider` (rev/menus.md 'Files')."
  - "Original renderer places items with the original's fractions / anchors / justification (main menu rows top
    139 + 30k centred, options restack, tabs, Back at 454), rev/menus.md table."
  - "Drop CJK in the original look (bitmap `.fon` fonts not specified): fall back to our own look for languages
    9-11."

## Catalog rows (coordinator merges)
functions.tsv (new):
```
0x459420	fe_box_size	frontend	traced	`fn(x, y, cols, rows)` size of a front-end box in whole `feboxes` tiles (16x16), walking the same 9-slice tile choice as the draw; list boxes pass their `+30`/`+34` (tiles across / down).
0x459e70	fe_draw_through_ghost	frontend	traced	`fn(x, y, sprite)`: draws a PSFB sprite blended with the screen, `out = ghost[(src << 8) + dest]` (`0x749D20`, `feghostN.dat`, symmetric 50/50); source byte sign-extended, so only indices < 128 work. Box tiles and slider track.
0x459b70	fe_load_logo	frontend	traced	`fn(language)`: loads `felgsp<l>.spr` / `felgsd<l>.spr` from table `0x5D72C0` (language map `0x459CCC`: 1 fr, 4 sp, 9 tc, 10 ch, 11 ja, else en) and sets the logo / shadow top-left to (W/2 - w/2, 60 - h/2).
```
functions.tsv (corrections):
```
0x4c3290	main_menu_layout	frontend	traced	Page 0 ON-ENTER hook (page record: enter 0x4C3290, frame 0): clears the hidden bits of every widget and sets the 9 main entries' y to 0x4AAA + k*0x1000 (top 139..379 px, every 30 px; 0x4AAA truncates to 139).
0x4fe730	fe_place_text	frontend	traced	`fn(out, x_frac, y_frac, anchor_xy, justify_xy, text, style, flags)`: x = (x_frac*W)>>16 + 0 / W/2 / W-1 by anchor, same for y; measures the text in the style's idle font (`0x4FEA70`), justifies left / centre / right (and top / middle / bottom), queues it (`0x4FE4B0`). Button-type records pass `+10`, `+14`, `+18` (i16 pair), `+1C` (i16 pair), `+20` style.
```
