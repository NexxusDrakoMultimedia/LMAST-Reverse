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

1. **The LMASTER Mod: a review of the match AI as a whole** (Nexxus's
   request, 2026-12-05), so the switches under test (`chase-nearest`,
   `through-balls`, `dribble-touchline`) are seen in context and don't
   clash, before each joins an edition
   ([the task](#the-lmaster-mod),
   [`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown)).
2. **The LMASTER Mod: release LMASTER classic** (Nexxus's request,
   2026-12-05): it launches with LMASTER 0.8.0, when Nexxus decides.
   LMASTER-Mod already lists the edition (its `release.toml`, README
   and changelog); left are classic's save checks in `TESTING.md` and
   moving LMASTER-Mod's pin to an LMAST-Reverse commit with classic
   ([the task](#the-lmaster-mod),
   [`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md)).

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
| [**The LMASTER Mod**](#the-lmaster-mod) | lite, classic, full and max build, with most switches tested in PCSX2; every switch builds on the Japanese release, the four editions included | the candidates and the bugs reported in play (the in-game checks are in `TESTING.md`) |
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
- [ ] **understand** Reincarnated players and growth spurts: where the
      game reuses a retired player's id for a new young player and sets
      his age, which date byte the strongest spurt tests, and how
      `0x243a80` turns a spurt's strength into experience (Ohayoghurt's
      question, 2026-12-04)
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#potential-and-the-starting-abilities))
- [ ] **understand** Stadiums: byte `+0x0c` of your stadium record and
      the names of its 6 advert slots
      ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#still-unknown))
- [ ] **understand** Kits and faces: the face block-4 header, the kit
      tables' open side fields and descriptor bytes 14–15
      ([`PLAYER_DIR.md`](DOC/PLAYER_DIR.md#still-unknown),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#still-unknown))
- [ ] **read** `EMBLEM/`: tables 29–31 of `EDIT_PLAYER.TBB` (the
      aptitude blend and the hexagon graph), and the field layouts of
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
`--mod modern-font` draws the main text in a new face (PAL).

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
- [ ] **understand** New position badges (Nexxus's idea, 2026-12-06).
      The badges (GK, DF, CB, WG and so on, 24x18 cells with a coloured
      bar) are on picture `gp_icn_00<n>` in `CSE/GP_ICON<n>.CSP`
      entry 1 (256x256, 8 bpp), with byte-identical copies in
      `PRELOAD/SIMLOCALMEM<n>.PAC` entry 3 and
      `PRELOAD/TACTICSMATCHLARGE<n>.PAC` entry 5 (so `--copies`). The
      sheet has 19 positions in three sets: the four broad ones, a
      9-position set and a 13-position set (UV records at SLES
      `0x399cc0`, group starts at `0x39a728`; the cells must not move).
      Three options; Nexxus's choice (2026-12-06) is (a) and (c):
      (a) redraw the letters in Roboto Condensed, the modern-font face,
      as a same-size `svr.py replace` plus `csp.py replace`;
      (b) use the Japanese badges, which are already on the PAL disc as
      `GP_ICON0.CSP` entry 1 (byte-identical to every Japanese slot):
      copy that entry into the English slot; it reads SB for FB, OM for
      AM and CAP for CPT (not chosen: it looks much the same as now);
      Nexxus prefers the drawing of slot 6 (`GP_ICON6.CSP`, same
      labels, different anti-aliasing and palette) to the English
      slot 1 (2026-12-06): a byte copy of its entry 1 into slot 1 is
      the cheapest change, and the base for (a). If the Roboto
      Condensed redraw looks worse than slot 6, the PAL switch uses
      slot 6 as it is (Nexxus's choice). Only if Roboto Condensed wins
      is the Japanese release redrawn too, keeping its own labels (SB,
      OM, CAP); otherwise its badges stay retail (Nexxus's choice,
      2026-12-06);
      (c) show a player's detailed main position with the 9- or
      13-position badges where the game shows only the broad four.
      Still to find: which screens draw which set
      (`Detail_DrawPositionIconCB`, SLES `0x282850`, untraced), whether
      drawing reads the `0x399cc0` table or the CSE crops, and for (c)
      where a detailed position comes from (a player record field or
      the formation slot). Nothing written into a doc yet; a
      `GP_ICON` format note belongs in the CSE doc when this starts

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
most are tested in PCSX2. Every switch builds on the Japanese
release, and `modern-font` and `title-banner` draw with a font file
(`--font`).

**Done when:** every candidate is built and tested in the game or set
aside, and every switch works on the Japanese release.

- [ ] **distribute** LMASTER classic in LMASTER 0.8.0 (Nexxus's
      choice, 2026-12-05; the date is Nexxus's call). LMASTER-Mod lists
      the edition beside lite, full and max; its pin still names an
      LMAST-Reverse commit without classic, so the release moves it
      (the edition is built, [`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md);
      its save checks are in [`TESTING.md`](TESTING.md#lmaster-classics-saves))

- [ ] **write** The player editor's text in French, German, Italian
      and Spanish, before LMASTER 1.0.0 (Nexxus's choice, 2026-12-03):
      in PAL's category 2000 the whole editor is "dummy"
      or missing in those languages (about 229 messages each outside
      the call names: the labels 5-6, 1000-1153 and 2002-2015, the
      prompts from 3000, the item 203); English has them since
      `--mod player-editor`'s `PLAYER_EDITOR_LABELS`. Translate them
      from the Japanese, and check whether the comments block
      6000-6066 (67 Japanese, 64 per European language; English 6020
      is "dummy" and 6021 holds the Japanese 6020's sense) is shifted
      by one ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-player-editor))
- [ ] **write** The rest of the untranslated text in French, German,
      Italian and Spanish, before LMASTER 1.0.0 (Nexxus's choice,
      2026-12-03): list every message of `MES.PAC` that is "dummy",
      empty or missing in one of those languages, or still holds the
      English text, where English has real text (`python SRC/mbb.py
      csv`), and the text the LMASTER switches add in English only;
      then translate what the game shows
      ([`MBB_FORMAT.md`](DOC/MBB_FORMAT.md#languages),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md))
- [ ] **write** Legends for imported players (Nexxus's idea,
      2026-12-03): a Virtua Pro Football player loaded in the editor
      skips the legend check (traced 2026-12-05: the import goes from
      step 8 straight to 15, past the build's steps 9 to 14), so let an
      imported player whose name, nation and position match become that
      legend. Needs Nexxus's choice first: whether the legend's template
      replaces the imported player's VPF abilities or only fills what
      VPF does not carry
      ([`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#the-legends))
- [ ] **understand** How the player editor's items work (Nexxus's
      idea, 2026-12-05): what the rest of each item's 144 bytes in
      `EDIT_PLAYER.TBB` table 19 sets (only byte 0, the body part, and
      the personality overrides from byte 1 are known), what the 116
      bytes of an item set's bonus (table 21) hold, whether the first
      item of each body part counts as worn, and so what wearing an
      item does to a new player; the code is `YRSTPRG.REL 0x1c078`
      and `0x1c5d0`
      ([`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#still-unknown),
      [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-items))
- [ ] **write** The LMAST community in the legends (Nexxus's idea,
      2026-12-03): for 1.0.0, Discord-community easter eggs, starting
      with the player editor's *Captain Tsubasa* legends (rows 78–99,
      nation 0xff, so any nation matches), whose names and templates
      could become community members', which also takes the Tsubasa
      names off the disc. Nexxus picks the members (Nexxus's choice,
      2026-12-04). Needs each member's consent and a name of at most 19
      characters, lower case, in all five languages
      ([`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#editing))
- [ ] **write** Easter egg: Nexxus Drako as two main sponsors
      (Nexxus's idea, 2026-12-04; made exact 2026-12-05): Nexxus Drako
      Multimedia (id 233) is a big company, size 1, and Nexxus Drako
      Gaming (id 234) a small one, size 6, both of stable operation (4),
      each with its fee in line with its size and a description of its
      own. The game offers companies by size through your status band's
      quota rows, so the big one is in the running for the big clubs
      (bands 5-8 always, band 4 in 70% of builds) and the small one for
      the small clubs (bands 0-2 always, band 3 in 60%), with the
      offers' rules left as on the retail disc (Nexxus's choice,
      2026-12-05, over a guaranteed offer or more candidates, which
      would only add bigger companies). The new ids follow the sponsors
      (1-200), the rival's BIG-BANG group (201-205, never touched), the
      kit suppliers (206-212) and the TV stations (213-231), which share
      the name list (message category 10000) and the logo packs (232
      entries, id − 1; entry 231, which id 232 would use, is the adidas
      "+10" logo, so it stays). Their logos are in LMASTER-Mod's
      `logos/` (`nxd-` and `ndg-`, all rights reserved); the
      Multimedia board moves off the adidas board LMAST Realism replaces
      today, so adidas goes back to vanilla and both boards show through
      `sponsor-boards` (Nexxus's request, 2026-12-05; LMAST Realism's
      own pack drops its adidas replacement). Traced (2026-12-05):
      the record accessors (`plSponsor_GetDb` `SIMPRG.REL 0x160dc0` and
      `0x160e98`, each refusing ids above 212), the offer list's id
      loop (`0x160db8` returns 212), the taken table's size (the word at
      `0x23d9b8`), the logo packs' indexes in the executable
      (`0x34d3d8`, counts at `0x519918`), the board clamp
      (`GAMEPRG.REL 0x1d31b8`) and the text (categories 10000, 110000
      and 950). Left: the switch itself, its docs and a test in PCSX2;
      a save that has signed either sponsor is not safe on a disc
      without the switch, so it goes in full, not lite
      ([`ECONOMY.md`](DOC/ECONOMY.md#how-many-candidates-and-which),
      [`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md))
- [ ] **write** Sponsor offers by the LMASTER tiers and eras
      (Nexxus's wish, 2026-12-03; Nexxus's choice, 2026-12-05): the
      offers your club gets follow the sponsor tiers (your club's live
      world ranking, as the computer clubs' sponsors do) and the eras.
      Today the game draws the offers' company sizes by your club
      status and their number by your popularity at home, and its 20
      swaps favour the lowest record ids. Left: where the tier replaces
      the status band's quota rows, and what the eras change in the
      offers (the operation ratings already follow `sponsor-eras`)
      ([`ECONOMY.md`](DOC/ECONOMY.md#how-many-candidates-and-which))
- [ ] **understand** What the kit editor's items look like, for the
      kit standard: what the three emblem types, the eight number designs
      and the eleven collars draw; how the shorts number position is
      encoded for a generated kit (the viewer calls 0 off, 1 right and 2
      left, but the states show a number at 0); which shirt colour the
      back and the sleeves take per design; and whether a computer club's
      emblem is drawn at all. A Uniform Viewer or kit editor check with
      save states
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#the-kit-editors-items-and-their-bytes))
- [ ] **edit** The keeper kits' variety (open question): 225 of the 228
      converted keeper kits map to keeper design 35, because the game's
      table (`UNIFORM_GK.TBB`) has 6 colour schemes of one design for the
      outfield designs those clubs get, so there are only 9 different home
      and 6 different away kits. Other designs would need a roll that
      overrides the table's choice, which the game never does
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#uniform_gktbb-keeper-kits-made-from-the-outfield-kit))
- [ ] **rebuild** **Needed before LMASTER 1.0.0** (Nexxus's choice,
      2026-11-01): every switch works on the Japanese release
      (SLPM-66316), except the modern font, which may be PAL only
      (Nexxus's choice, 2026-11-13). The release itself is Nexxus's call,
      when testing, features and reverse engineering feel complete; this
      is its one firm requirement. Every switch and LMASTER lite,
      classic, full and max build on the Japanese disc. The Japanese text Claude wrote
      ships unchecked until someone reports a mistake (Nexxus's choice, 2026-12-03;
      [`TESTING.md`](TESTING.md#the-third-tiers-rules-text-in-japanese-in-need-of-a-checker)).
      Left: a Japanese disc built with the switches needs playing in the
      game beyond the tutorial's playoffs (a third-tier disc boots,
      starts a career and saves and loads, Nexxus's reports 2026-11-12)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc))
- [ ] **edit** Candidate: `pattern-variants` and `basic-combinations`
      (group `combination-candidates`, in no edition) let 38 of the 49
      distinct unused combination records load (27 alternatives and 11
      basic records; the other 11 basics can't play as designed). Once the test shows
      whether they play sensibly, they join LMASTER lite if they can
      (Nexxus's choice, 2026-12-05: they restore unused records), else
      full
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#combination-candidates))
- [ ] **test** The combination candidates on `LMAST-test-chase.iso`:
      `combiwatch.py watch pine` through a match, judging each new
      record as it starts ([`TESTING.md`](TESTING.md#parameters))
- [ ] **write** The 32 dialogue categories cut before both releases
      (derby interviews, a facilities tour, notices), restored in
      LMASTER lite if they can be (Nexxus's choice, 2026-12-05): lite
      takes restorations of cut content when a career's save stays
      retail both ways, otherwise full. Restoring them needs new
      triggers in the event system and new English text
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
- [ ] **test** Who chases a pass: `--mod chase-nearest` (group
      `match-candidates`) sends the team-mate who reaches a pass in
      flight 0.3 s sooner than its receiver; watch passes that run on
      on `LMAST-test-chase.iso`
      ([`TESTING.md`](TESTING.md#parameters),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] **test** Side 1's through balls: `--mod through-balls` (lite)
      fixes the kick loops in place; watch both clubs' through balls in
      both halves on `LMAST-test-chase.iso`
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
      (group `match-candidates`) keeps a dribble 3 m inside the lines;
      watch throw-ins and wing play on `LMAST-test-chase.iso`
      ([`TESTING.md`](TESTING.md#parameters),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] **understand** The throw-in's open questions: `PlayRWTB`'s slot 9
      and the receiver's late change of direction; a state the moment
      the receiver has the ball, before his first touch, and one a few
      frames later, would show one fresh decision
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown))
- [ ] **understand** A review of the match AI code as a whole (Nexxus's
      request, 2026-12-05): the roles, the duty function `0xb42f0`, the
      plays and how they hand the ball on, so the three traced bugs are
      seen in context and the switches that change them don't clash.
      It includes who else reads the header's named receiver (`+0x14`),
      which `chase-nearest` leaves set
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#still-unknown))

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
- [ ] **understand** Decide whether the match-engine sections of
      [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md) (about 900 lines: player
      parameters, who reads each, kick kinds, tendencies, press and
      carry) move to a doc of their own, linked from
      [`GAME_DIR.md`](DOC/GAME_DIR.md). Many links point at their
      anchors (`#the-kick-kinds`, `#the-tendencies`,
      `#who-reads-each-parameter`), so a split needs them updated
