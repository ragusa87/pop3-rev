# Trace backlog

## Open-populous `[spec]` queue (snapshot 2026-12-08)

Superseded by `just spec-queue` in open-populous, the live list; kept for the answers logged below.

Every `[spec]` item open in `open-populous/docs/todo/*.md` (plus `docs/plans/main-menu.md`), grouped by its todo
file, roughly in the TODO.md priority order. Each line names the question; the todo file named in the heading has the
full wording and the spec link. "live" = needs the running original, "static" = disassembly should do. Where an older
section below already covers the topic, it says so; start there. Strike an item (and update the todo file via the
`original-game-spec` skill) once answered.

### combat.md
- Direct attack order on an invisible enemy: allowed? Any tribe flag for seeing invisible people (live, per tribe). **DONE 2026-12-08**: never hoverable, so no attack-this-person order; a cell-attack order arms but its target check rejects invisible people; only the free-spells cheat bit makes them visible; see rev/orders.md "Order validation: invisible enemies, wildmen, empty trees".
- Explicit attack order on a wildman: let through? (only the auto-scan skip is traced). **DONE 2026-12-08**: refused at order time: no attack kind arms on tribe 0xFF, the click becomes a plain move; see rev/orders.md "Order validation: invisible enemies, wildmen, empty trees".
- Sermon residue: building-target variant, the soul flying to the convert, the halving flag of the first check,
  listeners at once and range, preach anims 20-24 order, who is a conversion candidate. See "Combat" below. **DONE 2026-12-08**: no limit on listeners, every eligible person in the 3x3 (5x5 in a building) square struck every even turn; nothing flies, the convert is created at the candidate and walks to the preacher; halving flag = tutorial flag; anims 20 raise, 21 hold, 22/23 gestures (24 unused); candidates brave/warrior/spy/firewarrior; see rev/preach.md "Sermon and wildmen timings".
- Follow-up: who issues order kind 33 (the preacher handler's building branch, library type 18) and what it does in play. **DONE 2026-12-08**: the player only: hovering a vault (type 18) with a shaman selected arms it; it is the shaman's vault-use order (open, fire the trigger, close, sink), not preaching; see rev/orders.md "Vault order, guard-post groups and the multiplayer flag".
- Follow-up: does a kind-11 guard-post order ever advance to a second queued post (it never reports done)? Live: place 2 camp fires with Ctrl. **DONE 2026-12-08**: only when the current post's cell becomes unusable (0x43D960: building/plan, not land, steep), via the group sweep; otherwise held forever; see rev/orders.md "Vault order, guard-post groups and the multiplayer flag".

### tick.md
- Patrol: a deliberate "attack this unit" slot, or only reactive engagement? Can an attack point target a building
  (engine yes, UI exposure open). **DONE 2026-12-08**: no attack slot: the 8-slot queue is plan placement and guard posts (cell targets, never a building); engagement is reactive only; see rev/orders.md "Formations, guard posts and sidestepping".
- Panicking unit at an obstacle: turns or halts (live: push a unit toward a wall). Does a panic scream exist? **DONE 2026-12-08**: it sidesteps (alternating +-170k heading search), never halts; the scream is sound 0x51 (v_onfire) every turn of state 26; see rev/orders.md "Formations, guard posts and sidestepping".

### units.md
- Settling (live): tumbled wood-carrier pose and per-100-wood debris puff + sound; can a unit be juggled forever? **DONE 2026-12-08**: wood dropped as ceil(wood/100) piles + sound 0x0B in state 19; no immunity window, re-push unlimited; "Pre-fight waits, settling and juggling".
- Wildmen: shore cooldown reroll, state 6 walk timer, state 16 drinking length, tree-search rhythm. **DONE 2026-12-08**: shore cooldown 29+rng%29 per 4 turns, tree 32+rng%32, state 6 gives up after 128 turns, drinking 50-99 turns, search every 16 turns; see rev/preach.md "Sermon and wildmen timings".
- Spies: the computer's spy-discovery task cadence (ours 32 turns). See "Spy disguise and infiltration" below. **DONE 2026-12-08**: task 9 (STATE_DEFEND_BASE only), offered every 64 turns per tribe, one roll per disguised spy per run (ours 32); see rev/orders.md "Spy discovery cadence".
- Shaman reincarnation delay: length and what it depends on (mana, population). **DONE 2026-12-08**: fixed 467 turns (332 if she drowned), no mana/population dependence; live 468 on level 1; see rev/people.md "Shaman reincarnation timing".
- Follow-up: a non-shaman spirit makes a wildman when 0x4DA9E0 (world population under a cap) is true, contradicting "wildmen never respawn"; live: watch a dead brave's spirit for 467 turns. **DONE 2026-12-08**: real but gated: any non-shaman death can spawn a wildman at a random spot only below wildmen-at-load + 6 per tribe; verified live with the cap raised, shipped levels sit far above it; see rev/people.md "Wildman respawn and hut-growth wood".
- Follow-up: level flag 0x20 ("no reincarnation time"): no reader found yet (0x96EAD2 / 0x89B7A3). **DONE 2026-12-08**: no reader in the exe (only bits 0x1 fog and 0x2 omni of the stored flags are read); see rev/people.md "Wildman respawn and hut-growth wood".
- Physics: do two firebolt knockbacks add up; landing in water; is a flung unit's task dropped or kept. **DONE 2026-12-08**: bolt pushes add (64 horizontal, +110 vertical), no airborne exemption; a flung person slides on water then drowns (state 2); order kept, state reset to the per-type default on settling; see rev/people.md "Knockback and landing".
- Which spells the shaman may cast from a vehicle (fire-type likely yes). **DONE 2026-12-08**: all but Land Bridge; none while still boarding; see rev/vehicles.md "Vehicle huts: crew and wood trips".
- Vehicle huts: per-turn accumulator increment (replaces `LAUNCH_WORK`), crew 4/6 vs the 6/~20 occupant field,
  door queue for types 13-16. **DONE 2026-12-08**: no per-turn increment: crew wood trips of 100 (boat 600, balloon 1000), crew 4 boat / 6 balloon, no door queue; see rev/vehicles.md "Vehicle huts: crew and wood trips".
- Steep ground: does the original stop walkers on steep cells at all, and at what slope (tutorial Blast lesson
  shaman walks down a 400-500 edge face). **DONE 2026-12-08**: yes: a quarter-cell whose triangle corner spread exceeds WALK_ALT_DIFF2 384 is non-walkable (route blocked, step refused, a unit standing on one slides down); see rev/people.md "Walkable slope".
- Follow-up: does map-cell flag 0x4 mark sea cells? If so a person blown out to sea gets no friction and never settles (live: Blast a brave into the sea, watch +0xC bit 0x80000). **DONE 2026-12-08** (live): no cell carries it, sea quarters are walkable; see cheat.md "Sea quarters are walkable".
- Unidentified anims: stranded pose, wildman death, drowning pose, anim 16 vs tornado. **DONE 2026-12-08**: no dedicated anims: stranded = idle/wood-carry, drowning = action 26 (V52), wildman death = spirit climb V31, anim 16 = pre-fight kick not tornado; see rev/spell-art.md "Poses, invisibility, cursors and spell art".
- Bored poses: the gate on warrior/firewarrior push-ups. **DONE 2026-12-08**: +0x82 is the shared standing-spot byte; push-ups only when alone on the spot; see rev/preach.md "Sermon and wildmen timings".

### spells.md
- Vault-learned spell: charges on landing, refill of a known spell, provided-shot high nibble kept? **DONE 2026-12-08**: +1 charge on landing (known or not, up to the cap), gifted nibble kept; a once reward adds +1 to both nibbles; see rev/spells.md "Spell grants: vaults, Bloodlust, hidden spells".
- Bloodlust (model 20): which levels/scripts grant it. **DONE 2026-12-08**: only once-discoveries (level 16 things 4/7, levl2128); header bit 20 is un-learned in single player; no script grants it; see rev/spells.md "Spell grants: vaults, Bloodlust, hidden spells".
- Follow-up: hidden-spell gate 0x4C2CA0 returns false for a hidden spell in single player: can a discovered Bloodlust (level 16) be seen and cast at all? Live: pray at the head, read the panel and 0x96071E+20. **DONE 2026-12-08** (live, level 16): it gets a tile and casts; see cheat.md "Discovered Bloodlust in single player".
- Magical Shield and Bloodlust panel icons: where the sprites live. **DONE 2026-12-08**: hfx0 408-410 (Shield) and 411-413 (Bloodlust); see rev/spell-art.md "Poses, invisibility, cursors and spell art".
- Spell cursors: 40 = Armageddon, 43 = Ghost Army; gold arrow frame order and speed. **DONE 2026-12-08**: 40 Armageddon and 43 Ghost Army confirmed; gold arrow 30-33 looping one per drawn frame; see rev/spell-art.md "Poses, invisibility, cursors and spell art".
- Lightning's original bolt sprites: where they live. **DONE 2026-12-08**: none: the bolt is generated white line segments plus a spark burst; the flash is hfx 1361; see rev/spell-art.md "Poses, invisibility, cursors and spell art".
- Burning tree length to size 0 (ours 127 turns): what arms it. **DONE 2026-12-08**: 76 turns (timer armed on entering scenery state 5, -4 wood per turn); matches the spec; see rev/spells.md "Spell grants: vaults, Bloodlust, hidden spells".
- Do Volcano fireballs and Blast's direct blast set the "panicking" blast flag like Firestorm? **DONE 2026-12-08**: no, only Firestorm's impact sets it; see rev/fire.md "Blast panic flag and burning people".
- Follow-up: what sets global 0x895DA7 bit 4 (no burn damage, vehicles skip too). (0x89C668 bit 0x4 is the known tutorial/special-level flag, clear in campaign play.) **DONE 2026-12-08**: cheat-menu item 38 "Blow Damage Off" (level_flags_2 bit 0x4000000), only reachable with cheats; skips all damage; see rev/orders.md "Cheat flags".
- Person on fire (person state 31) movement: Panic's or its own. **DONE 2026-12-08**: its own: full random heading re-roll every 8 turns at speed 110, LIFE/32 damage per turn, never extinguished; see rev/fire.md "Blast panic flag and burning people".
- Fireball on water: splash/hiss (sound 0x55, hfx 1152); do Volcano fireballs light ground fires. **DONE 2026-12-08**: Firestorm on water: sound 0x55 + splash 7/0x2B (hfx 1152, sound 0x2C); Volcano fireballs have no water branch and light no ground fire directly, only via the burn cell igniting a tree; see rev/fire.md "Blast panic flag and burning people".
- Alpha effects (dust, markers): coloured through `alpha.dat` gold like the whirlwind? **DONE 2026-12-08**: one table (al0-X, or the generated fallback) for every alpha effect, per-draw-class colour classes; the rig shows the fallback; "Alpha tables and colour classes".
- Whirlwind, play reports vs trace: thrown-out landing loss, funnel colour over sea, its end, drawn height. **DONE 2026-12-08**: landing 700 flat, cyan over sea with al0, dust puffs at the end, drawn top 1350; "Whirlwind leftovers".
- Earthquake: one or two lava flows. **DONE 2026-12-08**: 0-2: one candidate at each long-edge end of the fissure, all-land and a 50 % roll each, 24-turn growth; see rev/fire.md "Earthquake lava flows".
- Swamp: which input sends "remove my swamp". **DONE 2026-12-08**: Shift + right mouse release over an own swamp (ui_cmd 0xB3 -> tribe_cmd 0x78); see rev/spells.md "Spell grants: vaults, Bloodlust, hidden spells".
- Conversion flash (effect 7/0x3A): its look (sprite, size, anchor). **DONE 2026-12-08**: ground billboard hfx 1240-1247 (100x100), draw class 0x2D, 8 turns; see rev/spells.md "Spell grants: vaults, Bloodlust, hidden spells".
- Angel of Death: kill-count/duration check (outer sub-states of state 28), per-kill HP cost, angel-vs-angel
  scaling, building attacks, how a dead angel leaves, vehicle passengers. See "Angel of Death" below. **DONE 2026-12-08**: end check deferred until the carry ends; no HP cost on the angel; angel vs angel each loses the other's whole life; the loser explodes; dead-angel victim goes on fire; see rev/angel-of-death.md "Angel of Death: end, kills, rivals, buildings and flight constants".
- Follow-up: 0x89C661 bit 0x8 is named "multiplayer game" in 0x41A500's row and "cheat mode" in 0x479840's row; settle which (it gates the statue-to-AoD effect and the swirl countdown cut). **DONE 2026-12-08**: the multiplayer-game flag (one setter, the lobby start); the cheat reading is wrong; see rev/orders.md "Vault order, guard-post groups and the multiplayer flag".

### mana.md
- Cast cost: `incoming -= cost` alone, or also prepaid charges? **DONE 2026-12-08**: a player cast spends one charge and no mana (cost pushed as 0); only AI casts without a charge pay mana; see rev/economy.md "Mana distribution and cast cost".
- Odd mana in the spell share: where the remainder goes. **DONE 2026-12-08**: stays in incoming, re-split only if a spell filled up that pass, else lost; human tribes never bank; see rev/economy.md "Mana distribution and cast cost".
- `advisor_eta`: decode the global byte the pacing estimate is scaled by. **DONE 2026-12-08**: turns_per_sec (option byte copy); formula and message 605 traced; see rev/economy.md "Mana distribution and cast cost".
- Mana bar flat-colour flash flags; the "mana had nowhere to go" advisor message and its text number. **DONE 2026-12-08**: one bit set when spare mana meets only blocked spells: whole bar flashes in tribe colour, text 1187; see rev/economy.md "Mana distribution and cast cost".

### buildings.md
- Spacing rule between buildings (candidate: shape mask ring bit 0x4): walls or footprints kept apart? **DONE 2026-12-08**: footprints kept apart by a free cell (Chebyshev >= 2), ring bit 0x4 only checks scenery; corner spread <= 160; see rev/buildings.md "Building placement: spacing, facing, footprints, styles, add-ons".
- Facing of kinds other than the boat hut; cells each footprint takes. **DONE 2026-12-08**: every kind rotates through 4 shapes (shapes.dat), Space cycles; footprint table written; see rev/buildings.md "Building placement: spacing, facing, footprints, styles, add-ons".
- Braves gathering before flattening; one jump per point? **DONE 2026-12-08**: they gather on a circle round the plan, then jump repeatedly on one point until level (24 a jump, 40 small hut); see rev/buildings.md "Flattening jobs, levelling and plans".
- Idle-unit work-site search: AI-only or also the human tribe? **DONE 2026-12-08**: human tribes too, 16 cells (48 for computer tribes); "Flattening jobs, levelling and plans".
- Units inside a building: box-selectable? **DONE 2026-12-08**: no (unlinked from cells), except drum-tower occupants; groups and the Followers page still select housed people; "Flattening jobs, levelling and plans".
- Temple = prayer hut object? (reconversion, wall, gate, guard post have none). **DONE 2026-12-08**: yes, model 0x5F + tribe = the prayer hut; guard post is the camp fire; "Flattening jobs, levelling and plans".
- Villager hut style (3 styles): what picks it. **DONE 2026-12-08**: rand % 3 at init, re-rolled on each load, kept on growth; see rev/buildings.md "Building placement: spacing, facing, footprints, styles, add-ons".
- General model 9 "building add-on" (91 of them near medium/large huts): what it is. **DONE 2026-12-08**: a decoration the medium/large hut creates itself (6 in 16), objects 51-53, built with the hut; the file ones are skipped at load; see rev/buildings.md "Building placement: spacing, facing, footprints, styles, add-ons".
- Burning building: a second building-local flame intensity besides the door fire? **DONE 2026-12-08**: no second flame: up to 6 fires at shape points, each 135 turns; "Burning, flooding, attacks and moving ground".
- Flooded sinking: lean target, oscillator, final spiral/splash. **DONE 2026-12-08**: 80-turn stand-in, lean from a land histogram, yaw swing, tilt clamp 625, slide 2..26, no splash; "Burning, flooding, attacks and moving ground".
- Attacked buildings: occupants out one per turn or all; enemies on a plan's cells; partial explosion faces; ±2 **DONE 2026-12-08**: one occupant per 32 turns, all on a wear hit from build stage >= 3; Firestorm wears 40; "Burning, flooding, attacks and moving ground".
  jitter; player warned once; does Firestorm's blast wear buildings.
- Moving ground damage (level 10 atlantis): Earthquake-type shake? do repairs need wood? **DONE 2026-12-08**: no shake: deleted on sinking, re-created half-built (needing wood) on rising; "Burning, flooding, attacks and moving ground".
- Who fetches/builds on hut growth or repair: occupants or sent braves.
- Follow-up: hut growth allocates the next size with 100 wood (0x405269); who brings the rest is still untraced. **DONE 2026-12-08**: growth: the hut's occupants (one pre-fetches at 3/4, all get the build order); repair: nobody is dispatched, idle braves join on their own; see rev/people.md "Wildman respawn and hut-growth wood".
- Training huts: one at a time or five; the 100-turn spacing (live log of a fresh warrior hut first); queue ripple. **DONE 2026-12-08**: PARTLY: 5 slots, admission every 16 turns, all converted together; the observed one-at-a-time is unexplained (live); "Burning, flooding, attacks and moving ground".
- 5-cell levelling across the torus wrap. **DONE 2026-12-08**: every levelling path wraps; site levelling is 45 cells (~3.5) at <= 128 a turn; "Flattening jobs, levelling and plans".

### wood.md
- Brave ordered onto an empty tree: refused or redirected at order time. **DONE 2026-12-08**: neither: the order holds only the clicked cell, the brave searches wood rings 0..8 around it on arrival and re-searches when its target goes; an emptied tree is gone or dormant (no wood source); see rev/orders.md "Order validation: invisible enemies, wildmen, empty trees".

### worship.md
- Stone totem after a non-final completion (or no limit), and its smoke; soft curve `n < TriggerCount`. **DONE 2026-12-08**: it snaps back to its fresh pose one turn after a non-final firing; no smoke; curve gauge += C^2/(C-n+1)^2 confirmed; see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- Woken totem rising: damage reach on a building in its place. **DONE 2026-12-08**: 3x3 cells, threshold/4 per structure cell every 32 turns, full threshold at the end of the rise; also ignites trees; see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- Gift targets unhandled: effects 5 (lvl 9), 39 (lvl 21), 91 (lvl 5), 92 (lvl 22); the AoD a type 5 trigger brings
  (lvl 5); `NumOccurences` 0. **DONE 2026-12-08**: 5 burn cell (sets the trees on fire), 39 explosion 2 (cosmetic), 92 fill one-shots, 91 statue to AoD (angel of the praying tribe); see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- Vault reward cinematic: flight timing, burst trail sprites 318-321 bank, heading; mana/other rewards' swirl. **DONE 2026-12-08**: trails hfx0-0 318-321 by age; burst heads to screen (0,0); swirl stages traced; out-of-view start = minimap centre; see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- Imprisoned shaman (level 15): what protects her, what ejects her. **DONE 2026-12-08**: only being an occupant protects her; the prison's removal frees her; a non-local Lightning kills her in state 42; see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- Follow-up: level 15 prison: live check that a non-local Lightning kills the imprisoned shaman (state 42) and that destroying the prison frees her (walk out, 32-turn kneel). **PARTLY DONE 2026-12-08**: start in state 42 verified live (+0x89 = 586); the Lightning execution and the release walk are still to watch; see rev/orders.md "Vault order, guard-post groups and the multiplayer flag".
- Follow-up: vault cinematic frame rate (drawn frames per second) and the reader of 0x98F74C ("panel kept open 4"); live check of the burst heading toward screen pixel (0,0). **PARTLY DONE 2026-12-08**: 0x98F74C is read only by process_rddata during recorded-command playback (turns; re-hides the panel); frame rate and burst heading still live checks; see rev/orders.md "Vault order, guard-post groups and the multiplayer flag".
- Follow-up: the reveal (spy) cursor: no order kind is gated on a disguised spy in 0x437750; live: hover an enemy spy disguised as yours, read 0x89CE33/0x895EA0. **DONE 2026-12-08**: none: a disguised enemy gets the ordinary enemy pointer; "Effect sprites, animated tiles and the frame clock".
- Follow-up: ring radius and angular speed of guards circling a guard post with 1, 3 and 8 braves (live). **DONE 2026-12-23**: measured with 3 and 6 braves (608, +45 a turn 6 of 12, shrink/grow/dance at ~6 % each with 6), see docs/cheat.md "Orders by command injection, guard post ring and give-way, live".
- Follow-up: is the tile-92 flame face texture animated by the renderer (guard post and vault torches)? **DONE 2026-12-08**: yes, a 9-tile cycle from anibl0-0.dat, one step per drawn frame; "Effect sprites, animated tiles and the frame clock".
- Follow-up: level 2 training timeline live (green +0xC22 phase, +0x95D last_income, training time).
- Follow-up: human training pass-2 split live: log a human hut store +0x98 per income turn with and without a spell charging (explains the measured 100 turns).

### tribes.md / triggers.md
- Header byte 88 (tribe count): which owner slots, which tribes get instantiated (level 1: 2 vs 3 scripts). **DONE 2026-12-08**: N = byte 88 makes tribes 0..N-1 active, N-1 scripts loaded, things owned by tribe >= N skipped; see rev/levels.md "Level header tribes, level 54 and level names".
- Trigger types 0/1/2 on no object (30 walk-in triggers): what they wait for; `TriggerCount`, `InactiveTime`,
  `StartInactive`. **DONE 2026-12-08**: PrayTime 0 = any tribe's person standing in the square, else praying people; type 1 = turn count, type 2 = tribe TriggerCount gone ~96 turns; InactiveTime adds InactiveTime/4 to PrayTime once; NumOccurences 0 = unlimited; see rev/worship.md "Level triggers: walk-in, timed, tribe gone, firing and re-arming".
- Follow-up: StartInactive != 0 looks like it never fires (no code re-enables it); check a level/script that uses it. **DONE 2026-12-08**: confirmed: only the loader, defaults and countdown set the enabled bit; 0x4FBB0C is a bug enabling the firing trigger itself; see rev/worship.md "Level triggers: walk-in, timed, tribe gone, firing and re-arming".
- Type 0: "units pray" on a head vs "unit walks in" on a cell, same type? **DONE 2026-12-08**: same type; PrayTime 0 means walk-in (any person standing there), PrayTime > 0 needs praying people; see rev/worship.md "Level triggers: walk-in, timed, tribe gone, firing and re-arming".

### ai.md
- Level 2 training timeline per computer tribe (as done for level 1). **PARTLY DONE 2026-12-08**: predicted from cpscr074: green trains only after losing 5+ warriors, one at a time, 132-170 turns each (live confirmation open); see rev/buildings.md "Training speed and shaman stationing".
- Time inside a training hut: 100 (human) vs 130-286 (computer), why. **DONE 2026-12-08**: training is paid from the hut store per income turn, at most cost/32; a computer tribe gets only pass 1 (half its income) and a refund, so 130/250/286 follow its income; see rev/buildings.md "Training speed and shaman stationing".
- Shaman standing guard beside a building under repair: which generic DEFEND/guard logic. **DONE 2026-12-08**: STATE_SPELL_DEFENCE stationing (0x45FF30): she enters her drum tower near the point, or waits on a reachable cell beside it while it is in building state 1 (repair); see rev/buildings.md "Training speed and shaman stationing".
- `SET_BUCKET_USAGE`/`SET_BUCKET_COUNT_FOR_SPELL` meaning. **DONE 2026-12-08**: a per-spell recent-cast bucket limiting AI casts to SP_1_OFF_MAX, one drained every n*64 turns; see rev/ai.md "AI script opcodes: buckets, NAV_CHECK, one-shots, head triggers, flyby end".
- `SET_ATTACK_VARIABLE` input, `NAV_CHECK`'s `remember`, `I_HAVE_ONE_SHOT`'s `BUILDING_TYPE` form. **DONE 2026-12-08**: raw variable slot (default 0); NAV_CHECK remember stores the target for the next ATTACK only; one-shot = held building one-shot; see rev/ai.md "AI script opcodes: buckets, NAV_CHECK, one-shots, head triggers, flyby end".
- `GET_HEAD_TRIGGER_COUNT` = activations left? `PARTIAL_BUILDING_COUNT` lasts one read? **DONE 2026-12-08**: yes, NumOccurences left (unlimited also reads 0); PARTIAL_BUILDING_COUNT lasts until the next building-count read; see rev/ai.md "AI script opcodes: buckets, NAV_CHECK, one-shots, head triggers, flyby end".
- `FLYBY_SET_END_TARGET` 4th field. **DONE 2026-12-08**: the zoom; the end target is only used when the player skips the flyby; see rev/ai.md "AI script opcodes: buckets, NAV_CHECK, one-shots, head triggers, flyby end".
- Flyby camera leftovers: the smoothly changing field no channel writes, what advances the preset (zoom 80..100), **DONE 2026-12-08**: the moving field is the pitch; VCONFIG0.DAT sub 0/2/3 blend; manual presets change FOV; "Flyby zoom presets (VCONFIG0.DAT)".
  manual zoom vs FOV, the ~50 px screen origin X offset. See `docs/camera.md`.
- Native AI follow-ups: see "Native AI / AI scripting" below.

### level-data.md
- Shaman omni flag (0x02, level 25): the rest of "God mode". **DONE 2026-12-08**: no shaman: casts always allowed, start at once, unlimited range, 2D shout; see rev/levels.md "Level header tribes, level 54 and level names".
- Follow-up: where a shaman-less (omni) spell takes its start point. **DONE 2026-12-08**: the shot starts 7168 units from the camera focus, opposite the view, out of the sky (height 0xA80); see rev/levels.md "Level header tribes, level 54 and level names".
- Which level is the fog-exempt "level 99". **DONE 2026-12-08**: id 54, a pseudo-level that only returns to the star map; no real map is fog-exempt; see rev/levels.md "Level header tribes, level 54 and level names".
- Fogged units clickable? **DONE 2026-12-08**: no: never drawn so never hovered; no click-select, query or unit-targeted spell; see rev/orders.md "Order validation: invisible enemies, wildmen, empty trees".
- Follow-up: drag-box and hotkey selection of fogged units (not traced). **DONE 2026-12-08**: only own units are ever candidates, so fogged/invisible enemies cannot be selected; see rev/orders.md "Order validation: invisible enemies, wildmen, empty trees".
- What counts as "in view" for the sky dim. **DONE 2026-12-08**: explored cells walked by the drawn landscape rows; live: the camera view quad (render-block +0x54 = 1); see rev/terrain.md "Terrain shading, footprints, sky and water scroll".
- Which language text number names each level. **DONE 2026-12-08**: a per-id switch, campaign 610..718 (not contiguous), MP 720-734, others 1240-1243; see rev/levels.md "Level header tribes, level 54 and level names".

### terrain.md
- Per-cell object shadow (0-15 ambient nibble): per-object-type weighting. **DONE 2026-12-08**: building type +0x35 (6) plus scenery +0x13 per object on the cell, capped 15, footprint cells only; see rev/terrain.md "Terrain shading, footprints, sky and water scroll".
- Runtime table read after `cliff0-X.dat` with a 4th per-corner fixed-point attribute: role. **DONE 2026-12-08**: data/fade0-X.dat (64 darken/brighten rows); the 4th corner attribute is the fog explored factor (32 or 0); the same pass draws footprints; see rev/terrain.md "Terrain shading, footprints, sky and water scroll".
- `levl2010.dat` plaza at (18,126) showing sea colours: same in the original? (live)
- How the sky is drawn. **DONE 2026-12-08**: DSky0-X backdrop + two skylens.dat cloud layers turning at half the camera yaw, dimmed by row; live: mode 2, Sky On; see rev/terrain.md "Terrain shading, footprints, sky and water scroll".
- Exact `watdisp` scroll addressing. **DONE 2026-12-08**: base 4096z+16x, two layers offset +-(turn&0xFF)*257 with +0x4C on the first, period 256 turns; see rev/terrain.md "Terrain shading, footprints, sky and water scroll".

### ui.md
- What triggers each alert kind; in-world alert's enemy-spell and preaching triggers. See "Notifications" below. **DONE 2026-12-08**: spell cast by an enemy (record +0x35), fight/preaching/firebolt (0x431EA0, away from the camera), worship at a head; kind 7 creator not found; see rev/ui.md "Alerts, group numbers and tower coverage".
- Follow-up: alert kind 7 ("Return Zoom"): no creator found. **DONE 2026-12-08**: nothing creates kind 7; the return-zoom is slot flag 0x100/0x200000 on alert icons; see rev/people.md "Wildman respawn and hut-growth wood".
- Tower alert sound; key of the "dismiss/clear all notifications" pair. **DONE 2026-12-08**: sound 0x23 for an enemy inside your tower coverage; the "dismiss" pair is the hold-`,` group-number display; see rev/ui.md "Alerts, group numbers and tower coverage".
- Followers page vehicle-row flag: its setter. **DONE 2026-12-08**: the tribe recount sets tribe+0x941 bit 0x100 (owns a boat) / 0x200 (a balloon); see rev/ui.md "Alerts, group numbers and tower coverage".
- Drum tower height bonus to `<TYPE>_DT_RADIUS`, in cells. **DONE 2026-12-08**: R + floor(h * R / 2048), so at most +R/2 at height 1024; not used for spell range; see rev/ui.md "Alerts, group numbers and tower coverage".
- Planet view: reincarnation stone mark, balloon icon colours, towers' sight mark (ring vs 0.16 filled disc), what **DONE 2026-12-08**: stone = ring + plus, balloon sprites baked per tribe, tower sight = faint filled disc, arrows pan the globe, shade x64; "Planet view, dialog and panel details".
  arrow/camera keys do on the globe, globe light scale/clamp (shade stays under 20 as written).

### menu.md (and plans/main-menu.md)
- Campaign progress: what marks level N+1 reached, the 88-byte header, other record bytes and flag bits (0x8,
  0x200, 0x400, 0xE00); the `SAVGAMnn` named saves. **DONE 2026-12-08**: REACHED is set when leaving a won level (branching rules for 16-21), flag 0x8 = fought, 0x200/0x400/0x800 = bonus objectives; see rev/levels.md "Campaign progress and the tutorial flag".
- Tutorial mode's rule changes (~30 checks) and the screen after a tutorial win. **DONE 2026-12-08**: 23 reader sites tabled; a tutorial win returns to the main menu with no progress write; see rev/levels.md "Campaign progress and the tutorial flag".
- Follow-up: the 4 in-game window items the tutorial hides every frame (windows 5,6 / 11,0 / 5,4 / 7,0, 0x4B1F10): identify them live. **DONE 2026-12-08**: no-op leftover (no first-item index, no reader of the bit); "Planet view, dialog and panel details".
- What `COUNT_BLUE_SHAPES` counts as a shape. **DONE 2026-12-08**: tribe 0's plans (class 9) with no building yet; see rev/levels.md "Campaign progress and the tutorial flag".

### sound.md / campfire.md / tooling.md
- Sound 0xCF: person low-health loop vs building "tweets"; who plays it. **DONE 2026-12-08**: person low-health loop (life <= max/4), not a building sound; see rev/ui.md "Alerts, group numbers and tower coverage".
- Camp fire: purpose, burn time alone, ring size, flatness rule, when object 12 is used. **DONE 2026-12-08**: the camp fire is the Guard Post (building type 17 marker, local player only): ~3000 turns alone, kept alive while guarded, flat = 4 walkable quarters; object 12 is the ground fire, not the post; see rev/orders.md "Guard posts (the camp fire)".
- Guard post torches (objects 190-193, tile 92): what lights them. **DONE 2026-12-08**: objects 190-193 are the Vault of Knowledge, whose tile-92 torch faces are always drawn; nothing lights them; see rev/orders.md "Guard posts (the camp fire)".
- Try d7vk as the Direct3D7 layer under Wine for live checks; write the result either way.

- Follow-up: is Volcano off the 17-slot single-player Spells page (spell order array 0x9FCFE0 entry 17)? Live dump.
- Follow-up: launch the rig with a quoted or space-free path so al0-X loads, and re-screenshot the real alpha colours.
- Follow-up: who sets the fight-controller candidate bits (fight +0x10 bit 0x100000 / 0x200000)?
- Follow-up: training huts one-at-a-time and the 100-turn spacing, live (a human warrior hut sent 5 braves at once).
- Follow-up: vehicle state 9 (spin then explode) has no writer found: dead code? **DONE 2026-12-13** (static, v1.03 exe): yes, dead code. Nothing in the exe writes 9 to a vehicle's state: every direct state-byte write, every set_state 0x401B10 call and every enter-hook 0x4ED640 call was checked. Vehicles only reach states 1-4 (per-type table 0x5A7942/0x5A7943) and 5-8 (life step 0x463CB0); the state-9 enter 0x463635 and per-turn 0x4649B0 are orphans. See functions.tsv 0x4649b0 and 0x5a7940.

### Untagged guesses a trace would settle
Items open-populous marks `[guess]`/"untraced"/"not found" without a `[spec]` tag (implementation items that wait on a
fact first). Same file-heading rule; the todo/plan line has the context.

- ai.md: the original's default `PREF_*_PEOPLE` and other attributes when no script sets them (live: 0 for
  red on level 1, `SPELL_DELAY` 12; re-check the rest); the walk/circle order of a marker guard group
  (`GUARD_AT_MARKER`/`GUARD_BETWEEN_MARKERS`/`SET_MARKER_ENTRY`, also tick.md); worker selection and site-search
  tie-breaking; `constant.dat` key names for `FIGHT_DAMAGE_<P>`, `WOOD_*`, `TREE*_WOOD_*`, the `LIFE_<P>` suffixes. **DONE 2026-12-08**: every attribute 0 unless a script sets it (CPATR attributes are wiped at load), except SPELL_DELAY 12; see rev/ai.md "AI script opcodes: buckets, NAV_CHECK, one-shots, head triggers, flyby end". **Marker guard order DONE 2026-12-08**: recruits get kind-11 guard rings at m1 (and m2) through the AI template queue; kind 11 never completes, so the group holds m1; see rev/orders.md "Formations, guard posts and sidestepping".
- tick.md: formations: slot table and 16-unit pitch, the controller's jitter rhythm, does it advance across the map,
  the ">= 568 units off slot" drop condition, joining together or one at a time. **DONE 2026-12-08**: grid 4x3 or wedge, 11 members max, rhythm is shape switching (no jitter), advances in a straight line, drop rule is 568 from the member's own target, initial group joins together; see rev/orders.md "Formations, guard posts and sidestepping".
- combat.md: is a "challenge escalation" step needed once the auto-attack filter treats fight/pre-fight alike **DONE 2026-12-08**: no: a third party waits beside a pre-fight and joins once the fight exists; "Pre-fight waits, settling and juggling".
  (`escalate_challenges` is a guess).
- units.md: invisibility ends on attack only? flicker speed-up near its end; the shield/status colour tables; **PARTLY DONE 2026-12-08**: ends on its timer or break_invisibility (arson, preach strike, building attack, firewarrior firing, fight entry); own-tribe flicker below 24 (masks 4/2/1); D3D tint tables decoded (shield rings per tribe, gold markers); re-disguise worklist and reveal cursor still open; see rev/spell-art.md "Poses, invisibility, cursors and spell art".
  attack-party spy re-disguise worklist filling; the reveal cursor sprite.
- spells.md: Angel of Death: `ACCEL`/`TURN_RATE`/`CLIMB_RATE`/`CARRY_SPEED`, throw speed, angel-vs-angel damage
  (ours a quarter), wear when pulled from a building, victim of a dead angel, panic sparing people inside,
  firewarriors' reaction, the clearance heights (building 400 / tree 300 / drum tower 250), bank rate 56, wing loop
  rate, the per-cell map bitmap in the carry look-ahead, the rival-angel scan radius. Whirlwind: the vehicle
  spin-then-explode code, a bee caught (the bee's side). Who plays `WoodCrack`/`BranchSnap` (**DONE 2026-12-08**: whirlwind/earthquake building hits and whirlwind tree hits only; see "Guard posts (the camp fire)"). **DONE 2026-12-08**: constants traced (accel 38/32 and 30/32, turn 56/112, climb per case, no fixed clearance heights, throw 400, angel vs angel whole life, map-wide rival scan); see rev/angel-of-death.md "Angel of Death: end, kills, rivals, buildings and flight constants".
- buildings.md: reincarnation-site pillar: replaced pillar size, site relocation to a dead shaman's position. **DONE 2026-12-08**: a replaced pillar is full size; the site never moves to a dead shaman; "Flattening jobs, levelling and plans".
- wood.md: trees as walking obstacles; the shadow under wood pieces (`hfx0-0.dat` 22?); tree angle field. **PARTLY DONE 2026-12-08**: no walk reader of the tree cell flag (trees block placement only); tree yaw = level record i16 +0xA -> +0x26, mesh yaw, never changed; wood-piece shadow still open; see rev/orders.md "Guard posts (the camp fire)".
- worship.md: the discovery cinematic's frame rate (ours 30/s), stop of sound 0xCE, panel kept open 4 turns, **DONE 2026-12-08**: stepped once per drawn frame, uncapped, seconds = frames / fps; "Effect sprites, animated tiles and the frame clock".
  out-of-view fallback start. **PARTLY DONE 2026-12-08**: out-of-view start = minimap centre, 0xCE stop at stage-4 frame 24; frame rate and the 0x98F74C reader still open; see rev/worship.md "Worship: totem re-arm, head damage, gift effects, cinematic, prison".
- ui.md: message dialog font metrics, box rounding, info-window edge tiles 1455-1461 alternation, shrink on **DONE 2026-12-08**: font 3/4, 4 pads, edge alternation, labels 227/278/279/323, Commandee 875/877, tooltip names; "Planet view, dialog and panel details".
  OK/Delete, button label text numbers, icon-stack push; panel: count digit font sprites, Commandee toggle icons
  875-878, Armageddon's place on the single-player Spells page, colour-button tooltip tribe names.
- art.md: per-effect frame ranges in `hfx0-0.dat` 1090-1600 identified by eye only. **DONE 2026-12-08**: tabled per effect type; "Effect sprites, animated tiles and the frame clock".
- plans/planet-globe.md: at the morph's flat end, is the 3D ground still drawn or only the flat globe mesh; how much **DONE 2026-12-08**: only the flat globe mesh at the flat end; refinement at 80 rim points and a 10x10 patch; "Planet view, dialog and panel details".
  extra subdivision the globe mesh has near rim and centre.

## Ghost Army, two items left open after this session's full trace (2026-11-11)

**RESOLVED 2026-11-27** (static): both items. Cast: the generic class-11 pipeline with no per-type branch
(`0x4C1940` sends spell types 1-21 to `0x4C1D10`; `0x4C1B80` sets the 6-turn wait sub-state 3), so 6 turns, then
a standard shot 8/1 (row 9 `+0x27`, 1400 units/turn, homing bit set, `+0x2F` = 0 so never shield-deflected), then
effect 7/0xC at the target whose tick 5 spawns the ghosts. Targeting: all 48 ghost-bit reads in the exe enumerated,
none on the candidate side of any target scan/eligibility check, so a ghost is found and ranked like any person.
Side finding: a ghost attacking a building skips the building's damage (`0x51A2A0` row). Spec in `open-populous`
rev/spell-effects.md "Ghost Army mechanics".

`process_ghost_army`/`0x50D1A0` is now fully traced and live-verified (`docs/functions.tsv` row, `docs/effect_states.csv`
row 13, `open-populous` `docs/specs/rev/spell-effects.md` "Ghost Army mechanics"/TODO.md). Two concrete items came up
answering an `open-populous` implementation session's own open-question list that weren't resolved this session:

- **`CAST_RELEASE` (cast-to-effect delay) for this spell specifically.** Every other ground-targeted spell already
  documented in `rev/README.md` is released "6 turns into the cast jump" - plausible Ghost Army matches since
  it's cast the same way (aimed on the ground, no shot), but not independently confirmed for THIS spell. Needs tracing
  the generic spell-cast class-11 controller's own state machine (`0x4C1940`/`0x4C1D10`/`0x4C23E0`, functions.tsv) for
  spell type 9 specifically - which state/tick actually calls `alloc_unit` for the class-7/type-0xc effect.
- **Auto-attack TARGET scoring for a ghost** - does anything give a ghost a different priority/weight when some OTHER
  unit's auto-attack scan is picking which nearby enemy to engage? This is distinct from the already-traced "what a
  ghost itself may attack" (`0x51EE10`, ghosts/enemy shamans only) - it's about whether a ghost is scored the SAME as
  an ordinary unit from the ATTACKER's side. The generic eligibility/scoring functions worth checking first:
  `0x51C3C0`/`attack_target_eligibility`, `0x51D0B0`, `0x43ABF0`'s own caller chain - none of these were found in an
  exe-wide grep for the ghost-flag test idiom (`test byte [reg+0x11],0x8`) this session, which is itself suggestive
  (no special-casing found yet) but not a full read of any of them with this specific question in mind.

Also worth a spot-check if a future session is in this area anyway: `init_tribe_struct`/`0x4ECAC0`'s own per-object
recount pass (functions.tsv row, extended this session with its class-1/ghost-exclusion branch) still has several
unopened class/type cases in the same outer dispatch (`0x4ED4CC`) - the class-1 branch read this session only
covers what was needed to answer the headcount/mana-income/shaman-pointer questions above, not the whole function.

Concrete exe-tracing targets queued up for a future session, found by reading `open-populous`'s own
`TODO.md`/`docs/specs/*.md` (as of `open-populous3@main` commit `fe0d8c9`) for exactly which open questions
an implementation session left behind after building on this repo's Angel of Death and native-AI findings.
Each item below is something a future `exe-function-map`/`original-game-spec` session should chase in the
disassembly - not implementation work (that's `open-populous`'s own job, per AGENTS.md's clean-room split).

Re-check the open-populous source before starting any of these: an implementation session may have resolved
one with a different approach, or a later pop3-rev session may already have traced it - grep `docs/functions.tsv`/
`docs/person_states.tsv`/`docs/effect_states.csv` first the way the skills already instruct.

## Reincarnation Centre animation, full live timing pass on level 7 (user request, 2026-11-09)

**RESOLVED 2026-11-24** (live, genuine level 7): full timeline in `docs/cheat.md` "Level 7 RC, live"; spec in
`open-populous` rev/worship.md "Reincarnation sites". Answers: pillars 38/41/42/45/46/49/50/53 (same +3/+1
stagger as level 1, one turn later), 16 turns each from ground - 256 to ground; the build does NOT finish before
the flyby on this level (flyby orbits the site from turn 12, last stone up at 68); the sparkles are the levelling
effect's own 32-sparkle spiral (7/0x3C) with 6-turn trails (7/0x3D), turns 15-35, hfx billboards; the savage ->
brave conversion is done by the same levelling effect as its disc reaches each wildman (turns 17-21), so the
correlation the user saw is real. **Both follow-ups RESOLVED 2026-11-24 (commit 1438ee1, re-checked 2026-11-27)**:
animation 0x508 is hfx 1288-1303 (16-frame gold four-point twinkle, draw class 0x2C), 0x50E plays its dot part
1294-1299 (draw class 0x2E), both looping one frame per drawn frame (`effect_states.csv` 47, `functions.tsv`
0x4ee7b0); `tribe+0x93D` bit 0x2 is "site built", set when the shaman's build order fires its last pillar shot,
read only by the "remove the player's shaman" mode (tribe bit 0x80000). Conversion timing: each wildman turns
3-7 turns into the 21-turn levelling (level 7: turns 17, 20, 21). Still open: what sets tribe bit 0x80000.

Live-measure the Reincarnation Centre's own build/intro animation on **level 7** specifically (not level 1 -
the user wants this level in particular, presumably a different RC setup/timing than level 1's already-traced
one, see `docs/cheat.md`'s "RESOLVED (live session...)" pillar section and `docs/functions.tsv` rows `0x41c140`/
`0x50c690`/`0x432d18`/`0x4bb290`/`0x48dc26`/`0x44ff80`/`0x450610`/`0x419790`/`0x419810`/`0x419880`/`0x433a10` for
what's already known from level 1 and reusable as a starting point - `scripts/watch_pillars.py`/
`scripts/watch_rc_flags.py` are the existing tools, extend rather than rewrite). Specifically:
- Each step's own timing: the ground-flatten phase, then each of the 8 pillars' own rise - confirm whether level
  7 shows the same staggered 37/40/41/44/45/48/49/52-turn spawn pattern level 1 did, or a different one.
- How long each pillar's own rise animation takes and at what speed (level 1's static trace said "+16/turn for
  16 turns" - verify live on level 7, don't assume it's identical).
- Confirm the RC's own full animation (flatten + all 8 pillars risen and settled) is COMPLETE by the time the
  level's own intro flyby starts - i.e. the flyby never overlaps a still-rising pillar.
- **A circle of sparkle effects around the RC, not yet traced at all** - identify which class-7 effect type(s)
  these are (own init/per-turn handler, state catalog row), when they start/stop relative to the pillar rise,
  and their own placement (ring around the circle? one per pillar slot?).
- **Savage -> brave conversion timing for people placed on/near the RC**: the user's own observation is that
  this conversion is NOT instant and looks like it roughly matches the sparkle effect's own timing/duration -
  find the actual trigger/state that performs this conversion (probably a person-state transition, check
  `person_states.tsv` for an existing "conversion" row before assuming one doesn't exist) and confirm or refute
  the correlation with the sparkle live, turn-synced.
- **How the sparkle is actually rendered**: sprite/hfx id or 3D object-bank mesh (same "draw class" dispatch
  mechanism as the "Ground fire / flame visual scale" item above - `0x4EE700`/table `0x5A6AF8` renderer-kind
  byte), its own per-tick animation (frame cycling? particle count/spread?).

## Angel of Death

- **"Statue to AoD" effect, follow-up session.** **CORRECTED 2026-12-15 (docs/pending/effect91-angel-statue.md, in git history): the statue angel gets its 2500 duration (alloc_unit's per-class init), climbs out, launches a 5-angel squadron and hunts; the "never functional" reading below is wrong.** A `0x479890`-spawned Angel-of-Death-typed object (class-1/type-8,
  bypassing `create_aod`, driven to outer raw +0x2D=0xA) - **RESOLVED: caseD_A ("climb-out") fully traced,
  `person_states.tsv` row 28.** It is NEVER a functional hostile hunter: because the statue effect never runs
  `init_unit_class_1`'s type-8 init, the spawned angel's own `AOD_DURATION` (`+0x97`) stays at 0, which the shared
  tail (`0x4DD3DE`) unconditionally treats as instant expiry - each spawned angel gets exactly one tick of its
  dramatic launch-climb pose, then is redirected into the ordinary 16-turn graceful retirement (caseD_6) and
  self-deletes (caseD_7, sound `0xB2`) ~17-18 ticks after spawning, never reaching the hunting loop
  (caseD_1/3/4/5). The statue's own stale-reference re-check almost certainly respawns a fresh one each time,
  so the real visible effect is likely a repeating cycle of short-lived angels, not one persistent one - not
  confirmed live. **Both leads once listed here are now resolved** - see the two "traced to completion" bullets
  below: the first (`FUN_004A9D90`) turned out to be a false lead, corrected with a replacement lead; the second
  (`0x4A66C0`/the "f1" byte mutation/caseD_b) is fully traced, down to one small remaining sub-item (what reads
  the "f1" byte itself) now narrowed to a concrete next step rather than left open-ended.

- **RESOLVED this session.** ~~The literal `AOD_KILL_COUNT` (40) / `AOD_DURATION` (2500-turn) expiry check.~~
  Both fully traced: `+0x97` (duration, init 2500, ticks down every turn except while `+0x63` is set) and `+0xB2`
  (kill count, init 0, incremented once per release in `0x4E0A30`) are checked together in `0x4DB980`'s own
  shared tail (`0x4DD3DE`-`0x4DD47B`) - either one hitting its cap forces the angel into caseD_6
  (`0x4DC805`, a 16-turn countdown) then caseD_7 (`0x4DC899`, the real self-delete: sound 0xB2, spirit-handoff,
  a class-7/type-9 death-puff effect, `delete_unit`/`0x4EF180`). A SECOND, more violent ending shares the same
  check: if the angel is already critically damaged (`+0x93` bit 0x1, set when life <=2) when it would otherwise
  still have time/kills left, it instead shatters its own shadow-companion object (`0x407860`) and detonates a
  real damaging blast (`alloc_unit(7,1,...)` + `0x50B6F0`) at its own position, skipping straight to caseD_7
  without the holding countdown. Also corrected in the same pass: `0x4E0A30`'s throw destination is along the
  ANGEL's own facing, not the victim's as previously written, and `0x4E0A30` charges NO self-damage at all (that
  was unconfirmed speculation that didn't survive a full read). Full write-up: `docs/person_states.tsv` row 28,
  `docs/functions.tsv` rows `0x4db980`/`0x4e0a30`/`0x407860`/`0x50b6f0`.
- **`0x4A9D90` traced to completion this session - corrects, rather than confirms, the lead below.** It is a
  generic "set/toggle a named option by id" dispatcher, not an alloc site at all: the literal `0x5b`/`0x63` it
  pushes are `process_cmd` dispatch ids (`ui_cmd`), not class-7 effect TYPE values. Decoded process_cmd's own
  remap/jump tables precisely (`docs/functions.tsv` row `0x4a9d90` has the full method): id `0x63` lands on the
  ALREADY-TRACED, unrelated `commands.tsv` `ui_cmd 0x63` row (a turn-counter-gated pause/resume-ish toggle); id
  `0x5b` lands on process_cmd's own shared NO-OP/unhandled-id fallback - does nothing. **The "untraced alternate
  type 0x63" does not exist**, and `0x4A9D90` has no connection to the Angel-of-Death statue set-piece - the
  shared flag `0x89C661` bit `0x8` is just the general, pervasively-checked "cheat mode enabled" bit, not a
  signal unique to this set-piece. **New lead replacing it**: the real alloc site for class-7 type `0x5b` is
  still unlocated - the literal `push 0x5b` appears exactly once in the whole exe (the now-corrected
  `0x4A9D90` site) and NONE of the 106 `alloc_unit(class=7, ...)` call sites push a literal type immediate of
  `0x5b` either, so the real spawn must compute the type in a register rather than an immediate - most plausibly
  level/script-driven (the same pattern `CALL_TO_ARMS`/`0x48E2B7` already shows for a different native hand-off).
  A future session should walk the register-typed (non-immediate) `alloc_unit(class=7, ...)` call sites - or
  check `interpret_script`'s own opcode table for one whose argument feeds a class-7 type - to find it. Also
  found and named along the way, a tangential but confirmed correction: `alloc_unit`/`0x4ED8A0` does NOT lack a
  per-class init dispatch as a previous session's row claimed - it conditionally calls a newly-named generic
  dispatcher (`init_unit_class`/`0x4ED580`, own new row) unless global `0x89CE37` is set.
- **`0x4A66C0` and caseD_b (`0x4DCE7D`) both traced to completion a later session.** `0x4A66C0` (`functions.tsv`
  own new row) is a shared "configure a scenery object's drawable + render flags" helper, also used by the
  Reincarnation Centre pillar init - for the statue's own call `(statue, 10, 157)`, it sets up the statue's
  drawable via `0x4EE700` and copies `objs0_struct[157].+0x7` (confirmed a DIFFERENT field from the "f1" byte at
  `+0x6` - sibling properties in the same per-mesh-type row, not the same value) onto the statue's own `+0x3B`.
  **This does not explain the "f1" byte itself** - narrowed, not resolved: a future session should search
  specifically for a byte READ at `objs0_struct_row_base+6` (not just the table-base load alone, which 104
  unrelated call sites across the exe also do) to find what actually consults it.

  **RESOLVED (as far as static search allows), later session: nothing in the exe's own code ever reads "f1"
  (`objs0_struct+0x6`).** `backup.xml` turns out to already carry a full human-authored `objs0_struct` layout
  (`<STRUCTURE NAME="objs0_struct" SIZE="0x36">`) - `+0x6` is literally named `f1` there too (an earlier analyst
  didn't resolve it either), `+0x7` is `morph_index`, `+0x2c` (read constantly elsewhere in this catalog, e.g. the
  Blast/Firestorm fireball rows) is `shapes_index`. Walked all 104 loads of the table's own pointer variable
  (`0x895EC1`/`objs0_mem`) exe-wide checking for a subsequent `+0x6` byte read: none exist anywhere - only the 2
  already-known writes (both inside the AoD statue-crumble effect) ever touch it. Its neighbour `morph_index`
  (`+0x7`), by contrast, is read/written in at least 12 separate functions - genuinely used, unlike `f1`. Best
  supported conclusion: `f1` is dead/write-only in this exe build (can't rule out a Direct3D-side consumer this
  search method is blind to, but none exists in the CPU-side code). Full write-up: `docs/functions.tsv` row
  `0x4a66c0`. `caseD_b` (`person_states.tsv`
  row 28, full write-up there) turns out to be a 5-angel squadron spawn-and-launch sequence (a leader spawning 2
  wingmen in a flanking V-formation, each of those spawning one more, then the leader joining the ordinary
  hunting loop while the 4 escorts are routed into a newly-found, still-unopened case, raw `0x11`) - **confirming,
  not contradicting, the "may be dead code for this spawn path" suspicion**: the statue's own hand-spawned angel
  never survives long enough (its `AOD_DURATION` is never initialized) to reach raw `0xB` at all. Also corrected
  in `person_states.tsv` row 28 along the way: caseD_b's own raw value is `0xB` (11), not the `12` a prior
  session's text claimed - confirmed via `backup.xml`'s own `caseD_b` switch-case symbol.
- **RESOLVED this session: yes, it genuinely dives/climbs to the victim's real height.** The moment case 5 commits
  to a grab (`0x4DB980`, `+0xA8` 0->1), it writes a precise target height into `+0x6A` (victim's own ground height
  `+0x41` plus a fixed grab-point offset `+0x1C`). `0x4DDB30` (`aod_flight_physics`) reads `+0x6A` every tick and
  eases its own planned altitude toward it at a rate computed from distance/speed (decelerating as it closes) -
  layered UNDER the already-known ~100-unit terrain floor, so it dives as low as ~100 units above ground to grab
  someone standing there, never lower. `open-populous`'s own grab-range check can stay x/z-only (the exe's own
  grab RANGE check is also x/z-only, per case 5's already-documented standoff-distance logic) - this only affects
  the VISUAL flight path, confirming the original really does swoop down, which a pure x/z-range implementation
  with a fixed cruise altitude would not reproduce. Full write-up: `docs/person_states.tsv` row 28,
  `docs/functions.tsv` row `0x4ddb30`.
- **Building attack - refined (third follow-up session, prompted by a user-reported memory of tower attacks).**
  The candidate SCAN (`caseD_3`, read to completion in the prior session) still only ever accepts class-1/person
  candidates - no class-2 (building) branch exists in it, so the angel can't target a building as an object
  through that path. BUT the engagement-gate helper (`0x4DADA0`, opened this session) explicitly checks whether
  its locked target is standing on a TOWER's door cell (`0x40A3F0(target, 4)`) and reacts with a wider standoff
  distance - confirming the user's memory: **it does go after people sheltering in towers**, just still as a
  person-target, never damaging/destroying the tower itself. Full write-up: `docs/person_states.tsv` row 28,
  `docs/functions.tsv` rows `0x4dada0`/`0x40a3f0`.
- **Vehicle-passenger grab - substantially resolved this follow-up session.** Found and fully traced the actual
  boarding/disembarking pair (`0x4657D0`/`0x4659D0`, `docs/functions.tsv`). A boarded passenger stays a completely
  ordinary, fully-alive class-1 record - nothing unlinks it from the per-cell object chain, so the angel's own
  panic scan (`0x4DB5E0`) CAN in principle reach a boarded passenger. But disembarking is an explicit, active
  function requiring a destination from its caller, not something that happens passively - no call to it, nor any
  clearing of the passenger's own "attached to vehicle" reference, exists anywhere in person state 26's own
  entry/tick code or in the angel's panic scan. **One of disembark's ~17 call sites sits directly inside
  `delete_unit` (`0x4EF180`)** - confirming that destroying/deleting ANY unit, a vehicle included, evicts its
  passengers as generic cleanup, regardless of cause of death. Best current explanation for the user's "panic
  causes people to jump off vehicles" memory: more likely this generic delete-time eviction (a boat/balloon
  destroyed in combat dumps its riders - easy to misread as "they panicked and jumped") than the panic effect
  itself causing a disembark. **Still open**: whether forcing a boarded passenger into state 26's speed/heading
  fields (while still attached) has any visible side effect at all - not checked, but likely none since nothing
  clears the attachment reference; and none of disembark's 17 call sites besides `delete_unit` were individually
  surveyed. Full write-up: `docs/person_states.tsv` row 28, `docs/functions.tsv` rows `0x4657d0`/`0x4659d0`.
  **RESOLVED 2026-11-27** (static): the state-26 question has one real side effect - the panicked passenger stays
  seated and unmoved (physics off via `+0xC` bit 0x4000, re-pinned and re-headed by the seat sync `0x465EA0` every
  turn), but if it is the DRIVER its speed 110 reads as "driver moving" (`0x463E80`/`0x466A20` only test driver
  speed != 0): a parked vehicle sets off and a moving one keeps going towards the driver's `+0x53`; a balloon within
  1040 of that takes the arrival branch `0x4EB9A0` and unloads the driver - a candidate for the "panic makes people
  jump off" memory. And the GRAB does unseat: state 40's ENTER `0x4E05E0` pushes the vehicle 40 along the angel's
  heading (`0x4E93F0`, vehicle `+0x14` bit 0x8) and force-disembarks the victim (`0x466C80(victim, 1)`). Left open:
  whether a driver's `+0x53` is still within 1040 after an ordinary trip (live check: panic a lone balloon rider
  with an angel and watch `+0x2C`/`+0x9F` of rider and balloon), what a passenger does after its 64 panic turns
  end in its type's default state, and the remaining 15 disembark call sites.
- **RESOLVED (simulation side): yes, real pitch and bank ARE computed, not yaw-only.** `0x4DDB30` eases two
  further fields on the companion every tick via the engine's generic tilt helper (`0x4E6C80`, also used by the
  sinking-building rock animation): a speed-dependent nose-up pitch (`+0x6C`, grows the slower the angel flies,
  with a steeper scripted override during the one-time player-approach intro) and a turn-rate bank (`+0x6E`,
  scaled from the desired-vs-current heading delta). Both are skipped (stays level) while carrying a victim or
  during the fast post-grab chase. Full write-up: `docs/functions.tsv` row `0x4ddb30`, `docs/person_states.tsv`
  row 28. **RESOLVED this follow-up session: yes, the renderer reads and applies both.** Found it via
  `draw_unit_on_land_pos`/`0x46EC80` (the per-frame per-thing draw-state dispatcher) -> `object_to_polygons`/
  `0x4708D0` (reached unconditionally, for the companion's own draw class 4, through the `0x74A348`
  function-pointer slot). That function composes a Z-axis rotation from `+0x6C` and a Y-axis rotation from
  `+0x6E` onto the thing's own 3D orientation matrix (via `create_z_rot_matrix3x3`/`0x47F930` and
  `create_y_rot_matrix3x3`/`0x47FA30`, each a matrix-multiply through `0x47F7B0`) every time it's drawn - skipped
  only for class-2/building objects (a drawable flag, `+0x35` bit 0x20, that the companion never gets set, since
  `alloc_unit` zeroes it and nothing in the angel's own spawn code touches it), which instead get a simpler
  yaw-only path matching the sinking-building rock animation already documented elsewhere. The companion's model
  id also indexes a 54-byte-stride per-model table (`0x895EC1`), confirming it's drawn as a real 3D mesh, not a
  2D sprite - so there's no rendering-side disconnect: the original engine genuinely tilts and banks the angel's
  flying body. Whatever drove the user's original "looks flat" report, it isn't this. Full write-up:
  `docs/functions.tsv` rows `0x46ec80`/`0x4708d0`/`0x471c40`/`0x42a070`/`0x47f930`/`0x47fa30`/`0x47f9b0`,
  `docs/person_states.tsv` row 28.
- **RESOLVED (user report "wings not moving, no dive, transitions not working"): the wing beat is a vertex
  morph, the pose labels were swapped, and the angel does dive.** `0x4DE440`'s "blend poses 76-78" are object ids
  (bank-2 numbering, bank-0 114-116) fed to a one-shot morph (`0x40CC30`), and each pose is a morph base
  (`objects/morph0-N.dat`, rebuilt at load by `process_morph0`/`0x40CE30`) looping 12 frames over 6 key frames per
  drawn frame (`update_unit_animation`/`0x4EE7B0` from `draw_main`, `animate_3d_morph`/`0x40C9F0`, point lerp
  `0x40CC60`). 0x3E (bank-0 100) = wing-beating, used while closing in / carrying; 0x45 (107) = glide, default.
  The caseD_a "third pose" is the glide frozen on key frame 74 (bank-0 112). Closing in sets the target height to
  the victim's height every turn, with a vertical speed timed to arrive with it and a bare-terrain floor. Still
  open: the original's draw frame rate (wing beat in seconds), whether it interpolates positions between turns,
  and the victim's `+0x1C` offset. Full write-up: open-populous rev/angel-of-death.md "Angel of Death flight pose,
  wing beat and dive"; the earlier entries below keep their old "dive"/"cruise" wording.
- **RESOLVED this session (prompted by a user request to catalog the spell's visual effects): cruise/dive
  crossfade timing, and the third "launching" pose.** `0x4DE440` was fully read: the transition is a genuine
  discrete multi-pose blend, not a linear interpolation or a hard cut - a 0..5 counter (`+0x7C`) steps by 1 per
  tick toward the requested pose, passing through 3 intermediate blend poses (indices 76/77/78 via `0x40CC30`,
  also newly traced - a plain field-setter, not a "derivation" function as previously guessed) before swapping to
  the real cruise/dive mesh once the counter reaches its target extreme - up to 5 ticks total. The third pose is
  confirmed as a genuinely separate mesh (model id 0x4A/74, not "same as cruise"): set directly/instantly (no
  blend) by outer caseD_a (`0x4DCCBE`, raw `+0x2D`==11, a climb-out state - snap to ground height, then climb to
  +600 units). Full write-up: `docs/person_states.tsv` row 28, `docs/functions.tsv` rows `0x4de440`/`0x40cc30`.
- **RESOLVED this follow-up session: orbiter count AND per-particle motion, both fully traced.** Count corrected
  to 42, not 36 (6 lifetime/amplitude tiers x 7 angular-phase steps - the previous "36"/"6x6" read the inner
  loop's trip count wrong). Found and read the orbiter's own per-turn body (`0x514D00`, effect state 57/`0x39` -
  not located in the prior session, found this time via `backup.xml`'s own `switchD_0050a769` case symbols sitting
  right next to ground-shockwave's and the meteor's own). Genuine two-phase motion, correcting the earlier
  "scattered jitter, no real motion" guess: while the meteor (its "owner", `+0x6E`) is still alive, each particle
  holds a FIXED relative offset in a 42-point formation trailing the meteor's current position every tick (a
  2-angle sin/cos combination using its own spawn-seeded phase/tier values - the angle-ADVANCE term that would
  make it actually spiral is left at zero and never set, so the formation itself doesn't rotate); the instant the
  meteor self-destructs on impact, every particle independently rolls a random speed/heading, pops up slightly,
  then falls under a simple decelerating arc until it crosses real terrain height and self-destructs. So: a static
  spark-shower formation that detaches and scatters to the ground all at once at impact, not a per-particle
  staggered fade. Full write-up: `docs/functions.tsv` rows `0x514d00`/`0x514f60`, `docs/effect_states.csv` rows
  57/59.

- **RESOLVED, later session: the long-open "real alloc site for class-7 type `0x5B` ('statue to AoD')" question -
  there is no runtime alloc site at all.** Exhaustively walked every `alloc_unit` call site in the exe (~188
  total: 107 with a literal `push 0x7` class immediate, the rest register/table-driven for class and/or type) -
  none compute `0x5B` except one, `load_level2`'s own generic per-"thing" loader (`0x485011`, new
  `functions.tsv` row). That function reads class/type/tribe as three adjacent raw bytes straight out of each
  level file's own thing record while parsing a level at load time - **a "statue to AoD" effect is simply
  something a specific level file places directly as an ordinary thing, the exact same mechanism that places
  every person/building/scenery/effect in a level, not a scripted PopScript opcode or a native hand-off like
  `CALL_TO_ARMS`.** This fully explains why the literal byte `0x5B` could never be found anywhere else in the
  exe's own code or static data: it genuinely is level content, not exe content, and this container has no level
  files to check which campaign level(s) actually place it. **This closes the question as far as static exe-only
  analysis can go** - finding WHICH level(s) use it would need an actual level file, out of scope here. Also
  mapped (along the way, same `load_level2` per-thing loop): the per-spell "which effects does casting this
  spell spawn" table (`0x5A80D0`, stride `0x3E`, 5-byte effect-type array at row offset `+0x28`) for spell types
  0-30, confirming `0x4C23E0`'s own existing row's Blast example byte-for-byte (`[0x5,0x3,0x4e,0x26,0]`) - useful
  as ground truth for any future table-driven alloc-site hunt, but contains no `0x5B` either. Side finding, not
  itself about this effect: `load_level2`'s own CLASS==1 (person) loading branch shows that enabling the
  `0x89C661` bit `0x8` "BYRNE" cheat flag before loading a level forces every level-placed person except shamans
  (type 7, which gets a tribe remap instead) to a tribeless wildman - not live-verified, not yet cross-checked
  against `rev/README.md`'s own cheat-mode documentation. Full write-up: `docs/functions.tsv` rows
  `0x479840`/`0x485011` (new).

## Native AI / AI scripting

- **RESOLVED this session: `GIVE_UP_AND_SULK`'s real unit-level effect, and the wiki's claim is false.**
  `0x41CA10` (the ON case's own callee, confirmed to take the whole tribe_struct, not a single target) fully
  traced: there is no retreat, guard, order reassignment or formation anywhere in it. It's a tribe-wide sweep that,
  per person: forcibly disembarks any non-shaman follower from a vehicle (`0x466C80`/`disembark_vehicle`), rerolls
  an Angel of Death's own life down to 32-95 (crippling it, via the shared LCG), re-times a currently-hypnotised
  unit's revert countdown (`+0xAC`) to 8-71, deletes any ghost outright (the generic ghost-cleanup convention),
  and reveals/reverts a spy's own disguise (`0x4DE7F0`); separately, a second pass force-deletes any of the
  tribe's own "soul convert 2" (class 10/type 0xC) conversion-coordinator objects in sub-state `+0x75`==7. Net:
  "giving up" is a bundle of cleanup/punishment actions, not a self-contained surrender-and-defend routine - the
  community wiki's "everyone guards the shaman" description does not hold up anywhere in this command's code.
  Significant enough to affect open-populous's own modelling of this command if it's implemented at all (currently
  it isn't, per `ai-scripts.md`). Full write-up: `docs/functions.tsv` rows `0x41ca10`/`0x48e6a1`/`0x466190`/
  `0x466c80`/`0x4de7f0`. (Side correction found along the way: the global object list at `0x890324`, previously
  described in the Angel of Death write-up as "the global type-8 angel list," is actually the exe's generic
  all-objects id-list - dozens of unrelated readers exe-wide filter it by their own class/type, it isn't
  angel-specific; doesn't change any Angel of Death conclusion, since that investigation's own filtering by
  class 1/type 8 was already correct.)
- **RESOLVED this session: `SET_ATTACK_VARIABLE`'s real mechanism, and it's NOT the battle outcome.**
  `SET_ATTACK_VARIABLE $v` is a pure "register" opcode: it stores `$v`'s own variable-slot id into a per-tribe
  staging field (`tribe+0x5A8`) that has exactly one writer in the whole exe and is never reset - so the
  registration is STICKY across every subsequent `ATTACK` call in that script, not a one-shot pairing. Each
  `ATTACK` call (`0x4E5FD0`) reads that staged id at each of its 4 exit points and writes a literal result code
  into it via the generic script-variable-store primitive (`0x48C650`, `script_vars[tribe_idx*3138+var_id]`,
  base `0x9607B2`): **0 = attack task successfully queued, 1 = already at this tribe's per-ATTACK concurrency cap
  (`0x4627F0`'s own per-task-type gate), 2 = no free AI task slot (10 per tribe), 3 = no valid target found
  matching `target_type`.** So `ai-scripts.md`'s "a variable the AI may update with the attack's outcome" was
  roughly right in spirit but imprecise: it's the immediate accept/reject status of the `ATTACK` call itself,
  not the eventual battle's result (kills, damage, win/lose) - a meaningfully different, now-precise answer.
  Side finding from the same pass: `m3` (`ATTACK`'s 13th/last parameter) is confirmed to be read past (PC
  advanced) but never actually resolved or used anywhere - not just unused in practice, the original interpreter
  itself discards it, confirming `ai-scripts.md`'s own "(?)" doubt about it. The broader "other 12 ATTACK
  parameters' exact mapping onto the task record" question is still open beyond `target_type` (now confirmed
  tested directly in `0x4E5FD0`) - most get written into dedicated per-ATTACK task-slot fields rather than
  `set_sub_struct`'s 3 generic params, but which field is which wasn't fully mapped. Also found and fixed a
  pre-existing error in this catalog: `get_tribe_sub_struct`/`0x462730` had its return polarity backwards
  (it returns the first FREE slot, not the first occupied one). Full write-up: `docs/functions.tsv` rows
  `0x48cf50`/`0x48c650`/`0x4e5fd0`/`0x4627f0`/`0x462730`/`0x462d40`.
  **RESOLVED, a later session: the other 12 ATTACK operands' own field mapping, read directly from `0x4E5FD0`'s own
  code plus its caller `0x48FC50`'s argument-push order (`add esp,0x38` = 14 pushed args, not 13 - `0x48FC50`
  prepends the tribe pointer, then `team`, then the 11 real resolved values `num,target_type,model,damage,spell1,
  spell2,spell3,attack_type,bring_back,m1,m2`, then a 14th slot that is NOT `m3` but a stale re-push of `m2`'s own
  resolved value, since `m3`'s resolver call is skipped - sharpening the earlier `m3`-discarded finding: no
  placeholder is even pushed for it).** `team` resolves to the TARGET tribe's own struct pointer (its `tribe_idx`
  -> slot+0x54); `num` -> slot+0x6C (via `set_sub_struct`'s `param_b`); `target_type` -> slot+0x58 (raw, alongside
  already-confirmed branching); `model` -> slot+0x59 (raw; also the MARKER index when `target_type==0`, and its
  `0x4C7`/1223 sentinel is confirmed to be exactly `ai-scripts.md`'s own `INT_NO_SPECIFIC_BUILDING` token id);
  `damage` -> slot+0x70 (via `param_c`, a DWORD despite `set_sub_struct`'s own row calling it `param_c_word`);
  `spell1/spell2/spell3` -> slot+0x55/0x56/0x57; `attack_type` -> slot+0x5C (force-overridden to 1 if attacking
  the enemy shaman while she's on a vehicle; remapped into a derived slot+0x5F); `bring_back` -> slot+0x5D; `m1`
  -> slot+0x44 (resolved through the marker-position table `0x89B7A5`, or sentinel `0xFFFF` if -1); `m2` ->
  slot+0x65 (raw - NOT looked up in the marker table, unlike `m1`); `m3` reconfirmed never passed, and the stray
  14th argument (the stale `m2` duplicate) lands in slot+0x66, so that byte isn't a genuine operand either. Also
  resolved `set_sub_struct`'s own `param_a` (slot+0x68): the resolved target's own `+0x24` id word, 0 for MARKER.
  Every field in the previously-flagged `+0x44..+0x67`/`+0x7E..+0x83` range is now accounted for: the ones not
  listed above are either the derived target position (+0x46/+0x50), the `SET_ATTACK_VARIABLE`-staged variable id
  frozen at creation (+0x4E), per-tribe AI tuning-constant-table defaults unrelated to the script
  (+0x60-0x63/+0x7E-0x83), a hardcoded 0 (+0x64), or two one-shot global per-tribe flag bits consumed on task
  creation (+0x67) - none of these are script-controlled. Two things found but NOT chased this session: a sticky
  per-tribe override path (`tribe+0x5B0`/`+0x5AC`/`+0x5AA`) that can replace the derived target position, staged
  by some other not-yet-identified opcode; and an open structural question over whether the generic task-record
  fields (+0x68 onward) genuinely fit within the 82-byte per-slot stride `0x4623E0`/`0x462730` otherwise use, since
  `+0x85` (the task-type tag) exceeds it - doesn't affect any mapping above, but worth a future session if another
  task type's own field ever appears to collide with these. Full write-up: `docs/functions.tsv` rows `0x4e5fd0`
  (extended) and `0x462790` (extended).
  **Addendum, a later session: a 5th result code found, confirming a user hypothesis about vehicle-attack
  gating.** `ATTACK`'s own transport/vehicle-readiness sub-state-machine (`0x4cceb0`, previously undercredited as
  just "a pass-through to `0x4ce2c0`" - own row now) writes **code `6` = "not enough vehicles of the required
  type"** via the SAME `0x48c650` primitive, when a vehicle-based attack (`ATTACK_BY_BOAT`/`ATTACK_BY_BALLOON`)
  doesn't have enough ready vehicles of the needed model - the exact same ceiling-division-vs-owned-count check
  tasks 19/27 (`0x4caac0`/`0x4cf970`) use in their own entry gates. Confirms `tribe+0xba5[model]` (the field both
  tasks 19/27 and this check read) is a LIVE, continuously-recounted headcount of the tribe's own vehicles of
  that model (traced to its writer, `0x4ecac0`'s own per-tribe recount pass, class-4 dispatch case) - not a
  script-configured "intends to attack by boat" flag as first guessed. **The actual relationship**: `ATTACK`
  checks whatever vehicle stock already exists at the moment it's needed and simply fails (reporting code 6) if
  short - it does not wait for or trigger tasks 19/27 to build more. Tasks 19/27 are independent, continuously
  running maintenance keeping the fleet topped up ahead of time. Separately confirmed (already-documented,
  `0x4e5580`'s own row): the AI's top-priority "construct essential buildings" check unconditionally tries to
  maintain a minimum count of boat huts (building type 13) and air/balloon huts (type 15), same as towers (type
  4) - building the HUT itself is baseline infrastructure, not gated on whether an attack is ever planned either.
- **RESOLVED this session: the guard/patrol group's actual movement order - confirmed ABSENT, not just unknown.**
  Chased by fully tracing task 24's (`0x4cedd0`, `SET_MARKER_ENTRY`/`MARKER_ENTRIES`/`GUARD_AT_MARKER`/
  `GUARD_BETWEEN_MARKERS`'s own native handler) previously-unread "between m1/m2" gather sub-dispatch
  (table `0x4cf2c4`) and all three of its own finalize variants (state 5, keyed on task-record flag `+0x2a`
  and whether `m2==-1`), plus every function any of those paths call (`0x4f3880`/`0x4f8490`/`0x4e9b40`/
  `0x4f2440`, all now traced - see their own `functions.tsv` rows). **None of them ever call `group_alloc`/
  `order_set`/`group_assign` (`0x436c20`/`0x438730`/`0x436d00`) or the player's own patrol-point assigner
  (`0x4ba9b0`) - no movement/walk/circle order is issued to the gathered troops in EITHER mode (circle-m1 or
  between-two-markers).** Troops are recruited by proximity (the shared `0x4f8490` worker-finder) and committed
  into person state 14 ("committed to a job" marker) - and `person_states.tsv` row 14 confirms state 14's own
  per-turn handler is a content-free idle/fidget cycle (cosmetic sub-state alternation on a random timer, no
  movement, no destination field). One narrow exception: the circle-m1 finalize path calls `0x41b180` (own row)
  to release ONLY type-4 (preacher) state-14 units back to their own per-type default behaviour (state 10,
  `order_execute`) - braves/warriors/firewarriors committed by this task are never released by it at all, and
  the between-two-markers finalize variants release nobody, of any type. **Net: the recruited "guard group"
  literally just stands wherever the proximity search found it and fidgets in place - there is no native
  circuit-walking/patrolling behaviour anywhere in the exe for this command family.** This is a genuinely
  different (in fact, nonexistent) mechanism from the player's own 8-slot patrol-point system (`0x4ba9b0`,
  `docs/specs/units.md` "Patrol orders") that `open-populous` currently reuses as a stand-in approximation - so
  that stand-in is not secretly "the same mechanism after all," it is inventing behaviour (actual back-and-forth
  walking) the original engine never implements for this command. Full write-up: `docs/functions.tsv` row
  `0x4cedd0` (updated), `0x41b180`/`0x4e9b40`/`0x4f2440` (new rows), `docs/person_states.tsv` row 14 (cited,
  not changed).
- **Whether a guard group is ever replenished after losses - now moot.** With no ongoing guard/patrol behaviour
  at all (units simply idle after being recruited), "replenishment" isn't a meaningful question for this task;
  nothing resembling a top-up was seen in any of the traced paths above.
- **RESOLVED this session: the gather-then-attack muster sequence, confirming the user's own hypothesis.**
  `0x4CB400` (`ATTACK`'s own task-20 handler, `docs/functions.tsv`'s own row has the full state-by-state
  write-up) turns out to be a genuine 24-substate machine, not just the "per-person sweep" a past session partly
  read. The real sequence: init/wait -> a GATHER phase (one unit-TYPE category per tick, each a percentage-of-budget
  quota - the same `INT_ATTR_PREF_*_PEOPLE`-shaped mechanism `TRAIN_PEOPLE` already uses - committing each found
  recruit to person state 14, plus a final any-type top-up for the remaining shortfall; advances once the force is
  merely non-empty, not once a hard headcount is hit) -> broadcast/commit -> a REGROUP-AT-m1 loop (confirmed as a
  genuine repeating poll, re-kicking stragglers still waiting in state 14, matching `ai-scripts.md`'s already-written
  "it leaves, regroups at `m1`... then attacks" narrative with a concrete state-machine home for the first time) ->
  the per-person sweep issuing real attack orders. **So: yes, units gather (by type quota, not a flat headcount),
  and once the gathered force is non-empty and has regrouped, the attack actually starts - the user's hypothesis is
  correct in substance**, with the gather threshold being "at least one recruit after one pass" rather than "the
  AI's full ideal force." `INT_ATTR_DONT_GROUP_AT_DT` (attribute id 1042): no gating check was found anywhere in
  the entire gather phase (substates 0/2/3/4/5, all fully read) - confirms it's never actually consulted by the
  native `ATTACK` implementation, at least for skipping the gather step itself (substates 9-16/18-23 weren't
  individually read, so not 100% exhaustive). **`PUT_PERSON_IN_DT`'s own missing engine mechanism is STILL
  unresolved** - the shaman's own branch within the per-person sweep (`0x4CC553`, own row, the natural place to
  look) turned out to be something else entirely: she reuses her own auto-cast spell-casting pipeline (the exact
  same gates/cast-call her dedicated auto-cast task, `0x4C9580`, already uses) to cast one of `ATTACK`'s own
  `spell1`/`spell2`/`spell3` operands - not a drum-tower occupancy order. So "whatever task evaluator actually
  orders the shaman into a building" remains an open question for a future session; the "guard a repair site"
  half of this item was not investigated this session either. Full write-up: `docs/functions.tsv` rows
  `0x4cb400`/`0x4cc553`/`0x4d14f0`/`0x4f4680`/`0x4f4f60`/`0x4f4ff0`/`0x4f5050`, plus caller cross-references added
  to `0x4c29a0`/`0x4c2d80`/`0x4f2100`/`0x4f3040`/`0x4f4de0`.
- **RESOLVED (later session): `PUT_PERSON_IN_DT`'s own engine mechanism - found, and it was never in `ATTACK` at
  all.** The earlier dead end above was looking in the wrong place: `PUT_PERSON_IN_DT` doesn't ride along inside
  `ATTACK`'s per-person sweep, it's its own dedicated `interpret_script` opcode (id 1097, case `0x48d22b`, bounded
  exactly between the already-known `PRAY_AT_HEAD`/`I_HAVE_ONE_SHOT` cases). Traced the full chain: the opcode
  case calls `0x4925e0` (resolves the 3 `model x z` operands) which calls `0x4e67b0` - **one of the SAME ~21
  "AI goal evaluator" functions `ATTACK`'s own `0x4e5fd0` belongs to**, called directly from the script opcode
  rather than from one of `maybe_ai_func_1`'s priority-template slots. `0x4e67b0`: claims a free AI task slot
  (silently does nothing if none free), resolves `(x,z)` to THIS tribe's own nearby class-2/type-4 "tower"
  building via a small-area search (`0x4f33d0`, own row - silently does nothing if no tower is nearby), checks
  the tower isn't already garrisoned by `model`'s type or a shaman (silently does nothing if so), then enqueues
  **task 7** (`0x4c8910`, already fully traced, previously only a "candidate" link - now CONFIRMED) with
  `param_a`=the tower's id, `param_b`=`model`. Task 7 then does the actual work it was already known to do:
  evicts any wrong-type non-shaman occupant, finds and recruits the nearest eligible unit of `model`'s type near
  the tower, commits it to person state 14, and finalizes. **Net: `PUT_PERSON_IN_DT model x z` doesn't teleport
  a specific follower into a tower - it kicks off an async "evict wrong type, then walk the nearest eligible
  `model`-type follower in" task against whichever of the tribe's own towers is nearest `(x,z)`, failing silently
  (no script-visible error) if there's no free task slot, no nearby tower, or the tower is already correctly
  staffed.** Full write-up: `docs/functions.tsv` rows `0x48d22b`/`0x4925e0`/`0x4e67b0`/`0x4f33d0` (new/updated),
  `0x4c8910` (updated to drop the "candidate" hedge).
- **RESOLVED this session: task 2 is the shaman's own autonomous "seek wildmen, cast Convert" behaviour, not
  ghost-escort management.** Fully traced its 9-state dispatch (`0x4c7a3c`): states 0-7 walk her toward a
  base-adjacent target (several position sources, a computed fallback, a claim/commit step); state 8, the task's
  real long-lived steady state, does a cheap 4-neighbour hill-climb each tick (via a newly-identified wildman
  census function, `0x4f79d0`) to drift the target toward the nearest small pocket of wildmen, then - once in
  range and off cooldown - casts spell 17 (Convert, confirmed via `open-populous3`'s own spell-id table) there
  using the EXACT SAME readiness/mana/cast primitives the scripted auto-cast task (`0x4c9580`/`SET_SPELL_ENTRY`)
  and `ATTACK`'s own shaman branch (`0x4cc553`) already use. The "reset a linked follower" block from the prior
  session's partial read turned out to be a one-shot "release whatever's currently attached to me" cleanup
  (`shaman+0x9f`, a generic back-reference, not specifically a ghost) that always ends the task once triggered,
  not an ongoing escort loop. Full write-up: `docs/functions.tsv` row `0x4c7370` (rewritten), `0x4f79d0`
  (corrected from a guessed height-function to a confirmed wildman census), `0x4c2e00` (new).
- **RESOLVED this session, with a correction partway through: task 19 is a VEHICLE mission-readiness/loading
  task (boat or balloon), not a population/building-capacity expansion decision as this same session first
  concluded.** All 13 states of `0x4caac0`'s own dispatch now read. The first pass (reflected in an earlier
  draft of this entry) mis-read the task's own "type 3/4" branch as "hut big"/"tower" building types, because
  `+0x16`'s resolved record and the literal byte values 1-4 happen to collide with class-2 (building) type ids -
  re-tracing `0x4f77e0` (the count function) directly settled it: it walks the GLOBAL object list filtering
  CLASS 4 (**vehicle**, `docs/unit_types`), not class 2 (building). So `+0x16` is a VEHICLE throughout, found by
  `0x4f92b0` via a person already linked to it (a crew member/pilot) with room to spare; type 3/4 = "air 1"/"air
  2" (**balloon**), the else branch = "boat 1"/"boat 2" (**boat**) - not hut-big/tower at all. With that fixed,
  the whole task reads as: maintain enough ready, crewed boats/balloons for the difficulty level (counted via
  `0x4f77e0`); for a balloon short of target, find a nearby vehicle-free staging cell (`0x4cec10`'s validated
  3x3 grid - itself confirmed vehicle-specific, since its own validity checks `0x4650d0`/`0x465440` explicitly
  reject any cell occupied by another class-4 object) and claim the balloon; for a boat, find the tribe's boat
  hut and compute its water-exit launch point; either way, once the vehicle still has room and is still needed,
  **load its crew/passenger slots** (`+0x7a`, a small array sized by a per-vehicle-type capacity table,
  `0x5a7940`) by committing each one to person state 14 - the same generic "committed" marker every other task's
  worker-assignment uses, here meaning "boarding." **Not found this session**: this task does not itself issue
  an `ATTACK`/task-20 order - it manages vehicle readiness and loading only; departure/attack presumably comes
  from a script's own `ATTACK ... ATTACK_BY_BOAT`/`ATTACK_BY_BALLOON` call consuming an already-loaded vehicle,
  not traced from this side. Full write-up: `docs/functions.tsv` row `0x4caac0` (rewritten a second time),
  `0x4f77e0`/`0x4f92b0` (corrected from building- to vehicle-counting), `0x4cec10`/`0x4650d0`/`0x465440`
  (confirmed vehicle-exclusivity checks), `0x465650`/`0x4f3b20` (re-confirmed as vehicle-site checks in practice
  despite being written generically).
  **RESOLVED, a later session: `0x4f2d40` traced, and the "vehicle loaded -> vehicle departs" hand-off confirmed
  absent from this task - both of this item's own open ends now closed.** `0x4f2d40` (`fn(pos, &out, radius) ->
  bool`, own `functions.tsv` row) turns out to be an unrelated notification-positioning helper, not any kind of
  order/movement primitive: it scans a `radius`-sized grid of cells around a candidate position for the first one
  whose terrain is WATER (table `0x5aa328` bit `0x2`), used here (and, confirmed by the same session, in tasks
  17/18 too) ONLY to refine the boat-hut's coarse facing-derived exit guess (`+0x12`) into a real nearby water
  cell (`+0x1e`), fed straight into `0x435730`'s own category-3 "commit/refocus" notification broadcast - never
  into a destination/order field. So the hand-off question is answered in the negative, not left open: task 19
  genuinely never sets a vehicle moving or enqueues an attack, full stop. The actual hand-off was separately
  found (by an even later session, before this correction was written back here) to live entirely in `ATTACK`'s
  own task-20 vehicle sub-state-machine (`0x4cceb0`, own `functions.tsv` row) - it independently re-checks vehicle
  stock, crews/boards the specific vehicle(s) a given attack needs, and sets them moving itself (its own state 7,
  via `0x4d14f0`); tasks 19/27 never call into it and it never calls back into them (confirmed: no reference to
  `0x4f2d40`, or to tasks 19/27's own code, anywhere in its body - it re-derives the boat's water-exit point with
  its own separate, stricter inline check instead of sharing `0x4f2d40` or any of task 19's tables, correcting
  that row's own earlier "the SAME search" wording). Full write-up: `docs/functions.tsv` rows `0x4f2d40` (fully
  rewritten), `0x4caac0`/`0x4cceb0`/`0x4c9bf0` (updated).
- **RESOLVED this session: task 27 fully traced, confirming a user hypothesis in substance ("board units into a
  vehicle, use/manage the vehicle, disembark") with one correction (it is FIREWARRIOR-specific, and it does not
  move a mis-parked vehicle).** All 11 states of `0x4cf970`'s own dispatch now read. State 0 checks the tribe can
  afford a vehicle-model's worth of transport for a requested headcount (ceiling-divided by that model's own
  passenger capacity) against a per-tribe-per-model count (`tribe+0xba5`, not independently confirmed). State 2
  (huge) runs two global CLASS-4 (vehicle) scans: one validates every occupant of already-loaded, ready vehicles
  and "selects" the fully-valid ones; the other checks whether a ready vehicle is validly parked - if so, finds
  its disembark point and unloads its passengers one at a time (`disembark_vehicle`/`0x4659d0`, already a
  confirmed function); if NOT validly parked but already half-loaded, it's selected anyway but **no movement
  order was found for it** - this is the one part of the hypothesis NOT confirmed, a vehicle short of a valid
  resting spot is left alone by this task, not redirected. State 4 then recruits troops to fill the needed
  headcount via the shared proximity worker-finder with `type_lo=type_hi=6` - **explicitly firewarriors**,
  settling the task's own "firewarrior-specific" character the prior session's partial read had only guessed at.
  States 5-9 poll for readiness, do a final pilot-commit pass, and broadcast finalize notifications; state 10
  cleans up by de-selecting any vehicles this task marked. **Not found**: an `ATTACK`/task-20 enqueue, matching
  task 19's own same gap - this task manages vehicle readiness/loading/disembarking only, not departure/attack
  itself. Full write-up: `docs/functions.tsv` row `0x4cf970` (fully rewritten), `0x4f2460`/`0x4f24c0` (corrected/
  updated), `0x4f24a0`/`0x4f24d0`/`0x4f2520`/`0x4d1d90`/`0x4d21e0` (new, named but not traced).
- **RESOLVED this session: the worker-selection tie-break is PROXIMITY, not id order.** `0x4F7DC0` (finds at
  most one worker - its own `count` argument can only be 0 or 1, anything else bails immediately) and `0x4F8490`
  (finds up to a real N, via its own `mode` argument) share the same eligibility filter but each have TWO
  selection modes: a plain list-order pass (id order - `0x4F7DC0`'s `count=0`, `0x4F8490`'s `mode=0`) and a
  genuine nearest-neighbour search by toroidal distance to a target position (`0x4F7DC0`'s `count=1`, with an
  18-cell "close enough" early-exit; `0x4F8490`'s `mode=1`, a real top-K insertion sort via its own helper,
  `0x4F8390`). **Every real call site found uses the proximity mode**, confirmed directly for `CONSTRUCT_BUILDING`'s
  own worker-assignment call (disassembled directly: `mode=1`). So `open-populous`'s current "idle braves in id
  order" guess is the WRONG mode - the real rule is "closest eligible worker(s) to the target," and the id-order
  code path, while real, appears to be dead in practice. Full write-up: `docs/functions.tsv` rows
  `0x4f7dc0`/`0x4f8490`/`0x4f8390`, plus 7 new eligibility-callee stubs (`0x4f3200`/`0x4f39d0`/`0x4f55d0`/
  `0x4f61f0`/`0x4f62c0`/`0x4f6720`/`0x4f25b0`) logged but not individually traced.
- **RESOLVED, already fully traced by an earlier session - this backlog item was stale.** "The exact
  building-site-search placement rule" beyond "a bounded number of random nearby tries" is NOT actually open:
  `0x4F7AA0` (`docs/functions.tsv`'s own row) was already fully traced - a deterministic spiral search
  (`0x49C890`) with terrain-suitability (`0x4F3DC0`) and footprint (`0x4B9A20`) checks per candidate cell, plus
  an extra water-adjacency check (`0x4F6B50`) for vehicle-hut building types - NOT a random search as
  `open-populous` currently guesses either. No new tracing needed; `open-populous`'s own "random site search"
  guess should be corrected to "deterministic spiral search from a per-tribe anchor point."
- **RESOLVED this session: `ATTACK`'s vehicle-transport sub-machine (`0x4cceb0`) traced through to the actual
  attack dispatch, closing the loop between tasks 19/27 (fleet maintenance) and combat.** Following up on the
  session's own earlier "code 6" find: state 0 checks vehicle stock (already documented); **state 2** crews the
  specific vehicles needed for this attack - disembarking invalid occupants from partly-loaded ones, and for
  empty ones, finding the nearest brave and ordering it to board (order kind `0x16`/`0x43ba10`, whose handler
  reads the target's own vehicle-attachment field - plausibly a dual-purpose "attack or board" order kind,
  gated by target class, not fully disambiguated); **state 7** calls `0x4d14f0` - now confirmed (a second call
  site found) as the generic "set the gathered force/vehicle moving as a group" primitive, the SAME function
  `ATTACK`'s own land-based substate 6 calls - this is the literal "the loaded vehicle departs" moment; **state
  17**, reached after an (unread) arrival-poll loop, calls `0x4ce2c0` - **the identical per-person attack-order
  sweep `ATTACK`'s own land-based substate 17 uses** - confirming a vehicle-borne force attacks through the exact
  same shared mechanism as a land-based one, not a separate path. **Addendum, prompted by a user question asking
  whether code 52 means "cancel the mission" - checked directly and the answer sharpens both codes' meaning.**
  `0x33`(51) IS a genuine cancellation: `0x4ce2c0` found nothing left capable of attacking, so no attack ever
  goes out. `0x34`(52) is reported AFTER `0x4ce2c0` already succeeded (the attack DID fire) - it's a one-shot
  "nudge any remaining stragglers, gated by a time/cycle cap and a regroup-quota check" tail that always runs
  once then ends the task regardless of outcome - so 52 reads as "attacked, but the final regroup nudge hit its
  own cap," a timeout/partial-success marker, not a cancel. Chasing this also surfaced the function's own true
  terminal state (18, not just the bare `0x4ce020` sentinel): it de-selects marked vehicles (same sweep task 27's
  own cleanup uses), then writes a 5TH, generic fallback code (`5`, "mission ended") via a new gate function
  (`0x48c680`) - but ONLY if nothing more specific (6/51/52) was already reported this run. **Net, closing the
  whole lifecycle**: tasks 19/27 keep a fleet stocked/crewed ahead of time; `ATTACK` re-checks stock, crews the
  specific vehicles needed, sets them moving, and on arrival issues the same combat orders a land attack would,
  ending in one of 4 now-documented outcome codes (5 generic, 6 no vehicles, 51 cancelled on arrival, 52 attacked
  but regroup timed out) on top of `0x4E5FD0`'s own original 0-3. Full write-up: `docs/functions.tsv` row
  `0x4cceb0` (substantially extended), `0x48c650` (all 5 codes consolidated), `0x48c680` (new),
  `0x4d14f0`/`0x43ba10` (corrected/extended), `0x4f3af0`/`0x4f3b10`/`0x4f5950` (new, named but not traced).

## Combat

- **RESOLVED this session: `0x416D70`, the watchtower sentry's own "visibility/LOS test," is not a line-of-sight
  check at all.** Fully read (21 instructions): it's the canonical standalone tribe-relations/diplomacy gate
  (tribe==0xFF / tribe==tribe / diplomacy bitmask `0x9608B6`) that several other combat functions
  (`0x51EAB0`/`0x51C4C0`/`0x43ABF0`/`0x51D0B0`) had each independently hand-inlined - no position, terrain or
  obstruction read anywhere in it. The watchtower sentry scan (`0x40BD20`) only ever decides to "alert" based on
  tribe/diplomacy, the same as every other combat eligibility scan in the exe - there is no separate geometric
  line-of-sight mechanism for towers. Full write-up: `docs/functions.tsv` row `0x416d70` (also corrected
  `0x40BD20`'s own stale "LOS/visibility check" label to match). Two of its 6 call sites (`0x408ED0`, `0x514410`)
  were only read as far as this one call and remain open leads of their own if a future session wants the rest
  of their scans (melee-adjacent filter, and an AoE damage scan respectively).
- **Follow-up, same session: `0x408ED0` fully traced - and `0x40BD20` turns out NOT to be an autonomous sentry
  after all.** `0x408ED0` (`docs/functions.tsv`, new row) is the per-turn, every-building re-check that silences
  an already-active "alerted" flag (`+0x9C` bit `0x10`) once no enemy remains near the building's own doorway
  cells - not a detector, a "stand-down" check. Re-reading `0x40BD20`'s own existing write-up alongside it
  surfaced a bigger correction already on record there but worth restating: `0x40BD20` isn't a per-turn
  autonomous watch either - it's the handler for the player's own "B" rally hotkey (and the rare `CALL_TO_ARMS`
  script opcode), invoked through `0x40BCE0`'s worklist walk, not `unit_processing_class_2_bldg`. **So the actual
  autonomous first-detection trigger that sets `+0x9C` bit `0x10` in the first place is still unlocated** - a
  concrete, well-scoped next step: search for writers of that bit (building `+0x9C`, word field) elsewhere in the
  exe.
- **RESOLVED, later session (2026-11-07): the "still unlocated" writer found, and it overturns the "autonomous
  sentry" framing entirely - there is no detection radius or LOS scan involved at all.** A full-exe search for
  `[reg+0x9c],0x10` writes (not just reads) in `dis.txt` turned up exactly one: a trivial 2-instruction setter at
  `0x40BAE0` (`building_set_alerted`, new `docs/functions.tsv` row) - `building+0x9c |= 0x10`, nothing else, no
  caller-side gating of its own. Its only 5 call sites are all inside `attack_order_handler`/`0x51A2A0`'s
  building-target (class-2) sub-state machine (pinned down at `0x51B0E7` in an earlier session), one per
  "hit" sub-state, each immediately after that sub-state's own `0x407810(building,6)` "shake the building" call.
  **So the real trigger is "a unit just landed a melee hit on this building," full stop** - no occupancy check,
  no garrison-type check, no tower-type check, no DT_RADIUS-scaled range: the only preconditions are the ones
  `attack_order_handler` already enforces to reach that branch at all (target is class 2/any building, target's
  tribe differs from the attacker's). The player-reported "tower alarm (song + notification) when a manned tower
  spots an enemy at range, scaled by elevation" conflates two genuinely separate mechanisms that happen to share
  one downstream consumer (`0x89D167`'s "fight involving you" flag, per `0x40BD20`'s own write-up): (1) this
  bit/`0x408ED0`'s sound-0x34 siren, which is a generic "any of my buildings is currently being melee-attacked"
  alarm with zero range component, not tower- or garrison-specific; (2) the DT_RADIUS-scaled detection radius
  (`0x40B450`/`0x40BD20`) is real but belongs to the unrelated, player-hotkey-only "B" rally command, confirmed
  in an earlier session to never run autonomously. Also found, not yet traced: `0x40BAE0`'s paired getter
  `0x40BAC0`/`building_is_alerted` has 2 call sites (`0x471129`, `0x472494`) that look like render-reveal checks
  for normally-hidden enemy objects - a plausible lead for the notification/reveal half of the alarm, left open
  for a future session (own `functions.tsv` row has the detail).
- **FOUND, later session (2026-11-07): a THIRD, genuinely autonomous combat mechanism, separate from both of the
  above - the player's own "self-defense" report (a firewarrior garrisoned in a building throws fire at a nearby
  enemy without leaving; a garrisoned warrior walks out to fight one on its own, neither via the B hotkey or the
  building-attack alarm).** Traced the issuer of order kind `0x15`/21 ("attack, self-issued auto-scan" in the
  `order_execute`/`0x432D18` catalog, previously unlocated): `0x4D4690` (own `functions.tsv` row, already known
  to run for every owned person every eligible tick from earlier Preacher-conversion tracing) dispatches by
  person type - preacher/shaman to `preacher_auto_scan`/`0x51E7B0`, firewarrior (gated by a trivial check,
  `0x51FCD0`) to its own dedicated scan `0x51E9A0` (new row), everything else to the generic melee scan
  `0x51E5E0`/`0x51EAB0` - with a GHOST-status override (`self+0x11` bit `0x8`) to a parallel scanner `0x51E6F0`
  (new row) regardless of type. **Confirmed by reading `0x51E9A0`'s own code**: the firewarrior's scan reads its
  OWN CURRENT cell (`+0x3D`/`+0x3F`) as the scan centre - it does not walk anywhere first, consistent with its
  ranged nature (`firewarrior_fire`/`0x51FBF0`) - and **nothing anywhere in this whole dispatch chain
  (`0x4D4690`, `0x51E5E0`, `0x51E7B0`, `0x51E9A0`) checks whether the unit is currently a building occupant**
  (the `+0x86` array) before running. Also confirmed the call site feeding `0x4D4690` (inside the generic
  per-person per-turn tick, `~0x4D3B3F`) only excludes units with no tribe (`+0x2F==0xFF`, i.e. wildmen/neutral) -
  no occupancy/garrison exclusion there either. **Net reading (not live-verified this session): this is one
  single autonomous "if I can see an enemy from where I am, attack it" mechanism that produces two different
  VISIBLE outcomes purely because of each type's own engagement range** - a ranged firewarrior can satisfy its
  self-issued attack order from wherever it currently stands (even a building's doorway cell, so it fires
  without leaving), while a melee type (warrior, generic scan) needs `attack_order_handler`'s own
  approach/arrival sub-states to physically close distance first, which - if it started inside a building -
  means walking out through the door before it can land a hit. Two outcomes, one mechanism, no building-specific
  code anywhere in the chain. **All four of this entry's own "open leads" resolved, later session (static only,
  no Wine/game data available in that container).** `0x51F470` (firewarrior candidate search) and `0x51EE10`
  (ghost-path candidate search) both fully traced: same square-area per-cell scan skeleton and tribe/diplomacy/
  hostility gate (reusing `0x4DE7B0`, the SAME helper `0x40BD20`'s watchtower scan uses - not sentry-specific),
  but `0x51EE10`'s own candidate filter is narrower (ghost-or-shaman-only, plus a `+0x9d==0`/per-state-table
  check) - a ghosted unit's auto-defense targets other ghosts or enemy shamans specifically, not any nearby
  enemy. `0x51F470` turned out to be a GENERIC helper, not firewarrior-exclusive: a second confirmed caller
  (`0x5028D5`, inside the `guard_control_units` per-turn walk's "any class-10 controller type other than
  6/FORMATION" branch) runs a controller object through the exact same person-targeting eligibility matrix -
  which controller type this is, and what it does with the result, is a new open lead. `0x51F470`'s own two
  result codes (previously "plausibly building vs. person, not confirmed") are now resolved: code `2` is an
  ordinary person hit; code `3` is a confirmed SEPARATE "alternate target slot of this cell" hit via a new
  helper (`0x4BAAB0`, own `functions.tsv` row), through a different per-cell table field than the person-chain
  - supporting, not just hypothesizing, the building-target reading. `0x520480` fully traced: it's genuine
  same-cell deduplication - when self (or any unit) shares its EXACT cell with another unit of the same type/
  tribe/state/cached-order-kind (further requiring BOTH ghost-flagged if self is), it hands that other unit the
  SAME order group and marks it "already acted," so a ghost and its still-living original (the most plausible
  real-world case of two units sharing a cell) attack together from one scan rather than duplicating it - not
  building-eviction, as suspected, and not live-verified whether that same-cell case ever truly occurs.
  **Order kind `0x22` is RESOLVED, not just "not yet traced": `order_execute`'s own bounds check
  (`sub eax,3; cmp eax,0x1E; ja default`) puts `0x22`(34) outside the table's kinds-3-33 range entirely
  (`34-3=31>30`), so it falls to the same silent "no handler, never completes" path as any invalid kind - a
  firewarrior's "alternate target slot" self-issued order is permanently inert once issued, never actually
  attacking anything.** `0x51FCD0`'s own gate (`unit+0xB2==1`) is still not conclusively explained, but a new
  data point was found: `0x43A4D0` (the disguise/infiltration order) tests the SAME `+0xB2` offset as a
  multi-bit flags byte (bits `0x1`/`0x2`) on a DIFFERENT unit type, confirming the offset is reused for at
  least 3 unrelated purposes across unit types (spy disguise flags, this firewarrior check, and the Angel of
  Death's own kill-count byte) - whether the firewarrior's reading is "bit 0 of a shared flags byte" or a wholly
  separate reuse remains open. No live memory check was run (none available in that container either) to confirm
  a garrisoned firewarrior's position fields really do read as "at the doorway" while inside - still open if
  this needs stronger confirmation before going into a reimplementation spec. Full write-up:
  `docs/functions.tsv` rows `0x51f470`/`0x51ee10`/`0x520480`/`0x51fcd0`/`0x4baab0` (new)/`0x432d18` (kind 0x22
  addendum).

## Notifications

- **The building-alert "song + notification" has (at least) two genuinely separate halves, and only one of them
  was found to actually do anything - the other may be dead code.** Picking up on `0x409140`/`0x409200`'s own
  already-documented but unexplored tail (writes a camera-alert position `0x89C6E5` and ORs `0x89DB05` bit
  `0x8000`, gated to the LOCAL PLAYER's own buildings only, debounced by a one-shot gate `0x89CE60`): (1)
  **the audible siren is real and already fully traced** - `0x408ED0` plays sound `0x34` on a double-gated roll
  for ANY alerted building regardless of tribe (prior session, see "Combat" above) - this part needs no further
  work. (2) **the camera-jump/banner half could not be confirmed to do anything.** A third writer of the
  identical `0x89C6E5`/bit-`0x8000` pair was found this session, inside `main_loop_inner`/`0x4EC6F0` (own
  `functions.tsv` row) - a generic "a fight involving you is happening somewhere" sweep over a not-yet-identified
  active-fight list (`0x890358`, own row, open), separate from the building-specific writers, confirming this
  notification channel is meant to be a general "something combat-related needs your attention, look here"
  signal, not building-exclusive. But an exhaustive search of every instruction form that could read bit `0x8000`
  of `0x89DB05`, or read `0x89C6E5` at all, anywhere in `dis.txt` found **zero consumers** - every other bit in
  the same per-tribe dword has a reader (mostly the level-script condition-check cluster around `0x48D8xx`), just
  not this one. The debounce gate itself (`0x89CE60`) looks like it resets every turn (traced to `0x4EC785`
  inside `main_loop_inner`, reusing a register from an unrelated adjacent per-turn stats write - not confirmed
  with full certainty it's always 0 there), so this isn't a "fires once ever" oddity explaining the missing
  reader either. **Confirmed-not-done this session**: finding the "Space" keybind (shortcuts.md: "camera to the
  tower under attack") in `process_cmd`'s own `ui_cmd` dispatch table, which would settle this definitively one
  way or the other - either it reads `0x89C6E5`/bit `0x8000` (missed by this search, e.g. via an addressing
  pattern not covered, or an indirect/pointer-based access) confirming the mechanism is real and just rarely
  exercised, or it reads something else entirely (e.g. `0x895DBB`'s own HUD-widget struct, which `0x89D167`
  already writes - "Combat" above, `0x4ECA2D`'s row) and this whole `0x89C6E5` pair genuinely never got wired up
  in the shipped game. **Concrete next step**: locate Space's `ui_cmd` case the same way B/`0xBF` (CALL_TO_ARMS)
  was found - grep `backup.xml`'s own `switchD_<addr>::caseD_<id>` symbols for `process_cmd`'s main dispatch
  table (`0x4AD814`/`0x4AD8DC`, per commands.tsv) for whichever case reads either global, and read it end to end.
- **User correction, later session: the icon-click camera-jump and the "Space" bell alarm are two SEPARATE
  systems, not one with a missing reader.** The clickable notification stack (building/fight under attack,
  preacher conversion in progress, enemy spell cast - all sharing one icon stack with a click-to-camera-jump
  action) is a different, generic multi-event system - most likely the already-identified `fire_advisor_message_
  once`/`0x44D7F0`/`render_land_ui_1` pipeline (rev/ui.md "Notifications"), whose CLICK handler
  (as opposed to its per-frame draw, already found) is still unlocated - `render_land_ui_1` (`0x44A2F0`-
  `0x44ABD4`) is the right place to keep looking (it reads/writes the shared record `0x68B6A1`/`0x68C6xx`
  nowhere else in the exe, so any click-detection for it, if present, lives inside this same function). Space
  is explicitly NOT part of that system - it's its own dedicated keybind, separate from the icon stack.
  **This session's attempt to find Space's own binding via `backup.xml`'s `switchD_`/`caseD_` symbols failed**
  (`switchD_004ab6f3`/`004abc0e`/`004adda9` are the only ones Ghidra recognised anywhere near `process_cmd` -
  none of them are the `0x4AD814`/`0x4AD8DC` table B/G use, which Ghidra apparently never recognised as a
  switch at all). **Instead, validated a reusable, much faster alternative this session: reading the remap+jump
  tables' raw bytes directly out of the exe file** (`.text` VMA `0x401000` -> file offset `0x400`, a plain
  Python `struct.unpack_from` one-liner) rather than hand-decoding the disassembly - confirmed correct by
  reproducing `ui_cmd 0xBF`/`0xC1`'s own already-known handler addresses (`0x4AD2BC`/`0x4AD318`) exactly from
  the raw table bytes. **Also discovered `process_cmd` actually chains TWO such table pairs** (an outer one at
  `0x4AD740`/`0x4AD5C4` whose own cases can fall through into the `0x4AD814`/`0x4AD8DC` pair via a shared tail
  at `0x4ABBE2`, using a DIFFERENT index formula - `raw_id-0xF` - than whatever formula the 0xBF/0xC1 cases use
  to reach the same second table directly; the two formulas were independently verified against known-good
  answers but not yet reconciled with each other) - see `0x4AAB80`'s own corrected `functions.tsv` row for
  the full mechanism. **A promising scancode-shaped lead (DIK_SPACE=0x39, DIK_RETURN=0x1C, DIK_NUMPADENTER=0x9C
  all appearing as literal comparisons inside `0x4A9D90`) turned out to be a false trail**: that function is a
  generic "set/toggle one named OPTION by id" dispatcher (already correctly identified by a prior, unrelated
  session chasing an Angel-of-Death lead), and `0x39` there is just an option id that happens to numerically
  coincide with the DIK_SPACE scancode, not an actual keyboard check - its real callers (who pass it option id
  `0x39`) were not identified. Chasing it anyway all the way through to `ui_cmd 0x5b`'s own handler
  (`0x4ABD86`, now fully traced, own `functions.tsv`/`commands.tsv` rows) found a PAUSE/UI-panel-visibility
  toggle, not an alarm - confirming this was the wrong trail, not an incomplete one. **The real Space/bell-alarm
  binding remains unlocated.** Given how easy it is to find a numerically-plausible but wrong lead in this
  exe's heavily-reused id space, **a live memory check is very likely faster than continuing static analysis
  here**: watch `0x89C6E5`/`0x89DB05` (and, as a cross-check, `0x89D167`/`0x895DBB`) while the user presses
  Space in a real game with an active fight or a building under attack, the same way `scripts/livemem.py` was
  used for the mouse-tracking investigation (`docs/cheat.md` "Docker headless rig") - this would show directly
  which global(s) actually change, if any, cutting out the dispatch-table archaeology entirely.
- **User correction, same thread: `0x4A9D90` genuinely IS a keyboard dispatcher after all - just not for gameplay
  hotkeys. It's the multiplayer chat / BYRNE cheat-code text-entry box's own per-keystroke handler.** Confirmed
  by reading the exe's own static data: `0x4A9D90` and its sibling `0x4AA1C0` (own `functions.tsv` rows) are
  function-pointer fields inside a dialog-descriptor struct at `0x5CDB98`, which also holds seven repeated
  UTF-16 `"%s: %s"` format strings - a chat scrollback entry shape (sender + message), not a settings panel.
  `0x526A80` (own row) is the generic dialog-event pump that invokes the descriptor's own callback - the actual
  reason `0x4A9D90` has zero direct callers anywhere in `dis.txt` (it's only ever reached through this indirect,
  function-pointer path, which is why the prior Angel-of-Death session and this thread's own earlier session
  both mischaracterized it from the disassembly alone). This retroactively validates the DIK-scancode-shaped
  checks inside it: Enter/Numpad-Enter (`0x1C`/`0x9C`) really is keyboard input, reading as "submit the typed
  chat line" (`ui_cmd 0xB0`); a code-`1` case reads as "cancel/close" (`ui_cmd 0x9B`, shared with `0x4AF780`'s
  own dismiss-dialog call to the same id). **Still open**: the Space-shaped case (`esi==0x39`) calls `ui_cmd
  0x5b`/`0x63`, both confirmed elsewhere to be pause/UI-panel toggles - doesn't obviously fit "type a space
  character into a chat message." Working hypothesis, not confirmed: this same per-keystroke callback may be
  shared between ordinary chat AND the separate BYRNE cheat-code entry screen (AGENTS.md's "hold TAB+F11..."
  note), with Space's effect depending on which one is active. **This does NOT answer the original "Space: bell
  alarm" question** - if anything it makes `0x4A9D90` a LESS likely candidate for that keybind now that its real
  purpose (a chat box, only reachable while that dialog is open) is understood; the live-memory check recommended
  above remains the fastest way to find the real one.
- **RESOLVED, same thread, without any live check: "the chat should have icons for which tribe to send to"
  (user recollection) - confirmed true, found end to end via the exe's own import table and strings, not by
  running the game.** With no Wine/display available in this environment to do the live check the prior entry
  recommended, searched `strings`/`objdump -x` for anything chat/network-shaped instead: found a real, demangled
  C++ import, `?SendChat@MLDPlay@@QAEHKPAGKPAK@Z` = `int MLDPlay::SendChat(unsigned long dest, unsigned short*
  text, unsigned long, unsigned long*)`, imported from `weanetr.dll` (the game's DirectPlay-style multiplayer
  library). Resolved its IAT slot with `pefile` (`0xD0C9B8`, own `functions.tsv` row) and found 4 call sites;
  the one inside the chat-send function (`0x4AE5B0`, own row) is a clean, self-contained answer: a 4-byte array
  `0x96AAB6`-`0x96AAB9` holds one "selected as recipient" flag per UI slot - slots 0-2 for the 3 tribes other
  than the local player (via an index-remap helper, `0x4A25B0`, own row, "the Nth tribe other than me"), slot 3
  a dedicated "ALL" flag. If nothing is explicitly selected, or ALL is set, one broadcast `SendChat(0xFFFFFFFF,
  ...)` goes out; otherwise one `SendChat` call per individually-selected tribe. The icon click/toggle handler
  itself (`0x49EB50`, own row, found via the same array) has real UI logic matching a typical radio-adjacent
  multi-select: toggling an individual tribe auto-syncs the ALL flag (set if all 3 end up selected, cleared
  otherwise) and refuses to let you deselect your way down to zero recipients (forces the last one back on).
  **Net: exactly the mechanism the user described** - per-tribe recipient icons plus an "everyone" option,
  controlling the destination of each `SendChat` call. Still open, lower priority: which on-screen widget/icon
  list actually owns the `0x49EB50` callback (not the same descriptor as the chat text box itself, `0x5CDB98`,
  which has no spare callback slot for it) and the other 3 `SendChat` call sites (`0x40F593`/`0x40FC2B`/`0x45438D`)
  not yet traced. **Methodological note for the next "we can't run the game" situation**: `strings -e l` (UTF-16)
  plus `objdump -x`'s import table, and demangling of any `?Name@Class@@...` C++ symbols found there, turned out
  to be a far faster and more conclusive path than guessing from UI code alone - worth trying BEFORE spending a
  long session on disassembly archaeology whenever the question smells like "what does clicking X actually DO"
  (network sends, file I/O, and other externally-visible actions are exactly the kind of thing that shows up as
  a named import, even when the UI code that triggers them is deeply indirect/callback-based).

- **RESOLVED, later session (2026-11-27), statically: the `esi==0x39` case in `0x4A9D90` and the chat recipient
  widget, both via one new find - the game's default KEYMAP, a static table at `0x5D5DE8`** (own `functions.tsv`
  row; 188 records of key, press/release, modifiers, condition callback, raw `ui_cmd`). `0x4A9D90` is the in-game
  keyboard handler `fn(scan_code, pressed)` after all (Ghidra's `switchD_004a9dca` cases are the six modifier
  keys); its `esi==0x39` branch is NOT the normal Space path - it only runs while a message box is open (`0x89C669`
  bit `0x10000000`) and only once the level is won or lost (`0x89C664` bits 2/4), sending `ui_cmd 0x5B` (show the
  level status screen, which `S`/`ui_cmd 0x63` toggles; the multiplayer variant sets the bit or sends `0x63`).
  Normal Space goes through the keymap: four bindings tried in order - `0x7B` (a building plan held: rotate it),
  `0x5A` (a flyby running: skip it), `0x5B` (won/lost: status screen), `0x59` (combat-alert camera, no condition) -
  which confirms the earlier live `0x59` hit as Space and explains why it was flaky. The `0x489470` "widget list"
  walked live earlier is this keymap, indexed by key code (its categories 1-4 were Esc and keys 1/2/3), and the
  byte pairs read as a "tribe busy" gate (`0x9845AE`/`0x98462E`/`0x9845BB`/`0x9845C7`) are Ctrl-held/Shift-held
  tests - worth re-reading `0x49E650`'s spell-icon branches with that in mind (Ctrl vs Shift + right click,
  shortcuts.md). **Chat recipients**: `0x49EB50` is the click callback of 8 widgets in HUD panel 6, the chat panel
  that `M` (`ui_cmd 0x5F`) opens through `0x4AEE40`: a 2x2 block of name boxes plus tick icons (3 other tribes,
  All). Details in `functions.tsv` (`0x5d5de8`, `0x489300`, `0x489470`, `0x4a9d90`, `0x4aa1c0`, `0x49eb50`,
  `0x4aee40`) and `commands.tsv` (`ui_cmd 0x59`/`0x5A`/`0x5B`/`0x5F`/`0x63`/`0xF`/`0x10`). Still open: whether
  `0x89C661` bit 0x8 (chat's gate) is the multiplayer flag; `0x449080`, called for Space in the message-box state.
  **Next step for the whole HUD thread**: fill `commands.tsv`'s `input` column for every id from the keymap table
  (a 10-line dump), instead of hunting keybinds one by one.

- **Attempted the recommended live-memory check, later session (2026-11-08) - initially looked like a NEW, more
  fundamental blocker than "mouse doesn't work" (ordinary gameplay hotkeys not reaching the game at all), but a
  user correction resolved it: it's a focus problem, not a broken input path.** Full method in `docs/cheat.md`
  ("`process_cmd` breakpoint method..."): a GDB breakpoint on `process_cmd`'s own `ui_cmd` argument load
  (`0x4AABA1`, fires on EVERY call regardless of id - a strictly better probe than guessing which global a handler
  might write) caught **Escape live, `ebx=0x9b`**, confirming `commands.tsv`'s own row for that id, but `b`/
  `space`/`g` initially produced zero hits. Once the game window was kept actively focused (not just activated
  once beforehand - something between test runs, e.g. a screenshot command, was stealing it back), `b` reliably
  produced **`ebx=0xbf`** (confirming the long-standing static guess for the "B: help the tower" keybind for the
  first time live) and - during one interleaved b/space run - a single hit of **`ebx=0x59`**, a previously
  uncatalogued id. Delivery remained flaky even with focus held (likely genuine X11 synthetic-event drop, matching
  this repo's older "`xdotool key Down`/`Up`... silently drops roughly a third to half of presses" note) - `0x59`
  was not reproduced in ~9 further isolated single-key attempts of either key, but `b` was also never seen to
  produce `0x59` across 11 attempts (always `0xbf` or nothing), making `space` the more parsimonious source.
  **RESOLVED (probable, not 100% certain): `ui_cmd 0x59` is very likely Space's own binding, and it is NOT a pause
  toggle or a dead end this time - it's a genuine, complete "jump camera to the current combat alert" mechanism,
  traced end to end statically after the live hit pointed at it.** Three new pieces, none previously catalogued:
  `0x4DA2A0` (runs every tick for every owned person, alongside the already-known self-defense auto-scan call
  cluster at `~0x4D3B3F`) detects a hostile sharing the person's own cell and STAGES an alert - the hostile's
  pointer into `0x8922DC`, a 96-turn TTL into `0x89C6A5`, and the THREATENED PERSON'S OWN cell into `0x89C6A1`;
  `0x4F0E00` (called every turn from `main_loop_inner`, right alongside the already-documented `0x89D167`/
  `0x890358` fight-notification writes) validates/expires that record and, while it's live, plays **sound `0x23`**
  on a periodic pulse (4x/32 turns if visible to the local player, 1x/32 turns if not) - very plausibly the
  audible "under attack" alarm itself; and `0x4ABD0D` (`process_cmd`'s own `ui_cmd 0x59` handler) consumes
  `0x89C6A1` and feeds it through a newly-traced camera-recenter pipeline (`0x417CA0`/`0x417D80`, which writes a
  camera-focus position into `0x89C6E3` - immediately ADJACENT to, and plausibly the missing other half of, the
  long-dead-ended `0x89C6E5` "camera-alert position" global from the ORIGINAL Space investigation, which searched
  for readers of `0x89C6E5` itself and found none - the off-by-one-field address may be why). Full write-up in
  `docs/functions.tsv` (`0x4da2a0`/`0x4f0e00`/`0x417ca0`/`0x417d80`/`0x4abd0d`) and `docs/commands.tsv` (`ui_cmd
  0x59`). **Still open**: confirm the key binding beyond one ambiguous live hit (a cleaner reproduction - ideally
  triggering a real in-game attack so the alert is actually pending, then pressing Space and watching `0x89C6A1`
  flip to `-1` and the camera move, would settle it definitively); the role of the second linked object `0x8922E0`
  `0x4F0E00` also validates; and what `0x478820`/`0x449080` (minor calls in this same chain) actually do. **Also
  logged as an operational hazard, not specific to this investigation**: letting a GDB session attached to this
  exe die uncleanly (`SIGKILL`/timeout instead of a real detach) leaves its software breakpoint's `0xCC` byte
  stuck in the tracee's memory, crashing the game the next time anything executes that address - this happened
  three times this session (twice from an unclean timeout, once for an undiagnosed reason after a clean detach) -
  see `docs/cheat.md`'s own write-up for the restore-byte workaround, needed every time.

- **RESOLVED, later session: which class-10 controller type reaches `0x51F470` via `0x5028B0`'s "anything else"
  branch - the previous session's own open lead from the combat self-defense tracing above.** It's type `0xA`
  ("guard control" per `docs/unit_types`), NOT a FORMATION (type 6) controller as the branch structure there
  might suggest. Confirmed via `0x4ECAC0`'s own per-turn object-classification pass (Ghidra's `init_tribe_struct`
  - a likely misnomer, confirmed to run every turn from `main_loop_inner`/`0x4EC942`, not once at level load):
  its class-10 sub-dispatch (table `0x4ED4F4`, types 1-13) pushes type `0xA` specifically onto
  `guard_control_units` (`0x890360`); type 6/FORMATION controllers go onto a different, unidentified list
  entirely. The SAME classification pass also confirmed `fight_units`(`0x890358`)/`pre_fight_units`(`0x89035C`)
  are built from controller types 8/9 (matching `docs/unit_types`' own naming exactly), and that
  `guard_control_units` ALSO receives effect type `0x5A` ("atlantis invoke" - unidentified, plausibly unused/cut
  content) and shot type `6` (not in `docs/unit_types`' own shot list at all) - so the list is a genuine mixed
  bag by design. The guard-control coordinator's own init (`0x5027E0`, new `functions.tsv` row) was also traced:
  it's a stationary sentry planted at a fixed world position (decoded from a scan-centre cell word) with a FIXED
  6-cell scan radius, running `0x51F470`'s person-targeting eligibility scan every other tick - **plausibly the
  actual "manned structure detects a nearby enemy at range" mechanism earlier sessions looked for and didn't find
  while tracing the watchtower alert bit (`0x40BD20`) and the building-hit alarm (`0x40BAE0`), both confirmed to
  have NO range component of their own.** Correction to an earlier session's framing: the scratch stack
  `0x892443` (which the guard-control init also pops from) is NOT position-job-specific - re-confirmed this
  session as a pervasively reused generic argument-scratch area used by unrelated functions exe-wide
  (`init_unit_building`/`0x403676` among them); isolate by immediate caller context, don't trust a bare search for
  all its touches. **Two concrete open leads for a future session**: (1) what allocates a type-`0xA` guard-control
  object in the first place (which building type or script action spawns a guard post sentry) - not found, the
  277-touch scratch-stack search above was abandoned as too unfocused; (2) what reads/consumes the scan result
  this coordinator stores in its own `+0x78` on a later tick - i.e. what it actually DOES once it finds a
  hostile (raise the watchtower-style alert? issue an attack order? something else?) - not traced. Full write-up:
  `docs/functions.tsv` rows `0x51f470`/`0x5028b0`/`0x4ecac0`/`0x5027e0` (new).

- **CORRECTED, later session: the "stationary sentry" framing just above is wrong - type `0xA` is the "join/hold
  a melee ring" (order kind `0xB`/11) companion object `0x519F10`'s own row already named as "a THIRD
  combat-adjacent controller type... a genuinely separate 'ring' object", not an unrelated guard post.** Both of
  this item's own open leads are now resolved. (1) **Allocator**: exactly 2 call sites in the whole exe create a
  type-`0xA` controller, `0x519F10`'s own sub-state-0 path and a second, redundant site inside `0x432DF0`'s own
  body (much bigger than its previously-documented opening bit-copy segment, own extended `functions.tsv` row) -
  BOTH reached only for order kind 11, never from a building or script action. (2) **`+0x78` consumer**:
  `0x519F10`'s own per-tick dispatch checks it before its normal sub-state switch - a nonzero result (the
  periodic `0x51F470` scan found something) resets a non-ready ring member's own sub-state back to 0, forcing it
  to re-run `attack_order_handler` - i.e. the scan lets an ongoing melee ring re-engage a new or moved target,
  not detect an approaching enemy from a fixed watch position (this companion has no fixed position at all - it's
  anchored at wherever the ring's own target currently is). Side note: since this companion's own type (`0xA`)
  doesn't match `0x51F470`'s self-type matrix (4/6/8), its ordinary person-hit result (`2`) can in practice only
  ever report an Angel of Death - its real value almost certainly comes from result `3` (the `0x4BAAB0`
  alternate-slot hit instead, which bypasses that matrix). Full write-up: `docs/functions.tsv` rows
  `0x51f470`/`0x5028b0`/`0x5027e0`/`0x432df0` (all re-corrected/extended).

## Ground fire / flame visual scale (new, 2026-11-09) - RESOLVED same day, live memory

- **RESOLVED via `scripts/scan_ground_fire.py` in the Docker headless rig (real Blast cast, see `docs/cheat.md`
  "Docker headless rig"): a live ground-fire object's own `self+0x3A`/`self+0x33` are `draw_class=2`/`model_id=5`
  - NOT `draw_class=5` as the static trace below guessed (that trace had a real error in its stack-offset
  bookkeeping, as suspected).** Table `0x5A6AF8` row 2 (`03 00 00 02 00 00 00 f0 00 22 00`) byte0=`0x03` (3D
  object-bank mesh, confirmed) and its own previously-undecoded byte3 (`0x02`) turns out to be an
  `OBJS0`/`PNTS0`/`FACS0` **bank selector**: model id 5 is empty in bank 0 but real in bank 2, and - cross-checked
  byte-for-byte against `docs/specs/objects.md`'s own banks-2-7-to-bank-0 index table (`0-5 -> 7-12`) - is
  identical to bank 0's own object 12, a camp-fire sibling ("same with logs of tile 136, a third see-through").
  Its 8 `FLAME_TILE` faces give the exact same `x -80..80, y 0..160, z -80..80` bbox as the ordinary camp fire -
  **160x160 units = 0.3125 cells, matching `campfire::SIZE`=0.31 exactly**. Net: the ground-fire's standing flame
  (and the tree-ignition/burning-building companion fire, which spawn this same object) is the SAME SIZE as a
  camp fire, not bigger. Full write-up: `docs/functions.tsv` row `0x4a66c0` (type-0xA follow-up, corrected),
  `open-populous`'s `TODO.md`/`rev/fire.md` "Flame billboard size" (updated to RESOLVED). The original
  static trace is left below as the record of what was guessed and why it was wrong, not because it's still open.

- **The ground-fire scenery object's (class 5, type 0xA) own real draw-class/model id, live-memory check needed.**
  A user question about `open-populous`'s guessed `fire_flame::SIZE`/`ground_fire::SIZE` constants (both "[ours]")
  prompted a static trace of `0x4A66C0`'s own per-type dispatch (`docs/functions.tsv` row, already traced for
  type 9/"head" statue) for type `0xA` ("fire") instead. Per-type table `0x5A79B0+type*24`: the word at `+0` is
  confirmed DEAD (never read, per the existing `0x4A66C0` row); the word at `+0xA` is used as BOTH the `0x4EE700`
  "index" arg (`self+0x33`, an `OBJS0-0.DAT` model id when the resolved draw class's renderer-kind byte is `0x03`)
  AND, via the type's own selector-byte branch (`0x4A67BC`+(type-9), value `4` for type 0xA -> jump-table entry
  `0x4A6721`, the plain "pass through unchanged" case), the `draw_class` arg into table `0x5A6AF8`. For type 0xA
  this word read directly from the shipped exe (`game/D3DPOPTB.EXE`, `.data` at file offset for VA
  `0x5A79BA+0xA*24`) is **5**: table `0x5A6AF8` row 5 (`03 00 00 00 00 00 00 f0 00 a2 00`) byte0 = `0x03` ("3D
  object-bank mesh" renderer, per `0x4708D0`'s own row), meaning model id = **5** into `OBJS0-0.DAT`. **Problem**:
  object index 5 in the shipped `objects/OBJS0-0.DAT` (bank 0) is an EMPTY record (0 faces, 0 points, zero bbox,
  confirmed by direct file read) - cannot be the mesh for a fire that is clearly visible in play, so either this
  static trace has an error somewhere in the stack-offset/arg-order bookkeeping (plausible - this parameter
  passing was re-derived by hand across two functions, `0x4A6B20`'s caller and `0x4A66C0`'s own branches,
  without a live cross-check), or type 0xA's own ground-fire object doesn't actually reach this draw path at
  runtime at all (e.g. a different code path overrides `self+0x33`/`self+0x3A` again afterward, elsewhere).
  **Next step**: spawn a ground-fire (cast Lightning or Firestorm at bare ground) and read `self+0x33` (word) and
  `self+0x3A` (byte) live off the allocated class-5/type-0xA object via `scripts/livemem.py`, then re-derive which
  `OBJS0-0.DAT` object (if any) and which `0x5A6AF8` row actually apply - a 10-minute live check that would settle
  this far faster than more static re-reading. If it turns out to be a real 3D `OBJS0` mesh object (not a
  `hfx0-0.dat` billboard, contrary to this analysis.md's earlier "hfx 90-93 is the ground-fire's own sprite,
  confirmed by eye" framing - worth re-checking which draw path actually produced the sprite seen on screen when
  that visual ID was made), its own real point bounding box gives an exact world-unit flame size directly, the
  same way `catalog::CAMP_FIRE`'s own flame boards did (160x160 units = 0.3125 cells, see
  `rev/fire.md` "Ground fire, ignited trees, and a burning building's flame").

## Spy disguise and infiltration

**MAJOR RESOLUTION (live session 2026-11-11, user-driven over VNC + gdb hardware watchpoints): the
long-missing PLAYER-FACING disguise path is found end to end** - HUD tribe-square click (spy
selected) -> `ui_cmd 0x7e` -> `0x4AA8B0` (queue armed pointer-action) -> `tribe_cmd 0x5c/0x5d/0x5e`
-> `0x444F60` second-level dispatcher -> one shared command group (order kind 0x10, target tribe in
`group+0x6`) assigned to every selected unit's SECONDARY slot `+0x8B[0]` -> next turn
`order_execute` kind-16 inline (`0x43281b`) -> `0x4DE760(spy, tribe)`. Full write-up and the
watchpoint methodology that made it capturable: `docs/cheat.md` "Spy disguise player path";
catalog rows `commands.tsv` (`tribe_cmd 0x5c-0x5e`, `ui_cmd 0x7e/0x7f`) and `functions.tsv`
(`0x4aa8b0`/`0x444f60`/`0x435780`/`0x435cb0`, updated `0x4de760`/`0x432d18`). **Follow-up session
(2026-11-12, static) resolved the leads this left open** - see `docs/cheat.md`'s own "Follow-up,
2026-11-12" subsection and the rewritten catalog rows: (a) ARM half traced (`0x49D5F0` square hover
-> `0x5cae80` -> `0x437010` context bit 0x2000 + `tribe+0xC23` selected-type bitmask -> `0x437750`
arms kind 0x10 iff a spy is selected, compat mask `0x5a7dc4+kind*22` = 0x20 = type 5 only ->
`0x4380F0` validates into `0x895e9b`); (b) there is NO idx->kind mapping - the kind travels in the
command's own arg word, the opcode only names a staging-ring slot (`tribe+0x8C0` cursor); (c)/(e)
0x37-vs-0x57 = the `ui_cmd 0x7f`-vs-`0x7e` variant pair, modifier-state-driven, 0x57 family
suppresses staged-flags bit 0x80 (plausibly queue-vs-replace) - which real button/modifier maps to
which is the one piece still unconfirmed; (d) 0x5c/0x5d/0x5e are ring slots 5-7, nothing more.
**Still genuinely open**: the 0x7e/0x7f input binding above; `0x4380F0`'s per-code jump table
(armed codes 1-0x22, each with its own validation case - a map of every pointer-action the HUD can
arm, worth a dedicated sweep). **OVERTURNED 2026-12-04 (static, prompted by the user: "you order an attack and it puts it on fire"): the player
DOES arm arson.** `0x437750` gives kind 0xF instead of attack 0x13 when only spies are selected and the pointer is
on a complete building that isn't the player's, and kind 0xD instead of 7 on an ignitable tree (`functions.tsv`
rows `0x437750`/`0x437010`/`0x4380f0`/`0x439d30`/`0x439a00`). A mixed selection, or an enemy building under
construction, still gives kind 0x13, so spies chop like the rest (the chop pose of commit 2996c7e). Live check
left: spies only, click an enemy hut, watch `0x895EA0` = 0xF. Superseded text: **The player arson question is now SETTLED (same 2026-11-12 session)
as "not player-reachable"**: the order-kind flags table's per-kind selected-type masks
(`0x5a7dc4 + kind*22`, `1 << person type`) mark kinds 0xD/0xE/0xF/0x10 as a spy-only block, but
`0x437750`'s hardcoded candidate list only ever offers 0x10 (disguise) - 0xF (building arson) and
0xD (a previously-unknown, fully-implemented "spy ignites a WOOD PILE" order, handler `0x439A00`,
own functions.tsv row) have NO issuer anywhere: designed as armable spy actions, never wired in.
The masks double as a full per-kind "who can receive this pointer order" table (work orders
brave-only, strike-scan family preacher-only, RC rebuild shaman-only, attack/move all-types).

**Reveal map completed (same 2026-11-12 session)**: every `0x4DE7F0` call site in the exe checked -
new finds: ordering any unit at a spy reveals it at order activation (inside `0x432DF0`, own row);
the attack handler (`0x51b689`), two settle/snap helpers (`0x518480`/`0x5184E0`, own row) and
`process_insect_plague` all reveal a type-5 victim on contact; and the "spotted in the enemy
settlement" rule is an ENEMY-AI TASK (`0x4F8E10` discovery roll -> `0x4F35B0` area sweep, own rows)
rolled from the task dispatcher `0x4C5CF0`, using the same `0x960812` percent table as arson's
outing roll. **Remaining spy leads**: which AI task id drives `0x4F8E10` and its cadence; the
~~`0x960802` vs `unit+0x87` gate~~ (resolved: 45% roll per check, else a guaranteed catch once the
spy has spent more than 255 ticks in its current state - an anti-loitering rule, NOT a grace period
as first written; live values tribes 1-3 = 45/255);
`0x518480`/`0x5184E0`'s exact combat trigger contexts; the `0x4DE720`-vs-`0x4DE7B0` framing
discrepancy (still unreconciled); live values for the `0x960812` percent table (needs
constant.dat or a live read).

Traced this session purely from a static `D3DPOPTB.EXE` (a cloud session - no `game/constant.dat`, no Wine, no
`livemem.py`, no way to run the game at all, only the disassembly/consts.txt route): the disguise-application
primitive (`0x4DE760`, writes the apparent-tribe byte + the exe's own named constant `SPY_DISGUISE_DELAY`=63) and
order kind 15's handler (`0x439D30`), a full approach/aim/throw-firebrand/ignite-building/discovery-roll/withdraw
sequence, issued in every confirmed case from the native AI's own spy-only dispatch branch (`0x4CE2C0`). Also
corrected `0x4D6F90`, a previous session's misattributed "disguise issuer" (it's person state 17's unrelated
on-enter handler). Full write-up: `docs/functions.tsv` rows `0x439c30`/`0x439d30`/`0x4de740`/`0x4de760`/`0x4d6f90`
(corrected)/`0x43a4d0`/`0x43b8e0`/`0x4ce2c0` (addenda), `docs/person_states.tsv` row 17. Everything below needs
either a live memory session (an agent with Wine/the running game, or the user's own measurement) or a future
static pass with `game/constant.dat` present - **not done this session, left open on purpose**:

- **RESOLVED 2026-11-27 (static, `functions.tsv` rows `0x439d30`/`0x4f8e10`/`0x4f35b0`/`0x4f6cc0`): the windup is one
  loop of anim 17 at its draw class's 2 turns a frame = 24 turns (`*0x59DF44` is `load_vele`'s per-VSTART-entry
  frame-count table); `0x89DDE7`/`0x89DDEA` are just `tribe+0xC1F` (controller type) and `tribe+0xC22` (tribe_num);
  `0x960812` is the victim's `SPY_DISCOVER_CHANCE` attribute and the roll only runs for a human player's spy; the
  discovery sweep is the 3x3 cells around the spy and only rolls for spies inside the AI's settlement area.**
  Original text: **Live values for every table this session could only read the FORMULA/shape of.** `0x439D30` substate 2's
  firebrand windup delay reads `*0x59DF44` - a POINTER variable that is zero in the static image (populated at
  runtime, presumably from a loaded resource file) - so neither it nor the paired `0x5A6AFB` table's real
  per-object numbers could be confirmed; same for the discovery-roll threshold table `0x960812` and the
  per-tribe "already alerted" latch `0x89DDE7`/relation byte `0x89DDEA` substate 4 reads. A live session should
  read these the way `livemem.py`/a debugger would, ideally cross-checked against an actual in-game timed
  infiltration attempt (stopwatch the crouch-to-throw windup, the ignite-to-reveal-roll window, count how many
  attempts before being caught at a fixed save/seed).
- **RESOLVED, later session: the bottom-6-bits "blink" countdown `0x4DE760` arms (`SPY_DISGUISE_DELAY`=63) has
  two confirmed consumers, and together they are the whole spy/disguise mechanic's real effect, not just its
  visuals.** `0x4DE7B0` (own corrected `functions.tsv` row, found via its 36 call sites across essentially every
  targeting/eligibility path in the game - the watchtower, `preacher_strike_scan`, `attack_target_eligibility`,
  the generic melee/firewarrior scans, the kind-28 handler): while the countdown is still running, a spy counts
  as its REAL tribe for every one of these checks - **the "short vulnerable transition" the user described from
  play, now mechanically confirmed**; once it reaches 0, it counts as its APPARENT (disguise) tribe instead,
  fooling them. `0x4DE700` (own new row) feeds the SAME split into both renderers (`draw_polygons`/
  `draw_polygons_globe`): while running, the spy's OWN viewer sees its colour blink between real and apparent
  every couple of turns (`simulation_turn` parity); once settled, it shows the apparent tribe steadily - **the
  "blink to the other tribe colour, then settle" animation**, also confirmed. **Still open**: what actually
  DECREMENTS the countdown each tick - no writer of just `+0xB2`'s bottom 6 bits was found this session, only
  `0x4DE760`'s own initial arm (to 63) and `0x4DE7F0`'s own full-byte clear (reveal) - so the real 63->0 timeline
  (is it 63 ticks, 63 turns, gated by some rhythm check?) is still unconfirmed; and a second, differently-framed
  accessor (`0x4DE720`, own new row) disagrees with `0x4DE7B0`'s own framing of which state means what - worth
  resolving together with the decrementer search. **One promising lead chased and ruled out this same session**:
  `+0xB2`'s own generic per-tick decrementer, `0x4D42A0` (own new row, called every turn from
  `unit_processing_class_1_person`'s shared tail) - its own per-type gate (`0x5A7090` bit `0x40`) is set ONLY for
  firewarrior (type 6), clear for spy (type 5), so it never touches a spy's disguise byte at all; it decrements a
  firewarrior's OWN, unrelated whole-byte `+0xB2` countdown instead (`0x51FCD0`'s own row, corrected). The spy's
  real decrementer is still unfound - worth a targeted search restricted to spy-only code paths (type `== 5`
  checks) rather than the generic per-person tail, or a live watch of a disguised spy's `+0xB2` byte over several
  turns. **Follow-up, later session: ran the narrower type-5-restricted search this suggested - still no
  decrementer found, but turned up TWO complete, previously-unknown reveal mechanisms instead** (own new rows
  `0x4DEF50`/`0x4DA2A0`, both operate on `+0xB2` without ever touching just its bottom 6 bits): `0x4DEF50` reveals
  a disguised spy that ends up in the EXACT SAME map cell as an enemy spy (every 4 ticks) - the likely mechanism
  behind "spotted by a spy of the tribe it imitates", with a now-confirmed exact proximity (same cell, not a
  radius); `0x4DA2A0` separately reveals a disguised spy within a tribe's own ordinary line of sight when that
  tribe is the one it currently counts as (real tribe while transitioning, disguise tribe once settled), and ALSO
  sets a trio of globals (`0x8922DC`/`0x89C6A5`/`0x89C6A1`) that read as the backing state for an on-screen
  marker, plausibly the spy-indicator UI - not confirmed which element consumes them. Both are genuinely new
  mechanisms, not the countdown's own decrementer.
  **RESOLVED, later session (third dedicated search): found it.** `unit_processing_class_1_person`/0x4D32B0
  (the per-person per-turn entry point itself, own `functions.tsv` row) has a spy-only (`+0x2B==5`) check at
  0x4D3346-0x4D3368, a few hundred bytes before the big per-state dispatch - decrements `+0xB2`'s bottom 6 bits
  by 1 (floored at 0), leaving the top 2 bits (apparent tribe) untouched. Both earlier searches focused on
  `0x4D42A0` (the OTHER, type-table-gated per-tick tail, firewarrior-only) and its callees; this check lives one
  level up, inside `0x4D32B0` itself, which is why a `grep "0xb2"`-driven pass found it among the ~55 raw hits
  but a function-by-function "what calls 0x4D42A0" trace didn't. Runs once per living person per turn
  (0x4D32B0's own single caller is `maybe_unit_state_processing_1`), so the 63-to-0 transition is exactly 63
  turns - cross-referenced against `docs/cheat.md`'s own `simulation_turn` rate (~12/s) for a ~5.25s real-time
  estimate, not independently re-confirmed live this session that this function's "turn" is that same counter.
- **The player-facing UI path to order kind 15 (arson) and kind 16 (disguise) still was not found. One
  caller family is confirmed AI-only, but - important correction, a later session, see the "RETRACTED" bullet
  further down - the underlying PRIMITIVE itself is NOT AI-exclusive, only this one entry point into it was.**
  Chased the AI's own "queue a UI-style order template, apply it to a type-filtered selection" mechanism
  (`0x435730`/`0x435780`/`0x4359B0`/`0x435CB0`, own new rows) all the way through - every one of `0x435730`'s own
  62 call sites sits inside the native AI's own task-handler address range (0x4C6000-0x4D08000), none in
  `process_cmd`/`process_tribe_cmd` - so `0x435730` ITSELF is AI-internal, and it issues kind 16 (disguise) at
  least twice more this way (`0x4C9340`'s task-13 alert, `0x4CE0A0`), on top of the already-known inline
  `0x4DE760` call in `0x4CE2C0` - three independent AI-side disguise paths through this one entry point. **This
  session did NOT also check for other, non-`0x435730` callers of the shared primitives it wraps
  (`0x435780`/`0x435CB0`) - a later session did, and found one, directly from `process_tribe_cmd` - see below.**
  A dedicated static pass through `process_cmd`'s own dispatch tables
  (`commands.tsv`'s own method) was still not attempted this session (ran out of time chasing the AI avenue
  instead) - still the recommended next static step, or a live session watching `0x438730`'s own order_set call
  stack while performing the click in a debugger.
- **Whether a player-controlled spy can even reach kind 15 at all.** The AI's own spy branch is reached through
  `maybe_ai_func_1`, the native AI task scheduler - not confirmed whether a human player's spy, given some other
  command, can enter the same order kind, or whether "set building on fire" is purely an AI behaviour the player
  only ever witnesses from the other side (as a target), with the player's OWN in-play arson (per the user's
  report, "I do this with my own spy") going through a different, still-unlocated path.
- **`0x8A03EA`'s own cell-table meaning (0x439C30's "genuine tribemate at the door" scan) wasn't cross-checked
  against the near-identical `0x8A03E4`/`0x8A03EC` slots used elsewhere in this session's own investigation** -
  plausibly the same per-cell "other object list" family at a different byte offset within the same cell record,
  not confirmed.
- **RESOLVED 2026-11-27: `0x89DDE7` is `tribe+0xC1F` (controller type, 1 = computer), not a latch.** Original
  text: **The person-state-21 table `0x89DDE7` (read by both this session's substate-4 discovery roll and the
  already-documented state-21 tick handler, `0x4D3701`) still has no confirmed meaning** - this session's own
  reading ("a per-tribe 'already alerted to infiltrators' latch") is a guess from the one new call site found,
  not independently confirmed; a live session comparing its value before/after a successful vs. failed arson
  attempt against the same tribe would settle it.
- **RESOLVED 2026-11-27: `0x960812` IS `SPY_DISCOVER_CHANCE`, read from the computer-player attribute block
  `0x9607EA + tribe*48` (index = attribute id - 1000), not through `script_vars`; `0x89DDE7`/`0x89DDEA` are
  tribe_struct fields.** Original text: **Checked, inconclusive: whether `0x439D30`'s own substate-4 discovery-roll tables (`0x89DDE7`/`0x89DDEA`,
  stride 3173 bytes/tribe, and the derived percent-curve `0x960812`, stride 48) are the exe's own implementation
  of `open-populous`'s already-documented AI-script attribute `INT_ATTR_SPY_DISCOVER_CHANCE` (id 1040,
  `ai-scripts.md`).** Computed the confirmed `script_vars` address for `SPY_DISCOVER_CHANCE`/`ENEMY_SPY_MAX_STAND`/
  `SPY_CHECK_FREQUENCY`/`MAX_SPY_ATTACKS` at every tribe index, using the one CONFIRMED accessor for that array
  (`0x48C650`'s own row: `script_vars[tribe_idx*3138 + var_id]`, base `0x9607B2`) - none land anywhere near
  `0x89DDE7`/`0x89DDEA`/`0x960812` (a different `0x89xxxx`/`0x96xxxx` region, no arithmetic overlap with the
  3138-dword stride). **So this session's own discovery-roll tables are NOT a direct read of the script-variable
  array through the one confirmed accessor** - either they're a genuinely separate, hardcoded diplomacy/threat
  table unconnected to any AI-script attribute, or `INT_ATTR_SPY_DISCOVER_CHANCE` reaches them through a
  DIFFERENT accessor this session didn't locate (e.g. a value copied out of `script_vars` into a smaller
  per-tribe cache at AI-init time, the way `0x461D70`'s own row already documents a similar "copy tribe setup
  into a smaller per-tribe AI cache" pattern for OTHER attributes). A future session should look for every
  OTHER reader of `0x89DDE7`/`0x89DDEA` (not just this one call site) and check whether any of them also reads
  `script_vars[tribe_idx*3138 + 1040]` nearby, which would confirm a copy-out rather than a coincidence.
- **RESOLVED, later session: the opcode-0x4E staging record's own consumer is `process_tribe_cmd`'s own
  `caseD_4e` (tribe_cmd 0x4E, `0x43FBAD`, own new `commands.tsv` row) - "reveal this specific unit" (resolves
  the command's own arg2 as a unit id, validates it, calls `0x4DE7F0`).** So `0x47B1D0`'s own hover/pick code
  (previous bullet) queuing this opcode for a disguised enemy spy whose apparent tribe matches the viewer really
  does end in that spy being revealed - the "hover a spy, the cursor changes" mechanic resolves into "hovering/
  targeting a disguised enemy spy under the specific condition `0x47B1D0` checks auto-reveals it", not just a
  cosmetic cursor swap (though a cursor swap may ALSO happen somewhere in the same hover-handling code, not
  separately confirmed). Combined with the AI worker-finder/combat-targeting callers already on `0x4DE7F0`'s
  own row (12 total call sites, see that row) and `0x432DF0`'s own extended row (any newly-targeted-by-an-order
  unit that turns out to be a spy gets revealed too), **every confirmed reveal trigger is now accounted for**:
  same-cell enemy spy (`0x4DEF50`), seen-in-plain-sight-by-the-imitated-tribe (`0x4DA2A0`, cross-referenced this
  session with `tower_detection_radius`/`0x40B450`'s own row to explain the community-reported "a spy in a tower
  unmasks enemy spies over a large area"), and targeted-by-any-order-or-hover (`0x432DF0`/`0x43FBAD`). Checked
  online this session (user's own suggestion) for independent confirmation - Giant Bomb's wiki (via web search,
  page itself blocked by this session's own network allowlist - summary only) describes the disguise breaking if
  "an enemy follower's AI has line of sight to the spy's sabotage" or "the opposing shaman right-clicks it";
  another enemy spy seeing it also exposes it; and a spy garrisoned in a guard tower unmasks enemy spies over a
  large area. **Later in the same session, the user directly pasted the full text of
  [wiki.popre.net/Spy](https://wiki.popre.net/Spy) (this session's own `WebFetch` is also blocked on that host -
  the user's paste is the only text of this specific page read this session, credited here per their own
  request) - corrects and extends the Giant Bomb summary on several points:**
  - **Disguising is a LEFT-click, not right-click**, on an enemy tribe's colour icon on the HUD side panel near
    the shaman shortcut icon - "the icon switches to a masking button" once a tribe is chosen. The existing
    static finding (kind 16, `0x4DE760`) doesn't pin down a specific click handler either way (still open, see
    the bullet below) - this corrects the loose "clicking an enemy tribe's colour" framing to the exact UI
    location and button, not the earlier session's unsourced guess at which mouse button.
  - **Reveal is confirmed RIGHT-click** ("finding him and right-clicking him") - matches this session's own
    `0x47B1D0`/tribe_cmd 0x4E finding exactly, no correction needed there.
  - **Arson/sabotage uses the SAME procedure as an ordinary attack order**: "simply select the spy and left-click
    a target to set it ablaze" - i.e. the wiki describes no separate dedicated command for arson, just a normal
    attack-click whose target happens to be a building. Also: **"if a spy is not disguised when attempting to set
    a fire, he will be quickly attacked"** - implying an undisguised spy's attack-click on a building still goes
    through SOME arson-flavoured path (and fails/retaliates) rather than being silently treated as generic melee.
    This reframes the still-open "player-facing UI path to order kind 15" item just above: the likely entry point
    is not a separate UI case at all, but a **spy+building-target special case inside the generic attack-order
    path** (`attack_order_handler`/`0x51A2A0`, `attack_target_eligibility`/`0x51C3C0`) - see the new bullet below
    for where this was chased. **RULED OUT, later same session**: fully swept `0x51A2A0`'s own two previously
    untraced `[reg+0x2a],0x2` checks (`0x51B84E`, `0x51C81D`) and every read of the attacker's own type byte inside
    `0x51C4C0` (`attack_target_eligibility`'s generic fallthrough, where a spy/type-5 attacker lands) - **no
    type-5+building special case exists anywhere in the order-execution/eligibility layer** (own updated
    `functions.tsv` rows `0x51a2a0`/`0x51c4c0`). One genuinely new, narrower finding turned up along the way:
    ordering a spy to attack a class-9 ("shape") target unconditionally reveals it (`0x51B682`, calls `0x4DE7F0`
    whenever the attacker's type is 5, regardless of disguise state) - a fourth, narrower reveal trigger, distinct
    from the three already catalogued above. **Conclusion: the wiki's "arson uses the same procedure as attacking"
    must describe the PLAYER-FACING click (select spy, left-click target), not a shared underlying order kind** -
    whatever decides kind 15 vs. kind 19 for that click has to happen in `process_cmd` itself, before an order is
    ever queued/executed - pushing the open "player-facing UI path to kind 15" question fully back onto the
    already-recommended, still-not-attempted static pass through `process_cmd`'s own dispatch tables (next
    bullet), now with higher confidence there's no shortcut through the execution layer instead.
  - **"Multiple Burns"**: a spy can set fire to several Huts in one go by holding Ctrl and left-clicking each Hut
    in turn (not confirmed whether this extends to other building types). Not chased this session but worth
    connecting to the ALREADY-confirmed Ctrl+Alt+click patrol-point mechanism (`0x4BA9B0`'s own row,
    `for-open-populous.md` §11): that mechanism stores up to 8 targets in a unit's own secondary order slots
    (`tribe+0xC5C` counter, slots 0-7) and `order_advance`'s round-robin scan then visits them in sequence - a
    very similar-shaped "hold a modifier, click several targets, they queue and execute one after another"
    behaviour. A Ctrl-click (no Alt) multi-burn queue could plausibly be either the SAME mechanism with a
    different modifier-key gate, or a sibling one built the same way; not traced, a concrete next lead (check
    `0x4BA9B0`'s own modifier-key read, and whether `process_cmd`/`process_tribe_cmd` has a second, Ctrl-only
    entry point near it using the same slot-counter pattern but issuing kind 15 instead of kind 6/0xB). **User
    clarification**: this is a CHAINING queue, not simultaneous multi-target arson - the spy finishes (or
    abandons) the current burn, goes idle, THEN advances to the next queued Hut, one at a time. This is exactly
    the user-visible behaviour `order_advance`'s own already-documented round-robin slot scan produces for patrol
    points (advance to the next non-empty secondary slot once the current one's order ends) - strong support for
    "same slot-queue mechanism, Ctrl-only modifier, kind 15 instead of kind 6/0xB" over a sibling/parallel
    mechanism. Next step unchanged: find the modifier-key read and the (still-unlocated) `process_cmd`/
    `process_tribe_cmd` entry point that queues kind 15 into these slots. **Checked, a later session: the
    modifier-key read itself is still unlocated, but a plausible candidate surfaced and is worth chasing first.**
    `0x895DAA` bit `0x1` already gates a runtime fork between `tribe_cmd 0x7B` vs `0x2A` inside `ui_cmd 0x71`'s own
    case (own `commands.tsv` row, "plausibly 'ctrl held'"); its only 2 readers in the whole exe are both inside
    that one case, and no literal-address WRITER of this byte was found anywhere in `dis.txt` - meaning (by the
    same reasoning `0xD0595C`/`mouse_device`'s own row already established for the cursor position) it's almost
    certainly written through a pointer into a device object's own buffered-state, not a literal global address
    grep can find. **Chased, a later session: found the exe's only OTHER `DirectInputCreateA` call (`0xd05e58`,
    own new `functions.tsv` row) - but it reads as a JOYSTICK, not a keyboard** (its ctor sets up DIPROPRANGE-shaped
    axis-range properties, and its runtime accessor is queried with small enumerated button indices 2/3/5/8, not a
    256-entry scancode table a keyboard's `GetDeviceState` buffer would need), so this does NOT resolve the lead.
    Also checked and ruled out the simpler alternative: `backup.xml` has no actual import of `GetKeyState`/
    `GetAsyncKeyState`/`GetKeyboardState` anywhere (all three are unused type-library declarations only, zero
    `EXT_LIBRARY_REFERENCE` entries) - this exe does not poll Win32 keyboard state directly either. **Net,
    reframed: the Ctrl/Shift read is most likely inline `WM_KEYDOWN`/`WM_KEYUP` window-message handling into a
    custom bit array** - invisible to both the DirectInput-device and import-symbol searches tried so far, since
    it would just be a `cmp`/`je` against a literal `0x100`/`0x101` message constant inside the window procedure,
    writing straight into a bit of `0x895DAA`'s own byte (or a sibling one) rather than through any named API or
    device vtable call. **Next concrete step**: find the window procedure itself (the `WndProc` registered via
    `RegisterClass`/`CreateWindow`, or whatever dispatches `PeekMessage`/`GetMessage` results - a Win32-imports
    grep the same way the DirectInput chase worked, looking for `DispatchMessage`/`RegisterClassA`/`CreateWindowA`
    in `backup.xml`'s own `EXT_LIBRARY_REFERENCE` entries) and read its own message-switch for `WM_KEYDOWN`
    (`0x100`)/`WM_KEYUP`(`0x101`)/`WM_SYSKEYDOWN`(`0x104`) cases with `wParam` compared against `VK_CONTROL`(`0x11`)
    or `VK_SHIFT`(`0x10`) - that should lead straight to whatever byte(s) get toggled, then cross-check against
    `0x895DAA` and every tribe_cmd-queuing case in the kind-15/arson-capable range the same way originally planned.
  - **Also checked this same later session, a negative result worth recording**: swept every one of the shaman
    resolver's (`0x4F25A0`, own new functions.tsv row) 23 call sites exe-wide looking for a dedicated "select the
    shaman" HUD button - all 23 are AI-task/AI-script code, none in `process_cmd`'s own two switches (now fully
    catalogued, see the function's own row for that sweep) or the `0x4A0F00-0x4A1400` stats-panel widget-callback
    cluster (`0x450F30`'s own row - its 6-entry jump table is now FULLY resolved: indices 0/1/2/3 are the
    type-filtered idle-select siblings already documented, **index 4 is `tribe_cmd 0x48`, "select all units
    excluding the shaman" - own new commands.tsv row, found while chasing this very question**, index 5 is
    `tribe_cmd 0x72`, "select units near a position", own new row). So there is likely no dedicated select-shaman
    primitive at all - a player probably reaches her through the same generic single-unit-select path
    (`tribe_cmd 0x2A`/`0x7B`) as any other unit, though that generic path's own UI click entry point was not
    independently traced to confirm it. The spell-selection UI and the disguise-icon click were also not found in
    this same cluster or either `process_cmd` switch - **both now look likely to be ANOTHER small standalone
    widget-callback cluster analogous to `0x450F30`'s own, not yet located** (this exe's HUD evidently splits
    "panel button clicks" across several small per-panel dispatcher functions like this one, rather than one
    central table) - worth a targeted search for a sibling dispatcher with the same "6ish-entry jump table of
    `set_tribe_command` tail blocks" shape, called from a DIFFERENT small cluster of standalone callbacks, nearer
    whatever code already handles the spell-bar/tribe-colour HUD region (not identified this session).
  - Also mentions a spy is weak in melee (reportedly ~3 spies needed to kill 1 brave) and a minor "attacking a
    damaged building mid-repair" glitch - both consistent with/orthogonal to this session's own findings, not
    independently chased (the combat-weakness number would need `game/constant.dat`'s own per-type stat table,
    already flagged as missing above; the repair glitch is a minor curiosity, not core to disguise/arson/reveal,
    left untraced by design).
  All of the reveal-trigger claims now have a matching, independently-derived static mechanism except the
  specific "opposing SHAMAN right-click" framing from Giant Bomb (the reveal commands found are not
  shaman-specific - any targeting/hover reaches them) - a minor discrepancy, plausibly just how players describe
  "select a unit (often your shaman, since it's commonly kept selected) and right-click the suspect".
- **RETRACTED, later session: the "arson/disguise may be AI-exclusive" working hypothesis just above does NOT
  hold up - there IS a player-reachable path into the exact same underlying primitive, found by re-checking the
  user's own hypothesis that this was a shared subroutine/controller, not an AI-only script.** `0x444F60` (own
  new row) is `process_tribe_cmd`'s own shared handler for a whole RUN of tribe_cmd opcodes (0x1E-0x5E, 65 ids,
  Ghidra-folded onto one address because the per-case code is byte-identical) - reached directly from the
  player's queued tribe commands (`set_tribe_command`/`0x479CF0`, fed by `ui_cmd` clicks via `commands.tsv`'s own
  already-documented chain), and it calls the EXACT SAME `0x435780`(write a template)/`0x435CB0`(apply to
  selection by type) pair the earlier session's own AI-task callers (`0x435730`) use - **with the order KIND read
  directly from the player's own command argument** (`arg1`, masked to 16 bits - verified against the call
  site's own stack cleanup), not hardcoded. So a tribe_cmd in this range carrying `arg1=0x10`(16, disguise) or
  `0xF`(15, arson) WOULD issue exactly those orders to the player's current selection through this path - the
  mechanism is generic/shared, not AI-exclusive; the earlier conclusion only reflected that the ONE caller family
  checked (`0x435730`) happened to be AI-only, not that the underlying primitive was. **Still not found: which
  SPECIFIC one of the ~9 aliased opcodes, queued from which `ui_cmd` case, actually carries `arg1=16` for the
  real disguise click.** Every literal-opcode `set_tribe_command` call site in this range (4 found, opcodes
  0x1E/0x27) passes `arg1=arg2=0` and reads as an unrelated population-milestone-notification feature (a sound/
  flag write and a population-threshold check nearby, no spy context) - so the real disguise-issuing call, if it
  uses this exact path, passes `arg1` via a register computed from UI state (which tribe icon was clicked),
  not a literal int - a concrete, much narrower next step than the earlier blind sweep: find a `set_tribe_command`
  call site (or a `ui_cmd` case feeding one) in `process_cmd`'s own body where the pushed opcode is one of
  {0x1E,0x26,0x27,0x37,0x38,0x39,0x3A,0x3B,0x3C} (or any other alias not yet enumerated from `backup.xml`) and the
  arg1 push is register-sourced rather than a literal `0`.
- **New lead, later session (chasing the HUD dispatch question from a different angle - see the new "HUD widget
  dispatch" section below): not every player action goes through `process_cmd`'s own two switches at all.** Found
  a cluster of ~14 small, standalone widget-click-handler functions (`0x4A0F00-0x4A1400`) that call straight into
  a shared dispatcher (`0x450F30`, own `functions.tsv` row) and from there `set_tribe_command` directly - entirely
  bypassing the catalogued `ui_cmd` numbering space. This is a plausible explanation for why multiple sessions'
  exhaustive sweeps of `process_cmd`'s own switches (`switchD_004aabca`/`switchD_004abc0e`, ~150 case ids between
  them, now both fully catalogued - see `docs/commands.tsv`) never turned up a literal disguise(kind 16)/arson
  (kind 15) click handler: **the tribe-colour HUD icon the user described (left-click, near the shaman shortcut)
  may well be one of these same standalone widget callbacks, not a numbered `ui_cmd` case at all** - worth
  checking the SAME `0x4A0Fxx`-`0x4A14xx`-shaped address range (or wherever else similar small per-widget
  callback clusters exist) for one that computes `arg1=0x10` before calling `0x444F60`'s own tribe_cmd range (or
  queues straight into `0x435780`/`0x435CB0`, the shared template-apply pair), rather than continuing to sweep
  `process_cmd`'s own switches (now exhausted for this purpose).

**Bounded re-check, 2026-11-27 (player UI path to kinds 15/16)**: kind 16 (disguise) stays resolved (top of this
section). For kind 15 one more static data point, against the user's in-play report that a spy's attack on a
building sets it alight: the per-action x per-type object table (`0x5A6D50`, 9-word rows by person type) gives the
spy its OWN entry in row 6, the building-attack axe chop (object 0x1E = anim 11 with the spy's draw class 17), and
row 14 holds the two 'set fire' objects (0x64 brave, 0x65 spy, anim 17) - i.e. the exe expects a spy ordered to
attack a building to chop at it like any follower, and only the arson order to use the firebrand. Still no
player-side issuer of kind 15 found; not chased further (bounded). The remaining concrete lead is unchanged: a
live watch of a human spy's `+0x2C`/order kind while the user left-clicks an enemy hut, to see whether kind 19
(chop) or kind 15 (firebrand) actually runs.

## Live-session attempt at the disguise-icon click, stalled on GUI automation friction (later session, no new static ground covered)

Picked up the "a live session is the concrete next step" recommendation repeated throughout the section above,
specifically to catch `0x4DE760` (the disguise-apply primitive) with a GDB breakpoint while actually performing
the left-click-a-tribe-icon action in the Docker/Xvfb/openbox rig (`docker compose up -d`, same container as
`docs/cheat.md`'s own "Docker headless rig" section). Got as far as confirming the rig still works end to end
(container starts clean, `-allres` launch reaches the main menu, `xdotool mousemove`+`click` DOES reach the game
now that openbox is running - confirmed by successfully navigating "Nouvelle Partie" by mouse click alone) but
**did not reach an actual disguise-icon click attempt this session** - burned the whole session's budget on
menu-navigation friction instead: the main menu's default-highlighted item persists across restarts and changes
based on the LAST item a session clicked (confirmed: clicking "Nouvelle Partie" once made it the new default,
confirming `docs/cheat.md`'s existing warning about this); keyboard `Down`/`Return` navigation works but drops
keys often enough that a 2-keypress sequence landed one row short more than once; a later in-tutorial dialog's
own "OK" button resisted several `xdotool mousemove`+`click` attempts at computed coordinates (window geometry
read correctly via `xdotool getwindowgeometry`, 728,455/640x480, scale math checked against the screenshot
several times) without ever landing - not root-caused, possibly a coordinate rounding issue specific to small
UI widgets vs. the large main-menu text rows that DID click reliably.

**Found via the host filesystem while looking for a shortcut past the campaign's own level-unlock gating**:
`~/.wine/drive_c/Program Files (x86)/Bullfrog/.../SAVE/` already holds several save games from prior real play,
including `SAVGAM06.HDR`+`.L23`, `SAVGAM07.HDR`+`.L24` (levels 23/24) - likely a much faster route to a
multi-tribe, already-developed game (possibly with a spy already trained) than grinding a fresh level - worth
loading one of these via "CHARGER PARTIE" first thing next session instead of "NOUVELLE PARTIE", once past the
main menu's own click/highlight quirks above.

**Concrete recommendation for whoever continues this**: either (a) retry the live click, now forewarned about
the menu-default/key-drop/small-button-click issues above, loading a SAVE directly to skip straight to a
developed multi-tribe game - or (b) the OTHER still-open static lead from the same investigation thread above is
arguably more promising and doesn't need any of this GUI fighting: find the window procedure
(`RegisterClassA`/`CreateWindowA`/`DispatchMessage` in `backup.xml`'s own `EXT_LIBRARY_REFERENCE` entries) and
read its `WM_KEYDOWN`/`WM_LBUTTONDOWN`-equivalent message switch directly - this was already identified as the
likely real location of both the Ctrl-modifier read AND, plausibly, the HUD click dispatch itself, entirely from
the executable alone, no live session required.

**Lead (b) chased, a later session: found the real `WndProc` and read its full message switch - rules out both
halves of the hypothesis above.** `create_window`/`0x4B0D10` is the actual `RegisterClassA` call site (own new
`functions.tsv` row), registering `lpfnWndProc = 0x4B0840` (`wnd_callback`, thin stdcall-to-fastcall shim) which
tail-calls into the real dispatcher at `0x4B0870`. Its full `msg` (`edi`) switch, read byte-by-byte, handles
exactly: `WM_DESTROY`(2), `WM_ACTIVATE`(6), `WM_PAINT`(0xF), `WM_CLOSE`(0x10, calls `0x500A20`),
`WM_ACTIVATEAPP`(0x1C), `WM_KEYDOWN`/`WM_KEYUP`(0x100/0x101, see below), `WM_SETCURSOR`(0x20),
`WM_MOUSEACTIVATE`(0x21), `WM_POWERBROADCAST`(0x218, returns `BROADCAST_QUERY_DENY`=`0x424D5144` unconditionally)
- everything else (the default arm) goes straight to a `DefWindowProc`-equivalent call (`ds:0xd0c8d0`). **There is
no `WM_LBUTTONDOWN`/`WM_MOUSEMOVE`/any mouse-message case at all** - mouse input is definitively NOT handled via
window messages anywhere in this exe, confirming (rather than just assuming, as every prior session's HUD-click
search implicitly did) that the per-frame-poll architecture already being chased (`0x4A0F00`-`0x4A1400` etc.) is
the ONLY path for clicks; **this static lead for the HUD click dispatch is now closed, not just deprioritized**.

The `WM_KEYDOWN`/`WM_KEYUP` case (`0x4B0A72`-`0x4B0AB1`) is also a dead end for the Ctrl-modifier read, but a
more interesting one: it does NOT compare `wParam` against `VK_CONTROL`/`VK_SHIFT` at all (the hypothesized
`cmp`/`je` against `0x11`/`0x10` that was the whole reason to look here) - instead it generically indexes a
256-byte "key held" table at `0x98F140` by the raw VK code (`bl`, the low byte of `wParam`) on every key, plus a
sibling 256-byte "just pressed this frame" edge-latch table immediately after it at `0x98F240` (set once, on the
0-to-1 transition only, presumably consumed/cleared elsewhere each frame - that consumer not chased). **Exhaustively
grepped and found NO other reference to `0x98F140` anywhere in the whole executable** except these two writers and
one `rep stos`-based clear (`0x4B1DF0`, zeroes all 256 bytes, likely on focus-loss/window-create) - meaning either
this table is genuinely dead/unread code (plausible: it has exactly the shape of a leftover raw-text-entry or
cheat-code-listener input path, not the game's real control-reading mechanism), or it IS read but only through a
register-indirect pointer whose value `0x98F140` was never written as a literal immediate anywhere traceable by
static grep (e.g. stored once into a device/struct field as runtime data, not as an instruction operand) - would
need a live memory watch on `0x98F140`/`0x98F240` (or on `0x895DAA` itself, the actual modifier-bit byte this
whole chase is after) to settle which. **Net: all three independent static hypotheses for the Ctrl-modifier read
are now exhausted** (DirectInput device buffer - ruled out, only other `DirectInputCreateA` site is a joystick;
Win32 `GetKeyState`-family - ruled out, unused/unimported; inline `WM_KEYDOWN` bit toggle - ruled out just now,
real handler is a generic VK table with no confirmed reader) - a live watchpoint on `0x895DAA` during an actual
Ctrl+click in the Docker rig is now the only lead left for this sub-thread, same rig/same recommendation as the
disguise-icon click attempt above, worth doing in the same live session rather than as a separate one.

**Live attempt resumed, same later session, got substantially further than the previous attempt above but still
short of an actual disguise click.** Picked up this section's own "load a SAVE directly" recommendation: relaunched
the Docker rig (`docker compose up -d` already running from before; `wine D3DPOPTB.EXE -allres`, run as the
container's actual non-root user - **note for next time: the Wine prefix lives under `~laurent/.wine`, not
`~root/.wine`; `cd ~root/...` silently fails/launches nothing**), dismissed the legal splash, used "CHARGER
PARTIE" and loaded a save (landed on level 25, "A l'aube de la création", via the save list's default-highlighted
entry - mouse-clicking a specific OTHER row in that list, e.g. the more promising-sounding "CHEATING" save,
**never visibly worked**: neither a plain click nor `Up`/`Down` arrow-key navigation changed which row was
selected, only the big 3-way CHARGER/list/RETOUR focus cycle moved - this list's actual row-selection input
method is still unknown, worth a fresh approach next time, e.g. double-click or `PageUp`/`PageDown`), then
`Return` through the star-map to actually enter the level, then `Return` again to dismiss the level's own
intro-dialog. Ended up in real, live gameplay on a developed-looking tribe (firewarrior hut tooltip visible,
several worshippers wandering) - **furthest this investigation has ever reached live**.

**Mouse-click calibration, worked out the hard way, worth recording precisely so a future session doesn't
re-derive it**: the game's own rendered/software cursor position is NOT the same thing as the X11 pointer position
`xdotool` reports/controls, and the two are not resynced by an absolute `xdotool mousemove` - confirms this is a
DirectInput RELATIVE-mode cursor (consistent with `docs/trace-backlog.md`'s own earlier `0xD0595C`/`mouse_device`
reasoning for the Ctrl-modifier byte). The two positions only stay coupled via the DELTA of each individual X11
pointer move, and **only while the X11 pointer's start and end points both stay inside the actual game window's
pixel rectangle** (`xdotool search --name Populous getwindowgeometry`, e.g. `728,455`/`640x480` this session) -
step outside that rectangle even once (easy to do with one large `mousemove_relative`, since the window is only
640px wide) and that motion silently stops being delivered to the game at all (confirmed via `xdotool
getmouselocation`'s own `window:` field changing to a different, non-game window id when this happens), with NO
error and no visible symptom other than "the cursor stopped moving in screenshots." **Working method**: (1)
screenshot, locate the rendered cursor pixel in the image (remember the screenshot is the FULL 2256x1504 Xvfb
root downscaled for display - multiply the on-screen preview's coordinates by roughly 1.128 to get real pixels,
or just crop+upscale a region with `convert -crop ... -resize 400%` for a precise read instead of eyeballing the
downscaled preview); (2) compute the pixel delta to the target and check it's small enough that
current-X11-pos+delta stays inside the window rectangle (near window-center, roughly ±300px horizontally /
±200px vertically is safe; a bigger single jump needs splitting into two or more smaller `mousemove_relative`
calls, each re-verified); (3) send exactly ONE `xdotool mousemove_relative -- dx dy` (the `--` is required for
negative values) and re-screenshot before sending another - chaining several relative moves without checking
in between was the single biggest source of wasted attempts this session, since a move that silently failed
(pointer already near/past the edge) gives no feedback and every subsequent delta compounds the same wrong
base. An absolute `xdotool mousemove` is safe to use freely to GUARANTEE the X11 pointer is back inside the
window before starting this process (e.g. jump to the window's center) - it does change the game's internal
cursor position too (by whatever delta it implies), but that's fine since the next step re-measures from a
screenshot rather than assuming where the cursor ended up.

**Did not get as far as finding a spy or the disguise icon this session** - spent the remaining budget
re-deriving the above calibration method live (the person/building sprites are small enough that the early,
uncalibrated attempts kept missing). Concrete next step for whoever continues: with the method above in hand,
pan the camera (arrow keys, or edge-scrolling - not tried yet) to find a spy-class unit or a spy-training hut,
select it, and watch for a disguise-icon widget in the left-hand HUD column (visible in this session's
screenshots as a vertical stack of ~16 icon buttons, none yet identified) - then click it with a GDB breakpoint
on `0x4DE760` (the disguise-apply primitive) armed per `docs/cheat.md`'s own breakpoint methodology, which should
finally produce a real call stack / caller address for the still-unlocated `ui_cmd` case. The save loaded this
session (whichever one the "CHARGER PARTIE" list's default first row is - not confirmed which named save that
corresponds to on disk, since the row-selection problem above was never solved) is still active in the running
container if resumed before the next container restart.

## HUD widget dispatch: idle-unit selection, panel toggle, building-type candidate (later session)

Chased a parallel user-reported lead (HUD actions: dispatching units to buildings/vehicles, spell selection, a
stats-panel "add idle units of a type to selection" button, HUD tab-switching, a dedicated select-the-shaman
control) by pulling `process_cmd`'s own two internal switch statements wholesale via Ghidra's own switch analysis
(`switchD_004aabca` and `switchD_004abc0e`, ~150 raw `ui_cmd` case ids between them, neither previously
extracted by any session - see `docs/functions.tsv`'s own note on `process_cmd`, `0x4AAB80-0x4AD5C3`) and tracing
the previously-uncatalogued contiguous `0x6e-0x96` id block plus its downstream `tribe_cmd` targets. Full detail
in `docs/commands.tsv` (`ui_cmd` rows `0x6e`/`0x6f`, `0x71`-`0x78`; `tribe_cmd` rows `0x2a`, `0x2b`, `0x53`-`0x55`,
`0x60`, `0x67`, `0x7b`, `0x7d`) and `docs/functions.tsv` (`0x450F30`, `0x4DE610`). Headline results:

- **RESOLVED: the stats-panel "select all idle units of a type" button is now fully traced**, from the HUD click
  (a cluster of standalone widget callbacks at `0x4A0F00-0x4A1400`, calling a shared dispatcher `0x450F30`) down
  to the actual selection mechanism (`tribe_cmd 0x53`, `0x43FD62`: walks the tribe's own `person_units` list,
  filters by type, claims and sets the selection flag `+0x7A` bit `0x80` on each match - the same selection bit
  `0x4BA9B0`'s own patrol-point row already established). Three sibling ids (`0x54`/`0x55`/`0x7D`) are confirmed
  queued from the same dispatcher's other jump-table slots but their own handler bodies weren't read this session
  - a quick follow-up (read their own `switchD_0043e922` case bodies, confirm they're structurally identical to
    0x53 with a different type filter) would close this out completely, along with the 2 further jump-table slots
    (indices 4/5) `0x450F30`'s own body wasn't fully read for.
- **RESOLVED 2026-11-27, refuted (`commands.tsv`): `ui_cmd 0x72`/`0x73` are the right-click query press/release.** Was: **Candidate, not confirmed: `ui_cmd 0x72`/`0x73` as a HUD-panel-open/close (tab-switch) pair** - `0x72` sets two
  UI-mode bits together, `0x73` clears one of them alone, with no unit/position resolution at all in either case
  - structurally exactly what a panel-open/tab-switch control should look like, but not checked against a live
  keybind or specific panel this session.
- **RESOLVED 2026-11-27 (`commands.tsv`): `ui_cmd 0x77`/`0x78` place the held building plan (0x78 keeps holding it).** Was: **Candidate, NOT confirmed: `ui_cmd 0x77`/`0x78` as building/construction-type selection** - reads a
  "currently selected type" byte into a per-type property table and branches on whether that type is literal
  `0x11`(17); the shared cell-occupant gate `0x4B98F0` (already known from patrol points) is also called here.
  Plausibly related to the user's "dispatch to building/vehicle" HUD description, but the branch actually
  reached when type==17 (and what type ids even mean here) wasn't read - **this is the single most promising
  unfinished thread for the vehicle/building dispatch question**, picking up from `0x4ACBAD`/`0x4BA640`.
- **Not found this session despite a direct, targeted search: a dedicated "select the shaman" HUD button.**
  Grepped for direct calls to the shaman resolver (`0x4F25A0`) and for reads of `tribe+0x89D` (the shaman
  reference other commands use) anywhere inside `process_cmd`'s own two switches - zero hits in either. Combined
  with the idle-selection finding above (reached via a STANDALONE widget callback, not a `ui_cmd` case at all),
  the shaman-select button is more likely to be a similar standalone callback than a numbered `ui_cmd` case -
  worth searching the same way (grep for `call 0x4f25a0` or a `tribe+0x89d` read ANYWHERE in the exe, then
  checking which of those call sites sit in a small, HUD-shaped function rather than AI/scripted code).
- **Spell-selection UI: not found, not chased this session** - no case in either switch was seen writing an
  obvious "currently selected spell id" field or reading a spell-cost table directly; given the pattern above
  (stats-panel and, plausibly, shaman-select both live OUTSIDE `process_cmd`'s switches), this is also a
  candidate for a standalone widget-callback cluster rather than a `ui_cmd` case - not yet searched that way.
- Two new, incidentally-found primitives worth a future session's attention: `0x4DE610` (functions.tsv row -
  "is a preacher mid-sermon on this cell", a selection/re-targeting guard, sitting suspiciously close in address
  space to the already-documented spy-disguise cluster `0x4DE700-0x4DE7F0` but NOT itself spy-related - a
  coincidence worth remembering before assuming anything near that address range is disguise-related) and its
  unread neighbour `0x4DE680`.

- **RESOLVED, later session (2026-11-27), from the default keymap `0x5D5DE8`** (functions.tsv, found for the
  Space question in "Notifications"): **`ui_cmd 0x72`/`0x73` are REFUTED as a tab switch** - they are the right
  mouse button's press and release of "right click on anything: query it" (`0x47AE00` resolves the hovered thing;
  `0x98E908` bit `0x40` = query showing, `0x80` = button held); the tabs are Insert/Home/PgUp = `ui_cmd 0xCD`/
  `0xCC`/`0xCE`. **`ui_cmd 0x77`/`0x78` are CONFIRMED as building placement**: the left-button release while a plan
  is held (input mode `0x89C6E7`==7), `0x78` = Ctrl or Alt = place and keep holding the plan (walls stay held
  anyway); the older write-up had its type-17 branches swapped (17 = guard post: free cell -> `tribe_cmd 0x62`,
  marked cell -> remove the marks). Same mode: Space = `ui_cmd 0x7B` (rotate), right release or Esc = `0x7C` (put
  away), Shift + right release = `0x79` (own plan cell) / `0x7A` (guard post marker). Rows in `commands.tsv` and
  `functions.tsv` (`0x47ae00`, `0x4ba6b0`). Still open: `tribe_cmd 0x69` and `0x62`'s handlers, the option bit
  `0x89C663` `0x20`, and whether `tribe_cmd 0x11` (`ui_cmd 0x79`) is plan removal; the building-icon Shift+click
  dispatch (`0x4A1240`, callback of a 24-entry widget list at `0x5CC6F0`; its Shift branch queues `tribe_cmd
  0x54`/`0x55`, the rest unread) is the next lead for "send them to the nearest building of that type". **Resolved 2026-11-29: `0x4A1240` is not a building icon. It is the Followers page grid's left click (`0x5CC6F0` is the Followers page), and 0x54/0x55 select every follower of a page row, see docs/panel.md "Followers page".** Still open there: what sets tribe `+0x941` bits 0x100/0x200 (the boat/balloon rows' visibility), the vehicle commands 0x7F/0x80/0x81, the right-click camera cycle `0x4DE810`/`0x4DEB40`, and a live check of persons in states 11/12/14 counting in the Selected row.

## HUD widget dispatch, round 2: spell tab resolved, building tab clarified, disguise icon still not found (later session)

Chased the user's own detailed, first-hand HUD descriptions (Population tab unit-count modifier, Shift+click
building-tab worker dispatch, spell tab's two-mouse-button split, camera-relative radius selection, a per-tribe
disguise icon row) one at a time. Full detail: `docs/commands.tsv` (`tribe_cmd` rows `0x74`/`0x75`, `ui_cmd 0x77`/
`0x78` deepened) and `docs/functions.tsv` (`0x49E650`, `0x4BA640`, `0x4BA6B0`, `0x4B9D50`).

- **CORRECTED, same day, a coordinator-relayed user correction (the user played the original game and
  disagreed with the "exclusive solo-charge" reading below): the spell tab finding was re-verified byte-for-byte
  and found to be PARTLY WRONG in its details.** The user's own description is two independent, simpler
  behaviours: (1) one button toggles JUST the clicked spell's own charge/pause state, with no effect on any
  other spell; (2) the other button arms the spell for casting, needing a follow-up map-location click to
  invoke it (matching `open-populous3`'s own already-implemented `SelectedSpell`/range-ring flow in
  `crates/game-client/src/hud/spells.rs`). **Re-reading `tribe_cmd 0x74`/`0x75`'s own handlers (`0x4411BF`/
  `0x441222`) instruction-by-instruction a second time**: `tribe_cmd 0x74`'s own mechanics held up completely
  unchanged - it really does read the clicked spell's own state, invert it, and apply that ONE inverted value
  to EVERY learned spell at once (confirmed again, not a misread). **`tribe_cmd 0x75`'s own original write-up
  was NOT accurate, though**: its activate branch does NOT "block every other learned spell" - re-derived
  correctly, it only RE-AFFIRMS spells that are ALREADY blocked (untouched otherwise) and separately
  force-unblocks the clicked spell; its release branch, checked twice to be sure, inverts (relative to the
  activation snapshot) which spells are charging vs paused - neither reading matches "restore to how it was"
  cleanly, a counter-intuitive result that held up on a second pass and is not obviously a misread, but also
  isn't confidently explained. See `docs/commands.tsv`'s own `tribe_cmd 0x75` row (corrected in place) for the
  full mechanics. **Bottom line after the re-check**: this is still a real, confirmed charge/pause-bookkeeping
  mechanism triggered from a spell-icon click, and `0x74` genuinely does what a "pause-all/resume-all" toggle
  would do - but **neither `0x74` nor `0x75` matches the user's "simple independent per-spell toggle" description
  (both provably write blocked-state for multiple spell ids, confirmed twice, not a one-off misread)**, and
  **`tribe+0xC25` (the field `0x75` uses to remember the "current" spell) has no OTHER reader anywhere in the
  exe** - so it is NOT the "armed spell awaiting a target click" flag, and the actual select-spell-to-cast
  mechanism the user described (and `open-populous3` already implements) remains genuinely UNLOCATED, distinct
  from this pair. Whether `0x74`/`0x75` are the mechanism the user remembers at all (vs. a different/lesser-known
  convenience feature that happens to also live on the spell icon) is unresolved from static analysis -
  **a live session watching `tribe+0x9E9`/`+0xC25`/the per-spell blocked bitmask while clicking a spell icon
  with each mouse button is the concrete next step, not another static re-read.**
- **RESOLVED 2026-11-27, see `commands.tsv` (place the held building plan).** Was: **Clarified, not confirmed: the building tab's `ui_cmd 0x77`/`0x78` (already a "candidate" from the prior
  session) is a building/construction-TYPE validity check, NOT the user's described Shift+click worker-dispatch
  action.** Read both of its branches fully: the non-17 branch validates whether the clicked cell is either an
  existing matching occupant or an empty site already marked by a construction-placeholder object (`0x4BA640`);
  the type-17 branch (`0x4BA6B0`) checks for a valid existing building of a specific type/state near the click.
  Neither branch touches the unit-selection list, the `+0x7A` selection flag, or any "assign as worker" write -
  **this case is building-placement/type-selection validation, and the Shift+click-to-assign-workers mechanism
  the user described is still genuinely unlocated.** Strong working hypothesis, by analogy with the idle-select
  and spell-tab findings above (both turned out to be standalone widget callbacks, not `process_cmd` switch
  cases): it's a THIRD standalone callback cluster, gated on a Shift-key read the same way the spell tab's own
  click handler gates on its still-unidentified flag pairs - worth searching for a Shift-equivalent of
  `0x895DAA` (the still-unconfirmed Ctrl-bit candidate from the prior session) the same way.

**Chased further, a later session (user clarified the "different behaviour on the same icon" report is about
BUILDING icons specifically, not spells): found a real, previously-uncatalogued candidate, but NOT via a
standalone widget callback as hypothesized above - it's a THIRD `process_cmd` switch case, sitting right next to
`0x77`/`0x78` in the same switch.** Read linearly past `0x77`/`0x78`'s own case body (own `commands.tsv` row) into
whatever came immediately after it in the binary and found a genuine new case start, confirmed via `backup.xml`'s
own `SYMBOL` entries as `caseD_79` of the SAME `switchD_004abc0e` - **`ui_cmd 0x79`, never catalogued before** (own
new `commands.tsv` row). Its body issues `tribe_cmd` kind `0x11` (17, `order_building_approach` - "target a cell
position rounded to a building-corner-style grid," already documented, shared with kinds 31/32) using a cached
position global (`0x87CABA`). This is a strong candidate for "send the selected unit(s) to/into a building" - very
plausibly the user's actual remembered action - but **two things are NOT yet confirmed**: (1) whether this really
is the user's described feature (vs. some other building-approach use, e.g. an AI/native path reaching the same
`ui_cmd` case is implausible since `ui_cmd` is player-input-only, but the exact PLAYER ACTION it corresponds to
in play was not verified), and (2) **its own trigger** - unlike the hoped-for "Shift-key read inside the handler"
hypothesis above, `0x87CABA` and its sibling flag byte `0x87CABC` turned out, after checking a representative
sample of their several dozen OTHER readers/writers across the exe, to be a generic, widely-shared "last-clicked/
hovered cell" cache used pervasively by the UI layer for completely unrelated purposes - NOT a modifier-key
candidate, and no Shift-shaped bit test was found anywhere near this case's own body. **So the Shift-key hypothesis
for how `0x77`/`0x78` vs `0x79` gets selected did not pan out - `process_cmd` just dispatches whichever raw `ui_cmd`
id it's given, the same as every other case; the real remaining question is purely "what HUD click sends raw id
`0x79` instead of `0x77`/`0x78`,"** which could still be a Shift-modified click on the SAME building icon, or -
more likely by analogy with the spell tab's own just-found 3-callback-per-icon structure (own `functions.tsv` row,
`0x5ca23d`) - a WIDGET TABLE for the building tab's own icons with multiple callback slots per entry, one of which
is reached via a different mouse button rather than a key modifier at all. **Next step: find the building tab's
own equivalent of the spell tab's `0x5ca23d` table** (same technique: search the raw exe for a building-tab
callback's address embedded as literal data - candidates to use as the search anchor weren't identified this
session, since `0x4BA640`/`0x4BA6B0`/`0x4ACDC1` all turned out to be plain `process_cmd`-internal code with no
embedded-pointer references of their own, meaning none of them are themselves a widget-table entry; the real
per-icon callbacks that eventually ISSUE `ui_cmd 0x77`/`0x78`/`0x79` from a HUD click, rather than process_cmd's
own case bodies that HANDLE those ids once issued, are what still needs finding).

**Chased this one level deeper, a later session: tried to find `process_cmd` itself being CALLED with a real,
player-driven id, to shortcut the whole "find each widget's own table" effort - ran into a wall worth recording
precisely so nobody re-walks it.** Exhaustively grepped the WHOLE disassembly for every literal `call 0x4aab80`
(`process_cmd`'s own address) - methodology sanity-checked against a known-heavily-called function (`0x48a050`,
211 hits, as expected) to rule out a tooling bug. **Found exactly 11 call sites in the entire exe, and every
single one is either a recursive self-call from within `process_cmd`'s own body, or from one of a small, clearly
special-purpose set of functions**: 3 near-identical ~180-byte tutorial-checkpoint triggers (`0x4904D0`/
`0x491A90`/`0x491B60`, all pushing literal id `0x15`); the chat-dialog "activate" callback (`0x4AA1C0`, own row,
pushing `0x66` - likely to force a synthetic cursor-position refresh when the dialog opens, not a real click);
`0x4A9D90` (the chat/cheat-entry keystroke callback, own row, pushing `0xB0` or `0x9B` depending on which key);
`FUN_004AF780` (a dialog-adjacent function, 3 internal sites all pushing `0x9B`, i.e. "cancel/close"); and a
newly-characterised function, **`main_3`/`0x4A4450`** (own new `functions.tsv` row - NOT the per-frame loop
despite the name's suggestion; a periodic window-focus-recovery routine, most of its body config/language
re-init and `0x5cd958`/`0x89c661`-flag-gated resync, calling `process_cmd(0x9a)` exactly once, only on a narrow
"focus just came back" transition). **None of these 11 represents the general "any keypress or HUD click ->
process_cmd(its real id)" path** - confirmed by also reading `main_loop_outer`'s (`0x4A5590`, own row) own
previously-"unread" per-frame call sequence (`0x43DD30`/`0x43E890`/`0x47AAC0`/`0x43E320`/`0x47AC30`): these
resolve to `netcam_rec`, the already-documented `process_tribes_cmd` queue-drain, and two more `tribe_cmd`-QUEUE
bookkeeping helpers (`inc_tribes_commands`, `clear_temp_tribe_command_buffer`) - i.e. this whole sequence is
`tribe_cmd` (the QUEUED, post-translation layer) bookkeeping, confirmed to never touch raw `ui_cmd`/`process_cmd`
at all. Also checked for an indirect-jump bypass (a caller jumping straight into `process_cmd`'s own switch,
skipping its prologue, which would dodge the `call 0x4aab80` grep) by searching for any reference to the
switch's own address (`0x4ABC0E`) or the breakpoint-proven `ebx`-load point (`0x4AABA1`/`0x4AAB9A`) - none found
either. **Net: the real mechanism that calls `process_cmd` with an actual player-driven raw id (confirmed to
exist and work, per this file's own earlier live-GDB session catching `b`->`0xBF` and an interleaved hit ->
`0x59`, NEITHER of which matches any of these 11 literal ids) could not be found by this session's static
methods** - it must be a genuinely indirect/computed call whose target address is never written anywhere as a
literal immediate or data pointer, the same wall this whole investigation keeps hitting (the `0x98F140` keystate
table, the `0x5d6684`/`0x5ca23d` widget tables' own readers, and now `process_cmd` itself). **This is now the
single most load-bearing open question in the whole HUD-dispatch thread** - resolving it would likely also
resolve the disguise-icon, Ctrl/Shift-modifier, and building-icon dispatch questions all at once, since they all
reduce to "what code decides which raw id to hand to `process_cmd`." Given this session's own earlier, hard-won
lesson about GDB attachment itself suppressing/crashing input delivery (this file's own entry above), the
concrete next step is a DELIBERATELY SHORT live session: arm the breakpoint, send exactly ONE real building-icon
click, capture the backtrace/call-stack at the hit (not just `ebx`), and detach immediately - a full call stack
at the moment of the hit would show the REAL caller directly, sidestepping the need to find it by static
address-literal search at all.

**Attempted the live half of this same session, got blocked on mouse precision before ever arming GDB - a
cheaper, narrower mouse-calibration data point worth recording before the next attempt.** With the Docker rig
still up from earlier (`docs/cheat.md`'s own "Docker headless rig"), tried to click the HUD's building-tab icon
(top-left of the three tab icons) to even get the building-icon grid on screen before thinking about a
breakpoint at all. The relative-mode cursor drift this file's own earlier entries already describe (the game's
own rendered cursor position and the X11 pointer position only stay in sync while the X11 pointer's start AND
end point are both inside the game window's rectangle) turned out to be WORSE than previously characterised:
even carefully bounds-checked single relative moves (confirmed via `xdotool getmouselocation` before and after,
always landing inside `728,455`/`640x480`) sometimes produced NO visible cursor movement at all, and the
apparent "rendered position vs. X11 position" offset drifted between attempts rather than staying fixed - never
got a reliable fix on the exact small (~28x28px) home-tab icon despite ~10 iterative nudge-and-screenshot
rounds. **Burned this session's remaining live-attempt budget here, never reached arming the breakpoint.**
Worth trying a fundamentally different input method next time rather than more of the same nudging - e.g.
`xdotool` with `--clearmodifiers`, a genuinely held `keydown`+`mousemove`+`mouseup` sequence instead of the
single `click` verb, or checking whether the game's own cursor speed/acceleration setting (if exposed in its
`OPTIONS` menu) can be turned down to make the relative-mode mapping less sensitive and easier to calibrate -
or simply accept more rounds of trial and error are needed and budget for them explicitly up front, rather than
expecting the same calibration to transfer session to session (it hasn't, twice now). **User-provided fix,
same day**: this drift is a known, GENERAL issue with this game/engine (not specific to this Docker rig,
Xvfb, or this investigation) - it happens outside Docker too, on Wayland or with multiple displays, and **the
reliable fix is a game restart**, not trying to re-calibrate the existing session's drifted mapping. Next live
session should restart the game (not just re-attach/re-navigate) BEFORE attempting any precision click, rather
than spending budget fighting an already-drifted cursor.

## BREAKTHROUGH, same session: the real `process_cmd` dispatch mechanism found at last - restarting the game fixed the mouse calibration, which unblocked everything else

Restarted the game as recommended (above) and the mouse precision problem genuinely vanished - every click
landed where intended on the first or second try, instead of the ~10-round nudge fights from before. With that
unblocked, armed `process_cmd`'s own breakpoint (`docs/cheat.md`'s "process_cmd breakpoint method", `break
*0x4AABA1`) with a `commands` block that captures `ebx` AND the real return address (`x/1xw $esp+0x34c` - NOT
`bt`, which produced garbage frames under the architecture-mismatch warning; `$esp+0x34c` is the exact offset
past `process_cmd`'s own `sub esp,0x33c`+4-register-push prologue, landing on the actual return address), then
clicked the 3D viewport with a worshipper selected. **It worked, and did not crash**: `ebx=0x6E`, return address
`0x004AA4C8`.

That return address resolves to a REAL, non-hardcoded, player-driven call to `process_cmd` - the first one ever
found in this whole investigation (`process_cmd`'s own 11 static call sites, found and exhaustively ruled out two
sessions ago, all push literal immediates). Read the caller (`0x4AA1C0`, own `functions.tsv` row - previously
catalogued only as "the chat-dialog activate callback," now confirmed to ALSO serve as a generic click-resolver)
and found it calls a THIRD function, `0x489470` (own new row), three times with different category arguments.
**`0x489470` is the missing piece**: a generic widget-list walker - `ecx`=a table of (at least) 4 linked-list
heads, one per "page/category," each node holding a packed 3-bit grid x/y position, a type/category filter, a
validator callback pointer (`[+6]`), and - critically - **its own raw `ui_cmd` id as its very first field
(`[+0]`)**. The function finds the first node whose category and grid position match the click, calls its
validator, and returns `[+0]` straight up the call chain to become `process_cmd`'s own argument. **This is almost
certainly how EVERY real HUD/viewport click in the whole game resolves to a raw id** - each clickable icon
(spell, building, population, disguise, everything) is one node in one of these category lists, not a flat array
like the front-end (`0x5d6684`) or spell-tab (`0x5ca23d`) tables found in earlier sessions - those must be a
DIFFERENT, simpler widget system used only by those specific screens, with this linked-list one being the more
general in-game mechanism.

**Decoded `ui_cmd 0x6e`/`0x6f` itself along the way** (own new `functions.tsv` row, `0x4AC5A7`) since that's what
my test click happened to land on: it's "select my own unit under the cursor" (resolves a class-1 person at the
clicked position, requires local-tribe ownership, stashes its position, plays sound `0x6A`, fires a per-player
notification) - not a building or disguise handler. But two things in its body matter a lot for the OTHER still-
open threads: (1) it reads `0x895DAA`&`0x1` (the Ctrl-bit candidate) as a real gate on its own Ctrl-click variant
- a THIRD confirmed reader of this bit beyond `ui_cmd 0x71`'s own 2, making the "it's a real Ctrl-held flag"
reading noticeably more solid than before; (2) its Ctrl-held branch gates on the EXACT SAME tribe-indexed byte
pairs (`0x9845AE`/`0x9846AE`/`0x98462E`/`0x98472E`) the spell tab's own click handler (`0x49E650`'s own row)
reads - strong, independent cross-confirmation that these bytes really are a generic "is this tribe
busy/not-ready" gate shared across multiple, unrelated click handlers, not something spell-specific, reinforcing
(without fully proving) the earlier "hot-seat tribe-focus" reading over a mouse-button/modifier discriminator.

**Concrete next steps, now that the real mechanism is understood**: (1) the 4 list-head pointers live at a fixed
base (`0x98CE6C` in the one confirmed call) - these are runtime-populated (zero in the static file), so finding
the building-tab icons' own list (and the exact node holding raw id `0x77`/`0x78`/`0x79`) needs a LIVE memory
walk of this table, not another static search - and now that a working, non-crashing live methodology exists
(restart first; `break *0x4AABA1`; capture `ebx`+`x/1xw $esp+0x34c`, not `bt`; a `continue` in the commands block
is safe AS LONG AS the hit itself didn't come from the same crash-prone resume path two sessions ago flagged -
not fully reconciled, but worked cleanly 3 times in a row this session), walking that table directly (`x/40xw
0x98ce6c` style) while a building icon is selected and the mouse hovers a buildable cell should read off the
building-tab's own list head and its nodes' raw ids directly, without needing a lucky click at all. (2) `0x4AA1C0`
is itself reached indirectly too (embedded as data at `0x5CC59C`, in a struct alongside `0x4A9D90`/`0x4A9C30`) -
finding ITS OWN reader would reveal the true top-level per-frame click-dispatch loop, closing the loop
completely.

**Did the live memory walk immediately, same session (read-only, no breakpoint - much lower risk than the
click-capture above).** Confirmed the node layout byte-for-byte (own `functions.tsv` row,
`0x489470-widgetlist`) and read real nodes out of all 4 categories. Category 1 held a handful of already-
catalogued, general-purpose ids (`0xB9`/`0x46`/`0x9B`/`0x9D`/`0x6C`) sharing a "position `0x00`, category byte
`0x09`" shape - reads like a position-independent, keyboard-shortcut-equivalent category rather than on-screen
icons. Categories 2/3/4 each turned out to be short, PARALLEL chains with identical shapes: `0x84`/`0x85`/`0x86`
(shared case body) then `0x8A`/`0x8B`/`0x8C` (own new `commands.tsv` row - traced their shared handler too: gates
on the same tribe-busy bytes `ui_cmd 0x6e`/`0x6f` and the spell tab read, then computes `raw_id + 0x77` wrapped
mod-256 as an argument to an untraced `0x47C350` - momentarily looked like it might resolve to our target ids
directly, but the arithmetic actually wraps to `0x01`/`0x02`/`0x03`, not `0x77`/`0x78`/`0x79` - false alarm, caught
before writing it up wrong). **`0x77`/`0x78`/`0x79` themselves were not found in any of the 4 categories sampled**
- either a 5th+ category exists that `0x4AA1C0`'s own 3 call sites (observed range 1-4 only) never reaches, or the
building panel's own list only populates while that panel is the active one (this walk was done with the
building panel open and a type already selected, so this is the less likely explanation, but not ruled out).
**Concrete next step, cheap and low-risk since it needs no breakpoint**: redo this exact walk fresh, from a clean
game restart, with the building panel open and freshly re-clicking the hut icon right before reading
`0x98CE6C`'s table, and/or check whether `0x489470` is ever called with an `eax` outside the 1-4 range from
somewhere other than `0x4AA1C0` (a 5th/6th category would need a different caller entirely, not found this
session).

**Done immediately, same session (asked to "rewalk the table").** First read `0x4AA1C0` in FULL, start to end
(only fragments had been read before) to understand exactly which `esi` "event type" values take which path,
rather than keep guessing from live hits alone. Found the complete picture: `esi`∈{`0xF0`,`0xF1`,`0xF2`} are
position-STAGING events (cache a position into one of 3 global slot-pairs for later consumption elsewhere, never
touch `process_cmd`); `esi==0x39` with specific mode-flag gates pushes literal `0x63`; anything else falls to a
DEFAULT path gated by two untraced validity checks (`0x431140`, `0x47B460` - the former walks an unrelated
world-bounds list at `0x683B70`, nothing to do with HUD rectangles as first guessed) before finally computing a
1-4 category (via `cmp ebx,1; sbb al,al` - NOT the event type) and calling `0x489470` - this is the exact path my
own test clicks hit both times. **Then re-did the live walk properly, with a GDB `while`-loop script instead of
manual hops, to exhaustion** (own `functions.tsv` row, `0x489470-widgetlist`, now carries the complete,
null-terminated catalogue of all 4 chains: category 1 has 7 nodes, categories 2/3/4 have exactly 3 each, lining
up by position byte into 3 clean triplets `0x84-86`/`0x8a-8c`/`0x90-92`). **`0x77`/`0x78`/`0x79` are definitively,
exhaustively NOT in this table** - not a sampling gap, every chain was walked to its own null terminator. **This
closes `0x98CE6C`'s table as a lead for the building icons entirely.** Given `0x4AA1C0` itself is one of several
sibling callbacks in a shared "registered handler" struct (`0x5CC59C`, alongside `0x4A9D90`/`0x4A9C30`), the
building-tab's own click dispatch almost certainly lives behind a DIFFERENT sibling handler with its OWN,
separate `0x489470`-shaped table (different `ecx` base) - finding that OTHER handler (and what calls it) is the
real remaining next step, not further walks of this specific table.
- **Checked again, still not found: the per-tribe disguise-icon HUD button array.** The user clarified this is
  an ARRAY (one icon per other tribe), which would explain why a single-callback search kept failing - but this
  session's own two targeted checks still turned up nothing: (1) `0x4DE760` (apply-disguise primitive) has
  exactly the same 2 callers as every prior session found (both already-documented AI paths) - no new direct
  caller anywhere; (2) no `set_tribe_command` call site anywhere in the exe pushes a literal `0x10`(16) as its
  opcode argument (checked every one of its ~73 call sites) - consistent with the existing finding that the real
  disguise-issuing opcode, if reached this way, is register-computed, not literal. **Both of `process_cmd`'s own
  switches and the Population-tab (`0x450F30`) and spell-tab (`0x49E650`) widget-callback clusters are now
  exhausted for this specific lead** - the per-tribe icon row, if it exists as described, is likely a FOURTH,
  still entirely unlocated standalone callback cluster (indexed by tribe rather than unit-type or spell-slot),
  feeding kind-16 into the shared `0x444F60` tribe_cmd range via a register-computed opcode/arg this session
  could not locate by pattern-matching known shapes.
- **Not reached this session, deprioritized for budget**: the Population tab's "Ctrl/Shift+click to select 1
  vs 5 vs all" count modifier (checked only the TOP of `0x450F30`'s own preamble for a key-state read before its
  jump table - found none there; the modifier, if real, most likely lives inside the individual widget callbacks
  at `0x4A0F00`-`0x4A1400` or inside `tribe_cmd 0x53`/`0x7D`/`0x54`/`0x55`'s own still-partially-unread handler
  bodies - `tribe_cmd 0x53`'s own row notes its list-walk has no visible count cap, so if a cap exists it's
  likely passed as the count argument `0x450F30` already reads from `tribe+0xC22`, meaning the modifier key
  would need to be read even earlier, by whatever UI code maintains that cached count - not chased) and the
  radius-selection camera-vs-global framing for `tribe_cmd 0x72`/`0x451720` (the user says it toggles between a
  camera-relative radius and a whole-level sweep - `0x451720`'s own row already names its loop bound `0x5AA598`
  as "not identified, plausibly a map-wide or radius-derived cell count," exactly the toggle this would need to
  explain - not re-read this session).

- **RESOLVED, later session (2026-11-27): the Population (followers panel) Ctrl/Shift + click, and the "select
  the shaman" path.** The modifier is read inside the widget callbacks themselves: `0x4A0F00` (type and shaman
  icons, widget records `0x5CAEE2` shaman + `0x5CB23C`.. brave/warrior/firewarrior/preacher/spy, type at the
  record's `+0x37`) and `0x4A1090` ("all" icon, `0x5CB1FA`) test Shift-held then Ctrl-held via the key-state
  arrays (`0x9845BB`/`0x9845C7` Shift, `0x9845AE`/`0x98462E` Ctrl - NOT a "tribe busy" gate, see the keymap entry
  in "Notifications") and call `0x450F30(variant, 0, type, 0)`: plain = variant 0 -> `tribe_cmd 0x7D` (one pick),
  Shift = 1 -> `0x53` (every follower of the type), Ctrl = 5 -> `0x72` (the pick repeated `MULTIPLE_SELECT_NUM`
  = 5 times, the constant at `0x5AA598` the earlier row left unidentified); "all" icon: Shift = 4 -> `0x48`
  (everyone but the shaman), Ctrl/plain over type 0. The pick (`0x451720`) takes not-yet-selected, selectable
  followers of the type, never the shaman, by activity group (`+0x76` bits 12-14, order 0,2,4,3,1,5,6 from
  `0x59CD94`), nearest the camera's cell. **Shaman**: there is a dedicated path - the shaman icon (type 7) only
  acts if the tribe has one, sets tribe `+0x93D` bit `0x800`, and `tribe_cmd 0x7D` with type 7 selects
  `tribe+0x89D` directly. Rows: `commands.tsv` (`tribe_cmd 0x7D`/`0x53`/`0x72`/`0x48`), `functions.tsv`
  (`0x4a0f00`, `0x4a1090`, `0x450f30`, `0x451720`). Still open: the icons' second callback (`0x4A1010` ->
  `0x4DE810`, plausibly right click: cycle/look at a unit of that type), `0x4518C0` (the pick's fallback),
  `0x4458D0` (passengers of a picked unit's vehicle), and whether a click clears the selection first.

## Found a second reader of the Ctrl-candidate byte `0x895DAA`, but it unravels into front-end/new-game code, not an in-game HUD panel (later session)

Went looking for a sibling "Shift" bit alongside `ui_cmd 0x71`'s own confirmed bit-`0x1` reader of `0x895DAA`
(this file's own "Multiple Burns" thread, and the building-tab Shift+click hypothesis two sections above) by
re-grepping the WHOLE disassembly for every access to that exact byte, rather than trusting the earlier "only 2
readers" count. **Found a genuine third reader, testing a DIFFERENT bit of the same byte**: a small standalone
function (`0x4C3520`, own new `functions.tsv` row) does `test byte ptr [0x895DAA],0x40` and branches on it - the
first confirmed second-bit use of this global in the whole exe. Chased where `0x4C3520`'s own address came from
(not called directly anywhere - found by searching the raw exe bytes for its address as a literal 4-byte pointer,
the same method that cracked the spell/HUD dialog descriptor structs in earlier sessions) and it turned up
embedded in entry 0 of a previously uncatalogued **39-entry, 44-byte-stride widget/button table** at `0x5D6684`
(own new `functions.tsv` row) - each entry has its own callback-function-pointer field, `0x4C3520` being entry 0's.

**Chased several of the OTHER entries' callbacks too, and they unravel the hoped-for connection**: `0x4C3520`'s
own two branches (`0x45A3C0`/`0x4C3340`, own new rows) and several sibling table entries' own callbacks
(`0x40D140`/`0x40EA50`/etc., several of which turned out to just be thin wrappers around `0x45A3C0` itself) read
overwhelmingly as **new-game/level-start/front-end-screen code**, not in-game HUD panel logic: `0x4C3340`'s own
cases each push one of 3 recurring struct literals that resolve, through a chain of pointers, to literal
`data\fenew\fe*.dat` asset path strings (fade/palette/background/"ghost" transition art - **"ghost" here is a
front-end transition graphic name, unrelated to the Ghost Army spell**, confirmed by reading the actual path
string, not guessed), and the shared tail both branches eventually reach (`0x49CC80`) zeroes a ~2KB block
shaped exactly like a full tribe/level-state reset and resets several "game mode" flag words - the unmistakable
shape of "begin loading a specific game/level variant." **Net: this table is most likely the star-map or
main-menu's own button array, not an in-game spell/building/population HUD panel** - still a genuinely new,
previously-uncatalogued find (and the first concrete SECOND bit of `0x895DAA` ever found, worth re-examining if
the Ctrl/Shift search ever needs a live check of that byte anyway, since a modifier-click on the MAIN MENU or
star map, e.g. "hold Ctrl to skip the flyby/briefing," is itself a plausible, checkable behaviour), but it does
**not** resolve the in-game spell-tab/building-tab/population-tab modifier questions this section was chasing -
those remain exactly where the sections above left them.

**Two concrete leads left for whoever continues this**: (1) the table's own reader (what code actually iterates
these 39 entries and dispatches clicks to them) was not found - exhaustively grepped for a literal reference to
the table's base address and for an immediate multiply-by-stride (`0x2c`=44) indexing pattern, found neither;
confirming the "star-map/main-menu" guess needs finding this reader, or a live check (watch `0x895DAA`/call
`0x4C3520` while clicking around the star map and main menu with Ctrl held). (2) the ~30 OTHER entries' callback
addresses in the same table are still unopened (listed in `0x5d6684`'s own `functions.tsv` row) - worth a pass
to see if ANY of them turn out to be in-game after all (the table could plausibly mix front-end AND in-game
entries if it's actually a more generic "all top-level screens' primary button" array rather than one screen's
own private table) before fully writing off this thread for the in-game HUD questions. **Checked, same session:
sampled 6 more of the ~30 ("0x40d140"/"0x40ea50"/"0x4c4c10"/"0x4584f0"/"0x42cf90"/"0x4c5a40") - every one of them
also ties back to the same new-game/level-start subsystem** (`0x4c5a40` directly calls `0x4b1e10`, the already-
documented main-menu reset routine, then touches the same per-tribe `0x59DF10` table `0x4C3340`'s own row uses;
`0x42cf90`/`0x4584f0` share an identical guard preamble and both touch `0x5fc9f4`/`0x5fc9f5`, the exact flag
`0x4C3340`'s own shared tail sets to `1` on a successful load) - **no in-game entry found in this second sample
either, raising confidence this whole table really is the pre-game flow's own, not a mixed table.**

**Resolved (2026-12-04, `docs/frontend-navigation.md`)**: the table is the front end's action-button array, at
`0x5D7C70` in this build (`0x5D6684` was a mis-mapped address), one of 13 per-type widget arrays walked through the
page table `0x5D9C98` by `0x45AE30`/`0x45B460`/`0x45B6E0` (its reader, lead 1 above). Entry 0 is "New Game", and
`0x895DAA` bit 0x40 is the "tutorial already offered" flag (clear -> first-run Tutorial prompt page 2), not a
modifier key. `0x4C3340` pushes FMV paths (`FMV\p3intro*.tgq`, picked by language) to the movie player
`0x49CC80`. Nothing here is an in-game HUD modifier: the Ctrl/Shift question stays open.

**Also chased the writer side of `0x49E650`'s own "two disjoint pairs" discriminator bytes this session (the
concrete next step that function's own `functions.tsv` row already named) - still unresolved, but reframed.**
An exhaustive grep (both absolute-address and `[reg+literal]` forms) found all 8 bytes read 14-18 times each,
written literally NOWHERE - the same "indirection defeats literal-address grep" wall this whole investigation
keeps hitting. **More importantly: the exact same 4-byte check (`0x9845BB`/`0x9846BB`/`0x9845C7`/`0x9846C7` then
`0x9845AE`/`0x9846AE`/`0x98462E`/`0x98472E`) appears, in the SAME shape, at the START of essentially every one of
the ~14 individual widget-click-handlers in the whole `0x4A0F00`-`0x4A1400` cluster** - not just the spell tab's
own handler. A check performed identically by every unrelated HUD button (unit-select, spell, building, ...) is
much more consistent with a GENERIC "is tribe 0 or tribe 1 currently UI-focused" gate (matching this catalog's
existing "plausibly hot-seat/local-multiplayer tribe-focus state" guess) than with a per-feature mouse-button or
modifier-key discriminator - **the spell tab's own `tribe_cmd 0x74`-vs-`0x75` branch is likely "which tribe am I
acting on," not "which button/modifier was used," reframing rather than answering the user's original "two
different behaviours on the same icon" report.** If that reframing is right, the actual left-click-vs-other-
button distinction the user described must live somewhere else entirely - the most likely remaining shape, by
analogy with the `0x5d6684` front-end table's own simple per-entry-hardcoded-opcode design, is that the spell
icon has TWO SEPARATE entries in ITS OWN widget table (one per mouse button, each with its own hardcoded
opcode/handler), not a single callback branching internally on a runtime-read modifier - worth looking for the
spell tab's own equivalent of the `0x5d6684` table (same "find a callback's address embedded as literal data"
technique) rather than continuing to stare at `0x49E650`'s own body.

**Separately, a genuinely new fact about `0x895DAA` itself, found while re-reading `0x49E650`'s own prologue**:
this function does `or dword ptr [0x895DA8],0x800000` (sets bit `0x80` of `0x895DAA`, read as bytes) as a side
effect of a valid spell-icon click - a WRITE, by a completely unrelated subsystem, to the same byte `ui_cmd 0x71`
reads bit `0x1` of and `0x4C3520` reads bit `0x40` of. **`0x895DAA` is now confirmed to be a generic, shared
multi-bit scratch/event-flag byte used independently by at least 3 unrelated pieces of code, not a byte
dedicated to keyboard-modifier state** - this doesn't disprove the bit-`0x1`-is-Ctrl reading, but it does mean
"some other bit of this byte does something Ctrl/Shift-unrelated" is no longer a surprising result if a future
session finds it, and a live watch of this byte should expect to see MULTIPLE, unrelated bits moving for
unrelated reasons, not just the one being tested for.

## Unit stats and guessed constants (2026-11-27)

### Health: run-time lives, the wildman's life, the stranded rate
**RESOLVED 2026-11-27** (static, cross-checked against the earlier fight capture). `init_person` (`0x4D5920`) rolls
max and starting life in [3L/4, L) of the file's `LIFE_` for every type that heals; wildman 32 fixed (exe table
only), angel 10000 fixed. Stranded (state 33, `0x4D9580`/`0x4D9650`): grace 352 (human) / 864 (computer) / 32
(no-breeding tribe) climbing by 7 every 8 turns, then 56 life per 8 turns; healing still runs. Spec in
`open-populous` rev/people.md "Starting and maximum life" and "Stranded". Left: the role of global flag
`0x89C668` bit 0x4 (set only for level ids 54/79; skips the stranded damage, doubles a tribe-0 brave's life).

## Core simulation and terrain (2026-11-27)

### Order of work inside a turn
**RESOLVED 2026-11-27** (static). `main_loop_outer` (0x4A5590) drains and runs the tribe commands, stages the
local player's next one, then per catch-up turn runs the native AI (0x461510) and `main_loop_inner` (0x4EC6F0),
whose full call order is in `functions.tsv` 0x4EC6F0 and in `open-populous` rev/turn.md "Order of work
inside a turn": formations, pre-fights, fights, ONE interleaved unit pass (0x4ED700, newest first), guard list,
recount + income, deferred deletion, terrain recompute, mana distribution. Left (unidentified, minor): the
per-tribe byte countdown `tribe+0xC24`, the countdown lists 0x969D92 (0x4EC3B0) and 0x895FAD (0x504660), the
global countdown 0x96A85C (0x4A5D40), and who reads the activity tag `+0x76` bits 12-14 (0x4F42C0).

### Flatten's per-turn curve
**RESOLVED 2026-11-27** (static). Effect state 31's body is 0x512700 (Ghidra's `process_lightning` is a misnomer),
init 0x5126A0: 15 turns, `h += (T - h) / turns_left` on the 45 MWSEARCH ring 0-3 points around the cast point's
cell corner (floor), gated by a radius from the exact point growing 380 -> 5158; T = calc_point_height at the
point. Spec in `open-populous` rev/spell-effects.md "Flatten (effect state 31)". Land bridge (0x50EE00) is
separate code. Left: whether the HUD/shot snaps the cast point at all before the effect is made (a live read of
the effect's `+0x3D` against the clicked position would settle it).

### Worshipping the shaman: range and her states
**RESOLVED 2026-11-27** (static). Person state 19 sub-state 9, recruited by `0x4E0270` (shaman only, every 8
turns, her 3x3 cells, followers standing at sub-state 5/7/8): cap 1 from the per-person turn in every state of
hers, cap 200 from her state 42 sub-state 5 (at the reincarnation site). Kept while she is within 2360 units per
axis (32-turn re-check). The earlier person-state-5 hypothesis is moot: it is a sub-state, not a state. Spec in
`open-populous` rev/people.md "Worshipping the shaman". Live check, optional: an idle group near the
player's shaman should kneel one by one, about 0.67 s apart.

### Sea-level drawing threshold
**RESOLVED 2026-11-27** (static), one live check left. No height threshold: `0x44DF40` sets blend 0 only on a
point whose 3 x 3 heights are all <= 0 (sea), builds each cell's coast shape from its 4 corners' sea bits
(table 0x5AA318 -> 0x5AA328), and raises a land-locked height-0 point to 1. The renderer (0x46CB90,
0x4BE3F4) and the simulation (0x44F980, 0x4EEFF0) read that same shape; building flooding (0x408080) alone tests
height <= 0. Spec: `open-populous` rev/terrain.md "Sea, shore and land". Live check left: level 19, read the
heights of cells (66-73, 83-90) a few turns in (`scripts/livemem.py` on the map-cell table 0x8A03E4 +0x4, record =
base + 16 * (z * 128 + x)) to confirm the red boat hut (cell 68,84) has pulled its water part from 1 to 0, which
would explain the "inlet drawn as water" report.

### Idle shuffle: step length
**RESOLVED 2026-11-27** (static). There is no step: state 19 sub-state 6 sets a heading goal of ±768 (135°, sign
from the parity of the 4-31 turn hold) with the snap flag, speed stays 0, and the end of sub-state 7 steers to the
spot it already stands on, so the facing is kept. Spec in `open-populous` rev/people.md "Bored poses".
Live check, optional: watch `+0x5D` (heading) and `+0x3D` (position) of an idle brave across a sub-state 6/7.

### Delayed mana reservoir: the 50-turn flag
**RESOLVED 2026-11-27** (static). `give_mana_delayed` (`0x41A500`) waits 50 turns instead of 1000 when
`0x89C661` bit 0x8 is set, and that bit is the multiplayer-game flag: its only setter is the network lobby start
(`0x40F16D`, lobby state `0x894CF9` = 5), cleared by `clear_tribe_session`. This corrects the "BYRNE cheat flag"
reading in `commands.tsv`/`functions.tsv`/`cheat.md`: the cheat handlers run only while it is clear. Other rows
still calling it the cheat flag (ui_cmd 0x3e-0x43, 0x53-0x56, tribe_cmd 0x41/0x44/0x45/0x76, `0x479840`, `0x4abd86`,
cheat.md's `0x41C140` note) should be re-read with that meaning; the real cheat-enable bit (what Tab+F11 BYRNE
sets) is still unlocated. Reservoir callers: shaman death and mana discoveries (kind 6) only.

## Minimap (aerial view) rendering (user request, 2026-11-28)
**LARGELY RESOLVED 2026-11-28** (static): see `docs/minimap.md`. The panel minimap and the full-screen planet
view are separate renderers. The icons, the watchtower disc and the fight marker are on the planet view; the fight
swords also show on the minimap. Left open: the live checks and the unknown flags listed in minimap.md "Open".

The list below is the original 2026-11-28 to-do, kept as a record: icons, fight marker, watchtower disc (radius
`tower_detection_radius` x 512, same as the sentry scan) and fog rules are all in `docs/minimap.md`; only its "Open"
section is still open. Original to-do:
- **Map icons**: things are drawn as their own small icons, not their world sprites. `hfx0-0.dat` 115-150 (huts by
  rooms and people inside, training huts, totems, prison, boats/balloons per tribe colour) and 59 (fight marker) are
  the candidate set (sprites.md). Find the draw loop that picks them: grep `dis.txt` for these literal ids (0x73-0x96,
  0x3B) near a per-thing walk, then read how a thing's class/type/tribe picks its icon and colour.
- **Fight marker**: hfx 59. What spawns it (a combat coordinator? any person in a fight state?), how long it stays,
  whether it is merged per area.
- **Watchtower sight perimeter**: a ring drawn on the globe around each own drum tower / guard post; find its radius
  (likely the same sentry range as the watchtower scan `0x40BD20`, see rev/ui.md "Watchtower sentry scan
  and alarm") and how it is drawn (dots, line, colour).
- **Fog of war**: check whether the globe hides enemies/things the player cannot see, or shows everything
  (expectation: nothing is hidden). Cross-check open-populous `docs/specs/fog-of-war.md`.
- Also: terrain colouring of the globe, its rotation with the camera, and the camera-view marker.
- Leads found 2026-11-28 (panel hover pass):
  - The minimap's circle primitive is `0x41F370`. Its other caller, `add_tribe_unit_to_globe` `0x41F358`, draws a
    ring for a thing linked at `+0x86` of type 4 (radius 0x500) or 6 (radius `0x5200F0()` * 256). That is the first
    place to check for the watchtower ring.
  - open-populous rev/README.md (around "minimap / globe") already notes that unexplored cells are drawn in a
    flat dark colour with no unit dots (`0x4207B2`, `0x41D8BA`, `0x4203D3`), so some fog handling does exist.

## Far terrain cut at the horizon under d7vk/wined3d (2026-12-15)
Not an exe difference (retail and GOG exes are code-identical, both show it): d7vk and Wine's built-in d3d7 cut the
terrain at a flat horizon while objects beyond still draw; GOG's DXWrapper draws it (docs/cheat.md). Lead: find which
D3D5 state or vertex detail the terrain path uses that the sprite path does not (render states, TL-vertex z/rhw
range, depth/W-buffer) by reading the D3D calls around the terrain draw, so the d7vk report can name it. GOG's
wrapper reimplements D3D1-7 on its own D3D9 shaders and gets it right (docs/cheat.md).
