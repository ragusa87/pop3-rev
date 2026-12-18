# Front-end menus, part 1: navigation logic

What the menus contain and how you move through them: pages, widgets, focus, keys, mouse, and what each item does.
How they look and sound (fonts, shadow, highlight, cursor, background, music) is in `frontend-rendering.md`.

Static analysis of `D3DPOPTB.EXE` (sha256 `3a5065c7…`), checked live on 2026-12-04: page ids 0, 1, 3, 4, 13, 16, 19
and 21 read from `0x749CD8` on the matching screens; credits, demo, movies, tutorial and star map leave it at 0
(they are other modes, not pages). Function rows are in `functions.tsv` (feature_area `frontend`). Item texts are quoted from
`lang00.dat` (English) by their text number.

## Where the menus run
- The game has one mode byte, `0x88F000`, dispatched each frame by `0x4A4739`: 2 = playing a level (`draw_main`),
  7 = front end (`process_fenew` `0x457A60`), 10 = solar-system / star map (`0x410E20`), 11 and 12 = two other full
  screens (`0x4A4DF0`, `0x4A9380`; 12 is the credits roll, see below). `0x442A60(mode)` requests a switch: it stores
  the target in `0x88F001` and sets the sub-state `0x88F002` to 5 (de-init); the next frame runs the old mode's
  de-init, then init of the new one.
- Front-end init (`process_fenew`, sub-state 1) switches to 640x480x8 if needed, loads the menu sprites
  (`ui_sprites_init` `0x458790`), stops sounds, restarts music, then picks the first page (see "Start-up").
- The in-level pause menu and the star-map menu use the **same page system without leaving their mode**: they are
  overlays.
  - In a level, Esc (`ui_cmd 0x9B`) calls `open_pause_menu` (`0x458060`): sets `0x89C669` bit 31 (read elsewhere as
    byte `0x89C66C` bit 0x80), opens page 16 and, in single-player, pauses the game (`tribe_cmd 0xA`). Each frame
    `draw_main` runs the menu input (`0x458130`) and `draw_1` draws it over the 3D view (`0x4581C0`). Continue
    clears the bit and unpauses.
  - On the star map, `0x42CDE0` sets `0x5FC9F4` bit 0x100 and opens page 21; input `0x42CEA0`, draw `0x42CED0`.
  - So "back" routes to page 16 or 21 instead of 0 whenever one of those bits is set.

## Data model
Everything is static data in `.data`, walked by generic code.

**Page table** `0x5D9C98`: 22 records of 32 bytes, indexed by page id, end marker `0x80000000`. Current page: `0x749CD8`.

| Offset | Field |
|---|---|
| `+04` | widget count (counted at init) |
| `+08` | widget list: pairs `(u32 type, ptr record)`, ended by type `0x80000000` |
| `+0C` | back handler: run by Esc and by the page's "Back" button (`0x4C3970`) |
| `+10` | keyboard focus: index of the focused widget in the list (runtime) |
| `+14` | focused list box: index into `+1C`, -1 = none (runtime, cycled by Tab) |
| `+18` / `+1C` | number of list widgets (types 6 and 7) and their indices (built at init) |

At front-end init (`0x459F40`) every page gets `+10` = its first focusable widget, `+14` = -1. Switching page
(`switch_page` `0x45A3C0`) does **not** reset them: a page remembers its focused item between visits.

**Widget records**, one static array per type. Common header for the positioned types (4, 5, 8-13):

| Offset | Field |
|---|---|
| `+00` | flags. Bits 0+1 (value 3) = hidden: not drawn, not clickable, skipped by focus. Bit 0x10: per type (slider: being dragged; cycle/toggle: disabled; text box: digits only) |
| `+04..+0F` | runtime: screen rect `x0,x1,y0,y1` (i16) and a `hovered` flag, written each frame by the draw pass |
| `+10` / `+14` | x / y as 16.16 fractions of the screen (x added to the anchor, y from the top; 0x10000 = 480 px for y) |
| `+18` / `+1A` | anchor x / y: 0 left/top, 1 centre, 2 right/bottom (adds 0, W/2 or W-1 to the fraction; `0x45B788`) |
| `+1C` / `+1E` | justify x / y: 0 left/top, 1 centre, 2 right/bottom (the item's box is placed on that point) |
| `+20` | font size: 1 small, 2 large (see rendering doc) |
| `+24` | text number |
| `+28...` | type-specific, below |

| Type | Array | Count | Kind | Type-specific fields |
|---|---|---|---|---|
| 1 | `0x5D72F8` (16 B) | 8 | page hooks | `+04` on-enter, `+08` per-frame (layout: hides/shows/moves the other widgets) |
| 2 | `0x5D7388` (44 B) | 33 | static label | `+04/+08` x/y, `+14` font, `+18` justification, `+1C` text, `+20/+24` wrap box (640x30), `+28` optional draw callback |
| 3 | `0x5D7960` (32 B) | 7 | computed text | `+04/+08` x/y, `+14` font, `+1C` callback that formats the string |
| 4 | `0x5D7A60` (44 B) | 11 | go-to-page button | `+28` target page |
| 5 | `0x5D7C70` (44 B) | 39 | action button | `+28` callback |
| 6 | `0x5D8350` (92 B) | 7 | list box | `+28` fill callback, `+2C` select callback `(list, double_click)`, `+30`/`+34` box size in 16x16 `feboxes` tiles (across / down), `+38` visible rows; runtime `+1C` row count, `+24` selected row, `+3C` first shown row; flag 0x80 = has scroll arrows |
| 7 | `0x5D88B0` (92 B) | 4 | multi-column table (multiplayer) | `+28` column list (40-byte columns), `+34..` callbacks |
| 8 | `0x5D8A80` (56 B) | 3 | value selector | `+2C` value-text callback, `+30` step callback (reads the direction) |
| 9 | `0x5D8B60` (68 B) | 6 | text box | `+28` default text, `+2C` buffer, `+30` max length, `+34` optional custom handler |
| 10 | `0x5D8E48` (60 B) | 13 | cycle | `+28` value count, `+2C` value-text list, `+30` current, `+34` getter, `+38` setter |
| 11 | `0x5D9190` (56 B) | 15 | toggle | `+28` state 0/1, `+2C` 1, 2 or 3 (probably which off/on word pair is shown; not read), `+30` getter, `+34` setter |
| 12 | `0x5D9510` (112 B) | 1 | number spinner | `+28` value size (0 byte, 1 word, 2 dword), `+29` value address, `+2D` max, `+31` min |
| 13 | `0x5D9580` (56 B) | 3 | slider | `+30` setter, `+34` value 0..0x10000, `+38`/`+3C` callbacks |

Getters run on page enter (`0x45A3C0`, per type) so each control shows the live setting; setters run on every change
(settings apply immediately, there is no OK/Cancel on the options page).

## The navigation tree
Text numbers in brackets. `->N` = go-to-page button, `fn` = action. y is the drawn row (480-line screen).

```
[startup] page 20 splash (5 s or any key/click) ------------------------------+
                                                                              v
page 0  MAIN (rows re-stacked by its per-frame hook: 140, 170 ... 380 px, step 30)
  New Game        fn: first run -> page 2, else start campaign (intro movie -> star map)
  Tutorial        fn: load the tutorial level, play it (mode 2)
  Load Game       ->3
  Multiplayer     fn: ->4
  Options         ->13
  Rolling Demo    fn: play the attract-mode replay (mode 2, replay flag)
  Credits         fn: mode 12 (credits roll screen, not a page)
  Coming Soon     fn: play FMV\trailer.tgq
  Quit            ->1
  (bottom-left: version string, 3 numbers, computed text 0x4C3690)
  Esc (no Back button here): back handler 0x4C3730 = star map (mode 10); when 0x89D17C bit 0 or 0x89C667 bit 3
  is set, it instead starts level 0x89D16E (mode 2) when that level number is valid, else does nothing - flags not
  characterised. Live, on a fresh start, Esc on the main menu did nothing (page stayed 0).

page 1  "Quit?" [0x4BC]          Yes: exit the program  | No ->0 | Back
page 2  first-run prompt [0x207] Yes: Tutorial | No: start campaign | Back
page 3  "Load Game" [0x12C]      list of saves (double-click = load) | Load | Back
page 14 "Save Game" [0x12D]      list of slots; picking one opens name editing (31 chars), Enter saves | OK | Cancel | Back
page 13 OPTIONS: 4 tabs, Game / Sound / Graphics along the bottom (row 420), Direct3D Options above them (row 390)
  Game:      Tooltips (Expanded/Scrolling), Rotation (Cursor/Control Cursor), Flip Rotation, Stay Selected, Autocast Spell
  Sound:     Sound (toggle), sound volume (slider), Music (toggle), music volume (slider), Sound quality
  Graphics:  Screen Resolution (selector), Sky, Footsteps, Landscape Detail, Quick Defaults (Low/Medium/High),
             + Gamma Correction label and slider only when the D3D device reports gamma support
  Direct3D:  Device Selection (selector), Filtering (Off/Bilinear)
  Back
  (live: the tabs read PARTIE / SON / AFFICHAGE; OPTIONS DIRECT3D appears above them only on AFFICHAGE; Quick
  Defaults reads "Configuration"; no gamma slider on the rig's device)
page 16 IN-LEVEL PAUSE MENU (only reached from a level)
  Continue Game   fn: close menu, resume
  Load Game       ->3        \
  Save Game       ->14        |  only for campaign levels 1-25 and 28-30, single-player
  Options         ->13        |  (rows re-stacked from 160 px, step 30; reduced menu = Continue,
  Restart Level   ->17       /    Options, Quit Game)
  Quit Level      ->18       (also hidden when 0x89D17C bit 0 is set)
  Quit Game       ->19
  Back = Continue
  (live: the tutorial shows the reduced menu; Esc is ignored while a tutorial dialog is open)
page 17/18/19 "Restart Level?" / "Quit Level?" / "Quit Game?" Yes / No(->16) / Back
page 21 STAR-MAP MENU: Continue Game, Load Game ->3, Save Game ->14, Quit Game ->19

Multiplayer branch (all through weanetr.dll, see weanetr-dll.md):
page 4  "Choose Service" list | OK | Play on Internet Matchup Service | Back
page 5  sessions table | Player Name box | Refresh | Join Game | Create New Game | Address Book ->6 | Back(->4)
page 6  Address Book table | Back(->5)
page 7  IP + Port boxes | OK | Back
page 8  lobby: player table, level list, Restrictions, Fog of War / Force 640x480 / Forge World toggles,
        (options byte 0x89BC61 bits 0x1 / 0x40 / 0x80; Forge World = the 30 s landscape-shaping start phase,
        functions.tsv 0x41c140)
        Guest Spells / Shaman / Start Mana cycles, Reset, Start, Back (leaves the session)
page 9  modem: Player Name, Modem selector, Join / Create | page 10 Phone Number + Dial and Connect
page 11 serial: Settings ->12, Join / Create | page 12 serial settings: Com Port, Baud Rate, Parity, Flow
        Control, Stop Bits cycles | OK ->11
```

Every back handler first checks for a text box being edited (`0xA6905C` = its buffer): if so it only commits the
edit (`0x4FEA00`) and stays. Back handlers (page `+0C`): pages 1-3, 13, 14, 15, 17-19 use `0x4C3800` = "page 16 if in a level, page 21 if on the
star map, else page 0". Page 0: `0x4C3730`. Page 16: `0x458710` (= Continue). 5, 9, 11 -> 4; 6 -> 5; 10 -> 9;
12 -> 11; 7 -> its caller (`0x5D4688`); 8 leaves the session then goes to `0x5D468C`.

## Hidden or unreachable items in this build
- Options tab layout (`0x4C4840`) never shows: "Turns Per Second" spinner (5-20, byte `0x89D161`), Reduce Screen,
  Colour Palette (High/True Colour), Sky Detail, Anti-Aliasing. They exist in the page list but stay hidden.
- Button "Delete" [0x143] (`0x5D7DD0`, callback `0x4C43A0`) is in the button array but on no page.
- Page 15 (computed title, a level list, Start `0x4C46F0` which starts level `0x89C6DD`) has no `switch_page(15)`
  call: a debug level picker.

## Start-up and entry
- `ui_sprites_init` tail (`0x458A3C`): back from a multiplayer game -> page 8 (lobby). First entry of the session
  (`0x59D104` = 0) -> page 20, the splash: background set 1, no text, leaves after 5000 ms (`0x4C5C00`) or on any
  key/click (`0x459000` calls the entry's key callback) to `0x4C5CD0`, which loads background set 0 and opens page 0.
  When a rolling demo has just ended and the demo loop is on (`0x59D10C` > 0, `0x59D110`), the next demo starts
  instead; otherwise page 0 directly.

## New Game, Tutorial, demo
- **New Game** (`0x4C3520`): `0x895DAA` bit 0x40 is the "tutorial already offered" flag. Clear -> page 2. Set ->
  `start_campaign` (`0x4C3340`): plays the intro movie for the language `0x89BC6A` (switch over 1..11, jump table
  `0x4C34EC`; 0, 10 and anything else take the default), resets the campaign save header (`0x426B60(0)`), then
  switches to mode 10 (star map). Each case calls `play_fmv(path, 1, 0, track, music volume 0x895DB5)`; a non-zero
  `track` sets player flag 0x4000 and is stored at `0x98D3CC`; the player (`0x579A40`) plays soundtrack `track`
  (1-based) only when the flag is set and 1 <= track <= the file's soundtrack count, else soundtrack 1, so the raw
  0 below is the first soundtrack. The three intro files share one picture; only the sound differs. The volume
  argument is never read; the gamma setting `0x89D16F` goes in as `gamma * 100 / 256` (`0x98D3C8`). Raw values:

  | language (`0x89BC6A`) | movie | track |
  |---|---|---|
  | 0 English, 10 (`ch` logo), default | `FMV\p3intro1.tgq` | 0 |
  | 1 French | `p3intro1` | 3 |
  | 2 German | `p3intro1` | 2 |
  | 3 (lang03 is a placeholder) | `p3intro3` | 0 |
  | 4 Spanish | `p3intro2` | 4 |
  | 5 Swedish | `p3intro2` | 3 |
  | 6 Dutch | `p3intro1` | 4 |
  | 7 Polish | `p3intro2` | 2 |
  | 8 (RU code page) | `p3intro2` | 0 |
  | 9 (`tc` logo) | `p3introc` | 0 |
  | 11 Japanese | `p3introj` | 0 |
- **Tutorial** (`0x4C5A40`): sets the tutorial level up (`0x4B1E10`: level 79 = `levels/levl2079`, the only
  tutorial; sets the "tutorial offered" bit `0x895DAA` 0x40 and the tutorial flag `0x89C665` 0x4000000), mode 2.
- **Rolling Demo** (`0x4C5A80`): mode 2 with the replay flag (`0x89C665` |= 0x80000) and starts playback
  (`0x4B36E0`). At its end the front end comes back and, if looping, starts the next one.
- **Credits** (`0x4C5AF0`): mode 12 (`0x4A9380` / `0x4A99D0` read `data\credits.txt`).
- **Coming Soon** (`0x4C3540`): plays `FMV\trailer.tgq` through the movie player `0x49CC80`, then restores the menu
  palette and cursor.
- **Quit / Yes** (`0x4C3610`): leaves any network session (`MLDPlay::DestroySession`), stops music, sets the exit
  flag `0x89C6F2` bit 0x01.
- **Attract mode**: on page 0 or 1, outside a level, 180 000 ms (3 min) without mouse movement or click
  (`0x749E00` = time of the last one) starts the Rolling Demo by itself (`0x45ADE7`, also `0x457AE5`).

## Input model
Mouse buttons and movement arrive through `0x459000` (button events 0xF0 left, 0xF1 right, 0xF2 middle) and
`0x458D60` (movement), into the flag word `0x749DFC`:

| Bit | Meaning |
|---|---|
| 0x01 | left button down this frame |
| 0x02 | it was a double-click (second press within the Windows double-click time) |
| 0x04 | right button down |
| 0x08 | middle button down |
| 0x10 | the mouse moved this frame |
| 0x20 | **mouse mode**: set by any mouse movement, cleared by Tab, Up, Down, Enter |
| 0x40 | cursor-shown state, toggled with `0x4FCA00` (not fully read) |

`0x749CE0` is the pending action of the frame: 1 activate, 2 step forward, 3 step back. `0x749CE4` = a slider is
being dragged. Mouse x/y: `0x749DF4` / `0x749DF8`.

### Keyboard (`0x45A94D`, DirectInput scan codes, numpad equivalents too)
| Key | Effect |
|---|---|
| Esc | page back handler (same as the Back button) |
| Up / Down | previous / next focusable widget, wrapping. When a list box is focused (Tab), moves its selection instead (wraps, scrolls to keep it visible, calls the select callback) |
| Tab | cycles the focused list box: first, second ... none |
| Enter | activate the focused widget (action 1) |
| Right / Left | action 2 / 3 on the focused widget: next / previous value for cycles, selectors, spinners; slider +/- 1/16 |

Focusable (`0x45AA54` table): types 4, 5, 8, 9, 12, 13 when visible; 10 and 11 when visible and not disabled. Labels,
computed texts and lists (2, 3, 6, 7) never take the focus.

Keys typed while a text box is being edited go to the box (`0x45A600`): printable characters, Alt+numpad codes,
Enter / Esc end editing.

### Mouse (`0x45AF87`, only in mouse mode, only on the frame of a click, only when the draw pass found the cursor over something)
Each visible widget whose `hovered` flag is set reacts:
- types 4, 5, 8-12: left click = action 1, right click = action 3 (so right-click steps a cycle backwards).
- list box: a click on a row selects it and calls the select callback with the double-click bit; its up/down arrows
  scroll by one row per click.
- slider: a click on the knob starts a drag (value follows the mouse x until release:
  `(mouse_x - slider_x - knob_w/2) / (track_w - knob_w)`, clamped 0..1); a click elsewhere on the track steps 1/16
  toward the mouse.

The hit test (`0x4FEB60`) is the widget's last drawn rect (text extent, see rendering doc), and is skipped while a
slider drag is on.

**Hover does not move the keyboard focus.** The two coexist: in mouse mode the hovered item reacts to clicks, in
keyboard mode `+10` is the focused item. The highlight follows whichever mode is active (rendering doc).

### What activation does, per type (`0x45B460`)
| Type | Action 1 (Enter / left click) | Action 2 (Right) | Action 3 (Left / right click) |
|---|---|---|---|
| 4 go-to-page | switch page | - | - |
| 5 action | callback | - | - |
| 8 selector | step callback reads the direction | same | same |
| 9 text box | start editing (or custom handler) | - | - |
| 10 cycle | next value, wraps to first | next | previous, wraps to last; setter each time |
| 11 toggle | flip | flip | flip |
| 12 spinner | +1, wraps to min after max | +1 | -1, wraps to max |
| 13 slider | - | +1/16 | -1/16 |

## Options page layout (`0x4C47F0` on enter, `0x4C4840` per frame)
- The current tab lives in the page's hook record (`0x5D7368 +0C`): 0 Game, 1 Sound, 2 Graphics, 3 Direct3D. The
  tab buttons set it (`0x4C4C10`..`0x4C4C40`); entering the page resets it to Game.
- Every frame: hide all widgets, show the hook and Back, then the active tab's controls. The tab buttons: the active
  tab shows a **label** with the same text in place of its button (so it is not clickable and reads as selected);
  the other three show their buttons. Direct3D Options sits alone at row 390 and is only shown on the Graphics and
  Direct3D tabs.
- Then the visible controls are re-stacked top-down from y = 140 px, one row every 30 px, in list order. Tab row:
  420 px; Direct3D row: 390 px; Back: 455 px.
