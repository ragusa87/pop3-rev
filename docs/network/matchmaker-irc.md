# The external matchmaker (IRC lobby)

The community "Populous Matchmaker" that still gets games going with the original servers offline. It is a
separate program. How it launches the game and learns the result was later read in its code:
[matchmaker-results.md](matchmaker-results.md). Nothing else in this file comes from its code. Two sources, kept
apart:

- **Reported** by the user (2026-12-18): what the matchmaker does.
- **Required** by the game: what the traced command line and transport force any matchmaker to do
  ([cmdline.md](cmdline.md), [udp-transport.md](udp-transport.md)).

## Reported behaviour (not traced)

- The lobby is an **IRC** room: players meet, chat and see who is around there.
- **Host and joiners**: one player is the host and **owns the room**; the others (joiners, "slaves") connect to
  it. The room owner is the one who will host the game.
- **NAT / open port check**: the matchmaker checks whether a player's port is open from the outside (NAT) before
  the game is set up.
- It then starts the game on every machine; the game opens on its own lobby page ([lobby.md](lobby.md)), where the
  host picks the level and settings and starts.

## What the game requires of it (traced, with inferences marked)

| Requirement | Why (traced) |
|---|---|
| Exactly one machine starts with `/h tcp`, every other with `/j tcp <host address>` | `AreWeLobbied` command-line parser; `/h` creates the session and returns "host", `/j` sends a session query to that address ([cmdline.md](cmdline.md)) |
| The host is started first, the joiners within about 15 s | the join request repeats every 500 ms for 15 s, then gives up ([udp-transport.md](udp-transport.md)) |
| The host must accept **unsolicited UDP on port 7575** from the internet | the session lives on UDP 7575, and every client packet goes to the host, which relays (star) |
| Joiners need only outbound UDP (inferred) | the host appears to answer to the address a packet came from (join handler, [udp-transport.md](udp-transport.md) "Addresses and NAT"); not tested |
| `<host address>` is the host's **public** address; the host gets `/externip <public ip>` | a host advertises its own address in the session reply (descriptor `+0x50`); behind NAT that is a private address, which the patched `/externip` replaces ([cmdline.md](cmdline.md)) |
| Optional `/d<server:port>` for results | otherwise no TCP at all ([tcp-matchmaker.md](tcp-matchmaker.md)) |

So the reported "host owns the room" and the "open port" check line up with the game's model (our reading): the
room owner becomes the `/h tcp` machine, and the one machine whose UDP 7575 must be reachable is that host. A
matchmaker that checks the port can refuse or warn a host behind a closed NAT, or pick another player as host.
Which of these the real matchmaker does is not known here.

## Why IRC for the lobby (reasoning, not verified)

The game needs no lobby protocol from the matchmaker: only who hosts and the host's address, passed on the command
line. Everything after that (settings, ready, chat, the game itself) runs over the game's own UDP. An IRC server
gives the rest for free: rooms, a room owner (operator), chat, presence, and a public server that already exists.
The original Matchmaker Service (`MSAPI.DLL`, TCP, [tcp-matchmaker.md](tcp-matchmaker.md)) is the part that went
offline and is only needed for results.

## Open

- How the matchmaker tests the port (an outside echo service? a peer probe?), whether it ships the patched
  `WEANETR.DLL`. (Answered: it passes both `/externip` and `/boundip`, always as `127.0.0.1`, and a joiner's `/j tcp`
  is `127.0.0.1` too, [matchmaker-results.md](matchmaker-results.md) "Launch".)
- Behaviour when the host leaves mid-game (the transport has host migration, packet types 14/15).
