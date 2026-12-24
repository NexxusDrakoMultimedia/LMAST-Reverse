<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Done

What is finished, under the same headings as [`TODO.md`](TODO.md), which
lists what is left, plus "Tests in PCSX2" for results seen in the game.
Each entry is a short paragraph or a few lines linking the doc that
holds the details: the evidence, the counts and how it was tested.

## The starting season

You can change how a new game begins, and the game plays on from there.

- [x] Squads, clubs, the new club, free agents, regulations and results,
      each with a writer (`initteam.py`, `teaminit.py`, `plrsim.py`,
      `regulation.py`, `clubresult.py`) and an editor tab
      ([`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md),
      [`REGULATION_FORMAT.md`](DOC/REGULATION_FORMAT.md))
- [x] Where a division's clubs come from, and schedules for leagues of
      2–32 clubs and cups of 2–128 (`schedule.py`, `leaguesize.py build`);
      a league plays on the free turns, never the national-team dates
      (Nexxus's choice)
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md))
- [x] The national-team calendar and the club ranking: `natcal.py`,
      `clubrank.py` ([`README.md`](README.md#archives-and-tables))
- [x] The club and schedule limits the third tier needed
      ([`CLUB_LIMITS.md`](DOC/CLUB_LIMITS.md),
      [`UID_LIMITS.md`](DOC/UID_LIMITS.md))
- [x] What adds a year to the ages: the year start (`YRSTPRG.REL`), for
      your players, staff, youth team, every computer squad and the
      incoming transfers. A normal career gets it after the playoffs too,
      so `--skip-tutorial` needs no fix
      ([`TEAMINIT_FORMAT.md`](DOC/TEAMINIT_FORMAT.md#the-year-start-adds-a-year))

## Data

You can edit players, staff, clubs, kits, crests and stadium looks.

- [x] Nearly every player and staff field named (the open ones are in
      `TODO.md`), with the match's readers of
      each, staff careers and policies, and kit style; `pbdata.py` and
      `plrcommon.py` (facilities) write them
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md))
- [x] Kits, crests, stadiums and the player editor's tables:
      `uniform.py`, `emblem.py`, `stadium.py`, with a tab each
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md),
      [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#editing),
      [`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#editing))
- [x] Which copy of a file the game reads; `TACTICSPITCH.PAC` is loaded
      but never read, so the tactics pitch uses the `CSE/` originals
      ([`PRELOAD_DIR.md`](DOC/PRELOAD_DIR.md))
- [x] What the player editor's choices pick in `EDIT_PLAYER.TBB`: the
      319 items worn on eight body parts (table 19) and the 28 item
      sets (20, 21), the 100 legends a player named after one turns
      into (26), and your club's rank (25)
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-items))
- [x] What potential and the growth types do: potential only moves each
      ability's ceiling by a small fixed offset when the record is built;
      the growth types set the starting values and the training
      multiplier by age, so an early type grows faster before his
      decline but not more over a career; reincarnated players keep
      their record (Ohayoghurt's question)
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#potential-and-the-starting-abilities),
      [`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#growth-types-and-age))
- [x] Why a player drops when he changes clubs (Nexxus's question): in a
      match a computer club's players are rebuilt from the database level
      scaled by the club rank, `mDifficulty` and age, so a top club's
      players play above the record you sign, and a player you sell
      keeps none of your training
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#a-computer-clubs-players-in-a-match))
- [x] Rapid improvements and slumps (Ohayoghurt's question, 2026-12-04):
      the monthly triggers and their dates (the strongest tests January),
      the chance from player rank, age, `moti_type`, professionalism and
      the count so far (at most four), the wait, the size in levels, and
      a slump's start, wait and end (at most six months)
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#rapid-improvements-and-slumps))

## Parameters

Any `PARAM/` table can be swapped, and the economy, training, injuries
and match tendencies are understood well enough to change.

- [x] Containers and scripts: `pac.py`, `tbb.py` and `sqb.py` write
      BINPACs, KC@P packs, PRS, tables and sequencer commands
      ([`PAC_FORMAT.md`](DOC/PAC_FORMAT.md),
      [`TBB_FORMAT.md`](DOC/TBB_FORMAT.md),
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#editing))
- [x] The club game: the economy, injuries, training, camps and the money
      limits; `training.py`, `camp.py`, `formset.py`, `tour.py` and
      `clubevent.py` write the tables
      ([`ECONOMY.md`](DOC/ECONOMY.md),
      [`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md))
- [x] The match: the tendencies (the press team cap, carry and press, the
      thresholds), and the AI's plays, combinations, zone network and
      path kinds
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#the-tendencies),
      [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md))
- [x] The practice injury chance (a random base by fatigue, power,
      motivation and injury resistance, raised by age and the practice
      match, lowered by the medical room), how the match engine marks a
      heavy injury, which practices skip the injury check, and how long
      an injury lasts at one recovery step a turn
      ([`INJURIES.md`](DOC/INJURIES.md#the-injury-chance))
- [x] How much a main sponsor accepts in a negotiation: up to 1.0–1.8
      times its fee, by its size, its operation and the economy; no
      code shows the "remaining negotiations" text in either release
      ([`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#how-much-a-sponsor-accepts))
- [x] Which sponsors you are offered: those whose conditions your club
      meets (club status, overseas branches, division, records, European
      entry) and that no current sponsor, rival group or locked event
      holds; the big companies need a high club status. How many comes
      from your popularity at home and the business cycle, the company
      sizes from a quota row drawn by your club status, and within a
      size a 20-swap shuffle favours the lowest record ids. Kind 23 and
      up are the kit suppliers' conditions, and the conditions'
      parameter is never read
      ([`ECONOMY.md`](DOC/ECONOMY.md#which-sponsors-you-are-offered))
- [x] The travelling salesman's items and their match boosts
      ([`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md#the-salesmans-items))

## Text

You can change any message in any language.

- [x] Every message in every language: `mbb.py` and the Text tab
      ([`MBB_FORMAT.md`](DOC/MBB_FORMAT.md#writing))
- [x] Message variables, the event tables and procedures, the root scripts
      and which one starts which screen, and what each PwkScript computes
      ([`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md),
      [`GAME_FLOW.md`](DOC/GAME_FLOW.md),
      [`SEQ_DIR.md`](DOC/SEQ_DIR.md))
- [x] The game speaks of you, the club owner, as they/them in all five
      European languages: 270 messages from `SRC/owner_text.csv`, in
      `--mod owner-pronouns`; on the Japanese release the rival's five
      letters call you さん instead of くん
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#owner-pronouns))

## Graphics and sound

Textures go to PNG, models to OBJ and glTF, sound to WAV and MIDI, and
LMAST Realism's pictures go on a disc.

- [x] The fonts: how the European and Japanese text is drawn, checked on
      both builds by `font.py`
      ([`FONT_FORMAT.md`](DOC/FONT_FORMAT.md))
- [x] Textures: `svr.py` rebuilds every texture file and writes a picture
      into a texture (seen in the game), and `texmap.py` maps LMAST Realism's pack onto the
      disc's textures
      ([`SVR_FORMAT.md`](DOC/SVR_FORMAT.md#writing),
      [`TEXMAP.md`](DOC/TEXMAP.md))
- [x] LMAST Realism on the disc: `texmap.py apply` writes the crests and
      match pictures, `csp.py` writes the CSP packs' `Fixes` and `Leagues`
      pictures, and `--mod realism` (group `graphics`, full and max)
      builds it, with the licensed Italian, Spanish and Dutch crests given
      Realism's transparent edge (`--licensed-border`) and a box in
      Build disc
      ([`TEXMAP.md`](DOC/TEXMAP.md#putting-the-pack-on-the-disc-apply),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#lmast-realism-on-the-disc))
- [x] Widescreen: a PCSX2 pnach for 16:9 with the 2D kept at 4:3, 3D kit
      models, match portraits and the opening newspaper pages included
      ([`WIDESCREEN.md`](DOC/WIDESCREEN.md))
- [x] The icon sheet and modern badges: how the game picks a badge
      (the UV table, the icon types, the converters) is traced, and
      `--mod modern-badges` (group `graphics`, classic and up, both
      releases) redraws the position, staff, captain and set-piece
      badges in Roboto Condensed and shows a
      player's main position in detail on his detail page. The number
      badge (type 0) is traced too, and the switch redraws the shirt
      numbers' 20 digits in Roboto Condensed strictly inside the retail
      digits
      ([`ICON_SHEET.md`](DOC/ICON_SHEET.md#the-number-badge),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-badges))

## Playing a mod

You can turn edits into a bootable disc or an xdelta patch, and keep a
modded disc's saves apart.

- [x] **distribute** The mod editor, the save editor and the randomizer
      as Windows programs that need no Python: `makeexe.py` packs them,
      with every tool they start, into one folder; the extraction and a randomized
      disc made with them are the same as Python's, byte for byte. Each
      has an icon, and the editors' first start opens a window that
      copies the game's files out of a disc image (`discsetup.py`)
      ([`USAGE.md`](USAGE.md#without-python))
- [x] `patch_disc.py`: files of any size, moved files, a grown disc, every
      copy updated, archives rebuilt, with `--skip-tutorial` and
      `--launcher` for testing
      ([`REBUILD.md`](DOC/REBUILD.md),
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#skipping-the-tutorial-the-opening-playoffs))
- [x] `vcdiff.py` makes xdelta patches (xdelta3's own included), and
      `cso.py` and `chd.py` read compressed images
      ([`REBUILD.md`](DOC/REBUILD.md#sharing-a-mod))
- [x] Saves decoded by running the game's own serializers, and written by
      `save.py set`, `pmplayer.py set` and `ps2mc.py`; Virtua Pro
      Football's edit players too
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md),
      [`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md))
- [x] Separate saves for a modded disc, on the Japanese disc too
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#separate-saves-for-a-modded-disc))
- [x] `editor.py` (a tab for every writer, and File > Build disc) and
      `saveedit.py` (every page `save.py set` can write)
      ([`USAGE.md`](USAGE.md),
      [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md))
- [x] Build manifests: `manifest.py` records a build's edition,
      switches, options, seed and tools commit, shows it in plain words,
      diffs two builds and prints the options that rebuild one; Build
      disc writes one beside its output, with every write of the build
      from its `<name>.build.log` and the patch's checksum, and `changes`
      lists what each switch wrote (`patch_disc.py` names every switch
      that changed a file). The LMASTER-Mod release build ships
      `manifest-<edition>.json` for each edition, with every write and its
      switch, checks each, and its bug-report guide asks for the manifest
      of a disc built with the mod editor
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#build-manifests))
- [x] The players' guide, [`INSTALL.md`](INSTALL.md)
- [x] LMASTER-Mod's releases pin LMAST-Reverse `0808c3c` or later, so
      their manifests list every write with its switch (0.7.0 pins
      `a7c0d78`)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#build-manifests))
- [x] The save editor and `save.py` read LMASTER full and max careers
      (the third tier's bigger save, built from the retail files by
      `patch_disc.save_code`), on PAL and the Japanese release, and check
      every file before writing it: it decodes back to every byte, keeps
      its disc's header and size, and pushes no field out of range. The
      window warns when a save's folder letter and layout disagree
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#editing),
      [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md))
- [x] `save.py convert` carries a retail career to the third tier
      (2026-12-20): from a save on turn 95 it seeds clubs 442–459 as a
      new career's start does and the tiers' past records for the
      roll-over, with your nation's two extra second-division clubs sent
      down to its tier. `save.py clubs` and the save editor's Other clubs
      page list clubs 442–459 on a full or max save
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#converting-a-career-to-the-third-tier))
- [x] The save editor's Candidates page edits (2026-12-01): the scouted
      player's 32-byte record decoded from the game code (club, position,
      id, age, turns, base value, contract years, loan; 13 bytes the game
      never writes), and `save.py set cand:<list>:<place>:turns=1-8` for
      every list; the page edits the turns left and shows the rest.
      Driven through the widgets on a real save: the logged command gives
      the same bytes
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far),
      [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md))
- [x] The docs site's addresses without `.html` (2026-12-20): Cloudflare
      redirects `X.html` to `X`, so every canonical address, link,
      JSON-LD id and sitemap entry pointed at a redirect. They now use the
      served address; titles over 60 characters use the part before
      their colon, descriptions are at least 110 characters, and the
      JSON-LD carries the company's logo and profiles as nexxusdrako.au
      gives them
- [x] The docs site (2026-12-01): `docsite.py build` turns every guide
      and `DOC/` file into an HTML page with a sidebar, an "On this page"
      list, copy buttons and a search over every section, in the Nexxus
      Drako Multimedia design system tuned for reading (Nexxus's choice:
      maroon and gold, dark and light themes, Orbitron and Exo 2, the
      Acknowledgement of Country and the queer-by-design statement in
      every footer); `check` resolves all 1,871 links and their anchors.
      Live at https://lmaster.nexxusdrako.au/ (2026-12-01), on Cloudflare
      Workers from the GitHub repo (`wrangler.jsonc`), rebuilt on every push.
      The footer lays out the Acknowledgement of Country and the
      queer-by-design statement as the design system's `values.md` asks:
      side by side under their titles, each with its flag 48px high (the
      Australian Aboriginal flag, Harold Thomas, 1971; the
      Intersex-Inclusive Progress Pride flag, Valentino Vecchietti, 2021;
      each the Wikimedia Commons file unchanged) and its credit line
      ([`README.md`](README.md#tools), [`CONTRIBUTORS.md`](CONTRIBUTORS.md#third-party-software))
- [x] The mod editor's history: every save keeps the files it replaces
      and its commands in the mod folder's `.history`, so the Log tab can
      undo the last save (again and again, last first) and export the
      saves as a command list with the folder as `{mod}`; `editor.py
      replay <list> <folder> --check <mod>` rebuilds the folder from it and
      compares. Driven through the widgets on both releases: five saves
      (People twice, Regulations, Text, a division size), replayed to the
      same 12 files, then undone back to the first People save's bytes
      ([`USAGE.md`](USAGE.md#undo-and-export))
- [x] The save editor asks before it writes to a card while PCSX2 is
      running, since PCSX2 can write its own copy back over the edit
      ([`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md))

## The LMASTER Mod

You can build the mod in three editions from named switches
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md)).

- [x] The player editor's text in French, German, Italian and Spanish
      (`SRC/editor_labels.csv`, 210 messages each, in `--mod
      player-editor`), and the comments block's shift fixed in all
      five languages; the other English leftovers in those languages
      (`SRC/text_fixes.csv`, in `--mod retail-text`)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-player-editor))
- [x] The switch levels: editions, groups and switches, in
      `patch_disc.py` and the Build disc window
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels))
- [x] LMASTER lite: the fixes for training camps, drill names, match
      growth of position familiarity, injuries,
      the main sponsor negotiation, season tickets, PR events, popularity,
      the rival's manager, the press tendency, the national cups, VPF play
      styles and positions (the latter Ohayoghurt's find) and the retail
      text
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md))
- [x] LMASTER full: the third tier, balanced schedules, the cut injury
      lines, the salesman's items, real names, your own stadium, real
      grounds, sponsor boards and separate saves
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [x] LMASTER max: the harder economy and the balance switches
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [x] `--mod modern-font` (Roboto Condensed for the main text),
      `--mod title-banner` (the mod's name on the title screen) and
      `--mod random-sponsors` (a sponsor and supplier on every kit)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))
- [x] `--mod kit-eras` (PAL only, full and max, built on
      `random-sponsors`): computer clubs change kit supplier, shirt and
      shorts design and away kit with each club era, using the designs
      the kit editor offers for the supplier and keeping the home
      colours. The group `eras` ("Club eras") now holds `club-eras`,
      `random-sponsors` and `kit-eras`, and `graphics` holds `realism`
      and `modern-font`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#the-kit-editors-designs-per-supplier))
- [x] `--mod kit-standards` (PAL only, group `eras`, needs `kit-eras`;
      Nexxus's idea and rules, 2026-11-19): every computer club's kits, in
      every era, get a front number, a shorts number, emblems on the shirt
      and shorts, number colours that show on the colours they sit on
      (they also colour the supplier logo) and a captain's band to match.
      From era 1 the collar, number design and emblem pair are rolled
      again for each variant, the away kit matching the home kit's value
      most of the time. Built on the kit editor's items, read from
      `SIMPRG.REL`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#the-kit-editors-items-and-their-bytes))
- [x] The kit standard sets every club's supplier in every era, from its
      tier (Nexxus's idea, 2026-11-19), so the logo and the look agree in
      era 0 too; the away colours 2 and 3 draw their free choices only from
      the club's hues and the greys, and `patch_disc.py` notes that the
      Edit Emblem screen can freeze on a `--skip-tutorial` disc
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools))
- [x] `--mod tier3-eras` (group `eras`, needs `club-eras`, `kit-eras` and
      `third-tier`; Nexxus's idea, 2026-11-19): the club eras and kit eras
      also take the third tier's clubs (teams 442 to 459), 457 clubs
      instead of 439, with a bigger manager pool
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#tier-3-eras))
- [x] The mod's code segment moved down in memory, from `0xf8000` to
      `0xe0000`, and grew to `0xbd00` bytes to hold the kit tables, then to
      `0xc000` for the sponsor tiers' routine and tables (the memory from
      `0x94000` to `0x100000` is unused in every state read).
      Every address in the docs is relative to the segment
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards))
- [x] `--mod sponsor-tiers` (PAL only, group `eras`, needs
      `random-sponsors`; Nexxus's idea, 2026-11-19): a computer club's main
      sponsor is drawn from its tier's slice of the 199 main sponsors,
      sorted by fee, instead of from all of them, so the better clubs get
      the bigger sponsors; the per-season draw stays. `sponsortiers.py`
      plans it and `patch_disc.py` builds it. Since 2026-12-01 (Nexxus's
      choice) the tier follows the club's live world ranking position,
      set at each year end, with the fixed tier until the first one; the
      routine grew to 53 words at `CAVE + 0xc000` and the segment to
      `0xc100`, checked by emulation and read back from PAL and Japanese
      builds
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-tiers),
      [`ECONOMY.md`](DOC/ECONOMY.md#sponsors))
- [x] Keeper kits in the kit standard (Nexxus's idea, 2026-11-19): the 114
      clubs `random-sponsors` turns from licensed into generated get real
      keeper kits, made the way the game makes them for the VS teams, and
      every computer club's keeper kit gets number colours and a captain's
      band by the standard's rule. Since 2026-12-24 the converted clubs'
      colours come from the schemes of every keeper design, so they show
      72 different home and 74 away keeper kits, not 9 and 6 (Nexxus's
      choice). `uniform.py keepers` shows them
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#uniform_gktbb-keeper-kits-made-from-the-outfield-kit))
- [x] The club-creation presets follow the kit standard (Nexxus's idea,
      2026-11-19): the 32 presets of `CEDITPRG.REL` start with the front
      number, the shorts number and the emblems on, with number colours and
      a captain's band by the standard's rule; the rival's kit is left as
      it is. `clubpresets.py` plans the byte patches and
      `patch_disc.py` applies them with `kit-standards`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-standards),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#the-kit-editors-items-and-their-bytes))
- [x] `p2state.py`, the state checker: reads a PCSX2 save state, finds the
      two clubs of a match and compares each club's kit and the managers'
      result word with the plans of `kiteras.py` and `cluberas.py`, reading
      the build's offset and switches from the code in memory
      ([`TESTING.md`](TESTING.md#newer-switches),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools))
- [x] The Japanese disc: every switch but `realism`, `third-tier`'s code,
      save and data ported (its rules text is not)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [x] The switch names rationalised (Nexxus's choice, 2026-11-19): switches
      that needed each other are one switch. `club-kits` is the old
      `random-sponsors`, `kit-eras`, `kit-standards` and `sponsor-tiers`;
      `transfer-fees` holds `fee-tiers`; `tier3-eras` is no switch (the
      eras take the third tier's clubs when `third-tier`, `club-eras` and
      `club-kits` are on). Every old name is an alias of the merged switch.
      A `lmaster-max` build is byte for byte the disc the separate
      switches made, and max stays full plus the difficulty groups
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels))

- [x] The third tier's rules text in Japanese (2026-11-21, Nexxus's choice
      of 2026-11-19): `tier_text_edits_jp` writes the same edits into slot 0
      of the Japanese `MES.PAC` (division sizes and match counts, last place
      ends the game, relegation text, the warning and the farewell), built
      into the disc and read back, copies included. Claude's writing,
      **in need of a checker** who reads Japanese (Nexxus, 2026-11-21: no one
      they know reads it), so the line-by-line check stays open in `TESTING.md`
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc))
- [x] `--mod title-banner` on the Japanese release (2026-11-21): the
      banner is drawn on the stadium photograph of its one title pack
      (`SC_TITLEBG.CSP`, entry 3) at the top left, after folding the
      photograph's 40 least-used palette colours into their neighbours to
      make room; `titlebanner.py info` checks the Japanese pack and
      `regress.py` runs it. A built disc's pack equals the generated one;
      its look in the game is in `TESTING.md`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#title-banner))
- [x] `--mod realism` on the Japanese release, so LMASTER full and max
      build for it (2026-11-21): the pack's PCSX2 names match 1,605 of its
      1,613 PNGs against the Japanese textures, and `texmap.py apply` on
      `DAT_JP` writes 12 files (1,009 textures); the build reads the
      Japanese executable's licence table and refuses a PAL `DAT`. Two
      bugs of the Japanese full and max builds are fixed: the retail-text
      hook and its clash check no longer touch a Japanese `MES.PAC`. Built on the Japanese disc with `lmaster-max`, and the code
      segment and the 12 files read back byte for byte; its check in the
      game is in `TESTING.md`
      ([`TEXMAP.md`](DOC/TEXMAP.md#the-japanese-release),
      [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [x] Every switch's edition re-assessed (Nexxus's request of 2026-11-01,
      done 2026-11-21 with the rule made exact: lite is bug fixes and
      restorations of cut content, no balance, graphical or other
      improvements, and nothing a retail career in progress can be corrupted
      by). `injury-lines` went from full into lite, `national-cups` from lite
      into the full `leagues` group, and `sponsor-negotiation` and
      `mobile-site` joined `injury-lines` in the `restorations` group (all
      three in every edition). Its one open point is settled (2026-12-01):
      the save keeps a booked camp's type number, so `camp-types` runs a camp
      booked before it once as booked, harmless, and stays in lite
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels),
      [`CAMP_FORMAT.md`](DOC/CAMP_FORMAT.md#editing))
- [x] Texture writers for the ACROBATA pack and the KC@P `PackData` packs
      (2026-11-22): `acrobata.py replace` puts a same-size texture back into
      its scene's `ABRS` part and `packdata.py replace` into a `PackData` block
      (the entry compressed again if it was PRSH, the pack laid out as the
      disc's are, streamed so the 1.1 GB face pack works), both from a picture
      through the new `svr.replace_pictures`. `roundtrip` puts every texture back
      from its own picture: all 2,137 ACROBATA textures and the kit, edit-face,
      face, cut-in and sampled big-pack pictures, with only texture bytes
      differing. `texmap.py apply` writes the ACROBATA pictures, so `--mod
      realism` now also changes the ten ending scenes that hold four of
      the pack's pictures
      ([`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md#writing),
      [`PLAYER_DIR.md`](DOC/PLAYER_DIR.md#writing-packdata),
      [`SVR_FORMAT.md`](DOC/SVR_FORMAT.md#writing))
- [x] `doclint.py`, the stale-claim linter for the Markdown (2026-11-22):
      `info` checks every relative link and `#anchor` (GitHub's slugs), every
      `python SRC/...` command (the tool and its command exist, SRC/ paths
      exist), every `sles_disasm.py` symbol and address a doc cites (with a
      note for a PAL address the Japanese build lacks, through `gamever.py`),
      and the style rules (no em dash, the SPDX lines). The docs were clean
      when it first ran, and it flags a deliberately broken scratch doc for
      each kind. It is a `regress.py` check (`doclint`) and a step of
      AGENTS.md's "Before you finish"
      ([`AGENTS.md`](AGENTS.md#before-you-finish))
- [x] The save editor and the mod editor on the Japanese release
      (2026-11-21; Nexxus's choice of 2026-11-01): `saveedit.py` takes the
      release from a save's folder name (`BISLPM-66316-` reads with `ISO_JP/`
      and `DAT_JP/`, one game and one set of names for each release, `--iso
      ISO_JP` in the logged commands); `editor.py open --dat DAT_JP --iso
      ISO_JP` uses the executable `SLPM_663.16`, message slot 0, the
      `PBDATA_JP.PAC` the Japanese game loads (confirmed in the loader), a
      free-agents tab that says there is none, and the Japanese Redump in
      Build disc. Driven through the widgets: all 24 tabs open, a People and
      a PR events edit save and replay to the same bytes, a disc built from
      the folder holds the edited executable, and a Japanese-layout save
      edits and saves. Then every tab, one by one (2026-12-01): an edit in
      each of the 22 tabs with something to edit, saved and replayed to the
      same bytes, the writers' rules holding on the Japanese tables; the
      Text tab opens on the Japanese slot, and the Free agents tab says in
      the tab that there is no list
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-editors-on-the-japanese-release))
- [x] `--mod club-eras` on the Japanese release (2026-11-21): the
      managers' code and tables, called from the same function as on PAL
      (`plOteam_GetManagerNoOffset`, its words equal but for two `jal`
      targets). `cluberas.py` runs over `DAT_JP` (`regress.py` has the
      Japanese runs), `gamever.py check` lists the hook and `plOteam_GetDb`.
      Built and read back byte for byte; its check in the game is in
      `TESTING.md`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras))
- [x] The idea of computer clubs' kits changing from season to season
      (Nexxus, 2026-11-10) is what the kit eras of `--mod club-kits` do:
      a new kit from the club's supplier each club era, a third of the
      clubs each season, with the home colours kept. Closed as covered
      (Nexxus's choice)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras))
- [x] `--mod club-kits` on the Japanese release (2026-11-21): the
      sponsors' code, the logo gate, the kit eras, the kit standard, the
      sponsor tiers and the club-creation presets, which were PAL only.
      The code builders take the build's addresses (`CaveBuild.addr`), the
      supplier tables and presets are found through `gamever.py`, and
      `regress.py` runs the three tools over `DAT_JP`. Built on the
      Japanese disc and read back byte for byte; its check in the game is
      in `TESTING.md`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-kits),
      [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [x] The computer's substitutions (2026-12-02), for the reported bug
      that a team on auto game plan keeps slightly injured and tired
      players on: traced (how many come off by policy, clock and score;
      the ranking of who goes; the live stamina; the flags that bar a
      player), and `--mod computer-subs` (lite) rewrites the ranking so
      stamina weighs 80% and a lightly injured player goes first
      (Nexxus's choice). Built and read back on both releases, and seen
      working in the game ([below](#tests-in-pcsx2))
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#the-computers-substitutions),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] The three candidates from the manager's fields (2026-12-03), all
      in lite: `--mod match-policy` makes the match's tactics changes and
      the computer's substitutions read the manager's match policy, not
      the selection policy; `--mod strong-tactics` gives a club much
      stronger than its opponent the last column of slider steps, not
      the weakest clubs' first; and `--mod training-plan` gives the
      coach's plan a row for each of the 8 training policies (two new
      rows in the code segment). Built and read back on both releases
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#the-developers-staff-editors),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] The pass receiver pick and side 1's through balls (2026-12-04):
      the ball carrier offers only his own side's players, in a frame
      per slot, so a slot keeps its direction and the clubs swap slots
      at half-time. The front and killer passes' kick loops negated the
      defenders' line but not the target for side 1, so the club in slot
      1 took no through ball; `--mod through-balls` (lite) fixes the four
      loops in place. Built and read back on both releases
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#tested-in-pcsx2),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] Which combination each team runs (2026-12-04): `combiwatch.py`
      finds both clubs' combination controllers in a save state or a
      running PCSX2, reads each one's side from the team, and prints the
      record running or last tried and the 11 it holds; `watch` logs
      each start and tallies them per club. Checked against the four
      save states of Nexxus's report
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations))
- [x] The attack pattern repeat check and the unused combination
      records (2026-12-04): the check never caught a repeat (it was
      passed *p* + 60 against records 16*p* + 44); `--mod
      pattern-repeats` (lite) compares patterns and ends the draw when
      a club runs out. Of the 475 records that never load, 49 are
      distinct and safe; `--mod pattern-variants` and `--mod
      basic-combinations` (candidates, in no edition) load them. Built
      and read back on both releases, and run in an emulator of the
      built code ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] The short `EDIT_EMBLEM` layer tables 93, 101 and 105 (2026-12-03):
      record 4 lost its key and holds a stray byte, so the crest editor
      found nothing for keys 4-11 of samples 20, 22 and 23, layer 1.
      `emblem.py fixlayers` mends them in a file of the same size, and
      `--mod crest-layers` (lite) puts that on a disc of either release
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-layer-tables-12143),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] Computer clubs' fatigue (2026-12-03), for Nexxus's report that
      the computer's squads tire badly in the second half of the season:
      a computer player's fatigue is rolled afresh from the turn of the
      season and so grows to about 870 by June, while auto-rest keeps
      yours at 100, 300 or 500. `--mod rested-clubs` (lite) caps it at
      500 and `--mod fresh-clubs` (max, `balance`) at 100 (Nexxus's
      choice), two words of the fatigue clamp. Built and read back on
      both releases; its check in the game is in `TESTING.md`
      ([`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#computer-clubs-fatigue),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] A club twice in the pre-season list, for Nexxus's report of
      Hannover 96 twice: the fixed-list source keeps a repeat after 100
      retries, and the pre-season rows ask for more ranks than the
      domestic list holds. `--mod preseason-repeats` (lite) leaves such
      a slot out (3 words). Built and read back on both releases; its
      check in the game is in `TESTING.md`
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#the-fixed-list-source))
- [x] The Information screen's Competitions tab (2026-12-03): its menu
      is a fixed table of 9 headings × 6 competition ids in `SIMPRG.REL`
      (`0x213a40`), which holds none of the third tier's 50–55, so the
      tier stays hidden by the table itself. `--mod tier-menu`, a test
      switch in no edition, lists each nation's tier last there in place
      of cup qualifying (Nexxus's choice); its check is in `TESTING.md`
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#competitions),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] The third tier in the Information menu merged into `third-tier`
      for LMASTER 0.7.0 (Nexxus's choice, 2026-12-03), so full and max
      have it; `tier-menu` is an alias. Each tier gets its own Match
      description (30001:150–155, made from its second division's rules
      in each language; the 30001 files take one more sector)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] Stadium 117 and `moving-boards` (2026-12-03): 117 is never your
      ground (your club's maps to ids 0–101), so no moving board can be
      missing there; it is Manchester's and Ajax's in the retail data and
      is left as it is
      ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#the-request-in-a-match))
- [x] The third tier's screens (Nexxus's branch, 2026-12-03): every
      tier club's main league (club record `+0x9c`) was −1, as the club
      ranking set it only for the leagues of `CLUB_RANK_SYSTEM.TBB`
      table 4; `third-tier` adds the tiers there, so a tier club's
      players show their league block from club info. Each tier's
      Records page gets a made-up record from its own clubs. The player
      screen's other pages need no change
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] Players' names read and counted: three forms, and where the
      shortened ones are ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#player-names)).
      `--mod real-names` gives Bayern's keeper, `Cahwan`, his real name,
      Oliver Kahn, on both releases. Every real player's first name was
      looked into and set aside (Nexxus's choice): about 100 fit in 18
      characters ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-names))
- [x] The real names in Japanese: `--mod real-names` writes the
      690 katakana names of `SRC/realnames_ja_draft.csv` into the
      Japanese disc's text and leaves the 379 it already has right. The
      draft and the third tier's Japanese text ship unchecked until
      someone reports a mistake (Nexxus's choice)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-names))
- [x] `--mod player-editor` (group `players`, full and max): whatever
      VPF Import is set to, the year start offers to make an edit player in the
      game's own editor, as in the Japanese release. The PAL release
      kept the editor but its CheckActionPlayerData module skipped the
      offer with VPF Import off, and with it on unless a VPF player was
      loaded; two words change that. In
      the editor, No to "load a Virtua Pro Football player?" ended it;
      the Japanese target, the build from scratch, is written back
      (`YRSTPRG.REL 0x27f0`), and the question says what No does in all
      five languages
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-player-editor),
      [`GAME_FLOW.md`](DOC/GAME_FLOW.md#the-edit-player-invitation)).
      PAL also cut the call names from its commentary (an edited player
      was always called with the "no name" clip); `callnames.py` makes
      the editor's list from the 2,077 names PAL's commentary speaks,
      and the commentary code reads them as in the Japanese release
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-call-names)).
      The game settings' bytes are mapped too: VPF Import took Foul
      Replay's
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#the-game-settings-block-7))
- [x] `--mod wide-money` (group `graphics`): euros and pounds show up to
      12 digits, as yen do, where the retail game stops at
      9,999,999,999, and the PAL header draws 12 grey zeros. How money
      is shown is mapped: the clamps, the templates and where the
      conversion overflows
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#wide-money),
      [`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [x] Why a throw-in goes out of play (2026-12-05): three team-mates
      take fixed spots near the line, the receiver is drawn at random
      and the throw aims at his feet with no lead. He then picks the
      dribble the opponents leave open, toward the touchline, and the
      game sees the run leave the pitch without scoring it down. Read
      from two of Nexxus's save states, with the ball object and the
      pitch's bounds now mapped
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#the-throw-in),
      [`RAM_MATCH.md`](DOC/RAM_MATCH.md#the-ball-and-the-pitch))
- [x] `--mod dribble-touchline` (now in `match-fixes`, lite, from 0.8.0; seen working
      in the game): a dribble's short look-ahead must end 3 m inside the
      lines, so a throw-in's receiver can't push the ball straight out.
      Four words in the dribble's validity, checked from four angles
      and read back on both releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#throw-ins-and-chases))
- [x] `--mod chase-nearest` (now in `match-fixes`, lite, from 0.8.0; seen working
      in the game): a pass in flight is chased by the team-mate who
      reaches it 0.3 s sooner than its receiver, not by the receiver
      across the pitch. The cause was traced from Nexxus's states (the
      duty function `0xb42f0` never compares the receiver with his
      team-mates), as Ohayoghurt suggested; 34 words in an unused
      method, checked over 14 states and read back on both releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#who-goes-for-a-pass-in-flight),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#throw-ins-and-chases))
- [x] Who writes a pass's named receiver: the header the duty function
      reads is the match's player table, and only its own setters write
      the holder, the last holder, the named receiver and its fallback.
      A kick names the player its builder aimed at (packed into the
      kick request's `+0x1c`), a player taking the ball clears him, and
      a loose ball, a kick with no receiver and the table's per-frame
      update set the fallback instead. The update works out the side
      in possession (`+0x1c`) first and only re-targets the fallback,
      so a named receiver stays named. Read in Ghidra with the
      executable and `GAMEPRG.REL` in one program
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#who-writes-the-named-receiver))
- [x] `--mod sponsor-rounding` (lite, in `club-fixes`, 2026-12-05):
      every sponsor's and supplier's fee is rounded to the nearest £20,000 where the
      candidate list sets it, so the negotiation's "Bid" input can reach
      it. Fourteen words in each of the three fee functions (the kit
      suppliers' added the same day, at Nexxus's word), read back on
      both releases; seen in the game for the main sponsors and
      sub-sponsors, not yet for the suppliers
      ([`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#rounding-the-fees))
- [x] The launcher's CSE TEST (`--mod launcher`, 2026-12-11): it waited
      forever for the French Club Cup's bracket and never reached its
      credits roll. Four words of `TESTPRG.REL` skip the bracket when
      the cup isn't under way, open the roll first and play it once;
      the roll and the LMASTER credits are seen in the game
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher))
- [x] Why four launcher entries go straight back (2026-12-11): IWASAKI
      TEST's and INITIAL PERSONNEL AFFAIRS's setups are stubs, though
      both modules are still in their overlays, and `--mod launcher`
      now gives them a real setup on both releases; GAME INCOME needs
      a match, and BG CONTROL is a helper with nothing of its own to show
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#why-entries-go-straight-back))
- [x] `--mod slow-reputation` lets an off year cascade (max, in
      `balance`, 2026-12-11): losses cost more status, each year end
      takes 1,536, and the rival keeps its highest club rank instead
      of falling with yours (Nexxus's choice)
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [x] `--mod start-bottom` (max, in `balance`, 2026-12-05): a new club
      starts last in the world ranking (441st, 459th with the third
      tier) and climbs by its points from the next year end. The year
      end's sort moves your club last when it had no position before,
      through an unused method; simulated on both releases, and seen
      in the game: a new club is 459th after the opening playoffs, and a
      ranked club climbs by its points
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [x] Lite's saves on the retail disc (2026-12-05, after Nexxus
      made lite save-safe both ways): of the three lite switches in
      question, `mobile-site` (a booked event runs on any disc) and
      `crest-layers` (the save holds the built crest) pass, and
      `salesman-items` failed for its special coach (flag 336 is saved
      and the retail disc never clears it). The coach became
      `salesman-coach`, in the new full-only group `full-fixes`, and
      lite keeps the two items (Nexxus's choice); the pair builds the
      same disc as the old switch
      ([`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md#lite-under-the-new-rule),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] LMASTER classic (`--mod lmaster-classic`, 2026-12-05,
      Nexxus's request and plan): lite and the groups `names`,
      `stadiums`, `graphics`, `eras` and `players`, 41 switches, with
      careers in the retail folders. `special-stadium` moved to its own
      group, `stadium-capacity`, and `real-grounds` no longer turns it
      on, so classic's Camp Nou holds the retail 110,000. Released in
      LMASTER 0.8.0 (2026-12-08), beside lite, full and max
- [x] `--mod sponsor-eras` (the eras group: classic, full and max,
      2026-12-05, Nexxus's idea and choices): every 3 seasons, a third
      of the sponsors each season, a sponsor's operation rating moves
      a step up or down the goodness scale or stays, from the LMASTER
      seed, and the descriptions lose the sentences that name it in
      every language. The return of `plSponsor_GetDb` runs 55 words
      that rewrite the copy it made, so nothing goes into the save;
      checked by emulation and read back on both releases, not yet
      seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-eras))
- [x] `--mod sponsor-boards` by sponsor tier (2026-12-05, Nexxus's
      idea): each ground draws its boards from a window of 52 of the
      logos 1 to 200 (never the rival's BIG-BANG group, 201 to 205)
      sorted by their sponsor's fee, sliding with the ground's
      size, so the bigger grounds show the bigger sponsors; board *v* is
      sponsor *v*'s logo. `stadium.py boards` prints and checks it
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#stadiums))
- [x] `--mod nexxus-sponsors` (the new `easter-eggs` group: full and
      max, 2026-12-05, Nexxus's idea and choices): two new sponsors,
      Nexxus Drako Multimedia (id 233, a big company) and Nexxus Drako
      Gaming (id 234, a small one), with names and descriptions in
      every language, Nexxus's logos from LMASTER-Mod's `logos` folder
      (`--logos`), their boards at your ground when one is your main
      sponsor, the best fees of their company sizes (only just; 233's
      main fee is cut by `sponsor-fees` when it is in the build), and through their own
      records 50% off as your main sponsor, 30% as a sub: an audio room
      (233) or a club base's set-up in Oceania (234). The game's id
      bounds, logo tables and board clamp are widened in the code
      segment; `nexxussponsors.py selftest` checks the code by
      emulation. `--test-build` starts a career with Nexxus Drako
      Gaming signed. Not yet seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [x] LMASTER-Mod's release build draws `modern-font` and
      `title-banner` with its own `fonts` folder (Roboto Condensed and
      the Apache 2.0 licence text), passes `--version`, and its
      changelog lists both (0.7.0)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels),
      [`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md))
- [x] `--mod credits` (every edition, both releases): the credits roll
      after an ending names LMAST Reverse's contributors
      (`CONTRIBUTORS.md`) and Nexxus Drako Multimedia's Ko-fi supporters
      (`SPONSORS.md`) after SEGA's credits, in the spare lines after the
      retail `END`. `credits.py` reads the roll and checks the lines.
      Not yet seen in the game
      ([`CREDITS.md`](DOC/CREDITS.md),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#credits))
- [x] `--mod intro` (every edition, both releases): the four screens
      before the title redrawn in the style of LMAST Realism's intro,
      with the LMASTER Mod's name and logo, the Acknowledgement of
      Country and queer by design with their flags, the disclaimer and
      AI usage line, and the credits; the retail notices Realism kept
      stay as they were drawn. `intro.py` draws them. Not yet seen in
      the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#intro-screens),
      [`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md#the-intro-screens-fc_euro_logo))
- [x] The placeholder text in every language: the scan of all
      categories found no more untranslated prose in French, German,
      Italian or Spanish. The coach comments (700:500-1407), the "test"
      messages (210-219) and the `DUMMY` lines (700:381-400) are
      placeholders in every language, and no code reads the coach
      comments (Ghidra's reading of `SIMPRG.REL`), so they stay as they
      are ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#retail-text-fixes))
- [x] `--mod import-legends` (group `players`, classic, full and max;
      PAL release): a *Virtua Pro Football* player loaded in the editor
      whose name, nation and position match a legend's becomes that
      legend, as the community's poll chose (option A). Both paths fill
      the same record; step 8 now calls a routine in an unused
      staff-contract function that makes the build's set-up and runs
      the check, the template and the club-rank factor. Not yet seen
      in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#legends-for-imported-players),
      [`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#the-editors-steps))
- [x] `--mod nexxus-sponsors` on the Japanese release, with the same
      ids 233 and 234 (Nexxus's choice): the records and words placed
      through `gamever.py`, the names in 10000 only, the logos after
      the packs' own entries, the boards at `ADT_TEXCMN` 417 and 418
      through a routine the shorter board function calls, and your
      ground's hook at its own address. `nexxussponsors.py selftest
      DAT_JP` runs every PAL test on the Japanese files. Not yet seen
      in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [x] Every switch works on the Japanese release (SLPM-66316), the one
      firm requirement for LMASTER 1.0.0 (Nexxus's choice, 2026-11-01),
      `modern-font` and `nexxus-sponsors` included (Nexxus's choice,
      2026-12-10). `import-legends` is the one exception: the release
      has no VPF import to change. LMASTER lite, classic, full and max
      build there with every switch (2026-12-11). Playing a Japanese
      career past the tutorial's playoffs is a check in
      [`TESTING.md`](TESTING.md#the-japanese-release)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [x] `--mod modern-font` on the Japanese release: `FONT_ASCII` and
      `FONT_KANJI` redrawn cell by cell, Latin in Roboto Condensed and
      the kana and kanji in Noto Sans JP (Nexxus's choice, `--font-jp`),
      with the cells' blank ring kept and both planes of `FONT_KANJI`
      written through their two palettes. `fontmod.py info` reads them
      back. Not yet seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))
- [x] `--mod sponsor-offers` (the balance group, max only,
      2026-12-11; Nexxus's plan "A + C", and choice that the
      sub-sponsors take the same band): once your club has a world
      ranking position, the offer band comes from it (eight equal
      slices) instead of your status, for the main list and the
      sub-sponsors alike, and the offer list is shuffled whole instead
      of by 20 swaps; a competition's broadcast sponsors keep the
      retail shuffle. Two routines in the code segment, checked by
      emulation with `sponsoroffers.py selftest`, and built on both
      releases; not yet seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers))
- [x] `--mod world-standing` and `--mod transfer-stars` (the balance
      group, max only, 2026-12-11; Nexxus's choices, with
      sponsor-offers moved there too): once
      your club has a world ranking position, it stands in for your
      status in the scouts' searches, the Transfer List's band,
      the players who will join you and the PR events' top-club bonus;
      and the Transfer List's bands get steeper tops (3 for the
      smallest clubs up to 15 for the biggest), so only the biggest
      clubs see the stars out of contract. Checked by emulation with
      `worldstanding.py selftest`, and built on both releases; not yet
      seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [x] Whether a player refuses your scouts (`SIMPRG.REL 0x124c40` and
      `0x1671a0`, 2026-12-11): 1 means he won't talk to your club, as
      the mails it picks show. He refuses when your status is below his
      required status (the test `world-standing` changes, so its
      reading is confirmed), when his club has under 20 players or a
      low enhancement level at his position, and when he plays for the
      rival in your first ten seasons
      ([`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md#whether-the-player-refuses-you-confirmed))
- [x] `sponsoroffers.py info` and `worldstanding.py info` read a built
      disc (2026-12-11): the hooks' addresses are found in the retail
      folder given second, and the words are read from the extracted
      disc. Checked on PAL and Japanese discs built with the three
      switches; without the retail folder a built disc gives a
      `!!` line instead of a traceback
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [x] The switches' text in every language (2026-12-11): every switch
      that writes text writes French, German, Italian and Spanish too;
      `real-names` has no mention left untranslated. The intro stays
      English, and the credits roll's LMASTER headings translate only
      in a language whose roll translates the other credits, which no
      retail language does (Nexxus's choices, 2026-12-11)
      ([`CREDITS.md`](DOC/CREDITS.md#layout))
- [x] `--mod top-flight-floor` (max, in `balance`, 2026-12-11;
      Ohayoghurt's idea, Nexxus's choice): a first division's bottom
      clubs keep a higher club rank (31 to 14 in the three best leagues
      of the UEFA ranking, 30 to 13 in the next three), so a promoted club is less likely to
      go straight back down. Built on both releases with the rest of
      max; not yet seen in the game
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [x] `--mod full-growth` (max, in `balance`, 2026-12-11; Nexxus's idea
      and choice): your players can grow to their full ability cap
      instead of 87% of it, a rapid improvement can take them past it, and
      the top clubs' match strength rises late in a career to keep up.
      Built on both releases with the rest of max; not yet seen in the
      game ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [x] The Japanese editions in LMASTER-Mod (Nexxus's choice,
      2026-12-10): LMASTER 0.9.0 (2026-12-12) ships lite, classic, full
      and max for the Japanese disc beside the PAL ones, built from
      LMAST-Reverse `cf4c73c`. The release tooling builds and checks
      both discs' patches, the Japanese ones go in the release's `Japan`
      folder, and the README and `TESTING.md` cover the Japanese disc.
      The katakana real names are labelled a preview until a reader of
      Japanese checks them
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [x] The `balance` switches sorted into ones that only even out the
      retail game, ones that make it harder and ones that change it
      both ways (Nexxus's choices, 2026-12-13). `start-bottom` and
      `top-flight-floor` left `balance` for a new group, `even-balance`,
      in full and max. The whole shuffle of the sponsor offers split
      from `sponsor-offers` as `sponsor-shuffle`, in a new group,
      `sponsor-variety`, in classic, full and max, since it only
      changes which retail sponsors come up; the band from your world
      rank stays in `balance`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers))
- [x] `--mod legend-accents` (classic and up, in `players`, 2026-12-13;
      Nexxus's request): a legend's name matches whatever case its
      accented letters are typed in. The legend check lower-cases only
      A–Z (`ChangeSmallLetter`); one word of `YRSTPRG.REL` now calls a
      routine that folds the keyboard's 21 accented capitals too.
      Checked by emulation (`legendmatch.py selftest`); PAL only, as the
      Japanese release matches names in kana
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#legend-names-with-accents))
- [x] **understand** How the player editor's items work (Nexxus's
      idea): every byte of an item (table 19) and of an item set's
      bonus (table 21) is traced in `YRSTPRG.REL 0x1c078` and
      `0x1c5d0`: overrides, signed amounts with caps, random ranges,
      skills, play styles and abilities. The first item of each body
      part counts as worn, so every new player has a default outfit.
      Seven items (the brains, pens, phone) lift some or all of the
      understandings to 99 ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-items))
- [x] **edit** Nexxus's stream edition, `lmaster-max-nexxus`: max plus
      the `nexxus-streams` group, whose `nexxus-commentator` credits the
      English commentator as Nexxus Drako and whose `nexxus-rival` names
      the rival club and its owner The FRC (the club's name in the
      function that builds it, the owner's in the 24 owner names), and
      whose `nexxus-arena` makes your stadium Nexxus Drako Multimedia
      Arena. Built
      and read back; its check in the game is in `TESTING.md`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-drako-streams))
- [x] **edit** A Team Stats page in the Information menu (Nexxus's
      idea, 2026-12-11), `--mod team-stats` on LMASTER classic and up:
      a fifth heading opens a copy of Match description that shows your
      club status, status rank, club rank, popularity rank, world
      ranking points and difficulty, each explained. Its code sits in
      the executable's free space and its messages are added to
      category 30001. Works in the game (Nexxus's reports, 2026-12-15
      and 2026-12-18). Since 2026-12-19 it builds on the Japanese
      release too, with the page in Japanese: the same code with that
      build's addresses and its smaller window; built and read back
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#team-stats),
      [`INFORMATION_MENU.md`](DOC/INFORMATION_MENU.md))
- [x] **edit** A player's hidden popularity (Nexxus's choice,
      2026-12-15), `--mod player-popularity` on LMASTER classic and up:
      the second page of a player's details gains a row with the home
      and overseas popularity of the players in your squad. Both
      releases; built and run in the CPU model, its check in the game is
      in `TESTING.md`. The work also explained `DETAILFLAG.TBB`, which
      says what each page shows for each kind of player
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#player-popularity),
      [`0SYSTEM_DIR.md`](DOC/0SYSTEM_DIR.md#detailflagtbb))
- [x] **write** Restored scenes, `--mod cut-scenes` on LMASTER full and
      max: the 32 cut dialogue categories sorted (12 drafts of live
      scenes, 2 copies, 1 empty, 4 opening lines, 13 scenes with no
      version in the game), and the first two of the 13 played by new
      EVENT records after the retail 382, in save slots the game
      writes but never used: June ending the season, and the
      Facilities Dept. tour. Then the injury notices: the variables
      for the second and third injured player, stubs in retail,
      written in the code segment, which brings back the cut
      three-injury records 127 and 130 and a new one for two hurt in
      a match. Then the agent's return, on event flag 280, the first
      shown free, in a group no module clears. Then the national
      team's runner-up line, from the second team `getChampionTeam`
      gives back, which retail never read. Then its qualified line,
      from the qualifying groups' and play-off's result lists on the
      day they end, which filled the code segment to `0x100000`.
      That completes the set: the other seven repeat live moments (the
      team policy line, four national-team wordings, the important
      mail, and the Transfer List alert, which the live MAIL 365
      already gives) and stay out. Room for more code was checked for
      a second segment at `0xd0000`. Since 2026-12-19 it builds on
      the Japanese release too: the same hooks found through
      `gamever.py`, the national team's two in that build's loop found
      by their words, and three Japanese lines new or completed.
      Built and read back
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#restored-scenes),
      [`EVSDATABIN_FORMAT.md`](DOC/EVSDATABIN_FORMAT.md#dialogue-categories))
- [x] Which stars become free agents, traced in the code: every July
      each computer club with more than 21 players releases up to 3,
      first those whose contracts have run out and who are too weak
      for its rank (entry 6's table 0, now decoded, against a point
      from the player's rank and age). So a star of rank 12 to 14 is
      released only once he has aged past his peak at one of the
      biggest clubs (club rank 26 to 31), and a rank 15 player never
      is; every year start retires the pool. `transfer-stars`'s top
      band can therefore show ranks 12 to 14, rarely
      ([`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#how-players-join-and-leave-the-pool),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#transfer-stars))
- [x] The readers of your club status that `world-standing` leaves
      alone, traced in the code: every call of `pwkTeam_Status`,
      `pwkTeam_GetMyClubRank` (status ÷ 2,047) and
      `pwkUnkei_GetClubStatus`. What the task called the supporters'
      club is the supporter complaints: three of their nine kinds grow
      when your status outruns your access, attractions and titles. The
      club rank sets the salary a player asks, a renewal's raise, the
      crowd, contract years, whether a club releases a player to your
      scouts and two visiting trainers; the status also gives four
      sponsors a fee rise in a boom
      ([`ECONOMY.md`](DOC/ECONOMY.md#who-reads-your-club-status),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [x] `world-standing` gates every reader of your club status: each
      reads the lower of your status and the status your world rank
      gives, so a club must be big on both (Nexxus's choice). The 14
      calls in the executable, the scouts' refusal, the growth
      sponsors' tests and the Sponsor screen's condition; checked by
      emulation and built on both releases (13 calls on the Japanese
      release, whose season tickets don't read your status)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [x] `retail-text` and `owner-pronouns` build together on lite (one
      `MES.PAC` repack for both; every PAL lite build had stopped with
      "switches clash"), and `retail-text` patches every `PRELOAD` copy
      of the files it changes without `--copies`: the `SIMLOCALMEM`
      name copies and the `STATIONMES` translations, whose packs it
      rebuilds ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#with-retail-text),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#retail-text-fixes))
- [x] `pattern-variants` and `basic-combinations` joined lite's
      `match-fixes` (Nexxus's choice, 2026-12-20), ending the
      `combination-candidates` group: 27 pattern alternatives and
      11 basic records the retail game never loads now play in every
      edition, eight of them from repaired scripts since 2026-12-24
      (Nexxus's idea), after a nameless one sent its ball holder
      backwards. They joined on the code's evidence; the distance limits
      that looked as if they might stop the alternatives are 0 in them
      and in most of the game's own patterns, and 0 skips the check
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-unused-combinations))
- [x] `more-patterns` in max's `balance` (Nexxus's choice, 2026-12-20):
      measured with `combiwatch.py` and `force-patterns` that the zone
      and slot test, not the try or the roll, keeps patterns rare, then
      doubled the tries. The wider start zones it also had upset the
      real combinations, and came out again (Nexxus's report,
      2026-12-24) ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [x] `long-matches` in max's `balance` (Ohayoghurt's idea; Nexxus's
      choices, 2026-12-22): 3-minute halves in 3D matches, and two
      attacks in each long window of a simulated match, after tracing
      the match length byte and the simulator's step table
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#match-length))
- [x] `sim-ratings` in max's `balance` (Nexxus's choice, 2026-12-22):
      traced both rating formulas, then made a simulated match's ratings
      follow the 3D rule from a base 0.6 lower
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#match-ratings))
- [x] `goal-limit` in `match-fixes`, so in every edition (Nexxus's
      question and choice, 2026-12-24): traced why the official result
      counts at most nine goals a side, so that a 10-9 win is recorded
      as a 9-9 draw, and raised the limit to 32
      ([`RAM_MATCH.md`](DOC/RAM_MATCH.md#the-nine-goal-limit))
- [x] The randomizer, `randomize.py` (Nexxus's plan, 2026-12-11): a run
      string that rebuilds the identical LMASTER full disc, with eight
      parts to turn on or off (squads, leagues, abilities, fixtures,
      sponsors, kits, managers, economy), and a Randomizer tab in
      `editor.py` ([`RANDOMIZER.md`](DOC/RANDOMIZER.md))
- [x] `rapid-improvements` in `training-fixes`, so in every edition
      (Nexxus's choice, 2026-12-24): full backs, centre backs, side and
      attacking midfielders grow in their own position's abilities, as
      the table had each pair's rows swapped
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#rapid-improvement))
- [x] `real-levels` in max's `balance` (Nexxus's idea and choices,
      2026-12-24): 1,357 real players rise to the made-up greats' level,
      each position on its own scale, with 80 main positions corrected
      and 183 players fading when they really did
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-levels))

- [x] `backward-runs` in max's `balance` (Nexxus's choice, 2026-12-24,
      for 0.12.0): traced the carrier's Keep and ADribble decisions,
      found two ways the game sends a player back toward his own goal
      with the ball, and closed both on both releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [x] `reach-ball` in max's `balance` (Nexxus's choice, 2026-12-24, for
      0.12.0): traced why a ball's holder circles it, and sends him to a
      still ball out of his reach, on both releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#why-the-holder-circles-the-ball))
- [x] `marker-recover` in max's `balance` (Nexxus's choice, 2026-12-24,
      for 0.12.0): traced how a marker loses his man and why he stays
      lost, and lets him find the man again, on both releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#how-a-marker-loses-his-man))
- [x] `helper-steps-up` in max's `balance` (Nexxus's choice, 2026-12-24,
      for 0.12.0): traced who closes down the ball carrier, and lets a
      helper take over when the first defender is beaten, on both
      releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#who-closes-down-the-ball-carrier))
- [x] `onside-runs` in max's `balance` (Nexxus's choice, 2026-12-24, for
      0.12.0): traced how a forward holds the offside line, and sends one
      who has strayed offside back level with the last defender, on both
      releases
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#how-a-runner-holds-the-offside-line))

## The end point

Every folder of `DAT/` has a doc and a tool, and the game code is mapped.

- [x] `DATA.CVM` decrypted and the disc extracted, and the archives and
      tables parsed (BINPAC, KC@P, PRSH, `PackData`, `TBB1`/`TBL1`)
      ([`DATA_CVM_EXTRACTION.md`](DOC/DATA_CVM_EXTRACTION.md),
      [`PAC_FORMAT.md`](DOC/PAC_FORMAT.md))
- [x] Game code: about 12,600 symbols, the overlays and their loader, the
      developers' field table, C++ classes
      ([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md))
- [x] Every `DAT/` folder has a doc and a tool, the Japanese release is
      extracted and read through `gamever.py`, and `regress.py` checks it
      all ([coverage table](GOALS.md#coverage-of-datacvm),
      [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md),
      [`README.md`](README.md#how-the-tools-fit-together))
- [x] The runtime memory map for RetroAchievements sets: where the game
      keeps its data while it runs (EE RAM addresses, root pointers,
      overlay and heap placement, the mode, demo and launcher
      indicators, save and load behaviour, and the match, club, season
      and event data), read from the game code and checked twice
      ([`RAM_MAP.md`](DOC/RAM_MAP.md),
      [`RAM_MATCH.md`](DOC/RAM_MATCH.md),
      [`RAM_CAREER.md`](DOC/RAM_CAREER.md),
      [`RAM_SEASON.md`](DOC/RAM_SEASON.md))
- [x] `ramcheck.py` checks that map against a running PCSX2 over PINE or
      a save state's memory dump, and writes its rows as
      RetroAchievements code notes
      ([`RAM_MAP.md`](DOC/RAM_MAP.md#for-achievement-authors))
- [x] Three `GAME/` leftovers settled: `TEAM.TMB` read (441 records of a
      name, a 3-letter code and 23 numbers, checked by the new `tmb.py`),
      `BACK_MATCH.TBB`'s six tables written out, and
      `TACTICS_PLAYBOOK_EDIT.TBB` shown to be one six-value cycle that the
      loader stores and no code seen reads. None of the three, nor
      `EFFECTS.DAT` and `TRAINING.DAT`, is named anywhere in the
      executable or the overlays
      ([`GAME_DIR.md`](DOC/GAME_DIR.md#files-nothing-is-known-to-read))
- [x] The stadium collision files read: the 27 `SHADOWCOLLI.PAC` and 38
      `WALLCOLLI.PAC` entries and `TEST3D/SHADOWCOLLI.LBI` are echidna
      link bundles of triangles (7,218 in all), checked by the new
      `lbi.py`. The SNR2 header's `0x20`, `0x24`, `0x30` and `0x38` fields
      are explained from the loader, and `AI_PARAM.BIN` is shown not to be
      a copy of the built-in tuning table (its source file is
      `fb_aiparams.cpp`)
      ([`LBI_FORMAT.md`](DOC/LBI_FORMAT.md),
      [`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#header),
      [`GAMEDATA_FORMAT.md`](DOC/GAMEDATA_FORMAT.md#ai_parambin))
- [x] Link bundles and the cut-in blocks: the echidna link-bundle format
      is used only by `.lbi` data (no other file or BINPAC entry is one),
      the `ROUTEBOX` `RBD0` trailer is a big-endian u16 array with a
      header, the cut-in pack's `BMT1` blocks are splines of 0x40-byte
      points (checked by `packdata.py cutin`), and `CIB0` has a partly
      read header
      ([`GAME_DIR.md`](DOC/GAME_DIR.md#the-cut-in-packs-cib0-and-bmt1-blocks),
      [`LBI_FORMAT.md`](DOC/LBI_FORMAT.md#where-the-format-is-used))
- [x] Answered "Still unknown" items stay a reader's check, not a lint
      (2026-12-03, Nexxus's choice). A rule was tried over all 297 items
      of the `DOC/` lists: flag an item whose addresses the same doc's
      confirmed table, a line marked **confirmed**, or another doc
      confirms. It found 4, 8 and 5 items, none of them answered: the
      items ask what a known address does, or share a number used for
      something else. So `doclint.py` keeps to links, commands,
      disassembly claims and style, and a person removes an answered
      item
- [x] `combiwatch.py` and `ramcheck.py` exit 1 when they print their
      usage, as the other tools do (`combiwatch.py` exited 0 with no
      arguments, `ramcheck.py` 2), and their usage text opens with
      `Usage` like the rest
- [x] `sles_disasm.py callers` (Nexxus's request, 2026-12-11): every
      jal and j to a function of the executable, every lui pair that
      loads its address, the data words that hold it, and the overlays'
      relocations to its name. A site past an unnamed function's start
      is shown as that function's, not the symbol below it, so the
      `mDifficulty` reader comes out as the unnamed 0x24b1e8
      ([`README.md`](README.md#tools))
- [x] The Japanese `GAMEPRG.REL` in Ghidra (2026-12-13): every
      import, label and method of `snr2.py ghidra`'s table gets its
      name, the 1,232 `fb::` functions as on PAL, so the Japanese
      code reads the same way. The two overlays' imports differ in
      eight PAL names and two Japanese ones
      ([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#reading-an-overlay-in-ghidra))
- [x] The executable and an overlay in one Ghidra program (2026-12-19):
      `sles_disasm.py ghidra` writes the executable's 15,050 names,
      `snr2.py ghidra --base` links an overlay at its load address as
      the game's linker does, and `AddOverlay.java` adds it beside
      `SLES_541.51`. With `GAMEPRG.REL` at `0xc75000`, every one of the
      overlay's 4,491 calls into the executable lands on a named
      function, so the decompiler follows them into the executable's
      code. `snr2.py` stays as the overlay parser and the images'
      exporter, and only its `dis` is to be retired later (Nexxus's
      choice, 2026-12-19)
      ([`SNR2_FORMAT.md`](DOC/SNR2_FORMAT.md#the-executable-and-an-overlay-in-one-program))
- [x] `EDIT_PLAYER.TBB`'s last tables: 29 scales and sums the position
      aptitudes for one, two or three position cells, and 30 and 31
      choose the skills and the weakness the player editor's comment
      names, by main position; this confirms the order the
      `player-editor` switch's comment fix follows. `emblem.py` labels their rows and columns for the Player editor
      tab ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-aptitude-blend-table-29))
- [x] The match engine's sections of `PBDATA_FORMAT.md` (the player
      parameters, who reads each, the kick kinds, the tendencies and the
      computer's substitutions, about 650 lines) moved to a doc of their
      own, linked from `GAME_DIR.md`, with every link to their anchors
      updated (Nexxus's choice, 2026-12-13)
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md))

## Tests in PCSX2

Confirmed in the game; each result is recorded in the doc linked.

- [x] The restored October tour of the Facilities Dept. (record 383)
      on `LMAST-test-cutscenes2.iso`, a Max Nexxus build (Nexxus's
      report and screenshot, 2026-12-22): it plays under the header
      "Secretary's report", with the secretary's name, face and text,
      after the scene-kind and title fixes
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#restored-scenes))
- [x] A retail career converted to the third tier with `save.py
      convert` (Ohayoghurt's Let's Play career, `LMAST-test-omnibus2.iso`,
      Nexxus's report, 2026-12-20): it loads on turn 95, and past the
      July roll-over the second divisions and the tiers have their sizes,
      the tier clubs their leagues, and it saves and loads
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#converting-a-career-to-the-third-tier))
- [x] `LMAST-test-teamstats2.iso`, a classic build (Nexxus's report,
      2026-12-18): the Team Stats page with all its rows
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#team-stats))
The developer launcher's empty tests and SPANVERSE TEST leave on their
button: 3D TEST, TOUMURA TEST and MANA PLAN TEST on ✕, INOUE TEST on ✕
with L1 and R1 held, SPANVERSE TEST on ✕ (Nexxus's report,
2026-12-15; the entries that still fail are in `TODO.md`)
([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher)).

- [x] LMASTER Mod 0.9.0 max in English (Nexxus's reports, 2026-12-14
      and 15): the retail adidas board, the title banner in the other
      languages, the stadium boards by sponsor tier with the rival's
      own, the lower cups' brackets, `crest-layers`' extra crest
      elements, the cut transfer-fee tiers, an English season's
      fixtures, fresh computer clubs, `injury-odds`' long injuries, the
      generated keeper kits, the kit suppliers' rounded fees, the two-
      and nine-month injury lines, 12-digit money on the other screens,
      `pattern-repeats`, the match policy by eye, sponsor eras over a
      career, the computer clubs' sponsors and kit makers, and the youth
      academy's charisma comment
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`UID_LIMITS.md`](DOC/UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3),
      [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#editing),
      [`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#rounding-the-fees),
      [`INJURIES.md`](DOC/INJURIES.md))
- [x] `LMAST-test-omnibus.iso` (Nexxus's report, 2026-12-14): the
      `nexxus-streams` texts of `lmaster-max-nexxus` work
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-drako-streams))
- [x] `LMAST-test-classic.iso` and the retail disc (Nexxus's report,
      2026-12-14): a career moves between LMASTER classic and the
      retail disc both ways, which covers lite's promise and
      `modern-badges`' too
      ([`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md#checks-in-the-game))
- [x] `LMAST-test-classic.iso` (Nexxus's report, 2026-12-14):
      `--mod rested-clubs` keeps the computer clubs' players fresher
      late in the season, with a spring career save
      ([`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#computer-clubs-fatigue))
- [x] `LMAST-test-launcher.iso`, the retail disc with `--mod launcher`
      only (Nexxus's report and screenshot, 2026-12-11): IWASAKI TEST,
      which went straight back, now opens the create-a-club menu of a
      new career
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#why-entries-go-straight-back))
- [x] `LMAST-test-intro.iso`, a max test build (Nexxus's report and
      screenshots, 2026-12-10): the intro screens work; the shirt
      numbers in Roboto Condensed on the tactics screen, the lone 4
      centred; the detail page's badges, a forward showing FW; the
      squad, transfer and scout lists' GK, DF, MF and FW and the staff
      (manager, assistant, physical and goalkeeper coaches, youth
      manager, scout), captain and set-piece badges, also on the
      tactics screen in a match (the `PRELOAD` copies)
      in the new letters
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#intro-screens),
      [`ICON_SHEET.md`](DOC/ICON_SHEET.md#tested-in-pcsx2))

- [x] Sponsor fees rounded to £20,000 (`sponsor-rounding`) for the
      main sponsors and sub-sponsors, on `LMAST-test-alltests.iso`
      (Nexxus's report, 2026-12-05)
      ([`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#tested-in-pcsx2))
- [x] Sponsor eras on the first Sponsor screen (Nexxus's report,
      2026-12-05): Africmap Airways showed its era-1 rating ("Bad")
      and its description without the performance sentences. The
      screen's "Operation" turned out to be the negotiation's column,
      not the rating
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-eras))
- [x] The runtime memory map's roots, the heap table, the overlay
      registry and the career work buffer, read from five career save
      states, and then the module table, the demo flag, the match object
      (flags, team ids, competition, clock) and the engine pointer, read
      from ten save states from the init screen to a quick-mode match,
      and then the goal tally, the state word and the half-time and
      full-time hand-over of the score words, from eight states of one
      career match, and a VS match with a custom team played into extra
      time (state word, tally rows, added time, extra time, the end
      screens), a shoot-out in the same VS mode, and an injury-time goal in a
      second career match, and the half-time tactics screen
      (the score words are a snapshot written when it is set up)
      ([`RAM_MAP.md`](DOC/RAM_MAP.md#tested-in-pcsx2),
      [`RAM_MATCH.md`](DOC/RAM_MATCH.md#tested-in-pcsx2))

- [x] Edits through the writers: the player database, squads and clubs,
      free agents, regulations, kits, training, facilities, messages, a
      starting crest, a PR event
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#tested-in-pcsx2))
- [x] England's first division at 22 clubs over two seasons
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#where-the-clubs-come-from))
- [x] The disc rebuilds, saves edited and copied, cards written by
      `ps2mc.py`
      ([`REBUILD.md`](DOC/REBUILD.md))
- [x] The tactics pitch reads `CSE/`, not `TACTICSPITCH.PAC`
      ([`PRELOAD_DIR.md`](DOC/PRELOAD_DIR.md#tacticspitchpac-is-loaded-but-not-used))
- [x] By ear: the music, opening, crowd, chants and effects banks
      ([`AUDIO_DIR.md`](DOC/AUDIO_DIR.md))
- [x] Virtua Pro Football loads an edited `pmplayer.bin`; `--mod
      vpf-positions` no longer lights the goalkeeper box for an imported
      forward
      ([`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md#editing))
- [x] The LMASTER switches marked tested, each on its test disc,
      including the third tier over a German season, the real names, the
      2005-06 grounds and a season on LMASTER max
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] A Japanese disc built with `--mod third-tier` boots, starts a
      career, saves and loads
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc))
- [x] LMAST Realism's pictures on a `--mod realism` disc, mini logos
      included, and `svr.py`'s textures in the crest, badge and sponsor
      packs
      ([`TEXMAP.md`](DOC/TEXMAP.md#putting-the-pack-on-the-disc-apply))
- [x] Widescreen newspaper pages; `modern-font`, `title-banner` and
      `random-sponsors` on the screens and clubs checked so far
      ([`WIDESCREEN.md`](DOC/WIDESCREEN.md#newspaper-pages),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [x] LMAST Realism's `Fixes`, `Adboards` and `Leagues` pictures on a
      `--mod realism` disc, the CSP ones included (Nexxus's report,
      2026-11-19)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#lmast-realism-on-the-disc))
- [x] The eras group in the game on `LMAST-test-3b.iso` (Nexxus's states,
      2026-11-19, read with `p2state.py`): third-tier clubs in era 1 with
      the plan's managers and kits, the sponsors falling with the club's
      tier, each shirt's logo being its sponsor number's, and (reports
      earlier the same day) the computer clubs' kits, the keeper kits and the
      club-creation presets
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-kits))
- [x] On a release build (`LMAST-test-0.iso`, no offset) a group-0 club
      keeps its retail manager and the opening playoffs are unchanged
      (Nexxus's state, 2026-11-19, read with `p2state.py`)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras))
- [x] `--mod tier-menu`'s main leagues on `LMAST-test-tiermenu6.iso`
      (Nexxus's screenshots, 2026-12-03): a Rotherham player from club
      info shows the English League 1 block, a Cottbus player the 2nd
      German League's ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] `--mod tier-menu`'s tier Records on `LMAST-test-tiermenu5.iso`
      (Nexxus's screenshots, 2026-12-03): the 3rd German League lists its
      made-up records from Essen, Oberhausen and Trier, and the 2nd German
      League its retail ones
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] `--mod tier-menu` on `LMAST-test-tiermenu4.iso` (Nexxus's
      screenshots and save states, 2026-12-03, German career): each
      nation's third tier opens a league's pages with its own badge,
      after the states showed the pages come from the menu slot
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu))
- [x] `--mod computer-subs` on `LMAST-test-subs.iso` (Nexxus's report,
      2026-12-03, own side on auto game plan): a lightly injured player
      came off with a tired one around the 80th minute, so the auto game
      plan runs the same routine
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#the-computers-substitutions))
- [x] The player editor's legends (Nexxus's report, 2026-12-03): a
      player built in the editor and named after a *Captain Tsubasa*
      legend, and one named Beckenbauer, became the legend
      ([`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#the-legends))
- [x] LMASTER Mod 0.7.0 max over a German season (Nexxus's report,
      2026-12-05): the coach's training plan for the condition policy, a
      much stronger club's tactics, `press-tendency` by eye, the widescreen patch on a
      modded disc, the title banner in German, the youth academy's
      charisma comment, the third tier's Information menu, Oliver Kahn,
      relegation by this season's table, the modern font, LMAST
      Realism's pictures, `fresh-clubs`, the camps' cost and 12 digits
      of money
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`WIDESCREEN.md`](DOC/WIDESCREEN.md))
- [x] LMASTER 0.8.0 (Nexxus's report, 2026-12-11): `through-balls`,
      `dribble-touchline` and `chase-nearest` work in career matches
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#tested-in-pcsx2),
      [`MATCH_AI.md`](DOC/MATCH_AI.md#tested-in-pcsx2))
- [x] A new LMASTER max career on `LMAST-test-090rc1.iso` (Nexxus's
      states, report and screenshots, 2026-12-11): your world position is
      0 through the opening playoffs and 459th, last, from the year end
      that follows them (`start-bottom`); Nexxus Drako Gaming's logo on
      your kit and both Nexxus sponsors' boards at your ground
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
