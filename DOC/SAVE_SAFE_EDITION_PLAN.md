<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Plan: a save-safe LMASTER edition between lite and full

A plan for review, nothing built. Nexxus asked for an edition that
"doesn't break original saves nor stops future saves from being
backwards compatible with original, but adds more than just bugfixes
and cut content" (2026-12-05). It is to be a subset of LMASTER full,
not of max (Nexxus's choice, 2026-12-05), so the difficulty groups
`harder-economy` and `balance`, and the planned `start-bottom` switch
meant for `balance`, are out of it.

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

So the rule this edition would follow, offered for Nexxus to approve:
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
| salesman-items | one way, probably | retail to mod is safe. Mod to retail: the special coach's follow-up sets flag 336, and its "worn off" event 188 clears it 8 turns later through the switch's event table and check pair (`SIMPRG.REL 0x1d8cf0`, `0x1d92a8`; [`EVSDATABIN_FORMAT.md`](EVSDATABIN_FORMAT.md#the-salesmans-items)). A save made in those 8 turns and loaded on retail would keep flag 336 set, and retail's boost for it (`0x21070c`, abilities 59–63) has nothing to clear it. Needs a read of where flags 331–336 live in the save ([Still unknown](#still-unknown)). Rare: the coach comes from season 8 |
| training-plan | both ways | the plan is built from the policy when shown; the rows hold retail practices only |
| injury-value | both ways | an injury value of up to 16,001 fits the field and the retail ladder; it only lasts longer |
| injury-row | both ways | a read clamp in `judgeKegaKind`, nothing stored |
| season-status, pr-cycle, overseas-pop, cup-last16 | both ways | code that changes how much of something is earned; the results (tickets sold, popularity, PR success) are in the retail ranges |
| moving-boards | both ways | disc data (`BUILD_STADIUM.TBB`) |
| rested-clubs | both ways | computer clubs' fatigue is clamped lower (500, not 1,000), inside the retail range |
| crest-layers | open | disc data (`EDIT_EMBLEM.TBB`), but if your crest is saved as preset and layer keys, a crest made with one of the mended keys 4–11 of tables 93, 101 or 105 would be drawn from the short retail table on the retail disc ([`EMBLEM_DIR.md`](EMBLEM_DIR.md)). How the save holds your crest isn't traced |
| sponsor-rounding | both ways | a fee is rounded where it is set (`SIMPRG.REL 0x1690c0`, `0x1691c8`); a saved fee is a plain value in range either way |
| rival-manager | both ways | the rival's manager is picked at career start; any of the four is a retail manager |
| press-tendency, computer-subs, match-policy, strong-tactics, through-balls | both ways | match code |
| pattern-repeats | both ways | match code; it changes the draws of the saved seed `g_gameSeed`, so a career takes another course, which nothing checks |
| vpf-styles, vpf-positions | both ways | the imported player's styles and positions are stored in the retail fields with retail values (13 is "none") |
| injury-lines, sponsor-negotiation | both ways | restorations from the Japanese release's code; the negotiated fee is stored like any fee ([`SPONSOR_NEGOTIATION.md`](SPONSOR_NEGOTIATION.md)) |
| mobile-site | open | retail to mod is safe. Mod to retail: Renew Mobile Site booked and saved before it runs. Retail clears the event's flag in `plClubEvent_GetList` (`0x20e868`, [`CLUBEVENT_FORMAT.md`](CLUBEVENT_FORMAT.md#the-offer-record-32-bytes)); whether a booked event 37 still runs on retail isn't traced |
| title-banner | both ways | display |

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
(planned for `balance`) only sets the starting world ranking of a new
career, a value in range.

## The proposed edition

**Name.** Nexxus's choice. Lite, full and max keep their names, and
the new one should sit beside them like "Standard" would, without
implying it is the one to pick by default (Nexxus, 2026-12-05). This
plan uses **classic** (`lmaster-classic`, "LMASTER classic") as a
working name: it plays and saves like the original game. Other
options: `lmaster-plus` (lite and more), `lmaster-select` (a chosen
part of full) or `lmaster-core`. The order would be lite, classic,
full, max.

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
| `eras` | yes | club-eras, club-kits |
| `players` | yes | player-editor |
| `leagues` | no | third-tier, league-balance, national-cups |
| `saves` | no | mod-saves |

That is 31 lite switches and 10 from full: 41 of full's 46. The five
left out are `third-tier`, `league-balance`, `national-cups`,
`special-stadium` and `mod-saves`.

**What needs splitting.** Editions are lists of whole groups
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)), so:

- `special-stadium` leaves `stadiums` for a group of its own (or one
  with the other full-only switches); `stadiums` keeps real-grounds and
  sponsor-boards. Its classing is one way, not neither, so the other
  choice is to keep it in classic once the [in-game check](#checks-in-the-game)
  shows how a retail save with more than 80,000 season tickets behaves.
- No switch needs cutting in two. `club-eras` and `club-kits` take the
  third tier's clubs only when `third-tier` is on, so without it they
  build as they do today. `third-tier`'s parts (the bigger save, the
  menu, the schedules) all need the bigger save, so none can go in alone.
- `league-balance` and `national-cups` change no save data themselves;
  they are out because of when a save is switched. If the check at a
  season's end passes, they could join classic with an install note
  ("change discs only between seasons"); that is Nexxus's call.

**Moving on to full.** A classic career is a retail-layout save in `-G`, so
it goes to full as a retail one does: `save.py convert` to the bigger
save and `save.py rename` to `-F`
([`SAVE_FORMAT.md`](SAVE_FORMAT.md#separate-saves-for-a-modded-disc)).

**Building it, later** (not done in this plan): a `CLASSIC_GROUPS` list and
an `EDITIONS` entry in `patch_disc.py` (with `edition_title`,
`mod_names` and the title banner's edition text), the regression check
`patch_disc_switches` blessed again, `INSTALL.md`'s editions line,
`LMASTER_MOD.md`'s edition table, `TESTING.md`'s checks below, and the
release wiring in the LMASTER-Mod repository (a fourth patch and
manifest). Classic needs `--copies` and `--dat` like full, for real names,
the kits and the grounds.

## Choices for Nexxus

1. The rule above ("no change to the save's layout or folders …"):
   adopt it as the edition's rule, as lite has its own?
2. The name.
3. `special-stadium`: out of classic, or in after the check.
4. `league-balance` and `national-cups`: out, or in with "change discs
   only between seasons" if that check passes.
5. Whether a later switch that is safe both ways goes into classic by
   default (and so into full and max too), or only when chosen.

## Checks in the game

None of the "both ways" claims for a mod save on the retail disc has
been seen. The key one is the first. All use the folder card, the classic
disc and the untouched retail disc.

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
3. **A season's end.** Save one turn before the season ends on one
   disc, play through the year end on the other, and look at the new
   season's fixtures. This decides `league-balance` and `national-cups`
   (on a full disc, as classic doesn't hold them).
4. **The Special stadium.** A retail save with the Special stadium and
   more than 80,000 season tickets, loaded on a disc with
   `special-stadium`: what the season plan screen shows, and the crowd
   at the next home game.
5. **A mended crest layer.** A crest made on classic with one of the keys
   `crest-layers` brings back, loaded on the retail disc (once the
   layer that the key turns into is known, [`EMBLEM_DIR.md`](EMBLEM_DIR.md)).

Offline, a classic save is checked with `save.py info`: its folder must be
`-G` and its layout CRC `0xa225`.

## Still unknown

- Where the event flags 331–336 are saved, and so whether a classic save
  made in the 8 turns after the special coach's follow-up keeps the
  attack-pattern boost forever on the retail disc (`salesman-items`).
- Whether a Renew Mobile Site booked on classic runs on the retail disc
  (`mobile-site`).
- How your crest is saved, and so whether `crest-layers` can show
  differently on the retail disc.
- Whether block 2 keeps a computer club's manager (the PlMinfo whose
  first u32 is unknown, [`SAVE_FORMAT.md`](SAVE_FORMAT.md#still-unknown))
  or stadium id, which `club-eras` and `real-grounds` would then write.
- Whether mail, news or a player's name are saved as finished text,
  which would keep `real-names`' names on the retail disc in those
  places.
- Whether a career saved at a season's end builds the next season's
  fixtures from the disc it is loaded on.

## Checking the claims

```bash
python SRC/patch_disc.py switches
python SRC/save.py blocks
python SRC/save.py info <card>/BESLES-54151-G000
python SRC/snr2.py dis ISO/DLL/SAVEPRG.REL 0x33200 48 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 dis initialize__Q22MC9CFcEuroIF
```
