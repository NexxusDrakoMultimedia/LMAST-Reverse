<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# SNR2 overlays (`ISO/DLL/*.REL`): the game code outside the executable

Every screen module except the two Dummy ones runs from code that is not
in `SLES_541.51`. That code lives in ten SN Systems relocatable overlays
(`GAMEPRG`, `SIMPRG`, `SAVEPRG`, ...), of which the executable loads
eight at run time (the retail game never loads `NETPRG` and `DEBUGPRG`;
[which overlay the game loads](#which-overlay-the-game-loads)).
Each one is a MIPS image **linked at base 0**, so image addresses equal
file offsets. After the image come a symbol table and two relocation
lists. The loader adds the load base to every local reference and patches
imports by name. `snr2.py` reads and disassembles them; it has no writer.

The layout was worked out from the files (**empirical**). It holds with no
exceptions for all ten overlays of both the PAL and the Japanese release
(`python SRC/snr2.py info <REL>` runs the checks). The module-path
strings (`../PS2_EE_Release/gameprg.elf`) show they were converted from ELF.
The header fields the loader reads are **confirmed** from SN Systems' DLL
runtime in `SLES_541.51` (see [Loader](#loader-confirmed)).

## Layout

```text
0x00      header (0x40 bytes, zero-padded to 0x80)
0x80      code, then data (image continues up to name_off)
          ... symbol-name strings (inside the image)
name_off  module path, NUL-terminated
ext_rel   ext_rel_count × 12  external relocations
sym       sym_count × 12      symbols
loc_rel   packed local relocations, up to loc_rel_end (= EOF)
```

## Header

| Offset | Value (GAMEPRG) | Meaning |
|---|---|---|
| `0x00` | `SNR2` | magic. The loader checks the low three bytes (`SNR`) and accepts version byte `1` or `2` |
| `0x04` | `0x2AE56C` | external relocation table offset |
| `0x08` | `0x253D` | external relocation count |
| `0x0C` | `0x2CA448` | symbol table offset (= `0x04 + 12 × count`) |
| `0x10` | `0x474` | symbol count |
| `0x14` | `0x2AE54C` | module path string, which is also the end of the image |
| `0x18` | `0x20FA68` | global constructors: `snDllLoaded` calls it after linking |
| `0x1C` | `0x20FA10` | global destructors: `snDllUnload` calls it |
| `0x20` | `0x2CD9B8` | offset of an array of `0x24` u32 words (the loader adds the load base to each non-zero one); `snDllLoaded` hands the rebased pointer to its caller (through an optional out pointer) when `0x24` is non-zero, and `snDllMove` always does. In every file it sits where the symbol table ends (`0x0C + 12 × count`) and its array is empty |
| `0x24` | 0 | the number of words in the `0x20` array; 0 in every file, so the feature is unused (**confirmed**, below) |
| `0x28` | `0x80` | load alignment: the load address must be a multiple of it (else error 4). `0x80` in every overlay except the Japanese `SAVEPRG.REL`, which has `0x200` ([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)) |
| `0x2C` | `0x2E518E` | end of local relocations = file size |
| `0x30` | 0 | zeroed by the loader, then the link of a list of loaded modules: the loader walks `[0x361da4]` through each header's `0x30` to the last one and stores the new module's load address there (**confirmed**, `SLES 0x15b224` to `0x15b25c`) |
| `0x34` | `0x2CD9B8` | local relocation list: the loader walks it from here |
| `0x38` | `0x2CD9B8` | the end of the part of the module that must stay in memory: `snDllGetFreeMemory` (`0x15b8b8`) returns the rebased `0x38` when it is non-zero, and `load base + 0x2C` (the file end) when it is zero. In every file it equals `0x34`, the start of the relocation lists, so what follows (the relocation data) is free once the module is linked. No caller of `snDllGetFreeMemory` was found (**confirmed** for the function) |
| `0x3C` | 0 | – |

`0x20`, `0x34` and `0x38` are equal in every overlay of both releases (all
20 files, `0x24` is 0 in each), so the files alone can't tell them apart;
the loader's code does ([the rows above](#header)). It adds the load base to
`0x04`, `0x0C`, `0x14`, `0x18`, `0x1C`, `0x20`, `0x34` and `0x38` (each if
non-zero), which marks them as offsets.

There's no BSS beyond the file: every relocated address lands inside the
image.

## Symbols (12 bytes)

```text
+0x00 u32 name       image offset of a NUL-terminated (GCC 2.x mangled) name
+0x04 u32 value      image address; 0 for imports
+0x08 u16 hash       low 16 bits of h = h*31 + c over the name
+0x0A u16 kind       1 = import, 2 = export, 3 = weak export
```

Symbol 0 is null. Kind 3 is only used for vtables (`_vt$...`), type-info
functions (`__tf...`) and template/STL instances, i.e. GCC linkonce
definitions. `SLES_541.51`'s `.sndata` export table uses the same
`{name, address, hash | kind << 16}` records, which is how the loader
matches imports.

Imports resolve against:

- the `SLES_541.51` export table: all of GAMEPRG's 1,134 imports, and most
  of every other overlay's
- the exports of `SIMPRG.REL` (and a few of `SAVEPRG.REL`) for the rest, so
  those overlays must be resident first

How many of each overlay's imports come from where (PAL release; a name the
executable exports counts as the executable's; the totals are the `imp`
column of [the per-overlay counts](#local-relocations-packed)):

| Overlay | Imports | From `SLES_541.51` | From `SIMPRG.REL` | From `SAVEPRG.REL` |
|---|---|---|---|---|
| CEDITPRG | 653 | 442 | 211 | – |
| DEBUGPRG | 97 | 97 | – | – |
| GAMEPRG | 1,134 | 1,134 | – | – |
| MOVIEPRG | 391 | 379 | 12 | – |
| NETPRG | 4 | 4 | – | – |
| SAVEPRG | 410 | 409 | 1 | – |
| SIMPRG | 2,073 | 2,070 | – | 3 |
| TESTPRG | 747 | 620 | 126 | 1 |
| VSPRG | 368 | 342 | 24 | 2 |
| YRSTPRG | 627 | 568 | 57 | 2 |

## External relocations (12 bytes)

ELF `Elf32_Rel` plus an addend:

```text
+0x00 u32 offset     image offset of the site
+0x04 u32 info       sym_index << 8 | type
+0x08 u32 addend     almost always 0 (e.g. 0xD0, 0x10000 for a handful)
```

The types are the ELF MIPS numbers: 2 = `R_MIPS_32`, 4 = `R_MIPS_26`
(`jal 0`), 5 = `R_MIPS_HI16`, 6 = `R_MIPS_LO16`. External calls therefore
show up in a raw disassembly as `jal 0` and `lui $x, 0`.

## Calls from `SLES_541.51` into the overlays

The main executable also calls overlay functions, and it links to them the
same way. Its `.sndata` table (the export table above) is a complete
symbol table, and a relocation table sits just before it:

```text
0x4a1420-0x4a2344  323 relocations {u32 site, u32 sym << 8 | type, u32 addend}
0x4a2344-0x4cef6c  15,278 symbols  {u32 name, u32 value, u32 hash | kind << 16}
```

The entries have the same layout as the overlays' external relocations
(site first). Symbol 0 is null, as in the overlays. The tables are
declared by an SNR2 header of the executable's own at the start of
`.sndata` (`0x418500`): `0x04` = `0x4a1420`, `0x08` = 323, `0x0C` =
`0x4a2344`, `0x10` = 15,278. `snInitDllSystem` reaches it through the
pointer at `0x361da4`, and the import lookup walks its symbols.
The symbol kinds are 2 (export, 13,127), 3 (weak, 1,922), 1 (import,
value 0, 222) and 4 (6 linker constants: `_gp`, `_end`, `end`, `_stack`,
`_stack_size`, `_heap_size`). `sles_disasm.py` takes the names of the
12,614 that point into `.text` (about 12,600, the count the other docs
give) to label its disassembly.

The relocation types are 2 ×130, 4 ×169, 5 ×10 and 6 ×14. All 169 type-4
sites are `jal 0`, and they're all of the `jal 0` instructions in
`.text`, so every unresolved call in a raw disassembly of the executable
is an import listed here. For example, the message escapes `0xC1`–`0xC3`
at `0x11e138`, `0x11e180` and `0x11e198` call symbols `0x3b12`
`Msg::GetGlobalVariable`, `0x3ae2` `EVS::FaceChangeReqOnEvent` and
`0x3b13` `Talk_MesssageCallback_SetMotion`, which `SIMPRG.REL` exports
(see [`MBB_FORMAT.md`](MBB_FORMAT.md#reactions-esc-0xc3)).

The layout is **empirical**. The type-4 check and those three call sites,
each matching its argument setup, are the evidence. Every relocation
targets an import (222 imports, 323 sites). The 130 `R_MIPS_32` sites
start with a table of overlay module entry points in `.data` (`0x34d5f8`…:
`pSetupTest3DModule`, `pSetupModelViewerModule`, ...).

`python SRC/sles_disasm.py ISO/SLES_541.51 relocs [name ...]` lists them,
and `dis`/`addr` label each site: `jal 0 <name>`, and `; %hi(name)` /
`; %lo(name)` on the halves of an address.

## Loader (confirmed)

The loader is SN Systems' DLL runtime, linked into `SLES_541.51` with its
symbol names:

| Address | Symbol | What it does |
|---|---|---|
| `0x15b3c8` | `snInitDllSystem` | set-up: walks the executable's own symbol table (header at `0x418500`, via `0x361da4`). For each symbol it sets byte `+0x0B` (the high byte of the kind half-word) to 0 for kinds 0–1 and 1 for kinds 2–4. Any other kind fails with error 7 |
| `0x15a5f0` | (header check) | magic `SNR` + version `1`/`2`, then the alignment check on `0x28`. Returns 0, or 1 (bad magic), 2 (bad version), 4 (misaligned) |
| `0x15ae98` | (link) | rebases the header offsets, resolves each symbol by kind (a jump table on `+0x0A`; imports go through `0x15a648(name, hash)`), then applies the packed local relocations from `0x34` |
| `0x15b448` | `snDllLoaded(header, out)` | header check → link → `0x15b288(name, header)`, which probably registers the module (its result indexes 12-byte slots at `0x35ed98`) → call the constructors at `0x18` |
| `0x15b590` | `snDllUnload` | calls the destructors at `0x1C`, then `0x15b370` and `0x15acd8` (not traced) and `snDllCacheFlush` |
| `0x15b6b0` | `snDllMove` (dst, src, out) | unloads the module at `src`, copies `src+0x2c` bytes (the file size) to `dst`, links it there and stores `0x20` into `out`. No `jal` in the executable calls it (**confirmed**, a scan of every `jal`) |
| `0x15b828` | `snDllGetFunctionAddress` | not traced |
| `0x15b8b8` | `snDllGetFreeMemory` | returns the module's rebased header `0x38`, or `base + 0x2c` when it is zero |

Local relocation types 0–3 are the four cases of the
loader's switch on `code & 3` (type 0 is passed on as ELF type 6,
`R_MIPS_LO16`), which matches the table below.

## Which overlay the game loads

**Overlay files (confirmed).** The code at `0x10babc` (in the sequencer,
after `FC_EURO_EVCOM::CFcEuro_SeqSub::GetBranch`) takes an overlay index
0–7 (it rejects 8 and above) and reads row `index × 24` of a table at
`0x34da18`:

| Index | File | `+0x08` | `+0x10` | `+0x14` |
|---|---|---|---|---|
| 0 | `simprg.rel` | 1 | 2 | 5 |
| 1 | `gameprg.rel` | 1 | 2 | 5 |
| 2 | `movieprg.rel` | 1 | 3 | 0 |
| 3 | `saveprg.rel` | 1 | 3 | 0 |
| 4 | `ceditprg.rel` | 1 | `0x40000003` | 0 |
| 5 | `vsprg.rel` | 1 | 3 | 0 |
| 6 | `yrstprg.rel` | 1 | `0x40000003` | 0 |
| 7 | `testprg.rel` | 1 | 3 | 0 |

Each row is `{u32 5, char* file, u32, u32 0, u32, u32}`, ending with a
`{0, -1}` row. `+0x00`, `+0x04`, `+0x08` and `+0x10` go to the
`CFcEuro_FileResource` constructor (`0x10cdb0`). When `+0x14` is positive,
`fcEuro_ReflashHeapBlock(+0x14)` runs first. The meanings of those three
fields aren't traced. Once the file is read,
`CFcEuro_FileResource::SetupDll` (`0x10dd08`) calls
`snDllLoaded(buffer, NULL)` and sets the resource's state byte `+0x124`
to 7 if it fails. `netprg.rel` and `debugprg.rel` aren't in the table,
and no module uses them, so the retail game never loads them.

**Modules (confirmed).** Every screen or mode is a sequencer module
started with
`FC_EURO_MODULE::fcEuroModule_Entry(eMODULE id, setup function, priority, …)`
(`0x10eea0`). The code at `0x10b198` looks the id up in three tables of
`{u32 setup function, u32 priority}`:

| Module ids | Table | Entries |
|---|---|---|
| 0–69 | `0x34d7e8 + 8 × id` | 70 |
| 70 | the wild card (below) | – |
| 71–129 (`0x47`–`0x81`) | `0x34d5f8 + 8 × (id − 0x47)` | 59 |
| 171–173 (`0xab`–`0xad`) | `0x34d7d0 + 8 × (id − 0xab)` | 3 |

The setup functions are imports, filled in by the executable's `R_MIPS_32`
relocations, so each id's overlay is the one that exports its setup
function. Every one resolves (`python SRC/sles_disasm.py
ISO/SLES_541.51 relocs pSetup`):

| Overlay | Module ids |
|---|---|
| `SLES_541.51` | 0, 1 Dummy |
| `SIMPRG` (58) | 3 MatchResult, 8 Office, 9 ClubHouse, 10 OwnerRoom, 11 Information, 12 BGControl, 13 SideMenu, 14 Event, 15 PersonnelAffairsMenu, 20 UniformEdit, 22 MeetingPlayer, 23 MeetingStaff, 24 SimRoot, 25 Practice, 26 Tactics, 28 SelectSecretary, 31 Talk, 33 SeasonEnd, 34 MonthEnd, 35 MatchMenu, 36 PlayAcrobata, 37–38 ScoutingMenu, 39 Schedule, 40 PublicRelations, 41 News, 42 Institution, 43 Mail, 50 Youth, 51 SelectCaptain, 52 GameIncome, 53 PracticeExecute, 54 SelectUniformNumber, 55 Sponsor, 56 Account, 57 Business, 59 Option, 61 TicketSet, 62 Broadcast, 64 ManaPlan, 66 ForcedDismissPlayer; also 83 PersonalAffairs, 124 Goods, and repeats 75, 79, 86, 92, 98–100, 102, 109–112, 118, 120, 121 |
| `GAMEPRG` (4) | 6 Game, 171 StadiumViewer, 172 Game, 173 ShimizuTest |
| `MOVIEPRG` (4) | 29 SelectLanguage, 30 SelectVideoMode, 44 Logo, 45 Title |
| `SAVEPRG` (8) | 47 Load, 48 Save, 65 BootCheck, 67 NewGameInstall, 68 CheckActionPlayerData, 125 Hdd, 126 HddUtil, 127 BootCheck |
| `CEDITPRG` (15) | 2 HomeSelect, 4 SelectTeamColor, 5 SelectTeamStyle, 7 CheckClubEdit, 16 OwnerNameEntry, 17 ClubEditMenu, 18 EmblemEdit, 19 FlagEdit, 21 TeamNameEntry, 27 InitialPersonnelAffairs, 49 ClubEditBG, 85, 87, 88, 91 |
| `VSPRG` (2) | 58 VSModeRegulation, 60 VSModeScheduleTop |
| `YRSTPRG` (5) | 32 StaffContract, 46 PlayerContract, 63 PlayerEdit, 105, 115 |
| `TESTPRG` (34) | 69 Launcher, 71 BpinfoCheck, 72 Test3D, 73 ModelViewer, 74 TestCse, and developer tests such as 76 InoueTest, 77 SakaueTest, 89 SugioTest, 93 SeasonEndTest, 104 CharacterViewer, 107 AcrobataViewer, 113 CseViewer, 128 UniformViewer, 129 TalkCheck |

Ids 0–68 are the game's own screens, and 69 is the `TESTPRG` launcher. Of
71–129, 33 are test and viewer modules and 22 repeat the setup function of
a module in 0–68 (for example 75 BGControl and 92 Talk). Four (83
PersonalAffairs, 124 Goods, 125 Hdd, 126 HddUtil) are used only in this
range. The priority is 1 for 128 entries, 2
for the Dummy modules and 0 for both BGControl entries.

**Module 70, the wild card (confirmed).** Module 70 is a slot for "the
module queued by the last event", not a module of its own.
`fcEuroModule_SetupWildCardModule(eMODULE id, int* args)` (`0x10f028`)
stores an id at `0x34df08` and 16 argument words at `0x34df10`.
`fcEuroModule_GetWildCardModule(int* args)` (`0x10f060`) copies the
arguments out and returns the id, which is then looked up in the 0–69
table. At start-up the id is 0 (Dummy) and the arguments are 0.

Only `SIMPRG` sets it, always from the event system, and then sets
`+0x54 = 1` on the object `0x128f70` returns (probably "switch to the wild
card"):

| Site | Module queued | From |
|---|---|---|
| `0x12a470` (zeroed args) | 31 Talk, 51 SelectCaptain, 63 PlayerEdit, 54 SelectUniformNumber, 66 ForcedDismissPlayer, 28 SelectSecretary, 61 TicketSet | end-of-event code at `0x12a500`–`0x12aa14` (function bounds not traced), which checks the event's data (e.g. the message reference at `+0x18`) and calls `jmTalk_SetTalkType(7)` before a Talk |
| `0x12a9f8` | 41 News (argument word 7 set to 1 on one path) | the same code |
| `0x134054` (zeroed args) | 66 ForcedDismissPlayer | the constructor of EVENT handler type 65 (`0x134020`) |

So an event can end by opening a management screen, for example a forced
player dismissal or the captain selection. The EVENT record's scene type
(`+0xe0`…) picks which one; see
[`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#scene-types). The wild
card never queues an id
above 69, so it's not a route to the test modules. Only
`RootLauncherSeq.sqb` starts the launcher (69) and the test modules,
and the retail boot skips it
([`SQB_FORMAT.md`](SQB_FORMAT.md#the-developer-launcher)).

## Local relocations (packed)

These are sites that only need the load base added. The list is a byte
stream:

```text
code >= 4:   pos += code & ~3              (delta, multiple of 4, 4..252)
code <  4:   pos  = next u32 (LE)          (absolute; the list is not sorted)
type = code & 3:  0 = LO16, 1 = HI16, 2 = J26 (j/jal), 3 = W32 (data word)
end:         00 00000000
```

Every HI16 site is a `lui` and every J26 site is a `j`/`jal`. LO16 sites
are the immediate of `addiu`, `lw`, `sw`, `lwc1`, `swc1`, `ldc1`, `lbu`,
... As in
ELF, each LO16 pairs with the most recent HI16 in list order, and the stream
reorders sites so that each `lui` comes just before its low halves. The
target is `(hi << 16) + sext(lo)`. That's how `snr2.py xref` finds, for
example, the two loads of the SOUNDDAT offset table at `GAMEPRG:0x248540`
(`0x9BDC`, `0x9C90`).

The ten overlays in the PAL release (`snr2.py info`):

| Overlay | Local relocs | Ext relocs | Symbols (imp / exp / weak) |
|---|---|---|---|
| CEDITPRG | 3,106 | 2,798 | 653 / 11 / 0 |
| DEBUGPRG | 3,346 | 390 | 97 / 6 / 0 |
| GAMEPRG | 76,197 | 9,533 | 1,134 / 5 / 0 |
| MOVIEPRG | 6,969 | 1,037 | 391 / 11 / 0 |
| NETPRG | 16 | 34 | 4 / 0 / 0 |
| SAVEPRG | 4,187 | 8,234 | 410 / 16 / 0 |
| SIMPRG | 64,143 | 36,529 | 2,073 / 524 / 30 |
| TESTPRG | 5,097 | 3,501 | 747 / 718 / 329 |
| VSPRG | 2,264 | 1,834 | 368 / 2 / 0 |
| YRSTPRG | 6,228 | 6,024 | 627 / 7 / 0 |

Each overlay's main export is its sequencer entry point, e.g.
`pSetupGameModule__11GAME_MODULE...` at `GAMEPRG:0x998`.

## C++ classes

The overlays' local functions have no names, but their polymorphic
classes keep GCC 2.x run-time type information, which names them
(**confirmed** from the code, for example `fb::IntentionFeedPass` in
`GAMEPRG.REL`):

- The class name is a mangled string such as `Q22fb17IntentionFeedPass`
  (`fb::IntentionFeedPass`).
- The class's type-info function (`0x22e3d0`) first initialises its
  base's type info if needed (loading the base's name), then its own
  (loading its own name), and returns the type-info object. So the last
  name a type-info function loads is its class's.
- The vtable is a list of 8-byte entries `{u32 0, u32 function}`. The
  second entry points to the type-info function (`0x2546d4`); the entries
  after it are the virtual methods (`0x2546ec` is `0xde6e0`, the reader
  of the feed-pass tendency). An abstract method is a null entry or an
  imported `__pure_virtual`.

`snr2.py classes` lists every class found this way with its vtable and
methods (**empirical** counts, the same in the Japanese release except
where noted):

| Overlay | Classes with a vtable | Type-info functions |
|---|---|---|
| CEDITPRG | 18 | 19 |
| DEBUGPRG | 3 | 3 |
| GAMEPRG | 408 | 419 |
| MOVIEPRG | 8 | 9 |
| NETPRG | 0 | 0 |
| SAVEPRG | 38 (JP 37) | 42 (JP 41) |
| SIMPRG | 382 (JP 385) | 405 (JP 404) |
| TESTPRG | 40 | 40 |
| VSPRG | 7 | 7 |
| YRSTPRG | 35 | 39 |

`snr2.py callers` uses them to say which class's code makes each call to
a function: the class whose vtable holds the calling function, else the
class of its callers, level by level (up to 8). Function starts are
taken from call targets, vtable entries and stack-frame prologues; other
pointers into code are mostly `switch` jump-table cases. A function
that only virtual calls reach, or that sits in shared code, gets no
class, and then the nearest vtable method before it is shown. An
optional namespace (`fb`) keeps only that namespace's classes, so that a
generic caller such as `match::MatchManager` doesn't hide them. It also
shows the constant each call passes in `$a1`. See
[`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#who-reads-each-parameter) for its
use on the match's parameter getter.

## Reading an overlay in Ghidra

`snr2.py dis` uses Capstone, which has no R5900 mode: `lq`/`sq`, the MMI
set and the VU0 macro-mode instructions come out as other MIPS
extensions or as raw words, and it cannot decompile. Ghidra with the
Emotion Engine extension reads them (language `r5900:LE:32:default`).
`python SRC/snr2.py ghidra` prepares an overlay for it:

| File | Holds |
|---|---|
| `<name>.img` | the linked image (the file up to the external relocation table, base 0), with every external relocation applied against a stub block after it (64 KiB aligned, one `jr $ra; nop` of 16 bytes per symbol), so a call to an import goes to a stub named for the import |
| `<name>.tsv` | the names to apply, one per line: `stub` (an import, with its `SLES_541.51` address when `--sles` is given), `func` (a vtable method as `Class::vfnN`, or a type-info function), `label` (an export or a vtable) |

The local relocations need nothing, because the image is linked at base
0, so a local call already points at its target. For `GAMEPRG.REL` the
export applies all 9,533 external relocations (**empirical**: 4,497
calls, 3,634 data words, 609 `HI16` and 793 `LO16`) and names 1,134
imports, 413 labels and 5,080 methods.
`SRC/ghidra/ApplySnr2.java` applies the table. Ghidra 12.2 with
ghidra-emotionengine-reloaded 2.1.39 is the tested pair:

`analyzeHeadless` (`analyzeHeadless.bat` on Windows) is in the
`support` folder of the Ghidra install. Put that folder on your PATH, or
type the full path to it in the command below. The tools never run
Ghidra themselves and hold no install path. On Windows the
`.bat` splits `-scriptPath` at a `;`, so give it one folder: copy any
script of your own next to `ApplySnr2.java`.

```bash
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL out --sles ISO/SLES_541.51
analyzeHeadless <project dir> <project> -import out/GAMEPRG.img \
    -loader BinaryLoader -loader-baseAddr 0x0 -processor r5900:LE:32:default \
    -scriptPath SRC/ghidra -preScript ApplySnr2.java out/GAMEPRG.tsv
```

**The Japanese release** (2026-12-13, **empirical**). For the Japanese
`GAMEPRG.REL` the export applies 9,483 external relocations and names
1,128 imports, 413 labels and 5,080 methods. Every import resolves to
an address in `SLPM_663.16`, and the labels and methods have the same
names as PAL's. The imports differ in eight PAL names and two Japanese
ones:

- Two are the same function with one argument fewer:
  `GetString__3MsgQ23Msg5eTYPEUi` (PAL's ends `Uib`, with a `bool`)
  and `ConvertHanToZen__Q24font13CFont_fc_euroPcPCc` (PAL's ends
  `PcPCci`, with an `int`).
- `SetGameScore__Q25Param8PlGiTaskii` and `setHeapSwitch__7CLoaderb`
  are imported by PAL's overlay only; the Japanese executable has
  neither.
- `nnSetProjectionPXPlusPS2` and `scene_draw__Q25SCENE13CCameraMotion`
  are in both executables, but only PAL's overlay imports them.
- `g_matchPlaySpeedLevel` and `_11FC_EURO_PAD$eKEY_ANY` are data
  imported by PAL's overlay only. `sles_disasm.py syms` lists
  functions, so whether the Japanese executable defines them is not
  checked.

Both were imported into Ghidra 12.2 and analysed (Claude's run,
2026-12-13). `ApplySnr2.java` applied every name on both, none
skipped, and the two read the same way:

| | PAL | Japanese |
|---|---|---|
| Functions after analysis | 12,618 | 12,597 |
| Of them with Ghidra's default name (`FUN_`) | 8,981 | 8,966 |
| Functions named in `fb::` | 1,232 | 1,232 |
| Imports called, and the calls to them | 838 of 1,134, 4,490 calls | 834 of 1,128, 4,449 calls |

Leave out `-noanalysis` to let Ghidra analyse (the functions the script
creates seed it), or add it to name only. Keep the project outside the
repo: it holds game code. Ghidra's reading of VU0 code and its
decompiler output are inferred, like any decompile, and a finding taken
from it is labelled so ([`MATCH_AI.md`](MATCH_AI.md) uses it for
`0xf7e00`).

### The executable and an overlay in one program

The image above stops at a stub for each import, so a call into the
executable shows a name but not the code behind it. The executable and
an overlay can instead share one Ghidra program, as they share memory in
the game: Ghidra's own ELF loader reads `SLES_541.51`, and the overlay
is added as a memory block at its load address, linked the way the game
links it. Its calls then land on the executable's functions, which the
decompiler follows like any other.

| Command | Writes |
|---|---|
| `sles_disasm.py <exe> ghidra <outdir>` | `<exe>.tsv`: every defined symbol of the `.sndata` table (`func` in `.text`, `label` elsewhere); the imports and link-time values such as `_stack_size` are left out |
| `snr2.py ghidra <REL> <outdir> --sles <exe> --base <hex>` | `<name>.img` linked at `<hex>`, and `<name>.tsv` with absolute addresses. An import the executable exports points at its address there; only the others (the sibling overlays' names) get a stub |

`--base c75000` is where `SIMPRG.REL` and `GAMEPRG.REL` were seen in
PCSX2 (**empirical**, [`RAM_MAP.md`](RAM_MAP.md#still-unknown)). The
other overlays' load addresses and the Japanese ones are not known, so
for them the base is a convention: the code reads the same at any base
that clears the executable (which ends at `0x5f95f4`, its `.bss`).

The linking follows the game's linker (**confirmed** from the code):

| Address | Symbol | What it shows |
|---|---|---|
| `0x15af4c` | (in the link routine `0x15ae98`) | the external relocations are linked first, then the local list (`0x15b018`) |
| `0x15b090` | (in the link routine) | a HI16 adds its own half to the low half of the next LO16 in the list, skipping any HI16 in between, and adds the base |
| `0x15a7d4` | (the patch helper `0x15a6f8`) | a HI16 stores `(value + 0x8000) >> 16`; a site holding a `break` is left alone |
| `0x15b078`, `0x15b118`, `0x15b144` | (in the link routine) | a LO16 adds the base to its half, a J26 to its target, a W32 to its word |

For every PAL overlay at `0xc75000` (**empirical**, `snr2.py ghidra
--base`), every external and every local relocation links. The imports
that point into the executable:

| Overlay | Imports into the executable | Stubs (another overlay's names) |
|---|---|---|
| CEDITPRG | 442 of 653 | 211 |
| DEBUGPRG | 97 of 97 | 0 |
| GAMEPRG | 1,134 of 1,134 | 0 |
| MOVIEPRG | 379 of 391 | 12 |
| NETPRG | 4 of 4 | 0 |
| SAVEPRG | 409 of 410 | 1 |
| SIMPRG | 2,070 of 2,073 | 3 |
| TESTPRG | 620 of 747 | 127 |
| VSPRG | 342 of 368 | 26 |
| YRSTPRG | 568 of 627 | 59 |

The Japanese `GAMEPRG.REL` links all 1,128 of its imports into
`SLPM_663.16`.

`AddOverlay.java` adds the block (readable, writable and executable,
like the heap block the game loads it into) and applies its names
through `ApplySnr2.java`, which must sit in the same folder. Give both
as pre-scripts, so the analysis covers the two together:

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 ghidra out
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL out --sles ISO/SLES_541.51 --base c75000
analyzeHeadless <project dir> <project> -import ISO/SLES_541.51 \
    -processor r5900:LE:32:default -scriptPath SRC/ghidra \
    -preScript ApplySnr2.java out/SLES_541.51.tsv \
    -preScript AddOverlay.java out/GAMEPRG.img 0xc75000 out/GAMEPRG.tsv
```

PAL `SLES_541.51` with `GAMEPRG.REL` (Claude's run, 2026-12-19, Ghidra
12.2 with ghidra-emotionengine-reloaded 2.1.39, about four minutes of
analysis):

| | Count |
|---|---|
| Executable names applied | 12,614 functions and 2,436 labels, none skipped |
| Overlay names applied | 5,080 methods and 413 labels, none skipped |
| Functions in the executable after analysis | 14,169 (1,546 with Ghidra's default name, `FUN_`) |
| Functions in the overlay after analysis | 11,489 (8,986 `FUN_`) |
| Calls from the overlay | 34,130: 29,639 within it and 4,491 to 839 functions of the executable, every one named; none to an address with no function |

That is one call and one function more than the stub image reached
(4,490 calls to 838 imports), and a data import reads as the
executable's own label (a call
to `fcEuroPad_IsPress__11FC_EURO_PADiQ211FC_EURO_PAD4eKEY` passes
`_11FC_EURO_PAD_eKEY_ANY`). Ghidra's ELF loader warns that the
executable's `.DVP.overlay` sections (VU microcode) are not byte-mapped
and leaves them out of the label pass; the EE code is unaffected. The
calls the other way, the executable's 323 sites that call or reference
overlay code (`sles_disasm.py relocs`), stay unlinked.

## Still unknown

- Whether anything calls `snDllGetFreeMemory` (no `jal` to `0x15b8b8` or
  `snDllMove` `0x15b6b0` exists in the executable), and whether any
  overlay was ever linked with a non-empty `0x20` array: both callers of
  `snDllLoaded` (`0x10dd1c`, `0x10dfb0`) pass a null out pointer, so
  nothing reads it.
- Where the overlay index passed to the loading code at `0x10babc` comes
  from, and so which modules load which overlay at runtime. The module
  table gives the static answer.
- What the overlay table's `+0x08`, `+0x10` (bit 30 set for `ceditprg` and
  `yrstprg`) and `+0x14` fields mean.
- Local functions have no names; only exports and the call sites of imports
  do. Polymorphic classes are named through their type information
  ([above](#c-classes)), but not their methods.

## Checking the claims

```bash
python SRC/snr2.py info   ISO/DLL/GAMEPRG.REL                      # header, exports, checks
python SRC/snr2.py syms   ISO/DLL/GAMEPRG.REL SNDF_ --sles ISO/SLES_541.51
python SRC/snr2.py relocs ISO/DLL/GAMEPRG.REL 9bd0 9c48            # every site in a range
python SRC/snr2.py xref   ISO/DLL/GAMEPRG.REL 248540               # who references an address
python SRC/snr2.py xref   ISO/DLL/GAMEPRG.REL g_pFileManager       # ... or an import
python SRC/snr2.py dis    ISO/DLL/GAMEPRG.REL 9bd0 30 --sles ISO/SLES_541.51
python SRC/snr2.py classes ISO/DLL/GAMEPRG.REL Intention           # classes, vtables, methods
python SRC/snr2.py callers ISO/DLL/GAMEPRG.REL 9bdb8 fb            # each call, its $a1, the fb:: class
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL out --sles ISO/SLES_541.51   # image and names for Ghidra
python SRC/snr2.py ghidra ISO_JP/DLL/GAMEPRG.REL out_jp --sles ISO_JP/SLPM_663.16   # the same for the Japanese release
python SRC/sles_disasm.py ISO/SLES_541.51 relocs pSetup            # the module setup functions and their overlays
python SRC/sles_disasm.py ISO/SLES_541.51 addr 10babc 20           # the overlay-table lookup
```

`dis` labels imports as `%hi(name)` / `%lo(name)` / `name`, adding
`@address` in `SLES_541.51` when `--sles` is given, and shows every local
site's resolved target.
