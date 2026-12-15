# d7vk (Direct3D 7 over Vulkan) as the original's Direct3D layer under Wine
Source: open-populous docs/todo/tooling.md:6 ("Try d7vk (Direct3D7 over Vulkan) as the original's Direct3D layer
under Wine, for live checks of rev/README.md facts: does it run the original at all, is it more correct or faster
than Wine's built-in d3d7; write the result down either way")
Status: answered (runs the original, menus to in-level; same speed and same picture as wined3d in this rig; one
config option makes it crash)

## Answer
- **It runs the original.** d7vk v2.5 (tagged release `d7vk-v2.5.zip`, `x32/ddraw.dll`, sha256
  `44ac0da4579d77107deb62a10e9ef8ad53e90c83e21499af4229b6a00a4e4245`) ran `D3DPOPTB.EXE -allres` through the splash,
  main menu, intro video, the 3D star map and a whole level 1 session (tutorial dialogs, flyby, a discovery
  cinematic) at 640x480. d7vk reports the game's interface as **"D3D5 compatibility mode"** (the exe uses the
  DirectX 5 era interfaces through DirectDraw4, not D3D7), a 640x480 R5G6B5 back buffer, and warns about the menus'
  8-bit display mode and one unhandled render state (26). No missing geometry or textures were seen.
- **Not faster here, not visibly more correct.** Same level, same camera (cell (4,109), yaw 0), same building
  discovery cinematic, same 640x480, same copied prefix, only the ddraw.dll swapped:

  | Layer | fps over the 126-frame cinematic | turns/s |
  |---|---|---|
  | d7vk 2.5 -> Vulkan (llvmpipe/lavapipe, software) | 17.6 | 11.9 |
  | Wine 11.21 built-in ddraw/wined3d -> OpenGL (llvmpipe, software) | 17.5 | 12.1 |

  Both are CPU-rendered in the container (no GPU, no `/dev/dri`), so this says nothing about a real GPU. The two
  in-level frames are the same picture to the eye (terrain, sky, sea, sprites, panel); the only difference spotted
  was a chimney smoke puff present in one frame and not the other, which is timing, not rendering (unverified).
- **One crash, twice at the same address, caused by a setting.** With the game folder's `dxvk.conf` setting
  `ddraw.forceLegacyPresent = True` (written earlier on the host for d7vk issue 104, the invisible cursor), the game
  died a few seconds into the level when the tutorial message's OK was clicked: "Unhandled page fault on read
  access to 00000004 at address 78791C64", inside d7vk's own ddraw.dll (mapped 0x786E0000-0x78DD1000, so offset
  0xB1C64), two runs out of two. Without that `dxvk.conf` the same steps ran a full session (OK click, cinematic,
  camera pokes) with no crash. One earlier run also ended at the first level frame with "DxvkSubmissionQueue:
  Timeout occured, GPU likely hung / VK_ERROR_DEVICE_LOST", most likely lavapipe compiling the first pipelines
  too slowly (not reproduced in the next three runs).
- **Install gotcha:** d7vk forwards plain DirectDraw to "the system ddraw.dll" (`GetProxiedDDrawModule`). Copying it
  over `syswow64/ddraw.dll` makes it load itself: the game hangs at 100 % CPU with no window, or exits. Leave Wine's
  ddraw in `syswow64`, put d7vk's `ddraw.dll` beside the exe, and set `WINEDLLOVERRIDES="ddraw=n,b"`.
- **Verdict for this repo:** usable as an alternative renderer for live checks, but nothing to gain in the
  container (same speed, same look); on the host with a real GPU it may be faster (untested). Keep wined3d as the
  default rig; use d7vk only without `forceLegacyPresent`.

## Evidence
- Container: Arch, Wine 11.21 (WoW64), no GPU; `vulkan-swrast` + `vulkan-icd-loader` + `vulkan-tools` installed with
  pacman inside the running container only (not in the Dockerfile); `vulkaninfo` then lists "llvmpipe (LLVM
  23.1.5)", Vulkan 1.4. d7vk's log: "Found device: llvmpipe ... (llvmpipe 26.3.2)", it reports a fake "AMD Radeon RX
  6700 XT" to the game.
- The default prefix `~/.wine` was not changed: everything ran in a copy at `/tmp/pfx7` inside the container
  (deleted afterwards), launched from inside the copied game folder (so in these runs the game also found its own
  data folder, unlike the default rig, see cheat.md "Alpha table fallback in the rig").
- The host already had a tuned `dxvk.conf` in the game folder (comments about D7VK, `forceLegacyPresent` for the
  cursor), so the user had tried d7vk on the host before; the cursor was visible in-level here without it.
- fps from the new `scripts/watch_cinematic_rate.py` (stage counters step once per drawn frame, see
  docs/pending/discovery-cinematic-rate.md), fired with trigger #1839 on level 1. Logs and screenshots in the
  session scratchpad `d7vk/` (`cine_d7vk3.log`, `cine_wd3d.log`, `cmp.png`; Bullfrog art, not committed).

## Port to open-populous (later)
- todo/tooling.md: remove the `[spec]` d7vk item. Optionally record in the rig notes (pop3-rev cheat.md is the
  right place, not open-populous): "d7vk 2.5 runs the original (D3D5 mode) - no gain in the CPU-only container;
  install beside the exe with ddraw=n,b; never with ddraw.forceLegacyPresent (crash at d7vk+0xB1C64)".

## Catalog rows (coordinator merges)
None. Suggested cheat.md section "d7vk under Wine, live (2026-12-15)" with the four bullets of the Answer.

## Host follow-up (2026-12-15, real GPU, ported)
See `docs/cheat.md` "d7vk under Wine, live": retail exe needs emulateFrontBuffer + forceLegacyPresent +
forceMultiThreaded; GOG exe clean with no config. Ported to open-populous rev/README.md "Sources"; todo/tooling.md
item closed.
