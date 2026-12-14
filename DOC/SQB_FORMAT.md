<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# SQB scripts (`SEQ/*.SQB`, `PARAM/PSC*.PAC`): the game's flow and the PwkScripts

`.SQB` files are **bytecode scripts**, not music. The game's sequencer
(`CSeqController` in `SLES_541.51`) runs them. There are two kinds:

- **Root scripts** (`DAT/SEQ/Root*Seq.sqb`) drive the game's flow. They
  start and stop the screens (sequencer modules, see
  [`SNR2_FORMAT.md`](SNR2_FORMAT.md#which-overlay-the-game-loads)), load
  resources, play BGM and run the calendar: boot, main menu, club edit,
  month start and end, matches.
- **PwkScript scripts** (`.sqb` entries in `DAT/PARAM/PSC*.PAC`) are small
  formulas over player, manager and scout data. They are run by
  `Param::PwkScript`. The retail game runs only the eight that pick the
  comment lines of the detail screens; the ones named after points,
  popularity, spectators and season tickets are never run
  ([below](#what-the-pwkscripts-compute)).

Both use the same container, command encoding and built-in commands, but a
different set of game commands. `python SRC/sqb.py info DAT/SEQ DAT/PARAM`
decodes and checks all of them, and `python SRC/sqb.py dis <file>` prints a
listing. `sqb.py` can also swap single commands and change the cells of a
PwkScript's data tables ([Editing](#editing)); the developers' launcher
and the tutorial skip are built on it.

The layout is **confirmed** from the interpreter in `SLES_541.51` (table
below). The command names come from the executable's symbol table where
one exists. Where none exists, the name describes what the command calls
and is marked as such.

## Files

The scripts live in two places. `DAT/SEQ/` holds 19 `.SQB` files, the two
tables that name and feed them (`SQBFILENAME.TBB`, the script ids, and
`GLOBALMEMORY.TBB`, the global variables) and `INFORMATION.WPX`.
[`SEQ_DIR.md`](SEQ_DIR.md) lists each file and which root script starts
which screen. Of the 19 scripts, 15 are root scripts (ids 1–15),
`PINFOPOINT.SQB` is id 16, and three are never loaded: `A001.SQB`, a test
loop, and `CHECKCLUBEDIT.SQB` and `INFORMATION.SQB`, 2004 scripts for other
command sets ([what doesn't decode](#what-doesnt-decode)).

The 24 `.sqb` entries of `PSCCOMMON.PAC` (20), `PSCGAME.PAC` (2) and
`PSCPRACTICE.PAC` (2) are the PwkScript scripts (see
[`PARAM_DIR.md`](PARAM_DIR.md)). `PRELOAD/STATIONFILE.PAC` carries copies
of `psccommon.pac` and `pscgame.pac` as nested packs.

## Container

A script file is a `TBB1` container ([`TBB_FORMAT.md`](TBB_FORMAT.md)).
Its tables are `SQB1` scripts and, in PwkScript files, `SQT1` data tables:

```text
SQB1: {'SQB1', u32 data_offset = 0x10, u32 size, u32 0} + size bytes of commands
SQT1: {'SQT1', u32 data_offset = 0x20, u32 size, u32 element_size,
       u32 flag, u32 row_length, u32 rows, u32 0} + size bytes
```

- **Confirmed.** `CRsrcManager::LoadScript` (`0x1fd9c0`) PRS-expands the
  file if needed, takes table 0 (`TbbData::GetTableDataPtr`), checks the
  magic `SQB1` (`0x1fda5c`) and copies `data_offset + size` bytes.
  `CSeqController::Initialize` (`0x1ff780`) starts at table 0's data
  (`0x1ff89c`).
- **Confirmed.** `CSeqController::GetTable` (`0x2007f8`) returns table *n*
  of the script's container. The Param table commands read the element size
  at `+0xc` (1 = u8, 2 = s16, anything else = u32, `0x304f90`). `Table.Get2D`
  (`0x305008`) steps a row by `+0x14` elements, and `Table.Range`
  (`0x305b28`) loops over `+0x18` rows, so `+0x14` is the row length and
  `+0x18` the number of rows.
- **Empirical.** All 68 `SQT1` tables have `size = element_size ×
  row_length × rows`. `flag` is 1 in 57 and 0 in 11. What it does isn't
  traced.
- **Empirical.** Every PwkScript has exactly one `SQB1` table, table 0.

The `TBB1` header word at `+0xc` holds the file size in 11 of the 15 root
scripts. `RootMonthEndSeq`, `RootMonthStartSeq`, `RootYearEndSeq` and
`RootYearStartSeq` store 8 less than the file size, and the four files
dated 2004 (`A001`, `CHECKCLUBEDIT`, `INFORMATION`, `PINFOPOINT`) store 0
(**empirical**). `CHECKCLUBEDIT` and `PINFOPOINT` also count the end of
the file as one more table offset, which is why `tbb.py info` can't read
them. The game only reads the tables it asks for, so none of these
differences matter to it.

## Commands

**Confirmed** from `CSeqController::UpdateCommand` (`0x1ffa90`):

```text
command = {u32 table, u32 cmd} + argc × {u32 type, s32 value}
```

The controller looks `table` up in its command-info array (`+0x228`, 16-byte
`COMMAND_INFO` entries `{u32 *argc, fn *callback, u32 count, u32 0}`), calls
`callback[cmd]` and, if it returned 0, steps by `(argc[cmd] + 1) × 8`. The
callback's return value controls the loop:

| Return | Effect (`0x1ffb34`–`0x1ffbc8`) |
|---|---|
| 0 | next command, same frame |
| 1, 2 | stop for this frame and run the same command again next frame. `EndLoop` returns 2, so it idles forever |
| 3 | the script has ended (`End` returns 3; `Update` returns 1) |
| negative | error |

A command that jumps sets `+0x234`, and the next command is taken from
there instead.

### Arguments

**Confirmed** from `CSeqController::GetArgInt` (`0x1ffdd8`, jump table
`0x52f440`). Argument 0 is where a command writes its result
(`SetArgInt`, vtable `+0x28`, is called with `args[0]`).

| Type | Meaning | `dis` shows |
|---|---|---|
| 0 | literal value | `600` |
| 7 | literal value (same code as 0). The root scripts use it for module and resource ids | `k30` |
| 2 | controller word `+0x08 + 4 × value`, 50 words | `m2[i]` |
| 3 | controller word `+0xd0 + 4 × value`, 50 words | `m3[i]` |
| 4 | controller word `+0x198 + 4 × value`, 10 words | `m4[i]` |
| 5 | controller word `+0x1c0 + 4 × value`, 10 words; cleared by `Function`, and `m5[0]` is the return value | `m5[i]` |
| 6 | global memory record `value` (`CRsrcManager::GetGlobalMemory`, `0x1fdce8`), read only if the record's type is 0 | `g[i]` |
| 1, 8 | error (-1) | – |

`Initialize` clears the four memories (`0xc8`, `0xc8`, `0x28` and `0x28`
bytes). Scripts write `m3[0]` as a "don't care" result almost everywhere.

**Empirical** (all 41 scripts that decode): 5,277 arguments. Type 2 is never
used and type 5 only once. The highest indices used are `m3[49]`, `m4[5]`,
`m5[1]` and `g[21]`.

### Labels, jumps and calls

**Confirmed** from `CSeqController::ResolveLabel` (`0x1ffbf0`), run once by
`Initialize`:

- Base command 2 (`Command_Nop`) marks a **label** at the *next* command.
  Base command 3 (`Function`) marks a label at *itself*. The label id is
  argument 1, below 200 (`0x1ffcdc`). A repeated id is an error
  (`0x1ffd34`). Both kinds share one id space.
- **Jumps and branches** (`JumpIf*`, `BranchIf*`) take the value to test in
  argument 1 and the label in argument 2 (`CSeqController::JumpIf`,
  `0x2000d0`). Zero, not-zero, minus, not-minus, plus and not-plus are the
  six `eJUMPIF` tests (`0x52f4a0`). How `BranchIf` differs from `JumpIf` in
  effect isn't traced: it calls `JumpIf` and turns a result of 1 into 0
  (`0x2001f8`).
- **`Call`** takes the label in argument 1 and saves argument 0 as the
  return-value slot (`0x200630`). Calls don't nest: `Call` fails if a
  return address is already set. `Function` fails outside a call and clears
  `m5` (`0x2005a0`). `Return` jumps back and writes `m5[0]` to the saved
  slot (`0x2005d8`).

`sqb.py info` checks that every label is unique and below 200, and that
every literal jump or call target exists. In all 41 scripts, every one does
(202 labels).

## Command sets

**Confirmed.** A set is an array of five `COMMAND_INFO` entries, registered
with `ISeqManager::SetCommandTable` (vtable `+0x40`, count 5):

| Table | Root set `Seq_fc_euro::pCommandInfoTbl` `0x5668b0` (registered at `0x10e750`) | PwkScript set `0x552df0` (`Param::PwkScript::SetCommandTable`, `0x256e00`) |
|---|---|---|
| 0 | **Base**, 39 commands: argc `0x3a7720`, callbacks `0x3a77c0` (`Seq_fc_euro$pdwCmdParamNumBase` / `ppfnCommandCbBase`) | the same Base table |
| 1 | **Scene**, 7: `0x3a79c8` / `0x3a79e8`. All seven callbacks are `Seq::Command_Nop` | empty (count 2, no arrays) |
| 2 | **Window**, `WND$pdwCmdParamNumWindow` `0x34dee8` / `ppfnCommandCbWindow` `0x34def0`, count 44. The two arrays are 8 bytes apart and zero on disc, and `0x34df08` is the wild-card module id, so this is a placeholder, not a usable table | empty |
| 3 | empty | empty |
| 4 | **RootEvent**, 125: `FC_EURO_EVCOM$pdwCmdParamNumRootEvent` `0x34daf8` / `ppfnCommandCbRootEvent` `0x34dcf0` | **Param**, 30: `FC_EURO_PARAM$pdwCmdParamNumParam` `0x3a7860` / `ppfnCommandCbParam` `0x3a78d8` |

The argument counts are copied into `sqb.py`, so it doesn't need the
executable.

### Base (table 0)

Names are the `Seq::Command_*` symbols. Argument 0 is the result in every
row.

| Cmd | Name | argc | What it does |
|---|---|---|---|
| 0, 1 | `CreateSequenceController`, `DeleteSequenceController` | 2 | – |
| 2 | `Nop`, used as **Label** | 2 | marks label `arg1` (above) |
| 3 | `Function` | 2 | marks label `arg1`; see calls |
| 4, 6 | `Return` | 1 | – |
| 5 | `Call` | 2 | call label `arg1` |
| 7, 8 | `GetControllerMemory`, `SetControllerMemory` | 3, 4 | – |
| 9–14 | `JumpIfZero`, `NotZero`, `Minus`, `NotMinus`, `Plus`, `NotPlus` | 3 | test `arg1`, jump to label `arg2` |
| 15, 16 | `CheckController`, `FindController` | 2, 3 | – |
| 17 | `End` | 1 | returns 3 |
| 18 | `EndLoop` | 1 | returns 2 |
| 19 | `Sub` | 3 | `arg0 = arg1 − arg2` (`0x31895c`) |
| 20 | `Set` | 2 | `arg0 = arg1` |
| 21 | `SetIf` | 4 | if `arg1 == arg2`: `arg0 = arg3` (`0x318cf0`) |
| 22 | `SetIfRange` | 5 | if `arg1` is between `arg2` and `arg3` (either order): `arg0 = arg4` (`0x318e0c`) |
| 23 | `Select` | 5 | `arg0 = arg1 == arg2 ? arg3 : arg4` (`0x318f64`) |
| 24 | `SelectRange` | 6 | – |
| 25 | `Frame` | 2 | – |
| 26, 33, 34 | `Add`, `Multi`, `Div` | 3 | by name: `arg0 = arg1 op arg2` |
| 27–32 | `BranchIfZero` … `BranchIfNotPlus` | 3 | as the jumps |
| 35 | (no symbol, `0x304df0`), `sqb.py`: `Base35` | 1 | – |
| 36–38 | `Nop` | 4, 2, 2 | – |

The root scripts use 14 of these and the PwkScripts use 9 (17 different
commands in all), so 22 of the 39 appear in none of the 41 scripts
(**empirical**).

### RootEvent (root table 4)

123 of the 125 are used; only 32 and 33 aren't. Commands 16–93 and 109–124 have
symbols, and `sqb.py` shortens them (`ScheCallbackCommand_X` → `Sche.X`,
`PwkCallbackCommand_X` → `Pwk.X`, `fcEuroDummyCommand_X` → `Dummy.X`,
`fcEuroSndMng_X` → `Snd.X`, `EventCallbackCommand_X` → `Event.X`,
`BgmCallbackCommand_Play` → `Bgm.Play`, and the two texture callbacks):

| Cmds | Group |
|---|---|
| 16–45 | `Sche.*`: calendar and schedule (Initialize, YearStart … TurnEnd, MatchStart/Branch/End, VS mode, demo match) |
| 46 | `Bgm.Play`, `arg1` = track |
| 47–84 | `Pwk.*`: game data (create, read/free the save work file, new game, year and month start/end, game-over checks, the `Bring_*` callbacks) |
| 85–90, 113–117 | `Dummy.*`: skip checks, launcher and demo flags |
| 91–93 | `Snd.*`: sound setup and port |
| 109–112 | resident and edit-face textures |
| 118–124 | `Event.*`: run the event system at year/month/turn start and end and at menu end |

The 31 without a symbol are named in `sqb.py` after what they call. These
names are descriptive, not symbols:

| Cmd | `sqb.py` name | Calls (confirmed by address unless marked) |
|---|---|---|
| 0 | `Module.Start` | `fcEuroModule_Entry` after looking up module `arg1` (wild card aware), `0x10b198`. `arg2` is passed on (**empirical**: `PlayAcrobata` gets arguments 0–5 and 7–17, which aren't scene ids, [`GAME_FLOW.md`](GAME_FLOW.md#game-over)) |
| 1, 2 | `Module.Wait`, `Module.GetBranch` | `CFcEuro_ModuleController::Wait` / `GetBranch` for module `arg1` |
| 3, 4 | `Module.Activate`, `Module.Deactivate` | `SetActive(1)` (`0x10b500`), `SetActive(0)` (`0x10b588`) |
| 5, 6 | `Module.Delete`, `Module.Get` | `fcEuroModule_Delete`, `GetModule` |
| 7, 8 | `SeqSub.Create`, `SeqSub.Wait` | `new FC_EURO_EVCOM::CFcEuro_SeqSub`; `Wait` + `GetBranch`. **Empirical**: `arg1` is an `SQBFILENAME` id, the root script run as a sub-sequence (12 `RootLauncherSeq` from the main script, 13 `RootEventSeq` 21 times) |
| 9 | `Root9` | a vtable `+0x40` call on the object in `arg1`. It always follows `SeqSub.Wait` on the same handle, so it probably deletes the sub-sequence (**empirical**) |
| 10–12 | `FileRsrc.Entry`, `.Get`, `.Delete` | `fcEuroRsrc_EntryResource` / `GetResource` / `DeleteResource` of file resource `arg1` |
| 13 | `Root13` | `0x10aea8`, sets `arg0` to 0 or 1. `RootEventSeq` skips the Event module when it is non-zero (**empirical**; [`GAME_FLOW.md`](GAME_FLOW.md#event-timings)) |
| 14 | `SetGameMode` | `fcEuroRootTask_SetGameMode` |
| 15 | `WaitFrames` | counts `arg1` frames down in `0x34dadc`, returning 2 until it reaches 0 |
| 94–96 | `MsgRsrc.Entry`, `.SetupGlobal`, `.Delete` | message resources; 95 calls `fcEuroRootTask_SetupGlobalMessageCategory` |
| 97 | `ResetFontSystem` | `etc::ResetFontSystem` |
| 98, 99 | `PlayerList.Effective98/99` | `CStationaryPlayerListManager::SetEffective` (which is on and which off isn't traced) |
| 100, 101 | `TutorialHelp.Effective100/101` | `CTutorialHelpManager::SetEffective` |
| 102, 103 | `TopBar102/103` | `WP::GetTopBarTask`, `GetKeyHelpTask` |
| 104 | `TopBar.SetModeType` | `CTopBar::SetModeType` |
| 105 | `Bg.ChangeNowLoading` | `SimRoot_FunctionNowLoadingON`, then `CBackgroundManager::change` to background 13 |
| 106 | `Bg.WaitNowLoadingOff` | waits for `isChangeEnd`, then `NowLoadingOFF` |
| 107 | `Bg.Change18` | `CBackgroundManager::change` to background 18 and wait |
| 108 | `Bg.Rollback` | `CBackgroundManager::rollback` and wait |

`sqb.py dis` notes the module name after every `Module.*` command and
the script name after `SeqSub.Create`. For example, the start of
`RootMainSeq.sqb` is the boot sequence:

```text
  01f0  4:0   Module.Start                 m3[0], k30, 0  ; module SelectVideoMode
  0240  4:0   Module.Start                 m3[0], k29, 0  ; module SelectLanguage
  0320  4:0   Module.Start                 m3[0], k65, 0  ; module BootCheck
  0388  4:0   Module.Start                 m3[0], k44, 0  ; module Logo
  0458  4:0   Module.Start                 m3[0], k45, 0  ; module Title
```

### Param (PwkScript table 4)

None of the 30 have a symbol. `sqb.py` names them after what they call
(**confirmed** from each callback, array `0x3a78d8`); 17 and 18 are
numbered:

| Cmd | `sqb.py` name | argc | What it does |
|---|---|---|---|
| 0 | `Table.Get` | 3 | `arg0` = element `arg2` of `SQT1` table `arg1` (`GetTable`, `0x304f10`) |
| 1 | `Table.Get2D` | 4 | `arg0` = row `arg2`, element `arg3` of table `arg1` (`0x305008`) |
| 2 | `Pinfo.GetCore` | 2 | member `arg1` of the player's database record (`PlPinfo +0x198`, structure `PlCoreInfo`) (`0x305130`) |
| 3, 4 | `Pinfo.Get`, `Pinfo.Set` | 2, 3 | member `arg1` of the player's `PlPinfo`; `Set` writes `arg2` (`0x3051f8`, `0x3052b8`) |
| 5, 6 | `Pinfo.GetAbil`, `Pinfo.SetAbil` | 3, 4 | member `arg2` (0 `exp`, 1 `nowlimexp`, 2 `limlimexp`) of ability `arg1` (`PlPinfo +0xa + 6 × arg1`); `SetAbil` writes `arg3`. `GetAbil` passes a value with the ability's `limlimexp` below 100 through `plMisc_AbilLv2Exp` first (`0x3053a0`, `0x3054d0`) |
| 7, 8 | `Min`, `Max` | 3 | `arg0` = the smaller / larger of `arg1` and `arg2` (`0x3055f0`, `0x305690`) |
| 9, 10 | `AbilExp2Lv`, `AbilLv2Exp` | 2, 3 | `plMisc_AbilExp2Lv` / `plMisc_AbilLv2Exp` |
| 11, 12 | `Edit.GetTotal`, `Edit.SetTotal` | 2, 3 | `PwkEditTask::GetValTotalTree` / `SetValTotalTree`: a value of the save work by path number (below) |
| 13 | `Rand` | 2 | `fcEuroRand_Get0toI` |
| 14 | `RunScript` | 3 | `PwkScript::RunScript`: another script |
| 15 | `Table.Range` | 3 | table `arg1` is rows of `{low, high, value}`: `arg0` = the value of the first row with low ≤ `arg2` ≤ high, else 0 (`0x305b28`) |
| 16 | `Table.Range2D` | 4 | table `arg1`: rows 0 and 1 hold each column's low and high, columns 0 and 1 each row's; `arg0` = the cell whose row range holds `arg2` and column range `arg3`. The code (`0x305d00`) makes both range tests; the layout is read from the tables of the 6 scripts that use it (**empirical**), none of which the game runs |
| 17, 18 | `Table.Rand17`, `Table.Rand18` | 3, 4 | read `SQT1` tables and `fcEuroRand_Get0toI` |
| 19, 20 | `Pinfo.Apos2Pos`, `Pinfo.Apos2Epos` | 1 | `plMisc_Apos2Pos` / `Apos2Epos` on the player's position |
| 21 | `Pinfo.Apos` | 1 | the player's position, `PlPinfo +4` (`0x306668`) |
| 22 | `Minfo.GetCore` | 2 | member `arg1` of the manager's `PlMbase` (`PlMinfo +4`), but read with the player structure `PlCoreInfo` (`0x3066d0`). Member 2, the only one used, is `rank` at `+0x18` in both |
| 23, 24 | `Minfo.Get`, `Minfo.Set` | 2, 3 | member `arg1` of the manager's `PlMinfo` (`0x306798`, `0x306858`) |
| 25 | `Minfo.Abil` | 2 | manager ability `arg1` (0–47), `PlMinfo +0x6a + arg1` (`0x306940`) |
| 26 | `Sinfo.GetCore` | 2 | member `arg1` of the scout's `PlSbase` (`PlSinfo +4`) (`0x3069f0`) |
| 27, 28 | `Sinfo.Get`, `Sinfo.Set` | 2, 3 | member `arg1` of the scout's `PlSinfo` (`0x306ab8`, `0x306b78`) |
| 29 | `Sinfo.Abil` | 2 | scout value `arg1` (0–47 of the 49 at `PlSbase +0x29`), `PlSinfo +0x2d + arg1` (`0x306c60`) |

The PwkScripts use 20 of the 30 (**empirical**). Commands 4, 12, 17–19, 21,
23, 24, 27 and 28 appear in none of them.

**Confirmed.** The Get and Set commands fill a `pwEdIdAdr` block {base,
structure, member, ...} for `PwkEditTask::GetValIdAdr` / `SetValIdAdr`
(`0x23bf30` / `0x23bfd0`). That looks the structure up in the developers'
field table (structure array `0x391d00`, 12-byte entries {count, name,
members}, see [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#the-developers-field-names))
and calls the member's own getter or setter. So a script's field number
is the member's place in its structure: `PlCoreInfo` member 2 is `rank`,
`PlPinfo` member 2 is `age`. `sqb.py dis` names them, and names the
manager and scout abilities after `pbdata.py`. Arrays read element 0.

**Confirmed.** `Edit.GetTotal`'s number picks a path from the table at
`0x3927e0` (64 bytes each: up to 16 member numbers, −1 ending). The first
number picks one of 11 save work blocks (`0x3927c8`: `PwkGeneric`,
`PwkTeam`, `PwkOteam`, `PwkLeague`, `PwkTown`, `PwkRecord`, `PwkSche`,
`PwkOption`, `PwkMail`, `PwkCheat`, `PwkNoSave`), and the rest walk
members from there. Path 1 is `PwkGeneric.today.year`, for example. The
only path a script uses, 202, is `PwkTeam.practice._autooff`; path 203
next to it is the club's popularity rank `PwkTeam.popwork.poprank`, which
fits the scripts that use it better. Those scripts are never run, so the
difference never shows.

**Confirmed.** `Param::PwkScript::RunScript` (`0x256e60`) is how the game
runs these scripts. It sets the command table, creates a sequence for the
script, and writes the caller's 11 argument words to global memory
`g[14]`–`g[24]` (`SetArgInt` with type 6, index `0xe + i`, `0x256ef0`). It
then sets the player, manager and scout records, runs the script, and reads
the result from `g[13]` (`0x256f94`).

## Global memory (`GLOBALMEMORY.TBB`)

**Confirmed.** `etc::GetGlobalMemoryInfo` (`0x14a488`) uses table 0 as
`size >> 4` records of 16 bytes: `{u32 type, s32 value, s32 min, s32 max}`.
`GetGlobalMemory`/`SetGlobalMemory` (`0x1fdce8`/`0x1fdd38`) copy whole
records. Argument type 6 reads `value` when `type` is 0.

**Empirical.** All 25 records have type 0. `g[0]` and `g[7]` start at 2004
(the first season; `g[7]` has max 2104). `g[1]` is 7 (1–31): `A001.SQB`
adds 1 to it and wraps 31 back to 1, which fits a day of the month. `g[5]`
0 (0–12) and `g[6]` 7 (0–31) may be a month and a day (not checked).
`g[13]` is a PwkScript's result and `g[14]`–`g[24]` its arguments
(**confirmed**, `RunScript` above; `PinfoPoint` reads `g[14]`–`g[17]` and
writes `g[13]`). Of the 41 scripts, only `A001` uses a record outside
`g[13]`–`g[21]` (it uses `g[1]`). Run
`python SRC/sqb.py globals DAT/SEQ/GLOBALMEMORY.TBB` to list them.

## What the PwkScripts compute

### Which scripts run

**Confirmed.** A caller fills a `PwkScriptArg` block {set, script, 11
arguments, player, manager, scout} and calls `RunScript` (`0x256e60`).
Set 1 is `psccommon.pac` (the pack list at `0x35c908` gives it number 1
and `pscgame.pac` 2), and script *n* of set 1 is `PSCCOMMON.PAC` entry
*n* − 1. `RunScript` has three callers in the whole game: the
`RunScript` command itself (`0x305adc`), the Inoue test module
(`TESTPRG.REL 0x1e20`, script 3, `OtherScriptCallSample`), and one
wrapper, `0x284a20`, which only the detail screens call:

| Script | Entry | Run by | For |
|---|---|---|---|
| 4 | `sensyu_syousai_seicyoMS` | `CDetailManager::ConvertPlayer_Comment` (`0x285ed0`) | a player's growth comment |
| 5 | `sensyu_syousai_nouryokuMS` | `Detail_GetAbilLevel` (`0x284b88`) | a player's ability comment |
| 15, 19 | `manager_…`, `youth_…` | `ConvertManager` (`0x2876a0`; `0x2875a0`–`0x2875b8` pick 19 on the youth manager's page, 15 otherwise) | a manager's comment |
| 16, 17, 18 | `assistant_…`, `GK_…`, `physical_…` | `ConvertCoach` (`0x287bf8`; `0x287af0`–`0x287b04` pick by job) | a coach's comment |
| 20 | `scout_syousai_nouryokuMS` | `ConvertScout` (`0x288250`) | a scout's comment |

No other code runs scripts 1, 2 and 6–14 (`PinfoPoint`, `PinfoInit`,
`seasonticket`, the spectator scripts and the five `Plpop*` scripts),
and no overlay imports `RunScript` except `TESTPRG.REL`. The game
computes those values in C (for example `pwkTeam_ChangePop_*`,
`0x268f20`–`0x269430`), so **editing those scripts changes nothing in
the game**. They look unfinished: `seasonticket` and the five `Plpop*`
scripts are the same 2,592 bytes, and `spectator` and `spectatorHome`
the same 2,256 (**empirical**). `PSCGAME.PAC` and `PSCPRACTICE.PAC` (set
2 and the practice copy) are never run either.

### The detail-screen comments

**Confirmed.** Each comment script returns a message number. The detail
screen draws it from the message category of its page type
(`GetMsgCategoryfromType` `0x283320`: player pages `+0x2fc`, manager and
coach pages `+0x300`, scout pages `+0x304`). The texts match categories
200, 201 and 202 (**empirical**; `python SRC/mbb.py dump
DAT/MESSAGE/MES.PAC --cat 201`).

**Players.** The player page shows two comment lines
(`ConvertPlayer_Comment`, `0x285cd8`):

- Line 1, ability (script 5): the 64 ability levels weighted by the
  player's position (`Apos2Epos`, 9 position kinds), summed and divided
  by 17. Each column of the weight table (table 1, 64 rows of 9, weights
  0–2) adds up to 17, so this is a weighted average. `Detail_GetAbilLevel`
  (`0x284ac8`) turns it into a level 0–7 with the thresholds 20, 30, 40,
  50, 60, 70, 80, 100 at `0x5575a8` (the first one it doesn't exceed), and
  the line is category 200 message 140 + level: "Still lacks ability",
  "Needs to work harder", "Has average ability", "Has good ability", "Has
  world class potential", "Is world class", "One of the best players in
  the world", "Is a football icon".
- Line 2, growth (script 4): table 1 (16 rows of 25) at row `sgrowtype`
  (`PlCoreInfo +0x4b`), column age − 16, which is 200 + 10 ×
  `sgrowtype` + (age − 16) / 3: category 200 messages 200–358, such as
  "Improving greatly." or "Reaching the end of his career."

In one case the first line is message 120 or 121 instead ("Transfer to
… finalized.", "Loan to … finalized.", `0x285e30`–`0x285e4c`); what
selects that branch isn't traced. And when one of `CDetailManager`'s
`DETAILFLAG` bytes is set and a fixed message exists for the player
(`CDetailConstMessage::ExistConstMessage`), that message replaces both
lines (`0x285e68`–`0x285eac`); which players have one isn't traced. The
flag bytes come from `0SYSTEM/DETAILFLAG.TBB`
([`0SYSTEM_DIR.md`](0SYSTEM_DIR.md#detailflagtbb)).

**Staff.** The six staff scripts share one pattern: take the best of a
few ability groups (each group one ability or an average), then

```text
row     = 4 × group + band(best)      band: 0–49 → 0, 50–69 → 1, 70–89 → 2, 90–100 → 3 (table 1)
message = table 2 [row] [rank]        rank from Minfo.GetCore 2 / Sinfo.GetCore 3; 16 columns
```

Table 2 holds base + 6 × row + rank / 3 for ranks 0–15, so the rank picks
one of six reputations ("Virtually unheard of", "Promising new", "Well
known home-grown", "World class", "Leading world class",
"World-renowned"), and bands 0 and 1 both say "good", 2 "very good" and 3
"outstanding". The groups, in order, with the abilities named as in
`pbdata.py`:

| Script | Category 201/202 messages | Groups (row 4 × n) |
|---|---|---|
| manager (15) | 201:20–187 | 0 formations (average of the 8 system abilities 31–38), 1 tactics (average of 39–44), 2 attack-minded (45 attack patterns), 3 teamwork (46), 4 set pieces (47), 5 motivation (0 motivation care), 6 health management (1 physical care) |
| assistant (16) | 201:200–271 | 0 forwards (27 FW), 1 midfield (average of 25 DM and 26 OM), 2 defence (24 DF) |
| GK coach (17) | 201:280–327 | 0 shot-stopper (16 saving), 1 mobility (17 rushing out) |
| physical coach (18) | 201:330–377 | 0 physical trainer (20 physical), 1 health management (1 physical care) |
| youth manager (19) | 201:380–571 | 8 groups: formations, tactics, teamwork, physical training, goalkeeping, defence, midfield, forwards |
| scout (20) | 202:0–167 | 0 club negotiation (value 4), 1 player negotiation (5), 2 transfer information (7 search: professionals), 3 youth (8 search: youth), 4 "good at his job" (average of the 13 position searches 12–24), 5 managers (25), 6 coaches (average of 26–29) |

On a tie the first group wins. The scout's values are numbered as the
scout editor numbers them, 4–48 for the 45 named abilities. Checked in
game, before this was traced: S. Daerden and L. Lynch's comments call
them an "outstanding forwards coach" and a "very good defence coach"
(see [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#manager-coach-and-scout-bars)).

These scripts can be edited and tested in game: the thresholds in table
1, the reputation and message numbers in table 2 (`sqb.py settable`), or
a group's abilities (with `setcmd` or a hex edit of a literal).

**Tested in PCSX2** (Nexxus's report): with every cell of `seicyoMS` table 1
set to 207 and every cell of `manager_syousai_nouryokuMS` table 2 set to
186 (`settable`, in `PSCCOMMON.PAC` and its `STATIONFILE.PAC` copy),
every player's second comment line read "Reaching the end of his
career." and the manager's comment read "A leading world class manager
with unsurpassed health management skills." So these scripts are read
from the disc and an edit to them shows in game.

```bash
python SRC/sqb.py dis    "DAT/PARAM/PSCCOMMON.PAC#PscCommon_manager_syousai_nouryokuMS.sqb"
python SRC/sqb.py tables "DAT/PARAM/PSCCOMMON.PAC#PscCommon_manager_syousai_nouryokuMS.sqb"
python SRC/mbb.py dump   DAT/MESSAGE/MES.PAC --cat 201
```

### The scripts that never run

What they would compute is **empirical**, from the listings. `PinfoPoint`
adds table 1 [rank] to table 2 [`mgrowtype`] [age − 16]. `PinfoInit` sets
each ability's three experience values from the growth types, the age and
random numbers. `seasonticket`, the `Plpop*` copies and `spectator`
combine their arguments (`g[14]`–`g[21]`) with year and money tables and a
random 95–105 %, and the first six scale the result by `Table.Range2D`
over the first argument and path 202. `SpectatorDistribution` splits a
crowd by range tables.

## What doesn't decode

`sqb.py info` reports two `!!` lines. Both are dated 2004, and neither is
listed in `SQBFILENAME.TBB` or named in the code:

- `INFORMATION.SQB` uses table 2 (Window) commands such as `2:43`, inside
  the Window table's count of 44. That table is only a placeholder in the
  retail executable, so this script can't run there.
- `CHECKCLUBEDIT.SQB` uses table 3 and a table 4 whose argument counts
  differ from RootEvent (`4:0` takes 2 arguments, not 3). It matches neither
  set. The `CheckClubEdit` module (7) in `CEDITPRG.REL` doesn't load it by
  name.

## Counts

`python SRC/sqb.py info DAT/SEQ DAT/PARAM`:

| | Scripts | Commands | Labels |
|---|---|---|---|
| root set | 16 (15 `Root*Seq`, `A001`) | 1,324 | 135 |
| PwkScript set | 25 (24 pack entries, `SEQ/PINFOPOINT.SQB`) | 982 | 67 |
| neither | 2 | – | – |

A third set runs the 540 combination scripts in `GAME/COMBINATION2.CSB`
(PRS blocks of an `etc::PackData`; `GAMEPRG.REL` builds the set at
`0x29fc90`): the Base table and a table 4 of 29 commands, `Combi0`–`Combi28`
(argument counts at `GAMEPRG.REL 0x274790`, no symbols). See
[`BPB_FORMAT.md`](BPB_FORMAT.md#combination2cbb-and-csb).
`python SRC/sqb.py info DAT/GAME/COMBINATION2.CSB` decodes 539 of them.
`sqb.py` prefers a set that decodes with no argument or label problems,
and falls back to the first that decodes at all.

On the Japanese release the same 41 scripts decode with the same counts,
except `RootYearStartSeq`, which has 128 commands (136 in the PAL
release); see [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md).

The 25 PwkScript files hold 68 `SQT1` tables. Every one of the 41 scripts
that decodes ends exactly at the end of its table. Every argument has a
valid type and index, and every label is defined once. `A001` uses only
Base commands, so it decodes under both sets. `info` reports it under the
root set, which is tried first.

## Skipping the tutorial (the opening playoffs)

A new career starts with a scripted promotion playoff, with cutscenes:
the club's way into the league (the game has no third division; Nexxus's
report). `RootClubEditSeq.sqb` runs it after club creation and the first
save, behind a developer switch:

```text
  0868  4:88  Dummy.CheckFirstMatchSkip    m3[1]
  0878  0:28  BranchIfNotZero              m3[0], m3[1], L9
  08b0  ...   (L2) Sche.InitializeFirstCheck, YearStart, MonthStart, then the
              turn and match loop (RootEventSeq, RootMatchSeq) until
              Sche.FirstCheck: won -> L8 (MonthEnd, YearEnd, Finalize) -> L9;
              lost -> L6 (cutscene 7, Finalize) and the script ends with m4[2] = 1
  0d18  4:73  Pwk.PromotionEnd             m3[0]       (L9; then the save)
```

**Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `0x108d20` | `fcEuroDummyCommand_CheckFirstMatchSkip` (command 88) | writes 1 when the word at `0x34d430` is 1, else 0. It is 0 on the disc |
| `0x108d98` | `fcEuroDummyCommand_CheckClubEditSkip` (command 89) | when the word at `0x34d434` is 1: `pwkLg_Init(0)`, `ScheCallback_ProcPromotion`, and writes 1; else writes 0. It is 0 on the disc |
| `0x1131c8` | `ScheCallback_ProcPromotion` | enters the club in last season's records of its competitions (`pwkRec_SetPastRecordLastTeamOne`). Called only by command 89 and by `Sche.FirstCheck` (`0x114174`) after the playoffs |
| `0x1114c0` | `Pwk.PromotionEnd` (command 73) | `pwkOteam_InitNonresident` and `pwkRec_Promote` only, not the club's own promotion |

Command 89 is also used by `RootMainSeq.sqb` at `0x6d8` (non-zero skips
club creation) and by `RootYearStartSeq.sqb` at `0x30` (non-zero skips
the year start). So setting `0x34d430` alone would skip the playoffs
without promoting the club, and setting `0x34d434` alone would also skip
club creation and every year start.

**The patch.** `python SRC/patch_disc.py patch <disc> <out> ...
--skip-tutorial` writes it, on a whole disc image. It sets the
developers' flag, keeps club creation and the year starts, and rewrites
the playoff section of `RootClubEditSeq.sqb` (dead code once the flag is
set) to run the won route's schedule steps without the playoff turns:

| File | Offset | Retail | Skip |
|---|---|---|---|
| `SLES_541.51` (file offset `0x24e434`) | `0x34d434` | 0 | 1 |
| `ROOTMAINSEQ.SQB` | `0x6d8` | `4:89` | `4:88`, which writes 0: club creation stays |
| `ROOTYEARSTARTSEQ.SQB` | `0x30` | `4:89` | `4:88`: year starts stay |
| `ROOTCLUBEDITSEQ.SQB` | `0x868` | `Dummy.CheckFirstMatchSkip` | unchanged: it writes 0, so the script enters `L2` |
| – | `0x8b0` | `TutorialHelp.Effective100` | `Sche.InitializeFirstCheck` |
| – | `0x8c0` | `Sche.InitializeFirstCheck` | `Sche.YearStart` |
| – | `0x8d0` | `Sche.YearStart` | `Sche.MonthStart` |
| – | `0x8e0` | `Sche.MonthStart` | `Dummy.CheckClubEditSkip`: `pwkLg_Init(0)` and `ScheCallback_ProcPromotion`, which `Sche.FirstCheck` (`0x114174`) runs after a won playoff |
| – | `0x8f0` | `Label L3` | `Call L8`: `Sche.MonthEnd`, `Sche.YearEnd`, `Sche.Finalize`, then `L9` |
| – | `0xba8` | `BranchIfZero … L3` (turn loop) | jumps to `L8`, as `L3` no longer exists; never reached |

That is the won route's order: initialise, year and month start,
promotion, month end, year end, finalise. The script has no other
`Call`, so the one that never returns can't block another (calls don't
nest). `sqb.set_commands` makes the script edits and checks the labels
once at the end. `pwkLg_Init(0)` names league 0 (England); its
argument is set in the call's delay slot (`0x108dc4`, `move $a0,
$zero`), and `--skip-nation` writes another league there (England 0,
France 1, Germany 2, Italy 3, Spain 4, the Netherlands 5), for a club
created in that nation. A smaller league makes a quicker season test.

`Sche.YearEnd` (`0x113668`) has to run as a script command: it works
over several frames and partly in an overlay (the first call creates
the `ClubRank` singleton and runs `CScheEuro::updateYearEnd`; later
calls run `ClubRank::UpdateYearEnd` until it reports done, then
`0x113428`, free the ranking, `jmSche_CheckLeagueBottom`,
`pwkTeam_YearEndCheck` and `pwkTeam_ChangePop_Year`).

**Tested in PCSX2** (England): club creation ran as usual, the playoffs
were skipped, and the career started in 2006–07, Week 1 Mid-Week July.
All Clubs Ranking had real ranks (Real Madrid 1, Juventus 2, Chelsea 3,
AC Milan 4, Bayern 5), and Real Madrid's detail screen showed world
ranking 1. The club started with £3,350,000, so the year end also
settles the playoff season's money. At the first Sponsor screen the
sponsors were normal: a £2.2 million main sponsor and the usual
sub-sponsors, where a normal career gets sponsors around £2.5 million
(Nexxus's report).

### The first version

The first version of the skip changed `RootClubEditSeq.sqb` `0x868` to
`4:89` instead, which promotes the club and branches straight to `L9`,
as the developers' switch does. The playoffs' year and month steps then
never ran, and three things came out wrong (tested in PCSX2): the
playoff-period sponsors stayed ([below](#why-the-playoff-sponsors-stayed)),
the supplier stayed Doclla because the club's status stayed 0
([below](#the-supplier-and-the-clubs-status)), and the club-rank year end
never ran (All Clubs Ranking listed every club as 65536, and the club
started with £1,785,000 instead of £3,350,000). It worked around the
first two with 6 bytes at `0x3994ac` + `0x14`·*n* and 9 words at
`0x108dac`. The second version needs neither, and `patch_disc.py` undoes
both on an image that has them: an old skip disc re-patched comes out
byte for byte the same as a fresh one.

### Why the playoff sponsors stayed

The club's sponsors are 14 slots of `0x14` bytes at `+0x11cc4` in pwork
task 1: slot 0 is the main sponsor, slots 1–12 the sub-sponsors, slot 13
the supplier. **Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `0x257200` | (called by `pwkSponsor_Initialize`, from `PwkCallbackCommand_NewGame` `0x110abc`) | copies 6 records of `0x14` bytes from the table at `0x3994a8` into the slots. Byte `+6` of a record picks the slot: `0xff` main, `0xfe` next free sub-slot, `0xfc` supplier |
| `0x113608` | `ScheCallbackCommand_YearStart` (`Sche.YearStart`, command 18) | calls `pwkSponsor_UpdateStatus` |
| `SIMPRG.REL 0x16af80` | `pwkSponsor_UpdateStatus` | adds 1 to every slot's `+4` (years served) |
| `SIMPRG.REL 0x16b580` | `pwkSponsor_UpdateStatus` | then clears every slot whose `+5` (contract length) is less than `+4` |
| `SIMPRG.REL 0x16b878` | (signs an offer) | a new contract starts at `+4` = 1, with the offer's length in `+5` |

The table at `0x3994a8` (sponsor ids are message ids of category 10000):

| Record | Sponsor | Slot | Years served | Length |
|---|---|---|---|---|
| 0 | 193 Fostymisty | main | 0 | 1 |
| 1–4 | 184, 199, 187, 198 | sub | 0 | 1 |
| 5 | 212 Doclla | supplier | 0 | 2 |

The playoff route runs `Sche.YearStart` twice before the first Sponsor
screen: once in `RootClubEditSeq.sqb` (`0x8d0`) and once for the season
(`RootMainSeq.sqb` `0xc70`). That takes the main and sub-sponsors to 2
years served against a length of 1, so they end. A route that skips the
first leaves them at 1, and they stay. Only `0x257200` reads the table.
TV contracts aren't affected: `pwkTv_UpdateStatus` (`SIMPRG.REL
0x164598`) does nothing while `pwkGen_Keika` (the year minus 2006) is 0
or less.

**Tested in PCSX2:** a disc that also started Doclla two years in ended
its contract at the season's year start, and the Sponsor screen showed
Doclla again: the game signed it anew, so the supplier is chosen, not
left over. The Sponsor module's setup (`SIMPRG.REL 0xc49c0`) signs an
offer by itself when `pwkGen_Keika` is 0 or less (`0xc49e0`–`0xc49f0`).
**Nexxus's report:** in a normal career Egamucho is the supplier at the
first Sponsor screen. (EVENT 338, timing 16 in season 2, has Jane say
the supplier contract "ends soon", and the manual says other suppliers
become available after the first year; neither contradicts this.)

### The supplier and the club's status

A sponsor qualifies by conditions in its record. The sponsor database is a
table of `0x48`-byte records at `SIMPRG.REL 0x23d978`, indexed by sponsor
id 1–212 (`plSponsor_GetDb`, `0x160dc0`, rejects any other id;
[`ECONOMY.md`](ECONOMY.md#sponsors)). Ids 206–212 have kind 3 at `+4`,
the suppliers. **Confirmed** from the code:

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x169818` | (candidate filter) | a condition is `{u8 kind, u16 threshold, u16 argument}` at `+0x1c`/`+0x1e`/`+0x20` (a second at `+0x22`, more from `+0x28`). The kind picks a function from the table at `0x1da458`; it writes a value to `0x2494a0`, and the condition holds when value ≥ threshold (≤ for kinds `0x11`, `0x1a`, `0x1b`). The supplier list (second argument 1) takes only kinds `0x17` and up |
| `SIMPRG.REL 0x161c28` | (kind `0x18`) | the value is `pwkTeam_Status()` |
| `SIMPRG.REL 0x162090` | (kinds `0x16`, `0x17`) | the value is 1: always holds |
| `0x26e2f0` | `pwkTeam_Status` | the club's status, u16 at `+0x1126a` in pwork task 1 ([`SAVE_FORMAT.md`](SAVE_FORMAT.md)) |
| `0x26dbb8` | `pwkTeam_StatusChange` | adds to the status, capped by the status rank (`+0x11264`, table at `0x555150`) |
| `0x26e2a0` | `pwkTeam_YearEndCheck` (from `Sche.YearEnd`) | raises the status rank on a division change, then adds 500 (`0x26e2c4`: 500.0 to `0x26dd18`, which calls `pwkTeam_StatusChange`) |

Egamucho (211) has condition kind `0x18`, threshold 500: status ≥ 500.
Doclla (212) has kind `0x17`, which always holds, so it is the fallback.
Both are tier 6 (`+8`) with no fee.

**Tested in PCSX2** (England, status read over PINE): with the original
disc, status was 0 through the playoffs (dated June 2005) and became 500
at their end, just before the date moved to July 2006: that is the
playoffs' `Sche.YearEnd` (`RootClubEditSeq` `L8`). At the first Sponsor
screen: status 500, status rank 7, supplier Egamucho.

## The developer launcher

**Confirmed** from the code: `Dummy.CheckLauncher` (`0x109270`) always
writes 1 to its argument 0. `RootMainSeq.sqb` runs it at `0x88` and at
`0x98` branches past the launcher when the value is non-zero:

```text
  0088  4:113 Dummy.CheckLauncher          m3[1]
  0098  0:28  BranchIfNotZero              m3[0], m3[1], L0
  00d0  4:7   SeqSub.Create                m3[2], k12  ; RootLauncherSeq.sqb
```

So in the retail game the launcher never runs. `RootLauncherSeq.sqb`
(script 12) loads file resource 7, which is `testprg.rel` in the overlay
table ([`SNR2_FORMAT.md`](SNR2_FORMAT.md#which-overlay-the-game-loads)),
and starts module 69 (Launcher). What happens next depends on the
launcher's result *n* (`Module.GetBranch`):

| *n* | Label | Effect |
|---|---|---|
| 1, 101 | `L1` | leave the launcher |
| 2–100 | `L2` | read the player database, make a new game (`Pwk.NewGame`, `ClubEditEnd`), start SimRoot, then test module `71 + n − 2` |
| 102 and up | `L3` | make a new game, then start module `71 + n − 2` on its own |

After each test module, the script goes back to the launcher. Once the
launcher is left, the main script continues with the normal boot at `L0`.

`patch_disc.py patch <in.iso> <out.iso> --launcher` writes it to a disc
(also a box in the editor's Build disc dialog); by hand it is
`setcmd ... 0x98 0:27` (`BranchIfZero`), which changes 1 byte and sends the
boot into the launcher. The launcher and the tutorial skip are the
`test-tools` group of the LMASTER Mod's switches, which no edition
includes ([`LMASTER_MOD.md`](LMASTER_MOD.md)).

**Tested in PCSX2** (the 1-byte patch written with `patch_disc.py`): the
game boots into a developer menu instead of the video-mode screen. It has
two tabs, `simprg` and `gameprg`.

The `simprg` tab lists MAIN GAME START and then 59 entries, 10 to a page.
Entry *i* after MAIN GAME START is module `70 + i`. That is the launcher
script's `L2` path (result *n* = *i* + 1, module `71 + n − 2`). The
screenshots and the module tables in
[`SNR2_FORMAT.md`](SNR2_FORMAT.md#which-overlay-the-game-loads) agree
wherever both name a module: 89 SugioTest, 93 SeasonEndTest, 104
CharacterViewer, 107 AcrobataViewer, 113 CseViewer, 124 Goods, 125 Hdd,
126 HddUtil, 127 BootCheck, 128 UniformViewer and 129 TalkCheck. The
overlays also match: 85, 87, 88 and 91 are in `CEDITPRG` (club edit),
and 105 and 115 in `YRSTPRG` (contracts, player edit).

| Modules | Entries |
|---|---|
| 71–79 | BPINFO CHECK, 3D TEST, MODEL VIEWER, CSE TEST, BG CONTROL, INOUE TEST, SAKAUE TEST, SATO TEST, SIDE MENU |
| 80–89 | IWASAKI TEST, SPANVERSE TEST, EMBLEM EDIT TEST, PERSONAL AFFAIRS, YAMAZAKI TEST, CLUB EDIT MENU, UNIFORM EDIT, EMBLEM EDIT, FLAG EDIT, SUGIO TEST |
| 90–99 | TOUMURA TEST, INITIAL PERSONNEL AFFAIRS, Talk, SEASON END, MONTH END, MAIL, MATCH RESULT, SCHEDULE, SCOUTING MENU, PERSONNEL AFFAIRS MENU |
| 100–109 | NEWS, SPRITE TEST, TACTICS, TRAINING, CHARACTER VIEWER, PLAYER CONTRACT, NEWS VIEWER, ACROBATA VIEWER, MEMORYCARD UTILITY, MAIL VIEWER |
| 110–119 | GAME INCOME, SELECT UNIFORM, SPONSOR, CSE TEST 2, HAYASI TEST, PLAYER EDIT, BG LIGHT TEST, TICKET SET TEST, TICKET SET, MANA PLAN TEST |
| 120–129 | MANA PLAN, TV SELECT, ARRAY BLOCK TEST, COLOR TEST, GOODS, HDD INSTALL, HDD UTIL(FORMATER), BOOT CHECK, Uniform Viewer, Talk Check |

The `gameprg` tab lists MAIN GAME START, STADIUM VIEWER MK2, GAME and BC
TEST. This fits the script's other branch, though it isn't confirmed from
the launcher's code. Result 101 leaves like 1 does. Results 102–104 take
the `L3` path, which loads file resource 1 (`gameprg.rel`) and starts
modules 171 StadiumViewer, 172 Game and 173 (`ShimizuTest` in the setup
function's name, "BC TEST" in the menu).

`sqb.py` uses these names for modules 71–129 and 171–173.

**Tested in PCSX2**, every entry, in module order. "Hangs" means a black
screen that doesn't respond, which is probably a crash. "Menu test" means
the real game screen, opened on its own with the launcher's new game.

| Module | Entry | What happened |
|---|---|---|
| – | MAIN GAME START | starts the normal game |
| 71 | BPINFO CHECK | the training-ground background and the debug text `CBpinfoCheckModule( return X button ), m_bra` / `0 all=27949 0=18871 1mil=8063`, plus a few garbled characters. The counts match the player database (below) |
| 72 | 3D TEST | a black screen: an empty test that waits for ✕ ([below](#empty-tests-that-wait-for-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): leaves on ✕ as planned |
| 73 | MODEL VIEWER | a shaded test triangle with red and green axis lines. The buttons do nothing |
| 74 | CSE TEST | stays on "NOW LOADING", then hangs after Decide (Nexxus's report, 2026-12-11, on an LMASTER max disc). Its update (`TESTPRG.REL 0x12c8`) steps through the state at `+0x190` (table `0x28d80`): 0, 1, 13, 14 (NOW LOADING, Decide), 7, 8 (the French Club Cup's bracket), 9, 10 (a simple list), 11, 12 (your player list), 17 (Decide), 18. State 7 returns without moving on while `SetTournamentCompeData(10)` fails, which it does until the French Club Cup is under way, so on the launcher's new game it waits forever (Nexxus's states: state 7 after Decide, frames passing). States 15 and 16, the credits roll (message category 493, `WP::CScrollPlate_Task` at `0x1a40`) and its Decide, are in the table but nothing leads to them. The roll repeats until Decide (its last argument is -1, where the ending's is 1). `--mod launcher` fixes all three ([`LMASTER_MOD.md`](LMASTER_MOD.md#test-tools)). Tested in PCSX2 (Nexxus's report, 2026-12-11): the roll starts after Decide and shows the LMASTER credits, then repeated; playing once is built, not yet seen. Tested in PCSX2 (Nexxus's report, 2026-12-15): the roll plays, then the screen hangs; the states after it (the bracket, the lists) are not reached |
| 75 | BG CONTROL | goes straight back to the launcher ([why](#why-entries-go-straight-back)) |
| 76, 77 | INOUE TEST, SAKAUE TEST | a black screen. INOUE TEST is an empty test that waits for ✕ with L1 and R1 held ([below](#empty-tests-that-wait-for-a-button)). SAKAUE TEST, a newspaper texture test (`SAKAUETEST_MODULE::CNewsTextureTestTask`, next to `news_ad.pac`), leaves on ✕ ([below](#tests-that-leave-on-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): INOUE TEST leaves on ✕ with L1 and R1 held as planned; SAKAUE TEST hangs on ✕ instead of leaving |
| 78 | SATO TEST | **a head viewer** for `FC_EURO_FACEPACK_01` (below). The debug text shows `ID`, `NAME` and `ADD`. IDs run from 0 to 214, and `ADD` is the step for each press |
| 79 | SIDE MENU | hangs. Its setup (`SIMPRG.REL 0x5468`) asks the module's controller for a parameter before it builds the module, so it is the side menu of another screen, not a screen of its own (**inferred**); left as it is (Nexxus's choice, 2026-12-13) |
| 80 | IWASAKI TEST | goes straight back to the launcher: its setup is a stub. With `--mod launcher` it shows the create-a-club menu that opens a career ([why](#why-entries-go-straight-back)) |
| 81, 82 | SPANVERSE TEST, EMBLEM EDIT TEST | SPANVERSE TEST, an ACROBATA scene viewer, leaves on ✕ ([below](#tests-that-leave-on-a-button)). EMBLEM EDIT TEST hangs and can never leave: its update is empty ([below](#empty-tests-that-wait-for-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): SPANVERSE TEST leaves on ✕ as planned |
| 83 | PERSONAL AFFAIRS | a squad list (Num, Pos, Name, Age, Country), with Num and Pos empty. Choosing any row returns to the launcher. The players are from database IDs 25591–25615 (below) |
| 84 | YAMAZAKI TEST | not recorded |
| 85 | CLUB EDIT MENU | **works** like the real screen: club name, 1st and 2nd kit, emblem and flag. The club is called "CITY_NONE Utd". `CITY_NONE` is message 0 of the city-name categories 961 and 962 (and 100961), in all 7 languages, so the launcher's new game leaves the club with city 0 |
| 86–88 | UNIFORM EDIT, EMBLEM EDIT, FLAG EDIT | **work**: the club edit menu's own sub-screens |
| 89 | SUGIO TEST | a plain teal screen |
| 90 | TOUMURA TEST | a black screen: an empty test that waits for ✕ ([below](#empty-tests-that-wait-for-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): leaves on ✕ as planned |
| 91 | INITIAL PERSONNEL AFFAIRS | goes straight back to the launcher: its setup is a stub; `--mod launcher` restores it ([why](#why-entries-go-straight-back)). Tested in PCSX2 (Nexxus's report, 2026-12-15): opens on a black screen with a lone Financial support box (£1,500,000); ✕ sets it to 0 and opens an early Personnel menu (View players, Sell players, Buy players, Exit), which crashes a few screens deeper |
| 92–100 | Talk … NEWS | Talk not recorded. SEASON END, MONTH END, MAIL, MATCH RESULT, SCHEDULE, SCOUTING MENU, PERSONNEL AFFAIRS MENU and NEWS are menu tests |
| 101 | SPRITE TEST | hangs: it lists the folder `host0:./Data/Test3D` on the developers' PC ([below](#empty-tests-that-wait-for-a-button)) |
| 102, 103 | TACTICS, TRAINING | menu tests |
| 104 | CHARACTER VIEWER | **works.** A standing player (training kit) over the training ground, with the debug menu SET / PUSH / BLEND (a motion, e.g. `mendan_Asit_ang_001.snm`), LINK TIME, DO-LINK, DO-BLEND, DO-MIRROR, DO-REVERSE and CHARACTER (Player), and `Play = NULL`, `Play List Num = 0`. Setting CHARACTER to null shows a column of garbled Japanese and `(null)` entries. The motion names are in `DAT/TEST3D/VIEWERPLAYERMOTION.PAC` |
| 105 | PLAYER CONTRACT | hangs: its overlay, `YRSTPRG`, is never loaded. With it loaded, the head of personnel in a scene, and ✕ returns to the launcher ([below](#the-overlay-the-player-entries-need)) |
| 106, 107 | NEWS VIEWER, ACROBATA VIEWER | NEWS VIEWER is a newspaper menu test. ACROBATA VIEWER shows a 3D club house room and does nothing else (Nexxus's report) |
| 108 | MEMORYCARD UTILITY | leaves on ✕ ([below](#tests-that-leave-on-a-button)) |
| 109 | MAIL VIEWER | the e-mail menu test |
| 110 | GAME INCOME | goes straight back to the launcher: it needs a match ([why](#why-entries-go-straight-back)) |
| 111 | SELECT UNIFORM | the shirt-number selection screen |
| 112 | SPONSOR | a sponsor menu test |
| 113 | CSE TEST 2 | a separate news viewer |
| 114 | HAYASI TEST | a parameter test menu, left with △ from its first page ([below](#tests-that-leave-on-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): hangs on △ instead of leaving |
| 115 | PLAYER EDIT | hangs: its overlay, `YRSTPRG`, is never loaded. With it loaded, the editor's first question, and both answers return to the launcher ([below](#the-overlay-the-player-entries-need)). In a career the same module (63, `YRSTPRG.REL`) is opened by an event and brings in a Virtua Pro Football edit player ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-edit-player-from-virtua-pro-football)); Nexxus's view is that the Japanese version also edited players in it |
| 116 | BG LIGHT TEST | not recorded |
| 117 | TICKET SET TEST | shows a block of text |
| 118 | TICKET SET | the mid-year competition ticket-price screen, in a loop |
| 119 | MANA PLAN TEST | a black screen: an empty test that waits for ✕ ([below](#empty-tests-that-wait-for-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): leaves on ✕ as planned |
| 120 | MANA PLAN | the management-plan menu test |
| 121 | TV SELECT | the TV-sponsor selection menu test |
| 122 | ARRAY BLOCK TEST | a memory-block test, left with ✕; its other buttons are on controller 2 ([below](#tests-that-leave-on-a-button)). Tested in PCSX2 (Nexxus's report, 2026-12-15): hangs on ✕ instead of leaving |
| 123 | COLOR TEST | a test pattern: two grey ramps (0–255) and red, green and blue swatches |
| 124 | GOODS | the goods screen test |
| 125, 126 | HDD INSTALL, HDD UTIL(FORMATER) | disabled, probably the Japanese version's hard-drive features |
| 127 | BOOT CHECK | hangs: its overlay, `SAVEPRG`, is never loaded; `--mod launcher` loads it for this entry ([below](#the-overlay-the-player-entries-need)). Tested in PCSX2 (Nexxus's report, 2026-12-15): with `saveprg` loaded it runs the memory card boot check, then crashes to the PS2 BIOS's memory card screen |
| 128 | Uniform Viewer | **works.** A player in a club's kit (Birmingham in the screenshot, `NO : 3`, with the Japanese label `オリジナルチーム` "original team" printed as `âIâèâWâiâïâ`ü[âÇ`), with the kit settings: FP/GK, Home/Away, Sleeve and Pants (Short), Front/Back Number Color [FP]/[GK] (OFF, A8), Collar Type [FP]/[GK] (`l_nml_bdy_01_el`, `l_nml_bdy_08_el`), Pants Type (Right), Pants Number Color (13, A8) and CaptainMark Color (3, 0). The screenshot had a texture pack on, so the textures aren't vanilla |
| 129 | Talk Check | a talk scene with its text garbled (Japanese shown in the European font) |
| 171 | STADIUM VIEWER MK2 | **works.** A menu (CREATE, BUILD, VISIBLE, DRAW_PRIORITY, NODE_CHECK, CLIP_CHECK, AUDIENCE, PROJECTION, FILTER, COLLISION, SAVE, RESET, EXIT). CREATE sets the build parameters: STADIUM_LEVEL, NATION_ID, STAND_LEVEL, TIME_ID (DAY …), WEATHER_ID (FINE …), SEASON_ID, LANDSCAPE_LEVEL, MONTH_ID, TEAM_COLOR1_16/2_16, HOME/AWAY_TEAMCOLOR, HOME/AWAY_SUPPORTER, CIVILIAN_VISITOR (110000 each by default) and ADVERTISE_INDEX. BUILD then shows the stadium, with crowd and adverts, and lets you move the camera |
| 172, 173 | GAME, BC TEST | hung: both start the match with nothing set up; `--mod launcher` sends them to VS mode ([below](#the-match-entries)). Tested in PCSX2 (Nexxus's report, 2026-12-15): GAME plays VS mode's music with no picture; BC TEST hangs |

### Why entries go straight back

A module's setup function returns the new module object; when it
returns none, the launcher gets nothing to run and comes straight back.
The four entries that do so, **confirmed** from their setup functions
(the module table is in
[`SNR2_FORMAT.md`](SNR2_FORMAT.md#which-overlay-the-game-loads)):

| Module | Setup | Why |
|---|---|---|
| 80 IWASAKI TEST | `pSetupIwasakiTestModule`, `TESTPRG.REL 0x9fd0` | a stub, `jr $ra; move $v0, $zero`. The test is still in the overlay: `IWASAKITEST_MODULE::CIwasakiDebugMenu` (constructor `0x9e00`) plays ACROBATA scene `0x1e9`, plays it again when it ends or on one button, and leaves on another |
| 91 INITIAL PERSONNEL AFFAIRS | `pSetupInitialPersonnelAffairsModule`, `CEDITPRG.REL 0x2d38` | the same stub. The module (also the game's module 27, which nothing starts) is still in the overlay: `CInitialPersonnelAffairsModule`, constructor `0x3520`, 13 methods |
| 110 GAME INCOME | `pSetupGameIncomeModule`, `SIMPRG.REL 0x393e8` | returns none unless a match is set up (`plGi_Get`, a side's operator, `GetScheEuro`), which the launcher's new game never has |
| 75 BG CONTROL | `pSetupBGControlModule`, `SIMPRG.REL 0x5320` | does build its module (0x598 bytes); it is the background controller, priority 0, that other screens run with (**inferred** from its priority and name), so on its own it shows nothing |

`patch_disc.py --mod launcher` gives 80 and 91 a working setup. A real
setup, as SATO TEST's (`TESTPRG.REL 0x3870`) or CLUB EDIT MENU's
(`CEDITPRG.REL 0x5d68`), is 9 words: allocate, then call the
constructor. The stub holds 2, so it becomes a branch to the SNR2
header's padding at `0x40` (zero in every overlay, and loaded with it,
[`SNR2_FORMAT.md`](SNR2_FORMAT.md#layout)), where the setup goes. Its
two calls are `bal`, which is PC-relative and needs no relocation entry.
The switch finds the offsets in each build's own overlay (the stub by
name, the allocator from the sibling setup's first call, the
constructor as the function that loads the class's vtable and isn't one
of its methods), so it works on the Japanese release too.

Tested in PCSX2 (Nexxus's report and screenshot, 2026-12-11, on the
retail disc with `--mod launcher` only): IWASAKI TEST opens the
create-a-club menu of a new career, the HOMETOWN screen with its five
icons (nation, name, a grid, a player, faces), the first selected. So
scene `0x1e9` is that menu's ACROBATA scene, and IWASAKI TEST was the
developers' viewer for it (**inferred**; the career's own create-a-club
module is not yet traced to the same scene). What its buttons do is
not yet seen ([`TESTING.md`](../TESTING.md)). INITIAL PERSONNEL
AFFAIRS now opens, but crashes deeper in its menu (the table above).

### Empty tests that wait for a button

Five of the entries recorded as hanging are developer templates with
nothing to show, **confirmed** from their code in `TESTPRG.REL`: the
draw function is a bare `jr $ra`, and the update moves state `+0x190`
(`+0x194` for TOUMURA TEST) from 0 to 1, then to 2 on a button, where
`Wait` lets the launcher take over again. So each is a black screen
until that button is pressed:

| Module | Update | Leaves on |
|---|---|---|
| 72 3D TEST | `0x1f0` | ✕ (Decide) |
| 76 INOUE TEST | `0x1eb0` | ✕ while L1 and R1 are held (`fcEuroPad_IsOn` with 4 and 8) |
| 90 TOUMURA TEST | `0xc0e8` | ✕ |
| 119 MANA PLAN TEST | `0x13548` | ✕ |
| 82 EMBLEM EDIT TEST | `0x9de0`, a bare `jr $ra` | never: `Wait` (`0x9df0`) waits for `+0x2a4` to be 2, and nothing writes it |

The key values are the executable's own: Decide is the word at
`0x35c8f4` (`0x40`), and `fcEuroPad_IsOn` (`0x10fe10`) ANDs a key with
the pad's button word. Which buttons the bits are is **inferred**:
SPRITE TEST moves its sprite right, left, down and up on `0x2000`,
`0x8000`, `0x4000` and `0x1000` (`TESTPRG.REL 0xdbe8`-`0xdc54`), the
PS2 pad's standard order, in which `0x40` is ✕, `0x10` is △ and 4 and
8 are L1 and R1.

EMBLEM EDIT TEST stays as it is: with nothing to show, a way out would
only give a black screen to leave (Nexxus's choice, 2026-12-13).

### Tests that leave on a button

Five more entries recorded as hanging are real tests that wait for a
button to leave, **confirmed** from their `Wait` functions in
`TESTPRG.REL` (each returns nonzero while the launcher must keep
waiting). What each shows is not yet seen:

| Module | `Wait` | Leaves |
|---|---|---|
| 77 SAKAUE TEST | `0x3858`: state `+0x210` is 7 | on ✕: the update (`0x3810`) sets 7 on Decide |
| 81 SPANVERSE TEST | `0xc450` | on ✕, read directly. ○ steps the momlist of ACROBATA scene `0x225` (`0xc3b0`), which nothing in the module loads |
| 108 MEMORYCARD UTILITY | `0x100e0` | on ✕, read directly. Up and down choose one of three memory-card tasks and ✕ runs it (`0xfec8`), so leaving also starts the chosen task |
| 114 HAYASI TEST | `0x11070`: state `+0x190` is 2 | on △ (Cancel, the word at `0x35c8f8`, `0x10`) from page 0: the Cancel jump table at `0x2c180` sends page 0 to `0x109bc`, which sets 2. Decide steps through 11 pages (`+0x194`, table `0x2c150`) of club, nation and overseas-branch data |
| 122 ARRAY BLOCK TEST | `0xe9a8`: state `+0x1a8` is 2 | on ✕ on controller 1 (`0xe608`). Its other buttons are read from controller 2: up and down set a count from 0 to 100, ○ allocates that many blocks, △ frees one, □ lists the blocks in use (`0xe624`-`0xe7d0`) |

### The overlay the player entries need

PLAYER CONTRACT (105) and PLAYER EDIT (115) are the year start's own
screens, and their setup functions are in `YRSTPRG.REL` alone. A
module's setup slot is filled in only when the overlay that exports it
is loaded ([`SNR2_FORMAT.md`](SNR2_FORMAT.md#which-overlay-the-game-loads)),
and the launcher's `L2` path never loads it (**confirmed** from
`RootLauncherSeq.sqb`): it loads file resources 0 (`simprg`), 4
(`ceditprg`) and 5 (`vsprg`) next to 7 (`testprg`), where the year
start (`RootYearStartSeq.sqb` `0x0000`) loads 6 (`yrstprg`). So both
entries start a module with no setup behind it.

`vsprg` holds only modules 58 and 60 (VS mode), which no launcher entry
starts, and no overlay imports anything from it or from `yrstprg`
(each exports only its module setups). A first build loaded `yrstprg`
in place of `vsprg` for every entry. Tested in PCSX2 (Nexxus's report
and screenshots, 2026-12-13, on the retail disc with `--mod launcher`
only): PLAYER EDIT opened at its first question ("Would you like to
load a Virtua Pro Football player?"), and both answers returned to the
launcher, as the retail PAL editor does with no VPF player to load
([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#reaching-the-editor)). PLAYER
CONTRACT showed the head of personnel in his office, and ✕ returned to
the launcher. CLUB EDIT MENU's Emblem and Flag choices opened nothing, on
that disc and on the next one, which loads what retail loads for
CLUB EDIT MENU (Nexxus's reports, 2026-12-13). That is the game's own
design (**confirmed**, `RootClubEditSeq.sqb`): the menu only returns
the choice (`Module.GetBranch` at `0x0f20`), and the career's script
starts the screen for it, TeamNameEntry (`L12`), UniformEdit for the
first and second kit (`L13`, `L14`), FlagEdit (`L15`) or EmblemEdit
(`L16`), then goes back to the menu (`L11`). The launcher's script has
no such step, so from entry 85 a choice has nothing to start; the
editors are entries 86 to 88 of their own.

`--mod launcher` loads `yrstprg` only for those two entries, so every
other entry has the memory retail gives it. Before
the `vsprg` load, three new commands set `m3[3]` to 5, then to 6 when
`m4[1]`, the entry's slot in the module table, is 34 (PLAYER CONTRACT)
or 44 (PLAYER EDIT), and the path's `FileRsrc.Entry`, `FileRsrc.Get`
and `FileRsrc.Delete` read `m3[3]`:

```text
  0310  4:11  FileRsrc.Get                 m3[0], k4
  0328  0:20  Set                          m3[3], k5
  0340  0:22  SetIfRange                   m3[3], m4[1], 34, 34, k6
  0370  0:22  SetIfRange                   m3[3], m4[1], 44, 44, k6
  03a0  4:10  FileRsrc.Entry               m3[0], m3[3]
  03b8  4:11  FileRsrc.Get                 m3[0], m3[3]
```

The slots are the same on both releases (the Japanese table starts at
module 70 and its script adds 70). Every other entry loads what retail
loads.

BOOT CHECK (127) is the same case: its setup is in `SAVEPRG.REL` alone
(`0x448b0`), which the boot loads only around its own memory-card check
(`RootMainSeq.sqb` `0x02f0`-`0x0370`). A fourth command,
`SetIfRange m3[3], m4[1], 56, 56, k3`, loads `saveprg` for slot 56 on
both releases. `saveprg` is 482 KB, more than `yrstprg`, so whether it
fits next to `simprg`, `ceditprg` and `testprg` is not yet seen. The
script grows from 1,872 to 2,040 bytes, 8 bytes short of its 2,048-byte
sector. The match entries' path ([below](#the-match-entries)) takes it
to 2,616 bytes, two sectors, so `patch` moves the file to the end of
`DATA.ISO` (as the PAL test disc's build log shows).

### The match entries

GAME (172) and BC TEST (173) take the launcher's `L3` path, which
**confirmed** from `RootLauncherSeq.sqb` (`0x04d8`-`0x0700`) frees
`testprg`, makes the new game, frees the player database
(`Pwk.BpDataFreeFile` at `0x0578`), loads `gameprg` and starts module
71 + `m4[1]`. BC TEST's setup (`pSetupShimizuTestModule`,
`GAMEPRG.REL 0x1cc148`) is a jump to GAME's (`0x998`), so both start the
match engine itself. With no fixture, no sides chosen and no player
database, the match has nothing to play; that this is where they hang
is **inferred**, not traced to the wait.

The real match gets those from the scripts before it. **Confirmed**
from the scripts: the title's VS mode (`RootMainSeq.sqb` `0x04f8`-`0x0540`
and `0x0b60`) starts SimRoot, reads the player database and runs
`RootVsModeSeq.sqb` (script 14). That script makes the new game, sets up
the VS schedule (`Sche.Initialize_VsMode`, `Pwk.VS_Start`), runs the
regulation and schedule screens, starts the fixture (`Sche.MatchStart`)
and plays it through `RootMatchSeq.sqb`, which reads the match's pwk
file and starts module 6, the same match module as GAME. It loads and
frees `vsprg` and file resource 5 itself. The launcher runs before the
title loads the sound data (`Snd.RequestSetup 0`, `RootMainSeq.sqb`
`0x0190`), so the launcher has none.

`--mod launcher` sends GAME and BC TEST down that path. At `L3`, three
commands set `m3[2]` to 1 when `m4[1]` is 101 or 102 (the gameprg tab's
slots for 172 and 173 on PAL, 171 and 172 on the Japanese release) and
branch to a new label, 4. There the script frees `testprg`, loads
`simprg`, sets up the sound data, starts SimRoot, reads the player
database, runs `RootVsModeSeq.sqb`, then frees all of it, reloads
`testprg` and goes back to the menu. Both entries then open VS mode's
own screens (regulation, sides, schedule) and play a full VS match;
BC TEST is the same as GAME, since its setup is GAME's. Tested in
PCSX2 (Nexxus's report, 2026-12-15): GAME plays VS mode's music with
no picture, and BC TEST hangs, so the path is not yet right. GAME
INCOME (110) needs a career match set up, which this path
does not give, so it still goes straight back.

SPRITE TEST (`CSprTestModule`) is a sprite viewer, not empty. Its
first step (`Exec_Init`, `TESTPRG.REL 0xdb08`) lists the folder
`host0:./Data/Test3D` with `etc::CDirSearch` (`0x147078`, which calls
`sceDopen`), a folder on the developers' PC. A disc has no `host0:`,
and the disc's own `TEST3D` folder is inside `DATA.CVM`, which
`sceDopen` can't list, so a new path alone can't fix it.

The four viewers that work are the useful ones for modding:
- **STADIUM VIEWER MK2**: the stadium build request of
  [`STADIUM_DIR.md`](STADIUM_DIR.md).
- **Uniform Viewer**: the kit fields behind `UNIFORM_LIST`, `UNIFORM_GK`
  and `COLOR_TBL` ([`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md)), with collar
  model names like `l_nml_bdy_01_el`.
- **CHARACTER VIEWER**: player motions by name.
- **SATO TEST**: the event-character heads.

SATO TEST's names come from a table in `TESTPRG.REL` at `0x21d18`, found
through the pointer to `REFREE_01` (`snr2.py xref ... 291e0`). Each 8-byte
row is `{char *name, u32 female}`, one row per ID:

| IDs | Names (female flag) |
|---|---|
| 0–19 | `REFREE_01`–`20` |
| 20–35 | `FLAGMAN_01`–`16` |
| 36–41 | `ANNOUNCER_M_01`–`04`, `ANNOUNCER_F_01`–`02` (1) |
| 42–121 | `SUPPORTER_M_01`–`50`, `SUPPORTER_F_01`–`30` (1) |
| 122–131 | `AGENT_01`–`10` |
| 132–135 | `COACH_01`–`04` |
| 136–139 | `SALESMAN_M_01`–`02`, `SALESMAN_F_01`–`02` (1) |
| 140–159 | `COMMISSIONER_01`–`20` |
| 160–169 | `REPORTER_01`–`05`, `CAMERAMAN_01`–`05` |
| 170–175 | `MANAGER_01`–`06` |
| 176–187 | `VISITOR_M_01`–`06`, `VISITOR_F_01`–`06` (1) |
| 188–191 | no name (null pointer) |
| 192–211 | `STAFF_M_01`–`12`, `STAFF_F_01`–`08` (1) |
| 212–214 | no name |

The flag is 1 on exactly the 48 `_F` names. The viewer's 215 IDs equal
the 215 heads of `FC_EURO_FACEPACK_01`, the event-character pack
([`PLAYER_DIR.md`](PLAYER_DIR.md)), and the screenshots fit the table (ID
10 `REFREE_11`, ID 211 `STAFF_F_08`). ID *n* is pack entry *n*: every head
in the pack carries its own model and texture name, and those names match
this table row by row (`python SRC/packdata.py names
DAT/PLAYER/FC_EURO_FACEPACK_01.HED`). The rows without a name are
`kihon.sno` (188–191, four identical copies) and the untextured test heads
`HUMAN_head_9000/9500/9600.snj` (212–214). The viewer's load code isn't
traced.

PERSONAL AFFAIRS's players, database IDs 25591–25615 (shirts 1–25,
ranks 1–4, in no computer club's squad), are the built-in default club
that `pwkTeam_Init` builds before the team-style screen
([`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#without-the-file)). The
launcher's new game (`Pwk.NewGame`) never reaches that screen, so its
club keeps them.

BPINFO CHECK's numbers match the player database (`pbdata.py csv`):
27,949 is the last player index, 18,871 players have a required status
of 0, and 8,063 one between 1 and 9,999. The other 1,016 have 10,000 or
more, and the three counts add up to 27,950. So "1mil" labels the
required-status cutoff 10,000
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#players-98-bytes-779-bits-used)).

The stadium viewer's fields are the stadium build request:
[`STADIUM_DIR.md`](STADIUM_DIR.md#the-build-request) names them from its
BUILD panel's handler.

## Editing

`sqb.py` has two writers. Neither changes a script's size, so the result
can be patched onto the disc with `patch_disc.py`.

```bash
python SRC/sqb.py setcmd   DAT/SEQ/ROOTMAINSEQ.SQB out/ROOTMAINSEQ.SQB 0x98 0:27
python SRC/sqb.py settable "DAT/PARAM/PSCCOMMON.PAC#PscCommon_manager_syousai_nouryokuMS.sqb" out/PSCCOMMON.PAC 1:0:2=3
```

- `setcmd` swaps the command at a script offset (as `dis` prints it) for
  another with the same argument count, keeping its arguments. It
  re-checks the script's labels before writing. `sqb.set_commands` makes
  several swaps in one script and checks the labels once, at the end (the
  tutorial skip uses it).
- `settable` changes cells of a PwkScript's `SQT1` tables
  (`table:row:element=value`, numbered as `tables` prints them) within the
  element size: 0–255 for a 1-byte cell, −32,768–32,767 for 2 bytes, a
  signed 32-bit number for 4. Given a pack entry it writes the whole pack,
  with the entry at its old size; given a whole pack, each entry name is
  followed by its cells. `patch_disc.py --copies` then also updates the
  pack's copy in `PRELOAD/STATIONFILE.PAC`, which stays loaded all game.
- The mod editor's Comments tab edits the detail-screen comment tables
  through `settable` and logs the command
  ([`USAGE.md`](../USAGE.md)).

## Still unknown

- What `SQT1 +0x10` (the flag) does, and what `Table.Rand17/18` read (no
  script uses them).
- Base 35 and root `Root9` and `Root13`. Also which of 98/99 and 100/101
  turns the feature on.
- What reads and writes global memory records 0–12, and what they mean
  (`g[0]` and `g[7]` look like a year, `g[1]`, `g[5]` and `g[6]` like a day
  and a month). The scripts use only `g[1]`, in `A001`.
- Which players have a fixed detail comment (`DETAILFLAG`,
  `CDetailConstMessage`), and when the player page shows messages
  120/121.
- What `BranchIf` does differently from `JumpIf`.
- The command sets `INFORMATION.SQB` and `CHECKCLUBEDIT.SQB` were written
  for.
- Whether the tutorial skip works in France, Italy, Spain and the
  Netherlands (`--skip-nation`; England and Germany are played in
  PCSX2), and whether the parts of `Sche.YearEnd` and `Sche.MonthEnd` it
  skips (`pwkTeam_ChangePop_Year`) change anything.
- The launcher entries not yet tried: YAMAZAKI TEST, Talk and BG LIGHT
  TEST; and why the blank test modules show nothing (missing data, or
  waiting for input from the launcher).

## Checking the claims

```bash
python SRC/sqb.py info    DAT/SEQ DAT/PARAM            # check every script
python SRC/sqb.py info    DAT/GAME/COMBINATION2.CSB    # the combination scripts
python SRC/sqb.py dis     DAT/SEQ/ROOTMAINSEQ.SQB      # listing with labels and module names
python SRC/sqb.py dis     "DAT/PARAM/PSCCOMMON.PAC#PscCommon_PinfoPoint.sqb"   # with field names
python SRC/sqb.py tables  "DAT/PARAM/PSCCOMMON.PAC#PscCommon_PinfoPoint.sqb"   # its SQT1 tables
python SRC/sqb.py names   DAT/SEQ/SQBFILENAME.TBB      # script ids
python SRC/sqb.py globals DAT/SEQ/GLOBALMEMORY.TBB     # global memory records
python SRC/sqb.py roundtrip DAT/SEQ DAT/PARAM          # re-encode all 41 scripts byte for byte
python SRC/sles_disasm.py ISO/SLES_541.51 addr 1ffa90 40   # CSeqController::UpdateCommand
```

`roundtrip` writes every one of the 12,107 `SQT1` cells back and compares.
