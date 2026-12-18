<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The credits roll (`credits.py`)

After an ending, which you reach by winning the 1st Division or the
Champions League (Nexxus's report, 2026-12-08), the game scrolls its
staff credits up the screen. The lines are message category 493 of
`MESSAGE/MES.PAC`, read in id order by the roll task in `SIMPRG.REL`.
`credits.py` reads the roll and works out the lines the LMASTER Mod's
`credits` switch adds after it ([`LMASTER_MOD.md`](LMASTER_MOD.md#credits));
`patch_disc.py` writes them through `mbb.py`
([`MBB_FORMAT.md`](MBB_FORMAT.md)).

## Layout

One message is one line of the roll.

| Item | Value | Status |
|---|---|---|
| Category | 493 in `MES.PAC` | **confirmed** (the roll's text, read by the task below) |
| Lines per language | 500 (ids 0 to 499) in every language's file | **empirical**, every language of both releases |
| End of the roll | the line `END`: id 391 in the European languages (1 to 6), id 281 in the Japanese release's slot 0 | **confirmed** marker; ids **empirical** |
| After `END` | 108 lines of `SPACE` in every language (ids 392 to 499 in Europe, 282 to 389 of the Japanese release's 390 lines) | **empirical** |
| Empty line | the line `SPACE` | **confirmed** |
| Pause | the line `PAUSE` | **confirmed** marker; no retail line uses it, and what it does is not traced |
| Heading | starts at the left, as "Chief Producer" | **empirical** |
| Name | indented four spaces | **empirical** |
| Between sections | two `SPACE` lines | **empirical** |
| Longest line | 30 characters with its indent ("Director of European Marketing") | **empirical** |
| Language | English in every European language: the French, German, Italian and Spanish files hold the English file's 500 lines unchanged, headings ("Special Thanks") included; slot 6 differs in one name (id 355) | **empirical** |

No retail line holds a control byte or a tag: the roll is plain text in
the language's character set (cp850 in Europe, cp932 in Japan; see
[`MBB_FORMAT.md`](MBB_FORMAT.md)). The PAL release's slot 0 holds
Japanese text the PAL game never shows (its roll has its `END` at 281,
like the Japanese release's).

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0xab718` | `WP::CScrollPlate_Task` (constructor, exported) | the roll task; it keeps 40 line entries on screen |
| `SIMPRG.REL 0xab9b0` | the task's update | compares each new line with `"PAUSE"`, `"END"` and `"SPACE"` |
| `SIMPRG.REL 0x226218` | – | the string `"PAUSE"` |
| `SIMPRG.REL 0x226220` | – | the string `"END"` |
| `SIMPRG.REL 0x226228` | – | the string `"SPACE"` |

`SIMPRG.REL` calls the constructor at `0x1f9d4` and `0x1faf8`.
`TESTPRG.REL` imports it too: the launcher's CSE TEST (module 74)
has a state that starts the roll with category 493 at
`TESTPRG.REL 0x1a40`, which retail never reaches. With `--mod
launcher`, Decide at CSE TEST's NOW LOADING opens the roll
([`SQB_FORMAT.md`](SQB_FORMAT.md#the-developer-launcher)). Both
pass category 493 (`0x1ed`), so the test shows the same lines. The
last argument is how many times the roll plays: 1 after an ending
(`SIMPRG.REL 0x1f9d8`, `0x1faf4`), -1 in CSE TEST, which repeats it
until Decide.

## Editing

```bash
python SRC/credits.py info DAT
python SRC/credits.py info DAT --contributors CONTRIBUTORS.md --sponsors SPONSORS.md
```

`info` prints, for each language, where the roll ends and the lines the
switch would add, with `!!` on any problem. The lines come from two
files in the repository root:

- `CONTRIBUTORS.md`: every `## ` section whose table lists people (its
  first column headed Name or Contributor) becomes a heading, with the
  first bold name of each row under it.
- `SPONSORS.md`: two lists, one `- <name>` line each. The names under
  its `## LMASTers` heading (the holders of the LMAST/SFCC Discord's
  LMASTer role, Nexxus's choice, 2026-12-19) go under the heading
  "LMASTers"; those under `## Ko-fi supporters` go under "Ko-fi
  Supporters". A list that is empty leaves its heading out, and the
  file may be missing.

The headings stay English in every language: they translate only in
a language whose roll translates the other credits, and the retail
roll is English in all five (Nexxus's choice, 2026-12-11).

The block is two `SPACE` lines, "LMAST Reverse", the sections (each
after a `SPACE`), "LMASTER Special Thanks" with the LMAST/SFCC Discord
(a fixed section in `credits.py`, Nexxus's wording, 2026-12-08: the
Discord is a bullet in `CONTRIBUTORS.md`, and its full name there is
too long for a line), a `SPACE` line and the LMASTers, two `SPACE`
lines and the supporters, then `END`. It
replaces the retail `END` and the spare lines after it, so the retail
credits are left as they are, and so is the file's length: `MES.PAC`
stays 19,109,488 bytes and no other message moves. Running it on a
file that already has the block finds the block and writes nothing new.

The tool refuses:

- a line longer than 30 characters with its indent;
- a name with a character the language's code page lacks ("Łukasz"
  fails in cp850; "Jürgen" passes);
- a name that is a marker (`SPACE`, `END`, `PAUSE`);
- a block that doesn't fit the 108 spare lines. With today's
  contributors and the eight LMASTers (a 36-line block with one
  supporter, of the 109 lines from the retail `END` on) that leaves
  room for 74 supporters.

The PAL release gets the block in languages 1 to 6; the Japanese
release in slot 0. `patch_disc.py` tells the two apart by whether the
file's slot 1 roll has an `END`.

## Tested in PCSX2

The LMASTER credits (Nexxus's report, 2026-12-11, through the
launcher's CSE TEST on an LMASTER max disc): after SEGA's credits,
"LMAST Reverse", the headings and names of `CONTRIBUTORS.md`,
"LMASTER Special Thanks" with the LMAST/SFCC Discord, then "Ko-fi
Supporters" with Hexa Senari scroll past like the retail lines,
none cut off at the right. The roll's end after a real ending is
not yet seen.

## Still unknown

- What `PAUSE` does: the update compares with it, but no retail line
  uses it and its branch is not traced.
- How wide a line can be before it leaves the screen: 30 characters is
  the longest retail line, not a measured limit.
- Whether the roll reads past id 499, and whether a language's file
  could be lengthened to hold more lines.

## Checking the claims

```bash
python SRC/credits.py info DAT
python SRC/credits.py info DAT_JP
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0xab9b0 80 --sles ISO/SLES_541.51
python SRC/snr2.py xref ISO/DLL/SIMPRG.REL 0x226220
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 493 --lang 1
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 493 --lang 2   # the same lines as --lang 1, as are 3, 4 and 5
```
