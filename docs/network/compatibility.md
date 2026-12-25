# Playing with the original from another program

Could another engine join a match with the original game? Assessed 2026-12-25 from the rest of this section; no
other program has been tried against the original.

**Verdict: speaking the protocol is feasible, sharing a match is not, short of an exact copy of the simulation.**

## What the protocol allows

Another program has what it needs to join or host a session, use the lobby (chat, side, ready, settings, Start) and
relay the turns: [udp-transport.md](udp-transport.md), [lobby.md](lobby.md),
[udp-game-messages.md](udp-game-messages.md). None of it requires simulating the game. The known gaps are NAT and a
few packet and message types never seen on the wire ([live-capture.md](live-capture.md) "Not covered").

## What a shared match requires

The game is lockstep ([udp-game-messages.md](udp-game-messages.md) "Lockstep model"): a turn carries one 15-byte
command per player and one sync byte, never a position, a health or a result. Each machine works out everything else
by itself, so another engine must reach the same state on every turn:

- **The random generator**: same formula, same seed, and the same draws in the same order. There is one generator for
  the whole game, and purely visual things use it too (the pieces of a collapsing building): one draw more or less
  anywhere shifts every later one.
- **The order of work**: the units of all kinds run in one pass, newest first. The order decides who draws, moves or
  strikes first.
- **Every rule, to the unit**: integer rounding, timers, route planning, slot allocation, and the original's bugs.

Behaviour that looks the same to a player is not enough.

## What happens otherwise

([live-capture.md](live-capture.md) "Sync check and recovery")

1. Every 32 turns the machines compare the low byte of the random generator. Diverging engines soon differ there.
2. Everyone reloads their own last agreed checkpoint, losing up to about 21 s of play and the time to the next
   agreed sync turn.
3. The engines diverge again. Mismatches less than 5 s apart count up; above 4 the check is switched off for the rest
   of the game.
4. The match goes on with each player in a different game, and nothing says so.

Making the sync byte agree artificially only skips to step 4: the byte detects the divergence, it does not repair it.
