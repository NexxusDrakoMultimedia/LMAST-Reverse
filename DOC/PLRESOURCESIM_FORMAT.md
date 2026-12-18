<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# `PARAM/PLRESOURCESIM.PAC`: the season-mode resource pack

`PLRESOURCESIM.PAC` holds the season mode's setup data: cities and
weather, the overseas branch costs, the computer clubs' records, which
clubs each player is affiliated with, the transfer AI's tables, each
scout's exclusive players, the good and bad player combinations and the
free agents a new career starts with. It is `plResource` entry 1
([`PARAM_DIR.md`](PARAM_DIR.md)), loaded by the `SIMPRG.REL` load list
for the season mode. It is a BINPAC of 16 entries: 11 TBB1 files and 5
raw streams (entries 5 and 11–14). Every reader calls
`plResource_GetResourceDataBinPac` (`0x21e890`), `…BinPacTbb` (`0x21e940`)
or `…BinPacTbbTbl` (`0x21e9e0`) with `ePLRSRC` 1 and **constant** entry and
table numbers (empirical: every call in `SLES_541.51` was listed, and
`SIMPRG.REL`, the only overlay importing these functions, only reads
entry 9). So the reader of each entry is known for certain, and entry 2
has none.

`python SRC/plrsim.py info DAT/PARAM` checks every entry.
`python SRC/plrsim.py show DAT/PARAM <entry>` prints one, naming players,
managers and scouts from `PBDATA_EU.PAC`.

| # | Bytes | Contents | Readers (**confirmed**) |
|---|---|---|---|
| 0 | 12,480 | states, cities, climate and weather | `GetAreaData_Pointer` (`0x21ef58`), `plState_*`, `plCity_*`, `plNati_GetBelong*` |
| 1 | 208 | overseas branches: cost per region, level rates | `0x232d88`: `_GetUp1SituLevelCapital`, `_GetOverseasBranchEstablishCapital`, `pwkTown_GetOverseasBranchMaintenanceExpense[FromRegion]` |
| 2 | 720 | 400 bytes and 128 u16 | **none** |
| 3 | 11,024 | 457 club records | `plOteam_GetDb` (`0x2165d8`); see [`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md) |
| 4 | 2,672 | per nation: national-team manager and 8 clubs | `plOteam_GetManagerNoOffset` (`0x216668`), `plTeam_GetPlTeamFromNation` (`0x22a678`) |
| 5 | 32,152 | the clubs each player is affiliated with | `PlayerAffiliateaSearchTableInitialize` (`0x2161b8`), `plMisc_GetPlayerAffiliateTeam` (`0x2163f0`) |
| 6 | 2,848 | transfer AI tables | `CAcquirePlayer::*` (tables 0, 1, 3, 4, 5), `CComOffer::CalcuOfferClub`, `CContractReform::Execute`, `CMakeDataBase::GetOutOfClubRange` ([below](#entry-6-transfer-ai-tables)) |
| 7 | 4,048 | players offered by introduction | `GetPlayerIntroducePlayerNo` (`0x2202f8`) |
| 8 | 704 | statistics row of each schedule UID | `0x267bf8`, from `pwkTeam_AddPlayerRecord` (`0x267d80`) |
| 9 | 832 | the edit screens' colour palette | `EDIT::CColor` (`0x2b9998`–`0x2b9c88`) in 8 `SIMPRG.REL` screens, `PlGiTask::InitStadium` (`0x212fa0`) |
| 10 | 208 | stadium id by league and level | `plTeam_GetStadiumDataIndex` ([`STADIUM_DIR.md`](STADIUM_DIR.md#conv_info_buildtbb)) |
| 11 | 22,528 | each scout's exclusive players | `0x21ea08` → `plSinfo_CheckExclusive`, `plSinfo_GetExclusivePlist`, `…MixPlist`, `plPinfo_CheckExclusive` |
| 12 | 22,528 | each scout's semi-exclusive players | `0x21ea28` → `plSinfo_CheckSemiExclusive`, `plSinfo_GetSemiExclusivePlist`, `…MixPlist` |
| 13 | 4,096 | good combinations of players and managers | `0x2145b8` → `plMisc_GetGoodLevel`, `…GoodCombi`, `…GoodCombiNum`, `_GetGoldenTblPtr` |
| 14 | 2,048 | bad combinations | `0x2145d8` → `plMisc_GetBadLevel`, `…BadCombi`, `…BadCombiNum` |
| 15 | 2,656 | free agents at the start | `CMakeDataBase::Set_InitDBSet` (`0x223110`) |

Database ids below are as in [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md):
players 0–27,949, managers 27,950–30,949, scouts 30,950–31,949. Club ids
are `PlTeam` ids (computer clubs 3–441).

## Entry 0: states, cities, climate and weather

Five byte tables, read through `GetAreaData_Pointer(i)` (`i < 5`).

| Table | Bytes | Records | Layout | Read by |
|---|---|---|---|---|
| 0 | 274 | 137 × 2 | `{u8 state, u8 nation}`, state = index; record 0 is `(0, 0)` | `plNati_GetBelongState*` (`slti 0x89`), `plState_GetBelongCountry` |
| 1 | 10,068 | 839 × 12 | city record (below), city = index | `Get_plStateCity_AreaDataCitySheet_Pointer` (`0x21ef90`, searches `0x2754` bytes) |
| 2 | 832 | 64 × 13 | `{u8 climate zone, s8 temperature[12]}`, one per month | `plCity_GetAverageTemperature` (`0x21fa60`) |
| 3 | 832 | 64 × 13 | `{u8 weather zone, u8 row[12]}`, one per month | `plCity_GetListProbability` (`0x21fbd0`) |
| 4 | 320 | 64 × 5 | `{u8 row, u8 chance[4]}` | the same |

The Japanese release's tables 2, 3 and 4 stop short (44, 49 and 27 whole
records, [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)), and its pack has
no entry 15.

The city record:

| Offset | Type | Field | Evidence |
|---|---|---|---|
| `+0x00` | u32 | city id | the search key |
| `+0x04` | u32 | population | `plCity_GetPopulation` |
| `+0x08` | u8 | state (cities 0–602) or nation (603–838) | `plCity_GetBelongStateOrNation` (`0x21f9d8`) sets its flag by whether the record lies before `+0x1c44` (city 603) |
| `+0x09` | u8 | climate zone (table 2) | `plCity_GetAverageTemperature` |
| `+0x0a` | u8 | weather zone (table 3) | `plCity_GetListProbability` |
| `+0x0b` | u8 | initial choice: 1 if the city can be picked at the start | `plState_GetInitChoiceCityNum/List` count only these (`_GetBelongCityNum` mode 1, `0x21f58c`) |

- `plCity_GetTemperature` (`0x21fb70`) is the month's average plus a random
  −2 to +2.
- `plCity_GetSeason` (`0x21faf8`): below 7 degrees season 3, from 18
  season 1, in between by month (table at `0x533d40`).
- `plCity_GetListProbability` copies the city's month's row of table 4.
  Below 4 degrees it moves the third chance to the fourth and sets the
  third to 0 (`0x21fcd4`): rain turns to snow. **From playing the game
  (Nexxus's report):** the game's four weathers are sunny, overcast, rain
  and snow, which fits the chances in that order.
- State 48 counts the cities of three nations (table at `0x533d70`), and
  state 71 is special-cased too (`0x21f4c0`).

**Empirical:** cities are numbered 0–838 in order, and those of one state
are consecutive. 601 of the 839 are initial choices. City names are
message category 961 (`plCity_GetString`,
[`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md#club-records-plresourcesimpac-entry-3));
`plrsim.py` doesn't print them.

## Entry 1: overseas branches

| Table | Layout |
|---|---|
| 0 | 13 × `{u32 region, u32 establishing cost}`, one per scouting region |
| 1 | 8 × f32: 0.015, 0.020, 0.025, 0.030, 0.045, 0.060, 0.075, 0.090 |

`_GetOverseasBranchEstablishCapital(region)` is table 0's cost (6,300,000
to 16,500,000), less the sponsor discount in
`pwkTown_GetOverseasBranchEstablishCapital`. **Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `0x232f70` | `_GetUp1SituLevelCapital` | a step of investment at level *L* is cost × round(rate[*L*] × 1000) ÷ 1000 |
| `0x233388` | `pwkTown_OverseasBranchInvestment` | a branch has a level (byte `+2`, 0–3) and a progress (byte `+3`, %): each step invested adds a point, 100 raises the level and sets the progress to 10; level 3 is the last |
| `0x233648` | `GetMaintenanceExpence` | the upkeep at level *L* is cost × round(rate[4 + *L*] × 10000) ÷ 10000, less the bigger of a sponsor and a TV discount |
| `0x2337f8` | `pwkTown_GetOverseasBranchMaintenanceExpenseFromRegion` | gives the upkeep for levels 0–3 |
| `0x268e18` | (from `pwkTeam_ChangePop_Month`) | the region's monthly popularity change is × (level + 1) ÷ 5 + 0.4: 0.6, 0.8, 1.0, 1.2 for levels 0–3 ([`ECONOMY.md`](ECONOMY.md#supporter-popularity)) |

So the cost sets all three prices. `plrsim.py setbranch` writes new
costs, and the editor's Overseas bases tab makes the same edit, showing
the investment steps and upkeep that follow (`plrsim.branch_prices`).

A region's name is message category 1, record 310 + region
(**confirmed**: `MSG_UTIL::CWildCardFunc::getRegionDetail`, `0x202310`,
asks `Msg::GetString` for message type 14, whose base is 310 in the
table at `0x52f708`; types below `0x29` use global slot 0, category 1).
In English: 0 Western Europe, 1 Central Europe, 2 Eastern Europe, 3
Northern Europe, 4 South America A, 5 South America B, 6 North Africa, 7
West Africa, 8 East and South Africa, 9 North Central America,
Caribbean, 10 East Asia, 11 South Asia and Middle East, 12 Oceania.
**Nexxus's report:** the game uses this one numbering for every region list
(tours, camps, scouting, popularity). `tour.py` and the Tours tab use
these names.
`patch_disc.py --mod overseas-bases` doubles the 13 costs here and in
the copies in `PRELOAD/SIMLOCALMEM0`–`6.PAC` (entry 17), so the
investment and upkeep double too. The switch is described in
[`LMASTER_MOD.md`](LMASTER_MOD.md#improvements). Not checked in the
game.

## Entry 2: unread

A 400-byte table cycling between 4 and 10, and 16 rows of 8 rising u16
(10 to 220). No code asks for entry 2.

## Entry 4: nations

145 records of 18 bytes, for nations 1–145:

| Offset | Type | Field | Reader |
|---|---|---|---|
| `+0x00` | s16 | the national team's manager (manager index, + `0x6d2e` for the database id) | `plOteam_GetManagerNoOffset` for teams 460–542 (`0x1cc`–`0x21e`, the national teams) |
| `+0x02` | u16[8] | club ids; short lists repeat the last club | `plTeam_GetPlTeamFromNation(nation, i < 8)` |

What the 8 clubs are used for hasn't been traced. England lists 13, 11
and 12.

## The streams (entries 5, 11–14)

Entries 5 and 11–14 are not TBB files but streams of s16: a header, then
its members, then the next header. Every reader ends the stream at a
header that has no member after it, so the disc ends each one with two
headers in a row (`-1 -1` in 5, 11 and 12; `-1000 -1000` in 13 and 14),
followed by zeros to the entry's size. A group with no members would end
the stream early. **Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `0x216214` | `PlayerAffiliateaSearchTableInitialize` | entry 5: a value > 0 is a club, ≤ 0 a player; it stops when a header is followed by another value ≤ 0 |
| `0x21ea74` | (scout lookup) | entries 11–12: a value ≥ 0 is a player; a header followed by a negative value ends the search |
| `0x215e18` | (combination level, from `plMisc_GetGoodLevel`) | entries 13–14: the same test; the level returned is the header negated |

`python SRC/plrsim.py setgroup` edits all five (below).

## Entry 5: player affiliations

A value ≤ 0 starts a player (its negation), and the values > 0 after it
are the clubs he is affiliated with. **Confirmed:**
`PlayerAffiliateaSearchTableInitialize` records a pointer to every
player header (room for 8,287, `0x817c` bytes), and
`plMisc_GetPlayerAffiliateTeam` finds a player with `bsearch`
(`0x216334`) and the comparator `CompPlayerNo` (`0x2162b0`), so the
players must be in ascending order. The end marker's first `-1` takes a
pointer too, which leaves room for 8,286 players.

**Empirical:** 8,001 players, in ascending order. 7,933 have one club,
64 two and 4 three; player 11,811 lists club 398 twice. All clubs are
computer clubs (3–441). The entry has no zero padding. The Japanese
release lists 8,285 players, one short of the room.

## Entry 6: transfer AI tables

Six byte tables (1,056, 16, 12, 676, 416 and 512 bytes), read by the
computer clubs' transfer code:
`CAcquirePlayer::*` reads tables 0, 1, 3, 4 and 5, and
`CComOffer::CalcuOfferClub`, `CContractReform::Execute` and
`CMakeDataBase::GetOutOfClubRange` read the entry too. Two are indexed
by bytes of the club records
([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md#club-records-plresourcesimpac-entry-3)):
table 1 by a club's `foreign` byte (2 bytes a row: foreign players
allowed, % chance to search abroad) and table 4 by its `search_region`
byte (13 weights a row, one per scouting region). Table 2 is
`{1, 5, 2, 5, 3, 5, 4, 5, 5, 5, 6, 5}`, and no reader of entry 6 uses it.
Tables 3 and 5 aren't decoded.

Table 0 is 32 rows of 33 signed bytes, one row per club rank (0–31,
the club's `+0xa0`). Columns 0–30 hold a value for each player
*point* (below). `CMakeDataBase::GetOutOfClubRange` (`0x223428`)
marks a player whose cell is −100 as too weak for the club, and one
whose cell is −50 as too strong (for database type 3). **Confirmed**
from the code; what the positive values (10–100) weigh, and columns
31 and 32 (two values that grow with the club rank, 0/15 up to
19/30 and 20/30), aren't traced. **Empirical:** each row is −100 up to
a column that rises with the club rank (none at rank 0, column 19 at
rank 31), then positive values, then −50.

A player's point is `plMisc_CalcPoint2FromParam` (`0x215600`): a base
from his rank (the table at `0x5314d8`: 0, 2, 4, 6, 8, 9, 10, 11, 12,
13, 14, 15, 16, 17, 18, 20 for ranks 0–15) plus an age bonus of 0–10
(16 rows of 25 bytes at `0x531da0`, ages 16 to 40, the row picked by a
4-bit field of the player's core record, bits 15–18; each row peaks at
10 and falls to 0 with age). **Confirmed** from the code;
`CalcuPlayerPoint` (`0x2214f8`) works it out for a club's squad. A
point of 31 or more is never marked.

## Entry 7: players offered by introduction

10 groups of 100 records `{s16 player, s16 threshold}`. For group `g`,
`GetPlayerIntroducePlayerNo` collects the players whose threshold is at
most the team's counter byte at `+0x124b8 + g`, so more players open up
as the counter rises. Thresholds run from 0 to 55 within each group, in
order. What the 10 groups and the counter are hasn't been traced.

## Entry 8: statistics row per schedule UID

164 records `{s16 UID, s16 kind}` for schedule UIDs 0–163
([`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md)). `pwkTeam_AddPlayerRecord`
looks up the UID of a match and adds the player's figures to that row of
his statistics (`PlCareerRecordKind`; 5 if the UID isn't listed). The
statistics tables in a save have five rows
([`SAVE_FORMAT.md`](SAVE_FORMAT.md)), so kinds 0–4 are those rows and 5 is
not counted.

| Kind | UIDs |
|---|---|
| 0 | 124–141 (18) |
| 1 | 28, starting with 0–3 |
| 2 | 36, starting with 4–9 |
| 3 | 58–80 (23) |
| 4 | 81–86 (6) |
| 5 | 87–123 and 148–163 (53) |

`SAVE_FORMAT.md` names the rows pre-season, domestic league, overseas
league, Euro and international (empirical). Kind 2 includes knockout
UIDs (UID 4 is a cup round), so those names are only approximate.

## Entry 9: the edit screens' colour palette

`EDIT::CColor` wraps this TBB (`TblData::CTblData::Setup`). It is set up
by 8 screens in `SIMPRG.REL` and by `PlGiTask::InitStadium`. It has the
layout of `EMBLEM/COLOR_TABLE.TBB`, the copy the club editor, the uniform
editor and the match use: seven tables, a 96-colour palette and the maps
between the 96-, 32- and 16-colour palettes, described with their
getters in [`EMBLEM_DIR.md`](EMBLEM_DIR.md#color_tabletbb).
**Empirical:** the 96 colours are identical, and 10 bytes of the maps
differ (8 in table 1, one each in tables 3 and 5).

## Entries 11 and 12: scouts' exclusive players

A negative value starts a scout (its negation is the scout index,
database id − `0x78e6`), and the values after it are player ids. The
lookup (`0x21ea48`) answers whether a player is in a scout's group. It
stops at the scout's first group, so a scout listed twice would lose
his second group. With scout −1 it searches every group, which is how
`plPinfo_CheckExclusive` asks whether any scout has the player.

Exclusive players weren't known to Nexxus from playing, so nothing on
screen has been matched to these lists yet.

**Empirical:** entry 11 has 153 scouts and 486 players, entry 12 has 132
scouts and 440 players, each scout once. The rest of each 22,528-byte
entry is the end marker and zeros, room for about 10,600 more values.

## Entries 13 and 14: good and bad combinations

A negative value starts a group (its negation is the level, 1–3, once
4), and the values after it are its members: database ids of players
and managers. `plMisc_GetGoodLevel` and `plMisc_GetBadLevel` take two
ids and return the level of the first group that holds both. The
`-1000 -1000` end works as any two headers in a row would.

**Empirical:** entry 13 has 189 groups (159 pairs, 20 trios, 7 of four, 3
of five) with 56 managers among the members, for example Owen, Gerrard
and Carragher. Entry 14 has 63 pairs, with 29 managers. How the level
changes a match or a player hasn't been traced. **Nexxus's report:** the
combinations are hidden: no screen shows them.

## Writing the streams

`plrsim.py setgroup` edits one stream entry and writes a pack of the
same size:

```bash
python SRC/plrsim.py setgroup DAT/PARAM/PLRESOURCESIM.PAC out.PAC 5 309=11,13      # Owen's clubs
python SRC/plrsim.py setgroup DAT/PARAM/PLRESOURCESIM.PAC out.PAC 11 22=309,231    # a scout's exclusives
python SRC/plrsim.py setgroup DAT/PARAM/PLRESOURCESIM.PAC out.PAC 13 0=2:309,231 189=1:3175,3176
```

- Entry 5 takes `<player>=<club>,...`; a new player goes in player
  order, as the `bsearch` needs.
- Entries 11 and 12 take `<scout>=<player>,...`; a new scout goes at the
  end.
- Entries 13 and 14 take `<group>=[<level>:]<id>,...`, with the groups
  numbered as `show` numbers them. The next number after the last adds
  a group (level 1 unless given). Ids are database ids, managers from
  27,950.
- An empty value (`309=`) removes the group.
- A bare entry number between pairs switches streams, so one command
  can edit several (`5 309=11,13 13 0=2:309,231`).

The editor's Player links tab makes the same edits and logs them as one
`setgroup` command.

The writer refuses what the readers can't take: an empty group, players
out of order or listed twice in entry 5, a scout listed twice, a
combination of fewer than two members or a level outside 1–4, and ids
out of range. It keeps the end marker, and the zero padding takes up
the difference in length. A stream that no longer fits in its entry is
refused, so entry 5, which has no padding, can only grow by giving up
clubs elsewhere. Growing the entry itself would need the pack and its
`PRELOAD/SIMLOCALMEM*.PAC` copies to grow, which hasn't been tried in
the game. `roundtrip` rebuilds all five streams through the same
encoder; each rebuilt pack equals the original byte for byte, on both
releases. No stream edit has been checked in the game yet.

## Entry 15: free agents at the start

u16 player ids, ending at `0xffff`. `Set_InitDBSet` reads up to 1,500
(`slti 0x5dc`) and adds each with `pwkDb_addFreePlayer`, with the age from
the database. **Empirical:** 1,300 players.

`python SRC/plrsim.py setfree <in> <out> <slot>=<player>` replaces players
in the list and keeps the pack's size. The pack has copies in the seven
`PRELOAD/SIMLOCALMEM*.PAC` packs, so patch it with `patch_disc.py
--copies`. `python SRC/plrsim.py roundtrip DAT/PARAM` re-encodes the
unchanged list through the same encoder and checks that the rebuilt pack
equals the original byte for byte. The editor's Free agents tab makes
the same edit and logs it as a `setfree` command.

**Empirical:** no free agent is in a club squad (`OTEAMMEMBER.TBB`), and
all 1,300 are rank 1–10. The editor refuses a squad player, to keep that
rule.

### Tested in PCSX2

J.Galvan (slot 627) was replaced by Gianluigi
Buffon, using Italy's national-team record 26,110
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#player-id-blocks)). In a
new career J.Galvan was gone from the in-game Transfer List, so the
game's free agents come from this entry. Buffon didn't appear there
either. `pwkDb_addFreePlayer` (`0x235f08`) refuses only edit players
(`plPinfo_IsEdit`: id 31,950 and up), so Buffon should be in the pool.
The screen shows only part of the pool, gated by rank (Nexxus's
suggestion; Buffon is rank 14, J.Galvan rank 5): see
[below](#which-free-agents-the-transfer-list-shows).
`SIMPRG.REL 0x15b030` moves one named free agent from the pool to the
club's own transfer list (`pwkTeam_AddPinfoTransferFree`), but it is
given the player; it doesn't choose him.

**Tested in PCSX2, second disc.** Paul Jones (Wales's national-team
goalkeeper, 26,455, rank 5 like J.Galvan) in the same slot showed on the
Transfer List (Club House / Scouting, "Acquire transfer list") in
2006–07, with no team, aged 32. So national-team records can be free
agents, and Buffon was held back by something else, most likely his
rank (14) against the club's reputation, as Nexxus suggested.

**Tested in PCSX2, through the editor's Free agents tab** (Nexxus's
report). Slot 21, P.Camp (rank 5), was replaced by J.Montsalvatge
(11,567, a rank 3 goalkeeper aged 16) with `plrsim.py setfree ... 21=11567`.
In a new career he showed on the Transfer List in 2006–07, week 1, aged
16 with no team.

## How players join and leave the pool

After the first season, the pool is refilled every July by the
computer clubs' releases, and emptied at every year start. A star of
rank 12 to 14 can be released, but only by one of the biggest clubs and
only once his age has worn his point down. A rank 15 player is never
released this way. **Confirmed** from the code unless marked.

**The July release.** `CContractReform::Execute` (`0x223ee0`) runs
`CMakeDataBase::MakeDB` with database type 1 when the date's month is 7
(`PlDate +3`). In the first year (`pwkGen_Keika` is 0) that is
`Set_InitDBSet`, which loads [entry 15](#entry-15-free-agents-at-the-start).
After that, `MakeDBEach` (`0x223a98`) runs for every computer club
(teams 2–441; your club, team 1, is skipped):

1. `GetRegisterNum` (`0x223da8`): the club releases its squad size
   less 21, at most 3. A club of 21 players or fewer releases nobody.
2. `GetCheckPlayer` (`0x2232e8`): the first candidates are players
   whose contract has run out (`+4` is 0), who are not on loan or
   being transferred (`IsRentalOrExistPinfoTransferPlayer`), and who
   are too weak for the club (table 0 is −100 at his point,
   [entry 6](#entry-6-transfer-ai-tables)).
3. If there are more candidates than releases, `SqueezeCheckPlayer`
   (`0x223550`) keeps the weakest: it sorts by point × 500 + age,
   lowest first.
4. If there are fewer, every candidate goes, then the players too weak
   for the club who still have a contract (squeezed the same way),
   then the club's surplus players, lowest point first
   (`plTeam_GetSurplusPlayerPriority`, `0x228100`, given the same
   points; the players of one list of `plTeam_GetPlayerAllotmentSet`
   get 1,000 more, so they go last, and a player who belongs to one
   club only, `plPinfo_IsBelongOneClub`, is never listed).
5. `AddDBCheckPlayer` (`0x223840`) removes each chosen player with
   reason 1 (`pwkOTeam_DiscardPlayerFromEnemyPlayerData`, `0x24d020`),
   which puts him in the pool (`pwkDb_addFreePlayer`). A player of rank
   11 or more (`IsPlayerRankHigh`, `0x220d30`) is also written to the
   list at `0x5f8ab8` (`RegistPlayerData`), which `SIMPRG.REL` reads
   through `GetPlayerList(2)` (`0x13ec18`, among others).

So for a star of rank 12 to 14 to be released, his point (base 16, 17
or 18 plus his age bonus) must fall below the first column of table 0
that isn't −100 for his club's rank:

| Player rank | Base point | Club ranks that can release him | Age bonus needed |
|---|---|---|---|
| 12 | 16 | 26–31 | 0 at 26–27, up to 1 at 28–29, 2 at 30, 3 at 31 |
| 13 | 17 | 28–31 | 0 at 28–29, up to 1 at 30, 2 at 31 |
| 14 | 18 | 30–31 | 0 at 30, up to 1 at 31 |
| 15 | 20 | none | – |

An age bonus of 0 to 3 means a player past his peak for his growth
row. He also needs to be among the club's 3 weakest such players, or
the club must run out of weaker ones. A rank 15 player could still
leave as the weakest surplus player (step 4), which needs a squad whose
every surplus player is rank 15. **Empirical** (`DAT/PARAM`, the
starting data): 20 clubs start at rank 26 or more, all with full
squads of 25, so each releases 3 players in July. Between them they
hold 90 players of rank 12, 47 of rank 13 and 13 of rank 14 for whom
some age bonus is low enough, and 3 of rank 15. Club ranks change
during a career, so these numbers hold only for the start.

**Other ways in.** When a computer club with a full squad signs a
player and the caller allows it (its fourth argument),
`pwkOTeam_JoinPlayer` (`0x24cc40`) releases the club's weakest surplus
player (`plTeam_GetSurplusPlayerPriority`, by `plPinfo_CalcPoint2`,
lowest first) with reason 0, which also goes to the pool. Your own
club's releases can add players too (`pwkTeam_DiscardPlayer`
`0x2655c8`, `pwkTeam_DiscardYouthPlayer` `0x271070`, which
`YRSTPRG.REL 0x17360` runs for youth players aged 19 and over, and
`pwkTeam_DeletePinfoTransferFreeAddGo2DB` `0x25a170`). A club-to-club
transfer (`CAcquirePlayer::TransferPlayer`, reason 5) and a retirement
(reasons 3 and 4) don't.

**Ways out.** Every year start (`YRSTPRG.REL 0x170b0`) runs
`pwkDb_transAllFreePlayer2Retire` (`0x236018`), which retires every
free agent except three player ids kept in `PlPwork` block 1 (the
s16 at `+0x8c` of three `0x94`-byte records from `+0x8f8c`; what they
are isn't traced). A full pool (1,500) retires its
first slot to make room for a new player (`pwkDb_addFreePlayer`).

## Which free agents the Transfer List shows

The Transfer List shows a player from the pool only when his rank lies
in a band set by the club's rank. Rank 14 is above every band, so Buffon
can never show. **Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `0x25c168` | (band) | reads the club rank (`+0x41f8` of `pwkTeam_GetMyTeamData`, the byte `pwkOteam_GetRank` returns, 0–31), halves it and picks the band from a jump table at `0x553170` (below) |
| `0x25bfc8` | (test) | a player passes when his rank (`getPinfoRank`) is ≥ the band's low end and ≤ its high end, and his main position matches the one asked for (9 = any) |
| `0x25bf40` | (test) | a player one of the club's scouts is working on (`pwkTeam_GetScouts`, `+0x8c`) is left out |
| `0x25c3b8` | (stride) | counts the players who pass, then takes every *n*-th: *n* = 1 up to 100 players, 2 up to 200, 3 up to 300, 4 up to 400, else 5 (table at `0x5531b0`) |
| `0x25d2b8` | `pwkTeam_CheckMoveListData` | walks the 1,500 pool slots (`pwkDb_getFreePlayer`) with the band and stride, up to 30 free agents, then the clubs' out-of-plan players (`pwkDb_getComOutOfTeamPlan`) up to 60 in all. `pwkTeam_GetMoveListData` (`0x25c440`) and `pwkTeam_CheckMoveListPlayerExist` (`0x25c228`) use the same tests |

| Club rank | Player ranks shown |
|---|---|
| 0–5 | 0–5 |
| 6–9 | 0–6 |
| 10–13 | 1–7 |
| 14–17 | 1–8 |
| 18–21 | 2–9 |
| 22–25 | 2–10 |
| 26–31 | 3–11 |

Player ranks run 0–15 ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)), so free
agents of rank 12–15 never reach the Transfer List, at any club. A top
club also stops seeing ranks 0–2. Because of the stride, a player inside
the band may still be skipped when more than 100 players pass. To offer
a star as a free agent, lower his rank (`+0x18` for ids from `0x63f7`
up) to 11 or less, and to the club's band for a new club (5 or less).
**Tested in PCSX2:** free agent A.Rankin, lowered from rank 9 to 5,
showed on a new club's Transfer List
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#entries-2-and-3)). The bands of
higher club ranks and the stride aren't tested in game.

The LMASTER Mod changes the band in two switches:
[`transfer-stars`](LMASTER_MOD.md#transfer-stars) makes the tops
steeper (2 for the smallest clubs up to 15 for the biggest), and
[`world-standing`](LMASTER_MOD.md#world-standing) picks the band from
your world ranking position once you have one.

That the "move list" functions build the Transfer List screen is read
from their names and from their use of the free-agent pool; the screen's
call into them hasn't been traced.

## Still unknown

- The season numbers (entry 0).
- What the 8 clubs per nation in entry 4 are for.
- Entry 6's tables 3 and 5, and table 0's positive values and its
  columns 31 and 32.
- Which growth field the age bonus's 4-bit row (core record bits
  15–18) is.
- Whether the year start runs before July's release, and whether
  `CContractReform` releases once a season or on every July turn.
  The code says the pool is emptied at the year start and refilled in
  July; the order of the two isn't traced.
- What `SIMPRG.REL` does with the list of released players of rank 11
  or more (`GetPlayerList(2)`, read at `0x13ec18` among others); it may
  be the news of stars out of contract.
- How often a star of rank 12 to 14 is released in a real career: it
  needs his age bonus and his club's rank at that July, which a save
  state or a season played would show.
- What the 10 introduction groups of entry 7 and their counter are.
- The exact meaning of statistics rows 1 and 2 (entry 8).
- How combination levels act in the game.

## Checking the claims

```bash
python SRC/plrsim.py info DAT/PARAM
python SRC/plrsim.py show DAT/PARAM 13
python SRC/plrsim.py roundtrip DAT/PARAM
python SRC/sles_disasm.py ISO/SLES_541.51 dis PlayerAffiliateaSearchTableInitialize
python SRC/sles_disasm.py ISO/SLES_541.51 addr 2162e0 40     # affiliation bsearch
python SRC/sles_disasm.py ISO/SLES_541.51 addr 215df8 34     # combination level
python SRC/sles_disasm.py ISO/SLES_541.51 dis GetAreaData_Pointer plCity_GetAverageTemperature plCity_GetBelongStateOrNation
python SRC/sles_disasm.py ISO/SLES_541.51 dis _GetUp1SituLevelCapital Set_InitDBSet plOteam_GetManagerNoOffset
python SRC/sles_disasm.py ISO/SLES_541.51 addr 21ea48 45     # exclusive-player lookup
python SRC/sles_disasm.py ISO/SLES_541.51 dis Execute__Q25Param15CContractReform MakeDB__Q25Param13 MakeDBEach
python SRC/sles_disasm.py ISO/SLES_541.51 dis GetRegisterNum GetCheckPlayer GetOutOfClubRange SqueezeCheckPlayer AddDBCheckPlayer
python SRC/sles_disasm.py ISO/SLES_541.51 dis CalcuPlayerPoint__5Param plMisc_CalcPoint2FromParam IsPlayerRankHigh
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkOTeam_DiscardPlayerFromEnemyPlayerData pwkDb_addFreePlayer pwkDb_transAllFreePlayer2Retire
python SRC/sles_disasm.py ISO/SLES_541.51 callers pwkDb_addFreePlayer
python SRC/plrsim.py show DAT/PARAM 6                         # entry 6's tables, table 0 first
python SRC/sles_disasm.py ISO/SLES_541.51 addr 2b99f8 120    # EDIT::CColor
python SRC/sles_disasm.py ISO/SLES_541.51 addr 25bf40 300    # Transfer List tests and band
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_CheckMoveListData
```
