<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Season schedule: `SCHEDULE_SYSTEM`, `SCHEDULE_COMPETITION`, `SCHEDULE_TEAM_ENTRY`

The career calendar is built from three BINPAC packs in `DAT/PARAM`
([`PARAM_DIR.md`](PARAM_DIR.md)). They say which competitions exist, on
which turns of the year their games fall, which clubs enter each one and
who plays whom. `SRC/schedule.py` reads and writes them, and
`SRC/leaguesize.py` builds on it to change a division's size. All their
entries are `TBB1` files ([`TBB_FORMAT.md`](TBB_FORMAT.md)):

| Pack | Entries | Holds |
|---|---|---|
| `SCHEDULE_SYSTEM.PAC/.HED` | 5 named TBBs | the year plan: which schedules exist, when their games fall, host nations, team lists |
| `SCHEDULE_COMPETITION.PAC/.HED` | 164 | one schedule per UID: its games and pairings |
| `SCHEDULE_TEAM_ENTRY.PAC/.HED` | 164 | one per UID: where each entrant's team comes from |

A **schedule UID** (0–163) is one run of games: a league division, a cup
round, a group of a group stage. The game calls it `PLSCHE_GROUP`.
Several UIDs belong to one **competition** (`PLSCHE_COMPE`, 0–71). For
example, UIDs 1 and 2 are both competition 1: one is used when it is the
player's own league, the other when it isn't. Entry *n* of both
164-entry packs belongs to UID *n*, and
[`REGULATION.TBB`](REGULATION_FORMAT.md) is indexed by the same number.
The LMASTER third tier adds UIDs 165–176
([`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3));
this doc describes the disc's 164.

The layouts below are **confirmed** from the game code unless marked
**empirical**. `python SRC/schedule.py info DAT/PARAM` checks all of it
against the disc and reports one problem (UID 117, below). The Japanese
release's three packs and their `.HED` files are byte for byte the PAL
ones (checked with `cmp`), so everything here holds for both
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)).

## Competitions

Message category 100009 names the competitions in capitals, id 10000 +
competition, ids 10000–10056 ([`MBB_FORMAT.md`](MBB_FORMAT.md)). That the
id is 10000 + competition is **empirical**: it agrees with every
competition this doc and [`NEWS_DIR.md`](NEWS_DIR.md#newsmonthflagtbb)
pin down (2 is the English promotion playoff below, 22 and 23 are the
Spanish divisions, 34 has 8 group UIDs and its name list has groups A–H).
Category 100011 has the names per group and round (`European League
Group A`, ...), which weren't matched to UIDs.

The career's Information screen lists the competitions by country (Nexxus's
report, with screenshots from a Spanish club in its first season). The
heading of your own nation reads "Your Country", and the order within a
country is not the id order. The menu is a fixed table in
`SIMPRG.REL` (**confirmed**, `0x213a40`, read by
`INFORMATION_MODULE::CInformationModule`'s code at `0x3ed0` and four
other places): nine headings of six u16 competition ids, `0xffff` for
an empty slot, read as heading × 12 + entry × 2 (the heading from the
module's byte `+0x59f0`). Its rows are the Information menu column
below, in order: England, France, Germany, Italy, Spain, the
Netherlands, European Cup, Other Major Cups and National Match. A
competition missing from it never shows: 33, 44, 46, 48 and 49, and the
third tier's 50–55 ([`UID_LIMITS.md`](UID_LIMITS.md)). An entry opens
the first loaded schedule of its competition (**confirmed**): the
module keeps the loaded UIDs (`getNowCompetitionUIDList`, at module
`+0x5098`, filled at `SIMPRG.REL 0x3bcc`) and `0x4718` gives a UID's
competition, with UIDs 58–67, 68–76, 87–102 and 103–122 (the European
and national cups' groups and rounds) counted as 34, 35, 45 and 47.
An entry's pages come from its slot, not its competition
(**confirmed**, the menu tree's walker `SIMPRG.REL 0x478` and items at
`0x212f00`, 161 × 16 bytes): a slot's code is heading × 10 + entry
(20–25 under Your Country, 30–35 under another nation, 40–43 the
European cups), its children are code × 10 + i, and each child's label
comes from its code (200–206 League Table to Records, 240 "First
qualifying round", 250 "Play-off"). An item entry is `{u32, u32 code,
u8 items, u8 label source, u16 first label, ...}`: the submenu's window
takes its number of items and their labels from the parent's entry
(`0x3694`, `0x3ca8`; code 21 has 7 items from label 0, code 24 2 from
label 9, code 25 2 from label 11). A few parents are redirected to
shared codes by the five groups at `0x213910` (Your Country `110` to
`20`, another nation `1110`–`1114` to `30`).
`--mod third-tier` lists the tier fifth in each nation's row in place
of cup qualifying ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-third-tier-in-the-information-menu)). An entry is greyed out while its
competition has no fixtures yet, and again some time after it has
finished (Nexxus's report). The Greyed column is the state in those
screenshots. That the game drops finished competitions to save memory
is a guess: schedules are loaded one UID at a time
(`CScheEuro::OneLoadCompCB`), but the code that greys the menu and the
point at which a schedule is unloaded weren't traced.

| Competition | Name (English) | Information menu | Greyed |
|---|---|---|---|
| 0 | Premier Division | England 1 | – |
| 1 | Champions Division | England 2 | – |
| 2 | Champions Division Play Off | England 6 | yes |
| 3 | English Cup Qualifying | England 5 | – |
| 4 | English Cup | England 3 | yes |
| 5 | English League Cup | England 4 | yes |
| 6 | French League Division 1 | France 1 | – |
| 7 | French League Division 2 | France 2 | – |
| 8 | French Prime Cup Qualifying | France 5 | – |
| 9 | French Prime Cup | France 3 | yes |
| 10 | French Club Cup | France 4 | yes |
| 11 | First German League | Germany 1 | – |
| 12 | Second German League | Germany 2 | – |
| 13 | German Prime Cup Qualifying | Germany 5 | – |
| 14 | German Prime Cup | Germany 3 | yes |
| 15 | German Club Cup | Germany 4 | yes |
| 16 | Italian League A | Italy 1 | – |
| 17 | Italian League B | Italy 2 | – |
| 18 | Italian League B Play Off | Italy 6 | yes |
| 19 | Italian Prime Cup Qualifying | Italy 5 | – |
| 20 | Italian Prime Cup | Italy 3 | yes |
| 21 | Italian Club Cup | Italy 4 | yes |
| 22 | Spanish League Division 1 | Your Country 1 | – |
| 23 | Spanish League Division 2 | Your Country 2 | – |
| 24 | Spanish Prime Cup Qualifying | Your Country 5 | – |
| 25 | Spanish Prime Cup | Your Country 3 | yes |
| 26 | Spanish Club Cup | Your Country 4 | yes |
| 27 | First Dutch League | Netherlands 1 | – |
| 28 | Second Dutch League | Netherlands 2 | – |
| 29 | Second Dutch League Play Off | Netherlands 6 | yes |
| 30 | Dutch Prime Cup Qualifying | Netherlands 5 | – |
| 31 | Dutch Prime Cup | Netherlands 3 | yes |
| 32 | Dutch Club Cup | Netherlands 4 | yes |
| 33 | European League Round | – | – |
| 34 | European League | European Cup 1 | – |
| 35 | European Club Cup | European Cup 2 | – |
| 36 | International Club Cup | European Cup 3 | yes |
| 37 | European Super Cup | European Cup 4 | yes |
| 38 | World Club Championship | Other Major Cups 1 | yes |
| 39 | Golden Club Cup | Other Major Cups 3 | yes |
| 40 | World Club Cup | Other Major Cups 2 | yes |
| 41 | Asia-Oceania Club Cup | Other Major Cups 6 | yes |
| 42 | American Club Cup | Other Major Cups 5 | yes |
| 43 | African Club Cup | Other Major Cups 4 | yes |
| 44 | Euro National Cup Primary | – | – |
| 45 | Euro National Cup | National Match 1 | yes |
| 46 | World National Cup Primary | – | – |
| 47 | World National Cup | National Match 2 | – |
| 48 | Youth League | – | – |
| 49 | Exhibition Match | – | – |
| 50–55 | English League 1, French League Division 3, Third German League, Italian League C, Spanish League Division 3, Third Dutch League | – | – |
| 56 | Exhibition Match | – | – |
| 57–71 | none | – | – |

The menu shows the shorter forms "1st German League", "1st Dutch
League" and so on. Every competition 0–71 has at least one
`year_schedule_data` row (`python SRC/schedule.py year DAT/PARAM`):

- 44 and 46, the "Primary" rounds, have 10 group UIDs and a playoff UID
  each, which fits category 100011's `Euro National Cup PrimaryGr A`–`J`
  and `PrimaryPlay Off`. They aren't in the menu, nor is 33.
- 48 (Youth League) and 49 (Exhibition, 18 UIDs) are `runtime` rows.
  They get language-dependent badges
  ([`0SYSTEM_DIR.md`](0SYSTEM_DIR.md#competition-badges-match_texture-and-minimatch_texture)).
- 50–55, named as third divisions, are the six `first-promote` UIDs
  142–147, 3 turns at the end of the year.
- 56–71 are the 16 `vs` UIDs 148–163. Only 56 has a name.

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x209b50` | `ScheEuro_SubCtrl::requestLoad` | loads `schedule_system.pac` |
| `0x209bf0` | `ScheEuro_SubCtrl::isCompleteLoad` | loads its 5 entries, then runs the four `init*Data` below |
| `0x20a008` | `ScheEuro_SubCtrl::initYearScheduleData` | 20-byte rows. A row with UID −1 continues the row before it |
| `0x20a170` | `ScheEuro_SubCtrl::getYearSchedule(uid, second)` | finds a row by UID. `second` returns the −1 row after it |
| `0x20a130` | `getScheCompe_FromTBB` | `+4` is the competition |
| `0x20a230` | `isGameOpen_FromTBB(uid, turn)` | bit `turn` of the mask at `+8` |
| `0x209968` | `YEAR_SCHEDULE::get_open_turn` | first set bit of the 12-byte mask, plus 96 per year of delay from `+5` |
| `0x209f40` | `getOpenNation(compe, years)` | 44-byte `open_nation` rows |
| `0x205728` | `CScheEuro::getNationFromScheCompe` | passes `pwkGen_Keika()` (years played) as `years` |
| `0x2072a8`, `0x207458`, `0x2075c8` | `CScheEuro_{Normal,FirstPromote,VS}::acceptLoadRequest` | the load condition in `+6` |
| `0x2068f8` | `CScheEuro::OneLoadCompCB` | a `SCHEDULE_COMPETITION` entry and the UID's masks go to `decodeBlockData`/`decodeGameTurn`. `savectrl[uid]` picks the save buffer |
| `0x2dc258` | `Sche_Block_decode_main2` | the competition entry layout |
| `0x2dfb28` | `scheCtrl_GetMatchupBufferSize` | a knockout's matchup buffer: header `0x0A` and `0x0F` |
| `0x2dcc80` | `ScheduleControllerBaseSystem::entryWinTeamTournament` | a tie's winner goes where its table 3 link says |
| `0x2dc650` | `scheCtrl_InitGameDay` | game day *k* is the *k*-th set bit of the turn mask |
| `0x2dab38` | `getOneGameFromBlockAndGameIndex` | home = `pair[swap]`, away = `pair[1 − swap]` |
| `0x20a298` | `ScheEuro_TeamEntry::makeTeamEntryIDList` | the team-entry layout and its four record kinds |
| `0x20a4b8`, `0x20a5e0`, `0x20a828`, `0x20a770` | `LastRank_`, `NowRank_`, `List_`, `PlTeamId_TeamEntryProc` | what each record kind reads |
| `0x20ad10` | `ScheEuro_TeamEntryList::initMakeList` | the 9 `make_list` tables |
| `0x20b188` | `ScheEuro_TeamEntryList::requestMakeList` | `make_list` table 0 rows. The jump table at `0x52fb10` picks the source |
| `0x21dc60` | `Param::plRec_MatchRegulations(group)` | `REGULATION.TBB` row = UID. VS UIDs 148–163 can be overridden at runtime |
| `SIMPRG.REL 0x213a40` (read at `0x3ed0`, `0x4180`, `0x426c`, `0x45e8`, `0x47e4`) | `INFORMATION_MODULE::CInformationModule` | the Information screen's competition menu: 9 headings × 6 u16 ids, `0xffff` empty |

## Turns

A year has **96 turns**. `get_open_turn` returns `years × 0x60 + bit`, and
the masks are 12 bytes (96 bits). A schedule's games fall on the turns whose
bits are set in its mask, in order. Game day 0 is on the first set bit, and
so on.

**Empirical:** the year starts in July and has 8 turns a month: 4 weeks
of a midweek turn and a weekend turn, so turn 0 is July week 1 midweek
and turn 11 is August week 2 weekend. The career screen shows the same
steps ("Week 1 Mid-Week Jul.", "Week 1 Weekend Jul."), and the English
first division's 38 game days run from turn 11 to turn 85 (May week 3
weekend), almost every weekend in between. The cups, the European
competitions and the national-team dates fall on midweeks, and the
national teams have all of June.

## `SCHEDULE_SYSTEM.PAC`

| Entry | Name | Tables | Contents |
|---|---|---|---|
| 0 | `year_schedule_data.tbb` | 1 | 184 × 20 bytes: one row per UID plus 20 second-year rows |
| 1 | `open_nation.tbb` | 1 | 72 × 44 bytes: host nation of each competition |
| 2 | `make_list.tbb` | 9 | team-list definitions |
| 3 | `PeriodName.tbb` | 2 | round names (`initPeriodNameData` `0x209d90`), see [the round names](#building-a-knockout) |
| 4 | `savectrl.tbb` | 1 | 164 × u8, one save-buffer type per UID: type 0 for 62 UIDs, 1 for 36, 2 for 66 ([`UID_LIMITS.md`](UID_LIMITS.md#the-save-pools)) |

### `year_schedule_data` row (20 bytes)

| Offset | Type | Meaning |
|---|---|---|
| `0x00` | s16 | UID. **−1**: the second-year part of the row above it (20 rows). Such a schedule runs across the year end (`isOverYear` `0x20a0c0`) |
| `0x02` | u8 | start turn, at or before the first set bit (**empirical**). In a −1 row it is copied into the row above if that row's is `0xff` |
| `0x03` | u8 | end turn, `0xff` = none. A −1 row's value plus `0x60` is written into the row above |
| `0x04` | s8 | competition (`PLSCHE_COMPE`), 0–71 |
| `0x05` | u8 | year of the 4-year cycle when it starts (1–4), `0xff` = every year |
| `0x06` | u8 | load condition, see below |
| `0x07` | u8 | 1: the result is kept. **Confirmed**: `CScheEuro::calcCompetetionFinish` (`0x205f88`) returns at once unless it is 1, so only then are the past record, the honours and the title effects written. 1 on 57 rows (the leagues and each cup's final stage), 0 on 107 (qualifying rounds, group stages, the tutorial, VS, the runtime friendlies) |
| `0x08` | u8[12] | turn mask: bit *t* set = a game day on turn *t* |

The load condition in `+6` decides whether a UID is loaded in each mode:

| Value | Normal mode | Rows |
|---|---|---|
| 0 | always | 69 |
| 1 | only if the competition's nation is the player's | 24 |
| 2 | only if it isn't | 24 |
| 3 | only if selected at runtime (`pwkEvCom_GetRuntimeSelectCompe`) | 25 |
| 4 | first-promotion mode only, own nation | 6 |
| 5 | VS mode only, when selected | 16 |

Values 1 and 2 come in pairs for the same competition. The own-league
version usually has more game days (UID 1 has 50 and UID 2 has 46), which
gives the player's league more fixtures on screen.

### `open_nation` row (44 bytes)

`{s16 compe, s16 start, s16 nation[20]}`, one row per competition, in
order. With `start == −1` the host is `nation[years % 20]`. Otherwise it is
`nation[((years + 1 − start) / 4) % 20]`, so the host changes every 4
years (World Cup and European Championship style). Only competitions
44–47 have a `start` (1–4). 57 of the 72 rows repeat one nation 20 times.

### `make_list` (9 tables)

Table 0 has 71 rows of 4 bytes, one per list kind (`eLIST_KIND`). A list
is filled on first use:

| Offset | Type | Meaning |
|---|---|---|
| `0x00` | u8 | number of teams in the list |
| `0x01` | u8 | parameter: nation or region. For the `list` source, `value − 0x67` picks one of tables 3–8 |
| `0x02` | s8 | source: 0/1 UEFA coefficient, 2/3 club rank, 4/5 FIFA ranking, 6 fixed list, 7 domestic (the player's nation) |
| `0x03` | u8 | option passed to the source function |

Table 1 is `MAKE_UEFA_LIST` (77 × 4 bytes, `initMakeUefaList`
`0x20ae48`), table 2 picks the pre-season list, and tables 3–8 are the
fixed lists. The UEFA and FIFA sources (`0x20b4a8`, `0x20b848`) aren't
decoded yet.

**Table 2: the pre-season list (confirmed).** 4 rows of
`{s16 kind, s16 from}`: (70, 18), (69, 12), (68, 6), (67, 0).
`getMakeList_Preseason` (`0x20ae88`) takes the first row whose `from` is
at most its argument (the screen's date step), and the last row
otherwise. The Schedule screen's **Pre-season match** list
(`SIMPRG.REL 0xa42d4`) is that kind's list, copied before the lists are
freed. Kinds 67–70 are 12 clubs each from the fixed lists 5–8 (below).

**The club rank source (confirmed):** `getTeamIdFromRegion` (`0x20b028`)
takes every club 2–440 of the region once with its rank (`+0xa2`), sorts
them by it, and with the option drops the clubs of the UEFA lists.

**The domestic source (confirmed):** `getList_SRC_KIND_DOMESTIC`
(`0x20b968`) takes last season's final tables of the player's nation's
two divisions (`pwkRec_GetCompePastRecord`, 32 places each), drops clubs
1 and 2 (yours and the rival) and, with the option, the clubs of the
nation's UEFA list, and keeps the rest in table order. Kind 66 is this
list, 37 places; with Germany's 36 clubs less those three groups it
holds about 28.

### The fixed list source

`getList_SRC_KIND_LIST` (`0x20bb50`, **confirmed**) fills a list from
the rows of a fixed list, `{u8 kind, u8 first, u8 last, u8 0}`: a random
club from ranks `first`–`last` of that kind's list. `ListData::getTeam`
(`0x20ab78`) clamps both ranks to the list's end, hands each entry out
once (a flag per entry), moves on to the next free entry, and when the
range is used up returns the list's first club. A club already in the
list is retried with the next rank, up to 100 times; after that the
retail code keeps the repeat (`0x20bc60`).

The pre-season rows ask the domestic list for ranks up to 37, more than
it holds (list 5: ranks 1–37, 11–37 and six times 21–37; lists 6–8
similar), so the late slots use up the range and the list's first club
comes twice. Seen in the game: Hannover 96 twice, places 7 and 8 of a
2006-07 pre-season list (Nexxus's report, 2026-12-13, save state read
back: the list in RAM holds team 98 twice). `--mod preseason-repeats`
leaves such a slot out ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).
Kinds 64 and 65 use the same source with one rank from a different
nation's list per row, so they can't repeat a club.

## `SCHEDULE_COMPETITION.PAC` entry

A TBB with 3 tables (league) or 4 (knockout).

### Table 0: header (16 bytes)

| Offset | Type | Meaning |
|---|---|---|
| `0x00` | u16 | the UID. Not read by the game. Entry 81 says 80 |
| `0x02` | u16 | a competition number. Not read by the game, and not the `year_schedule_data` one |
| `0x04` | u8 | type: 0 league, 1 knockout |
| `0x05` | u8 | entrants |
| `0x06` | u16 | pairings |
| `0x08` | u16 | games |
| `0x0A`–`0x0F` | u8 × 6 | copied to the block at `+0x1a`, `+0x16`, `+0x17`, `+0x19`, `+0x18`, `+0x1b`. Zero in leagues. `0x0A` and `0x0F` set the size of the matchup buffer, below; the rest unknown |

**Confirmed** (`scheCtrl_GetMatchupBufferSize` `0x2dfb28`): a knockout's
matchup buffer, the working copy of its pairings, holds the pairings plus
one place per club that leaves: 2 × pairings when `0x0A` is 2, else
pairings + 1, or + 2 when `0x0F` is non-zero. `Sche_Block_decode_main2`
fills the places past the pairings with `0xff`. On the disc `0x0A` is 2
in the single-round UIDs, whose every winner leaves (UIDs 4, 58, 97,
the 2-club friendlies, ...), and 3 in the other knockouts; `0x0F` is 1
in UID 122 only, the one with a match for third place (two clubs leave,
its final's winner and the third-place winner). UID 80, a single final,
has `0x0A` 3 too: with one pairing both rules give 2 places.
**Empirical:** `0x0B`–`0x0E` are 1, 1, 1, 1 in the 20 knockouts with
two-legged ties, 0, 0, 0, 0 in the 19 one-game friendlies (UIDs 124–141
and 148) and 0, 1, 0, 1 in the other 48.

**Empirical:** a league has `n(n−1)/2` pairings and plays each twice or
once. A knockout has `n − 1` pairings (fewer for a single round: UID 4 has
28 entrants and 14 ties).

### Table 1: games (4 bytes each)

| Bits | Meaning |
|---|---|
| `w0` 0–7 | game day. Days run 0 to *d* − 1 with no gaps |
| `w0` 8–9 | unknown (only bit 8 is ever set, so 0 or 1). **Empirical** (all 164 UIDs, both releases): the same for every game of one game day. Set on every day of 111 UIDs and on no day of 13 (UIDs 50, 51, 117, 123 and the odd UIDs 125–141). On some days of 40: the 18 domestic divisions (UID 0: days 0, 18 and 35; UID 1: 11 of its 50 days, most of them midweek turns) and 22 cup and group UIDs (the promotion playoffs UIDs 3 and 31 have it on all but their last day) |
| `w0` 10–13 | round (**empirical**): 1 final, 2 semi-final, 3 quarter-final, 4 last 16, 0 anything else |
| `w1` 0–8 | pairing index |
| `w1` 9–10 | home/away swap: home is `pair[swap]` |

### Table 2: pairings (2 bytes each)

`{u8 slot_a, u8 slot_b}`. In a league both are entrant slots. In a knockout
the first round names entrant slots and later rounds name winner slots
after them (for example `3c 3d` in the 32-team UID 6 final).

### Table 3: next pairing (knockout only, 2 bytes each)

`{u8 pairing, u8 side}`: where the winner of each pairing goes. A value at
or past the pairing count means the winner leaves this competition (the
final, and single-round ties that feed another UID): the pairing count
plus the order the clubs leave in, so the place past the pairings in the
matchup buffer that the club goes to.

**Confirmed:** `ScheduleControllerBaseSystem::entryWinTeamTournament`
(`0x2dcc80`) reads a decided tie's link here (block `+0x24`) and
`_scheCtrl_EntryTeamToMatch` (`0x2dca48`) writes the winner into the
matchup buffer at that pairing and side. So these links decide the
bracket, and a winner slot in table 2 is only a placeholder until the
tie is played. **Empirical:** in every knockout but four the two agree
(the winner of pairing *p* is named as slot entrants + *p*, where its
link points). The 10-club cups UIDs 17, 37 and 46 name the winners of
pairings 1–4 in other places than their links (pairing 5 names the
winner of pairing 1 where the link sends pairing 3's), and UID 122's
third-place match names its sides as slots 30 and 31.

### Game days and the turn mask

Game day *k* is played on the *k*-th set bit of the UID's turn mask
(`scheCtrl_InitGameDay`), counting the second-year row's mask after the
first. So the number of game days must equal the number of set bits. That
holds for 163 of 164 UIDs. **UID 117** has 6 game days (12 games) but only
3 bits. Its header says competition 34 where its neighbours (UIDs 114–121)
say 47, so it looks like a group from competition 34 (UIDs 59–66, 6 game
days each) left in the wrong slot. What the game does with the extra days
isn't known.

## `SCHEDULE_TEAM_ENTRY.PAC` entry

A TBB with 4 or 5 tables of 6-byte records (all 164 on the disc have 5).
Table 0 is the header:

| Offset | Type | Meaning |
|---|---|---|
| `0x00` | u8[2] | `{UID, 0}` (**empirical**: all 164 entries, both releases). Whether the game reads them isn't known |
| `0x02` | u8 | `LAST_RANK` records used |
| `0x03` | u8 | `LIST` records used |
| `0x04` | u8 | `NOW_RANK` records (0 = skip the table) |
| `0x05` | u8 | `PLTEAMID` records |

The four counts add up to the number of entrant slots. For every UID
except the runtime-selected ones, that equals the competition's entrant
count. Tables 1–4 hold the records, one kind per table:

| Table | Kind | `+0` | `+1` | `+2` | `+3` | `+4` (s16) | Team |
|---|---|---|---|---|---|---|---|
| 1 | `LAST_RANK` | slot | rank | shuffle | – | competition | the team that finished `rank` in that competition last season (`pwkRec_GetCompePastRecord`) |
| 2 | `LIST` | slot | first rank | last rank | – | list kind | a random team from ranks `first`–`last` of that `make_list` |
| 3 | `NOW_RANK` | slot | rank | shuffle | keep | UID | the team currently at `rank` in that UID's table. Skipped if that UID isn't loaded |
| 4 | `PLTEAMID` | slot | – | shuffle | – | team id | that club (`1`–`0x22d`) |

- **shuffle:** a non-zero value puts the slot into a random reshuffle
  (`RandamSort`).
- **keep:** a zero `+3` in a `NOW_RANK` record stores the source UID with
  the slot.
- **Special `LIST` kinds:** −4 is the host nation's national team, −3 is
  team 1, and any other negative kind leaves the slot empty. The 18
  runtime friendlies (UIDs 124–141) use −2.
- **Out-of-range team ids:** `PLTEAMID` ids outside 1–557 leave the slot
  empty. UIDs 156, 157, 162 and 163 use 558.

Because a `NOW_RANK` record for an unloaded UID is skipped, the same slot
can be listed once per alternative. UID 3 fills its 4 slots from UID 1
*or* UID 2, whichever was loaded.

### What decides the first season's leagues

A league's slots are `LAST_RANK` records: places in last season's
tables of its own and its neighbouring competitions. At the start of a
new game, `PLRRSRC_INITTEAMDATA.TBB` table 1 seeds those past records
(`pwkRec_SetPastRecordLastTeam`, see
[`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md#table-1-last-seasons-order-7168-bytes)).
So that table decides which clubs start in which division, and this pack
decides how they are placed.

**England**, from the team-entry records of UIDs 0, 1 and 3 (`python
SRC/schedule.py entry DAT/PARAM 0`):

| UID | Takes |
|---|---|
| 0, first division (20) | ranks 1–17 of competition 0 (the first division), ranks 1–2 of competition 1 (the second division), rank 1 of competition 2 |
| 1, second division, own nation (26 slots) | ranks 18–20 of competition 0, ranks 2–4 of competition 2, ranks 7–26 of competition 1 |
| 3, competition 2 (4 entrants) | ranks 3, 6, 4 and 5 of the second division's current table (`NOW_RANK` of UID 1, or UID 2 when the second division isn't your league) |

UID 3 is a knockout of 5 games over 3 days: pairings 0 and 1 played home
and away (3rd v 6th, 4th v 5th), then their winners in one game. So
competition 2 is the **promotion playoffs**: the top two go up, 3rd to
6th play off for the third place, and the three losers stay down. The
second division keeps every other club; nothing is relegated from it, as
the retail game has no third tier (Nexxus's report; `--mod third-tier` adds
one,
[`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3)).

**Your club and the rival.** After the tutorial the game adds your club
and the rival to your nation's second division, which grows by 2 (Nexxus's
report). That fits the slot counts: the own-nation UID 1 has 26 slots
and takes ranks 7–26 of competition 1, whose record holds 24 clubs, so
ranks 25 and 26 are the two new clubs; the other-nations UID 2 has 24.
**Confirmed:** `ScheCallback_ProcPromotion` (`0x1131c8`), once at a
career's start, puts your club and the rival in the first two empty
places of your second division's past record (the second divisions by
nation in a table at `0x51ad70`), which are ranks 25 and 26 in England
([`LMASTER_MOD.md`](LMASTER_MOD.md#improvements)). The other leagues'
UIDs follow their own rules, not checked here.

## Writing

`python SRC/schedule.py roundtrip DAT/PARAM` re-encodes every entry of the
three packs from its fields (year rows and their turn masks, competition
headers, games, pairings and next links, team-entry headers and records)
and rebuilds each pack with `pac.py`'s BINPAC writer: all 333 entries and
the three packs come out byte for byte (in `regress.py`).

A rebuilt pack goes with a new `.HED`. Each `.HED` is the pack's header
padded with zeros to its own size (4,096 or 2,048 bytes), and the game
reads entry offsets from it: the copies it loads are
`PRELOAD/STATIONFILE.PAC` entries 1 and 2 (whole game), while
`SCHEDULE_COMPETITION.PAC` and `SCHEDULE_TEAM_ENTRY.PAC` are read from
their own files, and `SCHEDULE_SYSTEM.PAC` from `STATIONFILE.PAC` entry 0
(`python SRC/preload.py who DAT SCHEDULE_COMPETITION.HED`). So an entry
that changes size moves the entries after it, and the pack and its
`.HED` must be written together; `patch_disc.py --copies` then updates
the `STATIONFILE` copies.

`schedule.py shift` moves UIDs' game days by `delta` turns: the turn
mask and the start turn. The end turn stays, a UID that runs across the
year end is refused, and the start may not pass the first game day. The
games are by game day, so `SCHEDULE_COMPETITION` doesn't change, and the
year rows keep their size, so neither does the `.HED`.
`patch_disc.py --mod national-cups` uses it ([`LMASTER_MOD.md`](LMASTER_MOD.md)):

```bash
python SRC/schedule.py shift <SCHEDULE_SYSTEM.PAC> <out.PAC> <delta> <uid>[-<uid>] ...
python SRC/schedule.py shift DAT/PARAM/SCHEDULE_SYSTEM.PAC out/SCHEDULE_SYSTEM.PAC -1 98-102 114-122
```

`schedule.py balance` rebuilds the badly balanced league templates
([below](#building-a-league-of-another-size)) with `set_league` at their
own size: by default UIDs 1, 11, 30, 40, 48, 154 and 155, the ones with
more than two games running at one venue. The entrants, game days and
counts stay, so each entry keeps its size and the pack its header: the
`.HED` and its `STATIONFILE` copy don't change. Game bit `w0` 8 stays with
its game day. A UID already balanced (as `leaguesize.py build` leaves the
leagues it rebuilds) is left alone, so it also works on a league build's
pack. On both releases it changes exactly those seven entries, and
`schedule.py info` finds nothing new. `patch_disc.py --mod
league-balance` uses it ([`LMASTER_MOD.md`](LMASTER_MOD.md#improvements)):

```bash
python SRC/schedule.py balance <SCHEDULE_COMPETITION.PAC> <out.PAC> [<uid> ...]
python SRC/schedule.py balance DAT/PARAM/SCHEDULE_COMPETITION.PAC out/SCHEDULE_COMPETITION.PAC
```

## Building a league of another size

Changing a division's size needs a new league schedule for that many
clubs. `schedule.py` builds one, and `leaguesize.py build` puts it into
the packs ([below](#where-the-clubs-come-from)).

**The disc's leagues (empirical, all 77 league UIDs):** there is one
fixed schedule per size. Every league of the same size and number of
legs has exactly the same games: all seven 20-club leagues (UIDs 0, 10,
12, 20, 28, 38, 49) are one template, so are the three 18-club ones and
so on. In every even-sized league each club plays once per game day,
and a double round robin uses 2(*n* − 1) days. The second half repeats
the first half's days in the same order with home and away swapped (day
19 of the 20-club league is day 0 reversed). Pairings are listed in the
order they are first played, each as (home, away) of its first game,
and return games have swap 1. The 5-club groups (UIDs 87–96 and
103–112, the groups of the two national cups' "Primary" rounds) are
irregular: some clubs play twice on one day.

The templates differ a lot in how well home and away games alternate:

| Clubs, legs | UIDs | Longest run at one venue | Breaks (two in a row at one venue) |
|---|---|---|---|
| 20, 2 | 0, 10, 12, 20, 28, 38, 49 | 2 | 54 |
| 22, 2 | 11, 30, 40, 48 | 7 | 400 |
| 24, 2 | 2, 29, 39 | 2 | 168 |
| 26, 2 | 1 | 9 | 512 |
| 8, 1 and 2 (VS) | 154, 155 | 5 | 28, 56 |

`schedule.py balance` ([Writing](#writing)) rebuilds the 22- and 26-club
leagues and the 8-club VS leagues at their own size, to a longest run
of 2. The 10-club runtime league (UID 123) reaches 3 and is left as it is.

**The generator** (`league_days`, `league_tables`, `set_league`) uses
Berger tables (the circle method): club *n* − 1 stays put while the
others rotate, and every club alternates home and away. The second half
plays the first half's rounds again with home and away swapped,
starting from round 1, so round 0's return games come last. That keeps
the run at one venue to 2 at every size, gives 2*n* breaks in a double
round robin (40 for 20 clubs, against the disc's 54), and puts every
rematch at least *n* − 2 game days after the first meeting. A plain
same-order mirror gives runs of 3 where the halves meet, and a
reverse-order mirror gives back-to-back rematches. An odd number of
clubs gets a rest day: a dummy club joins the draw and its games are
left out. Sizes run from 2 to 32 clubs: the pairing index is 9 bits, so
*n*(*n* − 1)/2 must stay under 512.

`python SRC/schedule.py league DAT/PARAM` builds every size once and
twice round, checks each (every pair of clubs meets the right number of
times, home once each in a double round robin, no club twice on one
day) and prints it beside the disc's template of that size. `python
SRC/schedule.py league DAT/PARAM 22` prints one day by day. A rebuilt
entry encodes and re-reads with no problems; a 22-club UID 0 grows from
2,000 to 2,416 bytes, which moves the entries after it (see
[Writing](#writing)).

`python SRC/leaguesize.py build` puts it all together
([below](#where-the-clubs-come-from)). It also adds the club ranking's
rows: the game skips a division whose size has no row in
`CLUB_RANK_SYSTEM.TBB` (**confirmed**), so a resized league needs them,
England at 22 six of them
([`PARAM_DIR.md`](PARAM_DIR.md#club_rank_systemtbb-the-club-rankings-tables)).
What a bigger league might still break is under
[Still unknown](#still-unknown).

### Where the clubs come from

**Empirical, all six nations** (`python SRC/leaguesize.py nations
DAT/PARAM`): a nation's two divisions follow one pattern.

| Division | Slots (`LAST_RANK` of last season, in this order) |
|---|---|
| First (UID 0 for England) | its own ranks 1–*k*, then the second division's promoted clubs and, where there are playoffs, the playoff winner |
| Second, other-nations (UID 2) | the first division's ranks after *k* that go down, the playoff losers, then its own ranks *m* + 1 to the end |
| Second, own-nation (UID 1) | the same plus 2 more ranks: your club and the rival |

*k* is 17 (15 in Germany and the Netherlands) and *m* is 6 in England
and Italy (ranks 1–2 promoted, 3–6 to the playoffs), 3 in France,
Germany and Spain (three promoted, no playoffs) and 7 in the
Netherlands, whose playoff groups (UIDs 50–51) take the first
division's 16th and 17th (`NOW_RANK`, the current table) and second
division ranks 2–7. The playoffs (UID 3 for England) take ranks 3–6 of
the second division's current table. The cups draw on the same ranks:
England's UIDs 4–7 name first-division, second-division and playoff
ranks by `LAST_RANK`.

The first season is built from the past records that
`PLRRSRC_INITTEAMDATA.TBB` table 1 seeds: England's record 0 (the first
division, 20 clubs), 1 (the second, 24) and 2 (the playoffs: the
winner, then the three losers, who are ranks 3–6 of record 1). Your
club and the rival fill the own-nation version's last two slots, ranks
past the seeded record. Played out from the disc's records with these
slots, every nation's first season puts each of its clubs in exactly
one division.

**Changing the size.** A nation's clubs are fixed, so the first
division grows by as many clubs as the second loses. `leaguesize.py`
moves clubs at the boundary in the seeded records: to grow the first
division by *d*, the second division's ranks *m* + 1 to *m* + *d* (its best
clubs outside the promotion and playoff places) move to the first
division's ranks *k* + 1 to *k* + *d*, above the relegation places; to
shrink it, its ranks *k* − *d* + 1 to *k* move to the second division's
ranks *m* + 1 onward. Every `LAST_RANK` reference, in the leagues and in
the nation's cups, is renumbered so it names the same club; `NOW_RANK`
references to places counted from the bottom of a table (the Dutch
playoffs) move with its size. The moved clubs' slots go to the other
division's UIDs, and table 0's starting divisions get the new records'
clubs. For England at 22 clubs: the first division keeps ranks 1–19
plus the two promoted clubs and the playoff winner, ranks 20–22 go
down, and the second division has 22 clubs (24 with yours and the
rival).

`python SRC/leaguesize.py plan DAT/PARAM England 22` shows the new slots
and the checks. `build` writes the three schedule packs with their
`.HED`, `PLRRSRC_INITTEAMDATA.TBB`, `REGULATION.TBB` and
`CLUBRESULT.TBB`, with the leagues' games (`set_league`), game days
(`league_turns`) and club counts (`clubs` in
[`REGULATION_FORMAT.md`](REGULATION_FORMAT.md#place-slots) and
[`CLUBRESULT_FORMAT.md`](CLUBRESULT_FORMAT.md)) for the new sizes,
reads them back and plays out the first season again. It takes several
leagues at once (`build DAT/PARAM out England 22 France 18`), and with
`--over <folder>` reads each file from that folder when it is there, as
the editor's Season tab does with its mod folder.

**The sizes a first division can take** (`leaguesize.allowed`, which
`plan` prints): each division holds 2–26 clubs, the limit of a division
in table 0 (`plLg_EntryTeamSetToDiv`); no more clubs move down than
are safe from relegation (*k*), and no more move up than sit below the
promotion places (the second division's size less *m*); and every
league's game days must fit its season, its own turns plus the free
ones `league_turns` can add. A bigger first division needs more game
days and a smaller one gives them to the second, so the range has no
gaps:

| Nation | First division now | Can take | One club fewer | One club more |
|---|---|---|---|---|
| England | 20 | 20–24 | UID 1 needs 54 game days, has 51 | UID 0 needs 50, has 48 |
| France | 20 | 16–24 | UID 11 needs 54, has 51 | UID 10 needs 50, has 49 |
| Germany | 18 | 12–26 | UID 20 needs 54, has 50 | 27 clubs is over 26 |
| Italy | 20 | 20–24 | UID 29 needs 50, has 49 | UID 28 needs 50, has 46 |
| Spain | 20 | 18–24 | UID 39 needs 54, has 52 | UID 38 needs 50, has 47 |
| Netherlands | 18 | 16–22 | UID 49 needs 46, has 44 (UID 48 too) | UID 47 needs 46, has 42 |

The lower end is always the second division's own-nation version
(yours and the rival's clubs make it 2 bigger), except in the
Netherlands, where both versions run out of days at 15. Empirical:
`plan` accepts exactly these sizes for every nation (tried 1–29), and
`build` writes and checks every nation at both ends and all six at
their largest in one go. The free turns are counted on the disc's
calendar; a mod that already moved a league's game days gets a range
from its own files. The national teams' dates stay closed (Nexxus's
choice, 2026-11-12; [why](#game-days-for-a-league-of-another-size)).

**Tested in PCSX2** (Nexxus's report): England's first division at 22
clubs (`leaguesize.py build`, patched with `--copies` and
`--skip-tutorial`, disc `LMAST-eng22-test.iso`). In 2006–07 the Premier
Division table had 22 clubs, Reading and Sheffield U among them with
the promoted Sunderland and Wigan and the playoff winner West Ham. The
Champions Division had 24, the player's club and the relegated Crystal
Palace among them, and the player's club had 46 league fixtures: the
last three on May week 1 weekend, May week 2 midweek and May week 2
weekend, the last three turns `league_turns` gave UID 1. Saving and
reloading during the season worked.

The second season worked too (Nexxus's report, with screenshots). The
2006–07 Premier Division ended with all 22 clubs on 42 games, and the
bottom three (Sunderland, Reading and Sheffield U) went down. The
Champions Division ended on 46 games: Ipswich and Leeds went up, and
ranks 3–6 (Southampton, Crystal Palace, SC Nottingham, Burnley) went
into the playoff, paired 3rd against 6th and 4th against 5th.
Southampton won it. In 2007–08 the Premier Division table again ran to
22 clubs, with Ipswich, Leeds and Southampton in it. The Champions
Division had Sunderland, Reading and Sheffield U, and Crystal Palace
and SC Nottingham, two of the losing playoff clubs, were still there.
The screenshots show that table only down to 15th place, so its 24
clubs rest on Nexxus's report.

### Game days for a league of another size

**Empirical, all 21 domestic league UIDs** (the 18 divisions, the
Dutch playoff groups 50–51 and the runtime league 123): no league game
day falls on a turn with a game of a competition whose host changes
(the European club competitions 33–37, the national teams 44–47 and
the runtime cups 38–43) or of a knockout of the league's own nation.
The one exception is May week 3 weekend, the last game day of UIDs 0,
28 and 123, which is also a turn of the English and Italian promotion
playoffs (UIDs 3 and 31); only second-division clubs play in those.
`league_turns` keeps clear of the playoffs anyway. Competitions 0–32
each belong to one nation in `open_nation`: 0–5 England, 6–10 France,
11–15 Germany, 16–21 Italy, 22–26 Spain, 27–32 the Netherlands, in the
order of the starting leagues. The second divisions, which have more
game days, put the extra ones on free midweeks.

So a league's **free turns** are the turns inside its season (its first
to its last game day) that hold none of those games and none of its
own. `league_turns(uid, days)` adds free turns or drops game days to
reach a number of days: each added turn goes into the widest gap
between game days, a weekend before a midweek, and each dropped one is
a midweek first, then the one that leaves the smallest gap; the first
and last game days stay, so the season keeps its dates. For the English
first division at 22 clubs (42 days) it adds August week 3 midweek,
September week 1 midweek, October week 2 weekend and March week 1
weekend.

Room in each division within its current season (`python SRC/schedule.py
turns DAT/PARAM`). A second division's own-nation version holds your
club and the rival as well, 2 more than the other-nations version, so
it limits how far that division can grow:

| League | First division: clubs now, most | Second division (other-nations / own-nation): now, most |
|---|---|---|
| England (UIDs 0, 2, 1) | 20, 24 | 24 / 26; can't grow |
| France (10, 12, 11) | 20, 24 | 20 / 22; up to 24 |
| Germany (19, 21, 20) | 18, 26 | 18 / 20; up to 24 |
| Italy (28, 30, 29) | 20, 24 | 22 / 24; can't grow |
| Spain (38, 40, 39) | 20, 24 | 22 / 24; up to 24 |
| Netherlands (47, 49, 48) | 18, 22 | 20 / 22; up to 22 |

The second division's figures are its other-nations version's, held to
26 by table 0 ([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md)); its
own-nation version, with your club and the rival, is 2 more.

**The national-team dates stay closed.** Six of a second division's
blocked midweeks are blocked only by the national teams: Sep w3, Oct w2,
Nov w2, Nov w3, Feb w3 and Mar w3, the qualifying dates of competitions
44 and 46, which every division's season spans. No club plays on them,
and on each the squads are called up and released on the match turn
itself (flags 1+4+8 in
[`SCHEDULE_LIST.TBB`](PARAM_DIR.md#schedule_listtbb-the-national-team-calendar)).
The tools never put a league game there: the calls are kept apart on
purpose (Nexxus's choice, 2026-11-12; an option to open them was
built and removed before it was ever played in the game). Starting the
season earlier or ending it later gains nothing safe: July weeks 1–3
hold the European qualifiers and the runtime cups, and late May the
playoffs and the European finals.

`python SRC/schedule.py turns DAT/PARAM 0 42` draws the season with the
turns a 42-day schedule would add.

## Building a knockout

A cup that takes more clubs needs a bigger bracket. `schedule.py` builds
one (`knockout_bracket`, `knockout_tables`, `set_knockout`) the way the
disc's cups are laid out (**empirical**, all knockouts of both releases):

- **The bracket.** The clubs split into two halves, each half into two
  again, down to single clubs. A half of odd size holds a bye, and it
  goes to the outer side of its part of the bracket: the left in a left
  half, the right in a right half (at the top, the left). The 10-club
  cups, for example, are `[[0, (1, 2)], (3, 4)]` against `[(5, 6),
  [(7, 8), 9]]`: clubs 0 and 9 join in round 2, and the winners of 3–4
  and 5–6 in the semi-finals.
- **The game days.** A tie is played on the first game day after both of
  its sides are known, so byes wait. A two-legged tie takes two days in a
  row, the second with home and away swapped (swap 1); the final may
  have one leg or two.
- **The tables.** Pairings are numbered by their first game day, then
  left to right. A first-round pairing names its two entrant slots and a
  later one names the winner of pairing *p* as slot entrants + *p*; each
  winner's link (table 3) points where it goes, and the final's leaves,
  as the pairing count. A single round (a qualifying round, whose
  winners go on to another UID) pairs slots 0–1, 2–3 and so on, and every
  link leaves. Games run in day order, then by pairing.
- **The round numbers** (`w0` 10–13) come in three styles, which the
  builder takes as `labels`: the final marked 1 and the rest 0 (the
  domestic cups), every round numbered from the final (the European and
  VS cups: 3 quarter-finals, 2 semi-finals, 1 final), or none (the
  playoffs, the qualifying rounds).

`set_knockout` keeps the other header bytes, and game bit `w0` 8 for
each game day the old entry had (new days get the last day's). A
bracket of *n* clubs has *n* − 1 pairings and takes ⌈log₂ *n*⌉ rounds
(game days, twice that with two legs). Sizes run from 2 to 128 clubs:
slots are one byte, and the last winner slot is 2*n* − 3.

`python SRC/schedule.py knockout DAT/PARAM` rebuilds every knockout on
the disc from its own shape (clubs, legs, the final's legs, the round
numbers, single round or not): 71 of the 87 come out byte for byte, on
both releases. The others:

| UIDs | Differs in | Why |
|---|---|---|
| 17, 37, 46 (the 10-club French Club Cup's own-nation version and the Italian and Spanish Club Cups' other-nations versions) | pairings | the disc's placeholders for four winners disagree with their links ([table 3](#table-3-next-pairing-knockout-only-2-bytes-each)); the builder writes the bracket the links play |
| 122 (16 clubs) | everything | a match for third place, which the builder doesn't make |
| 130–141 (runtime friendlies) | the game | their one game has home and away swapped against UIDs 124–129 (swap 1) |

It also builds and checks every size from 2 to 128, one leg and two
(each slot named once, each link back to its winner, no tie before its
sides are known, no club twice on a day, one club left). `python
SRC/schedule.py knockout DAT/PARAM 10` prints one bracket day by day, and
`... 10 two` the same with two legs.

**The seeded layout** (`knockout_bracket_seeded`, `layout="seeded"`) is
the builder's other bracket, the usual draw of a cup and not one the
disc uses: the seeds are placed in a bracket of the next power of two
(1 v 16, 8 v 9, 4 v 13, ...), and a seed past the club count is a bye.
So byes come in the first round only, for the top seeds, and every
round is played on one game day (two with two legs), the first round's
ties before the clubs with a bye join. It takes the same ⌈log₂ *n*⌉
rounds as the disc layout.

The slots run left to right across that bracket, so every tie joins
neighbouring slots, and `knockout_seed_slots(n)` gives each seed's slot
(seed 0 is slot 0). At every tie the side that has played more rounds
is on the right, because the bracket screen draws a tie one row above
the tie on its right, a club being row 0 (**empirical**: it fits every
join in Nexxus's screenshots of twelve brackets, 2026-12-05). So each
round gets a row of its own, except a tie of two clubs with a bye,
which has only clubs under it and is drawn on the first round's row. A
9-club cup plays slots 7–8 on day 0, then 0–1, 2–3, 4–5 and 6 against
that winner; an 11-club cup plays 3–4, 6–7 and 9–10, then 0–1, 2, 5
and 8 against those winners. The bracket screen
draws a cup's slots left to right in slot order (**empirical**: the
disc layout draws cleanly, and Nexxus's screenshots of a build that
used the seeds as slots, 2026-12-05, drew every lower cup with its
leaves in slot order and the lines of ties between distant slots
crossing), so a tie between slots that aren't neighbours can't be
drawn. With the slots left to right the six lower cups draw as trees
(Nexxus's screenshots, 2026-12-05,
[`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3)).
`knockout` checks every size in both layouts, a tie that joins
slots that aren't neighbours included, and in the seeded layout a tie
that would be drawn on the row of the tie on its left (the first
layout with the slots left to right drew the 9 and 11-club cups'
semi-finals level with a quarter-final, which read as three clubs
meeting: Nexxus's report, 2026-12-05), and `... 9 seeded` prints one.

**The round names** come from `PeriodName.tbb`
(`ScheEuro_SubCtrl::getPeriodName`, `0x209e28`, loaded by
`initPeriodNameData`, `0x209d90`; **confirmed** from the code). Its
table 0 has rows `{u8 clubs, u8 row A, u8 row B, 0}` for 2, 4, 8, 16,
32 and 255 clubs (and 254); the first row at or above the cup's club
count (`getEntryTeamMax`) picks a row of table 1, A or B by a flag of
the regulation, and the row's bytes are name ids, one per round in
order (table 1 starts with its row count, 13, and row length, 9). The
one-leg rows (**empirical**, by where the ids fall): an 8-club cup reads
`1, 10, 13`, a 16-club cup `1, 7, 10, 13` and a 32-club cup
`1, 4, 7, 10, 13`, so 13 is the final, 10 the semi-finals and 7 the
quarter-finals. A seeded cup of 9 to 16 clubs plays the four rounds the
16 row has, so its names fit, if the index the caller passes is the
round (not traced).

`patch_disc.py --mod third-tier` uses the seeded layout to grow each
nation's lower cup by its tier's clubs
([`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3)).

## Related files

- `0SYSTEM/SCHEDULE.TBB` (2 tables, 76 and 23 rows of 32 bytes, with a
  similar turn bitmask) is **not referenced by name**. `CVS/ENTRIES` dates it
  January 2005, a year before these packs, so it is an older version of the
  schedule table.
- `PARAM/GROUP2COMPE.TBB`: each UID's competition, shifted by one entry,
  with the group stages given the competition before theirs. Nothing
  reads it
  ([`PARAM_DIR.md`](PARAM_DIR.md#group2competbb-each-schedules-competition-unread)).
- `PARAM/SCHEDULE_LIST.TBB`: the national-team calendar, flags per turn
  for each year of the 4-year cycle
  ([`PARAM_DIR.md`](PARAM_DIR.md#schedule_listtbb-the-national-team-calendar)).

## Still unknown

- What game bit `w0` 8 selects (a per-day mark; `set_league` writes 0,
  so a league `leaguesize.py build` resizes loses its marked days), what
  bit 9 would do (it is never set), what header bytes `0x0B`–`0x0E` of a
  competition entry mean, and whether the game reads the first two bytes
  of a team-entry header.
- In `PeriodName.tbb`: which messages the name ids pick, the regulation
  flag that chooses row A or B, and what the caller passes as the round
  index; and the `make_list` UEFA and FIFA sources, tables 1, 3 and
  4, and what date step the pre-season screen passes. (The
  `savectrl` values are the save pools' types,
  [`UID_LIMITS.md`](UID_LIMITS.md#the-save-pools).)
- Which code greys an Information-menu entry, and when the game unloads
  a finished schedule. The names of message category 100011 (`European
  League Group A`, ...) aren't matched to UIDs.
- Whether the save-buffer pools have room for bigger leagues than the
  ones tested. Each loaded UID takes its games, entrants and table rows
  from shared pools, one per `savectrl` type (`alloc_save_buffer`
  `0x2097e8`). The big leagues are all type 0, whose 5,824 games hold a
  normal season's 5,300 or so, but when a schedule's slots are freed
  isn't traced. The 22-club test saved and reloaded without trouble,
  which doesn't rule out a limit for bigger changes.
- How promotion and relegation into the second season play out for
  other nations and sizes: only England at 22 clubs is tested, the rest
  is checked by `build` alone. Likewise whether the club ranking ranks a
  resized league.
- What the game does with UID 117's extra game days.

## Checking the claims

```bash
python SRC/schedule.py info  DAT/PARAM        # every entry and the cross-checks; reports UID 117
python SRC/schedule.py year  DAT/PARAM        # the 184 year_schedule_data rows
python SRC/schedule.py roundtrip DAT/PARAM    # all 333 entries and three packs re-encode byte for byte
python SRC/schedule.py compe DAT/PARAM 6      # a 32-team knockout: games, pairings, links
python SRC/schedule.py entry DAT/PARAM 6      # where its 32 teams come from
python SRC/schedule.py league DAT/PARAM       # generated leagues of 2-32 clubs beside the disc's, and what balance rebuilds
python SRC/schedule.py knockout DAT/PARAM     # the disc's knockouts rebuilt by the bracket builder; sizes 2-128 checked
python SRC/schedule.py knockout DAT/PARAM 10  # one generated 10-club bracket, day by day
python SRC/schedule.py turns  DAT/PARAM       # each domestic league's game days and room for more
python SRC/schedule.py turns  DAT/PARAM 0 42  # the English first division's season with 42 game days
python SRC/leaguesize.py nations DAT/PARAM         # each nation's divisions with their k and m
python SRC/leaguesize.py plan DAT/PARAM England 22  # a bigger English first division: slots and checks
python SRC/sles_disasm.py ISO/SLES_541.51 dis Sche_Block_decode_main2 makeTeamEntryIDList
```

`info` checks each competition's game days against its UID's turn mask
and its entrant count against the team-entry slots. When
`GROUP2COMPE.TBB` is in the folder it also compares that file with the
year rows: entry n is UID n-1's competition, a group stage gets the one
before, entry 0 is 0 and the last entry is 72.

`league` with no size, after the generated leagues, prints an in-memory
`balance` report for the seven UNBALANCED UIDs (the longest run and the
number of breaks before and after) and marks `!!` any other entry the
rebuild changes.
