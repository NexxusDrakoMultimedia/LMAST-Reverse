<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# TODO

The work that's left, and what each piece is for. [`GOALS.md`](GOALS.md)
lists the eight goals the project works towards; this file turns each
into tasks.

How it's laid out:

- **[Next up](#next-up)** is what to pick up first.
- **[The goals](#the-goals-and-what-each-still-needs)** shows, for each
  goal, what works today and what still stands in the way.
- **One section per goal**, in the order of
  [`GOALS.md`](GOALS.md#what-a-mod-should-be-able-to-change). Each
  opens with the goal, what works today and when it is done, then lists
  the open tasks. A task starts with the stage of
  [`GOALS.md`](GOALS.md#the-path-there) it belongs to: **read** (parse
  and document a file), **understand** (find what a field means),
  **write** (a writer that round-trips), **rebuild** (get edits onto a
  bootable disc), **edit** (a tab in the editors) or **distribute**
  (share a mod). Stage 0, decrypting `DATA.CVM`, is done. Checks in the
  game are not tasks here; they are all in [`TESTING.md`](TESTING.md).

Each task links the doc that holds its details: the facts, the evidence
and the "Still unknown" list it comes from. The checks only a person can
make in the game are in [`TESTING.md`](TESTING.md), written for every
contributor (what to build, what to look for, how to report it), and are
not repeated here. When a question is answered it comes
off the doc's list, and a finished task moves to the end of the same
goal's section in [`DONE.md`](DONE.md) as a short paragraph or a few
lines.

## Next up

What to work on next, most valuable first. Checks in the game are not
tasks here: they are all in [`TESTING.md`](TESTING.md), and the plan below
assumes they are being done.

1. **The LMASTER Mod: the developer launcher's entries** (Nexxus's
   goal, 2026-12-11): why 17 of the 61 hang, and a fix for each in the
   `launcher` switch. The four that go straight back are explained,
   and IWASAKI TEST and INITIAL PERSONNEL AFFAIRS are fixed; of the
   17 that hang, every one is explained, and GAME and BC TEST now
   run VS mode; SIDE MENU is left as it is (Nexxus's choice,
   2026-12-13) ([the task](#the-lmaster-mod)). Tried in PCSX2
   (Nexxus's report, 2026-12-15): five leave as planned; still failing
   are GAME (music, no picture), BC TEST, SAKAUE TEST, ARRAY BLOCK
   TEST and HAYASI TEST (hang), CSE TEST (hangs after the roll), BOOT
   CHECK (crashes to the BIOS) and INITIAL PERSONNEL AFFAIRS (crashes
   deeper in its menu)
   ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher)).
2. **The LMASTER Mod: the rest of the match AI review** (Nexxus's
   request, 2026-12-05): the roles, the duty function `0xb42f0` and the
   plays, so `chase-nearest`, `through-balls` and `dribble-touchline`,
   in lite since 0.8.0, are seen in context and don't clash. The static
   reading is done (2026-12-10); left are who writes the header's
   receiver (`+0x14`), the mode word's open tests, and the two checks
   that need Nexxus's save states, the wrong-side receiver and the
   run-back bug ([the task](#the-lmaster-mod),
   [`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown)).
3. **The LMASTER Mod: the 32 cut dialogue categories**: find what
   would trigger each in the event system and whether a career's save
   stays retail with them, which decides lite or full
   ([the task](#the-lmaster-mod)).
4. **The LMASTER Mod: a Team Stats page**: built as
   `--mod team-stats` (LMASTER classic and above, Nexxus's choices,
   2026-12-14) on `LMAST-test-teamstats2.iso`, with the rows added
   2026-12-15; left is to see them in the game ([`TESTING.md`](TESTING.md#newer-switches))
   ([the task](#the-lmaster-mod),
   [`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md)).
5. **The LMASTER Mod: the game randomizer** (Nexxus's plan,
   2026-12-11; design settled 2026-12-13): `SRC/randomize.py` and its
   `editor.py` tab, on LMASTER full, every part on its own toggle,
   drawing on the existing writers, with one seed string that rebuilds
   the identical disc for challenge runs and speedrun categories
   ([the task](#the-lmaster-mod)).

## The goals, and what each still needs

The goals of [`GOALS.md`](GOALS.md#what-a-mod-should-be-able-to-change),
in the same order.

| Goal | What works today | Still in the way |
|---|---|---|
| [**The starting season**](#the-starting-season) | leagues, squads, clubs, the new club, free agents, schedules and division sizes, regulations and results: writers and editor tabs, tested in PCSX2. The national-team calendar and the club ranking have writers and tabs; division sizes follow the calendar, and the leagues never play on the national-team dates | the national calendar and the club ranking in the game (checks in `TESTING.md`) |
| [**Data**](#data) | players, staff, clubs, kits, crests and flags, facilities, training, camps, tours, the tactics presets, the PR events, the player links, and the stadiums' looks and boards: writers and tabs | the remaining player and staff fields; the other stadium tables |
| [**Parameters**](#parameters) | every `PARAM/` table's layout is known and `tbb.py replace` swaps any table; the economy's constants in the executable are traced and changed by named switches | the open fields of the parameter files, the match AI's files and the match parameters |
| [**Text**](#text) | every message in every language, with a writer and the Text tab; real names for every league, club and nation | the screen-set variables and a few message categories |
| [**Graphics and sound**](#graphics-and-sound) | textures to PNG, models to OBJ and glTF, sound to WAV and MIDI; kits, crests and stadium looks edited as data; every texture file rebuilt and rewritten, with LMAST Realism's crests, match pictures and Fixes, Adboards and Leagues folders on a disc, seen in the game | a changed-size texture in a CSP, `ACROBATA` or `PackData` pack (the same-size writers exist); the kits stay Realism-only |
| [**Playing a mod**](#playing-a-mod) | xdelta patches against the Redump image, CSO, ZSO and CHD inputs, separate saves for a modded disc, the players' guide, the save editor | faster CHD decoding; a Japanese save edited and played |
| [**The LMASTER Mod**](#the-lmaster-mod) | lite, classic, full and max build, with most switches tested in PCSX2; every switch works on the Japanese release, the four editions included | the developer launcher's entries, the candidates and the bugs reported in play (the in-game checks are in `TESTING.md`) |
| [**The end point**](#the-end-point) | every folder of `DAT/` has a doc and a tool; about 12,600 symbols are named; the Japanese release is extracted and read through `gamever.py` | every doc's "Still unknown" list; the editors' Japanese edits seen in the game (`TESTING.md`) |

## The starting season

**Goal:** the state a new game begins in: schedules, competitions,
league membership, clubs, squads and players. The game then plays on
from there as normal.

**Works today:** leagues, squads, clubs, the new club, free agents,
schedules and division sizes, regulations and results have writers and
editor tabs, tested in PCSX2 (England's first division at 22 clubs over
two seasons). The national-team calendar and the club ranking have
writers and tabs, and the leagues never play on the national-team dates.

**Done when:** every change the editor offers here has been played
through a season or more in the game.

- [ ] **understand** The remaining schedule and club-ranking fields:
      `PeriodName.tbb`, the `make_list` sources, what
      `CLUB_RANK_SYSTEM`'s nation groups and tallies feed, what game bit
      `w0` 8 marks (a league that `leaguesize.py build` resizes loses
      it), which code greys an Information-menu entry and when the game
      unloads a finished schedule
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#still-unknown),
      [`PARAM_DIR.md`](DOC/PARAM_DIR.md#still-unknown))

## Data

**Goal:** club, player, stadium and staff records, kits and crests, and
the text that goes with them.

**Works today:** players, staff, clubs, kits, crests and flags,
facilities, training, camps, tours, the tactics presets, the PR events,
the player links, and the stadiums' looks and boards have writers and
tabs. Nearly every player and staff field is named; the open ones are below.

**Done when:** every field of those records has a name and a known
range and is editable in a tab, or is shown to have no effect.

- [ ] **understand** The tendencies' last match details: the two checks
      that put a team in situation 3 or 4, and which tactics slider sets
      where situation 1 starts
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#still-unknown))
- [ ] **understand** Staff: the fields only the developers' field table
      names, and the model pattern
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#still-unknown))
- [ ] **understand** National teams: what `_getNationalTeamPoint`
      scores, why team 465 and the call-up's flag `0x300` matter, and
      what `pwkOteam_InitNonresident` mode 1 does with the fixed squads
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#national-team-call-ups))
- [ ] **understand** Reincarnated players: where the game reuses a
      retired player's id for a new young player and sets his age
      (Ohayoghurt's question, 2026-12-04)
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#potential-and-the-starting-abilities))
- [ ] **understand** Rapid improvements and slumps, what is left: what
      each trigger helper tests, the strengths of `pwkExplo_Year`,
      `_Hurt`, `_Return`, `_YearStart`, `_Promote` and `_Aword`, how
      often the week-start callback runs, the slump's chance factors,
      and what a slump does to condition and motivation
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#rapid-improvements-and-slumps))
- [ ] **understand** Stadiums: byte `+0x0c` of your stadium record and
      the names of its 6 advert slots
      ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#still-unknown))
- [ ] **understand** Kits and faces: the face block-4 header, the kit
      tables' open side fields and descriptor bytes 14–15
      ([`PLAYER_DIR.md`](DOC/PLAYER_DIR.md#still-unknown),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#still-unknown))
- [ ] **read** `EMBLEM/`: the field layouts of
      tables 19, 21 and 26
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#still-unknown))
- [ ] **write** The `STADIUM/` tables besides `BUILD_STADIUM`'s looks
      and boards (`CONV_INFO_BUILD`, the crowd sets), if a mod needs them
      ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#editing))
- [ ] **edit** A tab for each writer the **write** task above adds

## Parameters

**Goal:** the tuning values in the `TBB1`/`TBL1` tables and the
executable: prices, growth rates, event odds, match settings and so on.

**Works today:** every `PARAM/` table's layout is known and `tbb.py
replace` swaps any table. The economy's constants in the executable are
traced and changed by named LMASTER switches.

**Done when:** every table and constant has named fields, a writer and,
where a mod would touch it, a switch or a tab.

The club game:

- [ ] **understand** Training and camps: the scale of a practice's
      values, the names of the camp types and youth menus, which camp
      each sponsor frees
      ([`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#still-unknown),
      [`CAMP_FORMAT.md`](DOC/CAMP_FORMAT.md#still-unknown))
- [ ] **understand** Injuries: what calls the practice run (once a turn
      fits the condition line's labels, but isn't traced), and the match
      engine's chance of an injury and of a heavy one (what writes the
      foul record's word at `+8`)
      ([`INJURIES.md`](DOC/INJURIES.md#still-unknown))
- [ ] **understand** The rest of the parameter files' open fields:
      [`REGULATION_FORMAT.md`](DOC/REGULATION_FORMAT.md#still-unknown),
      [`CLUBRESULT_FORMAT.md`](DOC/CLUBRESULT_FORMAT.md#still-unknown),
      [`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md#still-unknown),
      [`TEAMINIT_FORMAT.md`](DOC/TEAMINIT_FORMAT.md#still-unknown),
      [`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#still-unknown),
      [`PLRESOURCECOMMON_FORMAT.md`](DOC/PLRESOURCECOMMON_FORMAT.md#still-unknown),
      [`ECONOMY.md`](DOC/ECONOMY.md#still-unknown),
      [`0SYSTEM_DIR.md`](DOC/0SYSTEM_DIR.md#still-unknown)

The match:

- [ ] **understand** The tactics AI files: which gait each move order
      kind is (its animations have no names), the kicker roles' yes/no
      and the three receiver handlers, and `Combi3`'s presets 22–34
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#still-unknown))
- [ ] **understand** `GAMEDATA.BIN`: the rest of a ball-contact record,
      what sets a player's record, and whether anything reads
      `AI_PARAM.BIN`
      ([`GAMEDATA_FORMAT.md`](DOC/GAMEDATA_FORMAT.md#still-unknown))
- [ ] **understand** Match parameters: the kick kinds that share a
      builder and where some are first set, the flag bits, the getter
      calls with no class, the sources of parameters 5, 16 and 24, what
      the kind table's float scales and what the events `0x68`–`0x6d`
      start
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#who-reads-each-parameter),
      [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#still-unknown))

## Text

**Goal:** message text in every language slot, including event dialogue,
news and mail.

**Works today:** every message in every language has a writer
(`mbb.py`) and the Text tab, and the event, news and mail tables are
parsed (`evsdatabin.py`). `--mod real-names` gives every league, club
and nation its real name.

**Done when:** every message category is traced to the screen that shows
it, and any message can be changed in the Text tab.

- [ ] **understand** Message text: the screen-set variables, the raw
      `0x0A`/`0x0D` bytes, the rival owner's name, the `1000xx`
      categories and where the speaker names (`{name:N}`) come from
      ([`MBB_FORMAT.md`](DOC/MBB_FORMAT.md#still-unknown)); the NEWS
      columns `+0x20`, `+0x60` and `+0x70`
      ([`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md#still-unknown))
- [ ] **understand** Events and procedures: the request fields, loan
      availability, the instruction-age rows, and the screens that start
      procedures 9, 14/16/18, 22 and 28
      ([`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md#still-unknown))
- [ ] **understand** The event records: what `EVENT` `+0x0c`, `+0x1c`,
      `+0xdc` and the five triplets are, the names of the condition and
      handler kinds, and what PAL's records 352 and 353 (a player comes
      to the office wanting a word) are for and why the Japanese disc
      holds them as inactive stubs
      ([`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md#still-unknown))

## Graphics and sound

**Goal:** extract textures, models and sound; edit them after the data.
The one exception is bringing Nexxus's LMAST Realism texture pack onto
the disc.

**Works today:** textures go to PNG, models to OBJ and glTF, sound to WAV
and MIDI. `svr.py` rebuilds every texture file and writes a picture into
a texture; `csp.py` writes same-size textures in CSP packs (all 489 PAL
and 438 Japanese packs rebuild byte for byte). LMAST Realism's crests and
match pictures and its `Fixes` and `Leagues` folders are on a disc
through `--mod realism`, tested in PCSX2 (its `Adboards` folder stays
off the disc since 2026-12-05).
`--mod modern-font` draws the main text in a new face (both releases;
Noto Sans JP for the Japanese release's kana and kanji).

**Done when:** every texture file can be written back and the pack's
chosen folders are seen on a disc in the game.

- [ ] **read** `ACROBATA/`: the `ABDT` scene layout, the `ABRS` header
      table and chunk header `+0x14`, which code asks for which scene,
      and why `W_BG_WALK_007` has no scene id
      ([`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md#still-unknown))
- [ ] **read** `OPMOVIE.SFD` (Sofdec video, outside `DATA.CVM`)
      ([`AUDIO_DIR.md`](DOC/AUDIO_DIR.md#still-unknown))
- [ ] **understand** Which screens play which music id and `bgm` track,
      and whether anything plays `MAP06`, `map02`'s songs 3–5 or the
      four banks the code never names
      ([`SOUND_DIR.md`](DOC/SOUND_DIR.md#still-unknown),
      [`AUDIO_DIR.md`](DOC/AUDIO_DIR.md#still-unknown)); closer SPU2
      emulation ([`GAME_DIR.md`](DOC/GAME_DIR.md#still-unknown))
- [ ] **understand** Ninja models: material colours and layer flags,
      hair tint, skin words and submotion interpolation
      ([`NINJA_FORMAT.md`](DOC/NINJA_FORMAT.md#still-unknown))
- [ ] **understand** Rooms and people (`BG/`): the room table's fields,
      a room's palette, `HUMANID.BIN`'s object kinds and roles
      ([`BG_DIR.md`](DOC/BG_DIR.md#still-unknown))
- [ ] **understand** Fonts, what is still open: how the picture is
      sampled (the GS filter and clamp), whether a larger atlas fits in
      VRAM, which screens use the small fonts, and the Japanese build's
      open points
      ([`FONT_FORMAT.md`](DOC/FONT_FORMAT.md#still-unknown))
- [ ] **understand** Newspapers: which paper a page uses, the special
      editions, where the ads and cartoons go
      ([`NEWS_DIR.md`](DOC/NEWS_DIR.md#still-unknown))
- [ ] **write** A changed-size texture in a CSP, ACROBATA or `PackData` pack
      (the same-size writers exist: `csp.py`, `acrobata.py`, `packdata.py`).
      The CSP and ACROBATA wrappers, POF0 lists and the executable's index
      copy would be rewritten for a new size, and no picture of LMAST Realism
      needs it yet
      ([`SVR_FORMAT.md`](DOC/SVR_FORMAT.md#writing))
- [ ] **understand** Windows in the Nexxus Drako Multimedia maroon
      (Nexxus's idea, 2026-12-06; a long shot, for some day): the
      game's menu and message windows drawn in NDM's signature maroon
      (`#7f0000`, with gold `#ffd900` where the windows have a second
      colour; Nexxus's design system). First find out what gives a
      window its colour: a texture (a CSP, ACROBATA or common pack,
      which `csp.py`, `acrobata.py` or `svr.py` can already rewrite
      at the same size) or colour values in the code (the `WP::`
      window classes in `SIMPRG.REL`, `CListWindow` in the
      executable), and whether every screen shares one window style.
      Then a switch, probably in the graphics group. Nothing is traced
      yet
- [ ] **test** Modern badges (built 2026-12-06): the position, staff,
      captain and set-piece badges and the shirt-number digits in Roboto
      Condensed and the detailed main position on the player's detail
      page, on both releases. Play the checks of
      [`TESTING.md`](TESTING.md#modern-badges) on `LMAST-test-omnibus.iso`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-badges),
      [`ICON_SHEET.md`](DOC/ICON_SHEET.md))

## Playing a mod

**Goal:** a player turns edits into a disc or an xdelta patch, applies it
to their own disc, and keeps its saves apart, on the PAL release and on
the Japanese one.

**Works today:** `patch_disc.py` builds a disc that boots, and
`vcdiff.py` makes xdelta patches against the Redump image (the tools read
CSO, ZSO and CHD inputs). A modded disc keeps its own saves, `save.py`
and the save editor read and edit PAL career saves (LMASTER full and
max ones too, checked before each write), and
[`INSTALL.md`](INSTALL.md) is the players' guide. `save.py --iso ISO_JP`
reads Japanese saves, and a Japanese third-tier career saves and loads
in PCSX2 (Nexxus's report, 2026-11-12).

**Done when:** the image formats players keep are covered and a career
can be played, saved, edited and carried to a modded disc on both
releases.

- [ ] **rebuild** A Japanese save edited with `save.py --iso ISO_JP` and
      run in the game. Later, but needed before the reverse engineering
      counts as complete (Nexxus's choice, 2026-11-01)
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#the-japanese-release); the
      check is in [`TESTING.md`](TESTING.md#playing-a-mod))
- [ ] **rebuild** Optional: dual-layer images, for a disc that grows
      past a single-layer DVD
      ([`REBUILD.md`](DOC/REBUILD.md#limits))
- [ ] **read** The parts of the save no tool reads: `info.bin` past the
      date, `dm.bin` and the VS data save
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#still-unknown))
- [ ] **understand** The save fields still open: PlPinfo flags and
      dissatisfaction, statistics table 1, the candidate records, the
      other clubs' and staff's untraced bytes, and when the club ranking
      runs
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#still-unknown))
- [ ] **understand** The rest of Virtua Pro Football's save, from VPF's
      code in the sister project: how VPF numbers a new edit player, the
      record bytes the import doesn't read, and `file.inf`'s check
      ([`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md#still-unknown))
- [ ] **edit** A warning in the save editor when PCSX2 is running,
      which lets you carry on (Nexxus's choice, 2026-12-13); on
      Windows and Linux
      ([`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md#still-unknown))
- [ ] **distribute** Optional: faster CHD decoding (a whole disc takes
      about ten minutes in Python) and CHDs with several CD tracks
      ([`REBUILD.md`](DOC/REBUILD.md#compressed-images))

## The LMASTER Mod

**Goal:** the project's own mod, in four editions (lite, classic, full
and max):
fixes for what the release cut or broke, real names, a third tier and a
harder economy. Each fix or improvement is a named `patch_disc.py`
switch tested in PCSX2 ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md)).

**Works today:** the four editions build, with the switches grouped as
[`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels) lists them, and
most are tested in PCSX2. LMASTER 0.9.0 (2026-12-12) shipped lite,
classic, full and max for both releases. Every switch builds on the Japanese release but
`import-legends`, which has nothing to change there (no VPF import);
`modern-font` and `title-banner` draw with a font file (`--font`, and
on the Japanese release `--font-jp` for `modern-font`'s kana and
kanji).

**Done when:** every candidate is built and tested in the game or set
aside, and every switch works on the Japanese release. LMASTER 1.0.0 is
released only once the PAL version is stable, the reverse engineering is
complete ([the end point](#the-end-point)) and no more features are to
be added (Nexxus's choices, 2026-12-11).

- [ ] **write** The LMAST community in the legends (Nexxus's idea,
      2026-12-03): for 1.0.0, Discord-community easter eggs, starting
      with the player editor's *Captain Tsubasa* legends (rows 78–99,
      nation 0xff, so any nation matches), whose names and templates
      could become community members', which also takes the Tsubasa
      names off the disc. Nexxus picks the members (Nexxus's choice,
      2026-12-04), and the rows left over get fictional names Nexxus
      writes (Nexxus's choice, 2026-12-13). Needs each member's
      consent and a name of at most 19
      characters, lower case, in all five languages. The members
      so far are in [`COMMUNITY_LEGENDS.md`](COMMUNITY_LEGENDS.md)
      ([`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#editing))
- [ ] **test** The Nexxus sponsors (`--mod nexxus-sponsors`, in
      the new `easter-eggs` group of full and max; Nexxus's idea,
      2026-12-04): Nexxus Drako Multimedia (id 233) and Nexxus Drako
      Gaming (id 234) are built, with their names, descriptions, logos,
      boards at your ground, fees just above the best of their company
      sizes and a discount (50% as your main sponsor, 30% as a sub) on
      an audio room (233) or a club base's set-up in Oceania (234), and
      checked by emulation, on both releases. Left: everything in the
      game, on `LMAST-test-omnibus.iso` and `LMAST-test-omnibus-jp.iso`
      ([`TESTING.md`](TESTING.md#newer-switches),
      [`TESTING.md`](TESTING.md#the-japanese-release),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [ ] **test** Sponsor offers by your world rank in the game: built
      as `sponsor-offers` and checked by emulation; left the offers
      over a few seasons ([`TESTING.md`](TESTING.md#newer-switches),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers))
- [ ] **test** Your world rank in place of your status, and the best
      players on the Transfer List, in the game: built as
      `world-standing` and `transfer-stars` and checked by emulation;
      left the scouts' finds, a star's signing and the Transfer List
      over a few seasons ([`TESTING.md`](TESTING.md#newer-switches),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [ ] **understand** A Team Stats page in the Information menu
      (Nexxus's idea, 2026-12-11): a screen that shows your club's
      hidden numbers, such as the club status and status rank, the club
      rank and the world ranking position
      ([`RAM_CAREER.md`](DOC/RAM_CAREER.md)). How the menu opens a
      page is traced: page slot 20 is empty and three unreachable
      entries already point at it
      ([`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md#adding-a-page)).
      Match description's window (`WP::CRegulationPlate_Task`) lays
      out message competition + 100 of category 30001 and fills
      number wildcards first; the menu labels are category 1001.
      Every stat has a getter and number wildcards 70 to 73 print
      them. The messages are drafted in `SRC/teamstats.csv` (each stat
      with what it means and its range, Nexxus's request,
      2026-12-14). It is a fifth top-level heading, code 14 (Nexxus's
      choice, 2026-12-14), with a new run of labels; `MesPack.add`
      adds the new messages (ids 200 and 201, clear of `third-tier`'s
      150 to 155). The page code is designed (the open and close handlers
      in the executable's free space, a hook in the body, in
      `INFORMATION_MENU.md`), and built as `--mod team-stats`
      (2026-12-15); what is left is to see it in the game
      ([`TESTING.md`](TESTING.md#newer-switches)) and the Japanese
      release's addresses. It shows your club status, status rank,
      club rank, popularity rank, world ranking points and difficulty,
      not the world ranking's position, which other screens show
      (Nexxus's choices, 2026-12-13 to 15); it goes on LMASTER classic
      and above, as a copy of Match description with a new message
      (Nexxus's choices, 2026-12-14)
      ([`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md#adding-a-page))
- [ ] **understand** Each player's hidden numbers, such as home and
      overseas popularity, in Your Player Info (Nexxus's choice,
      2026-12-15): what the two values
      (`slot+0x238`, [`RAM_CAREER.md`](DOC/RAM_CAREER.md)) mean in
      the game and how Club Info's pages could show them
- [ ] **understand** The readers of your club status that
      `world-standing` leaves alone: the supporters' club
      (`pwkSupCom_ClearSupporterComp`, `0x258430`, three calls),
      `pwkTeam_GetMyClubRank` (`0x259b60`), `pwkUnkei_GetClubStatus`
      (`0x271bb8`) and `SIMPRG.REL 0x1617b8` and `0x161800`. What each
      decides. Each is then chosen on its own (Nexxus's choices,
      2026-12-13): one that changes money or difficulty follows your
      world rank in the `balance` group (max), and the rest follow it in
      `world-standing` ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [ ] **understand** Which stars become free agents during a career,
      and how often: how a club's player is released into the pool,
      whether ranks 12 to 15 ever are, and whether the Transfer List's
      30 places and its stride (`0x25c3b8`) show them. `transfer-stars`
      only helps if they reach the pool
      ([`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#transfer-stars))
- [ ] **understand** What the kit editor's items look like, for the
      kit standard: what the three emblem types, the eight number designs
      and the eleven collars draw; how the shorts number position is
      encoded for a generated kit (the viewer calls 0 off, 1 right and 2
      left, but the states show a number at 0); which shirt colour the
      back and the sleeves take per design; and whether a computer club's
      emblem is drawn at all. A Uniform Viewer or kit editor check with
      save states
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#the-kit-editors-items-and-their-bytes))
- [ ] **edit** The keeper kits' variety: 225 of the 228
      converted keeper kits map to keeper design 35, because the game's
      table (`UNIFORM_GK.TBB`) has 6 colour schemes of one design for the
      outfield designs those clubs get, so there are only 9 different home
      and 6 different away kits. The variety comes from the colours
      only: the table's six colour schemes are edited, with no new code
      (Nexxus's choice, 2026-12-13). Other designs would
      need a roll that overrides the table's choice, which the game never
      does, so that is set aside
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#uniform_gktbb-keeper-kits-made-from-the-outfield-kit))
- [ ] **edit** Candidate: `pattern-variants` and `basic-combinations`
      (group `combination-candidates`, in no edition) let 38 of the 49
      distinct unused combination records load (27 alternatives and 11
      basic records; the other 11 basics can't play as designed). Once the test shows
      whether they play sensibly, they join LMASTER lite if they can
      (Nexxus's choice, 2026-12-05: they restore unused records), else
      full
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#combination-candidates))
- [ ] **test** The combination candidates on `LMAST-test-omnibus.iso`:
      `combiwatch.py watch pine` through a match, judging each new
      record as it starts ([`TESTING.md`](TESTING.md#parameters))
- [ ] **write** A game randomizer for challenge runs and possible
      speedrun categories (Nexxus's plan, 2026-12-11; an idea kept since
      2026-11-19, [`GOALS.md`](GOALS.md#later-goals-variants-and-long-term-mods)).
      It builds on the LMASTER seed and the build manifest, so one
      short string (seed, options and version) rebuilds the identical
      disc, which a race or a leaderboard needs to check a run. The
      writers it can draw on exist: squads and transfers
      (`initteam.py`), players' abilities (`pbdata.py`), where each club
      starts in the leagues, the schedules (`schedule.py`), sponsors,
      kits and the economy's switches. The design (Nexxus's choices,
      2026-12-13): a tool of its own, `SRC/randomize.py`, that calls
      the writers and then `patch_disc.py`, with a tab in `editor.py`
      (a seed box and a tick box for each part); it builds on LMASTER
      full; it can randomize everything a writer covers, each part on
      its own toggle; and it serves seeded challenge runs and fixed
      categories (such as "win the top division" from a random club)
      from the start. A speedrun category
      also needs a fixed start (no randomness the runner can reroll) and
      a clear end condition the game shows on screen
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-lmaster-seed),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#build-manifests))
- [ ] **write** The 32 dialogue categories cut before both releases
      (derby interviews, a facilities tour, notices), restored in
      LMASTER lite if they can be (Nexxus's choice, 2026-12-05): lite
      takes restorations of cut content when a career's save stays
      retail both ways, otherwise full. Restoring them needs new
      triggers in the event system and new English text. The derby
      interviews come first, as a trial, and the other 31 are decided
      after it (Nexxus's choice, 2026-12-13)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md))

Bugs and ideas reported in play (Nexxus's reports, 2026-11-10). None is
investigated yet unless it says so: each needs the cause found in the
game code, then a switch or a decision to set it aside. The first few
are menu and data problems; the match bugs come after them.

- [ ] **understand** Bug: on a switch of play from wing to wing, the
      player chosen to receive the ball is sometimes from the wrong side
      of the pitch. One cause is found and has a candidate switch,
      `chase-nearest` ([`DONE.md`](DONE.md#the-lmaster-mod)). Still
      open: whether the receiver pick itself (`RoleBallCarrier`
      `0x11aed8`; own side only, side frame per slot) also chooses a
      wrong-side receiver. The 2026-12-04 state (slot 2) is a long ball
      from the centre to the right wing, to Union's player at index 5;
      next, read the scorers' values for each candidate from a state
      paused as the pass is chosen
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#tested-in-pcsx2),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#who-goes-for-a-pass-in-flight))
- [ ] **test** Who chases a pass: `--mod chase-nearest` (lite, in
      `match-fixes`) sends the team-mate who reaches a pass in flight
      0.3 s sooner than its receiver; watch passes that run on on
      `LMAST-test-omnibus.iso`. The code says the receiver should then
      stand: only the collector gets a chase duty, so a state where he
      still runs is the one to save
      ([`TESTING.md`](TESTING.md#parameters),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] **test** Side 1's through balls: `--mod through-balls` (lite)
      fixes the kick loops in place; watch both clubs' through balls in
      both halves on `LMAST-test-omnibus.iso`
      ([`TESTING.md`](TESTING.md#parameters))
- [ ] **understand** Bug: a player with the ball in the attacking third
      sometimes turns and sprints back, passing only in his own third.
      The 2026-12-05 state caught the decision right after a run: a
      180° pass cone and a vision radius of 100 hide the forwards, and
      every forward dribble scores 0 while a marker stands goal-side.
      Dribble direction 0 escapes the backward rule and is the likely
      run, but what it steers toward is not traced. Next: two or three
      states 0.5 to 1 s apart while a carrier runs back, then trace
      direction 0. Nexxus now sees combinations run where players used
      to turn back
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#how-a-dribble-is-scored),
      [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#tested-in-pcsx2))
- [ ] **understand** Bug: the ball sticks at a player's feet or in no
      man's land and the player stands still for a while, in quick play
      sometimes for a whole half. Find what holds the ball carrier's
      decision
      ([`GAMEDATA_FORMAT.md`](DOC/GAMEDATA_FORMAT.md#still-unknown))
- [ ] **test** Throw-ins that go out: `--mod dribble-touchline`
      (lite, in `match-fixes`) keeps a dribble 3 m inside the lines;
      watch throw-ins and wing play on `LMAST-test-omnibus.iso`
      ([`TESTING.md`](TESTING.md#parameters),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] **understand** The throw-in's open questions: `PlayRWTB`'s slot 9
      and the receiver's late change of direction; a state the moment
      the receiver has the ball, before his first touch, and one a few
      frames later, would show one fresh decision
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown))
- [ ] **understand** The rest of the match AI review (Nexxus's
      request, 2026-12-05): the roles, the duty function `0xb42f0`, the
      plays and how they hand the ball on, so the three traced bugs are
      seen in context and the switches that change them, in lite since
      0.8.0, don't clash. Done (2026-12-10): the 75 readers of the
      header's named receiver (`+0x14`) are listed and the likeliest to
      clash read; the duty bytes have one writer, every role starts
      `PlayFollowBall` for duty 2 or 3 through one helper, and in every
      mode only the collector gets either when the receiver is on his
      side. Left, read in Ghidra (`python SRC/snr2.py ghidra`,
      [`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#reading-an-overlay-in-ghidra)),
      not with `snr2.py dis`: who writes `+0x14` and what the other
      readers do with it; who starts the plays no role loads; the mode
      word's open tests (mode 3's angles, the kick-kind flag bits,
      `+0xfdc8`, `+0xfe14`) and the two tests that give duty 6; the
      places that load `0x26` for the free kicks, corners and
      `SideAttack`, not yet sorted into play ids and role ids; and what
      the ball state word `+0x4b98` is. Each answer goes into
      `MATCH_AI.md`'s "Still unknown" first
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#who-else-reads-the-named-receiver),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown))
- [ ] **understand** Why each developer launcher entry that hangs or
      goes straight back fails (21 of the 61: 17 that hang and 4 that
      go straight back, listed in
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher)): what
      each test module expects that the launcher's new game doesn't set
      up (a file, an overlay, a task, a heap, a competition under way).
      CSE TEST waited for the French Club Cup and is fixed; the four
      that go straight back are explained
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#why-entries-go-straight-back)).
      Of the 17 that hang, four are empty tests that wait for a
      button, EMBLEM EDIT TEST can never leave (left as it is, Nexxus's
      choice, 2026-12-13) and SPRITE TEST lists a
      folder on the developers' PC
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#empty-tests-that-wait-for-a-button)).
      PLAYER CONTRACT and PLAYER EDIT lacked their overlay, which
      `--mod launcher` now loads for them (both open in PCSX2), and
      BOOT CHECK lacked `saveprg`, now loaded too (to test,
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-overlay-the-player-entries-need)).
      Five more are real tests that leave on ✕ or △
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#tests-that-leave-on-a-button)).
      SIDE MENU, which needs a parent screen, is left as it is
      (Nexxus's choice, 2026-12-13). GAME and BC TEST started a
      match with nothing set up; `--mod launcher` now runs VS mode for
      them (to test,
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-match-entries)). GAME
      INCOME was to get a match only if that fix gave one it could
      reuse (Nexxus's choice, 2026-12-13); it doesn't, since GAME
      INCOME needs a career match, so it stays as it is.
      Tried in PCSX2 (Nexxus's report, 2026-12-15): 3D TEST, TOUMURA
      TEST, MANA PLAN TEST, INOUE TEST and SPANVERSE TEST leave as
      planned. Still to explain: GAME plays VS mode's music with no
      picture and BC TEST hangs; SAKAUE TEST and ARRAY BLOCK TEST hang
      on ✕ and HAYASI TEST on △ instead of leaving; CSE TEST hangs
      after the roll; BOOT CHECK runs the memory card check, then
      crashes to the BIOS; INITIAL PERSONNEL AFFAIRS opens (a Financial
      support box, then an early Personnel menu) but crashes deeper in.
      Nexxus's goal (2026-12-11) is every entry working
- [ ] **write** Fix the launcher entries in the `launcher` switch, one
      at a time as each cause is found, so every entry of the menu
      works (Nexxus's goal, 2026-12-11). Done: CSE TEST (four words of
      `TESTPRG.REL`), and IWASAKI TEST and INITIAL PERSONNEL AFFAIRS
      (a real setup in place of each stub)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools))

## The end point

**Goal:** the reverse engineering is complete: every file, every line of
code and every mechanic of the game fully documented, on both releases
(Nexxus's definition, 2026-11-01;
[`GOALS.md`](GOALS.md#when-the-reverse-engineering-is-complete)).

**Works today:** every folder of `DAT/` has a doc and a tool whose `info`
passes over all of it, about 12,600 symbols of the executable are named,
and the Japanese release is extracted and read by the same tools through
`gamever.py`. `regress.py` checks every tool against a baseline.

**Done when:** every doc's "Still unknown" list is empty or shows what
has no effect on the game, on both releases, and the editors work on the
Japanese release as on PAL.

- [ ] **read** Decide `snr2.py`'s future now that Ghidra reads the R5900
      code (Nexxus, 2026-12-10: use Ghidra for future reverse
      engineering, or deprecate or enhance `snr2.py`). It stays for now:
      `gamever.py` and the regression checks use it. Candidates to
      enhance: load `SLES_541.51` into Ghidra with its 12,600 names, so
      the import stubs resolve to code and not only a name; name local
      functions beyond the vtable methods; a wrapper that runs
      `analyzeHeadless` for a function list. Deprecate `dis` only once
      Ghidra covers what `gamever.py` needs
      ([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#reading-an-overlay-in-ghidra))
- [ ] **write** A shared library of the parsers both games use (`pac`,
      `tbb`, `svr`) for LMAST-Reverse and VPF-Reverse, so a fix lands
      once. It cuts across the one-script-per-tool rule, so do it only if
      the two copies start to drift
- [ ] **understand** The runtime memory map's open questions: every
      "Still unknown" list of [`RAM_MAP.md`](DOC/RAM_MAP.md#still-unknown),
      [`RAM_MATCH.md`](DOC/RAM_MATCH.md#still-unknown),
      [`RAM_CAREER.md`](DOC/RAM_CAREER.md#still-unknown) and
      [`RAM_SEASON.md`](DOC/RAM_SEASON.md#still-unknown), and the
      Japanese release's addresses (they follow from `gamever.py` once a
      row is confirmed in the game)
- [ ] **read** `GAME/` leftovers: what `CStadiumCollision` does with
      the `SHADOWCOLLI.PAC` and `WALLCOLLI.PAC` triangles (the format is
      read, [`LBI_FORMAT.md`](DOC/LBI_FORMAT.md#still-unknown)), the
      `RBD0` trailer's values (a big-endian u16 array, layout read), what
      `TEAM.TMB`'s 23 numbers index, what
      `BACK_MATCH.TBB` is for and whether anything reads
      `TACTICS_PLAYBOOK_EDIT.TBB`, the cut-in pack's `CIB0` records
      (`BMT1` is read, a spline), the commentary's `BCR2`/`BCB3`/`BCV` records, whether the
      game loads `GAME/EFFECTS.DAT` and `TRAINING.DAT` or only the
      `SOUND/` files of the same names, and the `DTPK` kinds
      ([`GAME_DIR.md`](DOC/GAME_DIR.md#still-unknown))
- [ ] **read** `SEQ/`: `INFORMATION.WPX` and the command sets of the two
      2004 scripts
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#still-unknown))
- [ ] **read** Later (the project serves the English release first), but
      needed before the reverse engineering counts as complete: the
      Japanese release's differences still open
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#still-unknown))
- [ ] **read** The small open lists of the container, disc and
      test-data docs: [`DATA_CVM_EXTRACTION.md`](DOC/DATA_CVM_EXTRACTION.md#still-unknown),
      [`PAC_FORMAT.md`](DOC/PAC_FORMAT.md#still-unknown),
      [`CSE_FORMAT.md`](DOC/CSE_FORMAT.md#still-unknown) (including the
      `0x200` bit of an animation track's kind),
      [`ZBF_FORMAT.md`](DOC/ZBF_FORMAT.md#still-unknown),
      [`PS2MC_FORMAT.md`](DOC/PS2MC_FORMAT.md#still-unknown),
      [`PRELOAD_DIR.md`](DOC/PRELOAD_DIR.md#still-unknown),
      [`TEST3D_DIR.md`](DOC/TEST3D_DIR.md#still-unknown),
      [`CLUB_LIMITS.md`](DOC/CLUB_LIMITS.md#still-unknown),
      [`WIDESCREEN.md`](DOC/WIDESCREEN.md#still-unknown)
- [ ] **understand** Game flow: which `Sche.YearEnd` value is which
      ending, how PlayAcrobata maps its argument to a scene, the
      sequencer's remaining commands and global records 0–12, and which
      players have a fixed detail-screen comment
      ([`GAME_FLOW.md`](DOC/GAME_FLOW.md#still-unknown),
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#still-unknown))
- [ ] **understand** The overlay loader: where the overlay index comes
      from, and whether anything calls `snDllMove` or `snDllGetFreeMemory`
      ([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#still-unknown))
- [ ] **understand** Move the match-engine sections of
      [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md) (about 900 lines: player
      parameters, who reads each, kick kinds, tendencies, press and
      carry) to a doc of their own (Nexxus's choice, 2026-12-13),
      linked from
      [`GAME_DIR.md`](DOC/GAME_DIR.md). Many links point at their
      anchors (`#the-kick-kinds`, `#the-tendencies`,
      `#who-reads-each-parameter`), so the split updates them
