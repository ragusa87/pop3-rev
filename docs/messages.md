# Messages: notification icons and the message dialog

The level's messages (narrative, objectives, information, alerts) appear as icons in a column right of the side
panel (the "i" icon bottom-left of the 3D view in a screenshot with the panel hidden). A message with text opens as
a modal dialog: a framed text box near the top of the view with one to three buttons ("OK" in the screenshot).
Part 1 is the logic, part 2 the original's look. Static analysis of `D3DPOPTB.EXE` (sha256 `3a5065c7…`), checked
against one French screenshot (text 611, level 1). Prior partial notes: `open-populous`
`rev/ui.md` "Notifications" (the advisor messages `0x499D90`, the alert record `0x44D7F0`). Function
rows: `functions.tsv`, feature_area `frontend`.

The dialog **does** render like the Encyclopaedia: same info-window frame (hfx 1450-1462, tiled, see-through),
same body text colour, same button drawer (`0x4A2560`).

## Part 1: logic

### Message slots (`0x683B92`, 32 slots of 45 bytes; live list `0x683B74`)
| Offset | Field |
|---|---|
| `+00` | age (turns since created) |
| `+08`/`+0C` | icon placement values from the kind table, `+0C` with a random part (not fully read) |
| `+10` | timeout in turns (0 = none); at 0 the slot expires |
| `+12` | dialog text number (`langNN.dat`) |
| `+14` | zoom position (map cell) |
| `+1C` | creation serial |
| `+20` | kind (0 = free) |
| `+21` | flags (below) |

Creating a message (`0x430BD0(kind)`): take a free slot; when all 32 are used, or the kind's own cap is reached,
the oldest deletable one goes. Sound 0xE3 plays. `0x430E40(slot, text)` attaches dialog text (flag 0x10).

### Kinds (table `0x59CAF8`, 28 bytes each)
| Kind | Name (tooltip text) | Timeout | Max at once | Initial flags |
|---|---|---|---|---|
| 1 | Narrative (954: "click: display level narrative") | none | 1 | 0x40 |
| 2 | Objective (955: "click: display objective, right: zoom to it") | none | 1 | 0x40 |
| 3 | Information (956: "click: display information, right: zoom, Shift+right: delete") | none | - | 0xC1 |
| 4 | Spell Cast Alert (957) | 500 | - | 0x29C1 |
| 5, 8 | Battle Alert (958) | 500 | 8 | 0x29C1 |
| 6 | Worship Alert (959) | 500 | 8 | 0x29C1 |
| 7 | Return Zoom (960: "zoom back to your previous location") | 100 | - | 0x28C1 |
| 9 | Battle Alert variant | 250 | 8 | 0x29C1 |

Other record fields: icon size; `+0x0C` a character and `+0x0D` (dword) the icon picture mode read by
`draw_message_icon` `0x49F9C0`: 3 = sprite `+0x11` normal / `+0x13` pressed (171 narrative, 175 objective, 174
information, 172 worship, 176 / 179 / 178 the three battle alerts), 2 = the slot's spell icon (spell record
`+0x10`/`+0x14`; spell cast alert), 1 = the character `+0x0C` ("R", return zoom) in the panel font; `+0x15` the
tooltip text (954-960); `+0x17` the battle variant; `+0x18` flags (0x40 has a zoom position, 0x80 accepts a
timeout).

### Icon drawing (`0x49F9C0`, per slot, from `messages_frame`)
Small-button 9-slice frame (hfx 1005-1013 normal, 1014-1022 pressed: slot flag 0x2, or its dialog open or
growing), the picture above centred on it; slot flag 0x20 (has a zoom target) adds hfx 177 near the right edge;
slot `+0x1F` (tribe + 1) draws that tribe's colour on the icon: a translucent bar along the bottom, inset
max(3, w/16) from the sides and bottom, max(5, h/8) high, with a 1-px opaque outline (`0x49f9c0` row). Ported to
open-populous 2026-12-23: rev/ui.md "Alerts, group numbers and tower coverage".

### Who creates them
- Level scripts: `CREATE_MSG_NARRATIVE` / `_OBJECTIVE` / `_INFORMATION` (kinds 1 / 2 / 3; text = u16 table
  `0x5AE310`[operand], 156 entries, not an offset: 78 -> 611), `CREATE_MSG_INFORMATION_ZOOM n x z angle`
  (`0x491040`: kind 3, zoom target the cell centre `((x & 0xFE) + 1) << 8`, return point = current camera, timeout 3000, flags
  0x1000 | 0x2000 | 0x200 | 0x400). All of them, and `OPEN_DIALOG`, are skipped while `0x89C66C` bit 0 is set:
  the `AUTO_MESSAGES OFF` flag (`0x48E6F1`), not the input lock (`0x89C669` bit 0x20000000) - level 1 creates
  its first message while user input is still disabled.
- Options applied to the message just created (script opcodes 1179-1189, each a flag on the slot):

| Opcode | Flag | Effect |
|---|---|---|
| `SET_MSG_TIMEOUT` | `+10` | expires after N turns |
| `SET_MSG_DELETE_ON_OK` | 0x200 | OK also deletes the icon; the dialog then has no Delete button |
| `SET_MSG_RETURN_ON_OK` | 0x400 | |
| `SET_MSG_DELETE_ON_RMB_ZOOM` | 0x800 | |
| `SET_MSG_OPEN_DLG_ON_RMB_ZOOM` | 0x1000 | |
| `SET_MSG_CREATE_RETURN_MSG_ON_RMB_ZOOM` | 0x100 | after a right-click zoom the same icon becomes a return one (0x200000): the next right click restores the view of when it was created, then deletes it |
| `SET_MSG_OPEN_DLG_ON_RMB_DELETE` | 0x4000 | |
| `SET_MSG_ZOOM_ON_LMB_OPEN_DLG` | 0x2000 | |
| `SET_MSG_AUTO_OPEN_DLG` | 0x20000 | the dialog opens by itself once the icon has arrived (68 uses: most story messages) |
| `SET_MSG_OK_SAVE_EXIT_DLG` | 0x100000 | OK / Save / Exit buttons instead |

  Only `RETURN_ON_OK`, the RMB variants and `ZOOM_ON_LMB` are unused in the shipped levels; their exact handling
  (`0x431140` click, `0x431BB0` after-close) was not read line by line.
- The game itself: alerts (`0x44D7F0`, spell cast, battle, worship), advisor tips (`fire_advisor_message_once`
  `0x499D90`, a plain text message with auto-open). Timed events can open a dialog directly (`0x44A050`, no icon).
- Unused script opcode `OPEN_DIALOG` (1114, `0x48D3E2`) opens a dialog directly with text from `0x5AE310`.

### Opening the dialog (`open_message_dialog` `0x4AF440(type, text)`)
- From a message: a left click on its icon (`0x431140`), or automatically (`0x4314C0`, per frame) for a message
  with text and flag 0x20000 once its icon has landed.
- Type, chosen from the slot flags:
  - 0x100000 -> type 1: **OK, Save, Exit**;
  - else flag 0x1 (Information and alerts) without 0x200 -> type 2: **OK, Delete**;
  - else type 0: **OK** (narrative, or `DELETE_ON_OK`: the screenshot's case).
- Opening resets the mouse buttons, sets "input locked to the dialog" (`0x89C669` bit 0x10000000) and starts the
  grow animation from the icon's rect (`0x4AFAC0`; from the top-left corner (0,0) when there is no icon).
- **The game stops while the dialog is up**: `main_loop_outer` skips the game turn while the dialog state is 2
  (open) or 3 (growing) and calls `0x4AF640` instead, which in single-player also queues the pause
  (`0x479F00(0xA, player, 1)`). This matches the live observation "an intro dialog pauses the turn counter until
  Return" (`cheat.md`).

### Buttons (`message_dialog_click` `0x4AF780`, from `process_cmd` with the click position)
Every button plays sound 0x6A. A click outside the buttons but on the dialog's own icon counts as OK.
| Button | Text | Effect |
|---|---|---|
| 0 OK | 227 | close, unpause (`0x479F00(0xA, player, 0)`), unlock input (`0x4AF1C0(0x10)`), after-close action on the icon (`0x431BB0`: deleted when `DELETE_ON_OK`) |
| 1 Save | 278 | single-player only: quick save (`0x442CD0(0)`), then a one-line on-screen result message (formats `0x5CDC18` ok / `0x5CDC08` failed); the dialog stays |
| 2 Exit | 279 | close like OK, then send `ui_cmd 0x9B` (Esc): opens the pause menu |
| 3 Delete | 323 | close like OK and delete the icon (flag 0x200) |

After OK/Delete of an icon-born dialog the box shrinks back into the icon (state 4). Esc while the dialog is up
sends `ui_cmd 0x9B`; Return also dismisses it (live, `cheat.md`).

### Dialog state (`0x89BB81` record)
`+0` state: 0 none, 2 open, 3 growing, 4 shrinking. `+1` type, `+2` result (1 OK, 2 Exit, 3 Delete), `+5` origin
icon slot (0xFF = none), `+6` animation flag, `+7` animation step, `+8` text number, `+0A`.. box/text/button rects,
`+6E` button ids, `+71` button count.

## Part 2: original rendering

### Layout (`0x4AFB00`, all sizes from the dialog font's letter "A": `aw` width, `ah` height)
- Font: the in-game `f00t` font picked by resolution (`0x8928DE`).
- Text: wrapped (`0x45EC10`, 512-char lines) at width `W - 12W/32` (W = 3D view width `0x88F02A`, `0x4AFEF1`)
  into a block `tw` x `th`; lines left-aligned, one `ah` apart.
- Button height `bh = ah * 22/16`; button width = label width + 2 `bh`; gap between buttons `3 aw`; padding
  `pad = 1.5 aw`.
- Box width = `max(tw, buttons)` + 4 `pad` (corrected 2026-12-08, was "+ 2"), rounded **up to whole frame tiles** (tile = hfx 1462); box height =
  `th + bh + 5 pad`, rounded up to tiles.
- Position: centred horizontally in the 3D view, top at view top + view height / 32 (near the top, as in the
  screenshot).
- Text block: centred horizontally in the box, top at box top + `bh`.
- Buttons: a row `ah * 12/16` above the box bottom. One button sits at the text block's left edge (screenshot: "OK"
  under the first line's start). Two or three are spread from the text's left edge to its right edge.

### Drawing (`draw_message_dialog` `0x525650`, from `draw_1`)
- Grow/shrink: centre and size go linearly from the icon rect to the box over `fps/5` frames (clamped 4-16,
  about 0.2 s); only the empty frame is drawn while animating.
- Frame tiles (2026-12-08): corners 1450-1453, fill 1462; top/bottom edges alternate per tile i = 1..cols-2 (odd i
  1455/1457, even i 1454/1456); left/right edges do not alternate (1459/1461 when cols is even or <= 2, else
  1458/1460). Font: 0x8928DE = 3 (f00t3, "A" 10x19) at 640x480 or more, else 4 (f00t4, 6x10). Button labels 227 OK,
  278 Save, 279 Exit, 323 Delete. OK/Delete shrink back to the icon only when the dialog grew from one; Exit does not.
- Open: the info-window frame (`0x523D40`), then the text, then the buttons (`0x4A2560`, opaque, hover and
  pressed states) with their labels centred.
- Frame `0x523D40`: sets `0x5DA074` bit 0x8 for every piece. Corners and edges via `0x5162E0` (native size), then
  the fill: one quad of hfx 1462 (`0x47DFD0`, bank `0x9910E8`) over the inner `(cols-2)*tw x (rows-2)*th`, quad
  flags |= 0xC: repeat (0x4F995C: with bit 0x4 / 0x8 the quad keeps the caller's u / v extent, the inner size
  in pixels, instead of the sprite's own width / height). In `0x4F95A0`, flag 0x8 with the default colour table
  (`0x5D5708 == 0x974560`, set by `0x516270`) gives blend mode 0x51 and vertex colour `0x5D570C << 24 | 0xFFFFFF`;
  `0x5D570C` is 0x55 by default (exe data) and after every pause-menu text pass. `set_renderer_state` `0x47D6F0`:
  SRCBLEND 5 SRCALPHA, DESTBLEND 6 INVSRCALPHA (2 ONE with mode bit 0x200), mode bit 0x40 -> TEXTUREMAPBLEND 4
  MODULATEALPHA if `0xAFC2F4`+0xD08, else 2. The pieces' bytes (151-156) are read as palette colours here
  (not through the alpha table although 1450-1462 lie in the alpha id range): frame = 1/3 sprite colour + 2/3
  scene. The 8-bit path does the same through `ghost0-X.dat` (`ghost[sprite*256 + bg]`, fitted 0.34 / 0.66 on
  themes 0 and c). Checked on a user screenshot (theme c, below 640x480, 27 colours): the box colours
  (203,185,172) and (168,176,186) are exactly `ghost0-c[151..156*256 + sky]`; its glyphs are f00t4's
  (`0x42BDE0`: f00t3 only when w*h >= 307200).
- Text and labels: font `0x87CBD0[0x8928DE]` through the plain glyph driver `0x591688` (`0x516D30`), so the
  glyphs' own palette indices (f00t3: 197/159/157, edges 236-238; f00t4: 152/150/130) in the level palette.
  `0x98489C = 0x89C6F4` is set but only the system-font path (`0x493210` -> `0x451BA0`) uses it.

### Icons: column, falling and stacking (`0x431C40` physics, `0x431A80` order, both per frame)
- Column at x = 0.156 x screen width (right after the 100 px panel at 640), icons 0.05 W wide (32 px) and
  25/480 of the height tall (25 px). Hovering one shows its tooltip (texts 954-960).
- Order (`0x431A80`): a list sorted by age, oldest first. The oldest sits on the **bottom of the screen**, each newer
  one rests on the one before it: the stack grows upwards from the bottom-left of the 3D view.
- Physics, per **rendered frame** (so frame-rate dependent), y and velocity in 1/65536 of the screen height:
  - a new icon starts at y = 0 (top of the screen) with a downward speed `v0 = 8/480 x (1 + random 0..0.5)`
    (1092..1638);
  - every frame `y += v`, then `v += 0x555` (1365: gravity of 10 px/frame² at 480 lines);
  - floor = the top of the icon below it (or the screen bottom); on reaching it, y snaps to the floor and the icon
    is marked "touched" (flag 0x80000);
  - if `v > 0x555` it bounces: `v = -v x k / 256` with the kind's restitution k (table `0x59CAF8 +2`: 100
    narrative/objective/information/worship, 64 alerts, 32 return zoom) and sound 0xE4 plays. If the icon below is
    itself still moving (not resting on its own floor), the speed is passed down to it instead and this one stops;
  - an icon moving up that hits the one above it passes its speed up the same way;
  - when `v <= 0x555` at the floor it rests (flag 0x40000).
- A dialog with auto-open starts growing at the **first touch**, while the icon is still bouncing.
- Deleting or expiring a slot re-sorts the list; the icons above then fall onto the gap with the same physics.

### Bounce as a function of the impact speed
Units: 1/65536 of the screen height per frame (1 px at 480 lines = 136.5 units); `G = 1365` (10 px/frame²),
`e = k/256` (100, 64 or 32 out of 256). The per-frame rule above gives, exactly (integer maths, `>>8` floors):

```text
impact speed V (the speed on the frame the icon reaches its floor):
  if V <= G: rest, done (no sound)
  else (sound 0xE4):
    U  = floor(V*k/256) - G          upward speed of the first frame after the bounce (<= 0: no visible lift)
    peak frame  n* = floor(U/G) + 1
    peak height H  = n*·U - G·n*(n*-1)/2            (above the floor)
    frames in the air n = ceil(2U/G) + 1             (the landing frame included)
    next impact V' = (n-1)·G - U                     (= U plus a rounding of 0..G)
    repeat with V = V'
fall of a new icon (start y = 0, speed v0 = 1092..1638) onto a floor F:
  first n with n·v0 + G·n(n-1)/2 >= F;  V = v0 + (n-1)·G   (about sqrt(v0² + 2·G·F))
```

Continuous approximation: `V' ≈ e·V - G/2`, so `V_i + c = e^i (V_0 + c)` with `c = G / (2(1 - e))`, and the
number of bounces is the first `i` with `V_i <= G`. Peak height `≈ U²/(2G) + U/2`.

Checked against the live log: V 13684, k 100 -> U 3980, peak 7845 at frame 3, 7 frames in the air, V' 4210 ->
U 279, peak 279, 2 frames, V' 1086 <= G: rest. Every logged frame is reproduced.

At 480 lines (px, px/frame, frames; a new icon hits its floor at 78-98 px/frame after 8-10 frames, lower in a
taller stack):

| Impact | k 100 (narrative, info, worship) | k 64 (alerts) | k 32 (return zoom) |
|---|---|---|---|
| 60 px/f | 17 px up, 4 f; then rest | 5 px, 3 f | no lift |
| 80 px/f | 34 px, 6 f; 1 px, 2 f | 10 px, 3 f | no lift |
| 100 px/f | 57 px, 7 f; 2 px, 2 f | 20 px, 5 f | 2 px, 2 f |
| 120 px/f | 88 px, 9 f; 7 px, 3 f | 30 px, 6 f | 5 px, 3 f |

The physics runs per rendered frame: at a higher frame rate everything (fall and bounces) is faster in real time.

### Live check (2026-12-04, tutorial, `mesurements/message_icons_fall.log`, `scripts/watch_message_slots.py`)
Frame by frame, the memory log matches the code: the tutorial's first message (narrative, the book-shaped icon)
starts at y 0 with v 1399, gains 1365 per frame, hits the floor after 10 frames (about 0.3 s at the rig's ~35 fps)
at v 13684, bounces at -3980 (= -13684 x 100/256 + 1365), touches again at +4210 -> -279, then rests at y 62124
(bottom at 480). The dialog state goes to "growing" on the first touch. The second message (information, the "i"
icon) falls the same way and lands on the first (floor 58712 = 62124 - 3412, screen y 430), bouncing itself because
the one below is at rest. A 60-frame screen burst shows the same path (y about 12, 105, 290, 405, back up to 390,
then 430) and the dialog growing out of the icon.

## Open
- The exact click rules per flag (`0x431140`, `0x431BB0`).
- Which key binding maps Return to OK.
