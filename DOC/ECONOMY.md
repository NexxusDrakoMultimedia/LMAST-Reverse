<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The club's economy

How the game charges for facilities, where the season plan's limits are
set, and what the ad budget, ticket price and season tickets do to
attendance, income and popularity. It also covers the club's other money
flows: supporters, sponsors, TV, merchandise, transfer fees, PR events,
camps and tours. This is the research behind the LMASTER Mod's harder
economy ([`LMASTER_MOD.md`](LMASTER_MOD.md#improvements)).

This is not a file format. The numbers live in the executable
(`SLES_541.51`) and in the season overlay (`SIMPRG.REL`), and the tools
that read or change them are named where they come up.
`python SRC/save.py finances <save>` shows a career's accounts.

Money is in the game's stored unit (£1 = 6, €1 = 4); the accounts, the
season plan and the income and payment types are in
[`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far). All addresses
are PAL. Overlay addresses are in `SIMPRG.REL`, the rest in
`SLES_541.51`.

The `--mod` names are the LMASTER Mod's switches; which group and
edition holds each is in
[`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels). The commands under
[Checking the claims](#checking-the-claims) read each kind of address.

## The business cycle

The town has a business cycle (*keiki*, 景気), a value 0–4 at the start
of Pwork block 4 (`pwkTown_Keiki`, `0x2718e0`). `pwkTown_Init`
(`0x271868`) picks it at random, and `pwkTown_UpdateAnnualy` (`0x2718b0`
→ `0x271740`) moves it each season along random patterns (tables at
`0x555f88`–`0x556000`). It scales every build cost (below) and is read
by about 25 other functions, among them transfer fees and the staff
candidates. What it does there isn't traced.

**Empirical:** saves G000, G001 and G006 are in state 1, G002 and G003
in state 2.

## Build costs

**Confirmed from the game code.** The facility window
(`WP::CInstDetailWnd`) starts a build through `0x153c28`. That function
calls the build kind's own build function (jump table at `0x23ce40`),
then pays the cost from `0x154b78` with `pwkGen_Pay` (`SLES 0x2445f8`,
called at `0x153de0`), as the payment type that the table at `0x23cdf0`
gives the kind. A kind whose type is 23 is paid nothing.

`0x154b78` (kind, slot, mode) has two modes. Mode 1 returns the
facility's monthly upkeep, unscaled, for the screen (getters at
`0x23d000`). Any other mode returns the build cost:

> cost = base × cycle% ÷ 100 × (100 − sponsor discount) ÷ 100, and at least 0

- **base** comes from the kind's getter (table at `0x23d098`), which
  reads the facility record in `PLRESOURCECOMMON.PAC` entry 0
  ([`PLRESOURCECOMMON_FORMAT.md`](PLRESOURCECOMMON_FORMAT.md#entry-0-facilities)).
- **cycle%** is 125, 110, 100, 90 or 75 for business cycle 0–4 (s32
  table at `0x23cc90`).
- **sponsor discount** is `pwkSponsor_GetDiscount` (`0x16c5e0`) for the
  category that `0x1563e8` picks for the kind and slot. It applies only
  when it is above 0.

| Kind | Facility | Base (record offset) | Getter | Payment type |
|---|---|---|---|---|
| 0 | stadium | `+0x2c` | `0x154f48` | 0 Stadium purchase & rebuild |
| 1 | stadium stands | `+0x2c`, `+0x5c` and the advert record's `+0x8` (not traced in full) | `0x154f78` | 0 |
| 2 | stadium equipment | `+0xc` | `0x155090` | 1 Stadium facilities |
| 3 | stadium equipment | `+0x1c` | `0x155238` | 1 |
| 4, 5, 9, 16–18 | – | none (`0x1c85d0` returns 0) | – | none (23) |
| 6 | site | `+0x8` | `0x1550b8` | 4 Practice ground expansion |
| 7 | training-ground equipment | `+0xc` | `0x1550f0` | 5 Practice ground facilities |
| 8 | training-ground equipment | `+0x1c` (`+0x30` past the first group) | `0x155260` | 6 Practice ground maintenance |
| 10 | club house | `+0xc` | `0x155140` | 2 Club house extension |
| 11 | club-house equipment | `+0xc` | `0x155178` | 3 Club house facilities |
| 12 | office equipment | `+0x8` | `0x1551a0` | 3 |
| 13 | youth-house equipment | `+0xc` | `0x1551e8` | 3 |
| 14 | club-house equipment | `+0x1c` | `0x155300` | 3 |
| 15 | youth-house equipment | `+0x1c` | `0x155380` | 3 |

Kinds 3, 8, 14 and 15 charge a second cost at `+0x1c`. **Empirical:**
it is a tenth of the build cost in every record that has one (stadium
equipment 0: 4,500,000 and 450,000). Kind 8 is booked as "Practice
ground maintenance", so this is probably a repair. What the window calls
it isn't traced.

**Empirical,** two saves: G001 (cycle 1) booked 3,300,000, 1,650,000,
9,900,000 and 14,850,000 under payments 0, 1, 3 and 5. Those are 110% of
table costs (1,650,000 is stadium equipment 4's 1,500,000). G003
(cycle 2) booked 2,400,000 and 6,000,000 under payments 1 and 3. Those
are 100% (2,400,000 is stadium equipment 1). So a mod that changes a
facility's cost only edits the record. **Tested in PCSX2** with
`plrcommon.py set`: edited costs showed in the facility window and were
charged
([`PLRESOURCECOMMON_FORMAT.md`](PLRESOURCECOMMON_FORMAT.md#editing-the-facility-records)).
The cycle and any sponsor
discount still apply on top.

## The season plan screen's limits

**Confirmed:** the plan screen's set-up at `0x3eda0` gives its four
spin controls their limits as constants in its code, in the stored unit.
The step depends on the currency; the three values are for the euro,
the pound and the yen. The setters (`pwkUnkei_SetPR`, `SetTicket`,
`SetSeatNum`, `0x271d50`…) store whatever they are given, so these
instructions are the only check.

| Control | Min | Max | Steps (€, £, ¥) | Set at |
|---|---|---|---|---|
| ad budget | 0 | 30,000,000 (£5,000,000) | 40,000, 60,000, 300,000 | max `0x3eec0`/`0x3eec4` (`lui`/`ori`), steps `0x3ee8c`–`0x3ee98` |
| ticket price | 60 (£10) | 300 (£50) | 4, 6, 3 | min `0x3ef94`, max `0x3ef98`, steps `0x3ef64`–`0x3ef6c` |
| season-ticket rate | 50 | 150 | 10 | min `0x3f05c`, max `0x3f060`, step `0x3f034` |
| season tickets | 0 | capacity × 0.8 | 100 | factor `0x3f17c`/`0x3f180` (float 0.8), step `0x3f154` |

This confirms the limits Nexxus reported in
[`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far). The ticket
minimum's register also fills a second field of the control (`+0x478`),
so a patch should change only the immediate at `0x3ef94` and check that
screen.

## What the ad budget does

The ad budget (`pwkUnkei_GetPR`) is read in four places:

| Reader | Effect |
|---|---|
| `0x251f38`, from the monthly costs (`0x2528c0`) | payment 17, a twelfth of the budget each month ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)) |
| `pwkUnkei_GetTicketHosei` (`0x2719c8`) | the ticket demand value behind attendance and season-ticket sales (below) |
| `pwkSche_UpdateMonthly` (`0x255428`) | each month, the expected attendance of the next 8 turns (`GetExpectTicket`, stored with `pwkSche_SetTicket`) |
| `0x268b00`, from `pwkTeam_ChangePop_Month` (`0x269350`) | supporter popularity: budget ÷ 600,000 points a month (below) |

**Confirmed.** Three numbers in the executable (600,000 and 3,000,000
twice, plus the 30,000 unit derived from the step) set the ad budget's
scale, at the sites in the table. A mod that changes how much a pound of
advertising buys edits these; the LMASTER Mod's `dearer-ads` switch does
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)):

| Constant | Value | Site (`SLES_541.51`) |
|---|---|---|
| popularity divisor, in `0x268b00` | 600,000 | `0x268ce0` (`lui`), `0x268ce4` (`ori`) |
| ticket demand column step, the column picked in `pwkUnkei_GetTicketHosei` | 3,000,000 | `0x2719e0` (`lui`), `0x2719e4` (`ori`) |
| the same step, for the remainder that is interpolated | 3,000,000 | `0x271a88` (`lui`), `0x271a8c` (`ori`) |
| interpolation unit, a hundredth of the step | 30,000 | `0x271aa0` (`addiu`) |

The plan screen's limit on the budget is a separate constant in
`SIMPRG.REL` ([above](#the-season-plan-screens-limits)).

### Supporter popularity

**Confirmed.** A club's fanbase is its popularity in each of 14 regions
(region 0 is your home nation, 1–13 the overseas regions): a u16 per
region at block 1 `+0x11248`. Every change goes through
`pwkTeam_PopChange` (`0x267ff8`), which adds it, floors the result at 0
and caps it by the **popularity rank** at block 1 `+0x11228`:

| Rank | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Cap (`0x554df0`) | 65,535 | 50,000 | 40,000 | 30,000 | 15,000 | 10,000 |

A new career starts at rank 5 with a home popularity of 2,000
(`pwkTeam_PopInit`, `0x268138`, from `pwkTeam_Init`). The rank only
ever improves: `pwkTeam_PopChangeRank` (`0x2680c0`) stores a new rank
only when it is lower than the current one. So the cap, not the monthly
gain, is what holds a growing club back, and the way past it is to win
things:

| Achievement | Rank | Where |
|---|---|---|
| promoted at the end of a season (`pwkRec_CheckDivShift_TeamUserOnly` = 1) | 4 | `pwkTeam_ChangePop_Year` (`0x269430`) |
| top 10 of the first division | 3 | `0x268ab0` |
| win a "prime" domestic cup (compe 4, 9, 14, 20, 25 and 31: the English Cup and each nation's Prime Cup, from the jump table at `0x554e40`) | 2 | `0x268a0c` |
| win the European Club Cup (35) or the International Club Cup (36) | 2 | `0x268808` |
| win the first division | 1 | `0x268a98` |
| win the European League (34) | 0 | `0x268808` |

Popularity changes from six places:

| Caller | When | Change |
|---|---|---|
| `pwkTeam_ChangePop_Month` (`0x269350`) | `PwkCallbackCommand_EndMonthEnd` (`0x110cb8`) | the monthly change (below) |
| `pwkTeam_ChangePop_Record` (`0x2690b0`) | after each of your matches (`PwkCallbackCommand_GetGameIfData`, `0x111360`) | the match result (below) |
| `pwkTeam_ChangePop_Title` (`0x2691e8`) | when a competition ends (`CScheEuro::calcCompetetionFinish`, `0x2063b8`) | your place in it (below) |
| `pwkTeam_ChangePop_JoinPlayer` (`0x268f90`) | a player joins (`SIMPRG.REL 0x15b1fc`) | gain (below) |
| `pwkTeam_ChangePop_RetirePlayer` (`0x269020`) | a player leaves (`SIMPRG.REL 0x15b4dc`) | loss (below) |
| `plClubEvent_Execute`, `pwkTeam_ChangePopByRegion` | PR events ([`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md)) and event scripts ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md)) | the event's value |

Each of the first five works out a change for your home region and for
every overseas region where you have a branch (branch byte `+1` set,
`pwkTown_GetPlOverseasBranchPointer`); regions without one never change
this way. `pwkTeam_PopUpdateAnnualy`, `…Monthly` and `…Turnly`
(`0x268188`–`0x268198`) are empty.

**Overseas factors.** The monthly, match and title changes in an
overseas region are multiplied by two factors: the branch's level,
(level + 1) ÷ 5 + 0.4 (`0x268e18`: 0.6–1.2 for levels 0–3;
[`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#entry-1-overseas-branches)),
and a float from
`0x554ec8` indexed by the best player rank (`PlPinfo +0x1b0`, 0–15,
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) among your players from that
region (`0x268e70`; 0 with none): 1.02, 1.05, **10.8**, 1.11, 1.14, …
1.47, rising by 0.03. The third value is a typo for 1.08 in both
releases (Japanese `0x550bf8`): a club whose best player from a region
has rank 2 gains popularity there ten times as fast.
`patch_disc.py --mod overseas-pop` sets it to 1.08.

#### The monthly change

The change from `0x268b00` is the sum of:

| Term | Value |
|---|---|
| star players | your five most popular players' average popularity (`PlPinfo +0x238`, or `+0x23a` overseas, `plPinfo_ChangePop`) ÷ 10,000, clamped to 0–6, through the table 0, 10, 20, 40, 60, 80, 100 (`0x554eb0`) |
| ad budget | budget ÷ 600,000: 0 to 50 within the screen's limits |
| stadium | 0, 4, 7, 10 or 14 by stadium level (`plTeam_Stadium2StadiumLv`, `0x554eb8`); home region only |
| TV | `pwkTv_DoesCoverSpecificArea`; overseas regions only |
| years | 4 × (season − 2006) from 2007 on |
| new kit | −20 when `pwkGd_DoesChangedUniType` |
| supporter complaints | minus the largest `pwkSupCom_GetSupporterComp` of 9 kinds ÷ 2,622 |

#### Match results

`0x268640` works out, for each of your matches:

> change = ((opponent's club rank − yours) ÷ 2 + *r*) × result factor ×
> grade factor × streak factor × 2

Club ranks are `pwkOteam_GetRank`, 0–31, higher is better. *r* is −16
for a loss and +16 otherwise (`0x26871c`, `0x268754`). The two sides
come from `PlGiTask::GetSide`; reading them as winner and loser is
**empirical**, from what the factors do. The result factor
(`0x554f40`) is 2.0, 1.0 or 0.5 for a win, draw or loss against a club
ranked at least as high as yours, and 1.0, 0.5, 1.0 against a lower one.
The grade factor is by the match regulation's grade
([`REGULATION_FORMAT.md`](REGULATION_FORMAT.md), 0 = European and
national-team matches): 1.0, 0.9, 0.8, 0.7, 0.6, 0.5 at home
(`0x554f08`), 1.0, 1.0, 0.8, 0.6, 0.3, 0.3 overseas (`0x554f24`). The
streak factor counts only in your main league: a count from the team
record (`pwkRec_GetTeamRecordUpdateData`, byte `+0x1` after a win,
`+0x4` after a loss; read as the current run, **empirical**) picks
1.1 at 3, 1.2 at 5, 1.4 at 10, 1.6 at 15 and 1.8 at 20 or more, 1.0
otherwise (`0x554f70`). So a win against a club 10 ranks above you in
the top grade is worth (5 + 16) × 2.0 × 2 = 84 at home; a loss against
one 10 ranks below costs (−5 − 16) × 1.0 × 2 = −42.

#### Titles

`0x268858` (competition, place, league flag) gives:

| Competition | Places and points, home (overseas) |
|---|---|
| your league, first division | champion 1,500 (800), 2nd–11th 300 (200), 12th or lower and not relegated 200 (100) |
| your league, second division | champion 300 (200), 2nd–11th and promoted 150 (100), 2nd–11th otherwise 30 (10) |
| a prime domestic cup (above) | winner 200, runner-up 100, semi-final 50 |
| another domestic cup | winner 100, runner-up 50, semi-final 25 |
| European League (34) | 500 (200) for taking part, plus winner 2,000, runner-up 1,000, semi-final 500, quarter-final 250, last 16 120 (overseas 2,000, 1,000, 500, –, –) |
| European Club Cup (35) | 500 (200) for taking part, plus winner 1,000, runner-up 500, semi-final 250, quarter-final 120, last 32 60; the last 16 get nothing, a bug that `patch_disc.py --mod cup-last16` fixes ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)) (overseas 1,500, 750, 375, –, –) |
| International Club Cup (36), World Club Cup (40), American Club Cup (42) | 300, 150, 75 for winner, runner-up, semi-final (overseas 200, 100, 50 for 36; 500, 250, 125 for 40 and 42) |
| World Club Championship (38) | 500, 250, 120 (overseas 1,000, 500, 250) |
| Asia-Oceania (41) and African (43) Club Cups | 200, 100, 50 |
| Golden Club Cup (39) | 100, 50, 25 |

The league rows are the table at `0x555118` (overseas `+0x18`), the cup
rows `0x5550f0` and the international ones the 9 records of 12 bytes at
`0x555018` (overseas `+0x6c`). The place is 0 for the winner, 1 the
runner-up, 2–3 the semi-finals, 4–7, 8–15 and 16–31 the earlier rounds.

#### Players joining and leaving

A player who joins (`0x2683e0`) adds

> (star + 1) × squad factor × 3, or 4 for a player of your nation or a
> youth graduate (`plPinfo_IsYouthUp`) × 0.9–1.1

at home, and the same with 2, or 4 for a player from that region, in
each overseas region. Star is `PlPinfo +0x1da` (database `+0x42`, 0–15).
The squad factor (`0x2681f8`) compares the player's rank with the rest
of the squad's: (*t*[player] − *t*[squad average]) × 10 + 11, with *t*
0.0, 0.05, … 0.5, 0.6, … 1.0 for ranks 0–15 (`0x554e00`), × 1.5 when the
player outranks everyone, 1.2 when equal to the best, 0.9 when equal to
the worst and 0.8 below it. So a star signing (star 15, rank above the
squad) of your own nation brings up to about 16 × 31.5 × 4 × 1.1 ≈
2,200 at home.

A player who leaves (`0x2684e0`) takes away

> popularity × 10 × (1.5 for your nation, 2.0 for a youth graduate, 1.0
> otherwise) × (`+0x21c` ÷ 10 + 1) × (squad factor + 1) × 0.9–1.1 ÷ 65,535

using the player's home popularity (`PlPinfo +0x238`) in every region; overseas
the first factor is 2.0 for a player from that region. `+0x21c` is the
developers' `life` field, not traced.

#### How many supporters

`pwkTeam_Supporter` (`0x259a30`) turns a region's popularity into
supporters:

> supporters = ((popularity ÷ 20)² + 10,000) × weight × *R* ÷ 10,000

The weight is a byte by region: 100, 40, 20, 20, 20, 8, 8, 20, 4, 4, 4,
40, 6, 6 (`0x553100`) at home and where the branch byte `+1` is set,
half that (`0x553110`) where only byte `+0` is set, and none otherwise.
*R* is block 1 `+0x126c`, rolled at each turn's start to 101–104
(`pwkSup_CalcSupporterRand`, `0x258370`, from
`PwkCallbackCommand_TurnStart`). So supporters grow with the square of
popularity: the cap of rank 4 allows about 580,000 at home, rank 1
about 6.3 million, rank 0 about 10.8 million.

**Checked on three saves** against the Supporters Club screen (Nexxus's
report, 2026-10-26). The screen's "No. of fans" is the sum over every
region; "No. of local fans" is the highlighted region, and Western
Europe also counts the home region:

| Save | Rank | Home popularity | *R* | Fans (screen = formula) | Western Europe (screen = formula) |
|---|---|---|---|---|---|
| G001, 2008–09 | 4 | 15,000 (capped) | 101 | 578,225 | 578,225 |
| G006, 2019–20 | 1 | 50,000 (capped) | 101 | 15,438,610 | 8,851,640 |
| G000, 2024–25 | 0 | 65,523 | 102 | 27,884,698 | 15,337,154 |

Every figure matches to the supporter. G000's region 5 has only branch
byte `+0` set (half weight), and its regions 7–9 and G006's 7–10 have
no branch, so their popularity of 4,000 and 600 counts for nothing.

## Attendance and ticket income

### The ticket demand value

`pwkUnkei_GetTicketHosei` (ticket price, ad budget), **confirmed**:

- The price picks a row of a 21 × 11 s32 table (`0x556250`). Row
  *i* is for prices up to 300 − 12 × *i* (thresholds at `0x556120`), so
  a price is rounded up to the next multiple of 12. A price under 60 uses
  row 20 and a price over 300 uses row 0.
- The budget picks a column, budget ÷ 3,000,000 (at most 10). The value
  is interpolated linearly towards the next column, so the budget counts
  smoothly up to 30,000,000. A higher budget adds nothing.

| Price (stored) | Budget 0 | 15,000,000 | 30,000,000 |
|---|---|---|---|
| 300 (£50) | 10 | 90 | 165 |
| 180 (£30) | 27 | 240 | 440 |
| 60 (£10) | 100 | 900 | 1,650 |

So a cheap ticket brings in up to 10 times the crowd of a £50 one, and
the ad budget multiplies demand by up to 16. A wider ticket range needs
new rows in this table as well as new screen limits. Without them every
price outside 60–300 behaves like the nearest end.

### A home match

`pwkUnkei_GetAllAudience` (`0x272128`), **confirmed**, for your home
match:

> walk-ups = (home popularity ÷ 10 × 130 + (*k* + 1) × 3,000) × demand ×
> (grade + importance) × weather × (95–104) ÷ 60,000,000

The result is capped at the stadium's capacity. Home popularity is the
region value above. `patch_disc.py --mod fanbase` changes the 130 to 195
and the 3,000 to 1,500 (`addiu` immediates at `0x2722d8` and
`0x2722f0`), so the crowd follows popularity more and the fixed part
less: at the full 65,535 the first part grows by about half, while a
club of popularity 5,000 and *k* = 10 keeps about what it had. *k* is
the function's u8 argument, 0–32 by its tables (the club rank would fit;
not traced). Grade is 11, 10, 9, 8, 8, 8, 5, 0 by `PlMatchGrade`
(`0x556218`). Importance is 11, 13, 12, 11, 11, 40 by `IMPORTANT_MATCH`
(`0x556238`). Weather is 10, 10, 5, 5, or 10, 10, 8, 8 for the other
table (`0x5561f8`, `0x556208`). The game's own random number gives the
95–104.

For a league home match it then adds the season-ticket holders:

1. Holders who come = season tickets × sold% (plan `+0x14`) × a turn-up
   rate (`pwkUnkei_GetTodayRate`, `0x2720a8`, at most 100%) ÷ 10,000.
2. The walk-ups are cut by the share of the ground the sold season
   tickets take, and the holders who came are added.
3. That sum is multiplied by (100 + club event bonus − cut) ÷ 100. The
   cut is 5%, or 15%, 30% or 50% once 60%, 80% or 95% of the season
   tickets on sale are unsold. It is 0 with no season tickets on sale.
   The club event bonus is `plClubEvent_GetTicket` during a successful
   club event.
4. The total is capped at the capacity. The paying crowd is the total
   minus the holders who came.

An away match's crowd is capacity × (70–95% by *k*, `0x5561d8`, plus 0–5)
× (95–104) ÷ 10,000.

### Match income

`pwkUnkei_GetMatchIncome` (`0x273008`) fills the match record that
`pwkUnkei_BeforeReport` (`0x272ef8`) books, **confirmed**:

| Record | Value | Booked as |
|---|---|---|
| `+0x8` | paying crowd × the competition's ticket price (`GetOtherTicket`) | income 4 Ticket price |
| `+0x10` | `pwkUnkei_GetShopIncome` (below) | income 8 Stadium facilities |
| `+0xc` | the competition rule's `+0x22` × 10,000, when you win | income 5 Win bonus |
| `+0x18` | total crowd × 15 × (95–104) ÷ 100 | payment 20 Match management |
| `+0x1c` | `0x272fd0`: a per-competition sum (22 `{competition, amount}` records at `0x3997c0`) | income 11 |
| `+0x20` | player bonuses (`pwkPromise_MatchBounus`, `0x272ca8`) | payment 16 |

After booking, the schedule stores the crowd as a percentage of the
capacity (`pwkSche_SetTicket`) and adds it to the season's attendance
(`pwkSche_AddAudience`).

**Shop income** (`pwkUnkei_GetShopIncome`, `0x272ab8`) walks 16
stadium equipment slots, the bytes at your stadium data
(`pwkTeam_GetStadium`) `+0xf` + 2 × slot. Each set slot adds: slots 1
and 2 crowd × 15, slot 3 crowd × 30, slot 9 crowd × 45, and slot 15 club
status × 30, each × (90–109) ÷ 100. The other slots add nothing.

## Season tickets

**Confirmed.** The plan's season-ticket price is ticket price × rate ÷
100 ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)).
`pwkUnkei_CalcSeat` (`0x2733a0`) stores the share sold, 0–100, at plan
`+0x14` from `pwkUnkei_GetExpectSeat` (`0x2727c8`):

> demand = (home popularity ÷ 10 × 130 + 27,000) × ticket
> demand(season-ticket price, budget) × status factor ÷ (rate ÷ 100) ×
> 18,000 ÷ 60,000,000
>
> sold% = demand × `pwkUnkei_GetSeasonRate`(popularity, club status) ÷
> season tickets on sale, at most 100

(27,000 and 18,000 are for the bool argument `CalcSeat` passes, false;
true gives 66,000 and 19,000.) The first part is the walk-up formula's
popularity / 10 × 130 + (*k* + 1) × 3,000 with *k* = 8 (21 for true),
from the same immediates at `0x2728ec` and `0x2728f0`, which
`--mod fanbase` changes as it does the crowd's.

`GetSeasonRate` (`0x271ae8`) is a 15 × 15 byte table (`0x5565f0`) indexed
by popularity ÷ 4,369 and club status ÷ 4,369, from 10 (both low) to 80
(both high). The demand is 0 when its first part is below 2,501.

The status factor has a bug. The code tests status ≤ 10,000 for 0.5 and
otherwise gives 0.6. Its later steps (0.7, 0.8, 0.9, 1.0 above 20,000,
30,000, 40,000 and 50,000) sit behind tests that can't succeed, because
the first test already took every status above 10,000
(`0x272838`–`0x2728dc`). A top club sells season tickets as if it were
an average one. The Japanese executable has the same 31 words (at
`0x2728f0`). `patch_disc.py --mod season-status` rewrites them as the
intended ladder: 0.5 up to 10,000, then 0.6, 0.7, 0.8 and 0.9 a band of
10,000, and 1.0 above 50,000. Checked by running both versions in a
small MIPS simulator over the band edges.

**Tested in PCSX2** (`LMAST-test-seasonstatus.iso`, Nexxus's career saved
to `Mcd001.ps2` as G002 and read off it with `ps2mc.py get`): with
popularity and club status at 65,535 and 88,000 season tickets on sale
at the start of 2025–2026, the save holds 72% sold. That is the
formula's value with the fixed band (1.0); the retail 0.6 gives 43%. The
same career's previous plan, set on the retail game (39,000 on sale),
holds 98%, the formula's retail value.

The money comes in at the start of the season through the event
command that books income 3 (`SIMPRG.REL 0x121258`,
[`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md)). It pays season-ticket
price × tickets sold (`pwkUnkei_GetSaleSeatNum`: on sale × sold% ÷ 100)
× a factor that `0x15eeb8` picks by your league's competition (jump
table at `0x23d890`). **Empirical:** the factor is the division's home
league matches. It is 19 for competitions 0, 10, 20, 28 and 38, 25 for
1 (the English second division with your club, 26 clubs), 21 for 11 and
48, 17 for 19 and 47, and 23 for every other. The table is fixed per
competition, so a league resized with `leaguesize.py` keeps its old
factor.

**Checked on a save:** G000 (home popularity 65,523, club status
65,326, season tickets at 220 with a 30,000,000 ad budget, 39,000 on
sale) gives a ticket demand of 304 and sold% 98, the value in the save.
G006's inputs give demand for about 36,460 against its 36,000 on sale,
so it just sells out (it holds 100).

## Sponsors

**Confirmed.** The sponsors are a table in `SIMPRG.REL`, not a disc
file: records of 0x48 bytes, ids 1–212, the record for id *n* at
`0x23d978` + *n* × 0x48 (`plSponsor_GetDb`, `0x160dc0`, which refuses
any other id; the slot at `0x23d978` itself is not a sponsor). A
candidate's fee is set when the candidate list is built (`0x1690a0`,
`0x1691a8`): the record's `+0x14` (main sponsor) or `+0x18` (the other
kind) × the business-cycle factor, 1.25, 1.1, 1.0, 0.9 or 0.75 (doubles
at `0x1daba0` and `0x1dac40`), stored at the candidate's `+0xc`. Signing
books fee × 100 as income 0, once (`0xc8234`). The LMASTER Mod's
`sponsor-rounding` rounds that fee to the nearest £20,000
([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#rounding-the-fees)).
A bigger club isn't paid
more by the same sponsor; it is offered bigger ones, through the
sponsors' conditions ([below](#which-sponsors-you-are-offered)).

Bytes `+0x5` and `+0x6` are the company's business, the Sponsor
screen's "Category" (**empirical**): they hold the same value in all 212
records, 0 to 75, and message 950's id 500 + the value names it (950:507
"Car", 950:516 "Game", 950:575 "Kit manufacturer"). Every group's names
fit its word: 0 holds the computer firms ("IT"), 7 the motor firms, 16
GIMSOZ, Sappinent, GORUDETT and Al-Entran Bgg ("Game"), and 75 the seven
kit suppliers 206–212. No reader of the two bytes is traced yet.

Record `+0x8` is the company's size (0, the biggest, to 6) and `+0x38`
its operation (0, excellent, to 6, in a slump), the two ratings the
Sponsor screen shows (**empirical**, from the descriptions and fees);
they set how much a sponsor accepts in a
negotiation
([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#how-much-a-sponsor-accepts)).

**Empirical** (read from the overlay): 210 records have fees (all but
211 and 212). `+0x14` runs £500,000–£45M (median £3.45M; the table holds the fee in
hundredths of the stored money, £1 = 6, so £ = the value × 100 ÷ 6: 30,000
to 2,700,000, median 207,000, and 81,000 for Africmap Airways, record 170),
`+0x18`
£50,000–£45M (median £345,000). Four records (170, 174, 186, 194) hold
the £1,350,000 of Africmap Airways, the first main sponsor of a new
career ([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#tested-in-pcsx2)).
That doc also covers the Sponsor screen's fee negotiation, which the
Japanese release has and PAL cuts.

The LMASTER Mod's `club-kits` (its sponsor tiers part) sorts the 199 main
sponsors by this fee to give each club tier its own slice of them
([`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-tiers)).

### The ids and their bounds

The ids share one numbering with the other names in message category
10000: sponsors 1–200, the rival's BIG-BANG group 201–205, the kit
suppliers 206–212, and the TV stations 213–231, which have names but no
records. **Confirmed** (`SIMPRG.REL`):

| Address | What it bounds |
|---|---|
| `0x160dc0` `plSponsor_GetDb` | copies a record into the caller's buffer (which may be unaligned) and returns 0; any id outside 1–212 returns −1 (bound at `0x160dc4`, the failure return at `0x160dd0`) |
| `0x160e98` | returns the record's address; outside 1–212 it returns 0 (`0x160ebc`) |
| `0x160db8` | a leaf that returns 212, the sponsor count. Two callers: the offer scan (`0x169818`, ids 1 to the count, skipping any id whose `plSponsor_GetDb` fails at `0x169880`) and the eligible list's allocation (`0x169ff0`, 4 bytes per id at `0x16a00c`) |
| the word `0x23d9b8` | 212, the size of the taken table ([below](#what-makes-a-sponsor-unavailable)): allocated once (`0x169448`, only while the pointer at `0x1da930` is still 0, `0x169440`) and cleared with it (`0x169458`) at every build. The table is indexed by the raw id with no bound |
| the same word, at `0x16c460` | the last id of the loop in `0x16c300`, which calls `0x160e98` at `0x16c484` with no check for 0 |

The word at `0x23d9b8` sits in the region of record 0 but is a count of
its own: record 0's other bytes are competition id lists the code reads
(`0x160078`, `0x160098`, `0x160274`, `0x160d10`), so the region is no
spare record. Record byte `+0x4` is a byte (`lbu` at `0x169890`); bytes
`+0x5` and `+0x6` are the business ([above](#sponsors)) and `+0x7`
holds other data.

Most callers test what `plSponsor_GetDb` returns, but `0x168bb8` (a
wrapper), `0x16a44c` (the three first-career ids), `0x16b22c` and
`0x16c8b4` (which copies all 14 slot records) do not, and the
executable reaches the records at every year end through
`pwkSponsor_CheckPenalty` (`0x16be18`, from `EndYearEnd` `0x110c58`),
whose `0x160e98` calls at `0x16bd5c` and `0x16bec0` read the result
with no check. So an id that a disc can't serve, in a save, reads near
address 0. The LMASTER Mod's `nexxus-sponsors` adds ids 233 and 234
through the two failure returns, a count of 234, a taken table of 235
bytes and the `0x16c300` loop pinned to 212
([`LMASTER_MOD.md`](LMASTER_MOD.md#nexxus-sponsors)), which is why a
save that signs either one needs a disc with the switch.

### Sponsor discounts

**Confirmed** (`pwkSponsor_GetDiscount`, `SIMPRG.REL 0x16c5e0`, called
from the executable at `0x23319c`, `0x2333e4`, `0x2336c4`, `0x25200c`
and `0x2522e0`): a sponsor can give a discount in one category. The
function walks your 14 slots (`0x168b38`), skipping an empty slot and
one whose byte `+0x11` is set, and takes each record through
`0x160e98` (`0x16c670`). Your main sponsor (slot 0) gives its record's
`+0x33` percent in category `+0x32`, a sub-sponsor (slots 1–12)
`+0x35` percent in category `+0x34`; slot 13, the kit supplier, reads
neither and repeats the slot before it. The best percent per category
(0–`0x43`) wins, and the function returns the asked category's.

The overseas bases' categories come from three tables in the
executable, one entry per region: the set-up (u32, `0x53a678`, read by
`pwkTown_GetOverseasBranchEstablishCapital` at `0x23319c`), an
investment step (u16, `0x53a6b0`, `0x2333e4`) and the upkeep (u16,
`0x53a6e0`, `GetMaintenanceExpence` at `0x2336c4`). For Oceania
(region 12) they are 41, 54 and 67. The three apply the discount
differently: the set-up costs (100 − *d*)% (`0x2331a4`), the upkeep
loses upkeep ÷ 100 × *d* (`0x233708`, with *d* the bigger of the
sponsors' and the TV contract's discount, `pwkTv_GetDiscount`), and
the investment is a bonus, amount + amount ÷ 100 × *d* put in
(`0x233410`), so a step costs
100 ÷ (100 + *d*) of its price.

Category *n*'s line on the Sponsor screen is message 950, id 900 + *n*
(**empirical**): 950:910 is "discount on installation of an audio
room", 950:941 "discount for establishing club bases in Oceania", and
954 and 967 are Oceania's investment and upkeep lines. Among records
1–200 a main sponsor's percent is 50 or 100 and a sub-sponsor's 30 or
50. `nexxus-sponsors` gives its two records pairs of their own, read by
this function unchanged: 233 category 10 (an audio room) and 234
category 41 (a base's set-up in Oceania), each 50% as your main sponsor
and 30% as a sub
([`LMASTER_MOD.md`](LMASTER_MOD.md#nexxus-sponsors)).

### Which sponsors you are offered

The Sponsor screen offers three lists: main sponsors, sub-sponsors and
kit suppliers. In short: a company is offered when your club meets its
conditions and nothing has taken it; how many you see depends on your
popularity at home and the business cycle; which company sizes they
are is drawn at random by your club status; and within a size the
lowest record ids come first, because the game's shuffle is short.

**Confirmed:** one function, `SIMPRG.REL 0x169fb0`, builds each list.
Its arguments are the list (1 main sponsors, 0 sub-sponsors), a flag
that adds one more request list (below), and a mode, 1 for the kit
suppliers (calls at `0x16b69c` and `0x16b754`). It keeps the result as
a count and a pointer to 0x14-byte candidates: the main sponsors at
`0x1da918`, the sub-sponsors at `0x1da920`, the suppliers at
`0x1da928`.

#### The conditions

**Confirmed** (`0x169818`): for each record the builder reads a
condition kind, a threshold and a parameter: for the main sponsor list
`+0x1c` (u8 kind), `+0x1e` (u16 threshold) and `+0x20` (u16), then a
second kind and threshold at `+0x22` and `+0x24`; the sub-sponsor list
uses `+0x28`, `+0x2a` and `+0x2c`. A handler from the table at
`0x1da458` measures your club, and the sponsor passes when the measure
is at least the threshold (at most for kinds 0x11, 0x1a and 0x1b, which
the code negates). A passing sponsor must also not be taken
(`0x169720`, [below](#what-makes-a-sponsor-unavailable)).

| Kind | Handler | Measures |
|---|---|---|
| 0 | `0x161c00` | `pwkGen_Keika`, the time elapsed in the career |
| 1 | `0x161c28` | `pwkTeam_Status`, your club status (0–65,535) |
| 2–14 | `0x161c50`… | your overseas branch in region kind − 2 (`pwkTown_GetPlOverseasBranchPointer`): its level + 1, or −1 with none |
| 15 | `0x161ec0` | 1 after the first season if you are in your league's top division, else −1 |
| 16 | `0x161f10` | the same for another division (`pwkLg_GetMyDiv`) |
| 17 | `0x161f60` | your league's past record (`0x160ff8`, `pwkRec_GetCompePastRecord`) |
| 18 | `0x161f88` | a competition's past record for your nation |
| 19 | `0x161fe8` | your league's MVP record (`0x161238`) |
| 20 | `0x162020` | your league's Best XI record (`0x1611d0`) |
| 21 | `0x162058` | a European competition entry (`pwkRec_CheckELEntry_TeamUserOnly`) |
| 22, 23 | `0x162090` | nothing: always passes |
| 24 | `0x161c28` | club status, as kind 1 |
| 25 | `0x161ec0` | the top division, as kind 15 |
| 26 | `0x161f60` | your league's past record, as kind 17 |
| 27 | `0x1620a0` | 1 when `pwkLg_GetMyDiv` is 0, else `0x160ff8(1)` |
| 28 | `0x1620e0` | −1: never passes |

The list decides which records are looked at. The main list skips a
record whose `+0x4` is 2 (no record has it), the sub-sponsor list one
whose `+0x4` is 0, and both skip one whose kind at `+0x1c` is 23 or
more (`0x1698a8`, `0x169998`). The supplier list takes only those: a
record whose `+0x4` isn't 0 and whose kind is 23 or more, tested with
`+0x1c` and `+0x1e` alone (`0x169a90`). A sub-sponsor must also not be
in the main sponsor list (`0x1da918`, checked at `0x169a0c`), so no
company is offered for both at once.

The condition's parameter (`+0x20`, `+0x2c`) is stored at `0x249490`
before the handler runs (`0x1698cc`, `0x1699bc`), and nothing else in
the overlay refers to `0x249490`, so the parameter does nothing.

**Empirical** (the 199 main sponsors): 98 have no condition (kind 22).
The status thresholds are 12,000 to 50,000, and they follow the size:
the size-0 companies need a status of 40,000 or more, a league record
or the MVP; the size-1 companies mostly 35,000 to 40,000; sizes 4–6 need
at most a low status (one at 12,000), an overseas branch or the kind-16
division condition. `+0x4` is 1 for 195 records (main or sub-sponsor),
0 for five (main only: records 6, 7, 26, 27 and 53, two each of sizes 0
and 1 and one of size 2), 3 for the seven kit suppliers (206–212) and 4
for 201–205, whose descriptions (950:1201–1205) are "dummy". The five
main-only records have kind 25, so the main list skips them and the
supplier list skips them for their `+0x4`: no condition offers them,
and they are also locked (below). The suppliers' conditions: 212 none
(kind 23), 211 a status of 500, 209 20,000, 207 45,000, 208 the top
division, 206 kind 26 at 3 and 210 kind 27 at 7. 201–205 have kind 28
and are never offered.

So the offers already follow your club's standing, by status rather
than by the world ranking the LMASTER sponsor tiers use, and so do the
company sizes ([below](#how-many-candidates-and-which)).

#### What makes a sponsor unavailable

**Confirmed** (`0x169410`, run at the start of each build): `0x1da930`
points to a byte per sponsor id, and 1 means the sponsor can't be
offered (`0x169720`). The table is cleared, then set for:

1. Your sponsors: the ids in your 13 sponsor slots (slot 0 the main
   sponsor; `0x169008` reads the sponsor work at `+0x11cc4`, 0x14
   bytes a slot, and `0x169070` the list of the same shape at
   `0x2497f8`).
2. Their rivals: 49 groups at `0x1da790`, each a head id, a count and
   the ids. When the head is one of your sponsors or is in a request
   list, every id of the group is taken. Most groups pair a company with
   one or two others; the largest, headed by 36, holds seven.
3. Ten locked sponsors (`0x1da858`: 6, 7, 25, 26, 53 and 201–205): each
   is taken until the bit of the same number is set (`0x16a790`, a
   bitfield at sponsor work `+0x11e5c`, from bit 208 in another work
   area). Once its bit is set, its rival group is taken instead.
4. The 16 ids at sponsor work `+0x11ddc` (8 bytes each).

#### How many candidates, and which

**Confirmed** (`0x169fb0`):

1. **How many.** The number of candidates comes from a table, by your
   popularity in your home nation (`pwkTeam_Pop(0)`) and the business
   cycle ([above](#the-business-cycle)) (`0x168d80`). The main sponsor
   table is `0x242568`; the sub-sponsors use one of five tables by how
   many advert boards your stadium has (`plTeam_CountStadiumAdvertise`,
   jump table `0x242490`: up to 5, 6–7, 8–9, 10–11, 12), with 5 to 17
   candidates; the suppliers always get 7.
2. **Which sizes.** A quota row, one of 16, is drawn at random by your
   club status (`0x168ea0`). Your band is how many of the thresholds at
   `0x1dab78` (0, 4,370, 8,739, 13,108, 21,846, 30,584, 39,322, 52,429
   and 61,167) are below your status, at most 8, and the band's weights
   (`0x1da938`, out of 100) pick the row. The row gives the most
   candidates of each company size, one size marked 255 for "the rest"
   (`0x242808` for the main sponsors; for the sub-sponsors `0x242878`,
   `0x2428e8` or `0x242958` by the boards, jump table `0x2424c0`). It is
   cut to the number of candidates from size 6, the smallest, up: each
   size keeps its number while candidates are left, the 255 size takes
   what remains, and bigger sizes get none. The suppliers have no limit
   per size.
3. **A planning pass** walks the eligible list in id order and counts
   how many of each size it can fill within those limits
   (`0x16a254`–`0x16a32c`). A size with fewer eligible companies than
   its limit leaves its places empty.
4. **Filling the list**, in this order:
   - a re-offer of the sponsor in your slot (slot 0 for the main list,
     slots 1–12 for the sub-sponsors), when `0x168bd0` allows it
     ([still unknown](#still-unknown));
   - the request lists (`0x169b88`): `0x249588` for the main sponsors,
     `0x2495a8` for the sub-sponsors, and `0x2495c8` for either when
     the second argument is 1. Their sponsors skip the conditions, the
     taken table and the size limits;
   - the eligible records whose `+0x3c` isn't 0 (15 records have
     one), size limits permitting, in id order (`0x169ca0`);
   - 20 random swaps of the eligible list (`0x1689a8`, through
     `fcEuroRand_Get0toI` on `g_paramSeed`), then the rest from the
     front of the list, size limits permitting, until the number of
     candidates is reached (`0x169e20`).
5. If the main list ends with fewer than two candidates, records 174,
   194 and 197 are added (`0x2429e8`). Last, a company listed twice
   keeps its first place and the list is closed up (`0x16a698`).

The LMASTER Mod's `sponsor-offers` takes the band in step 2 from your
club's world ranking position once it has one, for the main list and
the sub-sponsors alike, and replaces the 20 swaps of step 4 with a
shuffle of the whole list
([`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-offers)).

Each candidate's fee and term are set as it is added: `0x1690a0` for a
main sponsor, `0x1691a8` for a sub-sponsor and `0x1692b0` for a kit
supplier. The supplier's fee is also record `+0x18` × the business
cycle factor (`0x1dace0`, the same 1.25 to 0.75), with a term drawn
from `0x1dad08`, and is masked to 16 bits. `sponsor-rounding` rounds
all three
([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#rounding-the-fees)).

The main sponsor candidates (`0x242568`), by your popularity at home
and the business cycle:

| Popularity up to | Cycle 0 (125%) | 1 | 2 | 3 | 4 (75%) |
|---|---|---|---|---|---|
| 4,369 | 4 | 3 | 3 | 3 | 2 |
| 8,738 | 5 | 3 | 3 | 3 | 2 |
| 13,107 | 5 | 5 | 4 | 3 | 2 |
| 21,845 | 6 | 5 | 5 | 4 | 3 |
| 30,583 | 6 | 6 | 5 | 4 | 4 |
| 39,321 | 7 | 6 | 6 | 5 | 4 |
| 52,428 | 8 | 7 | 6 | 6 | 5 |
| 61,166 | 9 | 8 | 8 | 7 | 6 |
| 65,535 | 10 | 9 | 8 | 7 | 6 |

The main sponsor quota rows (`0x242808`; size 0 is the biggest
company, R takes the rest) and the rows each status band draws
(`0x1da938`; the sub-sponsors' weights, `0x1da9c8`, are the same for
every board count):

| Row | Size 0 | 1 | 2 | 3 | 4 | 5 | 6 | Drawn by bands (weight) |
|---|---|---|---|---|---|---|---|---|
| 0 | – | – | – | – | – | R | 3 | 0 (35) |
| 1 | – | – | – | – | R | 1 | 2 | 0 (45), 1 (20) |
| 2 | – | – | – | – | R | 2 | 1 | 0 (15), 1 (40) |
| 3 | – | – | – | R | 2 | 1 | 1 | 0 (5), 1 (30), 2 (30) |
| 4 | – | – | – | R | 1 | 1 | 1 | 1 (10), 2 (40) |
| 5 | – | – | R | 1 | 2 | 1 | 1 | 2 (30), 3 (10) |
| 6 | – | – | R | 2 | 1 | 1 | 1 | 3 (50), 4 (10) |
| 7 | – | – | R | 2 | 1 | 1 | – | 3 (30), 4 (20) |
| 8 | – | R | 2 | 1 | 1 | 1 | – | 3 (10), 4 (40), 5 (10) |
| 9 | – | R | 2 | 2 | 2 | – | – | 4 (20), 5 (20), 6 (5) |
| 10 | – | R | 2 | 2 | 1 | – | – | 4 (10), 5 (50), 6 (15), 7 (10) |
| 11 | – | R | 3 | 1 | 1 | – | – | 5 (20), 6 (40), 7 (15) |
| 12 | R | 2 | 2 | 2 | 1 | – | – | 6 (30), 7 (25), 8 (10) |
| 13 | R | 2 | 2 | 1 | 1 | – | – | 6 (10), 7 (40), 8 (20) |
| 14 | R | 3 | 3 | 1 | – | – | – | 7 (10), 8 (50) |
| 15 | R | 2 | 3 | 1 | – | – | – | 8 (20) |

20 swaps hardly mix a list of about a hundred eligible companies: a
place is left alone with a chance of (1 − 2/*n*)<sup>20</sup>, about
two in three for *n* = 100 (**inferred** from the code, not counted in
the game). So the companies offered within a size lean strongly to the
lowest record ids, and the same ones tend to come back while your
status and popularity stay put.

The quota row's board count (`0x168ea0`) puts 9 boards with 5 or fewer,
where the quota tables (`0x2424c0`) put it with 6–8; the three weight
tables are the same, so this changes nothing.

## TV contracts

**Confirmed.** A club holds up to 3 TV contracts, 0x10 bytes each at
block 1 `+0x11c54`: `+0x0` station (0 = free slot), `+0x4` amount,
`+0x8`/`+0x9` years, `+0xa` kind. Each payment is the sum of the amounts
× 100, booked as income 2: on signing (the broadcast screen,
`0xb1cb8`) and through `Pwk.CheckTV` (`pwkTv_Add_TVpremium`,
`0x163e88`, from SLES `0x111620`).

An offer's amount (`0x163a10`, from the offer list `0x164088`) is
base × the business-cycle factor (1.25–0.75, doubles at `0x1d9e70`) × a
home-popularity factor: 0.9, 0.95, 1.0, 1.05 or 1.15 for popularity in
fifths of 0–65,535 (`pwkTeam_Pop(0)`; each factor a double built in
`$s1` by 7 instructions, `0x163a60`, `0x163a90`, 1.0 at `0x163a34`,
`0x163ad8`, `0x163b14`). `--mod fanbase` makes them 0.75, 0.875, 1.0,
1.125 and 1.25, each built by `ori` and `dsll32` as the 1.0 is. The
bases are the 19 records of
0x1c bytes at `0x241780` (`+0x0` station, `+0x8` base, `+0xc` key):
£1M–£4.75M for the 13 smaller offers, £8.5M–£16.5M for four bigger
ones and £30M and £50M at the top (base × 100 ÷ 6). Which stations
are on offer is a 60-bit mask at block 1 `+0x127c0`, kept by
`pwkTv_UpdateStatus` (`0x164598`) from the 60 station records at
`0x241a00`.

**Checked on a save:** G006's contracts are stations 14, 16 and 2 at
1,143,450, 589,050 and 138,600, each its base × 1.1 (cycle 1) × 1.05
(popularity 50,000). Their sum × 100 is 187,110,000, G006's TV income
for the season. G000's three 4-year contracts hold 15% more than the
formula; what the term adds isn't traced.

## Merchandise

**Confirmed.** Merchandise income (income 7) is
`pwkGd_GoodsMonthlySales(1)` (`0x165dc0`), stored each month at SLES
`0x3991e0` (`0x251ed8`) and read by `pwkRec_CalcMonthGoodsIncome`
(`0x253008`). The goods on sale are 12 slots of 0x10 bytes at the club's
Pwork `+0x12700` (`pwkGd_GetMakeGoodsData`, `0x164b18`), each naming a
record of the shop list: 60 records of 0x10 bytes at `0x241a00`
(`0x164ac0`), `+0x0` id, `+0x1` kind, `+0x8` u32 price (stored unit; 36
to 360 for the ordinary goods, £6–£60). For each slot the month's units
are

> units = round(base × trend × combo × player × kit × kit2 × weather + 0.5)

| Factor | Function | Value |
|---|---|---|
| base | `0x165598` | from the supporters, below |
| trend | `0x165638` | a float table by months on sale (`0x1d9f60`, 12 a row) and the item's hit or flop (`0x1647f0`; `SetBigHitGoodsId`, `SetBigDisGoodsId`) |
| combo | `0x165798` | a percentage ÷ 100 (at most 1.0) from the 18 combination records of 10 bytes at `0x241dc0` that the goods on sale match |
| player | `0x165920` | for a player's goods, that player's popularity abroad (`PlPinfo +0x23a`) ÷ 4,369 through `0x1da320` (0.05–1.5); 0.1 with none, 0.8 when the slot names no player |
| kit, kit2 | `0x165b30`, `0x165c00` | for kit goods (shop list `+0x3`) from the 2009 season: 0.8 when the kit's type changed (club `+0x129d0`, `+0x129d2`), and by how many recent kits were the same (`0x1da360`: 1.0, 1.0, 0.8, 0.5); 1.0 otherwise |
| weather | `0x165a78` | 0.5 when the home city's temperature (`plCity_GetTemperature`) is under 11, 16 or 26 for goods of weather type 1, 2 or 3 (shop list `+0xc`) |

The units sold (at most the stock left) × the price (half in month 6 of
the date, `PlDate +0x3`, when sold-out goods aren't reported either) ×
the business cycle's 125, 108, 100, 92 or 75 (`0x1da370`) ÷ 100 is the
slot's income.

**The base** sums `pwkTeam_Supporter` over the 13 regions and finds it in
17 `{threshold, base}` pairs at `0x1d9ec8`: 800 below 10,001 supporters,
then 1,000, 1,200, 1,400, 1,600, 1,800, 2,000, 2,200, 2,400, 2,800,
3,200, 3,600, 4,000, 6,000, 7,000, 8,000, and 10,000 above 10,000,000
(supporters: [How many supporters](#how-many-supporters)). The table
is flat: the biggest fanbase sells 12.5 times what the smallest does.

### Making the stock

**Confirmed.** Goods are paid for when they are ordered, not when they
sell. The goods screen (`SIMPRG.REL 0xbcca0`) works out a unit cost of
shop price × 30 ÷ 100 (the `addiu` 30 at `0xbcce4`), and offers 8 lot
sizes, each costing unit cost × lot × a discount ÷ 100; a lot the club
can't pay for (`pwkGen_GetSikin`) is greyed out:

| Lot (`0x1d10b8`) | 1,000 | 2,000 | 3,000 | 5,000 | 10,000 | 20,000 | 50,000 | 100,000 |
|---|---|---|---|---|---|---|---|---|
| Discount % (`0x1d10d8`) | 100 | 95 | 90 | 85 | 80 | 75 | 70 | 60 |

Ordering (`0xbc0b0`) keeps the lot's cost and its stock (the same lot
sizes, `0x1d1090`[choice], 1-based), then pays the cost as payment 22
(`pwkGen_Pay`, called at `0xbb814`; "Casual income", the misnamed
expense, under Other expenditure) and puts the goods on sale with that
stock (`0x164ec8`: slot `+0x0` id, `+0x4` stock, `+0x8` sold, `+0xc`
player). Item 49 (`0x31`, price 150,000,000) is the exception: one unit
at a fifth of its price (`0xbc418`).

So a unit costs 18–30% of its price, and each one sold brings in its
price × the business cycle (75–125%): margins of 70–82% in an average
cycle, before unsold stock. A £30 shirt (180) costs £9 a unit in a lot
of 1,000 and £5.40 in a lot of 100,000. The levers for dearer stock and
smaller margins are the 30, the discount table and the prices (shop list
`+0x8`).

`patch_disc.py --mod merch-costs` changes the 30 to 50 and halves each
discount (rounded up): 100, 97, 95, 92, 90, 87, 85 and 80. A unit then
costs 40–50% of its price, so margins in an average cycle are 50–60%,
and stock that doesn't sell costs more. The £30 shirt costs £15 a unit
in a lot of 1,000 and £12 in a lot of 100,000. The prices stay.

**Tested in PCSX2** (Nexxus's report, 2026-10-25, a `--mod lmaster-full`
disc): ordering goods costs half the price a unit, the biggest lot gets
only 20% off, and the margins come out at 50%. The save state of that
career shows `SIMPRG.REL` loaded at `0xc75000` with the new unit cost
(`0xbcce4`) and discount table (`0x1d10d8`), and `--mod fanbase`'s
merchandise bases and TV factors, also in place.

`--mod fanbase` scales the 17 bases from ×3 at the top to ×0.5 at the
bottom, evenly on a log scale: 30,000, 21,457, 16,786, 12,864, 7,667,
6,170, 4,903, 3,836, 2,939, 2,409, 1,958, 1,575, 1,252, 979, 751, 559
and 400, so the biggest fanbase sells 75 times the smallest. On a
max build (Nexxus's report, 2026-10-27, a German career on an LMASTER
max build) merchandise income
came out much lower, as a small fanbase's halved base and `merch-costs`
predict; a big fanbase's ×3 isn't seen yet.

## Transfer fees

**Confirmed.** Every player move starts from one base fee,
`0x247130` (through `pwkMoney_CalcMoveBase`, `0x247a00`, and
`pwkMoney_GetMoveBaseMoney`, `0x248450`): 1,350,000.0 (a float built at
`0x247288`) × a factor by club rank and the player's ability (a table at
`0x398478`, 0x18 bytes a row) × the sum of two more factors × two more,
then held to price kind 1's limits. It is used by

| Caller | What |
|---|---|
| `pwkMoney_CalcuPurchaceOtherTeamPlayerTransferMoney` (`0x248280`) | what you pay another club: the base × 80–100% ÷ 100 |
| `CComOffer::CalcuOfferClub` (`0x225b20`) | what clubs offer for your players |
| `plTeam_IsGenerateAgentEvent` (`0x220790`) | an agent's offer |

`CalcPurchaceOfferTransferMoney` (`0x248180`) then gives an offer × (0.7
+ a random 0 to 0.2 + 0.015 × the club's `+0xa0`). Price kind 1's limits
(the initializer at `0x24a140`, in units of 100;
[`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#salary-limits)) are a minimum
of 1,000, 4,000, 6,000 or 3,000 by currency and a maximum of 7,200,000
(£120M) in all four.

**Confirmed**, the base fee's factors (`0x247130`, called from
`pwkMoney_CalcMoveBase(PlRank, u8, PlAffiliateType, int, u8, s8,
PlTown_Keiki)`): fee = 1,350,000.0 × A × (B + C) × D × E.

| Factor | Table | Indexed by | Values |
|---|---|---|---|
| A | `0x398478`, 16 rows × 6 floats | the player's rank (0–15) and a band of the second argument, read as club rank: up to 5, 11, 17, 23, 29 and 31 (thresholds at `0x3985f8`) | rank 0: 1.0–1.5; rank 8: 6.6–10.5; rank 15: 46.1–73.5 |
| B | `0x398c50`, 3 floats | the affiliation type | 1.4, 1.2, 1.0 |
| C | `0x398610`, 16 rows × 25 floats | a row 0–15 (the fifth argument; likely the growth type) and the age, 16–40 | +0.1 to +0.4 up to the late twenties, then down to −0.9 |
| D | `0x398c60`, 7 floats | the sixth argument, 1–7 (likely contract years) | 0.8, 1.0, 1.0, 1.0, 1.1, 1.1, 1.1 |
| E | `0x398c80`, 5 floats | the business cycle | 1.25, 1.1, 1.0, 0.9, 0.75 |

Table A is the only one the player's rank enters, and only this function
reads it. A rank-15 player costs 46–49 times a rank-0 one; at peak age
(B + C = 1.6) a mid club pays about £0.43M for rank 0 and £20.9M for
rank 15, and a top club in a boom at most about £41M (£82M with
`transfer-fees`). Which arguments are the growth type and the contract
isn't traced from the callers.

`--mod transfer-fees` multiplies table A's rows by player rank too (a
separate `fee-tiers` switch until 0.6.0): ranks 0–5 ×0.5, 6–11 ×0.75,
12–14 ×2 and rank 15, the "football icon", ×3. With the doubled base fee
the totals against the retail game are ×1, ×1.5, ×4 and ×6, a
mid club pays about £0.43M for a rank-0 player and £125M for a rank-15
one, and the best player at a top club in a boom reaches about £246M,
under the £250M cap. The first tiers (Nexxus's choice, 2026-10-26) were
×2, ×1.5, ×2 and ×3, so ×4, ×3, ×4 and ×6 in total. **Tested in PCSX2**
at the low end (Nexxus's report, 2026-10-27, a German career on an
LMASTER max build): lesser players' fees came out about four times
retail. On 2026-11-19 Nexxus found them too high (an 18-year-old of
rank 10 listed at €12.3M, a 33-year-old of rank 8 at €4.8M, both ×3 of
retail, "money cheats") and chose ×1 for the lowest ranks and ×1.5 for
the next, as above; that change is built and not yet seen in the game.
A top player's fee above £120M isn't seen yet.

`pwkMoney_CalcPlayerMarketPrice` (`0x247d78`) isn't a transfer fee: it
is the salary a player asks for (its callers are the contract renewal and
the dissatisfaction check), 30,000 × form factors × two tables × 48.

`--mod transfer-fees` makes the base 2,700,000.0
(the `lui` at `0x247288`) and the maximum 15,000,000, £250M (the four
`lui`/`ori` pairs at `0x24a1c8`–`0x24a21c`), a whole number of every
currency's step. Fees within the old cap double; fees the old cap held
at £120M can now reach £250M.

**Tested in PCSX2** (Nexxus's report, 2026-10-25, a `--mod lmaster-full`
disc): transfer fees came out doubled. In a save state of that career
(slot 1 of the CRC `59D884B2` build, `--mod lmaster-full` without the
tutorial skip) the running game holds the new code and price kind 1's
limits as filled in at start-up, `{min,
15,000,000, step}` for all four currencies at `0x5eb098`. Not yet seen: a
fee above the old £120M, and whether the transfer screens have limits of
their own.

## PR events

The Publicity Department's events ("PR activities"; the game calls them
club events, `PlClubEvent`) come from three tables in the executable,
46 events each (**confirmed**): an offer record with the cost and when
the event is offered, a chance record and a success record. Their
fields, the events' names and when each is offered are in
[`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md); `clubevent.py` and the mod
editor's PR events tab edit them. This section is what they do to the
money.

**The cost** is `+0x14` × 300: 100 to 10,000 on the disc, so £5,000 to
£500,000. The scheduling screen keeps it (`SIMPRG.REL 0xa3958`) and pays
it as payment 22 when the event is booked (`0xa2a2c`); cancelling refunds
it (`0x45bb4`, `0x49690`, a negative payment 22).

**The chance.** `plClubEvent_Execute` adds to byte 0 (50 for 45 events,
100 for event 45) a business-cycle byte, then byte 7 when the club status
is over 49,999 (`0x20df20`) and byte 6 when `0x20df48` returns true, which
it never does (a stub returning 0); with
[`world-standing`](LMASTER_MOD.md#world-standing), the status there is
the lower of your status and the one your world ranking position
gives. The event succeeds when
`fcEuroRand_Get0toI(100)` is at most that, so the chance is the sum + 1
in 100. Bytes 1–4 hold +20, +10, −5 and −10 for most events (as 20, 10,
251, 246), the changes for cycles 0, 1, 3 and 4 (0 is the boom; cycle 2
adds nothing). But the ladder that picks one (`0x20dfb0`–`0x20e014`)
takes byte 2 for cycles 0 and 1, byte 4 for cycle 2 and byte 3 for 3
and 4: the boom's +20 is never read, and an average economy takes −10,
more than a slump does. The Japanese executable has the same code
(`SLPM_663.16 0x20e7f0`). For a typical event (50, +20, +10, −5, −10):

| Business cycle | 0 (boom) | 1 | 2 | 3 | 4 (slump) |
|---|---|---|---|---|---|
| retail | 61% | 61% | 41% | 46% | 46% |
| `--mod pr-cycle` | 71% | 61% | 51% | 46% | 41% |

That the bytes are meant in that order is **empirical** (byte 1 is
otherwise unread, and the slump's changes are the negative ones), but
which byte the code reads for each cycle is **confirmed**.
`patch_disc.py --mod pr-cycle` rewrites the ladder's first 11 words to
read byte *K* + 1 below cycle 2, nothing at 2 and byte *K* above it;
`--mod pr-costs` makes the cost `+0x14` × 600 (the `addiu` at
`0x20deec`), which doubles the booking and the refunds alike. **Tested
in PCSX2** (Nexxus's report, 2026-10-27, a German career on an LMASTER
max build): PR events cost double.

**Success** changes popularity, youth development and supporter
complaints by the success record
([`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md#the-success-record-28-bytes-7-s32)),
and its ticket bonus in percent is kept on the event's day of the
calendar (`+0x30` of its 0x48-byte day) for the match that day
([attendance](#a-home-match)). A failed event changes nothing; its cost
is spent.

## Camps and tours

The camp and tour screens (`SIMPRG.REL`, the module set up at `0xa2e60`)
price a booking, keep it at `+0x520` and pay it as payment 21 (Camp
Tour) when it is booked (`0xa2548`, `0xa2690`); cancelling refunds it
(`0xa4d04`, `0xa4df4`). **Confirmed:**

> camp = rate[level][region] × players × 300 × cycle ÷ 100 × (100 −
> sponsor discount 16) ÷ 100 (`0x4ded8`)
>
> tour = rate[region + 1] × (players ÷ 2) × 300 × cycle ÷ 100 × (100 −
> sponsor discount 28) ÷ 100 (`0x4e080`)

*players* counts the filled slots of the 25-man squad. A camp's *level*
is its `CAMP_LIST` level (0–7, [`CAMP_FORMAT.md`](CAMP_FORMAT.md)) and
its *region* `plMisc_Nati2DRegion` of the camp's nation; a tour's region
is the one chosen on screen. The rates are u32 tables in `SIMPRG.REL`:

| Table | Values |
|---|---|
| camp, `0x1ce4e8`, 8 levels × 14 regions | level 0: 150–400; level 7: 400–1,000 |
| camp cycle, `0x1ce6a8` | 75, 90, 100, 110, 125 for cycles 0–4 (cheaper in a boom) |
| tour, `0x1ce6c0`, 14 (entry 0 unused) | 1,000, 800, 800, 800, 1,200, 1,200, 600, 600, 600, 1,200, 1,100, 1,000, 800 for regions 0–12 |
| tour cycle, `0x1ce6f8` | 125, 110, 100, 90, 75 (dearer in a boom) |

With 25 players in an average cycle and no discount, a camp costs
£187,500–£1,250,000 and a tour £360,000–£720,000.

**Tour income** (`pwkSche_GetTourIncome`, `0x2566f8`; booked as income
11, Other income, at `SIMPRG.REL 0x134bd0`) is

> (T1[band][region] × 300 + T0[band] × matches) × cycle ÷ 100, halved
> unless each of the tour's named players (up to 4,
> `pwkSche_GetTourPlayer`, `0x256630`) is in its matches' entries

where *band* is your popularity in the tour's region against 10
thresholds (`0x399478`: 0, 3,001, 8,001 … 60,001), T1 is 10 × 13 u32 at
`0x399258` (24,500–36,500 in band 0 up to 67,900–101,300 in band 9), T0
10 u32 at `0x399230` (1,000–20,000) and the cycle 125–75 at `0x399460`.
So a tour earns about £1.2M–£6.3M against its cost of under £1M, and is
always a profit. `pwkSche_CheckTourSucucess` (`0x256a20`) rates the
income against 1,500,000 and 30,000,000 (£250,000 and £5M) for the
tour's report.

`--mod camp-costs` doubles the camp rates and `--mod tour-costs` triples
the tour rates, so camps cost £375,000–£2.5M
and tours £1.1M–£2.2M; a tour where the club is little known then about
breaks even. Tour income is unchanged.

## Who reads your club status

Your club status (0–65,535, `pwkTeam_Status`, `0x26e2f0`) decides more
than the Club Info screen's label. Every reader is listed here, so a
mod that changes what the status means (such as the LMASTER Mod's
[`world-standing`](LMASTER_MOD.md#world-standing), which gates every
reader below but the sponsor offer draw) knows what else moves with
it. **Confirmed:** `pwkTeam_Status` has 14 calls in the
executable and 5 relocations in `SIMPRG.REL`, and no other overlay
imports it; `pwkTeam_GetMyClubRank` has 5 calls and 3 relocations,
`pwkUnkei_GetClubStatus` 2 calls (`sles_disasm.py callers`, and
`snr2.py xref` over every overlay).

| Address | Reader | What it decides |
|---|---|---|
| `0x20df28` | the PR events | the bonus for a status over 49,999 ([PR events](#pr-events)) |
| `0x2586f8`, `0x2587d0`, `0x258a60` | supporter complaints | complaint kinds 2, 3 and 5 ([below](#supporter-complaints)) |
| `0x259b68` | `pwkTeam_GetMyClubRank` | status ÷ 2,047, for eight more readers ([below](#the-club-rank-status--2047)) |
| `0x260cf4` to `0x263918` (7 calls) | the scouts' candidate lists | a candidate who needs more status than yours is dropped ([`LMASTER_MOD.md`](LMASTER_MOD.md#world-standing)) |
| `0x271bc0` | `pwkUnkei_GetClubStatus` | the season-ticket rate (`0x272a3c`, [Season tickets](#season-tickets)) and shop slot 15's income (`0x272c2c`, [A home match](#a-home-match)) |
| `0x272838` | `pwkUnkei_GetExpectSeat` | the season tickets' status factor ([Season tickets](#season-tickets)) |
| `SIMPRG.REL 0x1617d8`, `0x16181c` | sponsors that raise their fee | condition kinds 7 and 8 ([below](#sponsors-that-raise-their-fee)) |
| `SIMPRG.REL 0x161c30` | the Sponsor screen's offers | condition kinds 1 and 24 ([The conditions](#the-conditions)) |
| `SIMPRG.REL 0x1671e4` | a player your scouts approach | he refuses a club below his required status ([`EVS_PROCEDURES.md`](EVS_PROCEDURES.md#whether-the-player-refuses-you-confirmed)) |
| `SIMPRG.REL 0x168ebc` | the sponsor offer draw | the status band ([How many candidates](#how-many-candidates-and-which)) |

The Transfer List's band reads the club rank the game stores
(`+0x41f8`, `min(status >> 11, 31)`), not the status
([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows)).

### Supporter complaints

Your supporters keep nine complaint counters, one for each kind of
grievance (`PlSup_CompKind`). Each is a u16 at the supporter data
(`pwkSup_GetSupoorterPointer`, `0x2583f0`) `+0x12` + 2 × kind. High
complaints slow your popularity: the monthly change subtracts the
largest of the nine ÷ 2,622 ([The monthly change](#the-monthly-change)).

**Confirmed from the game code:**

| Address | Symbol | What it shows |
|---|---|---|
| `0x259398` | `pwkSupCom_ChangeSupporterComp` | adds an amount to a kind, clamped to 0–65,535 |
| `0x2592f8` | `pwkSupCom_GetSupporterComp` | reads a kind |
| `0x259338` | `pwkSupCom_DoesHaveComp` | 1 when a kind is at least 3,000, or 30,000 with its second argument set |
| `0x258430` | `pwkSupCom_ClearSupporterComp` | clears a kind |
| `0x2595c8` | `_pwkSupCom_StadiumCheck` | after a match, when `PlGiTask::GetSide` gives your club as the first side and the flag at `+0x79a8` is clear: kinds 0 to 3 from `0x2584d8`, `0x258608`, `0x2586e8` and `0x2587c0` |
| `0x2596e0` | `_pwkSupCom_GameCheck` | kind 4 from `0x258880` (the two clubs' ranks, `pwkOteam_GetRank`) and kind 6 from `0x258b90` |
| `0x259738` | `_pwkSupCom_MatchGameCheck` | kind 5 from `0x258a20`, called by `CScheEuro::calcCompetetionFinish` (`0x2063c0`) as each competition ends |
| `0x259698`, `0x259558` | `_pwkSupCom_GoodsSoldOutCheck`, `_pwkSupCom_PlayerIOCheck` | kinds 8 and 7 |

Three kinds read your status, so a bigger club's fans expect more:

- **Kind 2, getting to the ground** (`0x2586e8`). Only at a stadium of
  level 2 or more (`plTeam_Stadium2StadiumLv`, through `0x2584b0`).
  Each match adds (status − (10 + *w*) × 1,500) ÷ 10, at least 0, where
  *w* is 70 for stadium equipment slot 8 and 90 for slot 10, for each
  you have built (`{slot, weight}` pairs at `0x552fb0`). With neither,
  a status of 30,000 adds 1,500 a match; with both, nothing.
- **Kind 3, things to do at the ground** (`0x2587c0`). Each match adds
  (status − (10 + *w*) × 400) ÷ 10, at least 0, with *w* the sum of
  slots 0, 1, 2 and 4 (10 each), 3 and 12 (40 each), and 11 and 13
  (100 each) that you have built (`0x552fc0`). With all eight the
  threshold is 132,000, so the kind never rises.
- **Kind 5, titles the fans expect** (`0x258a20`). When a competition
  ends and its result word is not 1 (the competition's word in
  `pwkRec_GetCompeConventionRecord`; reading 1 as your title is
  **inferred**), the kind rises by (status − threshold) × 30, at least
  0. A result of 1 clears the kind, and so does a competition with no
  threshold. The European and world rows don't test whether you
  played in them. The thresholds are 13 records of `{division row,
  competition, threshold}` at `0x553060`; a row of 0 to 3 picks your
  nation's competition from the table at `0x553000`:

| Competition | Threshold |
|---|---|
| European League (34) | 60,000 |
| your first division (row 2) | 55,000 |
| European Club Cup (35) | 50,000 |
| International Club Cup (36), World Club Championship (38) | 45,000 |
| your Prime Cup (row 0), World Club Cup (40), American Club Cup (42) | 40,000 |
| Asia-Oceania Club Cup (41), African Club Cup (43) | 35,000 |
| your Club Cup (row 1), Golden Club Cup (39) | 30,000 |
| your second division (row 3) | 20,000 |

The stadium equipment slots are the 16 records of
[`PLRESOURCECOMMON_FORMAT.md`](PLRESOURCECOMMON_FORMAT.md) table 0.2,
built when their byte at your stadium data `+0xf` + 2 × slot is set.
Their names are **inferred** from the Japanese completion messages left
in PAL's message category 563, ids 1111 to 1126, in table order (ids
1100 to 1110 are the stands, roof, lights, screen and the six adverts,
the order of the other stadium tables). The names fit every use: kind 2
credits the car park and bus terminal, kind 3 the shops, food and
attractions, and the shop income
([A home match](#a-home-match)) the kiosk, fast food and restaurant,
with slot 15's rent following the status.

| Slot | Facility | Slot | Facility |
|---|---|---|---|
| 0 | goods shop | 8 | car park |
| 1 | kiosk | 9 | sports gym |
| 2 | fast-food restaurant | 10 | bus terminal |
| 3 | restaurant | 11 | club museum |
| 4 | information centre | 12 | amusement facility |
| 5 | club statue | 13 | tourist hotel |
| 6 | VIP room | 14 | medical room |
| 7 | swimming pool | 15 | rental office |

### The club rank: status ÷ 2,047

`pwkTeam_GetMyClubRank` (`0x259b60`) divides the status by 2,047, so it
runs from 0 to 32. It is not the stored club rank (`status >> 11`, at
most 31) that the Club Info screen and the Transfer List use. Its
readers (**confirmed**):

| Address | Reader | What your club rank does |
|---|---|---|
| `0x247da8` | `pwkMoney_CalcPlayerMarketPrice`, the salary a player asks | picks a column of the table at `0x54e788` (16 player ranks × 8 bands, ×0.1 to ×7.2) through `GetClubRankIndex` (`0x247010`, bands at club ranks 2, 6, 11, 16, 21, 26, 29 and 31): a bigger club is asked for more |
| `0x2493c4` | `0x2493a8`, under `pwkMoney_CalcPlayerRenewContractBaseMoney` (through `0x249698`) | a renewal's raise for each title your club holds (`pwkRec_GetCompeConventionRecordVictoryTeam`): the band (thresholds 2, 6, 11, 16, 21, 26 and 29 at `0x54e058`) picks a float from 0.1 down to 0.01 (`0x54e060`; the other titles' rows at `+0x20` and `+0x40`), so a small club's players ask for the bigger raise. Which row is which title is **inferred** |
| `0x255ae0` | `pwkSche_RecalcAudience` | a side's rank in `pwkUnkei_GetAllAudience`, the crowd, when the match's `+0x10` is set (otherwise `pwkOteam_GetRank`). The call at `0x255a84` is overwritten unused |
| `0x271484` | `pwkTeam_GetYouthPromoteConyear` | the column (thresholds 2, 6, 11, 16, 21 and 26 at `0x555e38`) of a promoted youth player's contract years; his loyalty picks the row ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)) |
| `SIMPRG.REL 0xb304` | `0xb250`, the years a player agrees to sign | a table at `SIMPRG.REL 0x2158f8`, [player `+0x1d9`, 0–15] × [club rank, 0–31], of 1 to 5 years, more for a bigger club, then cut so his age (`+0x8`) plus the years is at most 40. With its third argument set, the years add to those he has left (`+0x21d`), at most 5. What `+0x1d9` is is not traced |
| `SIMPRG.REL 0x1217a4` | event condition kind 6 (`0x121798`) | passes when your club rank is at least the argument: the teamwork lecturer (EVENT 185, rank 26) and the special training coach (EVENT 189, rank 27) visit only a top club ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-salesmans-items)) |
| `SIMPRG.REL 0x167578` | `pwkMail_GetReleaseRate` (`0x167518`), whether a club lets your scouts take a player | a factor from `0x167468`: [player rank band (thresholds 2, 5, 8, 11, 12, 13, 14 at `0x242420`)] × [club rank band (2, 6, 10, 16, 20, 24, 28 at `0x242400`)], ×0.6 to ×1.3 (`0x242200`), or ×0 to ×0.85 (`0x242300`) with the fourth argument set. The rate is rolled against 1–100 at `0x167720` |

### Sponsors that raise their fee

**Confirmed** (`pwkSponsor_UpdateGrowSponsor`, `SIMPRG.REL 0x16ac60`):
for each of your 14 sponsor slots whose growth byte (`+0x12`) is still
0, the sponsor's record (`plSponsor_GetDb`) names a test at `+0x41`
(table `0x1da4d0`) and its argument at `+0x42`. When the test passes,
the fee (`+0xc`) becomes fee × record `+0x44` ÷ 10 (the 64-bit
multiply and divide at `0x175ce0` and `0x175340`), and the growth byte
becomes 1, or −1 for the tests marked in the byte table at `0x1dae38`
(11 to 22). Two tests read your status:

| Test | Handler | Passes when |
|---|---|---|
| 7 | `0x1617b8` | the business cycle (`pwkTown_Keiki`) is below 2 and your status is at least the argument |
| 8 | `0x161800` | the business cycle is 0 (a boom) and your status is at least the argument |

**Empirical** (the 212 records): four sponsors use them, all
growths: 64 (test 8, status 40,000, ×1.2), 67 (test 8, 35,000, ×1.5),
73 (test 7, 45,000, ×1.3) and 85 (test 7, 30,000, ×1.3). 119 records
have test 0. Who calls the routine, and the other tests, are not traced.

## Still unknown

- What the business cycle changes besides build costs, and its random
  patterns.
- The cost of kind 1 (stands) in full, and what the window calls the
  `+0x1c` cost of kinds 3, 8, 14 and 15.
- Which sponsor category `0x1563e8` gives each kind and slot.
- Which code reads a sponsor's business (record `+0x5` and `+0x6`),
  why it is held twice, and whether it does more than name the
  Sponsor screen's "Category".
- *k* in the attendance formula, and what the turn-up rate's four tables
  are indexed by.
- Plan `+0x16` (7,000 in every save).
- The shop list's other fields (`+0x2`, `+0x4`, `+0x5`), what the trend
  table's rows are, and when goods that stop selling leave the shop.
- Which of the transfer fee's arguments are the growth type and the
  contract years (factors C and D), traced from the callers, and what
  the club byte `+0xa0` in an offer is.
- What the PR events' byte 6 bonus was for (`0x20df48` is a stub), and
  how often a tour's hosts ask for players.
- The Sponsor screen's list ([how it is
  built](#which-sponsors-you-are-offered)): what record `+0x3c` holds
  (15 records, values 66 to 832; the picker only tests it for 0); what
  fills the request lists (`0x249588`, `0x2495a8`, `0x2495c8` and
  `0x2495e8`, cleared at `0x16b0b0`; the code from `0x16b288` walks your
  14 sponsor slots and appends by a kind byte 0–4 through the jump table
  at `0x2424f0`, with 0x23-byte records at `0x249608`); what the 16 ids
  at sponsor work `+0x11ddc` are; which events set the bits that unlock
  the ten locked sponsors; and whether `0x168bd0`'s re-offer ever
  passes. It asks `0x169720` whether the slot's sponsor is free, but
  `0x169410` has just marked every sponsor in your slots taken, so as
  read it never does (**inferred**; not seen in the game).
- What kind 27's `0x160ff8(1)` measures, so what supplier 210's
  condition (7) means.
- What a TV contract's term adds (G000's 4-year contracts are 15% over
  the formula), how often `Pwk.CheckTV` pays, and what each station
  record's fields mean.
- What `PlPinfo +0x21c` (`life`) is, which scales the popularity a
  leaving player takes; and whether the match streak count is the
  current run of wins or losses.

## Checking the claims

The `snr2.py` commands read `SIMPRG.REL` (the address is the overlay's);
the `sles_disasm.py` commands read the executable.

```bash
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 153c28 160 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 154b78 240 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 3eda0 230 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkUnkei_GetTicketHosei pwkUnkei_GetAllAudience pwkUnkei_GetExpectSeat
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_ChangePop_Month pwkTeam_PopChange
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_PopChangeRank pwkTeam_PopInit pwkTeam_ChangePop_Year pwkSup_CalcSupporterRand
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x2681a0 700
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x268e18 60
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 1690a0 60 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 169fb0 420 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 169410 200 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 169818 300 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 1689a8 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 168d80 200 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/SIMPRG.REL 0x249490
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 163a10 90 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 165dc0 240 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 165598 30 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkTeam_Supporter pwkMoney_CalcuPurchaceOtherTeamPlayerTransferMoney
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x247130 160
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x24a140 110
python SRC/sles_disasm.py ISO/SLES_541.51 dis plClubEvent_Execute pwkSche_GetTourIncome
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 4ded8 110 --sles ISO/SLES_541.51
python SRC/save.py finances <save>
```
