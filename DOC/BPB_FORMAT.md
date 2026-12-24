<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Play books and combinations: `PLAYBOOK.BPB`, `COMBINATION.BPB` and `COMBINATION2.CBB`

Three files in `DAT/GAME/` hold the match AI's rehearsed moves.

| File | What it holds in the game | Where it is read |
|---|---|---|
| `PLAYBOOK.BPB` | the 256 set plays, of which a match uses 40: 16 corners and 24 free kicks. One path per player and one for the ball, each a list of points in metres on the pitch | `GAMEPRG.REL` loads `playbook.bpb` ([`GAME_DIR.md`](GAME_DIR.md)); `Pwk::PlayBookData::CPlayBookDataBase` in `SLES_541.51` reads it |
| `COMBINATION.BPB` | the 30 diagrams of the attack patterns on the tactics screen, in the same layout | the tactics screen, through the same class ([below](#which-play-is-which)) |
| `COMBINATION2.CBB` (with `COMBINATION2.CSB`) | the 540 combinations a team tries in open play: the areas where the participants must stand, and a script per combination | `fb::CombinationSequencer` in `GAMEPRG.REL` ([below](#combination2cbb-and-csb)) |

`python SRC/bpb.py info DAT/GAME` checks all three files; the Japanese
release's files give the same output. `python SRC/bpb.py dump
DAT/GAME/PLAYBOOK.BPB 0` prints one play's paths.

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x2e82b0` | `CPlayBookDataBase::makeBookTop` | the file is a u32 record count, then the records back to back; each record starts with its u16 size |
| `0x2e8280` | `CPlayBookDataBase::getHeader` | a record is fetched by index (out of range gives record 0) |
| `0x2e7ec8` | `CPlayBookDataBase::GetPLAYBOOK` | the record fields below; it builds an `IBOOK` from them |
| `0x2e8338` | (no symbol) | a point coordinate is (value >> 3) / 64, negated if bit 2 is set; bits 0–1 are a code |
| `0x2e8468` | `IBOOK::GetBallFlowID` | the bytes at `+0x18`, up to 4 (`0xff` = none) |
| `0x2e8370` | `Pwk::PlayBookData::SplitID` | how a play id maps to a record index (below) |

A record:

| Offset | Type | What |
|---|---|---|
| `0x00` | u16 | record size |
| `0x04` | u32 | flags: bit 0 and bit 1 set a mode at `+0x28` of the reader, bit 2 a flag at `+0x2c` |
| `0x08` | u16 | the end of the fixed header (0x20 in `PLAYBOOK.BPB`, 0x1c in `COMBINATION.BPB`, empirical) |
| `0x0a` | u16 | offset of n u16: the number of points in each path |
| `0x0c` | u16 | offset of n u16: the frame each path starts on (`GetNumPathStartFrame`) |
| `0x0e` | u16 | offset of the points, 4 bytes each, as many as the first array adds up to |
| `0x12` | u16 | offset of n u16: each path's kind |
| `0x16` | u16 | n, the number of paths |
| `0x18` | 4 × u8 | the ball's route: the paths it goes to, `0xff` for none |
| `0x1c` | u16 | read into the reader's `+0x30`; not traced |

A point is two u16, x then y. Each is a coordinate in metres
((value >> 3) / 64, bit 2 the sign), and the two low bits of each make a
code: y's × 10 + x's. The reader keeps the coordinates as floats and the
code as an int.

**The starting positions** (`GetFormationData`, `0x2e7d88`, into an
`IFORM`): the block from the end of the fixed header (`+0x08`) to the
first array:

| Offset | Type | What |
|---|---|---|
| `+0x00` | u16 | the block's size (**empirical**) |
| `+0x02` | 2 bytes | `00 01` in every play; not read |
| `+0x04` | u16 | *n*, the players placed |
| `+0x06` | u16 | the play's kind: 1 in records 0–99, 2 in 100–195, 3 in 196–255 (**empirical**) |
| `+0x08` | *n* × 2 u16 | each player's start, x then y, coded like the points; the reader takes at most 22 values |

**Empirical:** *n* is 11 in the 196 twelve-path plays and the number of
non-ball paths in the others. Play 0's first spot, (33.6, 52.1), is the
corner taker's, beside the corner flag where its ball starts, (33.0,
51.5).

**Path kinds** (**confirmed**). `0x109598` splits a kind into the role
type (high byte), a value (bits 0–6) and a flag (bit 7). The set-play
code takes the role for a type from a pool the role factory fills
(`0x109ca0` calls `0x114f30` for types 13–33; `0x1097f8` returns slot
type − 13), and the factory's jump table (`0x27a4d0`) gives the class
each type makes. The types the play book uses:

| Type | Class | Paths in `PLAYBOOK.BPB` |
|---|---|---|
| 13 | `fb::RoleCKKicker` | the corner taker, one in each of records 0–99 |
| 15 | `fb::RoleFKKicker` (type 14) unless the value is 2, then `fb::RoleSP` | the free-kick taker (records 100–195) |
| 16–22 | `fb::RoleSP`, except 18 `fb::RoleSPRecvSC1` and 19 `fb::RoleSPRecvSC2`; 16 with value 0 is `fb::RoleFKKicker` | runners with a special job |
| 26 | `fb::RoleSPAttacker` | most paths (1,845): the attackers' runs |
| 254 (`0xfe`) | – | the ball |
| 249–253 | none: not role types | only in records 196–255 |

**The value and the flag** (**confirmed**). `0x108bd8` hands a path's
type, value and flag to the set-play assignment, which keeps them per
path at `+0xe4`, `+0xe8` and `+0xec` (`0x12efd8`; records of 0x14
bytes, 0xdc per side). When the flag is set, `0x12d1d8` stores a
16-byte position from the set play's own record for that path (0x70
bytes each, `+0x20`) and `0xf53d8` adds it to every point of the path
(`0x12d214`), so a flagged path is drawn relative to that position
instead of the pitch.
**Empirical**, over records 0–195: the value is 0 in all 1,845
attackers' paths (type 26) and 0–6 for the takers and runners; the flag
is set on 73 paths, most of them type 16 (37) and type 18 (11).

**What the value does** (**confirmed**). The value picks a variant of
the role's job. `0x12c9d8` returns a path's type, value and flag, and
the set-play code (`0xb6570`, `0xb6be8`, `0xb881c`) passes the value as
the third argument of the role lookup `0x108c18`. That lookup uses it
twice:

- To pick the class (jump table `0x279250`): type 14 stays 14; type 15
  becomes 14 (`RoleFKKicker`) unless the value is 2; type 16 becomes 14
  when the value is 0; 23–25, 28, 29, 31 and any type outside 13–32
  become 28; the rest keep their type.
- To tag the role: for a set-play role (types 13–33, `0x116230`),
  `0x129890` stores (type << 8) | value, the path's kind without the
  flag, at the role's `+0xc`, and the role passes it to each play it
  starts (`0x129950` → `0x1048e8`, the play's `+0x58`).

These read the tag (the value compared, by type):

| Type | Reader | What the value does |
|---|---|---|
| 13, corner taker | `fb::PlayCKKick` `0x105700` | the kick kind at the play's `+0x98`, when the target is a team-mate: 1 and 3–6 give kind 36 (a short corner), 0 and 2 kind 37 (a cross) ([the kick kinds](MATCH_PARAMETERS.md#the-kick-kinds)) |
| 13 | `fb::RoleCKKicker` `0x129f98` | after the kick, values 4 and 5 start the player's play slot `0x12`, `fb::PlaySPAttack` (he follows a path into the attack); the others start nothing more. Slot `0x11` is `fb::PlayCKKick` (the player's plays are set up at `0x92618`–`0x9265c`) |
| 13 | `RoleCKKicker` vtable `+0x40` (`0x12a050`) | answers 0 for values 1 and 3–5, else 1. The base `fb::Role` answers 1 (`0x2372f8`) and `RoleSPAttacker` 0 (`0x12a220`); what the role code (`0x117bfc`, `0x1181c4`) does with the answer isn't traced |
| 15, free-kick taker | `fb::PlayFKKick` `0x105df8` (jump table `0x278df0`) | when the target is a team-mate: value 1 gives kind 39 (a cross or long ball), the others kind 38 (a short pass); a target that isn't a team-mate gives kind 40 (a shot) whatever the value. The second word at `+0x9c` is 1 (values 0, 5), 5 (value 1) or 2 (values 3, 4) |
| 15 | `RoleFKKicker` vtable `+0x40` (`0x12b5c0`) | answers 0 for values 3 and 5, else 1 |
| 18, 19, receivers | `fb::PlaySPRecvSC1`/`SC2` `0x108590` | three handlers, each ending in a short pass (kind 0, `0x1050b0`): type 18 values 0–1 `0x108650`; type 19 values 1–2 `0x108728`; type 19 values 0 and 3 `0x108858`. Other values do nothing |
| 19 | `RoleSPRecvSC2` vtable `+0xa0` (`0x12be50`) | sets the role's `+0x18` for values 0 and 3; `RoleSPRecvSC1` sets it always (`0x12bd68`) |
| 20, a runner | `fb::PlaySP_TP1` `0x107228` | once he holds the ball: value 0 a long pass in the air (kind 3), value 1 a through pass (kind 1); 2 and 3 nothing (`0x1054a8` is empty) |
| 22 | `fb::PlaySP_TP3` `0x107408` | value 0 calls the empty `0x1054a8`: no effect |

The target is the play's `+0x5c`, which `RoleFKKicker` (`0x12b1a0`,
`0x12b524`) sets through `0x1048d0`; with bit 16 cleared, a value below
11 is a team-mate.

The tag also keys a timing table. `0x1051b0`, which the set plays call
before a pass, looks up the tag and the current play id (`0x108f50`) in
64 entries of 8 bytes at `0x278ff0` (`{u16 tag, s16 play id or −1, s16
a, s16 b}`): an exact tag scores 4, the same type 1, one more for a
matching play id, and the best entry wins (none: a = 1.0, b = −1). Then
`0x1052d8` takes a × 0.01 and b × 0.01 as seconds (59.94 frames each,
`0x1048f0`): b (or a, when b is negative) picks the point that far along
the receiver's path as the pass's target, and a goes to the receiver's
play `+0x80`. The entries hold 0.5–3.0 s.

**Empirical** (`python SRC/bpb.py dump`), over records 0–99: all 74
corner records whose taker has value 0 are crosses (the ball's first
stop in the box), and all 26 with values 1 or 3–6 are short corners
(the first stop at x > 19 m). So the value is what makes a corner short.
Of the 40 plays the match asks for, the corner takers have 0 (crosses),
6 (records 40, 42, 46, 47) or 1 (78, 79), and the free-kick takers 0
or 1; value 1 is only in the "pass first" lists.

For reference, the factory's other types: 0 `RoleGoalKeeper`, 1
`RoleBallCarrier`, 2 `RoleBallCarrierMarker`, 3 `RoleSupporter`, 6
`RoleSpaceMarker`, 7 `RoleSpaceMarkCover`, 9 `RoleKOKicker`, 10
`RoleKOReceiver`, 12 `RoleGKKicker`, 14 `RoleFKKicker`, 27
`RoleCKGoalKeeper`, 28 `RoleSPDefender`, 29 `RoleSPMarker`, 30
`RoleFKWall`, 31 `RoleFKMove`, 32 `RolePKKicker`, 33 `RolePKKeeper`, 38
`RoleSAAttacker`, 40 `RoleSCAttacker`, 41 `RoleFakeAttacker`, 42–44
`RoleFreeRunCommon`, 45 `RolePassAndGo`, 47 `RoleCombination`. `0x108c18`
also maps some types before use, by the path's value (above, under
"What the value does").

**Point codes.** The play setter (`0x108d00`) scales each point by 10
(to the match's tenths of a metre) and passes its code to `0xf4c18`,
which keeps it at `+0x10` of the path's 32-byte entries (`0xf52f0`
returns entry *i*, `0xf5338` the count).

**What a code does (confirmed).** `fb::PlaySPAttack` and `fb::PlaySP_TP3`
(vtables `0x256758`, `0x256590`) walk a player along his path with
`0x104c90`. When the player reaches a point, it moves on to the next and
switches on that point's code (`0x104e98`): codes 0, 1, 2 and 20 pick a
method pointer at `0x278dd0` + 8 × *k*, which gives the player a move
order toward the point, facing along the path (the angle from
`0x1c5ff0`). The order is the type-1 order at the player's `+0x5c`
(`0x1120b8`), with the target at `+4`, the angle at `+0x1c` and a kind
at `+0x20`:

| Code | Method | Order kind |
|---|---|---|
| 0 | `0x112320` | 8 |
| 1 | `0x112428` | 1 |
| 2 | `0x112480` | 2 |
| 20 | `0x1123d0` | 4 |

Any other code gives no order at that point, so the player goes on
with the order he has. `fb::PlayRunOnPath` (`0x103900`, vtable
`0x2551b8`) copies a point's code with it but never reads it.

**What the order kind becomes** (**confirmed**). The object at `+0x5c`
is a pending order of `fb::PlayEffector` (vtable `0x256968`; its `+0`
is the player). Each frame `0x10b7a8` turns the pending order into the
active one at `+4` (for type 1, `0x110100`) and runs the active one
(type 1, `0x111568`):

1. `0x110100` maps kinds 0x18, 0x19 and 0x1a to 1, 2 and 3, passes the
   kind through the movement state at `+0xb4` (`0xa7ab0`) and then
   through the path-avoidance step `0x10a0f0`, which reads the tuning
   entries 0x623–0x628. When bit 1 of that step's state word (the
   effector's `+0x28`) is set, probably for a detour, though that isn't
   checked, `0x10ad5c` (jump table `0x2797e0`) folds the kind: 1 and 2
   become 1, 3 and 4 become 3, 6–8 become 7. The result is the active
   order's kind (`+0x24` of the effector).
2. `0x111568` (jump table `0x27a060`) sends one player state per kind
   to `0x94018`, which stores it at the player's `+0x208` (`0x7f9a0`):

| Kind | State | Kind | State | Kind | State |
|---|---|---|---|---|---|
| 0 | `0x24` | 4 | `0x29` | 8 | `0x27` |
| 1 | `0x2a` | 6 | `0x25` | 23 | `0x39` |
| 2 | `0x2b` | 7 | `0x26` | 24–27 | `0x2f`–`0x32` |
| 3 | `0x28` | 5, 9–22 | none | | |

3. The player's update (`0x7d170`, jump table `0x26cbc0`) picks the
   animation for the state, each with its own selector: state `0x2a`
   (code 1) `0x13bb88`, `0x2b` (code 2) `0x13bf58`, `0x29` (code 20)
   `0x13b838`, `0x27` (code 0) `0x13c090`. A selector turns the angle
   between the player's facing (`+0x1c0`) and the target into one of
   eight directions and reads a motion number from a table at
   `0x2850c0`–`0x285340` (for kind 1: motions 61–69, or 70–77 and
   118–125 by a byte of the player's `+0xb0` record).

So the four codes give four ways of moving, each with its own set of
animations, and the folding in step 1 pairs 1 with 2 and 4 with 3 (and
8 with 6 and 7). Which gait each one is (walk, jog, run, sprint) needs
the animations named; the motion numbers index the retail
`PLAYERMOTION.PAC`, whose entries have no names (the stale `.HED`'s
names don't match, [`PAC_FORMAT.md`](PAC_FORMAT.md)).

**Empirical** (`python SRC/bpb.py info DAT/GAME`): the players' points
in `PLAYBOOK.BPB` use codes 0 (118), 1 (3,394), 2 (2,277), 3 (1) and 20
(413); in `COMBINATION.BPB` 0 (78), 1 (212), 2 (150) and 3 (88). The
ball's points use only 1, 2 and 3, and no reader of them was found.

**Play ids** (`SplitID`, `0x2e8370`, gives a type, a group and an
index; `GetPLAYBOOK` turns them into a record):

| Ids | Type | Record |
|---|---|---|
| below `0x1000` | 0 | (id >> 8) × 10 + (id & 0xff): 0–99 |
| `0x1000`–`0x3fff` | id >> 12 (1–3) | (type − 1) × 32 + ((id >> 8) & 0xf) × 8 + 100 + (id & 0xff): 100–195 |
| `0x4000`–`0x6fff` | −1 | ((id − 0x4000) >> 12) × 20 + 196 + (id & 0xff): 196–255 |
| `0x7000` on | −2 | id − `0x7000` |

## Which play is which

**Confirmed.** `GAMEPRG.REL` asks for a play in one place, the play
setter `0x108d00`. Only two functions call it, both from
`match::MatchManager`'s set-piece start (`0x1a3990`):

- **Corners** (set-piece type 2, `fb::CSetPlayAssign_CK`, `0xb8560`):
  `0x109a78` takes a random 0–99. Below 70 it shuffles the 10 ids at
  `0x2796d0`, records 2, 9, 11, 13, 21, 27, 50, 59, 81 and 89, and
  otherwise the 6 at `0x2796e8`, records 40, 42, 46, 47, 78 and 79; the
  first after the shuffle (`0x109b60`) is the play.
- **Free kicks** (type 4, `fb::CSetPlayAssign_FK`, `0xb85b0`): `0x12f860`
  sorts the ball's spot, turned to the attacking direction, into a zone:
  1 or 2 (left, right) within 12 m of the goal line (y ≥ 40.78 m); 3, 0
  or 4 (x ≤ −12 m, the middle, x > 12 m) 12–30 m from it (y ≥ 22.78 m);
  5, no play, further out. `0x109958` makes zone 0 group 0, zones 3–4
  group 1 and zones 1–2 group 2, then draws a random 0–99 against
  `0x2793d0` (80, 60, 10): below it, one of the 8 ids at `0x279670` +
  group × 16, else one of the 8 at `0x2796a0` + group × 16, shuffled the
  same way. The ids are type 1, 2 and 3 for groups 0, 1 and 2:

  | Group | Zones | Below the threshold: a direct shot | Otherwise: a pass first |
  |---|---|---|---|
  | 0 | the middle, 12–30 m | 100, 108, 116, 124 | 102, 103, 104, 105, 115 |
  | 1 | wide, 12–30 m | 132, 149 | 141, 143, 145, 155, 162 |
  | 2 | within 12 m | 164, 180, 181 | 167, 178, 179, 192, 193 |

**What the lists hold (empirical**, from the plays' ball routes,
`python SRC/bpb.py dump DAT/GAME/PLAYBOOK.BPB <record>`). Every ball
route ends at the goal, (0, 53.0) m. In each free-kick group the first
list's plays send the ball from the spot straight there, a shot, and
the second list's plays pass to a team-mate first (one to three
passes). So the thresholds are the chance of a direct shot: 80% from
the middle, 60% from wide and 10% from near the goal line. Of the
corners, the 70% list's ten are all a cross from the flag into the box
(the ball's first stop at x −12.0 to +8.9 m, y 42.2–49.6 m), and the
30% list's six are all short corners, played first to a team-mate on
the flag's side (x 20.2–28.9 m). In all 100 corner records the
ball starts at the same flag (x 32.4–33.4 m, y 51.2–51.8 m).

So a match can use 40 of the 256 plays: 16 corners and 24 free kicks.
Records 196–255, the type −1 range, are never asked for: no code builds
an id from `0x4000` to `0x6fff`, and their path kinds (249–253) aren't
role types. Within the 100 corner records the groups are loose themes
at most: short corners (a first pass to x > 19 m) are records 30–36,
40–42, 46–49, 78–79 and all of 90–99 (to a team-mate beside the flag),
and the rest go straight into the box.

**`COMBINATION.BPB` is the tactics screen's.** Its copies in the
`PRELOAD/TACTICS*` packs (all 14 identical to `GAME/COMBINATION.BPB`)
are what the tactics screen loads, and its Play Book page
(`CTacticsMenuTeamTacticsImplement::l_playbook_edit_get_playbookdata`,
SLES `0x2faf80`) asks for attack pattern *p* (1–30, `PlTeamAttack`
byte 0) as id `0x7000` + *p* − 1: record *p* − 1. So its 30 records are
the 30 attack patterns' diagrams, in the order `LS00`–`LS05`, `RS`,
`CT`, `CA`, `PO` ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)), and the
screen's list (`CPlayBookList::MakeList`, `0x2f9618`) shows the club's
choices from `PlTeamData +0x498c`/`+0x498f`, the bytes the match takes
your club's attack patterns from
([below](#how-a-team-uses-the-combinations)).

## The two `.BPB` files in numbers

All **empirical** (`python SRC/bpb.py info DAT/GAME`).

`PLAYBOOK.BPB` (65,112 bytes) holds 256 plays, 2,594 paths and 7,221
points, and its records end exactly at the end of the file. 196 plays
have 12 paths (10 have 3, 38 have 4 and 12 have 5). Every play has
exactly one path whose kind has high byte `0xfe`: the ball. In play 0 the
ball starts at (33.0, 51.5), at a corner flag of a 68 × 105 m pitch (goal
line at y = 52.5), and its route goes to path 1; paths 1–10 are runs into
the box and path 0 is the corner taker. So x runs across the pitch and y
along it, in metres from the centre spot. The other kinds are in the
table above. The point codes are 0, 1, 2, 3 and 20; they change along a
run (20, then 2, then 1 near its end), so they look like movement
styles. Of the 2,338 player paths, 2,210 have kind value 0 (bits 0–6;
the values run 0–6), and the flag (bit 7) is set on 73, all in
free-kick records (101–195).

`COMBINATION.BPB` (4,516 bytes) parses with the same layout: 30 records
of 4–5 paths, 528 points, a 0x1c-byte header, path kinds all 0 and no
ball route. It is read by the same `CPlayBookDataBase` code on the
tactics screen ([above](#which-play-is-which)).

## `COMBINATION2.CBB` and `.CSB`

`GAMEPRG.REL` loads `combination2.csb` into loader slot 5 and
`combination2.cbb` into slot 6 (`0x5120`, `0x5170`). The two files hold
540 combinations each. **Confirmed from the game code:**

| Address (`GAMEPRG.REL`) | What it shows |
|---|---|
| `0xc7e84` | the `.CBB` is a u32 count, then records that each start with their u16 size; the code keeps a pointer to each, like `makeBookTop` |
| `0xc77c4` | combination *n*'s script is block *n* of the `.CSB`, an `etc::PackData` ([`PLAYER_DIR.md`](PLAYER_DIR.md)); the block is PRS-compressed and `Press::Expand` unpacks it into a 0x800-byte buffer |
| `0xc5fc8`–`0xc610c` | the scripts' command set, built at `0x29fc90`: table 0 is the shared Base table, tables 1–3 are empty, and table 4 has 29 commands (argument counts at `0x274790`, callbacks at `0x249280`) |

**Empirical:** every `.CSB` block (type 17) unpacks as plain PRS into a
TBB holding one `SQB1` script ([`SQB_FORMAT.md`](SQB_FORMAT.md)), 160–960
bytes. 539 of the 540 decode with the combination set; script 382 has
three stray words after its `End`. The scripts wait in loops on
conditions (`Combi14`, `JumpIfZero`) and step through the move, so they
look like the timing of each combination. The 29 commands have no
symbols and are named `Combi0`–`Combi28`. `python SRC/sqb.py dis
"DAT/GAME/COMBINATION2.CSB#2"` prints one.

### `.CBB` records

**Confirmed** from `fb::CombinationSequencer`'s reader (`GAMEPRG.REL
0xc7a78`). Offsets in the header are bytes counted from the record +
the u16 at `+0x02`, which is 4 in every record:

| Offset | Type | What |
|---|---|---|
| `+0x00` | u16 | record size |
| `+0x02` | u16 | the base the offsets below count from (4) |
| `+0x04` | u8 | *n*, the number of slots |
| `+0x05`, `+0x06` | u8 | offsets of blocks A and B |
| `+0x07` + *i* | u8 | offset of slot *i*; slot 0 is block C |

| Block | Layout |
|---|---|
| A | u8 kind; kind 1 is followed by two u8 values |
| B | u8 kind; kind 2 is followed by one u8 value |
| C | u16, 2 pad bytes, 4 × u32, then 2 × u16 each × 10.0; when the first is non-zero and the second zero, the second becomes 1055.6 (`0xc7bc8`) |
| slot 1 … *n* − 1 | u8 type 0–7 (jump table `0x274a60`). Type 0: two u8, the second × 10. Types 1, 3, 4, 5: an area. Types 2 and 6: a u8, then an area. Type 7: three u8, the last × 10 |
| area (`0xc7f00`) | u8 shape, s8 x, s8 y, then for shape 0 an s8 radius, for others s8 x2, s8 y2; all × 10.0 |

`fb::COMBINATION::AreaPosition` (`0xc2cd8`) tests a point against an
area: shape 0 by distance against one value (a circle), others against
bounds (a box).

**Empirical**, over all 540 records (`python SRC/bpb.py info DAT/GAME`):
277 have 4 slots, 253 three and 10 two; the slot types are 2 (835
slots), 1 (474), 3 and 4 (18 each), 0 and 6 (one each), and 5 and 7
never appear. Only records 0–59 fill blocks A and B (A kind 0 or 1, B
kind 0 or 2, except record 18, which has A kind 1 and B kind 3); in the
other 480 both kinds are 3. The u32s of block C are non-zero in records
0–59 only. The bytes between fields are `0xcd`, `0xbb`, `0xaa` and `0x97`,
the fill patterns of uninitialised memory, so the records are C structs
written with their padding. The areas are mostly circles of radius 100
or 150 at offsets such as (±100, −50) and (0, 150).

`python SRC/bpb.py cbb DAT/GAME/COMBINATION2.CBB 0 3` prints records,
with each slot type's name.

### How a team uses the combinations

In a match each team holds 11 combinations. It tries them when a
team-mate receives the ball and about once a second in open play, and
starts one whose participants all find a player standing in the right
area. Eight are basic moves drawn at random from a fixed list for the
team's style, and up to three are the club's own attack patterns. The
details follow.

**Confirmed** from `GAMEPRG.REL`. Each team has a combination
controller (the team's `+0x1788`) holding 11 `fb::Combination` objects
of `0x15c` bytes at `+0x6c8`. `0xc1180` fills them from the team's
`Pwk::CTeamPlayerSetting`: combination *i* (0–10) is record
`0x14b8e0(set, i)`, the u32 at style record `+0x78` + set × `0x2c` +
*i* × 4, where the set (0–2) is the style record's `+8` and the style
record is one of three of `0x5b4` bytes (`0x14af00`), one per team
style. The setting's constructor (`0x14aaf0`) writes −1 to all 33.

**Which records a team gets.** At match setup `GAME_MODULE`
(`0x2370`) builds each team's three style records from its
`PlTeamData` (`0x14bf68`, once per team style *k*):

- **The set** (`0x14c368`): with *s* the style's Attack Speed (team
  style `+0x5d`, `formset.py` byte 1) and *t* its Attack Type (`+0x5e`,
  byte 2), the largest of *s*, *t* and 6 − *t* picks it: *t* set 1,
  *s* set 2, 6 − *t* set 0 (ties go to *t*, then to 6 − *t*). It is
  stored at style record `+8` (`0x14b3a0`, its only caller), so it is
  fixed for the match.
- **Slots 0–7 of each set** (`0x14c3f0`): 8 of 12 records, drawn by a
  Fisher-Yates shuffle with the game's seeded random numbers (`0x14c2a8`,
  `g_gameSeed`) from a fixed table per set (`GAMEPRG.REL` data):

  | Set | Table | Records |
  |---|---|---|
  | 0 | `0x28c7f0` | 3, 4, 6, 7, 8, 9, 12, 12, 14, 15, 16, 19 |
  | 1 | `0x28c820` | 22, 23, 28, 29, 30, 31, 32, 33, 36, 37, 38, 39 |
  | 2 | `0x28c850` | 40, 41, 46, 47, 49, 52, 53, 54, 55, 56, 58, 59 |

- **Slots 8–10** (the same in all three sets): up to three of the
  club's attack patterns, each pattern *p* (1–30) giving record
  `0x24a5e8`[*p* − 1] = 60 + 16 × (*p* − 1). A computer club
  (`PlGiTask::GetOperator`, SLES `0x211d38`, byte `+0x8a` + club of the
  match task, is 0; **confirmed**: `GAMEPRG.REL 0x73268` returns
  `GetOperator(club) != 0` and `0xba960` runs the computer's
  substitutions only when it is 0) draws its three at random from the
  five pattern slots at `PlTeamData +0x489f` (the slots training's
  combination A–E practices read,
  [`TRAINING_FORMAT.md`](TRAINING_FORMAT.md)), skipping empty ones.
  The repeat check (`0x14c718`, `0x14c268`) looks for *p* + 60 among
  set 2's records, but a stored pattern record is 60 + 16 × (*p* − 1),
  so it never catches a repeat: the only value both can take is 76,
  pattern 2's record, which rejects pattern 16 once pattern 2 is held.
  A club can get the same pattern twice or three times, and a club
  whose five slots were all empty would never end the loop (no club
  has that in the retail data). Your club, which a person controls,
  takes the first three non-zero entries found through the five bytes
  at `+0x498c` (each indexes 3-byte entries at `+0x498f`, whose first
  byte is the pattern); what fills those bytes isn't traced.

So the game can only load 65 of the 540 records: the 35 numbers in the
tables (record 12 twice) and 60, 76, …, 524, the first of each
pattern's 16. The other 15 of each 16 run the same script (identical
`.CSB` blocks) with slightly different areas and no distance limits,
and nothing loads them: `0xc2340`, the only caller of the `.CBB` reader,
takes its numbers only from these sets. Records 0–2, 5, 10, 11, 13, 17,
18, 20, 21, 24–27, 34, 35, 42–45, 48, 50, 51 and 57 aren't in any table.

Of those 475, only 49 differ from what loads (**empirical**, the
workflow of 2026-12-04 over `COMBINATION2.CBB` and `.CSB`):

- In each pattern, variants 2–15 are byte-identical `.CBB` copies of
  variant 1, with variant 0's script, except record 382 (pattern 21,
  variant 2), whose script runs past its end. So variant 1 (record
  60 + 16 × (*p* − 1) + 1, "the alternative") is the one distinct
  record per pattern. 29 of the 30 alternatives have no distance
  limits, 17 start from other zones (block C's mask), and ten have a
  fourth participant the script never orders (77, 109, 173, 205, 301,
  381, 477, 493, 509, 525).
- Patterns 17–19's alternatives (317, 333, 349) name 3 participants,
  but the shared script orders the third as participant 3, which
  `0xc3758` fills with player 0 and `Combi1` rejects: unsafe.
- Of the 25 basic records in no table, 0, 1 and 18 have block A kind 1,
  which never triggers. The other 22 have kind 0, no slot of type 0 or
  6, and scripts that decode.
- Of those 22, 11 can't play as designed (**confirmed** from the
  scripts and `GAMEPRG.REL`; the audit of 2026-12-05 compared each with
  the 65 records the game loads):
  - 2, 5, 10, 13 and 17 call `Combi3` presets whose entry at `0x249370`
    is empty (13, 17, 18, 21, 26, 35, 36, 37). `Combi3` then returns −1
    (`0xc3ed4`), a script error: 5, 10 and 17 fail at their first
    command, 2 and 13 after a run or a pass. The game's own record 14,
    which set 0 loads, calls empty preset 18 as its second command, so
    it most likely never plays either.
  - 24, 25 and 26 use preset 6, which returns −1 when participant 1's x
    is not between area 1's point and participant 0. No record the game
    loads uses preset 6.
  - 27 and 34 are moves on the −x wing whose last pass goes to preset 8,
    the outer +x wing: across the pitch, to a runner picked from the
    centre. 35, the +x mirror of 34, was seen to fail in the game: its
    second pass went into space about 150 units from its runner, and an
    opponent reached it first ([Tested in PCSX2](#tested-in-pcsx2)).
- The other 11 (11, 20, 21, 42–45, 48, 50, 51 and 57) send their runners
  to their own wing or the centre, as the game's records do. But **42–45,
  48, 50, 51 and 57 never call `Combi11`** (**empirical**, every script
  read), the command that hands a player back to his own play and waits
  until he has the ball. Every basic record and base pattern the game
  can start calls it for its receivers, but for 8, which ends in a kick
  (`Combi13`). These eight use `Combi14`, which waits for nothing.
  - In 42, 43, 48 and 51 participant 0 passes to participant 1, who is
    already running to the centre gap nearest his own goal (`Combi2`
    type 4, with no lower limit on its depth found). 48 and 51 then
    order him to pass on (`Combi6`, `Combi9`) without waiting for him to
    get the ball, and wait until that pass is made (`0xc5a08`,
    `0xc4dd8`); 42 and 43 end once the first pass is made. In 57 he runs
    to preset 3, another centre gap, and is ordered to pass on. In 50 he
    runs to the type 4 gap too, but the pass goes behind the line, to
    participant 2's run. In 44 and 45 he runs to a wing and the pass
    goes to the zone he started from.
  - A match on an LMASTER disc showed the combination cutscene with a
    blank name, and a ball holder who ran backwards for half the pitch,
    as Nexxus recalls just after he received a pass (Nexxus's report,
    2026-12-24). The record's number wasn't read. 48 and 51 fit best
    (**inferred**): if the receiver's own pass never happens, he would
    keep his last order, the run back. All eight now play from
    [repaired scripts](#the-repaired-combinations).
  - The blank name isn't explained. `0x14ccd8` gives no name below
    record 60, and all 30 pattern names have text (category 1, ids
    620–649), which points to a basic record. But the cutscene's own
    test (`0xad78`) refuses a record with no name, and basic records
    don't usually bring the cutscene up (Nexxus's report, 2026-12-24).
    The name is looked up again as it is drawn (`0x5e70`), from one
    number that either team's next combination overwrites (`0x29f410`),
    so a pattern may have opened the cutscene before a basic record took
    over (**inferred**).

`--mod pattern-variants` and `--mod basic-combinations` let the 27 safe
alternatives and those 11 basic records load, the eight above with
repaired scripts, and `--mod pattern-repeats` fixes the repeat check
([`LMASTER_MOD.md`](LMASTER_MOD.md#status); the two loaders are in
LMASTER lite since 2026-12-20).

**A first limit of 0 skips the distance check** (**confirmed**). The
loader `0xc7b6c`–`0xc7bd8` reads block C's two halfwords × 10 into the
record's `+0x2c` and `+0x30` and gives the second 1055.6 only when the
first is non-zero; `0xc2410` copies them to the combination object's
`+0x44` and `+0x48`, which the test before a start (`0xc1e88`, item 3
under [When a combination is tried](#how-a-team-uses-the-combinations))
reads only when the first is non-zero. Both limits are 0 in 211 of the
240 base pattern records the clubs play and in every alternative, so
for those the check never runs. (An earlier version of this doc said
nothing read the two fields: a search of Ghidra's output for `+ 0x44)`
missed the decompiler's array form, `param_2[0x11]`.)

**Which one runs.** No combination belongs to a ball holder. When the
controller is in its select state (`+0x6c4` = 2), `0xc1438` tests all
11 against the current ball holder (`0xc1e70`, the test below, which
returns the number of participants found), sorts the ones that pass by
record number × 10 + participants, highest first (comparator
`0xc31e8`), and goes down the list. A record below 60 is accepted
outright; a pattern record (60 or more) needs a roll (`0xc16a8`): a
random 0–99 (`0x1c5f00`, the seeded generator) below the ball holder's
match parameter for its kind:

| Records | Patterns | Parameter ([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#who-reads-each-parameter)) |
|---|---|---|
| 60–251 | 1–12 (`LS`, `RS`) | 73: attacks down wings |
| 252–347 | 13–18 (`CT`) | 74: attacks through middle |
| 348–443 | 19–24 (`CA`) | 72: counterattack |
| 444–539 | 25–30 (`PO`) | the average of 73 and 74 |

**Confirmed** (`0xc15a8` to `0xc1668`): for each candidate in turn,
`0xc1af0` first stores its entry at the controller's `+0x6c0` and the
record number of its combination object (entry `+0x80`, object `+0x4c`)
at the controller's `+0x0`, and `0xc7770` loads its script. Then comes
the roll. If the roll fails, `0xc6288` is called on `+0x15c8`. Either
way the candidate starts only when `+0x15e0` is non-zero; otherwise the
next one is tried. To start, `0xc1b08` gives each participant (up to 4
words at the entry, `0x20` apart, the player in the low 16 bits) its
order through `0xbefe0`, then sets the state to 4 (`0xc1958`). So the
club's attack patterns come first, and a basic combination runs when
none of them passes.

So `+0x6c4` = 4 while a combination runs, and `+0x0` is then its
record ([read from save states](#tested-in-pcsx2)). In any other state
`+0x0` is only the last candidate tried, which may have failed. The
clubs swap controllers at half-time, so until the next candidate is
tried a controller's `+0x0` can hold the other club's record.
[`combiwatch.py`](../SRC/combiwatch.py) reads all of this from a save
state or a running PCSX2: the controller fields it uses are in its
usage text.

`0xc2340` copies a record into its combination object:

| `.CBB` field | Object | Used by |
|---|---|---|
| record number | `+0x4c` | the sort and the roll (`+0x714` from the controller) |
| A kind | `+0x8` | the trigger, below |
| A's two values (kind 1) | `+0x28`, `+0x30` | no reader found (below) |
| B kind, and its value (kind 2) | `+0x20`, `+0x24` (`0xc2b90`/`0xc2b98`) | no reader found |
| C u16 | `+0x1c` | the zone mask, below |
| C's four u32 | `+0xc`–`+0x18` | no reader found |
| C's two limits | `+0x44`, `+0x48` | the distance test, below |
| slots 1 … *n* − 1 | pointers at `+0x34` | the participants, below |

The objects are `fb::CombinationWork` (vtable `0x253118`, `0xc0780`),
and the controller is `fb::Combination` (vtable `0x253100`, constructor
`0xc07d8`). **No reader found** for A's values, block B or C's words:
the parsed record lives in the sequencer object, whose global
(`0x249418`) is used only by its getter, create and destroy
(`0xc7d08`–`0xc7e00`), and `0xc2340` is the only caller of the reader
(`0xc7a78`) and of the getter outside them. The functions that take a
combination object afterwards read only `+0` (active), `+8`, `+0x1c`,
`+0x44`, `+0x48`, `+0x4c` and the slots (`0xc1438`, `0xc1e70`,
`0xc1248`, `0xc1fc8`, `0xc1af0`), and the script gets only the record
number (`0xc7770`). A search of the overlay for the fields at their
offsets inside the controller (`+0x6c8` + field) finds nothing. So they
are probably unused, though a reader through a pointer this search
misses can't be ruled out.

The object's constructor (`0xc06b0`) sets up three area objects of each
class: `fb::COMBINATION::AreaBallHolder` at `+0x50` (`0x14` bytes each),
`AreaPosition` at `+0x8c` (`0x2c` each) and `AreaNodeLine` at `+0x110`
(`0x18` each). A slot's type picks the class (`0xc2450`): type 0 an
`AreaBallHolder` (its first u8 to `+0xc`, its distance to `+0x10`),
types 1–6 an `AreaPosition` with the type at `+4` (a circle `0xc2c00`
or a box `0xc2c58`; type 2's u8 to `+0x10`, type 6's to `+0x14`), and
type 7 an `AreaNodeLine` (`0xc3168`).

**When a combination is tried.** The controller's `0xc0ea0` takes a
mode, which it keeps at `+0x15c4`. The team's ball-holder change
(`0xb93e8`, `match::MatchManager`) calls it with mode 0;
`fb::PhaseInPlay` (`0xf549c`) calls it with mode 3, which stores 3 only
on every 60th call (`+0x1604`). These are the only two stores of
`+0x15c4`. The test before a combination starts (`0xc1e88`) needs:

1. A kind equal to the mode. So kind 0 combinations are tried when a
   team-mate receives the ball, kind 3 ones about once a second in open
   play, and the four kind 1 records (0, 1, 4 and 18) **never start**.
2. Bit *z* of the C u16 set, where *z* is the zone of the ball holder
   (`+0x1600`, from `0xc2778`): 14 when the holder is more than 36.28
   from the centre line along the pitch, else row × 3 + column, with 4
   rows of 18.14 along the pitch (from −36.28 to +36.28, in the attacking
   direction) and 3 columns across it (the left quarter, the middle
   half, the right quarter). So `0x0480`, bits 7 and 10, is the middle
   of the two attacking rows.
3. If the first limit isn't 0: the team's line value (`+0x1608`) less
   the ball holder's y (`+0x15f4`) between the two limits.
4. A participant found for every slot.

**The participants.** Participant 0 is the player at the controller's
`+0x160c` (probably the ball holder).
For slot *k*, `0xc1fc8` tests each outfield player (1–10, the keeper
never) who isn't already a participant against the slot's area
(the area's test, vtable `+0xc`), sorts the ones inside, and makes the
first participant *k*. If any slot finds no one, the combination doesn't
start. `0xc1248` also gives each slot's area position, turned to the
team's attacking direction.

Where an `AreaPosition` sits, by type (`0xc2df0`, jump table
`0x274590`); x and y are the area's offsets:

| Type | Position | Records |
|---|---|---|
| 1 | x, and the team's line value + y | 474 slots |
| 2 | participant *u8*'s player + (x, y), turned to his team's direction | 835 |
| 3 | x − 328.66, line value + y | 18 |
| 4 | x + 328.66, line value + y | 18 |
| 5 | (x, y) as given | none |
| 6 | from `0xc3270` with the u8 and the team's side | 1 (record 1) |

The area's test (`0xc2cd8`) accepts types 1–5 only, and
`AreaBallHolder`'s test returns 0 (`0x2267a8`), so a type 0 or type 6
slot never finds a participant: records 1 (type 6) and 59 (type 0)
never start either. Type 7 appears in no record.

The controller's `+0x15f0` is the ball holder's position, turned to
the attacking direction (`0xc0bc4`), and `+0x1608` is a per-team value
the field information keeps at `+0x10400` + side × 4 (`0x3e4a8`), set
when the players are placed (`0xb7784`, from the last placed player's
y). It is the team's defensive line ([below](#the-defensive-line)).

**Empirical.** The match works in tenths of a metre: the zone bounds,
the 328.66 touchline offset (32.9 m) and the default second limit,
1055.6, which is a pitch length. So the `.CBB`'s ×10 values are
metres. Over the 540 records: A kind 3 in 480, 0 in 56, 1 in 4; the C
masks are mostly `0x400` (122), `0x240` (111), `0x900`, `0x480` and
`0x80`; 452 records have both limits 0 (no distance test) and 38 have
50 and 1055.6. The 240 base pattern records (even, 60 to 538) have 0 and 0 in 211,
150 and 1055.6 in 17, 100 and 1055.6 in 8 and 100 and 300 in 4; all
240 alternatives have 0 and 0.

### The combination commands

A combination's script moves up to three participants (0–2) through
`fb::RoleCombination`. **Confirmed:** each command's first argument is
where its result goes (`m3[0]` when it's dropped); its other arguments
start at the argument record's `+0x10`. A command returns 0 when done,
2 while it is waiting on a participant, and −1 on an error. The
participants' role objects have type `0x2f` (`fb::RoleCombination`).
Areas live in an array of 0x140-byte records (`0xc37f8`); a command that
makes one stores its index in the result, and the area's `+0x130` holds
the player sent there.

`fb::RoleCombination` keeps a pending mode at `+0x2c` (set by
`0x1296e0`) and the running one at `+0x30`; `0x128b98` switches on it
(jump table `0x27b890`):

| Mode | Handler | What it does |
|---|---|---|
| 0 | `0x128ff0` | pass to the player in the target area (`+0x180`) |
| 1 | – | nothing |
| 2 | `0x1292a0` | run to an area (`0x129748`, which takes the offsets at `+0x20`/`+0x24`) |
| 3 | `0x1293a8` | switch to the player's play at `+0x108` |
| 4 | `0x128fd0` | pass to another participant (`+0x184`) |
| 5 | `0x129128` | a kick at the target that `0x1049b8` picks (the set plays' helper; probably the shot) |
| 6 | `0x1291f0` | set the player's target (`+0x180`) |
| 7 | `0x128c80` | clear a flag in the player's `+0x1f0` |

Modes 0 and 4 build the kick with the set plays' pass builder
(`0x56f68`), which writes the kick kind at `+0x1a`. The pass type in
`+0x28` picks it (`0x128f68`): 0 a through pass (kind 1), 1 a short pass
(kind 0), 2 a long pass (kind 3), any other value a short pass. See
[the kick kinds](MATCH_PARAMETERS.md#the-kick-kinds).

The 29 commands (argument counts at `0x274790`, including the result):

| Command | Arguments after the result | What it does |
|---|---|---|
| `Combi0` | *p* | participant *p* runs to area 0 (mode 2) |
| `Combi1` | *p*, *a* | *p* runs to area *a* |
| `Combi27` | *p*, *x*, *y* | *p* runs to area 0, with offsets *x*, *y* |
| `Combi28` | *p*, *a*, *x*, *y* | *p* runs to area *a*, with offsets |
| `Combi2` | *t* | makes an area of type *t*, a zone chosen by channel and depth ([below](#combi2s-areas)) |
| `Combi3` | *n* | makes preset area *n* through the 42 entries at `0x249370` ([below](#combi3s-preset-areas)); entries 13–15, 17, 18, 21, 26 and 35–38 are empty, so those *n* do nothing |
| `Combi4` | *p*, *k* | *p* passes to area 0 with pass type *k* (mode 0) |
| `Combi5` | *p*, *a*, *k* | *p* passes to area *a* |
| `Combi6` | *p*, *x*, *k* | *p* passes to a point it builds from *x* |
| `Combi7` | *p*, *q*, *k* | *p* passes straight to participant *q* (mode 4) |
| `Combi9` | *p*, *q* | the same as `Combi7` (`0xc4fd0` calls it) |
| `Combi8` | *p* | mode 7 for *p* |
| `Combi10` | *p* | 0 if *p* is still a combination role, else −1 |
| `Combi11` | *p* | mode 3; waits until *p*'s player holds the ball (`*0x249058 +0xc`) |
| `Combi12` | *p* | mode 6, with a target from `0x36c78`; waits on `0x128da0` |
| `Combi13` | *p* | mode 5, the kick; waits until it's done (`+0x188`) |
| `Combi14` | *x* | stores 1 in the result |
| `Combi15` | *p* | stores 1 if *p*'s player holds the ball, else 0 |
| `Combi16` | *x* | makes participant *x*'s own zone the area (`0xc62a8`, which finds the zone of that participant's player) |
| `Combi17`–`Combi24` | – | each makes an area around participant 0 by `0xc6150` with a fixed direction: 5, 1, 3, 7, 4, 6, 2 and 8 in command order (below) |
| `Combi25` | *c* | stores 1 with a chance of *c* % (`fcEuroRand_Get0to1`, the game's seeded random numbers), else 0 |
| `Combi26` | *r*, *d* | makes an area *d* × 10 from area 0's point in direction *r* (`0xa5978`, the unit vectors at `0x26fbb0`: 1 forward, 3 and 7 across, 5 back, the even numbers between them). It then looks for a zone (`0xc63a8`) 10 further forward (20 for *d* 6–10, 30 above), then 50 beyond that, and keeps the plain point if neither has one |

**The directions of `Combi17`–`Combi24`** (**confirmed**): `0xc6188`
mirrors the value through `0x274870` (0, 5, 6, 7, 8, 1, 2, 3, 4) when
the team's side (`0xa9d58`) is 1, so value *d* and *d* + 4 are opposite
directions. `0xc7108` passes it to `0xa39d8`, which turns it into an
angle (`0xa3900`, jump table `0x26fa90`): 1 90°, 2 135°, 3 180°, 4 225°,
5 270°, 6 315°, 7 360°, 8 45°. It then goes through the zones of the
[zone network](#the-zone-network), takes those that share a player
corner with the participant's zone, and tests each one's direction
against that angle with a π/2 tolerance (`0x3fc90fdc`). So
`Combi17`–`Combi24` mark the neighbouring area of the pitch in one of
eight directions, at 270°, 90°, 180°, 0°, 225°, 315°, 135° and 45°.

**Which way is forward.** The angles are the usual ones, 0° along +x and
90° along +y (**confirmed**): the direction test takes `0x1c5ff0`(−dx,
dy) + 90°, and `0x1c5ff0` is atan2 of its two arguments in that order
(the swap and quadrant fixes at `0x1c603c`–`0x1c60c4`). Side 0 is the
one the code doesn't mirror, and in the side-0 frame a team attacks
toward +y (**empirical**: every corner in `PLAYBOOK.BPB` starts at the
+y end, play 0's ball at (33.0, 51.5), and the set plays mirror a path
only for the other side, `0xa5af8`). So:

| Command | Angle | Direction |
|---|---|---|
| `Combi18` | 90° | forward, toward the opponents' goal |
| `Combi24`, `Combi23` | 45°, 135° | forward and to either side |
| `Combi20`, `Combi19` | 0°, 180° | straight across, to either side |
| `Combi22`, `Combi21` | 315°, 225° | back and to either side |
| `Combi17` | 270° | back, toward the team's own goal |

Which of 0° and 180° is the left as the attacking team sees it isn't
checked.

### The repaired combinations

`--mod basic-combinations` gives eight basic records new scripts in
`COMBINATION2.CSB` (Nexxus's idea, 2026-12-24). Their records in the
`.CBB`, so their players, start zones and limits, are the game's own.
**Not seen in the game yet**
([`TESTING.md`](../TESTING.md#parameters)).

What was wrong (**empirical**, from the scripts, beside the 35 basic
records the game loads):

- All eight loop on `Combi14`, which always answers 1, where the game's
  own records call `Combi11`.
- 48's two late runs use `Combi0`, which goes to area 0, but their areas
  are made as areas 2 and 3. So both players run to the first gap. In
  half its plays nobody gets a last pass.
- 57's participant 2 runs to area 0 before the script has made one.
- 48, 51 and 57 leave out `Frame 0` and `Frame 1`, which every basic
  record the game loads has before its first order.

| Record | The move now | Modelled on |
|---|---|---|
| 42, 43 | two players come to the centre gap in front of the line; 1 gets the pass | 40, 41 |
| 44, 45 | 1 runs to the wing and the pass goes into the space he left, for 2 | its own idea, with `Combi11` |
| 48 | a one-two with 1, then a pass to 2 or 3 running down either wing, half the time each | 49 |
| 50, 51 | a pass to 1's feet in the centre, who plays 2 in behind the line | 30, 31 |
| 57 | a pass to 1, who gives it to 2 in the centre gap while 0 and 1 run in behind | its own idea, with `Combi11` |

57 is the least certain: it keeps presets 2, 3 and 4, which no record
the game loads uses. The scripts are `COMBI_REPAIRS` in `patch_disc.py`,
as text; `sqb.combi_script` turns them into bytes, and rebuilds all 539
of the game's scripts that decode byte for byte. Each fits its own
block, so the file keeps its size and no other script moves.

### `Combi2`'s areas

**Confirmed.** `Combi2` *t* picks one zone of the
[zone network](#the-zone-network) and makes it the area. Types 0–5 go
through `0xc5bc8` and `0xc6bf0` with a pair (*c*, *d*) from `0x2746f8`;
types 6 and 7 through `0xc5f30` and `0xc6a40`. Positions are first
turned to the attacking team's frame (`0xa5b40`, by side), and the
"line" is the opponents' defensive line ([below](#the-defensive-line)).

| *t* | Channel | Depth |
|---|---|---|
| 0 | wing *c* = 0 | in front of the opponents' line |
| 1 | wing *c* = 0 | behind it |
| 2 | wing *c* = 1 | in front |
| 3 | wing *c* = 1 | behind |
| 4 | centre | in front |
| 5 | centre | behind |
| 6 | the half with x ≤ 0 | any |
| 7 | the half with x ≥ 0 | any |

For types 0–5 the channel is the zone's x cut into four columns across
the pitch ((x + 328.66) × 0.00609, clamped to 0–3) and mapped through
`0x274898`: column 0 → 0, columns 1 and 2 → −1 (the centre), column 3 →
1; it must equal *c*. *d* = 0 keeps zones on the attackers' side of the
line, *d* = 1 zones beyond it. A zone must also pass the tests at
`0xc6c9c`–`0xc6d9c` (its byte `+8` is 1, and a check through `0xa23b0`
on the zone's corners), which aren't decoded. The candidates (up to 10)
are sorted by their y, smallest first (`qsort` with `0xc73b8`), and the
first is taken. Types 6 and 7 take every zone of their half and the one
with the smallest y. So each type gives the least advanced gap of its
part of the pitch.

Wing 1 is the +x wing of the attacking team's own frame and wing 0 the
−x wing (**empirical**: in Nexxus's 2026-12-05 states, record 35's
participant 1, picked at the +x touchline, ran to its wing-1 area at
+269 in side 1's mirrored frame; [Tested in PCSX2](#tested-in-pcsx2)).
Which of them is the attackers' left as they see it isn't known, as for
[the direction commands](#the-combination-commands).
`0x249270` would switch every search to another set of functions
(`0xc6f28`, `0xc71f0`, ...), but it is 0 in play and no code stores to
it.

### `Combi3`'s preset areas

**Confirmed.** Most presets run `Combi2`'s search (`0xc5bc8`) with
their own settings: the channel *c* (as above, or 2 for the whole
width, which skips the column test), the depth *d*, a scoring mode *m*
and a participant *p*. The mode decides which candidate comes first
(`0xc6fc8`, jump table `0x2748b0`; the candidates are sorted lowest
score first, in the attacking team's frame):

| Mode | Score |
|---|---|
| 0 | the zone's y: the least advanced first (what `Combi2` uses) |
| 1 | the zone's x: the one furthest to one side first |
| 2 | −x: the one furthest to the other side first |
| 3, 4 | −1000 for a zone whose centre has a greater x than participant *p* (`0xc7300`), so those come first |
| 5 | −1000 when the zone's backward neighbour (direction 5, `0xc6150`) is missing or past *p* in x, likewise |

| *n* | How the area is made |
|---|---|
| 0, 1 | centre, behind the line, the side of participant 0 with greater x first (modes 4 and 3) |
| 2 | any width, behind the line, past participant 1 first |
| 3 | centre, in front of the line, mode 5 with participant 2 |
| 4, 20 | any width, behind the line, past participant 2 first (modes 4 and 3) |
| 7 | wing *c* = 1, in front of the line, smallest x first |
| 8 | wing *c* = 1, in front of the line, largest x first |
| 9 | participant 1's zone, then its neighbour at 0°, or at 45° if there is none (`0xc67d0`) |
| 10 | the same at 180°, or at 135° |
| 11 | the same at 315° |
| 12 | the same at 225° |
| 5 | the zone next to area 2 in the first of the eight directions, in the order 90°, 135°, 180°, 225°, 270°, 315°, 0°, 45°, that has one (`0xc4088`, `0xc6150`). The loop measures a distance to participant 2's position (`0xc2848`) to keep the nearest, but from area 2's own centre each time (`0xc7150` is passed area 2, not the neighbour), so the first neighbour found wins |
| 6 | a new area at the point on the line from area 1's point (its `+0x120`) to participant 0 that has participant 1's x (`0xa62c0`: the fraction (x1 − xa) / (x0 − xa) must be 0–1, else −1 and no area), made by `0xc38f8` |
| 16 | of participant 2's zone's neighbours at 225°, 270° and 315° (table `0x274728`: 4, 5, 6), the one whose centre is nearest participant 2, within 52.8 m (`0xc5cf0`, `0xc6868`) |
| 19 | the same from participant 0's zone at 315°, 0° and 45° (`0x274738`: 6, 7, 8), nearest participant 1 |
| 30 | the same from participant 0's zone at 135° and 45° (`0x274748`: 2, 8), nearest participant 1 |
| 33 | the same from participant 0's zone in one direction, the value at the script context's `+0x1c` (nothing when it is 0), nearest participant 1 |
| 39 | centre, in front of the line, smallest x first (mode 1, participant 0; `0xc49e8`) |
| 40 | centre, in front of the line, largest x first (mode 2; `0xc4a10`) |
| 41 | participant 1's zone's neighbour at 270° (`0xc4a38`) |
| 22–25, 27–29, 31, 32, 34 | not decoded (of these, only 23 is in a script, one the game never loads) |

The angles are those of [the direction commands](#the-combination-commands):
90° forward, 0° and 180° across; the neighbour search `0xc6150` mirrors
the direction for side 1 as there. In the centre channel behind the line,
`0xc5bc8` also moves the area's point back by 0.9 along the attacking
direction (`0xc5c90`, `0x1321b8`). An area record (0x140 bytes) is a
zone's 0x120 bytes followed by a point at `+0x120` (`0xc3f60`). `Combi3`
(`0xc3e68`) indexes the table without a bound check; the scripts' values
stop at 41.

**Empirical** (`python SRC/sqb.py dis "DAT/GAME/COMBINATION2.CSB#<n>"`,
all 540 scripts): `Combi3` appears 92 times, with presets 39 and 40 32
times each and the others once to five times. Presets 5, 16 and 19 are
in no script, and 6 in five scripts that the game never loads. The 65
records the game can load use presets 1, 7, 8, 30, 33, 39, 40 and 41.

### The defensive line

The per-side value at the field information's `+0x10400` + side × 4
(`0x3e4a8`; the controller's `+0x1608`, the "line" of the slot tests
[above](#how-a-team-uses-the-combinations)) is that team's defensive
line. **Empirical**, from the mid-match save state: side 0's was −40.89
and its deepest outfield player stood at y −41.2; side 1's was 395.02
and its deepest outfield player at 395.1 (its keeper at 497.2). So it
is the y of the last defender, the offside line.

### The zone network

The areas the combinations make are zones of a mesh the match builds
over the players, not fixed parts of the pitch. It lives at match
`+0x102d0` (match = `*0x249058`): `+0` the number of zone slots, `+8` a
pointer to the slot array (a null slot is unused), and from `+0x20` a
list of extra points, 16 bytes each.

**Confirmed** (`0x130e38`, `0x1311e8`, the corner lookup `0xa3230`): a
zone is a 0x120-byte record:

| Offset | Type | What |
|---|---|---|
| `+0x00` | s8 | the zone's id |
| `+0x01` | s8 | number of corners |
| `+0x03` | s8 | number of triangles |
| `+0x14` | f32 | area, summed over its triangles (`0x130e38`) |
| `+0x30` | 4 × f32 | centre, the mean of its corners, recomputed when `+0x10` is clear (`0x1311e8`) |
| `+0x50` | s8 list | the corners, as vertex ids |
| `+0x5c` | 4 bytes each | the triangles: three vertex ids and a pad |

A vertex id *v* is a player or a fixed point (`0xa3230`). With *A* and
*B* the two teams' player counts (`*0x2490fc +0x8e8c`, ordered by
`+0x10c`), *v* < *A* is player *v* of the first team, *v* < *A* + *B*
player *v* − *A* of the second (position at match + team × 0x3c80 +
player × 0x580 + 0x40), and any higher *v* the network's extra point
*v* − *A* − *B*.

**Empirical**, read from a mid-match save state (England v England):
positions are in tenths of a metre, the first team's keeper stood near
its own goal at y −390 and the other's at +497 (so the unmirrored team
attacks toward +y, as [above](#the-combination-commands)), and the 8 extra
points were the pitch's corners and touchline points at x ±328.66,
y ±527.81. 15 of the 28 slots were in use, with 3 to 6 corners each; their
corners were all 11 players of one team, one of the other, and extra
points. So a zone is a gap between the players, mostly the opponents,
and the zones move as the players do. The centres in that state didn't
match their corners, so the network is rebuilt and its centres
recomputed during play; when isn't traced.

So script 0, `Combi3 8; Combi0 1; Combi3 13; Combi0 2; Combi12 0`, makes
preset area 8, sends participants 1 and 2 to area 0 (`Combi3 13` returns
−1 without doing anything), and sets participant 0's target. Whether
area 0 is the area just made (`0xc3878` stores it) wasn't checked. The
participants are the ones the record's slots found
([above](#how-a-team-uses-the-combinations)).

## Tested in PCSX2

Nexxus's report, 2026-12-04: four save states of two career matches on
an LMASTER max disc (0.7.0), Union Berlin (Nexxus's club, team 1)
away to the rival (team 2) in states 1 and 2 and at home to team 120 in
states 3 and 4. State 1 was saved while a combination ran; the others
show other match bugs (`TODO.md`). Each team's controller was found
from its vtable word (`0x253108` + the overlay's base, at `+0x161c`)
and from the team object's `+0x1788`, and read as
[above](#how-a-team-uses-the-combinations):

| State | Side 0 | Side 1 |
|---|---|---|
| 1 | rival, idle (state 1), last tried basic record 14 | Union Berlin, **running record 300** (state 4, mode 3), participants 4, 9 and 7 |
| 2 | Union Berlin, idle, last tried record 284 | rival, idle; `+0x0` still holds 380, Union Berlin's record from before half-time |
| 3, 4 | Union Berlin, idle, last tried record 29 | team 120, idle, last tried record 12 |

- **The running combination shows in memory.** In state 1, Nexxus saw
  a combination play out, and Union Berlin's controller held record
  300 (attack pattern 16, a `CT` pattern through the middle) in state 4,
  with three participants. So a state, or a live read over PINE, can
  tell which combination runs: controller `+0x0` and `+0x6c4`.
- **Each team's 11 records** were as the setup above gives: 8 basic
  records of one set and three pattern records. Union Berlin got set 1
  in both matches (a new shuffle each match, its patterns 300, 284 and
  380 both times), the rival set 0.
- **The repeat check's bug, seen in a match.** Team 120's three
  pattern slots all hold record 412 (pattern 23, `CA04`): the check that
  should stop a pattern being drawn twice never catches one.
- **The team pointers.** The match engine G holds two team pointers at
  `G + 0xa7f8` and `G + 0xa820` (**empirical**), in club order, not by
  side: the first is the home club's team in all four states (side 0
  in states 1, 3 and 4, side 1 in state 2). Static copies at
  `0x59ad04` and `0x59c404` matched in the first match and were 0 in
  the second. A team's side is `[[team] + 0xc]` (**confirmed**:
  `0xa9d58`, which `0xc1634` calls on the controller's `+0x15bc`, the
  team the constructor `0xc07d8` stores there); it agreed with the
  slot in all four states. A participant word carries the side in bit
  16 too.
- **What each player is doing** (**empirical**, state 3, checked on all
  22 players). Each player has one object of every play class, built
  with its slot id (`0xf7a80`, `0x104830`, `0x92560`–`0x9267c`), its
  vtable word at `+0x44`. The `fb::PlayerAI` objects sit `0x4240` apart,
  Union Berlin's 11 first. The word 0x14 bytes after a PlayerAI's
  vtable word points at the play it runs: in state 3 two keepers in
  `PlayGoalKeep`, 16 players in `PlayRunToPoint`, one in
  `PlayBallCarrierMark`, one in `PlayMarkAssist`, one in
  `PlayRunOnPath`, and team 120's player 9 in `PlayPass`. The words at
  0x24 and 0x34 after it point at roles for some players
  (`RoleMarker`, `RoleMarkAssist`, `RoleSupporter`, `RoleDribbleCover`,
  `RoleFreeRunner`, 8 bytes in). State 3 was saved after the backwards
  run: Union Berlin's last ball holder was its player 9, deep in the
  attacking half on the right wing (zone 14, x 320.8), and team 120 had
  the ball. Both teams' `RoleBallCarrier` (static, `0x5979a0` and
  `0x5990a0`) share one `IntentionSet_WithBall` and held no carrier
  (−1 at `+0x30`), so the run's decision was no longer in memory.
- **The sides swap between the halves** (**empirical**). In state 2,
  later in the same match as state 1, the controller and players that
  were the rival's hold Union Berlin's records (the same shuffle,
  patterns 300, 284 and 380), and Union Berlin's participants carry
  side 0. So "side 0" and the first 11 players follow the slot, not the
  club: tell the clubs apart by their records or team id.
- **State 2, the wrong receiver.** Union Berlin's player 9 runs
  `PlayPass` (object `0x1ca0370`, `0x80` bytes, vtable word at `+0x44`;
  his `PlayRWTB` follows it) and was the last ball holder, in zone 7
  near the centre. The other 20 outfield players run `PlayRunToPoint`
  or mark. So the state holds the pass as it is made.
  - The pass is stored as a `0x30`-byte kick record at the play's
    `+0x50` (copied there by `GAMEPRG.REL 0xf8f00`). Its points are
    16-bit integers in units of 1/25.6 (**confirmed**: the pass builder
    `GAMEPRG.REL 0x56f68` multiplies by 25.6 and rounds before each
    `sh`, and the pass intention at `GAMEPRG.REL 0xdb60c` reads `+0xc`
    to `+0x10` and `+6` to `+0xa` back, times 0.0390625).
  - **The players' positions** are in a table of 22 records of `0x580`
    bytes at [`GAMEPRG.REL 0x249058`], record = `+0x30 + side × 0x3c80
    + index × 0x580` (**confirmed**: `GAMEPRG.REL 0xd2b80`, which the
    pass scorer `DecisionFactorPass_ReceiverPosition` calls, and the
    pass builder at `GAMEPRG.REL 0x56f68` both index it so). A pass
    intention names its receiver at `+0x240` as side << 16 | index
    (**confirmed**, `0xd2b80` splits it so). In each record
    (**empirical**, state 2): `+4` the index, `+8` the facing in
    radians, `+0x10` and `+0x14` the position (x across the pitch, y
    along it), `+0x20` and `+0x24` the facing as (−sin, cos)
    ([`RAM_MATCH.md`](RAM_MATCH.md#facing)). The
    goalkeepers stand at y −410 and +476, so y runs goal to goal. The
    table's header holds 9 at `+0xc` and `+0x10`, the passer's index:
    the holder and the last player to kick, and `+0x14` names the
    pass's receiver
    ([`RAM_MATCH.md`](RAM_MATCH.md#the-ball-and-the-pitch)).
  - The record's `+0xc` to `+0x10` is where the ball was struck:
    (12.34, 62.93, 0), 9 units from the passer at (3.05, 61.56). The
    passer's object (the play's owner at `+8`, `0x1ca0250`) holds the
    same point as floats at `+0x60`. `+6` to `+0xa` is the target:
    (213.0, 157.4, 1.09), out on the right wing (**empirical**, this
    state only).
  - **The receiver was side 0's player at index 5** (Union Berlin, who
    hold side 0 in this half), at (214.9, 138.3): the only player near
    the target, 19 units short of it in the direction Union attack. So
    the pass was a long ball from the centre circle out to the right
    wing, played ahead of him. Union's left side had players at index
    4 (−190.0, 11.2) and 8 (−141.0, 208.6). Which player Nexxus
    expected is not recorded.
  - **How the receiver is picked** (**confirmed**, from a workflow of
    10 readers on 2026-12-04, each finding checked by two more and the
    one that held checked again by hand). The ball carrier's role,
    `RoleBallCarrier` method `0x11aed8`, loops over its own side's
    players only (side from `0xa9d58`, the slot), skips the passer,
    keeps those within a distance band, and sorts each by the angle of
    (candidate − passer): under 60° a front pass, 60° to 120° a square
    or side pass, 120° or more a back pass. Positions are first put in
    the side's own frame (`0xa5b40` and `0x35ad0` negate x and y for
    side 1), so a slot keeps its direction: side 0 always attacks +y.
    The half-time swap moves the clubs between the slots, not the
    direction. A switch of play (`IntentionSideChangePass`) is offered
    only when the passer and the candidate both stand more than 115.03
    from the centre line on opposite wings (`0x11b724`, `0x11b88c`), and
    `0xe08b0` drops it when they are 250 or less apart.
    `IntentionSet_WithBall` method `0xf2a48` stores the receiver at
    `+0x240`. In state
    2 the passer stood at x 3.05 and the receiver 225 away, so this was
    not a switch-of-play intention.
  - **A side 1 bug in the through ball** (**confirmed**). When
    `IntentionFrontPass` (`0xdfc3c` to `0xdfc48`) and
    `IntentionKillerPass` (`0xdd248`, `0xdd580`, `0xdd888`) choose a
    kick from the candidates, they look for the first whose target y
    lies beyond the defenders' line (`match +0x10410`, world
    coordinates). For side 1 they negate the line but not the target y,
    while their own validity checks (`0xdf268` to `0xdf280`) negate
    both. So a side 1 passer only accepts a kick aimed back toward his
    own goal; in practice none matches, and the pass keeps the default
    kick record (from `0x33d98`) instead of a ball in behind the
    defence. The receiver id is not changed, but the front and killer
    passes of whichever club holds slot 1 (one half of every match) are
    scored on the wrong kick, which can tip the choice to another pass
    or receiver (**inferred**). State 2's passer was side 0, so this
    did not touch that pass.
  - The play's own `+0xc` is not a receiver. The pass intention clears
    it right after it stores the kick (`GAMEPRG.REL 0xdb6fc`), and
    `0xf8d70` copies it from the play being replaced, so it counts up
    from the kick (10 in `PlayPass`, 9 in `PlayRWTB`): most likely
    frames (**empirical**).
- Nexxus's report: since the LMASTER build, combinations run much more
  often, and where players used to turn and run backwards they now
  often run a combination instead. Whether a switch causes it is not
  checked. Nexxus's states of 2026-12-05 (a backwards run and two
  throw-ins out of play) are read in
  [`MATCH_AI.md`](MATCH_AI.md#tested-in-pcsx2).
- **The combination candidates in a match** (Nexxus's report,
  2026-12-05). A career match on `LMAST-test-alltests.iso`, LMASTER max
  with `pattern-variants`, `basic-combinations` and `dribble-touchline`,
  your club (team 1) at home to team 112, watched over PINE with
  `combiwatch.py`. Match setup did not hang, at kick-off or at
  half-time. At 2:41 the computer club held patterns 220, 236 and 269
  (269 is pattern 14's alternative) and basic records 2, 5, 10 and 13
  from outside the retail tables; your club held 284, 300 and 380, all
  base moves, as intended, and basic records 21, 26 and 34. After
  half-time the computer club held 236, 268 and 428 and basic records
  2, 11 and 13. Nine combinations started: records 11 (computer, at
  8:55, 23:34 and 45:35), 34 (yours, 84:59) and 21 (yours, 87:23),
  none of which the retail game loads, and 284, 22 (twice) and 6.
  Nexxus watched each of the five: all looked like normal play. No
  alternative pattern started, so whether one plays sensibly is still
  open.
  - A second match on the same disc (2026-12-05, team 114): two states,
    52:37 and 52:45, while your club ran record 35 (participants 5, 9
    and 4). Player 9 ran behind the line on the +x wing (world x −269,
    so +269 in side 1's mirrored frame: Combi2's wing 1 is the
    attacking team's +x wing, **empirical**) and took player 5's ball;
    his pass back to preset 7's area then rolled to rest about 147
    updates' run from player 4, picked from the centre 300 units behind
    the line, while team 114's player 7 could reach it in about 36.
    Nexxus called it a problem with the selection. Record 35 and the
    records with like faults are out of `basic-combinations` since.
  - At 2:41 the computer club's controller did not hold record 11, yet
    it started record 11 at 8:55, in the same set (0). Most likely the
    club changed team style: each of its three style records draws its
    own 8 basic records, and the controller is refilled from the new
    one (**inferred**, not traced).
- **The combinations in lite** (Nexxus's report, 2026-12-20). A career
  match on `LMAST-test-omnibus2.iso` (LMASTER max, built after the two
  switches joined lite), your club (team 1) at home to team 120,
  watched over PINE with `combiwatch.py`. Setup did not hang. At
  kick-off team 120 held only alternatives, 77, 397 and 413 (patterns
  2, 22 and 23), and basic record 11 from outside the retail tables;
  after half-time 61, 77 and 413, and only retail basic records. Your
  club held 252, 284 and 332, all base moves, and basic record 21.
  Twelve combinations started: yours 284 (three times), 252, 29
  (twice), 28 and 21 (at 79:52), and team 120's basic records 6, 3, 8
  (twice) and 12. Record 21 played normally (Nexxus watched it). Team
  120 started no attack pattern in the whole match, so no alternative
  has been seen yet: a pattern needs the ball holder's roll under his
  match parameter, which this club seldom passed.
  - A second match the same night, in VS mode with both sides on the
    computer: Liverpool (team 12) against AC Milan (team 123), the two
    clubs whose players' database levels give the highest pattern
    parameters (Liverpool's mean of parameters 72 to 74 is 78.5,
    team 120's 66.9). VS mode draws the alternatives: at kick-off
    Liverpool held 61, 141 and 396 and Milan 316, 445 and 509; after
    half-time Liverpool held 60, 205 and 525. Nineteen combinations
    started, every one a basic record (11 five times, 12 four, 3 three,
    15 and 9 once each); neither club started an attack pattern, base
    or alternative, in the whole match. The second leg (Milan at
    home, holding 316, 477 and 508; Liverpool 61, 140 and 525) went
    the same way: five basic records, all Milan's, and no pattern.
    Across those four matches no computer club started an attack
    pattern, while your club started 284 and 252 (base moves).
  - A fifth match the same night (Nexxus's report), a career match on
    the same disc: Mainz (team 101) at home to your club. At kick-off
    Mainz held 332 (CT05), 477 and 525 (PO02 and PO05, variant 1) and
    basic record 11; your club 76 (LS01), 236 (RS05), 332 and basic
    record 20. Ten combinations started. Mainz: 11 twice (2:03, 13:18),
    12 three times, 6 and 7 once each, and at 86:27 record 476, pattern
    27 PO02, variant 0 (participants 4, 5 and 6). Your club: 29 and 22.
    So a computer club does start an attack pattern: the first seen in
    five matches. It was the base move, though Mainz held PO02's
    variant 1 at kick-off. Whether the half-time refill drew the base
    move, or a variant falls back to its base, isn't known: the held
    records weren't read after half-time. Records 7 and 12 started
    without being held at kick-off, as record 11 did on 2026-12-05 (a
    change of team style refills the controller, **inferred**).
  - A sixth, the same night: your club at home to team 96, which held
    316 (CT04) and the alternatives 413 and 509 in both halves. Four
    combinations, all basic: team 96's 11 three times (40:17, 59:26,
    73:13, 78:13) and your club's 22. No pattern.
  - **So patterns are rare for every club, not blocked for the
    computer.** The match parameters agree: read over PINE at that
    match's kick-off (the base bytes `GAMEPRG.REL 0x9bdb8` reads for
    parameters 72 to 74, at match data `+0x1c0` + side × `0x238c` +
    player × `0x16c`), your club's players were mostly 44 to 61 and
    team 96's 40 to 58, with no match modifier, so a try passes the
    roll about half the time for either. Most tries must fail the test
    before the roll (`0xc1e88`): an attack pattern accepts the ball
    holder in only 1.66 of the 12 pitch zones on average (88 base
    patterns accept one zone, 145 two and 7 three), nearly all in the
    two attacking rows (zones 6 to 11), against 2.29 zones over the
    whole pitch for the basic records in the sets; and every slot needs
    a player. Which of the two stops most tries isn't measured; since
    the night's last match `combiwatch.py watch` counts each club's
    tries and those that got to the roll, and `--mod force-patterns`
    (a test tool, [`LMASTER_MOD.md`](LMASTER_MOD.md#test-tools)) tries
    patterns ten times as often and without the roll.
  - **The first alternative seen** (Nexxus's report, 2026-12-20), on
    `LMAST-test-patterns.iso` (max with `force-patterns`): team 92 at
    home to your club. Team 92 started **141**, pattern 6 LS05's
    alternative, at 2:04 (players 8, 7 and 5), and it played as the
    game's own moves do ("all works"). It also started basic records 12
    and 11 (twice), and at 90:00 record 156, pattern 7 RS00's base
    move, though after half-time it held 157, that pattern's
    alternative; your club started basic record 28. Mainz's 476 at
    86:27 was the same case: the base move of a pattern whose
    alternative the club held. Both came late in the match, when the
    computer changes its team style, and each style record draws its
    own patterns (a refill from another style, **inferred**: the held
    records weren't read again before the start).
  - **The zone and slot test is what holds patterns back.** In that
    match `combiwatch.py watch` counted each club's pattern tries and
    those whose candidate passed the test before the roll (`0xc1e88`):
    your club 590 tries over the match and none passed, team 92 494
    and 2 passed, and both of those started (no roll on this disc).
    So the try's rate and the roll matter little next to the test: the
    ball holder must stand in one of the few zones a pattern accepts,
    with a player found for every slot, at the moment of a try.
  - **With the zone check skipped for patterns** (`force-patterns`
    rebuilt the same night; Nexxus's report): the same fixture, team 92
    at home to your club. Patterns started 18 times, against 2 the
    match before: your club's 76 (LS01) nine times and 332 (CT05) once,
    and team 92's **141** once and **157**, pattern 7 RS00's
    alternative, seven times. Team 92 didn't hold 157 at kick-off
    (it held 141, 156 and 412) but did by 14:51. 157 "looked right",
    as 141 did again. Of about 550 tries 18 started, so the slot test
    still turns most down even without the zone. And the zones matter:
    a flank pattern (LS or RS) started outside its zones kicks the ball
    out of play, since its areas are set for the wing it was made for
    (Nexxus's report). So a change that makes patterns more common must
    keep each flank pattern in its own wing's column.
- **Side 1's through balls.** Nexxus's report, 2026-12-11: `--mod through-balls`
  works on LMASTER 0.8.0, where every edition has it
  ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

- **Wider start zones, tried and taken out.** Until 2026-12-24 `--mod
  more-patterns` also let 152 of the 480 patterns start one row behind
  their own zones, on the same wing. In play that upset the real
  combinations (Nexxus's report, 2026-12-24), so the patterns have the
  game's own zones again. The likely reason (**inferred**): a pattern's
  areas are set for the zones it was made for, along the pitch as well
  as across it.

## Still unknown

- The header's `+0x10`, `+0x14` and `+0x1c`, the flags, and the
  starting-positions block's `+0x02` bytes.
- Which gait (walk, jog, run, sprint) each of the move order kinds 1,
  2, 4 and 8 is: they are player states `0x2a`, `0x2b`, `0x29` and
  `0x27` with their own animations, but the animations have no names.
  Why `COMBINATION.BPB` uses code 3, which orders nothing, and whether
  anything reads the ball's point codes. Whose position a flagged path
  is drawn from.
- What the kicker roles' yes/no at vtable `+0x40` decides (`0x117bfc`,
  `0x1181c4`), what the second word the free-kick and receiver passes
  give the pass builder (`+0x9c`) does, and how the three receiver
  handlers (`0x108650`, `0x108728`, `0x108858`) differ.
- Whether the corner records' ten groups of ten (a play id's `id >> 8`)
  meant anything to the developers beyond loose themes, and what records
  196–255 (kind 3, roles 249–253) were for.
- `TACTICS_PLAYBOOK_EDIT.TBB` (180 rows of 4 bytes, a six-value cycle
  repeated 30 times; stored in `CTacticsLoader +0x40c`, where no reader
  was found: [`GAME_DIR.md`](GAME_DIR.md#tactics_playbook_edittbb)).
  Whether anything reads it is open.
- Whether anything reads A's two values, block B and C's four u32
  through a pointer the search missed (no reader found).
- What fills `PlTeamData +0x498c`/`+0x498f` (the attack patterns of
  your club in a match), and what `+0x15e0` and `0xc6288` do when a
  candidate is tried.
- Whether the eight [repaired
  combinations](#the-repaired-combinations) play as meant, 57 above all.
- Whether the 27 alternatives and basic records 11, 20 and 21 that
  `pattern-variants` and `basic-combinations` load play sensibly. Seen
  so far: basic records 11 and 21 and alternatives 141 and 157 looked
  right, and more of these records come up in play (Nexxus's report,
  2026-12-24, without their numbers). 20 and the other 25 alternatives
  aren't identified in a match yet
  ([`TESTING.md`](../TESTING.md#parameters)). Also what the
  combination controller does after a script error.
- Which record ran in the match with the blank cutscene name, what kept
  its ball holder running back, and how the cutscene came up without a
  name ([above](#how-a-team-uses-the-combinations)). A save state taken
  while the cutscene shows would give the record (`combiwatch.py`).
- Whether a team style change refills the combination controller from
  that style's record, with its own draw of 8 basic records (the likely
  reason a computer club started a record its controller did not hold
  earlier in the half; [Tested in PCSX2](#tested-in-pcsx2)).
- Slot type 6's position (`0xc3270`).
- What builds the [zone network](#the-zone-network) and when, which
  players it takes (one team's 11 and one of the other's in the state
  read), what a zone's byte `+8` and the `0xa23b0` test in `Combi2`'s
  search mean, `Combi3`'s presets 22–25, 27–29, 31, 32 and 34 (none
  in a loadable script), and what sets the direction preset 33 reads
  (the script context's `+0x1c`).
- Which side (left or right)
  `Combi19` and `Combi20` mark, what `Combi12`'s target and
  mode 7's flag are, and the plays at the player's `+0xfc`, `+0x100`
  and `+0x108` that modes 2 and 3 switch to.

## Checking the claims

`info` prints one line per file: the record, path and point counts, the
header size and the point codes of the players' paths for the `.BPB`
files, and the record count, record sizes and slot-type counts for the
`.CBB`. Any record that breaks the layout gets a `!!`. The counts above
come from that output.

```bash
python SRC/bpb.py info DAT/GAME
python SRC/bpb.py dump DAT/GAME/PLAYBOOK.BPB 0
python SRC/bpb.py cbb DAT/GAME/COMBINATION2.CBB 0 3
python SRC/sqb.py dis "DAT/GAME/COMBINATION2.CSB#2"
python SRC/sles_disasm.py ISO/SLES_541.51 dis GetPLAYBOOK__Q33Pwk12PlayBookData makeBookTop SplitID
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xc7a78 60 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xc15a8 50 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xc7b60 32 --sles ISO/SLES_541.51   # the two limits
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xc2410 8 --sles ISO/SLES_541.51    # copied to +0x44, +0x48
python SRC/bpb.py cbb DAT/GAME/COMBINATION2.CBB 60 539
```

`combiwatch.py` reads each team's combination controller from a save
state's EE memory (`eeMemory.bin`, or the `.p2s` itself) or, as
`pine`, from a running PCSX2. `watch` prints each combination as it
starts and a tally per club at the end. `selftest` checks its reads on
a built memory image.

```bash
python SRC/combiwatch.py show eeMemory.bin
python SRC/combiwatch.py watch pine
python SRC/combiwatch.py selftest
```
