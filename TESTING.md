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
order, so you can see what each one proves. A goal's **test** line in
`TODO.md` points to its section here.

## How to take part

1. **Pick a check** below. Each says what to build and what to look
   for. Checks marked *short* take one match or a few screens; the
   others need part of a season or more.
2. **Build the disc.** You need your own copy of the game, dumped to
   match the Redump image ([`INSTALL.md`](INSTALL.md) shows how to check
   it). Make the edit with the mod editor and use File > Build disc
   ([`USAGE.md`](USAGE.md)), or run the command the check gives. A
   check that names an `LMAST-test-*.iso` refers to a disc Nexxus
   built; the doc it links says how it was made, and the Discord can
   help you build the same one. Game data is never shared, so each
   tester builds their own disc. What each LMASTER switch does is in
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
- [ ] *Short.* The crest editor: whether the three short `EDIT_EMBLEM`
      layer tables lose visible parts, and whether `--mod crest-layers`
      (`LMAST-test-crest.iso`) brings them back. In the club editor's
      crest screen pick the samples that use tables 93, 101 and 105
      (samples 20, 22 and 23 in the game's count from 0) and step
      through the second layer's choices on the retail disc and on the
      test disc
      ([`EMBLEM_DIR.md`](DOC/EMBLEM_DIR.md#the-layer-tables-12143))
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

- [ ] The match policy, `--mod match-policy` (`LMAST-test-manager.iso`,
      which also has `strong-tactics`): give a computer club's manager
      match policy 0 ("act boldly") and then 7 ("rarely change") in the
      editor, play a match against it while behind or ahead late, and
      see whether its tactics changes and substitutions follow (policy
      0 should change more and take more players off)
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#the-developers-staff-editors))
- [ ] *Short.* The coach's training plan, `--mod training-plan`, for the
      man-marking policy: give your club's coach training policy 3
      (man-marking), open the Training screen and let the coach make the
      plan; it should show covering, pressing, speed and stamina (the
      condition policy's new plan is seen, Nexxus's 0.7.0 report,
      2026-12-05) ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [ ] Side 1's through balls, `--mod through-balls`
      (on `LMAST-test-max3.iso`, the max test disc with everything;
      through-balls is in lite, so every max disc has it): watch a whole
      match and count, for each club in each half, the passes played
      into the space behind the defence for a runner. On the retail
      disc each club should have one half with almost none (the half it
      holds slot 1; the clubs swap slots at half-time). On the test disc
      both clubs should play them in both halves. Note the clubs, the
      score and roughly how many per half
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
- [ ] The combinations the retail game never loads,
      `--mod pattern-variants,basic-combinations`
      (on `LMAST-test-max3.iso`, the max test disc with everything,
      which has the combination candidates too), with PCSX2's PINE
      on and no EE overclock. Start the match from a memory-card save
      or a state taken in the club menus, never from a state taken in
      a match (the records are chosen at match setup). Match setup
      must never hang.
      1. At kick-off and again after half-time, run
         `python SRC/combiwatch.py show pine`. The computer club's three
         pattern records should be three different patterns, some odd
         (an alternative, "variant 1"); patterns 17–19 only as 316, 332
         and 348; never 382. Each club's basic records may include
         ones marked "in no set". Your own club's patterns should all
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
      3. Note for each such record how often it started, whether it
         looked right, and the clock times. The low basic records are
         rare, so a few matches' tallies help.
      One match is done (Nexxus's report, 2026-12-05, on
      `LMAST-test-alltests.iso`, which has every candidate switch and
      no test tools): basic records 11, 21 and 34 played normally and
      setup never hung, but no alternative pattern started. More
      matches are needed for the alternatives. That disc still had the
      11 basic records taken out later that day; the chase disc has only
      the 11 that stay. PINE serves one client
      at a time: stop `watch` before running `show` at half-time
      ([`BPB_FORMAT.md`](DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#combination-candidates))
- [ ] Throw-ins that go out (`--mod dribble-touchline`, group
      `match-fixes`, lite and up). The disc is `LMAST-test-max3.iso`,
      the max test disc with everything of the
      [modern badges](#modern-badges) checks. Save states from an older disc can't be
      used: a match must start on this disc. Watch:
      1. Throw-ins near your opponents' and your own halves: does the
         receiver still push the ball straight out? Note what he does
         instead (turns inward, stops, passes). If balls still go out,
         save a state just after the catch and report the slot.
      2. Wing play over a match: do wingers still run down the line and
         to the byline, or hang back about 3 m inside it, or hesitate
         or turn back and forth near the lines and in the corners?
      3. In front of goal: does any carrier freeze in the last few
         metres before the goal line?
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#throw-ins-and-chases))
- [ ] Who chases a pass (`--mod chase-nearest`, group `match-fixes`,
      lite and up). The disc is `LMAST-test-max3.iso`, the max test disc
      with everything of the [modern badges](#modern-badges) checks. It
      saves in max's folders, so a max career carries on. Watch a few
      matches:
      1. A pass that runs past its receiver or stops on the far side:
         does a nearer team-mate go for it now, or does the receiver
         still chase it across the pitch? If the receiver still does,
         save a state while the ball is rolling and report the slot.
         The code reading says he should not (only the collector gets a
         chase duty, whatever the kind of pass), so a receiver who still
         runs would be a finding.
      2. Short passes to feet: do they still reach the player they were
         played to, without a team-mate stepping in?
      3. Two players near a loose ball: does one go for it, or do they
         take turns starting and stopping?
      4. A one-two or other combination pass: the receiver chases by
         script and a nearer team-mate may be sent too. Do two players
         go for the same ball, and does it matter?
      ([`MATCH_AI.md`](DOC/MATCH_AI.md#editing),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#throw-ins-and-chases))
- [ ] By eye: what the four dribble styles look like. Give players
      `dribble_style` 0, 1, 2 and 3 (People tab, "Personality and
      condition") and describe how each dribbles in a match
      ([`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md#the-tendencies))
- [ ] Match bugs, caught as save states (the retail disc will do; the
      bugs are in the retail game). When one happens, pause and save a
      state to its own slot straight away, then note the slot, the match
      and what was happening. The bugs are listed in
      [`TODO.md`](TODO.md#the-lmaster-mod) under "Bugs and ideas
      reported in play". The most useful is the stuck ball, since it
      lasts: a player standing still with the ball at his feet or the
      ball dead in open play, ideally still stuck when you save. A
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

Build `LMAST-test-classic2.iso` (`--mod lmaster-classic --test-build
--copies --dat DAT`, with the font and Realism) and keep the
untouched retail disc to hand. Both use the same memory card. The
results go into
[`SAVE_SAFE_EDITION_PLAN.md`](DOC/SAVE_SAFE_EDITION_PLAN.md#checks-in-the-game).

- [ ] **A classic save on the retail disc** (the key check). On the
      classic disc, start a career and play into the season: past a
      league game day, with a PR event booked, and money above
      £9,999,999,999 if the save editor can set it. Make an edit player
      in the editor at the year start, and save. Load the career on
      the retail disc: it must be listed, load, and play several turns
      and a match. Then save, and load it again on the classic disc
- [ ] **A retail save on the classic disc.** Load a mid-season retail
      career (a `G` save), play to the season's end and the next year
      start, save, and load it again
- [ ] **A lite save on the retail disc**: the first check on a lite
      disc, since lite now promises it too
- [ ] **Camp Nou at 110,000** on the classic disc: Barcelona's ground
      is the `ho04a` bowl and shows 110,000, as the Special stadium
      holds without `special-stadium`
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#stadiums))

### Economy and balance

- [ ] *Short.* `--mod start-bottom` (max, `balance`): a new club starts
      last in the world ranking. The disc is `LMAST-test-ranking.iso`,
      LMASTER max (which has `start-bottom`) with `dribble-touchline`,
      so the throw-in check can use it too; its sponsor fees are the
      earlier £10,000 rounding, so not for the sponsor check (built 2026-12-05 with `python SRC/patch_disc.py patch "<the
      PAL image>" LMAST-test-ranking.iso --mod
      lmaster-max,dribble-touchline --copies --dat DAT --realism
      ../LMAST-Realism --font "<RobotoCondensed[wght].ttf>"
      --test-build`; PCSX2 CRC `100A87ED`). Start a new career and play
      through the opening playoffs. Then, at the first turn of the
      first season:
      1. Information, All Clubs Ranking: is your club last (459th; the
         third tier is in max)?
      2. After that season's end: has your club moved up by its results
         (it is placed by points again from then on)?
      ([`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md#fields-found-so-far))
- [ ] The rest of the `--mod balance` switches, `injury-lines`,
      `injury-value` and `pr-cycle`, on a `--mod lmaster-max` disc: each
      row marked "not checked in the game" in
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements) (the injury
      lines and odds, a fee above £120M, `fanbase`'s crowds, TV offers
      and big-fanbase merchandise, the tours' cost; `transfer-fees`' fee
      tiers at the low end, `pr-costs`, lower merchandise income and
      `slow-reputation` after a win are seen, and the camps' cost,
      Nexxus's 0.7.0 report, 2026-12-05). Overseas bases: setting one up
      costs twice as much, but the investment and upkeep seemed
      unchanged, where the code doubles all three; note one region's
      set-up, investment step and upkeep at a level, with the figures
      retail shows for the same, so the two can be compared.
      `slow-reputation`'s year-end and final-place halves: a save from
      just before a season's end and one from just after (Nexxus's
      club rose only to 418th in the world ranking over a season, where
      Nexxus would expect the mid-300s; whether that ranking follows the
      club status isn't traced)
- [ ] *Short.* `--mod league-balance` seen further than the first 16
      games: a season of an English second-division club's home and away
      runs on the Schedule screen, and another rebuilt league (a 22-club
      one, or VS); only the first 16 games in a new England career are
      seen. A German season (Nexxus's 0.7.0 report, 2026-12-05)
      alternated home and away, but the 2nd German League isn't a league
      this switch rebuilds
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#improvements))

### Fixes and stadiums

- [ ] *Short.* `--mod sponsor-rounding` (lite) for the kit suppliers:
      are their fees whole £20,000s too? Use `LMAST-test-classic2.iso`
      (below), built after their rounding was added on 2026-12-05, at a
      Sponsor screen whose list is new (a list already built keeps its
      old fees). The main sponsors and sub-sponsors are seen (Nexxus's
      report, 2026-12-05, on `LMAST-test-alltests.iso`)
      ([`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#rounding-the-fees))
- [ ] *Short* with a save from spring (March to June). `--mod
      rested-clubs` (lite): computer clubs' players stay fresher late in
      the season. Build `python SRC/patch_disc.py patch "<your
      disc>.iso" LMAST-test-fatigue.iso --mod rested-clubs`, load a
      spring career save, and open a few computer clubs' players'
      details (from the Information screens or a match preview). On the
      retail disc many show a fatigue line ("fatigued", or "Seriously
      fatigued" at 700 and up); with `rested-clubs` none should show
      "Seriously fatigued" (`fresh-clubs`, max, is seen: Nexxus's 0.7.0
      report, 2026-12-05)
      ([`TRAINING_FORMAT.md`](DOC/TRAINING_FORMAT.md#computer-clubs-fatigue),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status))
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

- [ ] The third tier's lower cups, rebuilt so the bracket screen can
      draw them (on 0.7.0 they played to their finals but drew as a
      tangle of crossed lines: Nexxus's 0.7.0 report, 2026-12-05, with
      screenshots of six cups and the save,
      [`UID_LIMITS.md`](DOC/UID_LIMITS.md#--mod-third-tier-the-tiers-seasons-phase-3)).
      The disc is `LMAST-test-cups2.iso` (built 2026-12-05 with `python
      SRC/patch_disc.py patch "<the PAL image>" LMAST-test-cups2.iso
      --mod lmaster-max,combination-candidates --copies --dat DAT --realism
      ../LMAST-Realism
      --font "RobotoCondensed[wght].ttf" --test-build`; PCSX2 CRC
      `100A87ED`; its cups read back with no crossed ties and no tie on
      the row of the tie on its left). Seen on the first rebuild,
      `LMAST-test-cups.iso` (Nexxus's screenshots, 2026-12-05): after
      the first round all six cups drew as trees with the right number
      of first-round ties, but the 9 and 11-club cups drew a semi-final
      level with a quarter-final. Start a new German career (a 0.7.0
      save keeps its old draw until the next December) and play from
      December week 1 to April. Check: every round of every lower cup
      is on a row of its own (a quarter-final between two clubs with a
      bye stays on the first round's row: the screen can't raise it),
      the cups play to their finals, and the round names on the end of
      tournament screen
      ([`SCHEDULE_FORMAT.md`](DOC/SCHEDULE_FORMAT.md#building-a-knockout))
- [ ] The third tier's text in a language other than English (the
      English is tested): the advisor's intro, the Game Over help, the
      2nd German League's rules screen and its season-start news
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-text))

### The Japanese release

- [ ] *Long.* A Japanese LMASTER max disc played past the tutorial's
      opening playoffs (every switch works on the Japanese release since
      2026-12-11; a third-tier disc boots, starts a career and saves and
      loads, Nexxus's reports 2026-11-12). Build it with `python
      SRC/patch_disc.py patch "<the Japanese image>" out.iso --mod
      lmaster-max --copies --dat DAT_JP --test-build`, start a career,
      play through the playoffs into the first season and a few turns
      of it, save and load. Report anything that freezes, garbles or
      looks wrong, with a save state if you can
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] A Japanese disc with `--mod third-tier`, played to a season's end.
      Already seen (Nexxus's report, 2026-11-12): it boots, starts a
      career and reaches the tutorial's playoffs with the same teams as
      on the PAL release, the German 2nd division starts with 18 clubs without
      Siegen or Offenbach (a screenshot), and a save loads. Still to
      check: build it with `python SRC/patch_disc.py patch "<the
      Japanese image>" out.iso --mod third-tier --copies --dat DAT_JP`,
      start a new career (its saves go to `BISLPM-66316-F`), and see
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
      built and read back byte for byte, not seen in the game): build it with
      `python SRC/patch_disc.py patch "<the Japanese image>" out.iso --mod
      club-kits,club-eras --eras-offset 3 --dat DAT_JP`, start a career, see
      that a computer club's manager differs from the retail one (a new
      name and tactics in its squad screen or the match, as on PAL), and in a match look at a
      computer club's kit: a sponsor and a supplier logo on the shirt (as on
      PAL), a new kit from era 1 on (build with `--eras-offset 3` to start
      there, or wait for a new season), and a club-creation preset's
      number showing on the front. Report what shows; a blank
      sponsor would mean the Japanese sponsor textures are numbered
      differently ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-kits),
      [`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] *Short.* A Japanese disc with `--mod title-banner` (ported
      2026-11-21; the pack read back from a built disc equals the generated
      one, not seen in the game): build it with `python SRC/patch_disc.py
      patch "<the Japanese image>" out.iso --mod title-banner --font
      "RobotoCondensed[wght].ttf" --version 0.6.0 --dat DAT_JP`, start the
      game and look at the title screen: "LMASTER MOD" over "v0.6.0 CUSTOM"
      in a navy and gold box in the sky at the top left, readable, with the
      logo, the menu and the stadium as before. Say whether the box moves or
      flashes with the opening zoom (the scene draws the photograph at other
      scales then) and whether its colours look right
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#title-banner))
- [ ] The Realism pictures in the endings (2026-11-22; built, read back, not
      seen): `--mod realism` now also writes `ACROBATA/ACROBATAPACKFILE.PAC`
      (same size; ten `EV_TYPE_ENDING_UK1ST_*` scenes change, texture bytes
      only). Build a PAL disc with `--mod realism --copies --dat DAT` and play to
      an ending (or load a save state at one), and check the ending scenes
      still draw and show the pack's pictures where they replaced the
      retail ones, with no garbled textures; if an ending misbehaves, say
      which one
      ([`ACROBATA_DIR.md`](DOC/ACROBATA_DIR.md#writing))
- [ ] *Short.* A Japanese disc with `--mod realism` (ported 2026-11-21; 12
      files read back equal to `texmap.py apply`'s, not seen in the game):
      build it with `python SRC/patch_disc.py patch "<the Japanese image>"
      out.iso --mod realism --copies --dat DAT_JP` (LMAST-Realism cloned
      beside the repository), start a career, and look at the club crests
      (the club ranking, the squad screen), the match pictures and a
      stadium's facilities screen: they should be Realism's, with no
      half-transparent logos or garbling
      ([`TEXMAP.md`](DOC/TEXMAP.md#the-japanese-release))
- [ ] *Short.* A Japanese disc with `--mod real-names` (the disc is
      `LMAST-test-jp-names.iso`, LMASTER full, built 2026-12-03): start
      a career, and look at the club names in the league table, the
      schedule and the player's own club field, a stadium name and the
      competitions' names: the katakana names should show and fit, with
      no garbling or cut-off text (you needn't read them: they are
      unchecked, Nexxus's choice, 2026-12-03)
      ([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc))
- [ ] *Short.* A Japanese disc with `--mod nexxus-sponsors` and
      `--test-build` (ported 2026-12-11; built and read back, not seen in
      the game): build it with `python SRC/patch_disc.py patch "<the
      Japanese image>" out.iso --mod nexxus-sponsors --copies --dat DAT_JP
      --logos ../LMASTER-Mod/logos --test-build`, start a new career, and
      look at the Sponsor screen: Nexxus Drako Gaming as the main sponsor
      and Nexxus Drako Multimedia as a sub-sponsor, with their logos in the
      list and on the kit, and both names in Latin letters. Then
      play a home match: your ground's boards should show the two logos,
      and no other board should change
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [ ] *Short.* A Japanese disc with `--mod modern-font` (ported
      2026-12-11; built and read back, not seen in the game): build it
      with `python SRC/patch_disc.py patch "<the Japanese image>" out.iso
      --mod modern-font` (it finds Roboto Condensed and Noto Sans JP in
      a LMASTER-Mod clone's `fonts` folder or the system's fonts), and
      look at the title menu, a few menus of a career and a match: the
      kana and kanji in the new, thinner face, the half-width letters
      and numbers in Roboto Condensed, nothing cut off at a cell's edge
      and no stray dots beside the letters. Note any sign that looks
      wrong (the euro and pound signs, the voiced half-width katakana)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-font))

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
| 487:1205 | `{lf}　２.　シーズン終了時にｵﾗﾝﾀﾞ2部ﾘｰｸﾞで最下位{lf}　　　 （20位）の場合。` |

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

**The Game Over message, 487:902** (its first sentence, which retail
spells with a typo, `ふるいませませんでした`, is replaced):

```text
今季はリーグ最下位に終わってしまいました…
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
match against a computer club. `python SRC/p2state.py kits <state.p2s>
--offset 2` reads the state's memory (the file is a zip; 7-Zip is the
fallback for the newer compression), finds the match's two clubs, and
prints each club's sponsor, supplier and both kits as the game holds
them, a `!!` marking a club whose bytes differ from what the build's plan
gives. `python SRC/p2state.py managers <state.p2s> --offset 2` does the
same for the manager. The `--offset` is the `--eras-offset` the disc was
built with (the test discs use 2); the build's switches and tables are
read from the code in memory, so a disc built with another seed still
checks. `python SRC/p2state.py info <state.p2s>` says whether a match is
loaded. To take a state: play into a match against a computer club,
save a state in PCSX2 and send the file (or say its slot), with the
club's name. Your own club and the rival are skipped. The current test
discs are `LMAST-test-3b.iso` (offset 3) and `LMAST-test-0.iso` (no offset), built with
`python SRC/patch_disc.py patch "<retail disc>.iso" <name>.iso --mod lmaster-max
--copies --dat DAT --realism ../LMAST-Realism --test-build [--eras-offset 3]`,
never with `--skip-tutorial`, which skips the opening playoffs
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)).

- [ ] Stadium boards by sponsor tier (`--mod sponsor-boards`, in the
      `stadiums` group; the test disc is `LMAST-test-max3.iso`, the max
      test disc with everything of the [modern badges](#modern-badges)
      checks). In
      matches at a big ground (60,000 or more) and a small one (15,000
      or less), the big ground's boards should show big companies and
      the small ground's small ones, with no board blank or wrong.
      `python SRC/stadium.py boards DAT` lists every ground's boards
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#stadiums))
- [ ] Sponsor eras over a career (`--mod sponsor-eras`, in the eras
      group; the test disc is `LMAST-test-sponsoreras.iso`, built with
      `--eras-offset 2`). The first Sponsor screen passed (Nexxus's
      report, 2026-12-05). Left: over a few seasons, that sponsors'
      Operation lines change as `python SRC/sponsoreras.py expect DAT
      <id> <season> 2` says (the screen shows "Very Good" to "Very Bad"
      for the rating and the economy together,
      [`SPONSOR_NEGOTIATION.md`](DOC/SPONSOR_NEGOTIATION.md#how-much-a-sponsor-accepts)),
      and whether negotiations feel different
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-eras))
- [ ] The Nexxus sponsors (`--mod nexxus-sponsors`, in the
      `easter-eggs` group, full and max; the test disc is
      `LMAST-test-max3.iso`, a max test build with everything, the same
      disc as the [modern badges](#modern-badges) checks:
      `python SRC/patch_disc.py patch "<the PAL image>" LMAST-test-max3.iso
      --mod lmaster-max,combination-candidates --copies --dat DAT --realism
      ../LMAST-Realism
      --font "../LMASTER-Mod/fonts/RobotoCondensed[wght].ttf" --logos
      ../LMASTER-Mod/logos --test-build`). *Short* for
      the first part: a new career starts with Nexxus Drako Gaming signed
      as the main sponsor and Nexxus Drako Multimedia as a sub-sponsor,
      beside the four retail sub-sponsors. On the Sponsor screen see
      each one's name, description (ending before the operation
      sentence, as the others' do on this build), fee (Gaming £1,550,000
      as the main sponsor, Multimedia £1,650,000 as a sub; the test
      build signs them at those fees) and discount line ("50% discount
      for establishing club bases in Oceania" for Gaming, "30% discount
      on installation of an audio room" for Multimedia). See Gaming's
      logo on your kit, and at your ground in a home match the boards
      of your sub-sponsors (Multimedia's among them) and Gaming's in
      turn, the moving boards included. Then see the set-up cost of a
      club base in Oceania at half price and an audio room at 30% off,
      each set against the same item on a career without them (a
      base's upkeep and investment stay full price). Longer: with a big club (status band 5 or more),
      Nexxus Drako Multimedia among the main sponsor offers over a few
      Sponsor screens at £8,750,000 times the business cycle's factor
      (this max build has `sponsor-fees`; £15,500,000 without it),
      signed, its logo and board as above,
      and an audio room at half price (30% off with Nexxus Drako
      Multimedia signed as a sub-sponsor instead; Nexxus Drako Gaming
      as a sub gives 30% off a base's set-up in Oceania). Last, save
      and load a career with either signed, past a year end. Credit pending
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors))
- [ ] The credits roll (`--mod credits`, in the `title-screen` group,
      every edition; any disc built with it, such as the next max test
      disc). Win the 1st Division or the Champions League (a save near
      the end of a season helps) and watch the credits after the
      ending: after SEGA's credits, "LMAST Reverse" and the headings
      and names of `CONTRIBUTORS.md`, then "Ko-fi Supporters", should
      scroll past like the retail lines, none cut off at the right, and
      the roll should end as before. Say which language you played in
      ([`CREDITS.md`](DOC/CREDITS.md),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#credits))
- [ ] The player editor (`--mod player-editor`; the test disc is
      `LMAST-test-editor4.iso`, built with `python SRC/patch_disc.py patch
      "<the PAL image>" LMAST-test-editor4.iso --mod player-editor,retail-text
      --copies --dat DAT`). Seen (Nexxus's report, 2026-12-03): with VPF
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
      `players` group; build the usual test disc, LMASTER max). You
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
- [ ] Computer clubs' sponsors, suppliers and the unlicensed kits
      (the sponsors part of `--mod club-kits`, the disc is `LMAST-test-sponsors4.iso`,
      built 2026-11-10; PCSX2 treats it as a new game, with its own
      settings and states). Real Betis shows the chest sponsor and the
      supplier logo, and England's national team shows its kit maker
      and no main sponsor (Nexxus's screenshots, 2026-11-10). Still to
      check: the other clubs of other leagues (each logo real, none
      blank, broken or oversized, two clubs differing, all seven
      suppliers' colours right); the Italian, Spanish and Dutch clubs
      (Milan, Barcelona, Ajax and some smaller ones), whose kit is now a
      generated one in the club's colours from `SRC/kits.csv`, so say
      which clubs look wrong (wrong colours, wrong pattern) and what
      they should be; and after a season that the sponsors changed
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#random-sponsors))
- [ ] A whole LMASTER max disc, with every group together (the third tier,
      real names, graphics, Club eras, the economy and balance groups, the
      Realism pack), built 2026-11-19 as `LMAST-test-max.iso` (which froze
      on the Edit Emblem screen after the kits were edited in club creation:
      Nexxus's report; that freeze came from `--skip-tutorial`, which leaves
      the heap too fragmented for the emblem editor, and not from any
      switch: a max disc built without it, `LMAST-test-bis-g.iso`, did not
      freeze, see [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools). The
      logo gate and the sponsors' code also leave your club, the rival and
      the VS teams to the game, see
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#random-sponsors)) with
      `--mod lmaster-max --copies --dat DAT --realism ../LMAST-Realism
      --test-build --eras-offset 2` (no `skip-tutorial`: it skips the opening
      playoffs, which test builds always keep; pick Germany yourself; the title
      banner reads TEST BUILD; the offset puts two thirds of the clubs in
      era 1 from 2006-07). Never run as one disc: the code segment grew to
      0x1400 bytes and holds the third tier, the sponsors, the logo gate
      and the managers' code together (no overlap; the segment now sits at
      `0xe0000` and is `0xc000` bytes, since 2026-11-19). Check: it boots and the
      banner reads TEST BUILD; a career starts in Germany; a season plays
      to its end with no freeze, saving and loading once; the third tier
      (England's at the foot of the second division) and the real names
      show; kits carry a sponsor and a supplier logo, none blank, and the
      grounds' advert boards vary; and a computer club's manager is the
      plan's (`cluberas.py expect DAT <team> <season> 2`, read at
      `0xf8500` (`0xe0500` since the move on 2026-11-19) after a match
      loads). Edit Emblem after a kit edit can freeze
      on any skip-tutorial disc (see above), so test it on a disc built
      without `skip-tutorial`; and see that your
      club's and the rival's sponsors are the game's own (the sponsor
      screen, and the rival's kit in a match)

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
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras)). Still to check on
      that disc: (3) a whole season plays normally, with no freeze at a
      match or a screen; (4) the first changes come in seasons 1, 2 and 3 (a
      third of the clubs each, the clubs whose team id leaves 2 first), then
      every three seasons. A club's manager is shown nowhere, so it is a
      state: read the team ids in a match with `python SRC/p2state.py
      managers <state.p2s>`
- [ ] Computer clubs' kits by era (the kit eras part of `--mod club-kits`,
      the disc is `LMAST-test-3b.iso`; PCSX2 treats it as a new game). **Started:** a state of
      Nexxus's in a match against Hansa Rostock (team 119, era 1) holds
      the plan's bytes exactly, see
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras). Done (Nexxus's
      reports, 2026-11-19): the kits look right, and third-tier clubs in
      era 1 match the plan. Still open are an era 0 club as the control, a
      third-tier club past era 1, and the later seasons. Build with
      `python SRC/patch_disc.py patch "<retail disc>.iso"
      LMAST-test-3b.iso --mod lmaster-max --copies --dat DAT --realism
      ../LMAST-Realism --test-build --eras-offset 3`, without
      `--skip-tutorial` (it makes the Edit Emblem screen freeze, see the
      check above), and start a career in any nation. The era is
      (season + offset + team id mod 3) div 3, so with the offset 2 in
      season 0 the clubs whose team id leaves 1 or 2 when divided by 3 are
      in era 1 and those that leave 0 are in era 0. Check: (1) a club in
      era 1 shows a supplier's shirt and shorts design in a match, with its home
      colours (shirt colours 1 and 2) as before, and the supplier logo on
      the shirt is the supplier whose design it wears; (2) its away kit
      has new colours that do not clash with the home kit (the away kit
      is worn when the two clubs' home colours clash); (3) your club, the
      rival and the national teams are untouched; (4) a club in era 0
      still has its retail kit; (5) after the season rolls on (season 1)
      the other clubs' kits change too, and the first group's again after
      the next era. Any match against a computer club will do: save a state
      in it, read the two team ids as above, and compare the kit bytes with
      `python SRC/kiteras.py show DAT <team>`. Put the result into
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#kit-eras)
- [ ] Main sponsors by tier (`--mod club-kits`, which holds the sponsor
      tiers; the disc is `LMAST-test-3b.iso`). Done in VS and match states
      (Nexxus's, 2026-11-19, read with `python SRC/p2state.py kits <state.p2s>
      --offset 3`): the sponsors fall with the tier and each shirt shows the
      logo of its sponsor's name (see
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-tiers)). Still open, in a
      career: a club's sponsor changes from season to season but stays in
      its slice, and a top club of a big league shows a big-name sponsor.
      Since 2026-12-01 the slice follows the club's world ranking from the
      second season on ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-live-tier)):
      on a full or max disc built after that date, play past the first
      season's end, then find a computer club that moved far up or down
      the world ranking (Information, All Clubs Ranking) and save a state
      in a match against it; `python SRC/p2state.py kits <state.p2s>`
      prints its sponsor, and `python SRC/sponsortiers.py info DAT` the
      slice of each tier. Its sponsor should come from the tier of its new
      place (place 1 to 28 is tier 0, the biggest, and every 27 or 28
      places one tier lower)
- [ ] Transfer fees on a max disc after the cut to the lower tiers (the fee
      tiers part of `--mod transfer-fees`, 2026-11-19): in the Post Player list the estimate for a
      player of rank 0 to 5 should be the retail game's, and for rank 6 to
      11 1.5 times it, half of what the same players showed before
      (the 18-year-old rank 10 at €12.3M should show about €6.2M, the
      33-year-old rank 8 at €4.8M about €2.4M, in the same career and
      week). Ranks 12 to 15 are as before. Needs a disc built with
      `--mod transfer-fees` or `lmaster-max`
      ([`ECONOMY.md`](DOC/ECONOMY.md#transfer-fees))
- [ ] The moving advert board at the last ground (`--mod moving-boards`,
      in the `club-fixes` group; the disc is `LMAST-test-max3.iso`,
      built 2026-12-06): in a
      career with the moving board bought and a level-4 stadium, check
      that the rotating electric boards show at home games, then buy the
      LCD board and check that it replaces them; also look at a computer
      club's level-4 ground (the plain boards, not LCD). The board
      shop may also stop you buying the moving board at level 4; say
      what it does
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#status),
      [`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#the-request-in-a-match))

### Modern badges

`modern-badges` (2026-12-06; built and read back from both releases'
discs, not seen in the game) redraws the badges and the shirt-number
digits in Roboto Condensed and shows a player's main position in detail
on his detail page
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#modern-badges),
[`ICON_SHEET.md`](DOC/ICON_SHEET.md)). The PAL checks use
`LMAST-test-max3.iso`, a max test disc with everything (the same disc
as the Nexxus sponsors check):

```bash
python SRC/patch_disc.py patch "<retail>.iso" LMAST-test-max3.iso --mod lmaster-max,combination-candidates --copies --dat DAT --realism ../LMAST-Realism --font "../LMASTER-Mod/fonts/RobotoCondensed[wght].ttf" --logos ../LMASTER-Mod/logos --test-build
```

- [ ] Each language (English, French, German, Italian, Spanish): the
      labels read right and sit inside their tiles; the Italian TQ reads
      as TQ.
- [ ] *Short.* A Japanese disc: build it with `python SRC/patch_disc.py
      patch "<the Japanese image>" out.iso --mod modern-badges --font
      "RobotoCondensed[wght].ttf" --copies --dat DAT_JP` and look at the
      detail page and a squad list: SB, OM and CAP in the new letters,
      and the detailed badges as in the first check.
- [ ] A career on `lmaster-classic` with the switch saves and loads on
      the original disc and back (the switch stores nothing in a save).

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
      the `!!` lines
      ([`RAM_MAP.md`](DOC/RAM_MAP.md#for-achievement-authors))

## Test tools

Not a goal of their own: these help every other check
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#test-tools)).

- [ ] *Short.* The tutorial skip in France, Italy, Spain or the
      Netherlands (`--skip-nation`; England and Germany are played)
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#skipping-the-tutorial-the-opening-playoffs))
- [ ] *Short.* The launcher entries not yet tried: YAMAZAKI TEST, Talk
      and BG LIGHT TEST
      ([`SQB_FORMAT.md`](DOC/SQB_FORMAT.md#the-developer-launcher))

## Moved from TODO

These were `**test**` tasks in `TODO.md` until 2026-11-21 (Nexxus's request: checks in the game belong here, not in the task list). They are kept as they were, with the findings and the state of each; where a check above covers the same ground, this is its history.

- [ ] **test** A smaller first division (France at 18, two nations
      changed in one build), the national calendar and club ranking tabs
      and squad ages, in
      [`TESTING.md`](TESTING.md#the-starting-season)

- [ ] **test** The kits, the player and crest editors' tabs, the
      Stadiums tab and the other tabs not yet seen in the game, in
      [`TESTING.md`](TESTING.md#data)

- [ ] **test** The match policy, training plan and strong tactics checks and the dribble styles, in
      [`TESTING.md`](TESTING.md#parameters)

- [ ] **test** A raw line break in a message, in
      [`TESTING.md`](TESTING.md#text)

- [ ] **test** The sound checks, in
      [`TESTING.md`](TESTING.md#graphics-and-sound)

- [ ] **test** The save editor's pages, the Regulations tab's save and
      the separate-save folders, in
      [`TESTING.md`](TESTING.md#playing-a-mod) and
      [`TESTING.md`](TESTING.md#the-starting-season)

- [ ] **test** The managers of the Club eras switch for LMASTER full and
      max (Nexxus's idea and choices, 2026-11-19): clubs change manager
      every 3 seasons, a third of the clubs each year, better clubs
      getting better managers, every manager unique
      (`--mod club-eras`, `cluberas.py`). Seen working in PCSX2 for a
      club in era 1: the new manager, his formations and his tactics
      reach the computer club's match, and third-tier clubs in era 1 have
      theirs (Nexxus's states, 2026-11-19). A group-0 club keeps
      its retail manager and the opening playoffs are unchanged (Nexxus's
      state on `LMAST-test-0.iso`, 2026-11-19). Left to see: the later
      eras and a whole season
      ([`TESTING.md`](TESTING.md#newer-switches),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras))

- [ ] **test** The rest of the kits and sponsors (`--mod club-kits`). The
      kits, the standard, the keeper kits, the club-creation presets, third
      tier clubs in era 1 and the sponsors by tier are seen (Nexxus's
      states and reports, 2026-11-19). Left: a third-tier club past era 1,
      a club's sponsor changing from season to season but staying in its
      slice, and a top club of a big league showing a big-name sponsor in
      a career ([`TESTING.md`](TESTING.md#newer-switches),
      [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-kits))

- [ ] **test** The newer switches and the third tier's checks, in
      [`TESTING.md`](TESTING.md#the-lmaster-mod) and
      [`TESTING.md`](TESTING.md#newer-switches)

- [ ] **test** Bug: the rotating electric advert boards (the moving
      board, advert slot 4) don't show in your own stadium, only the LCD
      ones, though they show at computer clubs' grounds. Known so far:
      the moving board needs boards 43 and 52 on in the ground's row, and
      it wins over the LCD style when both are built. Mostly a level-4
      ground (Nexxus, 2026-11-10), whose rows have boards 43 and 52 off
      and the LCD set on. `--mod moving-boards` (lite) now makes those
      rows like level 3's, so computer clubs' level-4 grounds show the
      plain boards too. Left: test in PCSX2
      ([`TESTING.md`](TESTING.md#newer-switches))
      ([`STADIUM_DIR.md`](DOC/STADIUM_DIR.md#the-request-in-a-match))

- [ ] **test** Bug: a youth candidate's comments can contradict
      themselves (a great player with a lot of potential, then almost
      none). Found in the texts: the second line rates star quality or
      charisma (スター性) but 8657, 8658 and 8660–8663 say "potential";
      only 8659 says charisma, and German 8659 is wrong. `--mod
      retail-text` now rewords them as charisma (all five languages).
      Left: test in PCSX2
      ([`TESTING.md`](TESTING.md#newer-switches)),
      and find which values the two lines read
      ([`EVS_PROCEDURES.md`](DOC/EVS_PROCEDURES.md#youth-candidates-comments-partly-confirmed))

- [ ] **test** Random sponsors and kit suppliers for the clubs you don't
      manage, drawn again every season (the poll went 4-0 for it,
      Nexxus, 2026-11-10), with the licensed leagues unlicensed. Done:
      the sponsors part of `--mod club-kits` (classic, full and max) sets them from the team
      number and the season, unlicenses the 114 clubs with generated kits
      from `SRC/kits.csv`, and lets every club's kit draw its logos (the
      gate was at `0x2c54d8`); seen on Real Betis in PCSX2. Left: the
      other clubs and leagues in PCSX2
      ([`TESTING.md`](TESTING.md#newer-switches)),
      the kits corrected club by club (written from memory with 12 shirt
      patterns), the other shirt designs checked in the viewer, the
      Japanese release (the keeper kits of the 114 clubs are made now,
      with the kit standard of `club-kits`)
      ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#random-sponsors),
      [`UNIFORM_FORMAT.md`](DOC/UNIFORM_FORMAT.md#licensed-or-generated-the-flag))

- [ ] **test** Automated in-game verification: a harness that loads a
      save state and reads fields over PINE (`p2state.py` is the start),
      then checks them against what a mod expects, so a `TESTING.md` item
      that only needs a value read becomes a `regress.py` check. It runs
      on Nexxus's own PCSX2 only

- [ ] **test** The rest of the runtime memory map against the running
      game with `python SRC/ramcheck.py check` (a state in the second half of
      extra time, where the shoot-out kicks are counted, a live PINE read),
      in [`TESTING.md`](TESTING.md#the-end-point). `ramcheck.py` follows
      the heap table, the overlay registry and the career work buffer
      and checks every static row; the pointer-relative rows (P+, T+,
      slot+) are not followed yet
      ([`RAM_MAP.md`](DOC/RAM_MAP.md#for-achievement-authors))
