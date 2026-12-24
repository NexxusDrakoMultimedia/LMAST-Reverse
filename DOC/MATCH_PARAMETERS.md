<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The match engine: player parameters, kick kinds and tendencies

Before a match, the match overlay `GAMEPRG.REL` turns each player's
database record ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) into a record
of its own: about 140 match parameters, read by the AI classes that
decide how he plays. This doc covers how those parameters are built,
which classes read each one, the kick kinds, the tendencies (how
readily a player picks each kind of play, and the press and carry
they set), the computer's substitutions and how long a match lasts. What the ball carrier
does with them is in [`MATCH_AI.md`](MATCH_AI.md), and the play books
are in [`BPB_FORMAT.md`](BPB_FORMAT.md).

No tool writes the match parameters: `pbdata.py` edits the database
fields they come from, and LMASTER switches (`press-tendency`,
`computer-subs`, `long-matches`) change the code that reads them
([`LMASTER_MOD.md`](LMASTER_MOD.md)). All addresses are `GAMEPRG.REL`
image offsets (PAL) unless they name another file.

## The match engine's player parameters

Before a match, `GAMEPRG.REL 0x143908`–`0x143968` builds a 0x108-byte
record for each of a team's 25 players (team `+0x20` + 0x108 × slot).
`0x1435a8` and the helpers it calls fill a byte array at record `+0x37`:
parameter *k* is record `+0x37 + k`. `0x146480` reads parameter *k* and
returns 0 for a value of 100 or more. A record field `+n` sits at
`PlPinfo +n+0x198`, and ability *a* at `PlPinfo +0xa + 6a` (a halfword; the
conversions add 15 to it).

**Confirmed** from the code below. Three tables of 16-byte rows
`{s32 parameter, s32 ability or −1, u32 add, s32 max}` turn abilities
into parameters (ability + add, then clamped to max), and the rest is
written directly:

| Parameters | Source | Address |
|---|---|---|
| 13 | ability 23 (stamina) + 15 | `0x1435c0` |
| 26–42, 46–57 | abilities 0–25 + 15, in order, except: 32 and 33 both ability 6, 41 ability 22, 42 ability 14, 54 ability 25 | table `0x28bd08`, `0x142ee0` |
| 43, 44, 45 | 0.7 × ability 14 (placekick) + 0.3 × ability 5 (long pass) + 15 | `0x142f60` |
| 58 | 7 − `injury_res` (`+0x4e`) | `0x142fd0` |
| 59 | `weak_foot` (`+0x51`) / 2 | `0x142fdc` |
| 60 | `recovery` (`+0x4f`) | `0x142fe8` |
| 61, 67–70 | abilities 26, 28–31 + 15 | table `0x28bf38`, `0x143038` |
| 62 | (15 − `foul_avoid` (`+0x50`)) / 2 | `0x1430c0` |
| 63 | `professionalism` (`+0x3f`) / 2 | `0x143100` |
| 64 | `pressure` (`+0x40`) / 2 | `0x14310c` |
| 65, 66 | ability 32 (concentration) / 14, ability 27 (nerve) / 14 | `0x143118` |
| 71 | 1 if `professionalism` ≥ 3 | `0x143138` |
| 72, 75, 76 | abilities 53, 58, 57 + 15 | table `0x28bf38` |
| 73 | 0.7 × ability 55 + 0.3 × ability 54 + 15 | `0x143148` |
| 74 | 0.7 × ability 56 + 0.3 × ability 54 + 15 | `0x143180` |
| 77 | `PlPinfo +0x294` (clamped to 25) | `0x1431c4` |
| 78–89 | 0.7 × an aptitude + 0.3 × a system fit (ability 45 + the third argument; `0x1435a8` passes 4, the 4-4-2) + 15. The aptitudes, in parameter order: 33 GK, 35 CB, 34 SB, 36 WB, 37 DM, 39 OM, 38 SM, the larger of 40 WG and 41 FW, 40 WG, 42 centre, 43 left side, 44 right side | table `0x28c048`, `0x143228` |
| 90–111 | 99 for the play style held in `PlPinfo +0x278` (compared with 1–22; presumably the style the player plays), 0 for the others | `0x1433e8` |
| 112–127 | skill bits 0–15 (`plPinfo_IsSkill`), 0 or 1 | `0x143430` |
| 128–138 | the 11 `tendency` values (`+0x66`), a value of 5 or more becomes 4 | `0x143490` |
| 139 | `ball_touch` (`+0x55`), 3 becomes 2 | `0x1434d8` |
| 140 | `dribble_style` (`+0x56`), 4 or more becomes 2 | `0x1434f8` |
| 141–149 | 1 if ability 1 (dribble skill) is at least 0x50 | `0x143518` |
| 153–155, 159–162 | the kit style: `boots`, `gloves`, `gk_cap`, `wristband`, `gk_gloves`, `gk_pants`, `sleeves` | `0x143558` |

Parameters 150–152 and 156–158 are set to 0. Abilities 59–63 (the attack
patterns) and 45–52 (the system fits, except through 78–89) are not
copied. Neither are `tone`, `loyalty`, `star`, `explodetype`, `moti_type`,
`cond_type`, `potential`, `growth`, `travel`, `policy`, `adapt` and
`intelligence`; those are only used outside the match.

The team-combo bonuses (`pwkPCombo_Add`) reach the match through
parameters 128–138.

```bash
python SRC/pbdata.py show DAT/PARAM/PBDATA_EU.PAC 4408     # Beckham: every field by name
python SRC/snr2.py dis ISO/DLL/DEBUGPRG.REL 0x5ad0 400 --sles ISO/SLES_541.51
```

## Where the match reads the parameters

**Confirmed from the code** (`GAMEPRG.REL`):

| Address | What it shows |
|---|---|
| `0x97b28` | copies the 163 parameters (record `+0x37` on) to `+0x4` of the match's per-player object. `+0xa7` holds a modifier for each, cleared by `0x97af8` and changed by `0x97aa8` |
| `0x9bdb8` | the getter the match uses: base (`+0x4` + *k*) plus modifier (`+0xa7` + *k*), plus situation bonuses for some parameters, clamped to 0–99. It has 240 calls, nearly all with a constant *k* |
| `0xa84a0` | at match start, copies a tuning table of 1,951 8-byte entries (`u32` kind × 2²⁴ + index, then the value) from `0x270000` to the buffer at `*0x249194`. `0xa8578` returns entry *n*'s value |

The record's own getter `0x146480` (above) is only used by its 13 calls
in `0x146530`–`0x146c00`, where `0x146560` picks a player's best play
style from parameters `0x5a` + *n*. Every parameter from 26 to 140 except
61, 64, 113 and 139 is read through `0x9bdb8`
([below](#who-reads-each-parameter)). Parameter 139, the ball touch, has
no reader.

```bash
python SRC/snr2.py xref ISO/DLL/GAMEPRG.REL 0x9bdb8           # the 240 calls
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x9bdb8 120 --sles ISO/SLES_541.51
```

## Who reads each parameter

`python SRC/snr2.py callers ISO/DLL/GAMEPRG.REL 0x9bdb8 fb` lists the 240
calls with the parameter each passes (236 pass a constant) and the
`fb::` class whose code makes the call, or reaches it through other
calls. The classes come from their run-time type information
([`SNR2_FORMAT.md`](SNR2_FORMAT.md#c-classes)). That a class reads a
parameter is **confirmed**; what the class does is read from its name,
and how much the value changes the outcome isn't traced. "Helper" is a
`PlayerAI` function reached only through virtual calls. 109 calls have no
`fb::` class this way, and 45 no class at all.

Four shared helpers do much of the reading:

| Helper | What it is | Parameters |
|---|---|---|
| `0x98a30` | rates a kick by its kind (the byte at `+0x1a` of its argument, kinds −1 to 41, jump table `0x26e280`; see [The kick kinds](#the-kick-kinds)); behind every `DecisionFactor*_NonInterceptionRate` and `_NonDFBlockRate` class, the chance that a pass, cross or one-two isn't intercepted and a shot isn't blocked. Its sub-helpers `0x98f50`–`0x99280` each read one skill. Several kinds share one call (`0x98e24`), so `callers` credits it only with 30 | 5, 28 shot skill, 29 shot technique, 30 short pass, 31 long pass, 32/33 cross, 34 header, 37 tackle, 42 placekick, 46 saving, 59 weak foot; skills 116–118, 120, 123–125, 127 |
| `0x9bc38`, `0x9bcf8` | probably a duel: the first reads ball keeping and the second tackle, both with the two contact strength parameters | 36 ball keeping, 37 tackle, 54 and 57 contact strength |
| `0x99520` | the player's value for play style *n* + 1: argument *n* (0–21) reads parameter 90 + *n*, −1 returns 0 (a switch, jump table `0x26e3a0`) | 90–111 |
| `0x99340`, `0x99468` | the aptitude for a position: `0x992c8` maps it to one of 78–89 | 78–89 |

## The kick kinds

A kick request carries its kind as a signed byte at `+0x1a`. Its
word at `+0x1c` holds the `GAMEDATA.BIN` record number in bits 0–15,
the kicker in bits 16–23 (side in 16–17, index in 18–23) and the
player the kick is aimed at in bits 24–31 (side in 24–25, index in
26–31). Each is read back sign-extended, so all ones is no player
(**confirmed**: every kick
builder packs them, as the short pass does at `0x5ab24`–`0x5ab88`,
and the player table's kick handler `0x354d0` unpacks them;
[`MATCH_AI.md`](MATCH_AI.md#who-writes-the-named-receiver)). Two
switches give each kind a meaning (**confirmed** from the code):

- `0x58000` (kind, variant) returns an entry of the kind's variant
  list, 12-byte entries `{char *name, ...}`. The variant is byte `+0x25`
  of the `GAMEDATA.BIN` record the request names at `+0x1c`
  (`0x45f44`–`0x45f84`, [`GAMEDATA_FORMAT.md`](GAMEDATA_FORMAT.md)).
  Most kinds list the foot and body surfaces
  (INSIDE, OUTSIDE, HEEL, SOLE, TOE, INSTEP, INFRONT, OUTFRONT, CHEST,
  HEAD_STRONG, HEAD_WEAK, SLIDING, CHIP), but some lists name the kind.
- `0x98a30` rates the kick from the kicker's parameters, by kind + 1
  through the jump table at `0x26e280`.

| Kind | Variant list | Rated by |
|---|---|---|
| −1, 0, 5, 10, 27, 34, 36, 38, 41 | surfaces (10: UNDERHAND, OVERHAND, a goalkeeper's throw; 27: KICKOFF) | short pass (30) |
| 1, 2 | surfaces | short pass × the playmaker skill (127) |
| 3, 4, 11, 35 | surfaces (11: INSTEP, SOUTH_AMERICAN, a goalkeeper's kick) | long pass (31) |
| 6–9 | surfaces (9: UNDERHAND, OVERHAND) | cross: 32 and 33 blended 0.9/0.1, 0.4/0.6, 0.7/0.3, 0.4/0.6. Both hold the cross ability, so the blends differ only by the parameters' match modifiers |
| 12 | SINGLE_HAND, DOUBLE_HAND and their `_PK` forms: a catch | saving (46) × the one-on-one keeper skill (117) |
| 13 | HAND, BODY, KICK and their `_PK` forms: a save | the same |
| 14–18 | surfaces plus OVERHEAD, JUMPING_VOLLEY, HEEL_VOLLEY: shots | shot skill (28) × the factors of the one-on-one finisher, acrobatic shot, one-touch shot and goal machine skills (116, 123–125), kept to 0–99; kind 14 averages it with short pass, kinds 15, 16 and 18 with shot technique (29), kind 17 uses it alone |
| 19–21 | surfaces | tackle (37) |
| 22, 23, 30, 31, 33 | surfaces; 30, 31, 33: THROWIN | always 99 |
| 32 | LONGTHROW | long pass × the long throw skill (118) |
| 24–26 | surfaces; 25: LOST; 26: COLLISION | parameter 5 (source not traced) |
| 28, 37, 39, 40 | 28: KICKOFF; 40: four foot surfaces only | placekick (42) |
| 29 | surfaces plus WEAK | shot skill (28) alone |

After the switch, unless the kind has flag `0x40` (the throw-ins,
[below](#the-kind-table)), the rating is scaled by how the ball is
struck, read from the same
`GAMEDATA.BIN` record (`+0xc` bits 16–18: 0 the right foot, 1 the left,
2 the head, 3 the chest): parts 2 and up by min(header (34) + 20, 100) /
100, so a chest touch counts as a header too, and a kick with the
player's weak foot by 0.14 × parameter 59 (`weak_foot` / 2, 0–7).
**Confirmed:** `0x97be0` maps the player's leg value through
`0x26e060` (0, 1, −1, −1) to the weak foot's part, so a left-footer
(leg 0) is weak with part 0 and a right-footer with part 1, and a
two-footed player (leg 2, 3) is never scaled; `0x97c00` maps it through
`0x26e070` (1, 0, 2, 2) to the strong foot. The multiplications use the
R5900's three-operand `mult` (`0x98ed0`, `0x98f08`).

Two kinds are stored as constants (**confirmed**): kind 38 by the
corner and free-kick plays' code (`0x6f260`, reached from `PlayCKKick`
and `PlayFKKick`), and kind 25 by `fb::Player`'s code (`0x8083c`,
`0x8b78c`). Kinds 4 and 10 are stored at `0x6001c`–`0x601dc` and
`0x6af40`–`0x6b170`, in code reached from the pass, clear and cross
intentions. Most kinds are copied from a candidate record (`+0x18`, a
halfword) that the intentions choose from.

### Where each kind is made

**Confirmed.** A candidate gets its kind from the first stack argument
of one of six builder functions, and small wrapper functions call each
builder with a constant kind. The wrappers' kinds and their callers:

| Builder | Kind of kick | Kinds passed | Called from |
|---|---|---|---|
| `0x58f00`, `0x5b148` | short pass | 27, 30, 34, 36, 38 | the restart wrappers below |
| `0x60738`, `0x63350` | through pass | 1 (`0x630e8`), 2 (`0x647f8`), 33 | `IntentionFrontPass`, `IntentionKillerPass` |
| `0x5c4f8`, `0x5eec8` | long pass | 3 (`0x5ece8`), 11 (`0x6b310`, `0x6b440`), 35, 37, 39 | `IntentionFeedPass`, `IntentionKillerPass`, `IntentionSideChangePass`; 11 from `PlayEffector` |
| `0x650d0`, `0x661a8` | cross | 6, 7 (`0x66030`, `0x66f80`), 8, 9 (`0x67448`, `0x67920`), 32 | 6 and 7 `IntentionPinPointCross`, 8 and 9 `IntentionLinerCross` |
| `0x67c20` | shot | 14, 16 (`0x68c10`, `0x69090`), 15, 17 (`0x68e50`, `0x692d0`), 18 (`0x69510`), 40 | 14 and 16 `IntentionTargetShoot`, 15 and 17 `IntentionPowerShoot`, 18 `IntentionLoopShoot` |
| `0x6b580` | keeper | 12, 13 (`0x6c548`, `0x6c3f0`) | the intentions' shared code |

`IntentionTargetShoot` picks 14 or 16 by a weighted random draw
(`0x97910` against 0.5, `0xed394`–`0xed578`), so the two are the same
shot in two forms; the other pairs are probably chosen the same way.

The restarts (**confirmed**):

| Play | Field | Kinds |
|---|---|---|
| `PlayCKKick` | `+0x98`, set by `0x105700` from the play's code at `+0x58` | 36 for codes `0xd01` and `0xd03`–`0xd06`, else 37. `0x1055c0` sends 36 to the short-pass wrapper (`0x1062e8` → `0x6de30`) and 37 to the long-pass wrapper (`0x6ec30`), aimed with the placekick mixes (`0x8e818`) |
| `PlayFKKick` | `+0x98`, set by `0x105df8` | 39 for code `0xe7f` or `0xf00`, 38 for `0xf01`–`0xf05` and the rest, and 40 when `+0x5c` (masked with `0xfffeffff`) is `0xb` or more. 40 goes to the shot wrapper `0x6f758` |
| `PlayTIThrow` | – | `0x107e90` calls the kind 30 wrappers (`0x6c7c8`, `0x6c900`) and the kind 32 ones (`0x6cbb0`, `0x6cce8`). Kind 33's wrapper (`0x6d0d0`) is reached only from the intentions |

So 36 is a short corner and 37 a corner cross; 38 a free kick passed
short, 39 a free kick crossed or played long, 40 a shot from a free kick;
30 a short throw-in, 32 a long throw and 33 a throw-in played through.

Kinds 27, 34 and 35 also have wrappers (`0x6d380`; `0x6d5e8`/`0x6d738`;
`0x6d9e8`/`0x6db18`), but these are reached only through two switches
that re-plan a request by its kind (`0x4bcb0`, table `0x267e10`,
kinds −1 to 41; and `0x53954`–`0x53a1c`), so the request already has
its kind. 28, 29 and 31 have no wrapper: only a case in `0x4bcb0`
(`0x52040`, `0x52238`, `0x50390`). Where these six kinds are first set
wasn't found. No constant 27, 28, 29, 31, 34 or 35 is stored at `+0x1a`
or `+0x18`, and the kick-off, goal kick and penalty plays (`PlayKOKick`,
`PlayGKKick`, `PlayPKKick`) only send the player commands
(`0x113d98`–`0x113dc0`, `0x113cb0`/`0x113d70`, `0x114320`).

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x58000 12      # the variant switch (table 0x268010)
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x98a30 260     # the rating switch and the scaling
```

### The kind table

**Confirmed**: `GAMEPRG.REL 0x29f680` holds 41 entries of 12 bytes,
`{s32 kind, f32, u32 flags}`, one per kind. The table is zero in the
file. The overlay's static initialiser `0x704f0` fills it in kind order:
it builds kinds 0–4, 6–10, 14–18 and 30–40 in code, and copies kinds 5,
11–13 and 19–29 from preset records at `0x2696cc`–`0x269774`. The float
is either 1/(0.5994 × `mg::video_vsync_multiplier`) or a much smaller
value (0.0417 at a multiplier of 1); what it scales wasn't traced. About
150 places in the match code read the flags with the kind as the index.

| Kind | Flags | Kind | Flags | Kind | Flags | Kind | Flags |
|---|---|---|---|---|---|---|---|
| 0 | `0x3001` | 11 | `0x2100` | 22 | `0x5200` | 33 | `0x00c4` |
| 1 | `0x3004` | 12 | `0x3d20` | 23 | `0x5200` | 34 | `0x2081` |
| 2 | `0x2104` | 13 | `0x3c20` | 24 | `0x3200` | 35 | `0x2182` |
| 3 | `0x2102` | 14 | `0x3810` | 25 | `0x1e00` | 36 | `0x0081` |
| 4 | `0x2102` | 15 | `0x3810` | 26 | `0x3e00` | 37 | `0x018a` |
| 5 | `0x3920` | 16 | `0x3910` | 27 | `0x2081` | 38 | `0x2081` |
| 6 | `0x2108` | 17 | `0x3810` | 28 | `0x2890` | 39 | `0x218a` |
| 7 | `0x2008` | 18 | `0x3910` | 29 | `0x2890` | 40 | `0x2890` |
| 8 | `0x2108` | 19 | `0x6e20` | 30 | `0x00c1` | | |
| 9 | `0x2008` | 20 | `0x6e20` | 31 | `0x00c1` | | |
| 10 | `0x2001` | 21 | `0x6e20` | 32 | `0x01ca` | | |

What the bits mean. Where a class is named, it reads that bit
(**confirmed**). Each meaning comes from the kinds that carry the bit,
their variant lists and their ratings (**empirical**):

| Bit | Kinds | Meaning |
|---|---|---|
| `0x1` | 0, 10, 27, 30, 31, 34, 36, 38 | a short pass (rated by short pass, or a throw) |
| `0x2` | 3, 4, 32, 35, 37, 39 | a long ball (rated by long pass, the long throw or placekick) |
| `0x4` | 1, 2, 33 | a through pass (rated by short pass × the playmaker skill) |
| `0x8` | 6–9, 32, 37, 39 | a cross: read by `DecisionFactorCross_PositionNearnessToEndLine`, `_NearGoalTeammates`, `IntentionPinPointCross` and `IntentionLinerCross` |
| `0x10` | 14–18, 28, 29, 40 | a shot (rated by shot skill or placekick) |
| `0x20` | 5, 12, 13, 19–21 | – (the keeper's catch and save, the tackles, kind 5) |
| `0x40` | 30–33 | a throw-in (the `THROWIN` and `LONGTHROW` variant lists); turns off the scaling above |
| `0x80` | 27–40 | a restart: kick-off, throw-ins, set pieces |
| `0x100` | 2–6, 8, 11, 12, 16, 18, 32, 35, 37, 39 | probably a ball in the air: of each pair of otherwise equal kinds, only one has it (crosses 6 and 8, not 7 and 9; shots 16 and 18, not 14, 15 and 17; through pass 2, not 1) |
| `0x4000` | 19–23 | the tackles and the two kinds rated 99 |
| `0x200`, `0x400`, `0x800`, `0x1000`, `0x2000` | many | not worked out |

`fb::RoleCombination` (`0x128de8`) treats a kick with any of bits
`0x1`–`0x10` the same way: a pass, a cross or a shot (**confirmed**).
`fb::PlayEffector`'s handlers send a different event to `0x94018` for
kinds 36 and 37 (`0x68`, `0x69`) and for each throw-in kind 30–33
(`0x6a`–`0x6d`) (**confirmed**). What those events start wasn't traced.

So the kinds are, combining the table above with the ratings:

| Kind | What it is | How sure |
|---|---|---|
| 0 | short pass | flags and rating |
| 1, 2 | through pass, on the ground and in the air; made by the front and killer pass intentions | flags, rating and code |
| 3, 4 | long pass in the air. Their flags are the same; 3 is made by the feed, killer and side-change pass intentions, 4 is the kind the pass, clear and cross intentions' shared code stores | flags, rating and code |
| 5 | – (rated by short pass; flags like a keeper's) | – |
| 6 / 7 | pinpoint cross, in the air / low | flags and code |
| 8 / 9 | liner cross, in the air / low | flags and code |
| 10 | goalkeeper's throw | variant list and flags |
| 11 | goalkeeper's kick, in the air (made by `PlayEffector`) | variant list (INSTEP, SOUTH_AMERICAN), flags and code |
| 12, 13 | goalkeeper's catch, save | variant lists |
| 14, 16 | target (placed) shot; 16 in the air | flags, rating and code |
| 15, 17 | power shot; neither has the air bit | flags and code |
| 18 | loop (chipped) shot, in the air | flags and code |
| 19–21 | tackles | rating and flags |
| 22, 23 | always rated 99; flags like the tackles | – |
| 24–26 | 25 the ball lost, 26 a collision | variant lists |
| 27 | kick-off pass | variant list and flags |
| 28, 29 | shots at a restart; 28 rated by placekick (its variant list is KICKOFF), 29 by shot skill. Probably a penalty and a shot from a kick-off or drop ball, not confirmed | flags and rating |
| 30 / 31 / 32 / 33 | throw-ins: short (made by `PlayTIThrow`) / short, never made by a wrapper / long (`PlayTIThrow`, rated by the long throw skill) / through | flags, rating and code |
| 34, 35 | short and long pass at a restart: by elimination probably the goal kick, not confirmed | flags and rating |
| 36, 37 | corner: short pass, cross (`PlayCKKick`) | code |
| 38, 39, 40 | free kick: short pass, cross or long ball, shot (`PlayFKKick`) | code |

Still open: what tells 3 from 4 and the members of each in-play pair
apart beyond the random draw, the three tackles, and where kinds 27–29,
31, 34 and 35 are first set (kick-off, penalty, goal kick).

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x704f0 700     # builds the kind table
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x128de8 40     # RoleCombination: bits 0x1-0x10
```

The other readers:

| Parameters | Field | Read by |
|---|---|---|
| 26, 27, 35 | dribble pace, dribble skill, trap | `IntentionRWTB`, `IntentionKeep`, `PlayADribble`, `PlayRWTB`; 27 also by helpers `0x91438`, `0x9b560`, `0x9b768` |
| 38, 39, 41, 52, 53 | intercept, ball winning, agility, jump, agility | intercept by `match::PlayerManipulator`; ball winning and agility (41) by helper `0x9b650`; jump by helper `0x9b7e0`; agility (53) by many roles (`RoleBallCarrierMarker`, `RoleFreeRunCommon`, …) |
| 40 | marking | `RoleMarker`, `RoleBallCarrierMarker`, helper `0x9b650`, the set-piece assignment (`CSetPlayAssign`) |
| 42, 43–45 | placekick, the placekick mixes | penalties (`PlayPKKick`) and free kicks and corners (`PlayFKKick`, `PlayCKKick`; `0x8e818` picks 44 or 45) |
| 46–49, 115, 117, 122 | saving, catching, aerial ability, rushing out; skills penalty stopper, one-on-one keeper, reflex saves | saving by `PlayPKKeeper` and the kick helper; catching and aerial ability by `PlayGoalKeep`; rushing out by the speed function `0x97f48`, for [a keeper running out](MATCH_AI.md#when-the-goalkeeper-comes-out), with one-on-one keeper as a factor (`0x9af10`); penalty stopper by `PlayPKKeeper`; reflex saves by `match::MatchManager` (`0x190e40`) |
| 50, 51, 55, 56 | pace, acceleration, stamina, kick strength | pace by the pass, cross and dribble rate classes; acceleration by `RoleBallCarrier`; stamina by `fb::Player`'s `0x7a898`; kick strength by the pass, clear and shot intentions and `PlayFKKick` |
| 58, 60 | 7 − `injury_res`, `recovery` | `match::MatchManager` (`0x9b220`, `0x9b360`; `0x19db10`) |
| 62 | (15 − `foul_avoid`) / 2 | `PlayBallCarrierMark` (fouls when challenging) and `0x9b020` |
| 63 | `professionalism` / 2 | 20 reads, 19 of them in the out-of-play roles' code (`0x125980`–`0x128450`, after `RoleOutOfPlay`) |
| 65, 66 | concentration / 14, nerve / 14 | the kick rate helpers; nerve also `PlayPKKick` |
| 67, 68 | attack minded, defence minded | 12 and 15 reads: the positioning roles (`RoleSAAttacker`, `RoleSASupport`, `RoleFreeRunner`, `RoleMarker`, `RoleMarkAssist`, …), `PlayEffector` and the phases (`PhaseInPlay`, `PhaseSP`, `PhaseThrowIn`) |
| 69, 70, 75, 76 | supportiveness, vision, pressing, line DF | `RoleSupporter` and `RoleSASupport`; `RoleBallCarrier`; `RoleMarkAssist`; `RoleSpaceMarker` |
| 71 | `professionalism` ≥ 3 | `match::MatchManager` (`0x169670`) |
| 72–74 | counterattack, the possession mixes | `fb::Combination`'s code (`0xc16b4`), the team's combination plays; 73 also `RoleSASupport` |
| 77 | `PlPinfo +0x294` | collision code (`0x31998`) |
| 93, 97, 99, 100, 106–108 | styles Dash out, Shadow striker, Dynamo, Man marker, Sweeper, Defensive Sweeper, Stopper | besides `0x99520`: 93, 97 and 99 by `0x99720` and `0x10df80` (roles); Man marker, the sweepers and Stopper by `RoleBallCarrierMarker` |
| 112, 114, 118–121, 126 | skills covering, penalty taker, long throw, super sub, through balls, positioning, poacher | covering by `RoleBallCarrierMarker`; penalty taker by `PlayPKKick`; long throw by the throw-in taker `RoleTIThrower`; super sub by `match::StatisticTask` (`0x190c00`); through balls by `RoleFKKicker`; positioning by `RoleMarker` and `CSetPlayAssign`; poacher by helper `0x9a310` |
| 128–138 | the tendencies | see [below](#the-tendencies) |
| 140 | `dribble_style` | helper `0x9b540` (see below) |

These fit the names in [`pbdata.py`](PBDATA_FORMAT.md#ability-names) and the skill and
style names closely (long throw read by the throw-in taker, penalty
taker by the penalty kick, super sub by the statistics task), which is a
check on those names. Also read, from outside the table above:
parameter 16 (`0x193ce8`) and 24 (`0x9c518`), whose sources aren't
traced, and 164 (`0xc1d00`, `fb::Combination`'s code), past the 163
copied parameters: its base byte `+0xa8` is parameter 1's modifier.

**Never read through `0x9bdb8`** (**confirmed**, no call passes them):
61 leadership, 64 `pressure` / 2, 113 skill offside line, 139
`ball_touch`, 141–149 (dribble skill ≥ 0x50), and the kit style and
zeros 150–162. The kit style reaches the player model another way
([Kit style](PBDATA_FORMAT.md#kit-style)). Unless match code reads them straight from
the player object, which wasn't searched for, leadership, pressure, the
offside-line skill and the ball touch do nothing in a match.

## The tendencies

The match AI's decision classes read the 11 values at `+0x66`. Each class
gives its name through its run-time type information (the `fb::` classes
in `GAMEPRG.REL`, found from the vtable of each reading function). Most
classes turn the level into one of five entries of the tuning table,
which is then added to that kind of play's score, or multiplies it. Level
2 is neutral in every set that is added. **Confirmed from the code:**

| Item | Offset | Parameter | Read by | Tuning entries for levels 0–4 |
|---|---|---|---|---|
| 0 dribble | `+0x66` | 128 | `IntentionRWTB` (`0xe4320`, `0xe46b0`), `IntentionADribble` (`0xe7390`), `IntentionKeep` (`0xe6050`), `PlayBallKeep` (`0xf95c8`), and `0xe4948`, which the pass, cross and shoot intentions also call | `0x52d`: −0.15, −0.05, 0, +0.05, +0.15 (RWTB); `0x537`: −0.3, −0.1, 0, +0.05, +0.15 (ADribble); `0x532`: × 0.75, 0.9, 1.0, 3.0, 10.0 (`0xe4948`); `0x53c`: 20, 5, 2, 0.5, 0.01 (BallKeep) |
| 1 shoot | `+0x67` | 129 | `0xec508`, called 10 times from the shoot intentions' code | `0x546`: × 0.6, 0.9, 1.0, 1.1, 1.35 |
| 2 carry | `+0x68` | 130 | `IntentionRWTB`, `IntentionKeep`, `IntentionADribble`; and `0x1176d8` (through `0x117480`), inside a helper (`0x116ee8`) that most roles call, on or off the ball (below) | `0x55a`: 0, 0, 0, +0.05, +0.15; `0x555`: × 0.2, 0.6, 1.0, 1.5, 3.0 (`0x1176d8`) |
| 3 feed pass | `+0x69` | 131 | `IntentionFeedPass` (`0xde6e0`) | `0x519`: −0.1, −0.05, 0, +0.05, +0.15 |
| 4 side change | `+0x6a` | 132 | `IntentionSideChangePass` (`0xe08b0`) | `0x51e`: −1.0, −0.5, 0, +0.05, +0.15 |
| 5 back pass | `+0x6b` | 133 | `IntentionBackPass` (`0xe2688`) | `0x523`: 0, 0, 0, +0.05, +0.1 |
| 6 killer pass | `+0x6c` | 134 | `IntentionKillerPass` (`0xdc1d8`) and `IntentionLinerCross` (`0xeafc0`) | `0x528`: 0, 0, 0, +0.05, +0.15 |
| 7 one-two | `+0x6d` | 135 | `IntentionOneTwo` (`0xe8300`) | `0x542`–`0x545`: 0, 0, +0.05, +0.1 for levels 1–4 (level 0's entry isn't traced) |
| 8 clear | `+0x6e` | 136 | `IntentionClear` (`0xf0448`, and `0xf0ab0` from it) | `0x550`: 0, 0, 0, +0.05, +0.15; `0x54b`: × 1.0, 1.0, 1.0, 1.2, 1.5 |
| 9 press | `+0x6f` | 137 | `PlayBallCarrierMark` (`0xfcb48`, through `0x9a418` and `0x9a4c8`) | no tuning entries. The level is capped by a team value (match data `+0x9764`: 1 caps it at 0, 2 at 1, anything else at 4) and picks from the floats at `0x26e400` (rows 80, 70, 60, 50, 50 / 60, 50, 45, 30, 30 / 30 …) and `0x26e440` (5, 5, 10, 15, 20) |
| 10 goalkeeping | `+0x70` | 138 | `PlayGoalKeep` (`0xff080`, through `0x1002b0` and `0x100c28`) | `0x594`–`0x59c`, every other entry: −0.3, −0.2, −0.1, +0.1, +0.3 |

The item names are the ones `pbdata.py` uses. They come from the class
names, not from the game's text: no screen in the game shows the
tendencies (Nexxus's report). "RWTB" is probably "run with the ball".
The classes for dribble, shoot, clear, press and goalkeeping act for one
player, the one on the ball or marking it. The pass intentions (feed,
side change, back, killer and the liner cross) and the one-two read the
passer's value: each takes the intention's own player id (intention
`+4` → `+4` → `+0`), turns it into a team slot with `0x73df8` on match
data `+0x8e84`, and reads that slot's player
(`GAMEPRG.REL 0xdeed8`, `0xe110c`, `0xe2ec8`, `0xddf40`, `0xebd84`,
`0xe8554`).

**Carry in the roles (confirmed).** The helper `0x116ee8` is called by
nearly every role class (`RoleFreeRunCommon`, `RoleBallCarrierMarker`,
`RoleSupporter`, `RoleMarker`, `RoleMarkAssist`, `RoleSpaceMarker`,
`RoleSpaceMarkCover`, `RoleGoalKeeper`, `RoleSAAttacker`, `RoleSASupport`
and more; `python SRC/snr2.py callers ISO/DLL/GAMEPRG.REL 0x116ee8`).
Through `0x117480` it reaches `0x1176d8`, which reads the carry value
of the role's own player: it takes the id at role `+4` → `+0` (the
same chain as the pass intentions, one level shorter), turns it into a
team slot with `0x73df8` and reads that slot's player (`0x117800`–
`0x1178a8`). The level picks a multiplier (`0x555`–`0x559`: × 0.2, 0.6,
1.0, 1.5, 3.0). The player's current play (found by `0xf19d0` from role
`+0x1b60`) has three scores for its current step (play `+8`, `+0x18`,
`+0x28`, indexed by `+0x38`). Each is multiplied by the factor and
compared with a threshold, a set of three picked by a match value
(`+0x1738`, 0–4, the team's situation, below) from tuning entries
`0x78b`–`0x799` (jump table `0x27a690`; any other value uses the first
set). The play is kept only when all three pass
(`0x117b8c`–`0x117bd8`). So a player with a higher carry value keeps
running with a plan once he has one; a low one drops it sooner. In one
branch the factor is raised to at least 1.0 first (`max.s` at
`0x117b44`).

| Situation | Thresholds |
|---|---|
| 0 | 0.3, 0.4, 0.8 |
| 1 | 0.3, 0.55, 0.6 |
| 2 | 0.2, 0.4, 0.3 |
| 3 | 0.1, 0.25, 0.15 |
| 4 | 0.1, 0.2, 0.9 |

**The team's situation (confirmed, `GAMEPRG.REL`).** The value at
`+0x1738` belongs to the team AI object that the role reaches through
`+0xc` (the one that also holds the current phase at `+0x1708`). Each
update asks the phase for a situation (its virtual method at vtable
`+0x50`) and stores it with `0xab100`:

| Phase | Situation |
|---|---|
| Kick-off, goal kick, out of play | 0 |
| Attack (`PhaseAttack`) | 1 |
| Penalty kick | 4 for the side `0xa9e20` picks, 3 for the other |
| Corner, free kick, other set plays | 3 or 4 by the set play's step (jump table `0x278840`), otherwise as in play |
| In play, build-up, goal, throw-in | worked out from the ball (`0xf5608`, below) |

In open play `0xf5608` compares the line of play (match data
`+0x1065c`, described with the press floats below) with two points
between the team's own goal line (y −527.81, turned round for the
side) and the opponents' defensive line (match data `+0x10400`, the
other side's entry). The first point is a fraction *f* of the way
there, the second halfway from that point to the opponents' line.
Behind the first point the situation is 0, before the second 1, and
from the second on 2. Two checks then override it: 3 when `0xf5728`
is true, 4 when `0xf5c18` is; what they test isn't traced. So 0 to 2
are the ball in your own part of the pitch, in the middle, and near
the opponents' back line.

*f* is the team's `+0x179c`, set at each kick-off (`0xaafd0`,
`0xaaff0`) from `0xa9e58`: 0.3 + *v* / 15 for a value *v* of 0–6,
so 0.3 to 0.7. *v* (`0xbc538`) is a tactics value of the current
formation (word `+0x10` of the record `0x14af00` returns; which of the
7 sliders that is isn't traced), plus a step for the score and the
clock: −1 when behind late and +1 when ahead late, −3 and +3 in the
last five minutes ([Late in the match](#late-in-the-match)). It is
clamped to 0–6.

A move into or out of situation 3 or 4 is held back: when match data
`+0x104d4` is set, `0xab100` only switches after the new value has
come 5 updates running (counter `+0x1740`, pending value `+0x173c`).

**What the press floats measure (confirmed, `GAMEPRG.REL`).** Match
positions are in tenths of a metre
([`BPB_FORMAT.md`](BPB_FORMAT.md)), so the table values are distances:

- `0x9a418` (called four times by `PlayBallCarrierMark`, `0xfd498`–
  `0xfd5a0`) returns row *r* of `0x26e400` at the press level: row 0
  8, 7, 6, 5, 5 m, row 1 6, 5, 4.5, 3, 3 m, row 2 3 m at every level.
  The result replaces the second of four distances (15, 10, 8 and 4 m
  by default, `0x278a4c`) that the marker works with, so it is how far
  from the ball carrier he takes up his position. Row 0 is used when
  bit 0 of the play's `+0x80` is set. Otherwise the row follows a
  distance along the pitch: the line of play (below) minus a side's
  defensive line (the side in the player id `0x86298` returns), both
  turned round for that side. From 30 m (tuning
  `0x5c9`) it is row 1, up to 10 m (`0x5ca`) row 2, and in between a
  blend of the two. Then 1.5 m (tuning `0x5cb`) is taken off when an
  angle worked out from one goal (`0xa61d8`, picked by the side; the goal
  centre at y ±527.81) is over 90 degrees (`0xfd648`–`0xfd68c`).
- `0x9a4c8` (once, `0xfcd68`) returns 0.5, 0.5, 1, 1.5 or 2 m from
  `0x26e440`, or 0 when the side's press byte is 1. The value is
  squared and compared with a squared distance, worked out in VU0 code
  that the disassembler can't decode (`0xfcdbc`–`0xfcf18`); inside it,
  the mark sets a flag (`0xfcf60`). Probably the radius within which
  the marker counts as on the ball carrier.

The two positions both rows use (confirmed):

- **The line of play**, match data `+0x1065c`, is a y position that
  `0x3e038` keeps up to date. While a player has the ball (match data
  `+0xc`) it follows his y, while a pass is on its way it follows the
  receiver's (`+0x14`), and while nobody has it, the ball's
  (`0x41da8`). It runs up to 5 m ahead of or behind that player by a
  factor from `0x41ca8`, and never past the goal line (y ±527.81).
- **The defensive lines**, match data `+0x10400` + side × 4, are set
  by `0x37540` from the players sorted by y: for each side, the y of
  its second player counted from its own goal, the goalkeeper usually
  being the first. That is the side's offside line. `+0x10408` and
  `+0x1040c` hold each side's front player in the same way.
  `0x3e4a8` reads the first pair and `0x3e4c8` the second.

So a higher press level means standing closer to the ball carrier (rows
0 and 1 shrink from 8 or 6 m at level 0 to 5 or 3 m at levels 3–4) and
a wider closing-in radius. With the press cap at 2 (below), every level
from 1 up gets level 1's values.

**The press cap stays at 2.** The team value is byte 0 of a 4-byte
record per side at match data `+0x8e84` + `0x8e0` + side × 4
(`+0x9764`, `+0x9768`). Its constructor (`0x74320`, called at
`0x7399c`) sets bytes 0 and 1 to 2 (**confirmed**). `0x74380` would
fill byte 0 from match data `+0x976d` (always 2, `GAMEPRG.REL 0x26f0`),
but only `0x73c10` calls it, from `0x161438`, and in a career match it
doesn't run: with `0x74380` patched to load 4, both records still read
`02 02 07 00` over PINE in a German league match (2026-10-31). No other
code writes byte 0. Both press readers clamp the player's level with
the EE's `pmaxw` and `pminw` (`0x9a48c`, `0x9a53c`) to 0–cap, the cap
set to 4 and then, in the delay slot, to 1 for a 2 (`movz` at
`0x9a474` and `0x9a52c`). So in every career match a press tendency of
2, 3 or 4 acts as 1: only 0 against anything higher makes a
difference, which in the second table (`0x26e440`, 5 and 5) is none at
all. **Read from a mid-match save state** (England v England) too: both
sides' records were `02 02 07 00`. Byte 1 is set from a menu during the
match (`0x1e4afc`, values 4, 3, 2, 1 from `0x29ab00`) and isn't traced
further. `--mod press-tendency` turns both `movz` into `nop`
([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

**Empirical**, over all 27,950 players: every item uses 0–4, mostly 1–3,
and items 0–9 each have 2,000–3,600 players at 4. Averaged by main
position, the values fit the names. Goalkeepers average about 0.3 for
dribble, shoot, killer pass and one-two, and about 2 for goalkeeping.
Other players average about 0.45 for goalkeeping. Forwards (cells 10–12)
average about 1 for clear and press, and defenders (cells 1–3) about 1.5
for shoot and killer pass. The Japanese release's `PBDATA_EU.PAC` has
values of 5 and 6 in every item and some 7s in goalkeeping (counts in
[`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#differences-in-the-data-empirical)).
The match reads 5 or more as 4.

`dribble_style` (parameter 140) has one reader, `0x9b540`, called from
`0x8afdc`. The value goes to `0x13d710`/`0x13d780`, which pick one of four
rows in the tables at `0x285888`, `0x285a08` and `0x285ab8`. These hold
motion numbers (967–1026 in the first table): the four rows share their
first 12 entries and differ in the dribbling ones. So the style chooses
the player's set of dribble animations. Which style looks like what
hasn't been checked in game.

```bash
python SRC/pbdata.py show DAT/PARAM/PBDATA_EU.PAC 4408     # tendency, item 0 first
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xdef30 40 --sles ISO/SLES_541.51   # feed pass: entries 0x519-0x51d
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x9a418 60 --sles ISO/SLES_541.51   # press
```

## The computer's substitutions

A team the computer runs changes players by itself. Each time the
routine runs, it ranks the players on the pitch, works out how many to
take off, and takes them from the bottom of the ranking. It looks at
stamina and at how attack- or defence-minded each player is. It never
looks at an injury: a slightly injured player is ranked like any other,
which is why he so often stays on (Nexxus's report, 2026-11-10, of a
team on auto game plan). All **confirmed** from `GAMEPRG.REL` unless
marked otherwise.

`0xf4018` is the routine. `0xba810` (`fb::PlayerAI`'s code) calls it
two ways. At `0xba968` it runs for a side no person controls: `0x732a0`
is `PlGiTask::GetOperator(side) != 0`, a byte at `PlGiTask +0x8a` +
side that `ResetGameIf` copies from the match's `PlGiParam` (`+0x14`,
`+0x15`, SLES `0x2125b4`). At `0xbaa38` it runs for a side a person
controls, when `0xd9d98` returns 0: that function reads a mode at the
side's `PlTeamData +0x4988` and returns 1 for modes 0 and 1, which run
their own code, and 0 for 2 and up. So your club takes the same route
when its mode is 2 or more, which the auto game plan sets: Nexxus's
side on auto game plan made its changes through this routine (tested
below; no code names the field). Before that call `0xba9f8` skips it
when `0x1e4d28` (match state `+0x904`) returns non-zero, not traced.

**Stamina in the match.** Before kick-off `0x143660` sets the player's
match record `+0xf0` to (condition, `PlPinfo +0x240`, + 12,000) / 655,
at most 99: 18 to 99. `0x97b28` copies it as a float to `+0x158` and
`+0x168` of the player's parameter entry (`+0x15c` gets 100.0). In play
`0x7aa48`–`0x7aa64` change `+0x158`, keep it between the float at
`0x24915c` (0.0 in the file) and the kick-off value `+0x168`, and write
it back to record `+0xf0` as a whole number. In match state 6 (not
named) `0x7aa8c` adds 99. So record `+0xf0` is the live stamina, and a
player can't end above his kick-off value.

**The ranking.** `0xf4750` scores each player on the pitch; the list is
sorted lowest first (`0x233518`, an introsort whose insertion step
`0x233318` moves a player forward while his score is lower), and the
lowest come off first. With S the live stamina, S₀ the kick-off value,
A parameter 67 (attack minded) and D parameter 68 (defence minded), both
0–99 ([who reads each parameter](#who-reads-each-parameter)):

| Role (`0xd4b38`) | Level or ahead | Behind (`0xaadd8` below 0) |
|---|---|---|
| 0 | 100 | 100 |
| 1 | 0.8 × S/S₀ + 0.2 × D | 0.8 × S/S₀ + 0.2 × (0.6 × A + 0.4 × D) |
| 2 | 0.8 × S/S₀ + 0.2 × (A + D)/2 | 0.8 × S/S₀ + 0.2 × A |
| 3 | 0.8 × S/S₀ + 0.2 × A | 0.8 × S/S₀ + 0.2 × A |

Role 0 scores 100, so it is the keeper and never comes off; roles 1–3
are probably defence, midfield and attack (**empirical** reading of the
weights, not traced). A role above 3 scores 0.

The weights look meant as 80% stamina and 20% mindedness, but the two
are on different scales: S/S₀ runs 0–1 and A and D run 0–99. The
stamina term adds at most 0.8, the mindedness term up to 19.8. So the
ranking is by mindedness, and stamina only splits ties. A player on 10
stamina of a kick-off 90 with D 60 scores 0.09 + 12 = 12.09; a fresh
team-mate with D 50 scores 0.8 + 10 = 10.8 and comes off first.

**How many.** `0xf3c18` returns the number to take off. It looks up a
mode, 0–6, in the policy's table (above: `PlTeamData +0x4888`, the
selection policy). The row is the clock stage from `0xaacc0`: 0 before
the 30th minute, then 1 from 30, 2 from 45, 3 from 60, 4 from 70, 5 from
80 and 6 from 90. The loop stops at 6, so the 7,200-second limit and
row 7 are never used. The column is the goal difference, −3 to +3.
Rows 0 and 1 hold mode 0 in all three tables, and the third table's
row 2 too, so no one comes off before the 45th minute (60th for
policies 4 and 7). It counts the tired players, those with record
`+0xf0` below 26, and the substitutions left (`0x148a08` −
`0x148a10` − `0x148a18`, not traced further):

| Mode | Players taken off (`0xf3e8c`–`0xf3fdc`) |
|---|---|
| 0 | none |
| 1 | the fewest of: the tired players, the substitutions left − 2, and 2 |
| 2 | the fewest of: the tired players, the substitutions left − 1, and 2 |
| 3 | the fewest of: the tired players, the substitutions left, and 2 |
| 4 | 1, if 3 or more substitutions are left |
| 5 | the fewer of the substitutions left − 1 and 2 |
| 6 | the fewer of the substitutions left and 2 |

Modes 4–6 change players whether or not anyone is tired; with the
ranking above, those changes take off the least attack- or
defence-minded players.

**Who can go off and come on.** Each slot of the team has a flag word
at `+0x1174` (`0x149670` tests a bit, `0x1496d0` sets it, `0x149708`
clears it). `0x143f88` lets a player go off only when bits 2–7 and 9
are clear; `0xf4a10` also keeps bench players with bit 0 or 1 set from
coming on. `0x168f38` sets bit 3 for a red card or a second yellow
(the foul result at match `+0x8974`, `+4`) and bit 2 for a heavy injury
(`+8` = 2). A light injury (`+8` = 1) sets no bit. `0x148748` sets bit
4 on the ten outfield players when it runs (it is only reached through
a virtual call). The other bits' setters aren't traced. The same foul
result reports the injury to the career through `PlGiTask::Injury`
([`INJURIES.md`](INJURIES.md)).

`0x1459b8` then pairs each player going off with one from the bench,
and `0xf4958` makes each change.

**The fix.** `--mod computer-subs` (LMASTER lite) rewrites `0xf4750` in
its own 129 words. The mindedness term becomes 0.2 × M / 99, so stamina
weighs 80% as the weights intend, and an outfield player with a light
injury loses 1.0, so he ranks below every fit player. The injury is
flag `0x200` of his `PlPinfo` record in the `PlGiTask`'s squad
(`plPinfo_IsLkega`): `PlGiTask::Injury` sets it in play, and a player
who starts the match injured has it already. The match records are
built from the same squad (`0x1437e0`, with the two
`GetTeamDataPointer` results that `0x193c` and `0x194c` keep), entry
*i* from slot *i*, so the new code finds the slot from the player's
entry: the caller now passes it in `$a0` (`0xf42ac`), and the match
pointer is the one the caller keeps at `0xe4($fp)`. How many come off
is unchanged, so a lightly injured player goes first only when the
computer makes a change ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

**Tested in PCSX2** (Nexxus's report, 2026-12-03, on
`LMAST-test-subs.iso` with Nexxus's own side on auto game plan, so the
auto game plan does run this routine): around the 80th minute a lightly
injured player came off together with a player who had reached the
stamina threshold. With a strong squad few players got tired enough for
a change at all, as modes 1–3 need a player below 26.

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xf4018 330 --sles ISO/SLES_541.51   # the routine
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xf4750 130 --sles ISO/SLES_541.51   # the ranking
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xf3c18 255 --sles ISO/SLES_541.51   # how many
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x143660 70 --sles ISO/SLES_541.51   # stamina at kick-off
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x7aa00 45 --sles ISO/SLES_541.51    # stamina in play
```

## Match length

A 3D match lasts 4 real minutes on a retail disc, 2 a half, whatever
the clock shows. A simulated match (one you skip, or any match your
club doesn't play) has no clock: `SIMPRG.REL` plays it as a list of
attacks, one for each step of a table of minutes.
`--mod long-matches` changes both
([`LMASTER_MOD.md`](LMASTER_MOD.md#improvements)).

**The 3D match.** The setup at `0x2948` (`addiu v1, zero, 4`; both
setup paths reach `0x2944`) stores the match length in real minutes
at `0x2950`, into the match engine object's byte G+0x976c (G is the
pointer at `GAMEPRG.REL` base + `0x2490fc`, [`RAM_MATCH.md`](RAM_MATCH.md)).
**Confirmed**: the clock's controller (`0x1664c8`) loads the byte
(`0x166520`) and sets its speed to 90 ÷ minutes at `0x1665d4`, and each
frame adds speed ÷ (vsync multiplier × 59.94) to the clock, G+0x8908 on
the 90-minute scale (`0x16677c`–`0x1667b4`). While `0x16ae18` returns 1
(a match sub-state, through the jump table at `0x2901f0`) the speed is
1.0 or 0 instead, probably while the ball is dead (**inferred**). The
periods end at the table at `0x26c238` (u16 seconds: 2700, 2700, 5400,
5400, 6300, 6300, 7200, 7200).

Other readers of the byte (**confirmed** as readers; what they do with
it is **inferred**):

| Address | What it computes | Probably |
|---|---|---|
| `0x7aa1c` | 10 ÷ minutes, added to a player's `+0x158` | **confirmed**: every change to the live stamina in play is multiplied by it (`0x7aa38`–`0x7aa48`), so a longer match has more updates, each smaller, and tires a player the same over 90 game minutes |
| `0x9e400` | minutes × 0.5 | the half's length |
| `0x1695f8` | the value of the table at `0x2902c8` for this length | a cap or a time, keyed by length: 4 and 6 → 20.0, 8 and 10 → 30.0, 15 → 40.0, 20 → 50.0 |
| `0x179c60`, `0x179e18` | 90 ÷ minutes | the clock's speed again |
| `0x18eb04` | minutes × 0.2 × 5 | – |
| `0x196218` | returns 10 ÷ minutes | – |

The table at `0x2902c8` (u32 length, float value) shows the lengths
the engine was built for: 4, 6, 8, 10, 15 and 20 minutes. Quick mode
runs in the same engine (module 6; its clock read 146.25 in a quick
match), so it should follow the byte too (**inferred**, not traced).

**The simulated match.** **Confirmed** from `SIMPRG.REL 0x1723c0`
(the matches skipped with `0x34d42c` = 1): the loop over the step at
`0x40($sp)` (from `0x172448` to the `beqz` at `0x1725b4`) gets the
step's record from `0x173ef0`, which returns record min(step, 13) of
the 8-byte table at `0x2464d0` (u8 period, s8 flag, u16 from-minute,
u16 to-minute). Each step tries a substitution for each side
(`0x172b50`, which reads the record's `+6`), picks the attacking side
(`0x172ca0`) and rolls 0–99 (`0x172d08`): below 81 an open-play contest
of the sides' ratings (`0x172e00`), 81–90 a set piece (`0x172eb0`),
91–99 another kind (`0x172f90`). A goal (`0x173070`, then `Goal`
`0x211830` at `0x172588`) takes a random minute in the step's range.
`0x172a78` then reads the record's flag: 1 ends normal time unless
the match goes on to extra time, and −1 ends the match.

| Step | Minutes | Period | Flag |
|---|---|---|---|
| 0 | 0–5 | 0 | – |
| 1 | 5–15 | 0 | – |
| 2 | 15–30 | 0 | – |
| 3 | 30–45 | 0 | – |
| 4 | 46–50 | 1 | – |
| 5 | 50–65 | 1 | – |
| 6 | 65–80 | 1 | – |
| 7 | 80–88 | 1 | – |
| 8 | 89–90 | 1 | 1 (end of normal time) |
| 9 | 91–95 | 2 | – |
| 10 | 95–105 | 2 | – |
| 11 | 106–110 | 3 | – |
| 12 | 110–118 | 3 | – |
| 13 | 119–120 | 3 | −1 (the end) |

So a simulated match gets 9 attacks in normal time, at most one goal
each. After the loop, its injuries and cards take the minute of a
random earlier step (`0x17271c`, `0x1727d0`). The 3D match makes about
10 attack-pattern tries a match (4–19; [`BPB_FORMAT.md`](BPB_FORMAT.md)).

With `long-matches` the getter calls a routine in the LMASTER code
segment first (`0xef3b0`), which maps the step to a record: steps 1,
2, 3, 5 and 6 each come twice, so normal time has 14 attacks (steps
0–13) and extra time follows as steps 14–18. A projection from the
attack counts, not a measurement: about 1.5 times the goals in both
kinds of match.

## Late in the match

Teams in 3D and quick matches score in the last minutes far more often
than in real football (Nexxus's report, 2026-12-22). Neither engine has
a par score: nothing sets a target score for a side, counts goals still
owed, or makes a goal likelier because the match is short of one. What
the 3D engine does have is three changes that switch on the score and
the clock, all from the 80th minute, and the strongest of them in the
last five minutes and added time.

**The score and the clock (confirmed, `GAMEPRG.REL`).** `0xaacc0`
returns the period of the match: 0 before the 30th minute, then 1 from
30, 2 from 45, 3 from 60, 4 from 70, 5 from 80 and 6 from 90 (the
float limits 1,800 to 7,200 seconds against the clock at G+0x8908;
added time and extra time are all 6). `0xaadd8` returns a side's goals
minus the other side's, which the callers clamp to −3 to +3.

**1. The computer changes formation** (`0xbf448`, called from
`0xbab4c`). The table at `0x2491a8` (7 periods × 7 goal differences,
u32) picks which of the side's three formations to use:

| Period | −3 | −2 | −1 | 0 | +1 | +2 | +3 |
|---|---|---|---|---|---|---|---|
| 0–2 (to the 60th minute) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 (60th) | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 (70th) | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| 5 (80th) | 1 | 1 | 1 | 0 | 2 | 2 | 0 |
| 6 (90th and later) | 1 | 1 | 1 | 0 | 2 | 2 | 2 |

So from the 80th minute a side one goal down moves to its formation 1
and a side one or two up to its formation 2. Which formation slot is
the attacking one is **inferred** (1 behind, 2 ahead); for which sides
the routine runs (only the computer's, or yours too) isn't traced. On
a change it calls `0xd8868` and sets the team's `+0x17c4`.

**2. A mode from the score and the clock** (`0xbc2d0`). The table at
`0x2740a8` (the same 7 × 7 layout, each value minus 1) gives a mode 0–4:

| Period | −3 | −2 | −1 | 0 | +1 | +2 | +3 |
|---|---|---|---|---|---|---|---|
| 0–1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 2 (45th) | 3 | 2 | 2 | 2 | 2 | 2 | 1 |
| 3 (60th) | 4 | 3 | 2 | 2 | 2 | 1 | 1 |
| 4 (70th) | 4 | 4 | 3 | 3 | 1 | 0 | 1 |
| 5 (80th) | 4 | 4 | 4 | 3 | 0 | 0 | 1 |
| 6 (90th and later) | 4 | 4 | 4 | 2 | 0 | 0 | 1 |

Mode 4 is behind late and 0 ahead late (the reverse of the
[match policy's](PBDATA_FORMAT.md#the-developers-staff-editors) tables
at `0x249500`, where 0 is behind). Three getters add a step for the
mode to a tactics value of the current formation and clamp the sum to
0–6 (the MMI `pmaxw`/`pminw` pair; capstone shows them as `.word`):

| Getter | Formation value (record from `0x14af00`) | Step by mode 0–4 | In the last five minutes |
|---|---|---|---|
| `0xbc3b8` | word `+0x14` (`0x14b580`) | `0x274170`: −2, −1, 0, +1, +2 | mode 0: −3; mode 4: +3 |
| `0xbc490` | word `+0x0c` (`0x14b540`) | `0x274188`: −2, −1, 0, +1, +2 | mode 0: −3; mode 4: +3 |
| `0xbc538` | word `+0x10` (`0x14b560`) | `0x2741a0`: +1, 0, 0, 0, −1 | mode 0: +3; mode 4: −3 |

Which of the 7 tactics sliders the three words are isn't traced. The
third feeds the line of play *f* ([The tendencies](#the-tendencies)),
set at each kick-off. The first two feed `0xbc0a0`, a distance the
team AI reads live from its phases (`0xbc060`, `0xf6630`): 5 m at
value 0 to 30 m at value 6 from `0xbc3b8`, plus 0 to 10 m from
`0xbc490` (0 up to value 3, then (value × 100 − 300) ÷ 3 tenths of a
metre). It is 5 m for one side at a penalty kick. A distance that
grows when behind looks like how far up the pitch the back line holds
(**inferred**).

**3. The last five minutes** (`0x9ce78`, **confirmed**). It is true
while the match state word (G+0x891c) is 3 or 7, or while the clock is
within 300 seconds (5 game minutes) of the end of period 2 or 6 of the
period table at `0x26c238` (5,400 and 7,200 seconds: the 90th and the
120th minute). The state word stays odd in added time
([`RAM_MATCH.md`](RAM_MATCH.md)), so 3 and 7 are probably the added
time of the second half and of extra time (**inferred**). While it is
true, a side in mode 0 or 4 takes the ±3 of the table above instead of
its usual step, so near the full range of a 0–6 slider: the side
behind pushes its line up as far as it goes, and the side ahead drops
to the deepest. A level match (mode 2 or 3) is not touched.

On a retail disc the 90 game minutes take 4 real minutes, so the five
minutes are about 13 real seconds plus the whole of added time.
Stamina also drains with the clock (`0x7aa1c`,
[Match length](#match-length)), so tired players meet these changes.
The match policy adds its own step (+2 to four sliders when behind,
−2 or −1 when ahead, from the 60th minute for the boldest policies)
through `0xd96e8`;
whether the getters above read sliders that already hold it isn't
traced, so the two may stack.

**Why that gives late goals (inferred).** A one-goal game in its last
minutes has one side in all-out attack with a high line and the other
packed deep: the leader invites pressure on its box, the chaser leaves
space behind it for a counter. Real teams do the same, but here the
swing is close to the slider's whole range and comes at once, for
every club, in every close game. That fits "like there's a par score":
it is not steering the score to a target, but the last minutes of a
close game are the least defended of the match. How many more goals
it makes has not been measured.

**Simulated matches (confirmed, `SIMPRG.REL`).** The simulator reads
the score only to decide extra time, the shootout and away goals
(`0x173178`, `0x173208`, `0x1733f0`, through `needExtraTimeCurrentGame`
and its neighbours). Its attack contest (`0x172e00`, `0x172eb0`,
`0x172f90`) compares a random value up to the attacking side's
strength (`+0x89c`) with one up to the defending side's (`+0x8a0`)
plus a bonus by attack kind (`0x246468`: 110 in open play, 20 at a set
piece, 80 for the third kind), with no input from the minute or the
score. The minute only comes from the step table
([Match length](#match-length)): a goal's minute is from-minute +
`fcEuroRand_Get0toI`(to − from), which returns 0 to *n* − 1 (executable
`0x111730`: (random × *n*) >> 16, and 0 when *n* < 2). So step 8
(89–90) always gives the 89th minute, and no simulated goal is ever
scored in the 90th minute or added time. Each of the 9 steps of normal
time has the same chance of a goal, which gives these shares of the
simulated goals in normal time (worked out from the disc's step table,
2026-12-24, not counted in played matches):

| Goals | Retail | With `long-matches` | Spread evenly |
|---|---|---|---|
| from the 80th minute | 22.2% | 14.3% | 11.1% |
| from the 85th minute | 15.3% | 9.8% | 5.6% |
| in the 89th minute | 11.1% | 7.1% | 1.1% |

The opening steps are short too (0–5, 46–50), so the
first minutes of each half are also over-full.

**No change is planned** (Nexxus's choice, 2026-12-24): the late goals
Nexxus sees are in the matches you play, not the simulated ones. What a
switch could do, were one wanted (a balance change, so in max's
`balance` group):

- Soften the last-five-minutes swing: change the six ±3 immediates at
  `0xbc408`/`0xbc40c`, `0xbc4e0`/`0xbc4e4` and `0xbc588`/`0xbc58c` to
  ±1 (or ±2), or make `0x9ce78` return 0. Close games would still be
  chased, only less wildly. It is one or two words in `GAMEPRG.REL`.
- Ease the mode table (`0x2740a8`) or the formation table (`0x2491a8`)
  so a one-goal margin only reaches mode 0/4 and the changed formation
  from the 85th minute or not at all.
- In the simulator, give steps 7 and 8 the same range (80–90), so the
  last attack's minute is spread over ten minutes; the attack count
  stays the same. This touches the table `long-matches` already
  reorders, so the two should be built together.

The trade-off is drama: late equalisers and winners are part of what
the game is like now, and a softer swing makes late comebacks rarer
too.

## Match ratings

Each player's match rating is stored ×100 by `PlGiTask::SetEval`
(`0x2119e8`, the u16 at the side block's `+0x1a`,
[`RAM_MATCH.md`](RAM_MATCH.md)). The two kinds of match compute it in
quite different ways, which is why 3D and quick matches rarely give
very high or very low ratings while simulated ones do (Nexxus's
observation, 2026-12-22).

**The 3D match** (**confirmed**). The live rating is a float in the
array at R+0x2b8c. Its setter (`0x778f0`) clamps every value to
4.0–9.0 (`max.s`/`min.s`). At full time (`0x3188`–`0x31b4`)
`GetEvalPointRev` (executable `0x213bf8`) rounds it to the half point
through the thresholds at `0x531400` (4.25, 4.75 … 8.75) and values at
`0x531428` (4.0, 4.5 … 8.5; 9.0 above 8.75). So a 3D rating is one of
11 values from 4.0 to 9.0. What moves the live value during the match
is not traced.

**The simulated match** (**confirmed**, `SIMPRG.REL 0x172840`–`0x172938`
and `0x173978`). Each player's rating is the sum of these, then
truncated to one decimal (`×10`, `cvt.w.s`, `×10`), with no clamp and
no rounding to the half point:

| Part | Address | Value |
|---|---|---|
| Base | `0x174258` | table `0x2464b0`[table `0x2464a0`[the player record's `+0x1b0`, 0–15] + `plMisc_GrowAge2Bonus`] ÷ 10: 5.6 for the weakest, 7.1 for the best |
| Result | `0x173ac8` | a win: +0.1 per goal of margin; a draw: 0; a loss: −1.0 + 0.1 per goal of margin |
| Form | `0x173ac8` | (the float at `+0x54` − 12000) ÷ 53535 − 0.5, halved: −0.25 to +0.25 |
| Playing time | `0x173ac8` | `+0x4c` 1: −1.0; 0: −0.2; else 0 |
| Keeper | `0x173bc0` | +0.2 per goal; a clean sheet +0.1, else −0.15 per goal conceded; after a shootout +0.5 for the winners' keeper, −0.2 for the losers' |
| Defender | `0x173c80` | +0.2 per goal; a clean sheet +0.05, else −0.1 per goal conceded |
| Midfielder | `0x173d50` | +0.2 per goal |
| Forward | `0x173d90` | +0.2 per goal, −0.1 without one |

The base comes from the player alone, not from how the match went,
so the best clubs' players start every simulated match at about 7
and a win lifts them higher. A goal adds 0.2 with nothing to cap it,
so a forward who scores three in a win can pass 8, where a 3D match
would stop at 9.0 and round. Under `long-matches` a simulated match
scores more goals, so these ratings rise with them.
`--mod sim-ratings` sends the simulator's rating through
`GetEvalPointRev` as well (4.0–9.0 in half points; the result ×10 still
picks the man of the match) and takes 0.6 off the base, 5.0–6.5
([`LMASTER_MOD.md`](LMASTER_MOD.md#improvements)).

## Still unknown

- Late in the match ([above](#late-in-the-match)): how many of the
  3D and quick matches' goals come from the 85th minute on, and in
  added time (not measured);
  which tactics sliders the formation words `+0x0c`, `+0x10` and
  `+0x14` are; whether `0xbf448` changes your own formation as well as
  the computer's; whether the getters' sliders already hold the match
  policy's step; what match states 3 and 7 are; and how long added
  time is (the `*LOSSTIME*` tables, [`GAME_DIR.md`](GAME_DIR.md)).
- Match ratings ([above](#match-ratings)): what drives the 3D live
  rating before its clamp (the callers of `0x778f0`), what the player
  record's `+0x1b0` (0–15), `+0x4c` and the float at `+0x54` hold, and
  whether a loss's +0.1 per goal of margin (a heavy defeat costing
  less than a narrow one) is a slip for −0.1.
- Match length ([above](#match-length)): what the `0x2902c8` value
  caps (added time is a guess), whether quick mode reads the byte, what
  sub-state `0x16ae18` tests, what `0x18eb04` and `0x196218` compute
  for, and what the third outcome of the simulator's roll
  (`0x172f90`) is.
- Tendencies ([The tendencies](#the-tendencies)): what the two checks
  that make the team's situation 3 or 4 test (`0xf5728`, `0xf5c18`),
  which tactics slider sets where situation 1 starts, which side
  `0xa9e20` picks at a penalty, which side's defensive line the press
  row uses, which distance the second press float is
  compared with (VU0 code), and what byte 1 of the per-side record at
  match data `+0x9764` (set from a match menu) does. No screen shows
  the tendencies (Nexxus's report), so an edit can only be seen in how
  a player plays; reading the match's parameter copy over PINE during a
  match would at least confirm that an edited value reaches it.
- How much each parameter changes what its readers do
  ([Who reads each parameter](#who-reads-each-parameter) gives the
  readers): what tells apart the kick kinds that share a builder
  ([The kind table](#the-kind-table): 3 and 4, the in-play pairs, the
  tackles), where kinds 27–29, 31, 34 and 35 (kick-off, penalty, goal
  kick) are first set, flag bits `0x200`–`0x2000` and kind 5,
  the 45 calls with no class, and the sources of parameters 5, 16 and
  24.
- Whether the match's two readers of the selection policy
  (`GAMEPRG.REL 0xd96e8` and `0xf3cb0`, `PlTeamData +0x4888`) were meant
  to read the match policy (`+0x4889`), which nothing reads (the word
  tables at `0xf3cb0` decide how many substitutions the computer
  makes). An in-game test could tell: change a computer club's
  manager's selection or match policy and watch its tactics and
  substitutions ([The four policies](PBDATA_FORMAT.md#the-developers-staff-editors));
  `--mod match-policy` makes the change.
- The computer's substitutions
  ([above](#the-computers-substitutions)): how often the routine runs,
  which game plan settings modes 0 and 1 at `PlTeamData +0x4988` are,
  what `0x1e4d28` checks, what roles `0xd4b38` returns, the three terms
  of the substitutions left, the other bits of the flag word at
  `+0x1174`, how a heavily injured player (bit 2, so never picked here)
  is replaced, what match state 6 is, and whether a light injury
  changes anything in the match.
- What the kind table's float (`GAMEPRG.REL 0x29f680`, second field)
  scales, and what the events `0x68`–`0x6d` that `PlayEffector` sends
  for corners and throw-ins start.

## Checking the claims

```bash
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1435a8 120 --sles ISO/SLES_541.51   # the parameter builder
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x9bdb8 40 --sles ISO/SLES_541.51     # the parameter getter
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x2940 8 --sles ISO/SLES_541.51       # the match length, 4
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1665c0 12 --sles ISO/SLES_541.51    # the clock's speed
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x173ef0 10 --sles ISO/SLES_541.51     # the step getter
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x172440 100 --sles ISO/SLES_541.51    # the step loop
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x172d08 120 --sles ISO/SLES_541.51    # the attack roll and contests
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xaacc0 70 --sles ISO/SLES_541.51     # the period and the goal difference
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x9ce78 40 --sles ISO/SLES_541.51     # the last five minutes
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xbc2d0 220 --sles ISO/SLES_541.51    # the mode and its three getters
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0xbf448 50 --sles ISO/SLES_541.51     # the formation change
```
