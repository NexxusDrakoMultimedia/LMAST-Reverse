<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Let's Make A Soccer Team Reverse Engineering Project

Reverse-engineering notes and tools for the PAL PS2 release of
**Let's Make a Soccer Team!** (`SLES_541.51`), and the mod built with
them, the [LMASTER Mod](DOC/LMASTER_MOD.md): fixes for what the release
cut or broke, real names, a third tier and a harder economy. The
tools read the Japanese release (SLPM-66316) too.

The repo has two halves:

- [`DOC/`](DOC): one spec per file format, recording what each field means
  and how it was worked out.
- [`SRC/`](SRC): standalone Python tools that parse, check and convert those
  formats.

Every layout claim in the docs is labelled either **confirmed**, with the
game-code address of the routine that proves it, or **empirical**, meaning it
was inferred from the data and checked against every file on the disc.

No game data is included. You need your own copy of the disc.

## Start here

| You want to | Read |
|---|---|
| play a mod someone made | [`INSTALL.md`](INSTALL.md): checking your disc, applying a patch, keeping your saves safe |
| make a mod, or edit a career | [`USAGE.md`](USAGE.md): the mod editor and the save editor, tab by tab. Set the project up first ([Requirements](#requirements) and [Setup](#setup) below) |
| know what a file or system does | the [documentation index](#documentation-index) below; [`GOALS.md`](GOALS.md) shows how far each folder of the disc has got |
| use or write a tool | the [tool tables](#tools) below, and [`AGENTS.md`](AGENTS.md) for the conventions |
| help | [`CONTRIBUTING.md`](CONTRIBUTING.md), and "Next up" in [`TODO.md`](TODO.md) |
| test something in the game | [`TESTING.md`](TESTING.md): the checks only a person playing can make, and how to report them |

**Sister project:**
[VPF-Reverse](https://github.com/NexxusDrakoMultimedia/VPF-Reverse)
reverse-engineers *Virtua Pro Football* (`SLES_541.53`), which runs on the
same engine and whose edit players this game imports
([`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md)). Formats the two games
share are documented here first, and VPF-Reverse builds on them.

## Where the project stands

The long-term aim is GUI tools for editing the game's data to build
mods, and most of that is here now. Every folder on the disc has a doc
and nearly every file type is parsed. The data a starting-season mod
changes has writers and editor tabs, and edited files go back on a disc
that boots. A mod is shared as an xdelta patch against the player's own
disc, and the LMASTER Mod is the first one built this way. What is left
is mostly field meanings (each doc's "Still unknown" list), a few more
editor tabs, and the checks in the game that only a person can make.
[`GOALS.md`](GOALS.md) has the plan and where each stage stands,
[`TODO.md`](TODO.md) the next tasks and [`DONE.md`](DONE.md) what is
finished.

## Repository map

| Path | Holds | In git |
|---|---|---|
| [`DOC/`](DOC) | the notes: one doc per file format, folder and system (the [index](#documentation-index)) | yes |
| [`SRC/`](SRC) | the Python tools (the [tables](#tools)), and the CSV tables some of them read: `realnames.csv`, `realnames_phrases.csv`, `reallevels.csv` (the real players' levels of `--mod real-levels`), `grounds.csv`, `kits.csv`, and `realnames_ja_draft.csv` (the Japanese real names `realnames.py apply` writes on the Japanese release; a draft, still to be checked by a reader of Japanese), `text_fixes.csv` and `editor_labels.csv` (the other languages' text of `retail-text` and `player-editor`, read by `patch_disc.py`), `owner_text.csv` (every message `owner-pronouns` rewrites so the game speaks of you as they/them, read by `patch_disc.py`), `teamstats.csv` (the draft text of the Team Stats page, [`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md#adding-a-page)), `cutscenes.csv` (the text of the scenes `cut-scenes` restores, [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#restored-scenes)); the two flag SVGs `intro.py` and `docsite.py` draw; and the Ghidra scripts `ghidra/ApplySnr2.java`, which applies the names `snr2.py ghidra` and `sles_disasm.py ghidra` write, and `ghidra/AddOverlay.java`, which adds a linked overlay to the executable's program, and `ghidra/Decomp.java` and `ghidra/DecompRange.java`, which decompile functions to a text file ([`GHIDRA.md`](DOC/GHIDRA.md)) | yes |
| [`PNACH/`](PNACH) | the PCSX2 widescreen patch ([`WIDESCREEN.md`](DOC/WIDESCREEN.md)) | yes |
| top folder `.md` files and `LICENSE` | the guides: [`INSTALL.md`](INSTALL.md) for players, [`USAGE.md`](USAGE.md) for the editors, [`GOALS.md`](GOALS.md), [`TODO.md`](TODO.md), [`DONE.md`](DONE.md), [`TESTING.md`](TESTING.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CONTRIBUTORS.md`](CONTRIBUTORS.md), [`SPONSORS.md`](SPONSORS.md) (the Ko-fi supporters `credits.py` adds to the credits roll), [`COMMUNITY_LEGENDS.md`](COMMUNITY_LEGENDS.md) (the Discord members who become player-editor legends) and [`AGENTS.md`](AGENTS.md) (`CLAUDE.md` points Claude Code at it) | yes |
| `wrangler.jsonc` | the docs site's Cloudflare Workers settings: it uploads `site/`, which `docsite.py build site` writes | yes |
| `ISO/`, `DAT/` | your disc: its files in `ISO/` (`SLES_541.51`, `DLL/`, `AUDIO/`, `DATA.CVM`) and the decrypted `DATA.ISO`, and the contents of `DATA.ISO` in `DAT/`, which is what most tools read | no: game data, never committed |
| `ISO_JP/`, `DAT_JP/` | the same for the Japanese release (optional) | no: game data |
| `mod/` | the editor's default mod folder: the edited game files | no: game data |
| `.regress/` | `regress.py`'s baselines, which list file names and counts from your disc | no |
| `.cache/` | `save.py`'s recorded field list and `gamever.py`'s address results | no |
| `names/` | the name tables `mbb.py names` writes for you to fill in | no |
| `dist/` | the standalone programs `makeexe.py build dist` makes | no |
| `site/` | the docs site `docsite.py build site` writes | no |
| `*.iso`, `*.cso`, `*.zso`, `*.chd`, `*.xdelta` in the top folder | disc images (the Redump dump, built test discs) and patches | no |

## Disclaimer

AI usage disclosure: This project follows the [0RWX](https://0rwx.com/)
framework at level **EXECUTE (AI:X)**, which 0RWX calls AI made. Claude
(by Anthropic) did most of the making here: the reverse engineering, the
tools and the docs. I (Nexxus) set the direction, run the in-game tests
and review every change ([`CONTRIBUTORS.md`](CONTRIBUTORS.md) credits
everyone else).

I'm not anti-AI, and I'm not pro-AI either. I'm pro choice: you get to
decide what you're comfortable with, and this disclosure is here to help
you do that. If generative AI really isn't your thing, that's fair, and
this project probably isn't for you. And if you're bringing far-right
politics along, this isn't the place for you either.

## Requirements

- Python 3 (developed on 3.13; the oldest version that works hasn't been checked), standard library only for most commands. `editor.py` and
  `saveedit.py` use `tkinter`, which ships with Python.
- `pip install pillow` for everything that reads or writes a picture: the
  PNG commands (`svr`, `csp`, `zbf`, `font`), the textures in `ninja.py`'s
  exports, `replace` in `acrobata.py` and `packdata.py`, `texmap.py`,
  `fontmod.py`, `titlebanner.py`, `posbadges.py`, `intro.py`,
  `nexxussponsors.py` and the `patch_disc.py` options that use them
  (`--realism`, `--font`, `--logos`)
- `pip install capstone` for disassembly (`sles_disasm.py dis` and `addr`,
  `snr2.py dis`)
- `pip install pyinstaller` for `makeexe.py`, which packs the editors
  and the randomizer as programs that need no Python (6.22.3 tested)
- Optional: Ghidra 12.2 with ghidra-emotionengine-reloaded 2.1.39, to
  read and decompile the game code ([`GHIDRA.md`](DOC/GHIDRA.md)); no
  tool runs it
- A TrueType face (such as Roboto Condensed) for `fontmod.py`,
  `titlebanner.py`, `posbadges.py` and `intro.py`, and Noto Sans JP for
  `fontmod.py` on the Japanese release; neither is in the repo
- Python 3.14 or later to read a CHD made with zstd compression
  ([`chd.py`](SRC/chd.py))

## Setup

The tools expect the layout in the [repository map](#repository-map):
your disc's files in `ISO/` and their extracted contents in `DAT/`
(`ISO_JP/` and `DAT_JP/` for the Japanese release). Everything built
from the disc is git-ignored, and none of it may be committed.

Put a dump of the disc that matches Redump
([disc 12334](https://redump.info/disc/12334/), SLES-54151 v1.01) in the repo
root, then run:

```bash
python SRC/extract_disc.py all "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso"
```

[`extract_disc.py`](SRC/extract_disc.py) checks the image's size, CRC-32, MD5
and SHA-1 against Redump, extracts the disc filesystem into `ISO/`, decrypts
`ISO/DATA.CVM` into `ISO/DATA.ISO`, and extracts that into `DAT/`. Nothing is
mounted. Re-running skips files that are already there. `*.iso` files in the
repo root are git-ignored.

To do the same by hand:

1. Copy the disc's files, including `DATA.CVM`, into `ISO/`. Leave
   `DATA.CVM` unmodified.
2. Decrypt the archive. Only its ISO9660 table of contents is encrypted, and
   the key recovered from the running game is the default:

   ```bash
   python SRC/rofs_decrypt.py ISO/DATA.CVM ISO/DATA.ISO
   ```

3. Extract it into `DAT/` (or mount it and copy its contents):

   ```bash
   python SRC/extract_disc.py extract ISO/DATA.ISO DAT
   ```

The decryption and key recovery are covered in
[`DATA_CVM_EXTRACTION.md`](DOC/DATA_CVM_EXTRACTION.md) and
[`LMAST_DATA_CVM_INFO.md`](DOC/LMAST_DATA_CVM_INFO.md).

### The Japanese release (optional)

The tools also read the Japanese release, *Pro Soccer Club o Tsukurou!
Europe Championship* ([disc 30266](https://redump.info/disc/30266),
SLPM-66316 v1.05). `extract_disc.py` recognises its dump and extracts it
to `ISO_JP/` and `DAT_JP/` (git-ignored):

```bash
python SRC/extract_disc.py all "Pro Soccer Club o Tsukurou! Europe Championship (Japan).iso"
```

Pass those folders to any tool. The PAL files in `ISO/` must be there
too: tools give PAL addresses, and [`gamever.py`](SRC/gamever.py) finds
them in the Japanese executable and overlays. `patch_disc.py` patches a
Japanese disc too, and all four LMASTER editions build for it (with
`--dat DAT_JP` where PAL takes `--dat DAT`); a few switches leave that
release alone and say so.
[`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc)
lists what each switch does there.

### Troubleshooting

These are messages the tools print, and what they mean.

- **`--mod third-tier needs --copies (and --dat)`**: `patch_disc.py`
  refuses a switch that changes files the game also loads from
  `PRELOAD/` unless you pass `--copies --dat DAT`. `python
  SRC/patch_disc.py switches` marks each such switch "needs --copies";
  every edition but lite holds some.
- **`realism skipped` or `modern-font` and `title-banner` skipped**: the
  pack or the font file wasn't found. Pass `--realism <the pack's folder>`
  (or clone LMAST-Realism beside this repository) and `--font <file>`;
  `patch_disc.py` also looks in a LMASTER-Mod clone's `fonts` folder and in
  the system fonts. **`nexxus-sponsors skipped`** is the same for the
  Nexxus logos: pass `--logos <folder>` or clone LMASTER-Mod beside this
  repository.
- **no baseline (run bless)**: `regress.py run` compares with
  a saved output in `.regress/`, which isn't in git. Run `bless` from a clean
  checkout first. A `!!` line that disappears is a failure too, so don't
  bless to make a diff go away.
- **Garbled text or a `UnicodeEncodeError` on Windows**: Python's console is
  cp1252, so set `PYTHONIOENCODING=utf-8` when a tool prints game text.
- **Edit Emblem freezes after a kit edit**: seen on discs built with
  `skip-tutorial`. Test it on a disc built without that switch
  ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)).

## Tools

All tools run from the repo root as `python SRC/<tool>.py <command> ...`.
Running a tool with no arguments prints its full usage. Most commands accept
either files or directories, and `info` parses every matching file and marks
anything that doesn't fit the documented layout with `!!`. Search for them
with, for example, `python SRC/tbb.py info DAT | grep '!!'`.

### Disc image

| Tool | Reads | Does |
|---|---|---|
| [`extract_disc.py`](SRC/extract_disc.py) | a disc image | checks it against Redump (PAL or Japanese), extracts its files, decrypts `DATA.CVM` and extracts `DATA.ISO`, without mounting anything (`all`; `verify`, `list` and `extract` do one step each) |
| [`discsetup.py`](SRC/discsetup.py) | a disc image | the same as `extract_disc.py all` in a window (`open`). The two editors open it when the game's files aren't there yet, or an extraction was cut short; `status` says which releases are here |
| [`rofs_decrypt.py`](SRC/rofs_decrypt.py) | `ISO/DATA.CVM` | decrypts the table of contents into a plain `DATA.ISO`, with the key derived from the `CVMH` header |

### Game code

| Tool | Reads | Does |
|---|---|---|
| [`sles_disasm.py`](SRC/sles_disasm.py) | `ISO/SLES_541.51` | recovers about 12,600 symbol names from the `.sndata` export table and disassembles with labels, naming the 323 sites that call or reference overlay code (`relocs`), lists every call and reference to a function, in the executable and the overlays, each named by the function it sits in, unnamed ones included (`callers`), and lists the developers' field table: the source names, ranges and offsets of about 170 structures' members (`fields`); writes the names as a table for Ghidra (`ghidra`) |
| [`snr2.py`](SRC/snr2.py) | `ISO/DLL/*.REL` | parses the SN Systems overlays: header, symbols, relocations, xrefs, annotated disassembly; C++ classes from their type information (`classes`) and which class makes each call to a function (`callers`); an image with its relocations applied and a name table for Ghidra (`ghidra`), or one linked at its load address beside the executable (`ghidra --base`) |
| [`gamever.py`](SRC/gamever.py) | `ISO/`, `ISO_JP/` | tells the builds apart and finds a PAL address or constant in another build's executable or overlay; `check` lists every address the tools use |

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 dis TblData
python SRC/sles_disasm.py ISO/SLES_541.51 relocs Talk_
python SRC/sles_disasm.py ISO/SLES_541.51 callers pwkGen_GetDifficultyPointer
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 12e000 40 --sles ISO/SLES_541.51
```

`--sles` resolves an overlay's imports to their addresses in the main
executable.

Capstone has no R5900 mode, so a few EE-only opcodes (`lq`/`sq`, MMI,
VU0 macro mode) disassemble as unrelated MIPS instructions. For code that
uses them, `snr2.py ghidra` prepares an overlay for Ghidra with the Emotion
Engine extension ([`GHIDRA.md`](DOC/GHIDRA.md) sets it up;
[`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#reading-an-overlay-in-ghidra) has the image).
With `sles_disasm.py ghidra` and `snr2.py ghidra --base`, the executable
and an overlay load into one Ghidra program, so the overlay's calls land
on the executable's named code
([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#the-executable-and-an-overlay-in-one-program)).

### Archives and tables

| Tool | Formats | Doc |
|---|---|---|
| [`pac.py`](SRC/pac.py) | BINPAC `.PAC`/`.MRG`/`.HED`, KC@P headers, PRSH (Sega PRS); rebuilds BINPACs and KC@P packs byte for byte (`roundtrip`, `replace`), and compresses PRS (`prs`, `prscheck`, `replace --prs`) | [`PAC_FORMAT.md`](DOC/PAC_FORMAT.md) |
| [`tbb.py`](SRC/tbb.py) | `TBB1`/`TBL1` parameter tables; reads and writes (all 70 files round-trip) | [`TBB_FORMAT.md`](DOC/TBB_FORMAT.md) |
| [`packdata.py`](SRC/packdata.py) | `etc::PackData` inside KC@P entries (face packs, licensed kits, edit face, cut-ins); `names` lists each head's model and texture name; `cutin` checks the cut-in pack's `CIB0` and `BMT1` (spline) blocks; `textures` lists the texture blocks, `replace` puts a same-size texture into a block (compressing the entry again and laying the pack out as the disc's are) and `roundtrip` does it for every texture | [`PLAYER_DIR.md`](DOC/PLAYER_DIR.md) |
| [`pbdata.py`](SRC/pbdata.py) | player database `PBDATA_*.PAC`: 27,950 players, 3,000 managers, 1,000 scouts (bit-packed records); list, show, CSV; writes edits (`set`, CSV `import`; every record round-trips; `--sles` re-sorts the ranking and patches the executable for rank, position and nationality edits) | [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md) |
| [`reallevels.py`](SRC/reallevels.py) | `SRC/reallevels.csv`, the real players' levels, ranks, growth types and corrected positions for `--mod real-levels`: `info` checks them against `PBDATA_EU.PAC`, `list` shows a player's, `apply` writes them into a copy with the executable to match | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-levels) |
| [`initteam.py`](SRC/initteam.py) | starting divisions, last season's order and computer-team squads (`PLRRSRC_INITTEAMDATA.TBB`, `OTEAMMEMBER.TBB`), with club names; club records, nations and stadiums; edits squad slots (`set`), club records (`setteam`), nations (`setnation`) and stadiums (`setstadium`), and swaps two clubs' places in the starting divisions and last season's results (`swap`); all five files round-trip. Also `--mod real-grounds`' writer, from `SRC/grounds.csv` (each club's real 2005-06 ground and capacity) | [`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md) |
| [`teaminit.py`](SRC/teaminit.py) | the player's new club (`TEAM_INIT_DATA.TBB`) by league and team style: squad, youth team, staff, staff lists and the rival club, named from the player database; edits records (`set`), round-trips; decodes the game's salary, transfer-fee and loan-fee limits from the executable (`limits`) | [`TEAMINIT_FORMAT.md`](DOC/TEAMINIT_FORMAT.md) |
| [`clubresult.py`](SRC/clubresult.py) | how a final place is reported (`CLUBRESULT.TBB`), one row per schedule: league, cup or not ranked, the third-place match, and the clubs a cup's round names depend on ("Champion" to "Defeated 1st Rnd"); edits fields (`set`), round-trips | [`CLUBRESULT_FORMAT.md`](DOC/CLUBRESULT_FORMAT.md) |
| [`training.py`](SRC/training.py) | the training tables (`TRAINING_LIST.TBB`): what each of the 139 practice menus trains and how tiring it is, the facility and camp bonuses, match growth by position, ability groups, the coaching staff ability per ability, and decline with age; edits values (`set`), round-trips | [`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md) |
| [`camp.py`](SRC/camp.py) | the training camps (`CAMP_LIST.TBB`, `CAMP_EXPLANE.TBB`): each camp's city, nation and type, the clubs of its area and its description; edits fields (`set`), fixes the camp types (`fixtypes`), PAL's seven misplaced English camps (`fixcities`) and Santiago's description key (`fixsantiago`), round-trips | [`CAMP_FORMAT.md`](DOC/CAMP_FORMAT.md) |
| [`formset.py`](SRC/formset.py) | the tactics screen's eight national presets (`TACTICS_FORMATION_SET.TBB`): seven team tactics and a formation each; edits them (`set`), round-trips | [`PARAM_DIR.md`](DOC/PARAM_DIR.md#tactics_formation_settbb-tactics-presets) |
| [`tour.py`](SRC/tour.py) | tour opponents by region (`TOUR_LIST.TBB`); edits pairs (`set`), round-trips | [`PARAM_DIR.md`](DOC/PARAM_DIR.md#tour_listtbb-tour-opponents-by-region) |
| [`clubrank.py`](SRC/clubrank.py) | the club ranking's tables (`CLUB_RANK_SYSTEM.TBB`): the nation groups, the points each competition gives for each final place, the world rank points by club rank, the club rank by position in each nation or division (with the positions each rank gets) and the year-end leagues; edits the points, world rank points and positions (`set`), adds rows for divisions of a new size (`addrows`), round-trips | [`PARAM_DIR.md`](DOC/PARAM_DIR.md#club_rank_systemtbb-the-club-rankings-tables) |
| [`clubevent.py`](SRC/clubevent.py) | the 46 PR events (club events) in the executable, named from `MES.PAC`: when each is offered, its cost, its chance in each business cycle and what success brings; edits every field into a copy of the executable (`set`), round-trips, on both releases | [`CLUBEVENT_FORMAT.md`](DOC/CLUBEVENT_FORMAT.md) |
| [`natcal.py`](SRC/natcal.py) | the national-team calendar (`SCHEDULE_LIST.TBB`): for each year of the 4-year cycle, the turns national teams play, call their squads up and release them, and which are for a finals tournament; checks the calendar against the national cups' schedule, edits the call-up, release and finals flags (`set`), round-trips | [`PARAM_DIR.md`](DOC/PARAM_DIR.md#schedule_listtbb-the-national-team-calendar) |
| [`ramcheck.py`](SRC/ramcheck.py) | the runtime memory map ([`RAM_MAP.md`](DOC/RAM_MAP.md) and the three docs it indexes): checks its rows against a running PCSX2 (PINE) or a save state's EE memory dump (`check`: the code against the file, the heap blocks, the overlay registry, the career work buffer, the schedule object, then every static row; `read` for one value), parses the docs (`info`) and writes the rows as RetroAchievements code notes (`notes`, `--csv`) | [`RAM_MAP.md`](DOC/RAM_MAP.md) |
| [`regulation.py`](SRC/regulation.py) | match regulations (`REGULATION.TBB`), one row per schedule: clubs, match grade, win bonus, prizes by position, yellow-card ban, matchday squad, foreign-player limit, substitutions, and the places up and down; edits fields (`set`), round-trips | [`REGULATION_FORMAT.md`](DOC/REGULATION_FORMAT.md) |
| [`gamedata.py`](SRC/gamedata.py) | `GAME/GAMEDATA.BIN`: checks the 4,131 records (body part and surface of each ball contact) and prints them with the fields the match engine is known to read | [`GAMEDATA_FORMAT.md`](DOC/GAMEDATA_FORMAT.md) |
| [`bpb.py`](SRC/bpb.py) | the play books `GAME/PLAYBOOK.BPB` and `COMBINATION.BPB`: checks every play and prints one's starting spots and paths (players by role, and ball, in metres); checks and prints the `COMBINATION2.CBB` records (blocks, slots, areas) | [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md) |
| [`combiwatch.py`](SRC/combiwatch.py) | which combination each team runs in a match, read from a PCSX2 save state's EE memory or a running PCSX2 (PINE): `show` prints each club's controller state, the record running or last tried and the 11 records it holds; `watch` prints each combination as it starts and a tally per club, with each club's attack pattern tries and how many got to the roll; `selftest` needs no state | [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations) |
| [`plrcommon.py`](SRC/plrcommon.py) | the common pack `PLRESOURCECOMMON.PAC`: checks all 25 tables (facilities, formations, nations, competitions) and prints any one, with the facility records' named fields; `set` edits a facility's build cost, second cost, upkeep, build time or stadium capacity, and `roundtrip` checks every field's edit | [`PLRESOURCECOMMON_FORMAT.md`](DOC/PLRESOURCECOMMON_FORMAT.md) |
| [`plrsim.py`](SRC/plrsim.py) | the season-mode pack `PLRESOURCESIM.PAC`: checks all 16 entries (cities and weather, nations, affiliations, scouts' exclusives, combinations, free agents, colours, ...) and prints any one, named from the player database; replaces free agents (`setfree`) and overseas bases' costs (`setbranch`), edits the affiliations, scouts' exclusives and combinations (`setgroup`), and checks that the pack rebuilds byte for byte (`roundtrip`) | [`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md) |
| [`leaguesize.py`](SRC/leaguesize.py) | a nation's two divisions: checks that the first season plays out with each club once (`nations`), and changes the first division's size, moving clubs to or from the second (`plan`, which also gives the sizes each nation allows; `build`, for one or more leagues: the slots, last season's records, the games, the game days, the club counts in `REGULATION.TBB` and `CLUBRESULT.TBB`, and the club ranking's rows for a new size; the leagues' game days stay inside the season and clear of the national-team dates) | [`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#where-the-clubs-come-from) |
| [`schedule.py`](SRC/schedule.py) | season schedule packs `SCHEDULE_{SYSTEM,COMPETITION,TEAM_ENTRY}.PAC`: turns, games, pairings, team sources; re-encodes all three packs and their `.HED` byte for byte (`roundtrip`); builds and checks league schedules of 2–32 clubs (`league`) and cup brackets of 2–128 (`knockout`) and finds free turns for their game days (`turns`); moves schedules' game days (`shift`); rebuilds the badly balanced leagues at their own size (`balance`) | [`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md) |
| [`sqb.py`](SRC/sqb.py) | `SQB1` sequencer scripts: the root flow scripts in `SEQ/` and the PwkScript formulas in `PSC*.PAC`; checks every command and label, disassembles with command, module and field names, prints and edits a PwkScript's data tables (`tables`, `settable`, one script or several in a pack), re-encodes every script byte for byte (`roundtrip`) and patches a command (`setcmd`); `names` and `globals` read `SQBFILENAME.TBB` and `GLOBALMEMORY.TBB` | [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md) |
| [`uniform.py`](SRC/uniform.py) | club kits `UNIFORM_LIST.TBB` (designs and colours of every club's kits), the colour clash table `COLOR_TBL.TBB`, the 116 licensed kits' descriptors (`PLPACK` and the executable's copy), and the keeper kit table `UNIFORM_GK.TBB`; edits kits (`set`, `setlicence`, `setexe`, `setgk`; every row round-trips); `SRC/kits.csv` and `apply_kits` replace the licensed clubs' kits with generated ones for `--mod club-kits`; `keepers` and `apply_keeper_kits` give those clubs real keeper kits made the way the game makes them for teams 1, 2 and the VS teams, and `club-kits`' kit standard gives every computer club's keeper kit number colours and a captain's band (`keepers <DAT/PLAYER> [team ...]` shows them) | [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md) |
| [`stadium.py`](SRC/stadium.py) | `DAT/STADIUM`: `.PRI` draw priorities, `BUILD_STADIUM.TBB` (which model each of the 119 stadiums uses), packs per model; `setlook` builds a stadium like another and `setboards` sets its 12 advert boards, and `roundtrip` checks each row's edit; `boards` prints and checks `patch_disc.py --mod sponsor-boards`' boards, each ground's sponsors from a window of the logos by fee that slides with its size | [`STADIUM_DIR.md`](DOC/STADIUM_DIR.md) |
| [`system.py`](SRC/system.py) | `DAT/0SYSTEM`: the 77 UI colours, `DETAILFLAG`, the 8 crest, badge and sponsor texture packs (which entry a team id picks), icons | [`0SYSTEM_DIR.md`](DOC/0SYSTEM_DIR.md) |
| [`emblem.py`](SRC/emblem.py) | `DAT/EMBLEM`: the club editor's 96-colour palette and its 32/16-colour maps, crest masks, patterns and accessories, the sample, starting and rival crests field by field (`crests`), flag parts, and how the tables and packs line up. Writer: `set` edits the crests, presets, layer records, flag records and the player editor's tables (`EDIT_PLAYER.TBB`), `roundtrip` re-encodes them, `fixlayers` mends the three short layer tables | [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md) |
| [`callnames.py`](SRC/callnames.py) | the player editor's call names: PAL's 2,077 spoken names as the editor's list, with its initials, grid and clip table (`info`, `list` with each name's clip and players, to check by ear). `patch_disc.py --mod player-editor` writes them | [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-call-names) |
| [`news.py`](SRC/news.py) | `DAT/NEWS`: the newspaper's picture packs (mastheads by league, article pictures, ads) and `NEWSMONTHFLAG` (which months print the best-player rankings) | [`NEWS_DIR.md`](DOC/NEWS_DIR.md) |
| [`acrobata.py`](SRC/acrobata.py) | `DAT/ACROBATA`: the 875 Acroarts event scenes (`ABDA`/`ABRS`, `POF0` pointers, the Ninja and texture resources inside), and the executable's index copy and scene-id table; `textures` lists the 2,046 texture resources, `replace` puts a same-size texture back into its scene and `roundtrip` does it for all 2,137 | [`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md) |
| [`humanid.py`](SRC/humanid.py) | `BG/HUMANID.BIN`, the human database: for each human id, the search function and the person (object) shown on a warm, mild or cold day; the executable's object table | [`BG_DIR.md`](DOC/BG_DIR.md#humanidbin) |
| [`cvs.py`](SRC/cvs.py) | the developers' `CVS/` folders: each file's original name, revision and date, and which files the build added | [`CVS_DIR.md`](DOC/CVS_DIR.md) |
| [`lmseed.py`](SRC/lmseed.py) | the LMASTER seed, `0x31031996`, and a small fixed random generator for every random choice of LMASTER full and max (the sponsor boards, the sponsor hash, the order of clubs in `club-eras`, the sponsors' rating steps in `sponsor-eras`), so a build is always the same; `selftest` checks its known answers | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-lmaster-seed) |
| [`manifest.py`](SRC/manifest.py) | writes a build's manifest (edition, switches, options, seed, tools commit, and its logged writes), shows it in plain words, lists each switch's writes (`changes`), diffs two builds, prints the options that rebuild one and `check`s that a manifest holds exactly a named build (a release's manifest has no date or writes and carries its patch's SHA-256 and the executable's PCSX2 CRC); File > Build disc writes one beside its output, with the writes from its `<name>.build.log`; `selftest` checks the round trip | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#build-manifests) |
| [`randomize.py`](SRC/randomize.py) | the randomizer: one run string (LMASTER version, parts, seed) gives everyone the same randomized LMASTER full disc; `new` makes a string, `show` explains one, `build` builds its disc and prints the SHA-256 to compare, `data` writes only the randomized files and `info` checks fixed seeds. Its eight parts: squads, leagues, abilities, fixtures, sponsors, kits, managers and the economy | [`RANDOMIZER.md`](DOC/RANDOMIZER.md) |
| [`toolrun.py`](SRC/toolrun.py) | how the mod editor and the randomizer start the other tools: with Python from the repository, and through the program itself (`--tool`) when it is a standalone one with no Python; `selftest` starts tools both ways and compares them | – |
| [`makeexe.py`](SRC/makeexe.py) | packs the mod editor, the save editor and the randomizer as Windows programs that need no Python: `build` makes one folder with `editor.exe`, `saveeditor.exe`, `randomizer.exe` and everything they share, each with its own icon, `check` runs every packed tool and compares it with Python. LMASTER-Mod's release build runs both | [`USAGE.md`](USAGE.md#without-python) |
| [`cluberas.py`](SRC/cluberas.py) | the data behind `patch_disc.py --mod club-eras`: from the club records, the manager database and the team-init tables it builds the 16 club tiers and the manager pool, proves one manager per club over 100 seasons (`check`), prints the plan (`info`), the manager it gives a club in a season (`expect`) and runs the switch's machine code against it (`selftest`) | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras) |
| [`kiteras.py`](SRC/kiteras.py) | the data behind `patch_disc.py --mod club-kits`: for every computer club it plans six kit variants, each a kit supplier drawn by the club's tier (from `cluberas.py`) with a place either side, home shirt and shorts designs from that supplier's own lists, and an away kit whose colours do not clash with the home shirt (the editor's own rule); `info` prints the plan, `check` proves it, `show <team>` lists one club's variants and `selftest` runs the switch's machine code against the plan. It also holds the kit standard of `--mod club-kits` (front and shorts numbers, emblem types 1 and 2, number colours and the captain's band chosen to show on the kit, collar, number design and emblems rolled again for each variant) and the third-tier range of `--mod club-kits` (teams 442-459 as well as 3-441); `info`, `check` and `selftest` run both ranges | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras), [`kit-standards`](DOC/LMASTER_MOD.md#kit-standards), [`tier-3-eras`](DOC/LMASTER_MOD.md#tier-3-eras) |
| [`sponsortiers.py`](SRC/sponsortiers.py) | the data behind `patch_disc.py --mod club-kits`: the 199 main sponsors sorted by fee (read from `SIMPRG.REL`) cut into one slice for each of the 16 club tiers of `cluberas.py`, so a club's main sponsor is still drawn by the per-season hash but only from its tier's slice; builds the machine code of the routine the sponsors' code calls and its tables; `info` prints the slices and clubs per tier, `check` proves the plan for teams 3-441 and 3-459, `selftest` runs the machine code against it | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-tiers) |
| [`sponsoreras.py`](SRC/sponsoreras.py) | the data behind `patch_disc.py --mod sponsor-eras`: each sponsor's operation rating by era (every 3 seasons a step up, down or none on the goodness scale, from the LMASTER seed), and the sponsors' descriptions without the sentences that name it; `info` prints the ratings by era and the descriptions it shortens in each language, `expect` a sponsor's rating in a season, `text` a description before and after, and `selftest` runs the switch's machine code against the plan | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-eras) |
| [`sponsoroffers.py`](SRC/sponsoroffers.py) | the checks behind `patch_disc.py --mod sponsor-offers` (the offer band from your world rank) and `--mod sponsor-shuffle` (the offer list shuffled whole): `info` checks an overlay's status thresholds, the shuffle's four calls and the hooks (PAL or Japanese; a built disc's files with the retail folder as a second argument), `bands` shows which world positions take which band, and `selftest` runs the switch's machine code against the plan | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers) |
| [`legendmatch.py`](SRC/legendmatch.py) | the checks behind `patch_disc.py --mod legend-accents` (a legend's name matches whatever case its accented letters are typed in): `info` shows whether the legend check's hook in `YRSTPRG.REL` is retail or patched and lists the 21 accented capitals it folds (PAL; a built disc's files with the retail folder as a second argument), and `selftest` runs the routine against the retail lower-casing and the fold | [`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#how-a-name-is-matched) |
| [`worldstanding.py`](SRC/worldstanding.py) | the checks behind `patch_disc.py --mod world-standing` (every check of your club status reads the lower of your status and the status your world rank gives: the scouts, the Transfer List, who will talk to your scouts, the PR events' bonus, supporter complaints, the club rank's salaries and contracts, season tickets and sponsors) and `--mod transfer-stars` (the Transfer List's bands, from rank 3 at the smallest clubs to 15 at the biggest): `info` shows whether each hook is retail or patched (PAL or Japanese; a built disc's files with the retail folder as a second argument), `positions` the world positions each status check needs, and `selftest` runs the switch's machine code against the plan | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing) |
| [`nexxussponsors.py`](SRC/nexxussponsors.py) | the data behind `patch_disc.py --mod nexxus-sponsors` (both releases): the two Easter egg main sponsors 233 and 234 (copies of records 37 and 184, the best fees of their company sizes and a discount of 50% as your main sponsor or 30% as a sub: an audio room for 233, a club base's set-up in Oceania for 234), their names and descriptions for `MES.PAC`, their logos for the three sponsor logo packs and their boards for `ADT_TEXCMN.PAC` from the pictures in LMASTER-Mod's `logos` folder (`--logos`, which is not in this repository; without it, stand-in pictures), the logo index tables and the board-texture words; `info` prints what the switch writes and `selftest` runs its machine code on a small R5900 interpreter and builds the packs and the text | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors) |
| [`clubpresets.py`](SRC/clubpresets.py) | the 32 club-creation presets of `CEDITPRG.REL` (all with the same shirt, shorts and socks designs and the front number off) and the byte patches that give them the kit standard of `kiteras.py` for `--mod club-kits`; `info` lists them, `patches` the byte patches, `check` and `selftest` prove them (PAL and Japanese: the Japanese records lie 0x100 lower) | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards) |
| [`doclint.py`](SRC/doclint.py) | the stale-claim linter for the Markdown: `info` checks every relative link and `#anchor`, every `python SRC/...` command (the tool and its command exist), every `sles_disasm.py` symbol and address a doc tells you to disassemble (and notes the PAL addresses the Japanese build lacks), and the style rules (no em dash, the SPDX lines); `anchors <file.md>` lists a file's anchors. It does not judge whether a claim about the game is true | [`AGENTS.md`](AGENTS.md#before-you-finish) |
| [`docsite.py`](SRC/docsite.py) | the guides and `DOC/` | the docs site: `build <folder>` writes every guide and doc as an HTML page, with a sidebar, an "On this page" list and a search over every section, in the Nexxus Drako Multimedia look (dark and light), each with a description, link-preview tags, a canonical address and JSON-LD, plus a `sitemap.xml` and `robots.txt`. Links, canonical addresses and the sitemap use the addresses Cloudflare serves the pages at, without `.html` (`/DOC/GHIDRA`, and `/` for the front page); opened from disk, the site's script puts `.html` back on the links; `check` converts every page and checks every link and `#anchor`. A static folder to host or open from disk: on Cloudflare Workers the build command is `python SRC/docsite.py build site` from the repo root and the deploy command `npx wrangler deploy`, which uploads `site/` as `wrangler.jsonc` says |
| [`p2state.py`](SRC/p2state.py) | a PCSX2 save-state checker, not a switch: `info`, `kits` and `managers` read a state's EE memory, find the match's two clubs and compare each club's kit and the managers' result word with the plans of `kiteras.py` and `cluberas.py`; `selftest` needs no state | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras) |
| [`lbi.py`](SRC/lbi.py) | `GAME/SHADOWCOLLI.PAC`, `GAME/WALLCOLLI.PAC`, `TEST3D/SHADOWCOLLI.LBI`: checks every entry's link bundle and its triangles (unit normals, plane equations, vertices inside their boxes) and lists the boxes | [`LBI_FORMAT.md`](DOC/LBI_FORMAT.md) |
| [`tmb.py`](SRC/tmb.py) | `GAME/TEAM.TMB`: checks its 441 records (313 clubs, 36 placeholders, 60 nations, 32 user teams; each a name, a 3-letter code and a block of 23 numbers) and lists them | [`GAME_DIR.md`](DOC/GAME_DIR.md#teamtmb) |

```bash
python SRC/pac.py info DAT
python SRC/pac.py extract DAT/BG/BG_OF_01.MRG out/ --prs
python SRC/tbb.py dump DAT/0SYSTEM/SCHEDULE.TBB 0 --rows 10
python SRC/tbb.py replace DAT/PARAM/REGULATION.TBB 0 edited.bin out/REGULATION.TBB
python SRC/packdata.py list DAT/PLAYER/PLPACK_HOME.HED 0
python SRC/schedule.py compe DAT/PARAM 6
python SRC/sqb.py dis DAT/SEQ/ROOTMAINSEQ.SQB
python SRC/initteam.py leagues DAT/PARAM
python SRC/pbdata.py list DAT/PARAM/PBDATA_EU.PAC --find terry
python SRC/pbdata.py set DAT/PARAM/PBDATA_EU.PAC out/PBDATA_EU.PAC 101 age=30 ability.13=99
```

### Graphics

| Tool | Formats | Doc |
|---|---|---|
| [`svr.py`](SRC/svr.py) | Ninja textures `.SVR`/`.SVM`/`.SVP`, including GS unswizzling. Writer: `roundtrip` rebuilds every texture file on the disc (in packs too) and compares the bytes, `replace` puts a PNG into a texture | [`SVR_FORMAT.md`](DOC/SVR_FORMAT.md) |
| [`texmap.py`](SRC/texmap.py) | the PCSX2 texture-replacement name (XXH3 hash of the data, palette hash, state) of every texture on the disc; `match` maps a texture pack such as LMAST Realism onto the disc textures it replaces, `apply` writes the matching pictures (and a transparent border on the licensed crests) into copies of the pack files | [`TEXMAP.md`](DOC/TEXMAP.md) |
| [`csp.py`](SRC/csp.py) | `.CSP`/`.CSE` 2D screen layouts (sprites, node tree, animation); `replace` writes a same-size texture back into a pack, `roundtrip` rebuilds every pack | [`CSE_FORMAT.md`](DOC/CSE_FORMAT.md) |
| [`font.py`](SRC/font.py) | the fonts: the glyph rectangles, widths and character lists in the executable (European fonts) and the Japanese 2-byte code tables, checked against the `FONT_*.SVR` pictures; `dump` writes the glyph table as CSV, `png` draws the rectangles over a picture, `coverage` checks every message byte against font 0 | [`FONT_FORMAT.md`](DOC/FONT_FORMAT.md) |
| [`titlebanner.py`](SRC/titlebanner.py) | the version banner on the title screen (`title-banner`): draws a navy and gold box naming the LMASTER Mod, its version and its edition in the title picture's own palette and splices it into the six `SC_TITLEBG<n>.CSP` (on the Japanese release's one `SC_TITLEBG.CSP`, onto its stadium photograph, making room in the palette); `preview` draws it on the logo, `info` checks that only the banner's rectangle changed | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#title-banner) |
| [`credits.py`](SRC/credits.py) | the credits roll after an ending (`credits`): reads category 493 of `MES.PAC` and works out the lines that follow the retail credits from `CONTRIBUTORS.md` and `SPONSORS.md`, checking each line's length, its characters and the room left; `info` prints each language's roll end and the new lines | [`CREDITS.md`](DOC/CREDITS.md) |
| [`intro.py`](SRC/intro.py) | the intro screens before the title (`intro`): redraws the four `FC_EURO_LOGO` textures of the ACROBATA pack with the LMASTER Mod's name, the Acknowledgement of Country and queer by design with their flags, the disclaimer and the credits, keeping the retail notices as they are; `info` checks the retail screens' rows, `preview` draws retail and built screens side by side | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#intro-screens) |
| [`posbadges.py`](SRC/posbadges.py) | the badges of the icon sheet (`modern-badges`, both releases): redraws the position, staff, captain and set-piece badges and the shirt-number digits of the seven `GP_ICON<n>.CSP` in a TrueType face such as Roboto Condensed, in the sheet's own palette indices, and builds the detail page's routine that shows a player's main position in detail; `info` checks that only the badge cells changed, `png` draws the retail and redrawn sheets side by side, `selftest` checks the digit cells against the UV table and emulates the routine over every position triple | [`ICON_SHEET.md`](DOC/ICON_SHEET.md), [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-badges) |
| [`fontmod.py`](SRC/fontmod.py) | a modern face for the game's main font (`modern-font`): draws a TrueType face such as Roboto Condensed into `FONT_20_A` and rewrites font 0's 214 glyph records to the new rectangles and widths, or on the Japanese release redraws every cell of `FONT_ASCII` and `FONT_KANJI` with Noto Sans JP for the kana and kanji (`--cjk`); `info` reads the result back through `font.py`'s checks, `preview` draws old and new side by side, `render` writes the picture and the records | [`FONT_FORMAT.md`](DOC/FONT_FORMAT.md), [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font) |
| [`zbf.py`](SRC/zbf.py) | `.zbf` depth buffers for pre-rendered rooms | [`ZBF_FORMAT.md`](DOC/ZBF_FORMAT.md) |
| [`ninja.py`](SRC/ninja.py) | Ninja models and motions `.SNJ`/`.SNO`/`.SNM`/`.SNP`/`.SNA`, loose and inside archives; OBJ export, animated glTF export | [`NINJA_FORMAT.md`](DOC/NINJA_FORMAT.md) |

```bash
python SRC/svr.py png DAT out/textures
python SRC/csp.py png DAT/CSE out/cse --crops
python SRC/zbf.py png DAT/BG out/depth
python SRC/ninja.py obj DAT/TEST3D/CAMERON.SNO out/cameron.obj
python SRC/ninja.py obj "DAT/PLAYER/FC_EURO_FACEPACK_00.HED#0.0" out/face.obj
python SRC/ninja.py gltf out/player.gltf DAT/PLAYER/M_PLAYER.SNO "DAT/GAME/PLAYERMOTION.PAC#68:snm"
```

### Sound

| Tool | Formats | Doc |
|---|---|---|
| [`sounddat.py`](SRC/sounddat.py) | `SOUNDDAT.PAC`, commentary `.TBL`, `ps2_DTPK` banks (samples, instruments, and songs as MIDI files or rendered WAVs), `FNAME*` clip names; the executable's sound-bank and music-id tables (`music`) | [`GAME_DIR.md`](DOC/GAME_DIR.md), [`SOUND_DIR.md`](DOC/SOUND_DIR.md) |
| [`afs.py`](SRC/afs.py) | `ISO/AUDIO/*.AFS`: music, commentary, crowd chants and ambience (CRI AFS + ADX); checks every entry, decodes to WAV with loop points | [`AUDIO_DIR.md`](DOC/AUDIO_DIR.md) |

```bash
python SRC/sounddat.py info DAT/GAME/SOUNDDAT.PAC
python SRC/sounddat.py extract DAT/GAME/SOUNDDAT.PAC out/sound --wav
python SRC/sounddat.py songs DAT/SOUND
python SRC/sounddat.py midi DAT/SOUND/MAP01.DAT out/midi
python SRC/sounddat.py music ISO/SLES_541.51 DAT/SOUND
python SRC/afs.py list ISO/AUDIO/BGM.AFS
python SRC/afs.py wav ISO/AUDIO/BGM.AFS out/bgm
```

The MIDI files carry the note data only, with `loopStart`/`loopEnd`
markers. `wav` renders the songs with the banks' own instruments instead.

### Text

| Tool | Formats | Doc |
|---|---|---|
| [`mbb.py`](SRC/mbb.py) | `MESSAGE/MES.PAC` and its `MBB1` message files, all 7 language slots; `vars` reads what fills each variable from `SLES_541.51` and `SIMPRG.REL`; `names` writes the club, national team and competition names with their copies as a table to fill in with real names | [`MBB_FORMAT.md`](DOC/MBB_FORMAT.md) |
| [`realnames.py`](SRC/realnames.py) | `SRC/realnames.csv`, the real club, stadium, national team and competition names for `--mod real-names`, and `SRC/realnames_phrases.csv`, the hand edits of the other languages' mentions: `import` from the `mbb.py names` table, `info` checks them against `MES.PAC` (the Japanese release's too, where `apply` writes the katakana names of `SRC/realnames_ja_draft.csv`), `apply` writes them; given `PBDATA_EU.PAC` (or the Japanese `PBDATA_JP.PAC`), `apply` gives Bayern's keeper his real name, Oliver Kahn | [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-names) |

```bash
python SRC/mbb.py info DAT/MESSAGE/MES.PAC
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 35002 --lang 1
python SRC/mbb.py csv DAT/MESSAGE/MES.PAC messages.csv
python SRC/mbb.py import DAT/MESSAGE/MES.PAC messages.csv out/MES.PAC
python SRC/mbb.py set DAT/MESSAGE/MES.PAC out/MES.PAC 3 2007 1 "Chelsea FC" 3 2007 2 "Chelsea"
```

The CSV has one row per message and one column per language. Control codes
appear as tags such as `{var:1:7}` and `{color:4}`. `import` writes an
edited CSV back (and `set` one or more messages). A file that gets longer
grows into the spare room after it in `MES.PAC` (a median of 1,544
bytes per category and language), and the archive keeps its size
([details](DOC/MBB_FORMAT.md#writing)).

### Event data

| Tool | Formats | Doc |
|---|---|---|
| [`evsdatabin.py`](SRC/evsdatabin.py) | `EvsDataBin_{EVENT,NEWS,MAIL}.bin` (the shipping event tables) | [`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md) |
| [`eventdata_turn.py`](SRC/eventdata_turn.py) | `EVENTDATA_TURN.TBB` (unused prototype) | [`EVENTDATA_TURN.md`](DOC/EVENTDATA_TURN.md) |

Both write CSV to a file, or to stdout if no output path is given:

```bash
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_EVENT.BIN event.csv
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_MAIL.BIN mail.csv --text DAT/MESSAGE/MES.PAC
```

With `--text`, each message reference (event dialogue, news headline and
body, mail sender/subject/body) gets a column with its text from `MES.PAC`.

The tables aren't the whole event system. Scouting, transfers and loans run
as code-only "procedures" that send MAIL records; see
[`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md). What an EVENT does after its
dialogue (open a screen, start a talk, chain another event) is its scene
type; see [`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md#scene-types).

### Patching the disc

| Tool | Reads | Does |
|---|---|---|
| [`patch_disc.py`](SRC/patch_disc.py) | the disc image, `ISO/DATA.CVM` or `ISO/DATA.ISO` | writes edited `DAT/` files, archive entries and files outside `DATA.CVM` (`disc:SLES_541.51`) back onto the disc, with their copies (below), and applies named switches (`--mod`; `--mod lmaster-lite`, `--mod lmaster-classic`, `--mod lmaster-full` and `--mod lmaster-max` for the LMASTER Mod); `locate`, `copies` and `verify` find where a file lives, where its copies are, and check an image holds given bytes; `switches` prints the editions, groups and switches |
| [`preload.py`](SRC/preload.py) | `DAT/PRELOAD`, `ISO/SLES_541.51`, `ISO/DLL/*.REL` | checks every `PRELOAD` pack entry against the file it copies, gives each pack's free room for a rebuild, prints the game's load lists, and says which packs hold a file and which screen loads each (`who`), so you can tell where the game reads that file from |

```bash
python SRC/pbdata.py set DAT/PARAM/PBDATA_EU.PAC out/PBDATA_EU.PAC 101 age=30
python SRC/patch_disc.py patch disc.iso modded.iso PARAM/PBDATA_EU.PAC=out/PBDATA_EU.PAC --copies
python SRC/preload.py who DAT 3_1.mbb       # the English club names: read from STATIONMES1.PAC
```

What `patch_disc.py patch` handles ([`REBUILD.md`](DOC/REBUILD.md)):

- **Size changes.** Only the table of contents of `DATA.CVM` is
  encrypted, so a file that keeps its size is written over the original
  without re-encrypting anything. A file can grow or shrink inside its
  last sector. One that needs more sectors is moved to the end of
  `DATA.ISO`, which re-keys the table of contents and grows the disc
  image if it has to.
- **Archives.** An entry that changes size rebuilds its archive: a
  `PRELOAD` pack, any other BINPAC with its `.HED` copies, and for
  `MES.PAC` and the Acrobata pack the executable's index of it. KC@P
  packs are rebuilt by `pac.py replace`
  ([`REBUILD.md`](DOC/REBUILD.md#archives)).
- **Copies.** Many files have a copy in a `PRELOAD` pack, and the game
  reads that copy whenever the pack is loaded, so an edit must reach
  both. `--copies` updates every copy and rebuilds the packs around
  entries that change size ([`PRELOAD_DIR.md`](DOC/PRELOAD_DIR.md)).
- **Switches** (`--mod <name>,...`, or each as a flag of its own).
  The LMASTER Mod ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md), the home of
  every switch) comes in four editions made of groups of switches,
  `lmaster-lite`, `lmaster-classic`, `lmaster-full` and `lmaster-max`,
  plus Nexxus's stream build `lmaster-max-nexxus`. `--mod` takes a name
  of any level ([the switch levels](DOC/LMASTER_MOD.md#the-switch-levels)),
  and `python SRC/patch_disc.py switches` prints the tree with a line on
  each switch. [`INSTALL.md`](INSTALL.md#4-building-a-patch) has a line
  on each edition and group, and the save folders each one uses. The
  test tools, in no edition, are `skip-tutorial` (skips the opening
  playoffs; `--skip-nation` picks the league) and `launcher` (boots
  into the developers' debug menu).
- `--rename` renames a file outside `DATA.CVM`. Every patch of a whole
  image prints the executable's PCSX2 CRC.

| Tool | Reads | Does |
|---|---|---|
| [`vcdiff.py`](SRC/vcdiff.py) | two disc images, or an image and a patch | makes and applies xdelta patches (VCDIFF, RFC 3284) in plain Python, for sharing a mod against the Redump image; applies patches xdelta3 made, with its LZMA or DJW secondary compression; images may be CSO or ZSO |
| [`cso.py`](SRC/cso.py) | a CSO or ZSO image | reads compressed disc images (CSO v0–v2, ZSO; deflate and LZ4) for `vcdiff.py` and `patch_disc.py`, and hands CHDs to `chd.py`; `info` checks the index, `check` gives the ISO's SHA-1 and whether it is the Redump dump, `extract` writes the ISO |
| [`chd.py`](SRC/chd.py) | a CHD image | reads MAME's CHD v5 (DVD, raw and one-track CD CHDs; zlib, LZMA, Huffman, FLAC and the CD codecs, zstd with Python 3.14) for the same tools; `info` shows the header, codecs and metadata, `check` decodes every hunk against its CRC and the header's data SHA-1 and gives the ISO's SHA-1, `extract` writes the ISO |

```bash
python SRC/vcdiff.py make disc.iso modded.iso mymod.xdelta
```

### Saves

| Tool | Reads | Does |
|---|---|---|
| [`save.py`](SRC/save.py) | a memory-card save folder, `ISO/SLES_541.51`, `ISO/DLL/SAVEPRG.REL` | decrypts and decodes a saved game by running the game's own serializers and re-encodes it byte for byte. Shows the club, squad, youth team, staff, pair combinations (`combi`), candidate lists (`candidates`), accounts and season plan (`finances`), the other clubs (`clubs`) and the imported Virtua Pro Football player (`editplayer`). `set` edits money, club status, players' abilities, condition, salary and contract, the combinations, staff and dissatisfaction, the season plan, other clubs' friendship and rank, and the edit player (`edit:<field>`). `rename` copies a save to a modded disc's name, `copy` to the card's next free slot, `convert` re-encodes one for a disc with `--mod third-tier`, seeding the third tier's clubs and tables from a save on a season's last turn. `--iso ISO_JP` reads and writes the Japanese release's saves |
| [`ps2mc.py`](SRC/ps2mc.py) | a PCSX2 memory card image (`.ps2` file) | lists and checks the card (every page's ECC, every chain), copies saves off it (`get`), and writes a new image with a file replaced or added (`put`) or a folder added (`mkdir`) or copied (`copy`), with the ECC and FAT kept right; `roundtrip` writes every file back to an identical image |
| [`pmplayer.py`](SRC/pmplayer.py) | Virtua Pro Football's `pmplayer.bin`, `ISO/DLL/SAVEPRG.REL` | the edit players a career can import: decrypts and checks the file, shows each field and what the import makes of it, edits names, height, weight, abilities, skills, styles and the rest (`set`), round-trips byte for byte, and compares a career's imported player with its record (`check`) |

```bash
python SRC/save.py show <card>/BESLES-54151-G003
python SRC/save.py player <card>/BESLES-54151-G003 3
python SRC/save.py set <card>/BESLES-54151-G003 edited.bin money=2000000000 0:all=99
python SRC/save.py rename <card>/BESLES-54151-G003 <card> F  # to BESLES-54151-F003, for LMASTER full (M for max)
python SRC/pmplayer.py show <card>/BESLES-54153FASYS00/pmplayer.bin
```

See [`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md) and
[`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md).

### Editor

| Tool | Reads | Does |
|---|---|---|
| [`editor.py`](SRC/editor.py) | `DAT/`, `ISO/`, a mod folder | the mod editor: one window with a tab per kind of data ([`USAGE.md`](USAGE.md#the-mod-editor)), saving to a mod folder (`mod/` by default) and writing the matching `python SRC/...` command to `mod/editor.log`; keeps each save in `mod/.history` for Undo last save and Export as commands (`export`, and `replay` to rebuild a folder from them); File > Build disc makes the modded image or patch |
| [`saveedit.py`](SRC/saveedit.py) | a career save on a PCSX2 folder memory card or card file (`.ps2`) | the save editor: a separate window for one save, through `save.py` ([`USAGE.md`](USAGE.md#the-save-editor), [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md)) |

```bash
python SRC/editor.py open             # the mod folder mod/
python SRC/editor.py open mods/terry  # another mod folder
python SRC/saveedit.py open <card>/BESLES-54151-G000   # a save on a folder memory card
python SRC/saveedit.py open <card>.ps2                 # a card file: pick a save from it
```

[`USAGE.md`](USAGE.md) is the guide to both windows: the mod editor's
tabs, Build disc and the save editor's pages. Each tab edits through a
writer's own functions and takes the field names and ranges from it
(`pbdata.edit_spec`), so a file saved by the editor is byte for byte
what the logged command gives. The mod folder keeps each file under its
`DAT/` path, and files from outside `DATA.CVM` under `disc/`
(`mod/disc/SLES_541.51`), which matches `patch_disc.py`'s targets.

## How the tools fit together

Tools reuse each other by importing the sibling script. The ones not
listed (`afs.py`, `bpb.py`, `chd.py`, `cvs.py`, `gamedata.py`,
`pac.py`, `ps2mc.py`, `rofs_decrypt.py`, `tbb.py`, `tmb.py`) stand alone, and
`regress.py` runs the others as commands.

| Tool | Builds on |
|---|---|
| `sles_disasm.py`, `snr2.py` | each other: the executable's symbols name an overlay's imports |
| `gamever.py` | `sles_disasm.py`, `snr2.py`; and every tool that reads the executable or an overlay uses it to find PAL addresses in another build |
| `extract_disc.py` | `rofs_decrypt.py` |
| `discsetup.py` | `extract_disc.py` (run through `toolrun.py`) |
| `svr.py` | `pac.py`; for `roundtrip`'s walk of the packs also `csp.py`, `acrobata.py` and `packdata.py` (imported when needed, they import `svr.py` in turn) |
| `texmap.py` | `svr.py`, which opens every pack the textures sit in; `csp.py` and `pac.py` to write them back; `uniform.py` and `gamever.py` for the executable's licence table (`--licensed-border`); `acrobata.py` for the pictures that sit in scenes |
| `csp.py` | `svr.py` for the textures inside CSP packs |
| `font.py` | `svr.py` for the pictures, `sles_disasm.py` and `gamever.py` for the executable (either build); `coverage` also `mbb.py` for `MES.PAC` |
| `titlebanner.py` | `csp.py` and `svr.py` for the title picture; Pillow and the same TrueType face as `fontmod.py`; `patch_disc.py` calls it for `title-banner` |
| `credits.py` | `mbb.py` for `MES.PAC`; `patch_disc.py` calls it for `credits` |
| `intro.py` | `acrobata.py`, `pac.py` and `svr.py` for the pack and its textures, `credits.py` for `CONTRIBUTORS.md`; Pillow and the same TrueType face as `fontmod.py`; `patch_disc.py` calls it for `intro` |
| `posbadges.py` | `csp.py` and `svr.py` for the sheets, `gamever.py` and `sles_disasm.py` for the executable's tables, `nexxussponsors.py` (its EE interpreter) and `pbdata.py` for `selftest`; Pillow and the same TrueType face as `fontmod.py`; `patch_disc.py` calls it for `modern-badges` |
| `fontmod.py` | `font.py` for the glyph table and its checks, `svr.py` to write the picture; Pillow (and a TrueType face, which is not in the repo); `patch_disc.py` calls it for `modern-font` |
| `zbf.py` | `pac.py`, to read depth buffers straight from `BG_*.MRG` |
| `humanid.py` | `pac.py` for the `PRELOAD` copies; `sles_disasm.py` and `gamever.py` for the object table |
| `eventdata_turn.py` | `tbb.py` |
| `evsdatabin.py` | `mbb.py` for `--text` |
| `packdata.py`, `ninja.py` | `pac.py` (KC@P entries, PRSH) and each other; `ninja.py` also `svr.py` for its exports |
| `system.py`, `schedule.py` | `pac.py`, `tbb.py` |
| `stadium.py` | `pac.py`, `tbb.py`, `initteam.py` and `ninja.py`; `boards` also `sponsortiers.py`, `gamever.py` and `lmseed.py` |
| `emblem.py`, `news.py` | `pac.py`, `tbb.py`, `svr.py` |
| `callnames.py` | `pbdata.py`, `sounddat.py` |
| `mbb.py` | `pac.py` for `MES.PAC`; `sles_disasm.py`, `snr2.py`, `gamever.py` for `vars` |
| `realnames.py` | `mbb.py` for `MES.PAC`; `pbdata.py` for the keeper's name in the player database |
| `reallevels.py` | `pbdata.py` |
| `sqb.py` | `pac.py`, `packdata.py` for `COMBINATION2.CSB`, `pbdata.py` for field and ability names |
| `pbdata.py` | `pac.py`, `tbb.py`, `initteam.py` (club names), `mbb.py` (Japanese names), `sles_disasm.py` and `gamever.py` (`--sles`) |
| `initteam.py` | `pac.py`, `tbb.py`, `pbdata.py` and `mbb.py` for names; `stadium.py` for `--mod real-grounds`' stadium rows |
| `teaminit.py`, `plrcommon.py`, `plrsim.py` | `tbb.py` and `pbdata.py` for names; the last two `pac.py`; `teaminit.py limits` `sles_disasm.py` and `gamever.py` |
| `regulation.py` | `tbb.py`, `schedule.py` for the team-entry check and `leaguesize.py` for the schedules' names |
| `clubresult.py` | `tbb.py`, and `regulation.py` and `schedule.py` for the club-count checks |
| `training.py` | `tbb.py`, `pbdata.py` for the ability names and `mbb.py` for the practice names |
| `camp.py` | `pac.py`, `tbb.py`, and `mbb.py` for city and club names |
| `formset.py` | `tbb.py`, and `pbdata.py` for the formations |
| `tour.py` | `tbb.py`, and `camp.py` and `initteam.py` for club names |
| `clubrank.py` | `tbb.py`, and `camp.py` for the competitions' names |
| `leaguesize.py` | `schedule.py`, `initteam.py`, `regulation.py`, `clubresult.py`, `clubrank.py` |
| `uniform.py` | `pac.py`, `tbb.py`, `packdata.py` and `svr.py` (licensed kits), `sles_disasm.py` and `gamever.py` (the executable's copy), `initteam.py` (club names); `kiteras.py` and `lmseed.py` for `club-kits`' generated kits and keeper kits |
| `clubevent.py` | `sles_disasm.py` and `gamever.py` for the tables, `camp.py` for the names |
| `natcal.py` | `tbb.py`, and `schedule.py` for the national cups' turns |
| `ramcheck.py` | nothing from `SRC/`: it reads the four `DOC/RAM_*.md` tables, a running PCSX2 over PINE or a memory dump, and `ISO/SLES_541.51` to compare the code |
| `acrobata.py` | `pac.py`, `ninja.py`, `svr.py`, `snr2.py`, `sles_disasm.py`, `gamever.py`; `texmap.py` calls it to write the pictures that sit in scenes |
| `sounddat.py` | `sles_disasm.py` and `gamever.py` for `music` |
| `preload.py` | `pac.py`, and `sles_disasm.py` and `gamever.py` for the load lists |
| `lbi.py` | `pac.py` |
| `lmseed.py` | nothing (`selftest` imports `patch_disc.py` and `cluberas.py`) |
| `manifest.py` | `patch_disc.py` (the switch tables), `lmseed.py` |
| `randomize.py` | `initteam.py`, `pbdata.py`, `teaminit.py`, `lmseed.py`; `info` also uses `patch_disc.py`, `schedule.py`, `sponsoreras.py` and `uniform.py`; `build` runs `patch_disc.py` and `manifest.py` through `toolrun.py`, and takes the retail image's hash from `vcdiff.py` |
| `toolrun.py` | nothing (`selftest` runs `editor.py`, `saveedit.py`, `randomize.py`, `vcdiff.py`, `lmseed.py` and `manifest.py`) |
| `makeexe.py` | `toolrun.py`, `manifest.py`; PyInstaller, Pillow and capstone; packs every other tool but `regress.py`, `docsite.py` and `doclint.py` |
| `cluberas.py` | `lmseed.py`, `initteam.py`, `pbdata.py`, `tbb.py`, `teaminit.py`; `selftest` also imports `patch_disc.py` |
| `kiteras.py` | `cluberas.py`, `lmseed.py`, `uniform.py`, `initteam.py`; `selftest` also imports `patch_disc.py`, and the kit-standard test `sponsortiers.py` |
| `sponsortiers.py` | `lmseed.py`, `gamever.py`, `kiteras.py`, `mbb.py`; `selftest` also imports `cluberas.py` and `patch_disc.py` |
| `sponsoreras.py` | `lmseed.py`, `mbb.py`, `sponsortiers.py`, `gamever.py`; `selftest` also imports `cluberas.py` and `patch_disc.py` |
| `sponsoroffers.py` | `gamever.py` and `patch_disc.py` (`info`); `selftest` runs `patch_disc.py`'s code on `cluberas.py`'s emulator, with `sponsortiers.py`'s pwork root |
| `legendmatch.py` | `gamever.py` and `patch_disc.py` (`info`); `selftest` runs `patch_disc.py`'s code on `cluberas.py`'s emulator |
| `worldstanding.py` | `gamever.py`, `sles_disasm.py`, `patch_disc.py` and `sponsoroffers.py` (`info`); `selftest` runs `patch_disc.py`'s code on `cluberas.py`'s emulator, with `sponsortiers.py`'s pwork root |
| `nexxussponsors.py` | `mbb.py`, `pac.py`, `svr.py`, `texmap.py` (the boards), `snr2.py`, `gamever.py` and `patch_disc.py` (the code it builds), `sponsoreras.py` (the descriptions when `sponsor-eras` is in the build); Pillow for the logos |
| `clubpresets.py` | `kiteras.py`, `uniform.py`, `snr2.py` |
| `doclint.py` | `sles_disasm.py` and `gamever.py` for the `symbols` kind (skipped without `ISO/`); `git` for the file list |
| `docsite.py` | `doclint.py` (the file list and the anchors); the Google Fonts the pages load (Orbitron, Exo 2) |
| `p2state.py` | `patch_disc.py`, `kiteras.py`, `cluberas.py`, `pbdata.py`, `uniform.py`, `sqb.py` |
| `combiwatch.py` | `p2state.py` (reading a state), `ramcheck.py` (PINE) |
| `save.py` | `sles_disasm.py` and `snr2.py` to run the game's serializers; `pbdata.py`, `initteam.py`, `tbb.py` for field layouts, names and tables; `teaminit.py` for the salary limits; `gamever.py`; `patch_disc.py` to build the save code of a disc with `--mod third-tier` (the bigger save) |
| `patch_disc.py` | `extract_disc.py` and `rofs_decrypt.py` (finding files, rewriting directory records), `cso.py` (a CSO, ZSO or CHD input), `pac.py` (rebuilding archives), `tbb.py`, `sles_disasm.py` and `gamever.py` (the executable, the Japanese build), `sqb.py` (`--skip-tutorial`), `schedule.py` (`national-cups`, `league-balance`, `third-tier`), `regulation.py`, `clubresult.py`, `initteam.py` and `pbdata.py` (`third-tier`), `camp.py` (the camp switches), `training.py` and `mbb.py` (`drill-names`, `injury-lines`), `plrcommon.py` (`facility-tiers`), `plrsim.py` (`overseas-bases`), `stadium.py` (the stadium switches), `uniform.py` (`club-kits`' sponsors and keeper kits), `cluberas.py` (`club-eras`), `kiteras.py` (`club-kits`' kit eras and standard, and the third tier's eras), `sponsortiers.py` (`club-kits`' sponsor tiers), `sponsoreras.py` (`sponsor-eras`), `nexxussponsors.py` (`nexxus-sponsors`), `clubpresets.py` (`club-kits`' club-creation presets), `realnames.py` (`real-names`), `reallevels.py` (`real-levels`), `texmap.py` (`realism`), `fontmod.py` (`modern-font`), `titlebanner.py` (`title-banner`), `credits.py` (`credits`), `intro.py` (`intro`), `posbadges.py` and `csp.py` (`modern-badges`), `callnames.py` (`player-editor`), `clubrank.py` (`third-tier`'s menu), `emblem.py` (`crest-layers`), `lmseed.py` (the seeded switches), `snr2.py` (`nexxus-sponsors`' checks of `SIMPRG.REL`) |
| `editor.py` | the writers it edits through: `pbdata.py` (People), `initteam.py` (Clubs, Season), `leaguesize.py` (Season), `natcal.py` (National calendar), `teaminit.py` (New club), `plrsim.py` (Free agents, Player links, Overseas bases), `initteam.py` (Nations & stadiums), `stadium.py` (Stadiums), `regulation.py` and `clubresult.py` (Regulations), `clubrank.py` (Club ranking), `training.py` (Training), `camp.py` (Camps), `tour.py` (Tours), `plrcommon.py` (Facilities), `clubevent.py` (PR events), `formset.py` (Tactics), `uniform.py` (Kits), `emblem.py` (Crests, Player editor), `mbb.py` (Text), `sqb.py` (Comments), `randomize.py` (Randomizer); `extract_disc.py` and `patch_disc.py` for Build disc, `discsetup.py` for the first start (and `nexxussponsors.py` to find the Nexxus logos), `sles_disasm.py` and `pac.py` for the executable and pack headers |
| `saveedit.py` | `save.py`, `editor.py` (widgets), `discsetup.py` (the first start), `ps2mc.py` (card files), `pbdata.py` and `initteam.py` for names |
| `pmplayer.py` | `save.py` (cipher, CRC, and career saves for `check`), `pbdata.py` for field names, `gamever.py` |
| `cso.py` | `chd.py` for CHD images |
| `vcdiff.py` | `cso.py`, to read CSO, ZSO and CHD images |

### Regression checks

The disassemblers connect to the format tools through the docs: a
format is found in the code, documented in `DOC/`, implemented in
`SRC/` and checked over all of `DAT/` (the full workflow is in
[`AGENTS.md`](AGENTS.md#workflow-for-a-new-format)). Every tool's check
then goes into `regress.py`, which compares the output with a saved
baseline:

| Tool | Reads | Does |
|---|---|---|
| [`regress.py`](SRC/regress.py) | `DAT/`, `ISO/`, and `DAT_JP/`, `ISO_JP/` when present | runs every tool's checks (`info`, `roundtrip` and the rest; `list` shows each command) and compares the output with a baseline saved in `.regress/`. `bless` saves the baseline, `run` compares and exits 1 on any difference, including a `!!` line that disappears. With the Japanese release extracted, each check also runs over it as `jp_<name>` |

```bash
python SRC/regress.py bless        # once, from a known-good state
python SRC/regress.py run          # after every change; exit 1 on any difference
```

Baselines are kept in `.regress/`, which is git-ignored because they list
file names and counts from your disc. When an output change is intended,
`bless <name>` accepts it.

## Documentation index

Every format and folder doc labels its claims **confirmed** or
**empirical** and has a "Still unknown" section. For players,
[`INSTALL.md`](INSTALL.md) covers checking the disc, applying a patch and
saves.

### Disc, rebuilding and sharing

| Doc | Covers |
|---|---|
| [`DATA_CVM_EXTRACTION.md`](DOC/DATA_CVM_EXTRACTION.md) | the `DATA.CVM` container, how the ROFS key is derived from its header, regenerating `DATA.ISO` |
| [`REBUILD.md`](DOC/REBUILD.md) | putting edited files back on the disc (in-place patching, size changes, moved files, a grown disc, copies and rebuilt archives), sharing mods as xdelta patches, compressed images (CSO, ZSO, CHD) |
| [`PRELOAD_DIR.md`](DOC/PRELOAD_DIR.md) | `DAT/PRELOAD`: the bulk-load packs, the load lists and folder ids, and which copy of a file the game reads, and rebuilding a pack |
| [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md) | the Japanese release (SLPM-66316): setting it up, how `gamever.py` finds addresses in it, and how its code and data differ from PAL |
| [`LMAST_DATA_CVM_INFO.md`](DOC/LMAST_DATA_CVM_INFO.md) | the original ROFS key recovery in PCSX2 and `cvm_tool` workflow (historical) |

### Game code and game systems

| Doc | Covers |
|---|---|
| [`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md) | `DLL/*.REL` overlay format, the SN DLL loader, `SLES_541.51`'s imports, which overlay each sequencer module lives in, the wild-card module, C++ classes from their type information |
| [`GHIDRA.md`](DOC/GHIDRA.md) | reading the game code in Ghidra: what to install, the executable and an overlay in one program, reading and decompiling a function (in the GUI or headless), how a finding from it is recorded, and what stays with `snr2.py` |
| [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md) | `SEQ/*.SQB` and `PSC*.PAC` sequencer scripts: command encoding, argument types, labels, the root and PwkScript command sets, what the PwkScripts compute (only the detail-screen comments run), global memory, the tutorial skip and the developer launcher |
| [`GAME_FLOW.md`](DOC/GAME_FLOW.md) | the root scripts as a flow chart: title routes, new game, loading, the season loop, year start, main menu, match day, game over, the event timings |
| [`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md) | the scouting, transfer and loan procedures (code-only events), scout-list search criteria, squad and loan limits, the 13 regions |
| [`INJURIES.md`](DOC/INJURIES.md) | how injuries are rolled (fatigue and age pick the kind), the value table, recovery, and the condition-line messages, two of which were cut |
| [`ECONOMY.md`](DOC/ECONOMY.md) | the club's economy: what a build costs (record cost × business cycle × sponsor discount), the plan screen's limits, attendance, tickets and season tickets, popularity, sponsors and TV, merchandise, transfer fees, PR events, camps and tours, and the switches that change them |
| [`CLUBEVENT_FORMAT.md`](DOC/CLUBEVENT_FORMAT.md) | the PR events in the executable: the offer, chance and success records field by field, the names in `MES.PAC`, when each event is offered, the cut Renew Mobile Site, and the Japanese differences |
| [`CLUB_LIMITS.md`](DOC/CLUB_LIMITS.md) | where the code fixes the clubs at 441 (resident clubs 1–441, the non-resident 442–459): every site of 440–442, sorted into club loops, resident checks, buffers and the rest, and how the third tier makes 442–459 full clubs |
| [`UID_LIMITS.md`](DOC/UID_LIMITS.md) | where the game fixes the schedules at 164: UID 164 as the default rules, the files that set the count, the code that names it, the save pools the schedules share, and the third tier's leagues and seasons |
| [`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md) | the Information menu in `SIMPRG.REL`: the item entries, the 20 page slots and their handlers, and what a new page needs |
| [`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md) | memory-card saves: Blowfish key, header and layout CRC, the ten Pwork blocks, money, date and squad fields, separate saves and the PCSX2 CRC for a modded disc |
| [`RAM_MAP.md`](DOC/RAM_MAP.md) | the runtime memory map, for tools and RetroAchievements sets: the address space (what is fixed, where the overlays and heap blocks load), how to read pointer chains, the mode, demo and launcher indicators, save and load behaviour, and the ids a Rich Presence script can map to names; it indexes the next three docs |
| [`RAM_MATCH.md`](DOC/RAM_MATCH.md) | runtime memory during and after a match: the match object, score, clock, teams, goals, cards and statistics, the ball and the pitch |
| [`RAM_CAREER.md`](DOC/RAM_CAREER.md) | runtime memory of the club and its people: career identity, player records, finances, transfers and staff |
| [`RAM_SEASON.md`](DOC/RAM_SEASON.md) | runtime memory of the season: the calendar, competitions and tables, national teams, career records, and the event, mail and news flags |
| [`PS2MC_FORMAT.md`](DOC/PS2MC_FORMAT.md) | PCSX2's memory card image files: pages and their ECC, the superblock, the FAT, directory entries, and how `ps2mc.py` writes a card |
| [`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md) | Virtua Pro Football's edit players (`pmplayer.bin`): file layout, CRC, each record field and what the career import makes of it, and its play-style bug |
| [`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md) | the game's player editor (Player Edit): how the year start offers it on each release, its screens, the two drivers that build the player, the legends' name check and their 151-byte template |
| [`LEGEND_LIST.md`](DOC/LEGEND_LIST.md) | the player editor's 100 legends, row by row: the names that pick each in English and Japanese, nation, positions, foot, height and weight |
| [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md) | the save editor's design on top of `save.py`: its pages, the steps it was built in, the decisions made, and what is tested in the game |

### Mods and patches

| Doc | Covers |
|---|---|
| [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md) | the LMASTER Mod: its editions, groups and switches, each fix and improvement with its evidence and test status, the third tier, the real names, the real grounds, and the candidates still to build |
| [`RANDOMIZER.md`](DOC/RANDOMIZER.md) | the randomizer: the run string, what each part randomizes, how a disc is built from it, and what is still open |
| [`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md) | the plan, for review, of an LMASTER edition between lite and full whose careers load on the retail disc and the other way round: what that means for the save, every switch sorted by it, the proposed groups, Nexxus's choices and the checks in the game |
| [`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md) | the Sponsor screen's main sponsor negotiation, switched off in PAL by a stub check, and the `patch_disc.py --sponsor-negotiation` patch that restores it |
| [`WIDESCREEN.md`](DOC/WIDESCREEN.md) | the PCSX2 16:9 patch (`PNACH/`): Hor+ 3D, and the UI fix that draws the HUD, menus and season-mode backdrops at 4:3 |

### Containers

| Doc | Covers |
|---|---|
| [`PAC_FORMAT.md`](DOC/PAC_FORMAT.md) | BINPAC, KC@P, PRSH, and how the packer laid BINPACs out (the writer) |
| [`TBB_FORMAT.md`](DOC/TBB_FORMAT.md) | TBB1/TBL1 tables, symbol recovery from `SLES_541.51` |

### Folders of `DAT/` (and `ISO/AUDIO`)

| Doc | Covers |
|---|---|
| [`0SYSTEM_DIR.md`](DOC/0SYSTEM_DIR.md) | `DAT/0SYSTEM`: UI colours, crest/badge/sponsor texture packs and how an id picks an entry, fonts by language, icons, leftovers |
| [`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md) | `DAT/ACROBATA`: the Acroarts event scenes, their chunk layout and resources, the executable's copy of the pack index, scene ids by language |
| [`BG_DIR.md`](DOC/BG_DIR.md) | `DAT/BG`: the rooms' archives and room codes, the 103 people and their heads, hair and palettes, hands and props, trophies, `HUMANID.BIN` |
| [`CVS_DIR.md`](DOC/CVS_DIR.md) | the `CVS/` folders left on the disc: original file names, commit dates, which files the build made |
| [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md) | `DAT/EMBLEM`: the club editor's crest and flag parts, its colour palette, the edit tables, and the player-editor tables |
| [`GAME_DIR.md`](DOC/GAME_DIR.md) | `DAT/GAME`: commentary, sound banks, models, motions, the match AI's files and its leftovers |
| [`NEWS_DIR.md`](DOC/NEWS_DIR.md) | `DAT/NEWS`: newspaper mastheads, article pictures, ads and cartoons, and the monthly ranking flags |
| [`PARAM_DIR.md`](DOC/PARAM_DIR.md) | `DAT/PARAM`: which code loads each file, record sizes, and the tables without a doc of their own |
| [`PLAYER_DIR.md`](DOC/PLAYER_DIR.md) | `DAT/PLAYER`: face packs, licensed kits, `etc::PackData` |
| [`SEQ_DIR.md`](DOC/SEQ_DIR.md) | `DAT/SEQ`: the root sequencer scripts, which are loaded, their CVS history |
| [`SOUND_DIR.md`](DOC/SOUND_DIR.md) | `DAT/SOUND`: which bank is which, the executable's bank table, and the music table (music id → song or stream) |
| [`STADIUM_DIR.md`](DOC/STADIUM_DIR.md) | `DAT/STADIUM`: the 10 stadium models, `.PRI` draw priorities, crowds, adverts, `BUILD_STADIUM` and its writer |
| [`TEST3D_DIR.md`](DOC/TEST3D_DIR.md) | `DAT/TEST3D`: test models, debug shapes, test kits, the launcher viewers' data |
| [`AUDIO_DIR.md`](DOC/AUDIO_DIR.md) | `ISO/AUDIO`: the AFS archives (music, commentary, chants, ambience), AFS and ADX layouts, `0FLIST.DIR` |

### The starting season and parameter tables (`PARAM/`)

| Doc | Covers |
|---|---|
| [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md) | the player database: header, bit-packed player/manager/scout records, ability and money tables |
| [`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md) | starting leagues and divisions, last season's order, computer-team squads, where club names come from |
| [`TEAMINIT_FORMAT.md`](DOC/TEAMINIT_FORMAT.md) | the player's new club: what the league and team style choose (squad, youth team, staff, rival club) |
| [`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md) | the season calendar: schedule UIDs, turns, games, pairings, where entrants come from |
| [`REGULATION_FORMAT.md`](DOC/REGULATION_FORMAT.md) | match regulations per schedule: prizes and win bonus, bans, squad, foreigners and substitution limits, promotion and relegation places |
| [`CLUBRESULT_FORMAT.md`](DOC/CLUBRESULT_FORMAT.md) | how each schedule reports a final place: a number, a cup round's name or nothing |
| [`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md) | the training tables: practices, facilities, camps, match growth and decline with age |
| [`CAMP_FORMAT.md`](DOC/CAMP_FORMAT.md) | the training camps: cities, types, clubs and descriptions, and two bugs in the data |
| [`PLRESOURCECOMMON_FORMAT.md`](DOC/PLRESOURCECOMMON_FORMAT.md) | the common resource pack: facility records (build time, upkeep, stadium capacity), formation and nation tables, and which code reads each |
| [`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md) | the season-mode resource pack: what each of its 16 entries holds and which code reads it |

### Text and events

| Doc | Covers |
|---|---|
| [`MBB_FORMAT.md`](DOC/MBB_FORMAT.md) | message text, encodings and escape codes, talk-scene body reactions (`{react:N}`) |
| [`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md) | club-management event tables, event ID types, scene types (what happens after a scene), talk types |
| [`EVENTDATA_TURN.md`](DOC/EVENTDATA_TURN.md) | the unused turn-event prototype |
| [`CREDITS.md`](DOC/CREDITS.md) | the credits roll after an ending: its lines, markers and room, and what the `credits` switch adds |

### Graphics and the match

| Doc | Covers |
|---|---|
| [`SVR_FORMAT.md`](DOC/SVR_FORMAT.md) | textures and GS swizzling |
| [`TEXMAP.md`](DOC/TEXMAP.md) | PCSX2's texture-replacement names, and mapping a texture pack onto the disc |
| [`CSE_FORMAT.md`](DOC/CSE_FORMAT.md) | `DAT/CSE` 2D layouts |
| [`ICON_SHEET.md`](DOC/ICON_SHEET.md) | the icon sheet `GP_ICON<n>.CSP`: the badges' cells and labels per language, the UV table, the icon types and what fills them |
| [`FONT_FORMAT.md`](DOC/FONT_FORMAT.md) | the fonts: glyph records and character lists in the executable, the three European atlases, text layout and fit, the Japanese 2-byte fonts, and what a replacement face must keep |
| [`ZBF_FORMAT.md`](DOC/ZBF_FORMAT.md) | pre-rendered Z buffers |
| [`NINJA_FORMAT.md`](DOC/NINJA_FORMAT.md) | Ninja (NN) models, skeletons, motions, VU/PX Plus vertex streams |
| [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md) | club kits: `UNIFORM_LIST` bit layout, kit designs and colours, the 96 colours, the `COLOR_TBL` clash table, `UNIFORM_GK` keeper kits |
| [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md) | the match AI's play books: records of player and ball paths, point coordinates, play ids; the `COMBINATION2.CBB` records and the 29 combination commands; how a team picks and starts its combinations |
| [`MATCH_AI.md`](DOC/MATCH_AI.md) | the match AI's ball carrier: which team-mates he can see, how his dribbles and passes are scored, the backward rule; the throw-in's spots, receiver draw and aim; the fixes proposed for the backwards run and the throw-in out of play |
| [`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md) | the match engine's player parameters: how they are built from the database, which AI classes read each, the kick kinds, the tendencies (press and carry included) and the computer's substitutions |
| [`LBI_FORMAT.md`](DOC/LBI_FORMAT.md) | the stadium shadow and wall collision files (`SHADOWCOLLI.PAC`, `WALLCOLLI.PAC`): echidna link bundles of triangles |
| [`GAMEDATA_FORMAT.md`](DOC/GAMEDATA_FORMAT.md) | `GAME/GAMEDATA.BIN`'s 0x30-byte ball-contact records (partial) and the unread `AI_PARAM.BIN` |

## Working on the project

[`CONTRIBUTING.md`](CONTRIBUTING.md) explains how to report a bug, test
something in the game, or send a change, and what a change needs before
it is merged. Everyone taking part follows the
[Code of Conduct](https://github.com/NexxusDrakoMultimedia/.github/blob/main/CODE_OF_CONDUCT.md) (the organisation's own).

[`AGENTS.md`](AGENTS.md) has the conventions for docs and tools, the
workflow for a new format or writer, and where each kind of record goes:
facts and open questions in `DOC/`, tasks by goal in
[`TODO.md`](TODO.md), finished items in [`DONE.md`](DONE.md). It is
written for AI assistants but applies to anyone.

The project is run by Nexxus (Pyra Drake, Nexxus Drako Multimedia), who
directs the research and makes the in-game tests; the docs
record those results as "Nexxus's report".

## License

Everything in this repository, the code in `SRC/`, the documentation in
`DOC/` and the guides in the top folder, is licensed under the GNU General
Public License, version 3 or (at your option) any later version. See
[`LICENSE`](LICENSE). Each `.py` and `.md` file carries an
`SPDX-License-Identifier: GPL-3.0-or-later` header.

This covers only the work in this repository. The game, its disc image and
its data files are not part of it and are not covered by this license.

## Contributors

See [`CONTRIBUTORS.md`](CONTRIBUTORS.md) for everyone who has worked on
the project, the community it is made for (the
[LMAST/SFCC English Fan Discord](https://discord.gg/7DNrGye9TZ)), the
first decryption of `DATA.CVM` by **TW**, and the software it
builds on.

## Acknowledgements

The maintainer and the community can't help with a mental health or
other crisis. See [Support and safety](https://github.com/NexxusDrakoMultimedia/.github/blob/main/CODE_OF_CONDUCT.md#support-and-safety) for
where to turn.

Nexxus Drako Multimedia is created on the stolen lands of the Jagera
and Turrbal peoples, in what is now called Brisbane. Sovereignty was
never ceded. This always was, and always will be, Aboriginal land. I pay
my respects to Jagera and Turrbal Elders past and present, to all
Aboriginal and Torres Strait Islander peoples, and to Australian South
Sea Islander peoples. Colonisation didn't end; it's ongoing, and I back
First Nations-led fights for land back, treaty and truth-telling.

Nexxus Drako Multimedia is queer-run and queer-made. Trans, nonbinary,
intersex, asexual, aromantic, bi, pan, lesbian, gay and every other
queer voice is welcome here, and actively backed. Not tolerated, backed.
Transphobia, intersexphobia, homophobia, biphobia, acephobia and any
other bigotry get you removed, no warnings and no debate. Trans rights
are human rights.
