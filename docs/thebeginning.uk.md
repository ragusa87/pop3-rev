# The community versions (thebeginning.uk): 1.5 Enhanced Edition and the Multiverse Launcher

**Nothing here describes the original game.** This file keeps the two community versions apart from the rest of
the repo, which documents the 1998 game (v1.03). Never copy a behaviour, constant or address from here into
`functions.tsv`, the other catalogs or a spec as if it were the original's.

Sources: the site's pages (linked below), the 1.5 installer (build 4479) and the Multiverse Launcher installer
(3.7.1), unpacked and read statically on 2026-12-27. **Neither was run.** Each part says where it comes from:
**[site]** the authors' own notes, **[binary]** read in the files, **[matchmaker]** read in the community
matchmaker 2.3.3.0 (see [network/matchmaker-results.md](network/matchmaker-results.md)).

## Two products, two methods

| | 1.5 Enhanced Edition | Multiverse Launcher |
|---|---|---|
| Aim [site] | multiplayer, up to 8 players, co-op campaign | single player: campaigns, fixes, mods |
| Program | `pop3.exe`, **rebuilt from source** (the site: a branch of the game's alpha code) | `popTBM.exe`, **the original software-renderer exe**, plus an injected `Populous.dll` |
| Addresses of this repo | do not apply | apply (those of `POPTB.EXE`, via `poptb_map.tsv`) |
| Network | own UDP code, no `WEANETR.DLL` | the original's |
| Scripts | Lua 5.3.5 | LuaJIT 2.1 (`lua51.dll`, Lua 5.1 API) |
| Needs the original installed [site] | no | yes |

A difference between 1.5 and 1.03 can therefore come from the alpha branch as well as from a deliberate change:
1.5 is not evidence of what 1.03 does.

## Clean-room warning: 1.5 is off-limits for implementation

1.5 appears to be built from Bullfrog's own source: the site calls it a branch of the alpha code, the exe carries the
debug path of a source build, and its internal names look like the studio's. That is an inference. How the authors
got the code, and whether they had permission, is not known: nothing read here says.

- Do not disassemble 1.5 to learn how the game works, and do not use it to settle a question about 1.03.
- Do not copy its internal names, constants or script API into the catalogs, the specs or `open-populous`. Those
  below only record what this version is.
- What a player sees, as the site describes it, may be referred to.
- Multiverse patches the original exe and does not appear to depend on that source. Its DLL is still its authors'
  work: take leads from their notes, then confirm them in the 1.03 exe.

## 1.5: what is new for the player [site]

- **Eight tribes**: cyan, pink (magenta), black and orange join blue, red, yellow and green. Up to eight players.
- **Game modes**: the two-player co-op campaign "War of the Gods"; "Revival", a rebalanced multiplayer mode with
  other spell costs, changed effects and new spells; eight-player Armageddon.
- **Population**: no fixed 200 limit. The lobby offers 50, 100, 200, 400 or infinite. Building plans are unlimited.
- **Controls**: rebindable keys for spells, every building, selecting the shaman and dropping units from the
  selection; pings for allies; a "legacy mouse" option that imitates the old cursor handling.
- **Fog of war**: two levels, as in later strategy games. Black fog is unexplored land, light fog is explored land
  out of sight. A tribe under 10 population is revealed until it recovers.
- **Minimap**: button to switch between tribe colours and team colours (self, allies, enemies); disguised spies and
  invisible units no longer give themselves away.
- **Path finding** rewritten: avoids steep hills and coasts unless clearly shorter.
- **Wood search** rewritten: each source gets a cost from distance, climb, tree or pile, and danger from enemy
  towers; the brave takes the cheapest.
- **Spells**: a charge is used only when the spell is really cast. Damaged land always heals.
- **Units**: spies can burn already damaged buildings; preachers preach from towers.
- **Allies**: can delete each other's building plans, 20 seconds after placing. The game names who unpaused.
- **Surrender**, chat commands, on-screen FPS, patch notes in the Encyclopaedia, 60+ FPS, scaled interface.
- **Reports**: Shift+R or Shift+F1 sends a bug report with a save game to the developers.

### Lobby options [binary]

Names from the language file. Those not explained by the release notes are listed without a meaning.

- Explained: Spell Walking, Build Near Allies (off by default), Swarm Ignores Allies, Disable Wild Respawn (wild
  men no longer reappear when the population falls), Max Pop, Max Bldgs (120 / 160 / infinite), pitch dark fog,
  Hide Minimap Enemies, Game Difficulty (easy / medium / hard, for mods), Display FPS, Legacy Mouse.
- Name only: Disable Blast / Burn / CoR / Dismantle / Tower Glitch, Cowardly Shamans, Cowardly Followers, Parting
  Gift, Raise population, Hardcore Mode, New Life Bars, Extra Ally Info, Show Fog Of War Enemies, Wood Allies, No
  Tree Chop, Disable Pausing, Disable Ally Change, Hide Ally Changes, Disable FW Amendment, Lava Animation, Spell
  Dragging.

## 1.5: how it works [binary]

### Files

| File | Role |
|---|---|
| `pop3.exe` | the game: version 1.5.4479.0, built 2025-10-21, 19,642,368 bytes, sha256 `b944d5ac…cf24f`, base 0x400000, not packed. PDB path says `ReleaseSW`: the software renderer's build |
| `ddraw.dll`, `ddraw.ini` | cnc-ddraw: puts the software picture on screen through Direct3D 9; sections for `pop3`, `pop3b`, `pop3d` |
| `sfml-audio-2.dll`, `openal32.dll` | sound, in place of QMixer |
| `snappy32.dll` | compression |
| `levels/constant.dat` | balance file, same encoding as the original's |
| `data/Constant.txt` | a readable balance file whose values differ from `constant.dat`; not known to be used |
| `Scripts/` | Lua: `driver.lua`, `examples/`, `editor/`, and two compiled scripts in `game/` |
| `data/plstx*` etc. | 36+ texture sets |

Also linked in: Dear ImGui (chat, editor and debug windows), Poco (sockets), OpenSSL, cereal (saving objects).

### Limits

Values the exe registers for its scripts, so they are the engine's own names; some old names may no longer limit
anything (the site gives tens of thousands of objects where `MAX_NUM_LEVEL_THINGS` still says 2000).

| Name | Value |
|---|---|
| `MAX_NUM_REAL_PLAYERS` | 8 |
| `MAX_NUM_PLAYERS` | 10 (tribe 8 is both `TRIBE_NEUTRAL` and `TRIBE_HOSTBOT`) |
| `MAX_NUM_SPECTATORS` | 1 |
| `MAX_PLAYER_BUILDING_LIMIT` / `MAX_BUILDING_LIMIT` | 160 / 1280 |
| `MAX_NUM_PEOPLE_PER_PLAYER` | 200 |
| `MAX_NUM_SCENERY` | 4000 |
| `MAX_NUM_COMMANDS` | 800 |
| `MAX_FIGHTERS_PER_FIGHT` | 6 |

Tribes are numbered blue 0, red 1, yellow 2, green 3, cyan 4, pink 5, black 6, orange 7.

### Balance file

`constant.dat` is still a text of `P3CONST_<name> <value>` lines, encoded byte by byte: decoded byte i =
NOT(b XOR (1 << ((i - 3) & 7))). The 1.5 exe knows 22 names that neither 1.03 exe contains, all in one run of its
name table:

- extra life per kind of follower: `BRAVE_LIFE_INCR`, `WARRIOR_…`, `RELIGIOUS_…`, `SPY_…`, `SUPER_WARRIOR_…`,
  `MEDICINE_MAN_LIFE_INC`;
- size of spells: `CONVERT_RADIUS`, `SWAMP_RADIUS`, `LANDBRIDGE_WIDTH`, `EARTHQUAKE_RADIUS`, `ERODE_RADIUS`,
  `FIRESTORM_RADIUS`, `VOLCANO_RADIUS`, `SWAMP_ITEMS_PER_PLAYER`;
- sight in the fog: `FOG_SIGHT_BRAVE`, `_WARRIOR`, `_SPY`, `_RELIGIOUS`, `_SHAMAN`, `_ANGEL`;
- `RELIGIOUS_LISTENERS`, `COMPUTER_BUCKET_MULT`.

The shipped file sets none of them (it has 232 values). Whether its other values differ from the original's is not
known: this repo's install has no `constant.dat`, and the numbers compiled into the 1.03 exe are placeholders that
the file replaces.

### Network

- The game opens its own UDP socket (`Pop3NetworkUDP`, `Pop3UDPSocket`); `WEANETR.DLL` and `MSAPI.DLL` are gone.
- Desync handling: the exe has checksum kinds for the random seed, player counts, people and buildings, things, map
  and scripts, and an automatic resynchronisation. The original's network code has the same idea; what 1.5
  changed in it was not traced.
- Lua scripts can send their own data between players (`Module_Network`, hook `OnPacket`).

### Command line

Read from the exe's own help texts. Short forms in brackets.

| Switch | Effect |
|---|---|
| `/name X` (`/n`) | player name |
| `/host PORT` (`/h`), `/join IP:PORT` (`/j`) | host or join |
| `/playernum N` (`/pn`) | player number, from 0 |
| `/boundip IP` (`/bip`), `/boundport PORT` (`/bport`) | local address and port |
| `/headless` (`/hl`) | dedicated server |
| `/screenresolution WxH` (`/screenres`) | resolution |
| `/noframeratecap` (`/nofpscap`) | no FPS limit |
| `/multi` | several copies at once |
| `/noconfiguration` (`/nocfg`) | ignore the saved settings |
| `/level N` (`/levl`), `/skipmenu` | start level; go straight to it |
| `/script F` (`/scr`), `/delayed_script F` (`/dscript`) | load a Lua script at once, or at level start |
| `/mod DIR` (`/m`) | use a mod folder |
| `/record` | record the simulation |
| `/noflyby` (`/nofly`), `/nogametips` (`/notips`), `/noscriptmsg`, `/nowinlose` | turn off flybys, tips, script messages, win and loss |
| `/oldlanguage` (`/oldlang`) | old language files |
| `/allres` | accepted, no effect |

### Lua

- Scripts import what they need: `Module_Spells`, `Module_Person`, `Module_Building`, `Module_MapWho`,
  `Module_Players`, `Module_PopScript` (the original's script commands), `Module_Draw`, `Module_ImGui`,
  `Module_Network`, `Module_LevelEdit`, about 40 in all.
- The game calls these functions when a script defines them:

| Group | Hooks |
|---|---|
| time | `OnTurn`, `OnFrame`, `OnImGuiFrame`, `OnPersFrame`, `OnLevelInit` |
| units | `OnCreateThing`, `OnDeleteThing`, `OnDamage`, `OnDeath`, `OnPlayerDeath`, `OnSwampDrown`, `OnDisguise`, `OnUnmask` |
| spells, triggers | `OnSpellCast`, `OnTrigger`, `OnTriggerActivate`, `OnTriggerFirst` |
| input, chat, network | `OnKeyDown`, `OnKeyUp`, `OnMouseButton`, `OnChat`, `OnPacket` |
| saves | `OnSave`, `OnLoad`, `OnReload` |
| level editor | `OnMapEdit…` (init, turn, select, drag, new map…) |

- `driver.lua` listens to chat for `!` commands and loads scripts from the examples folder.
- The level editor is inside the game. Tutorials: [Lua for 1.5](https://thebeginning.uk/scripting-in-populous-1-5-lua-tutorial/).

### With the matchmaker [matchmaker]

- It starts `pop3.exe` (release), `pop3b.exe` (beta) or `pop3d.exe` (development) and applies none of the
  `popmm.dll` patches ([network/popmm-patches.md](network/popmm-patches.md)): those are for 1.03 only.
- The host gets `/h P`; a joiner gets `/boundport P+100 /j 127.0.0.1:P`, `P` being the matchmaker's local relay port.
- It also passes `/statsport`, `/spectator`, `/fenable` and `/nodiscord`. **None of these four is in build 4479**,
  nor are the feed's message names. The result reporting by UDP that `matchmaker-results.md` describes therefore
  belongs to other builds, not checked here.

## 1.5: release history [site]

One blog post per build, all 11 in the [Populous category](https://thebeginning.uk/category/news/populous/).

| Build | Post | Main points |
|---|---|---|
| [3541](https://thebeginning.uk/populous-enhanced-edition-v1-5-3541/) | 2021-01-01 | new path finding, spell keys, `/surrender`, new wood search |
| [3545](https://thebeginning.uk/populous-enhanced-edition-v1-5-3545/) | 2021-01-02 | sharing of discoveries limited to vaults |
| [3553](https://thebeginning.uk/populous-enhanced-edition-v1-5-3553/) | 2021-01-05 | eight-player Armageddon |
| [3564](https://thebeginning.uk/populous-enhanced-edition-v1-5-3564/) | 2021-02-05 | faster fog; towers reveal spies and ring the bell |
| [3604](https://thebeginning.uk/populous-enhanced-edition-v1-5-3604/) | 2021-03-01 | large speed-up, legacy mouse; shared discoveries removed (they caused desyncs), older script systems removed |
| [3776](https://thebeginning.uk/populous-enhanced-edition-v1-5-3776/) | 2021-05-18 | population limit, building and shaman keys, wild respawn and swarm options, Blast put back to 1.03 behaviour |
| [3812](https://thebeginning.uk/populous-enhanced-edition-v1-5-3812/) | 2021-06-06 | team colours on the minimap, old path finding removed, Land Bridge reworked |
| [3930](https://thebeginning.uk/populous-enhanced-edition-v1-5-3930/) | 2021-09-17 | FPS display, deselect keys, spell size constants, hill and coast penalties |
| [3950](https://thebeginning.uk/populous-enhanced-edition-v1-5-3950/) | 2021-10-05 | more Lua, mods up to 69 levels, deleting allies' plans |
| [4010](https://thebeginning.uk/populous-enhanced-edition-v1-5-4010/) | 2021-12-03 | difficulty levels, permanently damaged land fixed, flybys above 30 FPS |
| [4120](https://thebeginning.uk/populous-enhanced-edition-v1-5-4120/) | 2022-04-03 | AI fixes, Lightning uncovers fog only for its owner and allies, shore and Land Bridge fixes |
| 4479 | 2025-10-21 (exe) | no notes on the blog |

## Multiverse Launcher 3.7.1

### How it works [binary]

1. `MultiverseLauncher.exe` (a .NET program) starts `popTBM.exe` and injects `Populous.dll` into it
   (`VirtualAllocEx`, `WriteProcessMemory`, `CreateRemoteThread`, `LoadLibraryA`).
2. `popTBM.exe` is this repo's `POPTB.EXE` with 19 bytes changed in two places, everything else identical (the
   site calls its base version 1.01):
   - `0x41DFC0`, an empty function called once at start-up (from `0x4BC73A`), becomes an endless loop, so the game
     waits there until the DLL is in place;
   - the PE header: new checksum, and the stack reserve goes from 1 MB to 5,000,000 bytes.
3. The DLL replaces the loop's jump at `0x41DFC9` with two NOPs, among many patches and detours of the original's
   functions, and the game goes on.
4. Picture through cnc-ddraw (`ddraw.dll`), sound through irrKlang, pads through XInput, film through LAVFilters
   (optional), status through the Discord SDK.

So the launcher is the same idea as the matchmaker's `popmm.dll`, on a larger scale.

### What it adds [site]

From the [feature page](https://thebeginning.uk/multiverse/) and the
[changelog](https://thebeginning.uk/multiverse-changelog/):

- **Campaigns** installed and switched from the launcher, with separate saves; level select, autosave, speedrun mode.
- **60 FPS**, raw mouse input, keys for the shaman and spells, resolutions up to 1920×1080 in the menus.
- **20,000 objects** instead of 2,000.
- **Fog of war**, minimap, Armageddon and sound reworked; tribe skins, with up to 8 colours in one level.
- **Mods**, each switched on or off: Smarter AI, dark or renewable fog, a swamp that hurts over time, spy
  variant, four extra tribe colours.
- **Lua hooks** of its own (`OnTurn`, `OnFrame`, `OnThing`, `OnPlayerSpell`, `OnSpriteFrame`…), not compatible by
  name with 1.5's.
- New unit art, archers and ghouls, for campaign makers.
- A separate [World Editor](https://thebeginning.uk/multiverse-world-editor/) handles 1.01, 1.5 and Multiverse levels.

### Release history [site]

Posts of the [Multiverse category](https://thebeginning.uk/category/news/multiverse/); the changelog page repeats
their patch notes in one place.

| Version | Post | Main points |
|---|---|---|
| [3.00](https://thebeginning.uk/multiverse-changelog/) | 2021-02-09 | first of the current launcher: campaigns, 60 FPS, 20,000 objects, two-level fog, tribe skins, Lua, new sound engine, replays, in-game map editor, larger Armageddon |
| [3.1.5](https://thebeginning.uk/multiverse-launcher-v3-1-5/) | 2021-05-14 | building keys, mods by other people, spies that burn followers (mod), training-hut and AI spell crashes |
| [3.2.3](https://thebeginning.uk/multiverse-launcher-v3-2-3/) | 2021-06-29 | mod system rebuilt, limit of a preacher's listeners adjustable, prison and Armageddon fixes for shamans |
| [3.3.8](https://thebeginning.uk/multiverse-launcher-v3-3-8/) | 2021-11-25 | speedrun mode, tutorial restored, 8 tribe colours in one level, AI spy fixes, second way to inject the DLL |
| [3.4.1](https://thebeginning.uk/multiverse-launcher-v3-4-1/) | 2022-06-03 | own level format, AI expands more, autosave optional, saves separate per campaign, many crash fixes |
| [3.5.4](https://thebeginning.uk/multiverse-launcher-v3-5-4/) | 2023-02-11 | flybys at 60 FPS, archers and ghouls for every campaign, per-tribe AI spell, hut and training rates, Firewarrior fixes |
| [3.6.0](https://thebeginning.uk/multiverse-launcher-v3-6-0/) | 2023-07-18 | achievements, "Eagle Call" spy command, permanent fog, Ascension campaign |
| [3.7.1](https://thebeginning.uk/multiverse-launcher-v3-7-1/) | 2026-01-21 | 1920×1080 menus, adjustable Firewarrior shots, population limit per tribe, shamans that do not return (both by Lua) |

Archers, as described with 3.6.0: faster than other units, high damage to one target, pierce Magical Shield, a
burning long-range shot that sets buildings alight, and a chance to miss.

### Bugs of the original it names [site]

Leads for this repo, **not confirmed** in the 1.03 exe:

- AI spies change disguise while being preached to, and attack buildings without losing the disguise.
- The AI's people get stuck boarding a boat that only appears by trigger.
- The AI fills all its action slots with building orders when no space is left, and then does nothing else.
- Firewarriors run endlessly along shorelines, and miss targets they should hit.
- The shaman goes on reincarnating after god mode is switched on.
- Followers ordered to patrol in a circle run on the spot and do not guard.
- Units stay inside a hut damaged by Tornado.
- A spell cast at the moment the shaman dies uses up its charge.
- Problems with spells linked to a trigger, with camera tracking after a level restart, and with modifier keys
  sticking after Alt+Tab.
- AI attack option 3 (`INT_ATTR_GROUP_OPTION`) can leave the attackers waiting for ever.
- A buffer overflow during the victory dance; the wrong sound for an order given to several units.

## Open

- What changed in 1.5 after build 4120 (the blog has no later post), and which builds have `/statsport` and `/spectator`.
- The meaning of the options listed by name only.
- 1.5's wire format, and how its resynchronisation works.
- Whether 1.5's `constant.dat` differs from the original's (needs an original install's file).
- The full list of what `Populous.dll` patches in the original.
