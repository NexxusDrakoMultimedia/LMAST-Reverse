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
LMR1-0.11.0-S-1234ABCD
```

| Part | Meaning |
|---|---|
| `LMR1` | the randomizer's own version. It goes up whenever the same seed would give a different result |
| `0.11.0` | the LMASTER version the disc is built with. `build` stops if the LMASTER-Mod clone is another version |
| `S` | the parts that are randomized, one letter each |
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

**Squads.** Each of the 10,975 squad slots of `OTEAMMEMBER.TBB` (439
clubs of 25, [`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md)) gets a random
player whose main position is that of the player who held it. So every
squad keeps its shape, with as many goalkeepers as before, and every
player still has exactly one club. A player's age goes with him; the
shirt number and the contract's years stay with the slot.

Left alone: your own club, the free agents, and the 18 clubs of the
third tier, which `third-tier` adds at the build. A strong club's squad
is no longer strong: the clubs' own records (their rank, budget and
tier) are not changed, only who plays for them.

## Building

```bash
python SRC/randomize.py new
python SRC/randomize.py show LMR1-0.11.0-S-1234ABCD
python SRC/randomize.py build LMR1-0.11.0-S-1234ABCD disc.iso random.iso
```

`new` prints a string with a random seed. `build` takes the retail disc
image and checks that it is the Redump one. It needs LMASTER full's
font, Realism pack and logos ([`INSTALL.md`](../INSTALL.md#4-building-a-patch)),
from the LMASTER-Mod and LMAST-Realism clones beside this repository or
from `--font`, `--realism` and `--logos`. A missing one stops the build,
because the disc would differ from everyone else's.

It builds in two passes: the randomized files go into a copy of the
disc first, then LMASTER full over it. `third-tier` makes its own
`OTEAMMEMBER.TBB` from the one the disc holds, so in one pass the two
would write the same file. The build's manifest goes beside the disc as
`<out>.manifest.json`.

`data` writes only the randomized files, to look at with the other
tools.

A build takes about 20 minutes, most of it LMASTER full's own pass
(measured with two builds running at once).

**Tested** (2026-12-24): `LMR1-0.11.0-S-1234ABCD` built twice gave the
same image, byte for byte. Read back from it, `OTEAMMEMBER.TBB` holds
the seed's 439 squads and the third tier's 18 clubs after them.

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

`info` shuffles the squads for three fixed seeds and checks that every
player is still used once, that no slot changed position, and that the
ages, shirts and contracts went where they should. It also compares
each result with a frozen CRC-32, so a change that would break old
strings shows as `!!`.

```bash
python SRC/randomize.py info DAT
```
