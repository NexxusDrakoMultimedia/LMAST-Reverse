<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Contributors

The people, tools and communities who have helped LMAST-Reverse. The
copyright notices in each file name the copyright holder; this file
records who did the work and who made it possible.

## Maintainer

| Name | Role | Contact |
|---|---|---|
| **Pyra Drake**, also known as **Nexxus Drako** (Nexxus Drako Multimedia) | project owner and maintainer; directs the research, runs the in-game tests in PCSX2, and reviews every change. The docs call them Nexxus | [NexxusDrakoMultimedia](https://github.com/NexxusDrakoMultimedia) on GitHub |

## Code and documentation

| Contributor | Contribution |
|---|---|
| **Pyra Drake** (Nexxus) | every commit in the repository, the in-game test results recorded in `DOC/` ("Tested in PCSX2", "Nexxus's report"), the choices behind the LMASTER Mod ("Nexxus's choice"), [LMAST Realism](https://github.com/NexxusDrakoMultimedia/LMAST-Realism), and the project's goals and conventions |
| **Claude (Anthropic)** (Claude Opus 5.5 and Claude Sonnet 5.5, with one commit by Claude Sonnet 5) | the reverse engineering, the docs in `DOC/` and the tools in `SRC/`, written under the maintainer's direction; credited with a `Co-Authored-By` line on each commit it helped write |

The README's [Disclaimer](README.md#disclaimer) explains how AI is used
in this project. Every commit is authored by Pyra Drake; the assistants
appear in the `Co-Authored-By` lines. To see the counts for yourself:

```bash
git shortlog -sne
```

```bash
git log --format="%(trailers:key=Co-Authored-By,valueonly)" | sort | uniq -c
```

## Research

| Contributor | Contribution |
|---|---|
| **TW** on the LMAST Discord | first decrypted `DATA.CVM` (with the help of ChatGPT), which opened up the game's data for this project. The original write-up is kept in [`LMAST_DATA_CVM_INFO.md`](DOC/LMAST_DATA_CVM_INFO.md) |
| **Ohayoghurt** on the LMAST Discord | found, with this project's tools, why every Virtua Pro Football player imported into the game can play in goal: the import leaves two position slots at the goalkeeper's id (report on the Discord, 2026-11-01; [`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md#the-record)); asked whether potential and the early growth types make a player grow faster, which led to tracing both (2026-12-04; [`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#potential-and-the-starting-abilities)); suggested why a pass is chased across the pitch, its receiver going for it though no longer the nearest, which the game code confirmed (2026-12-05; [`MATCH_AI.md`](DOC/MATCH_AI.md#who-goes-for-a-pass-in-flight)) |
| **brunchwithbren** | the idea of training position familiarity, and the questions about how a player learns a position that led to tracing it and to the fix for full backs, centre backs and midfielders who learned nothing from matches (2026-12-18; [`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#position-familiarity-the-aptitudes), `--mod match-aptitudes`) |

## Art

| Contributor | Contribution |
|---|---|
| **Andy Kusanagi** | the kits and their reverse engineering for [LMAST Realism](https://github.com/NexxusDrakoMultimedia/LMAST-Realism) (the kits stay in the PCSX2 pack; [`TEXMAP.md`](DOC/TEXMAP.md)) |
| **Maestro** | the club logos for LMAST Realism, whose pictures the `realism` switch puts on the disc |

## Data sources

The levels of `--mod real-levels`
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-levels)) were worked out
from these. The repo holds only the project's own results
(`SRC/reallevels.csv`), none of the sources' tables.

| Source | Used for |
|---|---|
| [Wikidata](https://www.wikidata.org/) (CC0 1.0) | which players are real, their birth dates, positions, and career games and goals |
| [Soccer match event dataset](https://doi.org/10.6084/m9.figshare.c.4415000) by Luca Pappalardo, Paolo Cintia, Alessio Rossi, Emanuele Massucco, Paolo Ferragina, Dino Pedreschi and Fosca Giannotti, with Wyscout ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); "A public data set of spatio-temporal match events in soccer competitions", *Scientific Data* 6:236, 2019) | how players still active in 2017-18 played, and that they were; changed into this project's own ability levels and growth types |
| [International football results](https://github.com/martj42/international_results) by Mart Jürisoo (CC0 1.0) | the ages at which players still scored for their countries |
| [The Fjelstul World Cup Database](https://www.github.com/jfjelstul/worldcup) by Joshua C. Fjelstul, Ph.D. (© 2023 Joshua C. Fjelstul, Ph.D.; [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode)) | the ages at which players still played at a World Cup; changed into this project's own growth types |

## Community

- **The [LMAST/SFCC English Fan Discord](https://discord.gg/7DNrGye9TZ)**,
  the English-speaking community of *Let's Make a Soccer Team!* and the
  *Sakatsuku* (SFCC) series, which this project is made for.

## Third-party software

The project builds on these and includes none of their code, except
where a row says a tool reimplements an algorithm. Each keeps its own
license; a license is named here only where the project's docs or code
state it. The standalone programs `makeexe.py` makes do include Python,
Pillow and Capstone, with their licences in the programs' `licenses/`
folder.

| Project | Used for |
|---|---|
| [Python](https://www.python.org/) | every tool in `SRC/`, standard library only, with `tkinter` for the editors |
| [Pillow](https://python-pillow.org/) | the PNG commands (`svr`, `csp`, `zbf`) and the textures in `ninja.py`'s exports (optional) |
| [Capstone](https://www.capstone-engine.org/) | disassembly in `sles_disasm.py` and `snr2.py` (optional) |
| [PyInstaller](https://pyinstaller.org/) | packing the mod editor, the save editor and the randomizer as programs that need no Python (`makeexe.py`; optional) |
| [PCSX2](https://pcsx2.net/) | running the game for the in-game tests, its memory card images and save states, and its PINE interface for tracing the running game ([`WIDESCREEN.md`](DOC/WIDESCREEN.md)); its texture-replacement naming and hashing, read from its source, which `texmap.py` reproduces ([`TEXMAP.md`](DOC/TEXMAP.md)) |
| [Redump](https://redump.info/) | the checksums of the PAL and Japanese discs (disc [12334](https://redump.info/disc/12334/) and [30266](https://redump.info/disc/30266/)) that `extract_disc.py verify` compares an image with, and the image every patch is made against |
| [xdelta3](https://github.com/jmacd/xdelta) | the patch format of shared mods (VCDIFF, RFC 3284); `vcdiff.py` makes and applies these patches in Python and reads xdelta3's LZMA and DJW compression ([`REBUILD.md`](DOC/REBUILD.md)). Players apply patches with a tool such as Delta Patcher or xdelta UI ([`INSTALL.md`](INSTALL.md)), which this project does not include |
| [0RWX](https://0rwx.com/) by Namtao Productions (CC0) | the scale of AI usage the README and the docs site's footer declare this project at, AI:X, and its AI:X badge in the footer (public domain, light and dark versions linked from 0rwx.com) and on the LMASTER intro's third screen (`SRC/AI-X-light.svg`, the black badge, unchanged; `intro.py` draws it from the file) |
| [Roboto Condensed](https://fonts.google.com/specimen/Roboto+Condensed) by Christian Robertson (Google; the font file tested, version 3.008, says "Licensed under the Apache License, Version 2.0") | the face `fontmod.py` draws into the game's main font for `--mod modern-font`, and the face of the intro screens (`--mod intro`); the font file is the player's own and is not in the repo or in a patch, only pictures drawn from it |
| [xxHash](https://xxhash.com/) by Yann Collet | the XXH3 64-bit hash PCSX2 names textures by; `texmap.py` writes the algorithm out in Python (BSD-2-Clause) and checks it against known values (`texmap.py selfcheck`) |
| [Australian Aboriginal flag](https://commons.wikimedia.org/wiki/File:Australian_Aboriginal_Flag.svg) designed by Harold Thomas (1971; vector by Trisreed via Wikimedia Commons, in the official on-screen colours; copyrighted free use: the Australian Government holds the copyright and allows any use, websites included) | the flag in the docs site's footer, beside the Acknowledgement of Country, and on the LMASTER intro screen (`SRC/australian-aboriginal-flag.svg`, unchanged; `intro.py` draws it from the file's own shapes) |
| [Intersex-Inclusive Progress Pride flag](https://commons.wikimedia.org/wiki/File:Intersex-inclusive_pride_flag.svg) designed by Valentino Vecchietti (2021; vector by Nikki via Wikimedia Commons, CC0 1.0) | the flag in the docs site's footer, beside the queer-by-design statement, and on the LMASTER intro screen (`SRC/intersex-inclusive-pride-flag.svg`, unchanged; `intro.py` draws it from the file's own shapes) |
| [Orbitron](https://fonts.google.com/specimen/Orbitron) and [Exo 2](https://fonts.google.com/specimen/Exo+2) (Google Fonts) | the docs site's display and text faces, loaded from Google Fonts, not copied here |
| [cvm_tool](https://github.com/JayFoxRox/cvm_tool) by JayFoxRox | the first `DATA.CVM` decryption; `rofs_decrypt.py` reimplements its ROFS algorithm in Python ([`DATA_CVM_EXTRACTION.md`](DOC/DATA_CVM_EXTRACTION.md)) |

## Sister project

[VPF-Reverse](https://github.com/NexxusDrakoMultimedia/VPF-Reverse)
covers *Virtua Pro Football*, which shares this game's engine. Formats
the two games share are documented here first, and VPF-Reverse builds
on them.

## Getting listed

Contributions of any kind are welcome: code, docs, test results from the
game, bug reports, translations or research. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to send one.

- **Code or docs:** add yourself to the right table above in your pull
  request, or ask to be added.
- **Research, tests or reports:** say how you would like to be credited
  (your name, a handle, or not at all) and you will be added here, and
  in the doc that records the finding.

Everyone in the tables of people above is also named in the credits
roll of the LMASTER Mod, after the game's own credits; Ko-fi supporters
are listed in [`SPONSORS.md`](SPONSORS.md) and named there too
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#credits)).
