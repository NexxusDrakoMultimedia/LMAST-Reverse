<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# TBB table files (`*.TBB`)

`.TBB` files under `DAT/` hold the game's parameter and lookup tables
(league names, team init data, stadium layouts, uniform colours, event
scripts, ...). There are 60 of them. Each is a small container of one or
more `TBL1` tables; each table is a flat block of fixed-width binary rows.
`SRC/tbb.py` reads and writes them. Ten commentary files in `GAME/`
(`.BCR` and `.BCB`) reuse the same container with other table types
([`GAME_DIR.md`](GAME_DIR.md)); `tbb.py` handles those as well, which
makes 70 files in all.

All values are little-endian. Every file in `DAT/` parses with the layout
below. `python SRC/tbb.py info DAT` lists every table and marks with `!!`
the six whose size isn't a whole number of lines (see
[below](#what-the-container-does-not-tell-you)); nothing else is flagged.

## Confirmed from the game code

The executable's symbols come from its `.sndata` export table
([`SNR2_FORMAT.md`](SNR2_FORMAT.md#calls-from-sles_54151-into-the-overlays));
`python SRC/sles_disasm.py ISO/SLES_541.51 dis TblData` disassembles the
accessors with their names:

| Address    | Symbol                                             | Behaviour |
|---|---|---|
| `0x1fb2b8` | `TbbData::GetTableDataCount(const TBB_FILEHEADER*)` | checks magic `0x31424254` (`TBB1`), returns `hdr+0x08` |
| `0x1fb270` | `TbbData::GetTableDataPtr(const TBB_FILEHEADER*, uint i)` | if `i < hdr+0x08`: `return hdr + ((u32*)(hdr + hdr[+0x04]))[i]` |
| `0x2b9dd0` | `TblData::GetDataHeadPoint(TBB_FILEHEADER*, uint i)` | `tbl = GetTableDataPtr(i); return tbl + tbl[+0x04]` |
| `0x2b9df8` | `TblData::GetDataTableCount(TBB_FILEHEADER*, uint i)` | `tbl[+0x08] / tbl[+0x0C]` (unsigned int division; a line size of 0 would trap with `break 7`) |
| `0x2b9db0` | `TblData::CTblData::GetDataTable1LineSize(uint i)` | `tbl[+0x0C]` |
| `0x21e970` | `Param::plResource_GetDataFromTbl(void*)` | checks magic `0x314C4254` (`TBL1`), returns `tbl + tbl[+0x04]` |

`CTblData` is a thin wrapper holding a `TBB_FILEHEADER*` (`Setup(void*)`
stores it, `Clear()` zeroes it).

## Layout

### `TBB_FILEHEADER` (file offset 0)

| Offset | Type  | Meaning |
|---|---|---|
| `0x00` | char[4] | magic `TBB1` |
| `0x04` | u32   | offset of the table-offset array (always `0x10`) |
| `0x08` | u32   | number of tables *N* |
| `0x0C` | u32   | end of last table's data (unpadded file length). **Not read by the accessors**; `0` in MSGCOMMON, SCHEDULE, EVENTDATA_TURN and DATABASE_FILETABLE. In the SQB scripts it is the file size in 11 of the 15 root scripts, the file size minus 8 in four, and `0` in the four 2004 files ([`SQB_FORMAT.md`](SQB_FORMAT.md#container)); two of those also list the end of the file as an extra table offset, so `tbb.py info` fails on them |
| `0x10` | u32[N] | absolute file offset of each `TBL1` header |

The offset array is zero-padded to a 16-byte boundary.

### `TBL1` table header (at each offset above, 16-byte aligned)

| Offset | Type  | Meaning |
|---|---|---|
| `0x00` | char[4] | magic `TBL1` |
| `0x04` | u32   | offset of row data, relative to this header (always `0x10`) |
| `0x08` | u32   | data size in bytes |
| `0x0C` | u32   | **line size**: bytes per row ("1 line size" in the game's naming) |

Row count = `size / line_size` (integer division, as the game does it).
Row data is followed by zero padding to the next 16-byte boundary, where
the next `TBL1` starts. The file itself is padded to 16 bytes.

### Writing (empirical)

These rules are enough to rebuild every one of the 70 `.TBB`, `.BCR` and
`.BCB` files in `DAT/` byte for byte:

1. The header, then the offset array, zero-padded to 16 bytes.
2. For each table in order: its 16-byte header (data offset `0x10`), its
   data, and zero padding to 16 bytes. Tables are stored in index order,
   with no gaps and no sharing.
3. The header's end field is the unpadded end of the last table's data,
   or `0` in the four files listed above.

The only bytes this doesn't cover are the `0x350`-byte trailers after the
last table in `GAME/ROUTEBOX_EU.BCR` and `ROUTEBOX_KAN.BCR`. Each starts with
its own magic `RBD0` (see [`GAME_DIR.md`](GAME_DIR.md)) and is copied
unchanged. The game code only ever reads the offset array and the table
headers, so it doesn't depend on the padding or the order. The padding is
reproduced anyway so that an unedited file comes out identical.

### Example: `GAME/BACK_MATCH.TBB`

```text
0000: 54424231 10000000 06000000 1f010000   TBB1, arr@0x10, 6 tables, end 0x11f
0010: 30000000 60000000 80000000 a0000000   table offsets...
0020: d0000000 f0000000 00000000 00000000
0030: 54424c31 10000000 18000000 08000000   TBL1, data@+0x10, 24 bytes, 8/line -> 3 rows
0040: 0000 3200 6400 c800 | 9001 2c01 6400 3200 | 0000 3200 c800 6400   (3 rows of 4 x u16)
```

## What the container does *not* tell you

There are no column types or names. Row schemas are baked into the code
that reads each table, so field meanings have to be worked out per file.

The line size is what the game uses for row counting, but it isn't always
the size of the record the consumer actually walks:

| File | Line size | Observed record | Notes |
|---|---|---|---|
| `EVENT/EVENTDATA_TURN.TBB` | 32 | **281** bytes (61,258 = 281 × 218) | packed struct of strings up to char[64] + a u8; unused by the game. See [`EVENTDATA_TURN.md`](EVENTDATA_TURN.md) |
| `0SYSTEM/MSGCOMMON.TBB` t1/t2 | 32 / 24 | 64 / 48 | rows alternate name / 3-letter abbreviation (`ENGLAND`, `ENG`, ...) |
| `PARAM/TEAM_INIT_DATA.TBB` | 4 | 24, 144, 72, 16 ... | tables of u32 fields |
| `PARAM/REGULATION.TBB` | 2 | 120 | u16 fields |
| `STADIUM/AUD_JAM_HI.TBB` | 8 | 10 (110 = 11 × 10) | u16 values, 1024 = 1.0 fixed point; 6 bytes left over at line size 8 |
| `EMBLEM/EDIT_EMBLEM.TBB` t93/101/105 | 12 | 12, one record short by a byte | 143 bytes; see below |

### `EDIT_EMBLEM.TBB` t93, t101 and t105 (empirical)

Six tables on the disc have a size that isn't a whole number of lines,
and `tbb.py info` marks each with `!!`: `EVENTDATA_TURN`'s one table and
`AUD_JAM_HI`'s two (both explained in the table above), and these three.
Each of these is 143 bytes, one byte short of the 144 (12 × 12) that most
of their neighbours hold. The neighbours' 12-byte records start with the
record's own index as a u16 (`00 00`, `01 00`, ... `0b 00`) and end with a
`00` byte.

In all three tables, records 0–3 and 5–11 match that pattern. Record 4 is
11 bytes and has no `04 00` index at the start. In t101 it reads
`8d 00 00 00 2b 00 00 00 50 50 00`. Every record after it therefore sits
one byte earlier than a 12-byte line would expect. That is why `tbb.py
dump` shows `05`, `06`, ... as the *last* byte of each row from row 4 on.
The single byte after the data is the usual `00` alignment padding.

It looks like an authoring slip repeated in three tables that follow
the same pattern, not a different record size. The game counts rows as
`size / line_size` (`GetDataTableCount`), so it sees 11 rows and never
reaches record 11. The reader is
`EDIT::CEmblemData::GetSampleLayerAcceData` (`DLL/SIMPRG.REL 0x104180`),
and it walks the rows 12 bytes at a time, so **confirmed**: records 4–10
come out misaligned, with wrong keys, and lookups for them find nothing.
These are the layer tables of samples 20, 22 and 23 (see
[`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-layer-tables-12143), which also
shows the slip is a lost key plus a stray byte, and the
`crest-layers` switch that mends it). `tbb.py info`
keeps reporting all three as `!!` because the data really doesn't fit the
line size.

For single-type tables the line size is usually the element size, and
for string tables the string width. It is *not* reliably the widest
member of a mixed struct: EVENTDATA_TURN has a char[64] field under a
line size of 32. Treat it as an exporter hint, not a schema. The
`PXPlusPutXlsFuncTbl` symbol hints these were exported from Excel sheets
by an in-house tool.

## Files that load them

Filenames appear (lower/mixed case) in the overlay that uses them, e.g.
`DLL/SIMPRG.REL` (`Regulation.tbb`, `Training_list.tbb`, `ClubResult.tbb`,
...), `DLL/GAMEPRG.REL` (`build_stadium.tbb`, `aud_jam_hi.tbb`, ...),
`DLL/CEDITPRG.REL` (`edit_emblem.tbb`, `team_init_data.tbb`, ...),
`DLL/YRSTPRG.REL` (`edit_player.tbb`). Cross-referencing those strings to
their loaders is the way to recover per-table schemas.

## Editing

```bash
python SRC/tbb.py extract DAT/PARAM/REGULATION.TBB out/   # raw table blobs
python SRC/tbb.py replace DAT/PARAM/REGULATION.TBB 0 out/REGULATION_000_L2.bin new.TBB
```

`replace` puts an edited table blob (from `extract`) back. The blob may
change length: later tables move along, and the end field is recomputed
unless it was `0`. The line size is kept, and a warning is printed if the
new length isn't a whole number of lines. The game divides the size by
the line size, so any extra bytes are ignored.

The writers for single files (`regulation.py`, `training.py`,
`teaminit.py`, `initteam.py` and the others that import `tbb.py`) edit
fields inside a table and are documented with their files.

## Still unknown

The container is fully known. What each table's columns mean is in the
doc of the file that holds it ([`PARAM_DIR.md`](PARAM_DIR.md) and the
folder docs).

## Checking the claims

```bash
python SRC/tbb.py info DAT                          # list every table in every file
python SRC/tbb.py dump DAT/GAME/BACK_MATCH.TBB 0     # hex + ASCII per row
python SRC/tbb.py roundtrip DAT                     # rebuild every file; !! if any byte differs
python SRC/sles_disasm.py ISO/SLES_541.51 dis TblData   # the accessors
```
