<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# `DAT/EMBLEM`: the club editor's crest and flag parts

`DAT/EMBLEM` (13 files, 5.3 MB, plus `CVS/`) is folder id **8** in the
game's file manager ([`PRELOAD_DIR.md`](PRELOAD_DIR.md)). It holds what
the club editor builds the player's crest and flag from: the part
textures, the tables of presets and samples, and the editor's colour
palette. The finished crests of the real clubs are in
`0SYSTEM/EMBLEM_TEXTURE.PAC` instead ([`0SYSTEM_DIR.md`](0SYSTEM_DIR.md)).
The folder also holds the player editor's tables (`EDIT_PLAYER.TBB`) and
an empty `DUMMY.DAT`.

`python SRC/emblem.py info DAT/EMBLEM` checks the layouts described here.
`python SRC/emblem.py colors DAT/EMBLEM` lists the palette, and
`python SRC/emblem.py crests DAT/EMBLEM` the crests. `emblem.py set`
writes the tables ([Editing](#editing)), and the mod editor's Crests and
Player editor tabs use it.

| File | Kind | Read by | Contents |
|---|---|---|---|
| `COLOR_TABLE.TBB` | TBB, 7 tables | `EDIT::CColor` | 96 colours and the maps to a 32- and a 16-colour palette. **confirmed** |
| `EDIT_EMBLEM.TBB` | TBB, 144 tables | `EDIT::CEmblemData` | masks, patterns, accessories, presets, sample crests and their layers. **confirmed** |
| `EDIT_EMBLEM_M.PAC` / `.HED` | BINPAC, 214 SVR | the crest editor | masks (the crest's outline), in 50 groups. **confirmed** |
| `EDIT_EMBLEM_P.PAC` / `.HED` | BINPAC, 22 SVR | the same | patterns (the fill). **confirmed** |
| `EDIT_EMBLEM_A.PAC` / `.HED` | BINPAC, 217 SVR | the same | accessories (the emblems on top). **confirmed** |
| `EDIT_FLAG.TBB` | TBB, 3 tables | `EDIT::CFlagData` | flag bases, flag patterns, crest placements. **confirmed** |
| `EDIT_FLAG.PAC` / `.HED` | BINPAC, 49 SVR | the flag editor | flag bases. **confirmed** |
| `EDIT_PLAYER.TBB` | TBB, 32 tables | `PLAYEREDIT_MODULE` (`YRSTPRG.REL`) | the player editor's tables: base abilities by position and nation, personality and growth ranges, the editor's choices ([below](#edit_playertbb)) |
| `DUMMY.DAT` | 0 bytes | nothing | a placeholder |

The 4 part packs hold 128×128 textures at 4 bits per pixel with an
external palette (data format `0x62`, [`SVR_FORMAT.md`](SVR_FORMAT.md)):
the colours come from the palette the player picks, not from the file.
Each `.HED` is a byte-for-byte copy of its pack's header (**empirical**).

`COLOR_TABLE.TBB` has copies in `PRELOAD/GAMEFILE0`–`6` (the match). No
other file here is in a `PRELOAD` pack. `TEST3D/EDIT.PAC` holds older
`.svm` versions of the same 502 part textures
([`TEST3D_DIR.md`](TEST3D_DIR.md)).

## Confirmed from the game code

Addresses are in `DLL/SIMPRG.REL` unless marked. Function bounds in this
overlay come from the exported symbols, so code between two exports is
given by address.

| Address | Symbol | What it shows |
|---|---|---|
| `0x107174`–`0x107230` | (crest editor, after `CEmblemEditor::GetPresetLayerAccessaryColor`) | loads `edit_emblem_m.hed`, `_a.hed` and `_p.hed` with `CLoader::loadFileRequest`, folder 8 |
| `0x10738c`–`0x107418`, `0x107bc8`, `0x107cc0`, `0x107db8` | the same | load single entries of `edit_emblem_m/a/p.pac` (masks, accessories, patterns) |
| `0x107b08` | the same | loads `edit_emblem.tbb` |
| `0x108b54`–`0x108ed0` | (flag editor, after `CFlagEditor::GetPresetData`) | loads `edit_flag.hed`, entries of `edit_flag.pac`, and `edit_flag.tbb` |
| `0x109330` | `EDIT::CEditLoader::GetEditColor` | loads `color_table.tbb` |
| `0x1039f0`–`0x104310` | `EDIT::CEmblemData` getters | read `EDIT_EMBLEM.TBB` by table number (below) |
| `0x104578`–`0x1045e8` | `EDIT::CFlagData` getters | read `EDIT_FLAG.TBB` tables 0, 1, 2 |
| `SLES 0x2b99f8`–`0x2b9bf4` | `EDIT::CColor::GetColorFromId96`, `GetId16FromId32`, ... | read `COLOR_TABLE.TBB` tables 0–6 (below) |
| `SLES 0x2b9bf8` | `EDIT::CColor::GetColor16` | turns a colour word into a PS2 16-bit colour: red from bits 24–31, green 16–23, blue 8–15, and bit 15 set when bits 0–7 aren't 0 |
| `CEDITPRG.REL 0x13dc`–`0x1414` | (`SELECTTEAMCOLOR_MODULE`) | names `color_table.tbb`, `edit_emblem.tbb` and `edit_flag.tbb` |
| `SIMPRG.REL 0x223ab0`, `0x225638`, `0x225928` | load lists | `color_table.tbb` (folder 8) with message categories 1080/1085, 550 and 551 |
| `SIMPRG.REL 0x40208`, `0x10fb20` | (uniform editor, `COPerson::makeInitParam`) | more `color_table.tbb` loads |
| `GAMEPRG.REL 0x56d4` | (`GAME_MODULE`) | `color_table.tbb` for the match |
| `YRSTPRG.REL 0x31430`, `0x331d0` | load lists of `PLAYEREDIT_MODULE` | `edit_player.tbb` (folder 8) with message category 2000 |
| `YRSTPRG.REL 0x1b660` | (table 13's reader) | the record offsets of the personality fields: tone `+0x36`, then `+0x3f`–`+0x43`, `+0x47`–`+0x49`, `+0x4d`–`+0x53`, `+0x55`, `+0x56` |
| `YRSTPRG.REL 0x1c078` | (the items) | the 8 worn rows of table 19, 7 down to 0, no skip; every one of the 144 bytes read ([The items](#the-items)) |
| `YRSTPRG.REL 0x1cef0`, `0x1cf10` | (field helpers) | an override that keeps the field on `0xff`; an add clamped to 0 and a cap |
| `YRSTPRG.REL 0x1bf10`, `0x1d800` | (dissatisfaction) | a random amount from {min, max} added to each weight, clamped to 0–3 |
| `YRSTPRG.REL 0x1d730` | (abilities 0–32) | a signed amount added, clamped to 0–99 |
| `YRSTPRG.REL 0x1bf88`, `0x1c000` | (abilities 45–63) | a random amount from {min, max} added to each |
| `YRSTPRG.REL 0x1d950`, `0x1d928` | (play styles) | is the style in a slot already; put a style into slot *n* (< 5) |
| `YRSTPRG.REL 0x33e50`, `0x33ed0`, `0x33f80`, `0x34000` | (data) | {row byte, skill} and {row byte, style} pairs for tables 19 and 21 |
| `YRSTPRG.REL 0x1c5d0` | (the item sets) | the first matching row of table 20 adds the same row of table 21 ([The item sets](#the-item-sets)) |
| `YRSTPRG.REL 0x1af68`, `0x33d00` | (position aptitudes) | the three positions' cells weighted 2, 1, 1; the largest total picks the table 29 rows ([The aptitude blend](#the-aptitude-blend-table-29)) |
| `YRSTPRG.REL 0x1cde8` | (table 29's reader) | five s16 a row: (value + rand(`+0`) + `+2`) × `+4` / 100 + rand(`+6`) + `+8` |
| `YRSTPRG.REL 0x13a98`, `0x13ce8`, `0x13df8`, `0x13ee8` | (in `WP::CPlayerEditWindowHexagonGraphTask`) | the comment's skill, weakness, physical strength and physical weakness sentences, ids 6000–6055 of category 2000 ([The player comment](#the-player-comment-tables-30-and-31)) |
| `YRSTPRG.REL 0x141e8`–`0x14264` | (the comment's caller) | the pickers' ids put into one `MSG_UTIL::CMsgWildCard` message, at most two skills |
| `TESTPRG.REL 0x2d110` | the Uniform Viewer's load list | `edit_emblem.tbb` and `color_table.tbb` |
| `TESTPRG.REL 0xb428` | `SUGIO_TEST::CEditTextureTestTask` | `color_table.tbb` and `edit_emblem_p.hed`/`.pac` |

## `COLOR_TABLE.TBB`

Seven `TBL1` tables. Table 0 is the palette; the others map an id in one
palette to the nearest id in another (**confirmed**, `EDIT::CColor`, each
getter clamps the id to the table's size):

| Table | Rows × bytes | Getter | Maps |
|---|---|---|---|
| 0 | 96 × 4 | `GetColorFromId96` | id96 → colour word (u32) |
| 1 | 32 × 1 | `GetId16FromId32` | id32 → id16 |
| 2 | 96 × 1 | `GetId16FromId96` | id96 → id16 |
| 3 | 16 × 1 | `GetId32FromId16` | id16 → id32 |
| 4 | 96 × 1 | `GetId32FromId96` | id96 → id32 |
| 5 | 16 × 1 | `GetId96FromId16` | id16 → id96 |
| 6 | 32 × 1 | `GetId96FromId32` | id32 → id96 |

`GetColorFromId32` and `GetColorFromId16` go through table 6 or 5 to table
0. A colour word holds red in its top byte, so in the file the bytes run
alpha, blue, green, red. All 96 alphas are `ff`.

The 96 colours form 12 rows of 8 (**empirical**): seven shades of one hue
from light to dark, then a grey (row 0 is `#ffbfbf` ... `#3f0000`, then
white). The 32 and 16 palettes are subsets: table 6 and table 5 list
which of the 96 they are, and going up and back (32 → 96 → 32, 16 → 96 →
16, 16 → 32 → 16) returns the same id for every colour (**empirical**,
checked by `emblem.py info`).

This is a different table from `0SYSTEM/COLORDATATABLE.TBB`, the 77 UI
colours, which stores R, G, B, A in byte order. Its near twin is
`PARAM/PLRESOURCESIM.PAC` entry 9, which the same `EDIT::CColor` wraps for
the season-mode screens
([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#entry-9-the-edit-screens-colour-palette)):
the same size and the same 96 colours, but 10 bytes of the maps differ
(8 in table 1, one each in tables 3 and 5; **empirical**). Which screens
use which copy is listed in each doc; a palette edit has to reach both.

## `EDIT_EMBLEM.TBB`

144 `TBL1` tables. The record size comes from each getter's multiplier
(**confirmed**, `EDIT::CEmblemData`):

| Table | Records | Getter | Contents |
|---|---|---|---|
| 0 | 214 × 12 | `0x103e78`, `GetMaskData` | masks. Each starts with its own index as a u16 |
| 1 | 50 × 4 | `0x103e48`, `GetMaskData` | mask groups: {u16 first mask, u16 count}. `GetMaskData(group, n)` returns mask `first + n`, or `first` when `n` is past the count |
| 2 | 22 × 4 | `0x103f20` | patterns: u32 0–21, the entry in `EDIT_EMBLEM_P` |
| 3 | 217 × 4 | `GetAccessaryData` | accessories: u32 0–216, the entry in `EDIT_EMBLEM_A` |
| 4 | 50 × 10 | `GetPresetBaseData` | base presets {u16 mask group, `Trs`} (below) |
| 5 | 44 × 10 | `0x103fb8` | area pattern presets {u16 pattern, `Trs`} |
| 6 | 1 × 10 | `0x103ff0` | area accessory presets {u16 accessory, `Trs`}; the one row is all 0 |
| 7 | 29 × 110 | `GetSampleData` | sample crests (`Param::PlEmblemPreset`, below). Ids 0–31; 8, 21 and 24 are absent. They are Edit Emblem's Sample list: 29 crests over three pages of 10, 10 and 9 (Nexxus's report, 2026-10-31) |
| 8 | 32 × 110 | `GetInitializeData` | the crests a new club can start with |
| 9 | 32 × 110 | `GetRivalData` | rival clubs' crests: 32 copies of one crest |
| 10 | 32 × 1 | `GetSampleIndexFromInitializeIndex` | the sample row of each starting crest (values 0–28) |
| 11 | 32 × 3 | `GetFirstColorIdSet` | three signed bytes per starting crest. In the data: the row's own index, then two ids in the 32-colour palette |
| 12–143 | 12 bytes each | `GetSampleLayerAcceData` | layer accessories {u16 key, u16 accessory, `Trs`}, table 12 + 4 × sample + layer (below) |

**The mask groups are the mask pack** (**empirical**, all 214): group *g*
holds `_mask_GGG_NN` for *GGG* = *g* + 1, in order, so table 1's counts
are the number of masks in each group, and the groups follow each other
without gaps. Table 0 has one row per mask, table 2 one per pattern and
table 3 one per accessory, matching the three packs.

### The crest structures

**Confirmed.** The developers' field table
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#the-developers-field-names);
here `SLES 0x53cd08`–`0x53d3c8`) names every member of the crest. Its
parser in `sles_disasm.py fields` skips members that are themselves
structures but whose names don't start with `_`, so these were read from
the raw rows:

| Structure | Size | Members |
|---|---|---|
| `Trs` | 8 | `tx` s8 +0, `ty` s8 +1, `rot` s16 +2, `rev` u8 +4, `sx` u8 +5, `sy` u8 +6, a pad byte |
| `Acce` | `0x12` | `trs` +0, `texture_id` +8, `texture_num` +0xa, `aColor` 3 × u16 +0xc |
| `Pattern` | `0x10` | `trs` +0, `texture_id` +8, `texture_num` +0xa, `aColor` 2 × u16 +0xc |
| `Area` | `0x22` | an `Acce` +0, a `Pattern` +0x12 |
| `Mask` | `0xac` | `mask_num` u16 +0, `aArea` 5 × `Area` +2 |
| `Base` | `0xb6` | `trs` +0, `base_num` u16 +8, `mask` +0xa |
| `PlEmblem` | `0x168` | `chunk` u32 +0, `base` +4, `aAcce` 9 × `Acce` +0xba, `aLayer` 10 × u8 +0x15c |
| `PlEmblemPresetNumber` | `0x22` | `sample`, `base`, `mask` +0–+4, `aAreaPattern` 5 × +6, `aAreaAcce` 5 × +0x10, `aLayerAcce` 4 × +0x1a (all u16) |
| `PlEmblemPresetColor` | `0x4a` | `aAreaPattern` 5 × 2 +0, `aAreaAcce` 5 × 3 +0x14, `aLayerAcce` 4 × 3 +0x32 (all u16) |
| `PlEmblemPreset` | `0x6e` | `preset` u16 +0, `number` +2, `color` +0x24 |

The next structure holds a club's crest: `emblem` (`PlEmblem`) +0,
`emblempreset` +0x168 and `main_color_id` +0x1d6. A club's crest is
read and written with `pwkTeam_GetEmblemSet`/`SetEmblemSet`.

**The save holds the built crest (confirmed, 2026-12-05).**
`pwkTeam_GetEmblemSet` (`0x26ee68`) reads your club's set at block 1
`+0x6c` and the other team's at `+0x2b0`, and the save's field list
writes 449 of each set's 472 bytes: the whole `PlEmblem` with its nine
built accessories, the preset numbers with the layer keys, and the
main colour, leaving out only the `Trs` pad bytes and the padding.
`CEmblemData::Initialize` (exported by `SIMPRG.REL`, `0x103a50`), which
turns a preset's layer keys into accessories through the layer tables,
is called only by the club editor (`CEDITPRG.REL 0x2294`, `0x241c`) and
the developers' test module (`TESTPRG.REL 0x162e8`). Every other screen
and the match draw the saved `PlEmblem`, so a crest is drawn the same
whatever `EDIT_EMBLEM.TBB` holds. A crest made on a `crest-layers` disc
looks the same on the retail disc.

**The 110-byte crests of tables 7–9 are `PlEmblemPreset`s (confirmed,
`EDIT::CEmblemData::Initialize`, `0x103a50`).** It builds a `PlEmblem`
from one, and the club's three colours:

| Preset offset | Field | What `Initialize` does |
|---|---|---|
| `+0x00` | `preset` | the crest's id; not read |
| `+0x02` | `sample` | the sample whose layer tables the layer keys search (0–32) |
| `+0x04` | `base` | a row of table 4: its part goes to `base_num`, its `Trs` to the base's |
| `+0x06` | `mask` | copied to `mask_num` |
| `+0x08` | `aAreaPattern` ×5 | rows of table 5: each area's pattern texture and `Trs` |
| `+0x12` | `aAreaAcce` ×5 | rows of table 6: each area's accessory texture and `Trs` |
| `+0x1c` | `aLayerAcce` ×4 | the key searched for in each layer table (below) |
| `+0x24` | colours, 5 × 2 | each area's pattern colours |
| `+0x38` | colours, 5 × 3 | each area's accessory colours |
| `+0x56` | colours, 4 × 3 | the colours of each layer's accessories |

A colour is a 32-colour id, turned into a 96-colour id
(`GetId96FromId32`), or −1, −2 or −3 for the club's first, second or
third colour (`0x103b78`). The layer part (`0x103cb8`–`0x103e10`) asks
`GetSampleLayerAcceData` for each layer's records with that key and
appends each as an accessory at `PlEmblem +0xba` + `0x12` × *n*, at most
9 in all.

The 10-byte records of tables 4–6 are a part number and a `Trs`; `sx`
and `sy` are a scale in percent (100 = full size) and `rot` an angle
(table 5 uses 0, 45, 90 and 295). Table 6 has one row, all 0, and every
crest names it for every area (**empirical**), so the area accessories
start empty and a crest's accessories come from its layers.

**Empirical**, over the 93 crests (`python SRC/emblem.py info`):

- `sample` and `base` are always equal.
- `mask` is an index inside the mask group named by the base preset's
  part (table 1): all 90 crests with a base fit, and the 3 whose base
  preset has part 65535 (4 of the 50 base presets: no base) have mask 0.
- Each starting crest (table 8) has exactly the parts of the sample row
  table 10 names; only the colours differ.
- Area accessory colours are all 31. Layer keys are 0 or 1.
- A layer record with accessory 65535 fills a slot with nothing. The
  crests get 72 (samples), 94 (starting) and 64 (rival) real layer
  accessories.
- The rival table is one crest, id 25 with sample 32, repeated 32 times.

`python SRC/emblem.py crests DAT/EMBLEM 8` prints every crest field by
field with its layer accessories.

### The layer tables (12–143)

`GetSampleLayerAcceData(out, max, sample, layer, key)` (`0x104180`) reads
table 12 + 4 × *sample* + *layer*, so the 132 tables are 33 samples × 4
layers. It walks `GetDataTableCount` records of 12 bytes, and for each
whose u16 at `+0` equals *key* it copies the u16 at `+2` and the 8 bytes at
`+4` into a 10-byte output record. `0x104268` counts the records whose
`+0` matches. 838 records in all (**empirical**).

**Tables 93, 101 and 105 are a byte short.** These are the three tables
[`TBB_FORMAT.md`](TBB_FORMAT.md#edit_emblemtbb-t93-t101-and-t105-empirical)
describes: 143 bytes, where record 4 lacks its `04 00` key. The reader
above settles what the game does with them (**confirmed**): it reads 11
records of 12 bytes, so record 4 comes out with key 141 (or 160 in
table 93) instead of 4, records 5–10 are read one byte late with keys
like `0x9500`, and record 11 is never reached. A lookup for keys 4–11 in
sample 20, 22 or 23, layer 1, therefore finds nothing. Whether that shows
in the crest editor hasn't been checked.

What went wrong is clear from the bytes (**empirical**): record 4 is 11
bytes because it lost its key `04 00` *and* holds a stray `00` after its
accessory. In table 93 it reads `a0 00 00 00 2d 00 00 00 69 64 00`,
where record 3 reads `03 00 9d 00 00 2d 00 00 00 6c 64 00`; with the key
put back and the stray byte taken out it is `04 00 a0 00 00 2d 00 00 00
69 64 00`, a record like its neighbours (accessory `0xa0`, `ty` 45,
scale `0x69`/`0x64`), and records 5–11 land on their own lines with keys
5–11. Adding the key alone would make record 4 13 bytes. No preset crest
uses these records: the crests' layer keys are all 0 or 1. The Japanese
file is byte for byte the same.

## `EDIT_FLAG.TBB`

| Table | Records | Getter | Contents |
|---|---|---|---|
| 0 | 49 × 4 | `0x104578` | flag bases: u32 0–48, the entry in `EDIT_FLAG.PAC` |
| 1 | 71 × 2 | `GetPresetFlagPatternData` | flag patterns: low byte a base (0–48), high byte its `rev` (0–3) |
| 2 | 27 × 4 | `GetPresetEmblemTs` | where the crest sits on the flag (`Param::PlFlagEmblemTs`) |

**Confirmed** (`EDIT::CFlagData::Initialize`, `0x1044b0`, and the field
table at `SLES 0x53cac8`–`0x53ccdc`). A flag preset (`PlFlagPreset`, 8
bytes) is `flag_pattern` u16 +0 (a row of table 1), `emblem_position`
u16 +2 (a row of table 2) and `aColor` 2 × u16 +4 (32-colour ids). It
becomes a `PlFlag` (`0x1c` bytes: `flag` `0x14`, then the
`flagpreset`), whose `flag` part is:

| Offset | Member | From |
|---|---|---|
| `+0x00` | `chunk` u32 | – |
| `+0x04` | `pattern.trs.rev` u8 | table 1's high byte |
| `+0x06` | `pattern.texture_num` u16 | table 1's low byte: the base in `EDIT_FLAG.PAC` |
| `+0x08` | `pattern.aColor` 2 × u16 | the preset's colours, as 96-colour ids |
| `+0x0c` | `emblem` {`pos_x`, `pos_y`, `size_x`, `size_y`} | table 2's 4 bytes |
| `+0x10` | `disp_emblem` u8 | – |

So the 4 variants of a base are 4 values of its `rev` byte, the same
member a crest part's `Trs` has; what each looks like (mirrored one way
or the other is the likely reading) hasn't been checked in the game.
Table 2 holds 9 positions (x −34, 0, 34 and so on) at three sizes,
`0x36`/`0x44`, `0x27`/`0x32` and `0x1e`/`0x26`: three sizes × a 3 × 3
grid (**empirical**).

## `EDIT_PLAYER.TBB`

32 tables, loaded by the two lists of `PLAYEREDIT_MODULE` in
`YRSTPRG.REL` together with message category 2000. That module is
sequencer module 63 (PlayerEdit), started from events
([`SNR2_FORMAT.md`](SNR2_FORMAT.md)), and module 115 in the developer
launcher, where it hangs ([`SQB_FORMAT.md`](SQB_FORMAT.md)). It is the
player editor that brings a Virtua Pro Football edit player into a
career
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-edit-player-from-virtua-pro-football)).
How the editor is reached, its screens and the way it builds a player
are in [`PLAYER_EDITOR.md`](PLAYER_EDITOR.md); this section holds the
tables.

**How the tables are read (confirmed, `YRSTPRG.REL`, 2026-10-30).** Each
table has its own accessor (`0x1d128`–`0x1d418`, tables 9–31, through the
row getter `0x1d438`, row × line size; tables 0–8 through `0x1cf98`). All
but three are called from the code after `WP::CPlayerEditFrameResult`
that makes the finished player, in two drivers: `0x1a9c8` (tables 0–18
and 26–28) and `0x1aa70` (19–25). The player is the edit work's
`PlPbase` (decoded, `0x1d4f8` returns work `+4`; field offsets as in
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)), written through small setters:
`0x1d700` an ability (index < 64, capped at 99), `0x1d7e0` a
dissatisfaction weight (< 8), `0x1d850`/`0x1d870` a tendency (< 11, set
or added, 0–4), `0x1d8c0` a skill (< 16), `0x1d928` a play-style slot
(< 5, style < 23), `0x1d6d8` a position (< 3, apos < 14).

| Table | Rows × bytes | Read by | What it holds |
|---|---|---|---|
| 0–8 | 14 × 33 | `0x1ae98` | the base abilities 0–32: the table by the main position's cell (`plMisc_Apos2Epos`, 9 cells), the row by the nation (`0x1d040`: rows 0–5 England, France, Germany, Italy, Spain, the Netherlands; 6 the rest of the first scouting region; 7–13 the other regions by `plMisc_Nati2DRegion`, several sharing a row) |
| 9 | 4 × 13 | `WP::CPlayerEditWindowPositionSettingTask` (`0x128e8`, `0x12f58`) | which of the 13 positions (GK, LSB, RSB, CB, LWB, RWB, DM, LSM, RSM, OM, LWG, RWG, FW) belong to each of 4 groups: GK; LSB–CB; LWB–OM; LWG–FW (**empirical** reading of the 0/1 grid) |
| 10 | 9 × 9 | `0x1af68` | the 9 position aptitudes (abilities 33–41) by the cell of each of the player's positions (`+0x1c`–`+0x24`), 50 on its own cell; with two or three positions the rows are blended through table 29 ([below](#the-aptitude-blend-table-29)) |
| 11 | 3 × 3 | `0x1b2d0` | the same for the 3 side aptitudes (42–44), by `plMisc_Apos2Side` |
| 12 | 8 × 2 | `0x1b5d8` | the 8 dissatisfaction weights: {min, max}, min + rand(max − min + 1) (all 0–1) |
| 13 | 21 × 2 | `0x1b660` (`0x1cea0`) | {min, max} of single fields, in this order: tone, professionalism, pressure, loyalty, star, the first `explodetype`, moti_type, cond_type, potential, three unused rows (the growth types come from table 28), travel, injury_res, recovery, foul_avoid, weak_foot, policy, adapt, ball_touch, dribble_style |
| 14 | 146 × 26 | `0x1b7e0` (`0x1cc70`) | the player's policy (`+0x52`) by nation: each row a cumulative weighting, a random number below its last value picks the first entry at or above it |
| 15 | 19 × 2 | `0x1b828` | {min, max} of abilities 45–63 (all 51–80) |
| 16 | 11 × 2 | `0x1b8b8` | {min, max} of the 11 tendencies (all 0–1) |
| 17 | 16 × 1 | `0x1b940` | the 16 skills (all 0) |
| 18 | 22 × 1 | `0x1b9b8` | the 22 play styles, for the 5 style slots (all 0) |
| 19 | 319 × 144 | `0x1c078` | the 319 items a player can wear, one row each: overrides and signed amounts added to his personality, dissatisfaction weights, skills, play styles and abilities ([below](#the-items)). Applied for each of the 8 worn items, the rows at `+0x38` |
| 20, 21 | 28 × 16, 28 × 116 | `0x1c5d0` | 28 item sets and their bonus: a table 20 row is 8 s16 item rows, one per body part, −1 for any; the first row whose 8 entries all match the worn items adds the same row of table 21 ([below](#the-item-sets)) |
| 22 | 13 × 11 | `0x1cb18` | added to the 11 tendencies by the player's position (13 positions), clamped to 0–4 |
| 23 | 13 × 16 | `0x1cb88` (`0x1cda0`) | the 16 skills by position |
| 24 | 22 × 16 | none | its accessor (`0x1d320`) has no caller |
| 25 | 32 × 1 | `0x1cc08` | a factor (byte ÷ 100, 94–100, 11 rows at 94) that scales abilities 0–32 (`0x1d780`); the row is `+0x64`, your club's rank (0–31, higher is better), so a player made at a low-ranked club comes out up to 6% weaker |
| 26 | 100 × 151 | `0x1ade0`, `0x1ae38`, `0x1ba58` | 100 legends' templates, picked by the player's name and copied into him byte by byte ([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-template-table-26)): byte 0 a nation and byte 6 a position, which must match the player's (`0x1ade0`, `0x1ae38`); the row is `+0x60`, and `0x1a9c8` stores the result at `+0x58` |
| 27 | 1 × 2 | `0x1ae98` | the spread of the base abilities: each gets rand(5) − 2 |
| 28 | 3 × 16 | `0x1cd08` | the three growth types (physical, skill, mental, `+0x4a`–`+0x4c`), 0–15, drawn from cumulative weights like table 14 |
| 29 | 8 × 10 | `0x1cde8` | how table 10's aptitudes are scaled and summed for one, two or three position cells; rows 4–7 are never read ([below](#the-aptitude-blend-table-29)) |
| 30 | 13 × 16 | `0x13a98` | by the main position, a priority 0–3 for each of the 16 skills: which of the player's skills the editor's comment names ([below](#the-player-comment-tables-30-and-31)) |
| 31 | 13 × 19 | `0x13ce8` | by the main position, 0 or 1 for each of abilities 0–18: which the comment may call his weakness ([below](#the-player-comment-tables-30-and-31)) |

So the editor makes a player from his nation and position (tables 0–11,
14, 22, 23), personality and growth ranges (12, 13, 15–18, 28), the
items he wears (19–21), his name (26) and your club's rank (25), with ±2
randomness (27). Table 29 blends his aptitudes when he has more than one
position, and tables 30 and 31 choose what the editor says about him.

### The aptitude blend (table 29)

A made player has up to three positions (edit work `+0x2c`, `+0x30`,
`+0x34`). **Confirmed** from `YRSTPRG.REL 0x1af68`: each position's
cell (`plMisc_Apos2Epos`) gets a weight from `0x33d00`, 2 for the main
position and 1 for each other, and the weights of positions on the same
cell add up. The largest total says which rows of table 29 apply, to
which cell's row of table 10:

| Largest total | The positions | Table 29 rows |
|---|---|---|
| 4 | all on one cell | row 3 on that cell |
| 3 | the main and one other on one cell, the third elsewhere | row 2 on the main cell, row 0 on the other |
| 2 | the second and third on one cell, the main on another | row 1 on each |
| 2 | three cells | row 1 on the main cell, row 0 on each of the others |

For each of the 9 aptitudes (abilities 33–41), the rows' results are
summed and stored through `0x1d700`, which caps at 99. **Confirmed**
from `0x1cde8`: a row is five s16, and its result from a table 10 value
*v* is (*v* + rand(`+0`) + `+2`) × `+4` / 100 + rand(`+6`) + `+8`,
where rand(*n*) is 0 to *n* − 1 (`fcEuroRand_Get0toI`, 0 for *n* < 2).
On the disc, **empirical**:

| Row | `+0` | `+2` | `+4` | `+6` | `+8` |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 100 | 3 | 0 |
| 1 | 2 | 0 | 120 | 4 | 0 |
| 2 | 2 | 0 | 140 | 5 | 0 |
| 3 | 2 | 0 | 160 | 6 | 0 |

Rows 4–7 repeat rows 0–3, and the code never asks for them. So a player
with one position gets 1.6 times his cell's aptitudes (50 on his own
cell becomes 80 to 86), and the blends share about 2.4 between two or
three cells.

### The player comment (tables 30 and 31)

The editor's hexagon graph window (`WP::CPlayerEditWindowHexagonGraphTask`)
shows sentences about the player from message category 2000, which the
module loads with the table. **Confirmed** from `0x141e8`–`0x14264`:
pickers each give message ids, which go into one
`MSG_UTIL::CMsgWildCard` message (a fifth call, `0x13fd8`, is not
traced). Each picker reads the row of its table
for the player's main position (`PlPbase +0x1c`).

- **Skills (table 30, `0x13a98`).** Each byte is a priority for one of
  the 16 skills, 0 for none. The picker takes the skills the player has
  (`plPinfo_IsSkill`) at priority 3; if he has none there, at 2, then 1.
  When it finds more than two at that level, it keeps two at random.
  Each gives message 6000 + skill (6000–6015, a sentence praising it);
  with none, 6016, "Sadly, there isn't much to say about this player's
  skills."
- **Weakness (table 31, `0x13ce8`).** Each byte says whether one of
  abilities 0–18 counts. Of those that count, the picker finds the
  lowest below 50 and picks one at random from it and any earlier,
  higher ones it passed (the list it keeps is not cleared when a lower
  value turns up). It gives 6017 + ability (6017–6035, "However, ...");
  with none below 50, 6036, "He doesn't appear to have any particular
  weaknesses in terms of skills."
- **Physical (no table, `0x13df8`).** The highest of abilities 19–25
  above 80, ties picked at random, gives 6037 + (ability − 19); with none
  above 80, 6044 or 6045 at random, both "no noteworthy strengths".
- **Physical weakness (no table, `0x13ee8`).** The lowest of abilities
  19–25 below 50 gives 6047 + (ability − 19); with none, 6054 or 6055 at
  random.

The goalkeeper's row of table 31 counts only abilities 15–18, the
goalkeeping ones; the outfield rows count 0–14, and the wingers' and
forward's rows leave out tackle, ball winning and marking (10, 12, 13).

The European text of this block is broken in retail and fixed by
`--mod player-editor`
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-player-editor)): 6020 (the shot
technique weakness) is "dummy", English 6021 holds that shot technique
line instead of the short pass one, and 6038, 6048 and 6049 have no
text. The pickers above show which ability each of those ids is for,
matching the order the switch's fix follows. A player brought in from Virtua Pro Football skips the
build ([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-editors-steps)).

The edit work is the object at the global pointer `YRSTPRG.REL
0x24790`; its setup (`0x1a7c0`) and setters (`0x1a8c0`–`0x1a9c0`) fill
the three fields (all **confirmed**):

| Field | Set by | What picks it |
|---|---|---|
| `+0x38`, 8 words | `0x1a978`(work, slot, row), from the Param Edit window (`0xfd18`) | the item worn on each body part, A (Head) to H (Leg LOW) (messages 2000:1085–1092, 2004–2011). Answer *n* of slot *i*'s list stores row `0x325c8`[*i*] + *n* − 1; the setter only takes a row inside the slot's block (bounds at `0x33cc8`). The setup starts each slot on its block's first row |
| `+0x60` | `0x1acd0`, at the start of the build (`0x1ac80`) | the player's name ([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-legends)); −1 when it matches no legend |
| `+0x64` | the setup `0x1a8c0`, called at `0x2c60` with `pwkOteam_GetRank(1)` | your club's rank (club 1 is always yours) |

### The items

Table 19's 319 rows are items, named by messages 2000:4000 + row and
described by 5000 + row (row 203 has no name in English). They come in
eight blocks, one per body part, and byte 0 of each row is its part
(**confirmed** by the bounds at `0x33cc8` and the offsets at `0x325c8`;
the counts of byte 0 match every block):

| Slot | Body part | Rows | Items | First item |
|---|---|---|---|---|
| A | head | 0–45 | 46 | Hairband |
| B | face | 46–85 | 40 | Goggles |
| C | chest | 86–131 | 46 | Vest |
| D | arms | 132–159 | 28 | Gold watch |
| E | hands | 160–201 | 42 | Gold ring |
| F | waist | 202–245 | 44 | Jeans |
| G | upper leg | 246–270 | 25 | Football bandage |
| H | lower leg | 271–318 | 48 | Jet boots |

The items run from the plain (a vest, jeans) to the joke (a chef's hat,
night-vision goggles, a rocket launcher). Most shift a handful of
abilities by a few points; a few are worth far more (below). A full
set, such as the gold hat, face mask, armour, bracelet, ring, belt and
bandage, is one of the 28 sets of table 20, and adds that set's bonus
from table 21 ([The item sets](#the-item-sets)).

**What an item does (confirmed, `YRSTPRG.REL 0x1c078`).** The function
runs over all 8 worn slots, 7 down to 0, with no skip, and reads each
slot's row of table 19 through `0x1d280`. All 144 bytes are read. The
fields are those of the player's record at work `+4`
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)), at the offsets table 13's
reader `0x1b660` writes (tone `+0x36`, professionalism `+0x3f` on to
adapt `+0x56`):

| Bytes | How it is read | What it does |
|---|---|---|
| 0 | `lbu` | the body part, 0–7 |
| 1, 5, 6, 7, 9, 10, 11, 17 | `lbu`, through `0x1cef0` | overrides tone, star, the first `explodetype`, moti_type, the three growth types (physical, skill, mental) and policy; `0xff` keeps the field. With several items the last one read (the lowest slot) wins |
| 2, 3, 4, 8, 12–16, 18 | `lb` (signed) | amounts added to professionalism, pressure, loyalty, potential, travel, injury_res, recovery, foul_avoid, weak_foot and adapt. They are summed over the 8 items and added once through `0x1cf10`, which clamps to 0 and a cap: 15, 15, 15, 31, 7, 7, 7, 15, 15 and 6 |
| `0x13`–`0x22` | `lb`, 8 × {min, max} | a random amount from min to max added to each dissatisfaction weight (`0x1bf10`), clamped to 0–3 by `0x1d800` |
| `0x23`–`0x32` | `lbu`, 16 flags | skills 0–15 (the {byte, skill} table at `YRSTPRG.REL 0x33e50`): a non-zero byte switches the skill on through `0x1d8c0`; an item never takes a skill away |
| `0x33`–`0x48` | `lbu`, 22 flags | play styles 1–22 (the table at `0x33ed0`): each set style goes into the 5 style slots at `+0x5e` through `0x1d928`, unless it is there already (`0x1d950`). The slot counter starts at 0 once, before the loop (`0x1c098`), so the items' styles overwrite the styles from table 18, and any past the fifth are dropped |
| `0x49`–`0x69` | `lb`, 33 amounts | added to abilities 0–32 (`0x1d730`, clamped to 0–99) |
| `0x6a`–`0x8f` | `lb`, 19 × {min, max} | a random amount from min to max added to abilities 45–63, the system, tactic and attack-pattern understandings (`0x1bf88`, `0x1c000`: the same code twice) |

**What the items hold (empirical, all 319 rows).** Only three
overrides are used: tone in the 46 head items (values 0–3), star in 15
items (1, 2 and 13) and policy in one (12); the other five override
bytes are `0xff` in every row. The added personality amounts run from
−1 to +3. 67 skill flags and 70 play-style flags are set, and the
amounts for abilities 0–32 run from −3 to +6. The dissatisfaction
ranges are all within −1 to 1.

Seven items are much stronger: the Paper helmet, Genius brain and
Artificial brain (rows 14, 17 and 19), the Broken watch (136), the
Ballpoint pen and Fountain pen (179, 180) and the Mobile phone (197)
add 81 to 90 to some or all of abilities 45–63, and those start at
51–80 (table 15), so they come out at 99:

| Items | Rows | Abilities raised |
|---|---|---|
| Artificial brain, Broken watch, Fountain pen | 19, 136, 180 | all of 45–63 |
| Paper helmet, Ballpoint pen, Mobile phone | 14, 179, 197 | 45–52, the system understandings |
| Genius brain | 17 | 53–58, the tactic understandings |

**The default outfit.** The editor starts each slot on its block's
first item (rows 0, 46, 86, 132, 160, 202, 246 and 271), and the loop
applies those like any other, so a player made without changing an
item still wears them. Together they match no set. They set tone to 2,
add to abilities 0–32 (+16 trap, +14 heading accuracy and stamina, +12
to several others, −3 to tackle, intercept, ball winning and marking),
switch on skills 8, 11 and 15 and give play styles 4 and 5
(**empirical**, the rows; **confirmed** that they apply, `0x1c078`).

### The item sets

`0x1c5d0` (**confirmed**) compares the 8 worn rows (work `+0x38`) with
each of table 20's 28 rows in turn. A row matches when each of its 8
s16 entries is −1 or equals the worn row of that slot; the first match
adds the same row of table 21, and with no match nothing happens. A
table 21 row has the item layout without byte 0, so its offsets are one
lower, with two differences: the dissatisfaction and abilities 45–63
amounts are fixed, not {min, max}.

| Bytes | What it does |
|---|---|
| 0, 4, 5, 6, 8, 9, 10, 16 | overrides, as an item's bytes 1, 5, 6, 7, 9, 10, 11, 17 (`0xff` keeps) |
| 1, 2, 3, 7, 11–15, 17 | added, as an item's, with the same caps |
| `0x12`–`0x19` | fixed amounts added to the 8 dissatisfaction weights (clamped 0–3) |
| `0x1a`–`0x29` | skill flags (the table at `0x33f80`) |
| `0x2a`–`0x3f` | play-style flags (the table at `0x34000`); the slot counter starts at 0 again, so a set's styles overwrite the items' |
| `0x40`–`0x60` | added to abilities 0–32 |
| `0x61`–`0x73` | fixed amounts added to abilities 45–63 |

The bonuses (**empirical**, all 28 rows):

| Sets | Bonus |
|---|---|
| 0, 1 (the gold sets) | star 15, potential +2, dissatisfaction weights 0 and 7 +3 |
| 3, 5 | `explodetype` 15 |
| 4, 6 | moti_type 15 |
| 7, 8 | every dissatisfaction weight −1 |
| 9, 10 | every dissatisfaction weight −2 |
| 2, 11–16, 19, 21, 24 | one to three play styles |
| 17, 18 | loyalty +15 and a play style |
| 20 | travel, injury_res and recovery +7 |
| 25 | growth type (mental) 15, and +10 to abilities 46–63 |
| 27 | weak_foot +10 |
| 22, 23, 26 | nothing |

Tables 19, 20 and 21 are identical on the PAL and the Japanese
release.

### The legends

Table 26 holds the templates of 100 legends, picked by the player's
name, nation and position. How the name is matched and what each of
a template's 151 bytes sets are in
[`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-legends), and every legend's
names in English and Japanese in [`LEGEND_LIST.md`](LEGEND_LIST.md).

`python SRC/emblem.py info DAT/EMBLEM`
checks every table's shape, that the {min, max} rows (12, 13, 15, 16)
are in order and that the cumulative rows (14, 28) never fall, on both
releases. Most cells are unsigned bytes (`lbu` at `0x1aef8`,
`0x1cb54`), but the amounts in tables 19 and 21 are signed (`lb`, as
above), so 255 there is −1. Apart from the legends, no table has been
checked in the game. `emblem.py set`
edits the tables ([below](#editing)).

### The call names

One step of the editor asks which name the commentator should call
your player by. You pick an initial on a grid, then a name from that
initial's list; the choice is the player's half-word `+0x1c8`.

| What | Where | Holds |
|---|---|---|
| The names | MES.PAC 2000:10000 on | the Japanese release has 22,539 readings in katakana, 10000–32538, then 4 more no initial reaches (32539–32542: "Mister Climax", "Football Climax", "the man from *Football Climax*", "Climax"). PAL has "dummy" for every one |
| The initials | `YRSTPRG.REL 0x328b0` | 45 × {u32 count, u16 start, u16 0}: initial *i*'s names are 10000 + start onward. The same on both releases (ア 1,415 names from 0, イ 545 from 1,415, ... ン 3 from 22,536) |
| The grid | `YRSTPRG.REL 0x32a18` | 10 rows × 5 s32 initial numbers, −1 an empty cell (the kana rows: 5, 5, 5, 5, 5, 5, 5, 3, 5, 2) |
| The labels | 2000:1094–1103, 1104–1148 | the 10 groups (ア～オ ... ワ～ン) and the 45 initials. PAL has Latin letters for 1094–1098 and 1104–1129 only |
| The clips | `SOUNDDAT.PAC` table 13 and 14 (`WCEP_NAME_F/_S`, [`GAME_DIR.md`](GAME_DIR.md)) | 22,821 rows: row *k* is call name 10000 + *k*'s two name calls, as Japanese clip numbers; the PAL pack keeps both tables unchanged |

The list (`0x6108`, built from the initials row at `0x118f8` and the
grid at `0x118cc`) shows message 10000 + start + row (`0x6910`).
**Confirmed** from the code.

The groups' menu depends on the language (`Localize_GetLanguage`, 0
for Japanese). `0x11310` shows 10 groups, labels from 1094, for
Japanese and 5 for any other language (`0x11344`, `0x1136c`), and
`0x113e0` and `0x114d8` open a group only below 10 for Japanese and
below 5 for the others (`0x11464`, `0x11514`). `0x11718`
then lists the chosen group's initials from `0x32838` for Japanese (10
rows of {count, first label − 1000}, the kana shape: 5, 5, 5, 5, 5, 5,
5, 3, 5, 2 from 1104) and from `0x32888` for the others (PAL's 5 rows:
5, 5, 5, 5, 6, its a–e to u–z). The initial picked still comes from
the 10-row grid. So on PAL only the first five groups can be reached
in any language. **Confirmed** from the code; seen in PCSX2 with the
rebuilt list (Nexxus's report, 2026-12-03).

In a match the commentary fills each player's name calls
(`GAMEPRG.REL 0x1b89a0` on PAL). For an edited player
(`plPinfo_IsEdit`) the Japanese release (`0x1b7f2c`) looks up row
`+0x1c8` of `WCEP_NAME_F` and of `WCEP_NAME_S` (group B tables 2 and
3, through `0xa638` and `0x1bbe10`) and stores the two clips. PAL
(`0x1b89dc`) only checks that the row is in range (`0x1bc980`) and
stores clip 1 twice. Clip 1 is `WC0000`, a quarter-second sound that
every PAL player without a spoken name also gets. So in PAL the name
you pick is saved and never heard. **Confirmed** from the code on both
releases.

PAL's commentary does speak 2,238 names: the `ENG_BA_WCP_*_EV` clips
(the `_EX` version is always the next clip) that `EU_WCP_NAME_F/_S`
give 5,116 of the 27,950 players (row *p* + 1 for player *p*; every
other row holds `WC0000`). The clip numbers are the same in all five
languages' archives. `--mod player-editor` turns them into the list
(`callnames.py`, Nexxus's choice, 2026-12-03):

- each clip is named by the word its players share in
  `PBDATA_EU.PAC`, or a lone player's surname (its last word, with
  the particles before it: "Van Dijk", "De Jong", "Di Canio"), and
  kept once per name: 2,077 names in alphabetical order. For 34 the
  players disagree, mostly over a shared first name ("Sergio",
  "Jean"), and the word is the most common one;
- 19 clips are named by ear (Nexxus's listening, 2026-12-03, of 252
  clips: the doubtful ones, the second clips of repeated names and
  40 lone players). Five shared by two players say the other one's
  name ("Trabelsi" for Gerardo, "Martin" for Martin Palermo), and
  14 second clips are names of their own ("Santa Cruz", "Rui
  Costa", "Julio Cesar"). The 40 lone players all say their last
  word, and every particle surname heard is said whole;
- the 45 initials become letters, the biggest split in two or three
  ("Ab-Amb", "Amb-Az"), on the retail grid, with group labels such as
  "Ab-By", and the group menu takes the Japanese path in every
  language (two branches dropped, `0x11334` and `0x1173c`, and two
  limits raised from 5 to 10, `0x11464` and `0x11514`), so the 10
  groups are listed and open;
- `WCEP_NAME_F` row *k* gets name *k*'s `_EV` clip (0 past the list),
  and the code at `0x1b89dc` reads it as the Japanese release does,
  with `_EX` = `_EV` + 1 and a 0 kept for both.

Apart from the 19 heard, the names are worked out from the database.
`python SRC/callnames.py list DAT` writes each name with its clip and
players, to check by ear; a name heard goes into `HEARD` in
`callnames.py`.

Tested in PCSX2 (Nexxus's report, 2026-12-03): the editor shows the
ten groups and their labels ("Ab-By", "Ca-Car"), the last group opens
on its initials and Y lists its 10 names ("Yakin" to "Young"), and a
player built
with the call name "Carter" (Ted Carter) is called "Carter" by the
commentator in a match.

## Editing

`emblem.py set` edits `EDIT_EMBLEM.TBB`, `EDIT_FLAG.TBB` and
`EDIT_PLAYER.TBB` field by field into a new file of the same size, which
`patch_disc.py` can put on a disc. It changes bytes in place, so the three
short layer tables keep their odd tails. Each field takes the values the
game's readers above use:

| Target | Fields | Values |
|---|---|---|
| `crest:<table>:<row>:<field>` (tables 7–9) | `sample`, `base`, `mask`, `pattern.<area>`, `acce.<area>`, `layer_key.<layer>` | a sample with layer tables (0–32), a row of table 4, an index in that base's mask group, a row of table 5, a row of table 6, a key |
| the same | `pattern_color.<area × 2 + n>`, `acce_color.<area × 3 + n>`, `layer_color.<layer × 3 + n>` | 0–31, or −1, −2, −3 for the club's colours |
| `preset:<table>:<row>:<field>` (tables 4–6) | `part`; `tx`, `ty`, `rot`, `rev`, `sx`, `sy` | a mask group (or 65535, no base), a pattern or an accessory; the `Trs` |
| `layer:<sample>:<layer>:<record>:<field>` | `key`, `acce`; the `Trs` fields | any key, an accessory or 65535 (empty). In the short tables only records 0–3, the ones the game reads correctly |
| `start:<row>:<field>` | `sample` (table 10), `color1`, `color2` (table 11) | a row of table 7; 32-colour ids |
| `flag:pattern:<row>:<field>` | `base`, `rev` | 0–48; 0–3 |
| `flag:place:<row>:<field>` | `pos_x`, `pos_y`, `size_x`, `size_y` | −128–127; 0–255 |
| `player:<table>:<row>:<column>` | one byte of `EDIT_PLAYER.TBB` | 0–99 in the ability tables (0–8, 10, 11, 15; the setter `0x1d700` caps at 99), 0–4 in the tendency tables (16, 22; clamped by `0x1d870`), 0–255 elsewhere. In tables 19 and 21 a signed amount is given as its byte: 255 for −1, 253 for −3 |

`rev` is limited to 0–3, the values the flag patterns use, as long as
what it does is unchecked. Nexxus's report (2026-10-31): flag patterns
2–5, which are base 1 with `rev` 0, 1, 2 and 3 (`EDIT_FLAG.TBB` table 1
rows 1–4), looked the same in the flag editor.

**Which starting crest a new club gets (confirmed).** The club
set-up (`CEDITPRG.REL 0x20b0`) takes one index, 0–31, for the starting
design the player picks: it sets the club's kits from the 32 at
`CEDITPRG.REL 0x150a0` and copies table 8's row of that index as the
crest (`GetInitializeData`, `0x21a0`), with table 10's sample and table
11's colours. The starting crest follows the club's colour (Nexxus's
report), and table 11's first byte in each row is the row's own index,
so the index is most likely the club's main colour, an id in the
32-colour palette: row 0 goes with colour 0, the first, a light pink
(`#ffbfbf`). So an edit to table 8 row *n* shows only for a new club of
colour *n*. **Tested in PCSX2** (Nexxus's report, 2026-10-31,
`LMAST-test-season2.iso`, `crest:8:0:mask=1 crest:8:0:base=15`): a
club of another colour showed no change, as expected, and a new light
pink club started with row 0's crest on the edited base, a flat-topped
shield (mask `_mask_012_02`) instead of retail's notched top
(`_mask_031_03`), its accessories and layers as before.

Changing a crest's `base` is refused when its mask is past the new
base's group; set the mask first. In `EDIT_PLAYER.TBB` a {min, max} row
(tables 12, 13, 15, 16) must keep min at or below max, and a cumulative
row (14, 28) must not fall; edit both ends of a row in one command. After
the edits the file is checked as `info` checks it, and written only if
that finds nothing.

```bash
python SRC/emblem.py set DAT/EMBLEM/EDIT_EMBLEM.TBB out.TBB crest:8:0:base=15 crest:8:0:mask=1 start:0:color1=5
python SRC/emblem.py set DAT/EMBLEM/EDIT_FLAG.TBB out.TBB flag:place:0:pos_x=-20
python SRC/emblem.py set DAT/EMBLEM/EDIT_PLAYER.TBB out.TBB player:15:0:1=90 player:25:0:0=100
python SRC/emblem.py roundtrip DAT/EMBLEM
```

`roundtrip` decodes every preset, crest, starting-crest, layer and flag
record and every row of `EDIT_PLAYER.TBB`, encodes each again and
rebuilds the file: all three files come out identical, on the PAL and
the Japanese disc. Of the edits `set` makes, the starting crest's
(above) is tested in the game; the presets, layer records, flag records
and `EDIT_PLAYER.TBB` aren't yet.

The mod editor's Player editor tab
([`USAGE.md`](../USAGE.md#the-window)) edits `EDIT_PLAYER.TBB` one row
at a time through `set`'s functions, with the rows, labels and allowed
values from `emblem.player_records`, `player_fields` and
`player_value`. It refuses an edit at once when the {min, max} or
cumulative check fails. Tested through its widgets off-screen: four
edits in tables 0, 15, 19 and 25 saved, and three refused (an ability of
100, a min above its max, a falling growth row); the logged command
rebuilt the saved file byte for byte, and a second session read the
edits back.

The mod editor's Crests tab ([`USAGE.md`](../USAGE.md#the-window))
edits the same records through `set`'s functions. It takes the records,
fields and allowed values from `emblem.records`, `edit_fields` and
`get_value`, and logs each save as the `emblem.py set` commands that
make the same files. Tested through its widgets off-screen: nine edits
across both files, and a base change refused because the crest's mask
didn't fit the new base; the logged commands rebuilt both saved files
byte for byte, and a second session read the edits back from the mod
folder.

`emblem.py fixlayers` writes `EDIT_EMBLEM.TBB` with the three short
layer tables mended (record 4 as above), 144 bytes and 12 records each.
The old padding byte had room for it, so the file keeps its size (183
bytes change). It refuses a table that holds neither layout and writes
nothing when all three are mended already. `patch_disc.py --mod
crest-layers` (LMASTER lite, group `club-fixes`) puts it on a disc, on
either release, and mends a Crests-tab target the same way. Seen in
the game (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): in the club editor the mended samples' second layer
offers extra elements to choose from.

## Still unknown

- What a `Trs`'s `rev` values 1–3 do (a flag's four `rev` variants look
  the same in the flag editor, Nexxus's report), what
  `chunk`, `texture_id` and `aLayer` hold, and which code reads `mask_num`
  (its match with the mask groups is empirical).
- Which editor choice each layer key that `crest-layers` brings back
  becomes.
- What the 33rd sample (32, the rival crest's) is, given table 7 has 29
  rows.
- `EDIT_PLAYER.TBB`: no item or item set has been seen to change a
  player in the game ([The items](#the-items)). Where on the hexagon graph window the
  comment appears, and what the fifth call (`0x13fd8`) adds
  ([The player comment](#the-player-comment-tables-30-and-31)).
- Why the 4bpp part textures' palette indices map to the chosen colours
  (the palette build wasn't traced).
- The call names: what the clips not yet heard say (252 of 2,238
  were; the rest are named from the players who use them), what `WC0000` sounds
  like, and how a player reaches the four "Climax" names on the
  Japanese release ([The call names](#the-call-names)).

## Checking the claims

```bash
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1a960 26 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1acd0 70 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1c078 360 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1c5d0 300 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1af68 220 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x1cde8 46 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x13a98 270 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x141e8 32 --sles ISO/SLES_541.51
python SRC/tbb.py dump DAT/EMBLEM/EDIT_PLAYER.TBB 29
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 2000 --lang 1
python SRC/snr2.py dis ISO/DLL/YRSTPRG.REL 0x11878 40 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x1b89cc 20 --sles ISO/SLES_541.51
python SRC/callnames.py info DAT
```

```bash
python SRC/emblem.py info      DAT/EMBLEM     # every table's shape, the cross-references, the three short layer tables (!!)
python SRC/emblem.py colors    DAT/EMBLEM     # the 96 colours with their 32- and 16-colour ids
python SRC/emblem.py crests    DAT/EMBLEM 8   # the starting crests, field by field
python SRC/emblem.py roundtrip DAT/EMBLEM     # decode and re-encode all three TBB files
python SRC/emblem.py fixlayers DAT/EMBLEM/EDIT_EMBLEM.TBB EDIT_EMBLEM.TBB   # the short tables mended
python SRC/sles_disasm.py ISO/SLES_541.51 syms CColor   # the EDIT::CColor getters
```
