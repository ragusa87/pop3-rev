# Messages: notification icons and the message dialog

The level's messages (narrative, objectives, information, alerts) appear as icons in a column right of the side
panel (the "i" icon bottom-left of the 3D view in a screenshot with the panel hidden). A message with text opens as
a modal dialog: a framed text box near the top of the view with one to three buttons ("OK" in the screenshot).
Part 1 is the logic, part 2 the original's look. Static analysis of `D3DPOPTB.EXE` (sha256 `3a5065c7…`), checked
against one French screenshot (text 611, level 1). Prior partial notes: `open-populous`
`pop3-rev-analysis.md` "Notifications" (the advisor messages `0x499D90`, the alert record `0x44D7F0`). Function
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

Other record fields: icon sprite ids (narrative 171, objective 175, information 174, battle 176...), icon size, a
tribe-colour variant byte for alerts.

### Who creates them
- Level scripts: `CREATE_MSG_NARRATIVE` / `_OBJECTIVE` / `_INFORMATION` (kinds 1 / 2 / 3; the operand indexes the
  text table `0x5AE310`), `CREATE_MSG_INFORMATION_ZOOM` (with a position). Ignored while user input is disabled
  (`DISABLE_USER_INPUTS`).
- Options applied to the message just created (script opcodes 1179-1189, each a flag on the slot):

| Opcode | Flag | Effect |
|---|---|---|
| `SET_MSG_TIMEOUT` | `+10` | expires after N turns |
| `SET_MSG_DELETE_ON_OK` | 0x200 | OK also deletes the icon; the dialog then has no Delete button |
| `SET_MSG_RETURN_ON_OK` | 0x400 | |
| `SET_MSG_DELETE_ON_RMB_ZOOM` | 0x800 | |
| `SET_MSG_OPEN_DLG_ON_RMB_ZOOM` | 0x1000 | |
| `SET_MSG_CREATE_RETURN_MSG_ON_RMB_ZOOM` | 0x100 | right-click zoom also creates a Return Zoom icon |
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
- Text: wrapped (`0x45EC10`, 512-char lines) into a block `tw` x `th`; lines left-aligned, one `ah` apart.
- Button height `bh = ah * 22/16`; button width = label width + 2 `bh`; gap between buttons `3 aw`; padding
  `pad = 1.5 aw`.
- Box width = `max(tw, buttons)` + 2 `pad`, rounded **up to whole frame tiles** (tile = hfx 1462); box height =
  `th + bh + 5 pad`, rounded up to tiles.
- Position: centred horizontally in the 3D view, top at view top + view height / 32 (near the top, as in the
  screenshot).
- Text block: centred horizontally in the box, top at box top + `bh`.
- Buttons: a row `ah * 12/16` above the box bottom. One button sits at the text block's left edge (screenshot: "OK"
  under the first line's start). Two or three are spread from the text's left edge to its right edge.

### Drawing (`draw_message_dialog` `0x525650`, from `draw_1`)
- Grow/shrink: centre and size go linearly from the icon rect to the box over `fps/5` frames (clamped 4-16,
  about 0.2 s); only the empty frame is drawn while animating.
- Open: the info-window frame (`0x523D40`, hfx 1450-1461, see-through over the 3D view), then the text in the
  body colour `0x89C6F4` (pale yellow in the screenshot), then the buttons (`0x4A2560`: gold plate, hover and
  pressed states) with their labels centred.

### Icons
Column at x = 0.156 x screen width (right of the 100 px panel at 640), 0.05 x width wide; icons fall in from a
random height and stack (`0x4314C0`, `0x431A80`). Hovering one shows its tooltip (texts 954-960). The per-frame
icon draw was not read further.

## Open
- The exact click rules per flag (`0x431140`, `0x431BB0`) and the icon fall/stack animation.
- Which key binding maps Return to OK.
