<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The match AI: the ball carrier, the throw-in and the chase

How a computer-controlled player with the ball decides what to do
next, how a throw-in picks its receiver, and who goes for a pass in
flight. All three run in `GAMEPRG.REL`, the match overlay, with no data
file of their own: the weights come from parameter tables in memory
whose source is not found yet. `patch_disc.py` changes the code through
seven switches, `dribble-touchline`, `chase-nearest`,
`backward-runs`, `reach-ball`, `marker-recover`, `helper-steps-up`
and `onside-runs`,
and lists the other candidates under
[Editing](#editing). Four match bugs
Nexxus reported trace to it: players who turn and run back toward their
own goal with the ball, a throw-in that the receiver dribbles straight
out of play, a pass chased by its receiver across the pitch, and a
ball that lies still while its holder circles it.

The ball, the pitch's bounds and the player table that this code reads
are in [`RAM_MATCH.md`](RAM_MATCH.md#the-ball-and-the-pitch). How the
receiver of an ordinary pass is picked is in
[`BPB_FORMAT.md`](BPB_FORMAT.md#tested-in-pcsx2), next to the
combinations that also take over a carrier.

All addresses are `GAMEPRG.REL` image offsets (PAL). Directions are in
the side's own frame, where a side always attacks +y; side 1's are
turned by π (`0xa5c60`).

## The ball carrier's choice

Every update, the carrier's role `RoleBallCarrier::Think`
(`0x11aed8`) rebuilds its pool of intentions (`IntentionSet_WithBall`,
counters reset by `0x116240` at `0x11af48`) and scores each one. It
skips all of this while bit 2 of PlayerAI `+0x20` is clear
(`0x11af10`–`0x11af20`), and stands (`PlayStand`) instead. **Confirmed.**
Only the restart code under `match::MatchManager` was found to set and
clear that bit (`0xb7958`; `0xb6b20`, `0xb7a38`, `0xb8968`), so it looks
like "released to play" (**inferred**).

1. **Keep the current intention.** Phase A rebuilds the slot at
   PlayerAI `+0x1b60` (`0xf19d0`). If it is still valid and nothing is
   queued at `+0x1b80`, the carrier carries on (`0x11b184` to
   `0x11c1dc`).
2. **Otherwise decide afresh.** It sets bit 0 of role `+4` (`0x11b16c`)
   and scores the nine dribble directions (`0x11b2c8`, "RWTB", run with
   the ball) and the passes and crosses (`0x11b4a0` on).
3. **Pick the best.** `0x1163c0` keeps only a score strictly above the
   best so far.

### Which team-mates a carrier can pass to

`0x116d60` offers a team-mate when he is inside the carrier's view cone
or nearer than the vision radius (**confirmed**):

| What | Value | Where |
|---|---|---|
| View cone of the killer and feed passes | π (180°) | `0x11b5a4` |
| View cone of the front, side-change, square, one-two and back passes | π (180°) | `0x11b7f4` |
| View cone of the crosses | 3π/2 (270°) | `0x11b664` |
| Vision radius | 100 below vision 70, 200 for 70 to 89, 10,000 from 90 | `0x9a728` |

The radius function was meant to ramp, but its integer division by 40
flattens it to three steps. A carrier who faces his own goal with low
vision therefore sees none of his forwards: no pass to them is even
scored.

### How a dribble is scored

The nine directions are 0 to 8. Directions 1 to 8 point (d − 1) × 45°
from straight ahead (`0xa5930`); 4, 5 and 6 point back. Direction 0 is
special (below). **Confirmed:**

- score = a + b × (sum of list A) + c × (sum of list B) (`0xda6f0`,
  `0xda778`), with the weights from `0xda518`. For a dribble in
  situation 0 they are (0, 0.30, 0.20). "Controllability" (`0xcb170`,
  VU0 code that queries the opponents through `0x3f5e0`) is one of the
  terms, and in every state read it was either 0 or 1.
- `0xe4320` then adds a dribble-tendency bonus (parameters `0x52d` to
  `0x531`), subtracts a carry penalty (`0x55a` to `0x55e`) and subtracts
  0.5 when `0xdab78` is true.
- **The backward rule** (`0xe3fc0` to `0xe4010`): directions 4 to 6 get
  score 0, unless bit 17 of `+0x190` is set or the team's situation
  (`0xda508`) is 2 or 3. It tests the raw direction byte, so direction 0
  is never zeroed. Situation 2 is play near the opponents' last line
  ([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md)), so in the attacking
  third a dribble back is allowed. The rule belongs to the scoring, and
  a running dribble is kept while its validity holds (`0x11b0f4`), so
  one that starts there can go on after the team has dropped back.
- **Direction 0 is "stop and hold the ball"**: gait `0x17`, whose
  speed is 0 (`0xe4058` to `0xe4078`, the speed table's entry
  `0x98420`), and no direction vector (`0xe4adc`). On the ball owner's
  path `PlayRWTB::Update` turns him on the spot to face direction
  `+0x14 & 0x3f` and sets no move target (mode 2, `0x95a68`). Its
  validity path (`0xe3a48` to `0xe3a80`) makes it invalid when the
  player already stands (gait `0x17`), otherwise valid, with no pitch
  test.
- **The short look-ahead** (`0xe3d1c`): the ball's next position plus
  the dribble direction times 37 to 67 units (the gait `0x18` distance,
  `0xe3c18` to `0xe3d04`) must be on the pitch (`0xa6798`, margin 0),
  or the dribble is invalid. This is the only test of where the
  dribble itself goes.
- **The sprint look-ahead** (`0xe3f00`): `0x975d0` takes the ball's
  next position and steps about 84 to 246 units at the sprint gait
  `0x19`, along the player's facing turned at most π/8 toward the
  dribble direction. When that point is off the pitch, bit 16 of
  `+0x190` is set: the dribble stays valid but loses its sprint variant
  (`0xe40f8` to `0xe4108` skip the sprint pass). So bit 16 means "no
  sprint", and directions 4 to 6, the two sideways directions and
  direction 0 get it too.
- An invalid candidate is released and never scored (`0x116424` to
  `0x116454`), and a running dribble whose validity fails is dropped
  (`0x11b0fc`, `0x11b124`).
- `PlayRWTB::Update` (`0xf9088`) carries out the choice at gait `0x18`
  through `0x113040`.

### Keep and ADribble

The carrier's two other ways to hold on to the ball. Both need an
opponent nearer the goal they attack than the carrier is, and both
measure from that goal: the point at `0x29fbd0`, (0, 527.81), written by
`0xa7990` and mirrored for side 1 by `0xa5af8`. **Inferred** from
Ghidra's decompiler except where a line says otherwise.

- **Keep** (`0xe5768`, `PlayKeep` `0x103ee8`) is allowed in situations 1
  to 3 only. The play turns the carrier's back on the opponent (the
  direction to him plus π) through `0x113010`, which stops and turns on
  the spot, so it can't carry the ball anywhere (**confirmed** in the
  disassembly).
- **ADribble** (`0xe6748`, `PlayADribble` `0xf95c8`) takes on an
  opponent within 250 units of the ball. It aims at the goal or 45° to
  either side (`0xe7038`), and keeps that angle at the play's `+0x80`.
  `0xfaf78` picks one of six steps each update.
- **Step 3, past the opponent.** With no room to knock the ball on, he
  looks for a direction with room (`0xfa7ac` to `0xfa99c`,
  **confirmed** in the disassembly). The search starts from the way he
  runs, turned right round when he already faces within 45° of it, so
  the first direction tried is straight behind him. It then tries one,
  two and three steps (45° each) to one side. The code for the other
  side is there (`0xfa900`), but the inner loop ends after one pass
  (`0xfa8e0`).
- **No room at all** (**confirmed**): the direction stays 0. `0xa5dd8`
  leaves 0 as it is for both sides, and `0xa5930` gives it the angle
  2π, which is world +y. Side 0 attacks +y; for side 1 it is straight at
  its own goal. If he can't safely stand still either, he runs that way
  at gait `0x18`.
- **Step 4, level with or past the opponent**, turns him right round
  when the ball's next position is off the pitch (`0xfae2c`).

Both releases have the same code here: 3,532 words of 19 functions
differ only in moved addresses, and the 1,951 tuning entries
(`0x270000`) are identical.

## The throw-in

**Confirmed**, with the table values read from the overlay:

1. **Placement.** `0xb80b8` (calling `0xbfb30` at `0xb820c`) places up
   to three team-mates around the throw spot. Slot k stands at x =
   328.66 − u.x × d (on the left touchline, negated), y = spot + u.y × d,
   with (u, d) from the table at `0x274498` and `0x2744b0`:

   | Slot | u | d | Ends up |
   |---|---|---|---|
   | 0 | (0.174, 0.985) | 110 | 19.1 in from the line, 108.3 ahead |
   | 1 | (0.940, 0.342) | 80 | 75.2 in, 27.4 ahead |
   | 2 | (0.342, −0.940) | 100 | 34.2 in, 94.0 behind |

   The goalkeeper and the thrower are left out (`0xbfbd0` to
   `0xbfbf0`). Each slot takes the nearest player still free (sort at
   `0xbfdd8`), and a slot whose point is off the pitch is skipped
   (`0xa6798` at `0xbfd04`). While they wait, the slot players make
   short random moves (`fb::PlayFKMove`, `0x106828`) and face the ball.
2. **Receiver.** `fb::RoleTIThrower` picks in `0x12b828`. A long throw
   is chosen only when the thrower's own-frame y is above 362.8 and he
   has skill `0x76`. Otherwise every team-mate under 200 units away is
   a candidate, weighted by his time (`rec + 0x260`, the smaller of the
   catch-up time and the time to the boundary), and one is drawn at
   random (`0x97910`). The draw has no direction, opponent or touchline
   test. The pick goes to `PlayTIThrow +0xd0`.
3. **The throw.** `PlayTIThrow` builds its request with `0x6c7c8`, which
   sets `+0x1c` = 1 (`0x6c8c4`), so `0x58f00` skips the lead
   (`0x593b0`) and aims at the receiver's current position
   (`0x595f8`). The ball goes to his feet wherever his random moves have
   taken him.
4. **The receiver's first touch** is an ordinary carrier's choice
   ([above](#how-a-dribble-is-scored)), scored while the throw is still
   in the air: he faces the thrower, so the touchline is often ahead of
   him, and a touch toward it passes the short look-ahead when it ends
   just inside the line, though the ball then rolls on and out.

## Who goes for a pass in flight

While a pass is in the air or rolling, each club gives one player the
duty of going for the ball. On the passing club that is always the
player the pass was meant for, however far he is from where the ball
will stop. Nearer team-mates keep their places. This is the
"wrong wing" chase players report: a pass that overshoots, or a ball
that stops on the far side, is chased by its named receiver across the
pitch while a team-mate stands next to it. It is the cause Ohayoghurt
suggested (2026-12-05): the pass overshoots and the intended receiver
chases it though he is no longer the nearest. `--mod chase-nearest`
is a candidate fix ([Editing](#editing)).

**Confirmed** (`GAMEPRG.REL`):

- The duty function `0xb42f0` (called from `0xaae80`) writes a duty
  byte for each player at team `+0x16dc` + index × 4 (`0xb5afc`); the
  roles read it through `0xb5c88`, and duty 2 is the one that goes for
  the ball. It takes the collector from the player table's header
  `+0x14`, the named receiver, or `+0x18` when that is not a player
  (`0xb4390`–`0xb43c8`), and uses him when he is on this side
  (`0xb4430`–`0xb444c`).
- The mode at MatchManager `+0x104d4` (set at `0x44d30`, by `0x44708`
  from the kick's kind) is 0 while someone holds the ball, and then the
  receiver path is skipped (`0xb4428`). In every other mode but 2 the
  receiver gets duty 2 with no test at all
  (`0xb4e84`–`0xb4e9c`). In mode 2 his reach time is compared with the
  opponents' first player only (`0xb4dc4`–`0xb4e6c`, `0x423c8` for the
  other side), never with his team-mates.
- The game does work out who would reach the ball first. Each player
  record holds a reach time at `+0x26c` (`0x41d68`), and `0x381b0`
  keeps each side's players sorted by it at MatchManager `+0x10474` +
  side × `0x2c` (`0x422f0` reads it). The duty function reads that list
  only for the other side.
- The ball's claim (`0x22a50`) is not this choice. It is asked for only
  by a player already in a trap motion (`fb::Player` method `0x8e910`,
  at `0x8e984`, while his motion's contact countdown runs) and by the
  holder at time 0 (`0x7b97c`), so a pass in flight has no claimant.
  The pass kick (`0x22d00`, kick kinds below `0x16`) sets ball state 0
  and clears the claimant and `B + 0x4b9c` (`0x22f20`–`0x22f98`).
- `PlayFollowBall`'s Think (`0x103ca8`) steers the duty player to the
  ball's interception point (`0xf7e00`, then `0x112960` or
  `0x112690`).

**Empirical** (Nexxus's states of 2026-12-05, below): the duty-2 player
is the one chasing in every state, and header `+0x10` is the last
player to kick the ball (the code keeps the last player to hold it
there, [below](#who-writes-the-named-receiver)). No comparison of a side frame with world
coordinates was found in this code, so the wrong-side chase follows
from the duty rule alone.

### Who writes the named receiver

The header is the match's player table: a `0x10670`-byte object that
`0x34750` makes with `new` and the constructor `0x34968`, and stores
at `GAMEPRG + 0x249058`. The mode at `+0x104d4` and the reach-time
lists at `+0x10474` above are fields of the same object. Its ball
fields are written only by its own small methods, through the object
passed to them, never through the global pointer. That is why a search
for stores through the pointer found none. **Confirmed** in the
disassembly and in Ghidra's decompiler (every `jal` to the two setters,
and every store at `+0x14` or `+0x18` in the table's own code,
`0x30000`–`0x3a000`; the three others there clear a sub-object or
another class):

| Field | Written by | When |
|---|---|---|
| `+0xc` the holder, `+0x10` | `0x360e0` | a player takes the ball (`0x353e0`): both become him, so `+0x10` is the last player to have held the ball. When the ball goes straight from one player to another, the previous holder is kept at `+0x10664` |
| `+0x14` the named receiver | `0x36130`, which also sets `+0x18` to −1 | a kick (`0x354d0`): the receiver packed into the kick request ([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#the-kick-kinds)), for every kind but `0x16` and `0x17`. The kick handler runs from `match::MatchManager`'s kick event (slot 19, `0x163fd8`) through `0x19f000`. Set to −1 when a player takes the ball (`0x353e0`) |
| `+0x18` the fallback | `0x36140`, which also sets `+0x14` to −1 | the ball comes loose with no kick (`0x353e0`): the last holder. A kick with no receiver, in `0x13a300` (from `match::TeamTask` at `0x1adf9c`; it also dispatches kinds `0x1b` to `0x28`): the kicker, or the last holder when there is none, if he is on the task's side. And the table's update, below |
| all four | `0x34968`, `0x355d8` | −1 when the table is built, and again by `0x355d8` (called from `0x160abc` and `0x16142c`) |

So the named receiver is the team-mate the kick was aimed at, as each
kick builder chose him. It stays named until someone takes the ball
or the update replaces him.

#### The table's update and the side in possession

Every update (`0x35158`) the table first works out which side has the
ball, then lets each side re-target the fallback. The setters and tests
are **confirmed** in the disassembly; the rules inside the two long
functions are **inferred** from Ghidra's decompiler.

- **The side in possession** is the table's word `+0x1c`, 0 or 1
  (**confirmed**: `0x361b8` stores it as a truth value; `0x361c8` and
  `0x361d8` read it). `0x45078` (the call at `0x352e0`) sets it: a side
  forced at `+0x10590` while `+0x10570` is set; else the holder's side;
  else the named receiver's side. Only while bit 33 of the word
  `+0xfe10` is set (with `+0xfdc8` above 0) does it compare the two
  sides' reach times instead. A change with no holder or receiver
  behind it must hold for 9 updates (counter `+0x20`) before the word
  flips, and each change is passed to `match::MatchManager` through its
  vtable entry at `+0x130`. `0x36198(side)` is true when the other side
  has the ball; it has 47 callers.
- **The side flags** (bits 0 to 2 of the word `+0x1c20` in each side's
  block, `+0x7930` + side × `0x1c30`) last one update: `0x43fa0` (the
  call at `0x352f8`) clears them at the end of each side's pass
  (`0x446a0`–`0x446d0`, **confirmed**). Bit 0 asks it to choose the
  side's "player for the ball" again, at word `+4` of the block: the
  holder or named receiver when he is on that side, else the side's
  quickest by reach time (keepers skipped while bit 17 of
  `+0x10538` + side × 4 is set). Bit 1 offers that player the ball:
  if the ball's target (holder, else `+0x14`, else `+0x18`) is not a
  player, or this side has the ball, and the side's player for the ball
  is someone else, `0x36140` names him as the fallback.
- **Who sets bit 1**: only `0x36150` (**confirmed**: its three calls),
  which sets it for one side and clears it for the other. A player's
  report to the table (`0x85250`, seven calls in `fb::Player`'s
  methods) sets bits 0 and 1 for his side when he is the named
  receiver. A kick with no receiver (`0x13a660`, from `0x13a300`) sets
  them for the kicker's side. The update sets bit 1 itself when the
  fallback `+0x18` is a player and that side has the ball.

So the update never takes a named receiver away (**inferred**). Bit 1
reaches his side only with bit 0, which makes him that side's player
for the ball; the other side gets bit 1 only when `+0x18` is set, which
means `+0x14` is −1. The update only re-targets the fallback: after a
loose ball, or a kick with no receiver, the side that has the ball
points it at its quickest player. A pass's named receiver stays named
until someone takes the ball or kicks it again, so the wrong-side chase
is not the update changing his name.

### Who else reads the named receiver

The duty function is not the only reader. Searching the whole
disassembly of `GAMEPRG.REL` for loads from the header (the word at
`GAMEPRG + 0x249058`) and following the register, then keeping the
reads of `+0x14` that go on to the player test (`sltiu 0xb`), finds 75
sites in 71 functions (**empirical**: the search follows registers in a
straight line and ignores branches; the two helpers and three sites
named below were read in full, **confirmed**). The class names are the
nearest earlier method of a vtable, so they are approximate.

Most sites are copies of one accessor, "the player the ball is going
to": the holder at `+0xc` when that is a player, else the named
receiver at `+0x14` when that is a player, else `+0x18` (**confirmed**
at the helpers `0x118ed0`, which returns 1 when that player differs
from the one passed in (and 0 when `0xa9e20` says so, not read), and
the start of `0x118f78`). 65 sites check
the holder first. The other 10 take the named receiver first:

| Site | Where |
|---|---|
| `0xb4390` | the duty function, the one `chase-nearest` changes |
| `0xf58c0` | the case of a jump table on the mode at `+0x104d4` in `0xf5728` (a phase function) |
| `0x1057a0`, `0x105f34` | `PlayCKKick`, `PlayFKKick` |
| `0x106e78`, `0x107284`, `0x107394`, `0x1086ac`, `0x108928` | the set-piece attack and its receivers |
| `0x128a14` | `RoleCombination` |

All 75 sites by group:

| Group | Sites |
|---|---|
| `PlayerAI`, the duty and assignment code (16) | `0x9af80`, `0xa258c`, `0xa82c8`, `0xaaedc`, `0xabb98`, `0xadb54`, `0xae9a8`, `0xaefc8`, `0xb048c`, `0xb0dd0`, `0xb1bb8`, `0xb1f74`, `0xb2048`, `0xb2c48`, `0xb4390`, `0xbb498` |
| Phases (2) | `0xf58c0`, `0xf6be0` |
| Plays (13) | `0xf8348`, `0xf8acc`, `0xfe8c4` (`PlayMarkAssist`), `0x10439c` (`PlayPerformance`), the seven set-piece sites above, `0x10a2c0` (`CPlayBookData`), `0x10d62c` (`PlayEffector`) |
| Roles (19) | `0x1158e8`, `0x115a10` (`Role`), `0x118f24`, `0x118ff4` (the two helpers), `0x11cb7c` (ball-carrier marker), `0x11d6f0`, `0x11db88` (`RoleSupporter`), `0x11f1e0`, `0x11f3cc`, `0x11fe74`, `0x11fec0`, `0x1202cc` (`RoleMarker`), `0x120fe0` (space marking), `0x1227ec` (goalkeeper kicker), `0x122f54`, `0x123404` (the SA and SC attackers), `0x124390` (dribble cover), `0x124e14` (`RolePassAndGo`), `0x128a14` (`RoleCombination`) |
| Team movement (14) | `FreeRunning` `0x132f88`, `0x134768`, `0x13533c`, `0x135420`; `SideAttack` `0x135f90`, `0x1361cc`, `0x136384`, `0x13646c`, `0x136d00`, `0x136fa0`, `0x1370d0`, `0x138404`; `SideChange` `0x139a90`, `0x139c2c` |
| Not decisions in play (11) | `0x45ccc` (a catch-up check), `0x15231c` (`CameraTask`), `0x171420` (`PlayerManipulator`), `0x17c7f8`, `0x18380c`, `0x183898`, `0x183914`, `0x185fe4` (`SoundTask`), `0x1af6e4` (`TeamTask`), `0x1f686c` (`GM::CPlayerName`), `0x21de4c` (`CBallMotionSetData`) |

What the two receiver-first sites outside the duty function do
(**inferred**, read as far as the first branches):

- `0xf58c0` takes the named receiver, else `+0x18`. When he is on
  the other side from this player, it swaps in a player from a
  per-side table (`0x423c8`). It then tests that player's position and
  reach time (`0x41da8`, `0x41a28`) against the game's thresholds. This
  reads like a team-level "who will get the ball" check for a phase
  change, so after `chase-nearest` it still judges the receiver, not the
  team-mate who goes for the ball.
- `0x128a14` (`RoleCombination`, method at `0x128990`) has no holder
  check. When the named receiver is this role's own player it runs a
  timing test from `0x128a3c`. The combination's participant therefore
  still acts as the receiver on his own, as the `chase-nearest`
  description says.

What it means for `chase-nearest`: while a pass is in flight there is no
holder, so the 65 holder-first sites also resolve to the named receiver.
That is consistent: they treat him as the intended target, not as the
chaser. The candidates for a clash were read (**confirmed** for each
branch named, **inferred** for what it is for):

- `PlayerAI` `0xb048c`, `0xb0dd0` and `0xb1bb8` leave at once when the
  target is on this player's own side (the side halfword at `+2` of the
  target word against `0xa9d58`, `beq` to the exit at `0xb04d8`,
  `0xb0e1c` and `0xb1c00`). They run for the opposing side only, so
  they deal with the receiver as an opponent, which `chase-nearest`
  does not change.
- `SideAttack` `0x135f90` and `0x13646c` are the reverse: they skip
  unless the target is on this side (`bne` at `0x135fdc` and
  `0x1364b8`), ask a team object (the object at `+0x1708`, method
  slot `0x24`) for a state of 2 or 3, then judge the target's reach time
  (`0x41ca8`) and position. The side attack keeps planning around the
  named receiver, whoever goes for the ball.
- `RoleSupporter` `0x11d6f0` acts when the player it supports (role
  `+0x274`) is the target, and `0x11db88` takes the target's reach
  time (`0x41ca8`). Supporters keep supporting the receiver.
- The role guard at `0x1158b0` (read at `0x1158e8`) tests "is this
  player the target" only when the ball's state word (`+0x4b98` of the
  record at header `+0xb1f0`, taken to be the ball) is 1 or 3. In states
  0 and 2 it is true for every player. A pass kick sets ball state 0
  (`0x22d00`), so this guard does not depend on the receiver while a
  pass is in flight.
- The accessor helper `0x118ed0` has no reference in the code or in any
  vtable (`snr2.py xref` finds none), so it may never run. `0x118f78`
  is called from `0x122ffc` and `0x1230b8`, in `RoleSAAttacker`.
- `PlayMarkAssist` `0xfe8c4` compares the target with a word it stored
  at play `+0x94` and sets a flag at `+0x98`; read only that far.
- `RoleMarker` `0x11fe74` and `0x11fec0` (one site, holder first)
  compare the target with the last kicker at header `+0x10`
  (`0x11fedc`), which tells a receiver from the player who played the
  ball. Read only that far.
- `FreeRunning` `0x135420` acts only when the last kicker (`+0x10`) is
  the player it was given, after a side test; `0x134768` and
  `SideChange` `0x139a90` turn the target's position by side
  (`0xa5b40`) as an input to the movement, and `0x139c2c` picks the
  team's player list by side. Read at the surface.
- `0x1287e8` (a spare copy of the check that `RoleCombination` runs on a
  participant; nothing calls it, and `reach-ball` uses its room) is
  not a starter of the chase. It reads the play id in byte `+0x540` of
  a player's record and answers 1 for `0x13`, `0x1a`, `0x26` to `0x28`
  and `0x2a` to `0x2c`. That list includes `0x26`, which is
  `PlayFollowBall`, and `0x27` and `0x28`, `PlayPassAndGo` and
  `PlayKeep` (**confirmed**: the play table's set-up at `0x92868` to
  `0x92934` builds each play with `0xf7a80` and its id, then stores the
  play's vtable at `+0x44`: id `0x24` `PlayRunToPoint`, `0x25`
  `PlayRunOnPath`, `0x26` `PlayFollowBall`, `0x27` `PlayPassAndGo`,
  `0x28` `PlayKeep`. The stored words are the vtable addresses of
  `snr2.py classes` plus 8).

How a play is started (**confirmed** for the calls, **inferred** for
what they mean): the roles' shared Think helper `0x118a78` (17 callers,
`0x11a240` to `0x12a7f4`) reads the player's duty through `0x93540`,
which calls the duty getter `0xb5c88`, and his current play id through
`0xf7b18` (the word at the play object's `+0`). It then calls `0x118700`
(its only caller is `0x118c6c`), which switches on the current play id
(41 entries, jump table `0x27a6d0`, reached at `0x1187b0`) and returns a
yes or no, which the helper turns into 0 or 1 (`0x118c78`). The table
sends ids 0, 3, 4 and 5 to one case, 2 to another, and 1, `0x26`
(`PlayFollowBall`) and `0x28` (`PlayKeep`) to a third. Every other id
goes to the default at `0x118a2c`. The cases test flags of the current
play and times, so this reads as "may this role take the player over
now", not "which play starts" (**inferred**). The sister helper
`0x118d20` (17 callers, the same roles) treats the same ids, 0 to 5,
`0x26` and `0x28`, as plays it can retarget in place: it writes its
parameters into the running play's `+0x18` and `+0x1c` (`0x118e04`,
`0x118e0c`). So a role that wants a chase can take a player who is idle,
following the ball or keeping, and the duty that gates it comes only
from the duty function.

The chase itself (read in Ghidra, so **inferred** for what it means,
**confirmed** for the calls). Each role class has a start method (vtable
slot 3) that calls `0x116ee8` (17 callers, one in each of the 17 roles
above). Every player's `PlayerCore` holds its play objects and a table
of pointers to them at byte `0x70 + id * 4`, built by the constructor at
`0x921b0`, so `PlayFollowBall` (id `0x26`) is the pointer at `+0x108`
and its object is at `+0x1910`. `0x116ee8` reads the duty (`0x115838`).
For duty 2 or 3, or duty 5 with bit 0 of the role's flags word set, or
duty 4 with bit 1 set, it fills in that play's `+0x18` and `+0x1c` (a
time window, for duty 3 from `0x1173b0`), switches the player into it
with `0x115768` and returns 1. For any other duty it ends the play
(`0x1186b0`). So every role starts `PlayFollowBall` the same way, and
the duty alone decides it: duty 2 is not the only one, duty 3 starts it
too. The duty function assigns 3 instead of 2 in one branch (decompile
line 578), the one taken when a local equal to 2 (**inferred**: mode 2,
described [below](#the-mode-word)): if the ball's target is a
player and a reach-time comparison with a game constant (`0xa8578`
index `0x5a8`) holds, he gets 2, otherwise 3. The duty array is
zeroed at the start of every call and written whole to `+0x16dc`, and
the mode is loaded from `MatchManager + 0x104d4` (**confirmed** in the
decompile), so no duty carries over from the last call. In mode 2 the
value 2 or 3 is stored once, at the collector's index (`0xb565c`, or
`goto` the end after the 3), and nothing else in that mode gives a
duty 2 or 3. So after `chase-nearest` makes a team-mate the collector,
the receiver has no chase duty in mode 2 unless he is that team-mate
(**inferred**: Ghidra's decompile of `0xb42f0`, not run in the game).
The one swap left in that branch: when the collector is the claimant
(`+0x103fc`'s player), he is replaced by the side's table player
(`0x423c8`). The roles start many plays
([below](#the-roles-and-their-plays)); only `RoleCombination` starts
`0x26` itself, and the others take it over through the duty.

The duty bytes themselves have one writer. The array at team `+0x16dc`
(one byte per player, index × 4) is stored to only by the duty function
(`0xb5adc`, the store at `0xb5afc`) and read through `0xb5c88`; the loop
at `0xb5cb8` only reads it, for duty 5 (**confirmed**, from every
reference to `+0x16dc` in the overlay). So no other reader of the named
receiver can give a player duty 2, the duty that goes for the ball.

Who reads the duty (**confirmed** for the immediates `0x271` and the
calls of `0x93540`; offsets built in a register were not searched).
`0x93540` is called from eight places: `0xf7e8c` (a `Play` base method,
`0xf7e00`, which branches on duty 5, 3 or 4, 6 and 2 at `0xf7e94` to
`0xf7ebc`), `0x100c80`, `0x115894` (the role helper `0x115838`),
`0x116870`, `0x1177a4`, `0x118498`, `0x118770` (the switch `0x118700`)
and `0x165540`. The last stores the result in byte `+0x271` of the
player record (`0x165548`), and that copy is read by the duty function
itself (it keeps the last duty), by `0x41da8`, `0x1173b0`, the
ball-mode setter `0x44708` (at `0x449e4`), `0x441f8`, `0xf7e00` and
`0x2406e8`. `0xf7e00` uses VU0 macro-mode and 128-bit instructions
that `snr2.py` (Capstone, no R5900 mode) gets wrong, so it was read in
Ghidra 12.2 with the Emotion Engine extension (language
`r5900:LE:32:default`, the overlay image loaded raw at base 0).
**Inferred** from that decompile: it fills a small state record and
sets one flag bit (bit `0x26` of the play's word at `+0x10`) that is
true by default. Duty 5 leaves it set. Duties 3, 4 and 6 clear it. For
duty 2 it clears it when the ball's target is a player and an opposing
player (the other side) whose cached duty `+0x271` is 2 or more would
reach the ball sooner, by the reach-time test, so it reads as "can an
opponent get there first", not as something that starts a chase.

So none of the sites read makes the named receiver go for the ball in
open play against `chase-nearest`: they run for the other side, keep the
team's shape around the receiver, or ignore him in ball state 0. What
stays unchecked is how plays other than the duty-2 follow are started:
`RoleCombination`'s participant acts on being the named receiver by
itself (`0x128a14`), and the rest of the plays and roles were not read.

### The mode word

The mode at MatchManager `+0x104d4` is worked out by `0x44708`, which
first copies the old value to `+0x104d8`. Read in Ghidra's decompile
(**inferred**: not run in the game), in this order:

| Mode | When |
|---|---|
| 0 | a player holds the ball (header `+0xc`) |
| 2 | the kick record's counter at `+0xfdc8` is above 0 and bit 0 of `+0xfe14` is clear, and either the mode was already 2, or a side's table player (`0x423c8`) has duty 3 cached in his record at `+0x271`, or `0x32ea8` is true for him |
| 3 | the ball is headed at the receiver, by angle and distance tests against game constants (`0xa8578` index `0x5a9`, `0xa8588` indexes `0x5aa` and `0x5ab`) that are not decoded; it stays 3 while `+0xfdc8` is above 0 |
| 4 | the kick kind's flags (the byte at `+0xfde6` indexes 12-byte rows at `0x29f688`) or the missing player target say the ball is not aimed at a team-mate: flag bit 11, 8, 5, 4 or 3 is set, the kicker or the target is not a player |
| 1 | every other kick: a plain aimed pass |

`0x32ea8` reads the ball's predicted path at the frame the player would
reach it (his record `+0x340`) and is true when the ball is climbing or
falling there at more than about 19 degrees (vertical speed squared over
horizontal speed squared above 0.1156, the constant at `0x29f4f4`), or
dropping straight down. So mode 2 is a high ball, or one a player has
already been told to take: the earlier label "a pass in flight" was too
wide, and a ground pass is mode 1, 3 or 4.

What each mode gives the duty function (`0xb42f0`, decompile again):

| Mode, receiver on this side | Duties |
|---|---|
| 0 | none: the function ends |
| 1 and 4 | the collector gets 2 with no test |
| 2 | the collector gets 2 or 3 by his reach time against the opponents' first player |
| 3 | the collector gets 2, and each other player of the side gets 5 when his reach time is within a window of the collector's, or when he is already in play `0x26`, `0x1a`, `0x29` or `0x2e` |

With the receiver on the other side, mode 1 also gives duty 2 to other
players who would reach the ball in time, and mode 3 turns every player
of the side who held duty 2, 3 or 5 into duty 4. Duty 6 goes to the
player `0x35f58` returns for the side, but only when two reach-time
tests pass (before the mode 2 block); they were not decoded.

So whichever mode the pass is in, only the collector gets duty 2 or 3
when the receiver is on this side, and `chase-nearest` leaves the
receiver without a chase duty (**inferred**). Two ways to chase remain.
Duty 4 starts the chase in a role that passes bit 1 in its flags word,
and duty 5 in one that passes bit 0. Eight roles pass flags
(`RoleBallCarrierMarker`, `RoleMarker`, `RoleMarkAssist`,
`RoleSpaceMarker`, `RoleSpaceMarkCover`, `RoleSAAttacker`,
`RoleFakeAttacker`, `RoleSPMarker`) and nine pass none. In the decompile
the words are 0 or 2 (bit 1: duty 4 chases, with a time window from the
marked player's record `+0x2a8`), except `RoleFakeAttacker`, which
stores 1 at `0x123b8c` (the disassembly), so duty 5 chases in it alone.
A receiver in that role in mode 3 would keep running.

### When nobody may go for the ball

The ball's state is the word `+0x4b98` of the ball object, which sits
at header `+0xb1f0` (so header `+0xfd88`;
[`RAM_MATCH.md`](RAM_MATCH.md#the-ball-and-the-pitch)). While a player
is recorded as the holder and the ball is in state 1 or 3, only he may
go for it, however far it has rolled from him:

- **No duty is given.** In mode 0, a recorded holder, the duty function
  leaves before it gives any duty (`0xb4428`; **confirmed**).
- **The roles turn everyone else away.** The role guard `0x1158b0`
  answers yes for every player in states 0 and 2. In states 1 and 3 it
  does so only for the ball's target: the holder, else `+0x14`, else
  `+0x18` (`0x115900`–`0x115944`; **confirmed**).
- **`PlayFollowBall` gives no order.** In states 0 and 2 its Think
  (`0x103ca8`) steers whoever runs it. In any other state it does so
  only when he is the holder at `+0xc`; for anyone else it skips the
  movement order (`0x103d28`; **confirmed**).

A dribble touch is a kick of kind `0x16`, which sets state 1
(`0x22d00`) and leaves the holder as he is (`0x354d0`;
**confirmed**). So a dribbler whose touch has rolled to rest is still
the holder, and the ball waits for him to act. If he stands still,
nobody else is sent. This is the main suspect for the stuck ball
(**inferred**: no state shows one). His marker can still tackle: when he
is 1 m or more nearer the ball than the holder (`0xfce84`–`0xfcea0`),
or close enough to the holder (radius table `0x26e440`, **inferred**).

#### Why the holder circles the ball

With a stuck ball the holder usually turns around it a couple of steps
away, or shields it, and sometimes just stands (Nexxus's report,
2026-12-24). The code fits that:

- **One order, no ball.** Dribble direction 0 (`0xf90fc`), `PlayKeep`
  (`0x103f9c`) and `PlayADribble` (`0xf9dec`, `0xfa9c0`, `0xfae70`) all
  stop through `0x113010`, which takes an angle to face and never looks
  at the ball (**confirmed**).
- **The movement measures the ball straight ahead only.** `0x13cfe8`
  picks the turning animation. It takes the ball's place along his
  facing, so a ball beside or behind him counts as close. A still ball
  up to 6.6 units ahead (0.66 m) is "at his feet" (**inferred**, from
  Ghidra's decompile).
- **The animations walk him around a point.** The eight for a ball at
  his feet (`GAMEDATA.BIN` records from the table at `0x285598`) turn
  him in steps of 45° around the spot 9 units ahead of him: 90° moves
  him 9.0 across and 9.0 forward, 180° moves him 18.0 forward
  (**empirical**, from the waist tracks of motions 328 to 331 in
  `OPTMOTION_FC_EURO.PAC`).
- **Running does go to the ball.** `0x13cd68` turns him to it whenever
  he is more than 4.4 units away (**confirmed**: `0x13ce68`–`0x13ce8c`).

So a holder told to stop beside a ball that has rolled away circles
near it and never closes in. A player's record holds what the check
needs: `+0x40` is his distance to the ball in every direction and
`+0x48` the bearing, both filled each update (`0x16524c`, `0x1652b4`;
**confirmed**).

Two other causes were looked for:

- **A still ball nobody holds** is not skipped in the parts of the duty
  function read: outside mode 0, the target's side gives him duty 2, or
  2 or 3 in mode 2 unless that side has a duty 6 (**inferred**, from
  Ghidra's decompile).
- **A locked ball with no holder** (state 1 or 3, `+0xc` at −1) would
  stop everyone. `match::MatchManager` slot 21 (`0x1642c8`) can make
  one: it hands the ball to the player it is given, and to nobody when
  that is −1, through the release `0x22b20`, which sets state 3. Three
  calls in `match::BallTask` pass −1 (`0x14d684`, `0x14df84`,
  `0x14e650`). Every path from them reaches a kick event (`0x14e424`,
  `0x14eab0`) with no return before it, and the kind loaded is `0x1a`,
  which sets state 0 again (**confirmed**, by walking the branches). A
  fourth call (`0x14f940`) reaches its kick (`0x14fe0c`) the same way;
  the player it passes was not traced. So this is not the cause by that
  route. The set-piece code also writes the holder and was not read.

### How a marker loses his man

`RoleMarker` follows one named opponent (role `+0xc`). Every third
update (its period, `0x237bb8`), slot 2 (`0x11fc20`) runs `0x1200f8`,
which decides whether he still knows where his man is (**confirmed**,
except where marked):

- **Losing him.** While the man is behind the marker (`0x120660`, the
  dot product of the marker's facing and the way to the man; that the
  angle at `+0x40` is his facing is **inferred**), each run draws a
  random number against a chance (`0x1202f8`). If he loses him, bit 34
  of role `+0x10` is set, the man's place is stored at `+0x20`, and a
  countdown of 179.82 times the video multiplier starts at `+0x40`:
  3 seconds, if it drops once a frame (**inferred**).
- **The chance** (**inferred**, from Ghidra's decompile) is ((100 −
  marking + 20 if the man has the positioning skill) × 0.9 + (100 − byte
  `+0xf0` of the marker's data) × 0.1) ÷ 100. Marking is parameter 40
  and positioning 121
  ([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#who-reads-each-parameter)).
  With that byte at 100 and no positioning skill, marking 80 gives 18%
  a draw and marking 99 gives 0.9%. At about 16 draws a second, the
  first loses a man who stays behind him within a second almost every
  time.
- **While he is lost**, the marker is sent by the stored place, not the
  man's real one (`0x12021c`–`0x120264`).
- **Finding him again** (`0x1201e4`–`0x120214`, `0x120298`) takes all
  three: the man is in front of him, the countdown has run out, and the
  man is the ball's holder, or its receiver when nobody holds it. A man
  who runs free without the ball is not picked up again, however long
  he stands in plain view.
- **Only a new role object clears it.** Slot 11 (`0x120038`) clears the
  bit, and `0x94e98` calls it only when a player is given a different
  role object from the one he has. There is no reset by time.
- **A new man does not clear it.** While the other side has the ball,
  the team's update deals the marks out again (`0xb1b68`, which ends in
  `0xb30f0`; that it does so on every update is **inferred**). A player
  who is already a marker keeps his object (`0xb314c`–`0xb316c`): only
  the man (`+0xc`) and bit 33 are written, so bit 34, the countdown and
  the stored place stay (`0xb318c`–`0xb31c8`). He can start on his new
  man already "lost", heading for where the old one was. Only a player
  who was not a marker takes a fresh object from the team's pool of ten
  (`0xac198`).

So a lost marker stays lost until the ball reaches his man, or until he
stops being a marker, as when his side wins the ball (**inferred**).
Defenders are seen to leave an attacker completely free until the ball
is played to him (Nexxus's report, 2026-12-24); that this is the cause
is **inferred**. Whether the designers meant the ball test, the code does
not say, but keeping the old man's place for a new man looks like a slip.
The code is the same on the Japanese release apart from moved addresses
(`0x11f8f8`, `0x11fa98`, `0xb2928`).

### Who closes down the ball carrier

A team has one `RoleBallCarrierMarker` (team `+0x18`), so one defender
closes the carrier down at a time. `0xb0430` gives the job out while the
other side has the ball. **Inferred**, from Ghidra's decompile, except
where marked:

- **He keeps the job** until his slot 6 (`0x11cb08`) lets him go: the
  carrier is over 1 m nearer the goal than he is, or over 3.5 m past him
  up the pitch, or the ball has gone to someone else.
- **The next one** is the outfield player with the lowest cost
  (`0xb0be0`): his distance to the carrier, times 1 to 8 for how far he
  is from the line between the carrier and the goal. The man just beaten
  can be picked again.
- **A helper is never picked.** A player whose role is `RoleMarkAssist`
  (`0x23`) is left out (`0xb065c`–`0xb0664`, **confirmed**), even when he
  is the nearest. When the carrier is the same, the beaten man becomes a
  helper himself (`0xb0ab4`, through `0xb1868`), and helpers of kind 0
  (role `+0x18`) are let go.
- **Up to two more helpers** (kinds 1 and 2) come from `0xb0d40`, which
  places one on each side of the carrier.

When an attacker beats the first defender, a second one right beside him
is seen to stand by while someone farther away runs over (Nexxus's
report, 2026-12-24). That the skipped helper is the cause is
**inferred**. The code is the same on the Japanese release apart from
moved addresses (`0xafc68`; the helper test at `0xafe98`).

Nothing old carries over here as it does for
[a marker](#how-a-marker-loses-his-man): slot 1 (`0x11c748`) copies the
man into the play on every update. The space roles (`RoleSpaceMarker`,
`RoleSpaceMarkCover`) keep nothing about an opponent, and work out their
spot again each time. `RoleDribbleCover` runs the marker's or the
carrier-marker's own code and only shifts the spot, so a marker who
covers a dribble can lose his man in the same way.

### When the goalkeeper comes out

The goalkeeper keeps one job all match (`RoleGoalKeeper`), and its play
`PlayGoalKeep` chooses one of nine states each update (`0xff080`, jump
table `0x278a80`; the choice is made in `0x1002b0` and `0x100c28`).
States 5 and 7 run out at the ball with order `0x46` (`0x1139e0`;
**confirmed**). No fault was found in what was read.

Three things about the player decide it:

| What | Effect |
|---|---|
| his first play style | how far ahead of the nearest opponent he must be. A GK needs 1.2 s, or 0.7 s once he is already coming; an Attacking GK 0.5 s, or 0.1 s (tuning entries `0x589`, `0x58a`, `0x58d`, `0x58e`) |
| his goalkeeping tendency, levels 0 to 4 | how far from goal he will go: 160, 160, 250, 300 or 400 units, and once coming 250, 250, 350, 400 or 500 (entries `0x59d` to `0x5a6`) |
| rushing out (parameter 49) | how fast he runs, not whether he goes: up to 1.5 times the speed (`0x97e68`) |

- **The styles are the right way round (confirmed).** The code tests for
  `0x15` (`0x100fc8`). The same number is the argument of `0x99520`,
  which counts styles from 0, so it is style 22, Attacking GK.
- **Rushing out is used (confirmed).** The speed function `0x97f48`
  reads it only for animations marked `0x15` at record byte `+7`. Five
  `GAMEDATA.BIN` records have that mark (376 to 380). `0x13cc40` picks
  them, and order `0x46` reaches it (`0x88700` to `0x888b0`).
- The entries' values and the code that picks the style's entries are
  **confirmed**. What the times and distances are compared with is
  **inferred**, from Ghidra's decompile.

### How a runner holds the offside line

A forward sent on a free run (`RoleFreeRunCommon`, shared by
`RoleFreeRunner`, `RoleGoForward` and `RoleBehindTheLine`) works in three
steps, kept at the role's `+0x44` (`0x11a3c0`; **inferred** from
Ghidra's decompile, except where marked):

1. He runs to his spot. More than 2 m past the offside line, he goes to
   step 2. If he arrives onside, he goes to step 3.
2. He steps back to 0.5 or 1 m behind the line, for about half a second.
3. He moves up to the line itself, for about half a second, then goes
   back to 2.

**Step 3 misses the line when he is already offside (confirmed**, the
instructions of `0x11a6e0` to `0x11a7f8`, run in a small emulator over
960 cases on each release). "Already offside" is a flag: it goes on more
than 1 m past the line and stays on until he is 0.5 m behind it. The
code draws a line from a start point to his spot and takes the place
where it crosses the offside line. With the flag on, the start point is
0.5 m behind the line (`0x11a768`), but the sum still uses the 1 m of the
other case (`0x11a7a8`, `0x11a7ac`). So he is sent here instead:

| His spot, from the line | Sent to |
|---|---|
| 0.5 to 20 m past it | 0.2 to 0.5 m offside |
| 6 to 30 m behind it | 0.5 to 0.6 m offside |
| 1.3 m behind it | 2.2 m offside |
| 1.1 m behind it | 5.5 m offside |
| 0.9 m behind it | 4.5 m onside |

With the flag off, he is sent exactly to the line. `RoleSASupport` has
its own copy of the steps (`0x118f78`) with the same slip: the start is
5 units back (`0x1194fc` to `0x11951c`) and the sum at `0x1199e4` uses 10
(`0x119484`; **confirmed**, run the same way over 1,152 cases). The
Japanese code is the same (`0x119bc0` and `0x118778`).

`onside-runs` puts both right ([Editing](#editing)).

No fault was found in what was read of `RoleSupporter` (`0x11d028`,
`0x11db18`), `RoleSAAttacker` or `RoleFakeAttacker`.

### The roles and their plays

Each role's Think (vtable slot 3) switches the player into a play with
`0x115768(role, core, play object, flag)`. The play object is a pointer
from the core's table at `+0x70 + id * 4` (**confirmed**: the constructor
`0x921b0` builds 41 plays, ids 0 to `0x28`), or a set-piece play fetched
and set up by `0x129950(role, core, id)`. Read in Ghidra's decompile of
every function that calls `0x115768` (74 call sites; **inferred**, from
the table slot each call loads), the plays are:

| Id | Play | Ids | Play |
|---|---|---|---|
| 0 | `PlayPass` | `0x10` | `PlayKOReceive` |
| 1 | `PlayRWTB` | `0x11` | `PlayCKKick` |
| 2 | `PlayADribble` | `0x12` | `PlaySPAttack` |
| 3 | `PlayCross` | `0x13` | `PlaySPMark` |
| 4 | `PlayShoot` | `0x14` | `PlayCKDefense` |
| 5 | `PlayClear` | `0x15` | `PlayFKKick` |
| 6 | `PlayBallCarrierMark` | `0x16` | `PlayFKWall` |
| 7 | `PlayTackle` | `0x17` | `PlayPKKick` |
| 8 | `PlayCover` | `0x18` | `PlayTIThrow` |
| 9 | `PlayReady` | `0x19`, `0x1a` | `PlaySPRecvSC1`, `PlaySPRecvSC2` |
| `0xa` | `PlayGoalKeep` | `0x1b` | `PlayPKKeeper` |
| `0xb` | `PlayPantKick` | `0x1c` | `PlayFKMove` |
| `0xc` | `PlayOutOfPlay` | `0x1d` to `0x20` | `PlaySPSBKick` and three `SP_TP` plays |
| `0xd` | `PlayOOPRunToPoint` | `0x21` | `PlayGKKick` |
| `0xe` | `PlayPerformance` | `0x22` | `PlayMarkAssist` |
| `0xf` | `PlayKOKick` | `0x23` to `0x28` | `PlayStand`, `PlayRunToPoint`, `PlayRunOnPath`, `PlayFollowBall`, `PlayPassAndGo`, `PlayKeep` |

The class of each id comes from the vtable the constructor stores after
its id (the stored word is the class's vtable address plus 8).

What each role starts itself, besides `PlayStand` (`0x23`), which most
use as the "nothing to do" play:

| Role | Plays |
|---|---|
| `RoleFreeRunCommon` | `PlayRunOnPath` (`0x25`) in its Think, `PlayRunToPoint` (`0x24`) in slot 2 |
| `RoleBallCarrier` | the play its decision stored at the role's `+0x3c` (not read per play) |
| `RoleBallCarrierMarker` | `PlayBallCarrierMark` (6) |
| `RoleMarkAssist` | `PlayMarkAssist` (`0x22`) |
| `RoleSupporter`, `RoleMarker`, `RoleSpaceMarker`, `RoleSpaceMarkCover`, `RoleSAAttacker`, `RoleSCAttacker`, `RoleFakeAttacker`, `RoleReboundAttacker` | `PlayRunToPoint` (`0x24`) |
| `RoleSASupport` | none besides `PlayStand` |
| `RolePassAndGo` | `PlayPassAndGo` (`0x27`) |
| `RoleGoalKeeper`, `RoleCKGoalKeeper` | `PlayGoalKeep` (`0xa`), `PlayPantKick` (`0xb`) |
| `RoleKOKicker`, `RoleKOReceiver`, `RoleGKKicker` | `0xf`, `0x10`, `0x21` |
| `RoleOutOfPlay` | `0xc`, `0xd`, `0xe` |
| `RoleCombination` | `PlayRWTB` (1) in its Think, and by phase: `PlayPass` (0), `PlayADribble` (2), `PlayRunToPoint`, and `PlayFollowBall` |
| the set-piece roles | `0x11` and `0x12` (`RoleCKKicker`), `0x12` (`RoleSPAttacker`), `0x13` (`RoleSPMarker`), `0x14` (`RoleSPDefender`), `0x1c` (`RoleFKMove`), `0x16` (`RoleFKWall`), `0x15` (`RoleFKKicker`), `0x17` (`RolePKKicker`), `0x1b` (`RolePKKeeper`), `0x18` (`RoleTIThrower`), `0x19` and `0x1a` (`RoleSPRecvSC1`, `RoleSPRecvSC2`) |

So `PlayFollowBall` is started from two places in the role code. One is
the shared helper `0x116ee8`, which loads the table slot at `0x117124`
and acts on the duty (see above). The other is `RoleCombination`: phase 3
of its jump table at `0x27b890` (case `0x128c30`, entry 3) calls
`0x1293a8`, which switches to `PlayFollowBall` with no duty test
(the only other load of slot `+0x108` in the role code, `0x1293b8`;
**confirmed** by a search for `lw ..., 0x108(` between `0x115000` and
`0x12c000`). A player in that phase chases on his own, whatever his duty, which
the combination check at `0x1287e8` already allows for. Phase 3 is the
combination script command `Combi11` ([`BPB_FORMAT.md`](BPB_FORMAT.md#the-combination-commands)):
the participant goes for the ball until his player holds it. The
scripts of `COMBINATION2.CSB` use it in 522 of the 538 I decoded
(`python SRC/sqb.py dis "DAT/GAME/COMBINATION2.CSB#<n>" combi`, scripts 1
to 539), nearly always as the step where a pass reaches its receiver.
So "no role owns `0x26`" was too wide: `RoleCombination` does, and in a
running combination the receiver chases by script, not by duty.
`chase-nearest` does not reach that chase: if a nearer team-mate is made
the collector, the participant (the named receiver) and the collector
both chase (**inferred**; nobody has looked for it in the game).

No `0x115768` call in the roles loads plays 3 to 5, 7 to 9 or `0x1d`
to `0x20` (`SP_TP` and the others): who starts them is not traced. The
ball carrier's stored play at `+0x3c` is the likely route for the ball
plays.

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x11aed8` | `RoleBallCarrier::Think` | the carrier's per-update decision: keep, or rescore the pool |
| `0x116d60` | – | the team-mate visibility test: view cone or vision radius |
| `0x11b5a4`, `0x11b7f4` | – | `lui 0x4049`, `ori 0x0fdc`: a view cone of π for the passes |
| `0x11b664` | – | `lui 0x4096`: 3π/2 for the crosses |
| `0x9a728` | – | vision radius: `slti` 0x46 and 0x5a pick 100, 200 or 10,000 |
| `0xda6f0`, `0xda778`, `0xda518` | – | an intention's score and its weights |
| `0xe3ff0` | – | the backward rule reads the raw direction byte `+0x190` (dirs 4 to 6 only) |
| `0xe3d1c` | – | the short look-ahead's pitch test: off the pitch makes the dribble invalid |
| `0xe3f00` | – | the sprint look-ahead's pitch test: off the pitch only sets bit 16 |
| `0xa6798` | – | on the pitch: \|x\| ≤ 328.66 + margin and \|y\| ≤ 527.81 + margin |
| `0xb80b8`, `0xbfb30` | – | throw-in placement of three team-mates from the table at `0x274498` |
| `0x12b828` | `fb::RoleTIThrower` | the throw-in receiver draw |
| `0x6c8c4`, `0x58f00` | – | the throw aims at the receiver's position with no lead |
| `0xb42f0` (from `0xaae80`) | – | the duty function: one player of each side goes for the ball |
| `0xb4390`–`0xb444c` | – | the collector is the header's named receiver (`+0x14`, else `+0x18`) |
| `0xb4e84`–`0xb4e9c` | – | duty 2 to the receiver, with no test against his team-mates |
| `0xb4dc4`–`0xb4e6c` | – | mode 2: the receiver's reach time against the opponents' first player only |
| `0x41d68`, `0x381b0`, `0x422f0` | – | each player's reach time (`+0x26c`) and each side's list sorted by it |
| `0x44708`, `0x44d30` | – | the mode at MatchManager `+0x104d4`, from the kick |
| `0x32ea8` | – | true when the ball is steeply climbing or falling where a player would reach it (mode 2) |
| `0x123b8c` | `fb::RoleFakeAttacker::vfn3` | stores flags 1 before the call to `0x116ee8`: duty 5 chases in this role |
| `0x128c30`, `0x1293a8` | `fb::RoleCombination::vfn3` | phase 3 of the jump table `0x27b890` starts `PlayFollowBall` with no duty test |
| `0x129950` | – | fetches a set-piece play from the core's table and sets it up, for the set-piece roles |
| `0x163fb0`, `0x8e984`, `0x7b97c` | `match::MatchManager` slot 18 | who asks to claim the ball: a player in a trap motion, or the holder |
| `0x22f20`–`0x22f98` | – | a pass kick clears the claimant and `B + 0x4b9c` |
| `0xb4550`–`0xb4598` | – | the collector's side and index are read from `$s5` alone, after every path |
| `0x103ca8` | `PlayFollowBall` Think | steers to the ball's interception point |
| `0x103cc8`–`0x103d28`, `0x1158b0` | `PlayFollowBall` Think, – | in ball states 1 and 3 only the holder is steered, and only the ball's target passes the role guard |
| `0x1642c8`, `0x22b20` | `match::MatchManager` slot 21 | hands the ball to a player or to nobody, and sets ball state 3 |
| `0x118ed0`, `0x118f78` | – | the "ball's target player" accessor: holder `+0xc`, else the named receiver `+0x14`, else `+0x18` |
| `0xf58c0`, `0x128a14` | – | receiver-first readers outside the duty function: a phase check and `RoleCombination` |
| `0x34750`, `0x34968` | – | the player table (the header) is a `0x10670`-byte object; the constructor sets `+0xc` to `+0x18` to −1 |
| `0x360e0`, `0x353e0` | – | a player taking the ball becomes the holder `+0xc` and `+0x10`, and clears `+0x14` and `+0x18` |
| `0x36130`, `0x354d0` | – | a kick names the request's receiver (bits 24 to 31 of `+0x1c`) at `+0x14` |
| `0x36140`, `0x13a300`, `0x43fa0` | – | the fallback `+0x18`, set by a loose ball, a kick with no receiver and the table's update, always clears `+0x14` |
| `0x361b8`, `0x36198`, `0x352e0` | – | the side in possession `+0x1c`, set by `0x45078` every update; true from `0x36198` for the side without the ball |
| `0x36150`, `0x446a0` | – | bit 1 of a side's flags `+0x1c20` has one setter; the update clears bits 0 to 2 every pass |

## Editing

**`--mod dribble-touchline`** (group `match-fixes`, so lite and up,
Nexxus's choice, 2026-12-08; whole disc image only) keeps a dribble 3 m inside
the lines. The short look-ahead test (`0xe3d10` to `0xe3d20`) now
reads the look-ahead at `sp+0x30` itself instead of its copy at
`sp+0x10`, which nothing else reads, and the two freed words load a
margin of −30 into `$f12`:

| Address | Retail | Now |
|---|---|---|
| `0xe3d10` | `lq $v0, 0x30($sp)` | `lui $at, 0xc1f0` (−30.0) |
| `0xe3d14` | `addiu $a0, $sp, 0x10` | `addiu $a0, $sp, 0x30` |
| `0xe3d18` | `mov.s $f12, $f20` | `mtc1 $at, $f12` |
| `0xe3d1c` | `jal 0xa6798` | kept (a relocation site) |
| `0xe3d20` | `sq $v0, 0x10($sp)` | `nop` |

So a dribble whose look-ahead ends within 30 units of a touchline or
goal line is invalid. That covers dribbles straight along a line while
the ball is within 3 m of it, and straight at the goal line from 67 to
97 units out (retail 37 to 67). `$f20` stays 0 for its later use at
`0xe3d74`. The other margins need only the `lui` changed: `0xc1a0` is
−20, `0xc220` is −40. Read back on both releases (the Japanese run is
at `0xe3548`, where the `jal` is retargeted). What it does not cover:
the ADribble intention has its own three-ray pitch test at margin 0
(`0xe6748`), the Keep intention has none, and a ball already rolling
toward the line is not stopped. The m2 and m3 receivers' touches end
13 and 11 units inside the line, and the ball rolled 77 to 91 units
after the touch, so −30 is close to the least that works and −40 is
the next step if a test shows balls still going out. The test is in
[`TESTING.md`](../TESTING.md#parameters).

**`--mod chase-nearest`** (group `match-fixes`, so lite and up,
Nexxus's choice, 2026-12-08; whole disc image only) sends the team-mate who
would reach a pass in flight first after it, instead of the receiver,
when he is clearly sooner. Where the duty function has just taken the
receiver as the collector (`0xb444c`), the branch to the shared code
(`0xb4454`, `b 0xb4550`, its delay slot kept) goes instead to new code
at `0xa5f68`. That is a pitch-bounds method nothing calls (no
relocation or branch reaches it), 34 words long. The new code:

1. reads the head of this side's sorted list (MatchManager `+0x10474`
   + side × `0x2c`, as `0x422f0` does; `$v0` holds the side, `$s4` the
   MatchManager);
2. keeps the receiver when the head is the receiver, the keeper
   (index 0) or not a player, or when the receiver is not a player;
3. otherwise compares their reach times (record `+0x26c`, as `0x41d68`
   reads them) and makes the head the collector (`$s5`) when his time
   plus 0.3 is still below the receiver's;
4. returns to `0xb4550`.

Every exit is a branch, so nothing needs relocating; on the Japanese
build the code is at `0xa57a0` and returns to `0xb3d88`, and both
readers are checked byte for byte there. The margin keeps short passes
with their receiver: in the 2026-12-04 state below, the receiver
(player 7) was 0.10 slower than player 10 and keeps the ball, while in
the record-35 state (slot 2) player 6 (1.34) takes over from player 4
(1.98). Of the 14 match states Nexxus has saved since 2026-12-04, that
is the only swap; in the others the receiver is the fastest or no pass
is in flight. The new collector is safe for the rest of the function:
from `0xb4550` it stores `$s5` and reads his side and index from it
alone, and the temporaries the new code uses are free, since the call
at `0xb443c` has just ended. What it does not cover: mode 2 still compares the
collector with the opponents' first player only, a running
combination's participant may still chase on its own (`RoleCombination`
checks `PlayFollowBall` at `0x1287e8`), and the choice is made afresh
each time the duty function runs, so two players with times about 0.3
apart could swap back and forth. 70 other functions read the header's
named receiver and still see the receiver
([below](#who-else-reads-the-named-receiver)); which of them send him
after the ball is not checked. The test is in
[`TESTING.md`](../TESTING.md#parameters).

**`--mod backward-runs`** (group `balance`, so LMASTER max; Nexxus's
choice, 2026-12-24, for 0.12.0; whole disc image only) stops the two
ways a carrier chooses to run back toward his own goal:

| Address | Retail | Now |
|---|---|---|
| `0xe3fe0`–`0xe3fe4` | the backward rule is skipped in situations 2 and 3 | skipped in 3 alone |
| `0xfa920`–`0xfa954` | past his man with no room: direction 0, side 1's own goal | he stops (gait `0x17`) facing away from the way he meant to go, as `PlayKeep` does |

A stop, a dribble to the side and a pass back are still open to him in
the attacking third. Situation 3 keeps its exception: `0xf5728` looks
like the test for danger near the team's own goal (**inferred**), where
turning back can be right. The second change uses the words of the
search's dead second side; when a direction has room, the result is
retail's. Both blocks hold only branches inside themselves and no
relocation, so the words are the same on the Japanese release (at
`0xe3818` and `0xfa120`). Run in an emulator over every base direction,
side and pattern of room on both releases, 7,680 cases with room gave
retail's result and all 512 without stopped, where retail sent side 1
at its own goal in 128. What it does not cover: bit 17 still lifts the
backward rule, step 4 still turns a carrier round at the pitch's edge,
and a combination's script can send its ball holder anywhere
([`BPB_FORMAT.md`](BPB_FORMAT.md#the-repaired-combinations)). Not
checked in the game; the test is in
[`TESTING.md`](../TESTING.md#parameters).

**`--mod reach-ball`** (group `balance`, so LMASTER max; Nexxus's
choice, 2026-12-24, for 0.12.0; whole disc image only) sends a holder to
a still ball that is out of his reach, instead of letting him stop
[beside it](#why-the-holder-circles-the-ball):

| Address | Retail | Now |
|---|---|---|
| `0x113010` | the stop order's first two words | a branch to the new code |
| `0x1287e8` | a method nothing calls, 36 words | the new code |
| `0x103190` | `PlayStand` calls the stop order | it calls the new code's last three words, which are retail's stop order |

He goes to the ball (the run order `0x113040`, gait `0x18`, along the
bearing in his record) only when all three hold; otherwise he stops as in
retail:

- the ball's state is 1, as after his own touch;
- he is more than 6.59 units from it, in any direction;
- it moves less than 0.05 an update, `0x13cfe8`'s own limit at 50 Hz.

`PlayStand` is left out because of the restarts. Five of the six place
the ball in state 1 as well (`0x14cfa0` to `0x14d220`), and a taker who
waits for his run-up stands through that play, so he would run at the
ball. In open play the carrier's role never loads it.

The new code keeps two relocated words of the old method (`0x1287f8`,
`0x12880c`), which load the player table. On the Japanese release the
code is the same at `0x112810`, `0x127fe8` and `0x102990`. Run in an
emulator on both releases, over every player, ball state and six
distances and speeds, 6,336 cases each did as listed, and `PlayStand`'s
way in always gave retail's order. What it does not cover: a ball stuck
in state 3 (held or released to him), and a holder who switches back
and forth between running and stopping at the limit. Not checked in the
game; the test is in [`TESTING.md`](../TESTING.md#parameters).

**`--mod marker-recover`** (group `balance`, so LMASTER max; Nexxus's
choice, 2026-12-24, for 0.12.0; whole disc image only) lets
[a marker who has lost his man](#how-a-marker-loses-his-man) find him
again:

| Address | Retail | Now |
|---|---|---|
| `0x120298` | "found" needs the countdown over and the man on the ball, or its receiver | the countdown over |
| `0xb318c` | a marker given a man keeps the lost bit | the lost bit is cleared when the man is a different one |

The man must still be in front of him (`0x1200f8` asks that first), and
the chance of losing him is retail's. The countdown and the stored place
are left alone, since both are only used with the bit set.

The third word at `0x120298` holds a relocation and stays; it does
nothing there. The 16 words at `0xb318c` hold none and are rewritten in
place. On the Japanese release the code is the same at `0x11fa98` and
`0xb29c4`. Run in an emulator on both releases beside retail's words:
the found test in 63 cases of countdown, holder and receiver, and the
deal in 123,904 cases of old man, new man and flags. With the same man
the deal left exactly what retail's leaves, and with a new one only the
lost bit differed. Not checked in the game; the test is in
[`TESTING.md`](../TESTING.md#parameters).

**`--mod helper-steps-up`** (group `balance`, so LMASTER max; Nexxus's
choice, 2026-12-24, for 0.12.0; whole disc image only) lets a helper be
picked when [the carrier's marker is
beaten](#who-closes-down-the-ball-carrier). The branch at `0xb0664`
(`0xafe9c` on the Japanese release) that passes over a player with role
`0x23` becomes a `nop`; it holds no relocation. The cost still decides,
so the helper takes over only when he is the best placed. He gives up
his helper role through `0xaa0f0`, as any other defender does, and
`0xb0d40` can name a new helper. The test's four words were run on both
releases for every role number: only `0x23` goes a different way. Not
built on a disc or checked in the game; the test is in
[`TESTING.md`](../TESTING.md#parameters).

**`--mod onside-runs`** (group `balance`, so LMASTER max; Nexxus's
choice, 2026-12-24, for 0.12.0; whole disc image only) sends a forward
who is already offside [to the line itself](#how-a-runner-holds-the-offside-line)
when he waits there. The start point the code has just worked out now
goes in the register the sum reads, so three words change in each copy:

| Address | Japanese | Retail | `onside-runs` |
|---|---|---|---|
| `0x11a778`, `0x11a77c`, `0x11a784` | `0x119f78`, `0x119f7c`, `0x119f84` | the start in `$f0`, the sum reads `$f2` | the start in `$f2` |
| `0x119508`, `0x119514`, `0x11951c` | `0x118d08`, `0x118d14`, `0x118d1c` | the start in `$f0`, the sum reads `$f22` | the start in `$f22` |

None holds a relocation, and neither register is read again before it is
set. Stepping back onside and a forward who is not offside are left
alone. Run in an emulator on both releases beside retail's words, over
2,048 cases of the runner and 1,152 of the supporter: the 576 of each
where he is already offside and holding the line land on it (retail's
were 4.5 m onside to 5.5 m offside), and the rest are the same. Not built
on a disc or checked in the game; the test is in
[`TESTING.md`](../TESTING.md#parameters).

The other candidates, each to be tested in the game before it joins an
edition:

| Bug | Candidate | Notes |
|---|---|---|
| Throw-in out of play | Reject a dribble on the sprint look-ahead (`0xe3f00`) | rejected: that point follows the facing, so near a line it would drop every dribble, inward cuts too |
| Throw-in out of play | Move the three slots further infield (the floats at `0x274498`) | data only, low risk, a lite candidate; more room before the line, the choice itself unchanged |
| Throw-in out of play | Lead the throw on the `PlayTIThrow` path only (the call at `0x1080fc`) | `0x6c7c8` is also called from `0x55190`, `0x55318` and `0x6c718`, so not at `0x6c8c4` |
| Throw-in out of play | Weight the receiver draw against players near the line (around `0x12bb60`) | – |
| Running back | Let step 3 of ADribble search both sides (`0xfa8e0`) | would change how every carrier goes on past an opponent |
| Running back | Widen the pass cones to 3π/2 (`0x4096cbe5` at `0x11b5a4` and `0x11b7f4`) | every carrier on both sides; the passes still face the front-pass validity `0xdf158` |
| Running back | Raise the vision radius's floor of 100, or finish its ramp (`0x9a728`) | the carrier's adjusted vision (`0x9bdb8`) is not traced |

## Tested in PCSX2

Nexxus's report, 2026-12-05: three save states on an LMASTER max disc
(0.7.0), Union Berlin's career. State 1 shows a carrier who had been
running back toward his own goal; states 2 and 3 are two throw-ins in a
row that went out the same way. They were read with the player table,
the ball object and the PlayerAI objects
([`RAM_MATCH.md`](RAM_MATCH.md#the-ball-and-the-pitch)), and each value
below was checked by a second reader (**empirical**).

- **State 1, the backwards run (clock 41:18).** Union's player 6 (side
  1) had the ball claimed at (30.2, −75.8). His previous pose, kept at
  `+0x50` of the block at PlayerAI `+4`, shows his last step: 1.5 units
  straight at his own goal, the fastest of anyone that frame. The state
  caught a fresh decision: the pool's counters show a full rescore, so
  the intention that drove the run had just ended. The new choice was a
  square dribble (direction 3, score 0.137), ahead of a square pass
  (0.097) and a back pass (0.060).
  - His vision is 63, so his radius is 100 and his cone 180°: none of
    the four forwards (124° to 180° off, 155 to 363 units away) was
    offered a pass.
  - Two of team 109's players stood goal-side of him, and
    Controllability was 0 for every forward direction.
  - Directions 4 to 6 scored 0 (the backward rule), but direction 0 is
    exempt, and an older state (2026-12-04, state 3) had a leftover
    pool whose best dribble was direction 0. Direction 0 stops on the
    spot, so it was not the run. ADribble's step 3 fits it best
    (**inferred**): he was on side 1, which it sends straight at its
    own goal, with every way forward blocked
    ([above](#keep-and-adribble)). The state doesn't hold which
    intention he was on.
- **States 2 and 3, the throw-in (63:14 and 63:47).** State 3's throw
  restarts where state 2's ball went out. In both, and in the
  2026-12-04 state 4 before its throw, the receiver was the slot 1
  player, facing the thrower. In state 4 the draw's chances were about
  47% (slot 1), 43% (slot 0) and 10% (slot 2).
  - After the catch the ball is free and already rolling (0.93 to 0.98
    a frame) along the receiver's facing toward the near touchline,
    out after 27 (state 2) and 49 (state 3) frames of the ball's own
    prediction. So the receiver's first touch, not a carry, puts it out.
  - State 2 (Union, side 0): the touchline direction scored 0.246, with
    Controllability 1 for it and 0 for every direction up-field or
    inward. State 3 (team 95, side 1): Controllability again gave the
    touchline direction its +0.2. Both push toward world −x, the near
    line, on opposite sides, so this is not a mirrored frame.
  - Bit 16 was set on every candidate: the sprint look-ahead left the
    pitch, which only drops the sprint. The touches toward the line
    ended 13 (state 2) and 11 (state 3) units inside it on the short
    look-ahead, so they passed.
- **Three more states of state 3's throw** (Nexxus's report,
  2026-12-05, slots 3 to 5: 63:31, 63:41 and 64:02; the ball comes to
  rest at the same point). At 63:31 the throw is in the air and the
  receiver's dribbles are already scored from where he will take it:
  direction 7, toward the touchline, is best at 0.097, and the
  backward rule is off (bit 17). At 63:41 he has touched it and it
  rolls toward the line at 1.3 a frame; at 64:02 it is 5 units from the
  line.
- In the 2026-12-04 state 4, the thrower holds the ball overhead 6.7
  units outside the line (x −335.4).
- **A loose ball after the wrong-wing chase** (Nexxus's report,
  2026-12-05, `LMAST-test-alltests.iso`, clock 48:31; your club, team
  1, is side 1, team 112 side 0). Nexxus saved it during a wrong-wing
  chase by team 112, after one of Nexxus's players had kicked the ball
  away. The ball is at rest at (218.8, 385.2), on the right wing:
  velocity 0, ball state 0, player in control and claimant both −1, so
  nobody has trapped it yet. Team 112's player 6 is in
  `PlayRWTB` 97.3 units from it, running toward it; he is that club's
  nearest player (player 7, on the wing at x 244.3, is 109.8 away), and
  Nexxus's player 1, in `PlayClear`, is nearer still (85.9). The
  header names team 112's player 9 as the last kicker (`+0x10`) and
  player 6 as the receiver (`+0x14`); player 6 has duty 2 and is also
  his club's fastest to the ball (1.20 against player 7's 1.30), so at
  this frame the duty and the reach times agree.
- **Record 35's pass into space** (Nexxus's report, 2026-12-05, slots 1
  and 2: 52:37 and 52:45, team 114 at your club, mode 1). In slot 2 your
  player 9 has just played the pass and the ball rolls to rest at world
  (−194, −73), with no claimant. The header names player 4 as the
  receiver and he has duty 2, in `PlayFollowBall`, at reach time 1.98;
  your players 6 (1.34) and 3 (1.42) are faster and head the sorted
  list, but keep their own roles. Team 114's player 7 (0.54) has its
  duty 2. Nexxus saw it as a problem with who was selected
  ([`BPB_FORMAT.md`](BPB_FORMAT.md#tested-in-pcsx2) for the
  combination). A state from 2026-12-04 shows the same: its receiver,
  player 7, has the duty while player 10 is faster (3.09 against
  3.19).

Nexxus's report, 2026-12-11: `dribble-touchline` and `chase-nearest` work as
intended in career matches on LMASTER 0.8.0, where every edition has
them ([`LMASTER_MOD.md`](LMASTER_MOD.md#throw-ins-and-chases)).

## Still unknown

- Why nobody goes for a ball that has stopped moving in open play,
  the stuck ball of play reports, which can last a whole half in quick
  play (Nexxus's report, 2026-12-19: the players seem to refuse a
  still ball). The main suspect is a recorded holder who stands still
  while everyone else is kept off
  ([above](#when-nobody-may-go-for-the-ball)). Two states about a
  second apart while the ball lies still would show it: the holder
  `+0xc`, the ball state, the mode, and the play and intention the
  holder is on. Whether `reach-ball` ends it, and whether a ball can
  stick in state 3, which it leaves alone.
- Whether a backwards run seen in a match is ADribble's step 3, a
  dribble back in situation 2 or something else: no state shows the
  intention during a run. Whether `backward-runs` ends them.
- Whether [a marker who loses his man](#how-a-marker-loses-his-man)
  is why attackers are left free: a save state with one left free would
  show bit 34 of his marker's role. Whether `marker-recover` ends it,
  and how much harder it makes scoring. What byte `+0xf0` of a player's
  data is.
- Whether leaving helpers out when
  [the carrier's marker is beaten](#who-closes-down-the-ball-carrier)
  is why a second defender stands by, and whether it was meant. Whether
  `helper-steps-up` ends it, and how much harder it makes dribbling.
- Whether [the missed offside line](#how-a-runner-holds-the-offside-line)
  shows in play, as forwards waiting just offside or being flagged
  often, and how often the flag is on in step 3. Whether `onside-runs`
  changes that, and how much easier it makes scoring. How the team code
  (`FreeRunning`, `SideAttack`) picks the spots, and who gets the run,
  were not reviewed.
- For [the goalkeeper](#when-the-goalkeeper-comes-out): what his states
  0 to 4, 6 and 8 look like in play, and whether the reach time he
  compares with the opponent's allows for his rushing out speed. How he
  picks a save, and the corner and penalty keepers, were not read.
- What the tests behind situations 3 and 4 (`0xf5728`, `0xf5c18`)
  measure.
- What Controllability (`0xcb170`) computes, and why direction 0 reads 0
  where direction 3 reads 1 in the same state.
- What `0xdab78` tests and what sets bit 17; the fallback when nothing
  scores above 0; what else sets role `+4` bit 0.
- The carrier's adjusted vision (`0x9bdb8`, `0x9bf40`, `0x9c080`,
  `0x9c1b8`).
- Where the parameter and weight tables (`[base + 0x249194]`,
  `base + 0x2a0288`) come from, and so whether the weights could change
  as data.
- The caller and meaning of `PlayRWTB`'s slot 9 (`0xf92d0`), and
  whether it made state 3's receiver switch from direction 7 to 1.
  Whether the touch that sent state 3's ball out came from direction 7
  or from the direction-1 play turning from his facing.
- What sets how far the ball rolls after a dribble touch (77 to 91
  units in the states), and whether ADribble, which
  `dribble-touchline` does not change, can also push a ball out.
- What fp (validity's third argument, byte 3 of the PlayerAI slot)
  means: with it 1 and bit 16 clear, validity returns 0.
- How state 3's directions 4 to 6 scored 0 with bit 17 set.
- Whether `0xb80b8` runs only for throw-ins; what `0x3f0a0` computes; the
  look-ahead length in units.
- In the table's update
  ([the side in possession](#the-tables-update-and-the-side-in-possession)):
  what bit 33 of `+0xfe10` and the side forced at `+0x10590` stand
  for in play, what a player's report `0x85250` is (it also puts him
  in state `0x34`), and what skips a player in the reach-time pick
  (his bytes `+0x271` and `+0x349`). What duties 5 and 6 mean (duty 3 starts
  `PlayFollowBall` like duty 2, 4 and 5 do in roles that ask for it, and
  6 looks like the goalkeeper's); the two reach-time tests that give
  duty 6; what the cases of the switch in `0x118700` test; whether a
  combination's receiver and a `chase-nearest` collector really chase
  the same ball at once (`Combi11` starts `PlayFollowBall` with no duty
  test); who starts the plays that no role's `0x115768` call loads (3 to 5, 7 to
  9, `0x1d` to `0x20`); what the ball carrier's stored play at the role's
  `+0x3c` is for each choice.
- Whether the receiver choice in `RoleBallCarrier` also picks a player
  on the wrong side for a switch of play (not re-checked).
- Whether `chase-nearest` plays well: that the nearer team-mate takes
  the ball, that short passes still reach their receiver, and that no
  two players swap the duty back and forth. How often the duty function
  runs during a pass is not traced. What the sites of the header's named
  receiver (`+0x14`, [the list](#who-else-reads-the-named-receiver))
  that were read only at the surface do (the markers, `FreeRunning`,
  `SideChange`, the other plays and roles). In the duty function no mode
  gives duty 2 or 3 to anyone but the collector when the receiver is on
  this side, so nothing there keeps the receiver running after
  `chase-nearest` sends a team-mate, except duty 5 for a
  `RoleFakeAttacker` in mode 3 (read in Ghidra, not seen in the game).
  What the angle and distance tests for mode 3 are, what the bits of
  the kick-kind flags at `0x29f688` mean, what `+0xfdc8` and `+0xfe14`
  are, and whether mode 2 really means a high ball (the label rests on
  `0x32ea8`'s slope test). Other
  code loads `0x26` as a play id or a role id (the free-kick and corner
  plays, `SideAttack` and others) and was not sorted.

## Checking the claims

When nobody may go for the ball:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x103ca8 56 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1158b0 48 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x354d0 50 --sles ISO/SLES_541.51   # kinds 0x16 and 0x17 keep the holder
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1642c8 120 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x14e614 24 --sles ISO/SLES_541.51   # the event with -1, then kind 0x1a
```

Who goes for a pass in flight:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb4390 48 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb4dc4 48 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x22f20 32 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb4420 16 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb4550 16 --sles ISO/SLES_541.51
```

Who writes the named receiver (`0x43fa0` reads best in Ghidra,
[`SNR2_FORMAT.md`](SNR2_FORMAT.md#the-executable-and-an-overlay-in-one-program)):

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x34750 24 --sles ISO/SLES_541.51   # new, the constructor, the global
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x34968 28 --sles ISO/SLES_541.51   # +0xc to +0x18 set to -1
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x360e0 28 --sles ISO/SLES_541.51   # the three setters
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x353e0 60 --sles ISO/SLES_541.51   # a player takes the ball, or it comes loose
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x354d0 50 --sles ISO/SLES_541.51   # a kick names its receiver
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x354d0
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x442f0 70 --sles ISO/SLES_541.51   # the update's replacement
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x361b8 12 --sles ISO/SLES_541.51   # the side in possession
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x352d8 12 --sles ISO/SLES_541.51   # possession first, then the side update
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x446a0 12 --sles ISO/SLES_541.51   # the side flags cleared
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x36150
```

The readers of the named receiver (the list comes from searching the
whole disassembly, `python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0 700000
--sles ISO/SLES_541.51`, for loads at `-0x6fa8(...)`, the address
`0x249058`):

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x118ed0 48 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x118f78 36 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xf5728 110 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xf58c0 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x128990 70 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb0430 100 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x135f40 60 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1158b0 40 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x118ed0
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1287e8 22 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb5c88 14 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x100fc0 44 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x11a6e0 70 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb5ad0 12 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x92860 80 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x118a78 90 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x118700 30 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1187b8 120 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x118d20 60 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x118a78
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x118d20
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x32ea8 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x123b70 14 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x116ee8
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x115768
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x128c08 22 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x129950 24 --sles ISO/SLES_541.51
```

The view cones, the vision radius, the backward rule and the pitch
test:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x11b5a0 3 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x11b7f0 3 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x9a728 24 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xe3fe8 12 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xe3ef0 24 --sles ISO/SLES_541.51
```

The stop and run orders, what fills a player's distance to the ball, the
choice of turning animation and the restarts' ball state:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x113010 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x165230 34 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x13cfe8 136 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x14cfa0 160 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x113010
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x1287e8
```

How a marker loses his man and finds him again:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1200f8 96 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x120298 24 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x120660 41 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x120038 35 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x94e98 48 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb30f0 70 --sles ISO/SLES_541.51
```

Who closes down the ball carrier, and the helper left out:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb0638 24 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x11cb08 120 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xb0be0 80 --sles ISO/SLES_541.51
```

The throw-in placement and receiver draw:

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xbfb30 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x12b828 60 --sles ISO/SLES_541.51
```
