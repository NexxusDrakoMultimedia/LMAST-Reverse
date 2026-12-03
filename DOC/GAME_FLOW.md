<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The game's flow: the root scripts as a flow chart

The game's top level is a set of sequencer scripts in `DAT/SEQ/`
([`SQB_FORMAT.md`](SQB_FORMAT.md)). `RootMainSeq.sqb` runs from boot to
power-off. It starts the other `Root*Seq` scripts as subroutines
(`SeqSub.Create`) and the screens as modules (`Module.Start`). This page
reads them as a flow chart: what runs, in which order, and on which
branch, from the title screen through a new game, a season and the ways
a career ends. Everything here is **confirmed** from the scripts unless
marked otherwise; the offsets are script offsets, as `python SRC/sqb.py
dis DAT/SEQ/ROOTMAINSEQ.SQB` prints them (more commands under
[Checking the claims](#checking-the-claims)). The order matches the game
manual's description of a new game and a season.

## Reading the scripts

| Form | Meaning |
|---|---|
| `kN` | the number *N*. `Module.Start k36` starts module 36, `SeqSub.Create k13` script 13 |
| `BranchIfZero m3[0], 0, L` | an unconditional jump |
| `Module.GetBranch` | the value the module ended with: which menu item, which mode |
| `m4[1]` | the last subroutine's or module's result |
| `m4[2]` | set to 1 when the career ends (lost playoffs, game over in a match) |
| `m4[3]` | the event timing for the next `RootEventSeq` run ([below](#event-timings)) |
| `m4[4]` | set by the Option module when the player exits to the title |
| `m4[5]` | the Load module's result, then which part of `RootClubEditSeq` to resume |

## The scripts

| Id | Script | Started by | What it does |
|---|---|---|---|
| 1 | `RootMainSeq` | (boot) | boot, title, new game / continue / VS, the season loop |
| 2 | `RootMainMenuSeq` | `RootMainSeq` `0x0ff0` | the turn's main menu |
| 3 | `RootClubEditSeq` | `RootMainSeq` `0x0738` | club creation, the opening playoffs, the club edit |
| 4 | `RootMatchSeq` | `RootMainSeq`, `RootClubEditSeq`, `RootVsModeSeq`, `RootDemoMatchSeq` | one match day |
| 5 | `RootYearStartSeq` | `RootMainSeq` `0x0c98` | July: contracts and the year's plan |
| 6 | `RootYearEndSeq` | `RootMainSeq` `0x15c0` | the end-of-season report |
| 7 | `RootMonthStartSeq` | `RootMainSeq` `0x0d78` | the month's schedule and ticket price |
| 8 | `RootMonthEndSeq` | `RootMainSeq` `0x1530` | the month-end report |
| 9–11 | `RootOfficeSeq`, `RootClubHouseSeq`, `RootOwnerRoomSeq` | **nothing** | menus for the office, clubhouse and owner's room. No script starts them; `RootMainMenuSeq` opens the same screens itself |
| 12 | `RootLauncherSeq` | `RootMainSeq` `0x00d0`, skipped in retail | the developer launcher ([`SQB_FORMAT.md`](SQB_FORMAT.md#the-developer-launcher)) |
| 13 | `RootEventSeq` | 21 places | runs the Event module for one timing |
| 14 | `RootVsModeSeq` | `RootMainSeq` `0x0b60` | VS Mode |
| 15 | `RootDemoMatchSeq` | `RootMainSeq` `0x0620` | the attract-mode match when the title screen is left alone |

## Boot and title (`RootMainSeq`)

1. `Pwk.Create`, read the game-work file, set up messages.
2. `Dummy.CheckLauncher` (always 1 in retail), so the launcher is skipped.
3. SelectVideoMode (module 30), SelectLanguage (29), BootCheck (65), Logo
   (44).
4. Title (45). Its result picks the route:

| Title result | Label | Route |
|---|---|---|
| 0 | `L4` | `RootDemoMatchSeq`, then back to the title |
| 1 | `L5` | New Game |
| 2 | `L8` | Continue (Load) |
| 3 or more | `L11` | `RootVsModeSeq` |

**The title's loop (confirmed, `MOVIEPRG.REL`).** An idle title ends with
result 0, which runs `RootDemoMatchSeq` and comes back to the Title module
at `L2` (the Logo module isn't run again). `TITLE_MODULE::CTitleModule`
runs phases (jump table `0x4c030`): 0–3 the opening movie
(`CDV:/Audio/opmovie.sfd`, `0x4c010`; skippable with Start or the
developers' `s_WatchMovie`), 4 the title with its music, 5–7 the
memory-card check and the title menu, 8 the end. Its constructor
(`0x1640`) picks a row of `{s32}` × 4 at `0x4c0c8` by
`fcEuroDummy_GetMovieFlag` (1 at boot, `SLES 0x34d474`; the destructor,
`0x1820`, clears it): row 0 `{0, 5, -1, -1}` at boot, row 1
`{4, 0, 5, -1}` after. Phase 4 goes on to the menu by itself (`0x1dec`);
an idle menu (phase 7, `0x2058`) moves to the row's next phase, and at
−1 the module ends with 0. So the loop is: boot, movie, title, demo; then
title, movie, title, demo, round again.

**The demo match's clubs (confirmed).** `ScheCallbackCommand_EntryDemoMatch`
(`0x114870`) takes `etc::GetGlobalCounterGameSystem` (the word at
`0x35d4a0`) mod 50 and plays that pair of u32 team ids from the table at
`0x35c9b8`: 50 pairings of a few famous clubs (Chelsea, Real Madrid,
Barcelona, Juventus, AC Milan, Inter, Arsenal, Manchester United, Bayern,
Liverpool, Ajax, PSV …), and stores it at `0x34d478`/`0x34d47c`, unless
the developers' flag `0x34d480` is 1, which plays the stored pair instead
(3 and 4 in the executable). An LMASTER switch that picked two clubs from
the counter instead (2026-10-30) showed Birmingham v Birmingham in
PCSX2 and crashed (Nexxus's report); it was removed at Nexxus's request,
with one that kept the movie to the first boot (row 1 cut to `{4}`).

## New game

`L5`: `Pwk.NewGame`, then `RootClubEditSeq` with `m4[5]` = 0:

1. NewGameInstall (67; a non-zero result sets `m4[2]` and ends the
   script), cutscene 11, then HomeSelect (league and hometown),
   OwnerNameEntry, SelectTeamColor, SelectTeamStyle, `Pwk.ClubEditEnd`,
   InitialPersonnelAffairs, SelectSecretary, cutscene 12, and a save
   (Save module, argument 3). Cutscenes 0, 1 and 2 play between
   `Pwk.RuntimeInitialize` and the save.
2. The opening playoffs (`0x08b0`–`0x0cf0`, see
   [`SQB_FORMAT.md`](SQB_FORMAT.md#skipping-the-tutorial-the-opening-playoffs)).
   A loss plays the game-over cutscene and sets `m4[2]` = 1.
3. After a win: `Pwk.PromotionEnd` and a save (argument 4).
4. CheckClubEdit, then the ClubEditMenu: team name, first kit, second
   kit, flag, emblem.

Back in `RootMainSeq`, `m4[2]` = 1 returns to the title. Otherwise
`Sche.Initialize` and the season loop starts at `L15`.

## Continue

The Load module's result goes to `m4[5]` and picks where to resume. The
saves the scripts make use the same numbers as arguments to the Save
module, so the Load result is the kind of save loaded (**empirical**,
from the matching numbers):

| Load result | Resumes at | Saved by |
|---|---|---|
| 0 | the title (cancelled) | – |
| 1 | `L9`: the turn's main menu | Option module (the manual's SAVE); `RootOwnerRoomSeq` also has Save 1 but never runs |
| 2 | `L10`: the year start | `RootMainSeq` `0x1688`, after each season |
| 3 | `RootClubEditSeq` `L2`: the start of the playoffs | `RootClubEditSeq` `0x0800` |
| 4 | `RootClubEditSeq` `L10`: the club edit | `RootClubEditSeq` `0x0d90` |

## The season loop (`RootMainSeq` `L15`–`L24`)

```text
L15  Sche.YearStart, RootYearStartSeq, Pwk.CheckGameOverSikin (funds)
L16  Sche.MonthStart, RootMonthStartSeq
L17  turn start: Sche.TurnStart, Pwk.TurnStart, events 22, 4, 23
L18  RootMainMenuSeq (exit to title -> L28)
L19  week end: PracticeExecute, event 21, the turn's matches (RootMatchSeq)
L21  turn end: event 9, Sche.TurnEnd; domestic and European end-of-turn
     cutscenes. Not the month's last turn -> L17
     RootMonthEndSeq, Sche.MonthEnd. Not the year's last month -> L16
     RootYearEndSeq, Sche.YearEnd. Game over -> L25
     save (argument 2) -> L15
```

`Sche.YearStart` also runs the year's updates in the code (sponsor and TV
contracts, towns, schedules: `ScheCallbackCommand_YearStart`, `0x113608`).

### Year start (`RootYearStartSeq`)

In order (the manual's "Season in"):

| Offset | Step |
|---|---|
| `0x00a8` | `Pwk.YearStartFirstHalf`, `Event.YearStart`, cutscene 4, event 0 |
| `0x01a0` | `Pwk.CheckPlayerEdit`: when your club has no edit player, CheckActionPlayerData (68) and event 19, the offer to make one ([below](#the-edit-player-invitation)) |
| `0x0318` | event 16, then the Sponsor contract screen (55). Its results 1 and 2 open UniformEdit for the first or second kit, then return to it |
| `0x0640` | `Pwk.CheckTV`: when TV contracts are possible, event 17 and Broadcast (62) |
| `0x0750` | event 15, StaffContract (32), `Pwk.YearStartDischarge` |
| `0x0828` | PlayerContract (46), not in the first year (`Sche.GetYear` = 0) |
| `0x08c0` | SelectUniformNumber (54), `Pwk.YearStartJoin` (new players join), SelectCaptain (51), ManaPlan (64, the administrative plan), `Pwk.YearStartSecondHalf` |
| `0x09d0` | first year only: five cutscenes (16, 3, 17, 13, 5), the rivals and the press conference in the manual |
| `0x0c20` | event 1 |

The manual's order (sponsor, TV, manager/coach, scouts, players, numbers,
captain, administrative plan) is the same.

### The edit-player invitation

The year start offers to make an edit player when your club has none.
`Pwk.CheckPlayerEdit` (`PwkCallbackCommand_CheckPlayerEdit`,
`0x1114e8`) returns 1, skip, when the club already has one (the edit
work's id from `pwkTeam_GetEditWork` is not −1). With none, it returns
0, go on, when you are in your league's top division
(`pwkLg_GetMyDiv` 0) or the year is 2008 (`0x7d8`) or later; in a lower
division in the first two seasons (2006-07 and 2007-08) it returns 1,
unless the word at `0x34d488` (the developers' "PlayerEditFlag", 0 on
the retail disc) is set. **Confirmed**.

On the PAL release the script then runs CheckActionPlayerData (module
68, `SAVEPRG.REL`, setup `0x45880`). Its constructor (`0x458b0`) reads
the game settings' VPF Import, option byte `0xe`
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-game-settings-block-7)): when it
is Off (1), the module ends at once with branch 1. When it is On, its
update (`0x459b8`) opens a window task (`0x42190`, 0x230 bytes) and,
when the task ends, gives branch 0 only if the task holds a result
(`+0x218` non-zero and `+0x22c` zero), else branch 1. Branch 0 runs
event 19; branch 1 skips it. All **confirmed**. The window is very
likely the Virtua Pro Football load (message 2000:3149 asks "Would you
like to load a Virtua Pro Football player?"), but that isn't traced.

Two events have timing 19 (**empirical**, `EVSDATABIN_EVENT.BIN`):
344, once only, "You can now add promising youngsters to the youth
team", and 52, "We currently don't have any edited players in the
club. The players created will be playing for the youth team. Create a
player?". Event 52's Yes is scene type 11, which queues PlayerEdit
(module 63, `PLAYEREDIT_MODULE` in `YRSTPRG.REL`; the case at
`SIMPRG.REL 0x12a808`,
[`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#scene-types)).

The Japanese release has no module 68: its year start runs event 19
right after `Pwk.CheckPlayerEdit` (`DAT_JP/SEQ/ROOTYEARSTARTSEQ.SQB`
`0x01d0`), and its `SAVEPRG.REL` has no CheckActionPlayerData. So the
PAL release kept the Japanese editor, but reaches it only after a
Virtua Pro Football player has been loaded, and never with VPF Import
off. The LMASTER Mod's `player-editor` makes module 68 give branch 0
at once whatever VPF Import is set to, as the Japanese year start does
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor)).

Inside the editor, `PLAYEREDIT_MODULE::CPlayerEditModule` runs 23
states (its word `+0x190`, dispatched at `YRSTPRG.REL 0x3524` through
the table at `0x313c0`). State 2 (`0x26e0`) asks "Would you like to load
a Virtua Pro Football player?" (2000:3149, message 149 + 3000 through
`0xb8c0`) in a `WP::CYesNo_Task`, and state 3 (`0x2778`) reads the
answer: Yes is state 4, the load. On No the Japanese release goes to
state 9, the build from scratch (its `0x2798`); the PAL release closes
the message (`0xb938`) and goes to state 22, which ends the editor.
**Confirmed** from both builds: PAL's states 4 to 22 are the Japanese
ones word for word, so only No's target was changed. The PAL manual
(p.34) still describes the full editor. The LMASTER Mod's
`player-editor` writes 9 for 22 (`0x27f0`).

### Month start, month end, year end

- `RootMonthStartSeq`: cutscene 4 (not at the season start), events 2
  and 18, Schedule (39), `Sche.CalendarEnd`, TicketSet (61),
  `Sche.EndMonthStart`, event 3.
- `RootMonthEndSeq`: MonthEnd (34, the month-end report), event 10.
- `RootYearEndSeq`: SeasonEnd (33, the season-end report), event 11.

`Dummy.CheckYearMonthTurnSkip` (command 86) skips the screens of all
three, keeping only the `Pwk`/`Event` calls. It is the developers' skip,
like the tutorial skip.

### A turn's main menu (`RootMainMenuSeq`)

Event 7, then the SideMenu (13). Its result opens a screen and returns to
the menu, until 0 ends the turn (`Event.MenuEnd`, event 8):

| Result | Module | Result | Module |
|---|---|---|---|
| 1 | Mail (43) | 8 | PublicRelations (40) |
| 2 | News (41) | 9 | Practice (25) |
| 3 | Information (11) | 10 | ScoutingMenu (37) |
| 4 | Option (59); EXIT sets `m4[4]` and ends the menu | 11 | PersonnelAffairsMenu (15) |
| 5 | Account (56) | 12 | Talk (31) |
| 6 | Institution (42) | 13 | Youth (50) |
| 7 | Business (57) | – | – |

### A match day (`RootMatchSeq`)

`Sche.MatchBranch` 0 means a match the player doesn't take part in: it is
only finalised. Otherwise: event 5; `Pwk.CheckGameOverMember` (game over
with cutscene 8 and `m4[2]` = 1); the pre-match MatchMenu (35, argument
0); the Game module (6), the 3D match, unless `Dummy.CheckMatchSkip`;
SimRoot again; the post-match MatchMenu (argument 1); GameIncome (52);
event 6.

## Game over

| Where | Check | Cutscene (PlayAcrobata argument) |
|---|---|---|
| `RootClubEditSeq` `0x0b28` | the playoffs lost (`Sche.FirstCheck`) | 7 |
| `RootMatchSeq` `0x00a8` | `Pwk.CheckGameOverMember` | 8 |
| `RootMainSeq` `0x0ce0` | `Pwk.CheckGameOverSikin` after the year start ("shikin", funds) | 10 |
| `RootMainSeq` `0x1608` | `Sche.YearEnd` non-zero: 1 plays 9, other values 10 | 9 or 10 |

The manual lists four ways to lose: failing the playoffs, funds in the
red in the first week of July, finishing in the 2nd league's bottom two
two years running, and fewer than 8 players. Those match the four checks.
The relegation check itself is `SIMPRG.REL 0x15d958`
([`REGULATION_FORMAT.md`](REGULATION_FORMAT.md#place-slots)); it needs
your final rank past the line in each of the last two seasons, and
`--mod third-tier` makes it one season
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-third-tier)).
Which `Sche.YearEnd` value is the relegation and which is the other end
of a career (an ending?) hasn't been traced. The PlayAcrobata argument
isn't a scene id (scene 7 is a clubhouse background); how the module
maps it is still open ([`ACROBATA_DIR.md`](ACROBATA_DIR.md)).

## Event timings

`RootEventSeq` starts the Event module (14) with `m4[3]` as its
argument. It does nothing at all when `Dummy.CheckTurnSkip` is set,
`Root13` returns non-zero, or the game is in VS mode (`Sche.IsVsMode`).
When the Event module ends with result 1, the script runs the WildCard
module (70) and returns to the Event module; any other result ends it.
**Confirmed:** the module keeps the argument at `+0x198`
(`SIMPRG.REL 0x6a50`) and passes it to `0x129e98` (`0x6c14`), which
passes it to the event scan `0x12df08` (`0x129f14`) as the timing an
event's `+0x68` must equal ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md)).
So the values the scripts set name the timings:

| Timing | When (script) | EVENT records |
|---|---|---|
| 0 | year start, after cutscene 4 (`RootYearStartSeq`) | 16 |
| 1 | end of the year start | 0 |
| 2 | month start, first | 4 |
| 3 | month start, after the ticket price | 3 |
| 4 | turn start, second | 154 |
| 5 | before a match (`RootMatchSeq`) | 32 |
| 6 | after a match | 3 |
| 7 | the main menu opens | 0 |
| 8 | the main menu closes (turn's end) | 69 |
| 9 | turn end | 38 |
| 10 | month end, after the report | 0 |
| 11 | year end, after the report | 5 |
| 12 + *n* | each playoff match day; *n* is `Dummy.GetFirstMatchCount` (`RootClubEditSeq` `0x0960`) | 12: 1, 13: 1 |
| 15 | before StaffContract | 1 |
| 16 | before the Sponsor screen | 2 |
| 17 | before the Broadcast (TV) screen | 1 |
| 18 | month start, second | 8 |
| 19 | year start, after CheckActionPlayerData | 2 |
| 21 | week end, before the matches | 5 |
| 22 | turn start, first | 0 |
| 23 | turn start, third | 0 |

The counts are from the EVENT table's 382 records (**empirical**,
`python SRC/evsdatabin.py` on `EVSDATABIN_EVENT.BIN`): 345 have a timing,
and the other 37 have −1, which never matches. The one-off timings carry
the tutorial explanations,
for example 16 Jane on sponsors, 17 a foreign TV station, 15 Robert
introducing himself, 12 and 13 the playoff manager. No script sets 20,
and 14 only if `GetFirstMatchCount` reaches 2; no EVENT record uses
either.

## Still unknown

- Which `Sche.YearEnd` value is which ending or game over, and what the
  PlayAcrobata arguments show. The root scripts start it with 0–5 and
  7–17 (18 call sites, **empirical**, `python SRC/sqb.py dis` over
  `DAT/SEQ/ROOT*.SQB`; 6 is never used); this file says when each
  one plays, and how the module maps it to a scene is open
  ([`ACROBATA_DIR.md`](ACROBATA_DIR.md#still-unknown)).
- What the Dummy module run with argument 15 at turn start does (its
  non-zero result skips the main menu).
- When `Root13` returns non-zero, which makes `RootEventSeq` skip the
  Event module (probably when nothing is due); the command itself is
  open in [`SQB_FORMAT.md`](SQB_FORMAT.md#still-unknown).
- Who sets the Load module's result 1: the Option module's save is
  assumed, not traced.
- Why the pair of clubs picked from the counter didn't reach the demo
  match (Birmingham v Birmingham, above).
- What CheckActionPlayerData's window task does (`SAVEPRG.REL
  0x42190`; the Virtua Pro Football load is likely), and which of
  events 52 and 344 runs when both are due.

## Checking the claims

```bash
python SRC/sqb.py dis DAT/SEQ/ROOTMAINSEQ.SQB
python SRC/sqb.py dis DAT/SEQ/ROOTYEARSTARTSEQ.SQB
python SRC/sqb.py dis DAT_JP/SEQ/ROOTYEARSTARTSEQ.SQB                       # the Japanese year start: no module 68
python SRC/sles_disasm.py ISO/SLES_541.51 dis PwkCallbackCommand_CheckPlayerEdit
python SRC/snr2.py dis ISO/DLL/SAVEPRG.REL 0x458b0 160 --sles ISO/SLES_541.51  # CheckActionPlayerData
python SRC/sqb.py dis DAT/SEQ/ROOTMAINMENUSEQ.SQB
python SRC/sqb.py dis DAT/SEQ/ROOTCLUBEDITSEQ.SQB
python SRC/sqb.py dis DAT/SEQ/ROOTMATCHSEQ.SQB
python SRC/sqb.py dis DAT/SEQ/ROOTEVENTSEQ.SQB
python SRC/sqb.py names DAT/SEQ/SQBFILENAME.TBB
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x6a00 140 --sles ISO/SLES_541.51   # Event module keeps its argument
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_EVENT.BIN events.csv        # the timing column (write the CSV outside the repo)
```
