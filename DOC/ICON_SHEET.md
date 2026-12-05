<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The icon sheet (`gp_icn_00<n>`, `posbadges.py`)

The small badges of the management screens come from one picture per
language: the position badges (GK, DF, CB, LWG ...), the staff badges
(M, AC, PC ...), the captain badge and the set-piece badges, with the
shirt numbers and other small icons around them. The game draws a badge
by its icon type and an index into a table of picture rectangles in the
executable. `posbadges.py` reads the sheet and redraws its badge letters
for the LMASTER Mod's `modern-badges` switch
([`LMASTER_MOD.md`](LMASTER_MOD.md#modern-badges)).

## The files

| File | Entry | Holds |
|---|---|---|
| `CSE/GP_ICON<n>.CSP` | 1 | the sheet `gp_icn_00<n>`: an SVR texture, 256x256, 8 bits, 256 colours (`clut32`), 66,592 bytes |
| `CSE/GP_ICON<n>.CSP` | 0 | 8,796 bytes, type 2 (the layout; not read by this tool) |
| `PRELOAD/SIMLOCALMEM<n>.PAC` | 3 | a byte-identical copy of `GP_ICON<n>.CSP` |
| `PRELOAD/TACTICSMATCHLARGE<n>.PAC` | 5 | a byte-identical copy of `GP_ICON<n>.CSP` |

**Empirical** (all 14 packs of both releases): every `GP_ICON<n>.CSP`
is 75,440 bytes. `<n>` is the language slot: 0 Japanese, 1 English,
2 French, 3 German, 4 Italian, 5 Spanish, 6 Dutch (never chosen; see
[`RAM_MAP.md`](RAM_MAP.md)). Slots 1 and 6 carry the same labels with a
different palette and anti-aliasing. On the Japanese release all seven
entries 1 are byte-identical to PAL slot 0's entry 1; the seven Japanese
packs differ only in entry 0. The PRELOAD copies are the ones
`patch_disc.py copies` lists for `CSE/GP_ICON1.CSP`
([`PRELOAD_DIR.md`](PRELOAD_DIR.md)), so a change to a sheet needs
`--copies`.

## The UV table

**Confirmed.** Every icon is a rectangle of the sheet, held as four
floats (u0, v0, u1, v1, in 1/256 of the sheet) in a table at
`SLES_541.51 0x399cc0`, 16 bytes a record. The lookup `0x27ddb0`
returns record `i` when `0 <= i` and `i` is below the word at
`0x39a720` (664 on the PAL release; the table holds 166 records before
that word, **empirical**), else nothing. `0x27dde0` adds the first
record of a group, from the word table at `0x39a728`, to the index. The
sprite setter `0x27de10` draws nothing for index -1 (`0x27de38`).

Group starts (**empirical**, read from `0x39a728`): 0, 7, 11, 21, 31,
36, 46, 60, 67, 89, 112, 115, 117, 119, 120, 122 for groups 0 to 15.

## Icon types

**Confirmed.** The dispatcher at `0x27deb0` takes the icon type (0 to
24) through the jump table at `0x556e70`. The four types of the badges
each draw one group:

| Type | Group | Records | Draws |
|---|---|---|---|
| 1 | 4 | 31 to 35 | the broad badge: GK, DF, MF, FW, and the blank cell (35) |
| 2 | 6 | 46 to 59 | the detailed badge of an `Apos`, from 46 (GK) to 58 (FW), and the blank cell (59) |
| 3 | 5 | 36 to 59 | indices 0 to 8 the side-less badges (GK, FB, CB, WB, DM, SM, AM, WG, FW), 9 the blank cell, then 10 to 23 the same records as type 2 |
| 4 | 7 | 60 to 66 | the staff badges: records 60 to 65 (indices 0 to 5) point at staff cells 1, 2, 3, 0, 4 and 5 (AC, PC, GC, M, YM, SC on the English sheet); 66 is another icon |

The captain badge is record 148 (and 159), and the set-piece badges
records 149 to 153 (and 160 to 164) (**empirical**: the table's
rectangles; which code draws them is not traced).

### What fills the index

| Function | Address | Gives |
|---|---|---|
| `GP::ConvertPositionType0` | `0x27edf8` | `plMisc_Apos2Pos` of the player's main position (`PlPinfo +0x1b4`): the broad 0 to 3 |
| `GP::ConvertPositionType1` | `0x27ee28` | `plMisc_Apos2Epos` of `PlPinfo +4` (the current role) |
| `GP::ConvertPositionType2` | `0x27ee58` | `PlPinfo +4` as it is |
| `GP::ConvertStaff` (`PlMinfo`) | `0x27ee68` | job `+0xa0` through the jump table at `0x556f40`: jobs 0 to 2 give 0, 3 gives 1, 4 gives 2, 5 gives 3, 6 gives 4; 7 and up store nothing |

`plMisc_Apos2Epos` (`0x214d60`) reads the byte table at `0x5319b0` and
`plMisc_Apos2Side` (`0x214dc0`) the one at `0x5319c0`. With `Apos` 0 GK,
1 LSB, 2 RSB, 3 CB, 4 LWB, 5 RWB, 6 DM, 7 LSM, 8 RSM, 9 AM, 10 LWG,
11 RWG, 12 FW (13 none):

| Table | GK | LSB | RSB | CB | LWB | RWB | DM | LSM | RSM | AM | LWG | RWG | FW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Apos2Epos` | 0 | 1 | 1 | 2 | 3 | 3 | 4 | 5 | 5 | 6 | 7 | 7 | 8 |
| `Apos2Side` (0 centre, 1 left, 2 right) | 0 | 1 | 2 | 0 | 1 | 2 | 0 | 1 | 2 | 0 | 1 | 2 | 0 |

The player's detail page (`WP::CDetailManager::ConvertPlayer`) fills
its badge with `ConvertPositionType0` (the call at `0x286a04`), and
`WP::Detail_DrawPositionIconCB` (`0x282850`) draws it as type 1 (the
word at `0x28285c`). So a retail detail page shows only GK, DF, MF or
FW.

## The cells

**Empirical** (the UV table and the pixels of all 14 sheets):

- The position badges are 24x18 cells at x = 1 + 24k, in two rows at
  y 37 and y 55; the staff badges are the row at y 139. A badge's letters
  fill the tile x0+1 to x0+22, y0+1 to y0+11; the frame ring around it
  is x0 to x0+23, y0 to y0+12; the coloured bar is below.
- Row 2, cell 0 (1,55) is a grey blank badge. Records 35, 45 and 59
  point at it.
- The captain badge is at (160,140), the set-piece badges at (185,141)
  (penalty), (209,123) and (209,141) (the two free kicks) and (232,122)
  and (232,140) (the corners, each with a small triangle in a corner of
  its cell).

The labels each slot draws (row 2, cell 0 is the blank cell in retail;
the striker label is what `modern-badges` draws there):

| Slot | Row 1 | Row 2 | Staff | Captain, set pieces |
|---|---|---|---|---|
| 0 Japanese (every Japanese slot) | GK DF MF FW SB LSB RSB CB WB LWB | (ST) RWB DM SM LSM RSM OM WG LWG RWG | M AC PC GC YM SC | CAP, SFK LCK PK LFK RCK |
| 1 English, 6 Dutch | GK DF MF FW FB LSB RSB CB WB LWB | (ST) RWB DM SM LSM RSM AM WG LWG RWG | M AC PC GC YM SC | CPT, SFK LCK PK LFK RCK |
| 2 French | GB DF MT AT AR AG AD AC AL ALG | (BU) ALD MD ML MLG MLD MO AI AIG AID | M EA EP EG EJ RC | CPT, CFC TCG PY CFL TCD |
| 3 German | TW AW MF AG AV LAV RAV IV FV LFV | (ST) RFV DM SM LM RM OM FS LFS RFS | M AT PT TT JT SC | KPT, KFS LES EM DFS RES |
| 4 Italian | POR DIF CEN ATT T TS TD DC ES LDS | (PU) LDD CD CE CES CED TQ A AS AD | A VA F AP AG OS | CAP, PC CAS CR PL CAD |
| 5 Spanish | POR DEF MED DEL DC DCI DCD CEN LI LII | (AR) LID CCD CCL CCI CCD CCO L LI LD | E A F EP EJ OJ | CAP, TLC CI PEN TLL CD |

The set-piece labels are in the order SFK, LCK, PK, LFK, RCK of the
English sheet. Some of their letters are small capitals (`Sfk`, `Pk`,
`cfC` ...: `LABELS` in `posbadges.py` writes them in lower case).
Retail Spanish repeats CCD and LI.

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x27ddb0` | – | record `i` of the UV table at `0x399cc0`, 16 bytes each, bounded by the word at `0x39a720` |
| `0x27dde0` | – | group start from `0x39a728` plus the index |
| `0x27de38` | – | index -1 draws an empty sprite |
| `0x27deb0` | – | the dispatcher: type below 25 through `0x556e70`; types 1, 2, 3, 4 use groups 4, 6, 5, 7 (`0x27e0f0` to `0x27e13c`) |
| `0x27edf8` | `ConvertPositionType0__2GPPQ22GP8IconDataPCQ25Param7PlPinfo` | `Apos2Pos` of `PlPinfo +0x1b4` |
| `0x27ee28` | `ConvertPositionType1__2GPPQ22GP8IconDataPCQ25Param7PlPinfo` | `Apos2Epos` of `PlPinfo +4` |
| `0x27ee58` | `ConvertPositionType2__2GPPQ22GP8IconDataPCQ25Param7PlPinfo` | `PlPinfo +4` |
| `0x27ee68` | `ConvertStaff__2GPPQ22GP8IconDataPCQ25Param7PlMinfo` | job `+0xa0` through `0x556f40` |
| `0x214d60` | `plMisc_Apos2Epos__5ParamQ25Param6PlApos` | the byte table at `0x5319b0` |
| `0x214dc0` | `plMisc_Apos2Side__5ParamQ25Param6PlApos` | the byte table at `0x5319c0` |
| `0x28285c` | `Detail_DrawPositionIconCB__2WPPQ22WS19CFcEuro_PlateWindowfffssi` | `addiu a1,zero,1`: the detail page draws type 1 |
| `0x286a04` | `ConvertPlayer__Q22WP14CDetailManagerPCQ25Param7PlPinfoQ25Param12PLSCHE_GROUPPQ25Param10PlTeamData` | `jal ConvertPositionType0` for the detail page's badge |

On the Japanese release `gamever.py` finds these at `0x28255c`
(type), `0x2866e4` (call), `0x52d720` (`Apos2Epos`), `0x52d730`
(`Apos2Side`), `0x395bb0` (UV table) and `0x396618` (group starts).

## Editing

`modern-badges` ([`LMASTER_MOD.md`](LMASTER_MOD.md#modern-badges)) is
the one writer. `posbadges.py` draws the sheets from a font file given
when the disc is built (no drawn picture is in this repository):

- It redraws the letters of the 19 position badges, the striker badge
  in the blank cell (with a copy of the FW cell's green bar, x 74 to 95,
  y 50 to 53, at x 2 to 23, y 68 to 71), the six staff badges, the
  captain badge and the five set-piece badges, in Roboto Condensed at
  weight 800, supersampled 16 times. The badges have a 10 px cap height
  (9 px for a label with Q), 1 px between letters; the captain and the
  set pieces 12 px capitals and 9 px small capitals. A label is squeezed
  sideways to fit its tile and placed where its stems land most squarely
  on pixel columns.
- It works on palette indices, so the palette never changes and the
  pack keeps its length. A ramp is the indices a group of tiles already
  uses on the line from a background to the brightest ink. The position
  and staff badges share one grey ramp, from the blank cell's background
  to the brightest ink of all their tiles. The captain badge and the set
  pieces each have a ramp of their own kind (yellow captain, green set
  pieces), from each cell's own background. The one-pixel retail
  leftovers in a frame ring next to a redrawn tile take the ring's most
  common index (Nexxus's choice, 2026-12-06): (24,48) on every slot, and
  on slot 4 (165,67) and (166,67). (Slot 1's own leftovers at (53,49)
  and (116,151) go with its retail sheet, which slot 6's replaces.)
- English (slot 1) takes slot 6's redrawn sheet whole (Nexxus's choice,
  2026-12-06).
- `info` checks what it drew: the same pack length and bytes outside
  entry 1, the same palette, no pixel changed outside the redrawn cells,
  and no label losing more than 1 px of ink below its tile (`!!`).
  Measured: 4,390 (Italian) to 4,948 (English, Dutch) pixels change, 0
  outside the cells, on both releases.

```bash
python SRC/posbadges.py info DAT/CSE "RobotoCondensed[wght].ttf"
python SRC/posbadges.py png DAT/CSE/GP_ICON1.CSP "RobotoCondensed[wght].ttf" badges.png --scale 4
```

## Tested in PCSX2

Nothing yet: the checks are in [`TESTING.md`](../TESTING.md).

## Still unknown

- Whether anything draws records 35, 45 or 59 (the blank cell, which
  `modern-badges` turns into the striker badge) other than the detail
  page's new badge. A scan of the code's icon calls found none: a scan,
  not a proof. The one call left untraced is `GAMEPRG.REL 0x200620`,
  which draws type 1 with an index read from an object (`+0xa8 + 8`);
  virtual calls to the icon manager's `Entry` are not all enumerated
  either.
- Which screens draw types 2 and 3, and which draw the captain and
  set-piece records.
- Which staff job shows which staff badge on screen (`ConvertStaff`
  gives the index; the cell order comes from the UV table).
- Whether BU, PU and AR read as the striker in French, Italian and
  Spanish (Nexxus's choice, 2026-12-06, unchecked by a speaker).
- What entry 0 of each `GP_ICON<n>.CSP` holds in detail.

## Checking the claims

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 addr 27ddb0 24        # the lookup and the group lookup
python SRC/sles_disasm.py ISO/SLES_541.51 addr 27e0f0 20        # types 1 to 4 and their groups
python SRC/sles_disasm.py ISO/SLES_541.51 dis ConvertPositionType0
python SRC/sles_disasm.py ISO/SLES_541.51 dis ConvertStaff
python SRC/sles_disasm.py ISO/SLES_541.51 addr 28285c 1
python SRC/sles_disasm.py ISO/SLES_541.51 addr 286a04 1
python SRC/patch_disc.py copies DAT CSE/GP_ICON1.CSP            # the two PRELOAD copies
python SRC/posbadges.py info DAT/CSE "RobotoCondensed[wght].ttf"
python SRC/posbadges.py selftest ISO/SLES_541.51               # the detail page's routine
```
