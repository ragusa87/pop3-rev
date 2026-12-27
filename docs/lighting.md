# Light, gamma and sky (2026-12-27)

Traced on `3a5065c7…` (D3D build), measured in the Docker rig (`mp1`, a level 23 save, 640x480, default zoom) with
`scripts/face_shade.py`. Implementable version: open-populous rev/camera.md "Object face shading", rev/terrain.md
"Sky (D3D)", rev/menus.md.

## Gamma
- Setting `0x89D16F` (i16, 256 = neutral), `CONFIG00.DAT` offset 151. Slider: `value = 150 * (gamma - 76)` over 0..65535
  (`0x4C4DB0` reads, `0x4C4DD0` writes then `0x4A3530` applies at once), so gamma runs 76..512.
- `set_gamma_ramp` 0x4A3440: `ramp[i] = min(max, base[i] * gamma >> 8)` for each of R, G, B, where `base` is the display's
  own ramp read at device creation (device `+0x6F8`) and `max` 0xFFFF (0xFF if that ramp is 8-bit). A straight
  multiplier on the hardware ramp, not a power curve; whole screen, panel included. Re-applied with every palette update.
- No slider when the device has no gamma control (device `+0x6F4` = 0: no driver support, `NOGAMMA` switch via `0x5D54E0`, renderer
  type 8) or is factory-calibrated (`+0xD10`): then a fixed ramp from the exe (`0x5CD2E8`) is set and the setting ignored.

## Object faces
- Same sun side as the terrain. Model x and z go to map x and z unturned at heading 0 (0x4708D0), and the sun is
  `sunX * n.x + sunBase * n.y + sunZ * n.z`: lit from +x, +z. The cell light byte (0x4BE230) grows when the ground
  rises towards +x or +z and a higher byte is darker (all 36 `bigf0` themes of the GOG install get darker with the
  column): slopes facing +x, +z are the bright ones.
- Depth darkening measured: adding the computed darkening back to each queued shade gives 27..39 in every band from 10
  cells before the focus to 8 beyond (expected 28..42; +-1 because the probe only knows the mean depth of a face).
- **The orange specular is computed but not drawn.** Specular is off by default (`0x5221E0`, and at each frame start) and
  only render-mode bit 0x8 turns it on; the model face cases only use 0, 0x10, 0x12, 0x40, all | 0x80. Live: model
  triangles with a specular colour sat in mode 0x82, specular off. Only mode 0x8A had it on (unit overlays, 0x468F22 / 0x469226).
- ui_cmd 0x2E-0x31 step ShadeRange (0..63) and ShadeStart (0..31) and rebuild the tables (0x401090). Both are also in
  `CONFIG00.DAT` (105, 106); a level load overwrites them.

## Sky
- `init_sky` 0x4B60D0: mode 2 = backdrop + two layers, 0 = backdrop only (a layer failed to load), 1 = palette-built
  texture (no backdrop, or missing device capability).
- Backdrop (0x517630): one quad, the texture stretched once over screen width x `sky_rows`, corners all white: **not
  dimmed**. The RGB gradient 255 -> 191 of 0x517420 is mode 1 only.
- Layers: X1 (row scale 0x100) then X2 (0xC0) through the same grid, so one scroll, one turn, one drift. Render mode 0x1C2:
  wrapped, texture alpha x vertex alpha, sent to the blended list (alpha test dropped), source alpha / inverse source
  alpha, no depth write. Live: 72 such triangles a frame = 2 x 36, the 6 of the left strip under the panel being skipped.
- `skylens.dat` (26 rows x 81 columns of i32 u, v; 8 screen pixels a step) is a plane in perspective, to within 1 unit:
  `x0 = 18183 * 40 / (35.10 - row)`, `u = x0 * (40 - col) / 40`, `v = 2751 - 1.7857 * x0`; 65 536 = one repeat.
- Drift: frame time `0x5CA85C` = ms * 64 (0x49CA8F), times (17, 9) >> 9 = (2.125, 1.125) units per ms. Live: 992 units in 5
  turns, 1002 computed. It goes on while the game is paused (turn frozen at 1599, scroll moving).
  The ms are wall-clock time between frames, so game speed does not change it either (from the code).
- `sky_rows` = render block `+0x2E` (0x88F032), from `VCONFIG0.DAT` (row = resolution, sub = preset 0 default, 1, 2 zoomed
  out, 3 zoomed in, 4 planet), eased with the preset. Row 0 (640x480): 195, 222, 0, 343, 222; live 195.
- Textures: PNG, 8 bits a channel. X1, X2 512x512 RGBA (one X1 is RGB); Xb RGB, 128x128 (three are 512x512).

Not measured: face shades while zoomed out (the rule only uses depth, and the camera distance never changes), and the
gamma ramp on a real display (the rig's device has no gamma control).
