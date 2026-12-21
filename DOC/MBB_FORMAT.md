<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# MBB1 messages: all of the game's text (`MESSAGE/MES.PAC`)

Every word the game shows is a message: menu labels, club and player
names, mail, newspaper articles, the dialogue of the scripted events and
the tutorials. All of it is in `DAT/MESSAGE/MES.PAC`, a named BINPAC (see
[`PAC_FORMAT.md`](PAC_FORMAT.md)) of **3,738 `.mbb` files**: 534 message
categories × 7 language slots, named `<category>_<language>.mbb`. The two
extra BINPAC columns repeat the category and language.

`python SRC/mbb.py info DAT/MESSAGE/MES.PAC` checks every file. `dump`
prints the text with the control codes shown as tags, and `csv` writes one
row per message with one column per language. `set` and `import` write
edited text back (see [Writing](#writing)); the editor's Text tab and
`realnames.py` ([the real names](LMASTER_MOD.md#real-names)) do the same
through `mbb.MesPack`. `vars` lists what fills each global variable, and
`names` writes the club, national team and competition names to a table.

The header, record layout, file naming, language numbers and escape opcodes
are **confirmed** from `SLES_541.51`. The text encodings are **empirical**,
checked against every record, except for the Japanese voiced-kana table,
which comes from the executable.

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x10e2f8` | `FC_EURO_LOCALIZE::Localize_MakeMessageFileName(int, char*)` | `sprintf(buf, "%d_%d.mbb", category, language)`; language is the global at `0x34defc` |
| `0x10e1c0` | `Localize_DefaultLanguage()` | maps `sceScfGetLanguage()` to the language slots below. PS2 Dutch/Portuguese fall back to English |
| `0x30cec0` | `Msg::CMsgCategory::AnalizeHeader(void*)` | checks magic `0x3142424d` (`MBB1`) |
| `0x30cf28` | `Msg::CMsgCategory::AddSubCategory(void*)` | keys the file by header `+0x08` in a map of sub-categories |
| `0x30d1c8` | `Msg::CMsgSubCategory::Initialize(void*)` | reads count `+0x0C` and data size `+0x10`, allocates `data_size − 3 × count` bytes for the strings, walks `count` records from `+0x20`, copies each string with a NUL, then `qsort`s `{u16 id, char*}` by id |
| `0x30d2f0` | `Msg::CMsgSubCategory::GetMessage(ushort)` | `bsearch` by id |
| `0x11de80` | `Msg::CMsgNotifyFontMisc::Evaluate` | escapes `0x20` (colour index → `clr::GetRGBA` via the table at `0x51b828`), `0x21` (restore colour), `0x2F` (new line) |
| `0x11e0b8` | `Msg::CMsgNotifyNameTag::Evaluate` | escapes `0xC1` (name via `Msg::GetGlobalVariable` → `WP::CMessageWindow::SetName`), `0xC2` (`EVS::FaceChangeReqOnEvent(slot, expression)`, only if `fcEuroDummy_IsFaceChangeEnable`), `0xC3` (`Talk_MesssageCallback_SetMotion(N)`, see [Reactions](#reactions-esc-0xc3)) |
| `0x30c0e0` | `Msg::CMsgNotifyVariableGet::Evaluate` | escapes `0x10`/`0x11`/`0x12`: category as u8/u16/u32, then a u16 variable id, looked up with `CMsgDecoder::GetVariable` |
| `0x531c28` | table used by `Param::plMisc_HanZenKana` | 32 Shift-JIS codes for bytes `0x00`–`0x1F` (voiced katakana, see below) |

`MOVIEPRG.REL` `0x32ec`–`0x3330` is the language menu. Its table at `0x4c288`
(`5 0 1 3 2 4 0`) gives each slot's position in the menu. Slot 6 shares
English's position, so the loop always stops at slot 1 first. **Slot 6 is
never selected.**

## Languages

| Slot | Language | Encoding |
|---|---|---|
| 0 | Japanese | Shift-JIS (cp932), plus the voiced-kana bytes below |
| 1 | English | DOS code page 850 |
| 2 | French | cp850 |
| 3 | German | cp850 |
| 4 | Italian | cp850 |
| 5 | Spanish | cp850 |
| 6 | unused (probably Dutch, see below) | cp850. Mostly identical to English (64,455 of its 65,889 ids have the English text), with some strings in other languages |

The language menu never picks slot 6. The Acrobata pack names its
per-language scene entries with the suffixes `_jp`, `_uk`, `_fr`, `_ge`,
`_it`, `_sp` and `_du` in slot order (`FC_EURO_LOGO_du`), so the game's
own file names call slot 6 Dutch (**empirical**, `acrobata.py scenes`,
[`ACROBATA_DIR.md`](ACROBATA_DIR.md#scene-ids)). The strings themselves
are mostly English. The loader maps PS2 Dutch to English
(`0x10e1c0`, above).

cp850 rather than cp437 shows in characters that only it has (**empirical**):
`0xB5` Á, `0xE0` Ó, `0xE9` Ú, `0xD6` Í, `0xB7` À, `0xC6` ã, `0x9B` ø, `0x9D` Ø.

## Layout

All values are little-endian.

```text
0x00  char[4]  "MBB1"
0x04  u32      category id (matches the file name)
0x08  u32      sub-category id; in MES.PAC, the language slot
0x0C  u32      record count
0x10  u32      data size = file size - 0x20 (includes the padding)
0x14  u32[3]   0
0x20  records, back to back:
        u16  id
        u16  length in bytes
        u8   text[length]      no NUL terminator
      then 0-3 zero bytes to a multiple of 4
```

Records aren't always in id order (9 categories aren't sorted), which is why
the game sorts them after loading. Ids are unique within a file except
in two categories: category 0 has three copies of
ids 0–36, and category 570 has id 5051 twice, with different text. Because the
game `bsearch`es a `qsort`ed list, which copy it finds is undefined. `mbb.py
csv` keeps both copies and numbers them in its `copy` column.

## Text and escape codes

A record is plain bytes interleaved with escape sequences:

```text
0x1B  u8 opcode  u8 n  u8 args[n]
```

Every escape in the archive follows this shape.

| Opcode | n | Args | Meaning | `mbb.py` tag | Count |
|---|---|---|---|---|---|
| `0x2F` | 0 | – | line break | `\n` | 35,747 |
| `0x10` | 3 | u8 category, u16 variable | runtime variable (name, number, ...) | `{var:C:V}` | 50,920 |
| `0x11` | 4 | u16 category, u16 variable | same, wider category | `{var:C:V}` | 7,376 |
| `0x12` | 6 | u32 category, u16 variable | same | `{var:C:V}` | 126 |
| `0x20` | 1 | u8 colour | start colour (index into the colour table) | `{color:N}` | 2,834 |
| `0x21` | 0 | – | restore the default colour | `{/color}` | 2,827 |
| `0xC1` | 2 | u16 name | speaker name shown on the message window | `{name:N}` | 4,167 |
| `0xC2` | 4 | u16 slot, u16 expression | portrait expression | `{face:S:N}` | 30,086 |
| `0xC3` | 2 | u16 reaction | the speaker's body reaction (motion), see below | `{react:N}` | 15,297 |

A variable's category is a message category (`1` is the global one, set up by
`fcEuroRootTask_SetupGlobalMessageCategory`). The variable ids are not
message ids. Category 1's variables come from a table in the game code,
and every other category's from the wildcard table (both below). For
example, `{var:1:7}` is the name you typed for yourself at the start.

### Global variables

**Confirmed from the game code:**

| Address | Symbol | What it shows |
|---|---|---|
| `0x11e288` | `Msg::CMsgNotifyVariableGetFcEuro::Evaluate` | a category-1 variable goes to `Msg::SearchGlobalVarHeader`, then `GetGlobalVarString` or the wildcard conversion; other categories go to `CMsgDecoder::GetVariable` |
| `SIMPRG.REL 0x171ff0` | `Msg::SearchGlobalVarHeader` | searches 0x370 records of 16 bytes at `SIMPRG.REL 0x1dae50`: u16 index, u16 variable id, u32 source, u32 type, s32 |
| `SIMPRG.REL 0x16dc50` | `Msg::GetGlobalVarString` | type 0 or 1: runs case *source* of the switch at `0x16d458` (53 cases, table `0x243190`) for the text |
| `SIMPRG.REL 0x171f88` | `Msg::GetGlobalVarIndex` | type 2 and up: runs case *source* of the switch at `0x1706d8` (441 cases, table `0x243360`) for a number |
| `0x201c28` | `MSG_UTIL::CMsgWildCard::getString` | turns that number into text with entry *type* of the 266 records at `0x38f4b0`: {u32, u32 converter, u32 wildcard id, u32} |
| `0x11e570`, `0x11e6c0`, `0x11e638` | `Msg::SetVariableBuffer`, (no symbol), `GetVariableBuffer` | 50 text slots of 0x28 bytes. The string cases read a slot, and the `VarBuf_*` and `Set*` functions fill them |
| `0x11e850` | `VarBuf_MakeRivalTeamName` | slot 2, the rival club, is built each time: the rival's name preset (rival work `+0x28`, `pwkTeam_GetRivalTeamNamePreset` `0x25b118`) picks one of category 441's 23 patterns (`{city} Utd`, `FC {city}`, ...), the same your own club's name is picked from, and `0x11e6c0` fills in the rival's city (wildcard 130) |

The converters are named in the executable: `getPlayerName`,
`getTeamName`, `getNumber`, `getMoney`, `getCompeName`, `getNational`,
`getSponsorName`, `getEval`, `getPosition`, `getRegion`, `getDate` and so
on. So each variable's type says what kind of value it is, and its
source case says where the value comes from. `python SRC/mbb.py vars`
lists all 880 with both and counts their uses. All 323 global variables
used in the English text (7,189 uses) are in the table. The most used:

| Variable | Uses | Kind | Source |
|---|---|---|---|
| 1100 | 1,113 | player name | an s16 the calling screen sets (`SIMPRG.REL 0x249990`) |
| 1101 | 536 | team name | the same kind of slot |
| 1 | 454 | text | slot 1: your club's name (`VarBuf_MakeMyTeamName`, `SetTeamNameInput_ClubEditModule`) |
| 1103 | 372 | evaluation word (`getEval`) | a screen-set slot |
| 7 | 362 | text | slot 0: the name you typed for yourself (`SetOwnerName_Keyboard`) |
| 2030, 2031 | 275, 196 | competition name | your nation's leagues (`pwkLg_GetMyNati`, `plCompeData_getScheCompe_FromNationDiv`) |
| 2 | 253 | text | slot 2: the rival club's name (`VarBuf_MakeRivalTeamName`) |
| 2058, 2076, 2079 | 238, 156, 152 | player, team, nation | the current event (`EVS::EvsWork`) |
| 1102, 1104 | 172, 75 | number | screen-set slots |
| 1000 | 146 | competition name | a competition of your club's, from the schedule (`GetScheEuro`, `getScheCompe` with your team data) |
| 3, 5 / 4, 6 | 43, 0 / 4, 0 | text | your / the rival's hometown (slots 11, 5 / 12, 6, `VarBuf_MakeMyHometown`, `VarBuf_MakeRivalHometown`) |
| 11 | 31 | nation | your club's nation (`pwkLg_GetMyNati`) |
| 101, 102 | 2, 18 | secretary's name | `pwkTeam_GetSecretary`, `GetSecretaryBefore` |
| 106 | 58 | manager's name | your team data |
| 1001, 1002 | 0 | text | slots 9, 10: your / the rival's stadium |

Ids 10000 and up repeat the low ones (10001 is slot 1 again, and so on).
Many sources, like 1100–1104 and the 3000s, read a value that the screen
showing the message sets first, so the table gives the kind of value but
not which player or team; that depends on the screen.

**Other categories.** A variable in any other category is a wildcard id:
the screen fills it with `CMsgWildCard::set` (`0x201ba8`, as in the club
reputation text, which sets id 310 to the club's region), and
`getString` converts it with the record whose wildcard id matches.
**Empirical:** 1,172 of the 1,187 such uses in the English text are ids
in the table: 1–11 player names, 30–31 money, 40 a schedule group, 50–60
team names, 70–101 numbers, 130–139 text passed through
(`getDoNothing`), 190 a nation, 220–224 sponsors, and so on. Ids 35 (12
uses) and 0 (3) aren't in the table.

Speaker names 100–106 match the symbolic names in category 2 (`100`
RIVAL_OWNER_NAME, `101` SECRETARY, `103` REPORTER, ...). The other ids used
(2034–3167 and 4001–4099, e.g. `4091` for a travelling salesman) aren't
named in any message file, so they probably index a table in the code.

**The rival owner's name.** Global variable 131 (73 uses) is text the
game takes from the rival's work (`pwkTeam_GetRivalWork`, from the
variable table that `mbb.py vars` reads). The event dialogue uses it for
the rival club's owner, as in the reporter's line in the Big Bang
Konzern event (`{var:1:131}, is there any truth in the rumour ...`).
**Empirical:** category 1 messages 760–783 are 24 owner names, 4 per
league in league order by their nationality (English 760–763, French,
German, Italian, Spanish, Dutch 780–783), like the rival's stadium name,
which is `league × 4 + rand(4)` ([`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md)).
**Tested in PCSX2** (Nexxus's report): with all 24 set to "The FRC" in the
editor's Text tab, the reporter in an England career said "The FRC, is
there any truth ...". Which code picks one of the four isn't traced.

### Reactions (`ESC 0xC3`)

`{react:N}` makes the speaking character play body reaction N in the 3D
"talk" scenes: one-to-one meetings with a player or staff member. The
chain is **confirmed**:

| Address | Symbol | What it does |
|---|---|---|
| `0x11e198` | in `Msg::CMsgNotifyNameTag::Evaluate` | reads the u16 with `GetEscapeWord` and calls `Talk_MesssageCallback_SetMotion(N)`. The call is a `jal 0` that the loader patches (see [`SNR2_FORMAT.md`](SNR2_FORMAT.md#calls-from-sles_54151-into-the-overlays)) |
| `SIMPRG.REL 0xc120` | `Talk_MesssageCallback_SetMotion(int)` | does nothing if no talk scene is active (`0x1cd1c8`) or N is the current reaction (`0x1cd1cc`). Otherwise calls `CTalkImplement::setReaction(who, N, …)` and stores N |
| `SIMPRG.REL 0xbd20` | `CTalkImplement::setReaction(char*, int, bool×4)` | `CLoader::getMotion(loader, 0, 0, N, 0)`: entry N of the merge file in the scene loader's slot 0 |
| `SIMPRG.REL 0xbff8` | `CTalkImplement::loadReactionData(int posture)` | loads that slot: posture 0 → `BG/HUMAN_MOTION_REACTION_STAND.MRG`, 1 → `..._SIT.MRG` |

So N is an **entry index into a motion pack, and which pack depends on the
scene's posture**. The two packs don't line up:

| N | Sitting (`_SIT.MRG`) | Standing (`_STAND.MRG`) |
|---|---|---|
| 0–3 | `mendan_Asit_ang_001`–`004` (angry) | `mendan_Atati_ang_001`–`004` |
| 4–7 | `hap_001`–`004` (happy) | `hap_001`–`004` |
| 8 | `nod_001` | `in_001` |
| 9 | `sad_001` | `nod_001` |
| 10–12 | `sad_002`–`004` | `sad_001`–`003` |
| 13 | `mendan_sit_001` | `sad_004` |

(`mendan` is 面談, "interview/meeting"; `tati` is 立ち, "standing".) The
packs end with entries without the `A` prefix (`mendan_sit_001`,
`mendan_sit_ang_001`, `mendan_sit_sad_001`; `mendan_tati_001`,
`mendan_tati_ang_001`, `mendan_tati_sad_001`). No text uses them as
reactions.

The talk managers in `SIMPRG.REL` pass the posture. Contract, dismiss,
move, promise, promise-result, staff-retire and withdraw talks sit
(posture 1). `CTalkNormalManager` and one path of `CTalkPlayerRetire`
stand (posture 0). The text is written for the right pack: in normal talk
(categories 500–505, standing) `{react:9}` goes with neutral lines (a
reply about a new formation that ends "I'm well up for it", a nod), and
in contract talk (sitting) it goes with refusals ("I can't renew my
contract for that sort of figure", `sad_001`). The `{face}` expression
beside each reaction agrees: 41 with angry, 51 with happy, 1 with nod,
31 and 21 with sad.

The escape appears only in the talk categories (500–599, 800–899,
1100–1199; 52 categories in all), 2,185 times in each language slot
(2,187 in Spanish), with values 0–12. 3 is never used. `setReaction`
also does something extra for reaction 4 when standing, and for 2 or 4
when sitting (it sends a message to a second scene object named at
`+0x588`). The counts are **empirical** (`mbb.py info` gives the total of
15,297 over the 7 slots).

For editing: the same N means a different motion in the two packs, so what
N shows depends on the scene's posture. The text only uses 0–12.
Standing entry 13 (`sad_004`) is a reaction nothing uses. The same text
can't be moved between a sitting and a standing scene without
re-choosing its reactions.

The two other name-tag escapes resolve the same way: `0xC1` calls
`Msg::GetGlobalVariable(char* buf, ushort id)` to fetch the speaker name
before `SetName`, and `0xC2` calls `EVS::FaceChangeReqOnEvent(slot,
expression)` (`SIMPRG.REL 0x13ac60`) when
`fcEuroDummy_IsFaceChangeEnable()` allows it.

### Other control bytes

- **`0x0A` / `0x0D` (raw).** Found next to `ESC 0x2F` in some strings (4,129
  LFs in language slots 1–6, 27 CR+LF pairs in Japanese). Probably left over
  from the source text. Their effect on display hasn't been checked.
  `mbb.py` shows them as `{lf}` / `{cr}`.
- **`0x10`–`0x13` in the EU languages** are the pad buttons (○ × △ □). The
  Japanese text spells the same buttons in Shift-JIS, e.g. `100001` id 810:
  EN `\x10button` / JP `(○)`.

### Japanese voiced kana

Name lists (clubs, countries, cities: categories 3, 4, 10, 11, 100003,
100006, 100961, ...) are written in single-byte half-width katakana
(`0xA1`–`0xDF`). Bytes `0x00`–`0x1F` hold the voiced forms, which JIS X 0201
has no single byte for. `SLES_541.51` `0x531c28` maps each byte to its
full-width Shift-JIS character:

| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `0x0_` | · | · | ガ | ギ | グ | ゲ | ゴ | ザ | ジ | · | · | ズ | ゼ | · | ゾ | ダ |
| `0x1_` | ヂ | ヅ | デ | ド | バ | ビ | ブ | ベ | ボ | パ | ピ | · | プ | ペ | ポ | ヴ |

`·` is a full-width space in the table. `0x09`, `0x0A`, `0x0D` and `0x1B`
(tab, LF, CR, ESC) are skipped. For example, `b2 dd 04 d7 dd 13` is
イングランド (England). `mbb.py` writes these in half-width form (`ｸﾞ`) to
match the half-width characters around them.

## Categories

The category number says roughly what a file contains (English samples):

| Range | Files | Contents |
|---|---|---|
| 0–11 | 12 | salesman dialogue (0), UI words (1), symbolic names (2), club/city/country/league name lists (3–11; below) |
| 100–999 | 122 | club-management text: status lines, scouts, injuries, staff and player comments |
| 1000–9999 | 52 | menu help, screen titles, records, investment |
| 10000, 20000 | 2 | sponsor/company names, flag and item names |
| 30000–30003 | 4 | tutorials, tournament rules, game-over conditions |
| 35000–35999 | 296 | scripted event dialogue (secretary, salesmen, players), likely what the `EvsDataBin` event tables trigger |
| 36000–36030 | 31 | season-result speeches |
| 40000 | 1 | the title above each event scene's window: ids 0–381 one per EVENT record, 1000–1007 for another caller ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-scenes-title)) |
| 50563, 50832, 50833 | 3 | variable lists for the mail/news text in 563/832/833 (see below) |
| 80000, 90000 | 2 | scout/transfer report text, mail prompts |
| 100001–120000 | 9 | variants of categories 1, 3, 6, 9, 11, 960, 961, 10000, 20000 with the same ids: mostly identical, but e.g. `100009` has upper-case league names and `120000` longer item names |

**The name lists (empirical, English).** Category 3 is every team's
name, id 2000 + team id: placeholders for 0–2 (your club and the
rival), clubs 3–459, national teams 460–542
([`CLUB_LIMITS.md`](CLUB_LIMITS.md)). Category 4 repeats it at id 3000 +
team, 5 has the three-letter forms at 4000 + team, and 100003 is a
variant with the same ids that differs in 7 names. Categories 6 and 7
(5000 + nation) and 8 (three-letter, 7000 +) name the 145 nations, 9
the 72 competitions (10000 +, 100009 in capitals), 10 the stadiums
("<club> Stadium", 11000 +), 11 the 164 competition stages and groups
(1000 +), 960 the states and 961 the cities. The longest club name is
18 characters. `python SRC/mbb.py names` lists the club, national
team and competition names with all their copies
([`LMASTER_MOD.md`](LMASTER_MOD.md#real-names)).

Category 100's English file actually holds French text ("Voulez-vous
personnaliser votre club ?").

## Message references

Game data refers to a message with a u32 `category << 16 | id`. The
`EvsDataBin` tables use it for event dialogue (EVENT `+0x64`, whole
category), newspaper articles (NEWS `+0x64`/`+0x6c`, categories 832/833)
and mail (MAIL `+0x10`…`+0x24`, category 563). See
[`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md).

Categories `50563`, `50832` and `50833` mirror `563`, `832` and `833` id for
id, but each message there is just `W` followed by the variables the real
message uses (`W{var:1:3}{var:1:3}`). They're the lists the game uses to
fill variables (`MakeVarList`).

## Writing

`mbb.py` writes text back. `set` changes one or more messages, each given
as `<category> <id> <lang> "<text>"` (`<id>:<copy>` for a repeated id),
and `import` applies a CSV in the format `csv` writes. Both write a new
`MES.PAC`, which `patch_disc.py` puts on the disc
([`REBUILD.md`](REBUILD.md)). The editor's Text tab (`SRC/editor.py`)
edits through the same code (`mbb.MesPack`): it finds a message by
category, text or id and shows it in all 7 language slots.

```bash
python SRC/mbb.py set DAT/MESSAGE/MES.PAC out/MES.PAC 30000 0 1 "{name:101}Welcome.\nSecond line."
python SRC/mbb.py csv DAT/MESSAGE/MES.PAC messages.csv      # edit, delete the rows you don't change
python SRC/mbb.py import DAT/MESSAGE/MES.PAC messages.csv out/MES.PAC
python SRC/patch_disc.py patch disc.iso modded.iso MESSAGE/MES.PAC=out/MES.PAC --copies
python SRC/mbb.py roundtrip DAT/MESSAGE/MES.PAC
```

Text uses the same tags as `dump` and `csv`. A literal `{` is written `{{`.
In `set`, `\n` is a line break. `import` expects a UTF-8 CSV with the
`category,id` columns first. Rows and language columns can be deleted, and
a cell is applied only if it isn't empty and differs from the current text.
An empty cell never blanks a message, since that's far more likely to be a
cell left empty in a row edited for another language. A line break
inside a spreadsheet cell (CR LF) becomes `ESC 0x2F`. Any other raw control
character is refused, since the tags (`{lf}`, `{cr}`, `{xNN}`) are how
those bytes are written. An unknown tag, a character with no cp850/cp932
code, or an id that isn't in the file is also refused. When anything is
refused, nothing is written.

**Round trip (empirical).** All 461,992 records decode to text and encode
back to the same bytes, and all 3,738 files rebuild to their original
bytes, both at their own size and from scratch. `roundtrip` checks this
and is in `regress.py`. A variable is written in the narrowest of the
`0x10`/`0x11`/`0x12` forms that holds its category. Every variable in the
archive uses that form.

### Size

An edited file that still fits its **original size** keeps it. Shorter
text is followed by zero bytes up to the old size, and `data_size` still
counts them. That is safe. `Initialize` (`0x30d1c8`) allocates
`data_size − 3 × count` bytes for the strings at `0x30d1f4` (each record
loses its 4-byte `{id, len}` and gains a NUL). It then copies
exactly `count` records (`0x30d248`–`0x30d29c`), so it never reads the
padding. The rule holds the other way round too. A `data_size` smaller
than the records would make the copy overrun the buffer, so the builder
always sets `data_size = file size − 0x20` and never cuts records
short.

Originally each file ends 0–3 bytes after its last record (994, 920, 886
and 938 files), so a file hardly ever has room to spare inside its own size.

Keeping the size means the `MES.PAC` header, every other entry, and the
copies in `PRELOAD/*.PAC` (763 of the message files have at least one, in
861 pack entries) all keep their offsets and sizes.
`patch_disc.py --copies` finds and updates those copies. Tested on a copy
of `DATA.CVM`: editing `1_1.mbb` and `1_3.mbb` also rewrote
`STATIONMES1.PAC#0` and `STATIONMES3.PAC#0`.

**Growing into the slot.** A file that no longer fits its size grows into
the unused rest of its slot in `MES.PAC`:

- Entries start on `0x800` boundaries in header order. The gap after each
  entry up to the next one is filler, all ASCII `'0'` (`0x30`), in 3,737
  of 3,737 gaps (empirical). The last entry ends 1,648 bytes into the
  archive's last sector, and its slot runs to that sector's end, which
  the game reads too. The median slot has 1,544 bytes beyond its file's
  size, and only 14 have fewer than 64.
- The game doesn't read `MES.PAC`'s header. It finds a message file in
  the executable's own copy of the index (**confirmed**):
  `CFcEuro_MsgResource::Execute` (`0x10f4b0`) walks 3,738 (`0xe9a`)
  records of `{u32 offset, u32 size, u32 category, u32 language}` at
  `0x34df50` for the category and language, and creates the file
  resource (`0x10cdb0`) with sector `offset >> 11` and a length of
  `(size >> 11) + 1` sectors (`0x10f5ac`, `0x10f590`–`0x10f5b4`). All
  3,738 records equal the header's entries (**empirical**).
- So the game always reads the original size's `(size >> 11) + 1`
  sectors. For every file on the disc that covers its whole slot
  (**empirical**, all 3,738: no slot reaches past those sectors), so a
  file that grows inside its slot is read in full without changing the
  executable.

So `mbb.py` writes the grown file at the same offset, fills the rest of
the slot with `'0'` again, and changes only that entry's size field in the
header, which keeps the archive self-consistent for the tools. The
archive keeps its size and every other entry stays where it was. A file
counts as fitting while `(size >> 11) + 1` sectors fit in its slot, so
the read stays inside it once the index holds the new size too.

**Growing past the slot.** A file that doesn't fit gets as many more
sectors as `(size >> 11) + 1` needs, and every later entry moves by that
much. `MES.PAC` grows, and the header gets the new offsets and sizes; the
other files' bytes, filler included, are unchanged. The executable's
index must then match: `patch_disc.py`, given `MESSAGE/MES.PAC` on a
whole disc image, finds the table by the records of the archive on the
disc (offsets, categories and languages; PAL `0x34df50`, the Japanese
build `0x34b048`) and rewrites the records that change, so a second run
finds nothing to do. `MES.PAC` itself, now bigger, is moved to the end of
`DATA.ISO` ([`REBUILD.md`](REBUILD.md#moving-files)). On `DATA.CVM` or
`DATA.ISO` alone, where the executable isn't, an archive whose files
moved is refused; one whose files only grew in their slots is patched as
before, since the old sizes still cover the slots. Checked on a copy of
the retail disc: `3_1.mbb` grown by 5,000 bytes (2 sectors) moved 810
later files; the patched image's executable index equals the new header,
the edited text reads back, and a second run changes nothing.

**`PRELOAD` copies.** A grown file's copies follow too. Every copy is
what the game reads while its pack is loaded, so a stale one would show
the old text on those screens: a grown `1_1.mbb` would show its old text
everywhere, because `STATIONMES` stays loaded all game. The packs align
entries to `0x40` and have no room inside, so `patch_disc.py --copies`
rebuilds each pack holding a grown file, moving its later entries, and
moves a pack that would need another sector
([`PRELOAD_DIR.md`](PRELOAD_DIR.md#rebuilding-a-pack)).
`python SRC/preload.py info DAT` gives each pack's room, and
`preload.py who DAT <name>` lists the packs holding a file.

### Tested in PCSX2

Which copy of a message file each screen reads (`MES.PAC` or a `PRELOAD`
pack) was worked out with these tests; the rule is in
[`PRELOAD_DIR.md`](PRELOAD_DIR.md#which-copy-the-game-reads).

- **An edited message.** The English subject (`563:11000`) and body
  (`563:1000`) of the first mail in a new game, "Welcome to Football
  E-mail", were set to "Test email, please ignore." and "Hacked by Nexxus
  Drako." with `import`. The shorter body left 381 bytes of zero padding
  in `563_1.mbb`, and every later record moved up. `patch --copies` wrote
  `MES.PAC` and its copy `PRELOAD/MAIL1.PAC#6`. In a new game the mail
  showed the new subject and body, with the sender (`{var:1:101}`) still
  filled in. The pop-up in a new game reads `MES.PAC`, the Mail screen
  the `MAIL1.PAC` copy ([`PRELOAD_DIR.md`](PRELOAD_DIR.md#tested-in-pcsx2)).
- **A file grown inside its slot.** The rival's lines 102 and 104 in
  `487_1.mbb` (no `PRELOAD` copy; the Big Bang street interview,
  2005–2006 week 3 of June in a new game) were rewritten about 60%
  longer, growing the file from 9,636 to 9,704 bytes inside its
  10,240-byte slot. Every line showed in full, and the window wrapped the
  long lines on its own. So the game takes a grown file with a larger
  `data_size`.
- **A file moved past its slot** (Nexxus's report): on
  `LMAST-test-camps-mes.iso`, `3_6.mbb` grown past its slot moved the
  later files and the executable's index was rewritten; the welcome mail,
  changed in `MES.PAC` only, showed "MOVED FILE TEST." in the new-game
  pop-up ([`REBUILD.md`](REBUILD.md#archives)).
- **A rebuilt `PRELOAD` copy.** Two lengthened club names in a rebuilt
  `STATIONMES1.PAC` showed in VS mode
  ([`PRELOAD_DIR.md`](PRELOAD_DIR.md#rebuilding-a-pack)).
- **Through the editor's Text tab** (Nexxus's reports). Seven English club
  names in `3_1.mbb` (Arsenal 2011, Man Utd 2013, Man City 2008, Aston
  Villa 2019, Schalke 2095, Sheffield W 2041, Cardiff 2025), the file kept
  at its size, built with Build disc: Arsenal, Man Utd, Man City, Aston
  Villa and Schalke showed in VS mode Team Selection, read from the
  `STATIONMES1.PAC` copy. The welcome mail's body rewritten with six
  sentences showed on the Mail screen (Check e-mails, Others) with the
  sender filled in. The window wraps lines at its width, not at spaces,
  so a word can break across lines ("ju" / "mpscare"); a long edit needs
  its own line breaks where a word would otherwise split.

## Still unknown

- What the extra step in `setReaction` does for reactions 2 and 4 (a
  message to the second scene object at `+0x588`).
- Which player, team or number the screen-set global variables (1100–1104,
  most of the 3000s) hold on each screen, and how variables 35 and 0
  outside category 1 are filled.
- Which screens use the `1000xx` variant categories instead of the originals.
- Whether the raw `0x0A`/`0x0D` bytes change how a line is displayed.
- Which code picks the rival owner's name (one of four per league) into
  the rival's work, and whether it is `league × 4 + rand(4)` like the
  stadium name.
- Whether `CLoader::l_get` bounds-checks a reaction number, and what the
  pack entries without the `A` prefix are for.
- Where the speaker names 2034–3167 and 4001–4099 (`{name:N}`) come from:
  no message file names them, so they probably index a table in the code.

## Checking the claims

```bash
python SRC/mbb.py info DAT/MESSAGE/MES.PAC          # layout, record counts, escape counts
python SRC/mbb.py roundtrip DAT/MESSAGE/MES.PAC     # every record and file rebuilds byte for byte
python SRC/mbb.py vars DAT/MESSAGE/MES.PAC          # the 880 global variables, their kind, source and uses
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --lang 1 --cat 502   # one category in English
python SRC/preload.py who DAT 3_1.mbb               # the PRELOAD packs that hold a copy
```
