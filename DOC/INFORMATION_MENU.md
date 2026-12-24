<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The Information menu (`SIMPRG.REL`)

Information, on the career's office screen, is a menu tree. You pick a
heading, then an entry, and each leaf opens a page: a league table, a
list of top scorers, the records, the map of Europe. The code is the
`INFORMATION_MODULE::CInformationModule` class in `SIMPRG.REL`. No tool
edits the menu yet. The `third-tier` switch patches the walker and two
item entries by hand
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-third-tier-in-the-information-menu)).
This doc is the ground for a Team Stats page
([`TODO.md`](../TODO.md#the-lmaster-mod)). All addresses are PAL
`SIMPRG.REL` addresses.

## The module

**Confirmed.** The class's vtable (`0x1e0088`) has three methods:
`0x3b0`, `0x468` and the update at `0x3868`. The update is a state
machine of six states, kept at `+0x5b10`, dispatched through the jump
table at `0x212ea0`. One state builds a `WP::CMainMenu` task (0x730
bytes) and gives it three callbacks, with the module as their argument
(`0x3a78`–`0x3aa8`):

| Callback | What it does |
|---|---|
| `0x1458` | returns 1, 2 or 3 from a call on the menu and the module's `+0x59ec` (not traced further) |
| `0x3418` | an entry was chosen: opens a sub-menu or a page |
| `0x32c0` | going back: closes the open page, or steps up a level |

The module also holds a `WP::CRankListData` and a
`WP::CTournamentData` (built at `0x330` and `0x338`), which the pages
fill.

## The item entries

**Confirmed.** The tree is a table of 16-byte entries at `0x212f00`,
160 of them, ended by an entry with code 0 at `0x213900`. The walker
at `0x478` works out the code to show, then finds its entry by
searching the table for that code (`0x744`–`0x768`, 0xa1 slots), so an
entry's place in the table doesn't matter. A child's code is its parent's code ×
10 + its index, so code 21 has the children 210 to 216
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-third-tier-in-the-information-menu)
has the headings).

| Offset | Size | Field |
|---|---|---|
| `+0x0` | u32 | 1 on some lists filled from the competition table, else 0 (not traced) |
| `+0x4` | u32 | the code |
| `+0x8` | u8 | the number of items the entry's list shows |
| `+0x9` | u8 | how the list is labelled: 0 from a label number up, 1 to 3 from other sources (`0x3d14`; kind 2 reads the competition table `0x213a40`) |
| `+0xa` | u16 | the first label |
| `+0xc` | u8 | stored at the module's `+0x195` when the entry is chosen (`0x4920`) |
| `+0xe` | s8 | the page: 0 opens a sub-menu (`WP::CSubMenu`), 1 to 20 a page |

Read by `0x3418`: it calls the walker, stores byte `+0xe` at the
module's `+0x59e4` (`0x3494`), and builds a `WP::CSubMenu` when it is 0.

## The pages

**Confirmed.** A page is opened through the table at `0x1ccb00` and
closed through the table at `0x1ccb50`, each indexed by page − 1
(`0x3800`–`0x3820` and `0x32f8`–`0x333c`). Each handler is called with
the menu and the module. The open handler builds the page's window
task; the close handler deletes it and sets `+0x59e4` back to 0. Both
tables have 20 slots, and slot 20 is empty (0) in both.

| Page | Open | Close | Codes (count) | What it builds |
|---|---|---|---|---|
| 1 | `0x1fe0` | `0x2380` | 210, 310, … (29) | the competition's own page: `WP::CTournamentPlate_Task` and `WP::CMatchCardList_Task` |
| 2–4 | `0x2460` | `0x26b8` | 211–213, … (6 each) | a player ranking, `WP::CPlayerItemList_Task` (`PlayerItemList_MakeDataPlayerRanking`) |
| 5 | `0x14b0` | `0x15d0` | 214, 221, … (23) | Match description: `WP::CRegulationPlate_Task` (built at `0x95a70`, its text set by `0x95e78`) |
| 6 | `0x1618` | `0x1738` | 206, 216 | Records: `WP::CLeagueRecord_Task` (built at `0x65f10`, filled by `0x665a8` from the chosen competition) |
| 7 | `0x3098` | `0x31e8` | 13 | – (asks `CBackgroundManager` for a background and sets a message) |
| 8 | `0x1ea0` | `0x1f98` | 101 | the map, `WP::CMapWindow_Task` |
| 9 | `0x17a8` | `0x1818` | 100 | a list labelled from the nation chosen on the map |
| 10–12 | `0x27f8` | `0x2a98` | 2050–2052, … (9 each) | – |
| 13–15 | `0x2af0` | `0x2cb0` | 120–122 | – (read the club's main league) |
| 16–19 | `0x2d08` | `0x3018` | 1230–1233 | – (read the club's main league) |
| 20 | – | – | 130, 217, 316 | nothing: both slots are empty |

The three page 20 entries can't be reached: their parents show fewer
items (code 13 is itself a page, code 21 shows 7 items, 210 to 216,
and code 31 shows 6). They look like a cut page whose handlers were
removed. What it showed is unknown, so a new page in its slot, such
as Team Stats, is a new feature, not a restoration.

**Empirical** (from the table, not traced in the code): the codes
each page serves, listed above, and the 160 entries.

### Match description (page 5)

The page shows a competition's rules as free text: its structure, the
player rules, and who is promoted or relegated. It has a title line,
the competition's badge and the text below.

**Confirmed.** The open handler `0x14b0` allocates 0x3d0 bytes, builds
`WP::CRegulationPlate_Task` in them (`0x95a70`), places it, and calls
`0x95e78(window, 1, uid)`. The uid is the chosen competition's
schedule, read from the module's list at `+0x5098`, indexed by the
chosen slot at `+0x59f4`.

| Address | What it shows |
|---|---|
| `0x95e78` | keeps the uid at `+0x3cc` and the competition (`getScheCompe_FromTBB`) at `+0x3c8`; when its second argument is 0 or 1, it also keeps `Msg::GetString(0x30, competition)` at `+0x3c4` |
| `0x95bd8` | the per-frame draw (it takes the screen position and checks the cancel button): measures the `+0x3c4` string with `g_pFont` and draws it centred, the title line |
| `0x96170` | draws a texture chosen by the uid at `+0x3cc` (`GetDmaTagPtr`, `GetTexListPtr`), likely the badge |
| `0x96020` | sets the text once, from the window's setup method `0x95f08`: takes the window's message category (its resource 0), fills wildcard 70 (`0x46`) with `CMsgWildCard::set` from `plRec_MatchRegulations(uid, 1)` and `convert`s it, then `CEtcMsgSort2dEntry::CalcEntry(0x192, 0x27, 18.0)` and `SetMessage(category, competition + 100, ...)` lay out the message |

So the text is a message chosen by id, not a string: message
competition + 100 of the window's category, laid out once, with the
numbers put in through wildcards.

**Empirical** (from the text): the window's category is `MES.PAC`
category 30001. Its ids 100 to 149 are the competitions' texts, and its
lower ids hold other lines, such as the secretary's notice that a
tournament starts. The texts use `{color:4}` headings, line breaks,
global variables such as `{var:1:3155}` (a competition's name) and the
category's own wildcards. Wildcard ids 70 to 101 are numbers
([`MBB_FORMAT.md`](MBB_FORMAT.md#global-variables)).

No global variable gives your club status, status rank or world rank:
none of the 92 number variables reads them (`python SRC/mbb.py vars`).
The wildcards are the way in.

### The labels

**Confirmed.** A list of kind 0 takes its labels from the module's own
message category (resource 0, `0x9a0`), by label number.
**Empirical:** that is `MES.PAC` category 1001: 0 Club Info, 1 Match
Schedule, 2 Standings, 3 Trophy, 4 Your Club Info, 5 Other Club Info,
6 Your Country, 7 Other Major Countries, 8 European Cup, 9 Other Major
Cups, 10 National Match, 11 European League Ranking, 12 All
Confederations Ranking, 13 All Clubs Ranking, 14 Player Awards, 15
League Table, 16 Top Goal Scorers, 17 Assists, 18 Ratings, 19 Records,
20 Facts, 21 Match description, and so on. So the four headings under
code 1 are Club Info (10), Match Schedule (11), Standings (12) and
Trophy (13, page 7).

## Adding a page

What a Team Stats page needs, from the above. The switch `team-stats`
builds it on both releases
([`LMASTER_MOD.md`](LMASTER_MOD.md#team-stats)); it works in the game
on the PAL release (Nexxus's report, 2026-12-18).

- An entry the menu reaches: a top-level heading, the fifth after
  Club Info, Match Schedule, Standings and Trophy (Nexxus's choice,
  2026-12-14). That is code 14 under code 1. No entry has code 14, so
  the hidden page 20 entry for code 130 (`0x213000`) can be given code
  14, since the walker finds entries by searching; code 1's entry
  (`0x212f00`) then shows 5 items instead of 4.
- Its name: code 1 is a list of kind 0, which takes its labels in
  order from its first (label 0), so a fifth item would read label 4,
  "Your Club Info", which Club Info's own list uses. So code 1 needs a
  new run of five labels in category 1001 after its last id (60): 61 to
  64 copies of labels 0 to 3, and 65 "Team Stats", with code 1's first
  label (`+0xa`) set to 61. No existing label changes.
- Open and close handlers in slot 20 of both tables (`0x1ccb4c` and
  `0x1ccb9c`). The overlay is loaded at a different address each time
  and its own pointers are fixed up by its relocations, but these two
  words have none (`snr2.py relocs`), so they can hold the address of
  code in the executable's free space, which never moves. That code
  finds the overlay from its return address (**confirmed** call sites):
  the open table is called by the `jalr` at `0x3820`, so the overlay's
  base is `$ra - 0x3828`, and the close table by the one at `0x333c`,
  so it is `$ra - 0x3344`. The open handler gets the module in `$a1`.
- The open handler repeats Match description's (`0x14b0`), calling the
  overlay's allocator (`0xfae88`), the window's constructor (`0x95a70`)
  and its callback (`0x14a8`) at the base plus their offsets. In place
  of `0x95e78` it fills the window itself: `+0x3cc` your main league
  (`plTeam_GetTeamMainLeague`), `+0x3c8` 100, and `+0x3c4` the
  title. The close handler jumps to page 5's (`0x15d0`), which deletes
  the window and clears `+0x59e4`.
- The numbers go in through a hook in the body (`0x96020`): `0x960d8`
  and `0x960dc` (`lui $at, 0x4190`, `mtc1 $at, $f12`, the 18.0 for
  `CalcEntry`) become a `jal` to new code with `move $a0, $s2` in its
  delay slot. No relocation touches `0x960d0` to `0x960e8`, and both
  paths through the body (with and without its wildcard object) pass
  `0x960d8`, after its own `convert` and before `CalcEntry` and
  `SetMessage`. The new code always sets `$f12` to 18.0; when the
  window's `+0x3c8` is 100 or more it builds a `CMsgWildCard` on the
  window's category (`$s3`), sets wildcards 70 to 77 and converts.
  The object holds as many values as its constructor is given
  (`0x201aa0`: `n` slots of 16 bytes) and `set` drops one past that
  without a sign (`0x201bf8`), so the hook asks for 12.
  `convert` (`0x201d00`) writes each value into the category's
  variables (its `+0x104`, method `+0x54`), so they replace the 70 the
  body set. `SetMessage` then shows 100 + `+0x3c8`: message 200.
  Every other Match description window has `+0x3c8` below 100 and
  is left as it was.
- The window: a copy of Match description (page 5,
  `WP::CRegulationPlate_Task`), filled with new messages that carry the
  numbers (Nexxus's choice, 2026-12-14). `WP::CLeagueRecord_Task`
  (page 6), which draws rows of a club and a value, is the other model,
  not chosen.
- The text: a new message in category 30001, in all five languages.
  The ids 100 + a competition's number belong to the competitions'
  descriptions: retail uses 100 to 149, and `third-tier` adds 150 to
  155 for its tiers (`TT_TIER_RULES` in `patch_disc.py`). The page
  calls `SetMessage` with its own id, so it takes 200, clear of
  any competition a later switch might add. The page sets the
  numbers with `CMsgWildCard::set` and `convert` before
  `SetMessage(category, new id, ...)`, as `0x96020` does; the hook
  below sets them inside `0x96020` itself.
- What the text says (Nexxus's request, 2026-12-14): each stat with a
  line on what it means and its range. From
  [`RAM_CAREER.md`](RAM_CAREER.md): the club status, 0 to 65,535,
  capped by the status rank (65,535 at rank 0 down to 7,000 at ranks 7
  and 8); the status rank, 0 to 8, 0 the best, 7 for a new club and
  only ever lowered; the club rank, the status divided by 2,048, 0 to
  31; the popularity rank, 0 to 5, 5 for a new club and only ever
  lowered; the world ranking points, 0 to 1,023; and the difficulty
  (`mDifficulty`), 0 to 16. The world ranking's position is left out:
  the All Clubs Ranking list and the club profile show it already
  (Nexxus's choice, 2026-12-15).
- The numbers, from the executable's getters (all **confirmed**
  symbols; the ranges are in [`RAM_CAREER.md`](RAM_CAREER.md) and
  [`RAM_SEASON.md`](RAM_SEASON.md)):

  | Stat | Read with |
  |---|---|
  | Club status | `pwkTeam_Status` (`0x26e2f0`): the u16 at block 1 `+0x1126a` |
  | Status rank | no getter: the s32 at block 1 `+0x11264`, reached as `pwkTeam_Status` does (`plPwork_GetPwork`, then `PlPworkTask::get(1)`) |
  | Club rank | the u8 at block 1 `+0x46ac`: PlTeamData (`pwkTeam_GetMyTeamData`, `0x259898`, block 1 + `0x4b4`) + `0x41f8`, the copy of `pwkOteam_GetRank`'s `+0xa0` for your club |
  | Popularity rank | no getter: the s32 at block 1 `+0x11228`; its region limit is the u16 table at `SLES 0x554df0` |
  | World ranking points | the u16 at block 1 `+0x46ae`: PlTeamData + `0x41fa`, written by `SIMPRG.REL 0x151f9c` |
  | Difficulty | `mDifficulty`, the u8 at block 0 `+0x1344` |

- The wildcards: ids 70 to 80, 90, 91, 100 and 101 all print a number
  (**confirmed**: their records at `SLES 0x38f4b0` hold `getNumber`,
  `0x201fd8`, and a `set` type equal to the id). `getNumber` calls
  `Msg::ConvertValueToString(buffer, value, 5, 0)` (`0x201740`), which
  takes a 32-bit value and formats it with the pattern of message
  type 0x12, entry 5, through `wpMoney_GetStringRightValue`, so a
  number is written in each language's style. Wildcards 70 to 77 hold
  the page's eight numbers.
- The draft text is `SRC/teamstats.csv` (written 2026-12-14, in
  `mbb.py`'s csv layout): category 30001, id 200, in English,
  French, German, Italian and Spanish. Each stat has a heading, its
  number, what it means and its range. Wildcards: 70 the club status,
  71 the club status limit for your status rank (the u16 table at
  `SLES 0x555150`), 72 the status rank, 73 the club rank, 74 the
  popularity rank, 75 a region's popularity limit at it, 76 the world
  ranking points, 77 the difficulty. The two ranks that count down are
  shown as the stored value + 1 (status rank 1 to 8, popularity rank 1
  to 6, 1 the best), so the hook adds 1 before it sets wildcards 72
  and 74. Every text encodes and decodes unchanged with `mbb.py`,
  and its longest line (67 characters with markup) is shorter than the
  category's own (114). Not yet seen in the game; the Japanese text is
  not written.
- Adding the messages: `mbb.py import` only changes messages that
  exist ("no such message" for these ids), but `mbb.MesPack.add`
  appends one, as `third-tier` does for its rules, so the switch adds
  the rows of `SRC/teamstats.csv` with it. Tested 2026-12-14 on a
  copy of `MES.PAC`: the 35 messages of the first version (ids 200
  and 201 of 30001, 61 to 65 of 1001, five languages) read back unchanged and `mbb.py info`
  finds no problem. The five 1001 files and four of the 30001 files
  grow within their slots; Spanish 30001 (`30001_5.mbb`, 19,528 to
  20,688 bytes) passes its slot by one sector, so `MES.PAC` grows and
  the later files move, which `patch_disc.py` handles on a whole disc
  image, as for `third-tier`.
- The title and badge: a string for `+0x3c4` (the window draws
  nothing when it is 0, `0x95c64`) and a uid for `+0x3cc`. Your main
  league's (`plTeam_GetTeamMainLeague`, which `0x96020` already calls)
  would give a real badge and regulations to read.
- Rows added after the first build (Nexxus's choices, 2026-12-15):
  the club rank, the popularity rank, the world ranking points and the
  difficulty, all kept out of every screen
  ([`RAM_CAREER.md`](RAM_CAREER.md)). The fan
  count per region is already on the club supporters screen, worked
  out from the popularity values (block 1 `+0x11248`), which is
  enough, so they are no candidate (Nexxus's report and choice,
  2026-12-15). A player's hidden numbers, such as home and overseas
  popularity, belong in Your Player Info, not here (Nexxus's choice,
  2026-12-15): [A player's popularity](#a-players-popularity).
- The edition: LMASTER classic and above, not lite (Nexxus's choice,
  2026-12-14): lite is the bug fixes and the restorations of cut
  content only, and a player who chooses it may not want the hidden
  numbers shown
  ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)). Classic's
  rule still applies, so the switch must leave a career's save safe
  both ways.

## A player's popularity

Each player has a home and an overseas popularity, two u16 at his
record's `+0x238` and `+0x23a`, which no retail screen shows. What they
do in the game is in [`ECONOMY.md`](ECONOMY.md#supporter-popularity), and
their limits in [`RAM_CAREER.md`](RAM_CAREER.md). The switch
`player-popularity` ([`LMASTER_MOD.md`](LMASTER_MOD.md#player-popularity))
shows them on the second page of a player's details, the window that
Your Player Info and the other player lists open.

**Confirmed** in the executable (PAL addresses; the Japanese release has
the same code and offsets, found by symbol):

| Address | Symbol | What it shows |
|---|---|---|
| `0x2865e8` | `WP::CDetailManager::ConvertPlayer` | turns a PlPinfo into the text the pages draw: 128 strings of `0x28` bytes from the manager's `+0x2abc`, emptied for each player by `InitParam` (`0x284bd8`) |
| `0x286c70` | its call of `ConvertPlayer_Total` (`0x285f08`) | the manager in `$a0`, the PlPinfo in `$a1`; the career totals take strings 16 to 101, and nothing uses 102 to 127 |
| `0x283fd8` | `SetupPage` | picks the page: `0x28a710`, `0x28ab18` or `0x28af20` |
| `0x28a210` | `AddPlate_REMAIN_YEAR` | page 2's first contract row: a label, a colon and a value, each drawn by `AddPlateCBFont` (`0x284820`) from a 28-byte layout record. Only page 2's flags allow it ([`0SYSTEM_DIR.md`](0SYSTEM_DIR.md#detailflagtbb)) |
| `0x39b760`, `0x39b7d8`, `0x39b850` | `wp_detail_p` page 2 layout lists | the four contract rows' labels, colons and values, at y 105, 126, 147 and 168; the next heading is at 197 |

A layout record is x and y (floats), width and height (s16), the
alignment (0 left, 1 centre, 2 right), 0, flags (`0x1000` on every text
of variable length) and a colour (9 for the rows). `CalcEntryFont`
(`0x123178`) shrinks a text to its width. The shaded bands behind rows 2
and 4 are nodes 1 and 2 of scene 3 in `CSE/WP_DETAIL_P.CSP`
(**empirical**: their places match the rows).

## Still unknown

- What pages 7 and 10 to 19 show on screen, by name (category 1001
  gives the labels; the pages are not yet matched to them all).
- What `+0x0` and `+0xc` of an entry do.
- What the draw at `0x96170` shows from the uid at `+0x3cc`, checked
  in the game.
- How the number pattern (message type 0x12, entry 5) writes 65,535
  in each language, seen in the game.
- Whether code 1's list has room for a fifth item on screen. Other
  lists show up to 7, so it likely does; not seen in the game.
- Which category global message category 8 is, the source of the
  title line (`Msg::GetString` type 0x30, likely the competitions'
  names). The title is read every frame (`0x95bd8`), so a string of the
  page's own must live as long as the window.
- The Japanese addresses: nothing here is checked on the Japanese
  release yet.

## Checking the claims

```bash
python SRC/snr2.py classes ISO/DLL/SIMPRG.REL INFORMATION
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x3418 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x32c0 40 --sles ISO/SLES_541.51
python SRC/snr2.py relocs ISO/DLL/SIMPRG.REL 1ccb00 1ccba0
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x1618 72 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x14b0 72 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x95e78 30 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis GetString__3MsgQ23Msg5eTYPEUib
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --lang 1 --cat 30001
python SRC/mbb.py vars DAT/MESSAGE/MES.PAC ISO
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x201fd8 15
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x26e2f0 12
python SRC/sles_disasm.py ISO/SLES_541.51 dis pwkOteam_GetWorldClubRank
```
