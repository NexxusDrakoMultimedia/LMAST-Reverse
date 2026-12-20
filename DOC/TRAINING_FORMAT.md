<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# `PARAM/TRAINING_LIST.TBB`: training, growth and decline

The numbers behind training: how much each practice menu trains each
ability and how tiring it is, what the facilities and training camps
add, how a match grows a player by position, and how abilities decline
with age. The file is a TBB1 file ([`TBB_FORMAT.md`](TBB_FORMAT.md)) of
13 tables of signed bytes (line size 1). Copies sit in entry 10 of
`PRELOAD/SIMFILE0`–`6.PAC`.

`python SRC/training.py info DAT/PARAM` checks every table.
`python SRC/training.py show DAT/PARAM/TRAINING_LIST.TBB team 8` prints a
row with its abilities named. `set` edits values ([below](#editing)).

## Who reads it

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x159b00` | (training module) | picks the load list `0x23d618` (`Training_list.tbb`, `Camp_list.tbb`) during a camp (`pwkSche_CheckCampTearm`), else `0x23d690` (`Training_list.tbb` alone). **confirmed** |
| `SIMPRG.REL 0x159998` | (training module, vtable `0x20f3b4`) | takes the resource (`CFcEuro_Common::GetResourceHandle(0)`) and keeps a pointer to each table (`CTblData::GetDataHeadPoint`): table 0 at `+0x48`, 1 `+0x4c`, 10 `+0x50`, 3 `+0x54`, 4 `+0x58`, 5 `+0x5c`, 6 `+0x60`, 7 `+0x64`, 8 `+0x68`, 2 `+0x6c`, 9 `+0x70`, 12 `+0x74`. **confirmed** |
| `SLES 0x246540` | (before `pwkMatchGrow_Grow`) | loads `Training_list.tbb` by name and returns table 11 for `pwkMatchGrow_Grow` (`0x2465f8`, the call at `0x2466a0`). **confirmed** |

## The tables

Columns 0–63 of the wide tables are the 64 abilities (`PlAbilNo`, named
in [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#abilities-and-the-detail-screen));
the module's loops run over `0x40` of them (`0x1589b4`). All values are
signed bytes (`lb`) except tables 2 and 9 (`lbu`).

| Table | Name (`training.py`) | Rows × columns | Row is | Accessor | **confirmed** |
|---|---|---|---|---|---|
| 0 | `team` | 29 × 65 | practice number 0–28 | `0x159fb8`: row × 65 + column | yes |
| 1 | `practice` | 110 × 65 | practice number 29–138 | `0x15a070`: (number − 29) × 65 + column, numbers below `0x1d` give 0 | yes |
| 2 | `group` | 64 | ability | `0x15a0a0`, `0x15a128`: 0 physical, 1 skill, 2 mental | yes |
| 3–5 | `decline_physical`, `decline_skill`, `decline_mental` | 16 × 25 | growth type | `0x159eb0`, `0x159ed8`, `0x159f00`: type × 25 + age − 16 | yes |
| 6 | `stadium` | 16 × 71 | stadium equipment | `0x159d3c` | yes |
| 7 | `clubhouse` | 36 × 71 | club-house equipment | `0x159cd8` | yes |
| 8 | `youthhouse` | 18 × 71 | youth-house equipment | `0x159ce4` | yes |
| 9 | `staff` | 64 | ability | `0x159b68`, `0x15ab58` | yes |
| 10 | `camp` | 87 × 65 | camp type | `0x15a040`: row × 65 + column | yes |
| 11 | `match` | 13 × 65 | pitch position | `pwkMatchGrow_Grow` `0x246830` | yes |
| 12 | `youth` | 28 × 65 | youth practice menu | `0x15ac48`: row × 65 + column | yes |

### Practices (tables 0 and 1)

A practice number (`PlPracNo`) is one of the 139 training menu items. Their
labels are in the developers' manager editor (`DEBUGPRG.REL 0x105b8`, a
list of 139 pointers); `training.py` gives them with English names:

| Numbers | What |
|---|---|
| 0–7 | the systems 3-4-3 … 5-4-1 |
| 8–28 | team training: direct play, possession, centre and side attack, combinations A–E, pressing, covering, offside trap, speed, power, stamina, practice match, teamwork, set plays, conditioning, rest, extra rest |
| 29–31 | growth policies: develop strengths, balanced, cover weaknesses |
| 32–51 | forward, defender, keeper, physical and mental practice |
| 52–73 | play styles |
| 74–138 | individual drills, physical training, therapies and lectures |

Each column 0–63 is what the practice adds to that ability's growth;
column 64 is its fatigue, passed with the facility and manager fatigue
factors to `plPinfo_CalcPracTired` (`SLES 0x21a860`, called at
`SIMPRG.REL 0x159118`, after the row lookups from `0x1590c8`). The team
menus conditioning, rest and extra rest (26–28) and the recovery drills
and therapies have negative fatigue; those three team menus train
nothing.

Practices 12–16 (combinations A–E) don't use their own rows: `0x159f28`
reads my-team data `+0x489f` + (number − 12) and uses row 12 + (value −
1) ÷ 6 when the value is 1–30, and nothing otherwise.

**Empirical**, checked against the names: the drills raise the
abilities their names say (shooting raises shot skill, acceleration
training pace and acceleration, leadership leadership), and every row
with negative fatigue is a rest, recovery or therapy menu. In PAL's
European languages the names of drills 74–86 are one message early, below.

#### Drills 74–86: PAL's names are one early

The name of practice *n* (29–138) is message 971 + *n* of category 801
(`pwkGUtl_PlPracNo2MsgID`, SLES `0x245bd8`: *n* + `0x3cb`; below 29 the
number itself). In the Japanese names (`801_0.mbb`, on both discs)
practice 74 is ダミー "dummy", 75 is pinpoint shooting and 86 king of
dribbling, and there is no jackknife. Every row of table 1 fits those
names. PAL's European names (`801_1`–`6.mbb`; French, German, Italian
and Spanish the same) are one message early, and 1057 (practice 86) holds
an added "Jackknife":

| Practice | Japanese name (`801_0`) | PAL English name (`801_1`) | What its row trains |
|---|---|---|---|
| 74 | ダミー dummy | Shot training. | nothing (all zero, no fatigue) |
| 75 | ピンポイントシュート pinpoint shooting | Pass training. | shot skill and technique +15 |
| 76 | ベルベットパス velvet pass | Dribble training | short and long pass, cross +10 |
| 77 | テクニカルドリブル technical dribbling | Set pieces training. | dribble pace and skill +15 |
| 78 | フリーキックオフェンス free kick attack | Train all aspects. | placekick +20, cross +10 |
| 79 | オフェンス総合練習 all-round attack | Long-range shot training. | +2 to +5 in most attacking abilities |
| 80 | ロングシュート long shots | Direct shot training. | kick strength, shot skill +15 |
| 81 | ダイレクトシュート first-time shots | Target man training. | shot technique +15, nerve +5 |
| 82 | ポストプレイ post play | Train for the drifting run. | ball keeping +15, contact strength +10 |
| 83 | プルアウェイ pull away | One-on-one finishing. | vision, acceleration +10 |
| 84 | 1対1シュート 1-on-1 shooting | "Cannon Shot" training. | shot skill +20, technique +10 |
| 85 | キャノンシュート cannon shot | "King of Dribble" training. | kick strength +15, shot technique +10 |
| 86 | キングオブドリブル king of dribbling | "Jackknife" training. | dribble skill +20, dribble pace +10 |

From 87 (ball touch) the names agree again. No coach teaches drill 74 in
either release (the drills a coach can teach, `+0x54` of the 3,000
managers in `PBDATA_EU.PAC`, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md):
75 is listed 172 times, 76 352 times, ... 86 18 times, 74 never).
Drills 52–138 are the ones coaches teach, so the dummy should never be
offered (how the menu builds its list isn't traced). So the table and the
coaches follow the Japanese numbering, and in PAL each drill 75–86 shows
the next drill's name: the drill named "Pass training." trains shooting.
The Japanese disc's English slot has the right numbering (1045 missing,
1046 "Shoot" ... 1057 "King of Dribble").

PAL's order is that of an older list of 13 drills with jackknife and no
dummy: the developers' manager editor (`DEBUGPRG.REL 0x105b8`, both
releases) and category 700 messages 8222–8234 (both releases; what reads
them isn't traced).

`python SRC/patch_disc.py patch <image> <out> --mod drill-names` moves
messages 1045–1056 to 1046–1057 in `801_1`–`6.mbb` and their copies in
`PRELOAD/SIMFILE1`–`6.PAC` (entry 28), so each drill shows its own
name; the jackknife name goes to 1045, which is never shown, and the
files keep their sizes ([`LMASTER_MOD.md`](LMASTER_MOD.md)).
**Tested in PCSX2** (Nexxus's report): coach R.Bloemzaad teaches drills 76
and 62; drill 76, whose row trains short pass, long pass and cross +10,
reads "Dribble training" on the retail disc and "Pass training." on
`LMAST-test-drills.iso`. The coach was found in a career's staff
candidate list read from a save state (block 1 `+0x9ac8`). `python
SRC/training.py show DAT/PARAM/TRAINING_LIST.TBB
practice` prints the rows; `python SRC/mbb.py dump DAT/MESSAGE/MES.PAC
--cat 801` the names.

### Groups and staff (tables 2 and 9)

Table 2 puts each ability in a group (`0x15a0a0`): 0 physical (abilities
19–25), 1 skill (0–18, 33–44, 59–63), 2 mental (26–32, 45–58). The
group picks which growth type and growth coefficient apply
(`pwkGUtl_GetPhysical/Skill/MentalGrowCoe`, `0x159e50`–`0x159e90`).

Table 9 gives the staff ability (0–47,
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) that coaches each ability: dribble
coaching for the dribbling abilities, speed for pace and acceleration,
the system coaching for each system. `0x159b68` reads that ability of the
manager (my-team data `+0x48be` + n), `0x15ab58` of the youth team's
coach (youth data `+0x3f6a` + n); from 50 up it adds (value × 0.2 − 1) %.

### Decline with age (tables 3–5)

Row = the player's growth type (`PlPinfo +0x1e2`, `+0x1e3`, `+0x1e4`, the
database's physical, skill and mental growth types), column = age − 16.
`0x15a128` uses the table of the ability's group and only below age 41
(`0x15a144`); `0x159284` passes the result, negated and scaled, to
`pwkGUtl_AddExp`, so it is taken from the ability's experience. The disc's
values run from 0 when young to 5–7 from the late twenties on.

### Growth types and age

Not in this file, but it decides how much a practice gives: the growth
coefficient, a table of unsigned bytes at SLES `0x54dd18`, 16 growth
types × 25 ages (16–40). `pwkGUtl_GetPhysical/Skill/MentalGrowCoe`
(`0x245ef8`–`0x245f58`) read it at the player's growth type for the
group (`PlPinfo +0x1e2`–`+0x1e4`) and age − 16; `SIMPRG.REL 0x15a0a0`
picks the group from table 2. The weekly training gain of each ability
is multiplied by 1 + coe ÷ 10 (`SIMPRG.REL 0x1597bc`), so a coefficient
of 10 doubles it and 0 leaves the plain gain. All **confirmed**.

- Types 0–14 peak at exactly 10; type 15 never goes above 8, and is 8
  from 23 to 31.
- The career totals are nearly equal: 83–88 for types 0–11, 95 for
  types 12–15 (two peaks each, except 15). An early type spends them in
  fewer years.
- The same row serves all three groups; only the decline (tables 3–5)
  differs by group.

The coefficient summed over the years before decline starts (the
first age with a decline above 0), with the yearly average
(**confirmed**, the tables as they are on the PAL disc):

| Type | Peak (coe 10) | Physical: decline from, coe before, a year | Skill | Mental |
|---|---|---|---|---|
| 0 | 21 | 22, 36, 6.0 | 22, 36, 6.0 | 24, 52, 6.5 |
| 1 | 23 | 24, 46, 5.8 | 24, 46, 5.8 | 25, 55, 6.1 |
| 2 | 25 | 26, 52, 5.2 | 26, 52, 5.2 | 27, 61, 5.5 |
| 3 | 23–24 | 25, 54, 6.0 | 25, 54, 6.0 | 25, 54, 6.0 |
| 4 | 25 | 26, 42, 4.2 | 26, 42, 4.2 | 28, 58, 4.8 |
| 5 | 27 | 28, 45, 3.8 | 28, 45, 3.8 | 30, 61, 4.4 |
| 6 | 29 | 30, 50, 3.6 | 30, 50, 3.6 | 32, 66, 4.1 |
| 7 | 27–28 | 29, 54, 4.2 | 29, 54, 4.2 | 30, 63, 4.5 |
| 8 | 29 | 30, 42, 3.0 | 30, 42, 3.0 | 32, 58, 3.6 |
| 9 | 31 | 32, 47, 2.9 | 32, 47, 2.9 | 34, 63, 3.5 |
| 10 | 33 | 34, 53, 2.9 | 34, 53, 2.9 | 36, 69, 3.5 |
| 11 | 31–32 | 33, 56, 3.3 | 33, 56, 3.3 | 34, 65, 3.6 |
| 12 | 22 and 27 | 23, 30, 4.3 | 23, 30, 4.3 | 24, 39, 4.9 |
| 13 | 24 and 29 | 25, 30, 3.3 | 25, 30, 3.3 | 25, 30, 3.3 |
| 14 | 26 and 31 | 27, 30, 2.7 | 27, 30, 2.7 | 27, 30, 2.7 |
| 15 | – | 28, 51, 4.3 | 30, 67, 4.8 | 30, 67, 4.8 |

So an early bloomer does grow faster in the years before his decline
(a coefficient of about 6 a year against about 3 for a late type), but
not more over a career: the late type has as much growth, later, and
declines later. Training only fills the gap up to each ability's growth
limit; the rapid improvements raise the limit
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#rapid-improvements-and-slumps)),
and potential plays no part in either
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#potential-and-the-starting-abilities)).

**Two players compared** (Ohayoghurt's question, 2026-12-04). The start
is the current value as a share of the cap when the record is built
(87% × (100 − 3S) / 100, `PBDATA_FORMAT.md`); "left" is the coefficient
summed from that age on:

| Player | Types (P/S/M) | Start, % of cap | Coefficient now | Left |
|---|---|---|---|---|
| Lionel Messi, 18 | 1 / 0 / 1 | 58 / 64 / 61 | 4 / 5 / 4 | 79 / 76 / 79 |
| T.Langerak, 26 | 5 / 12 / 15 | 74 / 71 / 71 | 8 / 8 / 8 | 61 / 46 / 60 |
| T.Langerak reincarnated at 17 | 5 / 12 / 15 | 50 / 61 / 58 | 0 / 0 / 0 | 88 / 95 / 95 |

A reincarnated Langerak has more growth ahead of him than Messi, but
almost none of it in his first seasons: his physical and mental
coefficients stay near 0 until about 19–20, his skill one until about
18.

### Facilities (tables 6–8)

For each ability, `0x159c68` adds up the bonus of every facility the club
has and returns it as a fraction (÷ 100):

- First team: the club-house equipment (`pwkTeam_GetChouse` `+0x5` + 3 × i,
  9 slots, −1 none) from table 7, and the stadium equipment
  (`pwkTeam_GetStadium` `+0xf` + 2 × i, 16 flags) from table 6.
- Youth team (`0x15a764`, `0x15a9c8`, third argument 1): the youth-house
  equipment (`+0x20` + 3 × i) from table 8.

The rows are the entries of the equipment tables in
[`PLRESOURCECOMMON.PAC`](PLRESOURCECOMMON_FORMAT.md) (16 stadium, 36
club-house and 18 youth-house items). The tables are 71 wide; the module
reads only columns 0–63. Columns 64–70 hold values in table 6 (column 64)
and table 7 (64–66, 68–70, in steps of three levels such as 5, 10, 15),
but no reader of them has been found.

### Camps, matches and the youth team (tables 10–12)

- Table 10's row is the camp type (`pwkSche_GetCampType`, `0x1586b4`),
  used instead of the practice's own row while a camp runs. The camp
  list numbers its types 1–87, one more than this table's rows, so every
  camp reads the next row ([`CAMP_FORMAT.md`](CAMP_FORMAT.md#two-bugs)).
- Table 11's row is the player's pitch position (`PlPinfo +4`): GK, LSB,
  RSB, CB, LWB, RWB, DM, LSM, RSM, OM, LWG, RWG, FW. **Empirical**: the
  keeper row trains saving and catching, the forward row shooting and
  dribbling, and the left and right rows their side's aptitude. Its
  position aptitudes are swapped in two lines, so four positions never
  gain familiarity from matches
  ([below](#position-familiarity-the-aptitudes)).
- Table 12's row is the youth team's practice menu (youth data `+0x3fbc`
  + 4 × slot, `0x15aae8`).

The 28 youth menus have no names yet; the camp types' are an open
question in [`CAMP_FORMAT.md`](CAMP_FORMAT.md#still-unknown).

### Position familiarity (the aptitudes)

How well a player knows a position is his position aptitudes, abilities
33–44 ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#positions-and-aptitude)):
33 goalkeeper, then a side and a centre aptitude for each line (34 side
and 35 centre defender, 36 and 37 defensive midfield, 38 and 39
attacking midfield, 40 wing and 41 forward), and three leanings, 42
centre, 43 left and 44 right. They are skill abilities (table 2) and
grow through experience like any other.

The idea of training position familiarity is brunchwithbren's, and
their questions about how a player learns a position led to tracing
the growth below (2026-12-18) and to the match-table bug it found.

**Confirmed: growth in 33–41 counts only for the line and side of the
position the player is set to play.** Both growth paths zero the gain
for an aptitude 33–41 unless `ability − 33` equals
`plMisc_Apos2Epos(PlPinfo +4)`, his current role in your line-up
(`Apos2Epos`: GK 0, LSB and RSB 1, CB 2, LWB and RWB 3, DM 4, LSM and
RSM 5, AM 6, LWG and RWG 7, FW 8,
[`ICON_SHEET.md`](ICON_SHEET.md#what-fills-the-index)):

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x15875c`–`0x15877c` | (training, `0x158330`) | the weekly practice: for abilities 33–41, `Apos2Epos` of the word at `sp+0x28` (the squad slot + `0x24`, so `PlPinfo +4`); a mismatch sets the gain to 0 |
| `SIMPRG.REL 0x15a7e4`–`0x15a7f8` | (`0x15a568`) | the same test against `PlPinfo +0x1b4`, the main position |
| `SLES 0x2468a4`–`0x2468c0` | `pwkMatchGrow_Grow` | match growth: the same test against `PlPinfo +4`, then `pwkGUtl_AddExp` (`0x246930`) with the table 11 value of that row and column |
| `SLES 0x246830`–`0x246844` | `pwkMatchGrow_Grow` | the table 11 value is row `PlPinfo +4` × 65 + the ability, so the column is the ability number itself |

The leanings 42–44 are not gated: any practice or match that has them
raises them whatever the position. So the coaches' practices, the
systems (+10 to all nine aptitudes), the play styles (a few points to
their positions), the camps, the club-house's top three levels and the
youth practices all raise familiarity, but only with the position the
player is set to play; the rest of their aptitude values come to
nothing. The manager's coaching for the line (table 9: abilities 23–27
for GK, DF, DM, AM and FW, 28–30 for centre, left and right) speeds that
growth. A player learns a new position by being put there in the
line-up, in training weeks as well as in matches.

**Confirmed bug (table 11 and the gate disagree):** the gate lets a
left or right back grow 34 and a centre back 35, as the fit formula
reads them, but table 11 gives the back rows (LSB, RSB) their 10 in 35
and the centre back row its 10 in 34; the same swap is in the attacking
midfield, where LSM and RSM have 39 and OM has 38. The gate zeroes all
four, so full backs, centre backs, side midfielders and attacking
midfielders never gain position familiarity from matches (only the
leanings), while keepers, wing backs, defensive midfielders, wingers and
forwards do. Training is not affected. `--mod match-aptitudes` (lite,
[`LMASTER_MOD.md`](LMASTER_MOD.md)) moves each 10 to the column the gate
allows, 12 bytes in the file and its seven `SIMFILE` copies. Not yet
seen in the game.

```text
row          table 11 has   the gate allows
1, 2 LSB/RSB   35 = 10        34
3    CB        34 = 10        35
7, 8 LSM/RSM   39 = 10        38
9    OM        38 = 10        39
```

### Japanese release

The Japanese file differs only in table 1's fatigue column: 11 recovery
menus have −10 in PAL and 0 in the Japanese file. They are 50 condition
up, 51 motivation up, 122 condition support, 123 mental support, 124
fatigue recovery, 125 early injury recovery, 130 low-frequency therapy,
131 ultrasound therapy, 132 breathing, 133 recreation and 134
rehabilitation. In the Japanese release they didn't relieve fatigue
through this table.

## Computer clubs' fatigue

Your players' fatigue (`PlPinfo +0x23c`, 0–1000) builds up from
matches and training and falls with rest, and auto-rest sends a player
to rest at a set level. A computer club's players don't train and keep
no fatigue: the game makes one up each time it builds a player's full
record, and that made-up fatigue grows with the turn of the season.
So in spring their squads are tired, and a side on auto-rest can beat
them (Nexxus's report, 2026-12-03).

**Auto-rest** (**confirmed**, `SIMPRG.REL 0x15a4b8`, called from the
menu picker `0x15a300`): with the level L in the training record's word
0 set, a player rests (menu 27) when his power (`+0x24c`) is at most
`table1[L]` or his fatigue is at least `table2[L]` (`0x1d9cb8`,
`0x1d9cc8`). A heavily injured player always rests (`plPinfo_IsHkega`
first).

| Level | Rests when power ≤ | or fatigue ≥ |
|---|---|---|
| 1 | 800 | 100 |
| 2 | 600 | 300 |
| 3 | 400 | 500 |

**A computer club's player** (**confirmed**, SLES `0x24af58`, called
at `0x24b420` while a player's record is built, after `plPinfo_InitDb`
and `plPinfo_InitPOWER_MOTI_COND_KAN`): power, form and fatigue are
rolled from a seed of the player's id and the date
(`fcEuroRand_GetSuitableSeed`), with T the turn of the season
(`PlDate +2`, 0–95 from July, [`RAM_CAREER.md`](RAM_CAREER.md)), X
the word at `PlPinfo +0x1b0` (`PlPbase +0x18`, which holds the rank)
and rand(n) a whole number below n. Each is clamped to 0–1000:

| Field | Value |
|---|---|
| power `+0x24c` | a base and range by professionalism (`PlPbase +0x3f`, table `0x54f138`) − 5 × rand(T) + 6X |
| form `+0x24e` | `plPinfo_kanLowLimit` + 100 + 20 × rand(T) + 6X |
| fatigue `+0x23c` | 10 × rand(T) − 6X − 60 × rand(recovery + 3) |
| condition `+0x240` (the return value) | 65,535 × (0.67 × power + 0.33 × form) / 1,000 × (1 − 0.5 × fatigue / 1,000) |

The fatigue term starts at 0 in July and can reach 470 by January and
870 by June; at its worst it halves the condition. The condition also
sets the stamina a player starts a match with
([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#the-computers-substitutions)).

**The fix.** `--mod rested-clubs` (LMASTER lite) lowers the fatigue
clamp's top from 1,000 to 500, as auto-rest level 3 keeps your squad:
`slti $v1, $a0, 0x3e9` and `addiu $v0, $zero, 0x3e8` at `0x24b0b0` and
`0x24b0bc` take 501 and 500. `--mod fresh-clubs` (LMASTER max, in
`balance`) turns it on with 100, as level 1. Power and form are left
as they are.

Tested in PCSX2 (Nexxus's report, 2026-12-14, on
`LMAST-test-classic.iso`, a classic test build): with a spring
career save, the computer clubs' players' fatigue showed the fix
working. `fresh-clubs` is seen too (Nexxus's 0.7.0 report,
2026-12-05). The Japanese release's `rested-clubs` is built but not
seen ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

## Editing

```bash
python SRC/training.py set DAT/PARAM/TRAINING_LIST.TBB out/TRAINING_LIST.TBB team 27 fatigue=-20 practice 32 shot_skill=25
python SRC/patch_disc.py patch disc.iso modded.iso PARAM/TRAINING_LIST.TBB=out/TRAINING_LIST.TBB --copies
```

`set` takes a table (number or name), a row, then `column=value` pairs;
a new table and row may follow. A column is an ability number or name
(`shot_skill`), `fatigue`, a number up to 70, or for the decline tables
an age (`age30`). It refuses values the code can't use (groups 0–2,
staff abilities 0–47, signed bytes elsewhere). The file keeps its size;
`--copies` also patches the seven `SIMFILE` copies.
`python SRC/patch_disc.py patch <image> <out> --mod match-aptitudes`
fixes table 11's swapped aptitudes
([above](#position-familiarity-the-aptitudes)); the editor's Training
tab writes through `training.py`, and a file it saves gets the same fix
when the switch is on.
`python SRC/training.py roundtrip` re-encodes every table and checks that
the file rebuilds byte for byte. The editor's Training tab edits the
practice, camp-type and youth rows, match growth, the facility bonuses,
the coaching staff ability and decline with age through the same code,
and its Camps tab previews a camp type's row of table 10.

**Tested in PCSX2** (disc `LMAST-test-training.iso`: practice 32,
shooting, with shot skill +100 instead of +10 and shot technique left at
+10). Two players got "Shot training." from an assistant coach for one
turn on which the team trained set pieces (team row 25). Read from save
states before and after: the team session gave about 3–4 experience per
point (placekick, header and jump), and after taking that off (and one
player's age decline), the shooting practice added about 77–87 to shot
skill and 12–14 to shot technique. On the retail row the two would be
equal, so the edit is read; the ratio is 6–7 rather than 10, so growth
seems to rise less than linearly with the value. Training runs when the
turn advances, not when "Conduct Training" is chosen (Nexxus's report).

## Still unknown

- The scale of a practice's values (how much growth one point is) and of
  the fatigue column. One data point: a week-long keeper camp (camp row
  83) gave about 60 ability experience per point to three keepers in
  PCSX2 ([`CAMP_FORMAT.md`](CAMP_FORMAT.md)), a team session about 3–4
  per point, and an individual practice raised to +100 only 6–7 times
  what +10 gives ([Editing](#editing)); how condition, age, the coaches
  and the facilities change that isn't known.
- What reads category 700's drill list (messages 8222–8234, the older
  order with jackknife), and whether PAL shows it anywhere
  ([above](#drills-7486-pals-names-are-one-early)).
- The names of the 28 youth menus and of the facility rows. The camp
  types' names are an open question in
  [`CAMP_FORMAT.md`](CAMP_FORMAT.md#still-unknown).
- Whether anything reads columns 64–70 of the facility tables.
- The growth coefficient ([above](#growth-types-and-age)) is known from
  the code only: how much faster an early and a late type of the same
  age grow in a season hasn't been measured in the game.
- Which role a player has at `PlPinfo +4` while he is on the bench or
  out of the squad, and so whether he gains any aptitude in training then
  ([above](#position-familiarity-the-aptitudes)); and how much one point
  of an aptitude's experience moves the pitch grid.
- Computer clubs' fatigue ([above](#computer-clubs-fatigue)): which
  screens and matches build a computer player's record (the function
  around `0x24b420` has no name; it tests `plTeam_CheckInMyTeam` first),
  so how often the fatigue is rolled; and whether the whole word X at
  `PlPinfo +0x1b0` is the rank or holds more.

## Checking the claims

```bash
python SRC/training.py info DAT/PARAM
python SRC/training.py show DAT/PARAM/TRAINING_LIST.TBB team 8 22 27
python SRC/training.py show DAT/PARAM/TRAINING_LIST.TBB staff
python SRC/training.py roundtrip DAT/PARAM/TRAINING_LIST.TBB
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 159998 72 --sles ISO/SLES_541.51    # the table pointers
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 159b68 30 --sles ISO/SLES_541.51    # staff ability
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 159eb0 120 --sles ISO/SLES_541.51   # decline, team, camp, practice
python SRC/sles_disasm.py ISO/SLES_541.51 addr 246830 6                        # match growth row
python SRC/sles_disasm.py ISO/SLES_541.51 addr 246884 16                       # the match aptitude gate
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 15875c 10 --sles ISO/SLES_541.51    # the training aptitude gate
python SRC/training.py show DAT/PARAM/TRAINING_LIST.TBB match 1 3 7 9          # the swapped rows
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkGUtl_GetSkillGrowCoe             # the coefficient table 0x54dd18
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 15a0a0 34 --sles ISO/SLES_541.51    # the group picks the coefficient
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 1596ec 60 --sles ISO/SLES_541.51    # gain x (1 + coe / 10)
```
