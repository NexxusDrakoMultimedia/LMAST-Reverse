<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# The LMASTER Mod

The LMASTER Mod puts back content the PAL release cut, fixes what it
left broken, and offers a few improvements and harder-economy options.
Every change is a separate switch of `SRC/patch_disc.py`, so it can be
built into a disc image and tested in PCSX2 on its own. The switches are
grouped, and the groups make up four editions: LMASTER lite, classic,
full and max.

This doc is the home of every switch, group and edition: what it does in
the game, what it changes (files or code), the option that selects it,
and how it was tested. The tables are `SWITCHES`, `GROUPS`, `LITE_GROUPS`,
`CLASSIC_GROUPS`, `FULL_GROUPS` and `EDITIONS` in `patch_disc.py`;
`python SRC/patch_disc.py switches` prints them, and `regress.py` keeps
that output as the check `patch_disc_switches`. The Japanese release is
covered in [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md). Release notes
and upgrade notes for players are kept in the LMASTER-Mod repository, not
here.

## The switch levels

The switches come in three levels, and `--mod` takes a name of any
level:

1. **Editions**: `lmaster-lite` (also `lmaster`), `lmaster-classic`,
   `lmaster-full` and `lmaster-max`, each a list of groups, and
   `lmaster-max-nexxus`, Nexxus's stream build ([below](#nexxus-drako-streams)).
2. **Groups**: features that each work alone. Every switch is in
   exactly one group.
3. **Switches**: one feature each. Parts that need each other are one
   switch (the third tier's five parts are `third-tier`), and machinery
   is no switch: `third-tier` turns on `mod-saves` itself.

Two switches may write the same bytes (`sponsor-offers` and
`world-standing` share a routine), but never different bytes to the
same place: `patch_disc.py` stops the build and names both, since the
later write would otherwise win without a word. Such a pair is one
feature and belongs in one switch.

| Group | Switches | Lite | Classic | Full | Max |
|---|---|---|---|---|---|
| `training-fixes` | camp-types, camp-cities, camp-santiago, camp-clubs, drill-names, match-aptitudes, rapid-improvements, salesman-items, training-plan | yes | yes | yes | yes |
| `injury-fixes` | injury-value, injury-row | yes | yes | yes | yes |
| `restorations` | injury-lines, sponsor-negotiation, mobile-site | yes | yes | yes | yes |
| `club-fixes` | season-status, pr-cycle, overseas-pop, cup-last16, moving-boards, rested-clubs, crest-layers, sponsor-rounding, preseason-repeats | yes | yes | yes | yes |
| `match-fixes` | rival-manager, press-tendency, computer-subs, match-policy, strong-tactics, through-balls, dribble-touchline, chase-nearest ([below](#throw-ins-and-chases)), pattern-repeats, pattern-variants, basic-combinations ([below](#the-unused-combinations)), vpf-styles, vpf-positions, goal-limit | yes | yes | yes | yes |
| `text-fixes` | retail-text ([below](#retail-text-fixes)), owner-pronouns ([below](#owner-pronouns)) | yes | yes | yes | yes |
| `title-screen` | title-banner ([below](#title-banner)), credits ([below](#credits)), intro ([below](#intro-screens)) | yes | yes | yes | yes |
| `leagues` | league-balance, national-cups, third-tier | – | – | yes | yes |
| `names` | real-names, own-stadium ([below](#real-names)) | – | yes | yes | yes |
| `stadiums` | real-grounds, sponsor-boards ([below](#stadiums)) | – | yes | yes | yes |
| `stadium-capacity` (title "Stadium capacity") | special-stadium ([below](#stadiums)) | – | – | yes | yes |
| `graphics` | realism ([below](#lmast-realism-on-the-disc)), modern-font ([below](#modern-font)), modern-badges ([below](#modern-badges)), wide-money ([below](#wide-money)) | – | yes | yes | yes |
| `eras` (title "Club and sponsor eras") | club-eras ([below](#club-eras)), club-kits ([below](#club-kits)), sponsor-eras ([below](#sponsor-eras)) | – | yes | yes | yes |
| `players` (title "Edit players") | player-editor ([below](#the-player-editor)), import-legends ([below](#legends-for-imported-players)), legend-accents ([below](#legend-names-with-accents)) | – | yes | yes | yes |
| `information` (title "Information menu") | team-stats ([below](#team-stats)), player-popularity ([below](#player-popularity)) | – | yes | yes | yes |
| `full-fixes` (title "Fixes for separate saves") | salesman-coach ([below](#status)) | – | – | yes | yes |
| `cut-scenes` (title "Restored scenes") | cut-scenes ([below](#restored-scenes)) | – | – | yes | yes |
| `saves` | mod-saves | – | – | yes | yes |
| `easter-eggs` (title "Easter eggs") | nexxus-sponsors ([below](#nexxus-sponsors)) | – | – | yes | yes |
| `sponsor-variety` (title "Sponsor variety") | sponsor-shuffle ([below](#sponsor-offers)) | – | yes | yes | yes |
| `harder-economy` | facility-tiers, wider-tickets, dearer-ads, sponsor-fees, tv-fees, season-demand ([`ECONOMY.md`](ECONOMY.md)) | – | – | – | yes |
| `balance` | injury-odds, overseas-bases, transfer-fees, slow-reputation, fanbase, merch-costs, pr-costs, camp-costs, tour-costs, fresh-clubs, sponsor-offers ([below](#sponsor-offers)), world-standing ([below](#world-standing)), transfer-stars ([below](#transfer-stars)), full-growth ([below](#improvements)), more-patterns ([below](#improvements)), long-matches ([below](#improvements)), sim-ratings ([below](#improvements)), real-levels ([below](#real-levels)), backward-runs ([below](#improvements)), reach-ball ([below](#improvements)), marker-recover ([below](#improvements)), helper-steps-up, onside-runs ([below](#improvements)) | – | – | – | yes |
| `even-balance` (title "Even balance") | start-bottom, top-flight-floor ([below](#improvements)) | – | – | yes | yes |
| `test-tools` | skip-tutorial, launcher, force-patterns | – | – | – | – |
| `nexxus-streams` (title "Nexxus Drako streams") | nexxus-commentator, nexxus-rival, nexxus-arena ([below](#nexxus-drako-streams)); only in `lmaster-max-nexxus` | – | – | – | – |

**Merged switches** (Nexxus's choice, 2026-11-19). Switches that needed
each other are one switch, as the rule above says, so five old names
became two and one was folded in. Every old name still works as an
alias, but it now builds the whole merged switch:

| Switch | Was | What an old name now builds |
|---|---|---|
| `club-kits` | `random-sponsors`, `kit-eras`, `kit-standards`, `sponsor-tiers` | all four parts together (the four sections [below](#club-kits)) |
| `transfer-fees` | `transfer-fees`, `fee-tiers` | the fees twice as high and the fees by player rank |
| `club-eras` | `club-eras`, `tier3-eras` | the managers; `tier3-eras` is no switch, the eras take the third tier's clubs (teams 442 to 459) whenever `third-tier`, `club-eras` and `club-kits` are all on |

A build line that named only some of the parts now gets all of them, so
a disc built with `kit-eras` alone is no longer the same disc. Built with
`lmaster-max`, the merged switches give the same disc byte for byte as
the separate ones did (checked 2026-11-19, with `--test-build`).
`lmaster-max` is still `lmaster-full` plus the two difficulty groups:
the merged `transfer-fees` stays in `balance`. On 2026-12-03 the test
switch `tier-menu` was folded into `third-tier` the same way
([below](#the-third-tier-in-the-information-menu)).

## The LMASTER seed

Every random choice in LMASTER classic, full and max comes from one 32-bit seed,
`0x31031996` (Nexxus's choice, 2026-11-19), so a build is the same every
time, on any machine and any Python. LMASTER lite has no random choices and
does not use it. `lmseed.py` holds the seed and a small generator of its own
(mulberry32), because Python's `random.shuffle` and `sample` may change
between versions. Each use has its own stream, from the seed and a name
(`lmseed.stream("sponsor-boards", 7)`), so adding a use never moves another's
numbers. The uses:

| Use | Switch | What the seed decides |
|---|---|---|
| `sponsor-boards` | `sponsor-boards` ([below](#stadiums)) | each ground's 12 advert boards |
| `random-sponsors` | `random-sponsors` ([below](#random-sponsors)) | the three multipliers of the sponsor and supplier hash the game's code runs |
| `club-eras`, one stream per tier | `club-eras` ([below](#club-eras)) | the order of the clubs inside each tier, so which club gets which manager is not just by rank |
| `kit-eras` | `kit-eras` ([below](#kit-eras)) | the designs and colours of each club's six kit variants: the shirt and shorts designs from the supplier's lists, and the away colours |
| none of its own (the `random-sponsors` stream) | `sponsor-tiers` ([below](#sponsor-tiers)) | nothing new: its pick runs on the first two multipliers of the `random-sponsors` stream, from a slice of the sponsors instead of all 199 |
| `keeper-kits`, one stream per club | `kit-standards` ([below](#kit-standards)) | which of the colour schemes of `UNIFORM_GK.TBB` a converted club's keeper kits take |
| `sponsor-eras` | `sponsor-eras` ([below](#sponsor-eras)) | the two odd multipliers of the step hash the game's code runs, so which sponsors rise and fall in each era |
| `kit-standards`, one stream per club | `kit-standards` ([below](#kit-standards)) | the collar, the number design and the emblem pair of each of a club's six variants, each rolled on its own, and whether the away kit takes the home kit's value |

`python SRC/lmseed.py selftest` checks the generator's known answers (a
change would change every build) and that the sponsor hash still draws every
sponsor and supplier over 20 seasons with no club keeping both.
Changing the seed or the generator changes the sponsors, the boards, the
managers, the kits and the sponsors' ratings of every Classic, Full and Max disc, so it needs a new disc, not a patch of
an old one.

The [randomizer](RANDOMIZER.md) does this on purpose: `patch_disc.py
--reroll` gives the sponsors', the kits' or the managers' streams a run's
own seed. Two more streams exist only for it: `kit-swap`, which deals the
clubs' starting kits out again, and `fixtures`, which changes the clubs'
places in the fixture lists. The multipliers of `random-sponsors` and
`sponsor-eras` have to spread the sponsors well, and a draw that doesn't
is passed over; LMASTER's own seed passes at the first draw.

**Which edition a switch goes in** (Nexxus's rule, 2026-11-01, made exact
2026-11-21): lite is the bug fixes and the restorations of cut content,
nothing else: no balance changes (those are max's) and no graphical changes
or other improvements (those are full's). A fix or restoration also has to
leave a retail career already in progress safe: where it changes something
the save still depends on, the next time the game uses that thing it must
work with either the old or the new behaviour, with no chance of
corruption. A fix that may break such a save stays in full, whose careers
go to their own folder. Lite keeps the retail save folders, so a career must
carry on under it as on the retail disc, and since 2026-12-05 the
other way too (Nexxus's choice): a career saved on a lite disc must
load and play on the retail disc, so a lite switch stores no value
outside the retail game's ranges and no flag only the mod clears.
Of the three lite switches that put in question, `mobile-site` and
`crest-layers` pass and `salesman-items` failed for its special coach,
whose saved flag the retail disc never clears (traced 2026-12-05;
[`SAVE_SAFE_EDITION_PLAN.md`](SAVE_SAFE_EDITION_PLAN.md#lite-under-the-new-rule)),
so the coach became `salesman-coach`, in the full-only group
`full-fixes` (Nexxus's choice, 2026-12-05). A fix that fails the rule
goes there.
LMASTER classic follows the same rule: every group it adds to lite is
safe both ways, and a later switch that is goes into classic by default
([`SAVE_SAFE_EDITION_PLAN.md`](SAVE_SAFE_EDITION_PLAN.md#decisions)).
The title banner is lite's one
deliberate exception to "nothing graphical": it names the edition and
version a disc was built from (Nexxus's request, 2026-11-13), and it is in
every edition.

The 2026-11-21 pass over every switch with that rule moved two to
other editions and regrouped two. `injury-lines` (the cut "two months" and
"nine months" lines: a code bug and the restored text, computed from the
remaining days on the fly and stored nowhere) went from full into lite, and
`sponsor-negotiation` and `mobile-site`, which restore cut content too (the
main-sponsor negotiation and the Renew Mobile Site PR event; Nexxus's
word, 2026-11-21: bug fixes and restorations are both lite), moved from
`club-fixes` into the `restorations` group with it, all three in every
edition. `national-cups` (it moves the national
cups' fixtures a turn, the schedule data a loaded career rebuilds its
fixtures from, as `league-balance`'s changes do) from lite into full, with
`league-balance` in the `leagues` group. Every other lite switch changes
numbers, text or code the save does not store. The one close case is
`camp-types`: the save keeps a booked camp's type number, copied from
`CAMP_LIST` at booking (**confirmed** in the booking code and the save's
field list, 2026-12-01), so a camp booked before the switch runs once as
it was booked, the next type's training, and every later booking uses
the fixed type: the old or the new behaviour, no corruption
([`CAMP_FORMAT.md`](CAMP_FORMAT.md#editing)).

LMASTER classic (built 2026-12-05, Nexxus's plan) is lite and every
group of full that keeps a career's save as the retail game has it,
both ways: the real names, the real grounds and sponsor boards, the
graphics, the club eras, the edit players and the sponsor shuffle,
54 of full's 64 switches. Its careers stay in the retail folders, and a
career moves between it and the retail disc either way (tested in
PCSX2: Nexxus's report, 2026-12-14,
[`SAVE_SAFE_EDITION_PLAN.md`](SAVE_SAFE_EDITION_PLAN.md#checks-in-the-game)).
Of the nine it
leaves out, six change the save's layout or folders, or store what the
retail disc can't handle: `third-tier`, `league-balance`,
`national-cups`, `special-stadium` (group `stadium-capacity`),
`salesman-coach` and `mod-saves`
([`SAVE_SAFE_EDITION_PLAN.md`](SAVE_SAFE_EDITION_PLAN.md#the-proposed-edition)).
The other three are full's by Nexxus's choice: `nexxus-sponsors`
(group `easter-eggs`), and `start-bottom` and `top-flight-floor` (group
`even-balance`, 2026-12-13).
LMASTER full is classic, the third tier, the balanced league schedules, the
national cups a turn earlier, the Special stadium at 100,000, the
special coach's fix, the modded disc's own saves, the Nexxus sponsors
and the two balance switches that only even out the retail game; LMASTER max adds the two
difficulty groups, `harder-economy` and `balance` (Nexxus's split,
2026-10-27). Before that date `lmaster-full` held what `lmaster-max`
holds now, so a test report from before it that names a full disc means
today's max.

Full and max always include `mod-saves`, so their careers and VS data go
to their own memory-card folders and never mix with the retail game's
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#separate-saves-for-a-modded-disc)).
Full's careers go to `BESLES-54151-Fnnn` and max's to `-Mnnn`:
`mod-saves` takes `M` whenever a difficulty switch is on, since a career
from a disc whose economy and injuries work differently isn't one to
load on another. The VS data of both goes to `BESLES-54151-Vnnn`, as a
VS team is the same on either. `G` and `C` stay the retail game's
career and VS folders, which lite and classic use too. The tutorial skip and the developers' launcher
are test tools, in no edition.

`patch_disc.py switches` prints the tree. The editor's Build disc window
draws it too, and the build command it shows names the highest levels
that fit (`patch_disc.mod_names`: `--mod lmaster-max,skip-tutorial`, or
`lmaster-full,balance` and single switches when a group is partly
ticked); [`USAGE.md`](../USAGE.md) describes the window's controls. A
disc built with the level names is byte for byte the one the switch lists
built (checked on `LMAST-test-full-germany.iso`, 2026-10-27), and a max
disc differs from the earlier full build in the VS letter alone (one
byte, checked on `LMAST-test-max-germany.iso`). A test disc of each
edition (classic, full and max need `--copies` and `--dat` for the real
names, the kits and the grounds, and full and max for the third tier):

```bash
python SRC/patch_disc.py patch "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso" lmaster-lite.iso --mod lmaster-lite
python SRC/patch_disc.py patch "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso" lmaster-classic.iso --mod lmaster-classic --copies --dat DAT
python SRC/patch_disc.py patch "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso" lmaster-full.iso --mod lmaster-full --copies --dat DAT
python SRC/patch_disc.py patch "Let's Make a Soccer Team! (Europe, Australia) (En,Fr,De,Es,It).iso" lmaster-max.iso --mod lmaster-max --copies --dat DAT
```

Rules for an entry:

- Show from the game code or data that the content exists and is cut or
  broken, with addresses, as the other docs do.
- Keep the fix as small as possible and say what it changes.
- Test it in PCSX2 before it counts as restored.
- A restoration that needs new text (a translation into the other EU
  languages, say) says so.
- Compare with the Japanese release, the earlier build
  ([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)). Content it has and PAL
  lacks was cut for PAL; content missing from both was cut before
  release.

## Build manifests

A build is its switches, a few options and the seed, so a small JSON
file can say what a disc or patch holds. `manifest.py` writes it, and
File > Build disc writes one beside the patch (or the image, when there
is no patch) as `<name>.manifest.json`. It answers "which build were you
on?" in a bug report, rebuilds the same disc, and shows in plain words
what a build changes from the retail game.

| Field | Holds |
|---|---|
| `edition` | Lite, Full, Max or Custom (`patch_disc.edition_title`) |
| `switches` | every switch the build turned on, in table order, with its group and description |
| `options` | the flags a switch reads: `eras-offset`, `skip-nation`, `font` and `realism` (the file or folder name only, not its path), `version`, `test-build`, and a randomized disc's `run` and `reroll` ([`RANDOMIZER.md`](RANDOMIZER.md)) |
| `seed` | the LMASTER seed ([above](#the-lmaster-seed)) |
| `tool` | the repository's commit (a `+` after it when `SRC/` had uncommitted changes) and the version given to the title banner |
| `writes` | with `--log`: each file write `patch_disc.py` printed, with what changed it, the switch it belongs to (`switch`) and how many bytes differ (`--no-writes` leaves them out) |
| `patch` | with `--patch`: the patch's name, size and SHA-256 |
| `source` | with `--vanilla-sha1` (and `--vanilla-redump`): the disc the patch applies to |
| `executable_crc` | with `--log`: the PCSX2 CRC of the built executable, which names the widescreen patch and PCSX2's state folders |

`show` prints it for a person, `changes` lists each switch's writes,
`diff` lists the switches and options two builds do not share,
`rebuild` prints the `patch_disc.py` options that make the same build,
and `check <manifest> --mod <...> [--commit <hash>]` prints `!!` unless
the manifest holds exactly that build, made from that commit with no
uncommitted tools.

**Each write's switch.** `patch_disc.py` prints a line for every write:
the file and, for code, the address and what it is, then what changed
it. A file a switch brings in names that switch (`--mod real-names`),
and when other switches then edit the same file, the line names them
all (`--mod third-tier, real-names, retail-text`; a file of the mod
folder edited by a switch is `<file> + --mod real-names`). A code change
names its switch; a copy (`copy of <file>`) belongs to the write it
copies. `manifest.py` keeps that as each write's `switch` (several
joined by ` + `), with `(edited files)` for the mod folder's own files
and `(disc layout)` for the rest: the table of contents, rebuilt
packs, the disc's size and the executable's copy of `MES.PAC`'s index.
`changes` groups the writes that way, in the switch table's order, and
lists what each changed and the bytes that differ.

File > Build disc saves `patch_disc.py`'s output beside the manifest as
`<name>.build.log` (the logged command ends `> <name>.build.log`) and
passes it to `manifest.py make --log`, with `--patch` when it makes a
patch.

**Releases** (Nexxus's choice, 2026-11-19): the LMASTER-Mod release ships
`manifest-lite.json`, `manifest-full.json` and `manifest-max.json` beside
the patches. They are made with `--no-date`, so building the same release
again gives the same file, and with `--patch`, `--vanilla-sha1`,
`--vanilla-redump` and the build's `--log`, so each ties to its patch, the
retail disc and the executable's CRC, and lists every write with its
switch (Nexxus's choice, 2026-12-01: a reporter's manifest then answers
which switch touched a file through `changes`). The release build
checks each with `check` against what `release.toml` says that edition
builds and the pinned commit, checks that every write names its switch,
and refuses a pin before `0808c3c`, whose `manifest.py` has no `changes`. The wiring is in the LMASTER-Mod repository. The tools commit and seed are what make a
rebuild exact: the same switches on other commits can differ.

## Status

One row for each fix or restoration, and for the candidates still open:
the evidence, the switch and what it changes, and where it stands.
Improvements and the difficulty groups are in [Improvements](#improvements).

| Content | Kind | Evidence | Fix | Status |
|---|---|---|---|---|
| Main sponsor negotiation | cut (stub check) | [`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md) | `--mod sponsor-negotiation` | restored, tested in PCSX2 |
| Sponsor fees off the "Bid" input's £10,000 step (£1,485,000 can't be bid down to £1,480,000) | design that plays badly (the economy factor makes odd fees), in both releases | [`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#rounding-the-fees): 444 of 1,050 main sponsor fees and 790 of 1,050 others over the five economies | `--mod sponsor-rounding` (lite): every candidate's fee rounded to the nearest £20,000 (€30,000) where it is set (`SIMPRG.REL 0x1690c0`, `0x1691c8`, `0x1692d4`, 14 words each; Nexxus's request and choice of step, 2026-12-05) | read back on both releases. **Tested in PCSX2** for the main sponsors and sub-sponsors on `LMAST-test-alltests.iso` (Nexxus's report, 2026-12-05), and for the kit suppliers (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14) |
| Debug menu | developers' switch | `RootMainSeq.sqb` | `--mod launcher` | works, tested in PCSX2. A tool, not part of the mod |
| Kind-6 injuries starting at 1600 | broken data (dropped digit?), in both releases | [`INJURIES.md`](INJURIES.md#the-value-table-0x532cf8): `0x532d70` holds 1600 where 16001 fits | `--mod injury-value`: the u16 at `0x532d70` → 16001 | built; how `calcKegav` uses the table is confirmed, but the effect isn't checked in the game (kind-6 injuries are rare and random) |
| Injury rows past fatigue 1000 | bug (out-of-bounds read) | [`INJURIES.md`](INJURIES.md#the-kind-tables): row 11 for ages 35+ | `--mod injury-row`: the row clamped to 10 in `judgeKegaKind`'s own words (`0x21a08c`, 6 words) | built; checked in a MIPS simulator over 18,018 cases (only the six out-of-bounds ones change), not in the game (rare) |
| "Two months" and "nine months" injury lines | cut before both releases (the Japanese code is the same) | [`INJURIES.md`](INJURIES.md#the-condition-line): `plPinfo_KegaRecoverDaysChno` never returns chno 3 or 6; French, German, Italian and Spanish hold "See Let's Make revised text 0425" | `--mod injury-lines`: the heavy ladder (`0x216e14`, 15 words) gets thresholds 4,000 (two months) and 12,500 (nine months), and messages 4 and 7 of category 200 get text in the four languages, in the placeholders' bytes ([`INJURIES.md`](INJURIES.md#the-two-cut-lines-back-injury-lines)). It adds new text and shows lines the released game never did, so it is in `--mod restorations` (LMASTER full and max), not lite | built (thresholds chosen 2026-10-24). **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): the lines show in English; French, German, Italian and Spanish not seen |
| The travelling salesman's items | unused boost and mismatched boosts, in PAL (the Japanese event table holds the same salesman records, 166–190 byte for byte PAL's, and the switch plans there: [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#patching-a-japanese-disc)) | [`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-salesmans-items): flag 336's boost to the attack patterns (abilities 59–63) is paired with no event, so it never runs, and the special training coach's follow-up (event 190) only rests the squad; the Football Theory Headphones' text promises mental growth but they raise kick strength, tackle and contact strength, and the Lead-Spike Boots' promises power but they raise only crosses | two switches since 2026-12-05 (Nexxus's choice, 2026-10-31; split by Nexxus's choice when lite became save-safe both ways). **`--mod salesman-coach`** (full and max, `full-fixes`): event 190 gets handler type 34, so it sets flag 336 (`SIMPRG.REL 0x1d8cc0`), and event 188 ("the temporary coach's training has waned") clears it 8 turns later (`0x1d8cf0`, and the free pair of check type 58 at `0x1d92a8`), as it does the lecturer's 335. The event flags are saved and the retail disc never clears 336, so this part may not be in lite ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-salesmans-items)). **`--mod salesman-items`** (lite, `training-fixes`): the boost jump table's entries for flags 333 and 334 (`SLES 0x5313c8`) trade places, so the spikes get the strength boost, and the headphones' case becomes new code over the crosses boost (`0x2105d0`, 33 words): 40% of the experience of abilities 26–32 for every squad player. The coach's event table edit is in `EVENT/EVSDATABIN_EVENT.BIN` and its copies in `PRELOAD/SIMFILE0`–`6.PAC`; the items' edits are code only. The combined switch was in lite from 2026-11-01 (in `restorations` before) | built 2026-10-31. The new code was run in a small MIPS simulator on a made-up squad (154 `pwkGUtl_AddExp` calls, each 40% of the right experience), and a whole LMASTER full build carries the change in all eight copies of the event table. Not checked in the game: the coach comes from season 8. The split builds the same disc as the combined switch did, byte for byte (2026-12-05, PAL and Japanese) |
| Training camps train as the next camp type | bug (off by one), in both releases | [`CAMP_FORMAT.md`](CAMP_FORMAT.md#two-bugs): `CAMP_LIST` numbers the types 1–87, the training table and the theme check read them as 0–86; Parma, a goalkeeper camp, trains no keeping | `--mod camp-types`: every type lowered by one in `CAMP_LIST.TBB` | tested in PCSX2: one keeper camp raised all three keepers' saving, aerial ability and GK aptitude most (559–617 experience), then catching and rushing out (444–488), and left pace and acceleration alone, the fixed row's pattern ([`CAMP_FORMAT.md`](CAMP_FORMAT.md)) |
| Seven English camps in the wrong town | PAL left the camp tables on the Japanese city numbers when it renumbered the English cities | [`CAMP_FORMAT.md`](CAMP_FORMAT.md#seven-english-camps-in-the-wrong-town-pal): Liverpool's camp is in Scunthorpe, Manchester's in West London, and five more | `--mod camp-cities`: the seven city ids in `CAMP_LIST.TBB` and `CAMP_EXPLANE.TBB` | tested in PCSX2 (Nexxus's report): with low popularity the England list shows Southampton, Blackburn and Sheffield, not Basingstoke, Newport and Oakham. The other four need more popularity (Liverpool a sponsor) and weren't seen; the switch moves them the same way |
| Santiago's camp description | bug (wrong city id), in both releases | [`CAMP_FORMAT.md`](CAMP_FORMAT.md): `CAMP_EXPLANE` keys message 6146 to city 764, the camp is 774; the lookup (`SIMPRG.REL 0xa4a80`) finds nothing | `--mod camp-santiago`: the description's city 764 → 774 in `CAMP_EXPLANE.TBB` | tested in PCSX2 (Nexxus's report): Santiago's camp shows "The Chilean capital is a hub of South American finance …" |
| Canberra's last two camp clubs | bug (loop bound), in both releases | [`CAMP_FORMAT.md`](CAMP_FORMAT.md): `SIMPRG.REL 0x4c8f8` reads 735 of `CAMP_LIST` table 1's 737 pairs, so Fukuoka and Kanagawa never appear | `--mod camp-clubs`: the bound `0x2de` → `0x2e0` at `SIMPRG.REL 0x4c9d4` (one instruction; whole disc image) | tested in PCSX2 (Nexxus's report): Canberra's camp lists South Melbourne, Aichi, Fukuoka and Kanagawa |
| Drills 75–86 under the next drill's name | broken text (PAL: names one message early, an added "Jackknife") | [`TRAINING_FORMAT.md`](TRAINING_FORMAT.md#drills-7486-pals-names-are-one-early): practice *n*'s name is message 971 + *n* of category 801; the Japanese names (both discs) and the training rows have a dummy at 74 that no coach teaches, PAL's names in all five languages start one early, so the drill named "Pass training." trains shooting | `--mod drill-names`: messages 1045–1056 → 1046–1057 in `801_1`–`6.mbb` of `MES.PAC` and their copies in `PRELOAD/SIMFILE1`–`6.PAC` (entry 28); the jackknife name goes to the dummy's 1045, so the files keep their sizes. No new text; a `MES.PAC` target gets the fix in its own bytes | tested in PCSX2 (Nexxus's report): coach R.Bloemzaad's drill 76 (short and long pass, cross) reads "Dribble training" on the retail disc and "Pass training." on `LMAST-test-drills.iso` |
| Full backs, centre backs, side and attacking midfielders learn no position from matches | bug (data), in both releases | [`TRAINING_FORMAT.md`](TRAINING_FORMAT.md#position-familiarity-the-aptitudes): match growth keeps a gain in aptitudes 33–41 only for the player's own line and side (`pwkMatchGrow_Grow`, SLES `0x2468a4`), and table 11 gives those four rows their aptitude in the other column of the pair (35 for the backs, 34 for the centre back, 39 for the side midfielders, 38 for the attacking midfielder), so the gate throws it away. Found from brunchwithbren's questions about training position familiarity | `--mod match-aptitudes`: the 10 moved to the allowed column in rows 1–3 and 7–9 of `TRAINING_LIST.TBB` table 11 and its copies in `PRELOAD/SIMFILE0`–`6.PAC` (entry 10), 12 bytes; a `TRAINING_LIST.TBB` target (the editor's Training tab) gets the fix in its own bytes | built; not seen in the game ([`TESTING.md`](../TESTING.md#fixes-and-stadiums)) |
| Full backs grow like centre backs in a rapid improvement, side midfielders like attacking ones, and the other way round | bug (data), in both releases | [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#rapid-improvement), **empirical**: in the table of gains by position (SLES `0x54d6f8`) the rows of SB and CB, and of SM and OM, hold each other's weights, but for their own aptitude | `--mod rapid-improvements`: the two pairs of rows change places, except the position aptitudes (columns 33–41); 8 writes, 448 bytes. A switch of its own (Nexxus's choice, 2026-12-24) | built 2026-12-24; not checked in the game |
| Play styles of an imported Virtua Pro Football player | bug (a compare function that subtracts pointers) | [`PMPLAYER_FORMAT.md`](PMPLAYER_FORMAT.md#the-record): the import's qsort compare (`SAVEPRG.REL 0x3df00`) never reads the ratings, so slot t keeps style t when rated 70+, and 18 of the 22 VPF styles never come in; G.Binns, rated 86 in a style that doesn't count, came in with none | `--mod vpf-styles`: the compare's 4 words load both ratings and return b − a through the tail of the executable's `strcmp`, and one more rates style 0 ("none") at 0 in the sorted copy so it never takes a slot ([`PMPLAYER_FORMAT.md`](PMPLAYER_FORMAT.md#the-record)) | restored, tested in PCSX2: an edited V. Drake came in with four styles in slots 1–4 where the retail import gives one |
| The moving advert board (advert slot 4) doesn't show at the last ground | bug (data), in PAL | [`STADIUM_DIR.md`](STADIUM_DIR.md#the-request-in-a-match): the style needs boards 43 and 52 on in the ground's row, and the level-4 rows (ids 96–101, the ones `CONV_INFO_BUILD` reaches; the seventh `ho04a` row, 117, isn't in that table and is left as it is) have them off and the LCD set on | `--mod moving-boards` (lite): bytes 42–69 of those rows made like the level-3 grounds' (plain boards on, LCD set off), so the moving board and the LCD board each change something at every level. Computer clubs' level-4 grounds show the plain boards too. 96 bytes in `BUILD_STADIUM.TBB`, no copies | built 2026-11-10 as `LMAST-test-boards.iso`, not yet tested in PCSX2 (Nexxus's report, 2026-11-10) |
| Retail text: wrong leagues in two Game Over conditions, the Spanish intro's club count, "AL-Hyde" | broken text, in PAL | [Retail text fixes](#retail-text-fixes) | `--mod retail-text` (lite): the messages' own text in `MES.PAC`, and the name's `STATIONMES` copies | tested in PCSX2 with the real names on `LMAST-test-names.iso` (Nexxus's report, 2026-10-30). With owner-pronouns and no `MES.PAC` target (lite), built together since 2026-12-19 ([With retail-text](#with-retail-text)); **needs testing** in PCSX2 on a lite disc |
| The game calls you, the club owner, he and him | the retail text's choice, in PAL | [Owner pronouns](#owner-pronouns) | `--mod owner-pronouns` (lite): 270 messages in five languages, rewritten from `SRC/owner_text.csv`, in `MES.PAC` and the `PRELOAD` copies of the files that have them; on the Japanese release, the rival's five letters call you さん (Nexxus's choices, 2026-12-13) | built 2026-12-13. In PCSX2 (Nexxus's report, 2026-12-14, `LMAST-test-omnibus.iso`) the new club's opening newspaper still called you he (MES 494, missed by the first pass); with its rows added the same day, **tested in PCSX2** on the rebuilt disc: the opening newspapers call you they/them (Nexxus's report, 2026-12-14). The rest of the English text and the other languages not yet seen ([`TESTING.md`](../TESTING.md#newer-switches)). With retail-text and no `MES.PAC` target (lite), built together since 2026-12-19 ([With retail-text](#with-retail-text)); **needs testing** in PCSX2 on a lite disc |
| Made-up league, competition and club names | licensing (the retail game names unlicensed clubs after their cities or grounds) | [Real names](#real-names) | `--mod real-names` (classic, full and max): `SRC/realnames.csv`'s names, the stadiums' too, in `MES.PAC`'s name lists and the English mentions, with `--copies`, and Bayern's keeper as Oliver Kahn in the player database (2026-12-03; built and read back on both releases; seen as "Oliver Kahn" on every screen Nexxus looked at, Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05); `--mod own-stadium` names your stadium after you | tested in PCSX2 (Nexxus's report, 2026-10-30, `LMAST-test-names.iso`): the names, the stadium names and the new grounds work. The 78 non-English messages with hand edits (`SRC/realnames_phrases.csv`) are checked by `realnames.py info` but not seen in the game. `own-stadium`, the official names and the nations' names tested too (2026-10-31, [below](#real-names)) |
| Crest presets 4–11 in three tables | broken data (a missing byte) | [`EMBLEM_DIR.md`](EMBLEM_DIR.md): tables 93, 101, 105 of `EDIT_EMBLEM.TBB` | record 4 rewritten as `04 00`, its accessory and the 8 bytes after the stray `00` (adding the key alone would make it 13 bytes), so every table is 12 whole records; the file keeps its size. `--mod crest-layers` (lite), through `emblem.py fixlayers`; the Japanese file is the same | built and read back on both releases (2026-12-03). Seen in PCSX2 (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): the mended samples' second layer offers extra elements ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#editing)) |
| The rival's manager by style | bug (wrong register), in both releases (Japanese `0x25e8e8`) | [`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#the-rival-club-tables-6-7-and-8): the loop at `0x25e6d0` finds the record for the rival's style, but its load reads record 0, so the rival always gets H.Raphanel (898), never I.Ricardo (1,970), L.Alfano (1,247) or L.Nobili (1,246) | one instruction at `0x25e6d8`: `lw $s3, 8($a0)` (`8c930008`) becomes `lw $s3, 4($v1)` (`8c730004`). The rival's style is already the opposite of yours (`0x5531e0`), so its manager then matches it. `--mod rival-manager` | fixed, tested in PCSX2 (Nexxus's report): in a new Teamwork career in England, the rival SC Dunstable's Information screen showed a different policy area (the big blue area on the right, which follows the manager) from the unpatched game. The game never shows the rival manager's name. The other three styles weren't tried |
| The press tendency counts only as 0 or 1 | bug (a constant), in both releases | [`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#the-tendencies): both press readers clamp a player's level to a per-side cap, which a career match leaves at its constructor's 2 (`GAMEPRG.REL 0x74320`), and each reader turns 2 into the cap 1 with a `movz` in the delay slot after setting 4, so levels 2–4 act as 1 | `movz $s0, $a1, $v0` (`0x9a474`, `00a2800a`) and `movz $s0, $a3, $v0` (`0x9a52c`, `00e2800a`) become `nop`, which keeps the cap 4 for all five levels. `--mod press-tendency` (lite) | **Checked over PINE** in a German league match on `LMAST-test-season2.iso` (2026-10-31): both readers' words read 0 (`nop`) in memory, with the caps at `02` as expected. A first version patched the cap's setter `0x74380` instead, which a career match never runs: its word was in memory and both caps still read 2. **Tested in PCSX2** by eye (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): Nexxus's own club closes down a lot harder than on the retail disc |
| The computer keeps tired and slightly injured players on | bug (a scale slip), in both releases | [`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#the-computers-substitutions): the ranking of who comes off (`GAMEPRG.REL 0xf4750`) adds 0.8 × stamina now / at kick-off (0–1) to 0.2 × attack- or defence-mindedness (0–99), so mindedness decides and stamina hardly counts, and it reads no injury (Nexxus's report, 2026-11-10) | `0xf4750` rewritten in its own 129 words: mindedness × 0.2/99, so stamina weighs 80%, and a light injury (the `PlGiTask` squad's flag `0x200`) takes 1.0 off, so that player goes first; the caller passes the player's entry (`0xf42ac`). How many come off is unchanged. `--mod computer-subs` (lite) | built and read back on both releases (Japanese `0xf3f50`, `0xf3ae4`). **Tested in PCSX2** (Nexxus's report, 2026-12-03, `LMAST-test-subs.iso`, own side on auto game plan): around the 80th minute a lightly injured player came off together with one who had reached the stamina threshold; a strong squad rarely tired enough for a change otherwise |
| A club twice in the pre-season match list | bug (a retry that gives up and keeps the repeat), in both releases (Japanese `0x20c500`) | [`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md#the-fixed-list-source): the pre-season slots ask the domestic list for ranks up to 37, more than it holds; a used-up range gives the list's first club, and the repeat is kept after 100 retries (Nexxus's report, 2026-12-13: Hannover 96 twice, 2006-07) | a slot with no new club is left out (`0x20bc60`, 3 words). `--mod preseason-repeats` (lite) | built and read back on both releases; not checked in the game ([`TESTING.md`](../TESTING.md#fixes-and-stadiums)) |
| Computer clubs' players tire all season, so a side on auto-rest beats them in spring | design that plays badly (a made-up fatigue that grows with the date), in both releases | [`TRAINING_FORMAT.md`](TRAINING_FORMAT.md#computer-clubs-fatigue): SLES `0x24af58` rolls a computer player's fatigue as 10 × rand(turn of the season) − 6 × rank − 60 × rand(recovery + 3), up to about 870 by June, while auto-rest keeps your squad at or below 100, 300 or 500 (`SIMPRG.REL 0x15a4b8`) (Nexxus's report, 2026-12-03) | the fatigue clamp's top (`0x24b0b0`, `0x24b0bc`) lowered from 1,000 to 500, as auto-rest level 3 (Nexxus's choice). `--mod rested-clubs` (lite) | built and read back on both releases (Japanese `0x24b4f0`). **Tested in PCSX2** (Nexxus's report, LMASTER classic test build, 2026-12-14): with a spring career save the computer clubs' players' fatigue showed the fix working, and on max too (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14); the Japanese release not seen |
| The World National Cup final on the last turn of the year | bug (schedule data) | the knockout UID 122 plays turns 92–95, and 95 is the year's last turn ([`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md#turns)), so the season ends on the turn of the final and its results can't be viewed in the Competition menu (Nexxus's report). The group UIDs 114–121 play 89–91. The Euro National Cup ends on 94 | move both national cups back one turn (`schedule.py shift`, masks and start turns; the end turn stays 95): World Cup groups 88–90 and knockout 91–94, Euro groups 88–90 and knockout 91–93. No league or cup plays after turn 87, and the two cups are in different years of the cycle. The national-team calendar ([`SCHEDULE_LIST.TBB`](PARAM_DIR.md#schedule_listtbb-the-national-team-calendar)) moves with them: match days 88–94 and 88–93, release on the final's turn, and the call-up on 88 with the first group game (87 has the second-division play-off finals). `--mod national-cups` writes `SCHEDULE_SYSTEM.PAC` and its copy in `PRELOAD/STATIONFILE.PAC`, and `SCHEDULE_LIST.TBB` and its copies in `PRELOAD/SIMLOCALMEM0`–`6.PAC`. With a league of another size (`leaguesize.py build`, patched with `--copies`), it moves the cups in the league build's `SCHEDULE_SYSTEM.PAC` instead: a rebuilt league keeps its first and last game day, so it never reaches turn 88. Checked with England at 22 clubs: one build holds both, and `schedule.py info` finds no new problems | tested in PCSX2 (Nexxus's reports): the Schedule screen's globes follow the new calendar (Euro year 2007-08: turns 88–93, week 4 empty; World Cup year 2009-10: turns 88–94, week 4 late empty). The World Cup's results after its final aren't seen, since that year is the fourth season of a career, but are taken to work: in the retail game the Euro National Cup's final is on turn 94 and its results can be viewed in the Competition menu after it (Nexxus's report). The moved World Cup final is on that same turn, and both cups' knockouts are built the same way (an end turn of 95 and the same flag); the bug came only from a final on the last turn |
| Season-ticket demand by club status | bug (branch order), in both releases (Japanese `0x2728f0`) | [`ECONOMY.md`](ECONOMY.md#season-tickets): `pwkUnkei_GetExpectSeat` has factors 0.5–1.0 for status bands of 10,000, but its first test takes every status over 10,000, so no club gets more than 0.6 | `--mod season-status`: the ladder (`0x272840`, 31 words) rewritten as a straight run of the intended bands | restored, tested in PCSX2: a top-status club put 88,000 season tickets on sale and sold 72%, the fixed band's value (43% on retail; [`ECONOMY.md`](ECONOMY.md#season-tickets)). Makes big clubs richer, so with `--mod harder-economy` it softens `season-demand` |
| PR events and the business cycle | bug (branch order), in both releases (Japanese `0x20e7f0`) | [`ECONOMY.md`](ECONOMY.md#pr-events): each event holds +20, +10, −5, −10 for business cycles 0, 1, 3 and 4, but `plClubEvent_Execute`'s ladder reads byte 2 for 0–1, byte 4 for 2 and byte 3 for 3–4, so the boom's +20 never applies and an average economy takes 10% off every event (41% success instead of 51%) | `--mod pr-cycle`: the ladder's first 11 words (`0x20dfb0`) read the byte of each cycle, none for cycle 2 | built 2026-10-25; not checked in the game |
| PR event 37, Renew Mobile Site | cut (one store clears it), in both releases (Japanese `0x20f108`) | [`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md#the-offer-record-32-bytes): its three records are complete (from 2010–11, popularity 30,001, Jan–Aug, £50,000, +200 home and overseas popularity) and its mail texts are in `MES.PAC` (563: 11233–11234, the report 1290–1291), but `plClubEvent_GetList` clears its flag after every check (`sw $zero, 0xa4($sp)` at `0x20e868`) | `--mod mobile-site`: that store becomes a nop, so the event follows its own record like Renew Home Page | built 2026-10-26. **Tested in PCSX2** (Nexxus's report, 2026-10-31, `LMAST-test-season.iso` with event 37 offered from the start): Renew Mobile Site is in the PR activities list, can be booked, and the month-end mail reports it |
| Overseas popularity ten times as fast with a rank-2 player | broken data (a misplaced decimal point), in both releases (Japanese `0x550bf8`) | [`ECONOMY.md`](ECONOMY.md#supporter-popularity): the overseas factor by your best player's rank from that region (`0x554ec8`) runs 1.02, 1.05, 10.8, 1.11, … in steps of 0.03, so a best player of rank 2 multiplies the monthly, match and title changes there by 10.8 | `--mod overseas-pop`: the float at `0x554ed0` becomes 1.08 | built 2026-10-26, confirmed from the code (the disassembled patch reads as intended). No in-game test: player rank and popularity are hidden, so a rank-2 player can't be picked out on screen |
| No European Club Cup popularity for the last 16 | bug (compares the wrong competition), in both releases (Japanese `0x268aec`) | [`ECONOMY.md`](ECONOMY.md#titles): `0x268858` gives the 4th points column (European League 120, European Club Cup 60) to places 8–15 only for compe 34 and to places 16–31 only for 35, so the European Club Cup pays its last-32 losers and not its last-16 ones | `--mod cup-last16`: places 8–15 get the column for both cups and 16–31 none. `xori $v1, $v1, 0x22` at `0x26894c` becomes `sltiu $v1, $v1, 0x24` (1 for 34 and 35), `xori $v1, $v1, 0x23` at `0x26896c` becomes `move $v1, $zero`, and the shared `movz` at `0x268970` becomes `movn` | filed by Nexxus and built 2026-10-26, confirmed from the code (the disassembled patch reads as intended). No in-game test: the points are hidden, and a last-16 exit takes a long run |
| 475 combination records that never load, and the attack pattern repeat check | unused data, and a bug (the check compares the wrong value), in both releases (Japanese `GAMEPRG.REL 0x14ba60`) | [`BPB_FORMAT.md`](BPB_FORMAT.md#how-a-team-uses-the-combinations): `0x14c3f0` takes a team's records only from three 12-entry tables (`GAMEPRG.REL 0x28c7f0`, `0x28c820`, `0x28c850`) and from `0x24a5e8`[pattern − 1], the first of each attack pattern's 16. Of the 475 records that never load, 49 are distinct and safe: 27 pattern alternatives (variant 1; variants 2–15 are copies of it, 382's script is broken, and patterns 17–19's alternatives order a participant they don't have) and 22 basic records in no table (0, 1 and 18 never trigger), of which 11 play as designed. The repeat check (`0x14c268`) is passed *p* + 60 but the stored records are 16*p* + 44, so it never catches a repeat, and five empty pattern slots would never end the draw | **`--mod pattern-repeats`** (lite, match-fixes): `0x14c268` rewritten in its 16 words to compare patterns, (record − 44) >> 4, over set 2 and to report *p* > 30 as held; the draw (`0x14c70c`, `0x14c71c`, `0x14c724`, `0x14c72c`, `0x14c780`) passes *p* and counts 1 per draw and 64 per stored pattern, stopping at 192, so a club with fewer than three patterns ends the draw. **`--mod pattern-variants`** (lite, `match-fixes`, with pattern-repeats' words): each drawn pattern stores its base record or its alternative 16*p* + 45 by bit 0 of the generator state the slot draw left in `$v1` (`0x14c728`; no new draw, no new call), patterns 17–19 always the base; the three repeated table loads fold into one computed record (`0x14c730`–`0x14c77c`); `0x14ccd8`, which names a running pattern, maps records 60–539 to (record − 44) >> 4, so an alternative gets its pattern's name. Your club's branch (`0x14c5bc`) is unchanged. **`--mod basic-combinations`** (lite, `match-fixes`): the three tables become byte tables of 13, 14 and 20 in their own `0x30` bytes (the retail 12, then 11 / 20, 21 / 42–45, 48, 50, 51, 57; 2, 5, 10, 13, 17, 24–27, 34 and 35 were taken out on 2026-12-05: an empty area preset, preset 6, a pass to the far wing, or a runner too far away), the copy loops read bytes (`0x14c4a8`, `0x14c51c`, `0x14c58c`) and the shuffles take that many (`0x14c468`, `0x14c4f4`, `0x14c564`; `0x14c2a8` writes them inside its caller's frame). 42–45, 48, 50, 51 and 57 never waited for a receiver to get the ball, so they play from repaired scripts in `GAME/COMBINATION2.CSB` ([`BPB_FORMAT.md`](BPB_FORMAT.md#the-repaired-combinations)). No new absolute address anywhere, so the words are the same on the Japanese build. Designed by a workflow of 10 agents (three designs, each checked by two verifiers, then a judge), 2026-12-04 | built 2026-12-04 (`LMAST-test-combinations.iso`, pattern-variants and basic-combinations) and read back: 238 bytes changed, all in the planned runs, on both releases. The patched draw and check ran in an emulator of the built bytes over 7 cases and 200 seeds each: three different patterns when a club has them, no repeats, the draw ends with empty or bad slots, 17–19 always the base, about half alternatives; the same emulator on the retail bytes repeats patterns and never ends with empty slots. pattern-repeats changes the draws of the shared seed `g_gameSeed`, so a career diverges from retail after its first match (nothing breaks). One match watched over PINE (Nexxus's report, 2026-12-05, `LMAST-test-alltests.iso`): setup never hung, the computer club held an alternative (269), and never-loaded basic records 11, 21 and 34 started five times and played normally; no alternative started yet. Two states of a second match caught record 35's second pass going into space far from its runner (Nexxus's report, 2026-12-05), so 35 and the ten records with like faults were taken out ([`BPB_FORMAT.md`](BPB_FORMAT.md#tested-in-pcsx2), [`TESTING.md`](../TESTING.md#parameters)). `pattern-repeats`, which every edition has, over a few career matches (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14): match setup never hung and no club was seen repeating one move |
| 32 dialogue categories | cut before both releases (no reference in the Japanese code either) | [`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#dialogue-categories): 12 are drafts of live scenes (the "derby interviews" among them), 2 copies, 1 empty, 4 opening lines only; 13 are scenes the game has no version of (six national-team words, a Transfer List alert, the team policy at its limit, an important mail, the off-season, a facilities tour, two injuries in a match, an agent's return) | **`--mod cut-scenes`** (full and max, group `cut-scenes`; Nexxus's choice, 2026-12-18, of full and up for all of them): new EVENT records after the retail 382, in save slots the retail game writes but never uses, so a career's save stays retail both ways ([below](#restored-scenes)). Built so far: June ending the season, the Facilities Dept. tour, two players hurt in a match, the agent's later visits, a player back from losing a final with his nation, one back from qualifiers his nation came through, and the retail notices of three hurt in training or in a match (records 127 and 130, cut with them). The team policy line turned out to be a draft of the live fit-rate notice (35685), four national-team lines other wordings of live ones, and the important mail a repeat of its live picture (Nexxus's reports, 2026-12-18), and the Transfer List alert a repeat of the live mail 365 (Nexxus's choice, 2026-12-19) | built 2026-12-18, 6 of 13 and two retail records; the other 7 repeat live moments and stay out; complete |
| The manager's match policy | bug? (reads the wrong field), in both releases (Japanese `GAMEPRG.REL 0xd8f44`, `0xf34e8`) | [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#the-developers-staff-editors): nothing reads the match policy (`PlTeamData +0x4889`); the match's tactic shifts by period and score (`GAMEPRG.REL 0xd96e8`) and what looks like its substitution tables (`0xf3cb0`) read the selection policy (`+0x4888`) instead, in groups that fit the match policy's names (act boldly and change tactics a lot together, "rarely change" in the mildest group) | two instructions: the offset `0x4888` → `0x4889` in `lbu $s2, 0x4888($v0)` at `GAMEPRG.REL 0xd970c` (`90524888` → `90524889`) and `lbu $v1, 0x4888($sp)` at `0xf3cb0` (`93a34888` → `93a34889`), through `gamever.py` for the Japanese ones. `--mod match-policy` (lite) | built and read back on both releases (2026-12-03). Seen by eye (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14): the computer managers' changes late in a match vary from club to club. Which policy a club had wasn't set, so policy 0 against 7 is still to compare ([`TESTING.md`](../TESTING.md#parameters)) |
| Tactics of a much stronger club | bug? (a missing case), in both releases (Japanese `0x22f46c`) | [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#the-developers-staff-editors): `plTeam_SetStyleTeamParam` picks a column of slider steps (`0x534438`) from the strength ratio; above 1.19 it gives column 0, the same as up to 0.79, and column 4 (the opposite steps) is never used | one instruction at `0x22ef8c`: `movn $v1, $zero, $v0` (`0002180b`) becomes `addu $v1, $v1, $v0` (`00621821`), so the column is 3 + (ratio > 1.19). `$v0` is overwritten by the next instruction. `--mod strong-tactics` (lite) | built and read back on both releases (2026-12-03). **Tested in PCSX2** by feel (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): Schalke, much stronger, beat Nexxus's club resolutely in the DFB-Pokal, so the stronger club plays sensibly. The slider column itself isn't read |
| Side 1's through balls | bug (a missing negation), in both releases (Japanese `GAMEPRG.REL 0xdf474`, `0xdca80`, `0xdcdb8`, `0xdd0c0`) | [`BPB_FORMAT.md`](BPB_FORMAT.md#tested-in-pcsx2): the front and killer passes take a kick only if its target y lies beyond the defenders' line (`match +0x10410`); for side 1 they negate the line but not the target, though their own checks (`0xdf268`) negate both, so the club in slot 1 (one club in each half, as the clubs swap slots) takes no through ball | four loops of five words, `GAMEPRG.REL 0xdfc3c` (front pass) and `0xdd248`, `0xdd580`, `0xdd888` (killer pass): `beqz side; lwc1 line; neg.s; c.olt.s line, y; nop` becomes `lwc1 line; beql side, $zero, +2; c.olt.s line, y; c.olt.s y, line; nop`. Side 0 runs the retail compare in the branch's delay slot; side 1 compares y < line, which is −line < −y. Both keep one instruction between the compare and its `bc1tl`. `--mod through-balls` (lite) | built 2026-12-04 and read back by disassembly; `gamever` finds all four loops on the Japanese build. **Tested in PCSX2** on LMASTER 0.8.0: works (Nexxus's report, 2026-12-11) |
| More than nine goals by one side | bug (a list too short), in both releases (Japanese loop `0x21149c`) | [`RAM_MATCH.md`](RAM_MATCH.md#the-nine-goal-limit): the official result is counted from a log of 9 goals a side, so a 10-9 win is recorded as a 9-9 draw | `--mod goal-limit`: the log holds 32 goals a side, at the end of a match buffer 768 bytes larger; the count takes every goal, and the list of scorers, which both sides share, keeps the first 17 (Nexxus's choice, 2026-12-24, of a number no match reaches) | built 2026-12-24 and planned on both retail discs; the game's own result code, run in `save.py`'s emulator, records 11 scores from 0-0 to 32-32 right on both releases; not checked in the game |
| Goalkeeping aptitude of imported VPF players | bug (unset fields left at 0), in PAL (the Japanese release has no import) | [`PMPLAYER_FORMAT.md`](PMPLAYER_FORMAT.md#the-record), found by Ohayoghurt: the import stores only the first of a player's three positions (`SAVEPRG.REL 0x3ebc4`, `0x3ebd0`); the other two stay 0, the goalkeeper's cell, instead of 13 (none), and each gives the goalkeeper cell one more level, so every imported outfield player has goalkeeping level 2 | `--mod vpf-positions`: the main-position picker the import runs just before (`0x3ddc8`, its only caller `0x3ebb4`) loses its 9-case jump table (`0x547c0`): the same cells are worked out in a few words (3*i*/2 for an even index *i*, 3(*i* − 1)/2 + 1 for an odd one, plus 1 when the player leans right), and the words saved write 13 to positions 2 and 3 of the edit work (`+0x24`, `+0x28`) and the `PlPinfo` (`+0x1b8`, `+0x1bc`), through the caller's `$s1` and `$s5`. 19 words at `0x3de48`; the two relocated words of the table's address (`0x3de58`, `0x3de60`) stay as they are. Players imported before the fix keep the extra level in the save | restored, tested in PCSX2 (Nexxus's report, 2026-11-01): on `LMAST-test-vpfpos.iso` (this switch alone) G.Binns, a forward, came in with only his forward cell lit and the goalkeeper box dark. The old and new picker were also run in a small MIPS simulator for all 9 indices and both leanings: the same cell every time, and all four positions set to 13 |
| Coach's training plan by policy | broken data (rows out of step with the names), in both releases (Japanese `SIMPRG.REL 0x224d70`) | [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#the-developers-staff-editors): the plan has 6 rows (`SIMPRG.REL 0x228cc0`) for 8 training policies; man-marking (3) gets the physical row, physical (4) the formation row, and formation, condition and match practice (5–7) the match row | 8 rows in the code segment (`0xec300`): retail's six as they were, and two new ones for man-marking and condition (no free bytes follow the retail table). The clamp `slti`/`movz` at `SIMPRG.REL 0xf0850` becomes `lui`/`addiu $t8` to the new table, and the four row reads (`0xf085c`, `0xf08b0`, `0xf08fc`, `0xf0944`) add `$t8` instead of `$sp`. `--mod training-plan` (lite). Only the player's own club uses the plan (computer clubs train without it) | built and read back on both releases (2026-12-03; Japanese `0xef5a0`). The new rows' practices are a first proposal. **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): the coach's plan for the condition policy reads Stamina, Speed, Stamina, Rest, Combination Play, Practice Game, Condition, Rest, not the retail plan. The man-marking row isn't reported |
| The in-game player editor | cut from PAL's year start (the Japanese release offers it) | [`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation): CheckActionPlayerData (`SAVEPRG.REL`) skips event 52, the offer to make a player, always with VPF Import off and with it on unless a VPF player was loaded | `--mod player-editor` (classic, full and max): branch 0 at once whatever the setting (`0x45900`, `0x4590c`), so the offer comes as in the Japanese release, and No to the VPF load builds a player (`YRSTPRG.REL 0x27f0`) ([below](#the-player-editor)) | the offer, the build from scratch, the legends and a spoken call name ("Carter") tested in PCSX2 and all ten call-name groups opening (Nexxus's report, 2026-12-03); VPF Import on not yet tested |

## Improvements

Not restorations: changes to data that works but plays badly. They
follow the same rules (evidence, smallest change, tested in PCSX2) and
are separate switches, so the restorations can be used without them
(LMASTER lite). `league-balance` and `third-tier` are in the `leagues`
group (LMASTER full and max); `--mod harder-economy` and `--mod balance`
are the difficulty groups, in max only. `balance` is the switches built
2026-10-24 to 26 with the values Nexxus chose, and the later ones that
make the game harder or change it both ways. `start-bottom` and
`top-flight-floor` only even out the retail game, so they left
`balance` for a group of their own, `even-balance`, in full and max
(Nexxus's choice, 2026-12-13). The groups' lists are in
[the switch levels](#the-switch-levels). The third tier, its design and
the text it rewrites follow the tables.

| Change | Evidence | Fix | Status |
|---|---|---|---|
| Better home and away runs in the league schedules | [`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md#building-a-league-of-another-size): the disc has one schedule per size, and some send a club to one venue up to 7 times running (the 22-club leagues, UIDs 11, 30, 40, 48) or 9 (the 26-club English second division with your club, UID 1); the 8-club VS league (UIDs 154–155) reaches 5 | `--mod league-balance` rebuilds those seven UIDs with `schedule.balance_pack` (`set_league` at the same size): no more than 2 running, same clubs, game days and turns, and game bit `w0` 8 kept on its day. Only `PARAM/SCHEDULE_COMPETITION.PAC` changes, by 7 entries that keep their size, so its `.HED` and the `STATIONFILE` copy stay. With a league of another size (`leaguesize.py build`) it balances the build's pack, skipping the leagues the build already rebuilt. Checked with England at 22 and France at 18 plus national-cups in one patch. An improvement, so not in LMASTER lite | tested in PCSX2 (Nexxus's report): in a new England career on `LMAST-test-leagues.iso` (with the tutorial skip), the Schedule screen shows the club's league games alternating `AHAHAHAHAHAH…`, and each game's details screen agrees with it, where retail's first 16 in the English second division (UID 1, slot 24 or 25) are `HHAHAAHHAHHHHHAA` or `AAAAHHAAAAAAAHHH`. So the game takes its fixtures from the rebuilt pack. In a German career over a whole season (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05), home and away alternated every game, with the occasional two away or two at home running; but the 2nd German League isn't one of the seven UIDs this switch rebuilds, so that season doesn't test it. In an English career (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14) home and away alternated through the season. The 22-club leagues and VS are still to look at; they are built the same way. `python SRC/schedule.py league DAT/PARAM` shows what it rebuilds |
| A harder economy that punishes mistakes: dearer facilities, a wider ticket price range, dearer advertising, and the like | [`ECONOMY.md`](ECONOMY.md), **confirmed**: a build charges the facility record's cost (`PLRESOURCECOMMON.PAC` entry 0) × the business cycle (75–125%) × any sponsor discount; the plan screen's limits are constants in its set-up (`SIMPRG.REL 0x3eda0`); the ad budget and ticket price set attendance through a 21 × 11 table that only covers prices 60–300 and budgets up to 30,000,000, and the budget adds up to 50 supporter popularity a month; the salary limits, £10,000–£12,000,000 ([`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#salary-limits)) | `--mod harder-economy`, six switches with the values Nexxus chose (2026-10-23). The cost side: **`facility-tiers`** (`plrcommon.facility_tiers`, data): build costs and upkeep ×2 for all equipment and adverts; grounds (sites) ×2 and ×4 (their upkeep is never charged); club houses: the starting one's upkeep ×2 (£25,000 → £50,000), the next ×2 (£15M, £150,000), the top ×4 (£60M, £600,000); stadiums: 15,000–25,000 ×2 (£15M, £45,000 a stand), 30,000–40,000 ×3 (£52.5M, £124,500), 50,000–60,000 cost ×5 and upkeep ×4 (£150M, £290,000), 110,000 cost ×3.5 and upkeep ×6 (£350M, close to the record's limit of about £358M; £600,000). The stand costs within a stadium aren't traced, so they stay. **`wider-tickets`** (code and table): both ticket screens go to 480 (£80), and the ticket demand table is respaced over 60–480 in steps of 21: up to 300 the old curve, above it crowds fall as (300 ÷ price)^1.47, so £80 draws half of £50's crowd. **`dearer-ads`** (code): the ad budget buys half as much per pound (popularity budget ÷ 1,200,000, a demand column per 6,000,000) and goes up to 60,000,000 (£10M), so the full effect costs twice as much. The income side, for the late game (chosen 2026-10-23): **`sponsor-fees`** and **`tv-fees`** (tables in `SIMPRG.REL`) keep a sponsor fee or TV offer up to £2M and halve the part above, all but the rival's BIG-BANG records 201 to 205, which stay retail (Nexxus's rule, 2026-12-05; they were cut too until then) (£45M → £23.5M, the £50M TV offer → £26M; G006's TV £31.2M → £19.1M a season); when [`nexxus-sponsors`](#nexxus-sponsors) is in the build, the cut covers its sponsor 233's fees too (£15.5M → £8.75M as a main sponsor; `nexxus-sponsors` writes its records already cut, as they are not in the table `sponsor-fees` cuts), and 234's fees, under £2M, stay; **`season-demand`** (code) halves season-ticket demand (G006 would sell about half its 36,000, £20.5M → about £10.5M). The season-ticket status bug is fixed separately, by the restoration `--mod season-status` ([Status](#status)) | tested in PCSX2 (Nexxus's report, `LMAST-test-economy.iso` with `--mod harder-economy`): the facility window showed the tiered costs, the plan screen and the other competitions' ticket screen went to £80 and the ad budget to £10M, and a home match at the new prices drew a crowd; "all seems fine". The three income switches were then tested on the same disc with all six (Nexxus's report: sponsor fees, TV offers and season-ticket sales as on the test sheet; "all fine"). Not yet played through a whole season. The scripts named after season tickets, spectators and popularity are never run ([`SQB_FORMAT.md`](SQB_FORMAT.md#which-scripts-run)); the C code above is what runs. Played through a season with every max switch (Nexxus's report, 2026-10-27, a German career on an LMASTER max build): the fanbase grows much more slowly, as the ad budget's halved popularity (`dearer-ads`) predicts, and the game feels much harder economically |
| Long injuries more common | [`INJURIES.md`](INJURIES.md#the-kind-tables), **confirmed**: a heavy match injury is six months or more 0% of the time for a rested player and 39% at full fatigue, so rotation all but rules them out | `--mod injury-odds`: kinds 4–8 doubled in every row of both kind tables, to at least 2% (practice) and 5% (match) of a row, taken from kind 3 and then kind 0 so light match injuries stay as they were; a heavy match injury is then six months or longer 5% of the time rested and 78% at full fatigue ([`INJURIES.md`](INJURIES.md#more-long-injuries-injury-odds)) | built. **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): a squad trained hard and left fatigued got a two-year injury; not counted against a rested squad |
| A new club ranked above established ones in its first world ranking | [`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far), **confirmed**: the year end's ranking places your club by its points like every other (`SIMPRG.REL 0x1522c0`); before it, your position is 0 | `--mod start-bottom`: in the first ranking only (old position 0), your club goes last, 441st or 459th with the third tier (Nexxus's request, 2026-12-05); 18 words, through the unused method at `0x157ec8` | built 2026-12-05 as `LMAST-test-ranking.iso`; simulated over 1,600 rankings on both releases. **Tested in PCSX2** (Nexxus's states, 2026-12-11): a new club is 459th after the opening playoffs, and a club already ranked is placed by its points (439th to 419th at a year end) |
| Computer clubs fresh all season | [`TRAINING_FORMAT.md`](TRAINING_FORMAT.md#computer-clubs-fatigue): the same made-up fatigue as `rested-clubs` | `--mod fresh-clubs`: the cap at 100, as auto-rest level 1, so the computer's squads are as fresh as a side that rests at the first sign of fatigue (Nexxus's choice); turns on `rested-clubs`, whose words it sets | built and read back on both releases. **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): over a season the computer clubs showed very little fatigue, and felt stronger |
| Overseas bases: dearer, each pound buying half as much | [`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#entry-1-overseas-branches), **confirmed**: one cost per region sets the set-up, the investment per level and the upkeep; the level (0–3) scales the region's popularity change by 0.6–1.2 | `--mod overseas-bases`: the 13 costs doubled in `PLRESOURCESIM.PAC` and its `SIMLOCALMEM0`–`6` copies, so the investment per level and the upkeep double too; what a level does stays as in retail (Nexxus's choice, 2026-10-26: like `dearer-ads`) | built. **Partly seen in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): setting up a base costs twice as much, but the investment and the upkeep seemed the same as retail. The code reads all three from the one doubled cost (`0x232d88`, from `_GetUp1SituLevelCapital` `0x232f70` and the upkeep `0x233648`), so the figures for one region and level, set against retail's, are still to compare |
| Reputation harder to raise | [`SAVE_FORMAT.md`](SAVE_FORMAT.md), **confirmed**: the club status (your club rank is status >> 11) rises after each match (win and draw factors at `0x399668`), at final places (points at `0x555188`, `0x555260`, `0x555288`) and by 500 each year end (`0x26e2c4`) | `--mod slow-reputation`: every gain halved (Nexxus's choice, 2026-10-26); since 2026-12-11 an off year can cascade too: a loss to a stronger or equal club costs twice as much (factor 1.0) and to a weaker one twice as much (2.0), each year end takes 1,536 (three quarters of a club rank), and the rival keeps its highest club rank instead of falling with yours (`0x26dd40`) (Nexxus's choice, 2026-12-11) | tested in PCSX2 (save states, 2026-10-27): a league win gained 47 status where retail gives 95 ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)). The club status is hidden in game (Nexxus's report), so it is read from saves or save states. After a whole season (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): Nexxus's club, fourth in the 2nd German League, rose only to 418th in the world ranking (Information, All Clubs Ranking), where Nexxus would expect the mid-300s. The world ranking follows points from final places over three years, not the club status ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)), and the year-end and final-place halves aren't read from a save. The losses, the year end's 1,536 and the rival are built 2026-12-11, PAL and Japanese checked by disassembly, not checked in the game |
| Clubs barely use their attack patterns | [`BPB_FORMAT.md`](BPB_FORMAT.md#how-a-team-uses-the-combinations), **confirmed**: a club tries its patterns on every 60th call (`GAMEPRG.REL 0xc10c0`), and a try passes only when the ball holder stands in one of the pattern's zones (on average 1.65 of 12, block C's bits in `COMBINATION2.CBB`) and a player is found for every slot (`0xc1e88`); in Nexxus's matches a club started about one a match, the computer's clubs as rarely as yours | `--mod more-patterns`: the try every 30th call. The zones, the roll and the slot test stay. The switch also widened the zones by a row until 2026-12-24, which upset the real combinations in play ([`BPB_FORMAT.md`](BPB_FORMAT.md#tested-in-pcsx2); Nexxus's report and choice). With `force-patterns`, the try period is that switch's | built 2026-12-20, without the wider zones since 2026-12-24; not checked in the game in that form |
| Longer matches (Ohayoghurt's idea) | [`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#match-length), **confirmed**: a 3D match lasts the real minutes set at `GAMEPRG.REL 0x2948`, 4 (the clock runs at 90 ÷ minutes), and the engine has a table for 4, 6, 8, 10, 15 and 20; a simulated match plays one attack per step of a 14-step table (`SIMPRG.REL 0x2464d0`, read only by `0x173ef0`), 9 of them in normal time | `--mod long-matches`: 6 minutes, so 3-minute halves (Nexxus's choice, 2026-12-22, for 3D and quick matches at least), and the step getter maps each step through a table in the code segment (`0xef3b0`, map at `0xef3d0`) so the windows 5–15, 15–30, 30–45, 50–65 and 65–80 come twice: 14 attacks in normal time, extra time unchanged (Nexxus's choice of the five long windows). Projected, not measured: about 1.5 times the goals. Substitutions are tried each step, so a simulated match has more tries, within its limit | built 2026-12-22; not checked in the game |
| Simulated matches give inflated ratings, 3D matches rarely high or low ones (Nexxus's observation) | [`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#match-ratings), **confirmed**: a 3D rating is clamped to 4.0–9.0 and rounded to the half point (`GetEvalPointRev` `0x213bf8`); a simulated one is a base by the player's grade alone (5.6–7.1) plus the result, a form roll and +0.2 a goal, with no clamp (`SIMPRG.REL 0x173978`) | `--mod sim-ratings`: the simulator's store (`0x1728f8`) calls `GetEvalPointRev` too, so its ratings are 4.0–9.0 in half points, and the base table (`0x2464b0`) is 0.6 lower, 5.0–6.5 (Nexxus's choice, 2026-12-22) | built 2026-12-22; not checked in the game |
| A player with the ball turns in the attacking third and runs back toward his own goal (Nexxus's report) | [`MATCH_AI.md`](MATCH_AI.md#keep-and-adribble), **confirmed** in the code of both releases: the rule against a dribble back is skipped near the opponents' last line (`GAMEPRG.REL 0xe3fe0`), and a player past his man with no room gets a fixed direction, which for one of the two sides is straight at its own goal (`0xfa920`). That these are the runs seen in play is **inferred** | `--mod backward-runs`: the rule holds there too, and with no room he stops and shields the ball. Both teams; he can still stop, go sideways or pass back (Nexxus's choice, 2026-12-24, for 0.12.0) | built 2026-12-24 on both releases; not checked in the game |
| The ball lies still while its holder circles it, shields it or stands, sometimes for a whole half in quick play (Nexxus's report) | [`MATCH_AI.md`](MATCH_AI.md#why-the-holder-circles-the-ball), **confirmed** in the code of both releases: the order to stop and turn (`GAMEPRG.REL 0x113010`) never looks at the ball, and nobody else may go for it while he is its holder. That this is the stuck ball seen in play is **inferred** | `--mod reach-ball`: he goes to a still ball more than 0.66 m from him instead of stopping. Both teams; restarts keep the game's code (Nexxus's choice, 2026-12-24, for 0.12.0) | built 2026-12-24 on PAL, planned on the Japanese disc; not checked in the game |
| Defenders leave an attacker completely free until the ball is played to him (Nexxus's report) | [`MATCH_AI.md`](MATCH_AI.md#how-a-marker-loses-his-man), **confirmed** in the code of both releases: a marker who loses his man finds him again only when the ball reaches the man (`GAMEPRG.REL 0x120298`), and stays lost when he is given another man (`0xb318c`). That this is what is seen in play is **inferred** | `--mod marker-recover`: he finds his man again after about 3 seconds once the man is in front of him, and a new man starts afresh. Both teams; he loses his man as often as before (Nexxus's choice, 2026-12-24, for 0.12.0) | built 2026-12-24 on PAL, planned on the Japanese disc; not checked in the game |
| An attacker beats the first defender, and a second one beside him stands by while someone farther away runs over (Nexxus's report) | [`MATCH_AI.md`](MATCH_AI.md#who-closes-down-the-ball-carrier), **confirmed** in the code of both releases: a defender who is already helping is passed over (`GAMEPRG.REL 0xb0664`). That this is what is seen in play is **inferred** | `--mod helper-steps-up`: helpers are considered too, and the game's own cost picks. Both teams (Nexxus's choice, 2026-12-24, for 0.12.0) | planned on both original discs 2026-12-24; not built or checked in the game |
| A forward who strays offside waits about half a metre past the last defender instead of level with him (found in the code) | [`MATCH_AI.md`](MATCH_AI.md#how-a-runner-holds-the-offside-line), **confirmed** in the code of both releases: the sum uses the wrong start point (`GAMEPRG.REL 0x11a7a8`, `0x1199e4`). Whether it shows in play is not known | `--mod onside-runs`: the right start point, for free runners and a side attack's supporter. Both teams (Nexxus's choice, 2026-12-24, for 0.12.0) | planned on both original discs 2026-12-24; not built or checked in the game |
| Promoted clubs going straight back down | [`PARAM_DIR.md`](PARAM_DIR.md#club_rank_systemtbb-the-club-rankings-tables), **empirical** from the table: at each year end a club's rank comes from its place in its division (table 3 of `CLUB_RANK_SYSTEM.TBB`, clubs sorted by world rank points). A nation's slot is its UEFA rank (`0x151ce0`, [`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)). An 18-club first division of the three best-ranked nations runs from rank 31 down to 11, skipping 27, 22 and 17, and the best second-division club gets 19, so a promoted club drops to 11, and a computer club's strength follows its club rank | `--mod top-flight-floor`: the first divisions of the nations ranked 1 to 3 by UEFA run from 31 down to 14 and those ranked 4 to 6 from 30 down to 13, one rank each for 18 clubs; a division of 20 gives two clubs each to the ladder's 10th and 15th ranks (22 and 17 in slots 1 to 3, the ranks retail doubles), and another size (a League size edit's rows) is stretched from the 18-club row. The fourth-ranked nation's champion drops from 31 to 30. Your club and the rival keep their own rank (Ohayoghurt's idea, Nexxus's choice, 2026-12-11) | built 2026-12-11 on both releases (the Japanese file is the same); not checked in the game |
| Players stop at 87% of their ceiling | [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#potential-and-the-starting-abilities), **confirmed**: each ability's growth limit starts at 87% of its cap and every gain (`pwkGUtl_AddExp` `0x246028`: training, match growth, rapid improvements, the item boosts) stops there; only a rapid improvement raises the limit, and never past the cap (`0x243448`). A computer club's players in a match are built from their database level by club rank and `mDifficulty`, at most about 83-88% of it for a rank-31 club ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#a-computer-clubs-players-in-a-match)) | `--mod full-growth`: `AddExp` clamps to the higher of the limit and the cap (its own 18 words, rewritten), so a player can train to his full cap; a rapid improvement raises the limit up to 65,535, past the cap (at most four of them, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#rapid-improvements-and-slumps)), and training follows it. So the top clubs keep up, the match build's rank term (`0x54f5e0`, effective ranks 25-31) ramps to 95 instead of 83: a rank-31 club at full progress plays at about 100% of its database level, and nothing changes below club rank 19 or before `mDifficulty` 4. Your own players only: a computer club's are rebuilt from the database (Nexxus's idea and choice, 2026-12-11) | built 2026-12-11 on both releases; not checked in the game |
| Transfer fees by player rank: the lowest ranks at retail, the best up to £250M | [`ECONOMY.md`](ECONOMY.md#transfer-fees), **confirmed**: the player's rank enters the fee only through table A (`0x398478`, 16 ranks × 6 club-rank bands), which only the fee function reads | `--mod transfer-fees` (its fee tiers part): table A's rows ×0.5 for ranks 0–5, ×0.75 for 6–11, ×2 for 12–14 and ×3 for rank 15, so with `transfer-fees` ×1, ×1.5, ×4 and ×6 against retail (Nexxus's choice, 2026-11-19; the first, 2026-10-26, was ×2, ×1.5, ×2 and ×3 in the table, ×4, ×3, ×4 and ×6 in total, and left lesser players as money cheats); with `transfer-fees` the best player at a top club reaches about £246M | tested in PCSX2 at the low end with the first tiers (Nexxus's report, 2026-10-27, a German career on an LMASTER max build): lesser players' fees about 4× retail, with `transfer-fees`; on 2026-11-19 an 18-year-old of rank 10 listed at €12.3M and a 33-year-old of rank 8 at €4.8M (both ×3) were found too high, so the lower tiers were cut, and K.Kosaka's estimate then showed 1.5 times his retail one (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14); a fee above £120M not yet seen |
| Transfer fees higher, up to £250M | [`ECONOMY.md`](ECONOMY.md#transfer-fees), **confirmed**: one base (1,350,000.0, `0x247288`) starts every fee you pay and every offer you get; price kind 1 caps them at £120M | `--mod transfer-fees`: the base 2,700,000.0 and the cap 15,000,000 (£250M) in all four currencies (`0x24a1c8`–`0x24a21c`) | tested in PCSX2 (Nexxus's report, 2026-10-25): fees doubled; a save state holds the 15,000,000 cap in all four currencies. A fee above £120M, and any limit of the transfer screens, not yet seen ([`ECONOMY.md`](ECONOMY.md#transfer-fees)) |
| A bigger fanbase counts for more | [`ECONOMY.md`](ECONOMY.md#merchandise), **confirmed**: merchandise starts from a base by supporters, a flat table (12.5× from the smallest fanbase to the biggest); crowds and season tickets weigh popularity against a fixed part; TV offers vary only 0.9–1.15 by popularity | `--mod fanbase`: the merchandise bases ×0.5 at the bottom to ×3 at the top (`SIMPRG.REL 0x1d9ec8`), popularity weighted 195 for 130 and the fixed part 1,500 for 3,000 in crowds and season tickets, and the TV factor 0.75–1.25 | merchandise income much lower (Nexxus's report, 2026-10-27, a German career on an LMASTER max build), as the halved bases of a small fanbase and `merch-costs` predict; the top of the scale, crowds and TV offers not yet compared. Goods prices stay, and their costs are `merch-costs` (below) |
| Dearer PR events | [`ECONOMY.md`](ECONOMY.md#pr-events), **confirmed**: an event costs its record's `+0x14` × 300, £5,000–£500,000 | `--mod pr-costs`: × 600 (`0x20deec`), so the booking and the refund both double | tested in PCSX2 (Nexxus's report, 2026-10-27, a German career on an LMASTER max build): PR events cost double |
| Dearer camps and tours | [`ECONOMY.md`](ECONOMY.md#camps-and-tours), **confirmed**: rates by camp level and region, and by tour region, × the squad × 300; a tour earns £1.2M–£6.3M against under £1M | `--mod camp-costs`: the camp rates × 2 (`SIMPRG.REL 0x1ce4e8`); `--mod tour-costs`: the tour rates × 3 (`0x1ce6c0`), so a tour where the club is little known about breaks even. Tour income unchanged | built. **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05): camps cost twice as much. The tours' cost isn't reported |
| Dearer merchandise stock, smaller margins | [`ECONOMY.md`](ECONOMY.md#making-the-stock), **confirmed**: a unit of stock costs 30% of its price, less a bulk discount of up to 40%, paid when ordered (payment 22), so goods sell at margins of 70–82% | `--mod merch-costs`: the unit cost 50% (`SIMPRG.REL 0xbcce4`) and the discounts halved, down to 80% for the biggest lot (`0x1d10d8`); margins 50–60% | tested in PCSX2 (Nexxus's report, 2026-10-25): orders cost half the price a unit, the biggest lot gets 20% off, margins 50% ([`ECONOMY.md`](ECONOMY.md#making-the-stock)) |

Ideas for the harder economy (Nexxus's), with where each lives. All
are built now: the first three as `--mod harder-economy`, the fourth as
`--mod season-status` and the rest in `--mod balance` (above):

| Idea | Where it lives | Known |
|---|---|---|
| Dearer facilities and their upkeep | `PLRESOURCECOMMON.PAC` entry 0 facility records: build cost, a tenth-size second cost at `+0x1c`, upkeep ([`ECONOMY.md`](ECONOMY.md#build-costs)) | **confirmed**: costs and upkeep are data, so this is a data edit; the business cycle and sponsor discounts still scale the build cost |
| A wider ticket price range | the plan screen's limits (`SIMPRG.REL 0x3ef94`, `0x3ef98`) and the ticket demand table (`0x556250`, rows by price, thresholds at `0x556120`) ([`ECONOMY.md`](ECONOMY.md#the-ticket-demand-value)) | **confirmed**: both are fixed at 60–300 (£10–£50). Widening the screen alone makes every price past either end draw the same crowd as that end, so the table needs new rows as well |
| Dearer advertising | the ad budget's limit (`SIMPRG.REL 0x3eec0`) and what it buys: ticket demand up to 30,000,000 and budget ÷ 600,000 supporter popularity a month ([`ECONOMY.md`](ECONOMY.md#what-the-ad-budget-does)) | **confirmed**: payment 17 is a twelfth of the budget a month, so a dearer ad means a smaller effect per pound (the 600,000 divisor and the table's 3,000,000 step are at the sites listed in [`ECONOMY.md`](ECONOMY.md#what-the-ad-budget-does)), not a higher price |
| Season tickets for top clubs | the status factor in `pwkUnkei_GetExpectSeat` (`0x272838`–`0x2728dc`) | **confirmed** bug: every club status above 10,000 gets 0.6, so the 0.7–1.0 steps for higher status are never reached ([`ECONOMY.md`](ECONOMY.md#season-tickets)). Built as the restoration `--mod season-status` (above) |
| Dearer overseas bases, investment in them and their upkeep | `PLRESOURCESIM.PAC` entry 1: set-up cost per region and level rates (`_GetOverseasBranchEstablishCapital`, `0x232d88`; [`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#entry-1-overseas-branches)), payments 18–19 | built as `--mod overseas-bases` (above) |
| Merchandise: dearer to stock, bigger margins | income 7 (Merchandise), `pwkGd_GoodsMonthlySales` ([`ECONOMY.md`](ECONOMY.md#merchandise)) | built as `--mod merch-costs` (dearer stock, margins 50–60%) and `--mod fanbase` (sales by fanbase), above ([`ECONOMY.md`](ECONOMY.md#making-the-stock)); the shop prices (shop list `+0x8`, `0x241a00`) stay |
| Reputation harder to raise | your club rank is the club status >> 11 ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)) | built as `--mod slow-reputation` (above) |
| Dearer players by rank, the lowest at retail, the best up to £250,000,000 (a top tier, a "football icon") | transfer fees (income 9, payments 14) and the price limits ([`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#salary-limits)) | built as `--mod transfer-fees`, which holds the fees by rank (above) |

### The third tier

`--mod third-tier` (group `leagues`; Nexxus's idea, design agreed
2026-10-26) gives every nation a third tier and a harsher end to a
career.

The design:

- Every nation has a third tier that isn't played on screen, in all six
  leagues, whether you play there or not.
- Only the second division's **last** club goes down each season, and
  one third-tier club, chosen at random, comes up.
- In your own nation only, two clubs start in the third tier, sent down
  from the second division at the start, so the second division with
  your club and the rival in it has its real size (England 24). The
  other nations' second divisions don't take your club and the rival,
  so they keep their clubs, and their third tiers start with their
  three real clubs (Nexxus's correction, 2026-10-27). One club down
  and one up each season keeps every tier at its starting size.
- A player who finishes last in the second division loses at once,
  after one season, so they never end up in the third tier.
- Third-tier clubs should still show in the other clubs' club info and
  in the world rankings, if the game allows it.

What the code and data show, and how it was built:

- **The game over.** **Confirmed** (`SIMPRG.REL 0x15d958`): from 2007,
  with your club in the second division, the game ends when your final
  rank in each of the last two seasons is past the division's line,
  which `0x15d8f0` takes from the `down` place slots of its
  `REGULATION.TBB` row (the club count less the slot's count). The
  warning before it (`0x15da60`) uses this season's live rank and last
  season's. `patch_disc.py --mod third-tier` (built as `one-season-end`)
  makes both decide on one season (Nexxus's report, LMASTER Mod 0.7.0
  max, 2026-12-05: both follow the final table, as seen in earlier
  testing). With the
  down count at 1, the line is the last place. Both checks test the
  year with `year < 2007` (`0x15d978`, `0x15da80`), and the year end
  reads the season's own year, so retail spares 2006-07, your first
  real season. Under the third tier a club last in 2006-07 dropped
  into the tier instead of losing (Nexxus's report, LMASTER Mod 0.9.0
  max, 2026-12-15), so `third-tier` starts both from 2006 (Nexxus's
  choice, 2026-12-15). The opening playoffs (2005) stay outside the
  check. Not yet seen in the game.
- **A third tier was planned.** **Empirical**: every second division's
  `REGULATION.TBB` rows, own-nation and other-nation versions (UIDs 1
  and 2, 11–12, 20–21, 29–30, 39–40, 48–49), send their bottom two
  "down" to a competition the disc has no schedule for: 50 England, 51
  France, 52 Germany, 53 Italy, 54 Spain, 55 Netherlands. The past
  records' seed table (`PLRRSRC_INITTEAMDATA.TBB` table 1) has 56
  competition rows, of which the game reads 49
  ([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md)). So the six third tiers
  look like a cut feature, and competitions 50–55 are where they would
  go.
- **The third tiers are named and have clubs.** Competitions 50–55 are
  "English League 1", "French League Division 3", "Third German
  League", "Italian League C", "Spanish League Division 3" and "Third
  Dutch League" (message category 100009). Their UIDs, 142–147
  (`first-promote`, turns 93–95), are the tutorial's promotion playoff:
  your club (team 1) against three clubs of that nation's third tier
  (**empirical**, `schedule.py entry DAT/PARAM 142`): England's 442–444
  are Gillingham, Nottingham and Rotherham, France's 445–447 Angers,
  Valence and Niort, Germany's 448–450 Essen, Oberhausen and Trier,
  Italy's from 451 Genova and Venezia. Clubs 442–459 have club records
  (`PLRESOURCESIM.PAC` entry 3) but no squads (`OTEAMMEMBER.TBB` covers
  3–441).
- **Past records stop at 48.** **Confirmed**:
  `pwkRec_GetCompePastRecord` (`0x253590`) refuses competitions from
  49 (`slti 0x31`); a record is 0x98 bytes at save block 5 `+0x260 +
  compe × 0x98` (team ids from `+0x8`, 32 of them). So competitions
  50–55 keep no record a `LAST_RANK` slot could read.
- **No room for more records.** **Confirmed**: the 49 past records end
  at block 5 `+0x1f78`, and the non-resident clubs' league records begin
  at `+0x203c` (`0x24d330`: up to 146 records of 0x1c8 bytes, found by
  `bsearch`), so 196 bytes lie between: not enough for six more records.
- **Clubs 442–459 can't join a league as they are.** **Confirmed**: a
  non-resident club (442 on) gets a temporary league record and its 25
  players from the database (`0x24d6b0`: ids `0x63f7` + 25 × (club −
  442), 25,591 onward); for such a club `pwkOteam_GetPointer`
  (`0x24b788`) returns club 3's record (`pwkOteam_Team2Otindex` maps
  only 3–441, and −1 becomes record 1), so code that updates a league
  club's block 2 record (main league, rank) would change club 3's. In
  the retail layout block 2 has no room for more records.
- **The plan: grow the save (Nexxus's choice, 2026-10-26).** LMASTER
  full saves are separate already (`mod-saves`), so the third tier may
  break save compatibility. **Confirmed** for the approach: the blocks'
  sizes come from the table at `0x533ac8`, and `PlPworkTask`
  (`0x21d6f0`) allocates their sum from heap 6 in a shuffled order, so
  all code reaches a block through `get(i)`; block 2's serializers loop
  a fixed 440 records (`SAVEPRG.REL 0x29548`, `slti 0x1b8`), and
  `pwkOteam_Team2Otindex` (club − 3 < 439) can map clubs 442–459 to
  records 440–457 by its bound alone. The phases:
  1. The save: block 2 gains 18 records for clubs 442–459, and block 5
     seven past records for competitions 49–55 at its end, with
     `pwkRec_GetCompePastRecord` sending them there; the serializers
     read and write the new space (`save.py` follows, as it runs them).
     **Built** (as `save-expand`, now part of `--mod third-tier`), with
     an LMASTER code segment in
     the executable for the new code
     ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-bigger-save---mod-third-tier));
     tested in PCSX2: a converted career loads, saves and loads again
     (Nexxus's report).
  2. Clubs 442–459 as full clubs: the game's limits 440 (`0x1b8`), 441
     (`0x1b9`) and 442 (`0x1ba`), each checked; their records and squads at
     the start. The club info screen and the world rankings should then
     list them. The 206 sites are sorted in
     [`CLUB_LIMITS.md`](CLUB_LIMITS.md), about 65 of them about clubs.
     The order (Nexxus's choice to go on carefully,
     2026-10-26): (a) the resident checks and the club loops, with
     squads for 442–459 added to `OTEAMMEMBER.TBB`; (b) the buffers and
     arrays sized for 441 clubs (`ClubRank`, the club-rank list, the
     schedule's club lists, the transfer AI), each read and resized;
     each step a switch of its own, tested on a disc. Step (a) is
     **built** (as `tier-clubs`)
     ([`CLUB_LIMITS.md`](CLUB_LIMITS.md#--mod-third-tier-the-clubs-phase-2a)),
     tested in PCSX2 (a new career and the tutorial's playoff). Step
     (b) is **built** (as `tier-lists`)
     ([`CLUB_LIMITS.md`](CLUB_LIMITS.md#--mod-third-tier-the-lists-phase-2b)):
     the
     club-rank list, the transfer AI's lists, the offers' lists and the
     world ranking hold 459 clubs; tested in PCSX2 so far: the All
     Clubs Ranking lists every club (Nexxus's report).
  3. The schedules: six hidden third-tier leagues every season (three
     real clubs, and in your nation the two sent down), the second
     divisions' last club down and the tier's winner up, two clubs sent
     down at the start in your nation,
     `REGULATION.TBB`'s down count 1, and the one-season game over. Nexxus's
     choices (2026-10-27): the third tiers get **new UIDs**, 165–170
     and their own-nation versions 171–176 (UID 164 is the default
     rules, [`UID_LIMITS.md`](UID_LIMITS.md#164-is-no-competition)), so
     the tutorial's playoff (UIDs 142–147) and VS mode's leagues
     (148–163) stay as they are; every table and loop sized for 164
     schedules was found first, as in phase 2. The club
     that comes up is the **tier's winner** (`LAST_RANK` rank 1 of its
     competition), which changes each season as the games are simulated.
     **Built** (as `tier-uids`), (a) the leagues and (b) the
     movements
     ([`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3));
     tested in PCSX2: a German career's season end moves the second
     division's last club down and the tier's winner up, in your nation
     and the others, after the fix that keeps the tiers' results
     ([`UID_LIMITS.md`](UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3)).
     The rival goes down like any club (Nexxus's
     choice, 2026-10-27). Step (b): the movements, and your nation's
     tier at 5 clubs (an own-nation version of each tier, as the second
     divisions have). Found for (b), **confirmed**:
     - `ScheCallback_ProcPromotion` (`0x1131c8`), once at a career's
       start, puts your club and the rival in the first two empty places
       of your second division's past record (the nations' second
       divisions in a 6-entry table at `0x51ad70`, nations 1–6 to
       competitions 1, 7, 12, 17, 23, 28); that is how they become ranks
       25 and 26 in England.
     - The past records are seeded for competitions 0–48 only
       (`0x253200`, `slti 0x31`); the seed table's rows 49–55 are empty.
     - `CScheEuro::calcCompetetionFinish` (its `slti 0x31` at
       `0x205fa8`) writes no record from competition 49 on. Past it,
       the yearly honours (`pwkRec_GetCompeConventionRecord*`,
       `0x253af8`–`0x253c58`) exist for competitions 0–48 only and
       return null past them, so a third tier must write its table and
       skip the honours and the title effects.
     - Every own-nation version of a domestic UID (second division,
       cup qualifying, cup, league cup) differs from its other-nations
       version only by your club's and the rival's places, the cups
       chaining on through `NOW_RANK` of their own versions. With your
       second division at its real size, each becomes a copy of its
       other-nations version, its UID references moved to the own ones.

     The plan for (b): each season a second division takes its own
     ranks but the last plus its tier's rank 1, and a tier its own ranks
     from 2 plus the second division's last. Season 1 is seeded so that
     holds: a second division's seeded last place holds a tier club, and
     the tier's rank 1 that last club. In your nation,
     `ProcPromotion` instead places your club and the rival in the
     second division's ranks S − 2 and S − 1 and sends the two below
     them down to your nation's 5-club tier. A tier club in a seeded last
     place plays that nation's cups in season 1, as relegated clubs do in
     later seasons.
  4. Two seasons played in PCSX2: done for a German career (the
     tiers' winners up, the last clubs down).

  The five switches it was built as are **one switch now, `--mod
  third-tier`** (Nexxus's rule: switches that need each other are one
  feature), in `--mod leagues` (LMASTER full and max); it turns on
  `mod-saves` itself and
  needs `--copies` and `--dat`. The machinery under it is no switch: the
  LMASTER code segment (`code_segment_words`) and the save-growing
  wrappers (`save_grow_words`) are there for any later feature, and the
  old names are taken as `third-tier`. A full LMASTER build was compared
  entry by entry with one without the third tier: only the third tier's
  own files and entries differ, `national-cups` and `league-balance`
  applied on top of its schedule packs, and the switches whose PRELOAD
  edits share its rebuilt packs (`drill-names`, `injury-lines`,
  `facility-tiers`) land as entry edits of the rebuilt packs.
- **Other Club Info** lists a nation's clubs from a loop that stopped at
  441; `third-tier` runs it to 459, so the tier's clubs are listed
  (tested in PCSX2, Nexxus's report, 2026-10-27;
  [`CLUB_LIMITS.md`](CLUB_LIMITS.md#--mod-third-tier-the-lists-phase-2b)).
  What is left to trace is in [`UID_LIMITS.md`](UID_LIMITS.md#still-unknown).

### The third tier in the Information menu

`third-tier` also lists each nation's third tier in the Information screen's
Competitions menu, in the cup qualifying round's place, which leaves
the menu in every nation to make room (Nexxus's choice: three rows
were full); the qualifying rounds still play. The menu is a fixed
table of competition ids in `SIMPRG.REL` (`0x213a40`,
[`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md#competitions)); the switch
rewrites the six nations' rows, 72 bytes, as division 1, division 2,
cup, league cup, the tier, then the play-off where there is one.
**Tested in PCSX2** (Nexxus's reports, screenshots and save states,
2026-12-03): the first build put the tier last (after the play-off)
and the menu showed it, greyed like the others, but its pages were a
cup round's ("Play-off" in England, "First qualifying round" in
Germany, Trophy greyed). The states showed why: the page opens the
right schedule (UID 173 for Germany's tier, 166 for France's, read
from the module's selection), but an entry's pages come from its
**slot**, not its competition. The menu tree (walker `0x478`, items at
`0x212f00`) codes a slot as heading × 10 + entry (20–25 under Your
Country, 30–35 under another nation) and its children as code × 10 + i,
each labelled by its code; slot 4 is the qualifying round's (240/241,
340/341) and slot 5 the play-off's. So the switch keeps the tier
in slot 4 in every nation and the play-off in slot 5, and patches the
walker: its two child branches (`0x638` and `0x6d4`) become one, and
the words freed turn parent 24 into 21 and 34 into 31, so the tier's
slot gets the second division's league pages (League Table, Top Goal
Scorers, Assists, Ratings, Match description, Facts, Records). The
second build showed the walker alone isn't enough (Nexxus's report
and states, 2026-12-03, `LMAST-test-tiermenu3.iso`: the node was 210,
League Table's code, but the window still listed "First qualifying
round" and "Match description"): the window takes its number of
items and their labels from the slot's own item entry. So the switch
also gives codes 24 and 34 the second divisions' entries (7 and 6
items from label 0, `0x213168` and `0x2131c8`; Japanese `0x20f560`,
`0x20f5c0`). The relocated words in the branch keep their place, and
the heading and entry are set when the slot is chosen (`0x3604`,
`0x3668`), so the pages still read the tier's schedule. Built and read
back on both releases. **Tested in PCSX2** (Nexxus's screenshots,
2026-12-03, `LMAST-test-tiermenu4.iso`, a German career in August):
the 3rd German League opens League Table, Top Goal Scorers, Assists,
Ratings, Match description, Facts and Records, its Records page shows
its rows (N/A before any game) and its Match description the tier's
own badge (Dritte Deutsche Liga), and French League Division 3 opens
the other nations' six league items. Still to see: a table with
games played, and a play-off's pages. The Records page then showed
N/A: it copies one of two records, your nation's first or second
division's (seven rows of a club and a value, block 5 `+0x31954`,
[`RAM_SEASON.md`](RAM_SEASON.md)), and a tier is neither. So the
switch also gives each tier a made-up record from its own clubs
(Nexxus's request, 2026-12-03), on the scale of a real third tier's
season as the retail records are on the second divisions': the end
of the page's setup (`SIMPRG.REL 0x66600`, five words, one run so the
Japanese build places it whole, `0x65c84`) jumps to a 20-word routine
in the code segment (`0xec100`, for which it grew to `0xc300` bytes) that
copies the tier's record (table at `0xec160`, 6 × `0x38` bytes) over
the page's copy for competitions 50–55. The record is fixed: the
game's record updates (`0x254568`, `0x254630`) write only the two
saved records, which is enough (Nexxus's choice, 2026-12-03: fixed
records are fine, so long as the page shows more than N/A). Built on both releases (the page's record is `+0xac4` on
PAL, `+0xac0` on the Japanese build, read from the setup's own
`addiu`). **Tested in PCSX2** (Nexxus's screenshots, 2026-12-03,
`LMAST-test-tiermenu5.iso`, a German career in August): the 3rd German
League's Records list Essen (clean sheets sequence 9, consecutive wins
12, most goals scored 81), Trier (least goals conceded 23, worst
defeat 72) and Oberhausen (longest losing run 9, least goals scored
24), and the 2nd German League's are the retail ones. A tier club's
players then showed their league block (competition, games, appraisal
points, goals) from the tier's Top Goal Scorers but not from club info
(Nexxus's screenshots, 2026-12-03): club info reads the club's main
league, which was −1 for every tier club, as the club ranking sets it
only for the leagues in `CLUB_RANK_SYSTEM.TBB` table 4
([`PARAM_DIR.md`](PARAM_DIR.md#club_rank_systemtbb-the-club-rankings-tables)).
So the switch adds the twelve tier UIDs (165–176) to table 4 as
division 2 of their nation (the file grows by 96 bytes), and rewrites
the ranking's store (`SIMPRG.REL 0x150e68`, 14 words, the relocated
`jal` at `0x150e94` kept; Japanese `0x14f280`) to skip its 6 × 2 table
for a division 2. Built on both releases. **Tested in PCSX2**
(Nexxus's screenshots, 2026-12-03, `LMAST-test-tiermenu6.iso`, a new
German career in August): Rotherham's goalkeeper, from club info,
shows the English League 1 block (1 game, 6.00), and Cottbus's the
2nd German League's as before.
The player screen's other pages need no change. Page 1's league block
is `WP::CDetailManager::ConvertPlayer_CompeRecord` (SLES `0x284f90`):
it takes the league UID from the team's `PlTeamData +0x41f4`, which
`pwkOteam_GetTeamData` (`0x24ba08`) copies from the club record's
`+0x9c` (the main league above), and the figures from
`jmScheEuro_GetPlayerRecord` (`0x2e71f0`), and shows nothing when that
fails. Page 3 (Season and Career Stats, your players only) would leave
tier matches out, since `PLRESOURCESIM` entry 8 lists UIDs 0–163 only
([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#entry-8-statistics-row-per-schedule-uid)),
but your club never plays a tier match (the game is over first,
Nexxus's note), so it stays as it is.
(A rewrite of the
competition lookup `0x4718` tried first is taken out: the states showed
the opening play-offs, UIDs 142–147, aren't loaded in the season, so
the lookup already finds the tier.)

The tier's Match description was empty: the page shows message
30001:(100 + its competition) (`SIMPRG.REL 0x149f90`, the task's
`+0x18`; the second divisions' are 101, 107, 112, 117, 123 and 128), and
retail has none for competitions 50–55. So the switch adds
30001:150–155 in the five European languages (Nexxus's request,
2026-12-03), each made from its second division's: the Player
Regulations as they are (a tier copies its second division's
regulation row), "3 team league (5 teams in your nation)", and a
Promotion section, the winner up to the second division and its last
club down in its place, named through that division's own variable
(`{var:1:3156}`, `4044`, `4048`, `4012`, `4054`, `3154`, as the first
divisions' Relegation lines name it), so `real-names` reaches it. The
club count is written out: the second divisions' `{var:30001:70}` is
`plRec_MatchRegulations(page value, 1)`'s club count (`0x96098`), a
`REGULATION.TBB` row by UID read with a competition, which for 50–55 is
another competition's row. The 30001 files don't have room in their
slots (about 2 KB of text in each language, 0.4–1.3 KB free after the
Relegation lines), so each takes one more sector and the later entries
of `MES.PAC` move; the build writes `MES.PAC` whole, moves it if it
needs to and rewrites the executable's copy of its index (`0x34df50`,
[`REBUILD.md`](REBUILD.md#archives)). The Japanese release gets the same
in slot 0, Claude's draft in need of a checker
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc)).
Built on both releases. Over a whole season of LMASTER max
(Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05), the third tier's Information menu works.

The menu, the Records and the main leagues were built and tested as a
test switch, `tier-menu`, and merged into `third-tier` for LMASTER
0.7.0 (Nexxus's choice, 2026-12-03); `tier-menu` is now an alias. What
is left to see is in [`TESTING.md`](../TESTING.md#the-third-tier), on
a whole season with LMASTER max.

## The text

`--mod third-tier` rewrites the messages that state the rules the tier
changes, in English, French, German, Italian and Spanish (Nexxus's
choice, 2026-10-27, from a reviewed draft): 136 messages, 27 in each
language and one name. With the tier your second division has its real
size, two clubs fewer than retail's own version, its last club goes
down to the tier, and finishing last ends the game after one season
(retail: two seasons past a line).

| Messages (`MES.PAC` category:id) | What changes |
|---|---|
| 487:1100–1105, the advisor's intro to your division | the club count and matches (England 24 and 46, France 20 and 38, Germany 18 and 34, Italy and Spain 22 and 42, the Netherlands 20 and 38), and a last line: finishing bottom is game over |
| 487:1200–1205, Game Over conditions (help) | point 2: finishing last (24th, 20th, 18th, 22nd, 22nd, 20th) at the end of a season |
| 30003:1, the game over screen's conditions | point 2: finishing last in the division at the end of a season |
| 35680:0, the advisor's warning | finishing bottom this season, not twice |
| 487:902, the game over message | "we finished bottom of the league", not "nothing for the past two seasons" |
| 30001:101, 107, 112, 117, 123, 128, the second divisions' rules screens | a Relegation section: the club placed last goes down to the tier, by name |
| 832:433, 436, 442, 438, 440, 445, the second divisions' season-start news | a closing sentence: the bottom club goes down to the tier |
| 30001:150–155, new: the tiers' Match description | structure, regulations and promotion ([above](#the-third-tier-in-the-information-menu)) |

Which message belongs to which nation (**empirical**, from the data):
the intros hold the retail sizes in the order England, France, Germany,
Italy, Spain, Netherlands (26, 22, 20, 24, 24, 22); the Game Over texts
follow it, and their Italian versions name each nation, so 1204 is Spain
and 1205 the Netherlands, where the other languages repeat Italy (1204)
and Spain (1205). The rules screens go by their promotion rules, and the
news by the competition in each news record's date rule
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md)): competitions 1, 7, 12,
17, 23 and 28, the second divisions. The code that picks the intros and
Game Over texts isn't traced (no script or code site names their ids).

Retail slips in the same messages are fixed on the way: "216 equipos"
(26) in the Spanish text of England's intro, a stray "Vereine" in the
German text of Italy's, "41 partite" (42) in the Italian text of the
Netherlands', the Spanish name of the Dutch tier, "Cuarta Liga
Holandesa" (fourth, 11:1147), the Spanish game over screen's point 3,
cut off at "es menor" (less than 8), and the nations of 1204 and 1205.

`patch_disc.py` keeps the edits as short replacements and its own
sentences (`tier_text_edits`), applied to `MES.PAC` by a target hook
(`target_tier_text`): the disc's own file, or one a target writes (the
editor's Text tab), which keeps its own edits. Every edited file stays
in its slot; the 30001 files, with the tiers' Match descriptions added,
take one more sector each and move the later entries; `--copies` carries category 832 to its
copies in `PRELOAD/NEWS1`–`5.PAC` and 11_5 to `STATIONMES5.PAC`. The Japanese
release gets the same edits in slot 0 (`tier_text_edits_jp`, 2026-11-21), in
need of a checker who reads Japanese
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc)).
**Checked** on `LMAST-test-max-germany.iso` (2026-10-27): the 136
messages read back as built, every other message equals the build
without the text, and the five `NEWS` copies of 832 equal `MES.PAC`'s; a
`--mod lmaster-full` build with a `MES.PAC` target keeps the target's
edit and gets the text. **Tested in PCSX2** (Nexxus's report, 2026-10-31,
`LMAST-test-season.iso`, a German career in English): the advisor's
intro gives 18 clubs, 34 matches and the game over at the bottom, the
help's Game Over conditions say last place (18th), the 2nd German
League's rules screen has a Relegation section and the season-start
news says the bottom club goes down. The other languages aren't seen.

The economy switches (tickets, adverts, fees, costs, reputation) need
no text: no message states their old limits.

## Retail text fixes

Messages the retail game itself gets wrong, fixed in LMASTER lite by
`--mod retail-text` (group `text-fixes`; built 2026-10-30, tested in
PCSX2 with the real names, below). The third tier's text, which states its own
rules, is separate ([The text](#the-text)).

| Message | Retail | Fix |
|---|---|---|
| Game Over conditions, Spain (`MES.PAC` 487:1204), point 2 | English names "Italian League B" (and says "23th"), German "Italienische Liga B"; French, Italian and Spanish are right | Spain's second division, 23rd place, in English and German |
| Game Over conditions, the Netherlands (487:1205), point 2 | English "23th in Spanish League Division 2", French "division espagnole", German "23." and "Spanischen Liga 2", Spanish "2ª Liga Alemana"; only Italian is right | the Dutch second division, 21st place, in those four languages |
| Spanish intro to the division (487:1100) | "Hay 216 equipos" | 26 |
| Team 435's name (categories 3, 4 and 100003, ids 2435 and 3435) | "AL-Hyde" | "Al-Hyde" (Nexxus's report), in all five languages |
| The youth academy's second comment on a candidate (700:8657-8663) | "He seems to have almost no potential" and so on: the Japanese rates star quality, so it can contradict the summary line ("a superb player with great potential"); 8659 says charisma in English and Spanish, is untranslated in French and Italian, and repeats 8657 in German | the same seven lines rate charisma ("almost no charisma" up to "superb charisma") in all five languages ([`EVS_PROCEDURES.md`](EVS_PROCEDURES.md#youth-candidates-comments-partly-confirmed); Nexxus's report, 2026-11-10) |
| The player editor's legend names (2000:9064, 9113, 9117, 9164, 9264) | "juurgen kohler", "mathias sammer", "kenpes", "mario kenpes": the editor matches the typed name exactly, so these legends answer only to the misspelling | "jurgen kohler", "matthias sammer", "kempes", "mario kempes" in all five languages ([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-legends)). The *Captain Tsubasa* rows (78–99) keep their names, since they may make way for the LMAST community (Nexxus's choice, 2026-12-03), but lose the leading or trailing space of 21 strings ("benji price ", " bruce arper"), which had to be typed too (Nexxus's choice, 2026-12-03) |

The point-2 fixes follow the Italian texts, which name each nation's
own league and place. Category 487 has no `PRELOAD` copy, so its files
grow inside their slots in `MES.PAC`; the name keeps its size, so the
switch patches its copies in `PRELOAD/STATIONMES1`-`5.PAC` (categories
3 and 4) and `PRELOAD/SIMLOCALMEM1`-`5.PAC` (100003) byte for byte, and
lite needs no `--copies`. The charisma lines keep their file's
size (the spare bytes are spaces after message 8663), and the switch
patches their copies in `PRELOAD/TACTICSLARGE1`-`5.PAC` and
`TACTICSMATCHLARGE1`-`5.PAC` too, since which copy the youth screen
reads isn't known. Built 2026-11-10. **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05):
the youth candidate's second comment reads as the charisma lines; which
screen and copy isn't recorded. Seen again in English (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14); German
8659 is not seen. A `MES.PAC` target gets the fixes in
its own bytes. With `third-tier`, the tier's text rewrites point 2 again
and finds the Spanish fix in place; with `real-names`, team 435 becomes
Al-Sadd. The Japanese release is left alone.

Other retail typos seen while making the name table, not fixed:
"Repulic of Ireland" (category 3) and "Motherwwell" (category 100003).

The switch also translates the few messages PAL left in English in one
of the four other European languages (`SRC/text_fixes.csv`, Claude's
draft, unchecked by a native reader): the German names of the Golden
Club Cup, the World Club Cup, the Asia-Oceania Club Cup and the
American Club Cup (9:10039-10042, 11:1082-1083); the 16 custom
competition formats in all four languages (11:1148-1163, "4-Team H&A
League" and so on, kept short with "A/R", "Hin/Rück" and "ida/vuelta");
and three Spanish lines of the sponsor negotiation (35007:5-6, 35009:6).
A message must be missing or still the English text, or the build is
refused. Categories 9 and 11 have copies in `PRELOAD/STATIONMES`
(11_2-11_5.mbb in `STATIONMES2`-`5.PAC`, 9_3.mbb in `STATIONMES3.PAC`),
and the translations make those files 12 to 108 bytes longer, so the
switch rebuilds the four packs with the new files; each still fits its
23 sectors, so only its size in the directory changes. Until
2026-12-19 the switch patched only the copies of 3, 4 and 700, so
without `--copies` (lite) these copies and the 100003 ones in
`SIMLOCALMEM` kept the retail text; a `--mod retail-text` disc now
holds the same bytes as its `MES.PAC` in all 30 copies (2026-12-19).
The rebuilt packs are not yet seen in the game on a lite disc (classic,
full and max already rebuild them through `--copies`). The scan of all
534 categories found no other message in these
languages that is "dummy", missing or English and is real prose. What is
left is placeholder text in every language, English included, and is
listed in [Still unknown](#still-unknown): the coach's comments on a
player's drills and roles (700:500-1407, 835 messages that read
"PartnershipTraining 0" and the like), the debug and credit tables
(categories 5, 8, 493, 494, 833) and 876 messages in
categories 210-219 that read "test" (the Japanese has real text). Names that are the same in every language
(places, people, clubs) are not untranslated.

## Owner pronouns

The retail game speaks of you, the club owner, as a man: the fans say
"he's got my vote", the news says the owner "has expressed his
delight", the secretary greets you as "Mr.", and the other languages
add their own titles and masculine forms. `--mod owner-pronouns` (group
`text-fixes`, so in every edition; Nexxus's choice, 2026-12-13) makes
the game speak of you as they/them: English he and his become they and
their, and French, German, Italian and Spanish are reworded so nothing
stands for you as a man. Footballers, coaches, the rival's owner and
the other characters keep their own words. Built 2026-12-13; not yet
seen in the game.

Every change is a row of `SRC/owner_text.csv`: the category, the
message id, the language, the retail text and its replacement. 286 rows
change 275 messages (17 English, 38 French, 47 German, 142 Italian, 26
Spanish, and 5 Japanese), so a later switch that lets you choose at the
start of a career can take the same list as one of its versions. The
rows of language 0 apply to the Japanese release only, and those of 1-5
to the PAL release only (the PAL release never shows language 0).

| Language | What the retail text does | What the switch writes |
|---|---|---|
| English | he, his and "he's" for you in seven fan comments (1022) and four news items (832:276, 279, 333, 334); he and his in the new club's opening newspaper (494:60, 63, 69, 203); "Mr." before your name (35518:0, the secretary; 35574:0, the rival) | they, their, "they're"; your name alone |
| French | "il", "lui", "le propriétaire", "le patron", "Cher", "Mr." and masculine agreement ("prêt", "occupé", "intéressé", "sûr", "ravi", "préoccupé") | "à la tête du club", "la direction", your name alone, and sentences that need no agreement |
| German | "er", "seine", "der Besitzer", "Vereinsbesitzer", "der Vorsitzende", "Herr", "Lieber", "Mr." and "Chef" for you (18 lines of the staff's talk and the fans' comments) | "von der Vereinsspitze", "an der Spitze des Vereins", "Hallo", no title |
| Italian | "Signor" or "Sig." before your name in 114 places, "lui", "il proprietario", "Caro", "Mr." and masculine agreement ("pronto", "sollevato", "lodato", "criticato", "legato", "interessato") | your name alone, "alla guida della squadra", "Salve", and sentences that need no agreement |
| Spanish | "él", "el propietario", "el dueño", "Estimado" and masculine agreement ("listo", "apegado", "alabado", "criticado", "preocupado", "verlo") | "al frente del club", "la directiva", "Hola", and sentences that need no agreement |

The lines were found with `mbb.py dump` and searches for your name's
two variables (`{var:1:7}` and `{var:1:10}`, both filled by
`SetOwnerName_Keyboard`) next to a pronoun, a title or a masculine form,
in every language, and each hit was read in context. A message that
names you only through a word like "the boss" was searched for in
English; in the other languages the search covered the nouns and
adjectives above. The newspaper scenes of a new career (MES 494) put
each line of the scroll in a message of its own, so your name and the
pronoun that follows it are in different messages; that search missed
them, and Nexxus saw "he" there in the game (Nexxus's report,
2026-12-14). Their 13 rows were added the same day, and a search of
every scroll file of that kind (messages split by `SPACE` and `PAUSE`
lines) for the same words finds only the rival's owner and the staff
credits. Tested in PCSX2 on the rebuilt `LMAST-test-omnibus.iso`: the
opening newspapers call you they/them in English (Nexxus's report,
2026-12-14). The other four languages' rewording is Claude's draft,
unchecked by a native reader. It ships as it is until someone reports a
mistake, as the Japanese text does (Nexxus's choice, 2026-12-13).

The Japanese text calls you さん in dialogue and 氏 in the news, both
used for anyone, and no 彼 in it stands for you. Only the rival's five
letters (563:1076-1080) address you as くん, which a senior uses for a
junior and most often for a boy; the switch makes them さん like the
rest (Nexxus's choice, 2026-12-13). It changes one byte per letter in
`MES.PAC` and the same byte in its copy in `PRELOAD/MAIL0.PAC`, since
くん and さん are the same length. The rival's 君 ("you") and the 君
after the name of a player who joins the rival's club (35107, 35108)
are left as they are.

Each row's old text is replaced in every copy of its message, and a row
that finds neither its old text nor its new one stops the build, so a
changed retail line can't be skipped without a word. A new line is
never longer than the longest retail line of its file, so it fits the
same boxes. Categories 500-504 (`TALK_NORMAL`), 522 (`TALK_CONTRACT`),
541 (`TALK_WITHDRAW`), 563 (`MAIL`) and 832 (`NEWS`) have copies in
`PRELOAD/<pack>1`-`5.PAC`, so their files keep their size and the switch
patches the copies byte for byte; lite needs no `--copies`. The other
files grow inside their slots in `MES.PAC`. A `MES.PAC` target (the
third tier's, the real names') gets the rows in its own bytes, after the
names, since no row holds a name.

### With retail-text

`retail-text` and `owner-pronouns` are both in `text-fixes`, so every
edition has both. No message is changed by both switches (checked over
every message of every language of `MES.PAC`, 2026-12-19): retail-text
changes 259 messages and owner-pronouns 271, and none is in both
lists. They share three message files, 487_2, 487_3 and 487_5.mbb (the
Game Over conditions and the division intros in French, German and
Spanish), where retail-text rewrites point 2 of 487:1204 and 1205 (and
the Spanish 487:1100) and owner-pronouns rewrites other messages. Each
switch rebuilds the files it changes, so planned from the retail
`MES.PAC` alone, the two wrote different bytes over each other's
messages in those files: from owner-pronouns' first build
(2026-12-13) until 2026-12-19, every PAL lite build stopped with
"switches clash" (LMASTER-Mod's 0.10.0 build found it). Classic, full
and max were not affected: their `MES.PAC` comes from `real-names`, and the two
switches' target hooks run on it in turn.

With both switches on and no `MES.PAC` target, owner-pronouns' plan
now writes both: retail-text's fixes first, then the owner's rows on
the fixed text, in the order the target hooks use, with both switches'
`PRELOAD` copies. Retail-text's own plan then writes nothing. Either
switch alone plans as before. The lite disc's `MES.PAC` equals
retail-text then owner-pronouns in all 133 message files they change,
and every copy either switch patches matches it (2026-12-19). Not yet
seen in the game ([`TESTING.md`](../TESTING.md#newer-switches)).

```bash
python SRC/patch_disc.py patch "<retail>.iso" out.iso --mod owner-pronouns
python SRC/patch_disc.py patch "<retail>.iso" out.iso --mod text-fixes
```

## Club kits

`--mod club-kits` (LMASTER classic, full and max) is one switch made of the four
parts described in the sections below, which keep their own headings
because each has its own tests: [Random sponsors](#random-sponsors) (a
sponsor and a kit supplier on every club's kit, and the 114 clubs with
licensed kits made generated), [Kit eras](#kit-eras) (new kits whenever a
club's era changes), [Kit standards](#kit-standards) (numbers, emblems,
number colours, keeper kits and the club-creation presets) and [Sponsor
tiers](#sponsor-tiers) (a club's main sponsor by its strength). The
parts share the code segment and the three multipliers of the seed, and
each needs the one before it, which is why they are one switch. With
`third-tier` and `club-eras` also on, the eras take the third tier's
clubs too ([Tier 3 eras](#tier-3-eras)). In the sections below, the names `random-sponsors`,
`kit-eras`, `kit-standards`, `sponsor-tiers` and `tier3-eras` mean these parts, which were switches of
their own until 0.6.0. The old names of the parts are
aliases of `club-kits`
([merged switches](#the-switch-levels)).

## Random sponsors

The sponsors part of `--mod club-kits` (before 0.6.0 the switch `random-sponsors`, in group
`graphics` before 2026-11-19; in LMASTER classic, full and max; built 2026-11-10; Nexxus's request) gives every club's kit a main
sponsor and a kit supplier, drawn again every season, and it also
unlicenses the Italian, Spanish and Dutch clubs. In the retail game only
your club (and the rival) show them: a computer club's kit request
carries sponsor 0 and supplier 0 (Nexxus's report, 2026-11-10;
[`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md)). **Tested in PCSX2** (Nexxus's
screenshots, 2026-11-10, `LMAST-test-sponsors3.iso` and `sponsors4`):
Real Betis, an unlicensed computer club, shows the chest sponsor
(Decentberg) and the supplier logo, as your club and the rival do; the
clubs of England, Australia and New Zealand work too, and England's
national team shows its kit maker and no main sponsor. The supplier logo
takes the colour of the shirt numbers, which is the game's own rule
(Nexxus's observation, 2026-11-19: the number colour also decides the
colour of the supplier logo, so a number colour has to show on the shirt
for the logo to show too; [`kit-standards`](#kit-standards) picks it so).

**The numbers.** `pwkTeam_GetUnif` (`0x26e9d8`) writes 0 to `PlUnif +4`
and `+5` at `0x26ec1c` and `0x26ec24`. The switch turns the first into a
call to code in the LMASTER code segment (`CAVE + 0x300`, 40 words,
`0xe0300` since the segment moved on 2026-11-19, `0xf8300` before; the
segment is the third tier's too, and the switch brings its program
header) and the second into a nop. The code gets the season from
`pwkGen_Keika` (`0x244430`, the season's first year less 2006, so it
changes when the season starts) and writes sponsor 1 + *h*₁ mod 199 and
supplier 206 + *h*₂ mod 7 for the club's team id, from two
multiplicative hashes whose three multipliers come from the
[LMASTER seed](#the-lmaster-seed) (`sponsor_hash` in `patch_disc.py` is
the same arithmetic; the first draft's were `0x9E3779B1`, `0x85EBCA6B` and
`0xC2B2AE35`). The numbers are records of MES category 10000: a PCSX2
state held your club's as 74 (a main sponsor) and 207 (Opnatis, one of
the seven suppliers, records 206–212). Over the 540 clubs and 20 seasons
every sponsor 1–199 and supplier 206–212 comes up, and no club keeps
both for the next season. In the states the opponent's `PlUnif` held
these numbers, copied into the match.

**The gate that hid them.** Writing the numbers was not enough, and four
builds drew nothing: the supplier range, the side fields (field 3 is the
front number, which appeared on the chest) and the builder's team test
(`0x2c4ab8`, which only changes the keeper kits) were not it. A workflow
of investigators over the code and four states found it (**confirmed** in
the code, and seen to work). `CUniformLoader::_load_edit` (`0x2c2848`)
loads the sponsor and supplier textures for every generated kit,
whatever the club (Betis's were loaded in the states, `CmnTex_005_064`
and `CmnTex_007_208`). Then `CUniformBuilder::_setup_texture_list`
(`0x2c5340`) throws them away: only teams 1 and 2 and the VS teams
(`0x21f`–`0x22e`) go on to the real sponsor and supplier lists
(`0x2c54e0`), and every other club gets the default list for both slots,
copied into texture list slots 4 and 6. The loader and the test are in
[`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#the-sponsor-and-supplier-logos-on-a-generated-kit).
The switch turns the `beqz` at `0x2c54d8` into a `j` to 20 words in the
code segment (`CAVE + 0x3a0`, `0xe03a0`; `0xf83a0` before the move): a computer club (teams 3–459) takes the
real lists, a national team (460–542) takes the real supplier list and the
default sponsor list, so it shows its kit maker and no main sponsor
(Nexxus: they should carry no sponsor, but suppliers are fine), and every
other team keeps the game's own test: teams 0, 1 and 2 and the VS teams.

**Your club and the rival are never touched** (Nexxus's rule, 2026-11-19:
their sponsorship is the game's own, and the rival's sponsors are its own).
`pwkTeam_GetUnif` (`0x26e9d8`) handles team 1 with the game's sponsor
functions (`pwkSponsor_GetMainSponsor`, `pwkSponsor_GetSupplier`), team 2
and the VS teams in branches of their own, and only the rest reach the two
stores the switch replaces (`0x26ec1c`, `0x26ec24`), so the sponsors' code
writes a sponsor and a supplier only for teams 3–542 and leaves any other
team that gets there at the game's 0 and 0. The first draft sent every
team but the nations to the real lists; with it, a career's club creation
froze on the Edit Emblem screen after the kits were edited (Nexxus's
report, 2026-11-19, a LMASTER max disc), so the gate now leaves every id
outside 3–542 to the game. `cluberas.py` runs both pieces of code against
every team id from 0 to 599 (`lmseed.py selftest`).

**With the kit eras** the sponsors' code no longer ends in a `jr $ra`: that
is a `j` to the [kit code](#kit-eras) (`CAVE + 0x1400`), which then
returns to `pwkTeam_GetUnif`, so the sponsors' code runs first and the
kit code may overwrite the supplier it drew (the two are parts of
one switch, `club-kits`, so the sponsors' code is always there). Without [the third tier's eras](#tier-3-eras)
teams 442–459, the third tier's clubs, are in the gate's range but not in
the kit code's, so they carry a random supplier with a retail design. `kiteras.py selftest` runs the two
in a chain.

**The licensed clubs.** The 116 Italian, Spanish and Dutch clubs have
real kit textures with their sponsor in them, so a sponsor could not be
added to those kits. A poll of Nexxus's players (4-0 for random sponsors
over real 2006 kits, 2026-11-10) decided it, so the switch also
unlicenses them: it sets flag 1 in 114 of their `UNIFORM_LIST.TBB` rows
(Siena and Bologna already have it) and writes each club's home and away
outfield kit from [`SRC/kits.csv`](../SRC/kits.csv), a pattern, three
shirt colours, shorts and socks. The collars and captain marks stay as
the rows have them, and so do the keeper kits unless `kit-standards` is
on (below). The table is written from memory of the
2005-06 kits with the 12 patterns of `uniform.py`'s `KIT_PATTERNS`, so
the stripes, halves and bands are approximate; corrections go in the
CSV. The file's copies in `PRELOAD/SIMFILE0`-`6.PAC` change too, and a
`UNIFORM_LIST.TBB` target (the editor's Kits tab) keeps its own edited
rows. The Japanese release gets the same code and kits (ported 2026-11-21: the
hooks, the logo gate and `pwkGen_Keika` found through `gamever.py`; built and read
back byte for byte, not yet seen in the game). Over a season the computer
clubs' sponsors and kit makers looked right (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14). Not done: a look
club by club at every supplier and league, and the 114 kits one by one.

**With `sponsor-tiers`** the six words of the plain sponsor hash
(`srl`, `addiu`, `divu`, `mfhi`, `addiu`, `sb`) become a `jal` to a
routine at `CAVE + 0xc000` and a nop, and the routine draws the sponsor
from the club's tier ([Sponsor tiers](#sponsor-tiers)). Everything else
of the sponsors' code stays: the supplier hash, and the tail that
returns or jumps on to the kit code (the sponsor tiers are part of
`club-kits`, which always has the sponsors' code).

**The keeper kits** (with `kit-standards`, which makes the same edit of
`UNIFORM_LIST.TBB` give them a standard too). The 114 licensed rows are
placeholders for their keeper kits as well, so the edit also gives each
of the 114 converted clubs real keeper kits, home and away, and every
computer club's keeper kit its number colours and captain's band: the
rules and numbers are in [Kit standards](#kit-standards).

## Club eras

`--mod club-eras` (group `eras`, in LMASTER classic, full and max; built 2026-11-19;
Nexxus's idea and choices; `cluberas.py`). Every computer club changes
manager every 3 seasons, a third of the clubs each year, and the better
clubs get the better managers, each club one of its own. A manager brings
his own formations and tactics (his record holds three formations and the
seven tactical leanings, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)), and the
game derives a computer club's style and tactics from its manager (below),
so those change with him. **Built, checked by emulation and by
reading the disc back, and tested in PCSX2 for a club in era 1 (below)** ([`TESTING.md`](../TESTING.md#newer-switches)).
The suppliers by club rank, and the kits, are the switch [Kit eras](#kit-eras)
(built 2026-11-19), and the main sponsors by club rank are
[Sponsor tiers](#sponsor-tiers) (built 2026-11-19). A tactics and formation choice of the switch's
own turned out not to be needed: each manager's record carries his own.

**How it works.** The game asks `plOteam_GetManagerNoOffset` (`SLES
0x216668`) for a club's manager; it calls `plOteam_GetDb` (`0x2165d8`) and
reads the club record's `+4` (a manager index, database id minus
`0x6d2e`). The `jal` at `0x2166d0` becomes a call to code in the LMASTER
code segment (`CAVE + 0x400`, 60 words). For the clubs of teams 3 to 441 (3 to 459 with
[`tier3-eras`](#tier-3-eras)), once a club's era is past 0, the code finds the manager in tables and
returns a pointer whose `+4` holds it (the next instruction is
`lh $v0, 4($v0)`, its result word at `CAVE + 0x500`, `0xe0500`); for every other
team, and in era 0, it jumps on to `plOteam_GetDb`, so teams 1 and 2, the
national teams, the tutorial's clubs and the first seasons are the
retail game's. The **era** is (season + team id mod 3) div 3, the season
being `pwkGen_Keika` (`0x244430`, 0 in 2006-07). Era 0 is the retail
manager, so the clubs with team id mod 3 equal to 2, 1 and 0 get their
first new manager in seasons 1, 2 and 3 (2007-08, 2008-09, 2009-10), and
each changes again every 3 seasons.

A season below 0 (the opening playoffs of a new career, season -1) counts
as season 0, so nothing changes there in the switch as released. A test
build, `--eras-offset N` (0 to 9, with `--mod club-eras` or `club-kits`),
adds N to every season, the opening playoffs' too (Nexxus's choice,
2026-11-19: the offset is for testing the playoff teams at a later era):
with 1, the clubs whose team id leaves 2 when divided by 3 are in era 1
already in 2006-07, with 2 those that leave 1 or 2 (two thirds), with 3 every
club, and so on, so the change can be seen without playing a season. The
default 0 is the switch as released, whose playoffs stay retail. Never
build a test disc with `skip-tutorial`, which skips the playoffs.

**The tables** (`python SRC/cluberas.py info DAT`):

| Part | Holds |
|---|---|
| Tiers | the 439 clubs of teams 3 to 441 (457 clubs, 9 tiers of 29 and 7 of 28, with `tier3-eras`) sorted by the club record's `world_rank` (`+2`, 237 different values, best first, ties by team id), cut into 16 tiers of 28 or 27 and put in an order from the [LMASTER seed](#the-lmaster-seed) inside each tier |
| Pool | the 3,000 manager records sorted by quality (`rank`, then the mean of the 48 abilities; rank and mean ability correlate 0.92), less the 721 the game uses elsewhere: the clubs' own retail managers, the national teams', the player's staff, the candidate lists and the rival's. A tier takes the next M = 3 × K (81 or 84) of the best 1,317 (M 84 or 87 of the best 1,371 with `tier3-eras`) |
| Rotation | a club at place *p* of a tier of *K* gets the tier's entry (*p* + era × step) mod *M*, the step in [*K*, *M* − *K*] and coprime to *M* (40 or 41) |

Two clubs of one tier are in eras that differ by at most 1, so they
collide only if their places differ by the step modulo *M*, which that
range rules out; different tiers have separate slices, and the retail
managers are out of the pool, so no two clubs share a manager in any
season (`cluberas.py check` proves it over 100 seasons). The code segment
grew from `0x400` to `0x1400` bytes for the tables (the executable has
`0x57d58` zero bytes after it, on the PAL and the Japanese file alike,
and EE RAM below the executable is free to `0x100000`; `kit-eras` and
`kit-standards` grew it again, see [The code segment](#the-code-segment));
the tiers, the clubs' places and the pool sit at `CAVE + 0x510`,
`+ 0x590` and `+ 0x940` (`0xe0510`, `0xe0590`, `0xe0940`; the pool was at
`+ 0x900` before `tier3-eras` made it larger). The Japanese release gets the same code and tables (ported 2026-11-21: `plOteam_GetManagerNoOffset` is the same function at `0x216df8` with its two calls elsewhere, `pwkGen_Keika` at `0x244898`; `cluberas.py check DAT_JP` finds the same 1,317-manager pool; built and read back byte for byte, not yet seen in the game).

**Where the manager meets the tactics** (**confirmed** in the code, not
tested in the game): `0x22e610` reads the manager's runtime byte `+0x35`
through the table at `0x534428` to a team style, and
`plTeam_SetStyleTeamParam` (`0x22ed28`, from `pwkOteam_GetTeamData`,
`0x24ba08`) builds the style's `0x70`-byte block at `PlTeamData +0x4204`
(the formation and the seven tactics) from it. `pwkOteam_GetManager`
(`0x24be40`) builds the computer club's manager from the index above.

**Checked.** `cluberas.py check` (one manager per club over 100 seasons,
quality falling tier by tier), `cluberas.py selftest` (the machine code
run by an emulator against the plan for each test offset, 24,840 team
and season runs, 0 wrong), and a read-back of the built disc (`LMAST-test-eras.iso`: the
hook word, the program header, the routine and the three tables equal
what was generated, 0 wrong runs on those bytes). The game itself has not
run it. A manager is shown nowhere (only on the team info screen, hidden
from the player: Nexxus's report, 2026-11-19), so the in-game check
reads the result word at `0xe0500` (`0xf8500` before the move of
2026-11-19) over PINE after the game has built a
computer club's team data: it holds the manager index the code returned,
and stays 0 while every club is in era 0.

**Your club and the rival never change.** The switch only touches teams 3
to 441 (3 to 459 with `tier3-eras`), so team 1, team 2 (the rival, which has its own manager data), the
national teams, the VS teams and every other id keep the game's own manager
and style (Nexxus's rule, 2026-11-19); `cluberas.py selftest` runs the code
for every id from 0 to 599 and checks it.

**Tested in PCSX2** (Nexxus's save states 1 and 2, 2026-11-19, on
`LMAST-test-eras-s0.iso`, `--eras-offset 2`, built before the seed (above)
ordered the clubs inside the tiers, so the managers it gave differ from the
current plan's; read by Claude; the second
season-0 week, a league match). In both states the routine's first word
(`0x2488fffd` at `0xf8400`, now `0xe0400`) and the hook word (`0x0c03e100` at `0x2166d0`)
are in memory, so the larger code segment loads. In state 2 a match of
your club (team 1) against team 46 (team id mod 3 is 1, so era 1) is
loaded, and the result word is 1067, S.Corraface, exactly what
`cluberas.py expect` gives, not the retail A.Davis (43). The game really
built the opponent with him: "S.Corraface" is in the away team's data at
`+0x4858` (the manager record at `+0x4854`) and "A.Davis" is nowhere in
memory. The team's formation and tactics are his too: the bytes at
`PlTeamData +0x4895` read 11, 11, 12, 2, 4, 5, his three formations and his
first tactics (attacking 2, possession 4), where the retail manager's
record would give 22, 22, 26, 5, 3. So the manager's formations and
tactics reach the computer club's play. State 1 holds no match and the
result word 2616, K.Cesar, the planned manager of team 92, another
club in era 1. The same states were taken again on the disc built after
the seed (`LMAST-test-eras-seed.iso`, `--eras-offset 2`, 2026-11-19), against
the current plan: team 46's manager is J.Passo (2661, in the away team's data
at `+0x4858`, A.Davis nowhere), the bytes at `+0x4895` read 26, 26, 31, 5, 4,
1, J.Passo's formations and tactics (A.Davis's would be 22, 22, 26, 5, 3, 5),
and state 1's result word is 2477, K.Kilk, the plan's manager for team 92.

**Tested on a release build** (Nexxus's state, 2026-11-19, slot 1 of
`LMAST-test-0.iso`: `--mod lmaster-max`, no `--eras-offset`, no
`skip-tutorial`, read with `python SRC/p2state.py managers` and `kits`):
in the opening playoffs, your club at home to Eintracht Trier (team 450,
group 0), the manager and kit tables in memory equal the plan and every
kit byte of Trier equals the plan's era 0 (0 of 21 expected bytes differ).
The managers' result word at `0xe0500` still reads 0, so the era code has
not looked up a non-retail manager for any club: both clubs have their
retail managers (Trier's is 447, M.Ketteler; its plan has V.Fontana from
era 1, in season 3). So a group-0 club keeps its retail manager and
nothing changes in the opening playoffs. The result word reading 0 rather
than a retail id is read as "no lookup yet"; a second state would rule out
a coincidence.

**Still unknown:** the later eras on a release build, the staggering (a
third of the clubs each year) and a whole season of play.

## Kit eras

The kit eras part of `--mod club-kits` (group `eras`, in LMASTER classic, full and max;
before 0.6.0 the switch `kit-eras`, which needed `random-sponsors`; built 2026-11-19; Nexxus's idea and every choice below;
`kiteras.py`, with `kit_words` and `plan_kit_eras` in `patch_disc.py`).
Every computer club changes kits each time its club era changes (the
[club era](#club-eras): a third of the clubs each year), to a supplier
chosen by its rank and to designs of that supplier. **Built; the machine
code is checked against the plan by emulation (`kiteras.py selftest`: 32,400
runs for team ids 0 to 599, seasons -1 to 99 and the three test offsets,
64,800 with `tier3-eras` too, and
a chain test of the sponsors' code running on into the kit code, 0 wrong).
Read back from a built disc (`LMAST-test-kits.iso`, 2026-11-19: the
hook words, the sponsors', gate, managers' and kit code and the kit table equal
what the tools generate). **Tested in PCSX2 in part** (Nexxus's state of
`LMAST-test-kits3.iso`, 2026-11-19, a match of Nexxus's club against Hansa
Rostock, team 119, from an older save): the club's `PlUnif` in memory (four
copies) equals the plan's era 1 on all 36 bytes the code writes (supplier 208
Wrandon, home shirt 143, shorts 44, away shirt 124, away colour D3, and the
standard's bytes), and the screenshot shows the lime away kit against
Nexxus's blue; the other checks are open**
([`TESTING.md`](../TESTING.md)).

**What a club gets.** Era 0 is the retail kit (the opening playoffs, season
-1, count as era 0). From era 1 a club cycles through 6 variants,
variant = (era - 1) mod 6, and no variant repeats the shirt design of the one
before.

| Part | Rule |
|---|---|
| Supplier (`PlUnif +5`) | by the club's tier (the 16 tiers of [Club eras](#club-eras), world rank), a place either side of the tier's: best to worst Opnatis 207, Binnonn 206, Wrandon 208, Untelio 209, Jompela 210, Egamucho 211, Doclla 212 (the order of their fees, [`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md)) |
| Home shirt and shorts designs | from that supplier's lists, the designs the kit editor offers the player for it ([`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#the-kit-editors-designs-per-supplier)); the plain shirts 12, 13, 15 and 76 to 80 are left out. The home shirt's colours 1 to 3 and everything else stay as the club had them |
| Away kit | a shirt design of the same supplier; the away shirt's colours drawn in turn, each roll on its own (Nexxus, 2026-11-19: a lime away kit was off the club's brand; there are no third kits, so the away kit has to work against every opponent): colour 1 first, 75 percent of the time white (40), black (30) or the home colour 2 (30, a swap), otherwise one of the number colours, never a colour that clashes in `COLOR_TBL.TBB` with the home colour 1 (the game's own rule) or contrasts with it under 2 to 1, and not the one it had in the variant before; then colour 2, 50 percent of the time the home colour 1 (45), white (30) or black (25), otherwise a shade of the club's own hues or a grey that does not clash with colour 1; then colour 3, the freest, 25 percent of the time the home colours, white or black, otherwise a shade of those hues or a grey but not colour 1 (Nexxus, 2026-11-19: colours 2 and 3 need not be number colours, and a green stripe on Hansa Rostock's blue and white, seen in the game, was off the club's brand) (the rolls in `kiteras.py` are set above these shares because blocked colours leave the lists shorter; the shares that come out are 75.1, 50.2 and 25.0 percent over the 2,742 variants, and no club had to fall back to a free choice but 5 times); the shorts colours and socks colours as the home kit's; the numbers black on a light shirt and white on a dark one |

The designs and colours are drawn from the [LMASTER seed](#the-lmaster-seed)
(`lmseed.py`, stream `kit-eras`). The era is the club era
(`cluberas.era_of`: (season + team id mod 3) div 3), so the kits change in
the same seasons as the managers.

**The code and the table** (`python SRC/kiteras.py info DAT`). The
segment's size and regions are in [The code segment](#the-code-segment).

| Part | Where |
|---|---|
| Kit code | `CAVE + 0x1400` (`0xe1400`; `0xf9400` before the move of 2026-11-19), `patch_disc.kit_words`, 67 words (70 with `kit-standards`; it ends in a `j` to the standards' code) |
| Table | `CAVE + 0x1800` (`0xe1800`), 6 bytes per club and variant, 439 clubs × 6 variants × 6 = 15,804 bytes (16,452 with `tier3-eras`): home shirt, away shirt, away shirt colour 1 with 1 in bit 7 for black numbers, the supplier index (bits 5 to 7) with shorts design - 36 (bits 0 to 4), and the away colours 2 and 3 |
| Hook | the sponsors' code ends in a `j` to the kit code (it ran `jr $ra` before), at `pwkTeam_GetUnif`'s hook `0x26ec1c` and `0x26ec24` (**confirmed**); it runs with `$s1` the team id and `$s2` the `PlUnif` |
| Fields written | `PlUnif +5` (supplier), `+0x1b` and `+0x20` (home shirt and shorts design), `+0x3f` and `+0x44` (away shirt and shorts design), `+0x40` to `+0x42` (away shirt colours), `+0x45` to `+0x47` (away shorts colours), `+0x49` and `+0x4a` (away socks colours), `+0x4b` and `+0x4c` (number colours) |

**What it leaves alone.** Your club (team 1), the rival (team 2), the VS
teams, the national teams and every id outside 3 to 441 (3 to 459 with
[`tier3-eras`](#tier-3-eras)) are never touched
(Nexxus's rule, as for the other eras switches; the kit editor and the
Emblem editor only build teams 1 and 2). The main sponsor is
`random-sponsors`' draw, or [`sponsor-tiers`](#sponsor-tiers)' when that
is on. The Japanese release has the same code (the kit supplier tables found in its
`SIMPRG.REL` through `gamever.py`, `kiteras.py check DAT_JP`; not yet seen in the game).

**The test option.** `--eras-offset N` (0 to 9, default 0, the switch as
released) applies to `club-eras` and `kit-eras` alike, so the new kits show
without playing a season; `--test-build` writes TEST BUILD on the title
banner ([Title banner](#title-banner)). Neither is part of any edition
(Nexxus's choice, 2026-11-19).

What the away kit's numbers and the rest of the kit's side bytes
are is [`kit-standards`](#kit-standards)' job.

**Still unknown:** the kits seen in a match, and a whole career through
several eras; whether a computer club wearing another supplier's design
(the loader accepts any design below 209 shirts, 61 shorts and 18 socks)
shows its logo as it should; the Japanese release in the game (its sponsor and supplier
logos have other counts in `SPONSOR_TEXTURE*.PAC`, [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)).

## Kit standards

The kit standard part of `--mod club-kits` (group `eras`, in LMASTER classic, full and max;
before 0.6.0 the switch `kit-standards`, which needed `kit-eras`; built 2026-11-19; Nexxus's idea and every rule below;
`kiteras.py` `build_standards` and `std_table_bytes`, `std_words` and
`plan_kit_standards` in `patch_disc.py`). Every computer club's kits
follow a standard, in every era, era 0 (the retail kit) included: the
front number and the shorts number on, an emblem of type 1 or 2 on the
shirt and the shorts (never 3), and the shirt number colour, the shorts
number colour and the captain's band chosen to show on the colours they
sit on. Nexxus's observation (2026-11-19) is that the number colour also
decides the colour of the supplier logo on the shirt, so it has to show
on the shirt too. **Built; the machine code is checked against the plan
by emulation (`kiteras.py selftest`, 64,800 runs with `tier3-eras`, 0
wrong). Tested in PCSX2 in part: the same state of Hansa Rostock's kit
(above) holds the standard's bytes too (collar, number design, emblems,
shorts position, band, number colours, the front number and the side bytes),
all as planned. Seen in the game (Nexxus's report, 2026-11-19): the computer clubs' kits look
right, the converted clubs' keeper kits look right, and the club-creation presets start with the numbers
and emblems on (the presets passed earlier the same day).**
What the items are, and which bytes they set, is in
[`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#the-kit-editors-items-and-their-bytes).

**The standard.**

| Part | Rule |
|---|---|
| Front number | on (side byte 3 = 1) |
| Shorts number | on: position 0 or 1, never the third (2) |
| Emblems | the editor's options 1 and 2 only (side bytes 0 and 1 = 0 or 1), never option 3 (value 2), on the shirt and on the shorts |
| Collar, number design, emblem pair | era 0 keeps the retail value where it is valid (an emblem type 2 or a shorts position 2 is replaced). From era 1 each of the 6 variants rolls them again, each of the three **on its own**: the home kit draws a value, the away kit takes the home kit's value with a raised chance and otherwise draws its own, so it is not forced equal: 90 percent for the number design (`MATCH_DESIGN`), 85 for the emblem pair (`MATCH_EMBLEM`) and 60 for the collar (`MATCH_COLLAR`), Nexxus's choice from how real kits work (a season's home and away shirts share one supplier template, so the number font and the crest and shorts-number layout nearly always match, while the collar differs most between them). Collars come from 0, 1, 2, 3, 4, 6 and 7 (the ones retail computer clubs use; the editor offers 0 to 10), number designs from 0 to 7, emblem types 0 or 1 |
| Shorts emblem type and shorts number position | one value in a rolled kit, as the editor couples them (choosing one sets the other for 0 and 1) |
| Number colours | the shirt's and the shorts' own, below |
| Captain's band | the value 0 to 4 (white, black, blue, red, yellow: `PLAYERDATACOMMONPACK1` svp entries 129 to 133) with the best worst-case contrast against the shirt's colours 1 and 2 |

Only the items the player's kit editor has are set in the outfield
kits; the keeper kits get their own part ([below](#the-keepers-and-the-presets)).
`side[5]` is set to 1, as a match feeds the builder a constant 1 for it
anyway.

**The supplier in every era** (Nexxus's idea, 2026-11-19). In era 0 a club
shows a retail design, and the sponsors' code gave it a random supplier each
season, so its logo and its look could disagree. The standard now sets the
supplier byte (`PlUnif +5`) for every club in every era: in the home word of
the standards' table, bits 13 to 15 hold the supplier's index 0 to 6 (206 +
n), from the club's tier as the kit eras draw it (a place either side of the
one the tier points to; the variants' own supplier from era 1), and the
standards' code writes it after the sponsors' code and the kit code.

**Number colours** (Nexxus's choice: a few bold colours, and the one that
contrasts most with both colours it can sit on). The candidates are
`NUMBER_COLOURS`: white (A8), black (L8), A4 red, B4 orange, C4 yellow, E4
green, I4 blue, J4 purple, and four more the code's search added for
contrast (L3 pink, I3 light blue, A3 light red, F8 grey). The choice is
the one with the best worst-case contrast ratio (WCAG relative
luminance, the swatches of `EDIT_UNIFORM_CLUT` entry 128) against the
shirt's colours 1 and 2 (for the shorts number, the shorts' colours 1 and
2), among those that do not clash in `COLOR_TBL.TBB`. A plain retail
shirt design counts colour 1 only (the other colours are not on its
front, [`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#shirt-designs-and-the-three-shirt-colours)).
The plan's contrast over the 457 clubs' 6,398 kits (the retail kits and
the variants, home and away): with the eight colours of Nexxus's list
the median worst-case contrast was 2.97 to 1, 50.2 percent of the kits
were under 3 and 7.5 percent under 2, because a light colour 1 and a
dark colour 2 leave no colour good against both; against colour 1 alone
white or black reaches at least 3.58. With the added four, the median is
3.88 to 1, 38.2 percent are under 3 and 5.1 percent under 2 (the
code's comment keeps the search's own figures over the clubs' colour
pairs: 48.5 to 37.8 percent under 3, 36.3 with all 96 colours). The
search left out near-copies of black and white, such as K7 (a black with
a purple cast), which it otherwise kept choosing for a sliver of
contrast.

**The code and the table.** The standards' code is at `CAVE + 0x1600`
(`0xe1600`), 92 words; the kit code jumps on to it at its end in every
era. The table is at `CAVE + 0x5850` (`0xe5850`): 8 bytes an entry, 7
entries a club (era 0 from the retail kit, then the 6 variants; the entry
is 0 in era 0, else 1 + (era - 1) mod 6), 25,592 bytes with `tier3-eras`
(457 × 56). An entry is the home side then the away side: a 13-bit word
(collar bits 0 to 3, number design 4 to 6, shirt emblem 7, shorts emblem
8, shorts position 9, band 10 to 12), then the shirt number colour and
the shorts number colour as palette numbers. The code writes the side
bytes (`PlUnif + 6` home or `+ 0x2a` away, `side[0]` to `side[5]`) and
the kit's fields 4 (collar), 12, 13 and 14 (`+ 0x1b` home or `+ 0x3f`
away, plus the field number). Teams outside the plan's clubs (team 1, 2,
the VS teams, the national teams) are left alone, as in the other eras
switches.

### The keepers and the presets

Two more parts of the standard (Nexxus's ideas, 2026-11-19), both
built. The keeper kits are seen in a match (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14); the club-creation
presets are not seen yet.

**The keeper kits** (`uniform.py` `keeper_kit`, `keeper_standard` and
`apply_keeper_kits`; `python SRC/uniform.py keepers DAT/PLAYER` shows
them). They are made by the edit of `UNIFORM_LIST.TBB` that
[`random-sponsors`](#random-sponsors) runs, when `kit-standards` is on.
How the game makes a keeper kit is in
[`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#keeper-kits-of-the-converted-clubs).

| Part | Rule |
|---|---|
| The 114 converted clubs | the licensed rows held placeholder keeper kits (shirt design 0, shorts and socks colour 0, all 228). Each now gets a home and an away keeper kit made as the game makes them for teams 1, 2 and the VS teams: the outfield shirt design picks the keeper's designs from `UNIFORM_GK.TBB`, and one of the file's 108 colour schemes the colours (the game takes one of the design's own six), a scheme not clashing in `COLOR_TBL.TBB` with the club's shirt colour 1 (the game's own skip), drawn from the [LMASTER seed](#the-lmaster-seed) (stream `keeper-kits`); the away keeper also keeps clear of the home keeper's shirt colour 1 where it can |
| Every computer club's keeper kit | 914 kits (teams 3 to 459): the shirt number colour, the shorts number colour and the captain's band by the outfield rule above, against the keeper's own shirt colours 1 and 2 and shorts colours 1 and 2. The collar and the rest stay |

The numbers (`uniform.py keepers`, **empirical**): of the 914 keeper
kits, 510 had a shirt number under 3 to 1 against the shirt's colours 1
and 2 and 367 number colours clashed with colour 1 in `COLOR_TBL.TBB`;
after, 328 are under 3 and none clash. 225 of the 228 converted kits map
to keeper design 35 (the game's table sends 54 outfield designs to it),
so with that design's own six schemes the 114 clubs showed 9 different
home and 6 different away keeper kits. Drawn from the schemes of every
keeper design (Nexxus's choice, 2026-12-24), they show 72 and 74, in 34
and 36 main colours, and no more than 6 clubs share a kit.
`UNIFORM_GK.TBB` itself stays retail, since the game reads it for your
club's and the rival's keepers. The new colours are not seen in the game
yet.

**The club-creation presets** (`clubpresets.py`, applied by
`plan_kit_standards`). When you create a club the game copies one of 32
presets into your club's kit, and all 32 start with the front number off,
shirt design 206, shorts 60 and socks 14
([`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#the-club-creation-presets)). The
switch patches `CEDITPRG.REL` so that each preset's two outfield kits
follow the standard: the front number on, emblem types kept where valid
(else 0) and the shorts position equal to the shorts emblem type, the
number colours and the captain's band chosen by the same rule for the
preset's own colours, `side[5]` 1; the collar and the number design stay.
It is 130 byte patches (588 bytes) over the 32 presets and the rival's
record beside them, and the build applies the 126 of the presets and
none of the rival's four: the rival is never touched (Nexxus's rule,
2026-11-19). The code's rule that team 1 is never written still holds;
only the template you start editing from changes, and the kit editor
changes any of it. The worst shirt number contrast against shirt colour
1 among the presets is 1.88 to 1 (`clubpresets.py check`): a few presets
have a light and a dark colour together, so no number colour is good
against both. The Japanese `CEDITPRG.REL` holds the same records 0x100 lower
(found through `gamever.py`, `clubpresets.py selftest ISO_JP/DLL/CEDITPRG.REL DAT_JP`:
the same 130 patches as PAL's); the switch writes them there too. Checked by decoding
the patched records again (`clubpresets.py selftest`).

**Still unknown:** the kits seen in a match; what the emblem types, the
number designs and the collars look like on the shirt, and whether a
computer club's emblem is drawn at all
([`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#still-unknown)); whether the
supplier logo really takes the number colour on a computer club's kit
(Nexxus saw it for your club's kit); whether a converted club's keeper
shows in a match as planned, in its wider choice of colours
([`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#still-unknown));
how the presets look in the club editor.

## Sponsor tiers

The sponsor tiers part of `--mod club-kits` (group `eras`, in LMASTER classic, full and max;
before 0.6.0 the switch `sponsor-tiers`, which needed `random-sponsors`; built 2026-11-19; Nexxus's idea and choices;
`sponsortiers.py`, with `plan_sponsor_tiers` in `patch_disc.py`). The
better the club, the bigger its main sponsor: a club's sponsor is drawn
from its tier's slice of the 199 main sponsors sorted by fee, not from
all 199, and it is still a new draw each season. Since 2026-12-01
the tier follows the club: once the world ranking has run, a club's tier
comes from its live position, so a club that rises or falls changes slice
the next season ([The live tier](#the-live-tier); Nexxus's choice).
**Built; the machine code is checked against the plan by emulation
(`sponsortiers.py selftest DAT`: 174,000 runs of the sponsors' code with
the routine spliced in, both club ranges, 101 seasons with no ranking and
four at eleven live positions, 0 wrong). Read back from built discs: the
first routine (`LMAST-test-kits6.iso`, 2026-11-19), and the live one on
PAL and the Japanese release (2026-12-01, `--mod club-kits,third-tier`:
the routine with each build's own pwork root, its tables and the
sponsors' call equal what the tools generate). Seen in PCSX2 (Nexxus's states, 2026-11-19, `LMAST-test-3b.iso`,
read with `python SRC/p2state.py kits`): the sponsors fall with the tier. Manchester United
(team 13, tier 0) carried sponsor 7 (Yotsuha Group), Ipswich (team 31, tier 5) sponsor 58 (Mestlands),
and two third-tier clubs (Eintracht Trier, team 450, and team 449, tier 15) sponsors 193 (Fostymisty)
and 195 (Tikkou Beverage). Each club's shirt shows the logo of that sponsor's name, so a club's sponsor
number is its logo's number for all four (the premise the tiers rest on; Nexxus passed the check). Not
yet seen: a club's sponsor changing from season to season in a career, and a top club in a career.**

**What the game says about a sponsor** (**confirmed** unless marked):

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x23d978` + *n* × `0x48` | `plSponsor_GetDb` (`0x160dc0`) | the record of sponsor *n*, ids 1 to 212 ([`ECONOMY.md`](ECONOMY.md#sponsors)) |
| record `+0x14` | the main-sponsor fee | the fee in hundredths of the game's stored money (£1 = 6, [`ECONOMY.md`](ECONOMY.md)), so £ = the value × 100 ÷ 6: record 170, Africmap Airways, holds 81,000, the £1,350,000 the first Sponsor screen of a career shows. **Empirical** (`sponsortiers.py info`): the 199 main sponsors, ids 1 to 199, run from 30,000 to 2,700,000 in the table (£500,000 to £45 million, the figures of [`ECONOMY.md`](ECONOMY.md#sponsors); median 207,000, £3.45 million); the suppliers 206 to 210 hold 30,000 to 450,000 and records 211 and 212 hold none |
| `MES.PAC` category 10000 | the sponsors' names | message *n* is sponsor *n*'s name |
| `pwkTeam_GetUnif` (`0x26e9d8`) | the kit's sponsor | `PlUnif +4` is the sponsor's number, which `random-sponsors` writes |

A bigger fee is a better sponsor: it is what the Sponsor screen offers as
the main sponsor's yearly pay. The `sponsor-fees` switch of the harder
economy cuts the big fees but keeps their order, so the plan holds for it
too.

**The plan.** The 199 sponsors are sorted by fee, best first (ties by
number). The clubs' 16 tiers are the ones the [club eras](#club-eras) and
the [kit eras](#kit-eras) use, from the clubs' starting world rank (tier 0
the best), and each tier gets one slice of the sorted list: 13 sponsors
for tiers 0 to 6 and 12 for tiers 7 to 15 (199 = 7 × 13 + 9 × 12). A
club's main sponsor in a season is

```text
x = team * A + season * B   (mod 2^32)           the hash random-sponsors uses
sponsor = LIST[start[tier] + (x >> 11) mod length[tier]]
```

with the season from `pwkGen_Keika` and *A* and *B* the first two odd
multipliers of the `random-sponsors` hash, from the
[LMASTER seed](#the-lmaster-seed). Over 101 seasons each club draws 10 to
13 different sponsors of its slice (`sponsortiers.py check`).

| Tier | Places in the list | Fees in the slice (the table's value; £ = value × 100 ÷ 6) |
|---|---|---|
| 0 | 1 to 13 | 1,500,000 to 2,700,000 |
| 1 | 14 to 26 | 810,000 to 1,350,000 |
| 2 | 27 to 39 | 570,000 to 810,000 |
| 3 | 40 to 52 | 396,000 to 540,000 |
| 4 | 53 to 65 | 300,000 to 390,000 |
| 5 | 66 to 78 | 240,000 to 300,000 |
| 6 | 79 to 91 | 219,000 to 240,000 |
| 7 | 92 to 103 | 201,000 to 219,000 |
| 8 | 104 to 115 | 174,000 to 201,000 |
| 9 | 116 to 127 | 150,000 to 174,000 |
| 10 | 128 to 139 | 126,000 to 150,000 |
| 11 | 140 to 151 | 99,000 to 123,000 |
| 12 | 152 to 163 | 87,000 to 96,000 |
| 13 | 164 to 175 | 75,000 to 84,000 |
| 14 | 176 to 187 | 57,000 to 75,000 |
| 15 | 188 to 199 | 30,000 to 54,000 |

### The live tier

The game ranks the clubs once a season. At each year end
(`Sche.YearEnd`, after the season-end report and before the save and the
next season, [`GAME_FLOW.md`](GAME_FLOW.md#the-season-loop-rootmainseq-l15l24)),
`SIMPRG.REL` `ClubRank::UpdateYearEnd` (`0x150790`) gives every club new
world rank points and a new position, 1 the best of the 441 teams 1 to
441 ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)). With
`--mod third-tier` the ranking holds 459: clubs 442 to 459 get block 2
records and are ranked like the others
([`CLUB_LIMITS.md`](CLUB_LIMITS.md#--mod-third-tier-the-lists-phase-2b)),
so a club that comes up from the third tier, or goes down to it, keeps
its place in the ranking. A club's position is the u16 at `+0xa4` of its
block 2 record (`pwkOteam_GetWorldClubRank`, `0x24bf70`), record *team*
− 2 for teams 3 to 441, or 3 to 459 with the third tier
(`pwkOteam_Team2Otindex`, `0x24b7e8`), `0xa8` bytes each; block 2
is `u32[P + 0x1c] + u32[P + 0x30]` (`PlPworkTask::pwGet`, `0x21da50`),
*P* the pwork root that `plPwork_GetPwork` (`0x21d6e0`) loads
(**confirmed**, all four). Before the first year end every position is 0.

The routine takes a club's tier from its position when it has one:

```text
tier = (position - 1) * 16 / N        N = 441, or 459 with the third tier: 16 slices of 27 to 29 places
```

the same near-equal cut of the ranking as the fixed tiers. With the
third tier and its eras (`tier3-eras`) the clubs 442 to 459 follow their
position too: a club promoted out of the third tier draws from the slice
of its new place, and one sent down from the slice of its lower one. A
position of 0 (a career's first season), a position past *N* and a
missing pwork root (the title screens) keep the fixed tier from the
starting world rank, and a club outside the plan (teams 442 to 459
without `tier3-eras`) keeps the plain hash.
The position changes only at the year end, and no kit is drawn between
it and the new season, so a club's sponsor still changes only between
seasons. The kits, suppliers and managers keep their fixed tiers
([Planned](#planned)).

**The routine and the tables.** The routine is a leaf of 53 words at
`CAVE + 0xc000` (`0xec000`, `SPONSOR_PICK`; 27 words at `CAVE + 0xbc80`
before it read the live rank), the same length for both club ranges and
both releases, bar the pwork root's address, which `patch_disc.CaveBuild`
reads from each build's `plPwork_GetPwork`. It is called with the hash *x* in `$t1`, the team id in `$s1`
and the `PlUnif` in `$s2`, writes `PlUnif +4`, uses `$t0` and `$t2` to
`$t6` and leaves `$t1`, `$v1`, `$s0` to `$s3`, `$ra` and the stack alone.
A team outside 3 to 441 (3 to 459 with [`tier3-eras`](#tier-3-eras)) gets
the plain hash's sponsor, 1 + (*x* >> 11) mod 199, so the routine is safe
to call for any team. The tables are one block at `CAVE + 0xbd00`
(`0xebd00`, `SPONSOR_TIERS`):

| Offset | Size | Holds |
|---|---|---|
| `+0` | 16 bytes | each tier's start: the index in the list of its first sponsor |
| `+16` | 16 bytes | each tier's length |
| `+32` | one byte per club, padded to a multiple of 4 (440 for teams 3 to 441, 460 for 3 to 459) | the club's tier |
| after the clubs | 199 bytes and a zero byte | the sponsor numbers sorted by fee, best first |

That is 672 bytes, or 692 with `tier3-eras`. The block grew the code
segment to `0xc000`, and the live routine after it to `0xc100`
([The code segment](#the-code-segment)).

**The hand-over from the sponsors' code.** The sponsors' code
([Random sponsors](#random-sponsors)) hashes the sponsor with six words
(`srl`, `addiu`, `divu`, `mfhi`, `addiu`, `sb`). With `sponsor-tiers`
(`sponsortiers.splice_call`) they become a `jal` to the routine and a
nop, and the sponsors' code goes on as before: it already keeps its
return address on its own stack, then draws the supplier, and ends in the
`jr $ra` or the `j` to the kit code. `splice_call` refuses to patch
unless the six words are in the code exactly once.

**What it leaves alone.** Your club (team 1), the rival (team 2), the VS
teams, the national teams and every id outside 3 to 441 (3 to 459 with
`tier3-eras`) keep the plain hash, so the teams the sponsors' code reaches
beyond that range (the third tier's clubs without `tier3-eras`, and the
national teams) still draw from all 199 (Nexxus's rule, as for the other
eras switches). The
supplier draw is untouched, and the kit eras overwrite it as before. The
Japanese release has the routine too: the fee table is found there through
`gamever.py` (`sponsortiers.py check DAT_JP`), and the routine is the same leaf code.

**The test option.** None of its own: a club's sponsor changes every
season through the hash, so a tier's sponsors rotate without any
`--eras-offset`.

**Still unknown:** whether sponsor *n* draws the logo `CmnTex_005_n`
(the kit's sponsor number is the texture entry *n* − 1,
[`UNIFORM_FORMAT.md`](UNIFORM_FORMAT.md#the-sponsor-and-supplier-logos-on-a-generated-kit),
read from the docs and not checked against the images, so a tier's logos
may not match its names); the Japanese release in the game;
how the live tier looks over a long career (a club's sponsor following
its rise or fall, a season late); and the whole switch in the game.

## Tier 3 eras

The third tier's eras (group `eras`, in LMASTER full and max; built 2026-11-19; Nexxus's
idea) were the switch `tier3-eras` until 0.6.0 and are now no switch. They write nothing of their own:
when `third-tier`, `club-eras` and `club-kits` are all on, `main` sets `tier3_eras`, which makes
[`club-eras`](#club-eras) and the kit eras, kit standard and sponsor tiers of [`club-kits`](#club-kits)
take teams 442 to 459,
the third tier's clubs, as well as 3 to 441. Those clubs have club
records (`PLRESOURCESIM.PAC` entry 3) and `UNIFORM_LIST.TBB` rows but no
squads: they are the third tiers' playoff clubs, 3 for each nation
([The third tier](#the-third-tier)). Without the switch the eras never
touch them: they keep the retail manager and kit, while the sponsors'
code and its logo gate cover them (teams 3 to 459 and 3 to 542), so they
carry a random supplier with a retail design.

With it the eras plan 457 clubs instead of 439 (`python SRC/cluberas.py
info DAT` and `python SRC/kiteras.py info DAT` print both ranges):

| Part | Without | With |
|---|---|---|
| Clubs | 439 (teams 3 to 441) | 457 (teams 3 to 459) |
| Manager tiers | 16 of 28 or 27 | 16: 9 of 29 and 7 of 28 |
| Manager pool | 1,317 managers | 1,371 managers |
| Kit table | 15,804 bytes | 16,452 bytes |
| Standards' table | 24,584 bytes | 25,592 bytes |
| Sponsor tiers' tables | 672 bytes | 692 bytes |
| Manager pool address | `CAVE + 0x900` | `CAVE + 0x940` |

`cluberas.build(dat, last)` and `kiteras.build(dat, rel, last)` take the
last team; `patch_disc.era_club_count()` (439 or 457) sizes the routines.
`cluberas.py` and `kiteras.py` run `info`, `check` and `selftest` over
both ranges (`kiteras.py selftest`: 64,800 runs, 0 wrong).

**Tested in PCSX2 in part** (Nexxus's save states, 2026-11-19, a new
career on `LMAST-test-kits6.iso`, season -1, checked with `python
SRC/p2state.py kits`): in matches against Rotherham (team 444, group 0)
and Nottingham (team 443, group 2) the kit tables in memory equal the
plan (0 of 16,452 kit bytes and 0 of 25,592 standard bytes differ), and
every PlUnif byte the code writes for both clubs equals the plan (0 of
21 expected bytes differ in each): era 0, the standards' supplier,
collar, number design, emblems and captain's band, and the sponsor from
the tier plan (190 and 187). So the third tier's clubs take the code
paths in the game. Then, on `LMAST-test-3b.iso` (`--eras-offset 3`,
which now moves season -1 too), two states in era 1 (Nexxus's slots 1 and 3, 2026-11-19, read with
`p2state.py kits` and `managers`): Eintracht Trier (team 450, group 0) had manager 1378 (V.Fontana)
in place of the retail 447, as the plan has it, and 0 of 33 kit bytes differ; team 449 (group 2) had
manager 1924 (L.Rogers) and 0 of 33 kit bytes differ. Nexxus passed the check. Still open: an era past
1 for a third-tier club.

## Sponsor eras

`--mod sponsor-eras` (group `eras`, in LMASTER classic, full and max;
built 2026-12-05; Nexxus's idea and choices; `sponsoreras.py`, with
`plan_sponsor_eras` in `patch_disc.py`). A company's fortunes change
over a career: every 3 seasons each sponsor's operation rating (the
"very bad" to "very good" the Sponsor screen shows) moves one step up,
one step down or stays, a third of the sponsors each season, as the
club eras do. The rating sets how far over its fee a sponsor goes in a
negotiation and how it follows the economy
([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md#how-much-a-sponsor-accepts)),
so a sponsor that was a bargain may not stay one. **Built; the machine
code is checked against the plan by emulation (`sponsoreras.py
selftest DAT`: 15,392 runs, 0 wrong, on PAL and the Japanese release),
and read back from built discs of both (2026-12-05). Seen in PCSX2
(below): the new rating and the shortened description on the Sponsor
screen, and the Operation lines changing over a career (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14:
worked, though it was hard to follow).**

**The steps** (Nexxus's choices, 2026-12-05). Sponsor *n* is in era
(season + *n* mod 3) div 3, the season counted from 0 (the opening
playoffs count as season 0). Era 0 keeps the retail rating. At each
new era the rating moves one place on a scale from worst to best,
clamped at both ends:

```text
slump (6) < poor (5) < affected by the market (3) < swayed by the market (2) < stable (4) < good (1) < excellent (0)
```

The step for era *k* is (*x*² >> 16) mod 3 − 1, with *x* = *n* × *A* +
*k* × *B* (32 bits), and *A* and *B* two odd numbers from the LMASTER
seed (stream `sponsor-eras`, [The LMASTER seed](#the-lmaster-seed)).
Squaring matters: with *x* alone, a sponsor repeated its last step 87%
of the time, so the ratings piled up at the two ends; squared, a step
repeats about a third of the time and the spread stays close to
retail's. Only sponsors 1 to 200 change: the 5 empty records and the 7
kit suppliers (201 to 212) keep theirs. **Empirical**
(`python SRC/sponsoreras.py info DAT`), sponsors by rating:

| Era | Excellent | Good | Stable | Swayed | Affected | Poor | Slump |
|---|---|---|---|---|---|---|---|
| 0 (retail) | 10 | 27 | 36 | 35 | 36 | 40 | 16 |
| 1 | 17 | 25 | 34 | 26 | 42 | 31 | 25 |
| 4 | 19 | 22 | 26 | 33 | 38 | 27 | 35 |
| 8 | 22 | 23 | 27 | 29 | 27 | 35 | 37 |
| 12 | 22 | 22 | 29 | 24 | 30 | 41 | 32 |

`python SRC/sponsoreras.py expect DAT <id> <season>` prints a
sponsor's rating in a season.

**How it works** (**confirmed**). The game reads the rating (record
`+0x38`) only from the copy `plSponsor_GetDb` (`SIMPRG.REL 0x160dc0`)
makes of a sponsor's record: the Sponsor screen (`0xc9ac0`, `0xc9d38`,
`0xc9fa0`) and the negotiation (`0x16aae0`) all go through it. So the
function's `jr $ra` at `0x160e8c` becomes a `j` to the switch's code,
which runs with the copy made: `$a2` is the buffer plus `0x40`, so the
id is at `-0x40($a2)` and the rating at `-8($a2)`. The code asks
`pwkGen_Keika` for the season, works out the era and the steps, and
writes the new rating into the copy a byte at a time (the buffer may be
unaligned: the copy has an `ldl`/`sdl` path). The record itself never
changes, so nothing goes into the save, and a career keeps loading on
the original disc. The return's delay slot (`move $v0, $zero`) still
runs, and the code returns with `$v0` 0 as the function did. On the
Japanese release the hook is at `0x15ef7c` (`plSponsor_GetDb` at
`0x15eeb0`), found through `gamever.py`.

**The descriptions.** Each sponsor's description (`MES.PAC` category
950, message 1000 + id) ends with its operation in one or two
sentences ("No longer in its prime. Poor performance."), which would
contradict a changed rating. The switch drops them in every language,
and keeps the sentences before; a text left with no closing full stop
gets one. **Empirical** (`sponsoreras.py info DAT`): English loses one
sentence in 111 descriptions and two in 89; French 107 and 93; German
111 and 89; Italian 127 and 73; Spanish 108 and 92; the Japanese text
of the PAL disc one in all 200. The files only get shorter, and each
keeps its size in the archive. On the Japanese release only the
Japanese and English slots hold text (the others say "dummy" and are
left alone), and its English is an earlier draft with endings of its
own, which the tool also knows
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)). `python SRC/sponsoreras.py
text DAT <id>` shows a sponsor's description before and after. With
[`nexxus-sponsors`](#nexxus-sponsors) in the build, its two sponsors'
descriptions (1233 and 1234) are cut by the same rule.

**The test option.** `--eras-offset N` adds N seasons here too (one
more word of code), so a new career starts in a later era.

**Tested in PCSX2** (Nexxus's report, 2026-12-05,
`LMAST-test-sponsoreras.iso`, a max test build with `--eras-offset 2`):
on the first Sponsor screen of a new career (2006-2007, week 1),
Africmap Airways (sponsor 170, era 1) showed "Operation: Bad" and
the description "Travel agency specialising in budget tours of
Africa.", without the retail sentences on its performance. The plan
gives it poor (5) in place of the retail affected by the market (3).
The screen does not name the rating: it shows the negotiation's
column for the rating and the economy (below), and poor is column 3,
"Bad", in every economy, so the screen agrees with the plan.

**Still unknown:** a negotiation over several seasons in the game,
and whether the order of the scale matches what a player expects of
"stable" against "swayed by the market" (the screen shows a stable
company as "Standard" in every economy, a swayed one as "Good" in a
boom and "Bad" in a slump).

## Sponsor offers

`--mod sponsor-offers` (group `balance`, in LMASTER max, Nexxus's choice, 2026-12-11, to put them in the balance group;
built 2026-12-11; Nexxus's plan "A + C" and choice that the
sub-sponsors take the same band, 2026-12-11; `sponsoroffers.py`, with
`plan_sponsor_offers` in `patch_disc.py`) and `--mod sponsor-shuffle`
(group `sponsor-variety`, in LMASTER classic, full and max;
`plan_sponsor_shuffle`). Two changes to how the game picks the sponsors
it offers you. They were one switch until 2026-12-13, when the shuffle
became a switch of its own so it could go in classic: it only changes
which retail sponsors come up, so a career's save stays retail both
ways (Nexxus's choice). The band stays in `balance`, since it makes the
offers better or worse with your world rank:

- **The band comes from your world rank.** The retail game sizes the
  offer by your status: the more of the 9 status thresholds your status
  passes, the higher the band (0 to 8), and the band weights the draw
  that sets how many companies of each size the offer may hold
  ([`ECONOMY.md`](ECONOMY.md#how-many-candidates-and-which)). Once
  your club has a world ranking position, the band comes from it
  instead: eight equal
  slices, the top slice band 8. The main list and the sub-sponsors'
  list share the one band, as in the retail game. Before the first
  ranking (position 0), the band comes from your status as before, and
  each sponsor's own conditions still read your status.
- **The list is shuffled whole** (`sponsor-shuffle`). The retail game shuffles the list
  the offers are drawn from with 20 random swaps, so most of a long list
  stays in its stored order and the same sponsors come up again and
  again. The switch shuffles the whole list (Fisher–Yates), with the
  game's own random numbers.

**Built; the machine code is checked against the plan by emulation
(`sponsoroffers.py selftest`: 2,500 band runs and 140 shuffle runs, 0
wrong), and the built PAL and Japanese discs hold each build's own
addresses (2026-12-11). Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).**

**The bands** (`python SRC/sponsoroffers.py bands`): band = 8 −
(position − 1) × 8 / ranked, with ranked 441 (459 with the third tier):

| Positions (441 clubs) | Band |
|---|---|
| 1–56 | 8 |
| 57–111 | 7 |
| 112–166 | 6 |
| 167–221 | 5 |
| 222–276 | 4 |
| 277–331 | 3 |
| 332–386 | 2 |
| 387–441 | 1 |

Band 0 is only for a status of 0 in the retail game, so the switch
never gives it. The equal slices are this build's choice: the
retail thresholds (0, 4,370, 8,739, 13,108, 21,846, 30,584, 39,322,
52,429, 61,167) are not equal, and nothing in the game ties a world
rank to them.

**How it works** (**confirmed**). The offer draw is in
`pwkSponsor_UpdateStatus` (`SIMPRG.REL 0x16af40`).

| Address | What it shows |
|---|---|
| `SIMPRG.REL 0x168ebc` | `0x168ea0` calls `pwkTeam_Status` and counts the thresholds at `0x1dab78` below the status into `$s1` |
| `SIMPRG.REL 0x168f18` | `sltiu $v1, $s1, 9` and the `movz` after it clamp the band to 8; `$a0` 1 (the main list) reads the row `0x1da938` + band × 16, the sub-sponsors the rows at `0x1da9c8` with the band and the board count, so both lists use the same `$s1` |
| `SLES 0x24bf70` | `pwkOteam_GetWorldClubRank`: for team 1 (your club) it reads `lhu 0x41fc` of `pwkTeam_GetMyTeamData` (`0x259898`: block 1 + `0x4b4`) |
| `SLES 0x21da50` | `PlPworkTask::pwGet`: block *n* is `u32[P + 0x1c] + u32[P + 0x28 + 4n]`, or 0 when that word is −1 |
| `SIMPRG.REL 0x1689a8` | the shuffle (list `$a0`, element size `$a1`, count `$a2`): a random offset, then 20 swaps of two random entries through `memcpy` |
| `SIMPRG.REL 0x16a40c`, `0x16a560`, `0x16a584` | the offer draw's three calls of the shuffle, 4-byte entries |
| `SIMPRG.REL 0x16c4dc` | its fourth call, 2-byte entries, in the code that picks a competition's broadcast sponsors (called from `0x140100`) |
| `SLES 0x111730` | `fcEuroRand_Get0toI(seed, n)`: (16 random bits × *n*) >> 16, so 0 to *n* − 1; the shuffle's helper `0x16a8a0` calls it with `g_paramSeed` (`0x569dc0`) |

The `sltiu` at `0x168f18` becomes a `jal` to the band code at
`0xe1780` (its delay slot, `addiu $v0, $zero, 8`, still runs). The
code does the `sltiu`, then calls the world position routine at
`0xe17c0`, which reads your position through the pwork root (it is
shared with [`world-standing`](#world-standing), which writes the
same bytes); with a position from 1 to the ranked count it sets `$s1`
to the band and `$v1` to 1. The jal could not go on `0x168ebc` itself: that
word is an external relocation the overlay's loader rewrites.

The shuffle's first two words (`addiu $sp, $sp, -0xa0` and the `sq`
after it) become `j 0xe1520` and a `nop`. For 4-byte entries the code
there shuffles the whole list a byte at a time (the list may be
unaligned, as `memcpy` allows), calling `fcEuroRand_Get0toI` once for
each entry but the first. For any other size it does the two words it
replaced and jumps back to `0x1689b0`, the rest of the retail shuffle:
the overlay's load address isn't fixed, so the address comes from the
broadcast call's return address (`0x16c4e4`) and the distance between
the two, `-0x3b34` on both releases. So the broadcast sponsors keep
the retail shuffle. Nothing goes into the save. On the Japanese
release the hooks are at `0x166f98` and `0x166a28`, the broadcast
call's return at `0x16a564`, the random routine at `0x1115f8` and the
seed at `0x565ab8`, found through `gamever.py`.

`python SRC/sponsoroffers.py info ISO` checks the thresholds, the four
calls of the shuffle and their entry sizes (a scan of the whole
overlay finds no other), and whether the hooks hold the retail or the
switch's words. To check a built disc, extract it and give the retail folder of the
same release second, since the switch changes the bytes the addresses
are found by:

```bash
python SRC/extract_disc.py extract out.iso built
python SRC/sponsoroffers.py info built ISO        # ISO_JP for a Japanese disc
```

**Still unknown:** the offers seen in the game over a few seasons;
what `0x168bd0` (an offer made again) and record `+0x3c` (15 records
offered first) do, which the switch leaves alone; and whether equal
slices feel right, or the top bands should be narrower.

## World standing

`--mod world-standing` (group `balance`, in LMASTER max; built
2026-12-11; Nexxus's choice, 2026-12-11, that the PR
events' bonus, the scouts and the bottom of the Transfer List follow
the world ranking, "way more visible than standard status";
`worldstanding.py`, with `plan_world_standing` in `patch_disc.py`).
Once your club has a world ranking position, every check of your club
status reads the lower of your status and the status your position
gives (below): your club must be big on both to count as big
(Nexxus's choice, 2026-12-19, "gate it by worldstanding AND status";
from 2026-12-11 to 2026-12-19 the switch used the position alone, and
only for the first four checks below). The checks:

- **Scouting.** A scout leaves out every candidate who needs more
  status than yours (a player's, manager's or coach's required
  status, [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)).
- **The Transfer List's band.** The band of player ranks the Transfer
  List shows is set by your club rank
  ([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows));
  with [`transfer-stars`](#transfer-stars), the bands' tops are
  steeper.
- **Players who refuse you.** A player the scouts approach won't talk
  to a club whose status is below his required status
  ([`EVS_PROCEDURES.md`](EVS_PROCEDURES.md#whether-the-player-refuses-you-confirmed)).
- **The PR events' bonus for a top club** (a status over 49,999 adds
  the event's byte 7 to its chance,
  [`ECONOMY.md`](ECONOMY.md#pr-events)).
- **Supporter complaints** of kinds 2, 3 and 5: how fast your
  popularity grows, from the access, attractions and titles a club of
  your status should have
  ([`ECONOMY.md`](ECONOMY.md#supporter-complaints)).
- **Your club rank** (status ÷ 2,047,
  [`ECONOMY.md`](ECONOMY.md#the-club-rank-status--2047)): the salary a
  player asks, a renewal's raise after a title, the crowd, the years a
  player signs for, a promoted youth player's contract years, whether
  a club releases a player to your scouts, and the two visiting
  trainers (club rank 26 and 27).
- **Season tickets**: their status factor and rate, and the rental
  office's rent ([`ECONOMY.md`](ECONOMY.md#season-tickets)).
- **Sponsors**: the four sponsors that raise their fee in a boom
  ([`ECONOMY.md`](ECONOMY.md#sponsors-that-raise-their-fee)), and the
  status the Sponsor screen's conditions test
  ([`ECONOMY.md`](ECONOMY.md#the-conditions)). The offer draw itself is
  [`sponsor-offers`](#sponsor-offers)'.

Before the first world ranking (position 0) every check reads your
status, as in the retail game. Nothing goes into the save.

**Built; the machine code is checked by emulation
(`worldstanding.py selftest`: 5,008 runs, 0 wrong), and discs with the
switch alone, built on both releases, hold every hook
(`worldstanding.py info`, 2026-12-19). Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).**

**The status a position gives** (`python SRC/worldstanding.py
positions`): 65,535 − (position − 1) × 65,536 / ranked, with ranked
441 (459 with the third tier), so first place has 65,535 and the last
about 148. The straight line is this build's choice. A check passes
only for a club whose position and status both reach it. For 441
clubs, the positions that can pass:

| Check | Positions that can pass |
|---|---|
| PR events' bonus (over 49,999) | 1–105 |
| Required status 55,000 (the highest) | 1–71 |
| Required status 40,000 | 1–172 |
| Required status 20,000 | 1–307 |
| Required status 10,000 | 1–374 |
| Transfer List from rank 3 | 1–83 |
| Transfer List from rank 2 | 84–193 |
| Transfer List from rank 1 | 194–304 |
| Transfer List from rank 0 | 305–441 |

**How it works** (**confirmed** from the game code, except where it
says inferred). Every reader is listed in
[`ECONOMY.md`](ECONOMY.md#who-reads-your-club-status).

| Address | What it shows |
|---|---|
| `SLES 0x26e2f0` | `pwkTeam_Status`: your club status, 0 to 65,535 |
| `SLES 0x20df20` | the PR events' check: `pwkTeam_Status` over `0xc34f` (49,999), called from `plClubEvent_Execute` |
| `SLES 0x260cf4` | `pwkTeam_UpdatePlayerCandidates`: a candidate whose `+0x1cc` is above `pwkTeam_Status` is dropped |
| `SLES 0x26184c`, `0x261f7c` | the managers' and coaches' searches: the same test on `+0x24` |
| `SLES 0x263108`, `0x263490` | the youth search: the same test on the player's `+0x34` and on `+0x24` |
| `SLES 0x2636d0`, `0x263918` | `pwkTeam_AutoListUpManagerCandidates`: the same test on `+0x24` |
| `SLES 0x2586f8`, `0x2587d0`, `0x258a60` | supporter complaint kinds 2, 3 and 5 |
| `SLES 0x259b68` | `pwkTeam_GetMyClubRank`: status ÷ 2,047, for five readers in the executable and three in `SIMPRG.REL` |
| `SLES 0x271bc0`, `0x272838` | `pwkUnkei_GetClubStatus` and `pwkUnkei_GetExpectSeat` |
| `SLES 0x25c168` | the Transfer List's band: club rank (`+0x41f8`, `min(status >> 11, 31)`) halved, then the jump table at `0x553170` |
| `SIMPRG.REL 0x1671a0` | compares a player's `+0x1cc` with `pwkTeam_Status` (`0x1671e4`, an external relocation): 1, below his required status, means he refuses your scouts' approach ([`EVS_PROCEDURES.md`](EVS_PROCEDURES.md#whether-the-player-refuses-you-confirmed)) |
| `SIMPRG.REL 0x1617b8`, `0x161800` | the growth sponsors' tests 7 and 8: `pwkTeam_Status` (`0x1617d8`, `0x16181c`, external relocations) at least the test's argument |
| `SIMPRG.REL 0x161c28` | the Sponsor screen's status condition: `pwkTeam_Status` (`0x161c30`, an external relocation) stored in the condition word |

The 14 calls of `pwkTeam_Status` in the executable become calls of the
status code at `0xec2b0`. It calls `pwkTeam_Status`, then the world
position routine (`0xe17c0`, shared with
[`sponsor-offers`](#sponsor-offers)); with a position from 1 to the
ranked count it returns the lower of the status and the status above,
and otherwise the status. In the Transfer List's band, the call of
`pwkTeam_GetMyTeamData` at `0x25c17c` becomes a call of the status
code, and the next two words take status >> 12, the same half club
rank (without the switch, the band reads the stored club rank, which
the game writes from the status).

In `SIMPRG.REL` each call of `pwkTeam_Status` is an external
relocation, so the words after it change instead. The compare after
`0x1671e4` (`0x1671ec`, `0x1671f0`) becomes a call of the compare code
at `0xebfd0`, which makes it with the status code. In the growth
sponsors' tests the four words after the call (`0x1617e0`, `0x161824`:
the test made with branches) become a call of the lowering entry
(`0xebff4`, which runs the status code's second half on the status in
`$v0`) and the same test in two words. In the condition at `0x161c28`
the `ld $ra` after the call (`0x161c3c`) becomes a call of the store
code at `0xec0e0`: the game's store of the status, in the call's delay
slot, still runs (its word is relocated and stays as it is), and the
store code lowers the status, stores it again at the offset it reads
from that word in memory, and returns for the function.

On the Japanese release the hooks are found through `gamever.py`
(the executable's at `0x20e7c8` to `0x263ad8`, `SIMPRG.REL 0x15f8d0`,
`0x15f914`, `0x15fd2c` and `0x16526c`). Its `pwkUnkei_GetClubStatus`
doesn't read your status
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#confirmed-from-the-game-code)),
so the switch leaves it alone there: 13 calls, not 14.

`python SRC/worldstanding.py info ISO` shows whether each hook holds
the retail or the switch's words. To check a built disc, extract it and give the retail folder of the
same release second, since the switch changes the bytes the addresses
are found by:

```bash
python SRC/extract_disc.py extract out.iso built
python SRC/worldstanding.py info built ISO        # ISO_JP for a Japanese disc
```

**Still unknown:** whether the straight line feels right in the game.

## Transfer stars

`--mod transfer-stars` (group `balance`, in LMASTER max; built
2026-12-11; Nexxus's choice, 2026-12-11, so that the stars
out of contract in the news can be signed by the biggest clubs, and
of the steep table, "lower clubs should be more restricted, even";
checked by `worldstanding.py info`). The Transfer List shows a free agent or an
out-of-plan player only when his rank is in your club's band
([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows)),
and the band's top was 5 to 11, so ranks 12 to 15 never showed. The
switch makes the tops steeper, so only the biggest clubs reach the
stars and the smallest see fewer good players than before. The
bottoms stay. With [`world-standing`](#world-standing), your world
rank picks the band (the biggest band is positions 1 to 83 of 441).

| Club rank (status >> 11) | Ranks shown, retail | With the switch |
|---|---|---|
| 0–5 | 0–5 | 0–2 |
| 6–9 | 0–6 | 0–3 |
| 10–13 | 1–7 | 1–5 |
| 14–17 | 1–8 | 1–8 |
| 18–21 | 2–9 | 2–11 |
| 22–25 | 2–10 | 2–13 |
| 26–31 | 3–11 | 3–15 |

**Built 2026-12-11; the lower tops made stricter 2026-12-18.** In
LMASTER Mod 0.9.0 the tops were 3, 5, 7 and 9 for the four lower bands,
and a small club's Transfer List showed much the same players as in
retail (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): a new club
is unranked in its first season, so its status rank (8) picked the 6–9
band, 0–5 against retail's 0–6, and ranked 459th after the opening
playoffs it got 0–3 against 0–5. So the three lowest tops became 2, 3
and 5, and the fourth went back to retail's 8 (Nexxus's choice,
2026-12-18); `python SRC/worldstanding.py positions 459` gives the
bands by world position. Built and read back on both releases
(2026-12-18): a disc with the switch alone changes the six planned words
of the executable and nothing else. Not yet seen in the game, and nor
are the biggest clubs' stars
([`TESTING.md`](../TESTING.md#newer-switches)). The tops are
immediates in the band's cases (six change; the fourth stays 8) (`SLES 0x25c1b4`, `0x25c1c4`,
`0x25c1d8`, `0x25c1e4`, `0x25c1f0`, `0x25c1fc`, `0x25c204`; **confirmed**:
`0x25bfc8` passes a player whose rank is between the bottom and the
top, and below `0x10`). For the biggest clubs more players pass, so
the stride (`0x25c3b8`) takes every second or third one sooner and
the list of 30 free agents spreads over more ranks; for the smallest,
fewer pass.

Which stars reach the pool at all is traced in
[`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#how-players-join-and-leave-the-pool):
each July a computer club releases up to 3 players it finds too weak
for its rank, so a star of rank 12 to 14 becomes a free agent only
when he has aged past his peak at one of the biggest clubs (club rank
26 to 31). A rank 15 player is never released that way, so the
switch's top band shows rank 15 only when your own club's releases or
an edited free-agent list put one in the pool.

**Still unknown:** how many of the best players are free agents
during a career, and whether the list's 30 places and its stride
show them often enough.

## Nexxus sponsors

`--mod nexxus-sponsors` (group `easter-eggs`, in LMASTER full and max;
built 2026-12-05, discount and fees reworked 2026-12-06; Nexxus's idea,
2026-12-04, and Nexxus's choices, 2026-12-05 and 2026-12-06;
`SRC/nexxussponsors.py`, with `plan_nexxus_sponsors` in
`patch_disc.py`). An Easter egg: two new main sponsors join the game's
companies, offered by the game's own rules like any other.

| Id | Name | Company size | Operation | Fee (main, sub) | Discount (main, sub) | A copy of |
|---|---|---|---|---|---|---|
| 233 | Nexxus Drako Multimedia | 1 (big) | 4, stable | £15,500,000, £1,650,000 (£8,750,000 and £1,650,000 with `sponsor-fees`) | installing an audio room, 50%, 30% | record 37 |
| 234 | Nexxus Drako Gaming | 6 (the smallest) | 4, stable | £1,550,000, £150,000 | setting up a club base in Oceania, 50%, 30% | record 184 |

**Status: built and read back from a built disc. Tested in PCSX2**
(Nexxus's report and screenshots, 2026-12-11, on a max test build):
both signed, Nexxus Drako Gaming's logo on your kit, and both boards
among your ground's boards in a home match. The Sponsor screen's
lines, the discounts and an offer are not yet seen
([`TESTING.md`](../TESTING.md#newer-switches)). The machine
code is checked by emulation (`nexxussponsors.py selftest DAT`: the
accessors, fees and discounts over 7,700 runs, your ground's boards
over 316 cases, the board textures for all 256 values in all 12
places). Two reviews emulated the first
build's code again on their own interpreter and compared every write
with a disc built without the switch (2026-12-06); that build still
had a discount hook, since removed. A disc built without the switch is
byte for byte the disc built before it existed.

**Which clubs see them.** The game offers companies by size through
your status band's quota rows
([`ECONOMY.md`](ECONOMY.md#how-many-candidates-and-which)), and the
offers' rules stay as retail (Nexxus's choice, 2026-12-05, over a
guaranteed offer or more candidates). The share of Sponsor-screen
builds whose quota row has a place for each size, by band
(**confirmed** from the rows and weights):

| Band | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| 233, size 1 | – | – | – | 10% | 70% | 100% | 100% | 100% | 100% |
| 234, size 6 | 100% | 100% | 100% | 60% | 10% | – | – | – | – |

A place is not an offer: within a size the lowest ids come first, and
233 and 234 are the last ids, so one is offered when the 20 random
swaps move it forward or its size has fewer eligible companies than
places (an estimate from the code, not counted: about a quarter of
builds for a size-6 company at the end of the list).
Computer clubs never carry them: their sponsors come from `club-kits`'
tiers (sponsors 1–199). 233's two conditions became kind 22 (always
passes); record 37 asked for a status of 40,000 (main) and 35,000
(sub). 234's template is already offered at any status.

**Ids.** Sponsors are 1–200, the rival's BIG-BANG group 201–205 (never
touched), the kit suppliers 206–212 and the TV stations' names
213–231. Id 232 would take logo entry 231, the adidas "+10" logo, so
the new ids are 233 and 234 (Nexxus's choice, 2026-12-05). Each record
is its template with only these changed: the id, the business
`+0x5` and `+0x6`, 233's conditions, the fees `+0x10`, `+0x14` and
`+0x18`, and the discount bytes `+0x32`–`+0x35`. Byte `+0x4` stays 1
(main or sub-sponsor), the operation `+0x38` 4, and `+0x3c` 0 (no
owning club). 234's template gave 50% off a base's set-up in region 0
(category 29); that is replaced.

**The business** (Nexxus's choices, 2026-12-08), which the Sponsor
screen shows as "Category" ([`ECONOMY.md`](ECONOMY.md#sponsors)): 233
is business 58, "Publication" (message 950:558), and 234 is 16, "Game"
(950:516), as GIMSOZ (182) and Sappinent (30) are. The templates gave
19 (233, "2 wheeled vehicles") and 7 (234, "Car"), which the screen
showed for 234 on `LMAST-test-max3.iso` (Nexxus's report,
2026-12-08).

**The fees** (Nexxus's choice, 2026-12-06: "the best in their tier,
but only just"). Each is one step above the best of its company size
among records 1–200 (**empirical**, read from `SIMPRG.REL` by the size
byte `+0x8`, any operation). The record holds the fee in hundredths of
the stored money, so £ = value × 100 ÷ 6:

| Id | Size | `+0x10` and `+0x14` (main) | `+0x18` (sub) | The size's retail top |
|---|---|---|---|---|
| 233 | 1 | 930,000 (£15.5M) | 99,000 (£1.65M) | 900,000 (records 21 and 33) and 96,000 (record 21; the best separate sub fee, see below) |
| 234 | 6 | 93,000 (£1.55M) | 9,000 (£150,000) | 90,000 (record 171) and 8,700 (record 174) |

Records 26 and 27, also size 1, hold one fee for both kinds (840,000
and 450,000 at `+0x18` too), so 233's sub fee is the best of the size
only among the records with a separate sub fee. `+0x10` equals `+0x14`
in all 200 retail records and is set the same. With `sponsor-fees` in
the build, the records are written already cut by that switch's rule
on its fields, `+0x14` and `+0x18`, as it cuts records 1–200 and
206–212: 233's 930,000 becomes 525,000 (£8.75M; the size's retail top
is cut to 510,000), its 99,000 and 234's fees, at or under 120,000, stay
(Nexxus: covering the Nexxus sponsors "could be good", 2026-12-06).

**The changes** (**confirmed** against the code; the ids' bounds are
in [`ECONOMY.md`](ECONOMY.md#the-ids-and-their-bounds)):

| Where | What |
|---|---|
| `SIMPRG.REL 0x160dbc` | the sponsor count leaf returns 234, so the offer scan reaches 233 and 234; 213–232 fail `plSponsor_GetDb` and are skipped |
| `SIMPRG.REL 0x23d9b8` | the taken table's size, 212 → 235, so index 234 is in bounds |
| `SIMPRG.REL 0x16c470` | `0x16c300`'s id loop stays 1–212 (`addiu $s3, $zero, 0xd4`), as it reads `0x160e98` with no check |
| `SIMPRG.REL 0x160dd0`, `0x160ebc` | the two accessors' failure returns jump to `0xec500` and `0xec54c`, which serve the two records at `0xec580` and `0xec5c8` (a byte copy, for an unaligned buffer) and fail any other id as before. Ids 1–212 never reach them, so `sponsor-eras`' hook (`0x160e8c`) leaves 233 and 234 stable |
| `SLES_541.51 0x34d3ec`–`0x34d3f4`, `0x51992c`–`0x519934` | the logo packs' index tables move to `0xec620`, `0xed4c0` and `0xee360` with 234 rows, and their counts become 234 ([`0SYSTEM_DIR.md`](0SYSTEM_DIR.md#sponsors-sponsor_texture-_m-_s)) |
| `SLES_541.51 0x213688` | in `InitStadium`, the end of the loop that gives your ground's 12 boards your sub-sponsors' ids jumps to `0xef270` (below) |
| `GAMEPRG.REL 0x1d31bc`–`0x1d31e0`, `0x1d31f8` | board values 233 and 234 draw `ADT_TEXCMN` entries 419 and 420; every other value as retail ([`STADIUM_DIR.md`](STADIUM_DIR.md#the-board-textures)) |
| `MESSAGE/MES.PAC` | the names (10000 and 110000, id 233 and 234) and descriptions (950, 1233 and 1234) in all 7 language slots; the `PRELOAD` copies follow with `--copies` |
| `0SYSTEM/SPONSOR_TEXTURE.PAC`, `_M`, `_S` | entries 232 and 233: the kit logo (128 × 64), the `_M` logo (128 × 32) and the small logo (64 × 64), in the format of entry 231 |
| `STADIUM/ADT_TEXCMN.PAC` (and `.HED`) | entries 419 and 420, the advert boards (128 × 32, 8 bpp, in the format of entry 7) |

The code and tables sit in the LMASTER code segment from `0xec500` to
`0xef400` ([below](#the-code-segment)).

**The discount** (Nexxus's choices: "30% off", 2026-12-05, then "50%
as a main sponsor is also fine", 2026-12-06). Each record gives its
discount through its own pairs, which `pwkSponsor_GetDiscount`
(`SIMPRG.REL 0x16c5e0`) reads as it reads every record's
([`ECONOMY.md`](ECONOMY.md#sponsor-discounts)), so no code changes:
`0x16c680` keeps its retail word `16000004`. As your main sponsor
(`+0x32` category, `+0x33` percent) each gives 50%, as a sub-sponsor
(`+0x34`, `+0x35`) 30%, as the retail sponsors do (main 50% or 100%,
sub 30% or 50%).

| Id | Category | What it covers |
|---|---|---|
| 233 | 10 | installing an audio room (message 950:910, "discount on installation of an audio room") |
| 234 | 41 | setting up a club base in Oceania (950:941, "discount for establishing club bases in Oceania"; Oceania's set-up category in the executable's table `0x53a678`) |

The categories are checked against the message text: category *n*'s
line is message 950, id 900 + *n* (**empirical**, as the two lines and
Oceania's three categories 41, 54 and 67 read). 234 cuts only the
set-up, not the base's investment (54) or upkeep (67). The selftest
emulates the retail function with the new records: 233 in slot 0
gives category 10 at 50, in a sub slot at 30; 234 gives category 41 at
50 and 30; no other category changes, and every other sponsor's
discount is as retail.

**The boards: your ground only** (Nexxus's choice, 2026-12-05). The
game gives your ground's 12 boards your sub-sponsors' ids
(`InitStadium` and `0x212f38`), so 233 or 234 signed as a sub-sponsor
shows there through the retail code. New: when your main sponsor (slot
0) is 233 or 234, the hook at `0xef270` makes your boards the cycle of
your first min(*n*, 11) sub-sponsors and the main sponsor; with no
sub-sponsors all 12 show the main sponsor. Any other main sponsor
leaves the boards as retail. `sponsor-boards` never draws 233 or 234
(`stadium.py setboards` refuses them), so no computer club's ground
shows them.

**The logos.** Nexxus's own pictures (all rights reserved), read from
LMASTER-Mod's `logos` folder (`nxd-` for 233, `ndg-` for 234) and never
copied into this repository: the banner for the kit logo, the square
one for the small logo, and the advert board for both the board and the
`_M` logo, the one the Sponsor screen's list and grid show, so they
match (Nexxus's choice, 2026-12-08). The build
takes them from `--logos <folder>` (which turns the switch on), else
`../LMASTER-Mod/logos`; an edition without them leaves the switch out
with a note, and the switch named on its own stops. They go on top of
LMAST Realism's packs when both are built.

**The descriptions** (Nexxus's request, 2026-12-05), in the retail
descriptions' style and with no place names (Nexxus's choice,
2026-12-05): the company, then, only in a build without
`sponsor-eras`, the sentence the operation-4 sponsors use. European
languages are one line, which the window wraps, no longer than the
longest retail one; Japanese is two lines of at most 31 characters.
In English, as built without `sponsor-eras`:

```text
233: Independent creative house for music, novels, games, streaming and design. Stable performance. No financial troubles.
234: Gaming arm of Nexxus Drako Multimedia, for Twitch, YouTube and sim racing. Stable performance. No financial troubles.
```

With `sponsor-eras` (classic, full, max), which strips the operation
sentence from the descriptions of 1–200, these two lose theirs as
well (Nexxus's choice, 2026-12-06: "Drop it to match the others").
The switch cuts them with `sponsor-eras`' own rule
(`sponsoreras.strip`), so the two cannot drift: English ends after
"design." and "sim racing.", Japanese keeps its first line, and
Italian keeps its trailing space, as the stripped retail ones do.
Language 6 (English's copy) keeps the sentence, as `sponsor-eras`
leaves that language's 1–200 alone. In full and max both switches
are in the build, so those editions carry the short texts.

The other languages are in `nexxussponsors.py` (`DESCRIPTIONS`); the
translations are Claude's and unchecked by a native speaker. Italian
ends with a space, as 139 of the 200 retail Italian descriptions do.
The texts name no place and fit the retail line lengths, with and
without `sponsor-eras` (the selftest checks both variants).

**The test build.** Test builds used to sign both at a new career's
start (Nexxus's requests, 2026-12-05 and 2026-12-08), so they could
be seen without an offer. Once they were seen, that starter was
removed (Nexxus's choice, 2026-12-11), and `--test-build` no longer
touches the sponsors.

**Saves.** A career that signs either sponsor stores its id in the
save. On a disc without the switch that id fails the accessors, and
`pwkSponsor_CheckPenalty` reads near address 0 at every year end, so
the switch is in full and max, whose careers save to their own
folders, and not in lite or classic (Nexxus's rule,
[above](#the-lmaster-seed)).

**The Japanese release** (built 2026-12-11; the same ids, Nexxus's
choice, 2026-12-10) gets the same sponsors, records and words, each
placed through `gamever.py` (`nexxussponsors.Release`). Its 212
records, the two templates and Oceania's discount categories read as
PAL's (**empirical**: 212 of the 212 records are equal). What differs:

| What | PAL | Japanese |
|---|---|---|
| the names | categories 10000 and 110000 | 10000 only (there is no 110000) |
| the descriptions, 950 slots 2 to 5 | French, German, Italian, Spanish | `dummy`, as every retail one there |
| the logo packs' retail entries | 232, 232, 232 | 233, 231, 233; the new entries follow them, and the tables keep rows 0 to 231 (the `_M` table's row 231 a copy of row 0, the entry the game draws past the count) |
| the board entries | `ADT_TEXCMN` 419 and 420 | 417 and 418 |
| the board function | rewritten in place (`GAMEPRG.REL 0x1d31bc`–`0x1d31f8`) | `0x1d2508` clamps to 204 and is too short: 4 words at `0x1d250c` call a 16-word routine at `0xef200`, which picks 417 or 418 for 233 and 234 and runs the retail clamp for the rest |
| your ground's boards | `$s5 + 0x79`, hook at `0x213688` | `$s5 + 0x78`, hook at `0x213e90` (`b 0x213f2c`), which `gamever` can't place alone |
| `MES.PAC` | the messages fit | `950_0` outgrows its slot without `sponsor-eras`, so the archive gains a sector and moves |

The Japanese packs end with two entries of their own that no record
reaches, `sup_900` (a circled "1") and `sup_901` (Fosty Misty): ids 232
and 233 fail `plSponsor_GetDb` there as on PAL (**inferred** from the
accessor, which serves 1 to 212). The Japanese descriptions in slot 0
are the ones every build carries. `nexxussponsors.py selftest DAT_JP`
runs every PAL test on the Japanese files, with the same results, and
`regress.py` runs it as `jp_nexxussponsors_selftest`.

**Still unknown:** whether they are offered as the table says, the
moving boards of places 1–4 (where they take the blank second frame),
the names, descriptions and fees on the Sponsor screen, the discounts
on an audio room and a base's set-up, and saving and loading a career
with either signed.

## Nexxus Drako streams

`lmaster-max-nexxus` is max plus the `nexxus-streams` group, built for
Nexxus's own streams and in no other edition (Nexxus's choice,
2026-12-13). It saves to max's M folders, so a max career loads on it,
and its title banner says Max. The group is for the stream's own names,
and more of them will join it. Both switches are PAL only.

```bash
python SRC/patch_disc.py patch "<your disc>.iso" LMAST-max-nexxus.iso --mod lmaster-max-nexxus --copies --dat DAT --realism ../LMAST-Realism --font "../LMASTER-Mod/fonts/RobotoCondensed[wght].ttf"
```

- **`nexxus-commentator`**: the English match commentator's credit
  (`MES.PAC` category 900, message 307, language 1) reads Nexxus Drako
  instead of Alan Green. The other languages' commentators and the
  ending's credits roll (493:386) keep their names. `900_1.mbb` keeps
  its size (the two extra letters fit its padding), so its copy in
  `PRELOAD/GAMEFILE1.PAC` takes the same bytes.
- **`nexxus-rival`**: the rival club and its owner are both called The
  FRC. The club's name has no text of its own: `VarBuf_MakeRivalTeamName`
  (`0x11e850`) builds it each time from the rival's name preset (one of
  category 441's 23 patterns, which your own club's name is also picked
  from) and the rival's city ([`MBB_FORMAT.md`](MBB_FORMAT.md#global-variables)).
  The switch rewrites the function's body (`0x11e85c`, 12 words) to put
  The FRC in the rival's name slot, the text in two of its own words,
  so the presets you choose from stay as they are. The owner is one of
  the 24 owner names, category 1 messages 760 to 783; all 24 become The
  FRC in every PAL language, and their `STATIONMES` copies with them.
  The rival's stadium has a list of its own (category 37) and keeps its
  name.
- **`nexxus-arena`**: your stadium is Nexxus Drako Multimedia Arena.
  `VarBuf_MakeMyStadium` (`0x11eaf8`) builds the name into slot 9
  ([Real names](#real-names): `own-stadium` makes it "\<your name\>
  Stadium"). The switch rewrites its body from `0x11eb10` (17 words) to
  put the name in slot 9 in every language, the 29 letters in 8 of its
  own words (the slot holds 32). It starts after `own-stadium`'s word at
  `0x11eafc`, so the two never write the same bytes, and
  `own-stadium`'s jump from `SetOwnerName_Keyboard` still rebuilds the
  name at a new career's start.

Built and read back on 2026-12-13 (every copy, and the function as it
disassembles). Tested in PCSX2 (Nexxus's report, 2026-12-14, on
`LMAST-test-omnibus.iso`): the stream texts work. The newspaper still
calls the rival's owner, The FRC, "he" and "his" (832:282, 284,
285, 314, 335, 377 and 379, through the rival owner's name,
`{var:1:131}`), since `owner-pronouns` rewrites only what is said
of you ([Owner pronouns](#owner-pronouns)).

## The code segment

The LMASTER code segment is at `CAVE` = `0xe0000`, `0x10000` bytes
(`patch_disc.CAVE`, `CAVE_SIZE`), loaded from the zero bytes after the
executable's first segment (`0x57d58` of them from the segment's start
to `0x4c20a8`, on the PAL and the Japanese file alike). The program
header loads `0xc500` bytes (`CAVE_LOAD`), and all of it only in a
build with a switch that uses the part past that (`FULL_LOAD_MODS`,
`cave_load`; `player-popularity` is one), so every
other build's executable keeps its bytes and its PCSX2 CRC. Until
2026-12-15 only `nexxus-sponsors` raised it, so a classic build, which
has `legend-accents` but not the Easter eggs, left the routine at
`+0xf300` unloaded; full and max were not affected. It was at
`0xf8000` until 2026-11-19: it moved down for room, as RAM below
the executable, which starts at `0x100000`, is zero in every PCSX2
state read. The states read on 2026-12-19 (one on a retail disc, four
on mod discs) use RAM up to `0x95100` (the BIOS's loader and what it
leaves) and nothing from there to `0xe0000`.
Every address below is `CAVE`-relative, so a test result recorded before
the move names the old address (`0xf8` plus the offset), and the same
offset is meant.

| Offset | Address | Holds |
|---|---|---|
| `+0x000` | `0xe0000` | the save wrappers' code (`mod-saves`), their variables at `+0x200` |
| `+0x280` | `0xe0280` | the third tier's detours ([`UID_LIMITS.md`](UID_LIMITS.md)) |
| `+0x300` | `0xe0300` | the sponsors' code, 40 words (it calls the sponsor tiers' routine with `sponsor-tiers`) |
| `+0x3a0` | `0xe03a0` | the logo gate's code, 20 words |
| `+0x400` | `0xe0400` | the managers' code, 61 words |
| `+0x500` | `0xe0500` | the managers' result word (read with PINE, [`TESTING.md`](../TESTING.md)) |
| `+0x510`, `+0x590` | `0xe0510`, `0xe0590` | the tiers, the clubs' tiers and places |
| `+0x940` | `0xe0940` | the managers' pool (1,371 managers with `tier3-eras`) |
| `+0x1400` | `0xe1400` | the kit code, 69 words (71 with `kit-standards`), room for 72 |
| `+0x1520` | `0xe1520` | the offer list's shuffle (`OFFER_SHUFFLE`), 47 words ([`sponsor-shuffle`](#sponsor-offers)) |
| `+0x1600` | `0xe1600` | the standards' code, 92 words (one more word with `--eras-offset` in these two and the managers' code), room for 96 |
| `+0x1780` | `0xe1780` | the offer band (`OFFER_BAND`), 16 words ([`sponsor-offers`](#sponsor-offers)) |
| `+0x17c0` | `0xe17c0` | your world ranking position (`WORLD_POS`), 14 words, written by [`sponsor-offers`](#sponsor-offers) and [`world-standing`](#world-standing) alike |
| `+0x1800` | `0xe1800` | the kit table, 16,452 bytes with `tier3-eras` |
| `+0x5850` | `0xe5850` | the standards' table, 25,592 bytes with `tier3-eras` |
| `+0xbc80` | `0xebc80` | the detail page's position badge (`BADGE_CAVE`), 28 words to `+0xbcf0` ([`modern-badges`](#modern-badges)); unused from 2026-12-01 to 2026-12-06; before that, the sponsor tiers' first routine |
| `+0xbd00` | `0xebd00` | the sponsor tiers' tables (`SPONSOR_TIERS`), 672 bytes (692 with `tier3-eras`) |
| `+0xbfd0` | `0xebfd0` | a candidate's status against yours (`RANK_REFUSE`), 9 words ([`world-standing`](#world-standing)) |
| `+0xbff4` | `0xebff4` | a status lowered to your world rank's (`RANK_MIN`), 3 words, which run the status code's second half ([`world-standing`](#world-standing)) |
| `+0xc000` | `0xec000` | the sponsor tiers' routine (`SPONSOR_PICK`), 53 words |
| `+0xc0e0` | `0xec0e0` | the sponsor conditions' status (`STATUS_PUT`), 8 words ([`world-standing`](#world-standing)) |
| `+0xc100` | `0xec100` | the third tiers' Records routine (`TIER_RECORDS`), 20 words, and their records at `+0xc160`, 6 × `0x38` bytes |
| `+0xc2b0` | `0xec2b0` | your status, gated by your world rank (`RANK_STATUS`), 19 words ([`world-standing`](#world-standing)) |
| `+0xc300` | `0xec300` | the coach's training plan (`TRAIN_TABLE`), 8 rows of 7 words (`training-plan`) |
| `+0xc3e0` | `0xec3e0` | the restored scenes' slot routine (`CUT_CAVE`), 8 words ([`cut-scenes`](#restored-scenes)) |
| `+0xc400` | `0xec400` | the sponsors' ratings code (`SPONSOR_ERA_CAVE`), 55 words (56 with `--eras-offset`; `sponsor-eras`) |
| `+0xc4e0` | `0xec4e0` | its table (`SPONSOR_ERA_MAP`), 24 bytes: each rating's place on the scale, the place kept on the scale, the rating at each place |
| `+0xc500` | `0xec500` | the Nexxus sponsors' accessors (`NEXXUS_DB`): `plSponsor_GetDb`'s at `+0xc500` (19 words), the pointer accessor's at `+0xc54c` (10 words) ([`nexxus-sponsors`](#nexxus-sponsors)) |
| `+0xc580` | `0xec580` | records 233 and 234 (`NEXXUS_RECORDS`), `0x48` bytes each |
| `+0xc620` | `0xec620` | the sponsor logo packs' index tables (`NEXXUS_TABLES`), types 5, 6 and 7, 234 rows of 16 bytes each, at `+0xc620`, `+0xd4c0` and `+0xe360` |
| `+0xf200` | `0xef200` | the Japanese release's board routine (`NEXXUS_JP_BOARD`), 16 words, which its `GAMEPRG.REL 0x1d250c` calls ([`nexxus-sponsors`](#nexxus-sponsors)); unused on PAL (a discount hook of `nexxus-sponsors` until 2026-12-06) |
| `+0xf270` | `0xef270` | your ground's main-sponsor board (`NEXXUS_HOMEBOARD`), 25 words |
| `+0xf300` | `0xef300` | the legend check's accented capitals (`LEGEND_FOLD`), 16 words, and their table at `+0xf380` (`LEGEND_FOLD_TABLE`), 44 bytes ([`legend-accents`](#legend-names-with-accents)); the test builds' sponsor starter was here until 2026-12-11 |
| `+0xf400` | `0xef400` | Team Stats' routines: the page's open routine (`TS_OPEN`, 75 words), its close routine at `+0xf580` (`TS_CLOSE`, 3 words) and its numbers at `+0xf5a0` (`TS_HOOK`, 91 words), to `+0xf780` ([`team-stats`](#team-stats)) |
| `+0xf780` | `0xef780` | the popularity row's layout records and formats (`POP_DATA`), 94 bytes ([`player-popularity`](#player-popularity)) |
| `+0xf800` | `0xef800` | the restored scenes' injury routines (`CUT_INJ`): the variable getter's entry (3 words) and exit at `+0xf810` (57 words), the single notices' check at `+0xf900` (9 words) and the injured-player count at `+0xf940` (28 words); the national team's record pick at `+0xfa00` (`CUT_NT_PICK`, 13 words) and runner-up flag at `+0xfa40` (`CUT_NT_RUNNER`, 18 words), to `+0xfc00` ([`cut-scenes`](#restored-scenes)) |
| `+0xfc00` | `0xefc00` | the restored scenes' qualified line (`CUT_NT_QUAL`, 140 words), to `+0xfe40` ([`cut-scenes`](#restored-scenes)) |
| `+0xfe40` | `0xefe40` | a player's popularity: its text (`POP_TEXT`, 21 words), its row at `+0xfea0` (`POP_ROW`, 36 words) and its names at `+0xff50` (`POP_LABELS`, 149 bytes), to `+0x10000`, the segment's end ([`player-popularity`](#player-popularity)) |

The segment grew from `0x400` to `0x1400` bytes for the managers'
tables, to `0x5850` for the kit table, to `0xbd00` for the standards'
table, to `0xc000` for the sponsor tiers' routine and tables, to
`0xc100` for the routine that reads the live rank, to `0xc300` for the
third tiers' records, to `0xc400` for the training plan, the first lite
switch to load the segment, to `0xc500` for the sponsors' ratings, and
to `0xf400` for the Nexxus sponsors (2026-12-05; RAM to `0x100000` is
free, above), to `0xf800` for Team Stats (2026-12-15), and to
`0xfc00` for the restored scenes' injury notices, and to `0x10000` for
their qualified line (both 2026-12-18). The segment now fills RAM to
`0x100000`, where the executable starts, so it can't grow upwards.
A switch that is off leaves its part zero.

**Room for more code (planned, 2026-12-19).** The next code goes in a
second LMASTER segment, loaded by a third program header, rather than
moving this one: every address above stays as it is, and only the new
code depends on the new RAM. The checks:

- The program headers start at `0x34` and the first segment's data at
  `0x1000`; the bytes between are zero, so a third header fits at
  `0x74` (`e_phnum` 3).
- The file's zero run after the first segment is `0x57d50` bytes on
  both releases (PAL from `0x46a350`, Japanese from `0x465fd0`); this
  segment takes `0x10000` of it, so the next `0x10000` can follow at
  `CAVE_FILE + 0x10000`.
- RAM `0xd0000` to `0xe0000` is zero in every state read (above), and
  `save.py` loads extra segments below `0x100000`.

The second segment would be `0x10000` bytes at `0xd0000`, loaded only
in a build with a switch that uses it. No switch needs it yet: the
Transfer List alert it was planned for was left out
([Restored scenes](#restored-scenes)). Two other
options were set aside: moving this segment down to `0xd0000` and
doubling it changes every address in the table above and every tested
switch's RAM, and the two uncalled functions found
(`pwkTeam_AutoListUpPlayerCandidates` `0x263c08` and
`pwkTeam_AutoListUpYouthCandidates` `0x263cf0`, no callers in the
executable or the overlays) hold only `0xe8` bytes each.

## Real levels

`--mod real-levels` (group `balance`, LMASTER max only, PAL; Nexxus's
idea, 2026-12-24) makes the real players as good as the made-up ones.
The retail game hides made-up players of all-time-great level around the
world, so nobody signs a player by name alone: before the switch, the
ten best made-up players of most positions beat the ten best real ones.
`SRC/reallevels.csv` holds the new values and
[`reallevels.py`](../SRC/reallevels.py) writes them.

Nexxus's choices, all 2026-12-24:

- The rise goes mostly to the best and fades out, so the early game
  stays about the same. A second division's match strength goes from
  37.6 to 38.3, a first division's from 49.7 to 50.6.
- No ability of any real player falls, those the game rates above their
  real careers among them (Scott Carson). The made-up players stay as
  they are.
- Each position has a scale of its own, by the abilities that matter
  there.
- The most famous players are set by hand (82 of them), each shaped by
  what he was known for, about level with the best made-up players.
  Lionel Messi and Cristiano Ronaldo, 18 and 20 when the game starts,
  rise most.
- A growth type, which sets when a player fades, changes only where his
  real career shows it. Everyone else keeps the retail one.
- A player listed in a position he clearly didn't play gets the right
  main position and keeps all his ratings; the old main position
  becomes his second.

| What changes | Players |
|---|---|
| in the table | 1,357, of whom 1,007 are 23 or younger |
| abilities that rise | 1,356 |
| rank | 870 |
| main position | 80 |
| growth types | 183 |
| the copy in VS mode's national squads (26,041 up) | 182 |

The ten best of each position, averaged over the abilities that matter
there, and the ten best made-up players:

| Position | Real, retail | Real, max | Made-up |
|---|---|---|---|
| Goalkeeper | 81.6 | 84.3 | 81.7 |
| Full back | 82.3 | 85.4 | 81.6 |
| Centre back | 86.6 | 90.2 | 87.0 |
| Wing back | 71.6 | 75.3 | 81.3 |
| Defensive midfielder | 83.8 | 85.9 | 84.3 |
| Side midfielder | 83.1 | 86.1 | 83.1 |
| Attacking midfielder | 84.8 | 87.3 | 84.9 |
| Winger | 79.1 | 82.8 | 86.3 |
| Forward | 87.0 | 90.3 | 87.8 |

**How it is written.** An ability in the database is the player's
ceiling
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#potential-and-the-starting-abilities)),
so your own players still have to grow into it. A computer club's
players are built from it by club rank. The game takes a player's rank
and main position from his place in the pack's ranking and the group
table in the executable (SLES `0x52fbf8`,
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#entries-2-and-3)), so the switch
sorts the ranking again and writes the table that goes with it, 832
bytes. `PBDATA_EU.PAC` keeps its size. A copy in VS mode's squads takes
the abilities and the rank only when it was the same as the player's own
record. Each row holds a checksum of the retail record, so a player
edited in the mod editor is left as you made him. The Japanese release's
database holds other players, so it is left alone.

**Where the levels come from.** The table holds only this project's own
numbers. They were worked out from
[Wikidata](https://www.wikidata.org/) (who is real, birth dates, career
games and goals, positions), the match events of Pappalardo and others
(2019), the international results of Mart Jürisoo and the Fjelstul World
Cup Database ([`CONTRIBUTORS.md`](../CONTRIBUTORS.md#data-sources)).
Transfermarkt, FBref and the Premier League's own data aren't used:
their terms don't allow it.

Built 2026-12-24; not checked in the game
([`TESTING.md`](../TESTING.md)). To see or check the table:

```bash
python SRC/reallevels.py list Messi
python SRC/reallevels.py info DAT/PARAM/PBDATA_EU.PAC
```

## Real names

`--mod real-names` (group `names`, in LMASTER classic, full and max; built and
tested in PCSX2 on 2026-10-30) gives every league,
competition, club and national team its real name of the game's era
where the retail game uses a made-up one: Highbury as Arsenal, City as
Manchester City, the European League as the Champions League (Nexxus's
request, 2026-10-30). It also names each club's stadium as of
2005-06, the game's season, without sponsors where the ground has
another name (Westfalenstadion, not Signal Iduna Park; Nexxus's
choice, 2026-10-30). The club names match the ones LMAST Realism shows
on its logos and kits, so text and textures agree. The game lets the
player name their own club and themself with at most 18 characters
(Nexxus's report), so the club names keep to 18 too. Like the licensed
Spanish and Dutch clubs, the English, French and German ones use their
official names as far as 18 characters allow (`Arsenal FC`, `Olympique
Lyonnais`, `Borussia Dortmund`), abbreviated where they don't fit
(`Eintr. Frankfurt`, `Paris St-Germain`; Nexxus's request, 2026-10-31), and
so do every other club (`AS Roma`, `AFC Ajax`, `AC Sparta Prague`,
`CA Boca Juniors`). The Spanish clubs' names, licensed ones included,
have no dots (`FC Barcelona`, `Real Madrid CF`, `RCD Espanyol`;
Nexxus's choice).
The international competitions carry their governing body, as their
official names do: UEFA Champions League, UEFA Cup, UEFA Intertoto Cup,
UEFA Super Cup, UEFA EURO, FIFA World Cup and their qualifiers (Nexxus's
request, 2026-10-31). The Standings menu's "European League Ranking" is
a ranking of clubs, not the competition, so it reads "UEFA Ranking"
(English, Italian, Spanish; Nexxus's report: it had read "Champions League
Ranking").
The nations and national teams take FIFA's 2005-06 names (Nexxus's
request, 2026-10-31): Serbia-Montenegro, United States, Republic of
Ireland, United Arab Emirates (the team; the nation list, whose names
run to 19 characters, says UAE), Côte d'Ivoire, Suriname, Trinidad and
Tobago, FYR Macedonia and Cape Verde Islands; China PR, Korea Republic
and Korea DPR already were. The nations are categories 6 and 7 (5000 +
`PlNati`, the same names twice), which `realnames.csv` rows of
category 6 write to both. National team names run to 22 characters in
the game's own lists, so they aren't held to the clubs' 18.

**The switch.** `SRC/realnames.csv` holds only the real names (no game
text): 1069 rows, keyed by category and id (433 teams in category 3,
457 stadiums in 10, 48 competitions in 9, 123 stages in 11 and 8 nations
in 6; `realnames.py info` prints the counts), with the English, French,
German, Italian and Spanish names and a team's three-letter form.
`realnames.py` writes them into:

| Category | Ids | What |
|---|---|---|
| 3, 4, 100003 | 2000, 3000, 2000 + team | the team's name, in each language the row gives |
| 10 | 11000 + team | the club's stadium (clubs 3–459). The game's is "\<club\> \<word\>" ("Highbury Stadium", "Highbury Stade"); a row gives the ground's own name, the same in every language. Every club has a row now; the writer would still give a club with a real name and no row "\<real name\> \<word\>" |
| 5 | 4000 + team | the three-letter form, in every language: the name's first three letters in capitals, as the game forms them, or an override where two clubs would share one (MCI, MUN, SHW, SHU) |
| 9 | 10000 + competition | the competition's name; in capitals where the game has it so (French, Italian and Spanish) |
| 100009 | the same | the English name in capitals, in every language, as the game has it |
| 11 | 1000 + stage | the stage or group's name |
| 100011 | the same | the same name where it repeats 11, or the English one where it holds English (in four languages run together, "European LeagueGroup A") |

**The Japanese release (2026-11-12).** The switch builds for the
Japanese disc too ([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#patching-a-japanese-disc)).
Its `MES.PAC` has the same 1069 ids in the same order, with the names in
half-width katakana in slot 0 (PAL's slot 0 holds the same katakana,
unused). Since 2026-12-03 `realnames.py` writes the Japanese draft below
into slot 0 of categories 3, 4, 9, 10 and 11: 98 clubs, 421 stadiums,
48 competitions and 123 stages. The 379 rows the disc already names
right (335 clubs and national teams, the 8 nations, 36 stadiums) stay
as they are, and every club gets its three-letter form (category 5) in
ASCII, as the game writes those ("BIR"; cp932 has no accented Latin
letters, so a name loses its accents there). The Japanese text has no
categories 100003, 100009 or 100011, and numbers its nations' copy (7)
from 6000 (PAL 5000). The mentions of a competition in other messages
stay as the game has them. Until 2026-12-03 the switch wrote every
row's English name in ASCII instead. A Japanese LMASTER full disc built
with it (`LMAST-test-jp-names.iso`, 2026-12-03) reads back `ｱｰｾﾅﾙ`,
`ﾊｲﾊﾞﾘｰ ｽﾀｼﾞｱﾑ` and `ﾘｰｸﾞ･ﾜﾝ` (**empirical**); not yet seen in the game.

**Japanese names (a draft).** Nexxus wants the real names in Japanese
on the Japanese disc (2026-11-12), in half-width katakana like the
original game's (Nexxus's choice, 2026-11-12); names the Japanese disc
already has in Japanese stay as they are (Nexxus's rule, 2026-11-19).
`mbb.py` already encodes the half-width kana and the voiced-kana bytes
([`MBB_FORMAT.md`](MBB_FORMAT.md#japanese-voiced-kana)). A draft is
made in `names/real-names-japanese-draft.csv` (git-ignored, with the
retail Japanese beside each name) and its shareable twin
`SRC/realnames_ja_draft.csv` (tracked, no game text). Each row of the
twin carries a `jah`, the first 16 bytes in hex of the SHA-256 of the
retail message's raw bytes, as in the SakaTsuku Tokudaigou 2 English
patch's `docs/l10n-format.md`: the id is the key, and the hash only
proves the row still points at the message it was written for. A blank
`correction` column is for a reader of Japanese. 690 names are in
katakana, full width to read and half width as the game writes them
(98 clubs, 421 stadiums, 48 competitions in their real-world names,
such as the Premier League, and 123 stages). 379 rows stay as the
retail Japanese has them, since they already name the real club or
place (335 clubs and national teams, 8 nations, 36 stadiums). The
game's own katakana for the unlicensed clubs, such as ﾊﾞｰﾐﾝｶﾞﾑ for
Birmingham, is the model the draft follows. Nobody on the project
reads Japanese, so the draft goes in as it is and stays until someone
reports a mistake (Nexxus's choice, 2026-12-03); the Japanese editions'
release notes will call the names a preview (Nexxus's choice,
2026-12-10). `realnames.py` reads the draft beside
`SRC/realnames.csv` and writes it into slot 0. A filled-in `correction`
cell wins over the draft's name, and a row whose retail message no
longer hashes to its `jah` (a name edited in the mod editor) is left as
it is; `realnames.py info` marks either problem with `!!`.

**Players (Nexxus's choices, 2026-12-03).** A player's name lives only
in the player database, 18 characters at most, and 19,829 of the 27,950
are an initial and a surname
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#player-names)). `real-names`
gives a real name only to a made-up name that stands for a real player:
`Cahwan`, Bayern's keeper (record 2,100 and his national-team copy,
26,087), becomes `Oliver Kahn`. The Japanese release reads
`PBDATA_JP.PAC`, whose names are surnames in katakana, so there `ｶｰﾜﾝ`
becomes `ｶｰﾝ`. The list is `PLAYERS` in `SRC/realnames.py`; a search
of the six leagues' clubs found no other clear case. A record that
holds neither name (a player renamed in the editor) is left as it is.
A career already started keeps its players' old names.

Giving every real player his first name was looked into and set aside.
Matching the shortened names against Wikidata's 2005-06 squads and
openfootball's 2006 World Cup squads gave about 90 club players and 8
national-team players whose full name fits in 18 characters: the other
shortened names are made-up players or real names too long to write
out. A middle form (`Morten G. Pedersen`) would have been fine. If the
idea comes back, the names may come from Wikidata and openfootball
(both public domain) and be checked by hand against FBref,
Transfermarkt or FIFA 06, with nothing copied from those; PES and
StatsBomb's open data aren't used. Made-up players and the made-up
national squads keep their names.

**Stadiums.** All 457 clubs have a stadium row (`realnames.csv`
category 10): the ground they played at in 2005-06 (Nexxus's choice,
2026-10-30, after a first list of 2006-07). That means Highbury for
Arsenal, not the Emirates Stadium; the Stadio delle Alpi for Juventus and
Torino, not the Stadio Olimpico di Torino they moved to in 2006; the
Alkmaarderhout for AZ, not the DSB Stadion; La Condomina for Real Murcia,
not the Nueva Condomina; the Ciudad Deportiva for Real Madrid Castilla,
not the Alfredo Di Stéfano. Sponsor names give way to the ground's own
(Westfalenstadion, Arena AufSchalke, Volksparkstadion, Son Moix, El Sadar,
Stadion Letná). Where a ground had no name but its sponsor's (Reebok
Stadium, JJB Stadium, Ricoh Arena, KC Stadium, Walkers Stadium, Britannia
Stadium, Arke Stadion, Polman Stadion, Rosada Stadion, Mandemakers
Stadion, Kras Stadion, Finnair Stadium, Home Depot Center, Fukuda Denshi
Arena) the row is generic, "\<club\> Stadium" with the club's real name
("Bolton Wanderers Stadium"; Nexxus's choice, 2026-10-31). Names that
belong to the club or its owner rather than a sponsor stay (Madejski
Stadium, BayArena, Volkswagen Arena, Philips Stadion, MSV-Arena,
Wacker-Arena). Letters cp850 lacks lose their accent (Bezigrad, Andruv
stadion). The first build had rows for 382 clubs only; the other 75, mostly
small and far-away clubs, got theirs on 2026-10-31. The game's names are
at most 30 characters ("Athletic Club de Bilbao Stadio"), and so are the
rows; `info` lists any longer. The rows are suggestions for Nexxus to
check.

**`--mod own-stadium`** (group `names`): your club's stadium is named
after you, "\<your name\> Stadium", where the game used your city (Nexxus's
request, 2026-10-30). **Confirmed:** `Msg::VarBuf_MakeMyStadium`
(`0x11eaf8`) builds the name into variable slot 9, which message 11001
of category 10 (team 1, "USE Stadium") shows, as `snprintf("%s %s")` of
slot 3 and the word "Stadium" (`GetString` type `0x28`, message `0x52`,
in each language: Stade, Stadion, Stadio, Estadio). Slot 3 holds the
city (Nexxus's report: the stadium defaults to "\<City\> Stadium"); slot 0
holds the name typed at the start (`SetOwnerName_Keyboard`, the
`{var:1:7}` of the messages). The switch changes the slot,
`addiu $a0, $zero, 3` → `0` at `0x11eafc` (`24040003` → `24040000`).
The buffer is 33 bytes, so an 18-character name and " Estadio" fit.
The rival's stadium (`VarBuf_MakeRivalStadium`, slot 10) is built the
same way from the rival club's name and is left alone.

A new career builds the stadium name before you type your own, so it
came out as "  Stadium" (Nexxus's report, 2026-10-31; over PINE slot 0 held
the name and slot 9 "  Stadium"). A load rebuilds it from the saved
slot 0 (`SAVEPRG.REL 0x32f24`, after restoring slots 0 and 1), but a new
career doesn't, so the switch also ends `SetOwnerName_Keyboard`
(`0x11ec58`) with a jump to `VarBuf_MakeMyStadium`: its `jr $ra` at
`0x11ec74` (`03e00008`) becomes `j 0x11eaf8` (`08047abe`), with `$ra`
already restored and the frame popped in the delay slot (Japanese
build: `0x11e6f4`, jumping to `0x11e580`). **Tested in PCSX2**
(Nexxus's report, 2026-10-31, `LMAST-test-season4.iso`): a new career
shows "\<your name\> Stadium" straight away, and so does a loaded one.

Letters the European text's encoding (cp850) has no code for lose their
accent ("Zeljeznicar", "Besiktas"), as the game's own names do. A
competition's real name also replaces its game name in the English
messages that mention it (26: the tournament rules, the news, the
advisor's lines), matched in any case and outside `{tags}`; a qualifying
round's mention takes its competition's name ("we'll qualify for the
Champions League"). The other languages' 75 mentions are edited by hand,
in `SRC/realnames_phrases.csv`: their game names are often plain phrases
("monter en première division"), and a proper name in their place needs
its article and gender changed ("nel campionato italiano B" → "in Serie
B"), which a swap can't do. Each row is one phrase of one message and
its replacement, written against the game's text. In a build,
`retail-text` and the third tier rewrite point 2 of the Game Over
conditions first, so a row whose phrase isn't there is skipped, and the
Netherlands' French conditions (487:1205, which the retail text calls
the Spanish second division) have a row for each wording, both giving
the Eerste Divisie; `info` marks a message that none of its rows
matches in the game's own text. 78 messages in the other languages are
edited this way: 63 get real names, and 15 keep the game's wording (an
empty replacement). Those 15 hold "première division" or "erste Liga"
where any nation's top flight is meant, the World Club Championship's
own name, the German "Europameisterschaft" and "Weltmeisterschaft", and
two European-cup wins that may be any cup (German 35557:0
"Europapokalsieg", Spanish 832:378 "Copa Europea").

The league rules' "European League Rank/position" (30001:100 to 127) is
the nation's place in the European ranking (563:1009: "country X is
ranked Nth in Europe… we'll qualify… if we're in the top 4"), not the
Champions League, so the hand edits name it "UEFA Rank" in English
before the automatic swap runs, and "ranking UEFA", "clasificación
UEFA" in Italian and Spanish. The Italian "prima divisione olandese"
(487:5) is the Eerste Divisie, the Dutch second tier, not the
Eredivisie. Club names in other messages are left, since many are city
names.

Every file still fits its slot in `MES.PAC`, which keeps its size; the
name lists grow by about 550 bytes in each language, so their
`STATIONMES` copies grow. The switch brings `MES.PAC` as a whole file
and needs `--copies` (and `--dat`), like `third-tier`, whose text it
follows: the tier's added sentences name the tiers' leagues, which then
read "League One" and so on. PAL only.

**Checked on `LMAST-test-names.iso`** (LMASTER full with
`skip-tutorial`, built 2026-10-30), read back from the image: Arsenal,
Manchester City and MUN in `MES.PAC`, the Champions League in each
language, "Arsenal" and "Stella Rossa" in the English and Italian
`STATIONMES` copies the game loads, and "League One" in the third tier's
rules. **Tested in PCSX2** (Nexxus's report, 2026-10-30): the names showed
as intended apart from two swapped pairs, since corrected (below).
The career started in England although the club was made in Germany,
because the disc was built without `--skip-nation germany`; that is
the test switch, not the names. On the rebuilt disc (with
`--skip-nation germany`) the names, the stadium names and the new grounds
work (Nexxus's report, 2026-10-30).

The official club names, the UEFA and FIFA competition names, the
"UEFA Ranking" label and the stadium names of every club were then
**tested in PCSX2** on `LMAST-test-season3.iso` (Nexxus's report,
2026-10-31, a German career loaded from the memory card): Arsenal FC,
Bayern Munich, Juventus FC, FC Barcelona, Real Madrid CF and SK Rapid
Wien read in full; the UEFA Champions League, UEFA Intertoto Cup, UEFA
EURO and FIFA World Cup show; Standings has "UEFA Ranking" with "Here
are the UEFA rankings."; and a club with no stadium row, as 75 had
then, showed its real name and "Stadium" ("Bolton Wanderers Stadium").
On `LMAST-test-season4.iso` (the same day) the 2005-06 nation and
national team names show, "United Arab Emirates" and "Republic of
Ireland" fit wherever team names appear, and the nation list says UAE.
The other languages aren't seen yet.

```bash
python SRC/realnames.py info DAT/MESSAGE/MES.PAC       # the names against the disc
python SRC/realnames.py import names/realnames.csv     # from the filled name table
python SRC/realnames.py apply DAT/MESSAGE/MES.PAC out.PAC
```

How the names were chosen:

**The name table (groundwork, 2026-10-30).** `python SRC/mbb.py names
DAT/MESSAGE/MES.PAC names/realnames.csv` lists the 776 names to
consider: 457 clubs (teams 3–459), 83 national teams (460–542), 72
competitions (category 9) and 164 competition stages and groups
(category 11). Each row has the game's English name and length, an
empty column for the real name with a length formula, the French,
German, Italian and Spanish names, every copy (categories 4, 100003,
100009, 100011 and the short name in 5), the stadium named after a
club (category 10, "<name> Stadium") and the other messages that
mention it. `names/` is ignored, since the file holds the game's text,
and the command won't overwrite a table that exists. What it shows:

- Every game club name already fits 18 characters (the longest is
  18). 113 competition and stage names are longer, so the limit can
  only be a guide for those.
- 80 team names differ by language: 78 national teams and two clubs
  (French "Real Madrid Cast."). Most competition names are translated
  too, so each language needs its own real name, not only the English
  one.
- Category 100003 differs from 3 in 7 names (spellings such as
  "Albinoleffe" and the typo "Motherwwell").
- 142 names appear in other messages too: "European League" in 15
  (the tournament rules among them), the nations in news and
  supporter lists. Those messages need the same rename.
- The `PRELOAD/STATIONMES<lang>.PAC` copies of categories 1 and 3–11
  have little room to grow: 1,840 free bytes for English, 644 for
  French, 1,072 for German, 232 for Italian and 1,008 for Spanish
  (`python SRC/preload.py info DAT`). Longer names past that need the
  pack rebuilt (`--copies` does it), which the Italian copy will.

LMAST Realism holds no text list of names: its logos are named by
texture hash, and its kit folders use the game's made-up names. Its
league folders (`ENG/Premier League` and so on) each hold that
league's or region's real clubs, so the table's last column, "LMAST
Realism logo shows", was read from the logos by sight (contact sheets
of each folder) and paired with the game's clubs of the same league
or region. Where a game name could fit two crests, the club's kit
colours decided (`uniform.py show`: Glasgow City wears green and
white, so it is Celtic). The English folders are the 2005/06 clubs;
the game's starting divisions are a season older (Crystal Palace,
Norwich and Southampton in the top flight), which doesn't change any
name.

**Style (Nexxus's choice, 2026-10-30): short names, like the
licensed clubs of Italy, Spain and the Netherlands** ("Juventus",
"Atlético Madrid", "PSV Eindhoven"), never shortened past the name a
club is known by ("Real Madrid", not "R. Madrid"). The table's real
name column holds a suggestion only where the game's name isn't how
the club is known (Highbury → Arsenal, Gelsenkirchen → Schalke 04,
La Boca → Boca Juniors); an empty cell keeps the game's name, and the
licensed names stay. 340 suggestions and 220 logo readings are in;
Nexxus then gave the names of ten clubs (Sheva → Beitar Jerusalem,
North Shore → Auckland City and others), and the three "Club Cups":
Coppa Italia Dilettanti, Copa Federación de España and KNVB Amateur
Cup, the amateur cups (the first two are 23 and 25 characters). Nexxus
confirmed the pairings that were in doubt (Velika as Radnik V.
Gorica, Kutaisi as Torpedo Kutaisi, Kulubu as Bursaspor). Two pairs
first went the wrong way round and were swapped after Nexxus saw
them in the game (2026-10-30): the game's Principat is FC Encamp, and
Diaconsa, whose Realism crest is FC Rangers' (1981), is FC Rangers;
Baki is Inter Baku and Baku is Qarabagh. The
World Club Championship is a made-up tournament and
keeps its name. AL-Hyde is Al-Sadd (Sadd Sports Club, Nexxus's report):
"Al-Sadd" in classic, full and max, while lite only fixes its casing to
"Al-Hyde" ([Retail text fixes](#retail-text-fixes)). That leaves Doha,
which had the Sadd crest: the
only Qatari crest left in Realism's Middle East folder is Al-Gharafa's,
which Nexxus confirmed. No cell is left in doubt. Four game names end
in a stray space ("Baku ",
"Moskva ", "Újpesti ", "Ararat "), which their real names drop. 27
suggestions, all competition or stage names, are over 18 characters,
as many of the game's own are.

**The other languages.** The table ends with "real fr", "real de",
"real it" and "real es" columns (`mbb.py names` adds them), filled
from the English suggestions: 1,350 cells. The game's own non-English
names are descriptive translations ("Coupe d'Angleterre",
"Englischer Pokal"), so the real names are mostly the same proper
names in every language: the national leagues and cups (FA Cup,
Bundesliga, Copa del Rey) stay untranslated. The UEFA and FIFA
competitions take each language's usual name ("Ligue des champions",
"UEFA-Pokal", "Coppa UEFA", "Copa de la UEFA"; the German
"Weltmeisterschaft" and "Europameisterschaft" are kept). Stage names
follow the game's own wording and order in each language ("Tour de
…", "Gruppe A", "Gruppo A …", "Final …"), and category 9 stays in
capitals in French, Italian and Spanish as the game has it. Clubs copy
the English suggestion, except where a language has its own common
form ("Étoile Rouge", "Roter Stern", "Sparta Prag", "CSKA Moscou",
"1860 München"); every club suggestion fits 18 characters in every
language.

## Stadiums

Group `stadiums` (LMASTER classic, full and max, Nexxus's request,
2026-10-30), with `real-grounds` and `sponsor-boards`, and group
`stadium-capacity` (full and max), with `special-stadium`, split out
on 2026-12-05 because a retail save may hold more Special stadium
season tickets than it allows, so it is not in classic
([`SAVE_SAFE_EDITION_PLAN.md`](SAVE_SAFE_EDITION_PLAN.md#full-only)).
These switches change how big grounds are; the names of the grounds
are in [Real names](#real-names).

**How a ground's size works (confirmed).** Two tables hold capacities:

| Table | Whose | What |
|---|---|---|
| `PLRESOURCECOMMON.PAC` table 0.7 ([`PLRESOURCECOMMON_FORMAT.md`](PLRESOURCECOMMON_FORMAT.md)) | your club's | 9 stadium types with up to three stand levels each: types 0–1 8,000 (the start), 2–5 15,000/20,000/25,000, 6 30,000/35,000/40,000, 7 50,000/55,000/60,000, 8 (the Special stadium) 110,000 at every level. Gate money and the crowd use these |
| `STADIUM_DATA.TBB` ([`INITTEAM_FORMAT.md`](INITTEAM_FORMAT.md#stadium_datatbb-stadiums)) | the 119 match stadiums | roof, level and capacity in thousands for each stadium id; a computer club's record names one id |

In a match at your ground, `PlGiTask::InitStadium` (`0x2131c0`) turns
your stadium type, league and the stand, roof and lights you have built
into a stadium id through `CONV_INFO_BUILD` (`plTeam_GetStadiumDataIndex`,
[`STADIUM_DIR.md`](STADIUM_DIR.md#conv_info_buildtbb)), and `SetMyAudience`
(`0x212d9c`) divides your crowd by that id's `STADIUM_DATA` capacity to
fill the stands. The ids your builds reach are 0–101 (each level's ids
hold that level's capacities: 0–5 8,000; 6–35 15,000–25,000; 36–65
30,000–40,000; 66–95 50,000–60,000; 96–101 110,000), so their capacities
must follow your ladder. Ids 102–118 are only used by computer clubs.
Computer clubs use 89 ids, 219 clubs on ids your builds share and 238 on
the other 17, with 14 different capacities.

**`--mod special-stadium`.** The Special stadium (type 8) holds 100,000
at each level, not 110,000 (Nexxus's choice of 90,000 or 100,000).
`plrcommon.special_stadium` writes the three capacity words of record 8
(`+0x38`, `+0x48`, `+0x58`), and ids 96–101, the match stadiums of a
level-4 ground, go from 110 to 100 thousand so a full house still fills
the stands. Computer clubs on ids 96–100 (Chelsea, Arsenal, Monaco,
Bayern, Dortmund, Leverkusen, AC Milan, Inter, Barcelona, Boca Juniors)
hold 100,000 too. The switch writes only the changed bytes, like
`facility-tiers`, which writes the same records' costs (it now does the
same): on a scratch disc with both, record 8 cost £350M and held 100,000,
and the `STATIONFILE` copy and the seven `SIMFILE` copies of
`STADIUM_DATA` matched. An editor target (Facilities, Nations &
stadiums) takes the change in its own bytes. Not yet tested in the game.

**`--mod real-grounds`.** Each computer club plays at a ground of its
real 2005-06 capacity (the game's season; Nexxus's choice, after a
first build with 2006-07 figures), rounded to 5,000 (Nexxus's choice,
closer to the retail game's few sizes than a figure to the thousand),
and clubs of one size are spread over the stadium ids of that size, so
grounds of the same size look different (Nexxus's request, 2026-10-30).
`SRC/grounds.csv` holds each club's ground and real capacity in
thousands (suggestions, from memory: lower-division and far-away
figures are approximate, which the rounding mostly absorbs; Old Trafford
68,200, the Allianz Arena 66,000 and the Olimpico 82,300 are their
2005-06 sizes). `initteam.py` does the rest:

- **Looks.** Ids 0–101 keep your ladder's capacities, and their models
  follow those sizes. The ladder's models look small for their numbers
  at the top (Nexxus's report on the first build: Chelsea, Manchester United
  and Bayern), so a ground's look follows its size, but the `ho04a` bowl
  is Camp Nou's alone, and the retail game's own away grounds (`aw01a`,
  `aw03a`) are used again, so more clubs have a ground of their own
  (Nexxus's choices, 2026-10-31):

| Band | Look | Ids |
|---|---|---|
| 8,000–35,000 | the ladder's models (`ho00`–`ho02a`) | the ladder's, 6–18 a band |
| 20,000, 25,000, 30,000 | `aw01a`, their own look | 103, 105, 107 |
| 40,000, under 40,000 real | the ladder's `ho02a` | the ladder's 40,000 ids |
| 40,000, 45,000 | `ho03a` with roof (and lights at 45,000) | 102, 104 and 106 |
| 40,000, 45,000, 50,000 | `aw03a`, their own look (the rival's model) | 112, 113, 115 |
| 50,000–60,000 | `ho03a` | the ladder's 66–95 |
| 65,000–90,000 | the `aw04b` bowl | 108 (65), 109 and 116 (70), 110 (75), 111 (80), 117 (85), 118 (90) |
| 100,000 | the `ho04a` bowl | the Special stadium's 96–101 |

  The club-only ids 102–118 take the look of a ground (its
  `BUILD_STADIUM` row: model, parts, crowd set, but not its advert
  boards, which stay the id's own; `stadium.copy_rows`), its roof and
  the level of its model: 102 row 69 (`ho03a`, roof), 104 and 106 rows
  75 and 85 (roof and lights), 108, 110 and 117 row 116 and 109 and 111
  row 118 (`aw04b`); 103, 105, 107, 112, 113, 115, 116 and 118 keep
  their own. A look is copied only from a row the switch leaves alone,
  so applying it twice changes nothing. `GetCapacityFromID` adds 500
  seats to 103, 105 and 107. Stadium 114 is the rival's ground in every
  league (`TEAM_INIT_DATA` table 7,
  [`TEAMINIT_FORMAT.md`](TEAMINIT_FORMAT.md#the-rival-club-tables-6-7-and-8)):
  it keeps its look, boards and 42,000, and no other club is put on it,
  so the rival's ground stays its own (Nexxus's request); other
  grounds may use its `aw03a` model (Nexxus's choice).
- **Clubs.** As many grounds as possible, each close to its real size
  (Nexxus's request): a ground may take any band within 3,000 of its
  real capacity, or its nearest band (the bigger on a tie) if none is;
  under 12,500 the 8,000 grounds. The ladder's own 40,000 grounds, with
  the smaller `ho02a` look, only go to grounds really under 40,000
  (Highbury, 38,400). Each ground takes the least-used of its choices,
  nearer bands first on a tie, the grounds with the fewest choices first;
  clubs naming the same ground (AC Milan and Inter, Lazio and Roma,
  Juventus and Torino, Bayern and 1860) share one. 90,000 (Azadi;
  Maracanã's 88,000) goes to 85,000, since no id is left for
  90,000–95,000. Camp Nou alone goes on the Special stadium's ids
  96–101, the only club on the `ho04a` bowl: at 100,000 with
  `special-stadium` (full and max), at the retail 110,000 without it
  (classic). Until 2026-12-05 `real-grounds` turned `special-stadium`
  on; it no longer does, so classic can have the grounds without it.
- **Result.** The clubs use 96 of the 118 ids (89 in retail; the
  rival's 114 apart). By model: `ho04a` 1 club, `aw04b` 27, `aw03a` 10,
  `aw01a` 16, `ho03a` 50 and the smaller ladder models the rest. The
  mean distance from the real capacity, over the clubs above 12,500, is
  1,200 seats, the largest 3,000.

The club records (`PLRESOURCESIM.PAC` entry 3, `+0x06`) and `STADIUM_DATA`
go in with their PRELOAD copies, and `BUILD_STADIUM.TBB` (no copies), only
the changed bytes, next to `overseas-bases` and `special-stadium`, which
write the same files. A
`PLRESOURCESIM.PAC` or `STADIUM_DATA.TBB` from the editor takes the change
in its own bytes (target hooks, as for `special-stadium`); where its own
edit replaced what the switch expects, the editor's value stays. A
`BUILD_STADIUM.TBB` from the editor's Stadiums tab takes the looks row by
row: rows whose look the editor changed keep it
([`STADIUM_DIR.md`](STADIUM_DIR.md#editing)).
**Tested in PCSX2** (Nexxus's report, 2026-10-30, the first build): the new
grounds work; the biggest looked too small. With the looks by size above,
on `LMAST-test-stadiums.iso` (2026-10-30): "Stadiums are good" (Nexxus's
report). With the looks of 2026-10-31 above, on `LMAST-test-season3.iso`
(Nexxus's report, 2026-10-31): only Camp Nou uses the `ho04a` bowl, San
Siro, the Bernabéu and the Westfalenstadion use the `aw04b` bowl, some
smaller clubs play at the retail away grounds, and the rival's ground
is still its own.

**`--mod sponsor-boards`.** Every stadium's 12 advert boards are drawn
afresh from the sponsor logos 1 to 200 (Nexxus's request, 2026-10-30: more
variety of sponsors at the grounds). A computer club's ground shows the
boards of its `BUILD_STADIUM` row, bytes 116–127 (`InitStadium` clears
the match's own 12 at `0x2136a8`); value *v* is logo *v* − 1 of
`SPONSOR_TEXTURE_M`, 1–205 ([Adverts](STADIUM_DIR.md#adverts)). The
retail rows use 119 of them, 12 different ones a row. The switch draws each
row's boards afresh, a draw per stadium from the
[LMASTER seed](#the-lmaster-seed) (`stadium.sponsor_boards`), so every
build is the same. How many
different sponsors a ground shows grows with its size (Nexxus's
request, 2026-10-31): 3 up to 8,000, then one more for each step of
15,000, 20,000, 25,000 ... 50,000, and all 12 boards different from
55,000 (`sponsor_count`, sizes as `real-grounds` gives them); each
drawn sponsor is on at least one board and the rest repeat them. The
rival's ground (114) keeps its own boards.

**By sponsor tier** (Nexxus's idea, 2026-12-05): the bigger the ground,
the bigger its sponsors. Value *v* is sponsor *v*'s logo (**confirmed**:
the logo packs' entry is sponsor id − 1, `0x105db4`, and `ADT_TEXCMN`
entries 7–211 are copies of `SPONSOR_TEXTURE_M`'s 0–204,
[`0SYSTEM_DIR.md`](0SYSTEM_DIR.md#sponsors-sponsor_texture-_m-_s);
**empirical**: the logos of sponsors 4 and 170 show their companies). So
the switch sorts the 205 values by their sponsor record's main-sponsor
fee (`SIMPRG.REL 0x23d978`, `+0x14`), and each ground draws from a
window of 52 of them, about a quarter. The 118 grounds are ranked by
size, then id, and the window slides with the rank from the top fees
(the biggest ground) to the bottom ones (the smallest), so grounds of
one size get overlapping windows, not one shared slice. Values 201 to
205 are five BIG-BANG group logos (Konzern, Computer, Mobile, Motors,
Beer), the rival's own companies, which the sponsors' code never offers
and no retail row uses. The rival stays as it is (Nexxus's rule,
2026-12-05), so the switch never draws them: it sorts only 1 to 200.
(The switch drew them on 27 grounds until 2026-12-05.)
**Empirical** (`python SRC/stadium.py boards DAT`, the same on the
Japanese release): a 100,000 ground draws from sponsors of £6.6 million
to £45 million, a 40,000 one from about £3.3 million to £5.6 million, and
an 8,000 one from £0.5 million to £1.7 million; 182 of the 200 logos
appear.
The adidas board every ground shows (Nexxus's LMAST Realism makes it
Nexxus Drako Multimedia) isn't one of the 12: it is
`ADT_TEXCMN` entry 212, which no row names (they use 1–200); the match
request's `+0x10` moves a row's boards up one and puts it first
(`0x1cd618`). `InitStadium` sets `+0x10` at every computer club's home
game except in Spain ([the request in a
match](STADIUM_DIR.md#the-request-in-a-match)), so it stays on those
grounds (Nexxus's request), and the
switch's draws never pick it (value 206; *v* − 1 is clamped to 205, so
any value from 206 on would be adidas too). It writes only those bytes,
so it sits beside `real-grounds`. An edited `BUILD_STADIUM.TBB` keeps
the boards of the rows the editor changed and takes the draws in the
rest ([`STADIUM_DIR.md`](STADIUM_DIR.md#editing)). Clubs that share a
stadium id still share its boards; boards of each club's own would need
code in the match set-up.
**Tested in PCSX2** with the grounds (Nexxus's report, 2026-10-30), and
with the counts by size on `LMAST-test-season4.iso` (Nexxus's report,
2026-10-31): small grounds repeat a few sponsors (3 at the smallest), big
grounds show 12 different ones, and the rival's boards are unchanged.
The tiers are **tested in PCSX2** (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14): big grounds show big
companies and small grounds small ones, and the rival's BIG-BANG boards
show only at its own ground.

```bash
python SRC/plrcommon.py show DAT/PARAM 0.7          # your stadium types
python SRC/initteam.py stadiums DAT/PARAM           # the 119 match stadiums
python SRC/stadium.py info DAT/STADIUM DAT/PARAM    # CONV_INFO_BUILD's ids by level
python SRC/stadium.py boards DAT                    # sponsor-boards' window and boards per ground
```

## LMAST Realism on the disc

`--mod realism` (group `graphics`, LMASTER classic, full and max; Nexxus's choice,
2026-11-07) puts the logos and match pictures of
[LMAST Realism](https://github.com/NexxusDrakoMultimedia/LMAST-Realism),
Nexxus's own PCSX2 texture pack, onto the disc, so they show without
PCSX2's texture replacement. It is one switch, in classic, full and max and not
lite, because it is an improvement and no fix.

```bash
python SRC/patch_disc.py patch <retail iso> out.iso --mod realism --realism <LMAST-Realism>/textures/SLES-54151/replacements --copies --dat DAT
```

The pack's files are not in this repository. Without `--realism` the
switch looks for a clone beside it, `../LMAST-Realism` (Nexxus's
suggestion, 2026-11-07), and `--realism` picks another folder: the
pack's repository, its `textures` folder or the `replacements` folder
itself. The editor's Build disc window has a box for it, filled in with
the clone when it is there and changeable. A group or edition that holds
the switch, such as `lmaster-full`, leaves it out when there is no pack
and says so; naming `--mod realism` without one is an error. The pack is
read as it stands each time, so a new commit of it only needs a new
build. The Japanese release has it too (ported 2026-11-21, with `--dat DAT_JP`;
13 files, 1,019 textures since 2026-11-22, see [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md#patching-a-japanese-disc);
not yet seen in the game). On PAL it writes eight
whole packs (`0SYSTEM/EMBLEM_TEXTURE.PAC`, `FLAG_TEXTURE.PAC`,
`MATCH_TEXTURE.PAC`, `MINIEMBLEM_TEXTURE.PAC`, `MINIMATCH_TEXTURE.PAC`,
`SPONSOR_TEXTURE_M.PAC`, `STADIUM/ADT_TEXCMN.PAC` and, since 2026-11-22,
`ACROBATA/ACROBATAPACKFILE.PAC`, whose ten `EV_TYPE_ENDING_UK1ST_*` scenes
hold four of the pack's pictures: same size, only texture bytes change), and `--copies`
carries them to the `PRELOAD` copies. The work is `texmap.py apply`
([`TEXMAP.md`](TEXMAP.md#putting-the-pack-on-the-disc-apply)):

- the pack's pictures whose texture and palette match a disc texture
  exactly (799 textures) go into their packs with `svr.py`'s writer;
- the **original crests of the licensed Italian, Spanish and Dutch
  clubs** that the pack doesn't replace get a transparent border of 2
  pixels (the picture is scaled down by 4), as Realism's logos have
  (Nexxus's request and choice, 2026-11-07; the mini-crest sheets
  already had it);
- the **kits stay Realism-only** (Nexxus, 2026-11-07, confirmed 2026-11-22
  when the idea of putting them on the disc as licensed kits was dropped:
  it is pure LMASTER work and not worth doing; Realism's kit textures also
  replace the game's own in PCSX2 whatever the club, a player-created one
  included, and Nexxus is winding LMAST Realism down): a kit part has up
  to 38 palettes in the pack and the disc keeps one, so they are not put
  on the disc.

Built, and the files checked: a disc built with the switch equals one
built from `texmap.py apply`'s files with `--copies`. **Tested in PCSX2**
(Nexxus's report, 2026-11-07, `LMAST-test-realism.iso`): the disc shows the
pack's pictures and works; the mini logos first came out half transparent
and were fixed ([`TEXMAP.md`](TEXMAP.md#putting-the-pack-on-the-disc-apply)).
The
pictures in CSP packs go in too (`csp.py replace`: 7 pictures, 16 packs, the
`Fixes` and `Leagues` folders; built 2026-11-13). Seen in the game
(Nexxus's report, 2026-11-19): the `Fixes` pictures work, the NDM advert board shows, and the league
pictures show, the CSP ones included, and they work on a whole season
of LMASTER max (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05). Nexxus's scope
(2026-11-12): the pack's `Fixes` and `Leagues` folders are put on the
disc, `Intro` waits for LMASTER's own intros, and `Rival` stays out (an
upscale made from mipmaps, largely incompatible). `Adboards`, the NDM
board over adidas, went on the disc until 2026-12-05 and is left out
since (Nexxus's choice), so adidas shows its retail board and the NDM
logo gets a board of its own at your ground through
[`nexxus-sponsors`](#nexxus-sponsors). The retail adidas board shows at
the grounds (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14).

## Modern font

`--mod modern-font` (group `graphics`, LMASTER classic, full and max, not lite:
it changes the look and fixes nothing) draws the game's main text in
Roboto Condensed (Nexxus's idea, 2026-11-13). The European languages
draw all their text from one picture, `FONT_20_A`, through 214 glyph
records in the executable ([`FONT_FORMAT.md`](FONT_FORMAT.md)); the
switch draws the face into a new picture and rewrites the records to
match, so the game's own layout code measures the new letters. It is one
switch because the picture and the records only work together.

```bash
python SRC/patch_disc.py patch <retail iso> out.iso --mod modern-font --font "RobotoCondensed[wght].ttf"
```

- **The face's file is not in this repository.** `--font` names it;
  without it the switch looks for `RobotoCondensed[wght].ttf` in a
  LMASTER Mod clone's `fonts` folder beside this repository, then in the
  system's fonts (`C:/Windows/Fonts`, the user's `Microsoft/Windows/Fonts`,
  `/usr/share/fonts/truetype/roboto` and
  `/usr/share/fonts/truetype/google-fonts`). An edition or group that
  holds the switch leaves it out when there is no file and says so;
  naming `--mod modern-font` without one is an error. The editor's
  Build disc window has a **Font file** box, filled in when the face is
  found; it passes the box as `--font` when modern-font or
  modern-badges is ticked. The
  face's own file says "Licensed under the Apache License, Version 2.0"
  (version 3.008); only drawn pictures, not the file, go into a disc.
- **On the Japanese release** (2026-12-11; Nexxus's choices of
  2026-12-10) the text of language 0 comes from other fonts:
  `FONT_ASCII` and `FONT_KANJI`, fixed cells with no records and no
  per-glyph widths
  ([`FONT_FORMAT.md`](FONT_FORMAT.md#the-japanese-builds-fonts-language-0)).
  The switch redraws every cell of both pictures in place; in the
  executable it changes only the bold drawing (below). Roboto Condensed has no Japanese glyphs (no
  hiragana, katakana, kanji or full-width forms, checked 2026-12-10 by
  drawing them with Pillow), so Latin, Greek and Cyrillic letters are
  drawn in Roboto Condensed and everything else in Noto Sans JP
  (`NotoSansJP[wght].ttf`, weight 450, the SIL Open Font Licence).
  `--font-jp <file>` names that file; without it the switch looks in
  the same places as for Roboto Condensed (and
  `/usr/share/fonts/opentype/noto`). An edition leaves the switch out on
  the Japanese release with a note when there is no file; naming
  `--mod modern-font` without one is an error there.
  - **How the faces are fitted** (`fontmod.py build_jp`): every retail
    cell inks only rows 1 to 24 and the columns inside its edge
    columns, so the cells keep that one-pixel blank ring (the same
    bilinear margin as on PAL, below). Noto Sans JP is placed by its
    own em box: the median ink box of a sample of kanji goes on the
    retail kanji's (columns 1 to 19, rows 1 to 25), and the half-width
    katakana's on columns 1 to 10 at the same height; a glyph that
    still overflows the ring is shrunk. A Latin letter is drawn at the
    PAL size and baseline and centred in its cell (a full-width one is
    its ASCII letter centred in 20 pixels). A voiced half-width
    katakana is one cell: its letter at 80% of its width and the mark
    small in the top right corner, as the retail cells draw them.
    `FONT_ASCII` takes the picture's 16 alpha levels; `FONT_KANJI` is
    quantised to four levels per plane, and each pair of levels is
    written as the index the picture's palette and the B palette give
    it.
  - **Cells drawn as other characters:** the dakuten cells `0x814a` and
    `0x814b` hold the euro and pound signs in the retail art (as do
    half-width cells 156 and 157), and the three cells `0x87a0` to
    `0x87a2` (not valid cp932) hold ∵ ∩ ∪; they get those signs. Three
    cells keep the game's art: `0x8192` (a pound sign drawn white on a
    block) and `0x81e0` and `0x8790` (≒, which Noto Sans JP lacks).
    Plane B's 76 cells past its table stay as they are.
  - **What it writes:** `0SYSTEM/FONT_ASCII.SVR` and
    `0SYSTEM/FONT_KANJI.SVR`, the same size, palette and layout; 3,658
    cells (208 in Roboto Condensed, 3,445 in Noto Sans JP, 3 kept, 2
    blank). `fontmod.py info` on the Japanese executable writes both
    pictures to a scratch folder, reads them back through `font.py`'s
    checks of the 2-byte fonts (every table cell inked, no ink outside
    the grid), compares every pixel, and counts the cells with ink in
    their ring (none). Built on the Redump image with
    `--mod modern-font`: 2 writes, the table of contents untouched. Not
    yet seen in the game ([`TESTING.md`](../TESTING.md)).
- **What it writes:** `0SYSTEM/FONT_20_A.SVR` (the same size and palette,
  new pixels) and the glyph records of font 0 at `SLES_541.51 0x563990`
  (2,168 of their 4,280 bytes change). The two 8x8 pixel fonts stay.
- **How the face is fitted** (`fontmod.py`): size 24 pixels, weight 450,
  baseline at row 21 of the font's 26 rows, drawn four times too large
  and reduced in white, with the 16 alpha levels of the picture's own
  palette. A glyph's width is the face's advance rounded to whole pixels.
  Summed over every message of each language, the text comes out 0.996
  to 1.005 times as wide as the original face's (size 22 gave 0.94, size 26
  1.08), so strings that fit before still fit. Accented capitals keep their
  letter at full height and only the mark is pressed into the rows above
  it (a whole-glyph squeeze turned acute and caron marks into dots), and
  the long descenders of `g j p q y ( ) @` are pressed into 3 rows (ink
  stays in rows 2 to 23, see the next point). The pad
  buttons and the euro sign with a small s keep the game's own art, and the 17
  empty records all point at one blank cell. 192 glyphs are drawn, 5 kept,
  17 blank; the picture uses 251 of its 256 rows and nothing is off its
  edge. `fontmod.py info` reads the result back through `font.py`'s checks
  (214 records on whole pixels, advance = width, 214 as tall as the font,
  no ink outside a rectangle) and compares every pixel with the glyph that
  was drawn.
- **The blank margin around every rectangle:** the text is drawn scaled
  (20/26), and the specks of the first build fit a bilinear filter that
  reads the texel just outside a glyph's rectangle (**empirical**). If
  that texel carries a neighbour's
  ink, it shows as stray pixels (dots above the "I" of Italy, a clipped
  "s" in Netherlands). The game's own picture keeps that ring blank (4 of
  214 rectangles have ink just outside it); the first build of this face
  did not (up to 93 of 214 per side). Now the ink stays in rows 2 to 23 of
  each rectangle, so the rows where two rectangle rows overlap are blank
  on both sides, neighbours in a row sit side by side only where one of
  the two facing edge columns is blank (otherwise one blank column is
  left between them), and `fontmod.py info` reports any rectangle with ink
  in its ring (it reports none).
- **Bold text** (face 1: the newspaper headlines, and layout text with
  flag `0x10`) is no font of its own: `sbFontPuts` (`0x312898`) sends it
  to `0x3115d8`, which draws each glyph n + 1 times, from 2n units right
  of the pen back to it in steps of 2, with n = 1 from
  `sbFontSetFaceDetailDefault` (`0x312de8`) (**confirmed**; n = 1 read
  in a save state, Nexxus's, 2026-12-13). The retail strokes fill the
  2-unit gap. Roboto Condensed's do not, so the headlines looked doubled
  and a "!" or "." showed twice (Nexxus's report, 2026-12-13,
  screenshots of "Second division promotion decided!" and "SV Berlin to
  join second division."). The switch now draws 3 copies 1 unit
  apart (n = 2), the same span filled: 3 words, `0x311610` (`add.s` to `nop`:
  start n units right), `0x311674` (step 1.0) and `0x312df0` (n = 2).
  The width code doesn't read the face, so measured widths don't
  change. On the Japanese release the same 3 words are written
  (`SLPM_663.16 0x30ea30`, `0x30ea94`, `0x310210`). Not yet seen in the
  game ([`TESTING.md`](../TESTING.md)).
- **Tested in PCSX2** (Nexxus's report, 2026-11-13,
  `LMAST-test-font.iso`): the game boots and the new face shows. The
  video-mode menu, the pre-match screen (menu, league name, club names,
  the pound counter) and the Select Hometown screen (a list of counties,
  the two-line description under it, the button legends) read cleanly and
  fit. Not looked at yet: the longest names in the lists, the news and
  match screens and the pad icons ([`TESTING.md`](../TESTING.md)).
  Nexxus's report, 2026-11-14 (same disc, screenshots of the Select
  Hometown lists and the owner-name keyboard): the font has some stray
  pixels. In the screenshots they are specks beside letters (above the "I"
  of Italy, after the "n" of Spain, a clipped "s" in Netherlands, flecks
  around the accents on the keyboard). Every one sits where a neighbouring
  glyph's ink lies just outside a rectangle, so the cause is the missing
  margin above (**empirical**; the game's sampler is not read from the
  code). Fixed the same day: `fontmod.py preview` (glyphs sampled from
  the whole picture) shows the specks of the old layout and none in the
  new one, and on the rebuilt disc (`LMAST-test-font2.iso`) the stray
  pixels are gone (Nexxus's report, 2026-11-14). On a whole season of
  LMASTER max (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05), the font works throughout.

## Modern badges

`--mod modern-badges` (group `graphics`, LMASTER classic, full and max,
not lite: it changes the look and fixes nothing; both releases) redraws
the badges and the shirt-number digits of the icon sheet in Roboto
Condensed, the face of
modern-font, and shows a player's main position in detail on his
detail page (Nexxus's idea and choices, 2026-12-06). The sheet, its
cells and how the game picks a badge are in
[`ICON_SHEET.md`](ICON_SHEET.md).

```bash
python SRC/patch_disc.py patch <retail iso> out.iso --mod modern-badges --font "RobotoCondensed[wght].ttf" --copies --dat DAT
```

- **The letters** (`posbadges.py`): the 19 position badges, the six
  staff badges, the captain badge (CPT, CAP or KPT) and the five
  set-piece badges, each language slot with its own letters, in Roboto
  Condensed ExtraBold. Bars, frames, the palette and every other icon
  stay; the one-pixel retail leftovers beside a redrawn tile are cleaned
  (Nexxus's choice, 2026-12-06). English (slot 1) takes slot 6's
  redrawn sheet whole, as Nexxus preferred slot 6's drawing (Nexxus's
  choice, 2026-12-06). On the Japanese release all seven sheets are the
  Japanese one, each redrawn with the Japanese labels (SB, OM, CAP).
- **The shirt numbers** (Nexxus's choice, 2026-12-06: "Make the numbers
  Roboto as well if you can, being strict about width"): the 20 digits
  the number badge draws (the one-digit row and the two-digit row) in
  Roboto Condensed at weights 700 and 600, each strictly inside its
  retail digit: the same rows, baseline and figure height, ink no wider
  than the retail digit's and within its columns, one squeeze a row,
  and each digit centred on its own in its cell (a lone 4 sat right of
  centre with the font's own spacing; Nexxus's report, 2026-12-10).
  The cells keep their background and the navy ink's opacity ramp
  ([`ICON_SHEET.md`](ICON_SHEET.md#the-number-badge)). **Tested in
  PCSX2** on `LMAST-test-intro.iso` (Nexxus's report and screenshots,
  2026-12-10): the tactics screen's one- and two-digit numbers, with
  the lone 4 centred.
- **The forward stays FW.** A forward's detail page shows the FW
  badge, and the grey blank cell under GK stays as it is. The game's
  text calls the position FW throughout (Nexxus's choice, 2026-12-10;
  until then the switch drew a striker badge, ST, BU, PU or AR, in
  the blank cell).
- **The detail page** draws the badge as icon type 3 instead of type 1,
  filled by a 25-word routine at `0xebc80` (`CAVE + 0xBC80`, in place
  of `ConvertPositionType0`). From the player's three database positions
  (`PlPinfo +0x1b4`, `+0x1b8`, `+0x1bc`, Nexxus's choice: the main
  position, not the current role at `+4`):

  | Main position | Badge | Players (PAL) | Players (Japanese) |
  |---|---|---|---|
  | GK | GK | 2,465 | 2,447 |
  | LSB or RSB alone | LSB, RSB | 1,400, 1,406 | 1,444, 1,433 |
  | LSB or RSB with the other side in the second or third | FB | 681 | 675 |
  | CB | CB | 4,728 | 4,526 |
  | LWB or RWB alone, both sides | LWB, RWB, WB | 795, 781, 50 | 784, 769, 50 |
  | DM | DM | 4,399 | 4,418 |
  | LSM or RSM alone, both sides | LSM, RSM, SM | 1,290, 1,274, 544 | 1,319, 1,305, 542 |
  | AM | AM | 1,957 | 1,990 |
  | LWG or RWG alone, both sides | LWG, RWG, WG | 658, 670, 483 | 669, 668, 480 |
  | FW | FW | 4,369 | 4,431 |

  **Tested in PCSX2** on `LMAST-test-intro.iso` (Nexxus's report and
  screenshot, 2026-12-10): a forward's detail page (H. Rasheed, Union
  Berlin) shows FW.
  | none (13) or out of range | GK, as retail | 0 | 0 |

  Only the detail page changes which badge it draws. Every other
  screen draws the same badge as before, in the new letters (which
  screens draw types 2 and 3 is in
  [`ICON_SHEET.md`](ICON_SHEET.md#still-unknown)).
- **What it writes:** the seven `CSE/GP_ICON<n>.CSP` packs (entry 1,
  the same length) and, with `--copies`, their copies in
  `PRELOAD/SIMLOCALMEM<n>.PAC` and `PRELOAD/TACTICSMATCHLARGE<n>.PAC`;
  the routine in the code segment ([below](#the-code-segment)); two
  words of the executable:

  | PAL | Japanese | Retail | New |
  |---|---|---|---|
  | `0x28285c` | `0x28255c` | `24050001` (type 1) | `24050003` (type 3) |
  | `0x286a04` | `0x2866e4` | `jal ConvertPositionType0` | `0c03af20` (`jal 0xebc80`) |

  The routine reads `Apos2Side` and `Apos2Epos` at the build's own
  addresses (`gamever.py`), is a leaf, writes only the badge's index and
  changes only `v0`, `v1` and `a2`, which are free at the call.
- **The face's file** is the one modern-font uses (`--font`, or found
  as [Modern font](#modern-font) says); without it an edition leaves
  the switch out and naming `--mod modern-badges` is an error. The
  editor's Build disc window passes its Font file box when modern-font
  or modern-badges is ticked. `--font` itself still adds modern-font,
  so a build with `--font` and modern-badges alone also has modern-font
  (on the Japanese release only with the Japanese face as well).
- **Checked:** `posbadges.py info` over both releases' 14 packs (no
  pixel outside the redrawn cells, the same palette and lengths, every
  new digit inside its retail digit's ink box), `posbadges.py selftest`
  (the digit cells against the build's UV table; the routine's words
  emulated over all 6,859 position triples, 0 differences from the
  table above; both releases), and the packs, copies and words read
  back from built discs (`LMAST-test-max3.iso`, 2026-12-08). **Not
  tested in PCSX2 yet** ([`TESTING.md`](../TESTING.md)).

## Wide money

`--mod wide-money` (group `graphics`, LMASTER classic, full and max, not lite:
it changes the look and fixes nothing) shows up to 12 digits of euros
and pounds, as the game already does for yen (Nexxus's request,
2026-12-04). The retail game clamps the euro and pound amount it shows
at 9,999,999,999, so a club richer than that keeps showing
£9,999,999,999, and the header's counter has 10 places of grey zeros
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far), "How money is
shown"). The money itself is never clamped.

```bash
python SRC/patch_disc.py patch <retail iso> out.iso --mod wide-money
```

- **The clamp** (**confirmed**, `wpMoney_GetStringMoney`): the euro and
  pound branch (`bnez $v0` at `0x29caf8`) jumps to the yen clamp at
  `0x29cb08` instead of its own at `0x29cb5c`. The yen clamp doesn't
  depend on the currency, so euros and pounds then stop at
  ±999,999,999,999. Their digits already go into a 12-digit template.
  One word changes (`14400018` → `14400003`). This clamp feeds every
  screen that shows an amount, so every one can now show 11 or 12
  digits.
- **The header** (**confirmed**, `WP::CTopBar::DrawMoney`): its grey
  zeros are loaded from `0,000,000,000` (`0x559108`) by the pair `lui
  $a1, 0x56` (`0x2ad23c` and `0x2ad25c`, the two ways to `0x2ad260`) and
  `addiu $a1, $a1, -0x6ef8` (`0x2ad260`). They load the game's own
  `000,000,000,000` (`0x39f440`) instead: `lui $a1, 0x3a` and `addiu
  $a1, $a1, -0xbc0`. Three words change.
- **The Japanese release:** the switch finds the clamp's branch by its
  words (`slti $v0, $s0, 3`, `bnez $v0`, `addiu $v0, $zero, 3`, with
  the 12-digit bound 3 words on; the same run also appears twice in the
  maths library's `atan2`, which the bound rules out) and changes it at
  SLPM `0x29bc18` (`1440000f` → `14400003`). Its header already loads a
  12-digit template, so it writes nothing there and says so.
- **Tested in PCSX2** (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05, a screenshot of the
  Club House with the money set to £123,456,789,012 on
  `LMAST-test-wide-money.iso`): the header shows `£123,456,789,012`
  whole, with no grey zeros left and nothing over the date. The
  finances, transfer and sponsor screens work too (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14).

## Title banner

`--mod title-banner` (group `title-screen`, in every edition, Nexxus's
request, 2026-11-13) puts a banner on the title screen that names the
LMASTER Mod, its version and its edition: a navy box with a gold edge and
cut corners (the logo is a hexagon), "LMASTER MOD" in gold over, say,
"v0.5.0 FULL". It replaces the label "LMAST Realism Mod Version 2.0" that
the Realism pack's title picture carries, at the same place (x 12 to 140,
y 49 to 112 of the 512x512 picture), so each release can name itself with
no one redrawing a picture. The banner is 140x66 pixels at (8, 44).

```bash
python SRC/patch_disc.py patch <retail iso> out.iso --mod lmaster-full --font "RobotoCondensed[wght].ttf" --version 0.5.0 --copies --dat DAT
```

- **The title picture** is the texture `sc_titlebg<n>_01` (512x512, 8 bits,
  a 256-colour palette whose every index is used) in `CSE/SC_TITLEBG1.CSP`
  to `SC_TITLEBG6.CSP`, entry 2, the same picture in the six languages
  (`texmap.py match` on the Realism pack's `Intro` folder, 2026-11-13).
  The packs are in no `PRELOAD` pack. The banner is drawn with the colours the
  picture has (each pixel takes the nearest palette entry; every other
  pixel keeps its index, so the logo is byte for byte as it was) and
  `csp.py`'s splice keeps each pack's length (`titlebanner.py`).
- **The words:** `--version` gives the version, else the `VERSION` file of a
  LMASTER Mod clone beside this repository, else the banner shows only the
  edition. The edition is "Lite", "Full" or "Max" when the switches chosen
  are that whole edition, else "Custom". `--test-build` (Nexxus's request,
  2026-11-19) makes the second line read TEST BUILD, with no version or
  edition, so a disc built to test is never mistaken for a release.
- **The face** is the one `modern-font` draws with (`--font`; the editor's
  Font file box): an edition without a font file leaves the banner out and
  says so, and naming `--mod title-banner` without one is an error.
- **The Japanese release** (ported 2026-11-21) has one title pack,
  `CSE/SC_TITLEBG.CSP`, with no picture in the logo's palette: its scene
  draws a stadium photograph (`sc_titlebg00`, entry 3, 512x512, 8 bits,
  256 photo colours; node 0 at colour `0xbe`) and lays the logo band
  (`sc_titlebg01`, entry 1), a faint animated map of Europe (entry 4) and a
  light 512x512 picture (entry 6, alpha 0 at first) over it. The banner goes on the photograph, in
  the sky at the top left, (10, 10), where nothing else is drawn
  (`titlebanner.stamp_jp`). The photograph has no navy or gold, so the 40
  colours that cost it least (few pixels, a near neighbour) are folded
  into their nearest neighbours (the worst move is about 19 in RGB
  distance, 26,452 pixels) and the banner takes their 40 places; its
  colours are brightened by 255/190 because the scene draws the photograph
  at `0xbe`. The pack keeps its length. A built disc's pack equals the one
  `titlebanner.py` makes (`python SRC/titlebanner.py info
  DAT_JP/CSE/SC_TITLEBG.CSP <font>`); **not yet seen in the game**: the
  scene's flash and zoom, which draw the photograph again at other
  scales, may show the banner moving with it.
- **Tested in PCSX2** (Nexxus's report, 2026-11-13, a lite disc with
  `modern-font`, `--version 0.5.0`): the title screen shows the banner
  at the top left, "LMASTER MOD" over "v0.5.0 LITE" in the navy and
  gold box, with the logo untouched and the menu below it as before.
  Not looked at: the other five languages' title packs (the same
  picture; each pack's entry is stamped and checked by `titlebanner.py
  info`), and a full or max disc. Seen since (Nexxus's report, LMASTER Mod 0.7.0 max, 2026-12-05):
  the banner shows on a max disc with the game in German, and in the
  other European languages (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14). A classic or full disc is not
  looked at.

## Credits

`--mod credits` (group `title-screen`, in every edition, Nexxus's
request, 2026-12-08) adds the project's own credits to the roll that
follows an ending (winning the 1st Division or the Champions League).
After SEGA's credits, where the retail roll ended, it shows "LMAST
Reverse", then a heading for each table of people in
[`CONTRIBUTORS.md`](../CONTRIBUTORS.md) with their names under it,
"LMASTER Special Thanks" with the LMAST/SFCC Discord (Nexxus's request,
2026-12-08), then "Ko-fi Supporters" with the names in [`SPONSORS.md`](../SPONSORS.md):
Nexxus Drako Multimedia's Ko-fi supporters, who have given any amount
since the project began. The lines are in English in every language,
as the retail roll is ([`CREDITS.md`](CREDITS.md#layout)). Nexxus updates `SPONSORS.md` from their own
list before each release, with Ko-fi display names (Nexxus's choice,
2026-12-08). The retail credits are left as they are.

The lines take the place of the retail `END` and the spare lines after
it, so `MES.PAC` keeps its length and nothing else moves. There is room
for 108 lines; with today's contributors that leaves 83 supporters.
A line may be at most 30 characters with its four-space indent, and
each name must be in the language's character set (cp850 in Europe:
"Jürgen" fits, "Łukasz" doesn't); the build stops and says which name
fails. The roll, its markers and the limits are in
[`CREDITS.md`](CREDITS.md).

```bash
python SRC/credits.py info DAT                     # the lines each language gets
python SRC/patch_disc.py patch <retail iso> out.iso --mod credits --dat DAT
```

The PAL release gets the lines in its six European languages; the
Japanese release (`--dat DAT_JP`) in its one roll. Both builds were
checked by `patch_disc.py verify`: the disc's `MES.PAC` equals the one
`credits.py` makes (2026-12-08). **Tested in PCSX2** (Nexxus's report, 2026-12-11, on `LMAST-test-090cse.iso`), through the
launcher's CSE TEST: after SEGA's credits, "LMAST Reverse", Maintainer,
Code and documentation, Research, Art, "LMASTER Special Thanks" and
"Ko-fi Supporters" with their names scroll past, none cut off. The
roll's end after a real ending is not yet seen
([`TESTING.md`](../TESTING.md#newer-switches)).

## Intro screens

`--mod intro` (group `title-screen`, in every edition, Nexxus's idea and
choices, 2026-12-08) redraws the four screens the game shows before the
title, in the style of LMAST Realism's intro (white screens, centred
text) but with the LMASTER Mod's own content, in Roboto Condensed:

| Screen | Retail | LMASTER |
|---|---|---|
| 1 | Presented by SEGA | SEGA's lines kept, then "LMASTER Mod by" and the Nexxus Drako Multimedia logo |
| 2 | the LFP, Eredivisie and Gouden Gids licences | the Acknowledgement of Country (long form) and queer by design, each with its flag |
| 3 | the adidas trade marks | the adidas lines kept, then the LMASTER disclaimer and the AI usage line under 0RWX's black AI:X badge |
| 4 | FIFPro, four clubs and "all other company names" | FIFPro and "all other company names" kept, then the LMASTER credits and special thanks |

The retail lines kept are moved as they are (whole rows of the
picture), so they keep the game's own lettering. The ones LMAST Realism
dropped stay dropped: the LFP, Eredivisie and Gouden Gids licences and
the A.C. Milan, Inter, Juventus and AS Roma lines (Nexxus's choice,
2026-12-08). The two statements are word for word the docs site's
(`docsite.py`, from the design system); the flags are drawn from the
official SVGs in `SRC/`, from their own coordinates. The LMASTER text
is in English in every language slot, and stays so: the statements,
the disclaimer and the AI line are not translated (Nexxus's choice,
2026-12-11). The credits screen
names only the Maintainer and Code and documentation sections of
[`CONTRIBUTORS.md`](../CONTRIBUTORS.md) (Pyra Drake and Claude
(Anthropic)) and the special thanks; Research and Art are named in the
roll after an ending ([below](#credits); Nexxus's choice, 2026-12-08).
The NDM logo is `nxd-banner-clear-red-text.png` of LMASTER-Mod's
`logos` folder. The AI:X badge is 0RWX's black badge
(`SRC/AI-X-light.svg`, CC0, copied unchanged from LMASTER-Mod's
`badges` folder), drawn from its own coordinates at its own square
shape. The SEGA screen sets the layout: the other three are moved up or
down so their text is centred on the same row as its (Nexxus's choice,
2026-12-11, after the 0.9.0 rc-1 intro showed them sitting high).

The screens are the four textures of the `FC_EURO_LOGO` scenes in
`ACROBATA/ACROBATAPACKFILE.PAC`
([`ACROBATA_DIR.md`](ACROBATA_DIR.md#the-intro-screens-fc_euro_logo)),
written in all seven language slots, each from its own retail screens,
so the Japanese slot keeps its own SEGA logo and adidas wording. The
textures keep their size and the pack its layout. With `realism`, which
writes the same pack, the screens go into realism's copy.

```bash
python SRC/intro.py info DAT                       # the retail screens' rows, every slot
python SRC/intro.py preview DAT "RobotoCondensed[wght].ttf" ../LMASTER-Mod/logos out.png
python SRC/patch_disc.py patch <retail iso> out.iso --mod intro --dat DAT
```

The build needs the font (`--font`, as `title-banner`) and the logos
folder (`--logos`, else a LMASTER-Mod clone beside this repository); an
edition without either leaves the switch out with a note. `preview`
draws the retail and the LMASTER screens side by side, the LMASTER
ones decoded back from the built textures. **Tested in PCSX2** on
`LMAST-test-intro.iso`, a max test build (Nexxus's report, 2026-12-10):
the intro works.

## The player editor

`--mod player-editor` (group `players`, LMASTER classic, full and max; built
2026-12-03; whole disc image only) lets you make an edit player in the
game's own editor, as in the Japanese release, whatever the game
settings' VPF Import is set to. It is Nexxus's idea (2026-12-03). It
first came with VPF Import off only, so that the two ways of bringing
in an edit player wouldn't meet; once the editor's first question
offered both, the VPF load and the build, Nexxus chose to make the
offer with the setting on as well, before release (2026-12-03).

At each year start with no edit player in your club, the PAL release
asks CheckActionPlayerData (module 68) whether to go on to event 52,
"We currently don't have any edited players in the club... Create a
player?", whose Yes opens the editor. With VPF Import on, the module
goes on only after a Virtua Pro Football player has been loaded; with
it off, never. So the PAL editor could only be reached through the
import. How the editor builds a player, and its legends, are in
[`PLAYER_EDITOR.md`](PLAYER_EDITOR.md). The switch changes one word of the module (`SAVEPRG.REL
0x4590c`, `sw $v1` to `sw $zero`: branch 1 becomes 0), so with VPF
Import off the year start goes on to the offer as the Japanese one
does, and turns the branch that sends VPF Import on to the load into a
`nop` (`0x45900`), so the setting on takes the same path. The VPF load
is then the editor's own, on Yes to its first question, which with
the setting off was seen loading a player by itself. The details are in
[`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation), the setting
in [`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-game-settings-block-7).

When the offer comes is the game's own rule: your club has no edit
player, and you are in the top division or past the first two seasons.
On the Japanese release the switch does nothing and says so, as its
year start makes the offer without the module.

Tested in PCSX2 on `LMAST-test-editor.iso` with VPF Import off (Nexxus's
report, 2026-12-03): Misato makes the offer at the year start (week 1,
July) and Yes opens Player Edit. But the editor's first question,
"Would you like to load a Virtua Pro Football player?" (2000:3149),
loaded a VPF player on Yes and closed the editor on No.

On the Japanese release the same question (about *World Football
Climax*) comes first, and No goes on to the build: "First, let's edit
the player's appearance" (3150), items, name, nationality, suitability
areas. The PAL release kept every step of the build, word for word, and
its English text, and the PAL manual (p.34) describes the full editor:
only No's target was changed, to the state that ends the editor
([`GAME_FLOW.md`](GAME_FLOW.md#the-edit-player-invitation)). So the
switch also writes the Japanese target back (`YRSTPRG.REL 0x27f0`:
state 9, not 22), and the question says what No does in all five
languages, "... Choose No to create a new player of your own." (Nexxus's
idea, 2026-12-03). Yes still loads a VPF player. The text grows, so
`MES.PAC` goes as a whole file and the switch needs `--copies`, as
`real-names` does; it also changes the disc's PCSX2 CRC.

Tested in PCSX2 (Nexxus's report, 2026-12-03): the reworded question
shows, No builds a player through every screen (appearance, items,
name, nationality, position and areas), and he joins the youth team. A
save state taken before the rebuild glitches the player; a
memory-card save is fine.

Two screens still showed "dummy": the call name (the name the
commentator uses) and the label over the menu. The call names were cut
from PAL's commentary as well as from its text: whatever you pick, an
edited player is called with clip 1, the sound every PAL player
without a spoken name gets
([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names)). So the switch
rebuilds the list from the 2,077 names PAL's commentary does speak
(`callnames.py`, Nexxus's choice over romanising the Japanese list,
2026-12-03): the names in all five languages, the 45 initials as
letters ("Ab-Amb" ... "Z") on the retail grid, the clip table
`WCEP_NAME_F` in `SOUNDDAT.PAC`, and the commentary code
(`GAMEPRG.REL 0x1b89dc`) put back the Japanese way. The 20,479 rows
past the list say "-" instead of "dummy", which keeps each message
file in its slot.

The first look at the rebuilt list (Nexxus's report, 2026-12-03) showed
the groups, but only five of them: the editor gives the Japanese
language 10 groups and every other language 5 (`YRSTPRG.REL 0x11310`),
opens only the first five (`0x113e0`, `0x114d8`), and takes each
group's initials from a 5-row European table (`0x11718`), so the names
from "Mel" on could not be reached
([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-call-names)). The switch gives
every language the Japanese 10-group menu, which the grid follows. A
disc with only the listing fixed showed all ten groups, but the last
five would not open (Nexxus's report, 2026-12-03); the limits on
opening are raised too. The strong-area window still
said "dummy" too: the switch now gives the editor's English the 68
labels and prompts PAL left as "dummy" or out, translated from the
Japanese (`PLAYER_EDITOR_LABELS`: "Preferred Areas", "Up to 3 more",
"Appearance Edit", the call-name help lines, and the commentary
name's confirmation, whose PAL line spoke of looks), and fixes three
retail labels the game showed badly (Nexxus's report, 2026-12-03):
"commentary" becomes "Commentary", and the sleeves' "Short sleeve" and
"Long sleeve", too long for their box, "Short" and "Long", with
"Season" beside them (sleeves that follow the season) as "Auto"
(Nexxus's choice, after LMASTER 0.7.0). The French,
German, Italian and Spanish editor was "dummy" or missing throughout
(293 messages of category 2000 below id 7000 in at least one language);
the switch now writes 210 translated messages into each of them from
`SRC/editor_labels.csv` (the titles, the labels 1000-1153, 2002-2015,
the help lines and prompts from 3000, the fishnet tights' name and
description). They are translations of the Japanese and the English,
shortened to fit the boxes (Claude's draft; no native reader has
checked them). A message must be missing, "dummy" or still the English
text, or the build is refused. The comments block 6000-6066 is shifted
in every language: PAL's English at 6021 is the shooting-technique line
that belongs at 6020, and 6021 (the short pass) has none, so the switch
moves the English line to 6020, writes a short-pass line at 6021 and
gives all four languages both. 6038, 6048 and 6049 (the sprint and
jump lines) had no text in any language and get one in all five.

Tested in PCSX2 on `LMAST-test-editor3.iso` (Nexxus's report,
2026-12-03): the ten groups show with their labels and all of them
open (Y lists its 10 names), and a player built as Ted Carter with the
call name "Carter" is called "Carter" by the commentator in a match.
Not yet seen: the offer with VPF Import on
([`TESTING.md`](../TESTING.md#newer-switches)). Open: whether every
name fits its clip, whether the translated labels fit their boxes, and
whether the comments block's shift (above) is the game's own reading.
The code now confirms it: each id is 6017 + ability for the weaknesses
of abilities 0–18, 6037 + (ability − 19) and 6047 + (ability − 19) for
the physical strengths and weaknesses
([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-player-comment-tables-30-and-31)).

### Legends for imported players

`--mod import-legends` (group `players`, LMASTER classic, full and max;
built 2026-12-10; whole disc image only; PAL release) lets a *Virtua
Pro Football* player loaded in the editor become a legend, as a player
built from scratch does. It is Nexxus's idea (2026-12-03), and the
LMASTER community chose how by a poll on Discord (option A, 3 votes to
1; Nexxus's report, 2026-12-08): when the loaded player's name, nation
and position match a legend's, the legend's template replaces his VPF
stats. He keeps his VPF name, nation and looks, as a built legend keeps
his own.

The retail editor runs the legend check only in the build from scratch:
a loaded player goes from step 8 straight to step 15. Both paths fill
the same record, so the switch makes step 8 call a short routine
instead of setting step 15 itself
([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#the-editors-steps)). The
routine sets step 15, makes the helper set-up the build makes in step 9
(`YRSTPRG.REL 0x1a8c0`), runs the check (`0x1ac80`) and, on a match,
the template (`0x1ba58`) and the club-rank factor (`0x1cc08`), which
the build applies to every player. It sets the helper's legend flag
(`+0x58`) as the build does. A loaded player who matches no legend
keeps his VPF stats, as before.

Two places change in `YRSTPRG.REL`: step 8's two words at `0x2b10`
(`move $a0, $s0` and a `bal` to the routine) and 56 words at
`0xa78`-`0xb57`, inside a staff-contract function (`0x9b8`) that no
relocation, `jal`, pointer or branch reaches (**empirical**: every
reference in the overlay checked). The overlay is relocated when it
loads, so the routine reaches the overlay's functions with `bal` and
the helper object from the return address, and the executable's
`GetResourceHandle` and `pwkOteam_GetRank` with `jal`; none of its
words is a relocation site. The build is refused if those words hold
neither the retail code nor the routine. The Japanese release has no
VPF import, so there the switch does nothing and says so.

Checked by tool (2026-12-10): a patched `YRSTPRG.REL` disassembles as
written, every `bal` lands on its function and the hook on the
routine; the PAL build writes the two places and keeps the retail
PCSX2 CRC; applying it again changes nothing. Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).

### Legend names with accents

`--mod legend-accents` (group `players`, LMASTER classic, full and max;
built 2026-12-13, Nexxus's request; `legendmatch.py`, with
`plan_legend_accents` in `patch_disc.py`; PAL release) lets a legend's
name match whatever case its accented letters are typed in. The legend
check lower-cases the name typed with `ChangeSmallLetter`, which changes
only A–Z, so a legend whose name holds an accented letter, such as the
community legend Luís A. Cardoso
([`COMMUNITY_LEGENDS.md`](../COMMUNITY_LEGENDS.md)), matched only when
that letter was typed small
([`PLAYER_EDITOR.md`](PLAYER_EDITOR.md#how-a-name-is-matched)). With
the switch, "Luís", "LUÍS" and "LuÍs" all match `"luís"`.

One word changes in `YRSTPRG.REL`: `move $s3, $s0` at `0x1ad54`, right
after the call, becomes a `jal` to a routine in the code segment
(`LEGEND_FOLD`, `+0xf300`, 16 words). Its table (`+0xf380`, 44 bytes)
holds the 21 accented capitals of the game's keyboard (Á É Í Ó Ú À È Ì
Ò Ù Â Ê Î Ô Û Ä Ï Ö Ü Ñ Ç), each with its small letter, as cp850 bytes.
The routine turns each such capital in the lower-cased name into its
small letter, then does the `move` it replaced. The jal's delay slot,
`move $s4, $zero`, still runs, and the kana path's branch to it
(`0x1ad24`) is unchanged. None of the 42 bytes is one the font draws as
another character (`fontmod.py`'s `CHARS`). The Japanese release
matches names in kana, so the switch does nothing there and says so.
It stores nothing: it changes only which typed name makes a legend, so
a career's save stays retail both ways.

Checked by emulation (2026-12-13): `legendmatch.py selftest` runs the
routine over every byte alone, three spellings of Luís A. Cardoso and
400 random names of the keyboard's letters, 659 names, against the
retail lower-casing followed by the fold, 0 wrong (a short table and a
missing `move` are both caught). Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).

## Team Stats

`--mod team-stats` (group `information`, title "Information menu",
LMASTER classic, full and max; built 2026-12-15, Nexxus's request and
choices of 2026-12-13 and 14; `plan_team_stats` in `patch_disc.py`,
the text in `SRC/teamstats.csv`; both releases) adds a fifth top-level
heading to the Information menu, Team Stats, after Club Info, Match
Schedule, Standings and Trophy. It shows six numbers the retail game
keeps hidden, each with a line on what it means and its range: your
club status and the most your status rank allows, your status rank
(shown 1 to 8, 1 the best), your club rank (0 to 31), your popularity
rank (shown 1 to 6) and the most popularity it allows in a region,
your world ranking points (0 to 1,023) and the difficulty (0 to 16).
The world ranking's position is left out, since the All Clubs Ranking
list and the club profile show it (Nexxus's choices, 2026-12-15). It
is not on lite: lite is the fixes and the
restorations, and a lite player may not want the hidden numbers shown
(Nexxus's choice, 2026-12-14). It stores nothing, so a career's save
stays retail both ways.

The page is a copy of Match description's window. How it is reached,
opened and filled is in
[`INFORMATION_MENU.md`](INFORMATION_MENU.md#adding-a-page): the menu's
code 1 lists five items from a new run of labels (category 1001, 61 to
65), the hidden page 20 entry becomes code 14, slot 20 of the page
tables points at the switch's open and close routines in the code
segment (`+0xf400` and `+0xf580`), and a hook at `SIMPRG.REL 0x960d8`
fills wildcards 70 to 77 for message 200 of category 30001. The
six messages go into `MES.PAC` in five languages with
`mbb.MesPack.add`; the Spanish 30001 file then passes its slot, so the
build needs `--copies`.

**The Japanese release** (2026-12-19). The code is PAL's but for
call targets and data addresses, and one difference in the window:
it is 4 bytes smaller there (`0x3cc`, the allocation at
`SIMPRG.REL 0x14a4`), so its title, competition and league fields
sit at `+0x3c0`, `+0x3c4` and `+0x3c8`. `team_stats_layout` finds
each overlay offset with `gamever.py`, reads the window's size from
page 5's own allocation and checks it against the body's read of
the league (`0x951b0`, `lw $a0, 0x3c8($s2)`); the executable's
functions and the two limit tables come from `CaveBuild.addr`. Slot
20 of the page tables is 0 in both builds, which `gamever.py` can't
place by its bytes, so the tables are placed from the close slot
(`0x1cab9c`), and page 5's two entries there must name page 5's
routines. Everything else the routines read is the same in both
builds (**confirmed**: the functions that write each save field,
`pwkTeam_StatusInit`, `0x26ddf0`, `pwkTeam_StatusChangeRank`,
`pwkTeam_PopChangeRank`, `pwkTeam_GetMyTeamData` and the world
points' store at `SIMPRG.REL 0x1503b4`, use PAL's offsets; the
status and popularity limits hold PAL's values; wildcards 70 to 77
print numbers through `getNumber` in the Japanese converter table at
`0x38beb0`). Its text is slot 0 of `SRC/teamstats.csv`: the page in
Japanese (Claude's, unchecked; it uses the game's own terms, such as
世界クラブランク for the world ranking), each line after a newline
and `{lf}` as the Japanese Match descriptions write them, the labels
61 to 64 copied from that release's 1001:0 to 3, and 65
チームスタッツ.

Checked by building (2026-12-15): the routines disassemble as
written, and `LMAST-test-teamstats2.iso` reads back every changed
word, routine and message as planned. Seen in the game on the first
build, with three rows: the heading opens the page, which showed club
status 65,535 and status rank 1 (Nexxus's report, 2026-12-15).
**Tested in PCSX2** with the current rows on `LMAST-test-teamstats2.iso`
(Nexxus's report, 2026-12-18: "Team Stats was fine").

Checked by building the Japanese release (2026-12-19): the Redump
image with `--mod team-stats` changes the six `SIMPRG.REL` words and
nothing else there, the routines disassemble with the Japanese
offsets, symbols and window fields, the program header loads the
whole code segment, and the built `MES.PAC` holds the six Japanese
messages and passes `mbb.py info`. A PAL build gives the same
routines and text as before. Not yet seen in the game on the
Japanese release ([`TESTING.md`](../TESTING.md#the-japanese-release)).

## Player popularity

`--mod player-popularity` (group `information`, LMASTER classic, full
and max; built 2026-12-24, Nexxus's choice of 2026-12-15;
`plan_player_popularity` in `patch_disc.py`; both releases; needs
`--copies`) adds a fifth row to the second page of a player's details,
under Transfer List: "Popularity home/abroad", with the two numbers, such
as "12345 / 678". It shows for the players in your squad, your own and
those on loan to you, and not for your youth players or other clubs'
players, whose numbers the game hides too. Lite is left out for Team
Stats' reason: it shows a hidden number.

The four contract rows move from 21 to 18 apart to make room, the
spacing the first page uses, for every player the page shows, and the
shaded bands behind them move too. How it works is in
[`INFORMATION_MENU.md`](INFORMATION_MENU.md#a-players-popularity). The
row's name is in the five languages, in the code segment; the Japanese
one (人気（国内／海外）) is Claude's and unchecked. The switch stores
nothing, so a career's save stays as the retail game has it.

Checked 2026-12-24 by building each release with the switch alone: both
routines, run from the built executable in `nexxussponsors.Cpu` with the
game's own functions they call stubbed, gave the right text, label and
places in 364 cases each (13 player types, 7 languages, 4 pairs of
numbers), and every other type kept its retail rows. An LMASTER max test
build of the PAL release gave the same 364 results, so no other switch
in it writes over the code. Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).

## Restored scenes

`--mod cut-scenes` (group `cut-scenes`, title "Restored scenes",
LMASTER full and max; built 2026-12-18, Nexxus's choice of full and up
for the whole set; `plan_cut_scenes` in `patch_disc.py`, the text in
`SRC/cutscenes.csv`; both releases) plays dialogue scenes that were
cut before both releases. Their text was left in `MES.PAC` with no event to
play it ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#dialogue-categories)).
Each scene gets a new EVENT record after the retail 382, a trigger, and
text in the five European languages. On the Japanese release the
game's own Japanese text plays, with three lines new or completed
(the Japanese release, at the end of this section).

| Record | Scene | When | Speaker |
|---|---|---|---|
| 382 | `35658`: next month is June, the season's last; its awards, results and earnings come at the end of it | the first turn of May, every season | the secretary |
| 383 | `35666`: a tour of the Facilities Dept. under Office, which decides when to rebuild or extend the club's facilities | the first turn of October of your first season, once | the secretary |
| 384 | `35674`: two players hurt in today's match, each with his injury and time out | the turn after the match, when exactly two were hurt in it | the manager |
| 127 (retail) | `35670`: three players hurt in training today | after training, when exactly three were hurt in it | the manager |
| 130 (retail) | `35673`: three players hurt in today's match | the turn after the match, when exactly three were hurt in it | the manager |
| 385 | `35908`: the agent greets you as someone he has met, then offers his player | an agent's visit, from the second on | the agent |
| 309 (retail) | `35907`: the agent introduces himself | an agent's first visit only | the agent |
| 386 | `35920`: his nation came so close to the title, and he wants a fresh start at the club | back from a final stage his nation finished second in, in place of record 376's poor result | the player |
| 387 | `35916`: his nation came through the qualifiers, and he hopes to be called up for the finals | back from the break in which his nation won its qualifying group or the play-off, in place of record 347's | the player |

The cut Japanese text of `35658` announced an off-season in June with
the players away, no training and no talks. June has no such break
(Nexxus's report, 2026-12-18), so the restored line says what June
does bring, as the manual describes it.

The first two triggers are dates alone, as record 255's: timing 4 (the turn's
start), date pattern A picks the month and B the turn, chance 100.
`0x80` = 1 limits the tour to the first season and `0x70` = 1 plays it
once. Each record is a copy of record 301, a notice the secretary
gives (handler type 6), with its message, timing and dates replaced.

**How the records fit.** The save already holds a slot for 384 EVENT
records and 512 MAIL records, more than the retail game uses
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#dialogue-categories)).
The switch raises the four limits of 382 in `SIMPRG.REL` to the new
count (`0x12dfbc`, `0x12e014`, `0x12e378`, `0x12e6f0`) and sends the two
places that turn an index into its slot (`0x12e6fc` in the slot map
and `0x12d5b0` in `CheckCondition`) through an 8-word routine at
`CAVE + 0xc3e0`: an index below 384 keeps its slot, and an index of
384 or more takes a spare MAIL slot (`+0x19e0`), from slot 444 on. The
first two new records take the EVENT area's spare slots, and record
384 is the first in MAIL's. With six new records the table grows from
103,904 to 105,536 bytes, so the build moves the file and needs `--copies` for
its seven copies in `PRELOAD/SIMFILE0`–`6.PAC`. With `salesman-coach`
in the same build, that switch changes record 190 in this table rather
than writing its own.

**The injury notices.** The game tells you of each player hurt in
a match or in training with a notice of his own (records 125, 126,
128 and 129, check types 18 to 21). Its notices for two or three at
once (record 127, three in training, and 130, three in a match, both
with timing `-1`) were cut because the variables for the second and
third player were never written: they return nothing
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-moments-of-the-cut-scenes)).
The switch writes them, in 97 words at `CAVE + 0xf800`:

- `GetGlobalVarIndex` (`SIMPRG.REL 0x171f88`), which every numeric
  variable of a scene goes through, keeps the variable's id in its
  frame (its entry words `0x171f8c` to `0x171f94`, in a new order)
  and, on its way out (`0x171fb8`), gives variables 2084 to 2101 the
  Nth injured player's name, time out or injury when a summary is
  due: two or three hurt in today's match, or three in training. The
  values are the ones the single notice's request takes (`0x142408`):
  his record's `+0x0`, `plPinfo_KegaRecoverDaysChno` and his record's
  `+0x254`.
- While a summary is due, the single notices queue nothing (their
  loop's start, `0x142448`), so you get the one summary instead of
  two or three notices. With one injured player, or four and more,
  everything is as in retail.
- Record 127 takes timing 21 (after training, as 125 and 126) and
  130 timing 4 (the turn's start, as 128 and 129). Record 384 is
  130's copy for exactly two (condition kind 54 with argument 2),
  with `35674`'s text.

The players' flags these use clear after their timing's scenes have
played (`0x12d038`), so they hold while the notices show. The routines
sit past `CAVE_LOAD`, so `cut-scenes` loads the whole segment. The
texts of all three notices are new, in the five languages, after the
live single notices; the English placeholders of 127 and 130 listed
only the variables.

**The agent's return.** A player agent's visit (check type 95,
handler 58) always opened with his introduction, record 309
(`35907`). The cut `35908`, already written in every language, greets
you as someone he has met. Record 309 now sets event flag 280 when
its scene runs and is barred by it, and record 385, its copy with
`35908`, needs the flag, so the first visit introduces him and every
later one greets you. Check type 95 builds its request from the
record's own index (`0x12dff0` at `0x140ea0`), so the copy plays its
own scene. The flag is set when `EVS::CEvsManager::exec` (`0x12ad38`)
builds the scene's job, after the scan that queued it, so the two
never both pass in one visit. No record, flag table or constant
argument of the PAL code names flag 280
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-moments-of-the-cut-scenes)).
An event flag is cleared when an event module whose timing equals
its row of the table at `SIMPRG.REL 0x1d82e0` ends, and flag 280's
row holds 4, so the switch sets it to `0x7fff`, a timing no module
has, and the flag stays set for the career. It is saved with the
other flags. Loaded on the retail disc, the flag clears, and the
next visit back on the mod's disc opens with the introduction again.

**The national team's runner-up.** When your players come back from a
final stage, `jmNT`'s return code (`SIMPRG.REL 0x160c84` on) asks
`getChampionTeam` (`SLES_541.51 0x204020`) for the placings. It ranks
the entries and gives the team of rank 0 and the team of rank 1,
each only when one team alone holds it. A player whose nation won
gets player flag 13 (record 375, `35913`), any other flag 14 (record
376, `35914`, "an unlucky result"). The second place was never read.
The switch adds two routines at `CAVE + 0xfa00`:

- From the flag-14 path's return (`0x160d54`), it also sets player
  flag 12, which retail never sets, when the team of rank 1 is his
  nation (through `SetPlayerFlag` `0x12ce50`).
- Check type 104's per-player test (`0x141c68`, from `0x141cbc`) then
  queues record 386 in place of 376 for a player with flag 12. Record
  386 is 376's copy with `35920`'s text; like 376 it has chance 0, so
  only this test queues it.

Flag 12 clears at timing 4, as 14 does (the table at `0x1d8858`).
`35920`'s two variants are new in the five languages, after the
Japanese text (the English placeholders read DUMMY). "Rank 1 is the
losing finalist" is read from the code, not yet seen in the game.

**The national team's qualified line.** A player back from a break
with no finals match gets player flag 10 and record 347 (`35902`),
queued by the same per-player test, through a `b` at `0x141c8c`. The
switch makes that `b` a call to `CUT_NT_QUAL` (`CAVE + 0xfc00`), which
keeps 347 unless the player's nation went through today, and then
queues record 387, 347's copy with `35916`'s text. It finds his
national team as `jmNT_FreeCheck` does, then looks at every UID of
the break's competition (Euro or World qualifying; the finals' breaks
are left alone): one that is loaded, has his team entered, is
finished and has its last game day today must list the team first (a
qualifying group) or in its first half (the play-off). Those are the
places the finals take
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-qualifiers)). A
group winner hears it on the release in June, a play-off winner in
November. A nation that lost the play-off, or came second in its
group and waits for the play-off, hears the usual line. `35916`'s
three variants are new in the five languages.

**The scene's kind** (fixed 2026-12-22). On the 0.10.0 Max Nexxus
disc the October tour (record 383) showed the secretary with no
text, and the game hung (Nexxus's report, 2026-12-22, from two save
states). Its text was loaded and the record was as built: the scene
player reads a kind for each record from a table of 382 words in
`SIMPRG.REL` with no bound check, and only kinds 0 to 13 open the
dialogue window
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-scenes-kind)).
Every new record read the words past the table: -1 for 382, 25 for
383, up to 29 for 387, so all six would have hung the same way. The
switch now sends the table read (`0x139900`, `addu` and `jr ra`)
through a 15-word routine at `CAVE + 0xfbc0`: an index below 382
reads the retail table, and records 382 to 387 read their own words
after the routine, each its base's kind (0 for 301 and 130, 6 for
309, 2 for 376), read from the disc's table when the disc is built.
On the Japanese release the same two words are at `0x137c80`.
Checked by building (2026-12-22): a `cut-scenes` disc of each release
reads back the jump, the routine and the kinds 0, 0, 0, 6, 2, 2. Save
states made on an older disc keep its code, so a career stuck in the
scene has to load a save from before that turn on the fixed disc.

**The scene's title** (fixed 2026-12-22). With the kind fixed the
October tour played, but with no header above its window (Nexxus's
report, 2026-12-22). The header is message N of category 40000 for
record N, which holds titles for the retail 382 only
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-scenes-title)).
The switch adds messages 382 to 387 to every language slot of that
category, each a copy of a retail title from the same file, so no
new text is needed on either release (`CUT_TITLES`):

| Record | Title | Copied from |
|---|---|---|
| 382, 383 | Secretary's report (秘書報告) | 1005 (record 301's own is a practice match's report) |
| 384 | Injury report | 130 |
| 385 | Agent appears | 309 |
| 386 | Intl. player return | 376 |
| 387 | Intl. player return | 347 |

The Japanese release's European slots hold placeholder names, and
the copies take those too. Checked by building (2026-12-22): both
releases' `MES.PAC` read back the six titles in every slot, and a
second pass over the built file changes nothing.

Tested in PCSX2 (Nexxus's report and screenshot, 2026-12-22): on
`LMAST-test-cutscenes2.iso`, a Max Nexxus test build with both fixes,
loaded from before October of the first season, the October tour
(record 383, `35666`) plays in week 1 of October under the header
"Secretary's report", with the secretary's name, face and English text
in the window, and goes on to its next page. The other restored scenes
are not yet seen in the game.

That completes the set: the seven scenes not played repeat live
moments. The Transfer List alert (`35640`) is left out: the game
already tells you of that moment in MAIL 365, from the Personnel
Manager, which says talented new players are on the Transfer List
when it holds a player of rank 11 to 13
([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-moments-of-the-cut-scenes);
Nexxus's choice, 2026-12-19). Had it been built, it would have needed
a new check type, a saved copy of the last list seen (MAIL slots 496
to 511 have room) and the second code segment
([The code segment](#the-code-segment)).

The team policy line (`35649`) is left out: it is a draft of the live
fit-rate notice `35685`, the same second sentence with "team policy"
for "fit rate". So are `35406`, `35405`, `35901` and `35903`, other
wordings of the live lines for a player called up to his national
team and back from it (Nexxus's report, 2026-12-18: those moments
already play in the game). So is the important mail (`35657`): its
picture, `GM_IMPORTANT_MAIL`, already shows when a procedure's mail
arrives (Nexxus's report, 2026-12-18).

Checked by building (2026-12-18): a `cut-scenes` disc reads back the
four limits as 384, both hooks, the routine, a 384-record table equal
to the plan in the file and all seven copies, and the ten texts. A
build with `salesman-coach` and `team-stats` as well keeps record 190's
handler 34 in the grown table and every text of both switches. With
the injury notices, a `cut-scenes` disc reads back the six hook words,
the four routines at `CAVE + 0xf800`, a second program header that
loads `0xfc00` bytes, records 127 and 130 with their new timings,
record 384 and the 25 texts. With the agent's return, it reads back
record 309 setting and barred by flag 280, record 385 requiring it,
and flag 280's row at `0x7fff`. With the runner-up line: both of its
hooks, both routines, record 386 and its 10 texts (35 in all). With
the qualified line: its hook, its routine, a second program header
that loads `0x10000` bytes, record 387 and its 15 texts (50 in all);
the regression checks of `patch_disc` and `nexxussponsors` (whose
segment end follows) pass. Not yet seen in the game
([`TESTING.md`](../TESTING.md#newer-switches)).

**The Japanese release** (2026-12-19). Every limit, hook and table is
the same code at another offset there, which `gamever.py` finds: the
four record limits at `SIMPRG.REL 0x12c384`, `0x12c3dc`, `0x12c740`
and `0x12cab8`, the slot map's hook at `0x12cac4`, `CheckCondition`'s
at `0x12b978`, `GetGlobalVarIndex` at `0x170070` and flag 280's row
at `0x1d66d0`. The routines are PAL's, calling the Japanese
executable's functions (`CaveBuild.addr`). One place differs: that
build runs check type 104's per-player test as a loop over the squad
(`0x13fdb0`), with record 376's request kept in `$s2`. Its flag-14
record is two words, `move $s0, $zero; movn $s0, $s2, $v0` at
`0x13fe18`, which become the call to `CUT_NT_PICK` and a `nop`. Its
flag-10 `b` at `0x13fde8` becomes the call to `CUT_NT_QUAL`, which
returns to the loop's shared `beql $s0, $zero` at `0x13fe20`.
`cut_layout` finds both by their words, and refuses a build where the
flag-10 branch doesn't jump to just past the flag-14 record.

The Japanese text is the game's own but for three lines and a typo,
in the `jp` column of `SRC/cutscenes.csv`. `35658` is new: the cut
text announced an off-season, so it says June is the season's last
month, as the European lines do. `35666` and `35674` gain the
speaker's name and face tags, which the cut text left out and the
live notices have. `35916`'s first two variants read 本大会 ("the
finals") for 本体会, as its third does. The new Japanese is Claude's
and not checked by a reader. Checked by building (2026-12-19): a
Japanese `cut-scenes` disc changes the 17 words of `SIMPRG.REL` named
here; its routines call the 14 Japanese functions they need and read
the player flags at `EvsWork + 0x24` (`0x5ec824`); it holds 388
event records and the five changed texts, with the European slots
untouched. A PAL build gives the same routines, hooks and texts as
before. Not yet seen in the game
([`TESTING.md`](../TESTING.md#the-japanese-release)).

## The unused combinations

`pattern-variants` and `basic-combinations` are in `match-fixes`, so
every edition from lite up has them (Nexxus's choice, 2026-12-20, as
restorations of unused records; until then they were the group
`combination-candidates`, in no edition). They let the combination
records the retail game never loads into a match (the Status row "475
combination records that never load" above): a computer club plays
each of its attack patterns as the base move or its alternative, and
every team's basic draw picks 8 of 13, 14 or 20 records instead of 12.
Eight of the basic records play from repaired scripts, not yet seen in
the game: they came out on 2026-12-24, after a nameless combination ran
its ball holder backwards (Nexxus's report), and went back in repaired
the same day (Nexxus's idea). What was wrong and what each does now is
in [`BPB_FORMAT.md`](BPB_FORMAT.md#the-repaired-combinations).
`pattern-variants` writes `pattern-repeats`' words too, since its
stores rely on them. Both change only `GAMEPRG.REL`'s match code and
the match's combination scripts, and store nothing in a save, so they keep lite's rule that a career loads
on the retail disc and back.

They joined lite on the code's evidence, before an alternative was seen
in the game: the static check left out every record that errors or
passes to the far wing, basic records 11, 21 and 34 played normally in
Nexxus's match of 2026-12-05 (21 again on 2026-12-20, on a lite build's
code), and the alternatives' distance limits of
0, which looked as if they might stop them starting, are what 211 of the
240 base patterns have too, and a first limit of 0 skips the check
([`BPB_FORMAT.md`](BPB_FORMAT.md#how-a-team-uses-the-combinations)). A
record seen to misplay is taken out of its table.
`python SRC/combiwatch.py watch pine` logs each record a team starts,
which is how the test judges them
([`TESTING.md`](../TESTING.md#parameters)).

## Throw-ins and chases

`dribble-touchline` and `chase-nearest` are in `match-fixes`, so every
edition from lite up has them (Nexxus's choice, 2026-12-08, for 0.8.0). **Tested in PCSX2** on
0.8.0: both work (Nexxus's report, 2026-12-11). Both change only `GAMEPRG.REL`'s
match code and store nothing in a save, so they keep lite's rule that a
career loads on the retail disc and back.

`dribble-touchline` stops a
throw-in's receiver pushing the ball straight out over the touchline:
a dribble's short look-ahead must end 3 m inside every line, where
retail allowed right up to it. It applies to every dribble of both
teams, so a carrier with the ball within 3 m of a line can no longer
dribble along it, and a run straight at the goal line stops about 3 m
earlier. The words, the margin and what it does not cover are in
[`MATCH_AI.md`](MATCH_AI.md#editing).

`chase-nearest` stops a pass that runs past its receiver being chased
by him across the pitch while a team-mate stands next to the ball.
Retail always sends the pass's named receiver; the switch sends the
team-mate who would reach the ball first instead, when he is an
outfield player and 0.3 s sooner. It applies to both teams' passes.
The code, the margin and what it does not cover are in
[`MATCH_AI.md`](MATCH_AI.md#editing).

## Test tools

`skip-tutorial`, `launcher` and `force-patterns` are the group
`test-tools`, in no edition. They help build test discs and are no part of the mod. A
feature on trial can join them until it is seen working, as the third
tier's Information menu did
([`tier-menu`](#the-third-tier-in-the-information-menu)).

- **`--mod skip-tutorial`** (also `--skip-tutorial`; whole disc image
  only) skips a new career's opening playoffs, the tutorial, but runs
  their schedule steps, so the real year end runs (club rankings, the
  club's status). The club must be created in England, or in the nation
  `--skip-nation` names (England, France, Germany, Italy, Spain or
  Netherlands). A smaller league makes a quicker season test. Details,
  including the argument's address:
  [`SQB_FORMAT.md`](SQB_FORMAT.md#skipping-the-tutorial-the-opening-playoffs).
  Tested in PCSX2 for England and Germany; the other nations are open in
  [`TESTING.md`](../TESTING.md).
  **Known side effect (Nexxus's reports and states, 2026-11-19):** a
  club created on a skip-tutorial disc can freeze at Edit Emblem after
  the kit edit. The emblem editor reads `edit_emblem_a.pac` (0x220800
  bytes) into one piece of heap block 3 (`CFileManagerRofs`, retried
  every frame, `SLES_541.51` `FileUpdateCore` 0x307e60). Each new shirt
  design previewed in the kit editor leaves a 0x108c0-byte texture
  resident. Skipping the tutorial changes the order of allocations, so
  a 196 KB (0x30080) block lands 0xf28c0 bytes lower and splits the
  free space: the largest free chunk after the kit edit is 0x43f080,
  and the emblem editor needs 0x440a40. Retail, and a no-skip LMASTER
  max disc (`--mod lmaster-max`, no `--skip-tutorial`), have a free
  chunk of 0x526e40 in the same state and do not freeze. A skip disc
  with plain LMASTER lite freezes too, so none of the switches is to
  blame. Edit Emblem on a skip-tutorial disc is therefore not a test
  of the mod.
- **`--mod launcher`** boots into the developers' launcher, a debug menu
  of test modules and viewers (`RootMainSeq.sqb`). It works, tested in
  PCSX2; the entries not yet tried are in [`TESTING.md`](../TESTING.md).
  On a whole disc image it also fixes CSE TEST (four words of
  `TESTPRG.REL`): Decide opens the credits roll, which retail's
  sequence never reaches, the roll plays once instead of repeating
  until Decide, and the French Club Cup's bracket is skipped when
  that cup isn't under way, where retail waits forever. Tested in
  PCSX2 (Nexxus's report, 2026-12-11): the roll starts from CSE TEST
  and shows the LMASTER credits; it repeated, which the fourth word
  (built after) stops. It also restores IWASAKI TEST and INITIAL
  PERSONNEL AFFAIRS, whose setups the developers left as stubs (two
  words and the header's padding in `TESTPRG.REL` and
  `CEDITPRG.REL`). IWASAKI TEST is seen in PCSX2 showing the create-a-club
  menu of a new career (Nexxus's report, 2026-12-11); INITIAL PERSONNEL
  AFFAIRS is not yet seen. PLAYER CONTRACT and PLAYER EDIT get their
  overlay, `yrstprg`, which the launcher never loaded: three commands
  added to `RootLauncherSeq.sqb` load it, in place of `vsprg`, for those
  two entries only. Both open in PCSX2 (Nexxus's report, 2026-12-13).
  A fourth loads `saveprg` for BOOT CHECK; not yet seen. GAME and BC
  TEST, which started the match with nothing set up and hung, run VS
  mode instead (`RootVsModeSeq.sqb`, after the sound data, SimRoot and
  the player database the title gives it); not yet seen.
  CLUB EDIT MENU's Emblem and Flag choices open nothing in the
  launcher by design: the career's club-edit script starts those
  screens, and the launcher's doesn't; they are entries 87 and 88.
  Fixing every entry is Nexxus's goal (2026-12-11). Details:
  [`SQB_FORMAT.md`](SQB_FORMAT.md#the-developer-launcher).
- **`--mod force-patterns`** (whole disc image only) makes attack
  patterns start often enough to judge them in one match, for the check
  of [the unused combinations](#the-unused-combinations). Retail tries a
  club's patterns about once a second while it has the ball, and each
  must then pass the ball holder's roll, so a club starts about one a
  match. In `GAMEPRG.REL`: the try's period, 60 calls (`0xc10c0`),
  becomes 6; the roll's threshold for passing outright, records below
  60 (`0xc179c`), becomes 540, so no pattern rolls; and the candidate
  test (`0xc1e9c`–`0xc1ec4`, 11 words) checks a record's kind before its
  zone and skips the zone for attack patterns, so a pattern needs only a
  player for every slot. Basic records keep their zones. It changes how
  matches play, so it is only for test discs. The first version, with
  only the period and the roll, was tried in PCSX2 (Nexxus's match,
  2026-12-20): about 500 tries per club and only 2 passed the test, so
  the zone check was added. With it, the same night, patterns started 18
  times in a match (Nexxus's report), enough to judge two alternatives
  in one match. Flank patterns started outside their zones kick the ball
  out of play, so it is for judging how a move plays, never how often
  ([`BPB_FORMAT.md`](BPB_FORMAT.md#how-a-team-uses-the-combinations)).

## Planned

Possible, for LMASTER full and max, not started:

- **Club eras, what is left** (Nexxus's idea, 2026-11-19). The managers
  ([Club eras](#club-eras)), the suppliers and kits ([Kit eras](#kit-eras),
  [Kit standards](#kit-standards)) and the main sponsors
  ([Sponsor tiers](#sponsor-tiers)) are built. The main sponsors follow
  the live world rank since 2026-12-01 ([The live tier](#the-live-tier)).
  The suppliers and kits still sort the clubs once, by the starting
  world rank, so a club that rises or falls keeps its kit tier; the same
  live position could move them too. The managers' tiers stay fixed on
  purpose: fixed tiers with their own slices are what keep one manager
  per club. The choice is Nexxus's.

  Still unknown: what makes a manager or coach better, for the tiers
  (the ability bars,
  [`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#manager-coach-and-scout-bars)),
  though rank and ability are used; and the manager's match policy field,
  which nothing seems to read ([above](#improvements)).

- **Rationalise the switch names** (Nexxus, 2026-11-19), at some point:
  merge similar switches and groups, with renames and polish. The old
  names stay as aliases (`patch_disc.SWITCH_ALIASES`) so existing build
  lines keep working. Nothing is started.

## Not candidates

- `EVENT/EVENTDATA_TURN.TBB`, `0SYSTEM/SCHEDULE.TBB` and the `CVS/`
  files are development leftovers. The game has no code that reads them.
- Language slot 6 of `MES.PAC` is an unused near-copy of English.
- `CSE/GP_PRACTICEICON.CSP` is empty in PAL but not in the Japanese
  release. PAL loads the per-language `GP_PRACTICEICON0`–`6.CSP`, which
  hold the same icons.
- The Japanese `PLRESOURCESIM.PAC` has no free-agent list: PAL added it.

## Still unknown

- Owner pronouns: whether a message names you as a man without your name's variable or a word the searches covered ([Owner pronouns](#owner-pronouns)).

- Real levels: how much harder the big clubs' matches are to play, and
  whether a corrected main position shows ([Real levels](#real-levels)).

The in-game checks still to make are in each row's status above, and
[`TESTING.md`](../TESTING.md) and [`TODO.md`](../TODO.md#the-lmaster-mod)
hold them as tasks. The open questions behind the candidates:

- Whether the 475 unused combination records play sensibly, and how to
  tell in a match which combination ran
  ([`BPB_FORMAT.md`](BPB_FORMAT.md#still-unknown)).
- Whether the match's two readers of the selection policy were meant to
  read the match policy
  ([`MATCH_PARAMETERS.md`](MATCH_PARAMETERS.md#still-unknown)), and
  which end of a tactics slider is attacking
  ([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#still-unknown)).
- Whether the three short `EDIT_EMBLEM` layer tables lose visible parts
  in the crest editor ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#still-unknown)).
- Which code picks the advisor's intro and the Game Over texts that the
  third tier rewrites ([The text](#the-text)).
- Whether the placeholder text in every language, English included, is ever shown:
  the coach's comments on drills and roles (`MES.PAC` 700:500-1407, 835
  messages such as "CenterAttack LV0", while the Japanese has real text),
  the "test" messages of categories 210-219, and the `DUMMY` lines of
  700:381-400. Searched on 2026-12-10, no reader found (**empirical**,
  a search, not a proof): no data file holds a reference
  (`category << 16 | id`, [`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md))
  to 700:500-1407; the 18 places in `SIMPRG.REL` that open the message
  window on category 700 use the ids 0, 4, 48, 55 and 8000 (the youth
  screen), none of them in the block; and no table of the blocks' base
  ids (500, 510, 520 ...) is in the executable or an overlay. The
  neighbouring comment families (700:1800-5555, the training results and
  the player's strengths) are real English, so this block looks like
  coach text PAL never wired up. Ghidra's decompile of the 43 functions
  of `SIMPRG.REL` that call `WP::CMessageWindow::SetMessage` or
  `SetCategory` (2026-12-10, **inferred**) agrees: they set literal ids
  (0 to 0x4f, 200, 300 + n, 8000 and up for the youth screen, 0x1f60)
  or ids held in a screen's fields, and none does arithmetic that
  reaches 500-1407. Three training screens take their id from a field,
  and each field was followed to its stores: `CTrainingContentsList`
  `+0x428` is 55 plus a menu index, `CTrainingSettingPlate` `+0x14b8` is
  4, and `CTrainingYouthSetting` `+0x908` is 8000 and up. The other
  overlays' loads of 700 are resource ids and a distance constant, not
  message windows. So no code reads the block: it is unused text, so it
  stays untranslated (**inferred**, never tested in the game)
  ([Retail text fixes](#retail-text-fixes)).
- Why Renew Mobile Site was disabled
  ([`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md#still-unknown)).
- Whether the header and the other money screens fit 12 digits of
  euros or pounds ([Wide money](#wide-money)).
- Which preloaded copy of the youth academy's comments the screen reads:
  `retail-text` patches both (`TACTICSLARGE` and `TACTICSMATCHLARGE`), so
  the first test on a disc says ([`TESTING.md`](../TESTING.md)).

## Checking the claims

```bash
python SRC/patch_disc.py switches                  # the editions, groups and switches above
python SRC/schedule.py league DAT/PARAM            # the leagues league-balance rebuilds
python SRC/manifest.py selftest                    # the build manifest: make, show, diff and rebuild
python SRC/sponsortiers.py info DAT                # the sponsor tiers' slices, fees and clubs
python SRC/sponsortiers.py check DAT               # the plan's own rules, both club ranges
python SRC/sponsortiers.py selftest DAT            # the machine code against the plan
python SRC/sponsoreras.py info DAT                 # the sponsors' ratings by era, and the descriptions
python SRC/sponsoreras.py selftest DAT             # the ratings code against the plan, emulated
python SRC/nexxussponsors.py info DAT              # the Nexxus sponsors' records, words and code
python SRC/nexxussponsors.py selftest DAT          # their code emulated, their packs and text built
python SRC/sponsoroffers.py info ISO              # the sponsor-offers and sponsor-shuffle hooks
python SRC/sponsoroffers.py selftest              # the band and the whole shuffle, emulated
python SRC/legendmatch.py info ISO                # the legend-accents hook and its folds
python SRC/legendmatch.py selftest                # the fold against the retail lower-casing, emulated
python SRC/uniform.py keepers DAT/PLAYER           # the keeper kits of kit-standards, before and after
python SRC/clubpresets.py check ISO/DLL/CEDITPRG.REL DAT     # the club-creation presets with the standard
python SRC/clubpresets.py selftest ISO/DLL/CEDITPRG.REL DAT  # patch, decode again, compare
python SRC/p2state.py selftest                     # the state checker for the eras (no state needed)
python SRC/preload.py info DAT                     # the room in the PRELOAD copies --copies fills
python SRC/fontmod.py info ISO/SLES_541.51 DAT/0SYSTEM "RobotoCondensed[wght].ttf"
python SRC/titlebanner.py info DAT/CSE/SC_TITLEBG1.CSP "RobotoCondensed[wght].ttf"
python SRC/credits.py info DAT                    # the lines the credits roll gets
python SRC/intro.py info DAT                      # the intro screens' retail rows
python SRC/posbadges.py info DAT/CSE "RobotoCondensed[wght].ttf"
python SRC/posbadges.py selftest ISO/SLES_541.51
```

`python SRC/regress.py list` shows every check; the ones that cover this
doc are `manifest`, `patch_disc_switches`, `realnames`, `fontmod`, `titlebanner`,
`posbadges`, `posbadges_selftest`,
`sponsortiers_info`, `sponsortiers_check`, `sponsortiers_selftest`,
`nexxussponsors_info`, `nexxussponsors_selftest`,
`clubpresets_info`, `clubpresets_patches`, `clubpresets_check`,
`clubpresets_selftest`, `uniform_keepers` and `p2state_selftest`
(`jp_sponsortiers_info`, `jp_sponsortiers_check` and `jp_uniform_keepers`
for the Japanese data).

`python SRC/p2state.py info|kits|managers <state.p2s>` reads a PCSX2
save state and compares each club of a match with the plans of
`kiteras.py` and `cluberas.py`: its docstring has the options.
