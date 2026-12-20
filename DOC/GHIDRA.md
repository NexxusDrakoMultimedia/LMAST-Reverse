<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Reading the game code in Ghidra

Ghidra, with the Emotion Engine extension, is how this project reads and
decompiles the game's code. The Python disassemblers (`sles_disasm.py
dis`, `snr2.py dis`) use Capstone, which has no R5900 mode, so `lq`/`sq`,
the MMI set and the VU0 macro-mode instructions come out wrong, and
Capstone cannot decompile. Ghidra reads those instructions, follows a
function's data flow, and can load the executable and an overlay into one
program, as the game holds them in memory.

No tool runs Ghidra and the repo holds no Ghidra install path: the tools
write the images and name tables Ghidra imports (`sles_disasm.py ghidra`,
`snr2.py ghidra`), and the scripts in `SRC/ghidra/` apply them and
decompile. How the images are built and linked is in
[`SNR2_FORMAT.md`](SNR2_FORMAT.md#reading-an-overlay-in-ghidra); this
doc is the guide to setting Ghidra up and using it.

## What to install

| What | Version | Where from |
|---|---|---|
| Ghidra | 12.2 | [github.com/NationalSecurityAgency/ghidra/releases](https://github.com/NationalSecurityAgency/ghidra/releases) |
| A Java Development Kit | 25 or later (Ghidra 12.2's `application.java.min` is 25) | any OpenJDK build, such as [Eclipse Temurin](https://adoptium.net/) |
| ghidra-emotionengine-reloaded | 2.1.39, the build for Ghidra 12.2 | [github.com/chaoticgd/ghidra-emotionengine-reloaded/releases](https://github.com/chaoticgd/ghidra-emotionengine-reloaded/releases) |

Ghidra 12.2 with ghidra-emotionengine-reloaded 2.1.39 is the pair every
result in these docs comes from. The extension is built for one Ghidra
version at a time (2.1.39's changelog: "Added support for Ghidra
12.2"), so take the release that names your Ghidra version.

1. Unzip Ghidra anywhere outside the repo. Run `ghidraRun`
   (`ghidraRun.bat` on Windows) once; it asks for the JDK if it can't
   find one.
2. In Ghidra's project window, **File > Install Extensions**, then the
   green **+**, and pick the extension's zip (don't unzip it). Restart
   Ghidra when it asks.
3. Check the language is there: in **File > Import File**, the
   language picker should list `r5900:LE:32:default`.

For headless runs (the commands below), `analyzeHeadless`
(`analyzeHeadless.bat` on Windows) is in Ghidra's `support` folder: put
that folder on your PATH, or type its full path.

## Making a project

Keep every Ghidra project **outside the repo**: it holds the game's code,
which never goes into git. The images the tools write are game code too,
so write them outside the repo or into an ignored path such as `.cache/`.

### The executable and an overlay in one program (recommended)

The executable is imported with Ghidra's own ELF loader, and the overlay
is added as a memory block at the address the game loads it to, linked
the way the game links it. The overlay's calls then land on the
executable's named functions, and the decompiler follows them. PAL, with
`GAMEPRG.REL`, the match code:

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 ghidra <out>
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL <out> --sles ISO/SLES_541.51 --base c75000
analyzeHeadless <project dir> <project> -import ISO/SLES_541.51 \
    -processor r5900:LE:32:default -scriptPath SRC/ghidra \
    -preScript ApplySnr2.java <out>/SLES_541.51.tsv \
    -preScript AddOverlay.java <out>/GAMEPRG.img 0xc75000 <out>/GAMEPRG.tsv
```

The Japanese release is the same with `ISO_JP/SLPM_663.16` and
`ISO_JP/DLL/GAMEPRG.REL` (its `.tsv` is `SLPM_663.16.tsv`).

The analysis takes about four minutes for `GAMEPRG.REL`. `0xc75000` is
where `SIMPRG.REL` and `GAMEPRG.REL` were seen loaded in PCSX2; for the
other overlays any base that clears the executable reads the same
([`SNR2_FORMAT.md`](SNR2_FORMAT.md#the-executable-and-an-overlay-in-one-program)).
To read another overlay, import the executable again into a second
program and add that overlay to it.

### One overlay alone

Quicker to set up, but a call into the executable stops at a stub named
for the import, so the decompiler can't see the code behind it:

```bash
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL <out> --sles ISO/SLES_541.51
analyzeHeadless <project dir> <project> -import <out>/GAMEPRG.img \
    -loader BinaryLoader -loader-baseAddr 0x0 -processor r5900:LE:32:default \
    -scriptPath SRC/ghidra -preScript ApplySnr2.java <out>/GAMEPRG.tsv
```

Leave out `-noanalysis` on the import, so Ghidra analyses after the
scripts have named and created the functions they know.

## Reading a function

**Addresses.** The docs give an overlay's addresses as offsets in its
file (`GAMEPRG.REL 0x43fa0`), as `snr2.py dis` prints them. In the
combined program the overlay sits at `0xc75000`, so add `0xc75000`
(`0x43fa0` is `0xcb8fa0`); the executable's addresses are the same in
both. Ghidra's default names (`FUN_00cb8fa0`) are its addresses, so they
change with the base: cite the address, never the `FUN_` name.

**In the GUI.** Open the project, double-click the program to open the
Code Browser, press **G** and type the address. The **Decompile** window
shows the function as C. Right-click a field or a function to rename it
or follow its references.

**Headless.** Two post-scripts decompile into a text file without
opening the GUI, and change nothing with `-readOnly` (close the project
in the GUI first: Ghidra locks an open project):

| Script | Decompiles |
|---|---|
| `Decomp.java <out.c> <address> ...` | the functions that hold each address |
| `DecompRange.java <out.c> <start> <end>` | every function whose entry lies in the range, with a count at the end: grep it for a field, as `+ 0x44)` |

```bash
analyzeHeadless <project dir> <project> -process SLES_541.51 -noanalysis -readOnly \
    -scriptPath SRC/ghidra -postScript Decomp.java <out.c> 0xcb8fa0 0xcaa3e0
analyzeHeadless <project dir> <project> -process SLES_541.51 -noanalysis -readOnly \
    -scriptPath SRC/ghidra -postScript DecompRange.java <out.c> 0xd32000 0xd3f000
```

The second decompiles a whole region in one run (288 functions for the
combination code,
[`BPB_FORMAT.md`](BPB_FORMAT.md#how-a-team-uses-the-combinations)).
When you grep its output for a field, search for the array form too:
Ghidra writes a field of a pointer it types as `int *` as an index in
words, so `+0x44` can appear as `param_2[0x11]`.

On Windows, `analyzeHeadless.bat` splits `-scriptPath` at a `;`, so
give it one folder: put a script of your own next to the ones in
`SRC/ghidra/` (or copy them beside yours; `AddOverlay.java` needs
`ApplySnr2.java` in the same folder).

## Recording what Ghidra shows

- A finding read from the decompiler is **inferred**, and the doc says
  it came from Ghidra, until another source backs it: the disassembly
  of the same words, the data over the full disc, a save state, or a
  test in PCSX2. Then it is **confirmed** or **empirical** as usual
  (AGENTS.md's documentation conventions).
- Cite the overlay offset or executable address, and give a `python
  SRC/snr2.py dis` or `sles_disasm.py dis` command for it in the doc's
  "Checking the claims", so a reader without Ghidra can see the words.
- Name a field by what it does in the game once that is shown, not by
  Ghidra's type guesses (`undefined4`, `param_1`).

## Ghidra and `snr2.py`

Ghidra is for reading the code; `snr2.py` stays. It is the overlay
parser that `gamever.py`, `patch_disc.py`, `save.py` and other tools use
to find symbols and relocations when they build or patch, which Ghidra,
a Java program, can't do for a standard-library Python tool. It also
writes the images above. Only `snr2.py dis` (and `xref`) are to be
retired, once Ghidra covers what `gamever.py` needs from them (Nexxus's
choice, 2026-12-19; the task is in
[`TODO.md`](../TODO.md#the-end-point)). Until then the docs keep their
`dis` commands, since `doclint.py` checks every address they cite.

## Still unknown

- Where the overlays other than `SIMPRG.REL` and `GAMEPRG.REL` load in
  the game, and where any overlay loads on the Japanese release; the
  combined program uses `0xc75000` as a convention for them
  ([`RAM_MAP.md`](RAM_MAP.md#still-unknown)).
- The executable's 323 calls and references into overlay code stay
  unlinked in the combined program (`sles_disasm.py relocs`), and an
  overlay's local functions that are not vtable methods keep Ghidra's
  default names; both are candidates in the `snr2.py dis` task.

## Checking the claims

The exports print what they wrote: the names applied and the relocations
linked. `regress.py` checks both outputs (`sles_ghidra`,
`snr2_ghidra_gameprg`, `snr2_ghidra_gameprg_linked`).

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 ghidra .cache/ghidra
python SRC/snr2.py ghidra ISO/DLL/GAMEPRG.REL .cache/ghidra --sles ISO/SLES_541.51 --base c75000
python SRC/regress.py run sles_ghidra snr2_ghidra
```
