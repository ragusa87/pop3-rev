# Encyclopaedia (in-game help window)

The book button at the bottom of the side panel (and `ui_cmd 0x16`, F1 in `open-populous` `shortcuts.md`) opens a
hypertext help window over the level. Part 1 is the logic (topics, links, history, what opens where), part 2 the
original's look. Static analysis of `D3DPOPTB.EXE` (sha256 `3a5065c7…`), checked against one French screenshot
(topic 5, Reincarnation Site). Function rows: `functions.tsv`, feature_area `frontend`.

## Part 1: logic

### Content: topics are language texts
- Topic N is language text **983 + N**, N = 0..87 (texts 983-1070). The current topic is stored as its text number
  in `0x749E08`.
- Texts use a small markup (parser `0x425400`, tag names at `0x59C0E8..0x59C128`, full-width variants for Chinese
  and Japanese):

| Tag | Meaning |
|---|---|
| `<t>...</t>` | title |
| `<r>` | line break (`<r><r>` = paragraph) |
| `<b>...</b>` | emphasis |
| `<a N>...</a>` | link to topic N |
| `<i N>` | inline picture N: hfx sprite from table `0x59BDC0` (21 entries; 0 wood, 5 occupants, 9-20 a 12-step rating bar...) |

- Data quirk: topic 46 (Command List) ends with `<a/>` instead of `</a>` (English, French, German and Spanish all have it); the link still works because the text ends there.

### Topic map
| N | Topic | N | Topic |
|---|---|---|---|
| 0 | Main Menu (links 63, 2, 12, 22, 39, 46) | 39 | Followers List (40-45) |
| 1 | Welcome page ("Populous Encyclopaedia") | 40-45 | Shaman, Brave, Warrior, Firewarrior, Preacher, Spy |
| 2 | The World (3-11, 75) | 46 | Command List (47-58) |
| 3-11 | Trees and Wood, Water, Reincarnation Site, Stone Head, Vault of Knowledge, Totem Pole, Wildmen, Boats, Balloons | 47-58 | Walk to point, Attack Enemy, Attack Enemy Building, Construct Building, Enter Hut, Gather Wood, Pick Up Wood, Guard, Enter Boat, Enter Balloon, Sabotage Building, Worship Object |
| 12 | Buildings List (13-21) | 59-62 | Magical Shield, Teleport, Bloodlust, Armageddon |
| 13-21 | Hut, Guard Tower, Warrior / Temple / Spy / Firewarrior training, Boat House, Balloon Hut, Guard Post | 63 | The Control Panel (64-73, 75, 76) |
| 22 | Spells List (23-38, 59-62) | 64-73 | Map and World View, Zoom To Fight, Commandee Toggle, Shaman icon, Query Button, Enemy Tribes Icons, Total Followers, Buildings / Spells / Followers Panel |
| 23-38 | Blast, Convert, Ghost Army, Swarm, Invisibility, Land Bridge, Lightning, Hypnotise, Tornado, Swamp, Flatten, Earthquake, Erode, Firestorm, Angel of Death, Volcano | 74 | "not discovered yet" message |
| | | 75, 76 | Mana, Spell Charge Rate |
| | | 77-87 | Forge World panel and its tools (Erode, Flatten, Landbridge, Hill, Valley, Raise, Lower, Wildmen, Trees, Obelisk) |

### Discovery gating (`0x59BE28`, 8 bytes per topic: check function, argument)
- No check (always open): menus, world, Shaman, Brave, the panel topics, basic commands.
- Spells 23-38, 59-62: open when the local player has the spell available (`0x4250F0` -> `0x4C29A0(spell, player)`).
- Buildings 13-21, Boats/Balloons, Warrior/Firewarrior/Preacher/Spy, Enter Boat/Balloon, Sabotage: open when the
  argument's **building type** is buildable for the local tribe (bit in `0x96070E + tribe*56`, `0x425110`). So the
  Warrior page needs the Warrior hut, Sabotage needs the Spy hut, Enter Boat the Boat House.
- A locked link is drawn in another colour and stays clickable, but clicking it opens topic 74 ("Information on
  this item is unavailable because you haven't discovered it yet") instead (`0x426AE0`).

### Opening and closing (`0x45DB60(arg)`: >0 open, <0 close, 0 toggle)
- Not available while the pause menu is open.
- On open, the topic follows the context (`0x45ED10`), first match:
  1. the pointer is over a panel widget: that widget's help id (1046-1056, `panel.md`);
  2. a thing under the pointer (pick `0x87CAC2`, then `0x87CACE`, then a thing on the cell under the pointer):
     person -> its type's page (`0x59D7F4`: wildman 9, brave 41 ... shaman 40); building -> `0x59D814` (huts 13,
     tower 14, the training huts, boat house 19, balloon hut 20, guard post 21, vault 7; building types 9-12 fall back
     to the Hut page); vehicle -> Boats or
     Balloons; scenery -> Trees (tree types) or Obelisk / Stone Head / Totem Pole (special scenery by sub-type);
  3. the cell under the pointer: Reincarnation Site area (cell flag 0x10000) -> topic 5, water -> topic 4;
  4. otherwise it stays on the last topic viewed (the topic survives closing; `init_all` resets it to topic 1 via
     `0x45DB50`).
  The context topic is pushed on the history like a link click.
- Open also saves the selected spell and a panel field, raises UI event 0x11 and, in single-player
  (`0x89C661` bits 0x2/0x8 clear), sends `tribe_cmd 0x1D`, which **pauses the game** (user-confirmed live: paused in single-player, not in
  multiplayer).
  Close restores them and sends `tribe_cmd 0x1D` again when `0x89C661` bit 0x2 is set.
- The same window is what the panel's "?" query mode opens (`panel.md`).

### Navigation (`0x45EA00`, on a click)
- **Link in the right (topic) box, then in the left (menu) box**: if the pointer is on a link, push the current topic
  on the history, show the link's topic (or 74 when locked), reset the scroll, play sound 0x6A.
- **Buttons** (down the right edge of the top-left box), widget kind byte `+0x0A`:
  - 0 Back: store the current topic at the history cursor, step back one.
  - 1 Forward: step forward one (only after a Back).
  - 2 Home: push the current topic, go to topic 1 (the welcome page, not the main menu).
  - 3 Close: `0x45DB60(-1)`.
- **Scroll bar** (right edge, kind byte with flag 0x20): the thumb's top cap scrolls -7 px, its bottom cap +7 px,
  its middle drags. Thumb
  length = track x box height / text height (at least the two arrow heights); text offset =
  (text height - box height) x thumb position / (track - thumb).
- **History** (`0x749EC0`, methods `0x425140` push, `0x425180` store at cursor, `0x4251E0` back, `0x4251C0`
  forward): 64 topic numbers; a push past the end drops the oldest; a push after going back discards the forward part.

## Part 2: original rendering

### Layout (`0x45E730` per frame, `0x45D8C0` boxes)
- The window uses the screen to the right of the side panel: free width F = screen width - panel width; margin =
  F/14 (F/28 when F <= 400), applied on all four sides.
- The rect is snapped to whole frame tiles (tile size = hfx sprite 1462), then split in half both ways:
  - **top-left**: always topic 0 (Main Menu), not scrollable;
  - **bottom-left**: the picture box;
  - **right** (full height): the current topic, scrollable; the scroll bar sits just right of it.
- Each box is the info-window frame (hfx 1450-1461, `panel.md`, drawn see-through over the 3D view), its content
  inset by one tile.

### Text
- Fonts: `0x87CBD0`[n] = `data/f00t<n>-0.dat` (f01/f02 for other languages, loader `0x42AD18`). Each laid-out
  segment keeps its own font index, set by the parser's tag switch (`0x425400`, tags from `0x425D60`):
  - title `<t>`: byte `0x8928D9`, set by `set_font_sprite_sizes` (`0x42BDE0`) to **f00t3** at 640x480 or more,
    else f00t4 (f00t3 'A' is 10x19, about twice the body's 6x10);
  - body, `</t>`, `<b>`, `</b>`: **f00t4** (`0x59BE14`; tag cases 2, 6, 7 of `switchD_004255b6`), and the colour
    does not change either, so bold looks exactly like body text;
  - links (`ency_draw_text` `0x426340`): unlocked f00t10, hovered f00t11 (both f00t4-sized), locked keeps the
    segment's font.
- Sprite-font text shows the font sprites' own palette indices: `ency_draw_text` draws through the plain glyph
  driver `0x591688` (draw `0x527A00` -> renderer +0x38, no colour; the coloured driver `0x591698` -> `0x52C300` ->
  renderer +0x3C is not used here). f00t3/4/10/11 are multi-colour palette sprites (f00t0 and f00t2 are one-value
  masks). So the title is f00t3's colours, body and `<b>` f00t4's, links f00t10/11's, a locked link f00t4's.
- The segment colour (`0x98489C` -> `0x415F70` RGBA from the palette) is still set: body `0x89C6F4`, link
  `0x89C6F7`, hovered link `0x89C6F6`, locked link `0x89C6F5`. It shows only on the system-font path (`0x493210`
  true: `0x451BA0` draws in it) and as the 1 px outline round a linked inline picture (`0x516860` with `0x5DA074`
  flag 0x4 -> `0x5168E0`, four 1 px fills; F6 while the mouse is inside, else F7, or F5 when locked).
  `reset_palette` (`0x42ADC0`, on every palette set) fills the table `0x89C6F4..0x89C701` with the
  entry of the current palette nearest (`0x526660`, squared RGB distance, palette bytes R,G,B) to: F4 (255,255,255),
  F5 (12,12,12), F6 (255,0,0), F7 (0,255,0), F8 (0,0,255), F9 (255,255,0), FA (255,0,255), FB (0,255,255),
  FC (0,0,194), FD (170,170,170), FE (117,117,117), FF (85,40,72), 0x89C700/701 (125,4,4). The title and `<b>` use
  no entry: their colours are the fonts'.
- Inline pictures `<i N>` are placed in the text flow.

### Picture box (`0x45DDF0`, table at `0x59A195 + 13 x text number`: kind byte + 3 parameters)
| Kind | Topics | Shows |
|---|---|---|
| 255 | menus, panel topics, Water, Mana | nothing |
| 0 | followers (parameter = animation: 93 shaman, 38 brave, 54 warrior, 25 firewarrior, 97 preacher, 24 spy) | the animated person in the player's colour (`set_human_anim_tribe_person`) |
| 1 | buildings (building type, scale) | the building's 3D model, turning (yaw = game turn x 32) |
| 2 | Boats, Balloons | the vehicle model, turning |
| 5 | Trees, Stone Head, Totem Pole, Obelisk | the scenery model, turning; Trees picks one of 6 tree models at random each time the topic changes |
| 6 | Reincarnation Site | the ring of 8 stones (model 0x18 at 8 angles around the box centre) |
| 4 | spells, Forge World tools | the spell's panel icon (`0x49DAF0`) |
| 3 | commands | nothing drawn (the parameter is unused here) |

### Buttons and scroll bar (`0x45E1E0`, `0x45E400`)
- Sprite ids are read from the hfx bank table (`0x59DF14`, 8 bytes per sprite), not pushed as literals.
- **Buttons**: four, stacked down the right edge of the top-left box. Cell = 1.5 x hfx 441 (16x19 -> 24x28);
  x = box right - 1.25 x cell width, first y = box top + cell height / 4, then every 1.25 x cell height.

  | Kind | Button | Icon | Pressed icon |
  |---|---|---|---|
  | 0 | Back | 439 | 447 |
  | 1 | Forward | 440 | 448 |
  | 2 | Home | 442 (house) | 450 |
  | 3 | Close | 441 (X) | 449 |

  Icons are dim purple, pressed ones bright cream, centred in the cell. The cell is a 9-slice frame (`0x4A2560`
  through `0x4A1F50`, order TL T TR L fill R BL B BR): normal 821-829 (`0x5CACC8`), hovered 830-838 (`0x5CACF8`,
  only when `0x897981` bit 0x4 is set), pressed 839-847 (`0x5CACE0`). Pressed = pointer in the cell with the button
  held (`0x984681` set, `0x984781` clear). hfx 443-446 (gold copies) are not used here.
- **Scroll bar**: drawn only when there is a thumb (`0x749E18` != 0), see-through, each sprite drawn twice. No track
  sprite and no fixed arrows: the thumb is the bar, in three parts - top cap hfx 451 (24x10, up triangle; 453
  hovered) = the -7 px "up arrow", bottom cap 452 (24x12; 454 hovered) = +7 px, middle 455 (24x1) repeated over every
  row between the caps = the drag area. Hover = pointer in the rect. Bar width = hfx 451's width.

### Sound
Sound 0x6A on every topic change (link, Home, Back, Forward, context open).

## Open
- `0x493210`: when true, text goes through `0x451B40` instead of `0x516D30` (probably a system-font path for
  multibyte languages).
- The bottom-left box ratio on screens other than 640x480.
