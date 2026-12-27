# What `popmm.dll` patches in the game

The community matchmaker (2.3.3.0, see [matchmaker-results.md](matchmaker-results.md)) changes the classic game in
memory at each launch, with its helper `popmm.dll` (76800 bytes, base 0x10000000). The files on disk are never
changed. Static reading of the DLL and of both exes (2026-12-27), every patch compared byte for byte with the user's
v1.03 files. Not run live.

## Mechanism

1. The matchmaker creates the game process **suspended** (MM `LaunchGameProcess` 0xA1AB18, creation flag 0x4).
2. It calls `poptb_exe(process)`; if that returns false the launch is abandoned.
3. Options: `poptb_exe_setres` when a resolution is set, `poptb_exe_stream` when recording or streaming is on.
4. The process is resumed: the game's first instruction already runs with the patches in place.

Each patch makes the page writable (`VirtualProtectEx`), writes (`WriteProcessMemory`) and restores the protection.
Most first compare the bytes in memory with the expected original ones (DLL 0x100013A0). A mismatch makes the
function stop and return false, except for the registry name and frame rate patches, which are just skipped.
New code goes into unused space: the zeros at the end of `.text` and the gaps of the exe header page (0x400019,
0x40010E, 0x400330).

**Only `POPTB.EXE` is really patched.** The DLL also exports `d3dpoptb_exe`, `d3dpoptb_exe_setres` and
`d3dpoptb_exe_fixtexture` for the Direct3D build, but this matchmaker imports only the three `poptb_exe*` functions.
All the D3D patches do fit our `D3DPOPTB.EXE` (`3a5065c7…`): every compared byte matches.

In the tables, **SW** = `POPTB.EXE`, **D3D** = the DLL's unused equivalent in `D3DPOPTB.EXE`.

## Cheats and developer tools off

The cheat mode is the flag `0x89C662` bit 0x80 (SW `0x884BFA`), set by typing the cheat code in the chat line.

| SW | D3D | change |
|---|---|---|
| 0x46871F | 0x4AEA3F | the comparison of the typed line with the cheat code is replaced by a jump over it (106 bytes): the code does nothing |
| 13 sites | 10 sites | the tests of the cheat flag test a zero mask instead, so the flag reads as off even if something sets it |

What each neutralised test guarded:

| SW | D3D | effect of the flag that is lost |
|---|---|---|
| 0x4A7E72 | 0x43EC42 | game speed (`tribe_cmd 0x15`) up to 32 extra turns; now always clamped to 0-4 |
| 0x4A01F1, 0x4A028A | 0x4894E1, 0x48957A | key bindings marked cheat-only (binding flag bit 0x2) in the keymap lookup |
| 0x4C5B48 | 0x4A37E8 | the developer settings menu (hold `O`, `docs/cheat.md`) |
| 0x464937 | 0x4AAC87 | `ui_cmd 0x12`, starts the playback of recorded commands (`0x4B36E0`) |
| 0x464C75, 0x464CB1 | 0x4AAF9F, 0x4AAFDB | `ui_cmd 0x3E`/`0x3F`, the speed stepper in a networked game: now always refused there |
| 0x464DBB | 0x4AB0E5 | `ui_cmd 0x43`, quick save during the tutorial |
| 0x464F79 | 0x4AB2A3 | `ui_cmd 0x51` |
| 0x4B30D8 | 0x4F0CA8 | the "saved / failed" banner of the automatic network checkpoint (the checkpoint is still written) |
| 0x464CE0, 0x464D29, 0x464D72 | - | the three quick load / save commands below, which are cut anyway |

## Commands removed

| SW | D3D | change |
|---|---|---|
| 0x464CD7, 0x464D20, 0x464D69 | 0x4AB001, 0x4AB04A, 0x4AB093 | `ui_cmd 0x40`, `0x41`, `0x42` (F8 and Shift+F8 load, F9 save) jump to the end of the case: a player can no longer make everybody save (`tribe_cmd 0x28`) or reload (`tribe_cmd 0x29`) the network checkpoint. The host's own desync recovery queues `0x29` itself and still works |
| 0x4921E9 | 0x4BA969 | in the "release a plan's workers" loop (D3D `0x4BA940`), a 3-byte test is erased. The branch after it then sees the result of the previous comparison and is always taken: **the loop does nothing** |

The second one changes the simulation. Removing a building plan (Shift + right click, `ui_cmd 0x79`, `tribe_cmd
0x11`) normally puts every worker on its roster (`+0x6A`, 20 slots) into person state 35 at once, then deletes the
plan. With the patch the plan is deleted and the workers are left to notice it themselves. All players of a game must
therefore have the patch, or the simulations differ.

## Information hidden or allowed

| SW | D3D | change |
|---|---|---|
| 0x4120B0 -> 0x563E2D | 0x504FDD -> 0x585A24 | building panel (`0x504BC0`), finished building: the last button cell (hover text 860) is present only when the building's tribe (`+0x2F`) is the local player |
| 0x411E51 -> 0x563E4B | 0x504D7B -> 0x585A42 | the same for a building under construction |
| 0x4658C0 -> 0x400330 | 0x4ABBEA -> 0x400330 | `process_cmd` refuses its second group of commands while the game is paused (`0x89C661` bit 0x2); `ui_cmd 0x5F`, open the chat line, is now exempt: **players can chat during a pause** |

## Timing

| SW | D3D | change |
|---|---|---|
| 0x4BA8A7 -> 0x400019, 0x40010E | 0x4A47BF -> same | the frame limiter's empty loop on `GetTickCount` (until `0x98E7E0`, SW `0x8537C8`) now calls `Sleep(2)` on each pass: the game no longer keeps a processor core at 100% |
| 0x8853FA | 0x89CE62 | frame rate limit 40 -> 80 (one byte). Done only if it already holds 40; the game writes that value during its own start (D3D `0x4A42CE`), so on a suspended process this is normally skipped, and the matchmaker writes 80 again once the game has started |
| 0x41F9B4 | - | the function that switches on a low frame rate (D3D `0x49CF90`, flags `0x96EAD4`) no longer does: camera flybys (24 images/s), the on-screen cinematics of a worship reward (20) and command playback (14) run at the normal limit |

The game's own setting for the limit is the registry value `DrawFrameRateLimit`, clamped to 12-60, so 80 is out of
reach without the patch. The turn rate (12 per second) is not touched by any patch.

## Identity and anti-cheat

| SW | D3D | change |
|---|---|---|
| 0x5AF2D1 | 0x5E0951 | registry path `software\Bullfrog Productions Ltd` -> `software\Populous Reincarnated`: matchmaker games keep their own settings, apart from the normal install |
| 0x513080, 0x979938 | 0x4B0DB9, 0xD0B9B8 | the window title comes from a new buffer: "Populous: The Beginning " plus 0 to 8 spaces, the number taken from the clock at launch, so an outside program cannot find the window by its exact title |
| 0x4BB016 | 0x4A4FA6 | the game's own `SetWindowText` call (localised title) is erased, to keep that title |
| 0x548490 -> 0x563FD0 | 0x55D6C0 -> 0x585FD0 | the program entry point first stores the address of `GetTickCount` and its first 4 bytes at 0x979930 (D3D 0xD0B9B0) |

The last one detects speed hacks: every check, the matchmaker reads the function's first bytes again and compares
them with the stored ones. A tool that hooks the clock to run the game faster changes them.

The same periodic check (MM 0xA1A4C0) also compares 0x163000 bytes of code from 0x401000 with the copy taken
after patching, the local player number, two flag bits of each tribe, the cheat flag, and 0x516 bytes of game
constants (skipped on maps that bring their own `constant.dat`). A difference closes the game with status 8.

## Optional: resolution (`poptb_exe_setres`)

| SW | D3D | change |
|---|---|---|
| 0x4DE2C0 (47 bytes) | 0x457D60 | on entering a game, the lookup of the chosen mode in the table of resolutions is replaced by the width and height given by the matchmaker, 8 bits per pixel (D3D: 16), then the chosen and current mode indexes (`0x749CF0`, `0x984590`) are set to 0 |
| 0x4DDFBF | - | the "same mode as now, nothing to do" shortcut is jumped over, so the mode is always set |

So any size works, not only the modes the game lists.

## Optional: recording and streaming (`poptb_exe_stream`, SW only)

It turns the screenshot function (SW `0x421AD0`, D3D `0x480400`) into a frame feed for an outside program
(`PopStreamer`, with ffmpeg):

- The folder name `SHOTS` (0x57C354) becomes `SHRAM`.
- 0x421B5A: the search for a free file number stops after number 00000. If that file is still there, no picture is
  written.
- A cave at 0x6541AC calls the function once per iteration of the network turn loop: at 0x4BB80D when the command
  line has `/h` (host loop), at 0x4BB762 otherwise (joiner's loop).

The result is a one-picture mailbox: the game writes `00000`, the reader takes it and deletes it, and the next turn
writes a new one. A slow reader loses pictures but never blocks the game. That the reader deletes the file is deduced
from the game side; `PopStreamer` itself was not read.

## Optional, unused: texture fix (`d3dpoptb_exe_fixtexture`)

D3D 0x5177B3: the constant written to `0x5DD328` at renderer start goes from 0 to 0.5. The value is added to or
multiplied into vertex coordinates by the drawing functions (16 readers, among them `0x42E68F` and `0x4675C2`): a
half-unit offset for cards that sample textures differently.

## For a reimplementation

Worth taking from the list: chat during a pause, no player-triggered save or reload in a networked game, no
dismissal button on other tribes' buildings, idle time given back to the system, a free resolution and frame rate.
The rest only hardens a closed program against its players.

## Open

- Why the plan-removal loop was cut (0x4921E9). What it does is certain, the reason is not.
- `ui_cmd 0x51`'s own purpose.
