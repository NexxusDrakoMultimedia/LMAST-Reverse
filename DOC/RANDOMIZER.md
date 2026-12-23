<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The randomizer (`randomize.py`)

One short string gives everyone the same randomized game, for challenge
runs, races and possible speedrun categories (Nexxus's plan,
2026-12-11). `SRC/randomize.py` makes the random data through the
existing writers and builds it into LMASTER full with `patch_disc.py`
(Nexxus's choice, 2026-12-13). The PAL release only, so far.

## The run string

```text
LMR1-0.11.0-SLAFPKME-1234ABCD
```

| Part | Meaning |
|---|---|
| `LMR1` | the randomizer's own version. It goes up whenever the same seed would give a different result |
| `0.11.0` | the LMASTER version the disc is built with. `build` stops if the LMASTER-Mod clone is another version |
| `SLAFPKME` | the [parts](#the-parts) that are randomized, one letter each |
| `1234ABCD` | the seed, 8 hex digits |

Each part draws from its own stream of random numbers, made from the
seed and the part's name with the generator of `lmseed.py`
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-lmaster-seed)). Turning a part
on, or adding a new part later, never changes what another part does.

The version in the string names the release, not the commit. The tools
between two releases can build a different disc from the same string, so
a race should use a released version, and compare the SHA-256 that
`build` prints.

## The parts

| Letter | Part | What it does |
|---|---|---|
| `S` | squads | deals the players of every computer club out again |
| `L` | leagues | starts each club in a random place of a random division |
| `A` | abilities | swaps players' abilities with others of their position |
| `F` | fixtures | changes the order each league's clubs meet in |
| `P` | sponsors | draws the clubs' sponsors, the advert boards and the sponsors' fortunes again |
| `K` | kits | the clubs swap kits, and later seasons' kits are drawn again |
| `M` | managers | the clubs swap managers, and later ones are drawn again |
| `E` | economy | turns each switch that changes money on or off |

`new` turns every part on; `--parts SLK` picks some. Your own club, the
players it can start with, the rival and its sponsors, ground and
players stay as they are in every part (Nexxus's rule for the rival).

**Squads.** Each of the 10,975 squad slots of `OTEAMMEMBER.TBB` (439
clubs of 25, [`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md)) gets a random
player whose main position is that of the player who held it. So every
squad keeps its shape, with as many goalkeepers as before, and every
player still has exactly one club. A player's age goes with him; the
shirt number and the contract's years stay with the slot. The free
agents and the 18 clubs of the third tier, which `third-tier` adds at
the build, are left alone.

**Leagues.** The 242 clubs of the six nations' first and second
divisions trade places at random, across nations and divisions, as many
`initteam.py swap`s would
([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md#swapping-clubs)). A club takes
all of its new place: last season's finish there, and with it
the promotion, relegation and cup places of the first season, and that
place's club rank and world ranking points in `PLRESOURCESIM.PAC`
(Nexxus's question, 2026-12-24). It keeps its name, ground and players.

The ranks move because a computer club's strength in a match follows its
club rank more than its players
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#a-computer-clubs-players-in-a-match)),
and each year end gives every club the rank of its place in its division
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)). A big club that
kept its rank in a second division would tower over it for one season
and then lose the rank anyway. This way every division starts as strong
as in the retail game, and the sponsors, kit suppliers and later managers,
which LMASTER picks by world ranking, fit a club's new place.

**Abilities.** Players swap their whole playing profile: rank, abilities,
positions, preferred foot, skills, play styles, tendencies, potential,
growth and the club status they ask for. Name, nationality, age, body,
looks and character stay. A player only swaps with one of the same main
position, and in two groups: the 10,975 players of the computer clubs,
and 14,060 free agents. So there are as many stars in the leagues as
before, but nobody knows who they are. The number of players of each rank
and position doesn't change, so the executable's table of them
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) stays right.

**Fixtures.** In each national league the clubs change places in the
fixture list, after `league-balance` has built it. The rounds, the return
games and the runs of home and away games stay as good as LMASTER made
them ([`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md)); only who meets whom
when is new. The cups keep their draws, which the game makes itself.

**Sponsors, kits and managers.** These are the choices LMASTER already
draws from its own seed ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-lmaster-seed)).
The run's seed takes its place, through `patch_disc.py --reroll`. That
alone would leave the first seasons' kits and managers alone, so the
clubs with a generated kit (not the licensed ones, whose kits are
textures of their own) also swap whole kits, and the 439 clubs swap
managers.

A few seeds would give the sponsors' formula bad numbers: about 1 in 10
left some clubs with the same one or two sponsors for good (400 seeds
tried). `patch_disc.py` passes over those and draws again.

**Economy.** A coin toss each for 14 switches: `facility-tiers`,
`wider-tickets`, `dearer-ads`, `sponsor-fees`, `tv-fees`,
`season-demand`, `overseas-bases`, `transfer-fees`, `fanbase`,
`merch-costs`, `pr-costs`, `camp-costs`, `tour-costs` and
`sponsor-offers` ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)).
Full has none of them and max has them all. `show` lists the ones a run
turns on.

## Building

```bash
python SRC/randomize.py new
python SRC/randomize.py show LMR1-0.11.0-SLAFPKME-1234ABCD
python SRC/randomize.py build LMR1-0.11.0-SLAFPKME-1234ABCD disc.iso random.iso
```

The mod editor's Randomizer tab does the same with a box per part
([`USAGE.md`](../USAGE.md#building-a-randomized-disc)).

`new` prints a string with a random seed. `build` takes the retail disc
image and checks that it is the Redump one. It needs LMASTER full's
font, Realism pack and logos ([`INSTALL.md`](../INSTALL.md#4-building-a-patch)),
from the LMASTER-Mod and LMAST-Realism clones beside this repository or
from `--font`, `--realism` and `--logos`. A missing one stops the build,
because the disc would differ from everyone else's.

It builds in two passes: the randomized files go into a copy of the
disc first, then LMASTER full over it. `third-tier` makes its own
`OTEAMMEMBER.TBB` and `PLRRSRC_INITTEAMDATA.TBB` from the ones the disc
holds, so in one pass the two would write the same file. The fixtures,
sponsors, later kits and managers, and the economy are part of the second
pass. The build's manifest goes beside the disc as
`<out>.manifest.json`.

The title screen's banner shows the run string instead of the version
and edition. Careers are saved to `BESLES-54151-Rnnn`, apart from every
other edition's. Every randomized disc uses the same letter, so start a
new game for each run: a career from another run holds that run's
leagues and squads.

`data` writes only the files of the first pass, to look at with the other
tools.

A build takes about 20 minutes, most of it LMASTER full's own pass
(measured with two builds running at once).

**Tested** (2026-12-24): `LMR1-0.11.0-SLAFPKME-1234ABCD` built twice gave
the same image, byte for byte. Read back from it, the disc holds what the
seed gives for the 439 squads, the divisions, ranks and managers, every
player's profile, all 661 kits, and the tables of the later kits and
managers. All 28 national leagues, the third tier's among them, keep their
rounds in order. The era plans were built for 70 seeds and kept their
rules.

## Still unknown

- Not seen in the game yet ([`TESTING.md`](../TESTING.md#the-lmaster-mod)).
- What a computer club does with more foreign players than usual. The
  shuffle ignores nationality; no limit was found on a computer club's
  starting squad, but its signings have one
  ([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md)).
- Whether the game's own random numbers make two runs on the same disc
  differ. They probably do, so a fixed category needs a way to fix them
  as well ([`TODO.md`](../TODO.md#the-lmaster-mod)).

## Checking the claims

`info` makes each part for three fixed seeds and checks that nothing is
lost, used twice or changed outside the part: every player has one club,
every place its club and rank, every ability profile one player, every
kit and manager one club, and each league's rounds are as good as before.
It also compares each result with a frozen CRC-32, so a change that would
break old strings shows as `!!`. Letters after the folder check only
those parts.

```bash
python SRC/randomize.py info DAT
python SRC/randomize.py info DAT LF
```
