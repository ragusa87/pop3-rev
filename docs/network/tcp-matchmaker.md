# TCP: the Matchmaker Service (`MSAPI.DLL`)

The only TCP the game takes part in: at the end of a lobbied game, `WEANETR.DLL` loads `MSAPI.DLL` and sends the
result to a Matchmaker Service server. Nothing of the game itself goes over TCP; that is UDP
([udp-transport.md](udp-transport.md)). Static reading of the user's v1.03 install (2026-12-18); DLL addresses
say which DLL (base 0x10000000).

## The game's side (`D3DPOPTB.EXE`)

The game has no matchmaking client of its own:

- **Out**: page 4's "Play on Internet Matchup Service" button (`0x40D590`, in the action-button array at
  `0x5D7E28`, entry 10, callback at `+0x28` = `0x5D7E50`) sets `0x59991C` and quits. On exit (`main_3`, `0x4A4868`), with that flag set, the game reads the
  string value `Matchmaker URL` under its registry key (`Populous: The Beginning`) and opens it with
  `ShellExecuteA("open", url)`: the service was a web page / external client.
- **In**: a lobby program starts the game with command-line switches (or DirectPlay lobby settings) and
  `AreWeLobbied` (`0x413DB0`) finds the session already made: [cmdline.md](cmdline.md). No TCP involved.
- **Result**: at the end of a game (tribe-out check `0x418E30`), when `0x89C664` bit 0x2 is set and not yet sent
  (`0x8956E0`), `SendMSResults` gets a text `"<game type>\t<number>"` (format `%s\t%d`, `0x599EFC`). With `v` the
  byte `0x5FCBF8` clamped to 1-4: normally the type is entry `v` of the table at `0x599C4C` (1 "Allied", 2-4
  "N Player Game") and the number `v-1`; when the caller's first argument is set, the type is "Allied" and the
  number `(v-1)/arg2` (0 when `arg2` is 0 or equals `v`). What `v` counts was not read. `weanetr.dll` sends it on over TCP, below.

What this means for a replacement service: any program that starts the game through the lobby path (or a
`weanetr.dll` stand-in that implements `AreWeLobbied`) gets a game in an already-joined session; the game never
needs the original servers itself. The Matchmaker server is needed only to collect results, and only when `/d`
is given; leaving `/d` out skips the TCP part entirely.

## Results (`SendMSResults`, export 0x100113E0 -> BullfrogNET 0x1000F2B0)

Only on the BullfrogNET provider, when a session flag is set (provider `+0x1C2` bit 0x400, setter not read) and a
`/d` server address was given:

1. `LoadLibrary("msapi.dll")` (from the game folder).
2. `connectMS(<the /d value>)`.
3. `initializeMS(...)` (a small parameter block; last argument 60).
4. `sendMSresults(0, text, length)` with `text` = the `/n` login id, immediately followed by the game's own string
   (`"<game type>\t<number>"`, "The game's side" above), then `"\r\n"`.
5. `closeMS()`. The `msapi.dll` handle is freed.

Any failure goes to the DLL's debug log, which is an empty function in this build (0x10001020): it is silent, and the game is not told.

## `MSAPI.DLL`: Matchmaker Service client

An MFC DLL, WinSock **TCP** client with 14 exports. The game path uses only 4 of them; the rest (login host/player,
request/select/deselect/update/fetch a game, filters, data files) are the lobby side, used by the matchmaker's own
front end:

| export | addr | command byte sent |
|---|---|---|
| `connectMS(addr)` | 0x100011E0 | - (opens the socket) |
| `initializeMS` | 0x10001680 | a hello block, then `u` (update) and `i` (identity) |
| `loginMShost` | 0x10001D30 | `h` |
| `loginMSPlayer` | 0x10001D90 | `p` |
| `requestMSgame` | 0x10001DF0 | `r` |
| `selectMSgame` | 0x10002040 | `s` |
| `deselectMSgame` | 0x100020D0 | `d` |
| `resetMSfilter` | 0x10002130 | `t` |
| `updateMSgame` | 0x10002180 | `u` |
| `fetchMSgame` | 0x100021E0 | `f` |
| `sendMSresults(_, data, len)` | 0x10002290 | `v` |
| `getMSdatafilesize` | 0x10002340 | `z` |
| `getMSdatafile` | 0x10002450 | `x`, then `O` per chunk |
| `closeMS` | 0x10002580 | `l` |

(also `q` at 0x10001118, outside the exports, likely the background thread's keep-alive; not read.)

Wire format, as far as read: each request is **one ASCII command byte**, then its fields; integers are 4 bytes
**big-endian** (`htonl`); strings/blobs are a big-endian length then the bytes. The server answers a one-byte
status, `O` = OK. `sendMSresults` = `v`, u32 length, the text; success when the reply byte is `O`.

`connectMS(addr)`: `addr` is `host:port`, or the literal `IP`, which makes it read `Server IP` and `Server Port`
from a `Matchmaker` settings section (MFC profile: registry). It opens a TCP stream socket to it.

`initializeMS` also starts a background thread and sends a machine identity built from the system drive's volume
serial (`GetVolumeInformationA`, formatted `%08X`). Not read further.

## Open

- `MSAPI.DLL`: field layout of each command (`u`, `i`, `h`, `p`, `r`...), the hello block, the `q` thread.
- What sets the results flag (`+0x1C2` bit 0x400 in `WEANETR.DLL`), and what `0x89C664` bit 0x2 means in the exe
  (lobbied game?); what the result's number `v` counts.
