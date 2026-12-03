<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# `PARAM/TEAM_INIT_DATA.TBB`: the player's new club

At the start of a career you pick a league and a team style. That choice
selects, from this file, the new club's squad, youth team, manager,
coaches and scouts, the first coach and scout candidates, and the rival
club. It is a TBB1 file ([`TBB_FORMAT.md`](TBB_FORMAT.md)) of 9 tables,
all made of u32 fields. The Japanese release's file is byte for byte the
PAL one.

`SRC/teaminit.py` reads and writes it, and the editor's New club tab
edits it. `python SRC/teaminit.py info DAT/PARAM` checks the file.
`python SRC/teaminit.py show DAT/PARAM/TEAM_INIT_DATA.TBB` lists every
table, with players and staff named from `PBDATA_EU.PAC`. `set` edits a
record ([below](#editing)).

## Who reads it

| Address | Symbol | What it shows |
|---|---|---|
| `CEDITPRG.REL 0x1b288` | load list of `CSelectTeamStyleModule` (returned at `0x2d28`) | one entry: `team_init_data.tbb`, folder 4 (`PARAM`) |
| `CEDITPRG.REL 0x2c20`–`0x2cf4` | the module's step function | creates `WP::CSelectTeamStyleTask` (`SIMPRG.REL 0xcbbc0`), takes the file as resource 0 of its list (`GetResourceHandle`, `0x2c5c`), and when the screen is done calls `pwkTeam_Init2(pwkLg_GetMyLeague(), choice − 1, file)` (`0x2ccc`) |
| `SIMPRG.REL 0xcc32c` | `CSelectTeamStyleTask` | the menu lists messages `420:200 + i` for i = 0–3: Counter-Attack, Possession, Individual Play, Teamwork |
| `0x25eae8` | `pwkTeam_Init2(PlLeague, PlMPolicyRange, const TBB_FILEHEADER*)` | reads tables 1, 2, 4 and 5 itself, and passes the file to the three helpers below |
| `0x25dc50` | (squad lookup) | the first table-0 record whose `+0` is the league and `+4` the style, searching `0x3180` bytes (528 records) |
| `0x25dce8` | (own squad) | 18 players from that record on (`slti 0x12` at `0x25df78`) |
| `0x25e190` | (youth team) | table 3, the first record whose `+0` is the league, then 16 records of 16 bytes |
| `0x25e4a8` | (rival club) | team slot 2 (`pwkOteam_GetPointer(2)`): 22 players from table 0, then tables 6, 7 and 8 |
| `0x25e950` | `pwkTeam_Init` | calls `pwkTeam_Init2(0, 0, NULL)` first. Without a file every reader falls back to built-in values ([below](#without-the-file)) |

`TESTPRG.REL`'s `HayasiTest` module also loads the file
(`plResource_LoadRequest(5, …)`, `0x103fc`), and its callback (`0x102b0`)
only checks that tables 0–6 exist. That module is a developer test.
Nothing else asks for `plResource` entry 5: no call in `SLES_541.51`
passes 5, and `SIMPRG.REL`, the only other overlay importing `plResource`
functions, always passes 1.

## Keys

Every record starts with `{u32 league, u32 style}`. A reader finds the
first record with the key it wants and takes a fixed number of records
from there.

- **League** 0–5. `pwkLg_GetMyLeague` gives the league chosen for the club.
  The names are those of `PLRRSRC_INITTEAMDATA`'s divisions
  ([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md)), and each league's block of
  players is mostly of that nation (**empirical**: 84 of 88 per league):

  | 0 | 1 | 2 | 3 | 4 | 5 |
  |---|---|---|---|---|---|
  | England | France | Germany | Italy | Spain | Netherlands |

- **Style** 0–3 (`PlMPolicyRange`): Counter-Attack, Possession, Individual
  Play, Teamwork (**confirmed**, the menu order above).
- Tables read by league alone hold style **4** in every record, and table
  6, read by style alone, holds league **6** (**empirical**). The code never
  reads these values.

## The tables

| # | Bytes | Record | Records | Groups | Read at | Used for |
|---|---|---|---|---|---|---|
| 0 | 12,672 | 24 | 528 | 22 per (league, style) | `0x25dce8`, `0x25e4a8` | squad: the club takes the first 18, the rival all 22 |
| 1 | 3,456 | 24 | 144 | 6 per (league, style) | `0x25ed5c`–`0x25eea8` | manager, youth-team manager, 4 coaches |
| 2 | 1,728 | 24 | 72 | 3 per (league, style) | `0x25eeb4`–`0x25ef7c` | 3 scouts |
| 3 | 1,536 | 16 | 96 | 16 per league | `0x25e190` | youth team |
| 4 | 864 | 24 | 36 | 6 per league | `0x25eba8`–`0x25ec68` | first 6 of the 30-slot Coach Candidate List |
| 5 | 864 | 24 | 36 | 6 per league | `0x25ec84`–`0x25ed40` | first 6 of the 13-slot Scout Candidate List |
| 6 | 48 | 12 | 4 | by style | `0x25e6a8`–`0x25e6e8` | rival's manager |
| 7 | 72 | 12 | 6 | by league | `0x25e6f4`–`0x25e738` | rival's stadium |
| 8 | 480 | 20 | 24 | by (league, style) | `0x25e740`–`0x25e7a8` | rival's club-record bytes |

### People: tables 0, 1, 2, 4, 5 (24 bytes) and 3 (16 bytes)

| Offset | Read as | Field | Where it goes (**confirmed**) |
|---|---|---|---|
| `+0x00` | u32 | league | key |
| `+0x04` | u32 | style | key (4 in tables 3, 4, 5) |
| `+0x08` | u16 (`lhu`) | id | players: database index (`getPbase`). Staff: the game adds `0x6d2e` (managers, 27,950) or `0x78e6` (scouts, 30,950) |
| `+0x0c` | u8 (`lbu`) | age | players: `PlOpinfo +2`, the age, as in `OTEAMMEMBER`. Staff: the slot's byte that the fallback fills from manager-record byte `0x22` (`0x25eff4`) or scout-record byte `0x18` (`0x25f038`) |
| `+0x10` | u8 | contract | players: `PlOpinfo +4` and `PlPinfo +0x21d`, the contract years (fallback 3). Staff: the 4th argument of `plMinfo_InitDb`/`plSinfo_InitDb` (fallback 3) |
| `+0x14` | u32 | salary | in the stored money unit; `SM2MoneySave_WithInRange` (`0x246f90`) rounds it and keeps it within the [salary limits](#salary-limits), and the result ÷ 100 is the salary (`PlPinfo +0x218`; coaches `PlMinfo +0xb8`). Fallback for players 150,000 (`0x249f0`) |

Table 3 has only the first four fields, and player `0xffffffff` is an
empty slot: `getPbase` finds no player and the slot stays empty
(`0x25e2e4`).

**Empirical**, from the file and `PBDATA_EU.PAC`:
- Player ages match the database in 456 of 528 squad records and 42 of
  48 youth records. The table's age is the one the game uses.
- Staff `+0x0c` equals manager field `age` (`+0x22`) in all 180 manager records
  (tables 1 and 4), and scout field `age` (`+0x18`) in all 108 scout records
  (tables 2 and 5). The game shows this byte as the age (tested, below),
  so those two database fields are the staff ages (`age` in `pbdata.py`).
- Contracts: 2–4 years for players, 1–3 for staff. Salaries: 90,000 to
  1,620,000 for players, 360,000 to 900,000 for staff.
- No player in table 0 or 3 is in a computer club's squad (`OTEAMMEMBER`).
  Each league has its own block of made-up players (88 squad ids from
  10,975 on for England, then France, and so on). The four styles share
  none of them. A few foreign players (database ids 22,884 and 25,386,
  for example) appear in every league.
- 48 of table 3's 96 youth slots are empty: each league has 8 youth
  players, aged 16 or 17.

### Squad (table 0)

The club gets records 0–17 of its group (`0x25dce8`), in order, through
`pwkTeam_JoinPlayer`. The captain is the one with the best
`plTeam_GetCaptainFitPoint`. Records 18–21 only go to the rival.

The rival takes records 0–17 (`0x25e580`) and 18–21 (`+0x1b0`,
`0x25e5c8`) of the group for a different style. The table at `0x5531e0`
maps the club's style to the rival's: `{1, 0, 3, 2}`, so Counter-Attack
and Possession face each other, as do Individual Play and Teamwork.

### Staff (tables 1 and 2)

| Record of the group | Becomes |
|---|---|
| table 1, 0 | the manager (`pwkTeam_GetDefaultManager`, the club's `PlMinfo` at `+0x4854`) |
| table 1, 1 | the youth-team manager (youth data `+0x3f00`, job 6 at `+0x3fa0`; job 6 is the youth manager, see [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) |
| table 1, 2–5 | four coaches (`pwork +0x9148`, `0xbc` apart) |
| table 2, 0–2 | three scouts (`pwork +0x8f8c`, `0x94` apart) |

### Candidate lists (tables 4 and 5)

Each league's 6 records fill the first 6 slots of a list of 12-byte
entries `{u32 salary, s16 id + 0x6d2e, u8 contract, u8 age, u8 8}`, and
the remaining slots are set to `-1`: 30 slots at `pwork +0x9ac8` from
table 4, 13 at `+0x9c30` from table 5. Without the file, the lists hold
30 managers (database 29,950–29,979) and 13 scouts (30,953–30,965).

**Tested in PCSX2:** they are the Club House / Club Personnel screens'
**Coach Candidate List** (table 4) and **Scout Candidate List** (table
5). In an England career, both lists showed exactly that league's six
records, with the table's ages and contracts, after the club's own coach
or scout. The **Manager Candidate List** doesn't come from this file. Its
"List criteria" column showed "7 Training cycle" for every candidate;
whether that counts down from the entry's last byte (8) is a guess.

### Salary limits

Every salary in the file goes through `SM2MoneySave_WithInRange` with
price kind 0: the squad (`0x25df08`), the manager (`0x25f370`), the
youth-team manager (`0x25ee14`), the coaches (`0x25ee7c`), the scouts
(`0x25ef48`) and the two candidate lists (`0x25ec24`, `0x25ecfc`). The
game then:

1. rounds the value up to a multiple of the currency's step
   (`EvenUpCalcMove`, `0x246c00`);
2. raises a non-zero value below the minimum to the minimum, and lowers
   a value above the maximum to the maximum (`WithInRange_SM`,
   `0x246d18`). 0 stays 0.

The limits are a table of 12-byte `MinMaxData {min, max, step}` entries
at `0x5eb068 + kind × 0x30 + currency × 0xc`, in units of 100
(`getMinMaxData` `0x246bb8`, `getMinSM` `0x246b58`). The table is in
`.bss`, so it isn't in the executable's file: the static initializer at
`0x24a140` (called from `pwk_money.cpp`'s global constructor
`0x24a2f0`) fills it from constants in its code, and the constructor
(`0x246b08`) rounds min and max up to the step. Kind 1 is the transfer
fees, capped at 7,200,000 in the table's units (720,000,000 in the
stored unit, £120M), which `patch_disc.py --mod transfer-fees` raises
([`ECONOMY.md`](ECONOMY.md#transfer-fees)). The currency is the
money option (`pwkOpt_GetMoney`, `0x24a4c8`); it starts as 2 for
language 0 and as 1 otherwise (`0x24a360`). Its values index the money
rates in [`SAVE_FORMAT.md`](SAVE_FORMAT.md): 0 the stored unit, 1 the
euro, 2 the pound, 3 the yen.

**Confirmed from the game code** (`teaminit.py limits ISO`, which
decodes the initializer), in the stored unit:

| Kind | Currency | Min | Max | Step | As shown |
|---|---|---|---|---|---|
| 0 salary | stored unit | 10,000 | 72,000,000 | 10,000 | – |
| 0 salary | euro | 40,000 | 72,000,000 | 40,000 | €10,000–€18,000,000, steps of €10,000 |
| 0 salary | pound | 60,000 | 72,000,000 | 60,000 | £10,000–£12,000,000, steps of £10,000 |
| 0 salary | yen | 30,000 | 72,000,000 | 30,000 | ¥1,000,000–¥2,400,000,000, steps of ¥1,000,000 |
| 1 transfer fee | (same pattern) | 100,000–600,000 | 720,000,000 | = min | £100,000–£120,000,000 |
| 2 loan fee | (as kind 0) | 10,000–60,000 | 72,000,000 | = min | £10,000–£12,000,000 |
| 3 contract condition | (same pattern) | 1,000–6,000 | 300,000 | = min | £1,000–£50,000 |

Kinds 1 and 2 are named from their callers (`pwkMoney_CalcMove*` and
`pwkMoney_CalcRental*`). Kind 3 limits the money of a contract
condition: `pwkTeam_SetSalary` (`0x266350`) stores a `PlPCont_Cond` at
`PlPinfo +0x220` and keeps its amount at `+0x224` within kind 3
(`0x2663bc`); `pwkTeam_ArrivePlayer` (`0x265450`) does the same. Which
condition it is (a bonus?) isn't traced. The Japanese executable has the
same table (at `0x5e8c68`,
filled by `0x24a5a8`).

So in pounds a salary from this file shows as the value rounded up to a
multiple of 60,000, ÷ 6, at least £10,000 and at most £12,000,000. This
explains the tests below: Dale's 450,000 became 480,000, £80,000, and
Nexxus's report that the highest salary is £12 million. The editor's
New club tab offers 60,000–72,000,000 and shows each salary in pounds
as the game will show it.

### The rival club (tables 6, 7 and 8)

`0x25e4a8` fills the rival's 24-byte club record (the
[`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md) layout, at rival work `+0x10`):

| Club-record field | Value |
|---|---|
| `0x00` rank | 11 (constant, also stored in `pwkOteam` slot 2 `+0xa0`) |
| `0x02` world_rank | 200 (constant, also `+0xa2`) |
| `0x04` manager | table 6, `+0x08` |
| `0x06` stadium | table 7, `+0x08`: the `STADIUM_DATA` row (114 for every league) |
| `0x08`–`0x0a` foreign, newface, search_region | table 8, `+0x08`, `+0x0c`, `+0x10` (one byte each, as `u32`) |
| `0x10` city | the rival's city, rival work `+0x00` |
| `0x12`, `0x14` | 0 |

Rival work `+0x0c`, the stadium name (message category `0x25`), is a
random one of four per league: `league × 4 + rand(4)`.

**Table 6 quirk (confirmed).** The loop at `0x25e6d0` compares each of the
4 records' style with the rival's, but the load in its branch delay slot
is `lw $s3, 8($a0)`, and `$a0` stays at the start of the table. So the
rival's manager is always record 0's (manager 898), and records 1–3
(1,970, 1,247, 1,246) are never read. The Japanese build has the same
load (`0x25e8e8`). `patch_disc.py --mod rival-manager` changes it to
`lw $s3, 4($v1)`, the matching record's manager
([`LMASTER_MOD.md`](LMASTER_MOD.md)). Tested in PCSX2 (Nexxus's report):
with it, a Teamwork career's rival showed a different policy area (the
big blue area on its Information screen) from the unpatched game. The
manager's name isn't shown anywhere in the game.

Table 8 holds foreign 0 and newface 1 everywhere, and search_region 13,
2, 7 or 12 by style.

### Without the file

`pwkTeam_Init` builds a default club before the style screen, with
`pwkTeam_Init2(0, 0, NULL)`:

| What | Built-in value |
|---|---|
| squad | 18 ids at `0x3995a8`: players 25,591–25,608, ages from the database, contract 3, salary 150,000 |
| youth team | 16 ids at `0x3995d0`: players 25,623–25,638, ages 16 + i mod 3 |
| rival squad | players 25,655 + i (`0x6437`) and 25,673 + i (`0x6449`) |
| manager | manager 0 (database 27,950, `pwkTeam_GetDefaultManager` with no record) |
| coaches, youth manager | managers 1–4 and 5 (database 27,951–27,955, `0x6d2f`…), contract 3 |
| scouts | scouts 0–2 (database 30,950–30,952), contract 3 |
| staff lists | see above |

With the file, `0x25dd38` and `0x25e234` copy the table's ids over those
two lists before using them. The built-in players come from the blocks
of low-rank England players with shirts 1–25 (25,591–25,615 and 25,616
on, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#player-id-blocks)). The
launcher's new game keeps them, as its PERSONAL AFFAIRS screen shows
([`SQB_FORMAT.md`](SQB_FORMAT.md#the-developer-launcher)).

## Editing

```bash
python SRC/teaminit.py set DAT/PARAM/TEAM_INIT_DATA.TBB out/TEAM_INIT_DATA.TBB 0:0 player=101 age=30 1:0 salary=1000000
python SRC/patch_disc.py patch disc.iso modded.iso PARAM/TEAM_INIT_DATA.TBB=out/TEAM_INIT_DATA.TBB --copies
```

`<table>:<record>` numbers records from 0 within a table, as `show` prints
them. The editor's New club tab (`SRC/editor.py`) edits the same fields
through the same code (`set_field`, `encode_file`), one page per league
and team style. `set` keeps the file's size, refuses ids outside the database,
bytes over 255 and ids over 65,535, and refuses a key change that would
break a group. Use `-` for an empty youth slot. `teaminit.py roundtrip`
re-encodes every table and rebuilds the file byte for byte (in
`regress.py`).

**Tested in PCSX2.** Squad record 0 of England / Counter-Attack
(A.Hinshelwood, 23) was set to database player 26,046 ("John Terry",
in no computer squad) at age 30, and record 44 (England / Individual
Play) to the same player at 31. A new career in England with
Counter-Attack (the club came out as Dunstable Utd, English League 1)
showed John Terry in the squad at age **30**, as a centre back and
captain. The squad was exactly records 0–17 of the group: 11 starters,
5 on the bench and 2 not registered. Records 18–21, which only the
rival gets, weren't in it. So the game reads this file, the style picks
the group, the club takes 18 records, and the age field is the age the
game shows (not one year more, unlike `OTEAMMEMBER`'s squads, which a
new game shows a year older). The captain is chosen by
`plTeam_GetCaptainFitPoint`, not by record order.

**From playing the game (Nexxus's report).** The team style sets the
starting players, and the rival club gets the opposite style. This
matches the code above (`0x25dc50`, and the style map at `0x5531e0`).

**Tested in PCSX2, more careers on the same disc.**
- England / Individual Play: the squad was records 44–61, with Terry at
  31 in place of record 44.
- England / Teamwork: the rival club (SC Dunstable) had Terry, at 32 in
  2006–07, a season after the start. It also had Sexton, Jennings and
  Challinor, records 62–65, which only the rival gets, all one year
  older than the table. So the rival takes the whole 22-record group
  of the opposite style (Individual Play).
- The same career's manager P.Hodgson, coach H.Dale and scout L.Reily
  are England / Teamwork records 18, 20 and 9 of tables 1 and 2. A
  season later each was a year older, with a year less on the contract.
  So the staff `+0x0c` byte is the age the game shows.
- Through the editor's New club tab, on a `--skip-tutorial` disc:
  England / Counter-Attack records 0–17 set to age 16 showed as **17** in
  the Club House squad list, in 2006–07. Without the skip, the career
  starts in the 2005–06 playoffs and Terry showed the table's 30 (above);
  the skip runs the playoffs' year end and starts a season later, and a
  season later the rival's Terry was 32 for the table's 31. So the age
  shown is the table's plus one per season played, and a
  `--skip-tutorial` career starts one season on. The code is the year
  start ([below](#the-year-start-adds-a-year)), which a normal career
  also runs after its playoffs, so the skip needs no fix.
- Salaries show in pounds as the table's value ÷ 6, the pound rate in
  [`SAVE_FORMAT.md`](SAVE_FORMAT.md): Hodgson 900,000 showed £150,000
  and Reily 540,000 £90,000. Dale's 450,000 showed £80,000: the game
  rounds it up to 480,000 ([salary limits](#salary-limits)).

## The year start adds a year

**Confirmed** (`YRSTPRG.REL`). Every year start runs
`Pwk.YearStartFirstHalf` (the first step of `RootYearStartSeq`, see
[`GAME_FLOW.md`](GAME_FLOW.md#year-start-rootyearstartseq)), which calls
`ZinziYearStart::calcYearStartFirstHalf` (`0x16da0`). Its first call,
`0x16fa8`, makes everyone a year older:

| Address | Who | What changes |
|---|---|---|
| `YRSTPRG.REL 0x16f60` | your 24 players (`pwkTeam_GetMyTeamData`), then your youth team (`pwkTeam_GetYteamData`) | `PlPinfo +0x8` (age) and `+0x21c` each + 1 |
| `0x26c808`, `0x26c850`, `0x26c8d0`, `0x26c918` | your manager, coaches, youth manager, scouts (`pwkTeam_Add*Age`) | age + 1 (`PlMinfo +0x26`, scouts `+0x1c`), contract − 1 (`+0x9e`, scouts `+0x62`) |
| `YRSTPRG.REL 0x17048` | every computer club, 3–441 and then 2 (`pwkOteam_GetPointer`) | for each of 25 squad entries (6 bytes from `+4`): age (`+2`) + 1, contract (`+4`) − 1 |
| `0x25a030` | the pending incoming transfers (`pwkTeam_AddPinfoTransferAge`) | age + 1 |

A new career starts in the 2005–06 playoffs and reaches its first year
start at 2006–07, so every age shown from then on is the table's plus
one, with or without `--skip-tutorial`; the skip only starts the career
after that year start.

## Still unknown

- Whether the candidate lists' "List criteria" counts down from the
  entry's last byte.
- What `PlPinfo +0x21c`, which the year start raises with the age, is
  (years at the club, perhaps).
- Which contract condition the money of price kind 3 is (`PlPinfo
  +0x220`, `+0x224`).

## Checking the claims

```bash
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x16f60 90 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_AddCoachesAge
python SRC/teaminit.py info DAT/PARAM
python SRC/teaminit.py show DAT/PARAM/TEAM_INIT_DATA.TBB 1 6 7 8
python SRC/teaminit.py limits ISO                              # the salary limits
python SRC/teaminit.py limits ISO_JP                           # the same on the Japanese executable
python SRC/teaminit.py roundtrip DAT/PARAM/TEAM_INIT_DATA.TBB  # every table re-encodes
python SRC/sles_disasm.py ISO/SLES_541.51 addr 24a140 110      # their initializer
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_Init2
python SRC/sles_disasm.py ISO/SLES_541.51 addr 25dc50 38      # squad lookup
python SRC/sles_disasm.py ISO/SLES_541.51 addr 25e4a8 220     # rival club, table 6 quirk at 0x25e6d0
python SRC/snr2.py dis ISO/DLL/CEDITPRG.REL 2bf0 70 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL cc310 20 --sles ISO/SLES_541.51
```
