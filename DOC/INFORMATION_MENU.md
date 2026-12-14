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
at `0x478` finds a code's entry. A child's code is its parent's code ×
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

## Adding a page

What a Team Stats page needs, from the above (not built):

- An entry the menu reaches: a parent with a free item (its `+0x8`
  raised by one) and a child code with page 20 in `+0xe`. Code 130, 217
  or 316 is already a page 20 entry; raising the parent's count would
  show it, with a label read from the parent's list.
- Open and close handlers in slot 20 of both tables (`0x1ccb4c` and
  `0x1ccb9c`), new code in the overlay. The close handler must delete
  the window and clear `+0x59e4`, as `0x1738` does.
- A window for the text. The page copies Match description (page 5,
  `WP::CRegulationPlate_Task`), a free-form text window, and fills it
  with new messages that carry the numbers (Nexxus's choice,
  2026-12-14). `WP::CLeagueRecord_Task` (page 6), which draws rows of
  a club and a value, is the other model, not chosen.
- The edition: LMASTER classic and above, not lite (Nexxus's choice,
  2026-12-14): lite is the bug fixes and the restorations of cut
  content only, and a player who chooses it may not want the hidden
  numbers shown
  ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)). Classic's
  rule still applies, so the switch must leave a career's save safe
  both ways.

## Still unknown

- The labels' message category, so the new entry's name can be set.
- What pages 5, 7 and 10 to 19 show on screen.
- What `+0x0` and `+0xc` of an entry do.
- How `WP::CRegulationPlate_Task` gets its text (`0x95e78`): which
  message it reads, and whether it can take a message built at run
  time with the club's numbers in it.
- The Japanese addresses: nothing here is checked on the Japanese
  release yet.

## Checking the claims

```bash
python SRC/snr2.py classes ISO/DLL/SIMPRG.REL INFORMATION
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x3418 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x32c0 40 --sles ISO/SLES_541.51
python SRC/snr2.py relocs ISO/DLL/SIMPRG.REL 1ccb00 1ccba0
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x1618 72 --sles ISO/SLES_541.51
```
