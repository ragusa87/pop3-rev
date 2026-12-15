# Level 10 plaza round the reincarnation site: sea-coloured patches or plain land?
Source: open-populous docs/todo/terrain.md:23 ("`levl2010.dat` (theme 25): the flat plaza round the reincarnation
site at cell (18,126), raw height 88, blend 0, reads patches of sea colours ... Confirm the original shows the same
there before changing anything")
Status: NOT portable - screenshot-derived. Rejected by the open-populous clean-room review (2026-12-15): a spec
must not rest on the original's rendered picture. The open-populous [spec] item was restated as a static trace (or a
live read of the `bigfade` row the land branch picks); answer it that way, not from this note.

## Answer
The original draws the plaza as **plain land**: pale cream/sand with light grey mottling, no sea-coloured blotches.
Sea-blue only starts at the plaza's edge, on the shore slope cells where the height falls from 88 to 0 (heights
about 3-63 in the cells east of x = 20), and on the height-1 hollow west of the plaza (x 12-16, z 126-2). So our
blue patches on the height-88 cells are **not faithful**: the land branch there must not reach `bigfade`'s
water-authored rows. Whatever floor or clamp the original has (the exe trace found none, terrain-textures.md "Flat
low platforms"), its result on a flat height-88, blend-0 cell is land colour only.

Pixel measurement on a 1280x960 frame at turn 7 (sim paused by the opening dialog, heights exactly as loaded):

| Area | Average RGB | Blue-dominant pixels (B > R+20, B > G) | Dark sea-blue pixels |
|---|---|---|---|
| plaza, west of the tall building | 181,172,145 | 0.6 % | 0 % |
| plaza, around the braves at (17,125) | 172,163,141 | 1.3 % | 0.4 % |
| plaza, far side | 167,156,138 | 1.8 % | 0.8 % |
| shore slope in front of the plaza | 99,106,98 | 32.6 % | 29.0 % |
| open sea | 33,56,86 | 100 % | 99.9 % |

The 1-2 % are isolated pale blue-grey specks (single texels in the sand detail), not patches.

Side observation (behaviour only): this level lowers the player's village area to sea level within the first
couple of thousand turns (all watched plaza cells read height 0 at turn 1994 while the level sat unplayed, and the
level was lost with the whole tribe drowned). A look at "the plaza" therefore only means anything in the first
turns; our level-load picture corresponds to the original's turn-0 frame.

## Evidence
- Rig: Docker/Wine/Xvfb, `D3DPOPTB.EXE -allres`, Wine desktop 1600x1200, in-game resolution switched to 1280x960 from
  the in-level Options > Affichage (the change applies at once in a running level). Level 10 started with
  `set_star_map_level.py 10` at the star map, restarted once with "Recommencer niveau" to get a turn-7 frame.
- Cell heights read live from the cell table (`0x8A03F0`, 16 bytes a cell, `+8` u16 height) at turn 7: (18,126) =
  88; the plaza block x 11-20, z 121-125 is all 88; x 11-16, z 114-120 is a lower 56 terrace; x 12-16, z 126-2 is a
  height-1 hollow; heights fall 63 / 23 / 3-48 / 0 across x 19-22. Matches open-populous' reading of the file.
- Camera: `cam_focus.py 18 124`, `cam_yaw.py 1280` (also looked from yaw 256, 768, 1792: same picture). Screen
  points were mapped to cells with the cursor pick (`0x87CABE`, `scripts/pick.py`): (17,125) is the plaza spot where
  the braves stand; the blue band in front is x 20-22.
- The 56 terrace (x 11-16, z 114-120) also reads cream/grey with darker grey mottling, 0 % blue-dominant pixels.
- Screenshots (Bullfrog art, scratchpad only, not committed): `live/s19.png`, `live/s22.png`, `live/s22c.png` in the
  session scratchpad.
- Caveat: in this rig the game never loads the level's `al0-X.dat` alpha table (cheat.md "Alpha table fallback in
  the rig"); that table colours alpha sprites, not the terrain texture, so it should not affect this check
  (unverified). The terrain itself shows the theme's own colours (green hill, cream lowland, blue sea).

## Port to open-populous (later)
- specs/terrain-textures.md "Flat low platforms": replace "Possibly faithful; not confirmed against the original"
  with: checked live 2026-12-15 on level 10 at turn 7 - the original shows the height-88 plaza as plain sand-cream
  land (about 1 % stray blue-grey specks), sea-blue only on the shore slope (heights below ~63) and the height-1
  hollow; so the land branch needs a guard that keeps a flat blend-0 cell 35 rows above the land row out of the
  water-authored `bigfade` rows (the exact guard is untraced: either a floor on the displaced row at
  `BIGFADE_LAND_ROW` for land cells, or a smaller jitter near the shore).
- todo/terrain.md: remove the `[spec]` item; add "[ ] Land texture: on a flat land cell the `disp` jitter must not
  pull the `bigfade` row into the water-authored rows (level 10's plaza at (18,126), height 88, blend 0, shows
  plain land in the original); find the exe's guard (static trace of the land branch's row clamp) or clamp at the
  land row for land cells."

## Catalog rows (coordinator merges)
None (no new exe addresses traced).
