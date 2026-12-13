<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The player editor (Player Edit) and its legends

The player editor makes your club an edit player: a 16-year-old you
design yourself, who joins the youth team. You pick his looks, the
items he wears, his name, nation, positions and the name the
commentator calls him by, and the game works out his abilities from
those choices. Name him after one of 100 legends, with the legend's
nation and position, and he is built from the legend's own template
instead. The editor is `PLAYEREDIT_MODULE` in the overlay
`YRSTPRG.REL`, sequencer module 63 (PlayerEdit). It reads the tables
of `DAT/EMBLEM/EDIT_PLAYER.TBB` and the text of message category 2000.

This doc is the overview of the editor as a system: how you reach it,
its screens, how it builds the player, and the legends. The facts it
builds on stay in their own docs, and are linked, not repeated:

| What | Where |
|---|---|
| `EDIT_PLAYER.TBB`, its 32 tables, the edit work and the items | [`EMBLEM_DIR.md`](EMBLEM_DIR.md#edit_playertbb) |
| The call names (the commentator's name for your player) | [`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names) |
| The 100 legends, with their English and Japanese names | [`LEGEND_LIST.md`](LEGEND_LIST.md) |
| When the game offers the editor (the year start) | [`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation) |
| `--mod player-editor`, which opens the editor on PAL | [`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor) |
| `--mod import-legends`, legends for imported VPF players | [`LMASTER_MOD.md`](LMASTER_MOD.md#legends-for-imported-players) |
| The legends' spelling fixes (`--mod retail-text`) | [`LMASTER_MOD.md`](LMASTER_MOD.md#retail-text-fixes) |
| A *Virtua Pro Football* edit player and its import | [`PMPLAYER_FORMAT.md`](PMPLAYER_FORMAT.md), [`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-edit-player-from-virtua-pro-football) |

Players who want the list as a guide (proper names, grouped by
position, with the steps to make a legend) have `LEGENDS.md` in the
LMASTER-Mod repository. It is written from the same data.

## Reaching the editor

The offer comes at a year start (week 1, July) when your club has no
edit player, and you are in the top division or past the first two
seasons. Misato asks "Create a player?", and Yes opens the editor. The
details are in [`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation).

| Disc | What happens |
|---|---|
| The Japanese release | the offer is made, and the editor's first question (load a *World Football Climax* player?) goes on to the build on No |
| The PAL release | the offer is made only with VPF Import on in the game settings, after a *Virtua Pro Football* player has been loaded. No to the first question closes the editor, so the PAL build can't be reached (**confirmed**, [`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor)) |
| LMASTER full and max (`--mod player-editor`) | the offer is made whatever VPF Import is set to, Yes to the first question loads a VPF player, and No builds one as on the Japanese release |

## The screens

The build from scratch (on No to the first question) runs these
screens in order. The PAL release kept all of them, and their English
text, though no retail PAL player could reach them; the PAL manual
(p.34) describes them.

| Step | Screen | What you choose | Where it is documented |
|---|---|---|---|
| 1 | Appearance Edit | his looks, and how he wears the kit (sleeves) | – |
| 2 | Param Edit | one item for each of 8 body parts, A (head) to H (lower leg) | [`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-items) |
| 3 | Name | up to 19 characters; a legend's name picks a template | [The legends](#the-legends) |
| 4 | Nationality | any of the game's nations | – |
| 5 | Position and Preferred Areas | up to three positions, and the areas he is strong in | – |
| 6 | Call name | a name from the commentator's list, by initial | [`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names) |

Then the game builds the player and he joins the youth team. The
screen names are the English labels that `--mod player-editor` gives
the editor ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor)); the
retail PAL text left several as "dummy". Which field each appearance
choice sets is not traced.

## How a player is built

The build has two drivers, run one after the other (**confirmed**,
`YRSTPRG.REL`). They work on the edit work's `PlPbase`, the player's
record in the layout of [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md).

1. `0x1a9c8` asks the legend check (`0x1ac80`) whether the name, nation
   and position make a legend. If they do, it stores 1 at the work's
   `+0x58` and copies the legend's template (`0x1ba58`), and nothing
   else runs in this driver. If not, it stores 0 there and builds the
   player from the tables by nation and position: base abilities,
   position and side aptitudes, dissatisfaction weights, personality,
   policy, abilities 45–63, tendencies, skills and play styles
   (`0x1ae98` to `0x1b9b8`, tables 0–18, 27 and 28). It then sets the
   player's rank (`+0x18`) to 12 (`0x1aa54`).
2. `0x1aa70` reads `+0x58`. For an ordinary player it applies the 8
   items (`0x1c078`, table 19), a full item set's bonus (`0x1c5d0`,
   tables 20 and 21), and the tendencies and skills his position adds
   (`0x1cb18`, `0x1cb88`, tables 22 and 23). For a legend it skips all
   four. Both then get the club-rank factor (`0x1cc08`, table 25),
   which scales abilities 0–32 by 94% to 100% by your club's rank.

Every slot counts, with no skip: the editor starts each slot on its
body part's first item, so a player made without touching Param Edit
still gets that default outfit (tone 2, some abilities up to +16,
three skills and two play styles). What each item and set gives is in
[`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-items).

So a legend wears items but gains nothing from them, and a legend made
at a low-ranked club comes out up to 6% weaker in abilities 0–32, as
any edit player does (**confirmed** from the code; not seen in the
game). What each table holds is in
[`EMBLEM_DIR.md`](EMBLEM_DIR.md#edit_playertbb).

## The legends

### How a name is matched

`0x1acd0` takes the player's name (19 bytes, `0x1d580`), turns it into
the form the list uses (lower case; on the Japanese release
half-width kana become full-width, `plMisc_HanZenKana`) and compares it
with 300 strings, messages 2000:9000–9299 of the editor's text. A match
with string *i* sets the work's `+0x60` to *i* mod 100, the row of
`EDIT_PLAYER.TBB` table 26. The three hundreds are three ways to type
one legend: the surname ("beckenbauer", 9009), the full name ("franz
beckenbauer", 9109), and the surname again (9209, perhaps a variant in
other languages). The comparison is a plain `strcmp` of the first 19
characters, lower-cased, against each string in turn; the first match
wins and nothing is trimmed, so a stray space in a string must be
typed too. The five European languages share the same strings
(**confirmed**).

What a player can type is set by the game's name keyboard, the same on
every name screen (Nexxus's report and screenshots, 2026-12-13, on the
Edit club screen's owner name). It has three pages and SPACE:

| Page | Characters |
|---|---|
| Normal | A–Z, a–z and `.` |
| Special | Á É Í Ó Ú À È Ì Ò Ù, Â Ê Î Ô Û Ä Ï Ö Ü Ñ, the same in small letters, ß, Ç and ç |
| Symbol | 0–9 and `/ - + = _ ~ ¦ ^ ! ? # % ( ) < > [ ] { } @ , . : ; Ñ ' " & * £ € $ \ ¡ ¿ º` |

So a legend's string can use any of these, written in small letters.
The European lower-casing, `CSE_FONT_UTIL::ChangeSmallLetter` (SLES
`0x1224a0`, called at `YRSTPRG.REL 0x1ad4c`), changes only A–Z: it
sets bit `0x20` on bytes `0x41`–`0x5a` and copies every other byte as
it is, the accented letters (`0x80` and up) included (**confirmed**).
So a legend whose string holds an accented letter matches only when
the player types that letter small: "Luís" matches `"luís"`, "LUÍS"
doesn't.

The template then applies only if its nation and position (bytes 0
and 6) match the player's (`0x1ade0`, `0x1ae38`). Nation 0xff matches
any nation. Positions match by group, through `plMisc_Apos2Pos` (SLES
`0x5319b0`, `0x5319a0`): GK; DF (LSB, RSB, CB); MF (LWB to OM); FW
(LWG, RWG, FW). So a legend listed as a CB can be made as an LSB, RSB
or CB, and comes out with the template's own positions
(**confirmed**).

The legend check is called once, in the build from scratch
(`YRSTPRG.REL 0x3010`). A *Virtua Pro Football* player loaded in the
editor never reaches it (**confirmed**, [The editor's
steps](#the-editors-steps)), so an imported player whose name is a
legend's stays the player he was in VPF. `--mod import-legends` runs
the check for him too
([`LMASTER_MOD.md`](LMASTER_MOD.md#legends-for-imported-players)).

### The editor's steps

The editor is a state machine: its step is the work's `+0x190`, and
each step's function sets the next (**confirmed**, `YRSTPRG.REL`). The
first question (`0x2778`) sets step 4 on Yes; on No, the Japanese
release goes on to the build (step 9) and the PAL release to step 22,
the end (`0x27f0`, which `--mod player-editor` writes back to 9).

| Path | Steps |
|---|---|
| Build from scratch (No) | 9 … 11, then 12 (`0x2fa0`: the first build driver, with the legend check, `0x3010`), 13 (`0x3078`: the second, items and club-rank factor, `0x30fc`), 14 (`0x3180`), 15 |
| VPF import (Yes) | 4 (`0x2828`: loads a resource), 5 (`0x28e0`: the memory card's edit-player list, `CMemoryCardEditPlayerList_Task`), 6 (`0x2968`: `GetEditPlayerData` copies the VPF player into the work at `+0x1a4`; step 22 if it fails), 7 (`0x29f0`: sets his looks from it), 8 (`0x2af0`), then 15 |

So the import skips steps 9 to 14: no legend check, no items and no
club-rank factor. The player comes into the club as his VPF record
gives him.

Both paths fill the same record, so the legend check could run on an
imported player (**confirmed**). The record is the work's `PlEditWork`
at `+0x1a4` (`0x100` bytes, zeroed at `0x2398`); its `PlPbase` starts
4 bytes in. `GetEditPlayerData` fills it on the import (step 6), and
step 15 (`0x31c8`) hands it on for both paths. The legend check and
the template reach it through a helper object the module makes at
start (the global at `0x24790`, `0x6c` bytes, built by `0x1a758`).
Only the build sets that object up, in step 9: at `0x2c60` it calls
`0x1a8c0` with the work's `+0x1a4` (stored as the object's first word,
`0x1d4e8`), the tables of `EDIT_PLAYER.TBB` (resource handle 1,
stored at `+0x8`), the editor's text (resource handle 0, `+0x68`, for
the names 2000:9000–9299) and the club's rank (`pwkOteam_GetRank`,
`+0x64`, for the club-rank factor). `0x1d4f8` then returns the first
word plus 4, the `PlPbase` that `0x1ba58` writes into.

So a legend for an imported player takes, after step 8: the same set-up
call, the legend check `0x1ac80`, and on a match the template
`0x1ba58`, then the club-rank factor `0x1cc08` that the build applies
to every player. The player keeps his VPF name and nation, as a built
legend keeps his own, and his looks are set before the template, as in
the build (step 9 sets them before step 12). `--mod import-legends`
does this
([`LMASTER_MOD.md`](LMASTER_MOD.md#legends-for-imported-players)).

### Who the legends are

Rows 0–77 are real players: 4 goalkeepers, 19 defenders, 32
midfielders and 23 forwards, from 18 nations (Zoff, Banks, Maier,
Yashin, Vogts and Nilton Santos open the list; Beckenbauer is row 9).
Rows 78–99 are *Captain Tsubasa* characters under their English dub
names ("oliver atton", "benji price", "mark lenders"), all with nation
0xff, so they take any nation. [`LEGEND_LIST.md`](LEGEND_LIST.md)
lists every row with its names in English and Japanese, nation,
positions, foot, height and weight.

The retail strings have two kinds of slip. Five misspell real players
("juurgen kohler", "mathias sammer", "kenpes" twice and "mario
kenpes"), so those legends answer only to the misspelling. And 21 of
the *Captain Tsubasa* strings have a leading or trailing space ("benji
price ", " bruce arper"), which had to be typed too. `--mod
retail-text` (LMASTER lite, so every edition) corrects the misspellings
and strips the spaces in all five languages
([`LMASTER_MOD.md`](LMASTER_MOD.md#retail-text-fixes)). The *Captain
Tsubasa* rows keep their names for now, since they may make way for
the LMAST community (Nexxus's choice, 2026-12-03).

The Japanese release has the same table 26, byte for byte (all 32
tables of `EDIT_PLAYER.TBB` match), with the names in katakana
(ベッケンバウアー, フランツ ベッケンバウアー).

### The template (table 26)

Each of the 100 rows is 151 bytes. Bytes 0 and 6 decide whether the
template applies; then `0x1ba58` copies the row into the new player's
`PlPbase`, one byte to one field, with the field names of
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md) (**confirmed**, `YRSTPRG.REL
0x1ba58`–`0x1bf08`). Every field it writes overwrites what the editor
chose; the player keeps his own nation and name.

| Bytes | Field (`PlPbase` offset) | Notes |
|---|---|---|
| 0 | nation | checked (`0x1ade0`), not copied: 0xff any nation |
| 1 | age (`+0x28`) | 16 in every row |
| 2 | leg (`+0x2c`) | 0 left foot, 1 right; no row is two-footed |
| 3 | height (`+0x29`) | in cm, 162–190 |
| 4 | weight (`+0x2a`) | in kg, 60–88 |
| 5 | rank (`+0x18`) | 12 in every row, the rank an ordinary edit player gets too |
| 6–8 | positions 1–3 (`+0x1c`, `+0x20`, `+0x24`) | grid cells 0–12 (GK ... FW), 13 none; byte 6 is checked by group (`0x1ae38`) |
| 9 | tone (`+0x36`) | – |
| 10–14 | professionalism, pressure, loyalty, star, the first `explodetype` (`+0x3f`–`+0x43`) | – |
| 15–21 | moti_type, cond_type, potential, the 3 growth types, travel (`+0x47`–`+0x4d`) | – |
| 22–27 | injury_res, recovery, foul_avoid, weak_foot, policy, adapt (`+0x4e`–`+0x53`) | – |
| 28, 29 | ball_touch, dribble_style (`+0x55`, `+0x56`) | intelligence (`+0x54`) is skipped |
| 30–37 | the 8 dissatisfaction weights (`+0x37`–`+0x3e`) | – |
| 38–53 | skills 0–15 | a byte not 0 turns the skill on (`plTeam_SetSkillFlagOnEditWork`), 0 turns it off; the {byte, skill} pairs are at `YRSTPRG.REL 0x33d20` |
| 54–75 | play styles 1–22 | the 5 style slots (`+0x5e`–`+0x62`) are cleared, then each byte not 0 puts its style in the next slot, 5 at most; the pairs are at `0x33da0` |
| 76–86 | the 11 tendencies (`+0x66`–`+0x70`) | – |
| 87–150 | the 64 abilities (`+0x74`–`+0xb3`) | the club-rank factor (table 25) then scales 0–32 |

Not written by the template: the name, the nation, the other three
`explodetype` values, intelligence, the kit-wearing bytes (`+0x57`–
`+0x5d`), the face and the call name. The ranges in the Notes column
are **empirical**, read from all 100 rows.

## Confirmed from the game code

Addresses are in `YRSTPRG.REL`. The tables' readers are in
[`EMBLEM_DIR.md`](EMBLEM_DIR.md#edit_playertbb), the call names' code
in [`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names).

| Address | Symbol | What it shows |
|---|---|---|
| `0x1a9c8` | (first build driver) | the legend check (`0x1ac80`); a legend gets `+0x58` = 1 and only `0x1ba58`, any other player `+0x58` = 0, the table builders `0x1ae98`–`0x1b9b8` and rank 12 |
| `0x1aa70` | (second build driver) | with `+0x58` 0 the items, the item sets and the position's tendencies and skills (`0x1c078`, `0x1c5d0`, `0x1cb18`, `0x1cb88`); the club-rank factor (`0x1cc08`) in both cases |
| `0x1c078` | (the items) | all 8 slots, 7 down to 0, with no skip; each row of table 19 through `0x1d280` ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-items)) |
| `0x1c5d0` | (the item sets) | the first of table 20's rows that matches the worn rows adds table 21's row; none matching adds nothing ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-item-sets)) |
| `0x1acd0` | (name check) | the name, lower-cased, against 2000:9000–9299 with `strcmp`; `+0x60` = *i* mod 100, −1 for no match |
| `0x1ade0`, `0x1ae38` | (nation and position check) | table 26 bytes 0 (0xff any) and 6, by position group |
| `0x1ba58` | (legend template) | copies table 26's row into the `PlPbase`, byte by byte ([The template](#the-template-table-26)) |
| `0x33d20`, `0x33da0` | (data) | 16 {row byte, skill} and 22 {row byte, play style} pairs for `0x1ba58`: bytes 38–53 skills 0–15, 54–75 styles 1–22 |
| `0x3010` | (build from scratch) | the one call of the legend check |
| `0x1a8c0`, `0x2c60` | (helper set-up, step 9) | the helper object at `0x24790` gets the work's `+0x1a4` as its record (`0x1d4e8`), the tables (`+0x8`), the text (`+0x68`) and the club's rank (`+0x64`); `0x1d4f8` returns the record plus 4, the `PlPbase` |
| `0x2778`, `0x27f0` | (first question) | Yes sets step 4 (the VPF import); No sets step 22 on PAL, 9 on the Japanese release |
| `0x2968`, `0x2af0` | (VPF import, steps 6 and 8) | `GetEditPlayerData` fills the work's `+0x1a4`; step 8 goes on to step 15, past the build's steps 9 to 14 |
| `SLES 0x5319a0`, `0x5319b0` | `plMisc_Apos2Pos` | the position groups the check compares |

## Editing

`emblem.py set` edits `EDIT_PLAYER.TBB` one byte at a time, and the
mod editor's Player editor tab does the same through its functions
([`EMBLEM_DIR.md`](EMBLEM_DIR.md#editing),
[`USAGE.md`](../USAGE.md#the-window)). A legend's template is table 26,
row = the legend's row, column = the byte in [The
template](#the-template-table-26); ability *n* is byte 87 + *n*.
For example, Beckenbauer's height (row 9, byte 3):

```bash
python SRC/emblem.py set DAT/EMBLEM/EDIT_PLAYER.TBB out.TBB player:26:9:3=185
```

The names are messages 2000:9000 + row, 9100 + row and 9200 + row in
`MES.PAC`, one copy per language; `retail-text` shows how a writer
changes them (`LEGEND_FIXES` in `patch_disc.py`, through `mbb.py`).
A new name must be lower case (the typed name is lower-cased before
the compare), at most 19 characters, with no stray space, and must not
match an earlier string, since the first match wins. A name with an
accented letter matches only when that letter is typed small, unless
the disc has `--mod legend-accents`, which folds the keyboard's
accented capitals too
([`LMASTER_MOD.md`](LMASTER_MOD.md#legend-names-with-accents)).

No edit to a template has been seen in the game yet.

## Tested in PCSX2

- On a `--mod player-editor,retail-text` disc (Nexxus's report,
  2026-12-03): a player built in the editor and named after a
  *Captain Tsubasa* legend, and one named Beckenbauer, both became the
  legend.
- The editor itself (the offer, every screen of the build, the call
  names) is recorded in
  [`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor) and
  [`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names).

The other 98 legends haven't each been tried.

## Still unknown

- Whether resource handle 1 (the tables of `EDIT_PLAYER.TBB`) is
  loaded on the import path. Step 15 uses handle 0 on both paths, and
  both handles come from the module's own resources, so it is expected
  but not seen ([The editor's steps](#the-editors-steps)).
- What the third hundred of names (9200–9299) is for: for the real
  players it repeats the surname, for the *Captain Tsubasa* rows it
  holds a third spelling.
- That the items change a player in the game as the code reads them,
  for example that the Artificial brain gives the understandings 99
  ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-items)).
- Which field each Appearance Edit choice sets.
- That a template's abilities show in the game as the table holds
  them (the club-rank factor applies on top).

## Checking the claims

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x1224a0 30       # ChangeSmallLetter: only A-Z
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1a9c8 42 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1aa70 20 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1acd0 70 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1ba58 300 --sles ISO/SLES_541.51
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 2000 --lang 1
python SRC/emblem.py info DAT/EMBLEM
```
