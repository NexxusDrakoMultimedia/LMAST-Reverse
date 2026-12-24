<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Testing in the game

Every check here needs a person playing the game in PCSX2: seeing that
an edit shows on screen, reading what a screen says, or hearing how
something sounds. The tools can prove that a file is written correctly,
but not that the game does what we think with it. Anyone with the game
and PCSX2 can help, and no code is needed.

**The goal:** every edit and switch is seen working in the game. A
check is done when someone has played it and the result is in the doc
it links.

The checks are grouped by the goals of [`TODO.md`](TODO.md), in its
order, so you can see what each one proves.

## How to take part

1. **Pick a check** below. Each says what to build and what to look
   for. Checks marked *short* take one match or a few screens; the
   others need part of a season or more.
2. **Build the disc.** You need your own copy of the game, dumped to
   match the Redump image ([`INSTALL.md`](INSTALL.md) shows how to check
   it). Make the edit with the mod editor and use File > Build disc
   ([`USAGE.md`](USAGE.md)), or run the command the check gives. A
   check that names the Max, Classic or Japanese Max disc means that
   edition of the released LMASTER Mod, and one that names an
   `LMAST-test-*.iso` means a disc you build yourself: both are under
   [the test discs](#the-test-discs), and the Discord can help. Game
   data is never shared, so each tester makes their own disc. What each LMASTER switch does is in
   [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md).
3. **Play it** and note what you see. A screenshot (F8 in PCSX2) or a
   save state helps, and for numbers a save state is best: the exact
   value can be read from it.
4. **Report it**: open an
   [issue](https://github.com/NexxusDrakoMultimedia/LMAST-Reverse/issues)
   or post on the [LMAST/SFCC English Fan
   Discord](https://discord.gg/7DNrGye9TZ) with what you changed, what
   you saw and the date. "It didn't work" is a result too: say what
   showed instead.

Use a separate memory card or the `--mod-saves` switch for test discs,
so a test can't touch a career you care about
([`INSTALL.md`](INSTALL.md)).

## How results are recorded

The result goes into the doc the check links, as "Tested in PCSX2" (or
"by ear") with who saw it and the date, for example "Nexxus's report,
2026-10-27". People are credited by the name they choose in
[`CONTRIBUTORS.md`](CONTRIBUTORS.md). The check then moves to the
"Tests in PCSX2" section of [`DONE.md`](DONE.md) as a short entry. A check
that is only partly done stays here, reworded to what is left.

A new check goes here when a tool can make an edit the game hasn't been
seen to take. It goes under the goal it serves, and the question behind
it stays in its doc's "Still unknown" list.

## The test discs

Most open checks use the released LMASTER Mod, 0.11.0 or later, so
there is nothing special to build: apply the edition's patch to your
own disc ([`INSTALL.md`](INSTALL.md)). PCSX2 treats each disc as a new
game, with its own settings and states; use a separate memory card for
them.

| Disc | What it is | For |
|---|---|---|
| the Max disc | LMASTER Max 0.11.0 for the PAL release | every PAL check that needs a switch |
| the Classic disc | LMASTER Classic 0.11.0 for the PAL release | the saves that must load on the retail disc, and the lite switches that max's `fresh-clubs` would hide |
| the Japanese Max disc | LMASTER Max 0.11.0 for the Japanese release | every Japanese check that needs a switch |
| `LMAST-test-launcher.iso` | the retail disc with `--mod launcher` only | the developer launcher's entries |
| `LMAST-test-patterns.iso` | LMASTER max with `force-patterns` | [the unused combinations](#parameters) |

Nexxus's own Max disc is the Max Nexxus build, Max with the
`nexxus-streams` group: on it the rival is The FRC and your stadium
Nexxus Drako Multimedia Arena
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-drako-streams)). The
checks are the same on both.

The last two discs hold test tools, which no edition includes, so
build them when you want those checks:

```bash
python SRC/patch_disc.py patch "<the PAL image>" LMAST-test-launcher.iso --mod launcher
python SRC/patch_disc.py patch "<the PAL image>" LMAST-test-patterns.iso --mod lmaster-max,force-patterns --copies --dat DAT --realism ../LMAST-Realism --font "../LMASTER-Mod/fonts/RobotoCondensed[wght].ttf" --logos ../LMASTER-Mod/logos --test-build
```

On a released disc every computer club is in era 0 in the first
season, and a third of them move on at the start of each season after
it, so a check of the club or kit eras starts in the second season. To
see era 1 from the first season, build the edition yourself with
`--eras-offset 2 --test-build` (two thirds of the clubs start in era 1,
and the title banner reads TEST BUILD). Don't use `--skip-tutorial`:
it skips the opening playoffs.

The older test discs named in results below and in the docs (such as
`LMAST-test-omnibus2.iso`) are gone; 0.11.0 replaces them.

A check that needs an edit from the mod editor, or a single switch on
its own, still names its own build.

A Japanese build finds Noto Sans JP for `modern-font` in the
system's fonts (or pass `--font-jp`).

## The starting season

What these prove: the state a new game begins in (schedules, division
sizes, club lists, squads and free agents) plays on normally.

- [ ] A smaller first division (France at 18, from the Season tab) and
      two nations changed in one build; only England at 22 is tested
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#where-the-clubs-come-from))
- [ ] The Club ranking tab (for example `rank:7:31=3`), and a resized
      league's added ranking rows (England at 22), each played to the
      end of the first season and read with `save.py clubs`
      ([`PARAM_DIR.md`](DOC/PARAM_DIR.md#club_rank_systemtbb-the-club-rankings-tables))
- [ ] The National calendar tab: the World Cup squads called up a turn
      earlier (`3:88:callup=0 3:87:callup=1 3:87:finals=1`, a season
      starting in 2009), alone and with `--mod national-cups`
      ([`PARAM_DIR.md`](DOC/PARAM_DIR.md#schedule_listtbb-the-national-team-calendar))
- [ ] A save from the Regulations tab (the same edit from
      `regulation.py set` is tested)
      ([`REGULATION_FORMAT.md`](DOC/REGULATION_FORMAT.md#editing))
- [ ] A `CLUBRESULT.TBB` edit: a cup given a third-place match shows
      "3rd"/"4th" on the end of tournament screen
      ([`CLUBRESULT_FORMAT.md`](DOC/CLUBRESULT_FORMAT.md#editing))
- [ ] Squad ages: a career started without the tutorial skip, with Van
      der Sar (Manchester slot 0) at 16 in the mod: 16 means the skip
      adds the year
      ([`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md#oteammembertbb))
- [ ] A club from outside the leagues (team 245 on, the rest of Europe
      and beyond) swapped into a league with `initteam.py swap`: whether
      it plays its league games
      ([`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md#swapping-clubs))
- [ ] The Nations & stadiums tab: one nation edit (`setnation`) and one
      stadium edit (`setstadium`), neither checked in the game yet
      ([`INITTEAM_FORMAT.md`](DOC/INITTEAM_FORMAT.md#stadium_datatbb-stadiums))
- [ ] Transfer List bands: free agents set just inside and just outside
      the rank band of a club above the lowest rank, seen on its
      Transfer List (only a new club's band is tested)
      ([`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows))

## Data

What these prove: edits to players, kits, crests, stadiums, tours and
the other records show in the game as the editor says they will.

- [ ] *Short.* A main-position change with `pbdata.py --sles` on its own
      (rank edits are tested) ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md))
- [ ] Kits: an edit to only one licensed-kit descriptor copy, to tell
      which one a match reads; whether screens outside a match show
      your club's stored keeper kit; and whether anything reads a
      licensed club's own `UNIFORM_LIST.TBB` row (edit only that row)
      ([`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#still-unknown),
      [`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#editing))
- [ ] Kit style: outfield gloves on a player with `gloves` 1–4 in a
      career match between November and March (not in VS), and the cap
      on an edit player made with the GK Style page's Hat, in the
      editor's preview and in a match
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#kit-style))
- [ ] *Short.* The Crests tab's other tables (only the starting crest
      is tested): one edit each to a preset's position, a layer record
      and a flag crest placement, seen in the club editor's crest and
      flag screens, and a crest part's `rev` set to 1 to see what it
      does (mirrored is the likely reading)
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#editing))
- [ ] *Short.* The Player editor tab: an edit to `EDIT_PLAYER.TBB`
      shows on a player made in the game's player editor, for example
      table 15's {min, max} for one ability raised to {90, 90}, so every
      new player gets 90 there
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#edit_playertbb))
- [ ] *Short.* The player editor's items (any disc that reaches the
      editor, such as the Max disc): make one player
      in the default outfit and one with the Artificial brain on the
      head (slot A), the rest left as they start. The code reads it that
      the brain player's understandings (the system, tactic and
      attack-pattern abilities) all show 99, and the default player's
      come out at 51–80. Say what each player's understandings show
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-items))
- [ ] *Short.* Potential and the starting abilities: in a career on
      the retail disc, save a state (any slot) while a computer club's
      player is on screen, for example T.Langerak (id 11605) or Lionel
      Messi (4115), and say which slot and which player. The state's
      three experience values per ability (current, growth limit, cap)
      are compared with the prediction: the cap is the database level
      moved by the potential's fixed offsets, the limit 87% of it, the
      current value lower by the age's S value. Nothing needs to be
      looked at in the game
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#potential-and-the-starting-abilities))
- [ ] The Player links tab: one edit
      ([`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#writing-the-streams))
- [ ] The Tours, Tactics and Comments tabs: one edit from each (a tour
      opponent, a preset's formation, a manager comment cell)
      ([`PARAM_DIR.md`](DOC/PARAM_DIR.md),
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-detail-screen-comments))
- [ ] *Short.* The Stadiums tab: one stadium built like another (for
      example a small club's ground built like 99, the `ho04a` bowl) and
      one of its boards changed, on a test disc built from the editor
      (File > Build disc); play a match there, with and without LMASTER
      full ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#editing))

## Parameters

What these prove: what the match reads from its parameters, and how the
match AI behaves.

- [ ] The match policy, `--mod match-policy` (the Max disc,
      which also has `strong-tactics`): give a computer club's manager
      match policy 0 ("act boldly") and then 7 ("rarely change") in the
      editor, play a match against it while behind or ahead late, and
      see whether its tactics changes and substitutions follow (policy
      0 should change more and take more players off). By eye the
      managers' changes vary (Nexxus's report, LMASTER Mod 0.9.0 max,
      2026-12-14); setting the policy tells the two apart
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#the-developers-staff-editors))
- [ ] *Short.* The coach's training plan, `--mod training-plan`, for the
      man-marking policy: give your club's coach training policy 3
      (man-marking), open the Training screen and let the coach make the
      plan; it should show covering, pressing, speed and stamina (the
      condition policy's new plan is seen, Nexxus's 0.7.0 report,
      2026-12-05) ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [ ] The combinations the retail game never loads,
      `--mod pattern-variants,basic-combinations` (lite since
      2026-12-20, so every edition), with PCSX2's PINE
      on and no EE overclock. Start the match from a memory-card save
      or a state taken in the club menus, never from a state taken in
      a match (the records are chosen at match setup). Match setup
      must never hang.
      1. At kick-off and again after half-time, run
         `python SRC/combiwatch.py show pine`. The computer club's three
         pattern records should be three different patterns, some odd
         (an alternative, "variant 1"); patterns 17–19 only as 316, 332
         and 348; never 382. Each club's basic records may include
         11, 20, 21, 42–45, 48, 50, 51 and 57, marked "in no set", and
         no others so marked. Your own club's patterns should all
         be even, as on the retail disc. If none of this holds, the
         patch didn't take: stop.
      2. For the whole match run `python SRC/combiwatch.py watch pine`.
         When an odd pattern record or a basic record marked "in no
         set" starts, look at the screen at that clock time: do the
         players run to sensible attacking spots (nobody running back,
         out of play or in circles), does the pass or cross go to a
         runner, and does play carry on normally within about 10
         seconds? For 77, 109, 173, 205, 301, 381, 477, 493, 509 and
         525, watch the fourth player `watch` lists: does he stand idle?
         The eight from 42 on have repaired scripts, new on 2026-12-24
         and not seen in the game yet, so they matter most. Each move is
         described in
         [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#the-repaired-combinations).
         If a player runs back with the ball, or the combination
         cutscene shows no name, save a state at once and note the slot.
      3. Note for each such record how often it started, whether it
         looked right, and the clock times. The low basic records are
         rare, so a few matches' tallies help.
      Play on `LMAST-test-patterns.iso`, a max test disc with
      `--mod force-patterns`, which tries attack patterns ten times as
      often, without the roll and wherever the ball is, so they should
      start several times a match
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)). At full time
      `watch` also prints each club's pattern tries, how many got to the
      roll and how many started; note those three numbers too. A match
      on a disc without the switch (the Max disc) gives the
      same numbers for the game as it plays. First match on it
      (Nexxus's report, 2026-12-20): alternative 141 played normally,
      the first seen; that version of the switch still started only a
      few patterns a match, because nearly every try failed the zone and
      slot test, so it now skips the zone (rebuilt 2026-12-20). On the
      rebuilt disc the same night patterns started 18 times in a match,
      and alternatives 141 and 157 looked right. Cleared so far: basic
      11, 21 and 34; alternatives 141 and 157. A flank pattern (LS or
      RS) that starts outside its zones on this disc and kicks out of
      play is the switch, not the record: judge only what a move does
      when it starts on its own wing.
      One match is done (Nexxus's report, 2026-12-05, on
      `LMAST-test-alltests.iso`, which has every candidate switch and
      no test tools): basic records 11, 21 and 34 played normally and
      setup never hung, but no alternative pattern started. More
      matches are needed for the alternatives. That disc still had the
      11 basic records taken out later that day; the chase disc has only
      the 11 that stay. A second match (Nexxus's report, 2026-12-20, on
      `LMAST-test-omnibus2.iso`): record 21 played normally and setup
      never hung, but the computer club (team 120), holding only
      alternatives, started no attack pattern all match, and nor did
      Liverpool or AC Milan, the clubs with the highest pattern
      parameters, in a VS match between the two on the computer. In a
      later career match Mainz (team 101) started PO02's base move at
      86:27, the first attack pattern seen from a computer club, while
      holding its variant 1 at kick-off. Next time run `show` after
      half-time too, to see which variant the club holds then
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations)).
      PINE serves one client
      at a time: stop `watch` before running `show` at half-time
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-unused-combinations))
- [ ] By eye: what the four dribble styles look like. Give players
      `dribble_style` 0, 1, 2 and 3 (People tab, "Personality and
      condition") and describe how each dribbles in a match
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#the-tendencies))
- [ ] Match bugs, caught as save states (the retail disc will do; the
      bugs are in the retail game). When one happens, pause and save a
      state to its own slot straight away, then note the slot, the match
      and what was happening. The bugs are listed in
      [`TODO.md`](TODO.md#the-lmaster-mod) under "Bugs and ideas
      reported in play". The most useful is the stuck ball, since it
      lasts: a ball that has stopped moving in open play, with no player
      going to it (Nexxus's report, 2026-12-19, of how it looks),
      ideally still stuck when you save. A
      state taken just after a wrong-side receiver pick, a backwards
      sprint with the ball in the attacking third, or a throw-in to the
      player in front that dribbles it out also works. Report the slot:
      the ball carrier's and the team's AI state can then be read from
      the state's memory
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md)). Nexxus sent four
      on 2026-12-04, kept in PCSX2's `sstates/kept` folder: a
      combination (read: [`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#tested-in-pcsx2)),
      a wrong receiver and a backwards run (both saved a little late),
      and the ball rolling out of touch. The backwards run's state came
      after the ball was lost, so its cause was gone: pause the moment
      the carrier turns back, while he still has the ball. Three more
      came on 2026-12-05 (a backwards run and two throw-ins out of play,
      read: [`MATCH_AI.md`](DOC/MATCH_AI.md#tested-in-pcsx2)). Still
      wanted: a stuck ball; two or three states 0.5 to 1 s apart while
      a carrier runs back toward his own goal; and a throw-in saved the
      moment the receiver has the ball, before his first touch, plus one
      a few frames later

## Text

What this proves: how a message's control bytes show on screen.

- [ ] By eye: whether a raw line break in a message (`{lf}` in
      `mbb.py`'s output, 4,129 in the European languages) breaks the
      line on screen
      ([`MBB_FORMAT.md`](DOC/MBB_FORMAT.md#other-control-bytes))

## Graphics and sound

What these prove: the pictures and sounds written to a disc, and the
widescreen patch, work in the game.

- [ ] By ear: the commentary (`BC_ENG`), the tannoy (`JYONAI_A`) and
      `MAP01` ([`AUDIO_DIR.md`](DOC/AUDIO_DIR.md#still-unknown))


## Playing a mod

What these prove: a modded disc keeps its own saves, and the save
editor's edits load in the game.

- [ ] *Short.* A `--mod-saves` disc writes its VS data to
      `BESLES-54151-V000`, and an LMASTER full disc its careers to
      `-F000`
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#separate-saves-for-a-modded-disc))
- [ ] Save editor step 4: load an edit made through the editor itself
      (not `save.py set`) on each page it has not been seen on. Already
      seen in the game: money, club status and rank, the season plan, a
      player's fatigue, condition, motivation and abilities, a manager's
      dissatisfaction, a coach's abilities, pair combinations and
      another club's friendship and rank. Still to load: the Squad
      page's age, salary, contract years, injury value, captain and
      keyman experience and the two policy points, the Edit player
      page, and the Candidates page's turns left (a candidate set to 2
      turns should leave the list two turns later)
      ([`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md#steps),
      [`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [ ] *Short.* An LMASTER full or max career edited in the save editor
      loads: open a `-F` or `-M` save (the title says "LMASTER full/max
      save"), change the money on the Club page, File > Save to new slot,
      then load the new slot on the same disc and look at the money. The
      Japanese release's third tier too, if a Japanese full or max disc
      is at hand
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#the-bigger-save---mod-third-tier))
- [ ] *Short.* A Japanese career edited with `save.py --iso ISO_JP`
      loads in the game. On a copy of your card, take a
      `BISLPM-66316-G000` career's main file out, change its money and
      put it back:

      ```bash
      python SRC/ps2mc.py get Mcd001.ps2 BISLPM-66316-G000/BISLPM-66316-G000 g000.bin
      python SRC/save.py set g000.bin edited.bin money=123456 --iso ISO_JP
      python SRC/ps2mc.py put Mcd001.ps2 Mcd001-edited.ps2 BISLPM-66316-G000/BISLPM-66316-G000=edited.bin --touch
      ```

      Load the career from `Mcd001-edited.ps2` on the retail Japanese disc
      and say what the money shows (the same edit on PAL showed
      123,456, [`PS2MC_FORMAT.md`](DOC/PS2MC_FORMAT.md#writing)). A player's age
      (`3:age=30`) can go in the same edit. The save editor's side of
      the same question is under [the Japanese
      release](#the-japanese-release)
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#the-japanese-release))
- [ ] *Short.* A career saved on LMASTER 0.10.0 loads on 0.11.0 of the
      same edition: load it from the memory card (not a save state, which
      brings back the old disc's code), play a few turns, save and load
      again. None of 0.11.0's changes stores anything new in a save, but
      nobody has tried it yet. Use a copy of the card
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#still-unknown))
- [ ] The manager's Special Mention texts for dissatisfaction kinds 0–3,
      a save edit per kind
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#still-unknown))
- [ ] *Short.* `pmplayer.py check` on a career saved after importing the
      edited V. Drake with `--mod vpf-styles` (`LMAST-vpftest.ps2`)
      ([`PMPLAYER_FORMAT.md`](DOC/PMPLAYER_FORMAT.md#tested))

## The LMASTER Mod

What these prove: each switch does in the game what
[`LMASTER_MOD.md`](DOC/LMASTER_MOD.md) says it does, and every
edition plays through a season.

### LMASTER classic's saves

Use the Classic disc ([the test discs](#the-test-discs)) and keep
the untouched retail disc to hand. Both use the same memory card. The
results go into
[`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md#checks-in-the-game).

- [ ] **Camp Nou at 110,000** on the Classic disc: Barcelona's ground
      is the `ho04a` bowl and shows 110,000, as the Special stadium
      holds without `special-stadium`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#stadiums))

### Economy and balance

- [ ] The rest of the `--mod balance` switches, `injury-lines`,
      `injury-value` and `pr-cycle`, on a `--mod lmaster-max` disc: each
      row marked "not checked in the game" in
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements) (the injury
      lines in the other four languages, a fee above £120M, `fanbase`'s crowds, TV offers
      and big-fanbase merchandise, the tours' cost; `transfer-fees`' fee
      tiers at the low end, `pr-costs`, lower merchandise income and
      `slow-reputation` after a win are seen, and the camps' cost,
      Nexxus's 0.7.0 report, 2026-12-05; the English injury lines,
      `injury-odds`' long injuries and the cut fee tiers, Nexxus's 0.9.0
      reports, 2026-12-14 and 15). Overseas bases: setting one up
      costs twice as much, but the investment and upkeep seemed
      unchanged, where the code doubles all three; note one region's
      set-up, investment step and upkeep at a level, with the figures
      retail shows for the same, so the two can be compared.
      `slow-reputation`'s final-place half: a save from just before a
      season's end and one from just after. The world ranking follows
      points from final places, not the status
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [ ] `--mod slow-reputation`'s cascade (max, `balance`): an off
      year should cost your club rank. Save states before and after a loss (the
      status should fall by about the win's size against an equal
      club), and before and after a year end (it should fall by
      1,536 before the final places' points). When your club falls,
      the rival's "World-class" or better text on its Information
      screen should stay
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [ ] `--mod top-flight-floor` (full and max, `even-balance`): after a season's end,
      the clubs promoted to a first division should stay nearer their
      division's level. Just after a year end, a first division's
      bottom clubs should show a higher standing on their Information
      screen than the same clubs do on a retail disc. Over a few
      seasons, note how often a promoted club goes straight back down
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [ ] `--mod full-growth` (max, `balance`): a young player trained for
      a season or two should pass the level a retail disc stops him at
      (87% of his ceiling), and a rapid improvement should be able to take an
      ability past his ceiling. Save states before and after a training
      week: an ability's experience may now pass its growth limit
      (`PlPinfo +0xa` against `+0xc`, [`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md)).
      Late in a career (`mDifficulty` 8 or more), a rank-31 club should
      play noticeably stronger than on a retail disc
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [ ] *Short.* `--mod real-levels` (max, `balance`), in a new career:
      Barcelona's Lionel Messi and Manchester United's Cristiano Ronaldo
      should open normally on their detail pages, with bars well above a
      retail disc's. A.Kerzhakov (Russia) should be listed as a forward,
      where the retail game has him as a centre back; no main position
      changed this way has been seen in the game before. Then play a
      season and say whether the early matches feel about as hard as
      before, and the big clubs harder
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#real-levels))
- [ ] `--mod more-patterns` (max, `balance`): watch two or three
      matches with `python SRC/combiwatch.py watch` on a max build. Each
      club should start a few attack patterns a match (retail: about
      one), from where the move's diagram on the Tactics screen begins
      (the wider zones are gone since 2026-12-24), and the ordinary
      combinations should play as usual. Over a season, scores and results
      should stay believable
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))
- [ ] `--mod goal-limit` (`match-fixes`): win a 3D match with ten
      goals or more on one side, against a very weak club. Does the
      score after the match, in the results and in the newspaper show
      them all, and does the league table's goal difference grow by the
      full margin? How do the screens fit a two-figure score and more
      than nine scorers?
      ([`RAM_MATCH.md`](DOC/RAM_MATCH.md#the-nine-goal-limit))
- [ ] The randomizer: build a disc with `python SRC/randomize.py build
      LMR1-0.11.0-SLAFPKME-1234ABCD <retail disc> <out>` and start a new
      game.
      - Can you read the run string on the title screen's banner?
      - Do the league tables mix clubs from all six nations, and do the
        other clubs' squads hold players from all over, each with eleven
        sensible positions in a match?
      - Are the clubs' kits swapped, with the right numbers and a keeper
        who stands out, and do licensed clubs still wear their own?
      - Does the Schedule screen still alternate home and away?
      - Does the career save to `BESLES-54151-R000` and load again?
      - Does a season run to its end, with transfers, promotion and
        relegation working?

      ([`RANDOMIZER.md`](DOC/RANDOMIZER.md#still-unknown))
- [ ] `--mod long-matches` (max, `balance`): on a max build, play a
      3D match and time it: half-time should come after about 3 real
      minutes, with added time as usual and the players no more tired
      at full time than on a retail disc. Then a quick match: does it
      run at the same pace? Over a season, simulated results (the other
      clubs' scores) should show about half as many goals again as
      retail, extra time and penalties still working
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#match-length))
- [ ] `--mod backward-runs` (max, `balance`, new for 0.12.0), on
      `LMAST-test-backward.iso` (LMASTER max with `--test-build`) or
      any max build of 0.12.0 or later. Watch a few whole matches, both
      halves, since the retail fault sends only one of the two sides
      the wrong way:
      1. Does a player with the ball in the attacking third still turn
         and run back toward his own goal? Stopping with his back to a
         marker, going sideways and passing back are all fine.
      2. When a player has gone past an opponent and is boxed in, does
         he stop and shield the ball, then carry on within a few
         seconds? Note it if he stands still for long, or keeps turning
         on the spot.
      3. Do attacks still feel normal, or do forwards lose the ball
         much more often?
      If anyone still runs back with the ball, pause at once, save a
      state while he is running, and note the slot, the clock and
      whether a combination cutscene had just played. The Japanese
      release has the same words, so a short look there is enough
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] `--mod reach-ball` (max, `balance`, new for 0.12.0), on
      `LMAST-test-match-ai.iso` (LMASTER max with `--test-build`) or any
      max build of 0.12.0 or later. Watch a few whole matches, quick
      play included, since the stuck ball was seen most there:
      1. Does the ball still lie still while its holder circles it,
         shields it or stands? He should walk up to it and carry on.
      2. Do free kicks, corners, goal kicks, kick-offs, penalties and
         throw-ins look normal? The taker should still wait, then take
         his run-up. Note it if he goes to the ball early.
      3. Does shielding the ball from an opponent still look normal, or
         does he switch quickly between stopping and running?
      If the ball still sticks, pause, save a state, let the match run
      for about a second and save a second state in another slot. Note
      both slots and the clock. The Japanese release has the same code,
      so a short look there is enough
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] `--mod marker-recover` (max, `balance`, new for 0.12.0), on the
      same disc. Watch the defenders in a few whole matches:
      1. When an attacker gets free behind a defender, does the
         defender go back to him within a few seconds, before the ball
         is played to him? A short gap is meant to stay.
      2. Do attackers still get free at times, and do goals still come
         at about the usual rate for both teams? Note the scores.
      3. Do defenders look steady, or do they run back and forth
         between two men?
      If an attacker is still left free for a long time, pause and save
      a state while he stands free, and note the slot and which player
      it is. The Japanese release has the same code, so a short look
      there is enough ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] `--mod helper-steps-up` (max, `balance`, new for 0.12.0). It is
      not on `LMAST-test-match-ai.iso`: build a max disc with
      `--test-build` for it after `marker-recover` has been tried, so
      a change in scoring can be told apart. Watch attackers who beat a
      defender:
      1. Does a second defender who is right there step in, instead of
         waiting for someone farther away?
      2. Can attackers still beat players and score at about the usual
         rate, for both teams? Note the scores.
      3. Do two defenders keep swapping the job back and forth?
      The Japanese release has the same code, so a short look there is
      enough ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] `--mod onside-runs` (max, `balance`, new for 0.12.0). It is not on
      `LMAST-test-match-ai.iso`, which shows the retail behaviour: count
      the offsides there first. Then, on a max disc built with
      `--test-build`, watch forwards waiting for a pass:
      1. Do they wait level with the last defender, not just past him?
      2. Are there fewer offsides per match, for both teams?
      3. Do forwards still make runs in behind, and do goals stay at
         about the usual rate? Note the scores.
      The Japanese release has the same code, so a short look there is
      enough ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing))
- [ ] `--mod sim-ratings` (max, `balance`): on a max build, skip a
      few matches and look at the other clubs' player ratings (and your
      own after a simulated match): every rating should be a half point
      from 4.0 to 9.0, a star in a plain draw about 6.5, and the man of
      the match still the best rated. Season averages should look like
      those of your 3D matches
      ([`MATCH_PARAMETERS.md`](DOC/MATCH_PARAMETERS.md#match-ratings))
- [ ] *Short.* `--mod league-balance` in another rebuilt league: a
      season of a 22-club league, or VS, alternates home and away on the
      Schedule screen. An English career's season is seen (Nexxus's
      0.9.0 report, 2026-12-14); a German season isn't a test, since the
      2nd German League isn't a league this switch rebuilds
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))

### Fixes and stadiums

- [ ] *Short.* `--mod match-aptitudes` (lite): full backs, centre
      backs, side and attacking midfielders learn their position from
      matches. On the Max disc, save a state just before a
      match with a left or right back, a centre back and an attacking
      midfielder in the line-up, play it out, and save another state
      after the result. Give both slots to Claude, who compares the
      players' aptitude experience (`PlPinfo`): the back's side
      defender aptitude and the others' should rise, as they don't on
      the retail disc
      ([`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#position-familiarity-the-aptitudes))
- [ ] `--mod rapid-improvements` (lite): keep a save state from before
      the news that a full back, centre back, side or attacking
      midfielder has improved rapidly, and one from after it. Give both
      slots to Claude, who compares the player's experience (`PlPinfo`):
      a full back should gain most in his own abilities, crossing among
      them, and a centre back in tackling and marking
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#rapid-improvement))
- [ ] *Short.* `--mod preseason-repeats` (lite): no club twice in the
      pre-season list. Boot the disc fresh (a save state brings back
      the old code), load a career save from the end of a season, and
      open Schedule, then Pre-season match, at the start of the next
      season, a few times over a few weeks. No club should show twice;
      a list may now hold 11 clubs instead of 12
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#the-fixed-list-source))
- [ ] `--mod salesman-coach` (full and max) in a career from season 8,
      where the special training coach visits: hire him, check that his
      "worked wonders" follow-up comes and the "has waned" message 8
      turns after it, and over PINE that flag 336 is set and the match's
      copy of your squad has abilities 59–63 raised (the saved players
      don't change); `--mod salesman-items` (lite): the headphones and
      spikes the same way
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [ ] The Special stadium late in a career: a 100,000 ground (`--mod
      special-stadium`) that fills when sold out
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#stadiums))

### The third tier

- [ ] A converted career's lower cups. Ohayoghurt's converted Let's
      Play career (`OHAYOGHURT-max.ps2`, `-M000`, on
      the Max disc) plays its first third-tier season:
      leagues, tiers and save and load are fine (Nexxus's report,
      2026-12-20). Play on to the lower cups' first round (December
      week 1): each cup should take its tier's clubs and draw its
      bracket cleanly (the converted season's own brackets were drawn
      broken, a display bug left as it is)
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#converting-a-career-to-the-third-tier))
- [ ] The third tier's text in a language other than English (the
      English is tested): the advisor's intro, the Game Over help, the
      2nd German League's rules screen and its season-start news
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-text))
- [ ] *Long.* The game over in your first real season (`--mod
      third-tier`, full and max; on the Max disc). Since 2026-12-15 the
      check starts from 2006: before, a club last in the second division
      in 2006-07 dropped into the third tier instead (Nexxus's report,
      LMASTER Mod 0.9.0 max). Finish 2006-07 last in a second division:
      the warning should come near the end and the game should end at
      the season's end. A save state from just before the last match
      helps
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-third-tier))

### The Japanese release

- [ ] *Long.* A Japanese LMASTER max disc played past the tutorial's
      opening playoffs (every switch works on the Japanese release since
      2026-12-11; a third-tier disc boots, starts a career and saves and
      loads, Nexxus's reports 2026-11-12). On
      the Japanese Max disc, start a career,
      play through the playoffs into the first season and a few turns
      of it, save and load. Report anything that freezes, garbles or
      looks wrong, with a save state if you can
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] A Japanese disc with `--mod third-tier`, played to a season's end.
      Already seen (Nexxus's report, 2026-11-12): it boots, starts a
      career and reaches the tutorial's playoffs with the same teams as
      on the PAL release, the German 2nd division starts with 18 clubs without
      Siegen or Offenbach (a screenshot), and a save loads. Still to
      check: on the Japanese Max disc, start a new career (a max
      build's saves go to `BISLPM-66316-M`), and see
      that a season's end moves one club each way as on the PAL release,
      and that the third tier itself stays hidden
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc))
- [ ] The save editor on a save written by the Japanese game, and a
      player edited with the mod editor on a Japanese disc (2026-11-21,
      checked through the widgets only): open a `BISLPM-66316-G000` career
      from your card in `python SRC/saveedit.py open <card>/BISLPM-66316-G000`
      (close the game first), check the names and the club page read as
      the game shows them, change the money and a player's age, save, and
      load the career in the game; then build a disc from a mod folder
      opened with `python SRC/editor.py open mods/jp --dat DAT_JP --iso
      ISO_JP` with one player edited on the People tab, and look the player
      up in the game (the Japanese game reads `PBDATA_JP.PAC`; if the edit
      does not show, say so: the language the disc runs in decides which
      pack it loads)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-editors-on-the-japanese-release))
- [ ] A Japanese disc with `--mod club-kits,club-eras` (ported 2026-11-21,
      built and read back byte for byte, not seen in the game): on
      the Japanese Max disc, start a career, see
      that a computer club's manager differs from the retail one from
      the second season on (a new
      name and tactics in its squad screen or the match, as on PAL), and in a match look at a
      computer club's kit: a sponsor and a supplier logo on the shirt (as on
      PAL), a new kit from era 1 on (a third of the clubs reach it at
      the start of the second season), and a club-creation preset's
      number showing on the front. Report what shows; a blank
      sponsor would mean the Japanese sponsor textures are numbered
      differently ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-kits),
      [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] *Short.* A Japanese disc with `--mod title-banner` (ported
      2026-11-21; the pack read back from a built disc equals the generated
      one, not seen in the game): on the Japanese Max disc, start
      the game and look at the title screen: "LMASTER MOD" over
      "v0.11.0 MAX" in a navy and gold box in the sky at the top left, readable, with the
      logo, the menu and the stadium as before. Say whether the box moves or
      flashes with the opening zoom (the scene draws the photograph at other
      scales then) and whether its colours look right
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#title-banner))
- [ ] The Realism pictures in the endings (2026-11-22; built, read back, not
      seen): `--mod realism` now also writes `ACROBATA/ACROBATAPACKFILE.PAC`
      (same size; ten `EV_TYPE_ENDING_UK1ST_*` scenes change, texture bytes
      only). On the Max disc, play to an ending (or load a save state at one), and check the ending scenes
      still draw and show the pack's pictures where they replaced the
      retail ones, with no garbled textures; if an ending misbehaves, say
      which one
      ([`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md#writing))
- [ ] *Short.* The Bundesliga board at the press conference (2026-12-22;
      built in `texmap.py`, not seen): Realism's transparent pixels now
      take the retail texture's colour. On the Max disc, load a memory card save
      from before the pre-season press conference in Germany (a save
      state brings back the old disc's pictures), play to it and check
      the Bundesliga logo sits on the white backdrop,
      not a black square, and that the league and crest logos elsewhere
      (menus, the match) look as before
      ([`TEXMAP.md`](DOC/TEXMAP.md#putting-the-pack-on-the-disc-apply))
- [ ] *Short.* A Japanese disc with `--mod realism` (ported 2026-11-21; 12
      files read back equal to `texmap.py apply`'s, not seen in the game):
      on the Japanese Max disc, start a career, and look at the club crests
      (the club ranking, the squad screen), the match pictures and a
      stadium's facilities screen: they should be Realism's, with no
      half-transparent logos or garbling
      ([`TEXMAP.md`](DOC/TEXMAP.md#the-japanese-release))
- [ ] *Short.* A Japanese disc with `--mod real-names` (on
      the Japanese Max disc): start
      a career, and look at the club names in the league table, the
      schedule and the player's own club field, a stadium name and the
      competitions' names: the katakana names should show and fit, with
      no garbling or cut-off text (you needn't read them: they are
      unchecked, Nexxus's choice, 2026-12-03)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] *Short.* A Japanese disc with `--mod nexxus-sponsors`
      (ported 2026-12-11; built and read back, not seen in
      the game): on the Japanese Max disc, start a new career, and
      open the Sponsor screen over a few turns: Nexxus Drako Gaming, a
      small company, should be among a new club's offers now and then,
      with its logo and its name in Latin letters. Signed as main
      sponsor, its logo should show on the kit, and in a home match on
      your ground's boards, with no other board changed
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [ ] *Short.* Team Stats on the Japanese release (`--mod team-stats`,
      ported 2026-12-19; built and read back, not seen in the game): on
      the Japanese Max disc, start or load a career and open the Information menu.
      A fifth heading, チームスタッツ, after トロフィー, should open a
      page with six headings and a number under each: club status,
      status rank, club rank, popularity rank, world ranking points and
      difficulty. A new club shows status rank 8 and popularity rank 6.
      The text should fit the window with nothing cut off, and closing
      the page should go back to the menu. You needn't read the text:
      it is Claude's and unchecked
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#team-stats))
- [ ] *Long.* The restored scenes on the Japanese release
      (`--mod cut-scenes`, ported 2026-12-19; built and read back, not
      seen in the game): on the Japanese Max disc (0.11.0 or later;
      0.10.0 hangs on these scenes), start a career. On the first turn of October of your first season the
      secretary should show you round the Facilities Dept. (施設管理部),
      and on the first turn of May she should say June is the season's
      last month, each with her face and name. When two or three of
      your players are hurt in one match, one notice should name them
      all. The rest is as in the PAL check of the restored scenes (the
      agent's return, the national team's lines). Look for a scene
      with no face or name, text cut off, or a turn that hangs. You
      needn't read the text: three lines are Claude's and unchecked
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#restored-scenes))
- [ ] *Short.* A Japanese disc with `--mod modern-font` (ported
      2026-12-11; built and read back, not seen in the game): on
      the Japanese Max disc, look at the title menu, a few menus of a career and a match: the
      kana and kanji in the new, thinner face, the half-width letters
      and numbers in Roboto Condensed, nothing cut off at a cell's edge
      and no stray dots beside the letters. Note any sign that looks
      wrong (the euro and pound signs, the voiced half-width katakana)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))
- [ ] *Short.* Bold headlines in the new font (`--mod modern-font`,
      on the Max disc). Boot the disc fresh (a save state
      brings back the old code) and load a career save, open the
      newspaper, and look at the headlines: one solid bold line, no
      doubled "!" or "." ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))

### The third tier's rules text in Japanese (in need of a checker)

Nexxus's choice, 2026-11-19: the third tier's rules text on the
Japanese disc is written in Japanese. Claude wrote it below from the
Japanese retail wording of the same messages, in the game's own style
(full-width kana and kanji for sentences, half-width kana for division
names, as the retail text has them), and **it is in need of a checker**:
nobody on the project reads Japanese (Nexxus, 2026-11-21), so the
grammar, the tone and the fit with the neighbouring retail text are
unchecked. It ships as it is until someone reports a mistake
(Nexxus's choice, 2026-12-03). Since 2026-11-21 `patch_disc.py --mod third-tier` writes it
into slot 0 of a Japanese disc (`tier_text_edits_jp`, with a note saying
it needs a checker; a disc built with it, read back, holds every line
below and fits its slots). The check for a person who reads Japanese:
read each line for grammar, tone and fit, and say what to change; the
corrections go into the `TT_JP_*` strings of `SRC/patch_disc.py` (someone
else makes the edit), and the line moves from here to "checked" in
[`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc).
With `--mod real-names` the tier names in the lists become the draft's
katakana real names (`ﾘｰｸﾞ･ﾜﾝ`), while the sentences below keep the
retail katakana names, as every other retail Japanese message that
mentions a name does.

Each nation's messages, England to the Netherlands, in the order of the
PAL edits (`SRC/patch_disc.py`, `tier_text_edits`). `{lf}` and the other
tags stay as the retail text has them; `\n` is a line break.

**Division sizes and the closing line, 487:1100 to 1105** (the advisor's
introduction to each nation's second division). Change the club count
and the match count, and add a last line to every message:

| Id | Nation | Retail | New |
|---|---|---|---|
| 487:1100 | England | 全26チーム, 年間50試合 | 全24チーム, 年間46試合 |
| 487:1101 | France | 全22チーム, 年間42試合 | 全20チーム, 年間38試合 |
| 487:1102 | Germany | 全20チーム, 年間38試合 | 全18チーム, 年間34試合 |
| 487:1103 | Italy | 全24チーム, 年間46試合 | 全22チーム, 年間42試合 |
| 487:1104 | Spain | 全24チーム, 年間46試合 | 全22チーム, 年間42試合 |
| 487:1105 | Netherlands | 全22チーム, 年間42試合 | 全20チーム, 年間38試合 |

New last line of each (after a `\n{lf}`):

```text
最下位になるとゲームオーバーです。
```

**Game Over conditions, 487:1200 to 1205.** Point 2 (the retail
"two years in a row at or below place N") is replaced, from `２.` up to
`３.`, so that finishing last in one season ends the game. The division
names are the retail ones:

| Id | New point 2 |
|---|---|
| 487:1200 | `{lf}　２.　シーズン終了時にﾁｬﾝﾋﾟｵﾝｽﾞﾃﾞｨﾋﾞｼﾞｮﾝで最下位{lf}　　　 （24位）の場合。` |
| 487:1201 | `{lf}　２.　シーズン終了時にﾌﾗﾝｽﾘｰｸﾞ・ﾃﾞｨﾋﾞｼﾞｮﾝ2で最下位{lf}　　　 （20位）の場合。` |
| 487:1202 | `{lf}　２.　シーズン終了時にﾄﾞｲﾂ2部ﾘｰｸﾞで最下位{lf}　　　 （18位）の場合。` |
| 487:1203 | `{lf}　２.　シーズン終了時にｲﾀﾘｱﾘｰｸﾞBで最下位{lf}　　　 （22位）の場合。` |
| 487:1204 | `{lf}　２.　シーズン終了時にｽﾍﾟｲﾝﾘｰｸﾞ・ﾃﾞｨﾋﾞｼﾞｮﾝ2で最下位{lf}　　　 （22位）の場合。` |
| 487:1205 | `{lf}　２.　シーズン終了時にｵﾗﾝﾀﾞ2部ﾘｰｸﾞで最下位{lf}　　　 （20位）の場合。` |

The division names in 487:1201 and 1204 use the full-width middle dot `・`
as those messages' retail point 2 does (the tier names in 11:1142 to
1147 use the half-width `･`).

**The game over message, 487:902** (the owner's farewell; the retail first
sentence, "for two years in a row the results were poor", no longer fits
a game that ends after one season). Its first sentence is replaced:

```text
2年連続で成績がふるいませませんでした…  ->  今季は最下位に終わってしまいました…
```

(the retail sentence has a typo, `ふるいませませんでした`, which the new one
removes).

**League rules screen, 30001** (ids 101, 107, 112, 117, 123, 128). A
relegation section is added after the promotion section. The tier's
name is the retail one of 11:1142 to 1147 without ` ﾌﾟﾚｲｵﾌ`:
ｲﾝｸﾞﾗﾝﾄﾞﾘｰｸﾞ･ﾃﾞｨﾋﾞｼﾞｮﾝ3, ﾌﾗﾝｽﾘｰｸﾞ･ﾃﾞｨﾋﾞｼﾞｮﾝ3, ﾄﾞｲﾂ3部ﾘｰｸﾞ,
ｲﾀﾘｱﾘｰｸﾞC, ｽﾍﾟｲﾝﾘｰｸﾞ･ﾃﾞｨﾋﾞｼﾞｮﾝ3 and ｵﾗﾝﾀﾞ3部ﾘｰｸﾞ.

```text
\n{lf}\n{lf}{color:4}降格条件{/color}\n{lf}最下位のクラブは<the tier's name>に降格
```

**Season-start news, 832** (ids 433, 436, 442, 438, 440, 445). A
sentence is added at the end of each news text:

```text
最下位のクラブは<the tier's name>に降格となる。
```

**Game Over screen, 30003:1, point 2** (the screen that lists the
conditions, from `２.` up to `３.`):

```text
{lf}　２.　シーズン終了時に{var:1:2031}で最下位{lf}　　　 の場合。
```

**The advisor's warning, 35680:0** (from `勝ち点から見て` to the end of
the message; the first line, `さん、警告です。`, stays):

```text
勝ち点から見て{var:1:2031}で最下位に\n{lf}なってしまう危険性がございます。今季\n{lf}最下位だとゲームオーバーとなるのでご注意ください。
```

**The tiers' Match description, 30001:150–155** (new messages, each
made from its second division's rules, whose Player Regulations stay as
they are). The structure line, and the promotion section's two lines,
`<second division>` being that division's name variable:

```text
３チームリーグ（自国のリーグは５チーム）
１位のクラブは<second division>に昇格
<second division>の最下位のクラブが降格
```

Things the reader should look at: whether `降格` (relegated) and
`最下位` (last place) are the words the game's own text uses; whether
the lines are short enough for the message boxes (the longest is the
warning's second line); and
whether the tier's name should be the retail one with `ﾌﾟﾚｲｵﾌ` removed
or something else. Put the result into
[`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-third-tier-on-the-japanese-disc)

### Newer switches

Each of these switches has been built and is waiting for someone to play it.

**Reading a state.** Several checks below ask for a save state taken in a
match against a computer club. `python SRC/p2state.py kits <state.p2s>`
reads the state's memory (the file is a zip; 7-Zip is the
fallback for the newer compression), finds the match's two clubs, and
prints each club's sponsor, supplier and both kits as the game holds
them, a `!!` marking a club whose bytes differ from what the build's plan
gives. `python SRC/p2state.py managers <state.p2s>` does the same for the
manager. The build's era offset, switches and tables are read from the
code in memory, so a disc built with another offset or seed still
checks. `python SRC/p2state.py info <state.p2s>` says whether a match is
loaded. To take a state: play into a match against a computer club,
save a state in PCSX2 and send the file (or say its slot), with the
club's name. Your own club and the rival are skipped. Use the Max disc
([the test discs](#the-test-discs)).

- [ ] *Short.* A player's popularity (`--mod player-popularity`, on
      LMASTER classic and up, new for 0.12.0): in a career, open the
      details of a player in your squad and go to the second page. Under
      Transfer List there should be a fifth row, "Popularity
      home/abroad", with two numbers. The five rows should be evenly
      spaced, with the shaded bands straight behind the second and
      fourth, and clear of the Special Mention heading. A youth player
      and another club's player should not have the row
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#player-popularity))
- [ ] Sponsor offers by your world rank (`--mod sponsor-offers`, in
      the balance group, max only; on the Max disc). In the first season, before any world ranking, the offers
      should look like the retail game's. After the first year end,
      note your club's world position (World Ranking screen) and the
      sponsors offered: `python SRC/sponsoroffers.py bands` gives the
      band for that position, and a higher band should bring more of
      the dearer sponsors, sub-sponsors as well
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers))
- [ ] The whole shuffle of the sponsor offers (`--mod sponsor-shuffle`,
      in the `sponsor-variety` group, LMASTER classic and up; on
      the Classic or Max disc). Over a few offers, main and sub alike,
      the same sponsors should not keep coming back in the same order,
      as they do on the retail disc. On the Classic disc, a career saved
      after taking one of the offered sponsors should load and play on
      the retail disc
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-offers))
- [ ] Your status gated by your world rank (`--mod world-standing`,
      in the balance group, max only; on the Max disc). In the
      first season, before any world ranking, everything should be as
      in the retail game. Once your club has a world position (World
      Ranking screen), it counts as only as big as the lower of its
      status and its position (`python SRC/worldstanding.py positions`
      says which required statuses a position reaches): a club with a
      high status but a low world position should find fewer stars
      through its scouts, see a smaller Transfer List band, be asked
      lower salaries and sell fewer season tickets than without the
      switch (a star from the rival refuses for the first ten seasons
      whatever your rank, and one from a club with under 20 players
      refuses too). A club in the top 105 with a status over 49,999
      should get the PR events' top-club bonus
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#world-standing))
- [ ] The best players on the Transfer List (`--mod transfer-stars`,
      in the balance group, max only; on the Max disc). For a club in the
      biggest band (club rank 26 or more, or world positions 1 to 83
      with `world-standing`), free agents of rank 12 to 14, the stars
      out of contract in the news, should show on the Transfer List and
      can be signed; note whether the list of 30 shows them often
      enough. Expect few: a club releases one only once he is past his
      peak, in July, and never a rank 15 player
      ([`PLRESOURCESIM_FORMAT.md`](DOC/PLRESOURCESIM_FORMAT.md#how-players-join-and-leave-the-pool)).
      A small club should see only players up to rank 3 in its first
      season and up to rank 2 once it is ranked near the bottom
      (the 0.9.0 tops left a small club's list much as in retail:
      Nexxus's report, 2026-12-15)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#transfer-stars))
- [ ] The restored scenes (`--mod cut-scenes`, in the `cut-scenes`
      group, full and max; on the Max disc, 0.11.0 or later, since
      0.10.0 hangs on these scenes). The October tour plays under its
      header, in English (Nexxus's report, 2026-12-22, on a test build
      with 0.11.0's fixes, in [`DONE.md`](DONE.md)).
      Still to see: that the tour plays only once, and in one other
      language. On the
      first turn of every May she should say that June is the season's
      last month, under the same header. Every other scene below
      should have a header too. Check that the scene plays with her face and name,
      that the text fits its window in English and in one other
      language, and that nothing else in those turns goes missing.
      When two or three of your players are hurt in one match, the
      next turn should bring one notice naming all of them, each with
      his injury and time out, in place of one notice each; three hurt
      in one training session should bring one notice after training.
      One injured player, or four and more, should get the usual
      notices. A player agent's first visit should open with his
      introduction as before; from his second visit on he should
      greet you as someone he has met. A player back from a final
      stage his nation finished second in should say they came so
      close to the title, in place of "an unlucky result". A player
      whose nation won its qualifying group (back in June) or the
      play-off (back in November) should say they came through the
      qualifiers and he hopes to be called up for the finals; one
      whose nation came second in its group, or lost the play-off,
      should get the usual line.
      After a career saved on this
      disc loads on the retail
      disc, it should play on as usual
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#restored-scenes))
- [ ] The Nexxus sponsors (`--mod nexxus-sponsors`, in the
      `easter-eggs` group, full and max; on the Max disc). Seen (Nexxus's report, 2026-12-11
      and screenshots, on `LMAST-test-090rc1.iso`, whose test-build
      starter signed both, since removed): Nexxus Drako Gaming's logo
      on your kit and both boards at your ground. Still to see, once
      one is offered: on the Sponsor screen its name, description
      (ending before the operation sentence on a max disc), fee and
      discount line ("50% discount for establishing club bases in
      Oceania" for Gaming as main sponsor, "30% discount on installation
      of an audio room" for Multimedia as a sub), and the discount
      itself set against a career without them. Nexxus Drako Gaming is
      offered to small clubs and Nexxus Drako Multimedia to big ones
      (with `sponsor-offers`, your world position picks the band). Last,
      save and load a career with either signed, past a year end
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [ ] The credits roll (`--mod credits`, in the `title-screen` group,
      every edition; on the Max disc). The lines are seen through the launcher's CSE
      TEST (Nexxus's report, 2026-12-11). Left: after a real ending
      (the 1st Division or the Champions League), the roll should end
      as before. Say which language you played in
      ([`CREDITS.md`](DOC/CREDITS.md),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#credits))
- [ ] The player editor (`--mod player-editor`; on
      the Max disc). Seen (Nexxus's report, 2026-12-03): with VPF
      Import Off the offer comes at the year start, Yes opens Player Edit,
      No builds a player through every screen, the legends apply, all ten
      call-name groups open, and the commentator says the call name
      ("Carter"). Left: VPF Import On. Play from a memory-card save, not a
      save state (a state taken in or near the editor holds the old code
      and glitches the player). With VPF Import On in the game settings
      and no edit player in the club, see that the year start still makes
      the offer, with and without a VPF save on the card, that Yes to the
      editor's first question loads a VPF player, and that No builds one.
      While there, see that no English label of the editor says "dummy"
      or runs past its box ("Commentary", the sleeves' "Auto", "Short" and
      "Long"), and the same in French, German, Italian and Spanish
      (`SRC/editor_labels.csv`, Claude's draft translations: a label that
      runs past its box or reads badly is worth reporting; the player's
      comments, such as a weak short pass or a fast sprint, show in the
      player's profile). 252 of the clips were checked by ear (Nexxus's listening,
      2026-12-03); the rest are named from the players who use them, so a
      name the commentator says differently is worth reporting
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-call-names),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-player-editor))
- [ ] Legends for imported players (`--mod import-legends`, in the
      `players` group; on the Max disc). You
      need a *Virtua Pro Football* save on the memory card with an edit
      player named as a legend (for example "beckenbauer"), of the
      legend's nation (0xff rows, the *Captain Tsubasa* ones, take any)
      and in his position group ([`LEGEND_LIST.md`](DOC/LEGEND_LIST.md)).
      At a year start with no edit player in the club, take the offer,
      answer Yes to loading a VPF player and load him. He should join
      with the legend's abilities, height, weight and skills, not his
      VPF stats, and keep his VPF name and looks. Load a player who
      matches no legend too, and see that he comes in as before. Say
      which player you loaded and what his page showed
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#legends-for-imported-players))
- [ ] Legend names in any case (`--mod legend-accents`, in the
      `players` group, LMASTER classic and up; on
      the Max disc). No retail legend's
      name has an accent, so for now check that nothing broke: in
      Player Edit, build a player named "BECKENBAUER" (capitals,
      Germany, a defender) and one named "beckenbauer"; both should
      come out as the legend. Once a community legend with an accent
      is on a disc (Luís A. Cardoso, row 78), build him typed "Luís
      A. Cardoso" and again "LUÍS A. CARDOSO": both should match
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#legend-names-with-accents))
- [ ] The other shirt designs of `--mod club-kits`, in the launcher's
      Uniform Viewer (`LMAST-test-launcher.iso`, entry 128,
      [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher)). The
      computer clubs' sponsors, suppliers and kits looked right over a
      season (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#random-sponsors))
- [ ] A whole LMASTER max disc, with every group together (the third tier,
      real names, graphics, Club eras, the economy and balance groups, the
      Realism pack), on the Max disc. The freeze on the Edit Emblem
      screen after a kit edit (Nexxus's report, 2026-11-19, on
      `LMAST-test-max.iso`) came from `--skip-tutorial`, not from any
      switch, and a max disc built without it, `LMAST-test-bis-g.iso`,
      did not freeze ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)).
      Check: a career starts in Germany; a season plays to its end with
      no freeze, saving and loading once; the third tier (England's at
      the foot of the second division) and the real names show; kits
      carry a sponsor and a supplier logo, none blank, and the grounds'
      advert boards vary; a computer club's manager is the plan's
      (`python SRC/p2state.py managers <state.p2s>`); and your club's and
      the rival's sponsors are the game's own (the sponsor screen, and
      the rival's kit in a match)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#random-sponsors))

- [ ] Club eras (`--mod club-eras`; PCSX2 treats each disc as a new game).
      Seen working (Nexxus's save states, 2026-11-19, `LMAST-test-eras-s0.iso`,
      built with `--mod club-eras,skip-tutorial --eras-offset 2`, read by
      Claude): a match against a club in era 1 had the new manager, his
      formations and his tactics ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras)).
      The disc rebuilt after the LMASTER seed
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-lmaster-seed),
      `LMAST-test-eras-seed.iso`) passes the same check (states 1 and 2,
      2026-11-19). Done on a release build (`LMAST-test-0.iso`, no offset;
      Nexxus's state in the opening playoffs, 2026-11-19): a group-0 club
      keeps its retail manager and nothing changes in the playoffs
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras)). Still to check, on
      the Max disc: (3) a whole season plays normally, with
      no freeze at a match or a screen; (4) a third of the clubs change
      manager at each season's start, each club every three seasons, as
      `python SRC/cluberas.py expect DAT <team> <season>` gives it (season
      0 is 2006-07). A club's manager is shown nowhere, so it is a
      state: read the team ids in a match with `python SRC/p2state.py
      managers <state.p2s>`
- [ ] Computer clubs' kits by era (the kit eras part of `--mod club-kits`,
      on the Max disc). **Started:** a state of
      Nexxus's in a match against Hansa Rostock (team 119, era 1) holds
      the plan's bytes exactly, see
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras). Done (Nexxus's
      reports, 2026-11-19): the kits look right, and third-tier clubs in
      era 1 match the plan. Still open are an era 0 club as the control, a
      third-tier club past era 1, and the later seasons. Start a career
      in any nation. The era is
      (season + team id mod 3) div 3, rounded down, so in season 0
      every club is in era 0, in season 1 the clubs whose team id leaves
      2 when divided by 3 are in era 1, in season 2 those that leave 1
      or 2, and in season 3 every club. Check: (1) a club in
      era 1 shows a supplier's shirt and shorts design in a match, with its home
      colours (shirt colours 1 and 2) as before, and the supplier logo on
      the shirt is the supplier whose design it wears; (2) its away kit
      has new colours that do not clash with the home kit (the away kit
      is worn when the two clubs' home colours clash); (3) your club, the
      rival and the national teams are untouched; (4) a club in era 0
      still has its retail kit; (5) after the season rolls on, the
      other clubs' kits change too, and the first group's again after
      the next era. Any match against a computer club will do: save a state
      in it, read the two team ids as above, and compare the kit bytes with
      `python SRC/kiteras.py show DAT <team>`. Put the result into
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras)
- [ ] Main sponsors by tier (`--mod club-kits`, which holds the sponsor
      tiers; on the Max disc). Done in VS and match states
      (Nexxus's, 2026-11-19, read with `python SRC/p2state.py kits <state.p2s>
      --offset 3`): the sponsors fall with the tier and each shirt shows the
      logo of its sponsor's name (see
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-tiers)). Still open, in a
      career: a club's sponsor changes from season to season but stays in
      its slice, and a top club of a big league shows a big-name sponsor.
      Since 2026-12-01 the slice follows the club's world ranking from the
      second season on ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-live-tier)):
      on the Max disc, play past the first
      season's end, then find a computer club that moved far up or down
      the world ranking (Information, All Clubs Ranking) and save a state
      in a match against it; `python SRC/p2state.py kits <state.p2s>`
      prints its sponsor, and `python SRC/sponsortiers.py info DAT` the
      slice of each tier. Its sponsor should come from the tier of its new
      place (place 1 to 28 is tier 0, the biggest, and every 27 or 28
      places one tier lower)
- [ ] The moving advert board at the last ground (`--mod moving-boards`,
      in the `club-fixes` group; on the Max disc): in a
      career with the moving board bought and a level-4 stadium, check
      that the rotating electric boards show at home games, then buy the
      LCD board and check that it replaces them; also look at a computer
      club's level-4 ground (the plain boards, not LCD). The board
      shop may also stop you buying the moving board at level 4; say
      what it does
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#the-request-in-a-match))
- [ ] A youth candidate's second comment in German (`--mod
      retail-text`, group `text-fixes`; on the Max disc).
      The seven lines now rate charisma in all five languages; English
      is seen (Nexxus's reports, 2026-12-05 and 2026-12-14). At the
      youth academy with the game in German, check that the second line
      speaks of charisma, and that 8659 ("superb charisma" and the like,
      wrong in retail German) reads right
      ([`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md#youth-candidates-comments-partly-confirmed),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#retail-text-fixes))
- [ ] The club owner as they/them (`--mod owner-pronouns`, group
      `text-fixes`; on the Max disc). Play a few months in English and say whether any line
      still calls you he, his or Mr. (The new club's opening
      newspapers are seen in English: Nexxus's report, 2026-12-14.)
      Lines to look for: the fans'
      comments on the Information screen, the news after a stadium is
      built or at a season's end on the club's finances, and the
      secretary's "One of our players has been called up". If you can,
      also try Italian (the staff greet you without "Signor") or
      German (the staff no longer call you "Chef"). Say whether any
      changed line runs past its box
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#owner-pronouns))
- [ ] Both text fixes on a lite disc (`--mod lmaster-lite`, PAL; the
      two switches have been built together without the real names only
      since 2026-12-19). Start a new career in French, German or Spanish
      and open the Game Over conditions for Spain or the Netherlands:
      point 2 should name that nation's own second division (the
      retail-text fix). In French or Spanish, play to the press
      conference that introduces your new squad: the staff's question
      before it should read "tout est prêt pour" or "¿Todo listo para"
      (owner-pronouns, MES 487:700, in the same file as the Game Over
      conditions). In German, wherever the club cups are listed, the
      Golden Club Cup and the World Club Cup should have German names
      (retail-text's translations, in the `STATIONMES` packs it now
      rebuilds on lite). Say whether any text is garbled or missing
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#with-retail-text),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#retail-text-fixes))
- [ ] The Japanese rival calls you さん (`--mod owner-pronouns`, on
      the Japanese Max disc). Play until the rival's first letter arrives in
      your mail (he writes after a winning run or a big signing) and
      say whether it opens 「やあ<your name>さん。」 instead of くん
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#owner-pronouns))

### Modern badges

`modern-badges` (2026-12-06; built and read back from both releases'
discs, not seen in the game) redraws the badges and the shirt-number
digits in Roboto Condensed and shows a player's main position in detail
on his detail page
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-badges),
[`ICON_SHEET.md`](DOC/ICON_SHEET.md)). The PAL checks use
the Max disc and the Japanese one the Japanese Max disc
([the test discs](#the-test-discs)). Its save check passed with
classic's (Nexxus's report, 2026-12-14,
[`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md#checks-in-the-game)).

- [ ] Each language (English, French, German, Italian, Spanish): the
      labels read right and sit inside their tiles; the Italian TQ reads
      as TQ.
- [ ] *Short.* On the Japanese Max disc, look at the
      detail page and a squad list: SB, OM and CAP in the new letters,
      and the detailed badges as in the first check.

## The end point

What these prove: the runtime memory map
([`RAM_MAP.md`](DOC/RAM_MAP.md)) matches the running game. Its rows come
from reading the code. Thirty-seven save states are already read (five career
menus, ten from the init screen to a quick-mode match, eight of one
career match and eleven of a VS match played into extra time), and the
roots, the module table, the demo flag, the match object and the goal
tally held ([`RAM_MAP.md`](DOC/RAM_MAP.md#tested-in-pcsx2)). Each doc
says where a check is still owed.

- [ ] A save state for what no state has shown yet: the second half of
      extra time. A VS match, added time, extra time, a shoot-out, both
      full-time screens and the half-time tactics screen are already
      read. Run
      `python SRC/ramcheck.py check <eeMemory.bin>` on a state's memory
      dump, or `check pine` with the game running (PINE on, one
      client at a time, which also tests the addresses live), and report
      the `!!` lines. `ramcheck.py` follows the heap table, the overlay
      registry and the career work buffer and checks every static row;
      it does not yet follow the rows relative to a pointer (P+, T+,
      slot+)
      ([`RAM_MAP.md`](DOC/RAM_MAP.md#for-achievement-authors))

## Test tools

Not a goal of their own: these help every other check
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)).

- [ ] *Short.* The tutorial skip in France, Italy, Spain or the
      Netherlands (`--skip-nation`; England and Germany are played)
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#skipping-the-tutorial-the-opening-playoffs))
- [ ] *Short.* MEMORYCARD UTILITY (leaves on ✕, which also runs the
      selected memory-card task, so try it with no memory card you care
      about in the slots), IWASAKI TEST (entry 80: whether the icons
      respond and how it is left) and the entries not yet tried, YAMAZAKI
      TEST, Talk and BG LIGHT TEST, on `LMAST-test-launcher.iso`. The
      others were tried on 2026-12-15 (Nexxus's report); the results
      are in [`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher)
- [ ] Automated in-game verification: a harness that loads a save state
      and reads fields over PINE (`p2state.py` is the start), then checks
      them against what a mod expects, so a check here that only needs a
      value read becomes a `regress.py` check. It runs on Nexxus's own
      PCSX2 only
