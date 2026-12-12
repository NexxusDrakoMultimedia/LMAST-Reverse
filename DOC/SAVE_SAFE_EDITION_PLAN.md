<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Plan: a save-safe LMASTER edition between lite and full

A plan, agreed by Nexxus on 2026-12-05 ([Decisions](#decisions)),
and built the same day as `--mod lmaster-classic`: the edition's home
is now [`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels), and this
doc keeps the reasoning and the checks still open. Nexxus asked for an edition that
"doesn't break original saves nor stops future saves from being
backwards compatible with original, but adds more than just bugfixes
and cut content" (2026-12-05). It is to be a subset of LMASTER full,
not of max (Nexxus's choice, 2026-12-05), so the difficulty groups
`harder-economy` and `balance` are out of it, and so is
`even-balance` (`start-bottom` and `top-flight-floor`, full's since
2026-12-13, Nexxus's choice).

This doc works out what "save-safe both ways" means for this game,
sorts every switch of `python SRC/patch_disc.py switches` by it, and
proposes the edition. Each switch's own details stay in
[`LMASTER_MOD.md`](LMASTER_MOD.md); the save's layout is in
[`SAVE_FORMAT.md`](SAVE_FORMAT.md). When the plan is agreed, the edition
moves into `LMASTER_MOD.md` and this doc keeps only what is still open.

## What save-safe both ways means

Two directions, both needed:

1. **Retail to mod.** A career saved on the retail disc loads on the new
   edition and carries on: same folder, same layout, and nothing the
   save holds is read differently in a way that breaks it. This is
   already lite's rule ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-lmaster-seed),
   "Which edition a switch goes in").
2. **Mod to retail.** A career saved on the new edition loads on the
   retail disc and plays on. Lite was never judged this way, so its
   switches are checked here too.

What decides it, from [`SAVE_FORMAT.md`](SAVE_FORMAT.md):

| What | Where | Why it matters |
|---|---|---|
| The folder name | `BESLES-54151-Gnnn` (careers), `-C000` (VS data); `MC::CFcEuroIF::initialize`, SLES `0x12ad38` ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#separate-saves-for-a-modded-disc)) | the retail game opens only `-G` and `-C`. `mod-saves` moves full's careers to `-F`, max's to `-M` and VS data to `-V` (`SAVE_LETTERS`), so the new edition must leave `mod-saves` off and keep `-G` and `-C` |
| The header | layout CRC `0xa225` at `+8`, version `0x69` at `+0xc`; the load refuses any other (`SAVEPRG.REL 0x3322c`, `0x3329c`; [`SAVE_FORMAT.md`](SAVE_FORMAT.md#main-file)) | any switch that changes a block's size changes the CRC. `third-tier` grows blocks 2 and 5 (CRC `0x6ca1`, [`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-bigger-save---mod-third-tier)), so neither game loads the other's save |
| The club and player records | block 1 (your club: squad, staff, sponsors, youth, the edit player), block 2 (the other clubs), block 0 (money, date, events and their flags, mail, the random seed) ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-blocks)) | a switch may only store values the other game also accepts: in the retail ranges, and no flag that only the mod clears |
| The schedules and league sizes | block 3 (leagues), block 5's pools (6,240 game records, 1,024 team-stat rows, 1,024 entrants), block 6 (schedule and camps) | the save keeps a season's results by entrant and game; a loaded career builds its fixtures from the disc's schedule data. A disc whose fixtures or league sizes differ from the save's season is the reason `national-cups` left lite ([`LMASTER_MOD.md`](LMASTER_MOD.md#the-lmaster-seed)) |
| The kits and eras | not in the save: a computer club's kit (`pwkTeam_GetUnif`, `0x26e9d8`) and manager (`plOteam_GetManagerNoOffset`, `0x216668`) are worked out at run time from the season (`pwkGen_Keika`) and the disc's tables ([`LMASTER_MOD.md`](LMASTER_MOD.md#club-eras)); your club's kit is saved, as the retail game saves it | a save carries no era, so each disc shows its own kits and managers for the same season. Whether block 2 keeps a copy of a computer club's manager is open ([Still unknown](#still-unknown)) |
| The names | message text in `MES.PAC`, read by id; the save holds the names you type (block 1, `VarBuf` slots 0 and 1) and rebuilds your stadium's name on load (`SAVEPRG.REL 0x32f24`, [`LMASTER_MOD.md`](LMASTER_MOD.md#real-names)) | each disc shows its own names; nothing to break, unless mail or news keep finished text ([Still unknown](#still-unknown)) |

So the rule classic and lite follow ([Decisions](#decisions)):
**no change to the save's layout or folders, no stored value outside the
retail game's ranges, no stored flag that only the mod clears, and no
change to the schedules or league sizes.** Changes to code and disc data
that the save doesn't hold are free.

## The switches, sorted

Three classes:

- **Both ways:** retail saves load in the mod and mod saves load in the
  retail game.
- **One way:** only one direction is safe.
- **Neither:** unsafe both ways, or by design.

"Display", "match code" and "disc data" below mean the switch changes
only what is drawn, how a match plays, or tables the save doesn't hold,
so a save switched between discs just plays by that disc's rules from
then on.

### Lite (every edition)

| Switch | Class | Reason |
|---|---|---|
| camp-types | both ways | a booked camp's type is saved, copied from `CAMP_LIST` at booking ([`CAMP_FORMAT.md`](CAMP_FORMAT.md#editing)). Either way, a camp booked on one disc runs once with the type it was booked with (on retail, a mod booking trains the right camp once) and later bookings use the loaded disc's types |
| camp-cities, camp-santiago, camp-clubs | both ways | disc data (`CAMP_LIST.TBB`, `CAMP_EXPLANE.TBB`) and one loop bound |
| drill-names, retail-text, injury-lines | both ways | text, and a condition line computed from the remaining days and stored nowhere |
| salesman-items | one way (fails the rule) | retail to mod is safe. Mod to retail fails (**confirmed**, 2026-12-05): the special coach's follow-up sets flag 336, the event flags are saved with block 0, and nothing on the retail disc clears 336, so a career saved in the 8 turns after the coach keeps the attack-pattern boost before every match for good on the retail disc ([`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-salesmans-items)). The two items' boosts (the spikes and the headphones) change only code and store nothing new, so they pass. Rare: the coach comes from season 8 |
| training-plan | both ways | the plan is built from the policy when shown; the rows hold retail practices only |
| injury-value | both ways | an injury value of up to 16,001 fits the field and the retail ladder; it only lasts longer |
| injury-row | both ways | a read clamp in `judgeKegaKind`, nothing stored |
| season-status, pr-cycle, overseas-pop, cup-last16 | both ways | code that changes how much of something is earned; the results (tickets sold, popularity, PR success) are in the retail ranges |
| moving-boards | both ways | disc data (`BUILD_STADIUM.TBB`) |
| rested-clubs | both ways | computer clubs' fatigue is clamped lower (500, not 1,000), inside the retail range |
| crest-layers | both ways | **confirmed** (2026-12-05): the save holds your crest built, with its accessories, and every screen and the match draw that; only the club editor looks the layer keys up in `EDIT_EMBLEM.TBB` ([`EMBLEM_DIR.md`](EMBLEM_DIR.md#the-crest-structures)) |
| sponsor-rounding | both ways | a fee is rounded where it is set (`SIMPRG.REL 0x1690c0`, `0x1691c8`, `0x1692d4`); a saved fee is a plain value in range either way |
| rival-manager | both ways | the rival's manager is picked at career start; any of the four is a retail manager |
| press-tendency, computer-subs, match-policy, strong-tactics, through-balls, dribble-touchline, chase-nearest | both ways | match code (the last two `GAMEPRG.REL` only; in lite from 0.8.0, Nexxus's choice, 2026-12-08) |
| pattern-repeats | both ways | match code; it changes the draws of the saved seed `g_gameSeed`, so a career takes another course, which nothing checks |
| vpf-styles, vpf-positions | both ways | the imported player's styles and positions are stored in the retail fields with retail values (13 is "none") |
| injury-lines, sponsor-negotiation | both ways | restorations from the Japanese release's code; the negotiated fee is stored like any fee ([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md)) |
| mobile-site | both ways | **confirmed** (2026-12-05): a booked event is its number in the saved calendar, and the day runs it through `plClubEvent_Execute` without the list the retail disc keeps it off, so a Renew Mobile Site booked on a lite disc runs on the retail disc too ([`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md#the-offer-record-32-bytes)) |
| title-banner | both ways | display |
| credits | both ways | display (message text only) |
| intro | both ways | display (the intro screens' pictures) |

### Full only

| Group | Switch | Class | Reason |
|---|---|---|---|
| `leagues` | third-tier | neither | changes the save's layout (CRC `0xa225` to `0x6ca1`); `save.py convert` carries a retail save over by hand, and no tool goes back ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-bigger-save---mod-third-tier)). It also turns on `mod-saves` |
| `leagues` | league-balance | neither mid-season; open at a season's end | it rebuilds the 22- and 26-club and VS league templates with the same entrants, game days and counts, but other pairings on each day ([`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md#writing)). A career saved mid-season on one disc would meet the other disc's fixture list for the games still to play. Whether a save made between seasons builds its next season from the disc is open |
| `leagues` | national-cups | neither mid-season; open at a season's end | moves the national cups' turns and the national calendar ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)); left lite on 2026-11-21 for this reason |
| `names` | real-names | both ways | text in `MES.PAC` and Bayern's keeper's name in the player database. Open: whether mail, news or a signed player's name are saved as finished text, which would keep the other disc's name in that one place |
| `names` | own-stadium | both ways | a load rebuilds your stadium's name from the saved slot 0 (`SAVEPRG.REL 0x32f24`), so each disc names it its own way |
| `stadiums` | special-stadium | one way | mod to retail is safe (fewer season tickets fit). Retail to mod: the Special stadium holds 100,000, not 110,000, and the season plan allows season tickets up to 80% of capacity ([`ECONOMY.md`](ECONOMY.md#the-season-plan-screens-limits)), so a retail save may hold up to 88,000 (a top club sold that many, [`ECONOMY.md`](ECONOMY.md#season-tickets)) where the mod allows 80,000 |
| `stadiums` | real-grounds | both ways, probably | disc data: the computer clubs' stadium ids and `STADIUM_DATA.TBB`; your ladder (ids 0–101) keeps its capacities. Open: whether block 2 saves a computer club's stadium id |
| `stadiums` | sponsor-boards | both ways | disc data (`BUILD_STADIUM.TBB` boards) |
| `graphics` | realism, modern-font | both ways | display (textures, font) |
| `graphics` | wide-money | both ways | display: the money itself is an s64 and never clamped; the retail disc shows at most £9,999,999,999 of a bigger sum ([`LMASTER_MOD.md`](LMASTER_MOD.md#wide-money)) |
| `eras` | club-eras | both ways, probably | the manager is worked out at each lookup from the season and the code segment's tables; nothing new is stored, and era 0 is the retail manager. A save moved between discs shows that disc's manager for the season. Open: whether block 2 keeps a copy of the manager the game built ([Still unknown](#still-unknown)) |
| `eras` | club-kits | both ways | kits, sponsors and suppliers of computer clubs are worked out in `pwkTeam_GetUnif` from the season and disc data; your club and the rival keep the game's own sponsorship ([`LMASTER_MOD.md`](LMASTER_MOD.md#random-sponsors)). The club-creation presets only change the kit you start with, saved in the retail fields with retail values |
| `eras` | sponsor-eras | both ways | a sponsor's operation rating is rewritten in the copy `plSponsor_GetDb` makes each time the game reads a record, from the season and the code segment; the sponsor table and the save are untouched, so a save moved between discs shows that disc's ratings for the season ([`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-eras)) |
| `sponsor-variety` | sponsor-shuffle | both ways | code that shuffles the offer list whole before the draw (`SIMPRG.REL 0x1689a8`); the sponsors offered are the retail ones, picked by the retail conditions, and nothing new is stored ([`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-offers)). Split from `sponsor-offers` for classic on 2026-12-13 (Nexxus's choice) |
| `players` | legend-accents | both ways | code in the legend check only: it changes which typed name makes a legend, and stores nothing ([`LMASTER_MOD.md`](LMASTER_MOD.md#legend-names-with-accents)). Added 2026-12-13 |
| `players` | player-editor | both ways, to check | the edit player is built in the game's own editor and saved in the same fields a Virtua Pro Football import fills (block 1, [`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-edit-player-from-virtua-pro-football)); the call name is an index into the commentator's list. Not yet seen: such a player on the retail disc |
| `saves` | mod-saves | neither (by design) | it moves the folders, which is its purpose |

### Max only (out: the edition is a subset of full)

For the record, so the choice can be revisited. Most of these store only
values in the retail ranges, so a save would load either way; Nexxus
gave the difficulty switches their own `-M` saves so a career doesn't
move between economies ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#separate-saves-for-a-modded-disc)).
Three store values the retail screens don't allow, so they are one way
at best: `wider-tickets` (ticket prices to £80, retail's plan stops at
£50), `dearer-ads` (an ad budget to £10M, retail's stops at £5M) and
`transfer-fees` (fees to £250M, retail's cap is £120M). `start-bottom`
(in `even-balance` since 2026-12-13, full and max) only sets the
starting world ranking of a new career, a value in range. `sponsor-offers`, `world-standing` and
`transfer-stars` (in `balance` too, Nexxus's choice, 2026-12-11, to put them in the balance group) store
nothing of their own.

## The proposed edition

**Name.** `lmaster-classic`, "LMASTER classic" (Nexxus's choice,
2026-12-05): it plays and saves like the original game. Lite, full and
max keep their names, and the new one sits beside them like "Standard"
would, without implying it is the one to pick by default. The order is
lite, classic, full, max.

**Saves.** `-G` and `-C`, as retail and lite. No `mod-saves`, so no
letter in `SAVE_LETTERS`. The title banner names the edition, so a
player can tell which disc made a save.

**Groups**, all of lite and these from full:

| Group | In classic | Switches |
|---|---|---|
| lite's seven groups | yes | all 31 switches, `sponsor-rounding` with them |
| `names` | yes | real-names, own-stadium |
| `stadiums` | split | real-grounds, sponsor-boards in; special-stadium out (below) |
| `graphics` | yes | realism, modern-font, wide-money |
| `eras` | yes | club-eras, club-kits, sponsor-eras |
| `sponsor-variety` | yes | sponsor-shuffle (added 2026-12-13) |
| `players` | yes | player-editor |
| `full-fixes` | no | salesman-coach (fails the rule, [below](#lite-under-the-new-rule)) |
| `leagues` | no | third-tier, league-balance, national-cups |
| `saves` | no | mod-saves |

That is 31 lite switches and 10 from full: 41 of full's 47. The six
left out are `third-tier`, `league-balance`, `national-cups`,
`special-stadium`, `salesman-coach` and `mod-saves`.

**What needs splitting.** Editions are lists of whole groups
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)), so:

- `special-stadium` left `stadiums` for a group of its own,
  `stadium-capacity` (full and max); `stadiums` keeps real-grounds and
  sponsor-boards. It stays out of classic (Nexxus's choice,
  2026-12-05). `real-grounds` used to turn `special-stadium` on, only
  so that Camp Nou, on the Special stadium's ids, showed 100,000; it no
  longer does, so on classic Camp Nou holds the retail 110,000.
- No switch needs cutting in two. `club-eras` and `club-kits` take the
  third tier's clubs only when `third-tier` is on, so without it they
  build as they do today. `third-tier`'s parts (the bigger save, the
  menu, the schedules) all need the bigger save, so none can go in alone.
- `league-balance` and `national-cups` change no save data themselves;
  they are out because of when a save is switched, and stay out even if
  a save switched between seasons would work (Nexxus's choice,
  2026-12-05).

**Moving on to full.** A classic career is a retail-layout save in `-G`, so
it goes to full as a retail one does: `save.py convert` to the bigger
save and `save.py rename` to `-F`
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#separate-saves-for-a-modded-disc)).

**Built** (2026-12-05): `CLASSIC_GROUPS` and the `lmaster-classic`
entry of `EDITIONS` in `patch_disc.py`; `edition_title` gives
"Classic", which the title banner shows. Classic needs `--copies` and
`--dat` like full, for the real names, the kits and the grounds. Left
is the release wiring in the LMASTER-Mod repository (a fourth patch
and manifest).

## Decisions

Nexxus's choices, 2026-12-05:

1. The rule above ("no change to the save's layout or folders …") is
   classic's rule.
2. Lite follows it too: lite and classic are both save-safe both ways.
   Lite's own rule asked only that a retail career carry on under it;
   now a career saved on a lite disc must also load and play on the
   retail disc. This is recorded with lite's rule in
   [`LMASTER_MOD.md`](LMASTER_MOD.md#the-lmaster-seed) ("Which edition
   a switch goes in"). It put three lite switches to the test; traced
   on 2026-12-05, `mobile-site` and `crest-layers` pass and
   `salesman-items` fails for its special-coach part
   ([below](#lite-under-the-new-rule)).
3. The name is classic.
4. `special-stadium` is out.
5. `league-balance` and `national-cups` are out.
6. A later switch that is safe both ways goes into classic by default
   (and so into full and max too).

## Lite under the new rule

The three lite switches the both-ways rule put in question were traced
in the code on 2026-12-05 (the details are in each format doc):

| Switch | Result |
|---|---|
| `mobile-site` | passes: a booked event runs on any disc |
| `crest-layers` | passes: the built crest is saved and drawn as saved |
| `salesman-items` | failed, for the special coach only: flag 336 is saved and the retail disc never clears it. Split on 2026-12-05 |

`salesman-items` held three independent fixes: the special coach's
training (flag 336 and its two table pairs, and event 190's handler),
the spikes' boost and the headphones' boost. Only the first stores
anything the retail disc can't handle, so it was split off (Nexxus's
choice, 2026-12-05): `salesman-items` keeps the two items in lite, and
the coach is `salesman-coach`, in the new full-only group `full-fixes`,
since full's careers have their own saves. Classic leaves `full-fixes`
out, as it holds only fixes that fail the rule
([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

## Checks in the game

None of the "both ways" claims for a mod save on the retail disc has
been seen. The key one is the first. All use the folder card, the classic
disc (`LMAST-test-classic2.iso`, [`TESTING.md`](../TESTING.md#lmaster-classics-saves))
and the untouched retail disc.

1. **A classic save on the retail disc** (the key check). On a classic disc,
   start a career, play into the season (past a league game day, with a
   PR event booked and money above £9,999,999,999 if it can be set with
   the save editor), make an edit player in the editor at the year
   start, and save. Load it on the retail disc: it must be listed, load,
   and play several turns and a match; then save and load again on
   classic.
2. **A retail save on the classic disc.** Load a mid-season retail career
   (Nexxus's `G` saves), play to the season's end and the next year
   start, save, and load again.
3. **A lite save on the retail disc**, the same as check 1 on a lite
   disc, since lite now promises it too.

Offline, a classic save is checked with `save.py info`: its folder must be
`-G` and its layout CRC `0xa225`.

## Still unknown

- Whether block 2 keeps a computer club's manager (the PlMinfo whose
  first u32 is unknown, [`SAVE_FORMAT.md`](SAVE_FORMAT.md#still-unknown))
  or stadium id, which `club-eras` and `real-grounds` would then write.
- Whether mail, news or a player's name are saved as finished text,
  which would keep `real-names`' names on the retail disc in those
  places.

## Checking the claims

```bash
python SRC/patch_disc.py switches
python SRC/save.py blocks
python SRC/save.py info <card>/BESLES-54151-G000
python SRC/snr2.py dis ISO/DLL/SAVEPRG.REL 0x33200 48 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis initialize__Q22MC9CFcEuroIF
```
