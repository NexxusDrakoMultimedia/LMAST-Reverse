<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Installing a mod

A guide for players: how to play a mod made with this project. Check
your disc, apply the patch, and keep your saves safe. Sections 1 and 2
need Python only for the optional commands shown; moving a career to
a modded disc (section 3) uses it. Section 4 is for people who build
a patch; the [README](README.md) covers setting the project up.

For help, and to share what you've made, there's the
[LMAST/SFCC English Fan Discord](https://discord.gg/7DNrGye9TZ).

## What you need

- The PAL disc of *Let's Make a Soccer Team!* (SLES-54151, v1.01), as
  an `.iso` that matches the Redump dump
  ([disc 12334](https://redump.info/disc/12334/)), or a CSO/ZSO/CHD of
  it if you use this project's tools (below).
- PCSX2.
- An xdelta patcher, such as Delta Patcher or xdelta UI.
- The mod's patch (`.xdelta`).

A patch only holds the changed bytes, so it works on exactly one
image: the Redump one.

## 1. Check your disc

Your `.iso` must match these values:

| | |
|---|---|
| Size | 3,548,184,576 bytes |
| CRC-32 | `1c34e97e` |
| MD5 | `adadf32f4fd418b60632813b011c3388` |
| SHA-1 | `78771805294c924b68fe4aa01ad52f70229abb9d` |

Any hashing tool works. With this project's tools:

```bash
python SRC/extract_disc.py verify "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso"
```

**A compressed image (CSO, ZSO, CHD) won't patch in Delta Patcher.** It
stops with "The file you are trying to patch is not the right one".
Decompress it to `.iso` first, check the hashes, then patch. This
project's tools read these images directly, so you can also check one
and apply the patch to it, which gives a patched `.iso`:

```bash
python SRC/cso.py check disc.cso
python SRC/chd.py check disc.chd
python SRC/vcdiff.py apply disc.chd mod.xdelta modded.iso
```

A CHD takes about ten minutes, since these tools decode it in Python. A
CHD made with zstd compression needs Python 3.14 or later.

## 2. Apply the patch

In Delta Patcher, choose your `.iso` as the original file and the
`.xdelta` as the patch, then apply. Keep a copy of the original image:
other mods need it too. Or, with this project's tools:

```bash
python SRC/vcdiff.py apply disc.iso mod.xdelta modded.iso
```

Then boot the patched image in PCSX2 as usual. If the patcher refuses
your image, it isn't the Redump one: check the hashes again.

## 3. Your saves

### A modded disc can have its own saves

A mod built with the `saves` group (`--mod-saves`; the LMASTER Mod's
full and max editions always have it) saves to different folders on the
memory card:

| | Original game | LMASTER full | LMASTER max |
|---|---|---|---|
| careers | `BESLES-54151-G000` and up | `BESLES-54151-F000` and up | `BESLES-54151-M000` and up |
| VS data | `BESLES-54151-C000` | `BESLES-54151-V000` | `BESLES-54151-V000` |

A build that is not one of those two editions but has `--mod-saves` uses
`-M` for careers when it turns on any switch of the difficulty groups,
and `-F` otherwise.

The original game never sees these saves, and the modded game never
sees the original's, so a mod can't spoil your original careers.
Importing a Virtua Pro Football edit player still works. Details:
[`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#separate-saves-for-a-modded-disc).

A mod built without it uses the normal folders. Use a separate memory
card for it, or keep a copy of your card.

Savestates never carry between two different discs, original or
modded: use the memory card.

### Taking a career over to a modded disc

A disc with the third tier (LMASTER full and max) changes the save's
layout, so an older career won't load as it is. `save.py convert` can
carry one over, from a save made on the season's last turn (late June,
turn 95), and then `rename` it to `-F` or `-M` as below. A converted
career has played its first third-tier season's start in the game
([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#converting-a-career-to-the-third-tier)).
A career from the original game plays on under the rules of any other
mod.

To carry a career to a `--mod-saves` disc, copy it to the modded name.
The original stays as it is.

- On a **folder card** (a folder named `<card>.ps2`):

  ```bash
  python SRC/save.py rename <card>/BESLES-54151-G003 <card> F
  ```

  copies `BESLES-54151-G003` to `BESLES-54151-F003` (give `M` for
  `-M003`). Without a letter, `rename` takes a modded save back to the
  original name.
- On a **card file** (a single `.ps2` file):

  ```bash
  python SRC/ps2mc.py copy Mcd001.ps2 Mcd001-new.ps2 BESLES-54151-G003 BESLES-54151-F003
  ```

  then use `Mcd001-new.ps2` as the card (`ps2mc.py` never changes the
  card it reads).

### PCSX2 patches

PCSX2 names a game's settings, savestates and `.pnach` patches by its
serial and a CRC of the executable. A mod that changes the executable
gets its own CRC (the patcher prints it at the end of a build), so a
`.pnach` made for the original, such as the widescreen patch
([`WIDESCREEN.md`](DOC/WIDESCREEN.md), named for the original's
`SLES-54151_3CB245D5`), won't load on it. Copy it under the new CRC's
name to try it; that hasn't been tested.

### Editing a save

The save editor opens a career on either kind of card; see
[`USAGE.md`](USAGE.md#the-save-editor). **Close the game in PCSX2
first**, so it doesn't write the card over your edit.

## 4. Building a patch

For people who make the mod. Set the project up as the README says,
then build a modded image from the Redump one:

```bash
python SRC/patch_disc.py patch disc.iso lmaster.iso --mod lmaster-full --copies --dat DAT
```

`--copies` and `--dat` are needed for LMASTER classic, full and max.
Some of their switches change files the game also keeps copies of
(the third tier, the real names, LMAST Realism, the player editor,
Team Stats, the position badges, the restored scenes and the Nexxus
sponsors), and the patcher finds those copies through `DAT/`.
`python SRC/patch_disc.py switches` marks each of them "needs
--copies". Lite needs neither option.

`--mod` takes an edition, a group or a single switch, or several
separated by commas (`--mod lmaster-lite,harder-economy`). There are
four editions, and Nexxus's stream build:

| Edition | What it is |
|---|---|
| `lmaster-lite` | the bug fixes and the restorations of cut content: the first seven groups below. Careers keep the original game's save folders |
| `lmaster-classic` | lite, plus `names`, `stadiums`, `graphics`, `eras`, `players`, `sponsor-variety` and `information`: everything that keeps a career's save as the original game has it. Careers keep the original save folders, and load on the original disc and back |
| `lmaster-full` | classic, plus `leagues`, `stadium-capacity`, `full-fixes`, `saves`, `easter-eggs`, `even-balance` and `cut-scenes` |
| `lmaster-max` | full, plus the difficulty groups `harder-economy` and `balance` |
| `lmaster-max-nexxus` | max, plus `nexxus-streams`: Nexxus's own stream build ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-drako-streams)) |

LMASTER max is the hard edition, made to punish mistakes: money is
tight, reputation is slow to earn and quick to lose, and a bad season
can drag the next one down with it. For the original game's difficulty
with the fixes and new content, choose full.

Each group holds the switches of one feature:

| Group | In | What it does |
|---|---|---|
| `training-fixes` | lite | training camps, drill names, match growth of position familiarity, the salesman's items and the coach's training plan work as intended |
| `injury-fixes` | lite | two injury-table errors fixed |
| `club-fixes` | lite | season tickets, PR event odds, popularity, moving advert boards, the crest editor's missing layer parts, computer clubs' fatigue capped as auto-rest caps yours, and sponsor fees in whole £20,000s |
| `match-fixes` | lite | the rival's manager, pressing, the computer's substitutions, the manager's match policy, a much stronger club's tactics, through balls for both sides, a dribble kept 3 m inside the lines (so a throw-in's receiver no longer pushes the ball straight out), a pass that runs past its receiver chased by the nearest team-mate, attack patterns drawn without repeats, the attack moves and basic moves the retail game never loads, and the Virtua Pro Football import |
| `text-fixes` | lite | wrong lines in the game's text, and the game speaking of you, the club owner, as they/them in every language |
| `title-screen` | lite | a banner on the title screen naming the LMASTER Mod, its version and its edition, the project's contributors and Ko-fi supporters at the end of the credits roll, and LMASTER intro screens before the title |
| `restorations` | lite | cut content brought back: the injury condition lines, main-sponsor negotiation and the Renew Mobile Site PR event |
| `leagues` | full | a third tier under each second division, shown in the Information menu, balanced league schedules, and the national cups a turn earlier |
| `names` | classic | real names for leagues, clubs, stadiums and national teams, and your club's stadium named after you |
| `stadiums` | classic | every club at a ground of its real size, with sponsor boards, the bigger grounds showing the bigger sponsors |
| `stadium-capacity` | full | the Special stadium holds 100,000, not 110,000 |
| `graphics` | classic | LMAST Realism's crests and match pictures, the game's main text and the position badges in Roboto Condensed (with the player's main position in detail on his page), and up to 12 digits of money |
| `eras` | classic | club and sponsor eras: computer clubs change manager every three seasons (`club-eras`), and their kits, suppliers and sponsors with their strength (`club-kits`), the third tier's clubs included ([details](DOC/LMASTER_MOD.md#club-eras)); sponsors' fortunes rise and fall every three seasons (`sponsor-eras`, [details](DOC/LMASTER_MOD.md#sponsor-eras)) |
| `players` | classic | at the year start the game offers to make an edit player in its own editor, as the Japanese release does, whatever VPF Import is set to (answering No to loading a Virtua Pro Football player builds one from scratch); a loaded Virtua Pro Football player whose name, nation and position match a legend's becomes that legend; and a legend's name matches whatever case its accented letters are typed in |
| `information` | classic | a Team Stats heading in the Information menu shows your club status and its limit, your status rank, club rank and popularity rank, your world ranking points and the difficulty, each with what it means; and a player's details show the home and overseas popularity of the players in your squad |
| `full-fixes` | full | the salesman's special coach teaches the attack patterns for 8 turns (full and up only, since its saved flag would stay set on the retail disc) |
| `saves` | full | the modded disc's own save folders (`--mod-saves`) |
| `cut-scenes` | full | scenes cut before release, played again: the secretary's word that June ends the season, her tour of the Facilities Dept., one notice for two or three players hurt at once, an agent who remembers you, and a player back from losing a final or winning through the qualifiers with his nation ([details](DOC/LMASTER_MOD.md#restored-scenes)) |
| `even-balance` | full | a new club starting last in the world ranking, and first divisions whose weakest clubs keep a higher club rank, so promoted clubs go straight back down less often ([details](DOC/LMASTER_MOD.md#improvements)) |
| `sponsor-variety` | classic | the sponsors offered to you drawn from a list shuffled whole, so the same ones don't come up again and again (`sponsor-shuffle`, [details](DOC/LMASTER_MOD.md#sponsor-offers)) |
| `easter-eggs` | full | two Easter egg main sponsors, Nexxus Drako Multimedia and Nexxus Drako Gaming, with their logos, boards at your own ground and a discount on an audio room or on setting up a club base in Oceania ([details](DOC/LMASTER_MOD.md#nexxus-sponsors)) |
| `harder-economy` | max | dearer facilities and advertising, smaller sponsor and TV fees, fewer season tickets sold |
| `balance` | max | more long injuries, dearer transfers, camps, tours, PR and overseas bases, slower reputation that an off year can lose (and a rival that stays at the top when you fall), computer clubs fresh all season, players who can grow to their full ability (with the top clubs keeping up), clubs using their attack patterns more often, longer matches (3-minute halves, and more attacks in simulated matches), simulated matches rating players as 3D ones do, players no longer running back toward their own goal with the ball or circling a ball that lies still, defenders finding a man they have lost again and stepping in when a team-mate is beaten, forwards waiting level with the last defender instead of just offside, and your world rank deciding the size of the sponsors offered to you, the scouts' finds and the Transfer List, whose bands get steeper (`sponsor-offers`, `world-standing`, `transfer-stars`, [details](DOC/LMASTER_MOD.md#sponsor-offers)) |
| `nexxus-streams` | max-nexxus | the English commentator credited as Nexxus Drako, the rival club and its owner called The FRC, and your stadium named Nexxus Drako Multimedia Arena ([details](DOC/LMASTER_MOD.md#nexxus-drako-streams)) |
| `test-tools` | none | the tutorial skip, the developers' debug menu and frequent attack patterns, for testing |

Some switches need files that are not in this repository:

- **The Roboto Condensed font** (`RobotoCondensed[wght].ttf`) for
  `modern-font` and `modern-badges` (group `graphics`) and
  `title-banner` (group `title-screen`): give it with `--font <file>`
  (which also turns on `modern-font`), or the patcher finds
  it in a LMASTER-Mod clone's `fonts` folder beside this project or in
  your system's fonts.
- **The Noto Sans JP font** (`NotoSansJP[wght].ttf`) for `modern-font`
  on the Japanese release (the kana and kanji): `--font-jp <file>`, or
  the patcher finds it in the same places.
- **The LMAST Realism pack** for `realism` (group `graphics`): a clone
  at `../LMAST-Realism`, or `--realism <folder>`.
- **The Nexxus logos** for `nexxus-sponsors` (group `easter-eggs`):
  the `logos` folder of a LMASTER-Mod clone beside this project, or
  `--logos <folder>`.
- **The banner's version** (optional): `--version <x.y.z>`, else the
  `VERSION` file of a LMASTER-Mod clone beside this project. Without
  one the banner shows only the edition. `--test-build` makes it read
  TEST BUILD instead, for a disc that is not a release.

An edition or group that holds `modern-font`, the banner, `realism`
or `nexxus-sponsors` leaves it out, with a note, when its file is
missing. Naming the switch itself, as in `--mod modern-font`, without
its font file is an error.

`python SRC/patch_disc.py switches` prints every edition, group and
switch with a line on what it does, and
[`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels) has the
details. The mod editor does the same through File > Build disc
([`USAGE.md`](USAGE.md#building-a-disc-or-a-patch)).

Then make the patch to share:

```bash
python SRC/vcdiff.py make disc.iso lmaster.iso lmaster.xdelta
```

It prints the SHA-1s of the original, the result and the patch; give
players the result's SHA-1 so they can check their patched image.
Share only the `.xdelta`, never the disc image or files from it
([`REBUILD.md`](DOC/REBUILD.md#sharing-a-mod)).
