<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The Japanese release: what differs from the PAL disc

*Pro Soccer Club o Tsukurou! Europe Championship* (プロサッカークラブをつくろう!
ヨーロッパチャンピオンシップ), SLPM-66316, v1.05, the Redump dump
[30266](https://redump.info/disc/30266). It came out on 2006-03-01. The PAL
release is dated 2006-07-16 (`DLL/VERSION.DAT`), so the Japanese one is the
earlier build, and the reference for content PAL changed or cut (see
[`LMASTER_MOD.md`](LMASTER_MOD.md)).

This doc is the home of everything that differs on the Japanese disc:
how to extract it, how the tools find the same code in its executable
(`SRC/gamever.py`), what each LMASTER switch does there, and the
differences in the data. The tools read the extracted `ISO_JP/` and
`DAT_JP/`, and `python SRC/regress.py run` runs every check over them as
`jp_<name>`; `python SRC/gamever.py check ISO_JP` is the one command that
checks the address translation.

## Setting it up

```bash
python SRC/extract_disc.py all "Pro Soccer Club o Tsukurou! Europe Championship (Japan).iso"
```

This checks the image against Redump and extracts it to `ISO_JP/` and
`DAT_JP/` (git-ignored, like `ISO/` and `DAT/`). `DATA.CVM` decrypts with
the same key scheme as PAL.

The tools take the Japanese folders wherever they take a path:
`python SRC/acrobata.py scenes DAT_JP/ACROBATA ISO_JP`,
`python SRC/mbb.py vars DAT_JP/MESSAGE/MES.PAC ISO_JP`. With both folders
present, `python SRC/regress.py run` also runs every check over them as
`jp_<name>`.

`patch_disc.py` patches a Japanese disc too, with every switch
([below](#patching-a-japanese-disc)), and `save.py --iso
ISO_JP` reads and writes Japanese saves
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-japanese-release)). Still
PAL-only: the editor and the save editor.

## How the tools find addresses: `gamever.py`

The tools and docs give addresses in the PAL executable and overlays.
`SRC/gamever.py` finds the same address in another build, using the PAL
files in `ISO/` as the reference:

1. **symbol**: the PAL address has a name in the export tables.
2. **reference**: named functions that load the address with a
   `lui`/`addiu` pair (an overlay: a HI16/LO16 relocation) load the same
   address in the same position in the other build. Functions without a
   symbol get names from their callers (`f>2` is the third function `f`
   calls, `f>0>1` the second function that one calls). The most
   functions win. A close vote goes to the candidate whose words look
   most like the PAL table, and if that is no clearer, nothing is found.
   A result must also agree with a unique match from step 3.
3. **bytes**: the PAL bytes, with address fields masked in code, occur
   once in the other file (or as often as in PAL: the same occurrence).
4. **function**: a shorter run of the PAL bytes (0x20, 0x10 or 8 bytes)
   occurs once in the other build's function of the same name, for code
   the other build changed a few words further on.
5. **near**: as 2, from an address up to 0x800 bytes away.

A PAL address that is the start of a function with no symbol is tried
first by its caller-made name: if the other build has exactly one
function of that name, that is the answer (`gamever.py at` reports it as
`function f>2`). This happens before step 2.

`gamever.imm` does the same for constants held in instructions (loop
bounds, table sizes). `python SRC/gamever.py check ISO_JP` lists every
address the tools use and how each was found: all 45 are found.
`python SRC/gamever.py at <file> <PAL address> [hex size]` translates one
address (the size is how many bytes are compared, 0x40 by default), and
the results are cached in `.cache/gamever.json` by the other file's
SHA-1.

Each table's use in a tool checks it a second way (**empirical**, run on
the Japanese disc):

| Tool | Tables | Check |
|---|---|---|
| `acrobata.py scenes` | executable index and scene table, SIMPRG.REL scene names | all 869 index entries match the pack header; every scene's name agrees between the executable and `getAckName` |
| `uniform.py info` | licence and descriptor tables | 116 clubs; none of the 232 descriptors differs from `PLPACK_*.HED` |
| `sounddat.py music` | bank and music tables | every bank names its `SOUND/` file, with the right number of songs or effects |
| `mbb.py vars` | global variables, switch tables, converters | each variable resolves to a function, as in PAL |
| `save.py` | key, Blowfish tables, CRC table, block sizes | same key `sakatsukue`, same Blowfish P-array start |
| `humanid.py objects` | the human database's object table | all 112 entries equal PAL's |

## Patching a Japanese disc

`patch_disc.py patch` takes the Japanese image, with every switch, so
LMASTER lite, classic, full and max build for it (classic, full and max
with `--copies --dat DAT_JP`; `import-legends` and the retail text
fixes leave the release alone with a note). `third-tier` is ported, its rules text in need of a
checker ([below](#the-third-tier-on-the-japanese-disc)).
Every switch must work here before LMASTER 1.0.0 (Nexxus's choice,
2026-11-01; [`TODO.md`](../TODO.md#the-lmaster-mod)).

```bash
python SRC/patch_disc.py patch "Pro Soccer Club o Tsukurou! Europe Championship (Japan).iso" out.iso --mod lmaster-lite,harder-economy,balance,league-balance,injury-lines --skip-tutorial
```

The switches give their bytes as offsets in the PAL executable and
overlays. On a Japanese disc, `patch_disc.py` finds each range a switch
reads with `gamever.py`, and writes the switch's new bytes where the
bytes it checked are. Where `gamever.py` can't place a word, it tries
the word the switch expects, found once in the Japanese function of the
same name, then the shift of a translated address up to 0x40 bytes
away. A call (`jal`) in a switch's code takes the Japanese address of
the function it called in PAL, and a word that is an address in the
executable's code (a jump table's case) takes the Japanese address of
the same code (`gamever.at`, checked for each word). Each switch then
checks the bytes as on PAL, so a place the Japanese build changed is
refused, not patched.

What each switch finds there (**empirical**, from planning every switch
on the Redump image, last on 2026-11-21: every switch plans there, each on its
own with the switches it needs):

| Switch | On the Japanese disc |
|---|---|
| `sponsor-negotiation` | nothing to do: the release negotiates with the main sponsor ([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md)). Its check (`SIMPRG.REL 0xc4b70`) is the same loop the PAL switch builds: it walks the 20 words at `this+0x12f0` and returns 0 if the sponsor id is in the list, 1 if not ([the restored check](SPONSOR_NEGOTIATION.md#the-restored-check)) |
| `drill-names` | nothing to do: `801_1`–`6.mbb` already have the names in the Japanese numbering |
| `mod-saves` | renames the memory-card folders `BISLPM-66316-G` and `-C`, found by name, to the same letters as PAL (`-F` or `-M`, and `-V`); `save.py rename` and `copy` accept the `BISLPM-66316-` names ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-japanese-release)) |
| `skip-tutorial` | as PAL; the undo of the earlier PAL-only skip is left out |
| `injury-lines` | the code fix only: the Japanese text of the two lines is already there (category 200, message 4 `全治約2ヶ月の軽傷`, "a light injury of about 2 months", and message 7 `全治約9ヶ月の重傷`, "a heavy injury of about 9 months"); the other slots (1–6) read `test` for both (`mbb.py dump DAT_JP/MESSAGE/MES.PAC --cat 200`) |
| `fanbase` | the merchandise table holds half the PAL bases (5,000 at the top, 400 at the bottom); it is scaled from those with the same factors, ×3 at the top to ×0.5 at the bottom |
| `tv-fees` | two TV stations' base offers are higher (270,000 and 300,000 against 150,000 and 111,000); the same rule halves everything above £2M |
| `pr-cycle` | the same code, with `pwkTown_Keiki` at `0x2719d0` |
| `season-status` | the same ladder, so the Japanese build has the same season-ticket bug |
| `salesman-items` | the boost jump table (PAL `0x5313c8`, Japanese `0x52d138`) holds the Japanese addresses of the same cases (`0x210d18` and `0x210e08` for PAL's `0x2104e0` and `0x2105d0`), which trade places as on PAL; the headphones' new code calls `pwkGUtl_AddExp` at its Japanese address, and its branch reaches the same epilogue (`0x210fec`) |
| `goal-limit` | the same code; the match buffer is 12 bytes smaller (`0x3265c`, the goal buffers at `+0x32394`) |
| `vpf-positions` | nothing to do: the release has no Virtua Pro Football import ([below](#confirmed-from-the-game-code)) |
| `player-editor` | nothing to do: the year start offers the player editor without PAL's CheckActionPlayerData module ([`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation)) |
| `real-names` | the real names in half-width katakana in the Japanese text (slot 0): `SRC/realnames_ja_draft.csv`'s 690 names, Claude's and unchecked (Nexxus's choice, 2026-12-03); the 379 names the disc already has right stay, and the three-letter forms are ASCII. Until 2026-12-03 it wrote the English names in ASCII, as described next. In every list `realnames.py` writes in PAL but the three the Japanese `MES.PAC` lacks (100003, 100009 and 100011); the nations' copy, category 7, is numbered from 6000 there (PAL 5000). The mentions of a competition in other messages are left in katakana. The three-letter forms lose their accents. `MES.PAC` and `STATIONMES0.PAC` grow by 5 and 4 sectors and move to the end of the disc; the built disc's `MES.PAC` is byte for byte what `realnames.py apply` writes (**empirical**, 2026-11-12). Not run in the game |
| `third-tier` | all 93 places plan; the rules text is written in Japanese (2026-11-21) and in need of a checker ([below](#the-third-tier-on-the-japanese-disc)) |
| `realism` | ported (2026-11-21). The pack's names are PCSX2 hashes of the textures, and the Japanese disc's textures mostly hash the same: `texmap.py match` finds a disc texture for 1,605 of the pack's 1,613 PNGs (PAL 1,612), and `texmap.py apply` on `DAT_JP` writes 13 files with 1,019 textures (PAL 30 files, 1,068; the ACROBATA pack included since 2026-11-22, ten ending-scene textures): the crests and match pictures in the five `0SYSTEM` packs, the three `WP_FACILITIES` and four `SC_SIXNATIONS_0n_00` CSP packs. The release has only language slot 0 of the Six Nations packs and one title pack, so the other 15 CSP files of PAL's list do not exist, and its `SPONSOR_TEXTURE_M` and `ADT_TEXCMN` do not hold the Adboards picture (no disc texture for it); 3 crests of the pack (Serie A, Serie C, UEFA Western Europe 2) and the 2 `Icons` have no Japanese counterpart either. Needs `--dat DAT_JP` (`patch_disc.py` refuses a `DAT` that differs from the disc). The 13 files read back from a built disc equal the ones `apply` writes; not yet seen in the game |
| `club-kits` | ported (2026-11-21): the sponsors' code and the logo gate, the kit eras, the kit standard, the sponsor tiers and the club-creation presets, all in the code segment at `0xe0000`. The hooks are the same words at `0x26eccc` (`pwkTeam_GetUnif`) and `0x2c3608` (`CUniformBuilder::_setup_texture_list`), `pwkGen_Keika` is at `0x244898`, the kit editor's supplier tables are 0x3f40 lower in `SIMPRG.REL`, the sponsor table 0x3ff0 lower and the 32 presets `0x100` lower in `CEDITPRG.REL` (all found through `gamever.py`, listed in its `check`). Built on the Japanese disc and read back byte for byte; not yet seen in the game ([`TESTING.md`](../TESTING.md#newer-switches)) |
| `club-eras` | ported (2026-11-21): the managers' code and tables in the code segment, called from `plOteam_GetManagerNoOffset` (`0x216df8`, the same function as PAL's `0x216668`: its hook word differs only in the `jal` target, `0x216e60`; `pwkGen_Keika` is at `0x244898`, `plOteam_GetDb` at `0x216d68`). `cluberas.py` reads `DAT_JP` as it reads PAL's (the same 1,317-manager pool). Built and read back byte for byte; not yet seen in the game ([`TESTING.md`](../TESTING.md#the-japanese-release)) |
| `title-banner` | ported (2026-11-21): the release has one title pack, `CSE/SC_TITLEBG.CSP`, whose scene draws a stadium photograph with the logo band over it; the banner is drawn on the photograph (entry 3), in the sky at the top left, after folding its 40 least-used palette colours into their neighbours to make room ([`LMASTER_MOD.md`](LMASTER_MOD.md#title-banner)). The pack read back from a built disc equals `titlebanner.py`'s; not yet seen in the game |
| `credits` | ported (2026-12-08): the release's roll is slot 0 of category 493, with its `END` at id 281 and 108 spare lines, and gets the same lines as PAL's six languages ([`CREDITS.md`](CREDITS.md)). The built disc's `MES.PAC` equals the one `credits.py` makes; not yet seen in the game |
| `intro` | ported (2026-12-08): the release has the same seven `FC_EURO_LOGO` scenes, and each is redrawn from its own retail screens, so the Japanese slot keeps its SEGA logo and its three-line adidas wording. The LMASTER text is in English ([`LMASTER_MOD.md`](LMASTER_MOD.md#intro-screens)). Not yet seen in the game |
| `modern-font` | ported (2026-12-11): the release draws language 0 from `FONT_ASCII` and `FONT_KANJI` ([`FONT_FORMAT.md`](FONT_FORMAT.md#the-japanese-builds-fonts-language-0)), whose cells are redrawn in place, Latin in Roboto Condensed and the kana and kanji in Noto Sans JP (Nexxus's choices, 2026-12-10; `--font-jp`, [`LMASTER_MOD.md`](LMASTER_MOD.md#modern-font)); the bold fix's 3 words are ported too. Built and read back; not yet seen in the game |
| `nexxus-sponsors` | ported (2026-12-11), with the same ids 233 and 234 (Nexxus's choice, 2026-12-10): the records, accessors and `SIMPRG.REL` words as PAL's; the names in 10000 only; the logos after the packs' own 233, 231 and 233 entries; the boards at `ADT_TEXCMN` 417 and 418 through a routine the board function (`0x1d2508`) calls; your ground's hook at `0x213e90` ([`LMASTER_MOD.md`](LMASTER_MOD.md#nexxus-sponsors)). Built and read back; `nexxussponsors.py selftest DAT_JP` passes. Not yet seen in the game |
| `import-legends` | nothing to do: the release has no Virtua Pro Football import ([`LMASTER_MOD.md`](LMASTER_MOD.md#legends-for-imported-players)) |
| `retail-text` | nothing done: the fixes are to PAL's text |
| `owner-pronouns` | the rival's five letters call you さん instead of くん (563:1076-1080, and their copy in `PRELOAD/MAIL0.PAC`; Nexxus's choice, 2026-12-13); the rest of the text already calls you さん or 氏 ([`LMASTER_MOD.md`](LMASTER_MOD.md#owner-pronouns)). Built 2026-12-13; not yet seen in the game |
| `team-stats` | ported (2026-12-19): the same code, but the page's window is 4 bytes smaller (`0x3cc`), so its title, competition and league fields sit 4 lower; slot 20 of the page tables is placed from the close slot (`0x1cab9c`), since its 0 has no bytes to find. The six messages are written in Japanese in slot 0 (Claude's, unchecked), the labels 61 to 64 copied from 1001:0 to 3 ([`LMASTER_MOD.md`](LMASTER_MOD.md#team-stats)) |
| `player-popularity` | the same code and offsets, at other addresses; the row's name is Claude's Japanese, unchecked. Built 2026-12-24; not yet seen in the game ([`LMASTER_MOD.md`](LMASTER_MOD.md#player-popularity)) |
| `cut-scenes` | ported (2026-12-19): the same hooks at other offsets, but check type 104's per-player test is a loop there, so its two hooks (`SIMPRG.REL 0x13fe18`, `0x13fde8`) are found by their words; three Japanese lines new or completed, and a typo fixed ([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)) |
| the rest | the same bytes, at other addresses |

Every patched spot's surrounding code (8 words either side, immediates
and jump targets ignored) agrees between the builds in at least 12 of 17
words, and the four below 14 are in `pwkUnkei_GetExpectSeat`, whose
registers differ, and the merchandise table. A PAL disc patched with the
same switches is byte for byte as before. No Japanese disc built with
the other switches has been run in the game yet.

The four editions build on the Redump image (2026-12-11, classic, full
and max with `--copies --dat DAT_JP`), each without an error and with
every switch they hold, `modern-font` and `nexxus-sponsors` included:

| Edition | Writes | Executable's PCSX2 CRC |
|---|---|---|
| lite | 3,084 | `7D5DFE9E` |
| classic | 9,620 | `F9607D30` |
| full | 13,136 (10 files moved to the end of `DATA.ISO`) | `278696F3` |
| max | 14,253 (10 files moved) | `70C6B5A9` |

The disc's UDF file system names the archive `Data.cvm` (PAL: `DATA.CVM`),
so a patch that has to move files (a bigger `MES.PAC`) finds its UDF entry
by the name in any case.

## The third tier on the Japanese disc

`--mod third-tier` (the third tier, [`CLUB_LIMITS.md`](CLUB_LIMITS.md),
[`UID_LIMITS.md`](UID_LIMITS.md)) is 93 patched places in five files,
six data files and some text. It builds for the Japanese disc since
2026-11-12, and its rules text since 2026-11-21 (below). **Empirical**: all 93
places plan there (each checks that the bytes it finds are the ones it
expects), PAL's 93 jobs are byte for byte what they were, and a disc
built with `--mod third-tier --copies --dat DAT_JP` writes 198 times
(`mod-saves` comes with it: `BISLPM-66316-F` and `-V`). **Tested in
PCSX2** (Nexxus's report, 2026-11-12): the disc boots, a new career
starts, and the game reaches the tutorial's playoffs, whose teams are
the same as on the PAL disc. In a German career the 2nd division
starts with 18 clubs, as on the PAL disc (the retail 20 less two sent
down to the hidden tier): the first game day's results (August 2006,
week 1, with a screenshot) are 9 matches, and Siegen is not among
them, nor is Offenbach. Saving and loading the career works. A
season through the third tier is not checked yet.

| Part | On PAL | On the Japanese disc |
|---|---|---|
| Code segment: a second program header and a cave in the executable for new code | 2 places, 34 bytes (`SLES_541.51` `0x2c`, `0x54`; the cave's file offset `0x46a350`) | the cave's file offset is `0x465fd0` (the first segment ends at `0x465f5c`, PAL `0x46a2dc`; the cave sits 0x74 after it in both); `e_phnum` and the second header are at the same header offsets; the 0x400 bytes there are zero |
| Bigger save: block 2 (+18 records) and block 5 (+7), the serializers' loops and two wrappers | 7 places, 672 bytes (3 in the executable, 4 in `SAVEPRG.REL`) | the size table is at `0x52f838` (PAL `0x533ac8`) and only block 1 differs (76,256 against 76,272; the table's entries are the block sizes plus 8), so blocks 2 and 5 grow to the same sizes. The six `SAVEPRG.REL` sites map with identical bytes (`0x29460`, `0x1b7b4`, `0x29750`, `0x1ba48`, and the dispatchers' return points `0x2b914`, `0x2b94c`); the wrappers' jump from the return address to the serializer differs for the write one (`-0xfefc`, PAL `-0xff54`), and `_plBits_BitRead` and `BitWrite` are at `0x20caa0` and `0x20ca60` |
| Past records for competitions 49–55 | 1 place, 92 bytes (`pwkRec_GetCompePastRecord`) | the function is PAL's but for two `jal` targets; the rewrite inlines `plPwork_GetPwork`, whose global is `lui 0x39 / lw -0x36b8` there (PAL `0x9a8`). Block 5's own layout is the same |
| Clubs 442–459 as full clubs | 41 places (31 executable, 7 `SIMPRG.REL`, 3 `YRSTPRG.REL`) | every one is the word PAL has (same opcode, registers and old immediate) at the same place in the same function; 37 map by `gamever.py`, and the four it can't place (`CMakeDataBase::MakeDB`, PAL `0x2230e0`, two of the four player-candidate loops, `0x2609d0` and `0x260b58`, and `YRSTPRG.REL 0x17014`) are the same word's next occurrence in the Japanese function of the same name, which holds as many of them as PAL's (`Port.expect`) |
| The lists sized for 441 clubs | 30 places, 2,060 bytes (7 executable, 23 `SIMPRG.REL`) | the five relayed functions differ from PAL's in `jal` targets and data addresses only, so every stack offset, frame size and shift of the relay holds; the other places are immediates as for the clubs |
| The tiers' seasons (competitions 50–55) | 6 places, 388 bytes in the executable | the cave's code and `ScheCallback_ProcPromotion`'s rewrite use this build's addresses (`CaveBuild.addr`: `pwkRec_ShiftCompeConventionRecord` `0x253f08`, `pwkLg_GetMyNati` `0x246818`, the competition table `0x5166b4`, and the three jump points in `calcCompetetionFinish`) |
| Game over after one season | 6 words in `SIMPRG.REL` | the same words |
| Data | `OTEAMMEMBER.TBB` (the 18 squads) and five schedule and rules files | the schedule files, `INITTEAMDATA` and `CLUBRESULT` are byte for byte PAL's, and the builders write the same bytes from them; `REGULATION.TBB` differs from PAL's by one byte (`0xec0`); `OTEAMMEMBER.TBB` has other squads, but the 18 new ones come from the tutorial's players (ids from 25,591), whose age and shirt are the same in both player databases |
| Text | the rules messages in five languages | **not done**: the Japanese text keeps its rules messages (the Game Over help, the second division's rules, the news), which state the retail rules. `patch_disc.py` leaves slot 0 alone and notes it |

`patch_disc.py`'s `CaveBuild` holds what differs between the builds for
the code segment, the save wrappers, the past records and the tiers'
seasons (the cave's file offset, the bit routines, the serializers'
offsets, the pwork global, and `addr`, which translates an executable
address with `gamever.py`).

**The rules text** (2026-11-21, Nexxus's choice of 2026-11-19: write it in
Japanese). `tier_text_edits_jp` makes the same edits in slot 0 as
`tier_text_edits` makes in the five European languages (categories 487,
30001, 30003, 832 and 35680, and the owner's farewell 487:902): the club
and match counts of each second division, its last-place rule, the
relegation sections and sentences, the warning, and every place that said
"two years in a row". It also adds the tiers' Match descriptions
(30001:150–155) from the second divisions' Japanese rules, with
`tier_rules_text`'s own lines for the structure and promotion. Claude wrote the lines from the retail Japanese of
the same messages, and **they are in need of a checker**: no one on the
project reads Japanese, so their grammar, tone and fit are unchecked
(the lines to read are in [`TESTING.md`](../TESTING.md#the-third-tiers-rules-text-in-japanese-in-need-of-a-checker)).
They ship as they are until someone reports a mistake (Nexxus's choice, 2026-12-03).
**Empirical**: a disc built with `--mod third-tier,real-names --copies
--dat DAT_JP` holds each edited message as built, nothing outgrows its
slot, a second run changes nothing, and `PRELOAD/NEWS*.PAC` carries
832's copies. The build prints a note saying the text needs a checker.

## The editors on the Japanese release

Both editors take the Japanese release since 2026-11-21 (the mod editor:
`python SRC/editor.py open <mod folder> --dat DAT_JP --iso ISO_JP`; the save
editor: a `BISLPM-66316-` folder, [`USAGE.md`](../USAGE.md#the-mod-editor)).
What differs there:

- **The player database.** `FC_EURO_PWK_CALLBACK::PwkCallbackCommand_BpDataReadFile`
  loads `pbdata_jp.pac` when `Localize_GetLanguage` returns 0 (Japanese) and
  `pbdata_eu.pac` otherwise (**confirmed** in both executables: the loader
  at SLES `0x1101c8`, SLPM `0x110090`, indexes a two-name table with the
  language), so the People tab edits `PBDATA_JP.PAC` and the save editor
  names players from it. The Japanese disc's `PBDATA_EU.PAC` has other
  contents (romanised names) and is not what its game reads.
- **The names** come from message slot 0 (slots 1 to 6 are placeholders), for
  both editors.
- **The executable** is `SLPM_663.16`: edits go to `mod/disc/SLPM_663.16`,
  which `patch_disc.py` takes as `disc:SLPM_663.16`.
- **No free agents.** The Japanese `PLRESOURCESIM.PAC` has no free-agent list
  (PAL added it), so that tab only says so.
- **The Text tab** opens on message slot 0 (Japanese), where PAL's opens
  on slot 1 (English); the other slots are placeholders.
- **Build disc** looks for the Japanese Redump image (redump.info disc 30266,
  `extract_disc.REDUMP[1]`) and passes `--dat DAT_JP`.

**Tested through the widgets** (2026-11-21, off-screen): all 24 tabs open on
`DAT_JP`/`ISO_JP` without an error; a player edit on the People tab saves
`PBDATA_JP.PAC` and a PR event edit saves `disc/SLPM_663.16`, and the
command each logs (`pbdata.py set`, `clubevent.py set`) gives the same bytes;
a disc built from that folder holds the edited executable; the save editor
opens, edits and saves a Japanese-layout save, with a PAL one opened in the
same window. On 2026-11-29 it opened, edited and saved two saves the
Japanese game wrote, a retail `BISLPM-66316-G000` and a third-tier
`-F000` (below), and each logged command gave the same bytes.

**Every tab, 2026-12-01** (through the widgets, with the window never
shown): one edit in each of the 22 tabs with something to edit on the
Japanese data, saved, and the command each logs run again: every one
gave the same bytes as the editor's save. The files: `PBDATA_JP.PAC`
(People), `PLRESOURCESIM.PAC` (Clubs, Overseas bases, and Player links:
a member removed from a player affiliation and a good combination's
level changed), `TEAM_INIT_DATA.TBB` (New club), Season's size change
(France's first division to 21 clubs: the nine schedule, result,
regulation and team-data files `leaguesize.py build` writes),
`SCHEDULE_LIST.TBB` (National calendar), `INITNATIDATA.TBB` (Nations &
stadiums), `BUILD_STADIUM.TBB` (Stadiums), `REGULATION.TBB`,
`CLUB_RANK_SYSTEM.TBB`, `TRAINING_LIST.TBB`, `CAMP_LIST.TBB`,
`TOUR_LIST.TBB`, `PLRESOURCECOMMON.PAC` (Facilities), `SLPM_663.16` (PR
events), `TACTICS_FORMATION_SET.TBB`, `UNIFORM_LIST.TBB` (Kits),
`EDIT_EMBLEM.TBB` (Crests), `EDIT_PLAYER.TBB` (Player editor),
`MES.PAC` (Text: half-width kana and kanji typed into a slot 0 message)
and `PSCCOMMON.PAC` (Comments). The writers' rules hold on the Japanese
tables, including the ones that differ from PAL's (`CAMP_LIST.TBB`,
`TRAINING_LIST.TBB`, `PLRESOURCESIM.PAC`, the player database with its
values past PAL's limits): a field outside its range on the disc stays
as it is, and only the edited field is checked. **Not checked:** an
edited Japanese save, and a disc built from these edits, in the game
([`TESTING.md`](../TESTING.md#the-japanese-release)).

## Confirmed from the game code

| Address (SLPM_663.16) | Symbol | Compared with PAL |
|---|---|---|
| SIMPRG.REL `0x17010c` | `Msg::SearchGlobalVarHeader` | 0x1b8 global variables (PAL 0x370) |
| `0x202538`, `0x202548` | `MSG_UTIL::CMsgWildCard::getString` | 0x85 converters of 12 bytes `{u32, u32 function, u32 id}` (PAL: 0x10a of 16 bytes, with an argument word) |
| `0x217618` | `plPinfo_KegaRecoverDaysChno` | identical to PAL: the injury messages "two months" and "nine months" are unreachable in both builds (see [`INJURIES.md`](INJURIES.md)) |
| `0x52e998`, `0x52ea68` | injury tables | identical to PAL, kind 6's 1600 included |
| `0x271ca8`, `0x271d5c` | `pwkUnkei_GetClubStatus`, `pwkUnkei_Init` | the club status the season tickets and the rental office read (PAL `0x271bb8` calls `pwkTeam_Status`) is pwkUnkei's work `+0x16` here, which `pwkUnkei_Init` sets to 1,000 and then 7,000; `pwkTeam_Status` has 13 calls, not 14, so [`world-standing`](LMASTER_MOD.md#world-standing) gates 13. Other writers of `+0x16` are not traced |
| `0x110090`, `0x110c18` | the player database loader and its callback (PAL `0x1101c8`, `0x110d50`) | the same code: `Localize_GetLanguage` 0 picks the first name of the table at `0x3594b0` (`pbdata_jp.pac`), any other language the second (`pbdata_eu.pac`) |

The save block sizes differ in block 1 (76,248 bytes against PAL's
76,264), so the layout CRC is `0x16da` (PAL `0xa225`), and the header's
version is `0x68` (PAL `0x69`). Saves of one build can't be loaded by the
other. The layout is PAL's, less the end of block 1 and with a narrower
wristband and gloves ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-japanese-release)).
A disc with `--mod third-tier` has the bigger save, layout CRC `0xd85e`
(**empirical**: the header of a career saved on such a disc, Nexxus's
`BISLPM-66316-F000`, 649,936 bytes). `save.py` reads it as on PAL
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-bigger-save---mod-third-tier)); the
code segment's wrappers call this build's `_plBits_BitRead` and
`BitWrite`, so the interpreter takes those two addresses from
`gamever.py`. That save decodes and re-encodes byte for byte.

**The edit player.** The Japanese release has its own player editor in
the game and doesn't import players from Virtua Pro Football (or World
Football Climax); the PAL release has no such editor and imports
instead (Nexxus's report, 2026-11-01). The Japanese `SAVEPRG.REL`
still holds the import's conversion code (`0x3db60`,
[`PMPLAYER_FORMAT.md`](PMPLAYER_FORMAT.md#who-reads-it)), so
`--mod vpf-styles` and `vpf-positions` change nothing a Japanese player
sees. Its year start offers the editor straight after
`Pwk.CheckPlayerEdit`, where PAL's runs the CheckActionPlayerData
module first ([`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation)).

## Differences in the data (empirical)

| What | Japanese | PAL |
|---|---|---|
| Disc root | `HDD/` (install to the PS2 hard disk), `DRIVERS/` adds `ATAD`, `DEV9`, `HDD`, `PFS` | none |
| Commentary | `AUDIO/BC_JPN.AFS` only: 65,501 unnamed clips, 23.4 hours, its entry count sign-extended from 16 bits ([`AUDIO_DIR.md`](AUDIO_DIR.md#afs)) | five `BC_*.AFS` of 12,899 named clips, and six short `BC_*2.AFS` archives (`BC_ENG2`, `BC_FRA2`, `BC_GER2`, `BC_ITA2`, `BC_SPA2`, `BC_JPN2T`) of 6 clips each |
| `DAT/` | 2,029 files | 2,229: the extra 200 are per-language copies in `CSE/`, `GAME/`, `PRELOAD/` and `STADIUM/` |
| `MES.PAC` | 3,647 files. Slots 1–6 hold placeholders (`test`); 45 records of `0_0.mbb` (the salesman) are filler bytes, not text. In category 950 (the sponsors' descriptions) the French, German, Italian and Spanish files say `dummy` in all 200 messages, and the English is an earlier draft whose operation sentences include six endings PAL's English does not have (`sponsoreras.py info DAT_JP ISO_JP/DLL/SIMPRG.REL`) | 3,738 files, all languages translated |
| `PARAM/` | the same 33 files. 24 are byte for byte PAL's (among them `TEAM_INIT_DATA.TBB`, `INITNATIDATA.TBB`, `STADIUM_DATA.TBB`, `MAPTEAM_LIST.TBB`, `PLRRSRC_INITTEAMDATA.TBB`, `CLUBRESULT.TBB`, `SCHEDULE_LIST.TBB` and the three `SCHEDULE_*` packs with their `.HED`). Nine differ: `CAMP_LIST.TBB`, `OTEAMMEMBER.TBB`, `PBDATA_EU.PAC`, `PBDATA_JP.PAC`, `PLRESOURCECOMMON.PAC`, `PLRESOURCESIM.PAC`, `REGULATION.TBB`, `TRAINING_LIST.TBB` and `UNIFORM_NAME2.BIN`. `OTEAMMEMBER.TBB` has the same size (175,648 bytes) and other squads; `REGULATION.TBB` differs in one byte (`0xec0`: UID 31's win bonus is 0, PAL 60); `TRAINING_LIST.TBB` differs in one column ([`TRAINING_FORMAT.md`](TRAINING_FORMAT.md#japanese-release)) | 33 files |
| `GAME/` | 80 files, with no `FNAME<lang>`, `.TBL`, `ROUTEBOX` or `VBOX` files. `BCFNAME.DAT` and `.TOC` are byte for byte PAL's and name the 65,501 entries of `BC_JPN.AFS`. `AI_PARAM.BIN` and `GAMEDATA.BIN` are byte for byte PAL's (**empirical**, `cmp` of `DAT/GAME` and `DAT_JP/GAME`) | 156 files, with the `FNAME<lang>` name lists and the `.TBL`, `ROUTEBOX` and `VBOX` files |
| `GAME/SOUNDDAT.PAC` | 2 commentary slots of 0x51000 bytes (Japanese, two crowd tables), no BCV index; 33 clip tables from 0xa2000 | 12 slots of 0x1d800, 36 clip tables from 0x162000 |
| Sound tables in the executable | `sounddat.py music ISO_JP/SLPM_663.16 DAT_JP/SOUND` prints the same 24 bank records and 63 music records as PAL; only the table addresses differ: bank table `0x35969c`, music table `0x514a58` | `0x35cb54` and `0x5190d8` |
| `PARAM/PLRESOURCESIM.PAC` | 15 entries: no free-agent list. Entry 0's climate, weather and chance tables hold 44, 49 and 27 whole records | 16 entries; 64 records each |
| `PARAM/PBDATA_*.PAC` | both packs hold 3,053,100 bytes of records, with different contents. Values go past PAL's limits: play style above 22, sleeves 0–2, wristband 0–7, gloves 0–5, `gk_cap` 0–2, keeper gloves 0–7, heights from 150 cm. Every `tendency` item has values 5 and 6 (thousands of players each; 233 for press), and goalkeeping has 136 sevens. The match reads 5 or more as 4 (PAL `GAMEPRG.REL 0x143490`, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)). Measured over `DAT_JP/PARAM/PBDATA_EU.PAC` | play style up to 22, sleeves 0, wristband 0–3, gloves 0–3, `gk_cap` 0–1, keeper gloves 0–5, heights from 158 cm; `PBDATA_JP.PAC`'s entry 1 is empty |
| `0SYSTEM/SPONSOR_TEXTURE*.PAC` | 233, 231 and 233 entries | 232 each |
| `CSE/GP_PRACTICEICON.CSP` | the practice icons | 0 bytes; PAL loads the per-language `GP_PRACTICEICON0`–`6.CSP` instead |
| `PRELOAD/` and the load lists | `preload.py info DAT_JP` finds 68 packs (2 not loaded by the code) and 1,134 entries, all identical to their sources. The executable and overlays hold 9 load lists (`preload.py lists ISO_JP`) | 139 packs, 1,749 entries (1,747 identical); 17 load lists |
| Textures | `texmap.py index DAT_JP`: 15,072 textures, 7,507 distinct texture hashes, 7,770 distinct texture and palette pairs; the face pack is 1,141 MB | 15,615, 7,728 and 8,000; 1,127 MB |
| `SEQ/` scripts and the overlays | the same 41 `.SQB` scripts decode and round-trip (12,107 SQT1 cells), with the same command and label counts as PAL except `ROOTYEARSTARTSEQ.SQB` (128 commands, PAL 136). All ten overlays pass `snr2.py info`; the header's load alignment (`+0x28`) is `0x200` in `SAVEPRG.REL` | the same 41 scripts; load alignment `0x80` in every overlay |
| `EVENT/` | `EVENTDATA_TURN.TBB`, `EVSDATABIN_NEWS.BIN` (368 × 192) and `EVSDATABIN_MAIL.BIN` (444 × 112) are byte for byte PAL's. `EVSDATABIN_EVENT.BIN` (382 × 272) has the same size and differs in 12 records: 352 and 353 are inactive stubs (no dialogue, no handler, timing −1; PAL fills them in: handler type 6, dialogue categories 36029 and 36030, a player loaned out and a player back from loan), and the check type (`+0x04`) of records 354–359, 371, 377, 380 and 381 is 2 higher (109–118, PAL 107–116; the stubs hold 107 and 108). The salesman's records (166–190) are identical ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md)) | the same tables |

Where a row doesn't fit a documented layout, it is a `!!` line in a
`jp_` check, kept as the baseline. The commentary is not one (`afs.py`
reads it as documented), and the rows about identical files come from
comparing `DAT/` and `DAT_JP/` with `cmp`.

## Still unknown

- Whether the Japanese game draws the katakana real names well in its
  club name field and lists: no Japanese disc built with `--mod
  real-names` has been run (`TESTING.md`).
- Why entry 0 of `PLRESOURCESIM.PAC` stops partway through its tables in
  the Japanese build, and whether its code reads fewer records.
- Whether the Japanese rules text of the third tier reads right: it is
  Claude's writing, in need of a checker who reads Japanese
  ([the third tier](#the-third-tier-on-the-japanese-disc)).
- Whether the player-database limits come from the Japanese code (new
  play styles, kit options) or are data PAL corrected.
- The sponsor texture counts, how the game opens `BC_JPN.AFS` (its
  count reads as −35 through `ADXF_GetNumFilesFromAfs`), and which clip
  is which with no name table.
