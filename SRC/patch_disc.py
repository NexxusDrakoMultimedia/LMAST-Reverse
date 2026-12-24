# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Patch edited game files into the disc image, DATA.CVM or DATA.ISO, for
Let's Make a Soccer Team! (PS2). A file keeps its sectors if it fits in
them; one that needs more is moved to the end of DATA.ISO.

DATA.CVM is a ROFSBLD container: a CVMH/ZONE header, then an ISO9660 image
whose table of contents (the volume descriptor and directory sectors) is
encrypted. File contents are stored as plain bytes (see
DOC/DATA_CVM_EXTRACTION.md and DOC/REBUILD.md). A replacement file of
exactly the same size can therefore be written over the original's bytes
without touching the table of contents: the directory record still gives
the same first sector and size, so nothing needs to be re-encrypted. The
disc image holds DATA.CVM as an ordinary file, so the same holds one level
up.

<image> may be:
  - the whole disc image (plain ISO9660 with DATA.CVM in its root),
  - DATA.CVM itself (starts with 'CVMH'), or
  - a decrypted DATA.ISO (plain ISO9660, as made by rofs_decrypt.py).

<path> is a file's path inside DATA.CVM as it appears under DAT/, e.g.
PARAM/PBDATA_EU.PAC (either slash, any case). Files on the disc outside
DATA.CVM take a disc: prefix, e.g. disc:SLES_541.51 or disc:DLL/SAVEPRG.REL
(whole disc images only).

--rename disc:<path>=<NEWNAME> (repeatable) renames a file on the outer
disc, keeping the name's length: it rewrites the ISO9660 directory record
and, since the disc is a UDF bridge, the UDF File Identifier Descriptor
(recomputing its tag CRC and checksum). Neither is encrypted. Other
targets in the same run still use the old name.

<target> is <path>, or <path>#<entry> for one archive entry (its index,
its name, or "header"), e.g. MESSAGE/MES.PAC#7 or PRELOAD/SIMFILE0.PAC#Regulation.tbb.

Usage:
    python patch_disc.py locate <image> <path> ...                        # where each file's bytes are
    python patch_disc.py copies <DAT> <target> ...                        # other places holding the same bytes
    python patch_disc.py patch  <image> <out_image> <target>=<file> ... [--copies] [--dat DAT] [--rename disc:<path>=<NAME>] [--mod <switch>,...] [--skip-nation <nation>] [--eras-offset <0-9>] [--realism <pack folder>] [--font <font.ttf>] [--font-jp <font.ttf>] [--logos <folder>] [--version <x.y.z>] [--test-build] [--reroll <name>,...=<hex>] [--run <run string>]
    python patch_disc.py patch  <image> --in-place <target>=<file> ... [--copies] [--dat DAT] [--mod <switch>,...]
    python patch_disc.py verify <image> <path>=<file> ...                 # does the image hold these bytes?
    python patch_disc.py switches                                         # the editions, groups and switches

--reroll and --run are the randomizer's (randomize.py, DOC/RANDOMIZER.md).
--reroll gives a seed of 8 hex digits to some of what LMASTER draws from its
own seed (lmseed.REROLLS): fixtures (needs league-balance; each league's clubs
change places in its fixture list), sponsors and kits (club-kits; kits also
swaps the clubs' starting kits) and managers (club-eras). --run puts the run
string on the title screen's banner and saves careers to -R.

`patch` re-reads every patched range afterwards. Keep an unmodified copy
of the disc: --in-place cannot be undone except by patching the original
files back. A CSO, ZSO or CHD <image> (cso.py, chd.py) is decompressed
into <out_image>, which is then patched; it can't be patched --in-place.

Size changes: the game reads a whole file as (size + 0x7ff) >> 11 sectors
(ADXF_GetFsizeSct, used at 0x307f24), so a file may grow or shrink inside
its last sector. `patch` then also rewrites the size in the file's
directory record, decrypting and re-encrypting that one sector.

Moving files: a file (or rebuilt PRELOAD pack) that needs more sectors is
written after DATA.ISO's last sector and its directory record pointed
there; its old sectors are left as they are. DATA.ISO has no free sectors
between files, and DATA.CVM is the disc's last file, followed by 10,247
zero sectors before the UDF anchor in the last sector, so DATA.CVM grows
into those (about 20 MB). That changes the ISO's volume size (PVD), the
CVMH/ZONE lengths, DATA.CVM's ISO9660 record and UDF File Entry, and the
ROFS key: the game derives it from the CVMH header, whose +0x20..+0x23
are the low bytes of the CVM's size (rofs_decrypt.header_key, from
RSU_GenerateFixedKey 0x1e7550), so the whole table of contents is
encrypted again with the new key. A file already moved to the end grows
in place on a later run. Past the free sectors the disc image grows (whole
16-sector blocks, up to a single-layer DVD's 2,295,104 sectors): its PVD
volume size, the UDF partition length in both partition descriptors and
the integrity descriptor's size table change, and the UDF end anchor moves
to the new last sector. Files outside DATA.CVM keep their size.

The Japanese release (SLPM_663.16) takes the same switches, so lmaster-lite,
lmaster-classic, lmaster-full and lmaster-max build for it (classic, full
and max with --copies and --dat DAT_JP; realism matches the pack against the Japanese textures).
third-tier is ported there, but its rules text stays as the Japanese game
has it. Each switch gives its bytes
as PAL offsets; on a Japanese disc they are found in its executable and
overlays with gamever.py (so the PAL files in ISO/ must be there) and
checked as on PAL, and a jump table's case addresses take the Japanese
addresses of the same code. A few switches do nothing there, and say so
in a note: sponsor-negotiation (the release negotiates already),
vpf-positions (it has no Virtua Pro Football import), player-editor
(it offers its editor already), drill-names (the
names are already in place), and retail-text (it is made for PAL's
text). mod-saves renames BISLPM-66316-G/C, and fanbase scales the
Japanese merchandise table, which holds half the PAL bases. See
DOC/JAPANESE_RELEASE.md#patching-a-japanese-disc.

Switches come in three levels (DOC/LMASTER_MOD.md#the-switch-levels),
and --mod takes names of any level, comma-separated (or repeated).
`switches` prints the editions, groups and switches.
Editions: --mod lmaster-lite (or lmaster) is the LMASTER Mod's fixes,
the groups training-fixes, injury-fixes, restorations, club-fixes,
match-fixes, text-fixes and title-screen; --mod lmaster-classic adds the
groups names, stadiums, graphics, eras and players, everything that keeps
a career's save as the retail game has it, both ways (DOC/LMASTER_MOD.md#the-switch-levels);
--mod lmaster-full adds the groups leagues, stadium-capacity, full-fixes,
saves and easter-eggs to classic, and --mod lmaster-max
adds the difficulty groups harder-economy and balance to full. Lite and
classic save where the retail game does. Full and
max always save to their own folders: full's careers in -F, max's in -M
(mod-saves picks M when any difficulty switch is on), and the VS data of
both in -V.
Groups: training-fixes (camp-types, camp-cities, camp-santiago,
camp-clubs, drill-names, match-aptitudes, rapid-improvements,
salesman-items, training-plan), injury-fixes (injury-value, injury-row), club-fixes (season-status, pr-cycle,
overseas-pop, cup-last16, moving-boards, rested-clubs, crest-layers,
sponsor-rounding), match-fixes
(rival-manager, press-tendency, computer-subs, match-policy,
strong-tactics, through-balls, dribble-touchline, chase-nearest,
pattern-repeats, pattern-variants, basic-combinations, vpf-styles,
vpf-positions, goal-limit),
text-fixes (retail-text),
title-screen (title-banner, credits, intro),
harder-economy (facility-tiers, wider-tickets, dearer-ads, sponsor-fees,
tv-fees, season-demand), balance (injury-odds, overseas-bases,
transfer-fees, slow-reputation, fanbase, merch-costs,
pr-costs, camp-costs, tour-costs, fresh-clubs, sponsor-offers,
world-standing, transfer-stars, full-growth, more-patterns,
long-matches, sim-ratings, real-levels, backward-runs, reach-ball, marker-recover, helper-steps-up,
onside-runs), even-balance (start-bottom,
top-flight-floor), sponsor-variety (sponsor-shuffle), leagues (league-balance, national-cups,
third-tier), restorations (injury-lines, sponsor-negotiation, mobile-site), names (real-names, own-stadium), stadiums
(real-grounds, sponsor-boards), stadium-capacity (special-stadium), saves (mod-saves),
easter-eggs (nexxus-sponsors),
graphics (realism, modern-font, modern-badges, wide-money), eras (club-eras, club-kits, sponsor-eras),
players (player-editor, import-legends, legend-accents), full-fixes (salesman-coach), and test-tools
(skip-tutorial, launcher, force-patterns), which is in no edition.
modern-font (the game's main text in Roboto Condensed, SRC/fontmod.py) and
title-banner (the LMASTER Mod's version on the title screen,
SRC/titlebanner.py) draw with a font file: --font <RobotoCondensed[wght].ttf>,
or the copy found in a LMASTER-Mod clone's fonts folder beside this
repository or in the system's fonts (an edition without one leaves them
out); --version gives the banner its version (else ../LMASTER-Mod/VERSION);
--test-build makes it read TEST BUILD instead, for a disc that is not a release.
On the Japanese release modern-font also needs the kana and kanji face,
--font-jp <NotoSansJP[wght].ttf> (or the copy found in the same places; an
edition without one leaves it out there with a note); title-banner
stamps the Japanese release's one title pack, on its stadium photograph.
modern-badges (the badges of the icon sheet in Roboto Condensed and the detail
page's detailed position badge, SRC/posbadges.py) draws with the same file and
works on both releases. intro (the screens before the title, SRC/intro.py) draws
with it too, and with the NDM logo of the --logos folder (else a LMASTER-Mod
clone's logos folder beside this repository); an edition without either leaves
it out.
nexxus-sponsors (two Easter egg main sponsors, ids 233 and 234,
SRC/nexxussponsors.py) draws their logos and boards from the six pictures in
--logos <folder> (which turns the switch on, as --realism and --font do theirs),
or LMASTER-Mod's logos folder beside this repository (an edition without them
leaves the switch out); on the Japanese release its records and words go
to that build's addresses (nexxussponsors.Release), and --test-build changes nothing
of it (its starting sponsors were removed once both were seen in the game).
third-tier turns on mod-saves and needs --copies and --dat; real-names,
realism, nexxus-sponsors and modern-badges need them too. Each switch
also works as a flag of its own (--skip-tutorial, ...). With switches and no targets,
`patch <image> <out_image>` is enough.

--skip-tutorial (test discs; whole disc image only) skips the opening
playoffs of a new career, the tutorial, but runs their schedule steps: it
sets the flag word at SLES 0x34d434 (Dummy.CheckClubEditSkip, the
developers' switch, which promotes the club) and turns RootClubEditSeq.sqb's
playoff section into InitializeFirstCheck, YearStart, MonthStart,
CheckClubEditSkip and a Call to the won route's MonthEnd, YearEnd and
Finalize, so the real year end runs (club rankings, the club's status);
RootMainSeq.sqb and RootYearStartSeq.sqb keep club creation and year
starts. On an image patched by the earlier skip it also undoes that
skip's sponsor and pwkTeam_YearEndCheck workarounds. The club must be in
England (the switch calls pwkLg_Init(0)), or in the nation --skip-nation
names (England, France, Germany, Italy, Spain or Netherlands; the
argument at SLES 0x108dc4): create the club in a city there. A smaller
league makes a quicker season test (Germany: 34 second-division games
to England's 46). See DOC/SQB_FORMAT.md.

--sponsor-negotiation (whole disc image only) turns the Sponsor screen's
main sponsor negotiation back on, as in the Japanese release. The screen's
check (DLL/SIMPRG.REL 0xc5ca0) is a stub returning 0 in PAL; the patch
makes it return 1 for a sponsor not yet negotiated with on this screen, 12
words in all (0xc5ca0 and the unused method at 0xd3748). See
DOC/SPONSOR_NEGOTIATION.md.

sponsor-rounding (whole disc image only) rounds every sponsor's and kit
supplier's fee to the nearest £20,000 (€30,000) where the candidate list
sets it, so the negotiation's money input, in steps of £10,000 or
€10,000, can reach it. Fourteen words in each of the three fee functions
(DLL/SIMPRG.REL 0x1690c0, 0x1691c8 and the suppliers' 0x1692d4), and a
branch: their unused negative-fee path holds the rounding. See
DOC/SPONSOR_NEGOTIATION.md#rounding-the-fees.

sponsor-eras (whole disc image only) changes each sponsor's operation
rating with the eras (a third of the sponsors each season, one step up or
down the scale or none, from the LMASTER seed), at the return of
plSponsor_GetDb (DLL/SIMPRG.REL 0x160e8c), and drops the operation
sentences from the 200 sponsors' descriptions (MES.PAC category 950) in
every language. --eras-offset applies. See SRC/sponsoreras.py and
DOC/LMASTER_MOD.md#sponsor-eras.

rival-manager (whole disc image only) gives the rival club the manager of
its own style. pwkTeam_Init2 finds TEAM_INIT_DATA table 6's record for the
rival's style, but its load reads record 0, so every rival had H.Raphanel;
one instruction of SLES_541.51 (0x25e6d8). See DOC/TEAMINIT_FORMAT.md.

press-tendency (whole disc image only) lets every level of a player's
press tendency count. The press readers cap it by a per-side value that
a career match leaves at 2 (cap at level 1), so levels 2-4 acted as 1;
in each of the two readers of DLL/GAMEPRG.REL the instruction that
turns a 2 into the cap 1 becomes a nop (0x9a474, 0x9a52c). See
DOC/MATCH_PARAMETERS.md#the-tendencies.

match-policy (whole disc image only) makes the match read the manager's
match policy (PlTeamData +0x4889) where it read the selection policy
(+0x4888): the tactics by period and score and the number of players the
computer takes off (DLL/GAMEPRG.REL 0xd970c, 0xf3cb0), whose groups are
the match policy's ("act boldly" and the two "use subs a lot" make the
most changes, "rarely change" the fewest). strong-tactics gives a club
much stronger than its opponent (strength ratio above 1.19) the last
column of plTeam_SetStyleTeamParam's tactics steps, where it got the
much weaker clubs' first (one instruction, SLES_541.51 0x22ef8c). See
DOC/PBDATA_FORMAT.md#the-developers-staff-editors.

through-balls (whole disc image only) lets side 1 play balls in behind
the defence. The front and killer passes' kick loops (DLL/GAMEPRG.REL
0xdfc3c, 0xdd248, 0xdd580, 0xdd888) negated the defenders' line for
side 1 but not the kick's target, so side 1 (one club in each half)
took no through ball; each loop's five words compare y < line for side
1 instead. See DOC/LMASTER_MOD.md#status.

pattern-repeats (whole disc image only) stops a computer club drawing
one attack pattern two or three times. The draw's repeat check
(DLL/GAMEPRG.REL 0x14c268) compared p + 60 with the stored records
16p + 44, so it never caught a repeat; it now compares patterns, and the
draw loop counts its draws so a club with fewer than three patterns
can't hang match setup. pattern-variants (a candidate, with
pattern-repeats' words) stores each drawn pattern as its base record or
its alternative 16p + 45, which retail never loads, by a bit of the draw
already made (0x14c728-0x14c77c), and names an alternative as its
pattern (0x14ccd8). basic-combinations adds 11 of the basic records in
no set to the sets of their range: the three tables (0x28c7f0, 0x28c820,
0x28c850) become byte tables of 13, 14 and 20, and the shuffles take that
many. Eight of them (42-45, 48, 50, 51 and 57) get repaired scripts in
GAME/COMBINATION2.CSB, since their own never wait for a receiver to get
the ball. The other 11 can't play as designed (an empty area preset, a
preset that can fail, or a pass to the far wing).
See DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations.

force-patterns (test-tools, whole disc image only) makes attack patterns
start far more often, so a test match shows them: a club in possession
tries its patterns every 6th call of the try (DLL/GAMEPRG.REL 0xc10c0,
60 on retail, about once a second) and no pattern needs the ball
holder's roll (0xc179c: every record passes as a basic one does), nor
the ball holder's zone (0xc1e9c-0xc1ec4: the candidate test checks the
kind first and the zone only for basic records). A pattern still needs a
player for every slot. It changes how the game plays, so it is in no
edition. See DOC/LMASTER_MOD.md#test-tools.

more-patterns (balance, whole disc image only) makes attack patterns
start a little more often (Nexxus's choice, 2026-12-20): the try runs on
every 30th call (DLL/GAMEPRG.REL 0xc10c0). The zones and the roll stay.
With force-patterns the period is force-patterns' 6.

long-matches (balance, whole disc image only) makes matches longer
(Ohayoghurt's idea; Nexxus's choice, 2026-12-22): a 3D match lasts 6
real minutes instead of 4 (DLL/GAMEPRG.REL 0x2948), and a simulated
match plays two attacks in each of the five long stretches of normal
time (5-15, 15-30, 30-45, 50-65 and 65-80 minutes), 14 instead of 9,
through a map of steps to records that the step getter
(DLL/SIMPRG.REL 0x173ef0) reads from the code segment. Extra time is
as it was.

goal-limit (match-fixes, whole disc image only) lets a side score more
than nine (Nexxus's choice, 2026-12-24). The recorded result is counted
from a log of 9 goals a side, so the retail game records 10-9 as 9-9;
the log now holds 32 a side, every goal counts, and the result's list of
scorers, which both sides share, keeps the first 17 (SLES_541.51
0x210068, 0x2101f0, 0x210204, 0x210c64, 0x210cc0 and 0x2124f8).

sim-ratings (balance, whole disc image only) makes a simulated match
rate its players as a 3D match does (Nexxus's choice, 2026-12-22): each
rating goes through GetEvalPointRev, so it lies in 4.0-9.0 in half
points (DLL/SIMPRG.REL 0x1728f8), and the base by the player's grade
(the table at 0x2464b0) is 0.6 lower, 5.0-6.5.

dribble-touchline (a candidate, whole disc image only) keeps a dribble
3 m inside the lines, so a throw-in's receiver no longer pushes the ball
straight out. The dribble's validity (DLL/GAMEPRG.REL 0xe38f8) tests its
short look-ahead with the on-pitch test at margin 0 (0xe3d1c); it now
tests it at -30, so a dribble whose look-ahead ends within 30 units of
a touchline or goal line is invalid, along the line too. See
DOC/MATCH_AI.md#editing.

player-popularity (information, whole disc image only, needs --copies) adds
a row to the second page of a player's details: the home and overseas
popularity of the players in your squad, which the game keeps but never
shows. Both releases. See DOC/INFORMATION_MENU.md#a-players-popularity.

backward-runs (balance, whole disc image only) stops a player with the ball
running back toward his own goal by choice: the game's rule against a
dribble back holds in the attacking third too (DLL/GAMEPRG.REL 0xe3fe0),
and a player who has beaten his man but finds no room stops and shields
the ball, where the retail game sent one side toward its own goal
(0xfa920). Both releases. See DOC/MATCH_AI.md#editing.

reach-ball (balance, whole disc image only) sends a player with the ball
to it when it lies still out of his reach, where the retail game let him
stand, shield or circle beside it with nobody else allowed to go for it
(the stop order, DLL/GAMEPRG.REL 0x113010). Set pieces keep the game's
code. Both releases. See DOC/MATCH_AI.md#editing.

marker-recover (balance, whole disc image only) lets a defender who has
lost the man he marks find him again after about 3 seconds once the man
is in front of him, where the retail game also waited for the ball to
reach the man (DLL/GAMEPRG.REL 0x120298), and starts him afresh when he
is given a different man (0xb318c). Both releases. See
DOC/MATCH_AI.md#editing.

helper-steps-up (balance, whole disc image only) lets a defender who is
helping against the ball carrier take over when the one closing him down
is beaten, where the retail game never considers a helper
(DLL/GAMEPRG.REL 0xb0664). Both releases. See DOC/MATCH_AI.md#editing.

onside-runs (balance, whole disc image only) sends a forward who is
already offside back level with the last defender when he waits for the
ball, instead of about half a metre offside
(DLL/GAMEPRG.REL 0x11a774 and 0x119508). Both releases. See
DOC/MATCH_AI.md#editing.

chase-nearest (a candidate) sends the team-mate who would reach a pass in
flight first after it, when he is an outfield player and 0.3 s sooner
than the receiver. Retail always sends the receiver (the duty function
DLL/GAMEPRG.REL 0xb42f0 never compares him with his team-mates), so a
pass that runs past him is chased across the pitch. The branch at
0xb4454 goes to an unreferenced method at 0xa5f68 that reads the side's
reach-time list. See DOC/MATCH_AI.md#who-goes-for-a-pass-in-flight.

computer-subs (whole disc image only) makes a computer side take off
its tired players and a lightly injured one first. Its ranking
(DLL/GAMEPRG.REL 0xf4750) weighed stamina 0-1 against mindedness 0-99,
so stamina hardly counted, and read no injury; it is rewritten in its
own words with the mindedness over 99 and a light injury (the PlGiTask
squad's flag 0x200) taking 1.0 off. See
DOC/MATCH_PARAMETERS.md#the-computers-substitutions.

rested-clubs caps computer clubs' players' fatigue at 500, as auto-rest
level 3 keeps yours. SLES 0x24af58 rolls their fatigue afresh from the
turn of the season (10 x rand(turn), clamped to 0..1000), so it grew
all season; the clamp's top becomes 500. fresh-clubs (balance) turns it
on with 100, as auto-rest level 1. See
DOC/TRAINING_FORMAT.md#computer-clubs-fatigue.

third-tier also lists each nation's third tier in the Information
screen's Competitions menu, a fixed table at DLL/SIMPRG.REL 0x213a40, in
the cup qualifying entry's slot, with a league's pages (merged from the
tier-menu test switch, which is now an alias). It gives each tier a
made-up Records page from its own clubs (a routine and table in the code
segment), a Match description (MES.PAC 30001:150-155, whose files then
take more sectors) and its clubs their main league (CLUB_RANK_SYSTEM.TBB
table 4, for the player screen's league block). See
DOC/SCHEDULE_FORMAT.md#competitions and DOC/LMASTER_MOD.md#the-third-tier-in-the-information-menu.

national-cups moves the World National Cup (UIDs 114-122) and the Euro
National Cup (98-102) one turn earlier (schedule.shift_pack), so the World
Cup final is no longer on the year's last turn, where the season ended
before its results could be viewed. It writes PARAM/SCHEDULE_SYSTEM.PAC
and its copy in PRELOAD/STATIONFILE.PAC. The national-team calendar moves
with them (PARAM/SCHEDULE_LIST.TBB and its copies in
PRELOAD/SIMLOCALMEM0-6.PAC): in the tournament years the matches and the
release are a turn earlier, and the call-up stays on turn 88 with the
first group game. With a SCHEDULE_SYSTEM.PAC target (leaguesize.py build,
a league of another size) the cups are moved in the target's bytes, and
--copies carries them to STATIONFILE.PAC. A SCHEDULE_LIST.TBB target (a
calendar edited with natcal.py) is moved the same way, and its --copies
go to the SIMLOCALMEM packs. See DOC/LMASTER_MOD.md.

league-balance rebuilds the league schedules that send a club to one
venue up to 9 times running: the 22-club leagues (UIDs 11, 30, 40, 48),
the 26-club English second division (1) and the 8-club VS leagues
(154-155), with schedule.balance_pack at their own size, so no club plays
more than two games running at home or away. Same clubs, game days and
turns; only PARAM/SCHEDULE_COMPETITION.PAC changes, and its .HED doesn't.
A SCHEDULE_COMPETITION.PAC target (leaguesize.py build) is balanced in
its own bytes. See DOC/SCHEDULE_FORMAT.md#writing.

camp-types lowers every camp type in PARAM/CAMP_LIST.TBB by one. The
camp booking stores the record's type (1-87), but the training table
(TRAINING_LIST table 10) and the theme table at SLES 0x552cd0 are read
with it as 0-86, so every camp trained and judged its themes as the next
type (Parma, a goalkeeper camp, trained no keeping). camp-cities moves the
seven English camps that PAL left on the Japanese city ids (Liverpool's
camp was in Scunthorpe) to their PAL towns, in CAMP_LIST.TBB and
CAMP_EXPLANE.TBB. camp-santiago keys Santiago's description in
CAMP_EXPLANE.TBB to its camp's city (774, not 764), and camp-clubs (whole
disc image only) makes the camp's clubs list (SIMPRG.REL 0x4c8f8) read all
737 pairs of CAMP_LIST table 1, one instruction. See DOC/CAMP_FORMAT.md.

drill-names gives drills 75-86 their own names in the European languages.
PAL's names (MES.PAC category 801, message 971 + practice) are one
message early and end with an added "Jackknife", so the drill named Pass
training trained shooting. The names move one message later in
801_1-6.mbb and their copies (entry 28 of PRELOAD/SIMFILE1-6.PAC); the
jackknife name goes to 1045, the dummy drill 74 no coach teaches. A
MES.PAC target gets the fix in its own bytes. The Japanese release has
the right numbering and is left alone. See DOC/TRAINING_FORMAT.md.

match-aptitudes lets full backs, centre backs, side and attacking
midfielders learn their position from matches. Match growth keeps a
gain in aptitudes 33-41 only for the player's own line and side (SLES
0x2468a4), and TRAINING_LIST.TBB table 11 had those four rows' aptitude
in the other column of the pair (34/35, 38/39). The values move to the
allowed column, 12 bytes, in the file and its SIMFILE copies; both
releases. See DOC/TRAINING_FORMAT.md.

rapid-improvements (whole disc image only) makes a rapid improvement
raise full backs, centre backs, side and attacking midfielders in their
own position's abilities. The table of its gains (SLES 0x54d6f8, a row of
64 per position kind) has the full back's row and the centre back's the
wrong way round, and the side and the attacking midfielder's, but for the
position aptitudes; the rows change places. Both releases. See
DOC/PBDATA_FORMAT.md#rapid-improvement.

real-levels (balance, whole disc image only, needs --copies and --dat as
the edition does) raises the real players to the level of the made-up
greats: reallevels.py writes SRC/reallevels.csv into PBDATA_EU.PAC, and
the executable's group table (0x52fbf8) follows the new ranks and main
positions. A PBDATA_EU.PAC target keeps the players it changed itself.
The Japanese release, whose players are others, is left alone. See
DOC/LMASTER_MOD.md#real-levels.

retail-text fixes messages the retail game gets wrong: point 2 of the
Game Over conditions for Spain and the Netherlands (MES.PAC 487:1204 and
1205) names their own league and place where some languages name
Italy's, Spain's or Germany's, the Spanish intro (487:1100) says 26 clubs
for 216, team 435's name is Al-Hyde, not AL-Hyde (categories 3, 4
and 100003, and their STATIONMES and SIMLOCALMEM copies), and the youth
academy's second comment on a candidate (700:8657-8663) rates charisma
(the Japanese text's star quality) instead of potential, and its
TACTICSLARGE and TACTICSMATCHLARGE copies get the same bytes, and five
of the player editor's legend names (2000:9064-9264) are spelt right
(Kohler, Sammer, Kempes). Its translations of 9 and 11 grow their
STATIONMES copies, so it rebuilds those packs (in their sectors). A MES.PAC
target gets the fixes in its own bytes; the Japanese release is left
alone. See DOC/LMASTER_MOD.md#retail-text-fixes.

real-names (LMASTER classic, full and max) gives every league, competition, club
and national team its real name of the era, in the five European
languages: realnames.py writes SRC/realnames.csv's names into MES.PAC's
name lists and the English messages that mention a competition. The
lists grow, so it brings MES.PAC whole and needs --copies (and --dat) for
the STATIONMES copies; it runs after the third tier's text. On the
Japanese release the names are realnames_ja_draft.csv's half-width
katakana (Claude's, unchecked), written into the Japanese text (slot 0;
the names the disc already has right and the competitions' mentions in
other messages are left). The names include each club's stadium (category 10). It also
gives Bayern's keeper, Cahwan, his real name, Oliver Kahn, in the player
database the release reads (PBDATA_EU.PAC; PBDATA_JP.PAC, in katakana,
on the Japanese release). See DOC/LMASTER_MOD.md#real-names.

special-stadium (LMASTER full and max) makes the Special stadium, the
biggest a club can build, hold 100,000 at each level instead of 110,000,
and the match stadiums of such a ground (STADIUM_DATA 96-101) with it.
See DOC/LMASTER_MOD.md#stadiums.

real-grounds (LMASTER classic, full and max) puts each club at a ground of its
real 2005-06 capacity, rounded to 5,000 (SRC/grounds.csv), with a look to
fit: your own ground's ladder up to 35,000 and at 50,000-60,000,
STADIUM_DATA ids 102-118 for 20,000-30,000 (aw01a: 103, 105, 107),
40,000-45,000 (the ho03a model: 102, 104, 106), 40,000-50,000 (aw03a:
112, 113, 115) and 65,000-90,000 (the aw04b bowl), built like those
grounds (BUILD_STADIUM rows copied). Only Camp Nou, at 100,000, uses the
ho04a bowl (the Special stadium's ids 96-101). The clubs of one size are
spread over as many ids as possible, each within 3,000 of its real size.
The rival's ground (114) stays its own. It turns on special-stadium (the
100,000 ids). A target PLRESOURCESIM.PAC or
STADIUM_DATA.TBB takes the change in its own bytes, unless its own edit
is in the way.

sponsor-boards (LMASTER classic, full and max) draws every stadium's 12
advert boards afresh (BUILD_STADIUM.TBB), a fixed shuffle per stadium
(the rival's ground keeps its own), from a window of 52 of the 200
sponsor logos sorted by their sponsor's fee that slides with the ground's
size, so the bigger grounds show the bigger sponsors (stadium.py boards);
the retail grounds use 119 of the logos. The adidas board the match adds stays. moving-boards
(every LMASTER edition) makes the last ground's board switches like
the level before it (BUILD_STADIUM rows 96-101, bytes 42-69), so the
moving board bought at an earlier ground still shows. See
DOC/LMASTER_MOD.md#stadiums.

crest-layers (every LMASTER edition) mends the three short layer
tables of EMBLEM/EDIT_EMBLEM.TBB (93, 101, 105: samples 20, 22 and 23,
layer 1), whose record 4 lost its key and holds a stray byte, so the
crest editor found nothing for keys 4-11 there (emblem.py
fixlayers). The file keeps its size; no preset crest uses those keys.
See DOC/EMBLEM_DIR.md#the-layer-tables-12143.

club-kits (LMASTER classic, full and max; with kit eras, the kit standard and the
sponsor tiers it is one switch, the parts below the sponsors' code) gives the
computer clubs' kits a
main sponsor and a kit supplier, drawn again every season. In the retail
game only your club and the rival show them, because pwkTeam_GetUnif
(SLES 0x26e9d8) sets them to 0 for every other club. Its two stores at
0x26ec1c and 0x26ec24 become a call to code in the LMASTER code segment,
and a jump at 0x2c54d8 (CUniformBuilder::_setup_texture_list) lets every
club but the national teams use the sponsor and supplier logo lists. The
114 Italian, Spanish and Dutch clubs of SRC/kits.csv lose their
licensed kits and get generated ones (UNIFORM_LIST.TBB and its SIMFILE
copies, uniform.apply_kits), since a licensed kit carries its sponsor in
the texture. The code is PAL's; the Japanese release is left alone. See
DOC/LMASTER_MOD.md#random-sponsors.

realism (LMASTER classic, full and max) puts LMAST Realism's crests and match
pictures in the texture packs (texmap.py apply, DOC/TEXMAP.md), with a
2 px transparent edge on the licensed crests. The pack is not in the
repository: --realism names its replacements folder (or the pack's
folder), else a LMAST-Realism clone beside this repository is used; an
edition without the pack leaves the switch out. It needs --copies and
--dat. See DOC/LMASTER_MOD.md#lmast-realism-on-the-disc.

own-stadium (LMASTER classic, full and max; whole disc image only) names your
club's stadium after you, "<your name> Stadium", where the game used your
city: VarBuf_MakeMyStadium reads variable slot 0, not 3 (SLES 0x11eafc).

injury-value (whole disc image only) sets the first minimum of kind-6
injuries in the value table (SLES 0x532d70) from 1600 to 16001, where the
kinds before it end. injury-row (whole disc image only) clamps
judgeKegaKind's table row to 10 (SLES 0x21a08c, 6 words), so a player of
35 or more at full fatigue no longer reads past the injury tables; see
DOC/INJURIES.md. vpf-styles (whole disc image only) fixes the Virtua Pro
Football import's play-style sort: its compare
(DLL/SAVEPRG.REL 0x3df00) subtracted pointers, so only styles 1-4 could
come in; 4 words make it compare the ratings, best first (through the
tail of the executable's strcmp, 0x31a5b4), and one more (0x3dfe0) rates
style 0, "none", at 0 in the sorted copy, so it never takes a slot. See
DOC/PMPLAYER_FORMAT.md. vpf-positions (whole disc image only) stops every
imported player from getting goalkeeping level 2: the import stored only
the first of the three positions, leaving the others 0 (GK) instead of
13 (none). The main-position picker (DLL/SAVEPRG.REL 0x3ddc8) gets its
9-case jump table replaced by the same cells worked out in a few words,
and the words saved write 13 to the second and third positions of the
edit work and the PlPinfo. player-editor (LMASTER classic, full and max; whole
disc image only) lets the year start offer the game's own player editor
whatever the game settings' VPF Import is, as the Japanese release does:
CheckActionPlayerData (DLL/SAVEPRG.REL 0x45900, 0x4590c) ends at once
with branch 0, not 1 or the VPF load, so event 19 runs. In the editor, No to "load a Virtua Pro Football
player?" goes on to the build from scratch (DLL/YRSTPRG.REL 0x27f0:
state 9, not 22, the end), and the question (MES.PAC 2000:3149) says
so in all five languages. MES.PAC goes as a whole file, so it needs
--copies; see DOC/GAME_FLOW.md.

season-status (whole disc image only) restores the season-ticket status
factor: pwkUnkei_GetExpectSeat scales demand by club status in bands of
10,000 (0.5 up to 1.0 above 50,000), but its tests gave every status over
10,000 the 0.6 band. 31 words of SLES_541.51 from 0x272840 rewrite the
ladder. See DOC/ECONOMY.md#season-tickets.

facility-tiers (plrcommon.facility_tiers) doubles every facility's build
costs and upkeep, and more for the bigger levels: grounds x2 and x4,
club houses x2 and x4 (the starting one's upkeep x2), stadiums x2 for
15,000-25,000, x3 for 30,000-40,000, x5 (upkeep x4) for 50,000-60,000 and
x3.5 (upkeep x6) for 110,000. It writes PARAM/PLRESOURCECOMMON.PAC and its
copy in PRELOAD/STATIONFILE.PAC. wider-tickets (whole disc image only)
lets both ticket screens go up to 480 (£80; SIMPRG.REL 0x3ef98, 0x3d1e4)
and respaces the ticket demand table (SLES 0x556120, 0x556250) over
60-480, with crowds above 300 falling so 480 draws half of 300's.
dearer-ads (whole disc image only) halves what the ad budget buys and
doubles its maximum to 60,000,000 (£10M): the plan screen's limit and
the popularity and ticket demand steps (SLES 0x268ce0, 0x2719e0,
0x271a88, 0x271aa0). sponsor-fees and tv-fees (whole disc image only)
keep sponsor fees and TV offers up to £2M and halve the part above
(SIMPRG.REL 0x23d978, 212 sponsors; 0x241780, 19 TV offers).
season-demand (whole disc image only) halves season-ticket demand
(pwkUnkei_GetExpectSeat's divisor, SLES 0x272a10). See DOC/ECONOMY.md.

injury-odds (whole disc image only) doubles the chance of an injury of six
months or more in every row of the practice and match kind tables (SLES
0x532c28, 0x532c90), to at least 2% and 5% of a row, taking it from kind
3 and then kind 0, which leaves light match injuries as they were.
injury-lines (whole disc image only) brings back the "two months" and
"nine months" condition lines: plPinfo_KegaRecoverDaysChno's heavy ladder
(SLES 0x216e14, 15 words) gets thresholds 4,000 and 12,500 too, and
category 200's messages 4 and 7 get French, German, Italian and Spanish
text in MES.PAC and its PRELOAD copies (SIMFILE, TACTICSLARGE and
TACTICSMATCHLARGE 2-5), the same size as the placeholders they replace.
See DOC/INJURIES.md.
salesman-items (whole disc image only) fixes two of the travelling
salesman's items: the Lead-Spike Boots get the strength boost the
headphones had, and the headphones abilities 26-32 in code written over
the crosses boost (SLES 0x5313c8, 0x2105d0). salesman-coach (whole disc
image only; full and max) gives the special training coach's follow-up
(EVENT 190, in EVENT/EVSDATABIN_EVENT.BIN and PRELOAD/SIMFILE0-6.PAC)
flag 336, the unused boost to abilities 59-63, and event 188 clears it
8 turns later (SIMPRG.REL 0x1d8cc0, 0x1d8cf0, 0x1d92a8). See
DOC/EVSDATABIN_FORMAT.md#the-salesmans-items.

training-plan (whole disc image only) gives the coach's training plan a
row for each of the 8 training policies: retail has 6 rows and clamps
the policy to 5, so man-marking, physical, formation, condition and match
practice got the rows of the names after them. The 8 rows (two of them
new, man-marking and condition) go to the code segment, and the plan
(SIMPRG.REL 0xf0848-0xf0948) reads them there. See
DOC/PBDATA_FORMAT.md#the-developers-staff-editors.

overseas-bases (whole disc image only) doubles the 13 overseas bases'
costs in PLRESOURCESIM.PAC entry 1 (and its PRELOAD/SIMLOCALMEM0-6.PAC
copies), which doubles their investment and upkeep too; what a level
does is unchanged, so every pound buys half as much, as with dearer-ads.
See DOC/PLRESOURCESIM_FORMAT.md#entry-1-overseas-branches.

transfer-fees (whole disc image only) doubles the base of every transfer
fee (SLES 0x247288, 1,350,000.0 -> 2,700,000.0) and raises price kind 1's
cap from 7,200,000 to 15,000,000 (£120M -> £250M) in all four
currencies (the initializer at 0x24a140). With its fee tiers part (the whole disc
image only) it also multiplies the transfer fee's factor by player rank (SLES 0x398478,
16 ranks x 6 club-rank bands) by tier: ranks 0-5 x2, 6-11 x1.5, 12-14
x2, 15 x3, so lesser players cost about four times the retail fee with
transfer-fees and the best reach about £246M. slow-reputation (whole disc
image only) halves what raises club status: a match's win and draw
factors (SLES 0x399668), the points for final places (0x555188,
0x555260, 0x555288) and the yearly 500 (0x26e2c4); losses stay.
start-bottom (whole disc image only) puts a new club last in its first
world ranking (after the opening playoffs): the year end's sort (SIMPRG.REL
0x1522c0) moves your club below every other when it had no position
before, through an unused method at 0x157ec8. See
DOC/SAVE_FORMAT.md#fields-found-so-far.
third-tier (whole disc image only, with --copies and --dat; in
lmaster-full and lmaster-max; turns on mod-saves) adds the LMASTER third
tier: a hidden league under each second division, competitions 50-55, as
schedule UIDs 165-170 (3 clubs) and, for your nation, 171-176 (5 clubs).
Each season the second division's last club goes down and the tier's
winner comes up; your second division has its real size, two of its
clubs starting in the tier; finishing last in it ends the game after one
season. Each nation's lower cup (the English League Cup, the Club Cups)
takes all of its tier's clubs too, its qualifying round as it was, and
starts on Dec w1 midweek (turn 40). Clubs 442-459 become full clubs
(block 2 records, squads added to
OTEAMMEMBER.TBB, the club checks, loops and lists that stopped at 441),
the save grows (block 2 by their 18 records, block 5 by the past records
of competitions 49-55), and the schedule files grow (SCHEDULE_SYSTEM,
SCHEDULE_COMPETITION, SCHEDULE_TEAM_ENTRY, REGULATION, CLUBRESULT and
PLRRSRC_INITTEAMDATA, with their PRELOAD copies). The messages that state
these rules (the advisor's intro and warning, Game Over conditions, the
second divisions' rules screens and season-start news) are rewritten in
the five European languages, in MES.PAC or a MES.PAC target, with the
NEWS packs' copies (DOC/LMASTER_MOD.md#the-text). Its saves don't load
in the retail game, nor the other way round; `save.py convert` carries a
career over. See DOC/UID_LIMITS.md, DOC/CLUB_LIMITS.md,
DOC/SAVE_FORMAT.md and DOC/LMASTER_MOD.md. The names it was built as,
save-expand, tier-clubs, tier-lists, tier-uids and one-season-end, are
taken as third-tier.

fanbase (whole disc image only) scales the merchandise base by
supporters (SIMPRG.REL 0x1d9ec8, 17 rows) from x0.5 at the bottom to x3
at the top, makes walk-up crowds and season-ticket demand count home
popularity at 195 in place of 130 with the fixed part 1,500 in place of
3,000 a step (SLES 0x2722d8, 0x2722f0, 0x2728ec, 0x2728f0), and widens
the TV offers' popularity factor from 0.9-1.15 to 0.75-1.25 (SIMPRG.REL
0x163a60-0x163b2c). merch-costs (whole disc image only) makes a unit of
merchandise stock cost 50% of its shop price instead of 30% (SIMPRG.REL
0xbcce4) and halves the bulk discounts
(0x1d10d8: 100, 95, ... 60 -> 100, 97, 95, 92, 90, 87, 85, 80). See
DOC/ECONOMY.md.

pr-cycle (whole disc image only) fixes the business cycle's effect on a
PR event's chance: plClubEvent_Execute's ladder (SLES 0x20dfb0, 11 words)
read the wrong byte of the event's record for every cycle, so the boom's
+20 never applied and an average economy took 10 off; now cycles 0-4 add
bytes 1, 2, none, 3 and 4. mobile-site (whole disc image only) brings
back the cut PR event 37, Renew Mobile Site, which plClubEvent_GetList
always cleared (SLES 0x20e868, now a nop); it is offered by its own
record, from 2010-11. pr-costs (whole disc image only) doubles PR
event costs (plClubEvent_GetCost's x 300 -> x 600, 0x20deec), and
camp-costs and tour-costs (whole disc image only) scale the camp rates
(SIMPRG.REL 0x1ce4e8, 8 x 14) by 2 and the tour rates (0x1ce6c0, 14) by
3. See DOC/ECONOMY.md#pr-events and #camps-and-tours.

overseas-pop (whole disc image only) fixes the overseas popularity
factor by your best player's rank from a region (SLES 0x554ec8, 1.02 up
to 1.47 in steps of 0.03): rank 2's 10.8 becomes 1.08. cup-last16 (whole
disc image only) gives the European Club Cup's popularity points for
the last 16 (60, overseas none) to the last 16, which got nothing while
the last 32 got them: 3 words at SLES 0x26894c-0x268970. See
DOC/ECONOMY.md#supporter-popularity and #titles.

--mod-saves (whole disc image only) gives a modded disc its own saves: the
memory-card folders become BESLES-54151-Fnnn for career saves (-G on the
original), or -Mnnn on a disc with any harder-economy or balance switch
(LMASTER max), and BESLES-54151-Vnnn for VS data (-C on the original),
the whole change being one letter in each of two names in SLES_541.51
(0x5213e8, 0x5213f8; MC::CFcEuroIF::initialize 0x12ad38). Discs built
before 2026-10-27 used -M and -D; save.py rename moves a save to the new
names. The original game never opens them, and a modded game's VS teams
can't reach Virtua Pro Football or an unmodded VS mode. The serial stays
SLES-54151, so PCSX2's GameDB entry still applies (its D-pad clamp fix
and memory-card filters). See
DOC/SAVE_FORMAT.md#separate-saves-for-a-modded-disc.

Every patch of a whole disc image ends with the executable's PCSX2 CRC
(the XOR of its 32-bit words; 3CB245D5 unmodified). PCSX2 names a game's
settings and savestates SLES-54151_<CRC>, and keys patches and cheats on
it, so a disc with a changed executable keeps its own.

--launcher boots into the developers' launcher, a debug menu of test
modules (viewers, screen tests, MAIN GAME START): it turns RootMainSeq.sqb's
branch past the launcher at 0x98 into BranchIfZero, 1 byte. It works on
DATA.CVM or DATA.ISO too. See DOC/SQB_FORMAT.md#the-developer-launcher.

Copies: the same data is often on the disc more than once. PRELOAD/*.PAC
bundles hold copies of loose files (REGULATION.TBB is in all seven
SIMFILE packs) and of MES.PAC entries, and a .HED repeats its archive's
header. `patch` indexes DAT/ (or --dat) and, for every file, header or
entry whose bytes the edit changes, lists the other places holding the
same bytes. Those with the same name are copies the game may read
instead; --copies writes the new bytes into them too. Identical data
under other names (shared stadium parts, say) is only reported.

PRELOAD packs: an entry that changes size (a message file mbb.py grew
into its MES.PAC slot, say) is written by rebuilding its pack with
pac.build_binpac, which moves the later entries; the pack may grow to the
end of its last sector, and one that needs more is moved (above).
Entries of a PRELOAD pack, as copies or as <path>#<entry> targets, are
located through the header the pack has in the image now, so a second
run works on a rebuilt pack. Any other copy is a fixed-size slot and
keeps the old data, with a warning.

Other archives: a <path>#<entry> target of another self-describing
archive that changes size rebuilds the archive (rebuild_entry_targets)
and is then a whole-archive target, so --copies carries the new header
to its .HED and the file moves if it outgrows its sectors.

Indexes in the executable: the game finds MES.PAC's files through a
copy of its index (SLES 0x34df50, CFcEuro_MsgResource::Execute 0x10f4b0)
and the Acrobata scenes through one of AcrobataPackFile.pac's (0x3a3b08).
When either archive is a target, `patch` finds that table by the records
of the archive on the disc and rewrites the ones that change; that needs
the whole disc image. See DOC/REBUILD.md#archives.
"""
import bisect
import functools
import os
import re
import shutil
import struct
import sys

from extract_disc import walk_iso, IsoEntry, SECTOR, PVD_SECTOR, DIR_FLAG
import cso
import rofs_decrypt

DISC = "disc:"
CVM_MAGIC = b"CVMH"
ISO_MAGIC = b"CD001"
CVM_NAME = "DATA.CVM"
CHUNK = 0x1000000


class SectorView:
    """File-like view of the ISO9660 image inside a container. Offsets are
    ISO offsets; `base` is where ISO sector 0 starts in the file. With a
    key, every sector read is decrypted, which is only right for the
    table of contents: walk_iso reads nothing else."""

    def __init__(self, f, base, key=None, zone_shift=0):
        self.f, self.base, self.key, self.zone_shift = f, base, key, zone_shift
        self.pos = 0

    def seek(self, pos):
        self.pos = pos

    def read(self, size):
        self.f.seek(self.base + self.pos)
        data = self.f.read(size)
        if self.key is not None:
            if self.pos % SECTOR or len(data) % SECTOR:
                raise ValueError("encrypted reads must be whole sectors")
            # rofs_decrypt._decrypt_iso_sector: logical sector =
            # ISO sector + zone sector - ISO start sector.
            data = rofs_decrypt.decrypt_sectors(
                data, self.pos // SECTOR + self.zone_shift, SECTOR, self.key)
        self.pos += len(data)
        return data


class Image:
    """Finds every DATA.CVM file's byte range in a disc image, DATA.CVM or
    DATA.ISO."""

    def __init__(self, path, key=None):
        self.path = path
        with open(path, "rb") as f:
            head = f.read(4)
            f.seek(PVD_SECTOR * SECTOR + 1)
            iso = f.read(5) == ISO_MAGIC
            self.cvm_base = self.cvm_size = None
            if head == CVM_MAGIC:
                self.kind, cvm_base = "DATA.CVM", 0
                self.cvm_size = os.path.getsize(path)
            elif iso:
                outer = {e.path.upper(): e for e in walk_iso(SectorView(f, 0))}
                if CVM_NAME in outer:
                    self.kind = "disc image"
                    cvm_base = outer[CVM_NAME].extent * SECTOR
                    self.cvm_range = (cvm_base, outer[CVM_NAME].size)
                    self.cvm_size = outer[CVM_NAME].size
                    f.seek(PVD_SECTOR * SECTOR + 80)
                    self.disc_sectors = struct.unpack("<I", f.read(4))[0]
                else:
                    self.kind, cvm_base = "DATA.ISO", None
            else:
                raise ValueError("%s: not a disc image, DATA.CVM or DATA.ISO" % path)

            if cvm_base is None:
                view = SectorView(f, 0)
            else:
                f.seek(cvm_base)
                if f.read(4) != CVM_MAGIC:
                    raise ValueError("%s: DATA.CVM does not start with CVMH" % path)
                # read_cvm_header seeks to 0, so give it a view of the CVM.
                hdr = rofs_decrypt.read_cvm_header(_Offset(f, cvm_base))
                if key is None:
                    # The game derives the key from the CVMH sector, so a
                    # resized DATA.CVM has its own (rofs_decrypt.header_key).
                    f.seek(cvm_base)
                    key = rofs_decrypt.header_key(f.read(SECTOR)) or rofs_decrypt.DEFAULT_KEY
                base = cvm_base + hdr["iso_start_sector"] * SECTOR
                shift = hdr["iso_zone_sector"] - hdr["iso_start_sector"]
                view = SectorView(f, base, key if hdr["encrypted"] else None, shift)
                self.cvm_base, self.iso_start = cvm_base, hdr["iso_start_sector"]
            self.iso_base, self.key, self.zone_shift = view.base, view.key, view.zone_shift
            # The ISO's volume space size (PVD +80): where moved files go.
            view.seek(PVD_SECTOR * SECTOR)
            self.iso_sectors = struct.unpack_from("<I", view.read(SECTOR), 80)[0]
            try:
                self.files = {e.path.upper(): e for e in walk_iso(view) if not e.is_dir}
            except ValueError as e:
                raise ValueError("%s: can't read the table of contents (%s); wrong key?"
                                 % (path, e))
            # Files outside DATA.CVM (SLES_541.51, DLL/*.REL, ...) are
            # "disc:<path>"; their sectors count from the start of the image.
            if self.kind == "disc image":
                for e in outer.values():
                    if not e.is_dir and e.path.upper() != CVM_NAME:
                        d = IsoEntry(DISC + e.path, e.extent, e.size, False, e.mtime)
                        self.files[d.path.upper()] = d
        self.port = Port(self) if norm(JP_EXE_FILE) in self.files else None

    def entry(self, path):
        if self.port is not None and norm(path) == norm(PAL_EXE_FILE):
            path = JP_EXE_FILE
        e = self.files.get(path.replace("\\", "/").strip("/").upper())
        if e is None:
            if path.lower().startswith(DISC) and self.kind != "disc image":
                raise ValueError("%s: disc: paths need the whole disc image, not %s"
                                 % (path, self.kind))
            raise ValueError("%s is not in %s" % (path, self.path))
        return e

    def offset(self, entry):
        if entry.path.startswith(DISC):
            return entry.extent * SECTOR
        return self.iso_base + entry.extent * SECTOR

    def toc(self, f):
        """View of the DATA.CVM image that decrypts table-of-contents reads."""
        return SectorView(f, self.iso_base, self.key, self.zone_shift)


class _Offset:
    """Minimal file wrapper that shifts seeks by `base`."""
    def __init__(self, f, base):
        self.f, self.base = f, base

    def seek(self, pos, whence=0):
        self.f.seek(self.base + pos if whence == 0 else pos, whence)

    def read(self, n=-1):
        return self.f.read(n)


# --- copies ------------------------------------------------------------------

class Unit:
    """A run of bytes in a DAT file: a whole file, a BINPAC header, or an
    archive entry. `file` is the DAT-relative path of the file that holds the
    bytes (for an entry indexed by a detached .HED, the data file)."""

    def __init__(self, kind, file, off, size, name, index=None):
        self.kind, self.file, self.off, self.size = kind, file, off, size
        self.name, self.index = name, index
        self.key = None

    @property
    def label(self):
        if self.kind == "file":
            return self.file
        if self.kind == "header":
            return self.file + "#header"
        return "%s#%d:%s" % (self.file, self.index, self.name)

    def simple_name(self):
        """Lower-case name without directories, for matching copies. A
        header is named like the .HED that copies it."""
        if self.kind == "header":
            return os.path.splitext(os.path.basename(self.file))[0].lower() + ".hed"
        return self.name.replace("\\", "/").split("/")[-1].lower()


TRUNCATED_NAME = 15     # BINPAC name fields are 16+ bytes (or 4, extension only)


def same_name(a, b):
    """Equal names, or, since a BINPAC name keeps only the last name_len
    characters of the path, a long name that is the tail of the other.
    Short names must match exactly (1_0.mbb is not 100001_0.mbb)."""
    x, y = a.simple_name(), b.simple_name()
    if not x or not y:
        return False
    if x == y:
        return True
    short, long_ = sorted((x, y), key=len)
    return len(short) >= TRUNCATED_NAME and long_.endswith(short)


class Index:
    """Every loose file, BINPAC header and archive entry under a DAT
    directory, by size and SHA-1. PRS-compressed entries are compared as
    stored, so a copy stored with different compression isn't found."""

    MIN_SIZE = 16

    def __init__(self, dat):
        import hashlib
        import pac
        self.dat = dat
        self.by_key, self.by_file = {}, {}

        def add(u, data):
            if u.size < self.MIN_SIZE:
                return
            u.key = (u.size, hashlib.sha1(data).digest())
            self.by_key.setdefault(u.key, []).append(u)
            self.by_file.setdefault(u.file.upper(), []).append(u)

        for root, dirs, files in os.walk(dat):
            dirs[:] = sorted(d for d in dirs if d != "CVS")
            for n in sorted(files):
                full = os.path.join(root, n)
                rel = os.path.relpath(full, dat).replace(os.sep, "/")
                with open(full, "rb") as f:
                    data = f.read()
                add(Unit("file", rel, 0, len(data), os.path.basename(rel)), data)
                try:
                    h = pac.load_header(full)
                except (ValueError, struct.error):
                    h = None
                if h is None:
                    continue
                dp = pac.data_path(full, h)
                if dp is None or not os.path.exists(dp):
                    continue
                if dp != full:
                    with open(dp, "rb") as f:
                        if f.read(16)[10:16] == b"BINPAC":
                            continue    # the partner describes itself
                    with open(dp, "rb") as f:
                        src = f.read()
                else:
                    src = data
                    if isinstance(h, pac.BinPac):
                        add(Unit("header", rel, 0, h.header_size, ""), data[:h.header_size])
                drel = os.path.relpath(dp, dat).replace(os.sep, "/")
                for i, (off, size, name, _) in enumerate(h.entries):
                    if off + size <= len(src):
                        add(Unit("entry", drel, off, size, name, i), src[off:off + size])

    def units(self, path):
        return self.by_file.get(norm(path), [])

    def resolve(self, target):
        """'PATH' or 'PATH#N' / 'PATH#name' -> the Unit."""
        path, _, sel = target.partition("#")
        units = self.units(path)
        if not units:
            raise ValueError("%s is not in %s" % (path, self.dat))
        if not sel:
            return next(u for u in units if u.kind == "file")
        if sel.lower() == "header":
            hit = [u for u in units if u.kind == "header"]
        elif sel.isdigit():
            hit = [u for u in units if u.kind == "entry" and u.index == int(sel)]
        else:
            probe = Unit("entry", path, 0, 0, sel)
            hit = [u for u in units if u.kind == "entry" and same_name(u, probe)]
        if len(hit) != 1:
            raise ValueError("%s: %s" % (target, "no such entry" if not hit else
                                         "%d entries match; use the index" % len(hit)))
        return hit[0]

    def copies(self, unit):
        """(same-name copies, other identical units) in other files."""
        others = [u for u in self.by_key.get(unit.key, []) if u.file.upper() != unit.file.upper()]
        named = [u for u in others if same_name(u, unit)]
        return named, [u for u in others if u not in named]


def norm(path):
    return path.replace("\\", "/").strip("/").upper()


# --- the Japanese release (DOC/JAPANESE_RELEASE.md) -------------------------------

# The switches give their bytes as offsets in the PAL executable and
# overlays. On the Japanese disc (SLPM_663.16) Port moves each offset to
# the same code or table there, with gamever.py, which compares against
# the PAL files in ISO/. A switch then checks the bytes it finds as it
# does on PAL, and refuses where the Japanese build differs.
PAL_EXE_FILE = DISC + "SLES_541.51"
JP_EXE_FILE = DISC + "SLPM_663.16"
EXE_BASE = 0xff000              # SLES_541.51's file offset 0 is address 0xff000
PORT_NEAR = 0x40
PORT_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          ".cache", "port")


class Port:
    """PAL offsets in SLES_541.51 and DLL/*.REL as offsets in another
    build's files. Every range a switch reads is found once and
    remembered, so the jobs it plans inside that range land where the
    bytes it checked are."""

    def __init__(self, img):
        self.img = img
        self.paths = {}         # norm(file) -> local copy for gamever
        self.ranges = []        # (norm(PAL file), PAL start, end, file, offset there)

    def code_file(self, file):
        n = norm(file)
        return n == norm(PAL_EXE_FILE) or (n.startswith(norm(DISC + "DLL/"))
                                           and n.endswith(".REL"))

    def copy(self, file):
        """A local copy of the image's `file`, where gamever can read it
        (named as on the disc, an overlay under DLL/)."""
        n = norm(file)
        if n not in self.paths:
            e = self.img.entry(file)
            with open(self.img.path, "rb") as f:
                f.seek(self.img.offset(e))
                data = f.read(e.size)
            import hashlib
            rel = e.path[len(DISC):]
            path = os.path.join(PORT_CACHE, hashlib.sha1(data).hexdigest()[:16], rel)
            if not os.path.exists(path):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as g:
                    g.write(data)
            self.paths[n] = path
        return self.paths[n]

    def find(self, file, off):
        """(file, offset) in this build for PAL `file` and `off`: gamever.at's usual window,
        or a 0x10 one where the code around differs (a word whose next 0x40 bytes the
        Japanese build changed, as gamever.py's own list allows)."""
        import gamever

        def at(path, addr):
            try:
                return gamever.at(path, addr)
            except ValueError:
                return gamever.at(path, addr, 0x10)
        if norm(file) == norm(PAL_EXE_FILE):
            import sles_disasm
            path = self.copy(JP_EXE_FILE)
            try:
                addr = at(path, off + EXE_BASE)
            except ValueError as e:
                raise ValueError("%s 0x%x has no counterpart in %s: %s"
                                 % (PAL_EXE_FILE, off + EXE_BASE, JP_EXE_FILE, e))
            return JP_EXE_FILE, sles_disasm.Elf(path).v2f(addr)
        try:
            return file, at(self.copy(file), off)
        except ValueError as e:
            raise ValueError("%s 0x%x has no counterpart in the Japanese build: %s"
                             % (file, off, e))

    def map(self, file, off, size=1):
        """(file, offset) to read or write `size` bytes the PAL switch
        addresses at `file` `off`; unchanged for any other file."""
        if not self.code_file(file):
            return file, off
        n = norm(file)
        for pal, start, end, there, base in self.ranges:
            if pal == n and start <= off and off + size <= end:
                return there, base + off - start
        try:
            there, base = self.find(file, off)
        except ValueError:
            # Code the byte search can't place (repeated blocks): the same
            # shift as an address translated up to PORT_NEAR before or after.
            near = [(abs(start - off), there, base - start) for pal, start, _, there, base
                    in self.ranges if pal == n and abs(start - off) <= PORT_NEAR]
            if not near:
                raise
            _, there, shift = min(near)
            base = off + shift
        self.ranges.append((n, off, off + size, there, base))
        return there, base

    def expect(self, f, file, off, old):
        """Place PAL `file` `off`, where the switch expects the bytes `old`:
        as map does, or else where `old` occurs once in this build's
        function of the same name. A word map places anywhere else is
        left for the switch to refuse."""
        if not self.code_file(file):
            return
        try:
            there, base = self.map(file, off, len(old))
            if read_raw(f, self.img, there, base, len(old)) == old:
                return
        except ValueError:
            pass
        import gamever
        pal_path = gamever.reference_of(self.copy(JP_EXE_FILE if norm(file) == norm(
            PAL_EXE_FILE) else file))
        there = JP_EXE_FILE if norm(file) == norm(PAL_EXE_FILE) else file
        ref, other = gamever.image(pal_path), gamever.image(self.copy(there))
        addr = off + (EXE_BASE if there == JP_EXE_FILE else 0)
        names = gamever._named(ref)
        i = bisect.bisect_right(names, addr) - 1
        name = ref.name_at[names[i]] if i >= 0 else None
        if name not in other.addr_of:
            return
        lo = other.addr_of[name]
        theirs = gamever._named(other)
        j = bisect.bisect_right(theirs, lo)
        hi = theirs[j] if j < len(theirs) else lo + 0x10000
        a, b = other.v2f(lo), other.v2f(hi) if other.v2f(hi) is not None else len(other.data)
        hits, k = [], other.data.find(old, a, b)
        while k >= 0:
            if k % 4 == 0:
                hits.append(k)
            k = other.data.find(old, k + 1, b)
        if len(hits) > 1:
            # The same bytes in several places: the one in the same place in
            # the order, when PAL's function holds as many.
            pa = ref.v2f(names[i])
            pb = ref.v2f(names[i + 1]) if i + 1 < len(names) and ref.v2f(names[i + 1]) is not None \
                else len(ref.data)
            mine, k = [], ref.data.find(old, pa, pb)
            while k >= 0:
                if k % 4 == 0:
                    mine.append(k)
                k = ref.data.find(old, k + 1, pb)
            where = ref.v2f(addr)
            if len(mine) == len(hits) and where in mine:
                hits = [hits[mine.index(where)]]
        if len(hits) == 1:
            n = norm(file)
            self.ranges = [r for r in self.ranges if not (r[0] == n and r[1] <= off < r[2])]
            self.ranges.append((n, off, off + len(old), there, hits[0]))

    def pal_bytes(self, file, off, size):
        """The `size` bytes PAL holds at `file` `off`, from the reference
        files gamever compares against."""
        import gamever
        exe = norm(file) == norm(PAL_EXE_FILE)
        ref = gamever.image(gamever.reference_of(self.copy(JP_EXE_FILE if exe else file)))
        at = ref.v2f(off + (EXE_BASE if exe else 0))
        return ref.data[at:at + size]

    def addresses(self, held, old, new):
        """(old, new) for another build where `held` differs from `old`
        only in words that are addresses in the executable's code (a jump
        table's cases): each held word must be the other build's address
        of old's (gamever.at), and each word of `new` naming one of old's
        addresses takes the other build's."""
        if len(held) != len(old) or len(old) % 4 or len(new) % 4:
            return old, new
        import gamever
        import sles_disasm
        path = self.copy(JP_EXE_FILE)

        def in_code(p, a):
            lo, size = sles_disasm.Elf(p).sections[".text"]
            return lo <= a < lo + size and a % 4 == 0
        hw = struct.unpack("<%dI" % (len(held) // 4), held)
        ow = struct.unpack("<%dI" % (len(old) // 4), old)
        moved = {}
        for h, o in zip(hw, ow):
            if h == o:
                continue
            if not (in_code(gamever.reference_of(path), o) and in_code(path, h)) \
                    or moved.get(o, h) != h:
                return old, new
            try:
                if gamever.at(path, o) != h:
                    return old, new
            except ValueError:
                return old, new
            moved[o] = h
        if not moved:
            return old, new
        nw = struct.unpack("<%dI" % (len(new) // 4), new)
        return held, struct.pack("<%dI" % len(nw), *(moved.get(w, w) for w in nw))

    def jobs(self, jobs):
        """The jobs a switch planned in PAL offsets, moved to this build."""
        out = []
        for j in jobs:
            if j.file is None or not self.code_file(j.file):
                out.append(j)
                continue
            file, off = self.map(j.file, j.off, len(j.data))
            addr = off
            if norm(file) == norm(JP_EXE_FILE):
                import sles_disasm
                addr = sles_disasm.Elf(self.copy(JP_EXE_FILE)).f2v(off)
            out.append(Job(file, off, j.data, "%s (Japanese build: %s 0x%x)" % (
                j.label, file[len(DISC):], addr), j.why))
        return out


# --- targets -----------------------------------------------------------------

def parse_pairs(args):
    pairs = []
    for a in args:
        if "=" not in a:
            raise SystemExit("expected <path>=<file>, got %r" % a)
        target, src = a.split("=", 1)
        with open(src, "rb") as f:
            pairs.append((target, src, f.read()))
    return pairs


class Job:
    """Bytes to write at `off` inside DAT file `file`, or at byte `off` of
    the image when `file` is None (directory records)."""
    def __init__(self, file, off, data, label, why):
        self.file, self.off, self.data, self.label, self.why = file, off, data, label, why

    def pos(self, img):
        return self.off if self.file is None else img.offset(img.entry(self.file)) + self.off


class PackEntry:
    """A switch's new contents for entry `index` of the PRELOAD pack `file`,
    which may change size: cmd_patch hands it to PackEdits, which rebuilds
    the pack when an entry's size changes (retail-text's translations in the
    STATIONMES copies). `old` is the entry as the image holds it."""
    def __init__(self, file, index, data, old, label, why):
        self.file, self.index, self.data, self.old = file, index, data, old
        self.label, self.why = label, why


def check_switch_overlaps(owned):
    """Stop the build when two switches write different bytes to the same place: the jobs are
    written in order, so the later one would win without a word. Equal bytes are fine (the
    world position routine sponsor-offers and world-standing both write). `owned` is
    [(switch, Job)]."""
    by_file = {}
    for name, j in owned:
        by_file.setdefault(norm(j.file) if j.file is not None else None, []).append((name, j))
    clashes = []
    for file, items in by_file.items():
        items.sort(key=lambda nj: nj[1].off)
        open_ = []                      # earlier jobs that may still reach the next one
        for name, j in items:
            end = j.off + len(j.data)
            open_ = [(n, o) for n, o in open_ if o.off + len(o.data) > j.off]
            for n, o in open_:
                if n == name:
                    continue
                lo, hi = j.off, min(end, o.off + len(o.data))
                if j.data[lo - j.off:hi - j.off] != o.data[lo - o.off:hi - o.off]:
                    clashes.append("%s and %s write different bytes to %s 0x%x-0x%x (%s; %s)"
                                   % (n, name, file or "the image", lo, hi - 1, o.label, j.label))
            open_.append((name, j))
    if clashes:
        raise SystemExit("switches clash; patch one or the other, or merge them:\n  "
                         + "\n  ".join(clashes))


# --- renaming files outside DATA.CVM -------------------------------------------

ISO_NAME_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.")
UDF_FID = 0x101     # File Identifier Descriptor tag


def udf_crc(data):
    """CRC-16/CCITT (poly 0x1021, init 0), as UDF descriptor tags use."""
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return crc


def udf_tag_ok(buf, pos):
    tag = buf[pos:pos + 16]
    return len(tag) == 16 and (sum(tag) - tag[4]) & 0xFF == tag[4]


def plan_rename(f, img, target, new):
    """Jobs renaming a file on the outer disc (same name length) in its
    ISO9660 directory record and, on a UDF bridge disc, its UDF File
    Identifier Descriptor."""
    from extract_disc import _read, _parse_record
    if img.kind != "disc image" or not target.lower().startswith(DISC):
        raise ValueError("--rename takes disc:<path> on a whole disc image")
    e = img.entry(target)
    path = e.path[len(DISC):]
    parent, _, old = path.rpartition("/")
    new = new.upper()
    if len(new) != len(old) or not set(new) <= ISO_NAME_CHARS:
        raise ValueError("%s: the new name must have the same length (%d) and use only "
                         "A-Z, 0-9, _ and ." % (target, len(old)))
    jobs = []

    # ISO9660: the record in the parent directory whose extent is the file's.
    dirs = {"": None}
    for d in walk_iso(SectorView(f, 0)):
        if d.is_dir:
            dirs[d.path.upper()] = d
    if parent:
        dext, dsize = dirs[parent.upper()].extent, dirs[parent.upper()].size
    else:
        pvd = _read(SectorView(f, 0), PVD_SECTOR, SECTOR)
        _, dext, dsize, _, _, _ = _parse_record(pvd, 156)
    buf = _read(SectorView(f, 0), dext, dsize)
    hits = []
    for sec in range(0, dsize, SECTOR):
        pos = sec
        while pos < min(sec + SECTOR, dsize) and buf[pos]:
            rec_len, ext, _, _, name, _ = _parse_record(buf, pos)
            if ext == e.extent and name.split(b";")[0].rstrip(b".").decode("ascii") == old:
                hits.append((pos, name))
            pos += rec_len
    if len(hits) != 1:
        raise ValueError("%s: found %d ISO9660 records for it" % (target, len(hits)))
    pos, name = hits[0]
    jobs.append(Job(None, dext * SECTOR + pos + 33, new.encode() + name[len(old):],
                    "%s (ISO9660 record)" % target, "rename to " + new))

    # UDF: FIDs sit in the metadata before the first file. Match the name
    # and require exactly one, with a tag whose CRC checks out.
    first = min(x.extent for x in img.files.values() if x.path.startswith(DISC))
    f.seek(0)
    meta = f.read(first * SECTOR)
    want = [(8, old.encode("latin1")), (16, old.encode("utf-16-be"))]
    hits = []
    for sec in range(0, len(meta), SECTOR):
        pos = sec
        while pos + 38 <= min(sec + SECTOR, len(meta)):
            if meta[pos:pos + 2] == UDF_FID.to_bytes(2, "little") and udf_tag_ok(meta, pos):
                crc_len = struct.unpack_from("<H", meta, pos + 10)[0]
                l_fi = meta[pos + 19]
                l_iu = struct.unpack_from("<H", meta, pos + 36)[0]
                ident = meta[pos + 38 + l_iu:pos + 38 + l_iu + l_fi]
                if ident and (ident[0], ident[1:]) in want:
                    hits.append((pos, crc_len, l_iu, ident))
                pos += (38 + l_iu + l_fi + 3) & ~3
            else:
                pos += 4
    if len(hits) > 1:
        raise ValueError("%s: found %d UDF entries with its name" % (target, len(hits)))
    if hits:
        pos, crc_len, l_iu, ident = hits[0]
        desc = bytearray(meta[pos:pos + 16 + crc_len])
        if udf_crc(desc[16:]) != struct.unpack_from("<H", desc, 8)[0]:
            raise ValueError("%s: its UDF descriptor's CRC doesn't check out" % target)
        enc = "latin1" if ident[0] == 8 else "utf-16-be"
        at = 38 + l_iu + 1
        desc[at:at + len(ident) - 1] = new.encode(enc)
        struct.pack_into("<H", desc, 8, udf_crc(desc[16:]))
        desc[4] = (sum(desc[:16]) - desc[4]) & 0xFF
        jobs.append(Job(None, pos, bytes(desc), "%s (UDF identifier)" % target, "rename to " + new))
    return jobs


# --- size changes inside the last sector --------------------------------------

def sectors(size):
    return (size + SECTOR - 1) // SECTOR


def to_sector_end(data):
    """`data` zero-padded to the end of its last sector. Every file's last
    sector ends in zeros (2,024 of 2,024 in DATA.CVM), so a file that
    changes size is written with them, and patching the original back
    gives the original image."""
    return data + bytes(-len(data) % SECTOR)


class TocEdits:
    """Edits to DATA.ISO's table of contents: new sizes and first sectors
    in files' directory records, and the volume size in the PVD. The
    sectors are kept decrypted until jobs(), which encrypts each changed
    one once. A size inside the file's last sector needs nothing else: the
    game reads a whole file as (size + 0x7ff) >> 11 sectors
    (ADXF_GetFsizeSct, used by CFileManagerRofs::FileUpdateCore at
    0x307f24). A file that needs more sectors is moved first (Moves).

    The key comes from the CVMH header and changes with DATA.CVM's size
    (rofs_decrypt.header_key). When plan_grow sets `new_key`, every
    encrypted sector, the PVD through the last directory sector, is
    encrypted again with it. The XOR stream is its own inverse."""

    def __init__(self):
        self.edits = {}
        self.plain = {}         # ISO sector -> decrypted bytes, edited in place
        self.new_key = None

    def sector(self, f, img, sec):
        if sec not in self.plain:
            view = img.toc(f)
            view.seek(sec * SECTOR)
            self.plain[sec] = bytearray(view.read(SECTOR))
        return self.plain[sec]

    def add(self, img, path, new_size, new_extent=None):
        e = img.entry(path)
        if e.path.startswith(DISC):
            raise ValueError("%s: files outside DATA.CVM can't change size or move" % path)
        if new_extent is None and sectors(new_size) != sectors(e.size):
            raise ValueError("%s: %d bytes need %d sectors, but the file has %d"
                             % (path, new_size, sectors(new_size), sectors(e.size)))
        self.edits[e.path.upper()] = (e, new_size, e.extent if new_extent is None else new_extent)

    def _record(self, f, img, e):
        """(sector, offset) of a file's directory record."""
        from extract_disc import _parse_record
        parent = e.path.rpartition("/")[0].upper()
        if parent:
            d = next(x for x in walk_iso(img.toc(f)) if x.is_dir and x.path.upper() == parent)
            dext, dsize = d.extent, d.size
        else:
            _, dext, dsize, _, _, _ = _parse_record(self.sector(f, img, PVD_SECTOR), 156)
        for sec in range(dext, dext + sectors(dsize)):
            buf = self.sector(f, img, sec)
            pos = 0
            while pos < SECTOR and buf[pos]:
                rec_len, ext, size, flags, name, _ = _parse_record(buf, pos)
                # By name too: an empty file can share the extent
                # (MESSAGE/DUMMY.DAT and MES.PAC).
                mine = name.split(b";")[0].decode("ascii", "replace").upper() ==                     e.path.rpartition("/")[2].upper()
                if ext == e.extent and not flags & DIR_FLAG and mine:
                    if size != e.size or buf[pos + 1]:
                        raise ValueError("%s: directory record doesn't match (%d bytes, "
                                         "%d extended-attribute sectors)"
                                         % (e.path, size, buf[pos + 1]))
                    return sec, pos
                pos += rec_len
        raise ValueError("%s: no directory record found" % e.path)

    def jobs(self, f, img):
        changed = {}            # sector -> reasons
        for e, new_size, new_extent in self.edits.values():
            sec, pos = self._record(f, img, e)
            buf = self.sector(f, img, sec)
            # Both-endian u32s: extent at +2/+6, size at +10/+14.
            struct.pack_into("<I", buf, pos + 2, new_extent)
            struct.pack_into(">I", buf, pos + 6, new_extent)
            struct.pack_into("<I", buf, pos + 10, new_size)
            struct.pack_into(">I", buf, pos + 14, new_size)
            changed.setdefault(sec, []).append("%s size %d -> %d%s" % (
                e.path, e.size, new_size,
                ", sector %d -> %d" % (e.extent, new_extent) if new_extent != e.extent else ""))
        if PVD_SECTOR in self.plain and self.plain[PVD_SECTOR] != self.sector_original(f, img):
            changed.setdefault(PVD_SECTOR, []).append("volume size %d -> %d sectors" % (
                img.iso_sectors, struct.unpack_from("<I", self.plain[PVD_SECTOR], 80)[0]))
        key = img.key
        if self.new_key is not None and self.new_key != img.key:
            key = self.new_key
            hdr = rofs_decrypt.read_cvm_header(_Offset(f, img.cvm_base))
            end = rofs_decrypt.find_toc_end_sector(_Offset(f, img.cvm_base), hdr, img.key)
            for sec in range(PVD_SECTOR, end):
                self.sector(f, img, sec)
                changed.setdefault(sec, []).append("re-encrypted with key %s" % key.hex().upper())
        jobs = []
        for sec, why in sorted(changed.items()):
            data = bytes(self.plain[sec])
            if key is not None:
                data = rofs_decrypt.decrypt_sectors(data, sec + img.zone_shift, SECTOR, key)
            label = ("DATA.ISO volume descriptor" if sec == PVD_SECTOR else
                     "directory sector %d" % sec)
            jobs.append(Job(None, img.iso_base + sec * SECTOR, data, label, "; ".join(why)))
        return jobs

    def sector_original(self, f, img):
        view = img.toc(f)
        view.seek(PVD_SECTOR * SECTOR)
        return bytearray(view.read(SECTOR))


# --- moving files to the end of DATA.ISO --------------------------------------
#
# DATA.ISO has no free sectors between its files, and DATA.CVM is the last
# file on the disc, followed by 10,247 zero sectors and the UDF anchor in
# the disc's last sector. A file that outgrows its sectors is written after
# the ISO's last sector and its directory record pointed there; its old
# sectors are left as they are. DATA.CVM grows into the zeros, so these
# lengths follow (DOC/REBUILD.md#moving-files):
#   ISO PVD +80/+84       volume space size, in sectors (both-endian)
#   CVMH +0x1c            DATA.CVM size in bytes (u64 big-endian)
#   ZONE +0x04            ZONE chunk length, the CVM size - 0x80c (u64 BE)
#   ZONE +0x30            the ISO's length in bytes (u64 BE)
#   disc ISO9660 record   DATA.CVM's size (both-endian u32)
#   disc UDF File Entry   information length (+56), blocks recorded (+64)
#                         and its one allocation descriptor's length
CVMH_SIZE, ZONE_AT = 0x1c, 0x800
ZONE_LENGTH, ZONE_ISO_LENGTH = 0x04, 0x30
ZONE_REST = 0x80c           # CVM size - ZONE chunk length
UDF_FILE_ENTRY = 261


class Moves:
    """Files to move to the end of DATA.ISO."""

    def __init__(self):
        self.files = {}

    def add(self, file, data, label, why):
        self.files[norm(file)] = (file, data, label, why)

    def plan(self, f, img, toc):
        if not self.files:
            return [], []
        if img.cvm_base is None and img.kind != "DATA.ISO":
            raise ValueError("can't move files in %s" % img.path)
        jobs, notes = [], []
        end = img.iso_sectors
        for file, data, label, why in self.files.values():
            e = img.entry(file)
            if e.extent + sectors(e.size) == end:
                # Already the last file (moved by an earlier run): grow in place.
                start = e.extent
            else:
                start = end
            end = start + sectors(len(data))
            where = ("moved to ISO sector %d" % start if start != e.extent else
                     "grown in place at the end of DATA.ISO")
            jobs.append(Job(None, img.iso_base + start * SECTOR, to_sector_end(data), label,
                            "%s, %s" % (why, where)))
            toc.add(img, file, len(data), start)
            notes.append("note: %s needs %d sectors (had %d): %s" % (
                e.path, sectors(len(data)), sectors(e.size),
                "moved from ISO sector %d to %d" % (e.extent, start) if start != e.extent
                else where))
        # Growing comes first: growing the disc clears the old UDF end
        # anchor, which the moved data may then cover.
        return plan_grow(f, img, end, toc) + jobs, notes


def _udf_cvm_entry(f, img):
    """(disc byte offset, bytes) of DATA.CVM's UDF File Entry, or None on a
    disc without UDF. Found through its File Identifier Descriptor, which
    sits in the metadata before the first file, and the partition start in
    the Partition Descriptor of the volume descriptor sequence named by the
    anchor at sector 256."""
    f.seek(256 * SECTOR)
    anchor = f.read(SECTOR)
    if struct.unpack_from("<H", anchor, 0)[0] != 2 or not udf_tag_ok(anchor, 0):
        return None
    vds_len, vds_loc = struct.unpack_from("<II", anchor, 16)
    part_start = None
    for n in range(vds_loc, vds_loc + vds_len // SECTOR):
        f.seek(n * SECTOR)
        d = f.read(SECTOR)
        tag = struct.unpack_from("<H", d, 0)[0]
        if tag == 5:
            part_start = struct.unpack_from("<I", d, 188)[0]
        if tag == 8 or tag == 0:
            break
    if part_start is None:
        raise ValueError("%s: UDF anchor found but no partition descriptor" % img.path)
    first = min(x.extent for x in img.files.values() if x.path.startswith(DISC))
    f.seek(0)
    meta = f.read(first * SECTOR)
    hits = []
    for pos in range(0, len(meta) - 38, 4):
        if meta[pos:pos + 2] == UDF_FID.to_bytes(2, "little") and udf_tag_ok(meta, pos):
            l_fi = meta[pos + 19]
            l_iu = struct.unpack_from("<H", meta, pos + 36)[0]
            ident = meta[pos + 38 + l_iu:pos + 38 + l_iu + l_fi]
            # The Japanese release names it "Data.cvm" (PAL: "DATA.CVM").
            name = ident[1:].decode("utf-16-be" if ident[:1] == b"\x10" else "latin1", "replace")
            if name.upper() == CVM_NAME:
                hits.append(struct.unpack_from("<I", meta, pos + 24)[0])
    if len(hits) != 1:
        raise ValueError("%s: found %d UDF entries for %s" % (img.path, len(hits), CVM_NAME))
    off = (part_start + hits[0]) * SECTOR
    f.seek(off)
    fe = f.read(SECTOR)
    if struct.unpack_from("<H", fe, 0)[0] != UDF_FILE_ENTRY or not udf_tag_ok(fe, 0):
        raise ValueError("%s: no UDF File Entry where %s's identifier points" % (img.path, CVM_NAME))
    return off, fe


# A single-layer DVD holds 2,295,104 sectors; a bigger image would need a
# layer break, which the disc doesn't have.
DVD5_SECTORS = 2295104
DVD_BLOCK = 16              # sectors per DVD ECC block
UDF_ANCHOR, UDF_PARTITION, UDF_LVID = 2, 5, 9


def _udf_retag(buf, location=None):
    """Recompute a UDF descriptor tag's CRC (over the descriptor after the
    16-byte tag) and checksum, optionally with a new tag location."""
    crc_len = struct.unpack_from("<H", buf, 10)[0]
    if location is not None:
        struct.pack_into("<I", buf, 12, location)
    struct.pack_into("<H", buf, 8, udf_crc(buf[16:16 + crc_len]))
    buf[4] = (sum(buf[:16]) - buf[4]) & 0xFF


def plan_grow_disc(f, img, cvm_end):
    """Jobs growing the disc image so that DATA.CVM can end at sector
    `cvm_end`, with the UDF end anchor in the new last sector. The size is
    in the ISO9660 PVD (+80/+84), the UDF Partition Descriptors of the
    main and reserve volume descriptor sequences (+192, the partition runs
    to the anchor), the Logical Volume Integrity Descriptor's size table,
    and the end anchor's own position. Nexxus reports that an image with
    extra files added, so bigger than the original, still ran."""
    new_disc = -(-(cvm_end + 1) // DVD_BLOCK) * DVD_BLOCK
    if new_disc > DVD5_SECTORS:
        raise ValueError("the disc would need %d sectors, more than a single-layer DVD (%d)"
                         % (new_disc, DVD5_SECTORS))
    old_disc = img.disc_sectors
    jobs = []
    pvd = struct.pack("<I", new_disc) + struct.pack(">I", new_disc)
    jobs.append(Job(None, PVD_SECTOR * SECTOR + 80, pvd, "disc volume descriptor",
                    "volume size %d -> %d sectors" % (old_disc, new_disc)))

    f.seek(256 * SECTOR)
    anchor = bytearray(f.read(SECTOR))
    f.seek((old_disc - 1) * SECTOR)
    end_anchor = bytearray(f.read(SECTOR))
    if struct.unpack_from("<H", anchor, 0)[0] != UDF_ANCHOR:
        return jobs     # no UDF
    if struct.unpack_from("<H", end_anchor, 0)[0] != UDF_ANCHOR or             struct.unpack_from("<I", end_anchor, 12)[0] != old_disc - 1:
        raise ValueError("%s: no UDF anchor in the disc's last sector" % img.path)
    # Main and reserve volume descriptor sequences (anchor +16, +24).
    lvid_at = part_start = None
    for at in (16, 24):
        length, loc = struct.unpack_from("<II", anchor, at)
        for n in range(loc, loc + length // SECTOR):
            f.seek(n * SECTOR)
            d = bytearray(f.read(SECTOR))
            tag = struct.unpack_from("<H", d, 0)[0]
            if tag == UDF_PARTITION:
                part_start, part_len = struct.unpack_from("<II", d, 188)
                if part_start + part_len != old_disc - 1:
                    raise ValueError("%s: the UDF partition doesn't end at the anchor"
                                     % img.path)
                struct.pack_into("<I", d, 192, new_disc - 1 - part_start)
                _udf_retag(d)
                jobs.append(Job(None, n * SECTOR, bytes(d), "UDF partition descriptor (sector %d)"
                                % n, "length %d -> %d" % (part_len, new_disc - 1 - part_start)))
            elif tag == 6 and lvid_at is None:      # Logical Volume Descriptor
                lvid_at = struct.unpack_from("<I", d, 436)[0]
            elif tag in (0, 8):
                break
    if part_start is None:
        raise ValueError("%s: no UDF partition descriptor" % img.path)
    if lvid_at is not None:
        f.seek(lvid_at * SECTOR)
        d = bytearray(f.read(SECTOR))
        if struct.unpack_from("<H", d, 0)[0] == UDF_LVID:
            parts = struct.unpack_from("<I", d, 72)[0]
            for i in range(parts):
                at = 80 + 4 * parts + 4 * i
                if struct.unpack_from("<I", d, at)[0] == old_disc - 1 - part_start:
                    struct.pack_into("<I", d, at, new_disc - 1 - part_start)
            _udf_retag(d)
            jobs.append(Job(None, lvid_at * SECTOR, bytes(d), "UDF integrity descriptor",
                            "partition size %d -> %d" % (old_disc - 1 - part_start,
                                                         new_disc - 1 - part_start)))
    # The anchor moves to the new last sector; the old one becomes zeros
    # (written first, as DATA.CVM's new data may cover it).
    _udf_retag(end_anchor, new_disc - 1)
    jobs.insert(0, Job(None, (old_disc - 1) * SECTOR, bytes(SECTOR), "old UDF end anchor",
                       "cleared"))
    jobs.append(Job(None, (new_disc - 1) * SECTOR, bytes(end_anchor), "UDF end anchor",
                    "moved to sector %d" % (new_disc - 1)))
    return jobs


def plan_grow(f, img, iso_sectors, toc):
    """Jobs setting the ISO's volume size to `iso_sectors` and, around it,
    DATA.CVM's lengths: its header and, on a whole disc image, its ISO9660
    record and UDF File Entry. The CVM may only grow into zero sectors."""
    from extract_disc import _read, _parse_record
    jobs = []
    pvd = toc.sector(f, img, PVD_SECTOR)
    struct.pack_into("<I", pvd, 80, iso_sectors)
    struct.pack_into(">I", pvd, 84, iso_sectors)
    if img.cvm_base is None:
        return jobs

    new_size = (img.iso_start + iso_sectors) * SECTOR
    old_size = img.cvm_size
    f.seek(img.cvm_base)
    head = bytearray(f.read(ZONE_AT + ZONE_ISO_LENGTH + 8))
    if struct.unpack_from(">Q", head, CVMH_SIZE)[0] != old_size or \
            struct.unpack_from(">Q", head, ZONE_AT + ZONE_LENGTH)[0] != old_size - ZONE_REST or \
            struct.unpack_from(">Q", head, ZONE_AT + ZONE_ISO_LENGTH)[0] != \
            old_size - img.iso_start * SECTOR or head[ZONE_AT:ZONE_AT + 4] != b"ZONE":
        raise ValueError("%s: the CVMH/ZONE lengths don't match DATA.CVM's size %d"
                         % (img.path, old_size))
    struct.pack_into(">Q", head, CVMH_SIZE, new_size)
    struct.pack_into(">Q", head, ZONE_AT + ZONE_LENGTH, new_size - ZONE_REST)
    struct.pack_into(">Q", head, ZONE_AT + ZONE_ISO_LENGTH, new_size - img.iso_start * SECTOR)
    jobs.append(Job(None, img.cvm_base, bytes(head), "DATA.CVM header (CVMH/ZONE)",
                    "size %d -> %d" % (old_size, new_size)))
    if img.key is not None:
        f.seek(img.cvm_base)
        sector0 = bytearray(f.read(SECTOR))
        sector0[:len(head)] = head
        toc.new_key = rofs_decrypt.header_key(bytes(sector0))
    if img.kind != "disc image" or new_size <= old_size:
        return jobs

    # The sectors DATA.CVM grows into must be unused. On this disc they are
    # zeros up to the UDF anchor in the last sector; past that, the disc
    # grows (plan_grow_disc).
    lo, hi = sectors(img.cvm_base + old_size), sectors(img.cvm_base + new_size)
    f.seek(lo * SECTOR)
    for _ in range(lo, min(hi, img.disc_sectors - 1)):
        if any(f.read(SECTOR)):
            raise ValueError("DATA.CVM can't grow: sectors after it aren't empty")
    if hi > img.disc_sectors - 1:
        jobs += plan_grow_disc(f, img, hi)

    # ISO9660 record in the root directory.
    pvd = _read(SectorView(f, 0), PVD_SECTOR, SECTOR)
    _, dext, dsize, _, _, _ = _parse_record(pvd, 156)
    buf = _read(SectorView(f, 0), dext, dsize)
    hits = []
    for sec in range(0, dsize, SECTOR):
        pos = sec
        while pos < min(sec + SECTOR, dsize) and buf[pos]:
            rec_len, ext, size, flags, name, _ = _parse_record(buf, pos)
            if ext * SECTOR == img.cvm_base and name.split(b";")[0] == CVM_NAME.encode():
                hits.append(pos)
            pos += rec_len
    if len(hits) != 1:
        raise ValueError("%s: found %d ISO9660 records for %s" % (img.path, len(hits), CVM_NAME))
    jobs.append(Job(None, dext * SECTOR + hits[0] + 10,
                    struct.pack("<I", new_size) + struct.pack(">I", new_size),
                    "DATA.CVM (disc ISO9660 record)", "size %d -> %d" % (old_size, new_size)))

    # UDF File Entry. Its one short allocation descriptor holds the whole
    # 32-bit length, over the two extent-type bits, as the mastering tool
    # wrote it (1,970,935,808 shows as 0x757a1800); kept that way.
    udf = _udf_cvm_entry(f, img)
    if udf is not None:
        off, fe = udf
        fe = bytearray(fe)
        l_ea, l_ad = struct.unpack_from("<II", fe, 168)
        crc_len = struct.unpack_from("<H", fe, 10)[0]
        if struct.unpack_from("<Q", fe, 56)[0] != old_size or l_ad != 8 or fe[34] & 7 != 0 or \
                struct.unpack_from("<I", fe, 176 + l_ea)[0] != old_size or \
                udf_crc(fe[16:16 + crc_len]) != struct.unpack_from("<H", fe, 8)[0]:
            raise ValueError("%s: DATA.CVM's UDF File Entry isn't the expected single extent "
                             "of %d bytes" % (img.path, old_size))
        struct.pack_into("<Q", fe, 56, new_size)
        struct.pack_into("<Q", fe, 64, sectors(new_size))
        struct.pack_into("<I", fe, 176 + l_ea, new_size)
        struct.pack_into("<H", fe, 8, udf_crc(fe[16:16 + crc_len]))
        fe[4] = (sum(fe[:16]) - fe[4]) & 0xFF
        jobs.append(Job(None, off, bytes(fe[:16 + crc_len]), "DATA.CVM (disc UDF File Entry)",
                        "size %d -> %d" % (old_size, new_size)))
    return jobs


# PRELOAD packs are the only archives that can be rebuilt with entries
# moved: the game finds their entries through the pack's own header
# (CFcEuro_FileResource::Execute, 0x10d848-0x10d9dc). MES.PAC entries are
# found by the executable too, and other archives have .HED copies of
# their header, so those keep the same-size rule.
REPACKABLE = "PRELOAD/"


def repackable(file):
    return norm(file).startswith(REPACKABLE)


class PackEdits:
    """Entry edits for PRELOAD packs, collected so that each pack is written
    once, located by the header it has in the image now (an earlier run
    may have rebuilt it), and rebuilt if an entry changes size."""

    def __init__(self):
        self.packs = {}

    def add(self, file, index, new, old, label, why):
        pack = self.packs.setdefault(norm(file), {"file": file, "edits": {}})
        prev = pack["edits"].get(index)
        if prev is not None and prev[0] != new:
            raise ValueError("%s gets two different new contents (%s, %s)" % (label, prev[3], why))
        pack["edits"][index] = (new, old, label, why)

    def fold(self, f, img, job):
        """Fold a Job that writes inside an entry of a pack collected here
        (one this run rebuilds) into that entry's edit, so the bytes land
        where the entry ends up (drill-names' MES copies in the SIMFILE
        packs that third-tier's REGULATION.TBB copies grow)."""
        import pac
        pack = self.packs[norm(job.file)]
        e = img.entry(pack["file"])
        h, blobs = pac.binpac_blobs(read_at(f, img, pack["file"], 0, e.size))
        for i, (off, size, _, _) in enumerate(h.entries):
            if off <= job.off and job.off + len(job.data) <= off + size:
                prev = pack["edits"].get(i)
                if prev is not None and len(prev[0]) != len(blobs[i]):
                    raise ValueError("%s: an edit inside %s, which changes size too"
                                     % (job.why, prev[2]))
                cur = bytearray(prev[0] if prev else blobs[i])
                cur[job.off - off:job.off - off + len(job.data)] = job.data
                why = prev[3] if prev else job.why
                if prev and job.why not in why.split("; "):
                    why += "; " + job.why
                pack["edits"][i] = (bytes(cur), blobs[i], prev[2] if prev else job.label, why)
                return
        raise ValueError("%s: its edit at 0x%x of %s isn't inside one entry"
                         % (job.why, job.off, pack["file"]))

    def plan(self, f, img, toc, moves):
        import pac
        jobs, notes = [], []
        for pack in self.packs.values():
            file = pack["file"]
            e = img.entry(file)
            cur = read_at(f, img, file, 0, e.size)
            h, blobs = pac.binpac_blobs(cur)
            todo = []
            for i, (new, old, label, why) in sorted(pack["edits"].items()):
                if blobs[i] == new:
                    notes.append("note: %s already holds the new bytes" % label)
                elif old is not None and blobs[i] != old:
                    notes.append("note: %s holds neither the original nor the new bytes of "
                                 "%s; left alone" % (label, why))
                else:
                    todo.append((i, new, label, why))
            if all(len(new) == len(blobs[i]) for i, new, _, _ in todo):
                for i, new, label, why in todo:
                    jobs.append(Job(file, h.entries[i][0], new, label, why))
                continue
            for i, new, label, why in todo:
                notes.append("note: %s %d -> %d bytes (%s)" % (label, len(blobs[i]), len(new), why))
                blobs[i] = new
            out = pac.build_binpac(cur[:h.header_size], blobs)
            why = "rebuilt, %d -> %d bytes" % (e.size, len(out))
            if sectors(len(out)) > sectors(e.size):
                moves.add(file, out, file, why)     # outgrew its sectors
                continue
            jobs.append(Job(file, 0, to_sector_end(out), file, why))
            if len(out) != e.size:
                toc.add(img, file, len(out))
        return jobs, notes


# --- skipping the tutorial (DOC/SQB_FORMAT.md) --------------------------------

SKIP_FLAG = (DISC + "SLES_541.51", 0x24e434)    # SLES 0x34d434, Dummy.CheckClubEditSkip's flag
# The nation the career starts in: Dummy.CheckClubEditSkip calls
# pwkLg_Init(league) at 0x108dc0 with 0 (England) set in its delay slot,
# 0x108dc4. --skip-nation writes addiu $a0, $zero, league there; the
# leagues run England 0, France 1, Germany 2, Italy 3, Spain 4, the
# Netherlands 5 (PLRRSRC_INITTEAMDATA table 0's order). The club must be
# created in a city of that nation.
SKIP_NATIONS = ("England", "France", "Germany", "Italy", "Spain", "Netherlands")
SKIP_NATION_AT = (DISC + "SLES_541.51", 0x9dc4)   # SLES 0x108dc4: move $a0, $zero
skip_nation = 0                                   # set by main from --skip-nation
# The skip runs the playoffs' own schedule steps without the playoff turns:
# RootClubEditSeq.sqb's playoff section (L2) becomes InitializeFirstCheck,
# YearStart, MonthStart, then Dummy.CheckClubEditSkip (pwkLg_Init(0) and
# ScheCallback_ProcPromotion, which Sche.FirstCheck runs for a won
# playoff), then Call L8: MonthEnd, YearEnd, Finalize, the won route. So the
# real Sche.YearEnd runs: the club rankings (ClubRank::UpdateYearEnd), the
# club's status (pwkTeam_YearEndCheck) and the rest. 0x868 stays the
# retail CheckFirstMatchSkip, which writes 0, so the script enters L2. The
# only jump to L3, in the playoff turn loop, now goes to L8 too, as L3's
# marker becomes the Call; that loop no longer runs. The script uses no
# other Call, so the one that never returns can't block another.
# (file, [(offset, accepted old commands, new "table:cmd", {arg: value})])
SKIP_SCRIPTS = (
    ("SEQ/ROOTCLUBEDITSEQ.SQB", [
        # 4:89 there is the earlier skip, which branched straight to L9.
        (0x868, ("Dummy.CheckFirstMatchSkip", "Dummy.CheckClubEditSkip"), "4:88", None),
        (0x8b0, ("TutorialHelp.Effective100",), "4:34", None),
        (0x8c0, ("Sche.InitializeFirstCheck",), "4:18", None),
        (0x8d0, ("Sche.YearStart",), "4:20", None),
        (0x8e0, ("Sche.MonthStart",), "4:89", None),
        (0x8f0, ("Label",), "0:5", {1: 8}),                # Call L8
        (0xba8, ("BranchIfZero",), "0:27", {2: 8}),        # its jump to L3 -> L8
    ]),
    # Year starts and club creation stay (4:88 writes 0 there).
    ("SEQ/ROOTMAINSEQ.SQB", [(0x6d8, ("Dummy.CheckClubEditSkip",), "4:88", None)]),
    ("SEQ/ROOTYEARSTARTSEQ.SQB", [(0x30, ("Dummy.CheckClubEditSkip",), "4:88", None)]),
)
# The earlier skip worked around the year start and year end it left out:
# it started the six playoff-period sponsors one year into their contracts
# (SLES 0x3994a8, byte +4 of each 0x14-byte record) and made
# Dummy.CheckClubEditSkip also call pwkTeam_YearEndCheck (9 words at SLES
# 0x108dac). With the real YearStart and YearEnd those would count twice,
# so an image patched by the earlier skip gets the retail bytes back.
OLD_SKIP_SPONSORS = (DISC + "SLES_541.51", 0x29a4a8)  # SLES 0x3994a8
OLD_SKIP_SPONSOR_COUNT, OLD_SKIP_SPONSOR_SIZE = 6, 0x14
OLD_SKIP_CODE = (DISC + "SLES_541.51", 0x9dac, bytes.fromhex(   # SLES 0x108dac: retail, earlier skip
    "34d4438c2d888000010002240f0062140000bfff8618090c2d200000724c040c00000000"),
    bytes.fromhex(
    "0000bfff2d8880008618090c2d200000724c040c00000000a8b8090c0000000000000000"))


def plan_skip_tutorial(f, img):
    """Jobs for --skip-tutorial, made from the files as the image holds
    them. A spot that already holds the patched value is left alone, and
    the earlier skip's workarounds are undone."""
    import sqb
    if img.kind != "disc image":
        raise ValueError("--skip-tutorial patches SLES_541.51 too, so it needs the whole "
                         "disc image, not %s" % img.kind)
    jobs, notes = [], []
    file, off = SKIP_FLAG
    word = struct.unpack("<I", read_at(f, img, file, off, 4))[0]
    if word == 0:
        jobs.append(Job(file, off, struct.pack("<I", 1), file + " (0x34d434)",
                        "--skip-tutorial: Dummy.CheckClubEditSkip flag 0 -> 1"))
    elif word == 1:
        notes.append("note: %s 0x34d434 already holds 1" % file)
    else:
        raise ValueError("%s 0x34d434 holds %d, not 0 or 1; not the retail executable?" % (file, word))
    for path, edits in SKIP_SCRIPTS:
        e = img.entry(path)
        data = read_at(f, img, e.path, 0, e.size)
        todo = []
        for offset, olds, spec, args in edits:
            held, held_args = sqb.command_at(data, offset)
            table, cmd = (int(x, 0) for x in spec.split(":"))
            want = sqb.SETS["root"][table][cmd][0]
            if held == want and all(held_args[i][1] == v for i, v in (args or {}).items()):
                continue
            if held not in olds:
                raise ValueError("%s 0x%x holds %s, expected %s" % (path, offset, held,
                                                                    " or ".join(olds)))
            todo.append((offset, spec, args))
        if not todo:
            notes.append("note: %s already holds the tutorial skip" % path)
            continue
        new, names = sqb.set_commands(data, todo)
        what = ", ".join("0x%x %s -> %s" % (o, a, b) for (o, _, _), (a, b) in zip(todo, names))
        for i, (a, b) in enumerate(zip(data, new)):
            if a != b:
                jobs.append(Job(e.path, i, new[i:i + 1], path, "--skip-tutorial: " + what))
    if img.port is not None:
        # The earlier skip, undone below, was only ever made for PAL.
        if skip_nation:
            raise ValueError("--skip-nation is made for the PAL executable only")
        notes.append("note: --skip-tutorial: start the career in England")
        return jobs, notes
    file, base = OLD_SKIP_SPONSORS
    for i in range(OLD_SKIP_SPONSOR_COUNT):
        off = base + i * OLD_SKIP_SPONSOR_SIZE
        rec = read_at(f, img, file, off, OLD_SKIP_SPONSOR_SIZE)
        if rec[4] == 1 and rec[6] in (0xff, 0xfe, 0xfc):
            jobs.append(Job(file, off + 4, b"\x00", "%s (0x%x)" % (file, 0x3994a8 + i * 0x14 + 4),
                            "--skip-tutorial: undo the earlier skip's sponsor %d offset" % i))
    file, off, retail, earlier = OLD_SKIP_CODE
    held = read_at(f, img, file, off, len(retail))
    nfile, noff = SKIP_NATION_AT
    k = noff - off
    word = struct.unpack_from("<I", held, k)[0]
    if word >> 16 == 0x2404 and word & 0xFFFF < len(SKIP_NATIONS):   # addiu $a0, $zero, n
        held = held[:k] + retail[k:k + 4] + held[k + 4:]
    nation = struct.pack("<I", 0x24040000 | skip_nation if skip_nation else 0x0000202D)
    if held in (retail, earlier) and word.to_bytes(4, "little") != nation:
        jobs.append(Job(nfile, noff, nation, "%s (0x108dc4)" % nfile,
                        "--skip-tutorial: pwkLg_Init(%d), %s" % (skip_nation,
                                                                 SKIP_NATIONS[skip_nation])))
    if held == earlier:
        jobs.append(Job(file, off, retail, "%s (0x108dac)" % file,
                        "--skip-tutorial: undo the earlier skip's pwkTeam_YearEndCheck call"))
    elif held != retail:
        raise ValueError("%s 0x108dac doesn't hold Dummy.CheckClubEditSkip's code; "
                         "not the retail executable?" % file)
    notes.append("note: --skip-tutorial: start the career in %s (create the club in "
                 "a city there)" % SKIP_NATIONS[skip_nation])
    return jobs, notes


# --- sponsor negotiation (DOC/SPONSOR_NEGOTIATION.md) -------------------------

# The Sponsor screen asks 0xc5ca0(this, sponsor id) whether the chosen main
# sponsor can be negotiated with (SIMPRG.REL 0xc6634). In PAL it is a stub
# returning 0, so the screen always goes to the contract question. The
# negotiation states behind it (0xb-0x16) are all still there, and each
# negotiation adds the sponsor to a 20-word list at this+0x12f0 (0xc5c58)
# that nothing else reads. The new check returns 1 unless the sponsor is in
# that list: one negotiation per sponsor per Sponsor screen. The stub
# branches to the unreferenced CStaffContractWindow method at 0xd3748 (24
# words, no relocation sites), which holds the loop. Branches only, since
# the overlay is relocated when it loads.
NEGO_FILE = DISC + "DLL/SIMPRG.REL"
NEGO_CODE = (
    (0xc5ca0, bytes.fromhex("0800e0032d100000"),        # jr $ra; move $v0, $zero
     bytes.fromhex("a9360010f0128324")),                 # b 0xd3748; addiu $v1, $a0, 0x12f0
    (0xd3748, bytes.fromhex(
        "d0ffbd272000b07f1000b17f881790240000bfff010011240000048e00000000ffff312604001026"),
     bytes.fromhex(
        "40138824"      # addiu $t0, $a0, 0x1340      end of the list
        "0000628c"      # lw    $v0, ($v1)
        "05004510"      # beq   $v0, $a1, 0xd3768     already negotiated
        "04006324"      # addiu $v1, $v1, 4
        "fcff6814"      # bne   $v1, $t0, 0xd374c
        "00000000"      # nop
        "0800e003"      # jr    $ra
        "01000224"      # addiu $v0, $zero, 1
        "0800e003"      # jr    $ra
        "2d100000")),   # move  $v0, $zero
)


def plan_sponsor_negotiation(f, img):
    """Jobs for --sponsor-negotiation. A spot that already holds the new
    code is left alone."""
    if img.kind != "disc image":
        raise ValueError("--sponsor-negotiation patches DLL/SIMPRG.REL, so it needs the whole "
                         "disc image, not %s" % img.kind)
    if img.port is not None:
        return [], ["note: --sponsor-negotiation: the Japanese release already negotiates "
                    "with the main sponsor (DOC/SPONSOR_NEGOTIATION.md)"]
    jobs, notes = [], []
    for off, old, new in NEGO_CODE:
        held = read_at(f, img, NEGO_FILE, off, len(old))
        if held == old:
            jobs.append(Job(NEGO_FILE, off, new, "%s (0x%x)" % (NEGO_FILE, off),
                            "--sponsor-negotiation: main sponsor negotiation check"))
        elif held == new:
            notes.append("note: %s 0x%x already holds the negotiation check" % (NEGO_FILE, off))
        else:
            raise ValueError("%s 0x%x doesn't hold the expected code; not the retail "
                             "overlay?" % (NEGO_FILE, off))
    return jobs, notes


# sponsor-rounding: a candidate's fee is the record's fee × the business
# cycle's factor (1.25, 1.1, 1.0, 0.9, 0.75), cut to an integer by 0x176eb0
# and stored at the candidate's +0xc in hundredths of the stored money
# (SIMPRG.REL 0x1690a0 for a main sponsor, 0x1691a8 for a sub-sponsor, the
# same code 0x108 apart; the comments below give the first). So £1,350,000 × 1.1 is £1,485,000, which the
# Sponsor screen's money input (steps of £10,000) can't reach. Each
# function's int-to-float start has a path for negative fees that no fee
# takes (all are 0 to 2,700,000); it goes, and its words hold the rounding,
# reached by a branch from the word after the conversion and branching back:
# fee = (fee + 600) / 1200 × 1200, 1200 being £20,000 (€30,000, a whole step
# of the euro input's €10,000 as well; Nexxus's choice). Branches only,
# no relocation sites in either run (the overlay is relocated when it loads).
SPONSOR_ROUND_MAIN, SPONSOR_ROUND_BACK = 0x1690C0, 0x169130
SPONSOR_ROUND_MAIN2, SPONSOR_ROUND_BACK2 = 0x1691C8, 0x169238   # the other kinds' function
SPONSOR_ROUND_OLD = (0x04400006, 0x0080902D, 0x44826000, 0, 0x46806320, 0x10000008, 0,
                     0x00021842, 0x30420001, 0x00431025, 0x44826000, 0, 0x46806320)
SPONSOR_ROUND_NEW = (
    0x0080902D,     # move    $s2, $a0
    0x44826000,     # mtc1    $v0, $f12        the fee, never negative
    0,              # nop
    0x1000000A,     # b       0x1690f8         on to the float-to-double call
    0x46806320,     #  cvt.s.w $f12, $f12
    0x24420258,     # addiu   $v0, $v0, 600    (from 0x169130) round half up
    0x240104B0,     # addiu   $at, $zero, 1200 £20,000 / €30,000
    0x0041001B,     # divu    $v0, $at
    0x24030018,     # addiu   $v1, $zero, 0x18 the word the branch took
    0x00001012,     # mflo    $v0
    0,              # nop
    0x10000012,     # b       0x169138         back, to the mult
    0x00411018)     #  mult    $v0, $v0, $at
SPONSOR_ROUND_BRANCH = (0x24030018, 0x1000FFE8)   # addiu $v1, $zero, 0x18 / b 0x1690d4
# The kit suppliers' fee (0x1692b0) is its own code: record +0x18 x the
# cycle factor at 0x1dace0 (the same 1.25 to 0.75) in single floats,
# cvt.w.s and mfc1 into $v1 at 0x169348, masked to 16 bits (0x169358)
# and stored at +0xc. The same negative path holds the rounding, but the
# branch goes on the mfc1, not the word after: that word's delay slot
# (0x169350, mult $s1, $s1, $v0) reads the $v0 the word sets, so the
# mfc1 moves into the rounding and the addiu stays, as the branch's
# delay slot. Supplier fees are 0 to 45,000 x 1.25, so a rounded fee
# (56,400 at most) still fits the mask.
SPONSOR_ROUND_SUP, SPONSOR_ROUND_SUP_BACK = 0x1692D4, 0x169348
SPONSOR_ROUND_SUP_OLD = (0x04400006, 0x0080902D, 0x4482A000, 0, 0x4680A520, 0x10000008, 0,
                         0x00021842, 0x30420001, 0x00431025, 0x4482A000, 0, 0x4680A520,
                         0x4614A500)
SPONSOR_ROUND_SUP_NEW = (
    0x0080902D,     # move    $s2, $a0
    0x4482A000,     # mtc1    $v0, $f20        the fee, never negative
    0,              # nop
    0x1000000A,     # b       0x16930c         on to the cycle factor
    0x4680A520,     #  cvt.s.w $f20, $f20
    0x44030800,     # mfc1    $v1, $f1         (from 0x169348) the fee as an integer
    0x240104B0,     # addiu   $at, $zero, 1200 £20,000 / €30,000
    0x24630258,     # addiu   $v1, $v1, 600    round half up
    0x0061001B,     # divu    $v1, $at
    0,              # nop
    0x00001812,     # mflo    $v1
    0,              # nop
    0x10000012,     # b       0x169350         back, to the term
    0x00611818)     #  mult    $v1, $v1, $at
SPONSOR_ROUND_SUP_BRANCH = (0x44030800, 0x1000FFE7)   # mfc1 $v1, $f1 / b 0x1692e8


def plan_sponsor_rounding(f, img):
    """Jobs for --mod sponsor-rounding."""
    jobs = []
    for kind, start, back in (("main sponsor", SPONSOR_ROUND_MAIN, SPONSOR_ROUND_BACK),
                              ("sub-sponsor", SPONSOR_ROUND_MAIN2,
                               SPONSOR_ROUND_BACK2)):
        jobs += [
            (NEGO_FILE, start, words(*SPONSOR_ROUND_OLD), words(*SPONSOR_ROUND_NEW),
             "%s 0x%x (%s fees: the rounding)" % (NEGO_FILE, start, kind)),
            (NEGO_FILE, back, words(SPONSOR_ROUND_BRANCH[0]), words(SPONSOR_ROUND_BRANCH[1]),
             "%s 0x%x (%s fees: the branch to it)" % (NEGO_FILE, back, kind))]
    jobs += [
        (NEGO_FILE, SPONSOR_ROUND_SUP, words(*SPONSOR_ROUND_SUP_OLD),
         words(*SPONSOR_ROUND_SUP_NEW),
         "%s 0x%x (kit supplier fees: the rounding)" % (NEGO_FILE, SPONSOR_ROUND_SUP)),
        (NEGO_FILE, SPONSOR_ROUND_SUP_BACK, words(SPONSOR_ROUND_SUP_BRANCH[0]),
         words(SPONSOR_ROUND_SUP_BRANCH[1]),
         "%s 0x%x (kit supplier fees: the branch to it)" % (NEGO_FILE, SPONSOR_ROUND_SUP_BACK))]
    return word_jobs(f, img, "sponsor-rounding", jobs)


# --- separate saves (DOC/SAVE_FORMAT.md#separate-saves-for-a-modded-disc) --------

# MC::CFcEuroIF::initialize (SLES 0x12ad38) names the memory-card folders
# from these strings: category 0 saved games (+ %03d), 1 VS data.
# --mod-saves changes the letter after the serial, so the serial, and
# with it PCSX2's GameDB entry (the D-pad clamp fix, memcardFilters, which
# match folders containing "SLES-54151"), stays. Category 2,
# BESLES-54153FASYS (Virtua Pro Football's save, read by the import), stays.
# Career saves take F on a disc without the difficulty groups (LMASTER
# full) and M on one with any of their switches (LMASTER max), since a
# career from one economy isn't one to load in the other; VS data takes V
# on both, as a VS team is the same either way (Nexxus's choice,
# 2026-10-27; earlier builds used M and D). A randomized disc (--run) takes R,
# whatever its switches: its careers hold the squads and leagues of its own seed.
SLES_FILE = DISC + "SLES_541.51"
SAVE_LETTERS = {"full": "F", "max": "M", "random": "R"}
VS_LETTER = "V"
save_letter = "F"                                   # set by cmd_patch from the switches


def mod_saves():
    """(retail name, modded name) of the career and VS folders."""
    return ((b"-G", b"-" + save_letter.encode()), (b"-C", b"-" + VS_LETTER.encode()))


MOD_SAVES = (0x4223e8, 0x4223f8)                    # SLES 0x5213e8 (-G), 0x5213f8 (-C)
SAVE_PREFIX, SAVE_PREFIX_JP = b"BESLES-54151", b"BISLPM-66316"
# The Japanese build's folders, BISLPM-66316-G and -C, are found by name:
# the strings differ, so gamever.py can't place them.
RETAIL_CRC = 0x3cb245d5


def pcsx2_crc(data):
    """PCSX2's CRC of an executable: the XOR of its 32-bit words (it names
    settings and savestates SLES-54151_3CB245D5 for the retail one)."""
    crc = 0
    for (w,) in struct.iter_unpack("<I", data[:len(data) // 4 * 4]):
        crc ^= w
    return crc


def plan_mod_saves(f, img):
    """Jobs for --mod-saves. A name already changed is left alone."""
    if img.kind != "disc image":
        raise ValueError("--mod-saves patches SLES_541.51, so it needs the whole disc image, "
                         "not %s" % img.kind)
    jobs, notes = [], []
    if img.port is not None:
        e = img.entry(JP_EXE_FILE)
        data = read_raw(f, img, JP_EXE_FILE, 0, e.size)
        for old, new in mod_saves():
            old, new = SAVE_PREFIX_JP + old, SAVE_PREFIX_JP + new
            if data.count(new + b"\0") == 1 and old + b"\0" not in data:
                notes.append("note: %s already names %s" % (JP_EXE_FILE, new.decode()))
                continue
            if data.count(old + b"\0") != 1:
                raise ValueError("%s doesn't hold %s once; not the retail executable?"
                                 % (JP_EXE_FILE, old.decode()))
            off = data.index(old + b"\0")
            jobs.append(Job(JP_EXE_FILE, off, new, "%s (0x%x)" % (JP_EXE_FILE, off),
                            "--mod-saves: memory-card folder %s -> %s" % (
                                old.decode(), new.decode())))
        return jobs, notes
    for off, (old, new) in zip(MOD_SAVES, mod_saves()):
        old, new = SAVE_PREFIX + old, SAVE_PREFIX + new
        held = read_at(f, img, SLES_FILE, off, len(old) + 1)
        if held == old + b"\0":
            jobs.append(Job(SLES_FILE, off, new, "%s (0x%x)" % (SLES_FILE, off + 0xff000),
                            "--mod-saves: memory-card folder %s -> %s" % (
                                old.decode(), new.decode())))
        elif held == new + b"\0":
            notes.append("note: %s already names %s" % (SLES_FILE, new.decode()))
        else:
            raise ValueError("%s 0x%x doesn't hold %s; not the retail executable?"
                             % (SLES_FILE, off, old.decode()))
    return jobs, notes


# --- the rival's manager (DOC/TEAMINIT_FORMAT.md, the table 6 quirk) -----------

# pwkTeam_Init2's loop at 0x25e6d0 walks TEAM_INIT_DATA table 6 with $v1 at
# each record's style (+4) and, on the record matching the rival's style,
# loads the manager in the beql delay slot from $a0, the table's start: so
# every rival gets record 0's manager. Loading 4($v1) reads the matching
# record's +8. The rival's style is already the opposite of the club's
# (0x5531e0), so its manager follows it.
RIVAL_MANAGER = (0x15f6d8,                       # SLES 0x25e6d8
                 bytes.fromhex("0800938c"),      # lw $s3, 8($a0)
                 bytes.fromhex("0400738c"))      # lw $s3, 4($v1)


def plan_rival_manager(f, img):
    """Jobs for --mod rival-manager."""
    if img.kind != "disc image":
        raise ValueError("rival-manager patches SLES_541.51, so it needs the whole disc "
                         "image, not %s" % img.kind)
    off, old, new = RIVAL_MANAGER
    held = read_at(f, img, SLES_FILE, off, len(old))
    if held == new:
        return [], ["note: %s 0x%x already reads the rival's own manager"
                    % (SLES_FILE, off + 0xff000)]
    if held != old:
        raise ValueError("%s 0x%x doesn't hold the expected code; not the retail executable?"
                         % (SLES_FILE, off + 0xff000))
    return [Job(SLES_FILE, off, new, "%s (0x%x)" % (SLES_FILE, off + 0xff000),
                "rival-manager: the rival's manager by its style")], []


# --- the national cups a turn earlier (DOC/LMASTER_MOD.md) ---------------------

# The World National Cup's knockout (UID 122) plays turns 92-95, and 95 is
# the last turn of the year: the season ends on the turn of the final, and
# its results can't be viewed in the Competition menu (Nexxus's report).
# Its groups (114-121) and the Euro National Cup's (98-101, knockout 102)
# move back with it: groups 88-90, knockouts 91-94 and 91-93. The game
# loads the system pack from PRELOAD/STATIONFILE.PAC as well, so both are
# written.
NATIONAL_UIDS = list(range(98, 103)) + list(range(114, 123))
SCHEDULE_FILE = "PARAM/SCHEDULE_SYSTEM.PAC"
STATION_FILE, STATION_ENTRY = "PRELOAD/STATIONFILE.PAC", "schedule_system.pac"


def diff_jobs(file, base, old, new, why, gap=0x20):
    """One Job per stretch of differing bytes between old and new; changes
    less than `gap` bytes apart share one. Linear in the file's size: equal
    blocks are skipped whole, so a 120 MB pack with millions of changed bytes
    (intro's ACROBATA pack) takes seconds, not hours."""
    block = 0x1000
    diff = []
    for b in range(0, len(old), block):
        if old[b:b + block] != new[b:b + block]:
            diff.extend(i for i in range(b, min(b + block, len(old))) if old[i] != new[i])
    jobs = []
    k = 0
    while k < len(diff):
        i = j = diff[k]
        k += 1
        while k < len(diff) and diff[k] - j < gap:
            j = diff[k]
            k += 1
        jobs.append(Job(file, base + i, new[i:j + 1], "%s 0x%x" % (file, base + i), why))
    return jobs


# The national-team calendar moves with them. SCHEDULE_LIST.TBB has one
# table per year of the 4-year cycle, picked by (year - 2006) mod 4
# (0x256a50), and one byte of flags per turn: 1 national match, 2 finals
# tournament, 4 call-up, 8 release (pwkSche_IsNationalMatch/FMatch/
# Convene/Break, 0x256b30-0x256c50). SIMPRG.REL's jmNT_CallCheck
# (0x160b68) calls the squads up on a call-up turn, and jmNT_FreeCheck
# (0x160c50) releases them, and in a tournament year asks for the champion.
# Tables 1 (Euro) and 3 (World Cup) call up on 88 and play 89-94/95. The
# matches and the release move back a turn; the call-up stays on 88 and
# shares it with the first group game, as in the qualifying years, since
# turn 87 has the play-off finals of England, Italy, the Netherlands and
# Spain. The game reads the PRELOAD/SIMLOCALMEM0-6.PAC copies too.
LIST_FILE, LIST_ENTRY = "PARAM/SCHEDULE_LIST.TBB", "Schedule_list.tbb"
LIST_PACKS = ["PRELOAD/SIMLOCALMEM%d.PAC" % i for i in range(7)]
LIST_TABLES = (1, 3)                    # Euro and World Cup years
LIST_MATCH, LIST_FINALS, LIST_CALL, LIST_FREE = 1, 2, 4, 8
LIST_CALL_TURN = 88


def shift_list(data, strict=True):
    """SCHEDULE_LIST.TBB with the tournament years' matches and release a
    turn earlier; None when it already has them (a match on turn 88).
    `strict` refuses a table that isn't the retail one; a target's calendar,
    which may have been edited (natcal.py), is moved as it is."""
    import tbb
    _, tables = tbb.parse(data)
    new = bytearray(data)
    for k in LIST_TABLES:
        t = tables[k]
        b = t.data
        if len(b) != 0x60:
            raise ValueError("%s table %d: %d bytes, expected 96" % (LIST_FILE, k, len(b)))
        if b[LIST_CALL_TURN] & LIST_MATCH:
            return None
        if strict and (b[LIST_CALL_TURN] != LIST_FINALS | LIST_CALL
                       or not b[0x5f - (k == 1)] & LIST_FREE):
            raise ValueError("%s table %d: turn 88 is 0x%x; not the retail table?"
                             % (LIST_FILE, k, b[LIST_CALL_TURN]))
        moved = bytearray(b[:LIST_CALL_TURN]) + b[LIST_CALL_TURN + 1:] + b"\0"
        moved[LIST_CALL_TURN] |= b[LIST_CALL_TURN]
        start = t.offset + t.data_offset
        new[start:start + 0x60] = moved
    return bytes(new)


def shift_cups(data):
    """SCHEDULE_SYSTEM.PAC with the national cups a turn earlier; None when
    it already has them. Leagues never reach the cups' turns (a rebuilt
    league keeps its first and last game day, schedule.league_turns), so
    a pack from leaguesize.py build takes the move as the retail one does."""
    import pac
    import schedule
    h, blobs = pac.binpac_blobs(data)
    rows = schedule.year_uids(schedule.System(
        [(x[2], b) for x, b in zip(h.entries, blobs)]).year)
    first = rows[122][0].turns[0]
    if first == 91:
        return None
    if first != 92:
        raise ValueError("%s: UID 122 starts on turn %d, expected 92; not the retail pack?"
                         % (SCHEDULE_FILE, first))
    return schedule.shift_pack(data, NATIONAL_UIDS, -1)


def target_national_cups(file, data):
    """A target's new bytes with the national cups moved: a SCHEDULE_SYSTEM.PAC
    written as a target (a league of another size) gets the move itself, and
    its --copies carry it to PRELOAD/STATIONFILE.PAC; so does a
    SCHEDULE_LIST.TBB (an edited national-team calendar), whose --copies go
    to PRELOAD/SIMLOCALMEM0-6.PAC."""
    if norm(file) == norm(SCHEDULE_FILE):
        new = shift_cups(data)
    elif norm(file) == norm(LIST_FILE):
        new = shift_list(data, strict=False)
    else:
        return data
    return data if new is None else new


def plan_national_cups(f, img, adopted=()):
    """Jobs for --mod national-cups. A file already moved is left alone, and
    so is SCHEDULE_SYSTEM.PAC when a target writes it (`adopted`)."""
    why = "national-cups: World and Euro National Cups a turn earlier"
    jobs, notes = [], []
    e = img.entry(SCHEDULE_FILE)
    data = read_at(f, img, e.path, 0, e.size)
    new = None if norm(SCHEDULE_FILE) in adopted else shift_cups(data)
    if norm(SCHEDULE_FILE) in adopted:
        notes.append("note: national-cups: moved the cups in the target's %s" % SCHEDULE_FILE)
    elif new is None:
        notes.append("note: %s already has the national cups a turn earlier" % SCHEDULE_FILE)
    else:
        jobs += diff_jobs(e.path, 0, data, new, why)
        jobs += pack_copy_jobs(f, img, STATION_FILE, STATION_ENTRY, SCHEDULE_FILE, data, new, why)
    e = img.entry(LIST_FILE)
    data = read_at(f, img, e.path, 0, e.size)
    new = None if norm(LIST_FILE) in adopted else shift_list(data)
    if norm(LIST_FILE) in adopted:
        notes.append("note: national-cups: moved the national-team dates in the target's %s"
                     % LIST_FILE)
    elif new is None:
        notes.append("note: %s already has the national-team dates a turn earlier" % LIST_FILE)
    else:
        jobs += diff_jobs(e.path, 0, data, new, why)
        for p in LIST_PACKS:
            jobs += pack_copy_jobs(f, img, p, LIST_ENTRY, LIST_FILE, data, new, why)
    return jobs, notes


# --- the league schedules (DOC/SCHEDULE_FORMAT.md#writing) ---------------------

# league-balance rebuilds the league templates that send a club to one
# venue up to 9 times running (schedule.balance_pack). Each entry keeps
# its size, so SCHEDULE_COMPETITION.HED and its STATIONFILE copy stay as
# they are, and the game reads the entries from the pack itself.
COMPE_FILE = "PARAM/SCHEDULE_COMPETITION.PAC"


def target_league_balance(file, data):
    """A SCHEDULE_COMPETITION.PAC target (leaguesize.py build) with its
    leagues balanced; the ones the build rebuilt already are."""
    import schedule
    if norm(file) != norm(COMPE_FILE):
        return data
    return reroll_fixtures(schedule.balance_pack(data)[0])


def reroll_fixtures(data):
    """The balanced leagues with their clubs' places in the fixture list
    shuffled, when --reroll names the fixtures."""
    import lmseed
    import schedule
    if not lmseed.rerolled("fixtures"):
        return data
    return schedule.shuffle_leagues(data, lambda uid: lmseed.stream("fixtures", uid))[0]


def plan_league_balance(f, img, adopted=()):
    """Jobs for --mod league-balance. A pack already balanced is left alone,
    and so is one a target writes (`adopted`, balanced by
    target_league_balance)."""
    import schedule
    if norm(COMPE_FILE) in adopted:
        return [], ["note: league-balance: rebuilt the leagues in the target's %s"
                    % COMPE_FILE]
    path, data = read_file(f, img, COMPE_FILE)
    new, done = schedule.balance_pack(data)
    new = reroll_fixtures(new)
    if new == data:
        return [], ["note: %s already has its leagues balanced" % COMPE_FILE]
    return diff_jobs(path, 0, data, new, "league-balance: no more than two games running "
                     "at one venue (UIDs %s)" % " ".join(map(str, done))), []


def pack_copy_jobs(f, img, pack, entry, of, old, new, why, gap=0x20):
    """diff_jobs for the copy of `of` stored as `entry` in BINPAC `pack`."""
    import pac
    s = img.entry(pack)
    sh, sblobs = pac.binpac_blobs(read_at(f, img, s.path, 0, s.size))
    i = pac.find_entry(sh, entry)
    if sblobs[i] != old:
        raise ValueError("%s#%s isn't a copy of %s" % (pack, entry, of))
    return diff_jobs(s.path, sh.entries[i][0], old, new, why, gap)


# --- archive indexes held by the executable (DOC/REBUILD.md#archives) ----------

MES_FILE = "MESSAGE/MES.PAC"
ACROBATA_FILE = "ACROBATA/ACROBATAPACKFILE.PAC"

# Archives the game reads through a copy of their header in the executable,
# not through the header: file -> (where, the byte ranges of a record that
# identify it, whether the game reads the sizes as they are).
# MES.PAC: CFcEuro_MsgResource::Execute (SLES 0x10f4b0) walks
# {offset, size, category, language} at 0x34df50 and reads (size >> 11) + 1
# sectors, so the old sizes still cover a file grown inside its slot.
# AcrobataPackFile.pac: LOADER reads {offset, size, ABDA size, ABRS size}
# at 0x3a3b08 (0x2fb050-0x2fb0b8) and opens exactly that byte range.
EXE_INDEXED = {
    MES_FILE: ("SLES 0x34df50", ((0, 4), (8, 16)), False),
    ACROBATA_FILE: ("SLES 0x3a3b08", ((0, 4),), True),
}


def pack_index(data):
    """An archive's header rows as the executable copies them: {u32 offset,
    u32 size, u32 extra columns...} per entry, in header order (equal to
    the copies at 0x34df50 and 0x3a3b08 for all entries, empirical, PAL
    and Japanese)."""
    import pac
    h = pac.BinPac(data)
    return b"".join(struct.pack("<II%dI" % len(x), o, n, *x) for o, n, _, x in h.entries)


def find_index(exe, records, stride, keys):
    """Where the executable holds an index: the one place whose records
    agree with `records` on the `keys` byte ranges (offsets, and for
    MES.PAC category and language). Sizes may differ (an image patched
    before the index was kept in step). None unless there is exactly one."""
    n = len(records) // stride
    hits = []
    i = exe.find(records[0:4])
    while i >= 0:
        if i + len(records) <= len(exe) and all(
                exe[i + stride * k + a:i + stride * k + b] ==
                records[stride * k + a:stride * k + b]
                for k in range(n) for a, b in keys):
            hits.append(i)
        i = exe.find(records[0:4], i + 1)
    return hits[0] if len(hits) == 1 else None


def plan_exe_index(f, img, file, new_data):
    """Jobs that bring the executable's copy of an archive's index
    (EXE_INDEXED) to the archive's new header. The table is found by the
    records of the archive now on the disc, so this works on either build
    and a second run finds nothing to do. On DATA.CVM or DATA.ISO alone,
    where the executable isn't, a change the game needs is refused."""
    where, keys, sizes = EXE_INDEXED[norm(file)]
    e = img.entry(file)
    import pac
    stride = 8 + 4 * len(pac.BinPac(new_data).entries[0][3])
    old = pack_index(read_at(f, img, e.path, 0, e.size))
    new = pack_index(new_data)
    if old == new:
        return [], []
    if len(old) != len(new):
        raise SystemExit("%s: %d entries, the disc's has %d; the executable's index (%s) "
                         "can't change length" % (file, len(new) // stride, len(old) // stride,
                                                  where))
    needed = sizes or any(old[i:i + 4] != new[i:i + 4] for i in range(0, len(old), stride))
    if img.kind != "disc image":
        if needed:
            raise SystemExit("%s: entries moved or changed size, so the executable's copy of "
                             "its index (%s) has to change too; patch the whole disc image"
                             % (file, where))
        return [], ["note: %s: grown files keep their places; the executable's index keeps "
                    "the old sizes, which the game reads whole sectors of" % file]
    s = img.entry(SLES_FILE)
    exe = read_at(f, img, s.path, 0, s.size)
    at = find_index(exe, old, stride, keys)
    if at is None:
        raise SystemExit("can't find the executable's copy of %s's index (%s; its offsets "
                         "should equal the disc's archive header)" % (file, where))
    held = exe[at:at + len(new)]
    if held == new:
        return [], []
    return diff_jobs(s.path, at, held, new, "%s's index in the executable" % file, gap=1), []


# --- training camps (DOC/CAMP_FORMAT.md) -------------------------------------------

CAMP_LIST_FILE = "PARAM/CAMP_LIST.TBB"
CAMP_EXPLANE_FILE = "PARAM/CAMP_EXPLANE.TBB"


def read_file(f, img, file):
    """(path, the whole file as the image holds it). Not read_at: that moves a PAL code offset to the
    Japanese file's, and a whole overlay has no offset to move."""
    e = img.entry(file)
    return e.path, read_raw(f, img, e.path, 0, e.size)


# match-aptitudes: TRAINING_LIST.TBB table 11 (match growth) gives the
# back rows their position aptitude in 35 and the centre back's in 34, and
# the side and attacking midfield rows 39 and 38, the other way round from
# the gate in pwkMatchGrow_Grow (SLES 0x2468a4: ability - 33 must be
# plMisc_Apos2Epos of the role), so those four positions never gained
# familiarity from matches (DOC/TRAINING_FORMAT.md). training.py's
# fix_match_aptitudes moves each to the allowed column, in the file and its
# SIMFILE copies (entry 10).
TRAINING_FILE, TRAINING_ENTRY = "PARAM/TRAINING_LIST.TBB", "training_list.tbb"
TRAINING_PACKS = ["PRELOAD/SIMFILE%d.PAC" % n for n in range(7)]


def target_match_aptitudes(file, data):
    """A TRAINING_LIST.TBB target (the editor's Training tab) with the
    match-aptitudes fix applied to its own bytes."""
    import training
    if norm(file) != norm(TRAINING_FILE):
        return data
    return training.fix_match_aptitudes(data) or data


def plan_match_aptitudes(f, img, adopted=()):
    """Jobs for --mod match-aptitudes: table 11's swapped position
    aptitudes in TRAINING_LIST.TBB and its SIMFILE copies, only the changed
    bytes. A file a target writes (`adopted`) was fixed by
    target_match_aptitudes."""
    import training
    return file_jobs(f, img, TRAINING_FILE, training.fix_match_aptitudes, TRAINING_PACKS,
                     TRAINING_ENTRY, "match-aptitudes: every position learns its own "
                     "position from matches", adopted, "has the match aptitudes in place")


# rapid-improvements: a rapid improvement (the news of a player's sudden growth) raises each
# ability by the row of his position kind in the table at SLES 0x54d6f8 (9 rows of 64 s16,
# pwkExplo_SetExploExp 0x243348, DOC/PBDATA_FORMAT.md#rapid-improvement). The full back's
# and the centre back's rows are the wrong way round, and so are the side and the attacking
# midfielder's, but for the position aptitudes (33-41), which each row has right: those four
# positions grew like the other of the pair. The rows change places around columns 33-41.
SPURT_TABLE = 0x54D6F8
SPURT_SWAPS = ((1, 2), (5, 6))                  # SB and CB, SM and OM (plMisc_Apos2Epos)
SPURT_COLUMNS = ((0, 33), (42, 64))             # up to column 32, zero-filled to a whole word


def spurt_row_words(row, first, end):
    return struct.unpack("<%dI" % ((end - first + 1) // 2),
                         struct.pack("<%dh" % (end - first), *row[first:end])
                         + bytes(2 * ((end - first) % 2)))


SPURT_ROWS = {
    1: (3, 3, 5, 5, 5, 5, 1, 10, 5, 3, 15, 15, 15, 15, 1, 0, 0, 0, 0, 3, 5, 7, 15, 5, 7, 15, 7,
        5, 2, 15, 10, 2, 8, 0, 20, 0, 0, 0, 0, 0, 0, 0, 15, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7,
        5, 7, 7, 7, 0, 0, 0, 0, 0),
    2: (5, 7, 5, 3, 5, 7, 7, 8, 5, 3, 12, 12, 12, 12, 3, 0, 0, 0, 0, 5, 7, 7, 7, 10, 7, 7, 5,
        5, 5, 12, 7, 3, 5, 0, 0, 20, 0, 0, 0, 0, 0, 0, 5, 15, 15, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7,
        7, 5, 7, 7, 0, 0, 0, 0, 0),
    5: (8, 8, 8, 8, 15, 6, 6, 6, 8, 10, 3, 5, 3, 3, 15, 0, 0, 0, 0, 7, 7, 5, 7, 8, 7, 5, 6, 5,
        10, 6, 6, 10, 6, 0, 0, 0, 0, 0, 20, 0, 0, 0, 15, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7, 5,
        7, 7, 7, 0, 0, 0, 0, 0),
    6: (8, 9, 8, 6, 8, 15, 15, 4, 7, 7, 4, 6, 4, 4, 10, 0, 0, 0, 0, 7, 7, 5, 5, 10, 7, 5, 5, 5,
        10, 5, 5, 7, 5, 0, 0, 0, 0, 0, 0, 20, 0, 0, 5, 12, 12, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7, 7,
        5, 7, 7, 0, 0, 0, 0, 0)}


def spurt_words():
    out = []
    for a, b in SPURT_SWAPS:
        for row, other in ((a, b), (b, a)):
            for first, end in SPURT_COLUMNS:
                out.append(sles_words(SPURT_TABLE + 128 * row + 2 * first,
                                      spurt_row_words(SPURT_ROWS[row], first, end),
                                      spurt_row_words(SPURT_ROWS[other], first, end),
                                      "a rapid improvement's gains, row %d" % row))
    return out


def plan_rapid_improvements(f, img):
    """Jobs for --mod rapid-improvements: the swapped rows of the table, in both releases."""
    return word_jobs(f, img, "rapid-improvements", spurt_words())


def target_camp_types(file, data):
    """A CAMP_LIST.TBB target (the editor's Camps tab) with the camp-types
    fix applied to its own bytes."""
    import camp
    if norm(file) != norm(CAMP_LIST_FILE):
        return data
    return camp.fix_types(data) or data


def target_camp_cities(file, data):
    """A CAMP_LIST.TBB or CAMP_EXPLANE.TBB target with the camp-cities fix
    applied to its own bytes."""
    import camp
    fix = {norm(CAMP_LIST_FILE): camp.fix_cities_list,
           norm(CAMP_EXPLANE_FILE): camp.fix_cities_explane}.get(norm(file))
    return data if fix is None else (fix(data) or data)


def plan_camp_types(f, img, adopted=()):
    """Jobs for --mod camp-types: CAMP_LIST's camp types lowered by one,
    so each camp gets its own row of TRAINING_LIST table 10 and of the
    theme table at SLES 0x552cd0. A file already fixed is left alone, and
    so is one a target writes (`adopted`, fixed by target_camp_types)."""
    import camp
    if norm(CAMP_LIST_FILE) in adopted:
        return [], ["note: camp-types: fixed the types in the target's %s" % CAMP_LIST_FILE]
    path, data = read_file(f, img, CAMP_LIST_FILE)
    new = camp.fix_types(data)
    if new is None:
        return [], ["note: %s already has its camp types from 0" % CAMP_LIST_FILE]
    # gap=1: only the type bytes, so camp-cities' jobs in the same table
    # don't overlap these (each plan sees the original file).
    return diff_jobs(path, 0, data, new, "camp-types: each camp trains as its own type",
                     gap=1), []


def plan_camp_cities(f, img, adopted=()):
    """Jobs for --mod camp-cities: the seven English camps PAL left on the
    Japanese city ids moved to their PAL ids, in CAMP_LIST and CAMP_EXPLANE.
    A file a target writes (`adopted`) was fixed by target_camp_cities."""
    import camp
    why = "camp-cities: the English camps in their own towns"
    jobs, notes = [], []
    for file, fix in ((CAMP_LIST_FILE, camp.fix_cities_list),
                      (CAMP_EXPLANE_FILE, camp.fix_cities_explane)):
        if norm(file) in adopted:
            notes.append("note: camp-cities: moved the cities in the target's %s" % file)
            continue
        path, data = read_file(f, img, file)
        new = fix(data)
        if new is None:
            notes.append("note: %s has no camp on an old city id" % file)
        else:
            jobs += diff_jobs(path, 0, data, new, why, gap=1)
    return jobs, notes


def target_camp_santiago(file, data):
    """A CAMP_EXPLANE.TBB target with Santiago's description fixed."""
    import camp
    if norm(file) != norm(CAMP_EXPLANE_FILE):
        return data
    return camp.fix_santiago(data) or data


def plan_camp_santiago(f, img, adopted=()):
    """Jobs for --mod camp-santiago: Santiago's description (CAMP_EXPLANE,
    keyed to city 764) moved to its camp's city, 774."""
    import camp
    if norm(CAMP_EXPLANE_FILE) in adopted:
        return [], ["note: camp-santiago: fixed the target's %s" % CAMP_EXPLANE_FILE]
    path, data = read_file(f, img, CAMP_EXPLANE_FILE)
    new = camp.fix_santiago(data)
    if new is None:
        return [], ["note: %s already has Santiago's description on its camp"
                    % CAMP_EXPLANE_FILE]
    return diff_jobs(path, 0, data, new, "camp-santiago: Santiago's camp description",
                     gap=1), []


# The camp screen's list of a camp city's clubs (SIMPRG.REL 0x4c8f8) walks
# CAMP_LIST table 1 with a count from 0x2de down to 0: 735 of its 737
# pairs, so Canberra's last two clubs never appear (both releases).
CAMP_CLUBS = (NEGO_FILE, 0x4c9d4, bytes.fromhex("de020424"),   # addiu $a0, $zero, 0x2de
              bytes.fromhex("e0020424"))                       # addiu $a0, $zero, 0x2e0


def plan_camp_clubs(f, img):
    """Jobs for --mod camp-clubs: the clubs list reads all 737 pairs."""
    file, off, old, new = CAMP_CLUBS
    if img.kind != "disc image":
        raise ValueError("--mod camp-clubs patches DLL/SIMPRG.REL, so it needs the whole "
                         "disc image, not %s" % img.kind)
    held = read_at(f, img, file, off, len(old))
    if held == new:
        return [], ["note: %s 0x%x already reads every camp club pair" % (file, off)]
    if held != old:
        raise ValueError("%s 0x%x doesn't hold the expected code; not the retail overlay?"
                         % (file, off))
    return [Job(file, off, new, "%s (0x%x)" % (file, off),
                "camp-clubs: read all 737 camp club pairs")], []


# --- the PAL drill names (DOC/TRAINING_FORMAT.md) ----------------------------------

# Practice names are category 801 of MES.PAC (training.fix_drill_names).
# Language slot n is also entry 28 of PRELOAD/SIMFILEn.PAC, which season
# mode loads (SIMPRG list 0x214448).
DRILL_LANGS = (1, 2, 3, 4, 5, 6)
DRILL_PACKS = ["PRELOAD/SIMFILE%d.PAC" % n for n in DRILL_LANGS]


def mes_entries(data):
    """{name: (offset, size)} of MES.PAC's header in `data` (the header, or
    the whole archive)."""
    import pac
    h = pac.BinPac(data[:struct.unpack_from("<I", data)[0]])
    return {name.lower(): (off, size) for off, size, name, _ in h.entries}


def target_drill_names(file, data):
    """A MES.PAC target with the drill names fixed in its own 801 files."""
    import training
    if norm(file) != norm(MES_FILE):
        return data
    out = bytearray(data)
    for name, (off, size) in mes_entries(data).items():
        if name in {"%d_%d.mbb" % (training.NAME_CATEGORY, n) for n in DRILL_LANGS}:
            new = training.fix_drill_names(data[off:off + size])
            if new is not None:
                out[off:off + size] = new
    return bytes(out)


def plan_drill_names(f, img, adopted=()):
    """Jobs for --mod drill-names: the European names of drills 75-86 moved
    one message later, in MES.PAC and the SIMFILE copies. A MES.PAC a
    target writes (`adopted`) was fixed by target_drill_names, and its
    --copies carry that to the SIMFILE packs."""
    import training
    if norm(MES_FILE) in adopted:
        return [], ["note: drill-names: fixed the names in the target's %s" % MES_FILE]
    why = "drill-names: each drill 75-86 shows its own name"
    jobs, notes = [], []
    e = img.entry(MES_FILE)
    entries = mes_entries(read_at(f, img, e.path, 0, struct.unpack_from(
        "<I", read_at(f, img, e.path, 0, 4))[0]))
    for n, pack in zip(DRILL_LANGS, DRILL_PACKS):
        name = "%d_%d.mbb" % (training.NAME_CATEGORY, n)
        off, size = entries[name]
        data = read_at(f, img, e.path, off, size)
        new = training.fix_drill_names(data)
        if new is None:
            notes.append("note: %s#%s already has the drill names in the Japanese numbering"
                         % (MES_FILE, name))
            continue
        jobs += diff_jobs(e.path, off, data, new, why)
        jobs += pack_copy_jobs(f, img, pack, name, "%s#%s" % (MES_FILE, name), data, new, why)
    return jobs, notes


# --- the developer launcher (DOC/SQB_FORMAT.md#the-developer-launcher) --------

# RootMainSeq.sqb runs Dummy.CheckLauncher (always 1) at 0x88 and at 0x98
# branches past RootLauncherSeq.sqb when the value is non-zero. Turning the
# branch into BranchIfZero (command 0:27, 1 byte) boots into the launcher.
LAUNCHER = ("SEQ/ROOTMAINSEQ.SQB", 0x98, "BranchIfNotZero", "0:27")

# The launcher's CSE TEST (module 74, TESTCSE_MODULE::CTestCseModule, its update at
# TESTPRG.REL 0x12c8 switching on the state at +0x190 through the table at 0x28d80).
# Retail runs 0 -> 1 -> 13 -> 14 (NOW LOADING, Decide) -> 7 -> ... -> 18. State 7 builds the
# French Club Cup's bracket (SetTournamentCompeData(10)) and, while that cup is not under
# way, returns without moving on, so on the launcher's new game it waits forever (Nexxus's
# report, 2026-12-11). States 15 and 16, the credits roll (CScrollPlate_Task, message
# category 493) and its Decide wait, are in the table but no state leads to them. The fix:
# state 7 leaves for state 9 (the `b 0x1bfc; v0 = 9` at 0x1780) when the bracket can't be
# built, and Decide at state 14 opens the roll (15) first; the roll's Decide (16) goes on
# to 7 as before. Only states 7 and 8 read the bracket at +0x328. The roll's last argument
# is how many times it plays: CSE TEST's -1 repeats it until Decide (Nexxus's report,
# 2026-12-11), the ending's 1 (SIMPRG.REL 0x1f9d8, 0x1faf4) plays it once; state 16 moves
# on by itself once the roll reports it has finished (0x1b9c).
TESTPRG_FILE = DISC + "DLL/TESTPRG.REL"
CSE_TEST_WORDS = (
    (0x1660, 0x50400168, 0x50400047,
     "CSE TEST state 7: no French Club Cup bracket goes on to state 9, not round again"),
    (0x1664, 0x7BB00060, 0x00000000, "CSE TEST state 7: the branch's delay slot, now empty"),
    (0x1A28, 0x24020007, 0x2402000F, "CSE TEST state 14: Decide opens the credits roll first"),
    (0x1A44, 0x2407FFFF, 0x24070001, "CSE TEST state 15: the roll plays once, as after an ending"),
)
CSE_TEST_AT = tuple(off for off, _, _, _ in CSE_TEST_WORDS)     # for gamever.py check

# Two launcher entries go straight back because their setup function is a stub that
# returns no module (jr $ra; move $v0, $zero), though the module's class is still in
# its overlay: IWASAKI TEST (80, pSetupIwasakiTestModule, TESTPRG.REL 0x9fd0), whose
# CIwasakiDebugMenu plays ACROBATA scene 0x1e9 (Execute plays it again when it ends or
# on a button, Wait leaves on another), and INITIAL PERSONNEL AFFAIRS (91, also the
# game's module 27, CEDITPRG.REL 0x2d38). A real setup, as a working sibling's, is
# new(size) then the constructor: 9 words, more than the stub holds. They go in the
# SNR2 header's padding (0x40-0x7f, zero in every overlay of both releases: the loader
# writes only +0x30 and rebases the offset fields, DOC/SNR2_FORMAT.md), and the stub
# branches there. Both calls are bal, PC-relative, so they need no relocation entry.
# Each build's own overlay gives the offsets: the stub by its name, the allocator as
# the first call of the sibling setup, and the constructor as the function that loads
# the class's vtable + 8 and isn't one of its methods (the destructor is). The size is
# the sibling's rule of thumb: above the largest field the class's code touches
# (+0x194 and +0x280).
SETUP_FIXES = (
    ("IWASAKI TEST", TESTPRG_FILE, 0x9FD0,
     "pSetupIwasakiTestModule__18IWASAKITEST_MODULEP14ISeqControllerUiPi",
     "IWASAKITEST_MODULE::CIwasakiDebugMenu",
     "pSetupSatoTestModule__15SATOTEST_MODULEP14ISeqControllerUiPi", 0x200),
    ("INITIAL PERSONNEL AFFAIRS", DISC + "DLL/CEDITPRG.REL", 0x2D38,
     "pSetupInitialPersonnelAffairsModule__30INITIALPERSONNELAFFAIRS_MODULEP14ISeqControllerUiPi",
     "INITIALPERSONNELAFFAIRS_MODULE::CInitialPersonnelAffairsModule",
     "pSetupClubEditMenuModule__19CLUBEDITMENU_MODULEP14ISeqControllerUiPi", 0x300),
)
SETUP_CAVE = 0x40
IWASAKI_AT = (0x9FD0, 0x9E00, 0x194D0)          # stub, constructor, allocator; gamever.py check
INITIAL_PA_AT = (0x2D38, 0x3520, 0xCF70)


def setup_fix_words(f, img):
    """word_jobs entries that give each SETUP_FIXES module a working setup. On the
    Japanese disc the port is told where the PAL stub and the header are there."""
    import snr2
    out = []
    for name, file, pal_stub, setup_name, cls, sibling, size in SETUP_FIXES:
        e = img.entry(file)
        m = snr2.Snr2(file, data=read_raw(f, img, file, 0, e.size))
        syms = {n: v for n, v, _, _ in m.syms if v}
        if setup_name not in syms or sibling not in syms:
            raise ValueError("launcher: %s lacks %s's setup or %s" % (file, name, sibling))
        stub = syms[setup_name]
        kinds, targets = dict(m.local), m.targets()
        call = next((a for a in range(syms[sibling], syms[sibling] + 0x20, 4)
                     if kinds.get(a) == snr2.L_J26), None)
        new = targets.get(call)
        c = snr2.Classes(m)
        if cls not in c.vtables or new is None:
            raise ValueError("launcher: %s: no class %s, or %s doesn't start with a call"
                             % (file, cls, sibling))
        ctors = sorted({c.func_of(s) for s, v in targets.items()
                        if v == c.vtables[cls] + 8 and kinds.get(s) == snr2.L_LO16}
                       - set(c.methods[cls]))
        if len(ctors) != 1:
            raise ValueError("launcher: %s: %d constructors for %s" % (file, len(ctors), cls))
        ctor = ctors[0]
        sites = set(m.ext_by_site()) | set(kinds)
        if any(a in sites for a in range(SETUP_CAVE, SETUP_CAVE + 0x24, 4)) or \
                stub in sites or stub + 4 in sites:
            raise ValueError("launcher: %s's words hold a relocation in %s" % (name, file))
        if img.port is not None:
            n = norm(file)
            img.port.ranges += [(n, 0, 0x80, file, 0), (n, pal_stub, pal_stub + 8, file, stub)]
        cave = SETUP_CAVE
        setup = (addiu(SP, SP, -0x10), sd(RA, 0, SP),
                 bal((new - (cave + 0xC)) // 4), addiu(A0, ZERO, size),
                 bal((ctor - (cave + 0x14)) // 4), move(A0, V0),
                 ld(RA, 0, SP), jr(RA), addiu(SP, SP, 0x10))
        out += [(file, pal_stub, words(jr(RA), move(V0, ZERO)),
                 words(branch_word(0x10000000, stub, cave), NOP),
                 "%s 0x%x (%s: the stub setup branches to a real one)" % (file, pal_stub, name)),
                (file, SETUP_CAVE, bytes(4 * len(setup)), words(*setup),
                 "%s 0x%x (%s's setup: new 0x%x, then its constructor 0x%x)"
                 % (file, SETUP_CAVE, name, size, ctor))]
    return out


# The launcher's L2 path (RootLauncherSeq.sqb: every simprg-tab entry, modules 71-129 on PAL,
# 70-128 on the Japanese release) loads file resources 0 simprg, 4 ceditprg and 5 vsprg next to
# 7 testprg, but never 6 yrstprg, so PLAYER CONTRACT and PLAYER EDIT, whose setup functions
# only yrstprg exports, start from a setup slot no overlay filled in, and hang. Loading
# yrstprg for every entry, in vsprg's place, opened both (Nexxus's report, 2026-12-13); to
# give every other entry what retail loads (yrstprg is 332 KB, vsprg 143 KB), the
# resource is chosen by the entry: three commands before the vsprg load set m3[3] to 5, then
# to 6 when m4[1] (the entry's slot in the module table, module = 71 + m4[1]; 70 + m4[1] on
# the Japanese release) is 34 (PLAYER CONTRACT) or 44 (PLAYER EDIT), the same slots on both
# releases; the Entry, Get and Delete of resource 5 read m3[3]. m3[3] is free in the script.
# BOOT CHECK (slot 56) is the same case with saveprg (3, 482 KB): its setup is in
# SAVEPRG.REL alone (0x448b0), which the boot loads only around its own check. A
# SetIfRange per slot; the script grows by 0x18 + 0x30 a slot and stays in its sector.
LAUNCHER_YRST = ("SEQ/ROOTLAUNCHERSEQ.SQB", (0x328, 0x340, 0x448), 5,
                 ((34, 6), (44, 6), (56, 3)))   # (slot, resource): yrstprg, yrstprg, saveprg
SQ_REG3, SQ_REG4, SQ_IMM, SQ_RSRC = 3, 4, 0, 7       # argument types: m3[], m4[], a number, k

# GAME and BC TEST (the gameprg tab's slots 101 and 102: modules 172 and 173 on PAL, 171 and
# 172 on the Japanese release) take the launcher's L3 path, which frees the player database,
# loads gameprg and starts the match module straight away. Their setup is the match's own
# (172 and 6 both export pSetupGameModule, GAMEPRG.REL 0x998; 173's setup jumps to it), and
# the match needs what RootMatchSeq gives it first: a fixture from the schedule, the sides,
# the player database and the match's pwk file. Nothing in the launcher's new game makes
# those, so both hang. The fix sends the two slots down the title screen's VS mode path
# (RootMainSeq.sqb 0x04f8-0x0540 and L11 at 0x0b60): simprg, the sound data the title loads
# after the launcher (Snd.RequestSetup 0, a ChangeSoundData request, SLES 0x115968), SimRoot,
# the player database, then RootVsModeSeq.sqb (script 14), which sets up the regulation and
# the sides and plays the match through RootMatchSeq. On the way back it frees what it took
# and reloads testprg for the launcher. The script grows past its sector, so the file is moved
# (see "Moving files" above). The new label is 4.
LAUNCHER_MATCH_SLOTS = (101, 102)                   # GAME, BC TEST: m4[1] on the L3 path
LAUNCHER_MATCH_LABEL = 4
LAUNCHER_VS_SCRIPT = 14                             # RootVsModeSeq.sqb (SqbFilename.tbb)


def launcher_script(data):
    """RootLauncherSeq.sqb with the L2 path loading yrstprg for PLAYER CONTRACT and PLAYER
    EDIT, saveprg for BOOT CHECK and vsprg for the rest (LAUNCHER_YRST), and GAME and BC
    TEST playing a VS mode match (LAUNCHER_MATCH_SLOTS); each change is left as it is when
    the script already holds it."""
    import sqb
    path, offs, old, slots = LAUNCHER_YRST
    cmdset, result = sqb.fit(data)
    if cmdset is None or len(result) != 1:
        raise ValueError("%s: not a single-script file" % path)
    table_off, cmds = result[0]
    names = {name: (tab, i) for tab, rows in sqb.SETS[cmdset].items()
             for i, (name, _) in enumerate(rows)}
    def cmd(name, *args):
        tab, i = names[name]
        return sqb.Command(0, tab, i, name, list(args))
    out = list(cmds)
    if not any(c.name == "Set" and c.args == [(SQ_REG3, 3), (SQ_RSRC, old)] for c in cmds):
        at = {c.pos: c for c in cmds}
        held = [at.get(o) for o in offs]
        if any(c is None or len(c.args) != 2 for c in held):
            raise ValueError("%s: no FileRsrc commands at 0x%s" % (path, ", 0x".join("%x" % o for o in offs)))
        if any(c.args[1] != (SQ_RSRC, old) for c in held):
            raise ValueError("%s: the L2 path doesn't load resource %d as retail does" % (path, old))
        out = []
        for c in cmds:
            if c.pos == offs[0]:
                out.append(cmd("Set", (SQ_REG3, 3), (SQ_RSRC, old)))
                out += [cmd("SetIfRange", (SQ_REG3, 3), (SQ_REG4, 1), (SQ_IMM, s), (SQ_IMM, s),
                            (SQ_RSRC, rsrc)) for s, rsrc in slots]
            if c.pos in offs:
                c = sqb.Command(c.pos, c.table, c.cmd, c.name, [c.args[0], (SQ_REG3, 3)])
            out.append(c)
    if not any(c.name == "SeqSub.Create" and c.args[1] == (SQ_RSRC, LAUNCHER_VS_SCRIPT)
               for c in out):
        lab = LAUNCHER_MATCH_LABEL
        if any(c.name == "Label" and c.args[1] == (SQ_IMM, lab) for c in out):
            raise ValueError("%s: label %d is taken" % (path, lab))
        l3 = [k for k, c in enumerate(out) if c.name == "Label" and c.args[1] == (SQ_IMM, 3)]
        if len(l3) != 1:
            raise ValueError("%s: no single L3 label" % path)
        lo, hi = LAUNCHER_MATCH_SLOTS
        out[l3[0] + 1:l3[0] + 1] = [
            cmd("Set", (SQ_REG3, 2), (SQ_IMM, 0)),
            cmd("SetIfRange", (SQ_REG3, 2), (SQ_REG4, 1), (SQ_IMM, lo), (SQ_IMM, hi), (SQ_IMM, 1)),
            cmd("BranchIfNotZero", (SQ_REG3, 0), (SQ_REG3, 2), (SQ_IMM, lab))]
        out += [
            cmd("Label", (SQ_REG3, 0), (SQ_IMM, lab)),
            cmd("FileRsrc.Delete", (SQ_REG3, 0), (SQ_RSRC, 7)),            # testprg
            cmd("FileRsrc.Entry", (SQ_REG3, 0), (SQ_RSRC, 0)),             # simprg
            cmd("FileRsrc.Get", (SQ_REG3, 0), (SQ_RSRC, 0)),
            cmd("Set", (SQ_REG3, 1), (SQ_RSRC, 0)),
            cmd("Snd.RequestSetup", (SQ_REG3, 0), (SQ_REG3, 1)),
            cmd("Snd.WaitSetup", (SQ_REG3, 0), (SQ_REG3, 1)),
            cmd("Module.Start", (SQ_REG3, 0), (SQ_RSRC, 24), (SQ_IMM, 0)),  # SimRoot
            cmd("Module.Wait", (SQ_REG3, 0), (SQ_RSRC, 24)),
            cmd("Pwk.BpDataReadFile", (SQ_REG3, 0)),
            cmd("Pwk.BpDataWaitFile", (SQ_REG3, 0)),
            cmd("SeqSub.Create", (SQ_REG3, 2), (SQ_RSRC, LAUNCHER_VS_SCRIPT)),
            cmd("SeqSub.Wait", (SQ_REG4, 1), (SQ_REG3, 2)),
            cmd("Root9", (SQ_REG3, 0), (SQ_REG3, 2)),
            cmd("Module.Delete", (SQ_REG3, 0), (SQ_RSRC, 24)),
            cmd("Pwk.BpDataFreeFile", (SQ_REG3, 0)),
            cmd("FileRsrc.Delete", (SQ_REG3, 0), (SQ_RSRC, 0)),
            cmd("FileRsrc.Entry", (SQ_REG3, 0), (SQ_RSRC, 7)),
            cmd("FileRsrc.Get", (SQ_REG3, 0), (SQ_RSRC, 7)),
            cmd("BranchIfZero", (SQ_REG3, 0), (SQ_IMM, 0), (SQ_IMM, 0))]  # back to L0
    if out == list(cmds):
        return data
    script = sqb.encode(out)
    _, problems = sqb.check(sqb.decode(script, cmdset))
    if problems:
        raise ValueError("%s: the new script breaks: %s" % (path, "; ".join(problems)))
    doff, size = struct.unpack_from("<II", data, table_off + 4)
    begin = table_off + doff
    new = bytearray(data[:begin] + script + data[begin + size:])
    struct.pack_into("<I", new, table_off + 8, len(script))
    if struct.unpack_from("<I", data, 0xC)[0] == len(data):      # TBB1: the file's size
        struct.pack_into("<I", new, 0xC, len(new))
    return bytes(new)


def file_launcher(f, img, dat):
    """[(target, data)] for --mod launcher: RootLauncherSeq.sqb (launcher_script)."""
    path = LAUNCHER_YRST[0]
    data = read_file(f, img, path)[1]
    new = launcher_script(data)
    return [] if new == data else [(path, new)]


def plan_launcher(f, img):
    """Jobs for --launcher. A script that already holds the new command is
    left alone. Its script file, RootLauncherSeq.sqb, comes whole from
    file_launcher. On a whole disc image CSE TEST is fixed too
    (CSE_TEST_WORDS), and IWASAKI TEST and INITIAL PERSONNEL AFFAIRS get a
    working setup (setup_fix_words)."""
    import sqb
    path, offset, old, spec = LAUNCHER
    e = img.entry(path)
    data = read_at(f, img, e.path, 0, e.size)
    new, held, name = sqb.set_command(data, offset, spec)
    jobs, notes = [], []
    if held == name:
        notes.append("note: %s 0x%x already holds %s" % (path, offset, name))
    elif held != old:
        raise ValueError("%s 0x%x holds %s, expected %s" % (path, offset, held, old))
    else:
        jobs = [Job(e.path, i, new[i:i + 1], "%s 0x%x" % (path, offset),
                    "--launcher: %s -> %s, boot into the developer launcher" % (held, name))
                for i, (a, b) in enumerate(zip(data, new)) if a != b]
    if img.kind != "disc image":
        return jobs, notes + ["note: --launcher: CSE TEST's fix needs the whole disc image"]
    more, more_notes = word_jobs(f, img, "launcher", [
        (TESTPRG_FILE, off, struct.pack("<I", o), struct.pack("<I", n),
         "%s 0x%x (%s)" % (TESTPRG_FILE, off, why)) for off, o, n, why in CSE_TEST_WORDS]
        + setup_fix_words(f, img))
    return jobs + more, notes + more_notes


# --- the kind-6 injury value (DOC/INJURIES.md#the-value-table-0x532cf8) ----------

# calcKegav (SLES 0x21a120) gives an injury of kind k a value of
# min + random(max - min + 1) from one of the kind's (min, max) pairs in the
# u16 table at 0x532cf8 (0x14 bytes a kind). Kind 5 ends at 16000, so kind
# 6's first pair should start at 16001; it is 1600-19000 (a dropped digit,
# in both releases): so a kind-6 injury, shown as 18 months, could be as
# short as a light one.
INJURY_VALUE = (0x532d70, 1600, 16001)


def plan_injury_value(f, img):
    """Jobs for --mod injury-value."""
    addr, old, new = INJURY_VALUE
    words = [(SLES_FILE, addr - 0xff000, struct.pack("<H", old), struct.pack("<H", new),
              "%s 0x%x (kind-6 injury value %d -> %d)" % (SLES_FILE, addr, old, new))]
    return word_jobs(f, img, "injury-value", words)


# judgeKegaKind (SLES 0x21a068) picks an injury's kind from a row of the
# match (0x532c90) or practice (0x532c28) table, row = (fatigue + 50 at
# ages 30-34, + 100 at 35 and over) / 100. Fatigue tops out at 1000, so an
# older player at full fatigue gets row 11 of tables with 11 rows (0-10)
# and reads the bytes after them. The fix clamps the row to 10 in the same
# words: the divide-by-zero trap after the div can't fire (the divisor is
# 100), and the compare of the practice number with -1 becomes bltz (the
# match passes -1, practices 0 and up), which frees $v1's -1.
INJURY_ROW_AT = 0x21a08c
INJURY_ROW_OLD = (0x2403ffff,       # addiu $v1, $zero, -1
                  0x00a2001a,       # div   $a1, $v0
                  0x50400001,       # beql  $v0, $zero, +1 (divide-by-zero trap)
                  0x000001cd,       # break 7
                  0x00002812,       # mflo  $a1
                  0x10c30005)       # beq   $a2, $v1, 0x21a0b8
INJURY_ROW_NEW = (0x00a2001a,       # div   $a1, $v0
                  0x2402000a,       # addiu $v0, $zero, 10
                  0x00002812,       # mflo  $a1             row
                  0x28a1000b,       # slti  $at, $a1, 11
                  0x0041280a,       # movz  $a1, $v0, $at   row 11 -> 10
                  0x04c00005)       # bltz  $a2, 0x21a0b8   the match table


def plan_injury_row(f, img):
    """Jobs for --mod injury-row."""
    words = [(SLES_FILE, INJURY_ROW_AT - 0xff000,
              struct.pack("<6I", *INJURY_ROW_OLD), struct.pack("<6I", *INJURY_ROW_NEW),
              "%s 0x%x (injury kind row clamped to 10)" % (SLES_FILE, INJURY_ROW_AT))]
    return word_jobs(f, img, "injury-row", words)


# --- Virtua Pro Football play styles (DOC/PMPLAYER_FORMAT.md#the-record) --------

# The edit-player import (SAVEPRG.REL 0x3df10) sorts pointers to the 22
# play-style ratings with _plUty_qsort and keeps the first five rated 70 or
# more, but its compare (0x3df00) returns the difference of the two
# pointers, not of the ratings, so nothing moves. The fixed compare loads
# both ratings and returns b - a (best first), using the tail of the
# executable's strcmp (SLES 0x31a5b4: lbu $v0,0($a1); jr $ra; subu
# $v0,$v1,$v0), which the overlay reaches with an absolute j (the
# executable doesn't move; no relocation covers these 4 words).
#
# Rating n becomes game style n, and style 0 is "none": with the sort
# working, a high rating in byte +0xb9 would take a slot as an empty one,
# leaving a gap before the real styles. So the copy that is sorted gets 0
# for that rating (0x3dfe0, sb $s6 -> sb $zero; $s6 holds nothing else),
# and "none" sorts last and stays under 70.
SAVE_FILE = DISC + "DLL/SAVEPRG.REL"
VPF_STYLES = (
    (0x3df00, "play-style compare",
     (0x8c830000, 0x8ca20000, 0x03e00008, 0x00621023),   # lw;lw;jr $ra;subu (pointers)
     (0x8ca20000,                                         # lw  $v0, 0($a1)  pointer b
      0x8c850000,                                         # lw  $a1, 0($a0)  pointer a
      0x080c696d,                                         # j   0x31a5b4
      0x90430000)),                                       # lbu $v1, 0($v0)  rating b
    (0x3dfe0, "style 0 (none) rated 0",
     (0xa3b60000,),                                       # sb $s6, 0($sp)
     (0xa3a00000,)),                                      # sb $zero, 0($sp)
)


def plan_vpf_styles(f, img):
    """Jobs for --mod vpf-styles."""
    words = [(SAVE_FILE, off, struct.pack("<%dI" % len(old), *old),
              struct.pack("<%dI" % len(new), *new), "%s 0x%x (%s)" % (SAVE_FILE, off, what))
             for off, what, old, new in VPF_STYLES]
    return word_jobs(f, img, "vpf-styles", words)


# --- the VPF import's goalkeeping level (DOC/PMPLAYER_FORMAT.md#the-record) ---
# The import stores the main position as the first of a player's three
# (SAVEPRG.REL 0x3ebc4 in the edit work, 0x3ebd0 in the PlPinfo), and the
# other two keep the cleared buffers' 0, the goalkeeper's cell, instead of
# 13 (none). plPinfo_CalcAptPos gives each listed cell a level, so every
# imported player got goalkeeping level 2. The fix goes in the picker its
# one caller runs just before (0x3ddc8, called from 0x3ebb4 only): its
# jump table on the best of 9 aptitudes (0x547c0) gives cell 3i/2 for an
# even index i, and 3(i-1)/2 + 1 for an odd one, plus 1 when the player
# leans right (0x102 below 0x108). Worked out directly, that takes fewer
# words, and the rest write 13 through the caller's $s1 (edit work) and
# $s5 (PlPinfo), which the picker and the qsort it calls keep. The words
# at 0x3de58 and 0x3de60 are relocated when the overlay loads (the jump
# table's address), so they stay as they are; they only set $v0, which is
# written after them. The not-found path at 0x3deec is unchanged.
def vpf_positions_words():
    def to_end(index):          # branch offset from word `index` to the epilogue
        return (VPF_POSITIONS_END - (VPF_POSITIONS_AT + 4 * (index + 1))) // 4
    new = (addiu(T0, ZERO, 13),
           sw(T0, 0x24, S1), sw(T0, 0x28, S1),        # edit work: positions 2 and 3
           sw(T0, 0x1B8, S5),
           0x3C020005,                                # lui $v0, 5 (relocated, kept)
           sw(T0, 0x1BC, S5),                         # PlPinfo: positions 2 and 3
           0x244247C0,                                # addiu $v0, $v0, 0x47c0 (relocated, kept)
           srl(A0, V1, 1), sll(A1, A0, 1), addu(A1, A1, A0),   # 3 * (i / 2)
           andi(A2, V1, 1),
           beqz(A2, to_end(11)), move(V0, A1),        # even: done
           lhu(A0, 0x108, S0), lhu(V1, 0x102, S0),
           addiu(V0, A1, 1), sltu(V1, V1, A0),        # odd: the side cell, right if it leans so
           beqz(ZERO, to_end(17)), addu(V0, V0, V1))
    old = (0x28620009, 0x10400027, 0x2C620009, 0x10400025, 0x3C020005, 0x00031880,
           0x244247C0, 0x00621821, 0x8C640000, 0x00800008, 0x00000000, 0x96040108,
           0x24050002, 0x96030102, 0x10000015, 0x24020001, 0x10000019, 0x24020003,
           0x96040108)
    return old, new


VPF_POSITIONS_AT, VPF_POSITIONS_END = 0x3DE48, 0x3DEF0     # the rewrite, the picker's epilogue


def plan_vpf_positions(f, img):
    """Jobs for --mod vpf-positions."""
    if img.port is not None:
        # Its SAVEPRG.REL keeps the import's conversion (0x3db60), but the
        # game never offers the import (Nexxus's report, 2026-11-01), and
        # the picker's bytes don't match PAL's where gamever places them.
        return [], ["note: vpf-positions: the Japanese release has no Virtua Pro Football "
                    "import, only its own player editor (DOC/PMPLAYER_FORMAT.md)"]
    old, new = vpf_positions_words()
    words = [(SAVE_FILE, VPF_POSITIONS_AT, struct.pack("<%dI" % len(old), *old),
              struct.pack("<%dI" % len(new), *new),
              "%s 0x%x (main-position picker, positions 2 and 3 none)"
              % (SAVE_FILE, VPF_POSITIONS_AT))]
    return word_jobs(f, img, "vpf-positions", words)


# --- the in-game player editor (DOC/GAME_FLOW.md#the-edit-player-invitation) ---
# At the year start, with no edit player in the club, the script runs
# CheckActionPlayerData (module 68) and, on its branch 0, event 19, whose
# event 52 offers to make a player in the editor (PLAYEREDIT_MODULE,
# YRSTPRG.REL). The Japanese release runs event 19 without the module.
# The module's constructor (SAVEPRG.REL 0x458b0) reads the game settings'
# VPF Import (option byte 0xe; 1 is Off) and, when it is off, ends at once
# with branch 1, so the offer never came; when it is on, the module's
# update opens a Virtua Pro Football load and goes on only if a player
# was loaded. Storing 0 there instead, and taking that path whatever the
# setting (the bne at 0x45900 becomes a nop; its delay slot still runs),
# makes the year start work as the Japanese one does in both. The VPF
# load stays in the editor, on Yes to its first question (Nexxus's
# choice, 2026-12-03: both settings before release).
PLAYER_EDITOR_ON_AT = 0x45900
PLAYER_EDITOR_ON_OLD = 0x14620005                     # bne $v1, $v0, 0x45918  On: the VPF load
PLAYER_EDITOR_ON_NEW = 0x00000000                     # nop
PLAYER_EDITOR_AT = 0x4590c
PLAYER_EDITOR_OLD = (0xae030190,)                     # sw $v1, 0x190($s0)  branch 1
PLAYER_EDITOR_NEW = (0xae000190,)                     # sw $zero, 0x190($s0) branch 0
# The editor's first question, "load a Virtua Pro Football player?"
# (state 2, 2000:3149), is answered in state 3 (YRSTPRG.REL 0x2778): Yes
# goes to state 4, the load. On No the PAL release closes the message
# (0xb938) and ends the editor (state 22); the Japanese one goes to state
# 9, the build from scratch (its 0x2798), and PAL's states 4 to 22 are the
# Japanese ones word for word. Writing 9 for 22 restores the build; the
# relocated jal before it is left alone, so No still closes the message.
PLAYER_EDITOR_NO_FILE = DISC + "DLL/YRSTPRG.REL"
PLAYER_EDITOR_NO_AT = 0x27f0
PLAYER_EDITOR_NO_OLD = 0x24020016                     # addiu $v0, $zero, 22  end
PLAYER_EDITOR_NO_NEW = 0x24020009                     # addiu $v0, $zero, 9   build


# The question itself (2000:3149) then says what No does (Nexxus's idea,
# 2026-12-03), in the five European languages: the old text, the new. The
# words for No are the Yes/No box's own (Non, Nein, No). Category 2000 has
# no PRELOAD copy, and the text grows, so MES.PAC goes as a whole file
# (file_player_editor) that target_player_editor edits, as the other text
# switches do; the window wraps a long line by itself (3151 is one).
PLAYER_EDITOR_TEXT_ID = 3149
PLAYER_EDITOR_TEXT = {
    1: ("Would you like to load a Virtua Pro Football player? ",
        "Would you like to load a Virtua Pro Football player? "
        "Choose No to create a new player of your own."),
    2: ("Voulez-vous charger un footballeur Virtua Pro ?",
        "Voulez-vous charger un footballeur Virtua Pro ? "
        "Choisissez Non pour créer votre propre joueur."),
    3: ("Wollen Sie einen Virtua Pro Fussballspieler laden?",
        "Wollen Sie einen Virtua Pro Fussballspieler laden? "
        "Wählen Sie Nein, um einen eigenen Spieler zu erstellen."),
    4: ("Caricare un giocatore di Virtua Pro Football?",
        "Caricare un giocatore di Virtua Pro Football? "
        "Scegli No per creare un giocatore tutto tuo."),
    5: ("¿Quieres cargar un jugador del Virtua Pro Football?",
        "¿Quieres cargar un jugador del Virtua Pro Football? "
        "Elige No para crear tu propio jugador."),
}

# The editor's English labels and prompts PAL left as "dummy" or out
# (DOC/LMASTER_MOD.md#the-player-editor), translated from the Japanese:
# {id: (retail text or None when missing, new text)}. 2014, the count and
# 2015 make one line ("あと3回", three more times). 3164 is the commentary
# name's confirmation (PAL's English had an appearance line). 3094-3148 are
# the help lines of the call-name groups and initials (label id + 2000),
# which PAL filled with the letters of its old grid.
PLAYER_EDITOR_LABELS = {
    5: ("dummy", "Appearance Edit"),
    6: ("dummy", "Item Selection"),
    1093: ("dummy", "OK"),
    # Retail English the game shows badly (Nexxus's report, 2026-12-03):
    # the call-name item in lower case, and the sleeves' choices too long
    # for their box; 1149, sleeves that follow the season (季節), reads
    # "Auto" beside them (Nexxus's choice).
    1010: ("commentary ", "Commentary"),
    1149: ("Season ", "Auto"),
    1150: ("Short sleeve ", "Short"),
    1151: ("Long sleeve ", "Long"),
    2002: ("dummy", "Equipped Items"),
    2003: ("dummy", "Item Description"),
    2013: ("dummy", "Preferred Areas"),
    2014: ("dummy", "Up to"),
    2015: ("dummy", "more"),
    3000: (None, "Edit your player's basic information."),
    3154: (None, "Choose the name the commentator calls your player in matches."),
    3164: ("This is what your player now looks like.",
           "This is your player's commentary name. OK to proceed?"),
    4203: (None, "Fishnet tights"),
    5203: (None, "Women's fishnet tights. On a man they just look odd, "
                 "but perhaps they awaken some special power."),
    # The comments block (the player's strengths and weaknesses) is shifted
    # by one from 6021: PAL's English at 6021 is the shooting-technique
    # line that belongs at 6020, and the short-pass line has no English.
    # 6038, 6048 and 6049 have no text in any language.
    6020: ("dummy", "He's terrible at shooting and will have a tough time "
                    "scoring unless it's a clear cut chance."),
    6021: ("He's terrible at shooting and will have a tough time scoring "
           "unless it's a clear cut chance.",
           "However, his short passing is poor, and the opposition will "
           "often intercept it."),
    6038: (None, "A player with fearsome acceleration, able to reach top "
                 "speed in no time."),
    6048: (None, "However, his acceleration is poor, and he takes a while "
                 "to get up to speed."),
    6049: (None, "However, his jumping is very poor, and he is unlikely to "
                 "win any aerial duels."),
}
for _i, _old in enumerate(["a,b,c,d,e", "f,g,h,i,j", "k,l,m,n,o", "p,q,r,s,t",
                           "u,v,w,x,y,z"] + [None] * 5):
    PLAYER_EDITOR_LABELS[3094 + _i] = (_old, "Choose a group of initials.")
for _i in range(45):
    PLAYER_EDITOR_LABELS[3104 + _i] = (chr(ord("a") + _i) if _i < 26 else None,
                                       "Choose an initial.")

# The call names (DOC/EMBLEM_DIR.md#the-call-names; Nexxus's choice,
# 2026-12-03): PAL's commentary plays clip 1 for any edited player, and the
# list it offers is "dummy". callnames.py rebuilds the list from the names
# PAL's commentary does speak, and GAMEPRG.REL plays them again. The rows
# past the list say "-" (they were "dummy" and nothing reaches them), which
# keeps each language's message file in its slot. Each table must hold the
# retail bytes (CRC-32 below) or the new.
CALLNAMES_CODE_FILE = DISC + "DLL/GAMEPRG.REL"
CALLNAMES_YRST_FILE = DISC + "DLL/YRSTPRG.REL"
CALLNAMES_SOUND_FILE = "GAME/SOUNDDAT.PAC"
CALLNAMES_PB_FILE = "PARAM/PBDATA_EU.PAC"
CALLNAMES_WCP_FILE = "GAME/EU_WCP_NAME_F.TBL"
CALLNAMES_RETAIL_CRC = {"initials": 0x933cd5ec, "grid": 0x0774b779, "wcep": 0xdf2b610c}
CALLNAMES_LAST = 32542                    # the Japanese list's last message
_callnames = {}


def callnames_build(f, img):
    """callnames.build for the image's own player database (cached)."""
    import callnames
    key = id(img)
    if key not in _callnames:
        _callnames.clear()
        pb = read_file(f, img, CALLNAMES_PB_FILE)[1]
        wcp = read_file(f, img, CALLNAMES_WCP_FILE)[1]
        _callnames[key] = callnames.build(pb, wcp)
    return _callnames[key]


EDITOR_LABELS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "editor_labels.csv")


def editor_label_translations():
    """{id: {lang: text}} from SRC/editor_labels.csv: the editor's French,
    German, Italian and Spanish text (languages 2 to 5), translated from
    the Japanese and the English."""
    import csv
    out = {}
    with open(EDITOR_LABELS_CSV, encoding="utf-8", newline="") as g:
        for row in csv.DictReader(g):
            out[int(row["id"])] = {2: row["fr"], 3: row["de"],
                                   4: row["it"], 5: row["es"]}
    return out


def fix_player_editor_text(data):
    """MES.PAC bytes with the editor's first question saying what No does.
    Each language must hold the retail text or the new (a MES.PAC done
    before)."""
    import mbb
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    errors = []
    for lang, (old, new) in PLAYER_EDITOR_TEXT.items():
        text = pack.text(2000, lang, PLAYER_EDITOR_TEXT_ID)
        if text == new:
            continue
        if text != old:
            errors.append("2000:%d language %d is not the retail text"
                          % (PLAYER_EDITOR_TEXT_ID, lang))
            continue
        pack.set(2000, lang, PLAYER_EDITOR_TEXT_ID, 0, new)
    for rid, (old, new) in PLAYER_EDITOR_LABELS.items():
        try:
            text = pack.text(2000, 1, rid)
        except ValueError:
            text = None
        if text == new:
            continue
        if text != old:
            errors.append("2000:%d English is not the retail text" % rid)
        elif text is None:
            pack.add(2000, 1, rid, new)
        else:
            pack.set(2000, 1, rid, 0, new)
    # French, German, Italian and Spanish: each message must be missing,
    # "dummy", or still the English text (the retail or the new).
    for rid, by_lang in editor_label_translations().items():
        english = {PLAYER_EDITOR_LABELS[rid][0], PLAYER_EDITOR_LABELS[rid][1]}             if rid in PLAYER_EDITOR_LABELS else set()
        try:
            english.add(pack.text(2000, 1, rid))
        except ValueError:
            pass
        for lang, new in by_lang.items():
            try:
                text = pack.text(2000, lang, rid)
            except ValueError:
                text = None
            if text == new:
                continue
            if text is None:
                pack.add(2000, lang, rid, new)
            elif text == "dummy" or text in english:
                pack.set(2000, lang, rid, 0, new)
            else:
                errors.append("2000:%d language %d is not the retail text"
                              % (rid, lang))
    # The call names and their labels (callnames.py), then "-" for the rows
    # past the list.
    import callnames
    built = next(iter(_callnames.values()), None)
    if built is None:
        raise ValueError("player-editor: the call names weren't built (file_player_editor)")
    callnames.set_texts(pack, built)
    for lang in callnames.EU_LANGS:
        for rid in range(callnames.NAME_FIRST + len(built["entries"]), CALLNAMES_LAST + 1):
            if pack.text(2000, lang, rid) != "-":
                pack.set(2000, lang, rid, 0, "-")
    out, _, _, build_errors = pack.build()
    if errors or build_errors:
        raise ValueError("player-editor: " + "; ".join(errors + build_errors))
    if pack.moved:
        raise ValueError("player-editor: a message file outgrows its slot in %s" % MES_FILE)
    return out


def target_player_editor(file, data):
    """A MES.PAC target with the editor's first question reworded."""
    return fix_player_editor_text(data) if norm(file) == norm(MES_FILE) else data


def file_player_editor(f, img, dat):
    """[(target, data)] for --mod player-editor: MES.PAC as the disc has it,
    for target_player_editor to reword the question in (PAL only)."""
    if img.port is not None:
        return []
    callnames_build(f, img)            # for target_player_editor's call names
    return [(MES_FILE, read_file(f, img, MES_FILE)[1])]


def callnames_jobs(f, img):
    """The call names' word jobs: the code, the initials and grid, the
    WCEP_NAME_F table. A table that holds neither the retail bytes nor the
    new is refused (word_jobs)."""
    import zlib
    import callnames
    b = callnames_build(f, img)

    def retail(file, off, new, crc):
        held = read_at(f, img, file, off, len(new))
        return held if zlib.crc32(held) == crc else b"\xff" * len(new)
    group_table, first = b"", 104
    for count in callnames.ROW_SHAPE:
        group_table += struct.pack("<ii", count, first)
        first += count
    return [
        (CALLNAMES_CODE_FILE, callnames.CODE_AT, b["code_old"], b["code"],
         "%s 0x%x (an edited player's name calls read WCEP_NAME_F, as in the Japanese release)"
         % (CALLNAMES_CODE_FILE, callnames.CODE_AT)),
        (CALLNAMES_YRST_FILE, callnames.INITIAL_TABLE,
         retail(CALLNAMES_YRST_FILE, callnames.INITIAL_TABLE, b["initial_bytes"],
                CALLNAMES_RETAIL_CRC["initials"]), b["initial_bytes"],
         "%s 0x%x (the call names' 45 initials)" % (CALLNAMES_YRST_FILE, callnames.INITIAL_TABLE)),
        (CALLNAMES_YRST_FILE, callnames.GRID_TABLE,
         retail(CALLNAMES_YRST_FILE, callnames.GRID_TABLE, b["grid_bytes"],
                CALLNAMES_RETAIL_CRC["grid"]), b["grid_bytes"],
         "%s 0x%x (the initials' grid)" % (CALLNAMES_YRST_FILE, callnames.GRID_TABLE)),
        (CALLNAMES_SOUND_FILE, callnames.WCEP_AT,
         retail(CALLNAMES_SOUND_FILE, callnames.WCEP_AT, b["wcep"], CALLNAMES_RETAIL_CRC["wcep"]),
         b["wcep"], "%s 0x%x (WCEP_NAME_F: each call name's clip)"
         % (CALLNAMES_SOUND_FILE, callnames.WCEP_AT)),
    ] + [(CALLNAMES_YRST_FILE, off, struct.pack("<I", old), struct.pack("<I", new),
          "%s 0x%x (the 10-group call-name menu in every language)" % (CALLNAMES_YRST_FILE, off))
         for off, old, new in callnames.MENU_WORDS] + [
        # The Japanese menu's initials per group, which the grid follows:
        # held as it is, refused if it isn't the retail shape.
        (CALLNAMES_YRST_FILE, callnames.GROUP_TABLE, group_table, group_table,
         "%s 0x%x (the groups' initials, the retail kana shape)"
         % (CALLNAMES_YRST_FILE, callnames.GROUP_TABLE))]


def plan_player_editor(f, img, adopted=()):
    """Jobs for --mod player-editor: the two words of code, the call names'
    code and tables. The text goes in the whole MES.PAC
    (file_player_editor)."""
    if img.port is not None:
        # Its year-start script runs event 19 directly, and its SAVEPRG.REL
        # has no CheckActionPlayerData module.
        return [], ["note: player-editor: the Japanese release offers its player editor "
                    "already (DOC/GAME_FLOW.md#the-edit-player-invitation)"]
    words = [(SAVE_FILE, PLAYER_EDITOR_ON_AT, struct.pack("<I", PLAYER_EDITOR_ON_OLD),
              struct.pack("<I", PLAYER_EDITOR_ON_NEW),
              "%s 0x%x (CheckActionPlayerData: VPF Import on takes the same path as off)"
              % (SAVE_FILE, PLAYER_EDITOR_ON_AT)),
             (SAVE_FILE, PLAYER_EDITOR_AT, struct.pack("<I", *PLAYER_EDITOR_OLD),
              struct.pack("<I", *PLAYER_EDITOR_NEW),
              "%s 0x%x (CheckActionPlayerData: goes on to the editor)"
              % (SAVE_FILE, PLAYER_EDITOR_AT)),
             (PLAYER_EDITOR_NO_FILE, PLAYER_EDITOR_NO_AT,
              struct.pack("<I", PLAYER_EDITOR_NO_OLD), struct.pack("<I", PLAYER_EDITOR_NO_NEW),
              "%s 0x%x (Player Edit: No to the VPF load builds a player)"
              % (PLAYER_EDITOR_NO_FILE, PLAYER_EDITOR_NO_AT))]
    return word_jobs(f, img, "player-editor", words + callnames_jobs(f, img))


# --- legends for imported players (DOC/PLAYER_EDITOR.md#the-editors-steps) ---
# A Virtua Pro Football player loaded in the editor goes from step 8
# (YRSTPRG.REL 0x2af0) straight to step 15, past the legend check that the
# build from scratch runs in step 12. Both paths fill the same PlEditWork,
# the work's +0x1a4; the check and the template reach it through the helper
# object at 0x24790, which only the build's step 9 sets up (0x2c60:
# 0x1a8c0 with the record, the EDIT_PLAYER.TBB tables of resource 1, the
# text of resource 0 and the club's rank). When step 8 is done, it now calls
# a routine that sets step 15 as before, makes the same set-up, runs the
# check (0x1ac80) and on a match the template (0x1ba58) and the club-rank
# factor (0x1cc08), as a built legend gets them (Nexxus's community poll,
# option A, 2026-12-08). The routine sits in 0x9b8-0xb0f, a staff-contract
# function no relocation, jal, pointer or branch reaches; its words
# 0xa78-0xb57 hold no relocation site. The overlay is relocated when it
# loads, so the routine reaches the overlay's functions with bal and the
# helper object from $ra (0x2b1c, where step 8's bal returns); the
# executable's functions, which don't move, with jal.
IMPORT_LEGENDS_FILE = DISC + "DLL/YRSTPRG.REL"
IMPORT_LEGENDS_HOOK = 0x2B10                 # step 8: addiu $v0, 15; sw $v0, 0x190($s0)
IMPORT_LEGENDS_HOOK_OLD = (0x2402000F, 0xAE020190)
IMPORT_LEGENDS_RETURN = 0x2B1C               # $ra after the hook's bal
IMPORT_LEGENDS_AT = 0xA78                    # the routine
IMPORT_LEGENDS_END = 0xB58
IMPORT_LEGENDS_RETAIL_CRC = 0x19062516       # the retail words at 0xa78-0xb57
IMPORT_LEGENDS_HELPER = 0x24790              # the helper object's pointer
IMPORT_LEGENDS_SETUP, IMPORT_LEGENDS_CHECK = 0x1A8C0, 0x1AC80
IMPORT_LEGENDS_TEMPLATE, IMPORT_LEGENDS_RANK = 0x1BA58, 0x1CC08
GET_RESOURCE_HANDLE = 0x1052F8               # FC_EURO_COMMON::CFcEuro_Common::GetResourceHandle
PWK_OTEAM_GET_RANK = 0x24BEC8                # Param::pwkOteam_GetRank


def bal(off): return _i(0x01, 0, 0x11, off)           # bgezal $zero: off in words from the delay slot
def jalr(rs): return _r(rs, 0, RA, 0x09)


def import_legends_words():
    """(hook words, routine words) for --mod import-legends."""
    base = IMPORT_LEGENDS_AT

    def call(i, target):                                 # bal at routine word i
        return bal((target - (base + 4 * i + 4)) // 4)
    delta = IMPORT_LEGENDS_HELPER - IMPORT_LEGENDS_RETURN
    code = [
        addiu(SP, SP, -0x60), sq(S0, 0x10, SP), sq(S1, 0x20, SP), sq(S2, 0x30, SP),
        sq(S3, 0x40, SP), sd(RA, 0, SP),
        move(S0, A0),                                    # the module
        lui(AT, delta >> 16), ori(AT, AT, delta & 0xFFFF),
        addu(S3, RA, AT),                                # &helper, where the overlay sits
        addiu(V0, ZERO, 0xF), sw(V0, 0x190, S0),         # step 15, as before
        addiu(S1, S0, 0x18),
        move(A0, S1), jal(GET_RESOURCE_HANDLE), addiu(A1, ZERO, 1),
        move(S2, V0),                                    # resource 1
        move(A0, S1), jal(GET_RESOURCE_HANDLE), move(A1, ZERO),
        lw(V1, 0x14, V0), lh(A0, 0x58, V1), lw(T9, 0x5C, V1),
        jalr(T9), addu(A0, V0, A0),
        move(S1, V0),                                    # the editor's text
        lw(V1, 0x14, S2), lh(A0, 0x58, V1), lw(T9, 0x5C, V1),
        jalr(T9), addu(A0, S2, A0),
        move(S2, V0),                                    # the EDIT_PLAYER.TBB tables
        jal(PWK_OTEAM_GET_RANK), addiu(A0, ZERO, 1),
        move(T0, V0),                                    # the club's rank
        lw(A0, 0, S3), addiu(A1, S0, 0x1A4), move(A2, S2),
        None, move(A3, S1),                              # 38: bal setup
        None, lw(A0, 0, S3),                             # 40: bal check
        lw(A0, 0, S3),
        beqz(V0, 5), sw(V0, 0x58, A0),                   # +0x58: legend or not, as the build sets it
        None, lw(A0, 0, S3),                             # 45: bal template
        None, lw(A0, 0, S3),                             # 47: bal club-rank factor
        ld(RA, 0, SP), lq(S0, 0x10, SP), lq(S1, 0x20, SP), lq(S2, 0x30, SP),
        lq(S3, 0x40, SP), jr(RA), addiu(SP, SP, 0x60)]
    for i, target in ((38, IMPORT_LEGENDS_SETUP), (40, IMPORT_LEGENDS_CHECK),
                      (45, IMPORT_LEGENDS_TEMPLATE), (47, IMPORT_LEGENDS_RANK)):
        assert code[i] is None
        code[i] = call(i, target)
    assert code[43] == beqz(V0, 5) and base + 4 * len(code) == IMPORT_LEGENDS_END
    hook = (move(A0, S0), bal((base - (IMPORT_LEGENDS_HOOK + 8)) // 4))
    return hook, tuple(code)


def plan_import_legends(f, img):
    """Jobs for --mod import-legends."""
    import zlib
    if img.port is not None:
        return [], ["note: import-legends: the Japanese release has no Virtua Pro Football "
                    "import, only its own player editor (DOC/PMPLAYER_FORMAT.md)"]
    hook, code = import_legends_words()
    new = struct.pack("<%dI" % len(code), *code)
    held = read_at(f, img, IMPORT_LEGENDS_FILE, IMPORT_LEGENDS_AT, len(new))
    old = held if zlib.crc32(held) == IMPORT_LEGENDS_RETAIL_CRC else b"\xff" * len(new)
    words = [(IMPORT_LEGENDS_FILE, IMPORT_LEGENDS_HOOK,
              struct.pack("<2I", *IMPORT_LEGENDS_HOOK_OLD), struct.pack("<2I", *hook),
              "%s 0x%x (Player Edit step 8: a loaded VPF player goes through the legend check)"
              % (IMPORT_LEGENDS_FILE, IMPORT_LEGENDS_HOOK)),
             (IMPORT_LEGENDS_FILE, IMPORT_LEGENDS_AT, old, new,
              "%s 0x%x (the legend check for a loaded VPF player, in an unused "
              "staff-contract function)" % (IMPORT_LEGENDS_FILE, IMPORT_LEGENDS_AT))]
    return word_jobs(f, img, "import-legends", words)


# --- the press tendency's team cap (DOC/MATCH_PARAMETERS.md#the-tendencies) -------

# The press readers (GAMEPRG.REL 0x9a418, 0x9a4c8) clamp a player's press
# tendency to 0..cap, the cap from byte 0 of the side's record at match
# data +0x9764: 1 caps at 0, 2 at 1, more at 4. In a career match the
# record keeps its constructor's 2 (0x74320; read over PINE), so levels
# 2-4 acted as 1. Each reader picks the cap 1 for a 2 with one movz,
# right after setting 4; a nop there leaves 4.
GAME_FILE = DISC + "DLL/GAMEPRG.REL"
PRESS_READERS = ((0x9a474, bytes.fromhex("0a80a200")),    # movz $s0, $a1, $v0
                 (0x9a52c, bytes.fromhex("0a80e200")))    # movz $s0, $a3, $v0
PRESS_NOP = bytes(4)


def plan_press_tendency(f, img):
    """Jobs for --mod press-tendency."""
    return word_jobs(f, img, "press-tendency",
                     [(GAME_FILE, off, old, PRESS_NOP,
                       "%s 0x%x (press reader: cap 4 kept)" % (GAME_FILE, off))
                      for off, old in PRESS_READERS])


# --- the manager's match policy (DOC/PBDATA_FORMAT.md#the-developers-staff-editors)

# The match changes a side's tactics by period and score (GAMEPRG.REL
# 0xd96e8: three mode tables, for policies 0-1, 2-4 and 5-7) and picks how
# many players the computer takes off (0xf3c18: three tables, for policies
# 0/2/5, 1/3/6 and 4/7). Both read the manager's selection policy
# (PlTeamData +0x4888), but their groups are the match policy's (+0x4889,
# which nothing else reads): 0-1 "act boldly" and "change tactics a lot"
# change tactics earliest and most and 5-7 least ("rarely change" is 7),
# and 0/2/5, "act boldly" and the two "use subs a lot", make the most
# substitutions (their modes sum to 152, 1/3/6 to 125, 4/7 to 78). One
# offset in each load. Neither word is a relocation site.
MATCH_POLICY_TACTICS = 0xD970C      # lbu $s2, 0x4888($v0), the match's team data
MATCH_POLICY_SUBS = 0xF3CB0         # lbu $v1, 0x4888($sp), its copy on the stack
MATCH_POLICY_WORDS = ((MATCH_POLICY_TACTICS, 0x90524888, "tactics by period and score"),
                      (MATCH_POLICY_SUBS, 0x93A34888, "how many the computer takes off"))


def plan_match_policy(f, img):
    """Jobs for --mod match-policy."""
    return word_jobs(f, img, "match-policy",
                     [(GAME_FILE, off, words(old), words(old + 1),
                       "%s 0x%x (%s: the match policy, +0x4889)" % (GAME_FILE, off, why))
                      for off, old, why in MATCH_POLICY_WORDS])


# --- a much stronger club's tactics (DOC/PBDATA_FORMAT.md#the-developers-staff-editors)

# plTeam_SetStyleTeamParam (SLES 0x22ed28) adds a step from 0x534438 to the
# manager's 7 tactics sliders, its column by the strength ratio (own +5 at
# home over the opponent's): up to 0.79 column 0, 0.89 column 1, 1.09
# column 2, 1.19 column 3, and above 1.19 column 0 again, so the clubs
# much stronger than their opponent play as the much weaker ones do and
# column 4 is never used. Every slider's steps run one way from column 0
# to 4 (attacking +2 to -2, possession -1 to +1, ...), and the high end of
# a slider is the bold one (the match adds +2 to attacking, possession and
# both pressing sliders for a side behind late, GAMEPRG.REL 0xd96e8), so a
# weak side plays direct and deep and a strong one patient with a high
# line. The last step's movn $v1, $zero, $v0 (0 when above 1.19, else 3)
# becomes addu $v1, $v1, $v0 (4 when above 1.19).
STYLE_COLUMN = 0x22EF84             # slt $v0, $zero, $v0; move $v1, $fp; movn $v1, $zero, $v0
STYLE_COLUMN_OLD = (0x0002102A, 0x03C0182D, 0x0002180B)


def plan_strong_tactics(f, img):
    """Jobs for --mod strong-tactics."""
    new = STYLE_COLUMN_OLD[:2] + (0x00621821,)          # addu $v1, $v1, $v0
    return word_jobs(f, img, "strong-tactics", [
        sles_word_run(STYLE_COLUMN, STYLE_COLUMN_OLD, new,
                      "plTeam_SetStyleTeamParam: column 4 above a strength ratio of 1.19")])


# --- side 1's through balls (DOC/LMASTER_MOD.md#status) --------------------------

# IntentionFrontPass (GAMEPRG.REL 0xdfc3c) and IntentionKillerPass (0xdd248,
# 0xdd580, 0xdd888) take a candidate kick only if its target y (kick +8,
# world coordinates) lies beyond the defenders' line (match +0x10410, also
# world). For side 1, which attacks -y, they negate the line but not the
# target, though their own checks (0xdf268) negate both: a side 1 passer
# only takes a kick aimed back at his own goal, so in practice none, and
# keeps the default kick. -line < -y is y < line, so each loop's five words
# (beqz side; lwc1 line; neg.s; c.olt.s line, y; nop) become lwc1 line;
# beql side, $zero (side 0 runs the retail compare in its delay slot and
# skips the next); c.olt.s line, y; c.olt.s y, line; nop. Both paths keep
# the retail one instruction between the compare and its bc1tl.
THROUGH_LOOPS = (0xDFC3C, 0xDD248, 0xDD580, 0xDD888)
THROUGH_RUNS = (    # (offset, the side's register, the line's lwc1)
    (0xDFC3C, 5, 0xC5000000),       # FrontPass: side in $a1, line at ($t0)
    (0xDD248, 21, 0xC4E00000),      # KillerPass: side in $s5, line at ($a3)
    (0xDD580, 21, 0xC4C00000),      # KillerPass: line at ($a2)
    (0xDD888, 21, 0xC4C00000),      # KillerPass: line at ($a2)
)
C_OLT_LINE_Y, C_OLT_Y_LINE, NEG_LINE = 0x46020034, 0x46001034, 0x46000007


def plan_through_balls(f, img):
    """Jobs for --mod through-balls."""
    jobs = []
    for off, side, load in THROUGH_RUNS:
        old = (0x10000002 | side << 21, load, NEG_LINE, C_OLT_LINE_Y, 0)    # beqz side, +2
        new = (load, 0x50000002 | side << 21, C_OLT_LINE_Y, C_OLT_Y_LINE, 0)  # beql side, $zero, +2
        jobs.append((GAME_FILE, off, words(*old), words(*new),
                     "%s 0x%x (%s: side 1's through ball measured in its own direction)"
                     % (GAME_FILE, off, "front pass" if off == 0xDFC3C else "killer pass")))
    return word_jobs(f, img, "through-balls", jobs)


# --- the dribble's touchline check (DOC/MATCH_AI.md#editing) ----------------

# The dribble intention's validity (GAMEPRG.REL 0xe38f8) tests its short
# look-ahead (the ball's next position plus the dribble direction times 37
# to 67 units, stored by VU0 at sp+0x30, 0xe3d04) with the on-pitch test
# 0xa6798 at margin $f20 = 0, through a copy at sp+0x10 that nothing else
# reads. A throw-in's receiver takes his first touch toward the touchline,
# 13 units inside it, and the ball rolls out. The test now reads sp+0x30
# itself (0xa6798 reads only x and y) and the freed words load a margin of
# -30, so a dribble whose look-ahead ends within 30 units of a touchline or
# goal line is invalid, along the line too. $f20 stays 0 for 0xe3d74; the
# jal at 0xe3d1c is kept (a relocation site, moved by port_calls), and the
# other four words are no relocation sites. Another margin changes only the
# lui: 0xc1a0 is -20, 0xc220 is -40.
DRIBBLE_TEST = 0xE3D10
DRIBBLE_TEST_OLD = (0x7BA20030, 0x27A40010, 0x4600A306, 0x0C0299E6, 0x7FA20010)
DRIBBLE_TEST_NEW = (
    0x3C01C1F0,     # lui $at, 0xc1f0: -30.0
    0x27A40030,     # addiu $a0, $sp, 0x30: the look-ahead itself
    0x44816000,     # mtc1 $at, $f12: the margin
    0x0C0299E6,     # jal 0xa6798 (kept)
    0)              #  nop (was sq $v0, 0x10($sp))


def plan_dribble_touchline(f, img):
    """Jobs for --mod dribble-touchline."""
    return word_jobs(f, img, "dribble-touchline", [
        (GAME_FILE, DRIBBLE_TEST, words(*DRIBBLE_TEST_OLD), words(*DRIBBLE_TEST_NEW),
         "%s 0x%x (a dribble's look-ahead kept 30 inside the lines)"
         % (GAME_FILE, DRIBBLE_TEST))])


# backward-runs (LMASTER max, in balance; Nexxus's choice, 2026-12-24): a player with the
# ball no longer runs back toward his own goal by choice (DOC/MATCH_AI.md#editing). Two
# faults of the retail game, the same words in both releases:
#   1. The rule that gives a dribble back (directions 4 to 6) score 0 is skipped in the
#      team's situations 2 (play near the opponents' last line) and 3. A dribble chosen
#      there is kept while it stays valid, so it could go on for half the pitch. It is now
#      skipped in 3 alone.
#   2. Past his man, PlayADribble (0xf95c8) looks for a direction with room and tries 0,
#      +1, +2 and +3 steps from a base (its second side is never tried: the inner loop
#      stops after one). With none it kept direction 0, which 0xa5930 turns into world
#      angle 2 pi and 0xa5dd8 doesn't mirror: +y, side 1's own goal, at a run. He now stops
#      (gait 0x17) facing away from the way he meant to go (the play's +0x80), as PlayKeep
#      shields the ball. The inner loop's dead words make the room.
# Branches inside the block only and no jal, so no relocation.
BACK_RULE = 0xE3FE0
BACK_RULE_OLD = (0x2442FFFE, 0x2C420002, 0x5440000B, 0x0200202D)
BACK_RULE_NEW = (
    0x2442FFFD,     # addiu $v0, $v0, -3
    0x2C420001,     # sltiu $v0, $v0, 1: situation 3 alone
    0x5440000B,     # bnel $v0, $zero, 0xe4018 (kept)
    0x0200202D)     #  move $a0, $s0 (kept)
ROOM_SCAN = 0xFA920
ROOM_SCAN_OLD = (
    0x45000003, 0x00000000, 0x0200A82D, 0x46000506, 0x12400003, 0x00000000, 0x5656FFE9,
    0x26310001, 0x56A00006, 0x97A50142, 0x26520001, 0x2A420004, 0x5440FFE3, 0x0000882D)
ROOM_SCAN_NEW = (
    0x4501000A,     # fa920 bc1t 0xfa94c: this direction has room
    0x26520001,     #        addiu $s2, $s2, 1
    0x2A420004,     # fa928 slti $v0, $s2, 4
    0x1440FFF0,     #       bnez $v0, 0xfa8f0: try the next
    0x0260202D,     #        move $a0, $s3 (the base direction)
    0xC6950080,     # fa934 lwc1 $f21, 0x80($s4): none has, so the way he meant to go
    0x3C014049,     #       lui $at, 0x4049 (3.1406, half a turn)
    0x44810000,     #       mtc1 $at, $f0
    0x24020017,     #       addiu $v0, $zero, 0x17: stop and turn
    0x10000014,     #       b 0xfa998 (stores the gait)
    0x4600AD40,     #        add.s $f21, $f21, $f0
    0x0200A82D,     # fa94c move $s5, $s0: the direction with room
    0x46000506,     #       mov.s $f20, $f0
    0x00000000)


def plan_backward_runs(f, img):
    """Jobs for --mod backward-runs."""
    return word_jobs(f, img, "backward-runs", [
        (GAME_FILE, BACK_RULE, words(*BACK_RULE_OLD), words(*BACK_RULE_NEW),
         "%s 0x%x (no dribble back in the attacking third)" % (GAME_FILE, BACK_RULE)),
        (GAME_FILE, ROOM_SCAN, words(*ROOM_SCAN_OLD), words(*ROOM_SCAN_NEW),
         "%s 0x%x (past his man with no room: stop, not run)" % (GAME_FILE, ROOM_SCAN))])


# reach-ball (LMASTER max, in balance; Nexxus's choice, 2026-12-24): a holder told to stop
# or shield goes to a ball that lies out of his reach (DOC/MATCH_AI.md#editing). The order
# "stop and face an angle" (0x113010; PlayRWTB direction 0, PlayKeep, PlayADribble and
# PlayStand) never looks at the ball, and its movement measures the ball straight ahead
# only (0x13cfe8), so with the ball lying beside him he circles, and as he is still the
# holder nobody else may go for it. The order now branches to a method nothing calls
# (0x1287e8), which hands over to the run order (0x113040, gait 0x18) toward the ball when
#   - the ball's state (header +0xfd88) is 1, as after the holder's own touch (kick kinds
#     0x16 and 0x17); a held ball is 3;
#   - he is more than 6.59 from it (his record's +0x40, filled at 0x16524c): 0x13cfe8's
#     limit for a ball at his feet, in every direction;
#   - it moves less than 0.05 an update (0x13cfe8's limit at 50 Hz).
# PlayStand keeps retail's order: a carrier has it only while a restart holds him back
# (0x11af28), and five of the six restarts place the ball in state 1 too, with the taker as
# holder (0x14cfa0-0x14d220), so he would run at the ball. Its call (0x103190) goes to the
# new code's last three words, retail's start of the order; the loader adds the base to the
# target a jal holds, so its relocation serves the new one. The rest is branches. Words 4
# and 9 of the method load the player table and hold relocations, so they stay, and the
# new code is written round them. $a0 and $f12 are the order's arguments.
STOP_ORDER = 0x113010
STOP_ORDER_OLD = (0x27BDFFE0, 0xE7B40010)       # addiu $sp, -0x20; swc1 $f20, 0x10($sp)
RUN_ORDER = 0x113040
STAND_CALL = 0x103190                           # PlayStand's jal 0x113010
REACH_CAVE = 0x1287E8
REACH_TAIL = 33                                 # the word where retail's order starts
REACH_CAVE_OLD = (                              # None: a relocated word, kept
    0x27BDFFF0, 0x24073C80, 0xAFA40000, 0x24060580, None, 0x24080026, 0x97A20002, 0x87A40000,
    0x00021400, None, 0x00021403, 0x00862018, 0x00471018, 0x24420030, 0x00621821, 0x00641821,
    0x80630540, 0x1068000F, 0x24020028, 0x1062000D, 0x2402001A, 0x1062000B, 0x24020013,
    0x10620009, 0x2402002A, 0x10620007, 0x2402002B, 0x10620005, 0x2402002C, 0x10620003,
    0x24020027, 0x14620002, 0x0000102D, 0x24020001, 0x03E00008, 0x27BD0010)


def reach_cave(cave, stop, run):
    """The new words at `cave`, for a build with these addresses (None: kept)."""
    def to(i, op, where):
        return branch_word(op, cave + 4 * i, where)
    tail = cave + 4 * REACH_TAIL
    code = (
        0x8C420004,                         # 0   lw $v0, 4($v0): the player
        0x24080580,                         #     addiu $t0, $zero, 0x580
        0x340AB1F0,                         #     ori $t2, $zero, 0xb1f0
        0,
        None,                               # 4   lui $a1, 0x25
        0x94460000,                         #     lhu $a2, 0($v0): his index
        0x94470002,                         #     lhu $a3, 2($v0): his side
        0x00C83018,                         #     mult $a2, $a2, $t0
        0x24083C80,                         #     addiu $t0, $zero, 0x3c80
        None,                               # 9   lw $v1, -0x6fa8($a1): the player table
        0x00E83818,                         #     mult $a3, $a3, $t0
        0x00C33021,                         #     addu $a2, $a2, $v1
        0x006A5021,                         #     addu $t2, $v1, $t2: the ball
        0x8D4B4B98,                         #     lw $t3, 0x4b98($t2): its state
        0x24080001,                         #     addiu $t0, $zero, 1
        to(15, 0x15680000, tail),           # 15  bne $t3, $t0: not after his own touch
        0x00C73021,                         #      addu $a2, $a2, $a3: his record, less 0x30
        0xC4C00070,                         #     lwc1 $f0, 0x70($a2): his distance
        0x3C0140D3,                         #     lui $at, 0x40d3 (6.59)
        0x44810800,                         #     mtc1 $at, $f1
        0xC5420010,                         #     lwc1 $f2, 0x10($t2): the ball's speed
        0x46000834,                         #     c.lt.s $f1, $f0
        0xC5430014,                         #     lwc1 $f3, 0x14($t2)
        to(23, 0x45000000, tail),           # 23  bc1f: within reach
        0x46021082,                         #      mul.s $f2, $f2, $f2
        0x460318C2,                         #     mul.s $f3, $f3, $f3
        0x3C013B24,                         #     lui $at, 0x3b24 (0.05 squared)
        0x44810800,                         #     mtc1 $at, $f1
        0x46031080,                         #     add.s $f2, $f2, $f3
        0x46011034,                         #     c.lt.s $f2, $f1
        0x24050018,                         #     addiu $a1, $zero, 0x18: the dribbling gait
        to(31, 0x45030000, run),            # 31  bc1tl: the run order
        0xC4CC0078,                         #      lwc1 $f12, 0x78($a2): toward the ball
        STOP_ORDER_OLD[0],                  # 33  the tail: retail's own first words,
        to(34, 0x10000000, stop + 8),       #     then the rest of the order
        STOP_ORDER_OLD[1])
    assert len(code) == len(REACH_CAVE_OLD)
    return code


def plan_reach_ball(f, img):
    """Jobs for --mod reach-ball."""
    stop, run, cave = STOP_ORDER, RUN_ORDER, REACH_CAVE
    if img.port is not None:
        img.port.map(GAME_FILE, STAND_CALL, 0x10)
        stop, run, cave = (img.port.map(GAME_FILE, a, n)[1]
                           for a, n in ((stop, 0x30), (run, 0x30), (cave, 0x90)))
    new = reach_cave(cave, stop, run)
    jobs = [(GAME_FILE, STOP_ORDER, words(*STOP_ORDER_OLD),
             words(branch_word(0x10000000, stop, cave), 0x8C820000),    # lw $v0, 0($a0)
             "%s 0x%x (the stop order: to the new code)" % (GAME_FILE, STOP_ORDER)),
            (GAME_FILE, STAND_CALL, words(jal(stop)), words(jal(cave + 4 * REACH_TAIL)),
             "%s 0x%x (a restart's taker keeps the retail order)" % (GAME_FILE, STAND_CALL))]
    for a, b in ((0, 4), (5, 9), (10, 36)):     # round the two relocated words
        jobs.append((GAME_FILE, REACH_CAVE + 4 * a, words(*REACH_CAVE_OLD[a:b]),
                     words(*new[a:b]), "%s 0x%x (a still ball out of reach: go to it)"
                     % (GAME_FILE, REACH_CAVE + 4 * a)))
    return word_jobs(f, img, "reach-ball", jobs)


# marker-recover (LMASTER max, in balance; Nexxus's choice, 2026-12-24): a marker who has
# lost his man finds him again (DOC/MATCH_AI.md#how-a-marker-loses-his-man). Retail sets
# bit 34 of role +0x10 and a countdown at +0x40; 0x120298 then says whether he may find him,
# which 0x1200f8 asks only while the man is in front of him. It wants the countdown over and
# the man on the ball (or its receiver); it now wants the countdown over. Its third word
# loads half of an address and holds a relocation, so it stays and does nothing.
MARK_FOUND = 0x120298
MARK_FOUND_OLD = (0x8C820040, 0x18400003)       # lw $v0, 0x40($a0); blez $v0
MARK_FOUND_NEW = (0x8C830040, 0)                # lw $v1, 0x40($a0); nop
MARK_FOUND_END = (0x03E00008, 0x0000102D)       # words 3 and 4: jr $ra; move $v0, $zero
MARK_FOUND_YES = (0x03E00008, 0x28620001)       #                jr $ra; slti $v0, $v1, 1
# The marks are dealt out again and again, and a player who is a marker already keeps his
# role object (0xb314c), with only the man and bit 33 written: a new man inherits the lost
# bit and the place where the old one was last seen. The same 16 words now clear bit 34 too
# when the man changes. They work on the upper half of the 64-bit value, where bits 33 and
# 34 are 1 and 2. $s0 is the role, $s6 the man, $s5 the word at +0x10, $s4 the new bit 33;
# $a0 and $v1 leave as retail's, four times the two players' numbers.
MARK_DEAL = 0xB318C
MARK_DEAL_OLD = (
    0xAE150010, 0x32850001, 0x3C06BFFF, 0x34C6FFFF, 0x000630F8, 0x34C60007, 0x0005287C, 0xDE020010,
    0x00162400, 0x00131C00, 0x00042383, 0x00461024, 0x00031B83, 0x00451025, 0xAE16000C, 0xFE020010)
MARK_DEAL_NEW = (
    0xAE150010,                                 # sw $s5, 0x10($s0)
    0x8E03000C,                                 # lw $v1, 0xc($s0): the old man
    0x8E020014,                                 # lw $v0, 0x14($s0): bits 32-63
    0xAE16000C,                                 # sw $s6, 0xc($s0): the new man
    0x10760002,                                 # beq $v1, $s6: the same man
    0x2406FFFD,                                 #  addiu $a2, $zero, -3: all but bit 33
    0x2406FFF9,                                 # addiu $a2, $zero, -7: all but 33 and 34
    0x00461024,                                 # and $v0, $v0, $a2
    0x32850001,                                 # andi $a1, $s4, 1
    0x00052840,                                 # sll $a1, $a1, 1
    0x00451025,                                 # or $v0, $v0, $a1
    0xAE020014,                                 # sw $v0, 0x14($s0)
    0x00162400,                                 # sll $a0, $s6, 0x10
    0x00131C00,                                 # sll $v1, $s3, 0x10
    0x00042383,                                 # sra $a0, $a0, 0xe
    0x00031B83)                                 # sra $v1, $v1, 0xe


def plan_marker_recover(f, img):
    """Jobs for --mod marker-recover."""
    return word_jobs(f, img, "marker-recover", [
        (GAME_FILE, MARK_FOUND, words(*MARK_FOUND_OLD), words(*MARK_FOUND_NEW),
         "%s 0x%x (a lost man is found once the countdown is over)" % (GAME_FILE, MARK_FOUND)),
        (GAME_FILE, MARK_FOUND + 12, words(*MARK_FOUND_END), words(*MARK_FOUND_YES),
         "%s 0x%x (with or without the ball)" % (GAME_FILE, MARK_FOUND + 12)),
        (GAME_FILE, MARK_DEAL, words(*MARK_DEAL_OLD), words(*MARK_DEAL_NEW),
         "%s 0x%x (a marker given a new man has not lost him)" % (GAME_FILE, MARK_DEAL))])


# helper-steps-up (LMASTER max, in balance; Nexxus's choice, 2026-12-24): when the defender
# who closes down the ball carrier is beaten, 0xb0430 picks the next one by cost (0xb0be0)
# but passes over every RoleMarkAssist (0x23), so a helper beside the carrier stands by
# (DOC/MATCH_AI.md#who-closes-down-the-ball-carrier). The branch that skips him goes; its
# delay slot ran either way. 0xaa0f0 takes his helper role off him as it does any other.
HELPER_TEST = 0xB065C
HELPER_TEST_OLD = (0x80620004, 0x38420023, 0x1040008A, 0x8FA300C4)
#                 lb $v0, 4($v1): his role; xori 0x23; beqz: the next player; lw (delay slot)


def plan_helper_steps_up(f, img):
    """Jobs for --mod helper-steps-up."""
    a, b, _, d = HELPER_TEST_OLD
    return word_jobs(f, img, "helper-steps-up", [
        (GAME_FILE, HELPER_TEST, words(*HELPER_TEST_OLD), words(a, b, 0, d),
         "%s 0x%x (a helper can take over the ball carrier)" % (GAME_FILE, HELPER_TEST + 8))])


# onside-runs (LMASTER max, in balance; Nexxus's choice, 2026-12-24): a forward holding the
# offside line is sent to where a line from a start point to his run's spot crosses it. When
# he is already offside the start is 5 units behind the line, but the sum that follows still
# uses the 10 of the other case, so he is sent about half a metre offside
# (DOC/MATCH_AI.md#how-a-runner-holds-the-offside-line). The start just worked out now goes in
# the register the sum reads: $f2 in RoleFreeRunCommon (0x11a3c0), $f22 in RoleSASupport's
# copy (0x118f78). Neither is read again before it is set.
LINE_RUN = 0x11A774
LINE_RUN_OLD = (0x12A00002, 0x4600A001, 0x46000007, 0x10000004, 0xE4600004)
#              beqz $s5 (side 0); sub.s $f0, $f20, $f0; neg.s $f0, $f0; b; swc1 $f0, 4($v1)
LINE_RUN_NEW = (0x12A00002, 0x4600A081, 0x46001087, 0x10000004, 0xE4620004)
LINE_WING = 0x119508
LINE_WING_OLD = (0x4600B801, 0x12600002, 0x7E420000, 0x46000007, 0x1000012E, 0xE6400004)
#               sub.s $f0, $f23, $f0; beqz $s3 (side 0); sq; neg.s $f0, $f0; b; swc1 $f0, 4($s2)
LINE_WING_NEW = (0x4600BD81, 0x12600002, 0x7E420000, 0x4600B587, 0x1000012E, 0xE6560004)


def plan_onside_runs(f, img):
    """Jobs for --mod onside-runs."""
    return word_jobs(f, img, "onside-runs", [
        (GAME_FILE, LINE_RUN, words(*LINE_RUN_OLD), words(*LINE_RUN_NEW),
         "%s 0x%x (a free runner waits on the offside line)" % (GAME_FILE, LINE_RUN)),
        (GAME_FILE, LINE_WING, words(*LINE_WING_OLD), words(*LINE_WING_NEW),
         "%s 0x%x (so does a side attack's supporter)" % (GAME_FILE, LINE_WING))])


# chase-nearest (a candidate): while a pass is in flight, the duty function
# 0xb42f0 gives "go for the ball" (duty 2) to the pass's named receiver
# (the player table's header +0x14, taken at 0xb4390-0xb444c) and never
# compares him with his team-mates (0xb4e84), though each side's players
# are kept sorted by reach time (the list at MatchManager +0x10474 + side *
# 0x2c, read by 0x422f0; the times at a player record's +0x26c, read by
# 0x41d68). So a pass that runs past its receiver, or stops on the far
# side, is chased by him across the pitch (DOC/MATCH_AI.md#who-goes-for-a-
# pass-in-flight). The new code runs where the receiver is on this side:
# the branch at 0xb4454 (b 0xb4550, its delay slot kept) goes to an
# unreferenced method, 0xa5f68 (a pitch-bounds test nothing calls), which
# makes the side's fastest player the collector ($s5) when he is an
# outfield player (index 1-10), not the receiver, and reaches the ball
# more than CHASE_MARGIN seconds sooner; the keeper and short passes keep
# the game's choice. $v0 holds the side there (0xb443c); $s4 is the
# MatchManager. Branches only, so no relocation; the Japanese overlay
# moves the code, so the branches are encoded per build.
CHASE_BRANCH = 0xB4454
CHASE_BACK = 0xB4550
CHASE_CAVE = 0xA5F68
CHASE_LIST = 0x422F0             # the sorted list's reader: its +0x10474 must match
CHASE_REACH = 0x41D68            # the reach time's reader: record +0x30, +0x26c
CHASE_BRANCH_OLD = 0x1000003E    # b 0xb4550
CHASE_MARGIN = 0x3E99999A        # 0.3 (seconds of reach time)
CHASE_CAVE_OLD = (
    0x3C0143A4, 0x3421547B, 0x44810000, 0xC4810000, 0x46000836, 0x00000000, 0x4501001A,
    0x0000102D, 0x3C01C3A4, 0x3421547B, 0x44810000, 0x00000000, 0x46010036, 0x00000000,
    0x45030013, 0x24020001, 0xC4810004, 0x3C014403, 0x3421F3D7, 0x44810000, 0x00000000,
    0x46000836, 0x00000000, 0x4503000A, 0x24020001, 0x3C01C403, 0x3421F3D7, 0x44810000,
    0x00000000, 0x46010036, 0x00000000, 0x45000002, 0x00000000, 0x24020001)


def chase_cave(cave, back):
    """The new words at `cave`, for a build with these addresses."""
    def to_back(i, op):
        return branch_word(op, cave + 4 * i, back)
    lwc1 = lambda ft, off, rs: 0xC4000000 | rs << 21 | ft << 16 | off & 0xFFFF
    code = [
        addiu(T0, ZERO, 0x2C),              # 0   the side's sorted list
        mult3(T0, V0, T0),
        addu(T0, T0, 20),                   #     + $s4, the MatchManager
        lui(T1, 1),
        addu(T0, T0, T1),
        lw(T2, 0x474, T0),                  # 5   the fastest player's word
        None,                               # 6   beq t2, s5, back: he is the receiver
        andi(T3, T2, 0xFFFF),               #     his index
        addiu(T4, T3, -1),
        sltiu(T4, T4, 10),                  #     an outfield player (1-10)?
        None,                               # 10  beqz t4, back
        andi(T7, 21, 0xFFFF),               #     the receiver's index
        sltiu(T4, T7, 11),
        None,                               # 13  beqz t4, back: not a player
        addiu(T5, ZERO, 0x3C80),
        mult3(T5, V0, T5),                  # 15  the side's records
        addu(T5, T5, 20),
        addiu(T6, ZERO, 0x580),
        mult3(T3, T3, T6),
        addu(T3, T3, T5),
        lwc1(0, 0x29C, T3),                 # 20  f0: his reach time (+0x30 +0x26c)
        mult3(T7, T7, T6),
        addu(T7, T7, T5),
        lwc1(1, 0x29C, T7),                 #     f1: the receiver's
        lui(T9, CHASE_MARGIN >> 16),
        ori(T9, T9, CHASE_MARGIN & 0xFFFF), # 25
        0x44800000 | T9 << 16 | 2 << 11,    #     mtc1 t9, f2
        0x46000000 | 2 << 16 | 0 << 11 | 0 << 6,   # add.s f0, f0, f2
        0x46000000 | 1 << 16 | 0 << 11 | 0x3C,     # c.lt.s f0, f1: sooner by the margin?
        NOP,
        None,                               # 30  bc1f back
        NOP,
        None,                               #     b back
        move(21, T2),                       #     $s5 = the fastest player
    ]
    code[6] = to_back(6, 0x10000000 | T2 << 21 | 21 << 16)     # beq t2, s5
    code[10] = to_back(10, 0x10000000 | T4 << 21)              # beqz t4
    code[13] = to_back(13, 0x10000000 | T4 << 21)              # beqz t4
    code[30] = to_back(30, 0x45000000)                         # bc1f
    code[32] = to_back(32, 0x10000000)                         # b
    assert len(code) == len(CHASE_CAVE_OLD)
    return tuple(code)


def plan_chase_nearest(f, img):
    """Jobs for --mod chase-nearest."""
    branch, back, cave = CHASE_BRANCH, CHASE_BACK, CHASE_CAVE
    if img.port is not None:
        # where this build has them, as offsets into its GAMEPRG.REL; the two
        # readers must be there too, byte for byte, so the offsets the new
        # code uses hold on this build
        branch, back, cave = (img.port.map(GAME_FILE, a, 0x10)[1]
                              for a in (branch, back, cave))
        img.port.map(GAME_FILE, CHASE_LIST, 0x28)
        img.port.map(GAME_FILE, CHASE_REACH, 0x40)
    return word_jobs(f, img, "chase-nearest", [
        (GAME_FILE, CHASE_BRANCH, words(CHASE_BRANCH_OLD),
         words(branch_word(0x10000000, branch, cave)),
         "%s 0x%x (who goes for a pass in flight: to the new code)" % (GAME_FILE, CHASE_BRANCH)),
        (GAME_FILE, CHASE_CAVE, words(*CHASE_CAVE_OLD), words(*chase_cave(cave, back)),
         "%s 0x%x (the fastest team-mate goes for it)" % (GAME_FILE, CHASE_CAVE))])


# --- the combination records (DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations)

# 0x14c3f0 fills a team style's 33 combination slots (sets 0-2 at style +0x78,
# +0xa4, +0xd0, 11 words each). Slots 8-10 are attack patterns: for a computer
# club (GetOperator 0) a loop draws a pattern p from five bytes, asks 0x14c268
# whether set 2 holds it, and stores record 0x24a5e8[p - 1] = 16p + 44 in all
# three sets until it has three. The check was passed p + 60, which never equals
# a stored 16p + 44 (only 76, pattern 2's record, is a false hit for p 16), so a
# club could hold one pattern two or three times, and five empty bytes would
# never end the loop.
#
# pattern-repeats rewrites 0x14c268 (its only caller is 0x14c718) to compare
# patterns, (record - 44) >> 4, over set 2, and to report p > 30 as held. The
# loop passes p itself (0x14c71c, with move a0, s6 moved there from 0x14c70c)
# and counts in s1 1 per draw and 64 per stored pattern, stopping at 192: three
# stored, or the draws ran out (a club with fewer than three patterns).
PATTERN_CHECK = 0x14C268
PATTERN_LOOP = (0x14C70C, 0x14C71C, 0x14C724, 0x14C728, 0x14C72C, 0x14C730, 0x14C780)
PATTERN_CHECK_OLD = (0x2402002C, 0x24840078, 0x00A22818, 0x0000182D, 0x00A42821, 0,
                     0x8CA20000, 0x14460003, 0x24630001, 0x03E00008, 0x24020001,
                     0x2862000B, 0x1440FFF9, 0x24A50004, 0x03E00008, 0x0000102D)
PATTERN_CHECK_NEW = (
    0x2CC2001F,     # sltiu v0, a2, 31: p <= 30?
    0x1040000B,     # beqz v0, held (0x14c29c)
    0x248500D0,     #  addiu a1, a0, 0xd0: set 2's first slot
    0x248900FC,     # addiu t1, a0, 0xfc: past its 11th
    0x8CA20000,     # loop: lw v0, (a1)
    0x2442FFD4,     # addiu v0, v0, -44
    0x00021103,     # sra v0, v0, 4: the pattern (-1 and basic records give 0 or less)
    0x10460005,     # beq v0, a2, held
    0x24A50004,     #  addiu a1, a1, 4
    0x14A9FFFA,     # bne a1, t1, loop
    0,              #  nop
    0x03E00008,     # jr ra
    0x0000102D,     #  move v0, zero: a new pattern
    0x03E00008,     # held: jr ra
    0x24020001,     #  addiu v0, zero, 1
    0)
REPEAT_WORDS = (    # (offset, old, new) in the computer club's loop
    (0x14C70C, 0x02C0202D, 0x26310001),     # beqz's delay: move a0, s6 -> addiu s1, s1, 1
    (0x14C71C, 0x24C6003C, 0x02C0202D),     # jal's delay: addiu a2, a2, 60 -> move a0, s6
    (0x14C724, 0x2A220003, 0x2A2200C0),     # slti v0, s1, 3 -> 192
    (0x14C72C, 0x26310001, 0x2631003F),     # a store adds 63 more
    (0x14C780, 0x2A220003, 0x2A2200C0),     # slti v0, s1, 3 -> 192
)

# pattern-variants (a candidate) stores each drawn pattern's base record or
# its alternative, 16p + 45, which retail never loads: variants 2-15 are
# byte-identical copies of variant 1 in COMBINATION2.CBB (and 382's script is
# broken), so 0 and 1 reach every distinct record. The choice is bit 0 of v1,
# which fcEuroRand_Get0toI (0x14c6f8) leaves as the generator's new state >> 16
# and nothing writes before 0x14c728: no new draw. Patterns 17-19 keep the base
# (their alternatives name a third participant the script orders as the
# fourth). The three stores' repeated loads of 0x24a5e8 fold into one computed
# record. 0x14ccd8, which names a running pattern (from 0xafe0), maps records
# 60-539 to (record - 44) >> 4 instead of searching 0x24a5e8, so an
# alternative gets its pattern's name. Your own club's branch (GetOperator
# set, 0x14c5bc) is unchanged.
VARIANT_PICK = (0x14C728, 0x92020000, 0x30680001)     # lbu v0, (s0) -> andi t0, v1, 1
VARIANT_STORE_OLD = (      # 0x14c730-0x14c77c: the record loaded and stored per set
    0x2442FFFF, 0x00021080, 0x00551021, 0x8C430000, 0xAE430000, 0x26520004, 0x92020000,
    0x2442FFFF, 0x00021080, 0x00551021, 0x8C430000, 0xAE630000, 0x26730004, 0x92020000,
    0x2442FFFF, 0x00021080, 0x00551021, 0x8C430000, 0xAE830000, 0x26940004)
VARIANT_STORE_NEW = (
    0x24C2FFEF,     # addiu v0, a2, -17
    0x2C420003,     # sltiu v0, v0, 3: p 17-19?
    0x0002400B,     # movn t0, zero, v0: then the base record
    0x00061100,     # sll v0, a2, 4
    0x2442002C,     # addiu v0, v0, 44: 16p + 44
    0x00481821,     # addu v1, v0, t0
    0xAE430000,     # sw v1, (s2): set 0
    0xAE630000,     # sw v1, (s3): set 1
    0xAE830000,     # sw v1, (s4): set 2
    0x26520004, 0x26730004, 0x26940004) + (0,) * 8
PATTERN_NAME = (0x14CCDC, 0x14CCE4)
NAME_OLD = (0x10400005,)                # beqz v0, the search
NAME_NEW = (0x1440000F,)                # bnez v0, return 0: below 60
NAME_TAIL_OLD = (0x03E00008, 0x0000102D, 0x03E00008, 0x24620001, 0x0000182D)
NAME_TAIL_NEW = (
    0x2C82021C,     # sltiu v0, a0, 540
    0x1040000C,     # beqz v0, return 0 (0x14cd1c)
    0x2482FFD4,     #  addiu v0, a0, -44
    0x03E00008,     # jr ra
    0x00021103)     #  sra v0, v0, 4: the pattern

# basic-combinations adds basic records that are in no set to the set of
# their number range. Of the 22 that can start (all but 0, 1 and 18, whose
# block A kind 1 never triggers), 2, 5, 10, 13 and 17 call an empty Combi3
# preset (0x249370; Combi3 returns -1 at 0xc3ed4), 24-26 use preset 6, which
# gives up when its line doesn't fit, 27 and 34 pass to the far wing, and 35
# sent its pass to a runner too far away (Nexxus's state, 2026-12-05). 42-45,
# 48, 50, 51 and 57 play from repaired scripts (COMBI_REPAIRS). A table with
# records added becomes a byte table in its own 0x30 bytes, its copy loop reads
# bytes (lbu, the sll gone), and its shuffle takes that many indices: 0x14c2a8
# writes them at the caller's sp, inside its 0xb0 frame, and never reads its a1.
# The loops still take 8 of each.
BASIC_COUNTS = (0x14C468, 0x14C4F4, 0x14C564)
BASIC_LOADS = (0x14C4A8, 0x14C51C, 0x14C58C)
BASIC_TABLES = (0x28C7F0, 0x28C820, 0x28C850)
BASIC_SETS = (
    (3, 4, 6, 7, 8, 9, 12, 12, 14, 15, 16, 19),
    (22, 23, 28, 29, 30, 31, 32, 33, 36, 37, 38, 39),
    (40, 41, 46, 47, 49, 52, 53, 54, 55, 56, 58, 59),
)
BASIC_ADDED = ((11,), (20, 21), (42, 43, 44, 45, 48, 50, 51, 57))
BASIC_LOADS_OLD = ((0x00021080, 0x00471021, 0x8C430000),     # sll; addu; lw v1, (v0)
                   (0x00031880, 0x00661821, 0x8C620000),     # sll; addu; lw v0, (v1)
                   (0x00031880, 0x00661821, 0x8C620000))

# The eight records' own scripts loop on Combi14, which always answers 1, where
# every script the game loads calls Combi11: it sends the receiver to the ball
# and waits until he has it. Without it he is told to pass before the ball
# comes and may keep his last run, back toward his own goal (Nexxus's report,
# 2026-12-24, fits this; their taking out that day lasted until these repairs,
# Nexxus's idea). Each keeps its record's players, zones and idea, and borrows
# the rest from a script the game loads. Combi0 always runs to area 0, the last
# area made without `mN =` (DOC/BPB_FORMAT.md#the-repaired-combinations).
COMBI_FILE = "GAME/COMBINATION2.CSB"
CENTRE_LAY_OFF = """
    Combi2 4
    Frame 0
    Frame 1
    Combi0 1
    Combi0 2
    Combi4 0 2
    Combi11 1
    End"""
DECOY_RUN = """
    m3 = Combi2 %d
    Frame 0
    Frame 1
    m2 = Combi16 1
    Combi1 1 m3
    Combi5 0 m2 2
    Combi11 2
    End"""
# As record 30 does on the wing: feet to 1, who plays 2 in behind.
CENTRE_THROUGH_BALL = """
    m2 = Combi2 4
    Combi2 5
    Frame 0
    Frame 1
    Combi0 2
    Combi1 1 m2
    Combi5 0 m2 2
    Combi11 1
    Combi4 1 2
    Combi11 2
    End"""
COMBI_REPAIRS = {
    42: CENTRE_LAY_OFF, 43: CENTRE_LAY_OFF,
    44: DECOY_RUN % 2, 45: DECOY_RUN % 0,
    # A one-two, then a ball to either wing: its own runs went to area 0, the
    # first gap, and half the time nobody got the last pass. The end is 49's.
    48: """
    Combi2 4
    Frame 0
    Frame 1
    Combi0 1
    Combi4 0 1
    Combi11 1
    Combi6 1 0 1
    Combi11 0
    m2 = Combi2 2
    Combi1 2 m2
    m3 = Combi2 0
    Combi1 3 m3
    m1 = Combi25 50
    JumpIfZero m1 0
    Combi5 0 m2 2
    Combi11 2
    JumpIfZero 0 1
    Label 0
    Combi5 0 m3 2
    Combi11 3
    JumpIfZero 0 1
    Label 1
    End""",
    50: CENTRE_THROUGH_BALL, 51: CENTRE_THROUGH_BALL,
    # 2's run went to area 0 before anything was in it.
    57: """
    m2 = Combi2 4
    Combi3 3
    Frame 0
    Frame 1
    Combi0 1
    Combi1 2 m2
    Combi4 0 1
    Combi3 2
    Combi0 0
    Combi11 1
    Combi5 1 m2 1
    Combi3 4
    Combi0 1
    Combi11 2
    End""",
}


def repair_combinations(data):
    """COMBINATION2.CSB with the eight repaired scripts, or None when it has them."""
    import sqb
    return sqb.replace_csb_scripts(data, {n: sqb.combi_script(s)
                                          for n, s in COMBI_REPAIRS.items()})


# more-patterns (balance): attack patterns are tried twice as often. Retail tries them
# on each 60th call (Nexxus's match, 2026-12-20: about one pattern a club a match); now
# on each 30th. The switch also let a pattern start one row behind its zones until
# 2026-12-24, which upset the real combinations in play (Nexxus's report), so the zones
# are the game's own.
patterns_forced = False               # set by main when --mod force-patterns is chosen
TRY_PERIOD = 0xC10C0
MORE_PATTERN_PERIOD = 0x2403001E      # addiu v1, zero, 30


def plan_more_patterns(f, img, adopted=()):
    """Jobs for --mod more-patterns: the try's period."""
    if patterns_forced:      # every plan sees the original file, so the two would clash
        return [], ["note: more-patterns leaves the try period to force-patterns"]
    return word_jobs(f, img, "more-patterns", [
        (GAME_FILE, TRY_PERIOD, words(0x2403003C), words(MORE_PATTERN_PERIOD),
         "%s 0x%x (the pattern try's period: 60 calls -> 30)" % (GAME_FILE, TRY_PERIOD))])


# long-matches (balance; Ohayoghurt's idea, Nexxus's choice of 3-minute halves and of
# two attacks in each long window, 2026-12-22; DOC/MATCH_PARAMETERS.md#match-length).
# A 3D match lasts the real minutes in the byte G+0x976c, which the setup at
# GAMEPRG.REL 0x2948 sets to 4 (`addiu v1, zero, 4`, stored at 0x2950); the clock
# (0x1665d4) runs at 90 / minutes, and the engine's own table at 0x2902c8 is keyed by 4,
# 6, 8, 10, 15 and 20, so 6 is a length it was built for. A simulated match
# (SIMPRG.REL 0x1723c0) plays one attack a step, each step's minutes and period read by
# 0x173ef0, which returns record min(step, 13) of the table at 0x2464d0: steps 0-8 are
# normal time (9 attacks), 9-13 extra time. The getter now calls LONG_STEP_CAVE first,
# which turns the step into a record through a 19-step map, so the five long windows of
# normal time (5-15, 15-30, 30-45, 50-65, 65-80) each come twice: 14 attacks, extra time
# as it was. Its two lui words keep their relocations; the record's +1 flag still ends
# normal time (new step 13) and the match (new step 18). Substitutions are tried each
# step, so a simulated match has more tries at its limit of them.
MATCH_MINUTES = 0x2948
MATCH_MINUTES_OLD, MATCH_MINUTES_NEW = 0x24030004, 0x24030006   # addiu v1, zero, 4 -> 6
SIM_STEP_GET = 0x173EF0
SIM_STEP_GET_OLD = (0x2C82000E, 0x50400006)     # sltiu v0, a0, 14; beql v0, zero, 0x173f10
SIM_STEP_GET_RESTORE = 0x173F00
SIM_STEP_GET_RESTORE_OLD = 0x000418C0           # sll v1, a0, 3
LONG_STEP_CAVE = 0xE0000 + 0xF3B0               # CAVE + 0xf3b0, past LEGEND_FOLD's table
LONG_STEP_MAP = 0xE0000 + 0xF3D0                # CAVE + 0xf3d0, before Team Stats' TS_OPEN
LONG_STEP_RECORDS = (0, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 6, 7, 8, 9, 10, 11, 12, 13)
LONG_STEP_LAST = 13                             # the getter's record for any later step


def long_step_map():
    """The byte map at LONG_STEP_MAP: each step's record times 8, padded to words."""
    out = bytes(8 * r for r in LONG_STEP_RECORDS)
    return out + bytes(-len(out) % 4)


def long_step_words():
    """The routine at LONG_STEP_CAVE: $v1 = 8 * the record of step $a0. It keeps $a0,
    $v0 (the getter's lui, in the jal's delay slot) and $t9 (the getter's $ra)."""
    hi = (LONG_STEP_MAP + 0x8000) >> 16
    lo = LONG_STEP_MAP - (hi << 16)
    out = _asm(LONG_STEP_CAVE, [
        sltiu(T0, A0, len(LONG_STEP_RECORDS)),
        ("beqz", T0, "done"),
        addiu(V1, ZERO, 8 * LONG_STEP_LAST),       #  a later step: the last record
        lui(T0, hi), addu(T0, T0, A0), lbu(V1, lo, T0),
        ("label", "done"),
        jr(RA), NOP])
    if 4 * len(out) > LONG_STEP_MAP - LONG_STEP_CAVE:
        raise ValueError("long-matches' code outgrows its space")
    return out


assert LONG_STEP_MAP + len(long_step_map()) <= 0xE0000 + 0xF400   # Team Stats' TS_OPEN follows


def plan_long_matches(f, img, adopted=()):
    """Jobs for --mod long-matches: 6-minute 3D matches, and the simulator's map of
    steps to records in the code segment, called from its step getter."""
    regions = [(LONG_STEP_CAVE, words(*long_step_words()), "the simulator's step map code"),
               (LONG_STEP_MAP, long_step_map(), "the simulator's step map")]
    return word_jobs(f, img, "long-matches", list(code_segment_words(f, img)) +
                     _region_jobs(f, img, regions) + [
        (GAME_FILE, MATCH_MINUTES, words(MATCH_MINUTES_OLD), words(MATCH_MINUTES_NEW),
         "%s 0x%x (a 3D match's real minutes: 4 -> 6)" % (GAME_FILE, MATCH_MINUTES)),
        simprg_word(SIM_STEP_GET, SIM_STEP_GET_OLD[0], move(T9, RA), "the step getter keeps $ra"),
        simprg_word(SIM_STEP_GET + 4, SIM_STEP_GET_OLD[1], jal(LONG_STEP_CAVE),
                    "the step getter: the step's record from the map"),
        simprg_word(SIM_STEP_GET_RESTORE, SIM_STEP_GET_RESTORE_OLD, move(RA, T9),
                    "the step getter's $ra back (the map gave $v1)")])


# goal-limit (match-fixes; Nexxus's choice, 2026-12-24; DOC/RAM_MATCH.md#the-nine-goal-limit):
# a side can score more than nine. The official result is counted after the match from
# PlGiTask's goal log, not taken from the live score, and the log holds 9 goals a side
# (ResetGameIf 0x2124f8; add 0x214140 then rewrites the last one), so a 10-9 win was
# recorded as a 9-9 draw. The log's buffers move to the end of the PlGiTask buffer, which
# grows by GOAL_CAP goals a side: a simulated match has at most 19 attacks with
# long-matches, and a 3D match lasts 6 real minutes. CnvResult (0x210b50) copies the log
# into a pack of 18 rows for both sides, which stopped the count too, and with 18 goals
# ran into the pack's injuries. Its loop now counts every goal and keeps the first
# GOAL_ROWS rows: while the pack is full each further goal is written to row 18, which the
# list's end mark then takes. $a3 (the rows so far) and $t0 (room for one more) live
# through the loop's two calls, 0x210298 and findNext, which use neither.
GOAL_CAP, GOAL_ROWS = 32, 17
GOAL_RECORD = 12
GOAL_BUFFER = 0x2101F0              # the getter of a side's goal buffer: its stride
GOAL_BUFFER_AT = 0x210204           # and the buffers' place, low half (0x30000 above)
GOAL_SIZE = 0x210068                # need_bufer_size's low half
GOAL_LOG_CAP = 0x2124F8             # ResetGameIf: the log's capacity
GOAL_LOOP_TOP = 0x210C64            # CnvResult's goal loop: three words around a call
GOAL_LOOP_END = 0x210CC0            # and its last seven
# (the PlGiTask buffer's size, the goal buffers' place), low halves
GOAL_PLACES, GOAL_PLACES_JP = (0x2668, 0x23A0), (0x265C, 0x2394)


def goal_limit_words(japanese=False):
    """[(address, old words, new words, what)] of the switch, at PAL addresses."""
    size, at = GOAL_PLACES_JP if japanese else GOAL_PLACES
    call, back = 0x0C0840A6, 0x1600FFE2     # jal 0x210298; bnez $s0, the loop's top
    return [
        (GOAL_SIZE, (ori(V0, V0, size),), (ori(V0, V0, size + 2 * GOAL_CAP * GOAL_RECORD),),
         "the match buffer: room for %d goals a side" % GOAL_CAP),
        (GOAL_BUFFER, (addiu(V0, ZERO, 9 * GOAL_RECORD),), (addiu(V0, ZERO, GOAL_CAP * GOAL_RECORD),),
         "a side's goal buffer: 9 goals -> %d" % GOAL_CAP),
        (GOAL_BUFFER_AT, (ori(V1, V1, at),), (ori(V1, V1, size),),
         "the goal buffers: at the end of the match buffer"),
        (GOAL_LOG_CAP, (addiu(A3, ZERO, 9),), (addiu(A3, ZERO, GOAL_CAP),),
         "the goal log's capacity: 9 -> %d" % GOAL_CAP),
        (GOAL_LOOP_TOP, (addiu(V1, V1, 1), call, sw(V1, 0xC, SP)),
         (lw(A3, 0xC, SP), call, slti(T0, A3, GOAL_ROWS)),
         "the result: is there a row left for this goal"),
        (GOAL_LOOP_END, (lw(A0, 0xC, SP), move(S0, V0), slti(V0, A0, 18), beqz(V0, 3),
                         addiu(S1, S1, 0x14), back, lw(V1, 0xC, SP)),
         (addu(A3, A3, T0), move(S0, V0), sw(A3, 0xC, SP), addiu(V1, S1, 0x14),
          movn(S1, V1, T0), back, NOP),
         "the result: count every goal, list the first %d" % GOAL_ROWS)]


def plan_goal_limit(f, img, adopted=()):
    """Jobs for --mod goal-limit."""
    return word_jobs(f, img, "goal-limit", [
        sles_words(*w) for w in goal_limit_words(img.port is not None)])


# sim-ratings (balance; Nexxus's choice, 2026-12-22; DOC/MATCH_PARAMETERS.md#match-ratings):
# a simulated match's ratings follow the 3D rule and start lower. The simulator stores
# each rating as truncate(float +0x50 x 10) x 10 (SIMPRG.REL 0x1728f8-0x172914), with no
# clamp, where a 3D match's ends as GetEvalPointRev (0x213bf8) of a value clamped to
# 4.0-9.0: the half point, 4.0 below 4.25 and 9.0 from 8.75, so the call clamps too. The
# eight words now call it, keep its result x 10 in $f0 for the man of the match test
# that follows (0x172918, its own scale), store x 100 in $a3, and put back $a0 (SetEval's
# PlGiTask, $s7), which the call clobbers. The base (0x174258: the table at 0x2464b0 by
# the player's grade, / 10) runs 5.6-7.1; each step loses 0.6, so 5.0-6.5.
SIM_RATING_STORE = 0x1728F8
SIM_RATING_OLD = (0xC4600050, 0x46150002, 0x46000064, 0x44020800, 0x005E3818,
                  0x44870000, 0x00000000, 0x46800020)
GET_EVAL_REV = 0x213BF8                 # PlGiTask::GetEvalPointRev, in the executable
SIM_RATING_BASE = 0x2464B0
SIM_RATING_BASE_OLD = bytes((56, 56, 57, 57, 58, 58, 59, 59, 60, 60, 61, 61, 62, 62, 63, 63,
                             64, 64, 65, 65, 66, 66, 67, 67, 68, 68, 69, 69, 70, 70, 71))
SIM_RATING_BASE_DROP = 6                # tenths of a point


def sim_rating_words(build=None):
    """The eight words at SIM_RATING_STORE; `build` a Japanese disc's CaveBuild."""
    lwc1_f12 = 0xC46C0050                       # lwc1 $f12, 0x50($v1): the rating
    return (lwc1_f12, jal(_at(build, GET_EVAL_REV)), NOP,
            0x46150002,                         # mul.s $f0, $f0, $f21 (10.0)
            0x46000064, 0x44020800,             # cvt.w.s $f1, $f0; mfc1 $v0, $f1
            0x005E3818,                         # mult $a3, $v0, $fp (10): x 100
            move(A0, 23))                       # move $a0, $s7


def plan_sim_ratings(f, img, adopted=()):
    """Jobs for --mod sim-ratings: the simulator's ratings through GetEvalPointRev, and a
    base 0.6 lower."""
    build = CaveBuild(f, img)
    base_new = bytes(b - SIM_RATING_BASE_DROP for b in SIM_RATING_BASE_OLD)
    return word_jobs(f, img, "sim-ratings", [
        (NEGO_FILE, SIM_RATING_STORE, words(*SIM_RATING_OLD), words(*sim_rating_words(build)),
         "%s 0x%x (a simulated rating: clamped to 4.0-9.0 and rounded to the half point)"
         % (NEGO_FILE, SIM_RATING_STORE)),
        (NEGO_FILE, SIM_RATING_BASE, SIM_RATING_BASE_OLD, base_new,
         "%s 0x%x (the simulated rating's base, 5.6-7.1 -> 5.0-6.5)"
         % (NEGO_FILE, SIM_RATING_BASE))])


# force-patterns (test-tools) makes attack patterns start often enough to see
# in one match. fb::Combination's try (0xc0ea0) tries kind 3 records, every
# attack pattern, only on each 60th call while the club has the ball (the
# divu at 0xc10c4 by the 60 loaded at 0xc10c0); the roll (0xc16a8) passes a
# record below 60 outright (slti at 0xc179c) and makes a pattern beat a
# random 0-99 with the holder's parameter 72-74. The try becomes every 6th
# call and the threshold 540, past the last record, so no pattern rolls.
# Those two left patterns as rare (2 of about 1,080 tries started, Nexxus's
# match of 2026-12-20): the candidate test (0xc1e88) turns almost every try
# down. Its first check needs the ball holder's zone bit (+0x1600) in the
# record's C bits (+0x1c); the second its kind equal to the try's mode
# (+0x15c4). The two swap places, and the zone check is skipped for kind 3,
# every attack pattern, so a pattern needs only a player for every slot.
# Basic records keep their zones. Nothing after 0xc1ec8 reads v0 or v1
# before writing them, and the exit (0xc1fa8) returns v0, so each branch
# there leaves v0 at 0.
FORCE_TEST_OLD = (
    0x8E631600, 0x96420014, 0x00621007, 0x38420001, 0x30420001, 0x1440003D,
    0x0000102D, 0x8CA30008, 0x8E6215C4, 0x54620039, 0x0000102D)
FORCE_TEST_NEW = (
    0x8CA30008,     # lw v1, 8(a1): the record's kind
    0x8E6215C4,     # lw v0, 0x15c4(s3): the try's mode
    0x14620040,     # bne v1, v0, 0xc1fa8: another kind, no
    0x0000102D,     #  move v0, zero
    0x38630003,     # xori v1, v1, 3
    0x10600005,     # beqz v1, 0xc1ec8: an attack pattern skips the zone
    0x8E631600,     #  lw v1, 0x1600(s3): the holder's zone
    0x96420014,     # lhu v0, 0x14(s2): the record's zones
    0x00621007,     # srav v0, v0, v1
    0x30420001,     # andi v0, v0, 1
    0x50400038)     # beqzl v0, 0xc1fa8: not this zone, no (v0 is 0)
FORCE_PATTERN_WORDS = (
    (0xC10C0, (0x2403003C,), (0x24030006,),
     "the pattern try's period: 60 calls -> 6"),
    (0xC179C, (0x2A86003C,), (0x2A86021C,),
     "the roll: records below 60 -> below 540 pass outright"),
    (0xC1E9C, FORCE_TEST_OLD, FORCE_TEST_NEW,
     "the candidate test: no zone check for an attack pattern"),
)


def plan_force_patterns(f, img):
    """Jobs for --mod force-patterns."""
    return word_jobs(f, img, "force-patterns", [
        (GAME_FILE, off, words(*old), words(*new), "%s 0x%x (%s)" % (GAME_FILE, off, label))
        for off, old, new, label in FORCE_PATTERN_WORDS])


def plan_pattern_repeats_jobs():
    """The word jobs of --mod pattern-repeats, for its plan and pattern-variants'."""
    jobs = [(GAME_FILE, PATTERN_CHECK, words(*PATTERN_CHECK_OLD), words(*PATTERN_CHECK_NEW),
             "%s 0x%x (the repeat check compares patterns)" % (GAME_FILE, PATTERN_CHECK))]
    for off, old, new in REPEAT_WORDS:
        jobs.append((GAME_FILE, off, words(old), words(new),
                     "%s 0x%x (the pattern draw: p passed, draws counted)" % (GAME_FILE, off)))
    return jobs


def plan_pattern_repeats(f, img):
    """Jobs for --mod pattern-repeats."""
    return word_jobs(f, img, "pattern-repeats", plan_pattern_repeats_jobs())


def plan_pattern_variants(f, img):
    """Jobs for --mod pattern-variants (it needs pattern-repeats' words, so it
    writes them too: the same bytes when both are chosen)."""
    off, old, new = VARIANT_PICK
    jobs = plan_pattern_repeats_jobs() + [
        (GAME_FILE, off, words(old), words(new),
         "%s 0x%x (the variant bit from the draw)" % (GAME_FILE, off)),
        (GAME_FILE, 0x14C730, words(*VARIANT_STORE_OLD), words(*VARIANT_STORE_NEW),
         "%s 0x14c730 (base or alternative record, stored once per set)" % GAME_FILE),
        (GAME_FILE, PATTERN_NAME[0], words(*NAME_OLD), words(*NAME_NEW),
         "%s 0x%x (a pattern's name: below 60)" % (GAME_FILE, PATTERN_NAME[0])),
        (GAME_FILE, PATTERN_NAME[1], words(*NAME_TAIL_OLD), words(*NAME_TAIL_NEW),
         "%s 0x%x (a pattern's name for any of its records)" % (GAME_FILE, PATTERN_NAME[1])),
    ]
    return word_jobs(f, img, "pattern-variants", jobs)


def basic_table(entries):
    """A basic set as the byte table basic-combinations writes: 0x30 bytes."""
    data = bytes(entries)
    if len(data) > 0x30:
        raise ValueError("a basic set holds at most 48 records")
    return data + bytes(0x30 - len(data))


def plan_basic_combinations(f, img, adopted=()):
    """Jobs for --mod basic-combinations: the sets, and the repaired scripts."""
    jobs = []
    for k in range(3):
        n = len(BASIC_SETS[k]) + len(BASIC_ADDED[k])
        jobs.append((GAME_FILE, BASIC_COUNTS[k], words(0x2406000C), words(0x24060000 | n),
                     "%s 0x%x (set %d shuffles %d records)" % (GAME_FILE, BASIC_COUNTS[k], k, n)))
        sll, addu, lw = BASIC_LOADS_OLD[k]
        jobs.append((GAME_FILE, BASIC_LOADS[k], words(sll, addu, lw),
                     words(0, addu, 0x90000000 | (lw & 0x03FFFFFF)),
                     "%s 0x%x (set %d's copy reads bytes)" % (GAME_FILE, BASIC_LOADS[k], k)))
        jobs.append((GAME_FILE, BASIC_TABLES[k], words(*BASIC_SETS[k]),
                     basic_table(BASIC_SETS[k] + BASIC_ADDED[k]),
                     "%s 0x%x (set %d's records)" % (GAME_FILE, BASIC_TABLES[k], k)))
    jobs, notes = word_jobs(f, img, "basic-combinations", jobs)
    if norm(COMBI_FILE) in adopted:
        return jobs, notes + ["note: basic-combinations' scripts are in the target's %s" % COMBI_FILE]
    path, data = read_file(f, img, COMBI_FILE)
    new = repair_combinations(data)
    if new is None:
        return jobs, notes + ["note: %s already has the repaired combinations" % COMBI_FILE]
    return jobs + diff_jobs(path, 0, data, new, "basic-combinations: eight unused "
                            "combinations repaired"), notes


# --- the coach's training plan (DOC/PBDATA_FORMAT.md#the-developers-staff-editors)

# The Training screen's coach plan (SIMPRG.REL 0xf06a8, WP::CTrainingTask)
# copies 6 rows of 7 PlPracNo from 0x228cc0 to its stack and reads the row
# of the manager's training policy (+0x488a), clamped to 5 (slti/movz at
# 0xf0850), so policies 3-7 get the rows of the names after them: man-
# marking the physical row, physical the formation row, and formation,
# condition and match practice the match row. No free bytes follow the
# table, so the 8 rows go to the code segment: the clamp's two words load
# its address into $t8 (unused in the function, which calls nothing), and
# the four row reads (addu ..., $sp) add $t8 instead. Rows 0-2 and the
# physical, formation and match rows are retail's; man-marking and
# condition are new.
TRAIN_TABLE = 0xE0000 + 0xC300      # CAVE + 0xc300, after the tiers' records
TRAIN_ROWS = (
    (9, 10, 21, 22, 25, 23, 24),    # 0 centre attack (retail row 0)
    (8, 11, 20, 22, 25, 23, 24),    # 1 side attack (retail row 1)
    (17, 17, 18, 19, 24, 23, 18),   # 2 line defence (retail row 2)
    (18, 17, 20, 22, 24, 23, 18),   # 3 man-marking (new): covering, pressing, speed, stamina
    (20, 21, 22, 20, 21, 22, 23),   # 4 physical (retail row 3)
    (0, 0, 17, 19, 23, 24, 0),      # 5 formation (retail row 4; 0 = the formation's system)
    (22, 20, 22, 24, 23, 26, 26),   # 6 condition (new): stamina, speed, conditioning last
    (23, 24, 23, 23, 25, 25, 24),   # 7 match practice (retail row 5)
)
# (SIMPRG offset, old words, new words): the row's base, then the three
# later reads of it; each run is long enough to be unique.
TRAIN_HI, TRAIN_LO = (TRAIN_TABLE + 0x8000) >> 16, TRAIN_TABLE & 0xFFFF
TRAIN_PLAN = 0xF0848                # the first run; the last ends at 0xf094c (gamever checks the span)
TRAIN_RUNS = (
    (0xF0848, (0x9069488A, 0x906B488B, 0x29220006, 0x0082480A, 0x01251018, 0x005D2821),
     (0x9069488A, 0x906B488B, 0x3C180000 | TRAIN_HI, 0x27180000 | TRAIN_LO,
      0x01251018, 0x00582821)),           # lui/addiu $t8, the table; addu $a1, $v0, $t8
    (0xF08A8, (0x240A0070, 0x24080001, 0x009D1021, 0x2446000C),
     (0x240A0070, 0x24080001, 0x00981021, 0x2446000C)),    # addu $v0, $a0, $t8
    (0xF08F8, (0x01221818, 0x007D1021, 0x8C430014),
     (0x01221818, 0x00781021, 0x8C430014)),                # addu $v0, $v1, $t8
    (0xF0940, (0x01221818, 0x007D1021, 0x8C430018),
     (0x01221818, 0x00781021, 0x8C430018)),                # addu $v0, $v1, $t8
)


def plan_training_plan(f, img):
    """Jobs for --mod training-plan: the 8 rows in the code segment, and the plan reading them."""
    jobs = [(NEGO_FILE, off, words(*old), words(*new),
             "%s 0x%x (coach's training plan: the row from the 8 in the code segment)"
             % (NEGO_FILE, off)) for off, old, new in TRAIN_RUNS]
    table = words(*(p for row in TRAIN_ROWS for p in row))
    return word_jobs(f, img, "training-plan", list(code_segment_words(f, img)) + jobs + _region_jobs(
        f, img, [(TRAIN_TABLE, table, "the coach's training plan, 8 rows")]))


# --- the computer's substitutions (DOC/MATCH_PARAMETERS.md#the-computers-substitutions)

# GAMEPRG.REL 0xf4018 picks who a computer side takes off: it scores each
# player on the pitch with 0xf4750 and takes the lowest first. The score
# is 0.8 x stamina now / stamina at kick-off (0-1) + 0.2 x attack- or
# defence-mindedness (parameters 67 and 68, 0-99), so the mindedness
# decides and the stamina hardly counts; no injury is read. The fix
# rewrites 0xf4750 in its own 129 words: the mindedness is divided by 99
# (0.2/99 for 0.2), so stamina weighs 80% as the weights intend, and a
# lightly injured outfield player (flag 0x200 of his PlPinfo in the
# PlGiTask's match squad, which PlGiTask::Injury sets in play and which a
# player injured before the match already has) loses 1.0, so he goes
# first. The new code finds him from his parameter entry, which the
# caller now passes in $a0 (0xf42ac: move $a0, $s0; the old score never
# read $a0), and the match pointer the caller keeps at 0xe4($fp): entry
# = match + 0x1c0 + side x 0x238c + slot x 0x16c. It calls nothing and
# uses no address in the overlay, so it needs no relocation; plGi_Get's
# pointer (0x3906d8 on PAL) is read from that function in the build.
SUBS_SCORE = 0xF4750
SUBS_SCORE_WORDS = 129              # 0xf4750-0xf4950, then a nop before 0xf4958
SUBS_SCORE_OLD = bytes.fromhex(
    "5500a010010002244200c2100200c22805004010020002240900c010000000007500001000000000"
    "1e00c210030002240700c210000000006f00001000000000c842013c000081440800e00300000000"
    "0008884400000000600880464c3f013ccdcc2134001881440020874400000000202180464c3e013c"
    "cdcc213400108144000089440000000020008046420803460200024600000000430804460800e003"
    "000800460010884400000000a0108046003f013c002881440000894400000000200080464c3f013c"
    "cdcc21340018814400088a4400000000600880464c3e013ccdcc2134003081448210034600208744"
    "000000002021804642080546020005468310044600000146020006460800e0030010004600088844"
    "00000000600880464c3f013ccdcc2134001881440020874400000000202180464c3e013ccdcc2134"
    "0010814400008a440000000020008046cfff0010420803460700c2100200c228adff40140400c228"
    "2300401000000000b7ff0010000000000018884400000000e01880464c3f013ccdcc213400108144"
    "000089440000000020008046193f013c9a9921340028814400088a440000000060088046cc3e013c"
    "cdcc213400208144c21802464c3e013ccdcc21340030814402000546420804460010874400000000"
    "a010804600000146c3180246020006460800e00300180046000080440800e00300000000")
SUBS_CALLER = 0xF42AC               # move $a0, $s6 -> move $a0, $s0, and the words to the jal
SUBS_CALLER_OLD = (0x02C0202D, 0x44880000, 0x00000000, 0x46800020, 0x46000064, 0x44080800)
SUBS_GUARDS = (                     # the caller as the new code reads it (the same in both builds)
    (0xF4218, (0x8FC300E4, 0x02078018, 0x00662021, 0x00A0302D,   # lw $v1, 0xe4($fp): the match
               0x261001C0, 0x00708021, 0x02028021)),            # $s0 = match + 0x1c0 + side + slot
)
PLGI_GET = 0x210960                 # plGi_Get: lui $v1, hi; jr $ra; lw $v0, lo($v1)
FP_REG = 30                         # $fp


def _subs_score_code(gi_hi, gi_lo):
    """The new 0xf4750: (role $a2, level or ahead $a1, stamina at kick-off
    $a3, stamina now $t0, attack minded $t1, defence minded $t2, the
    player's entry $a0) -> score in $f0, lowest taken off first."""
    def cop1(fmt, ft, fs, fd, funct):
        return 0x11 << 26 | fmt << 21 | ft << 16 | fs << 11 | fd << 6 | funct

    def mtc1(rt, fs): return cop1(0x04, rt, fs, 0, 0)
    def cvt_s_w(fd, fs): return cop1(0x14, 0, fs, fd, 0x20)
    def add_s(fd, fs, ft): return cop1(0x10, ft, fs, fd, 0x00)
    def sub_s(fd, fs, ft): return cop1(0x10, ft, fs, fd, 0x01)
    def mul_s(fd, fs, ft): return cop1(0x10, ft, fs, fd, 0x02)
    def div_s(fd, fs, ft): return cop1(0x10, ft, fs, fd, 0x03)
    def mov_s(fd, fs): return cop1(0x10, 0, fs, fd, 0x06)
    def subu(rd, rs, rt): return _r(rs, rt, rd, 0x23)

    F = tuple(range(8))                 # $f0-$f7
    k_hi, k_lo = divmod(struct.unpack("<I", struct.pack("<f", 0.2 / 99))[0], 0x10000)
    prog = [
        ("bnez", A2, "outfield"),
        lui(AT, 0x42C8),                    # 100.0: the keeper is never taken off
        jr(RA),
        mtc1(AT, F[0]),
        "outfield",
        sltiu(V0, A2, 4),
        ("bnez", V0, "roles"),
        NOP,
        jr(RA),
        mtc1(ZERO, F[0]),                   # a role above 3 scores 0, as before
        "roles",
        mtc1(T1, F[1]), mtc1(T2, F[2]), mtc1(T0, F[3]), mtc1(A3, F[4]), NOP,
        cvt_s_w(F[1], F[1]), cvt_s_w(F[2], F[2]), cvt_s_w(F[3], F[3]), cvt_s_w(F[4], F[4]),
        addiu(V0, ZERO, 1),
        ("bne", A2, V0, "roles23"),
        mov_s(F[5], F[1]),                  # M = A (roles 2 and 3)
        ("bnez", A1, "sum"),                # role 1, level or ahead: M = D
        mov_s(F[5], F[2]),
        lui(AT, 0x3F19), ori(AT, AT, 0x999A), mtc1(AT, F[6]),      # 0.6
        lui(AT, 0x3ECC), ori(AT, AT, 0xCCCD), mtc1(AT, F[7]),      # 0.4
        mul_s(F[6], F[1], F[6]),
        mul_s(F[7], F[2], F[7]),
        ("b", "sum"),
        add_s(F[5], F[6], F[7]),            # role 1 behind: 0.6 A + 0.4 D
        "roles23",
        addiu(V0, ZERO, 2),
        ("bne", A2, V0, "sum"),             # role 3: A
        NOP,
        ("beqz", A1, "sum"),                # role 2 behind: A
        lui(AT, 0x3F00),                    # 0.5
        add_s(F[5], F[1], F[2]),
        mtc1(AT, F[6]),
        NOP,
        mul_s(F[5], F[5], F[6]),            # role 2, level or ahead: (A + D) / 2
        "sum",
        lui(AT, 0x3F4C), ori(AT, AT, 0xCCCD), mtc1(AT, F[6]),      # 0.8
        lui(AT, k_hi), ori(AT, AT, k_lo), mtc1(AT, F[7]),          # 0.2 / 99
        mul_s(F[3], F[3], F[6]),
        mul_s(F[5], F[5], F[7]),
        div_s(F[3], F[3], F[4]),
        add_s(F[0], F[3], F[5]),            # 0.8 S/S0 + 0.2 M/99
        # A light injury: the PlGiTask's squad record of this player.
        lui(T3, gi_hi), lw(T3, gi_lo, T3),  # plGi_Get
        ("beqz", T3, "ret"),
        lw(T5, 0xE4, FP_REG),              # the match, as the caller keeps it
        lw(T3, 0, T3),                      # the two sides
        subu(T6, A0, T5),
        addiu(T6, T6, -0x1C0),
        addiu(T7, ZERO, 0x238C),
        divu(T6, T7),
        mflo(T4),                          # side
        mfhi(T6),                           # slot x 0x16c
        ("beqz", T3, "ret"),                # no sides (GetTeamDataPointer's test)
        sltiu(V0, T4, 2),
        ("beqz", V0, "ret"),
        sll(T4, T4, 2),
        addu(T3, T3, T4),
        lw(T3, 0, T3),
        ("beqz", T3, "ret"),
        NOP,
        lw(T3, 0, T3),                      # the side's PlTeamData
        ("beqz", T3, "ret"),
        addiu(T7, ZERO, 0x16C),
        divu(T6, T7),
        addiu(T7, ZERO, 0x2A0),
        NOP,
        mflo(T6),                           # slot
        NOP,
        NOP,
        mult3(T6, T6, T7),
        addu(T3, T3, T6),
        lw(T3, 0x22C, T3),                  # PlPinfo +0x20c, slot records from +0x20
        andi(T3, T3, 0x200),                # light injury (plPinfo_IsLkega)
        ("beqz", T3, "ret"),
        lui(AT, 0x3F80),                    # 1.0
        mtc1(AT, F[6]),
        NOP,
        sub_s(F[0], F[0], F[6]),            # injured: below every fit player
        "ret",
        jr(RA),
        NOP,
    ]
    out = _assemble(prog)
    if len(out) > SUBS_SCORE_WORDS:
        raise ValueError("computer-subs: the new score takes %d words, more than %d"
                         % (len(out), SUBS_SCORE_WORDS))
    return out + [NOP] * (SUBS_SCORE_WORDS - len(out))


def _assemble(prog):
    """Words for `prog`: instruction words, label strings, and branches
    ("b", label), ("beqz"|"bnez", reg, label), ("bne", rs, rt, label)
    whose offsets are counted in words from the delay slot."""
    labels, n = {}, 0
    for item in prog:
        if isinstance(item, str):
            labels[item] = n
        else:
            n += 1
    out = []
    for item in prog:
        if isinstance(item, str):
            continue
        if isinstance(item, tuple):
            op, *regs, label = item
            off = labels[label] - (len(out) + 1)
            if op == "b":
                w = _i(0x04, 0, 0, off)
            elif op == "beqz":
                w = beqz(regs[0], off)
            elif op == "bnez":
                w = bnez(regs[0], off)
            else:                           # bne rs, rt
                w = _i(0x05, regs[0], regs[1], off)
            out.append(w)
        else:
            out.append(item)
    return out


def plan_computer_subs(f, img):
    """Jobs for --mod computer-subs."""
    getter = struct.unpack("<3I", read_at(f, img, SLES_FILE, PLGI_GET - EXE_BASE, 12))
    if getter[0] >> 16 != 0x3C03 or getter[1] != 0x03E00008 or getter[2] >> 16 != 0x8C62:
        raise ValueError("%s 0x%x isn't plGi_Get's lui/jr/lw" % (SLES_FILE, PLGI_GET))
    new = _subs_score_code(getter[0] & 0xFFFF, getter[2] & 0xFFFF)
    jobs = [(GAME_FILE, SUBS_SCORE, SUBS_SCORE_OLD, words(*new),
             "%s 0x%x (substitution score: stamina 80%%, a light injury first)"
             % (GAME_FILE, SUBS_SCORE)),
            (GAME_FILE, SUBS_CALLER, words(*SUBS_CALLER_OLD),
             words(move(A0, S0), *SUBS_CALLER_OLD[1:]),
             "%s 0x%x (the score gets the player's entry)" % (GAME_FILE, SUBS_CALLER))]
    jobs += [(GAME_FILE, off, words(*ws), words(*ws),
              "%s 0x%x (the caller as the score reads it)" % (GAME_FILE, off))
             for off, ws in SUBS_GUARDS]
    return word_jobs(f, img, "computer-subs", jobs)


# --- computer clubs' fatigue (DOC/TRAINING_FORMAT.md#computer-clubs-fatigue) ----

# A computer club's player keeps no fatigue: SLES 0x24af58, when his full
# record is made, rolls it as 10 x rand(turn of the season) - 6 x (PlPbase
# +0x18) - 60 x rand(recovery + 3), clamped to 0..1000, and his condition
# from it. The turn runs 0-95 from July, so his fatigue grows all season,
# to about 870 by June, while your squad on auto-rest stays at or below
# 100, 300 or 500 (SIMPRG.REL 0x15a4b8, tables 0x1d9cb8 and 0x1d9cc8).
# rested-clubs lowers the clamp's top to 500 (auto-rest level 3);
# fresh-clubs, in the balance group, turns it on with 100 (level 1).
FATIGUE_CLAMP = 0x24B0A8            # subu $a0, $s0, $v0, then the 0..1000 clamp
FATIGUE_CLAMP_OLD = (0x02022023, 0x04810003, 0x288303E9, 0x10000003, 0x0000202D,
                     0x240203E8, 0x0043200A)
FATIGUE_CAPS = {"rested-clubs": 500, "fresh-clubs": 100}
fatigue_cap = FATIGUE_CAPS["rested-clubs"]      # set by cmd_patch from the switches


def plan_rested_clubs(f, img):
    """Jobs for --mod rested-clubs (with fresh-clubs on, its lower cap)."""
    cap = fatigue_cap
    new = list(FATIGUE_CLAMP_OLD)
    new[2] = slti(V1, A0, cap + 1)              # slti $v1, $a0, cap + 1
    new[5] = addiu(V0, ZERO, cap)               # addiu $v0, $zero, cap
    switch = "fresh-clubs" if cap == FATIGUE_CAPS["fresh-clubs"] else "rested-clubs"
    return word_jobs(f, img, switch, [
        sles_word_run(FATIGUE_CLAMP, FATIGUE_CLAMP_OLD, new,
                      "computer players' fatigue at most %d" % cap)])


# --- preseason-repeats: a pre-season list without a club twice
# (DOC/SCHEDULE_FORMAT.md#make_list-9-tables) --------------------------------
# getList_SRC_KIND_LIST (0x20bb50) fills a list slot by slot with a random
# club from ranks a-b of another list. ListData::getTeam (0x20ab78) hands out
# each entry once and, when the range is used up, the list's first club. A
# slot whose pick is already in the list retries up to 100 times and then
# keeps the repeat (0x20bc60). The pre-season tables ask the domestic list
# for ranks up to 37, more than it holds, so its first club came twice.
# The fix: on the 100th miss, skip the slot (beqz $s4 to the next row, 0x20bcc4,
# setting $s7, the clubs stored, back in the delay slot); a retry goes on to
# 0x20bc7c as before (getTeam moves to the next free entry by itself).
PRESEASON_REPEATS = 0x20BC60
PRESEASON_REPEATS_OLD = (0x16800006, 0x26100001, 0x8EA20000)   # bnez $s4; addiu $s0; lw $v0
PRESEASON_REPEATS_NEW = (0x12800018,     # beqz  $s4, 0x20bcc4
                         0x26D7FFFF,     # addiu $s7, $s6, -1
                         0x10000004)     # b     0x20bc7c (delay: move $s7, $s6, as before)


def plan_preseason_repeats(f, img):
    """Jobs for --mod preseason-repeats."""
    return word_jobs(f, img, "preseason-repeats", [
        sles_word_run(PRESEASON_REPEATS, PRESEASON_REPEATS_OLD, PRESEASON_REPEATS_NEW,
                      "a list slot with no new club is left out, not filled with a repeat")])


def plan_fresh_clubs(f, img):
    """--mod fresh-clubs turns on rested-clubs (SWITCH_IMPLIES), whose plan
    writes the lower cap; it has no words of its own."""
    return [], []


# --- the third tier in the Information menu (DOC/SCHEDULE_FORMAT.md#competitions)

# The Information screen's Competitions menu is a fixed table (SIMPRG.REL
# 0x213a40, read as heading x 12 + entry x 2 by INFORMATION_MODULE's code
# at 0x3ed0 and four other places): 9 headings of 6 u16 competition ids,
# 0xffff for none. The third tier's 50-55 aren't in it, so it stays hidden.
# third-tier puts each nation's tier in the cup qualifying round's place,
# the fifth entry: division 1, division 2, cup, league cup, the tier, and
# the play-off last where there is one. Qualifying leaves the menu in
# every nation (Nexxus's choice, 2026-12-03); its matches still play.
# Tested as the tier-menu switch, then merged into third-tier for LMASTER
# 0.7.0 (Nexxus's choice, 2026-12-03).
TIER_MENU = 0x213A40
TIER_MENU_OLD = ((0, 1, 4, 5, 3, 2), (6, 7, 9, 10, 8, 0xFFFF), (11, 12, 14, 15, 13, 0xFFFF),
                 (16, 17, 20, 21, 19, 18), (22, 23, 25, 26, 24, 0xFFFF),
                 (27, 28, 31, 32, 30, 29))
TIER_MENU_NEW = ((0, 1, 4, 5, 50, 2), (6, 7, 9, 10, 51, 0xFFFF), (11, 12, 14, 15, 52, 0xFFFF),
                 (16, 17, 20, 21, 53, 18), (22, 23, 25, 26, 54, 0xFFFF),
                 (27, 28, 31, 32, 55, 29))

# An entry's pages come from its slot, not its competition: the menu tree
# (walker SIMPRG.REL 0x478, items at 0x212f00) gives the slot a code,
# heading x 10 + entry (20-25 under Your Country, 30-35 under another
# nation), and the slot's children are code x 10 + i, each labelled by its
# code. Slot 4 is the qualifying round's: 240/241 and 340/341, "First
# qualifying round" and "Match description". The walker's two child
# branches (0x638, adding the index, and 0x6d4, not) become one: 0x6d4
# clears $s7 and joins the first, and the room it frees takes a test that
# turns parent 24 into 21 and 34 into 31, so the tier's slot gets the
# second division's league pages (League Table, Top Goal Scorers, Assists,
# Ratings, Match description, Facts, Records) with their labels. The
# heading and entry are set when the slot is chosen (0x3604, 0x3668), so
# the pages still read the tier's schedule. The relocated words in the
# branch (0x6d4, 0x6dc, 0x730) keep their place; 0x560's branch now goes
# to the test.
WALK_BRANCH = 0x560                 # beq $s3, $v0, 0x638 -> the redirect
WALK_BRANCH_OLD = 0x12620035
WALK_A, WALK_B = 0x638, 0x6D4       # the two child branches
WALK_S7 = 0x6D8                     # between the relocated 0x6d4 and 0x6dc
WALK_FREE, WALK_FREE_END = 0x6E0, 0x730
WALK_TAIL = 0x734                   # 0x734-0x738, after the relocated 0x730
WALK_OLD = bytes.fromhex(           # 0x6d4-0x73b as the file holds it
    "2100023c3000092418394724fcffe8242d280000010026260a00a22c0a004010182029028010050021"
    "104400211047000000438cf8ff03560100a52421108800010015240000508c2d88c0000500222ef0ff"
    "40142d2800000400a0162100023c0a00022418800202")
TIER_SLOTS = ((24, 21), (34, 31))   # the tier's slot -> the second division's
# The submenu's window is built from the slot's own item entry (0x3694,
# 0x3ca8): +8 the number of items, +9 where the labels come from, +0xa the
# first label. So the tier's slots, 24 and 34, also take the second
# divisions' 7 and 6 items from label 0 (League Table onward) in place of
# the qualifying round's 2 from label 9.
MENU_ITEMS = 0x212F00               # 161 x 16 bytes: u32, u32 code, u8 count, u8 kind, u16 label, ...
TIER_ITEMS = ((38, "0203090009000000", "0703000000000000"),   # code 24, as 21's
              (44, "0203090009000000", "0603000000000000"))   # code 34, as 31's
# The Records page (SIMPRG.REL 0x665a8, its setup) copies a division's
# record with pwkRec_GetCompeRecord (0x253ec8): 7 rows of {u32 club, u8
# value}, the division from plMisc_Compe2PlDiv, 0 or 1, so a tier
# (competitions 50-55, division -1) gets none and shows N/A. The setup's
# epilogue (0x66600-0x66610) jumps to a routine in the code segment, which
# finishes the epilogue and, for competitions 50-55, copies the tier's
# made-up record (Nexxus's request, 2026-12-03) over the page's copy
# (+0xac4). The rows: 0 most clean sheets in a row, 1 most wins in a row,
# 2 most goals in a season, 3 fewest conceded, 4 most defeats in a row,
# 5 fewest goals, 6 most conceded (pwkRec_UpdateCompeRecordGameEnd
# 0x254568 and YearEnd 0x254630; the streaks from 0x254380). The values
# are on the scale of a real third tier's season, as the seeded records
# (0x5529e8) are on the second divisions'; the clubs are each tier's own.
RECORDS_SETUP = 0x665A8           # the Records page's setup
RECORDS_SETUP_END = RECORDS_SETUP + 0x58
RECORDS_SETUP_OLD = (0x7BB00020, 0x7BB10010, 0xDFBF0000, 0x03E00008, 0x27BD0030)
TIER_RECORDS = 0xE0000 + 0xC100     # CAVE + 0xc100: the routine, then the table
TIER_RECORD_ROWS = {                # competition: 7 x (club, value)
    50: ((444, 9), (442, 11), (443, 98), (443, 24), (442, 10), (444, 30), (442, 92)),
    51: ((445, 8), (447, 10), (445, 74), (447, 21), (446, 11), (446, 22), (446, 78)),
    52: ((448, 9), (448, 12), (448, 81), (450, 23), (449, 9), (449, 24), (450, 72)),
    53: ((452, 10), (451, 9), (451, 68), (452, 17), (453, 12), (453, 19), (453, 70)),
    54: ((456, 9), (454, 11), (454, 79), (455, 19), (455, 10), (456, 23), (456, 74)),
    55: ((458, 8), (457, 10), (457, 88), (459, 22), (459, 9), (458, 26), (459, 81)),
}


# A club's main league (club record +0x9c, your club's PlTeamData +0x41f4),
# which the player page's league block reads from club info, comes from the
# club ranking (SIMPRG.REL 0x150d38): every league in CLUB_RANK_SYSTEM.TBB
# table 4 whose year row loads this season is requested, and the loader's
# callback (0x150a80) gives its entrants that UID (0x151f10). The tiers had
# no rows, so their clubs kept -1 (Nexxus's save state, 2026-12-03). The
# switch adds rows for UIDs 165-176 as division 2 of their nation, and the
# loop's store into the ranking's 6 nations x 2 divisions table (+0x2c +
# nation x 0x18 + division x 0xc, 0x150e68-0x150e9c) skips division 2,
# which would land on the next nation's first division. The rewrite keeps
# the relocated jal getScheCompe_FromTBB at 0x150e94 in place.
RANK_STORE = 0x150E68
RANK_STORE_OLD = (0x86300002, 0x24040018, 0x86220004, 0x2403000C, 0x02048018, 0x0240282D,
                  0x00431018, 0x03C0202D, 0x2610002C, 0x02708021, 0x02028021, 0x0C000000,
                  0xAE120000, 0xAE020004)
RANK_FILE = "PARAM/CLUB_RANK_SYSTEM.TBB"


def _rank_store_words():
    """The loop's store, old and new (one run, the jal kept)."""
    S0, S1, S2, S3, S7, FP = 16, 17, 18, 19, 23, 30
    skip = RANK_STORE + 0x38                    # sw $s7, 0xc($s3), as before
    new = (lh(V0, 4, S1),                       # division
           slti(AT, V0, 2),
           _branch(RANK_STORE + 8, skip, AT, ZERO),     # beqz: division 2, no table
           lh(S0, 2, S1),                       # (delay) nation
           sll(S0, S0, 1), addu(S0, S0, V0),    # 2 x nation + division
           addiu(V1, ZERO, 0xC), mult3(S0, S0, V1),
           addu(S0, S3, S0),
           sw(S2, 0x2C, S0),                    # the UID
           move(A1, S2),
           RANK_STORE_OLD[11],                  # jal getScheCompe_FromTBB (relocated)
           move(A0, FP),
           sw(V0, 0x30, S0))                    # its competition
    return words(*RANK_STORE_OLD), words(*new)


def tier_rank_rows():
    """Table 4 rows for the tiers: (UID, nation, division 2)."""
    return [(uid, k + 1, 2) for base in (TIER_UID_FIRST, TIER_UID_OWN)
            for k, uid in enumerate(range(base, base + TIER_NATIONS))]


def file_tier_menu(f, img, dat):
    """[(target, data)] for third-tier's menu: CLUB_RANK_SYSTEM.TBB with the
    tiers in table 4; [] when it has them."""
    import clubrank
    import tempfile
    _, data = read_file(f, img, RANK_FILE)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, clubrank.FILE)
        with open(path, "wb") as g:
            g.write(data)
        buf, end, raw = clubrank.load(path)
    if not clubrank.add_leagues(raw, tier_rank_rows()):
        return []
    return [(RANK_FILE, clubrank.encode_file(buf, end, raw))]


def tier_records_table():
    """The six tiers' records, 0x38 bytes each, competitions 50-55."""
    return b"".join(struct.pack("<IB3x", club, value)
                    for compe in range(50, 56) for club, value in TIER_RECORD_ROWS[compe])


def tier_records_words():
    """The routine at TIER_RECORDS, then where its table starts. Entered by
    j from the Records page's setup with $a0 the page's record, $a1 the
    competition, $ra and $s0 restored; it restores $s1 and $sp itself."""
    S1 = 17
    table = TIER_RECORDS + 0x60
    code = [lq(S1, 0x10, SP), addiu(SP, SP, 0x30),
            addiu(A1, A1, -50), sltiu(AT, A1, 6),
            beqz(AT, 13), addiu(T0, ZERO, 0x38),
            mult3(T0, A1, T0),
            lui(T1, (table + 0x8000) >> 16), addiu(T1, T1, table & 0xFFFF),
            addu(T1, T1, T0), move(T2, A0), addiu(T3, ZERO, 14),
            lw(T4, 0, T1), addiu(T3, T3, -1), sw(T4, 0, T2), addiu(T1, T1, 4),
            bnez(T3, -5), addiu(T2, T2, 4),
            jr(RA), NOP]
    assert 4 * len(code) <= table - TIER_RECORDS
    return code, table


def _records_words(record):
    """The Records page's setup epilogue, old and new: one run, so the
    Japanese build places it whole (a lone jr $ra matches anywhere).
    `record` is the page's record offset in this build (PAL 0xac4,
    Japanese 0xac0), from the setup's own addiu."""
    S0, S1 = 16, 17
    new = (addiu(A0, S1, record), move(A1, S0), ld(RA, 0, SP), j(TIER_RECORDS), lq(S0, 0x20, SP))
    return words(*RECORDS_SETUP_OLD), words(*new)


def _branch(at, to, rs=0, rt=0, op=0x04):
    """A branch at `at` to `to` (op 0x04 beq, 0x05 bne)."""
    return _i(op, rs, rt, (to - at - 4) // 4)


def _walker_words():
    """[(offset, old word, new word)] for the walker."""
    old = {WALK_B + 4 * k: struct.unpack_from("<I", WALK_OLD, 4 * k)[0]
           for k in range(len(WALK_OLD) // 4)}
    S3, S7 = 19, 23
    out = [(WALK_BRANCH, WALK_BRANCH_OLD, _branch(WALK_BRANCH, WALK_FREE, S3, V0))]
    out.append((WALK_S7, old[WALK_S7], move(S7, ZERO)))
    (s1, t1), (s2, t2) = TIER_SLOTS
    f = WALK_FREE
    code = [addiu(AT, ZERO, s1),                    # f+0x00
            _branch(f + 0x04, f + 0x14, S0, AT, 0x05),  # bne $s0, 24 -> the second test
            addiu(AT, ZERO, s2),                    # (delay)
            _branch(f + 0x0C, WALK_A),              # b the first branch
            addiu(S0, ZERO, t1),                    # (delay) 24 -> 21
            _branch(f + 0x14, WALK_A, S0, AT, 0x05),    # f+0x14: bne $s0, 34 -> as it was
            NOP,
            _branch(f + 0x1C, WALK_A),
            addiu(S0, ZERO, t2)]                    # (delay) 34 -> 31
    words_at = {f + 4 * k: w for k, w in enumerate(code)}
    assert f + 4 * len(code) <= WALK_FREE_END
    for a in range(WALK_FREE, WALK_FREE_END, 4):
        out.append((a, old[a], words_at.get(a, NOP)))
    for a in (WALK_TAIL, WALK_TAIL + 4):
        out.append((a, old[a], NOP))
    return out


def tier_menu_words(f, img):
    """third-tier's jobs for the Information menu: the tier's slot with a
    league's pages, its made-up Records and the tiers' main leagues (the
    code segment comes from plan_third_tier)."""
    def rows(table):
        return b"".join(struct.pack("<6H", *r) for r in table)
    jobs = [(NEGO_FILE, TIER_MENU, rows(TIER_MENU_OLD), rows(TIER_MENU_NEW),
             "%s 0x%x (Information menu: the third tier in, cup qualifying out)"
             % (NEGO_FILE, TIER_MENU))]
    jobs += [(NEGO_FILE, at, words(old), words(new),
              "%s 0x%x (Information menu walker: the tier's slot takes league pages)"
              % (NEGO_FILE, at))
             for at, old, new in _walker_words()]
    jobs += [(NEGO_FILE, MENU_ITEMS + 16 * i + 8, bytes.fromhex(old), bytes.fromhex(new),
              "%s 0x%x (Information menu: the tier's slot lists the league's items)"
              % (NEGO_FILE, MENU_ITEMS + 16 * i + 8))
             for i, old, new in TIER_ITEMS]
    # the page's record: the setup's addiu $a0, $s1, record before the call
    at = RECORDS_SETUP_END - 0x10
    if img.port is not None:
        img.port.expect(f, NEGO_FILE, RECORDS_SETUP_END, words(*RECORDS_SETUP_OLD))
        there, base = img.port.map(NEGO_FILE, RECORDS_SETUP_END, 20)
        word, = struct.unpack("<I", read_raw(f, img, there, base - 0x10, 4))
    else:
        word, = struct.unpack("<I", read_at(f, img, NEGO_FILE, at, 4))
    if word >> 16 != 0x2624:
        raise ValueError("third-tier: %s 0x%x isn't the Records page's addiu $a0, $s1"
                         % (NEGO_FILE, at))
    jobs.append((NEGO_FILE, RANK_STORE) + _rank_store_words()
                + ("%s 0x%x (club ranking: the tiers kept out of its 6 x 2 table)"
                   % (NEGO_FILE, RANK_STORE),))
    jobs.append((NEGO_FILE, RECORDS_SETUP_END) + _records_words(word & 0xFFFF)
                + ("%s 0x%x (Records page: the tiers' records)" % (NEGO_FILE, RECORDS_SETUP_END),))
    code, table = tier_records_words()
    return jobs + _region_jobs(
        f, img, [(TIER_RECORDS, words(*code), "the tiers' records routine"),
                 (table, tier_records_table(), "the tiers' records")])


def sles_word_run(addr, old, new, what):
    """Consecutive words of SLES_541.51 from address `addr`."""
    return (SLES_FILE, addr - 0xff000, words(*old), words(*new),
            "%s 0x%x (%s)" % (SLES_FILE, addr, what))


# --- the season-ticket status factor (DOC/ECONOMY.md#season-tickets) -----------

# pwkUnkei_GetExpectSeat (SLES 0x2727c8) scales season-ticket demand by
# club status in bands of 10,000: 0.5, 0.6, 0.7, 0.8, 0.9 and 1.0 above
# 50,000. Its tests (0x272840-0x2728d8) take the first band for every status
# over 10,000, so no club gets more than 0.6. The fix rewrites the ladder
# as a straight run: load each band's value, keep it while the status is
# below the band's top (sltiu, or ori and sltu past 0x7fff), then
# mtc1 $at, $f20 and on to 0x2728dc with $v0 = 0x10000, as before. The last
# 8 words of the old ladder become unreachable and stay.
SEASON_STATUS_OLD = (
    0x3c013f00, 0x4481a000, 0x0040182d, 0x28622711, 0x14400006, 0x28624e21, 0x3c013f19,
    0x3421999a, 0x4481a000, 0x1000001d, 0x3c020001, 0x14400006, 0x28627531, 0x3c013f33,
    0x34213333, 0x4481a000, 0x10000016, 0x3c020001, 0x14400006, 0x34029c40, 0x3c013f4c,
    0x3421cccd, 0x4481a000, 0x1000000f, 0x3c020001, 0x0043102a, 0x10400006, 0x3c020001,
    0x3c013f66, 0x34216666, 0x4481a000)
SEASON_STATUS_NEW = (
    0x0040182d,                                         # move $v1, $v0 (the status)
    0x3c013f00,                                         # $at = 0.5
    0x2c622711, 0x14400018, 0x00000000,                 # < 10,001: keep
    0x3c013f19, 0x3421999a,                             # 0.6
    0x2c624e21, 0x14400013, 0x00000000,                 # < 20,001
    0x3c013f33, 0x34213333,                             # 0.7
    0x2c627531, 0x1440000e, 0x00000000,                 # < 30,001
    0x3c013f4c, 0x3421cccd,                             # 0.8
    0x34029c41, 0x0062102b, 0x14400008, 0x00000000,     # < 40,001
    0x3c013f66, 0x34216666,                             # 0.9
    0x3402c351, 0x0062102b, 0x14400002, 0x00000000,     # < 50,001
    0x3c013f80,                                         # 1.0
    0x4481a000,                                         # mtc1 $at, $f20
    0x10000009, 0x3c020001)                             # b 0x2728dc; lui $v0, 1
SEASON_STATUS_AT = 0x272840


def plan_season_status(f, img):
    """Jobs for --mod season-status."""
    words = [(SLES_FILE, SEASON_STATUS_AT - 0xff000,
              struct.pack("<%dI" % len(SEASON_STATUS_OLD), *SEASON_STATUS_OLD),
              struct.pack("<%dI" % len(SEASON_STATUS_NEW), *SEASON_STATUS_NEW),
              "%s 0x%x (season-ticket status ladder)" % (SLES_FILE, SEASON_STATUS_AT))]
    return word_jobs(f, img, "season-status", words)


# --- the PR events' business cycle (DOC/ECONOMY.md#pr-events) -----------------

# plClubEvent_Execute (SLES 0x20df50) succeeds when rand(100) <= the event's
# chance: byte 0 of its 8-byte record at 0x530518, plus a business-cycle
# byte. The bytes are +20, +10, -5, -10 for cycles 0, 1, 3 and 4 (0 the
# boom), and nothing for 2, but the ladder (0x20dfb0-0x20e014) takes byte 2
# for cycles 0-1, byte 4 for 2 and byte 3 for 3-4: byte 1 is never read,
# and an average economy gets -10. The fix reads byte K + 1 below cycle 2
# and byte K above it, and skips cycle 2, in the ladder's first 11 words.
PR_CYCLE_AT = 0x20dfb0
PR_CYCLE_OLD = (0x0c09c638, 0x00000000, 0x28420002, 0x10400003, 0x02511821, 0x10000014,
                0x90620002, 0x0c09c638, 0x00000000, 0x28420003, 0x14400003)
PR_CYCLE_NEW = (0x0c09c638,         # jal   pwkTown_Keiki       $v0 = K, 0-4
                0x00000000,         # nop
                0x02511821,         # addu  $v1, $s2, $s1       the event's record
                0x00621821,         # addu  $v1, $v1, $v0       + K
                0x28410002,         # slti  $at, $v0, 2
                0x00611821,         # addu  $v1, $v1, $at       + 1 below cycle 2
                0x2441fffe,         # addiu $at, $v0, -2
                0x10200014,         # beqz  $at, 0x20e020       cycle 2: no change
                0x90620000,         # lbu   $v0, 0($v1)
                0x10000010,         # b     0x20e018            add it to the chance
                0x00000000)         # nop


def plan_pr_cycle(f, img):
    """Jobs for --mod pr-cycle."""
    words = [(SLES_FILE, PR_CYCLE_AT - 0xff000,
              struct.pack("<11I", *PR_CYCLE_OLD), struct.pack("<11I", *PR_CYCLE_NEW),
              "%s 0x%x (PR event business-cycle ladder)" % (SLES_FILE, PR_CYCLE_AT))]
    return word_jobs(f, img, "pr-cycle", words)


# --- the harder economy (DOC/ECONOMY.md, DOC/LMASTER_MOD.md#improvements) ------

COMMON_FILE, COMMON_ENTRY = "PARAM/PLRESOURCECOMMON.PAC", "plresourcecommon.pac"


def plan_facility_tiers(f, img, adopted=()):
    """Jobs for --mod facility-tiers: plrcommon.facility_tiers in
    PLRESOURCECOMMON.PAC and its PRELOAD/STATIONFILE.PAC copy, which the
    game also reads."""
    import plrcommon
    why = "facility-tiers: bigger facilities cost much more to build and keep up"
    path, data = read_file(f, img, COMMON_FILE)
    new = plrcommon.facility_tiers(data)
    if new is None:
        return [], ["note: %s already has the facility tiers" % COMMON_FILE]
    # gap=1: only the changed words, so special-stadium's capacities in the
    # same stadium records don't overlap these (each plan sees the original).
    return (diff_jobs(path, 0, data, new, why, gap=1)
            + pack_copy_jobs(f, img, STATION_FILE, COMMON_ENTRY, COMMON_FILE, data, new, why,
                             gap=1)), []


# special-stadium: the biggest stadium a club can build holds 100,000, not
# 110,000 (LMASTER full and max, Nexxus's choice, 2026-10-30;
# DOC/LMASTER_MOD.md#stadiums). plrcommon.special_stadium sets its three
# levels; the match's stadium ids for it, STADIUM_DATA 96-101 (level 4 of
# CONV_INFO_BUILD), go to 100 too, since InitStadium (SLES 0x213780) divides
# the crowd by that capacity to fill the stands.
STADIUM_DATA_FILE, STADIUM_DATA_ENTRY = "PARAM/STADIUM_DATA.TBB", "Stadium_Data.tbb"
STADIUM_DATA_PACKS = ["PRELOAD/SIMFILE%d.PAC" % n for n in range(7)]
SPECIAL_IDS, SPECIAL_THOUSANDS = range(96, 102), (110, 100)


def special_stadium_data(data):
    """STADIUM_DATA.TBB bytes with ids 96-101 at 100,000; None when they
    already are."""
    import initteam
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, STADIUM_DATA_ENTRY)
        with open(path, "wb") as g:
            g.write(data)
        table = initteam.StadiumData(path)
    retail, new = SPECIAL_THOUSANDS
    held = [table.rows[i][2] for i in SPECIAL_IDS]
    if held == [new] * len(held):
        return None
    if held != [retail] * len(held):
        raise ValueError("special-stadium: %s stadiums 96-101 hold %s thousand, expected %d"
                         % (STADIUM_DATA_FILE, held, retail))
    for i in SPECIAL_IDS:
        table.set(i, "capacity", new)
    return table.encode()


def hook_or_keep(edit, data):
    """`edit(data)` for a target hook, or the target as it is when the
    switch's change is already there (None) or the target's own edit has
    replaced the bytes it expects (ValueError): the target's value wins."""
    try:
        new = edit(data)
    except ValueError:
        return data
    return data if new is None else new


def target_special_stadium(file, data):
    """A PLRESOURCECOMMON.PAC or STADIUM_DATA.TBB target (the editor's
    Facilities or Nations & stadiums tab) with the Special stadium at
    100,000 in its own bytes."""
    import plrcommon
    if norm(file) == norm(COMMON_FILE):
        return hook_or_keep(plrcommon.special_stadium, data)
    if norm(file) == norm(STADIUM_DATA_FILE):
        return hook_or_keep(special_stadium_data, data)
    return data


def file_jobs(f, img, file, edit, packs, entry, why, adopted, already):
    """Only-the-changed-bytes jobs for `edit` of `file` and its copies as
    `entry` in `packs`; a note when a target (`adopted`) has it or it's
    already there."""
    if norm(file) in adopted:
        return [], ["note: %s in the target's %s" % (why.split(":")[0], file)]
    path, data = read_file(f, img, file)
    new = edit(data)
    if new is None:
        return [], ["note: %s already %s" % (file, already)]
    jobs = diff_jobs(path, 0, data, new, why, gap=1)
    for pack in packs:
        jobs += pack_copy_jobs(f, img, pack, entry, file, data, new, why, gap=1)
    return jobs, []


def plan_special_stadium(f, img, adopted=()):
    """Jobs for --mod special-stadium: PLRESOURCECOMMON.PAC and its
    STATIONFILE copy, STADIUM_DATA.TBB and its SIMFILE copies, only the
    changed bytes (facility-tiers and real-grounds write the same tables)."""
    import plrcommon
    why = "special-stadium: the Special stadium holds 100,000"
    jobs, notes = file_jobs(f, img, COMMON_FILE, plrcommon.special_stadium, [STATION_FILE],
                            COMMON_ENTRY, why, adopted, "has the Special stadium at 100,000")
    j, n = file_jobs(f, img, STADIUM_DATA_FILE, special_stadium_data, STADIUM_DATA_PACKS,
                     STADIUM_DATA_ENTRY, why, adopted, "has stadiums 96-101 at 100,000")
    return jobs + j, notes + n


# sponsor-boards: every stadium's 12 advert boards are drawn afresh from
# sponsor logos 1-200, a fixed shuffle per stadium (Nexxus's request,
# 2026-10-30; DOC/LMASTER_MOD.md#stadiums), from a window of the logos
# sorted by their sponsor's fee that slides with the ground's size, so the
# bigger grounds show the bigger sponsors (Nexxus's idea, 2026-12-05). A
# computer club's ground shows its BUILD_STADIUM row's boards (InitStadium
# leaves the match's own empty), and the retail rows use 119 of the logos.
board_fees = None                                         # set by main with --mod sponsor-boards


def read_board_fees(f, img):
    """stadium.board_fees of the image's SIMPRG.REL (the Japanese build's table is found
    through gamever.py, which needs the file under its own name)."""
    import stadium
    import tempfile
    _, rel = read_file(f, img, NEGO_FILE)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "SIMPRG.REL")
        with open(path, "wb") as g:
            g.write(rel)
        return stadium.board_fees(path)


def plan_sponsor_boards(f, img, adopted=()):
    """Jobs for --mod sponsor-boards: the advert bytes of every
    BUILD_STADIUM row (real-grounds writes the rest of some rows)."""
    import stadium
    fees = read_board_fees(f, img)
    return file_jobs(f, img, BUILD_STADIUM_FILE, lambda d: stadium.sponsor_boards(d, fees), [],
                     None, "sponsor-boards: every ground's boards from sponsors of its size",
                     adopted, "has the sponsor boards")


# moving-boards: the last ground's board switches made like the level before
# it, so the moving board bought earlier still shows (LMASTER lite;
# DOC/LMASTER_MOD.md#stadiums). Computer clubs' level-4 grounds show the
# plain boards too, not the LCD set.
def plan_moving_boards(f, img, adopted=()):
    """Jobs for --mod moving-boards: bytes 42-69 of BUILD_STADIUM rows
    96-101 (real-grounds writes other rows, sponsor-boards the advert
    bytes)."""
    import stadium
    return file_jobs(f, img, BUILD_STADIUM_FILE, stadium.moving_boards, [], None,
                     "moving-boards: the last ground shows the moving board", adopted,
                     "has the last ground's boards like the level before")


def target_moving_boards(file, data, old):
    import stadium
    return target_build_stadium(stadium.moving_boards, file, data, old)


# crest-layers: the three short layer tables of EDIT_EMBLEM.TBB mended
# (LMASTER lite; DOC/EMBLEM_DIR.md#the-layer-tables-12143).
EMBLEM_TBB_FILE = "EMBLEM/EDIT_EMBLEM.TBB"


def plan_crest_layers(f, img, adopted=()):
    """Jobs for --mod crest-layers: tables 93, 101 and 105 of EDIT_EMBLEM.TBB."""
    import emblem
    return file_jobs(f, img, EMBLEM_TBB_FILE, emblem.fix_short_layers, [], None,
                     "crest-layers: the crest editor's short layer tables mended", adopted,
                     "has whole layer tables")


def target_crest_layers(file, data):
    """An EDIT_EMBLEM.TBB target (the editor's Crests tab) with the
    crest-layers fix applied to its own bytes."""
    import emblem
    if norm(file) != norm(EMBLEM_TBB_FILE):
        return data
    return emblem.fix_short_layers(data) or data


# random-sponsors: the computer clubs' kits get a main sponsor and a kit
# supplier, drawn again every season (LMASTER classic, full and max, Nexxus's request,
# 2026-11-10, after a poll of players that went 4-0 for it; DOC/UNIFORM_FORMAT.md).
# pwkTeam_GetUnif (0x26e9d8) gives only
# your club a sponsor (PlUnif +4) and a supplier (+5); every other club it
# sets to 0, which shows nothing. Its two `sb $zero` at 0x26ec1c and 0x26ec24
# become a call to code in the LMASTER code segment, which writes
# sponsor 1 + h1 mod 199 and supplier 206 + h2 mod 7 for the club (team id,
# $s1) and the season (pwkGen_Keika, 0x244430: the first year of the season
# less 2006, so it changes at the season's start). A licensed club's kit
# carries its sponsor in the texture, so the switch also unlicenses the 114
# clubs of SRC/kits.csv: their UNIFORM_LIST.TBB rows get flag 1 and a
# generated kit (uniform.apply_kits).
SPONSOR_CAVE, SPONSOR_HOOK, KEIKA = 0xE0000 + 0x300, 0x26EC1C, 0x244430   # CAVE + 0x300
# PlUnif +4 and +5 hold sponsor record numbers (MES category 10000): your club's
# were 74 (a main sponsor, 1-199) and 207 (a supplier: records 206-212 are the
# seven suppliers, Binnonn to Doclla), seen in a PCSX2 state (2026-11-10). The
# first draft wrote supplier 1-6, a sponsor's record, and nothing showed.
SPONSOR_KINDS, SUPPLIER_KINDS, SUPPLIER_FIRST = 199, 7, 206
# Which kits draw the logos: CUniformBuilder::_setup_texture_list (0x2c5340) builds the
# kit's texture list. A kit's loader holds the sponsor logo (SPONSOR_TEXTURE.PAC, type 5,
# CmnTex_005_NNN) and the supplier logo (type 7, CmnTex_007_NNN) for every club, but
# 0x2c54bc-0x2c54d8 sends only team 1 (yours), team 2 (the rival) and the VS teams
# 0x21f-0x22e on to the real lists; every other club gets the default list for both
# slots (0x2c5504). Betis's logos were loaded and discarded there (PCSX2 states of
# 2026-11-10, found by a workflow of investigators; seen to draw on Real Betis). The `beqz`
# at 0x2c54d8 becomes a `j` to a few words in the code segment that send every club but
# the national teams (460-542) to the real lists (0x2c54e0). A national team gets the real
# supplier list and the default sponsor list, so it shows its kit maker and no main sponsor
# (Nexxus, 2026-11-10: national teams should carry no sponsor, but suppliers are fine).
# The earlier try, widening CUniformBuilder::Init's flag $s5 at 0x2c4ab8, only changed
# the keeper kits and is gone.
SPONSOR_GATE_WORD = 0x2C54D8
GATE_CAVE = 0xE0000 + 0x3A0                     # CAVE + 0x3a0, after the sponsors' code
GATE_REAL, GATE_AFTER = 0x2C54E0, 0x2C550C      # the real lists; past the code that picks them
GATE_DEFAULT = 0x2C5504                         # the default lists: where the hooked beqz went
NATIONAL_FIRST, NATIONAL_COUNT = 460, 83
# The places of the executable's code the sponsors' and the logo gate's code hooks or jumps to; the
# Japanese build's are found with gamever.py (`check` lists them).
CLUB_KITS_CODE = (SPONSOR_HOOK, SPONSOR_GATE_WORD, GATE_REAL, GATE_DEFAULT, GATE_AFTER, KEIKA)
# Only the computer clubs (teams 3-459) and the national teams are ever touched (Nexxus's rule,
# 2026-11-19: never your club, the rival or the VS teams, whose sponsors are the game's own;
# a kit-editing freeze in club creation came with the first draft, which widened the gate to
# every team). Team 1, team 2, the VS teams and any other id keep the game's own test.


def sponsor_mults():
    """The three multipliers of the sponsor hash, odd numbers from the LMASTER seed
    (lmseed.py, 0x31031996; they were 0x9E3779B1, 0x85EBCA6B and 0xC2B2AE35 before)."""
    import lmseed
    rng = lmseed.stream("random-sponsors")
    while True:
        mults = tuple(rng.next32() | 1 for _ in range(3))
        if good_sponsor_mults(*mults):
            return mults


@functools.lru_cache(maxsize=None)
def good_sponsor_mults(a, b, c):
    """Whether these multipliers of the sponsor hash spread well: over 20 seasons every
    sponsor and supplier comes up, no club keeps both, and in a tier's slice (12 or 13
    sponsors, sponsortiers.py) a club keeps its sponsor about as rarely as chance (1 in
    12) and has at least 4. LMASTER's own pass; about 1 random seed in 10 doesn't
    (400 tried), most of them leaving clubs with one or two sponsors for good, so such a
    draw is passed over (--reroll)."""
    sponsors, suppliers, kept, clubs = set(), set(), 0, range(3, 460)
    for team in clubs:
        rows = []
        for season in range(20):
            x = (team * a + season * b) & 0xFFFFFFFF
            rows.append((x >> 11, ((x * c & 0xFFFFFFFF) >> 16) % SUPPLIER_KINDS))
        pairs = [(s % SPONSOR_KINDS, k) for s, k in rows]
        sponsors.update(s for s, _ in pairs)
        suppliers.update(k for _, k in pairs)
        if any(p == q for p, q in zip(pairs, pairs[1:])):
            return False
        for size in (12, 13):
            places = [s % size for s, _ in rows]
            if len(set(places)) < 4:
                return False
            kept += sum(p == q for p, q in zip(places, places[1:]))
    return (len(sponsors) == SPONSOR_KINDS and len(suppliers) == SUPPLIER_KINDS
            and kept <= 2 * 19 * len(clubs) // 8)


def sponsor_hash(team, season):
    """(sponsor, supplier) the code in sponsor_cave() writes."""
    a, b, c = sponsor_mults()
    x = (team * a + season * b) & 0xFFFFFFFF
    z = (x * c) & 0xFFFFFFFF
    return 1 + (x >> 11) % SPONSOR_KINDS, SUPPLIER_FIRST + (z >> 16) % SUPPLIER_KINDS


def _at(build, addr):
    """The executable's address `addr` in the build the code is for: PAL's own when `build` is None
    (the emulators of cluberas.py and kiteras.py run PAL's words), else CaveBuild.addr's."""
    return addr if build is None else build.addr(addr)


def sponsor_cave(build=None):
    """The code at SPONSOR_CAVE, as words. Only teams 3-542 (the computer clubs and the national
    teams) get a sponsor and a supplier; any other team that reaches the hook is left as the
    game left it, sponsor 0 and supplier 0. `build` is the CaveBuild of a Japanese disc (its
    pwkGen_Keika is elsewhere)."""
    a, b, c = sponsor_mults()
    guard = _asm(SPONSOR_CAVE, [
        addiu(T0, S1, -3), sltiu(T0, T0, NATIONAL_FIRST + NATIONAL_COUNT - 3),
        ("bnez", T0, "write"), NOP,
        sb(ZERO, 4, S2), sb(ZERO, 5, S2), jr(RA), NOP,
        ("label", "write")])
    body = [addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(V1, 8, SP),
            jal(_at(build, KEIKA)), NOP,
            lui(T0, a >> 16), ori(T0, T0, a & 0xFFFF), mult3(T1, S1, T0),
            lui(T0, b >> 16), ori(T0, T0, b & 0xFFFF), mult3(T2, V0, T0),
            addu(T1, T1, T2),                             # x = team * A + season * B
            srl(T2, T1, 11), addiu(T0, ZERO, SPONSOR_KINDS), divu(T2, T0), mfhi(T2),
            addiu(T2, T2, 1), sb(T2, 4, S2),              # PlUnif +4: the sponsor
            lui(T0, c >> 16), ori(T0, T0, c & 0xFFFF), mult3(T2, T1, T0),
            srl(T2, T2, 16), addiu(T0, ZERO, SUPPLIER_KINDS), divu(T2, T0), mfhi(T2),
            addiu(T2, T2, SUPPLIER_FIRST), sb(T2, 5, S2)]  # +5: the supplier
    # With kit-eras the code goes on to the kit code (it ends with the jr the hook returns by).
    body += [ld(RA, 0, SP), ld(V1, 8, SP), addiu(SP, SP, 0x20),
             j(KIT_CAVE) if kit_eras else jr(RA), NOP]
    out = guard + body
    if sponsor_tiers:                       # the sponsor from the club's tier (sponsortiers.py)
        import sponsortiers
        out = sponsortiers.splice_call(out, SPONSOR_PICK)
    if 4 * len(out) > GATE_CAVE - SPONSOR_CAVE:
        raise ValueError("the sponsors' code outgrows its space")
    return out


def gate_cave(build=None):
    """The words at GATE_CAVE: $v1 is the team id (loaded at 0x2c54bc), $v0 stays as
    the delay slot of the hooked word left it (nonzero for the player, the rival and the VS
    teams: the game's own test). A computer club (3-459) goes to the real lists, a national
    team to the supplier's list only, and every other team keeps the game's own choice."""
    t4, t7 = 12, 15
    out = _asm(GATE_CAVE, [
        addiu(AT, V1, -3), sltiu(AT, AT, NATIONAL_FIRST - 3),
        ("bnez", AT, "real"), NOP,                           # a computer club
        addiu(AT, V1, -NATIONAL_FIRST), sltiu(AT, AT, NATIONAL_COUNT),
        ("bnez", AT, "national"), NOP,                       # a national team
        ("beqz", V0, "default"), NOP,                        # teams 0, 1, 2, the VS teams, the rest:
        ("label", "real"), j(_at(build, GATE_REAL)), NOP,    # the game's own test, as retail
        ("label", "default"), j(_at(build, GATE_DEFAULT)), NOP,
        ("label", "national"),
        lw(t4, 0x50, SP), lw(t4, 4, t4),                     # the sponsor: the default list
        lw(t7, 0x38, SP), lw(t7, 4, t7),                     # the supplier: its own list
        j(_at(build, GATE_AFTER)), NOP])
    if 4 * len(out) > CAVE + 0x400 - GATE_CAVE:
        raise ValueError("the logo gate outgrows its space")
    return out


UNIFORM_FILE, UNIFORM_ENTRY = "PLAYER/UNIFORM_LIST.TBB", "uniform_list.tbb"
UNIFORM_PACKS = ["PRELOAD/SIMFILE%d.PAC" % n for n in range(7)]


def _kit_edit(f, img, tmp):
    """The UNIFORM_LIST edit of random-sponsors: uniform.apply_kits, and with kit-standards also the
    keeper kits' standard (real keeper kits for the licensed clubs it generates, number colours and
    captain's bands for every computer club's keeper kit), which needs the keeper table and the colour
    files from the disc: they are written under `tmp`."""
    import uniform
    if not kit_standards:
        return uniform.apply_kits
    os.makedirs(os.path.join(tmp, "PLAYER"))
    for name in uniform.KEEPER_FILES:
        _, data = read_file(f, img, name)
        with open(os.path.join(tmp, name), "wb") as g:
            g.write(data)
    return lambda blob: uniform.apply_kits(blob, standard=True, player=os.path.join(tmp, "PLAYER"))


def plan_random_sponsors(f, img, adopted=()):
    """Jobs for random-sponsors, part of --mod club-kits: the code segment (shared with the
    third tier), the sponsors' code in it, the two words of pwkTeam_GetUnif
    that call it, and UNIFORM_LIST.TBB with the licensed clubs' generated
    kits (and its SIMFILE copies)."""
    import uniform
    build = CaveBuild(f, img)
    new = words(*sponsor_cave(build))
    off = build.cave_file + SPONSOR_CAVE - CAVE
    held = read_raw(f, img, build.exe, off, len(new))
    gate_new = words(*gate_cave(build))
    gate_held = read_raw(f, img, build.exe, build.cave_file + GATE_CAVE - CAVE, len(gate_new))
    if gate_held == gate_new:
        gate_held = bytes(len(gate_new))
    jobs, notes = word_jobs(f, img, "random-sponsors", code_segment_words(f, img) + [
        (build.exe, off, held if held != new else bytes(len(new)), new,
         "%s 0x%x (the sponsors' code at 0x%x)" % (build.exe, off, SPONSOR_CAVE)),
        sles_word(SPONSOR_HOOK, sb(ZERO, 5, S2), jal(SPONSOR_CAVE),
                  "pwkTeam_GetUnif: call the sponsors' code, not supplier 0"),
        sles_word(SPONSOR_HOOK + 8, sb(ZERO, 4, S2), NOP, "pwkTeam_GetUnif: not sponsor 0"),
        (build.exe, build.cave_file + GATE_CAVE - CAVE, gate_held, gate_new,
         "%s 0x%x (the logo gate's code at 0x%x)" % (build.exe, build.cave_file + GATE_CAVE - CAVE,
                                                    GATE_CAVE)),
        sles_word(SPONSOR_GATE_WORD, beqz(V0, 10), j(GATE_CAVE),
                  "CUniformBuilder::_setup_texture_list: the sponsor and supplier logo lists "
                  "for every club but the national teams, not only teams 1, 2 and the VS teams")])
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        kit_jobs, kit_notes = file_jobs(f, img, UNIFORM_FILE, _kit_edit(f, img, tmp), UNIFORM_PACKS,
                                        UNIFORM_ENTRY,
                                        "random-sponsors: the licensed clubs' kits generated" +
                                        (" and the keeper kits' standard" if kit_standards else ""),
                                        adopted, "has the generated kits")
    return jobs + kit_jobs, notes + kit_notes


def target_random_sponsors(file, data, old):
    """A UNIFORM_LIST.TBB target (the editor's Kits tab) with the generated
    kits in the rows it left as `old` has them."""
    import uniform
    if norm(file) != norm(UNIFORM_FILE):
        return data
    try:
        return uniform.keep_kit_edits(old, data, standard=kit_standards)
    except (ValueError, OSError):
        return data


def target_build_stadium(edit, file, data, old):
    """A BUILD_STADIUM.TBB target (the editor's Stadiums tab) with `edit`
    applied row by row: each row's look and boards the target changed from
    `old`, the file as DAT (or the image) holds it, stay the target's."""
    import stadium
    if norm(file) != norm(BUILD_STADIUM_FILE):
        return data
    try:
        return stadium.keep_edits(old, data, edit(old) or old)
    except ValueError:
        return data


def target_sponsor_boards(file, data, old):
    import stadium
    return target_build_stadium(lambda d: stadium.sponsor_boards(d, board_fees), file, data, old)


# real-grounds: each computer club plays at a ground of its real 2005-06
# capacity, rounded to 5,000, the clubs of one size spread over the stadium
# ids of that size (LMASTER classic, full and max, Nexxus's request, 2026-10-30;
# DOC/LMASTER_MOD.md#stadiums). Its look follows its size more closely than
# the ladder's models do: initteam.real_grounds_build gives ids 102-118 the
# look of the right grounds
# (STADIUM/BUILD_STADIUM.TBB, no copies), real_grounds_stadiums their
# bands, and real_grounds_clubs points each club record at its ground
# (SRC/grounds.csv). Camp Nou goes on 96-101, the Special stadium's ids:
# 100,000 with special-stadium (full and max), the retail 110,000 without
# it (classic).
BUILD_STADIUM_FILE = "STADIUM/BUILD_STADIUM.TBB"
def target_real_grounds(file, data, old):
    """A PLRESOURCESIM.PAC, STADIUM_DATA.TBB or BUILD_STADIUM.TBB target
    (the editor's Clubs, Nations & stadiums or Stadiums tab) with the real
    grounds in its own bytes."""
    import initteam
    if norm(file) == norm(BUILD_STADIUM_FILE):
        return target_build_stadium(initteam.real_grounds_build, file, data, old)
    if norm(file) == norm(SIM_FILE):
        return hook_or_keep(initteam.real_grounds_clubs, data)
    if norm(file) == norm(STADIUM_DATA_FILE):
        return hook_or_keep(initteam.real_grounds_stadiums, data)
    return data


def plan_real_grounds(f, img, adopted=()):
    """Jobs for --mod real-grounds: the club records in PLRESOURCESIM.PAC
    and its SIMLOCALMEM copies, ids 102-118 in STADIUM_DATA.TBB and its
    SIMFILE copies, only the changed bytes (overseas-bases and
    special-stadium write the same files)."""
    import initteam
    why = "real-grounds: clubs at grounds of their real size"
    jobs, notes = file_jobs(f, img, SIM_FILE, initteam.real_grounds_clubs, LIST_PACKS,
                            SIM_ENTRY, why, adopted, "has the real grounds")
    j, n = file_jobs(f, img, STADIUM_DATA_FILE, initteam.real_grounds_stadiums,
                     STADIUM_DATA_PACKS, STADIUM_DATA_ENTRY, why, adopted,
                     "has stadiums 102-118 at their bands")
    j2, n2 = file_jobs(f, img, BUILD_STADIUM_FILE, initteam.real_grounds_build, [], None, why,
                       adopted, "has stadiums 102-118 built like bigger grounds")
    return jobs + j + j2, notes + n + n2


def word_jobs(f, img, switch, words):
    """Jobs for a switch that rewrites known words: (file, offset, old, new,
    label) each, offsets into the file. All already new is a note; words
    already new are left alone (a disc from an earlier version of the
    switch); any word holding neither is refused."""
    if img.kind != "disc image":
        raise ValueError("%s patches the game's code, so it needs the whole disc image, "
                         "not %s" % (switch, img.kind))
    if img.port is not None:
        for file, off, old, _, _ in words:
            img.port.expect(f, file, off, old)
    held = [read_at(f, img, file, off, len(old)) for file, off, old, _, _ in words]
    if img.port is not None:
        words = [(file, off) + port_calls(h, old, new) + (label,)
                 for h, (file, off, old, new, label) in zip(held, words)]
        words = [(file, off) + (img.port.addresses(h, old, new) if norm(file) == norm(
            PAL_EXE_FILE) else (old, new)) + (label,)
                 for h, (file, off, old, new, label) in zip(held, words)]
    if all(h == new for h, (_, _, _, new, _) in zip(held, words)):
        return [], ["note: %s is already applied" % switch]
    jobs = []
    for h, (file, off, old, new, label) in zip(held, words):
        if h == new:
            continue
        if h != old:
            raise ValueError("%s: %s doesn't hold the expected bytes; not the retail disc?"
                             % (switch, label))
        jobs.append(Job(file, off, new, label, switch))
    return jobs, []


def port_calls(held, old, new):
    """(old, new) for another build: where `held` differs from `old` only in
    jal targets (functions sit elsewhere there), old takes held's targets
    and each jal in `new` to one of old's functions calls it there."""
    if len(held) != len(old) or len(old) % 4 or len(new) % 4:
        return old, new
    hw = struct.unpack("<%dI" % (len(held) // 4), held)
    ow = struct.unpack("<%dI" % (len(old) // 4), old)
    calls = {}
    for h, o in zip(hw, ow):
        if h == o:
            continue
        if h >> 26 != 3 or o >> 26 != 3 or calls.get(o, h) != h:
            return old, new
        calls[o] = h
    if not calls:
        return old, new
    nw = struct.unpack("<%dI" % (len(new) // 4), new)
    return held, struct.pack("<%dI" % len(nw), *(calls.get(w, w) for w in nw))


def sles_word(addr, old, new, what):
    """A word of SLES_541.51 at address `addr` (the file is 0xff000 before)."""
    return (SLES_FILE, addr - 0xff000, struct.pack("<I", old), struct.pack("<I", new),
            "%s 0x%x (%s)" % (SLES_FILE, addr, what))


def sles_words(addr, old, new, what):
    """Consecutive words of SLES_541.51 from address `addr`, as one word_jobs entry."""
    return (SLES_FILE, addr - 0xff000, struct.pack("<%dI" % len(old), *old),
            struct.pack("<%dI" % len(new), *new), "%s 0x%x (%s)" % (SLES_FILE, addr, what))


def simprg_word(off, old, new, what):
    return (NEGO_FILE, off, struct.pack("<I", old), struct.pack("<I", new),
            "%s 0x%x (%s)" % (NEGO_FILE, off, what))


# wider-tickets: ticket prices up to 480 (£80) on both ticket screens, and a
# ticket demand table (pwkUnkei_GetTicketHosei 0x2719c8) that covers them:
# 21 rows, the price thresholds at 0x556120 (300 down to 60 in 12s) and the
# s32 rows at 0x556250 (11 budget columns each). The new thresholds run 480
# down to 60 in 21s. Rows up to 300 are the old curve read at the new
# threshold (linear between the old rows); above it, crowds fall as
# (300 / price)^TICKET_FALL, so 480 draws half of 300's crowd.
TICKET_ROWS, TICKET_COLS = 21, 11
TICKET_THRESHOLDS, TICKET_TABLE = 0x556120, 0x556250
TICKET_MAX, TICKET_MAX_NEW, TICKET_MIN = 300, 480, 60
TICKET_FALL = 1.4748                # log 2 / log 1.6


def ticket_tables(old_t, old_r):
    """(new thresholds, new rows) as bytes, from the retail executable's
    thresholds and rows; ValueError if they aren't the retail ones."""
    if list(struct.unpack("<%di" % TICKET_ROWS, old_t)) != \
            [TICKET_MAX - 12 * i for i in range(TICKET_ROWS)]:
        raise ValueError("SLES 0x%x: not the retail ticket thresholds" % TICKET_THRESHOLDS)
    rows = [struct.unpack_from("<%di" % TICKET_COLS, old_r, 4 * TICKET_COLS * i)
            for i in range(TICKET_ROWS)]
    step = (TICKET_MAX_NEW - TICKET_MIN) // (TICKET_ROWS - 1)
    new_t = [TICKET_MAX_NEW - step * i for i in range(TICKET_ROWS)]

    def demand(price, c):
        if price >= TICKET_MAX:
            return rows[0][c] * (TICKET_MAX / price) ** TICKET_FALL
        i = (TICKET_MAX - price) // 12                  # old row at or above the price
        hi, lo = TICKET_MAX - 12 * i, TICKET_MAX - 12 * (i + 1)
        if price == hi or i + 1 >= TICKET_ROWS:
            return rows[i][c]
        return rows[i][c] + (rows[i + 1][c] - rows[i][c]) * (hi - price) / (hi - lo)

    new_r = b"".join(struct.pack("<%di" % TICKET_COLS,
                                 *[max(1, round(demand(p, c))) for c in range(TICKET_COLS)])
                     for p in new_t)
    return struct.pack("<%di" % TICKET_ROWS, *new_t), new_r


def plan_wider_tickets(f, img):
    """Jobs for --mod wider-tickets."""
    if img.kind != "disc image":
        raise ValueError("wider-tickets patches SLES_541.51, so it needs the whole disc "
                         "image, not %s" % img.kind)
    old_t = read_at(f, img, SLES_FILE, TICKET_THRESHOLDS - EXE_BASE, 4 * TICKET_ROWS)
    old_r = read_at(f, img, SLES_FILE, TICKET_TABLE - EXE_BASE, 4 * TICKET_ROWS * TICKET_COLS)
    if struct.unpack_from("<i", old_t)[0] == TICKET_MAX_NEW:
        return [], ["note: wider-tickets is already applied"]
    new_t, new_r = ticket_tables(old_t, old_r)
    words = [
        simprg_word(0x3ef98, 0x2403012c, 0x240301e0, "plan screen: ticket price up to 480"),
        simprg_word(0x3d1e4, 0x2404012c, 0x240401e0, "ticket set screen: up to 480"),
        (SLES_FILE, TICKET_THRESHOLDS - 0xff000, old_t, new_t,
         "%s 0x%x (ticket demand price thresholds)" % (SLES_FILE, TICKET_THRESHOLDS)),
        (SLES_FILE, TICKET_TABLE - 0xff000, old_r, new_r,
         "%s 0x%x (ticket demand table)" % (SLES_FILE, TICKET_TABLE)),
    ]
    return word_jobs(f, img, "wider-tickets", words)


# dearer-ads: the ad budget buys half as much per pound, up to twice the old
# maximum, so the full effect costs 60,000,000 (£10,000,000) a season. The
# plan screen's maximum (SIMPRG 0x3eec0), the popularity divisor (0x268ce0,
# 600,000 -> 1,200,000) and the ticket demand table's column step (0x2719e0
# and 0x271a88, 3,000,000 -> 6,000,000, with the interpolation's 1/100th of
# a step at 0x271aa0, 30,000 -> 60,000, which needs ori to fit).
DEARER_ADS = (
    simprg_word(0x3eec0, 0x3c0301c9, 0x3c030393, "plan screen: ad budget up to 60,000,000"),
    simprg_word(0x3eec4, 0x3463c380, 0x34638700, "plan screen: ad budget up to 60,000,000"),
    sles_word(0x268ce0, 0x3c030009, 0x3c030012, "popularity: budget / 1,200,000"),
    sles_word(0x268ce4, 0x346327c0, 0x34634f80, "popularity: budget / 1,200,000"),
    sles_word(0x2719e0, 0x3c05002d, 0x3c05005b, "ticket demand: a column per 6,000,000"),
    sles_word(0x2719e4, 0x34a5c6c0, 0x34a58d80, "ticket demand: a column per 6,000,000"),
    sles_word(0x271a88, 0x3c05002d, 0x3c05005b, "ticket demand: a column per 6,000,000"),
    sles_word(0x271a8c, 0x34a5c6c0, 0x34a58d80, "ticket demand: a column per 6,000,000"),
    sles_word(0x271aa0, 0x24057530, 0x3405ea60, "ticket demand: interpolation step 60,000"),
)


def plan_dearer_ads(f, img):
    """Jobs for --mod dearer-ads."""
    return word_jobs(f, img, "dearer-ads", DEARER_ADS)


# sponsor-fees and tv-fees cut the big amounts only: up to INCOME_KEEP
# (£2,000,000; amounts are paid x 100 in the stored unit) an amount stays,
# above it half of the rest goes. The sponsors are 212 records of 0x48 at
# SIMPRG.REL 0x23d978, ids 1-212 (plSponsor_GetDb 0x160dc0), with fees at
# +0x14 and +0x18; the TV offers are 19 records of 0x1c at 0x241780 with
# the base at +0x8 (DOC/ECONOMY.md). Each table's mark is one fee before
# and after. The BIG-BANG records (201-205) are the rival's own companies
# and stay retail (Nexxus's rule, 2026-12-05: the rival is never touched).
INCOME_KEEP = 120000
INCOME_SKIP = {"sponsor-fees": range(201, 206)}


def income_cut(value):
    return value if value <= INCOME_KEEP else INCOME_KEEP + (value - INCOME_KEEP) // 2


# name: (offset, record size, first id, records, fee offsets, mark offset, retail mark)
INCOME_TABLES = {
    "sponsor-fees": (0x23d978, 0x48, 1, 212, (0x14, 0x18), 0x48 + 0x14, 1350000),
    "tv-fees": (0x241780, 0x1c, 0, 19, (0x8,), 0x1c * 17 + 0x8, 3000000),
}


def income_table(data, switch):
    """(old, new) bytes of the switch's table, from `data`, its records as
    SIMPRG.REL holds them from the table's start; None when it is already
    cut; ValueError when it is neither."""
    off, size, first, count, fields, mark, retail = INCOME_TABLES[switch]
    held = struct.unpack_from("<i", data, mark)[0]
    if held == income_cut(retail):
        return None
    if held != retail:
        raise ValueError("%s: SIMPRG.REL 0x%x holds %d, expected %d; not the retail overlay?"
                         % (switch, off + mark, held, retail))
    start, end = size * first, size * (first + count)
    new = bytearray(data[start:end])
    skip = INCOME_SKIP.get(switch, ())
    for i in range(count):
        if first + i in skip:
            continue
        for field in fields:
            at = size * i + field
            value = struct.unpack_from("<i", new, at)[0]
            if value > 0:
                struct.pack_into("<i", new, at, income_cut(value))
    return data[start:end], bytes(new)


def plan_income(f, img, switch, why):
    if img.kind != "disc image":
        raise ValueError("%s patches DLL/SIMPRG.REL, so it needs the whole disc image, not %s"
                         % (switch, img.kind))
    off, size, first, count = INCOME_TABLES[switch][:4]
    data = read_at(f, img, NEGO_FILE, off, size * (first + count))
    got = income_table(data, switch)
    if got is None:
        return [], ["note: %s is already applied" % switch]
    old, new = got
    return diff_jobs(NEGO_FILE, off + size * first, old, new, why), []


def plan_sponsor_fees(f, img):
    """Jobs for --mod sponsor-fees."""
    return plan_income(f, img, "sponsor-fees",
                       "sponsor-fees: sponsor fees over £2M lose half the rest")


def plan_tv_fees(f, img):
    """Jobs for --mod tv-fees."""
    return plan_income(f, img, "tv-fees", "tv-fees: TV offers over £2M lose half the rest")


# season-demand halves season-ticket demand: pwkUnkei_GetExpectSeat divides
# by the float 60,000,000 (SLES 0x272a10/0x272a14, lui/ori); 120,000,000
# only changes the lui. The ticket forecast and match crowds don't use it.
SEASON_DEMAND = (
    sles_word(0x272a10, 0x3c014c64, 0x3c014ce4, "season tickets: demand / 120,000,000"),
)


def plan_season_demand(f, img):
    """Jobs for --mod season-demand."""
    return word_jobs(f, img, "season-demand", SEASON_DEMAND)


# --- the balance switches (DOC/LMASTER_MOD.md#improvements) --------------------

# injury-odds: worse injuries about twice as common. judgeKegaKind (SLES
# 0x21a068) picks the kind from a 9-byte row of percentages (kinds 0-8) of
# the practice (0x532c28) or match (0x532c90) table, 11 rows by fatigue.
# Each row's kinds 4-8 (six months or longer) double, to at least
# INJURY_FLOOR of a row (a rested player can get one too), all of it added
# to kind 4 where the row had none. The extra comes off kind 3, then kind 0,
# so each row keeps its total (100, and 99 in practice row 10).
# A match turns a light report's kinds 3+ into kind 0 and a heavy report's
# kinds 0-2 into kind 3 (SIMPRG.REL 0x163638), so taking from those two
# leaves light match injuries as they were.
INJURY_TABLES = (0x532c28, 0x532c90)        # practice, match
INJURY_KINDS, INJURY_ROWS = 9, 11
INJURY_FLOOR = {0x532c28: 2, 0x532c90: 5}


def injury_odds(tables):
    """[(address, old bytes, new bytes)] of the two kind tables, from
    {address: bytes} as the retail executable holds them; ValueError if a
    table isn't the retail one."""
    out = []
    for addr in INJURY_TABLES:
        old = tables[addr]
        new = bytearray()
        for r in range(INJURY_ROWS):
            row = list(old[INJURY_KINDS * r:INJURY_KINDS * (r + 1)])
            long_before = sum(row[4:])
            for k in range(4, INJURY_KINDS):
                row[k] *= 2
            row[4] += max(0, INJURY_FLOOR[addr] - sum(row[4:]))
            extra = sum(row[4:]) - long_before
            for k in (3, 0):
                take = min(extra, row[k])
                row[k] -= take
                extra -= take
            if extra:
                raise ValueError("SLES 0x%x row %d: no room for the longer injuries" % (addr, r))
            new += bytes(row)
        out.append((addr, old, bytes(new)))
    return out


INJURY_ODDS_MARK = (0x532c90 + 4, 0, 5)     # match row 0, kind 4: retail, new


def plan_injury_odds(f, img):
    """Jobs for --mod injury-odds."""
    if img.kind != "disc image":
        raise ValueError("injury-odds patches SLES_541.51, so it needs the whole disc image, "
                         "not %s" % img.kind)
    tables = {a: read_at(f, img, SLES_FILE, a - EXE_BASE, INJURY_KINDS * INJURY_ROWS)
              for a in INJURY_TABLES}
    addr, retail, new = INJURY_ODDS_MARK
    if tables[INJURY_TABLES[1]][addr - INJURY_TABLES[1]] == new:
        return [], ["note: injury-odds is already applied"]
    words = [(SLES_FILE, a - 0xff000, old, new, "%s 0x%x (%s injury kind table)" % (
        SLES_FILE, a, "practice" if a == INJURY_TABLES[0] else "match"))
             for a, old, new in injury_odds(tables)]
    return word_jobs(f, img, "injury-odds", words)


# injury-lines: the "two months" and "nine months" condition lines, cut
# before both releases. plPinfo_KegaRecoverDaysChno (SLES 0x216dc8) gives
# a heavy injury chno 4, 5, 7, 8 or 9 below 6,000, 10,000, 16,000, 25,000
# and above, and the screen shows message chno + 1 of category 200, so 4
# and 7 never show. Its heavy ladder (0x216e14, 15 words) becomes a count:
# 9 less one for each threshold the value is under, so below 4,000 is 3
# (two months) and 10,000-12,499 is 6 (nine months). A new heavy injury
# of kind 3 is 4,000-6,000, so "two months" shows while it heals until it
# turns light; one of kind 5 starts at 10,001 and shows "nine months" up
# to 12,500. The branch at 0x216e10 to "not injured" (0x216e50, which
# sets 0) runs the first word in its delay slot, which is harmless there.
INJURY_LINES_AT = 0x216e14
INJURY_LINES_OLD = (0x2a221770, 0x1440000e, 0x24020004, 0x2a222710, 0x1440000b, 0x24020005,
                    0x2a223e80, 0x10400003, 0x2a2461a8, 0x10000006, 0x24020007, 0x24030008,
                    0x24020009, 0x10000002, 0x0064100b)
INJURY_LINES_STEPS = (4000, 6000, 10000, 12500, 16000, 25000)
INJURY_LINES_NEW = ((0x24020009,)                            # addiu $v0, $zero, 9
                    + sum(((0x2a240000 | t,                  # slti  $a0, $s1, t
                            0x00441023)                      # subu  $v0, $v0, $a0
                           for t in INJURY_LINES_STEPS), ())
                    + (0x10000002,                           # b     0x216e54
                       0x00000000))                          # nop
# The English text of messages 4 and 7 is on the disc; French, German,
# Italian and Spanish hold "See Let's Make revised text 0425". The new
# lines follow their neighbours (messages 5 and 8) and fit the placeholders'
# bytes, so the files keep their sizes. Their copies are in three PRELOAD
# packs per language.
INJURY_CATEGORY, INJURY_PLACEHOLDER = 200, "See Let's Make revised text 0425"
INJURY_TEXT = {2: ("Blessure grave. 2 mois de soins.", "Blessure grave. 9 mois de soins."),
               3: ("Schwere Verletzung - 2 Monate.", "Schwere Verletzung - 9 Monate."),
               4: ("Infortunio grave: 2 mesi di cure", "Infortunio grave: 9 mesi di cure"),
               5: ("Lesión grave: 2 meses de cura.", "Lesión grave: 9 meses de cura.")}
INJURY_TEXT_IDS = (4, 7)
INJURY_TEXT_PACKS = {n: ["PRELOAD/%s%d.PAC" % (p, n)
                         for p in ("SIMFILE", "TACTICSLARGE", "TACTICSMATCHLARGE")]
                     for n in INJURY_TEXT}


def fix_injury_lines(data):
    """A 200_<lang>.mbb (bytes) with messages 4 and 7 in its own language, the
    same size; None when it doesn't hold the placeholders (English, or
    already fixed)."""
    import mbb
    m = mbb.Mbb(data, "%d.mbb" % INJURY_CATEGORY)
    if m.category != INJURY_CATEGORY:
        raise ValueError("not a %d_<lang>.mbb" % INJURY_CATEGORY)
    if m.lang not in INJURY_TEXT:
        return None
    marker = mbb.encode(INJURY_PLACEHOLDER, m.lang)
    ids = [rid for rid, _ in m.records]
    for rid, text in zip(INJURY_TEXT_IDS, INJURY_TEXT[m.lang]):
        k = ids.index(rid)
        if m.records[k][1] != marker:
            return None
        m.records[k] = (rid, mbb.encode(text, m.lang))
    return m.build(len(data))


def target_injury_lines(file, data):
    """A MES.PAC target with the injury lines in its own 200 files."""
    if norm(file) != norm(MES_FILE):
        return data
    out = bytearray(data)
    for name, (off, size) in mes_entries(data).items():
        if name in {"%d_%d.mbb" % (INJURY_CATEGORY, n) for n in INJURY_TEXT}:
            new = fix_injury_lines(data[off:off + size])
            if new is not None:
                out[off:off + size] = new
    return bytes(out)


def plan_injury_lines(f, img, adopted=()):
    """Jobs for --mod injury-lines: the condition-line ladder, and the text
    in MES.PAC and its PRELOAD copies (or in a MES.PAC target, `adopted`)."""
    words = [(SLES_FILE, INJURY_LINES_AT - 0xff000,
              struct.pack("<15I", *INJURY_LINES_OLD), struct.pack("<15I", *INJURY_LINES_NEW),
              "%s 0x%x (injury condition lines)" % (SLES_FILE, INJURY_LINES_AT))]
    jobs, notes = word_jobs(f, img, "injury-lines", words)
    if norm(MES_FILE) in adopted:
        return jobs, notes + ["note: injury-lines: put the text in the target's %s" % MES_FILE]
    why = "injury-lines: the two-month and nine-month lines"
    e = img.entry(MES_FILE)
    entries = mes_entries(read_at(f, img, e.path, 0, struct.unpack_from(
        "<I", read_at(f, img, e.path, 0, 4))[0]))
    for n, packs in INJURY_TEXT_PACKS.items():
        name = "%d_%d.mbb" % (INJURY_CATEGORY, n)
        off, size = entries[name]
        data = read_at(f, img, e.path, off, size)
        new = fix_injury_lines(data)
        if new is None:
            continue
        jobs += diff_jobs(e.path, off, data, new, why)
        for pack in packs:
            jobs += pack_copy_jobs(f, img, pack, name, "%s#%s" % (MES_FILE, name), data, new, why)
    return jobs, notes


# --- the travelling salesman's items (DOC/EVSDATABIN_FORMAT.md#the-salesmans-items)

# An item's follow-up event (handler type 34, CEvsJob_SuccessSales
# SIMPRG.REL 0x132318) sets the flag paired with it at 0x1d8c98; its "worn
# off" event, 8 turns later (check type 58, pairs at 0x1d9288), clears it
# (CEvsJob_EndSales, pairs at 0x1d8cc8). At kick-off 0x2102d0 (SLES) gives
# your squad the boost of the highest flag set, through the jump table at
# 0x5313c0. Flag 336, abilities 59-63, has no event, and two boosts don't
# match their text. The fix (Nexxus's choice, 2026-10-31), in two switches
# since 2026-12-05 (Nexxus's choice), as only the coach's part stores
# something the retail disc can't undo:
# - salesman-coach (full and max): the special training coach's follow-up
#   (event 190, which only rests the squad) runs SuccessSales and sets 336;
#   event 188, the temporary coach's "has waned", comes 8 turns later and
#   clears it (with the lecturer's 335, whose end it already is). The event
#   flags are saved, and the retail disc never clears 336, so a career saved
#   in those 8 turns would keep the boost for good there: not lite's;
# - salesman-items (lite), the two items, code only:
# - the Lead-Spike Boots (334) get the strength boost (abilities 24, 10, 25)
#   the headphones had;
# - the Football Theory Headphones (333) get the mental abilities 26-32, in
#   code written over the crosses boost (0x2105d0), which nothing else uses.
SALESMAN_TABLES = (                        # SIMPRG.REL offset, old words, new words
    (0x1d8cc0, (336, 0), (336, 190)),      # SuccessSales: flag 336 <- event 190
    (0x1d8cf0, (336, 0), (336, 188)),      # EndSales: flag 336 <- event 188
    (0x1d92a8, (188, 186, 0, 0), (188, 186, 188, 190)),   # check 58: 188 after 190
)
SALESMAN_CASES = (0x5313c8, (0x2104e0, 0x2105d0), (0x2105d0, 0x2104e0))   # flags 333, 334
SALESMAN_MENTAL_AT = 0x2105d0
SALESMAN_MENTAL_OLD = (
    0x24020006, 0x2663002a, 0x02221018, 0x26700020, 0x3c013ecc, 0x3421cccd, 0x4481a000,
    0x0000902d, 0x00439821, 0x00000000, 0x12000003, 0x0000102d, 0x86020000, 0x000217c2,
    0x5440000c, 0x26520001, 0x96620000, 0x0200202d, 0x44820000, 0x00000000, 0x46800020,
    0x46140002, 0x46000064, 0x44060800, 0x0c09180a, 0x0220282d, 0x26520001, 0x267302a0,
    0x2a420019, 0x1440ffec, 0x261002a0, 0x10000059, 0x7bb00090)
SALESMAN_MENTAL_NEW = (
    0x3c013ecc, 0x3421cccd,                # lui/ori $at, 0.4
    0x4481a000,                            # mtc1 $at, $f20
    0x26700020,                            # addiu $s0, $s3, 0x20: squad slot 0's PlPinfo
    0x267441c0,                            # addiu $s4, $s3, 0x41c0: past slot 24
    0x86020000,                            # outer: lh $v0, 0($s0), the player id
    0x04400010,                            # bltz $v0, next: an empty slot
    0x2411001a,                            # addiu $s1, $zero, 26
    0x261200a6,                            # addiu $s2, $s0, 0xa6: ability 26's exp
    0x96420000,                            # inner: lhu $v0, 0($s2)
    0x44820000, 0x00000000,                # mtc1 $v0, $f0; nop
    0x46800020, 0x46140002, 0x46000064,    # cvt.s.w; mul.s by 0.4; cvt.w.s $f1
    0x44060800,                            # mfc1 $a2, $f1
    0x0200202d,                            # move $a0, $s0
    0x0c09180a,                            # jal pwkGUtl_AddExp
    0x0220282d,                            # move $a1, $s1
    0x26310001,                            # addiu $s1, $s1, 1
    0x2a220021,                            # slti $v0, $s1, 33: through ability 32
    0x1440fff3,                            # bnez $v0, inner
    0x26520006,                            # addiu $s2, $s2, 6
    0x261002a0,                            # next: addiu $s0, $s0, 0x2a0
    0x1614ffec, 0x00000000,                # bne $s0, $s4, outer; nop
    0x1000005e, 0x7bb00090,                # b 0x2107b4 with the epilogue's first word
    0, 0, 0, 0, 0)
EVENT_FILE, EVENT_ENTRY = "EVENT/EVSDATABIN_EVENT.BIN", "EvsDataBin_EVENT.bin"
EVENT_PACKS = ["PRELOAD/SIMFILE%d.PAC" % n for n in range(7)]
EVENT_SIZE = 272
SALESMAN_EVENT = 190                       # +0x08, the handler type: 0 -> 34
SALESMAN_HANDLER = (0, 34)


def plan_salesman_items(f, img):
    """Jobs for --mod salesman-items: the spikes' and the headphones' boosts
    (code only; the flags stay the retail ones)."""
    at, old, new = SALESMAN_CASES
    words = [(SLES_FILE, at - 0xff000, struct.pack("<2I", *old), struct.pack("<2I", *new),
              "%s 0x%x (salesman boosts for flags 333, 334)" % (SLES_FILE, at))]
    words.append((SLES_FILE, SALESMAN_MENTAL_AT - 0xff000,
                  struct.pack("<33I", *SALESMAN_MENTAL_OLD),
                  struct.pack("<33I", *SALESMAN_MENTAL_NEW),
                  "%s 0x%x (the headphones' mental boost)" % (SLES_FILE, SALESMAN_MENTAL_AT)))
    return word_jobs(f, img, "salesman-items", words)


def target_salesman_coach(file, data):
    """An event table written whole by another switch (cut-scenes) with the
    coach's follow-up's handler type set; any other file, or a table that
    has it already, as it is."""
    if norm(file) != norm(EVENT_FILE):
        return data
    at = SALESMAN_EVENT * EVENT_SIZE + 8
    if struct.unpack_from("<I", data, at)[0] != SALESMAN_HANDLER[0]:
        return data
    return data[:at] + struct.pack("<I", SALESMAN_HANDLER[1]) + data[at + 4:]


def plan_salesman_coach(f, img, adopted=()):
    """Jobs for --mod salesman-coach: the flag tables for flag 336, and the
    coach's follow-up in the event table and its SIMFILE copies (by
    target_salesman_coach instead when another switch writes the table whole)."""
    words = [(NEGO_FILE, off, struct.pack("<%dI" % len(old), *old),
              struct.pack("<%dI" % len(new), *new), "%s 0x%x (salesman flag table)"
              % (NEGO_FILE, off)) for off, old, new in SALESMAN_TABLES]
    jobs, notes = word_jobs(f, img, "salesman-coach", words)
    if norm(EVENT_FILE) in adopted:
        return jobs, notes
    why = "salesman-coach: the coach's follow-up sets its flag"
    path, data = read_file(f, img, EVENT_FILE)
    at = SALESMAN_EVENT * EVENT_SIZE + 8
    held = struct.unpack_from("<I", data, at)[0]
    if held == SALESMAN_HANDLER[1]:
        return jobs, notes
    if held != SALESMAN_HANDLER[0] or struct.unpack_from("<I", data, at - 8)[0] != SALESMAN_EVENT:
        raise ValueError("salesman-coach: %s's event %d has handler type %d, expected %d; "
                         "not the retail table?" % (EVENT_FILE, SALESMAN_EVENT, held,
                                                    SALESMAN_HANDLER[0]))
    new = data[:at] + struct.pack("<I", SALESMAN_HANDLER[1]) + data[at + 4:]
    jobs += diff_jobs(path, 0, data, new, why)
    for pack in EVENT_PACKS:
        jobs += pack_copy_jobs(f, img, pack, EVENT_ENTRY, EVENT_FILE, data, new, why)
    return jobs, notes


# --- cut-scenes (DOC/EVSDATABIN_FORMAT.md#dialogue-categories) ----------------
# Dialogue categories cut before both releases, each played by a new EVENT
# record after the 382 retail ones (Nexxus's choice, 2026-12-18: all the scenes
# the game has no version of, full and up). Each record is a copy of record
# 301 (a plain secretary notice, handler type 6) with its own message, moment
# and conditions; its text is SRC/cutscenes.csv, in the five European
# languages. The game's 382 is a constant in four places (SIMPRG.REL: the
# scan's loop 0x12dfbc, the record getter's clamp 0x12e014, the id check
# 0x12e378 and the slot map's clamp 0x12e6f0), which take the new count.
# Each record also needs its "last requested" slot. The save writes all 384
# slots of the EVENT area (EvData + 0xc08, 382 used), all 384 of NEWS's and
# all 512 of MAIL's (EvData + 0x2408, 444 used), so records 382 and 383 use
# the EVENT area's last two and records 384 on go to MAIL's spare slots from
# EvData + 0x31e8: index * 8 + 0x19e0 from the EVENT cell. Two places turn
# an index into a slot: the slot map (0x12e670, whose EVENT path's
# `b 0x12e738` at 0x12e6fc becomes a jal) and CheckCondition (0x12d5b0's
# `sll $v1, $s2, 3`, a jal too); both reach CUT_CAVE, which returns the
# offset in $v1 (the slot map's return skips the shared sll at 0x12e738).
# Neither word is a relocation site, and the jal into the executable's code
# segment is as team-stats' (TS_BODY_HOOK). The retail disc never runs the
# new records and never reads or writes those slots, so a career's save
# stays retail both ways. On the Japanese release (cut_layout) every hook
# and table is the same code at another offset, found with gamever, except
# check type 104's per-player test: that build runs it as a loop over the
# squad (SIMPRG.REL 0x13fdb0), so its flag-10 `b` and its flag-14 record
# (`move $s0, $zero; movn $s0, $s2, $v0`, $s2 holding 376's request) are
# found by their own words, and the routines behind them are PAL's.
CUT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cutscenes.csv")
CUT_RETAIL = 382                           # EVENT records on the retail disc
CUT_BASE = 301                             # the record each new one copies
CUT_SLOTS_EVENT = 384                      # slots in the EVENT area, all saved
CUT_SLOT_SHIFT = 0x19E0                    # MAIL spare slots - the EVENT area's end
# (category, {record offset: value}): +0x68 timing, +0x6c weight, +0x70 once
# only, +0x78 cooldown class, +0x80 season pattern, +0x84 date pattern A
# (the month), +0x88 date pattern B (the turn of the month), +0xa4 the
# extra date rule's argument (record 301's 18 off), +0xb0 chance %.
# Pattern rows 1-20 each hold one column (SIMPRG.REL 0x1d88a0).
CUT_SCENES = (
    (35658, CUT_BASE, {0x68: 4, 0x6C: 100, 0x84: 5, 0x88: 1, 0xA4: 0, 0xB0: 100}),
    # June, the season's last month, next: the first turn of May, every season. The
    # cut text spoke of an off-season without training; June has none, so the line
    # says what June brings (Nexxus's report, 2026-12-18)
    (35666, CUT_BASE, {0x68: 4, 0x6C: 100, 0x70: 1, 0x80: 1, 0x84: 10, 0x88: 1, 0xA4: 0, 0xB0: 100}),
    # the Facilities Dept.: the first turn of October in the first season, once
    (35674, 130, {0x68: 4, 0x90: 2}),
    # two players hurt in today's match: record 130's copy (the manager, check type 0,
    # condition kind 54) for exactly 2, at the turn start as the single notices 128/129
    (35908, 309, {0x74: 0, 0xD8: 0, 0x9C: 280}),
    # the agent's later visits: record 309's copy (check type 95, handler 58) that needs
    # flag 280 (CUT_AGENT_FLAG), which 309 sets on its first visit
    (35920, 376, {}),
    # back from a final stage his nation lost in the final: record 376's copy (chance 0,
    # so only CUT_NT_PICK queues it), for a player with player flag 12 (CUT_NT_RUNNER)
    (35916, 376, {}),
    # back from the qualifiers his nation came through: record 376's copy too, which
    # only CUT_NT_QUAL queues, in place of 347's
)
# The records each new one copies, with the handler type the retail one has
CUT_BASES = {CUT_BASE: 6, 130: 6, 309: 58, 376: 67}
# The agent's first visit (record 309) sets event flag 280 when its scene runs
# (EVS::CEvsManager::exec 0x12ad38 builds the job, 0x12d758 sets +0xd8), after the
# scan that queued it, and is barred by it (+0x74); the copy needs it (+0x9c). No
# record, flag table or constant argument of the PAL code names flag 280 (it sits in
# 267-288, which nothing names). An event flag is cleared when an event module of
# the timing its row of 0x1d82e0 holds ends (0x12a348, from the module's destructor
# 0x6b94; flag 280's row holds 4, the turn start), so the row takes 0x7fff, a timing
# no module has (the tables' timings run 0-21 and the factories' to 24), and the
# flag stays set. It is saved with the others (block 0 + 0x49b0).
CUT_AGENT_FLAG = 280
CUT_FLAG_GROUPS = 0x1D82E0                 # SIMPRG.REL: each flag's clearing timing, 342 words
CUT_AGENT_GROUP = (4, 0x7FFF)              # flag 280's row: retail, the switch's
# Retail records cut with them: the notices of three injured players, which the
# retail disc never plays (timing -1) since their variables for the second and
# third player were stubs. (record, message, {offset: (retail value, new value)})
CUT_RETAIL_EDITS = (
    (127, 35670, {0x68: (-1, 21)}),        # three hurt in training: at timing 21, as 125/126
    (130, 35673, {0x68: (-1, 4)}),         # three hurt in a match: at the turn start, as 128/129
    (309, 35907, {0x74: (0, 280), 0xD8: (0, 280)}),   # the agent's first visit, once
)
CUT_COUNT = CUT_RETAIL + len(CUT_SCENES)
CUT_CAVE = 0xE0000 + 0xC3E0                # CAVE + 0xc3e0: 8 words, after the training plan's table
CUT_LIMITS = (                             # (SIMPRG offset, retail word, immediate cleared)
    (0x12DFBC, 0x2A22017E),                # slti $v0, $s1, 382: the scan's loop
    (0x12E014, 0x2405017E),                # addiu $a1, $zero, 382: the getter's clamp
    (0x12E378, 0x2CC2017E),                # sltiu $v0, $a2, 382: the id check
    (0x12E6F0, 0x2405017E),                # addiu $a1, $zero, 382: the slot map's clamp
)
CUT_MAP_HOOK, CUT_MAP_OLD = 0x12E6FC, 0x1000000E       # b 0x12e738
CUT_CHECK_HOOK, CUT_CHECK_OLD = 0x12D5B0, 0x001218C0   # sll $v1, $s2, 3


def cut_cave_words():
    """CUT_CAVE: the slot map's entry (+0), CheckCondition's (+8), and the
    offset of slot $v1: index * 8, plus CUT_SLOT_SHIFT from slot 384 on."""
    return (0x10000002,                    # b +0xc
            addiu(RA, RA, 0x38),           # return to 0x12e73c, past the sll
            move(V1, S2),                  # CheckCondition: the index is $s2
            sll(V1, V1, 3),
            slti(AT, V1, 8 * CUT_SLOTS_EVENT),
            addiu(T9, V1, CUT_SLOT_SHIFT),
            jr(RA),
            movz(V1, T9, AT))


# The notices of two or three injured players (records 127, 130 and 35674's) name
# each of them through global variables 2084-2101 (training, then match: three
# names, three recovery times, three injuries). The retail game fills only the
# first of each, from the single notice playing (0x249b60, +0x68, +0x6c, which
# handler 30 copies from the request, 0x1345d4); the second's and third's are stubs
# that return nothing (0x16ddf8, 0x16de00, 0x16de20, 0x16de48, ...). So
# GetGlobalVarIndex (0x171f88), the one path to a numeric global variable, keeps the
# variable's id in its frame's free word 8($sp) (CUT_INJ_PRE, through its entry
# words 0x171f8c-0x171f94, reordered), and on its way out (CUT_INJ_POST, from
# 0x171fb8) gives an injury variable the Nth injured player's value when a summary
# notice is due: two or three hurt in today's match, three in training (the
# records' conditions, kinds 54 and 53, count the same flags). A player's id is
# his record's +0, his injury +0x254 and his time out plPinfo_KegaRecoverDaysChno,
# as the request takes them (0x142408). While a summary is due, the single notices
# (check types 18-21, 0x142408) queue nothing: their loop starts past the squad
# (CUT_INJ_SUPP, from 0x142448). The player flags are EvsWork + 0x24 (EvsWork at
# 0x5eec00 in the executable), 32 bytes for each of the 25 squad slots; flag 0
# (training) is cleared after timing 21's scenes and flag 1 (match) after timing
# 4's (0x12d038, its table 0x1d8858), so they hold while the notices show.
CUT_INJ = 0xE0000 + 0xF800                 # CAVE + 0xf800, to 0xfc00
CUT_INJ_PRE, CUT_INJ_POST = CUT_INJ, CUT_INJ + 0x10
CUT_INJ_SUPP, CUT_INJ_COUNT = CUT_INJ + 0x100, CUT_INJ + 0x140
CUT_INJ_END = CUT_INJ + 0x400
CUT_EVSWORK = 0x5EEC00                     # _3EVS$EvsWork, the executable's
CUT_MY_TEAM, CUT_RECOVER = 0x259898, 0x216DC8  # pwkTeam_GetMyTeamData, plPinfo_KegaRecoverDaysChno
CUT_VAR_FIRST = 2084                       # 2084-2092 training, 2093-2101 match
CUT_INJ_HOOKS = (                          # (SIMPRG offset, retail words, what)
    (0x171F8C, (0x7FB00010, 0x0080802D, 0xFFBF0000), "GetGlobalVarIndex's entry"),
    (0x171FB8, (0x7BB00010, 0xDFBF0000), "GetGlobalVarIndex's exit"),
    (0x142448, (0x0000982D,), "the single injury notices' loop"),
)


def cut_injury_words(lay=None):
    """[(address, words)]: CUT_INJ_PRE, CUT_INJ_POST, CUT_INJ_SUPP and CUT_INJ_COUNT,
    for the build of `lay` (cut_layout; PAL's by default)."""
    addr = (lay or cut_layout())["addr"]
    flags = addr(CUT_EVSWORK) + 0x24
    S6 = 22
    pre = [move(S0, A0), jr(RA), sw(A1, 8, SP)]
    post = _asm(CUT_INJ_POST, [
        lw(T0, 8, SP), andi(T0, T0, 0xFFFF), addiu(T0, T0, -CUT_VAR_FIRST),
        sltiu(T1, T0, 18), ("beqz", T1, "ret"), NOP,
        addiu(SP, SP, -0x40), sd(V0, 0, SP), sq(S1, 0x10, SP), sq(S2, 0x20, SP), sq(S3, 0x30, SP),
        slti(T1, T0, 9), addiu(S1, ZERO, 1), subu(S1, S1, T1),     # the flag: 0 training, 1 match
        addiu(T2, T0, -9), movn(T0, T2, S1),                         # 0-8 within the group
        move(S2, ZERO), move(S3, T0),                                # field (name, time, injury), N
        ("label", "div"), slti(T1, S3, 3), ("bnez", T1, "divided"), NOP,
        addiu(S3, S3, -3), ("b", "div"), addiu(S2, S2, 1),
        ("label", "divided"),
        jal(addr(CUT_MY_TEAM)), NOP,
        ("beqz", V0, "restore"), addiu(A0, V0, 0x20),                # the squad's first record
        move(A1, S1), jal(CUT_INJ_COUNT), move(A2, S3),
        ("beqz", T9, "restore"), NOP,                                # no summary due
        ("beqz", V1, "restore"), move(S1, V1),                       # no Nth injured player
        lh(V1, 0, S1),                                               # his id
        ("beqz", S2, "store"), addiu(T1, S2, -2),
        ("bnez", T1, "time"), NOP,
        ("b", "store"), lw(V1, 0x254, S1),                           # his injury
        ("label", "time"), jal(addr(CUT_RECOVER)), move(A0, S1), move(V1, V0),
        ("label", "store"), sd(V1, 0, S0), addiu(T1, ZERO, 1), sd(T1, 0, SP),
        ("label", "restore"),
        ld(V0, 0, SP), lq(S1, 0x10, SP), lq(S2, 0x20, SP), lq(S3, 0x30, SP), addiu(SP, SP, 0x40),
        ("label", "ret"),
        lq(S0, 0x10, SP), ld(RA, 0, SP), jr(RA), addiu(SP, SP, 0x20)])
    supp = [move(T3, RA), move(A0, S2), move(A1, S6), jal(CUT_INJ_COUNT), addiu(A2, ZERO, -1),
            move(S3, ZERO), addiu(T8, ZERO, 25), jr(T3), movn(S3, T8, T9)]
    count = _asm(CUT_INJ_COUNT, [
        # $a0 the squad's first record, $a1 the flag, $a2 N: $v0 the players with the
        # flag, $v1 the Nth's record (0 if none), $t9 1 if a summary is due
        lui(T5, (flags + 0x8000) >> 16), lw(T5, flags & 0xFFFF, T5),
        addu(T5, T5, A1), move(T4, A0), move(T6, ZERO), move(V0, ZERO), move(V1, ZERO),
        ("label", "loop"),
        lh(T7, 0, T4), srl(T7, T7, 31), ("bnez", T7, "next"), NOP,    # an empty slot
        lbu(T7, 0, T5), ("beqz", T7, "next"), xor(T8, V0, A2),
        movz(V1, T4, T8), addiu(V0, V0, 1),
        ("label", "next"),
        addiu(T4, T4, 0x2A0), addiu(T5, T5, 0x20), addiu(T6, T6, 1),
        slti(T7, T6, 25), ("bnez", T7, "loop"), NOP,
        addiu(T9, V0, -2), sltiu(T9, T9, 2),                         # 2 or 3 (a match)
        addiu(T8, V0, -3), sltiu(T8, T8, 1),                         # 3 (training)
        jr(RA), movz(T9, T8, A1)])
    out = [(CUT_INJ_PRE, pre), (CUT_INJ_POST, post), (CUT_INJ_SUPP, supp), (CUT_INJ_COUNT, count)]
    for (at, ws), nxt in zip(out, [a for a, _ in out[1:]] + [CUT_INJ_END]):
        if at + 4 * len(ws) > nxt:
            raise ValueError("cut-scenes: the routine at %#x outgrows its room" % at)
    return out


# The national team's runner-up line (35920). jmNT's return from a final stage
# (SIMPRG.REL 0x160c84 on) asks getChampionTeam (SLES 0x204020) for the competition's
# placings: it ranks the entries and fills out[0] with the one team of rank 0 and
# out[1] with the one of rank 1, each only when a single team holds it. A squad
# player whose nation is out[0] gets player flag 13, any other flag 14 (0x160d4c);
# out[1] is never read. CUT_NT_RUNNER (from 0x160d54, the flag-14 path's `b
# 0x160d74`) also sets flag 12, never set in retail, when out[1] (the caller's
# 0x84($sp)) is his nation ($s1). Check type 104's per-player test (0x141c68) then
# queues 35920's record in place of 376's for a player with flag 12 (CUT_NT_PICK,
# from 0x141cbc, after its flag-14 test, reading the flag byte itself). Flag 12
# clears at timing 4, as 14 does (0x1d8858). Both routines reach the overlay
# through $ra: SetPlayerFlag (0x12ce50) and the return to 0x160d74.
CUT_NT_PICK, CUT_NT_RUNNER = 0xE0000 + 0xFA00, 0xE0000 + 0xFA40
CUT_NT_END = 0xE0000 + 0xFC00
CUT_NT_FLAG = 12                           # player flag: back as runner-up
CUT_NT_HOOKS = (                           # (SIMPRG offset, retail words, what)
    (0x141CBC, (0x0000802D, 0x3C030100, 0x34630178, 0x0062800B), "the national team's flag-14 record"),
    (0x160D54, (0x10000007, 0x8FA20000), "the flag-14 path's return"),
)
CUT_NT_RA = 0x160D5C                       # CUT_NT_RUNNER's return address in SIMPRG.REL


def cut_nt_words(lay=None):
    """[(address, words)]: CUT_NT_PICK and CUT_NT_RUNNER, for the build of `lay`."""
    lay = lay or cut_layout()
    flags = lay["addr"](CUT_EVSWORK) + 0x24
    S6 = 22
    record = CUT_RETAIL + [c for c, _, _ in CUT_SCENES].index(35920)
    pick = [lui(T0, (flags + 0x8000) >> 16), lw(T0, flags & 0xFFFF, T0),
            sll(T1, S1, 5), addu(T0, T0, T1), lbu(T1, CUT_NT_FLAG, T0),   # flag 12 of slot $s1
            lui(V1, 0x100), ori(V1, V1, 376),                            # 376: a poor result
            lui(T2, 0x100), ori(T2, T2, record),                         # the runner-up's
            movn(V1, T2, T1), move(S0, ZERO), jr(RA), movn(S0, V1, V0)]  # only with flag 14
    hi, lo = _hilo(lay["set_flag"] - lay["nt_ra"])
    runner = _asm(CUT_NT_RUNNER, [
        lw(T0, 0x84, SP), addiu(T9, RA, lay["nt_back"] - lay["nt_ra"]),   # out[1]; the way back
        xor(T0, T0, S1), ("bnez", T0, "back"), NOP,
        addiu(SP, SP, -0x10), sw(T9, 0, SP),
        lui(T8, hi & 0xFFFF), addiu(T8, T8, lo), addu(T8, RA, T8),        # SetPlayerFlag
        move(A0, S0), jalr(T8), addiu(A1, ZERO, CUT_NT_FLAG),
        lw(T9, 0, SP), addiu(SP, SP, 0x10),
        ("label", "back"), lw(V0, 0, SP), jr(T9), NOP])
    out = [(CUT_NT_PICK, pick), (CUT_NT_RUNNER, runner)]
    for (at, ws), nxt in zip(out, [CUT_NT_RUNNER, CUT_KIND]):
        if at + 4 * len(ws) > nxt:
            raise ValueError("cut-scenes: the routine at %#x outgrows its room" % at)
    if CUT_INJ_COUNT + 4 * len(cut_injury_words(lay)[-1][1]) > CUT_NT_PICK:
        raise ValueError("cut-scenes: the injury routines reach the national team's")
    return out


def cut_nt_hook_words(lay=None):
    """[(SIMPRG offset, retail words, new words, what)] for CUT_NT_HOOKS and CUT_QUAL_HOOK:
    PAL's offsets, with the retail words of the build of `lay` (the Japanese per-player
    test's are its own, cut_layout)."""
    lay = lay or cut_layout()
    pick, qual = lay["pick_old"], lay["qual_old"]
    hooks = ((CUT_NT_HOOKS[0][0], pick, CUT_NT_HOOKS[0][2]), CUT_NT_HOOKS[1],
             (CUT_QUAL_HOOK[0], qual, CUT_QUAL_HOOK[2]))
    new = [(jal(CUT_NT_PICK),) + (NOP,) * (len(pick) - 1), (jal(CUT_NT_RUNNER), lw(V0, 0, SP)),
           (jal(CUT_NT_QUAL), qual[1])]
    return [(off, old, ws, what) for (off, old, what), ws in zip(hooks, new)]


# The scene's kind. EVS::ED_ScenePlayer's setup (SIMPRG.REL 0x1395c0) asks
# 0x1398e8 for a word by record index (the event id's low 24 bits) and keeps it at
# +0x94; only kind 0 (by the actor flags at +0x90) or kinds 1-13 (the jump table at
# 0x23a0e0) register the talk callbacks at 0x138d18. 0x1398e8 reads a table of 382
# words (0x23a4a8) with no bound, so a new record read the words past its end (-1,
# 25-29) and its scene played with no window and never ended (record 383, the October
# tour; Nexxus's report, 2026-12-22). Its `addu` (0x139900) becomes `j CUT_KIND`,
# which reads the retail table below 382 and CUT_KINDS, each new record's base's own
# kind, from 382 on. The Japanese release has the same function and table (0x137c68,
# 0x2364c8, the same 382 words).
CUT_KIND = 0xE0000 + 0xFBC0                # CAVE + 0xfbc0, to CUT_NT_END
CUT_KIND_FUNC = 0x1398E8                   # SIMPRG.REL: the kind getter
CUT_KIND_HOOK = (0x139900, (0x00832021, 0x03E00008), "the scene kind's table read")


def cut_kind_words(kinds):
    """[(CUT_KIND, words)]: the bounded read ($a0 the index * 4, $v1 the retail table)
    and the new records' `kinds`, one word each."""
    table = CUT_KIND + 4 * 9
    hi, lo = _hilo(table - 4 * CUT_RETAIL)
    ws = _asm(CUT_KIND, [
        sltiu(V0, A0, 4 * CUT_RETAIL), ("beqz", V0, "new"), addu(V1, A0, V1),
        jr(RA), lw(V0, 0, V1),                                   # a retail record
        ("label", "new"), lui(V1, hi & 0xFFFF), addu(V1, V1, A0),
        jr(RA), lw(V0, lo, V1)])                                 # CUT_KINDS[index - 382]
    if len(ws) != 9:
        raise ValueError("cut-scenes: the scene kind routine is %d words, not 9" % len(ws))
    ws = list(ws) + [k & 0xFFFFFFFF for k in kinds]
    if CUT_KIND + 4 * len(ws) > CUT_NT_END:
        raise ValueError("cut-scenes: the scene kinds outgrow their room")
    return [(CUT_KIND, ws)]


def cut_kinds(f, img):
    """Each new record's kind: the retail table's word for its base, read from the
    table 0x1398e8's lui/addiu name in this build's SIMPRG.REL."""
    _, data = read_file(f, img, NEGO_FILE)
    at = CUT_KIND_FUNC if img is None or img.port is None else \
        img.port.map(NEGO_FILE, CUT_KIND_FUNC, 4)[1]
    w = struct.unpack_from("<4I", data, at)
    if w[1] >> 16 != 0x3C03 or w[3] >> 16 != 0x2463:
        raise ValueError("cut-scenes: %s 0x%x is not the scene kind getter" % (NEGO_FILE, at))
    table = ((w[1] & 0xFFFF) << 16) + (((w[3] & 0xFFFF) ^ 0x8000) - 0x8000)
    return [struct.unpack_from("<i", data, table + 4 * base)[0] for _, base, _ in CUT_SCENES]


def cut_layout(f=None, img=None):
    """What the cut scenes' routines take from the build, as a dict: `addr`, the
    executable's address in this build (CaveBuild.addr); the SIMPRG.REL offsets they
    reach from $ra (nt_ra, set_flag, nt_back; qual_ra, compe, qual_merge); and the
    retail words of check type 104's two hooks (pick_old, qual_old). PAL's without an
    image. On the Japanese release the offsets come from gamever, and the per-player
    test, a loop there, is found by its words: its flag-14 record ends in `movn $s0,
    $s2, $v0` before the shared `beql $s0, $zero`, and its flag-10 `b`, with 347's
    request in its delay slot, jumps to that beql."""
    lay = {"addr": lambda a: a, "nt_ra": CUT_NT_RA, "set_flag": 0x12CE50,
           "nt_back": 0x160D74, "qual_ra": CUT_QUAL_RA, "compe": 0x160A48,
           "qual_merge": 0x141CCC, "pick_old": CUT_NT_HOOKS[0][1],
           "qual_old": CUT_QUAL_HOOK[1]}
    if img is None or img.port is None:
        return lay
    for k in ("nt_ra", "set_flag", "nt_back", "compe"):
        lay[k] = img.port.map(NEGO_FILE, lay[k], 4)[1]
    lay["addr"] = CaveBuild(f, img).addr
    _, data = read_file(f, img, NEGO_FILE)

    def hits(*ws):
        pat, out = struct.pack("<%dI" % len(ws), *ws), []
        k = data.find(pat)
        while k >= 0:
            if k % 4 == 0:
                out.append(k)
            k = data.find(pat, k + 1)
        return out
    pick_old = (0x0000802D, 0x0242800B)            # move $s0, $zero; movn $s0, $s2, $v0
    picks = [k for k in hits(0x2405000E, *pick_old)
             if struct.unpack_from("<I", data, k + 12)[0] >> 16 == 0x5200]   # beql $s0, $zero
    if len(picks) != 1:
        raise ValueError("cut-scenes: %d places in %s look like the national team's "
                         "flag-14 record, not 1" % (len(picks), NEGO_FILE))
    pick = picks[0] + 4
    quals = []
    for k in hits(0x3C100100):                     # lui $s0, 0x100, then b and 347's ori
        b, ori = struct.unpack_from("<2I", data, k + 4)
        if b >> 16 == 0x1000 and ori == CUT_QUAL_HOOK[1][1]:
            quals.append(k + 4)
    if len(quals) != 1:
        raise ValueError("cut-scenes: %d places in %s look like the national team's "
                         "flag-10 record, not 1" % (len(quals), NEGO_FILE))
    qual = quals[0]
    b = struct.unpack_from("<I", data, qual)[0]
    merge = qual + 4 + (((b & 0xFFFF) ^ 0x8000) - 0x8000) * 4
    if merge != pick + 8:
        raise ValueError("cut-scenes: %s's flag-10 record jumps to 0x%x, not past the "
                         "flag-14 record at 0x%x" % (NEGO_FILE, merge, pick))
    lay.update(pick_old=pick_old, qual_old=(b, CUT_QUAL_HOOK[1][1]),
               qual_ra=qual + 8, qual_merge=merge)
    img.port.ranges += [(norm(NEGO_FILE), CUT_NT_HOOKS[0][0], CUT_NT_HOOKS[0][0] + 8,
                         NEGO_FILE, pick),
                        (norm(NEGO_FILE), CUT_QUAL_HOOK[0], CUT_QUAL_HOOK[0] + 8,
                         NEGO_FILE, qual)]
    return lay


# The national team's qualified line (35916). Check type 104's per-player test
# (SIMPRG.REL 0x141c68) queues record 347 for a player with flag 10, back from a
# break with no finals match, through `b 0x141ccc` at 0x141c8c (its delay slot
# finishes $s0 = 347's request). That `b` becomes a call to CUT_NT_QUAL, which keeps
# 347 unless his nation (plMisc_Nati2NatiTeam of his PlPinfo +0x1ac; the PlPinfo of
# squad slot $s1 is your team data + 0x20 + slot * 0x2a0, as 0x12ee60 reads it) went
# through today: among the UIDs of the break's competition (0x160a48: 44 or 46, the
# qualifiers), one that is loaded, has him entered, is finished and whose last game
# day (CScheEuro::getCloseTurnFromUID) is today's turn (PlDate +2), and lists him
# first (a group) or among its first half (the play-off, the competition's close
# UID): the places the finals' NOW_RANK slots take (UIDs 98-101: rank 1 of each
# group, ranks 1-5 of the play-off), read from the same list
# (getEntryTeamResultList, sort 1, as ScheEuro_TeamEntry::NowRank_TeamEntryProc
# 0x20a5e0 does). The scan runs at turn end after jmNT_FreeCheck, so a group winner
# hears it in June (turn 89), a play-off winner in November (turn 36). It returns to
# 0x141ccc through $ra, and reaches 0x160a48 through it too.
CUT_NT_QUAL, CUT_NT_QUAL_END = 0xE0000 + 0xFC00, 0xE0000 + 0xFE40   # then player-popularity
CUT_QUAL_HOOK = (0x141C8C, (0x1000000F, 0x3610015B), "the national team's flag-10 record")
CUT_QUAL_RA = 0x141C94                     # CUT_NT_QUAL's return address in SIMPRG.REL
CUT_QUAL_COMPE = (0x2C, 0x2E)              # the Euro and World qualifiers
CUT_QUAL_CALLS = {                         # SLES_541.51
    "nati2team": 0x215A00, "sche": 0x202BF8, "close_uid": 0x20FF80, "uid_num": 0x2D60E0,
    "uid_list": 0x2D61A0, "date": 0x244368, "sche_compe": 0x206560, "is_entry": 0x2D5DD8,
    "finished": 0x2D67A0, "close_turn": 0x2057A8, "team_max": 0x2D5198, "results": 0x2D51B8}
CUT_QUAL_MAX = 16                          # list entries kept on the stack


def cut_qual_words(lay=None):
    """[(address, words)]: CUT_NT_QUAL, for the build of `lay`."""
    lay = lay or cut_layout()
    S4, S6, S7 = 20, 22, 23
    c = {k: lay["addr"](v) for k, v in CUT_QUAL_CALLS.items()}
    record = CUT_RETAIL + [k for k, _, _ in CUT_SCENES].index(35916)
    frame, buf, uids, date, turn, count = 0x1E0, 0, 0x100, 0x140, 0x150, 0x154
    saves = [(r, 0x170 + 0x10 * k) for k, r in enumerate((S2, S3, S4, S5, S6, S7))]
    hi, lo = _hilo(lay["compe"] - lay["qual_ra"])
    euro, world = CUT_QUAL_COMPE
    words_ = _asm(CUT_NT_QUAL, [
        addiu(SP, SP, -frame), sd(RA, 0x160, SP)] + [sq(r, at, SP) for r, at in saves] + [
        lui(T8, hi & 0xFFFF), addiu(T8, T8, lo), addu(T8, RA, T8),    # 0x160a48: the break's
        jalr(T8), NOP,                                                 # competition
        move(S2, V0), addiu(T0, S2, -euro), ("beqz", T0, "qual"),
        addiu(T0, S2, -world), ("bnez", T0, "out"), NOP,
        ("label", "qual"),
        jal(lay["addr"](CUT_MY_TEAM)), NOP,                            # his PlPinfo: + 0x20 +
        sll(T1, S1, 9), sll(T2, S1, 7), addu(T1, T1, T2),              # slot * 0x2a0
        sll(T2, S1, 5), addu(T1, T1, T2), addu(T1, V0, T1),
        jal(c["nati2team"]), lw(A0, 0x20 + 0x1AC, T1),                 # his national team
        move(S3, V0), ("beqz", S3, "out"), NOP,
        jal(c["sche"]), NOP,
        move(S4, V0), ("beqz", S4, "out"), NOP,
        jal(c["close_uid"]), move(A0, S2),
        move(S5, V0),                                                  # the play-off
        move(A0, S4), jal(c["uid_num"]), move(A1, S2),
        move(S7, V0), slti(T0, S7, CUT_QUAL_MAX + 1), ("bnez", T0, "few"), NOP,
        addiu(S7, ZERO, CUT_QUAL_MAX),
        ("label", "few"),
        slti(T0, S7, 1), ("bnez", T0, "out"), NOP,
        move(A0, S4), move(A1, S2), addiu(A2, SP, uids), jal(c["uid_list"]), move(A3, S7),
        jal(c["date"]), addiu(A0, SP, date),
        move(S6, ZERO),
        ("label", "uid"),
        sll(T0, S6, 2), addu(T0, SP, T0), lw(S2, uids, T0),
        move(A0, S4), jal(c["sche_compe"]), move(A1, S2),              # loaded
        addiu(T0, V0, 1), ("beqz", T0, "next"), NOP,
        move(A0, S4), move(A1, S2), jal(c["is_entry"]), move(A2, S3),  # he's in it
        ("beqz", V0, "next"), NOP,
        move(A0, S4), jal(c["finished"]), move(A1, S2),                # finished
        ("beqz", V0, "next"), addiu(T0, ZERO, -1),
        sw(T0, turn, SP),
        move(A0, S4), move(A1, S2), jal(c["close_turn"]), addiu(A2, SP, turn),
        lw(T0, turn, SP), lbu(T1, date + 2, SP), xor(T0, T0, T1),      # its last day is today
        ("bnez", T0, "next"), NOP,
        move(A0, S4), jal(c["team_max"]), move(A1, S2),
        slti(T0, V0, CUT_QUAL_MAX + 1), ("bnez", T0, "fit"), NOP,
        addiu(V0, ZERO, CUT_QUAL_MAX),
        ("label", "fit"),
        sw(V0, count, SP), slti(T0, V0, 1), ("bnez", T0, "next"), NOP,
        move(A0, S4), move(A1, S2), addiu(A2, SP, buf), move(A3, V0),
        addiu(T0, ZERO, 1), move(T1, ZERO), jal(c["results"]), move(T2, ZERO),
        lw(T3, count, SP), srl(T3, T3, 1), addiu(T4, ZERO, 1),         # the play-off's first
        xor(T0, S2, S5), movn(T3, T4, T0),                             # half, a group's first
        addiu(T0, SP, buf),
        ("label", "scan"),
        ("beqz", T3, "next"), NOP,
        lw(T1, 4, T0), xor(T1, T1, S3), ("beqz", T1, "yes"), addiu(T3, T3, -1),
        ("b", "scan"), addiu(T0, T0, 0x10),
        ("label", "next"),
        addiu(S6, S6, 1), slt(T0, S6, S7), ("bnez", T0, "uid"), NOP,
        ("b", "out"), NOP,
        ("label", "yes"),
        lui(S0, 0x100), ori(S0, S0, record),                           # 35916's record
        ("label", "out"),
        ld(RA, 0x160, SP)] + [lq(r, at, SP) for r, at in saves] + [
        addiu(T9, RA, lay["qual_merge"] - lay["qual_ra"]), jr(T9), addiu(SP, SP, frame)])
    if CUT_NT_QUAL + 4 * len(words_) > CUT_NT_QUAL_END:
        raise ValueError("cut-scenes: the qualified line's routine outgrows its room")
    return [(CUT_NT_QUAL, words_)]


def cut_injury_hook_words():
    """[(SIMPRG offset, retail words, new words, what)] for CUT_INJ_HOOKS."""
    new = [(sd(RA, 0, SP), jal(CUT_INJ_PRE), sq(S0, 0x10, SP)),   # sq in the delay slot,
                                                                      # before PRE's move
           (jal(CUT_INJ_POST), NOP),
           (jal(CUT_INJ_SUPP),)]
    return [(off, old, ws, what) for (off, old, what), ws in zip(CUT_INJ_HOOKS, new)]


def cut_scene_rows(japanese=False):
    """[(category, id, language, text)] from SRC/cutscenes.csv: the five European
    languages, or with `japanese` slot 0 (the Japanese release's only text)."""
    import csv
    import mbb
    # No newline="": cells hold line breaks, and a Windows checkout may have CRLF.
    with open(CUT_CSV, encoding="utf-8") as g:
        rows = list(csv.reader(g))
    head, out = rows[0], []
    for row in rows[1:]:
        for lang in ((0,) if japanese else range(1, 6)):
            text = row[head.index(mbb.LANGS[lang])]
            if text:
                out.append((int(row[0]), int(row[1]), lang, text))
    return out


def cut_scene_table(data):
    """The EVENT table with CUT_SCENES appended (one that has them already, as it is)."""
    have = len(data) // EVENT_SIZE
    if len(data) % EVENT_SIZE or have not in (CUT_RETAIL, CUT_COUNT):
        raise ValueError("cut-scenes: %s holds %d bytes, not %d records" % (
            EVENT_FILE, len(data), CUT_RETAIL))
    if have == CUT_COUNT:
        return data
    for index, handler in CUT_BASES.items():
        rec = data[index * EVENT_SIZE:(index + 1) * EVENT_SIZE]
        if struct.unpack_from("<I", rec, 0)[0] != index or \
                struct.unpack_from("<I", rec, 8)[0] != handler:
            raise ValueError("cut-scenes: %s's record %d isn't the retail one (handler %d)"
                             % (EVENT_FILE, index, handler))
    out = bytearray(data)
    for index, cat, fields in CUT_RETAIL_EDITS:
        at = index * EVENT_SIZE
        if struct.unpack_from("<I", out, at + 0x64)[0] != cat << 16:
            raise ValueError("cut-scenes: %s's record %d doesn't play category %d"
                             % (EVENT_FILE, index, cat))
        for off, (old, new) in fields.items():
            if struct.unpack_from("<i", out, at + off)[0] != old:
                raise ValueError("cut-scenes: %s's record %d holds %d at +%#x, not %d"
                                 % (EVENT_FILE, index, struct.unpack_from("<i", out, at + off)[0],
                                    off, old))
            struct.pack_into("<i", out, at + off, new)
    for k, (cat, index, fields) in enumerate(CUT_SCENES):
        rec = bytearray(out[index * EVENT_SIZE:(index + 1) * EVENT_SIZE])
        struct.pack_into("<I", rec, 0, CUT_RETAIL + k)
        struct.pack_into("<I", rec, 0x64, cat << 16)
        for off, value in fields.items():
            struct.pack_into("<i", rec, off, value)
        out += rec
    return bytes(out)


# The scene's title, the header above the window. The scene player (SIMPRG.REL
# 0x138514) builds WP::CEventTitle (0x55b08) with the event id's low 24 bits, the
# record index, and the title reads that message of category 40000 (0x55e08):
# messages 0-381 name the retail records and 1000-1007 another caller's (0x1fd20),
# so records 382-387 had no title (Nexxus's report, 2026-12-22). Each takes a retail
# title, copied in every language slot from the same file: the secretary's report
# for the two secretary notices (record 301's own is a practice match's report), and
# its base's title for the others.
CUT_TITLE_CAT = 40000
CUT_TITLES = ((382, 1005), (383, 1005), (384, 130), (385, 309), (386, 376), (387, 347))


def target_cut_scenes(file, data, japanese=False):
    """MES.PAC with the scenes' text (mbb.MesPack.set over the placeholders) and the
    new records' titles (CUT_TITLES, mbb.MesPack.add); one that has them already, as
    it is. Any other file as it is."""
    import mbb
    import tempfile
    if norm(file) != norm(MES_FILE):
        return data
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    for cat, rid, lang, text in cut_scene_rows(japanese):
        if pack.text(cat, lang, rid) != text:
            pack.set(cat, lang, rid, 0, text)
    if CUT_COUNT != CUT_TITLES[-1][0] + 1:
        raise ValueError("cut-scenes: CUT_TITLES names %d titles for %d new records"
                         % (len(CUT_TITLES), CUT_COUNT - CUT_RETAIL))
    for rid, src in CUT_TITLES:
        for lang in range(len(mbb.LANGS)):
            if (CUT_TITLE_CAT, lang) not in pack.files:
                continue
            text = pack.text(CUT_TITLE_CAT, lang, src)
            if not pack.add(CUT_TITLE_CAT, lang, rid, text) \
                    and pack.text(CUT_TITLE_CAT, lang, rid) != text:
                pack.set(CUT_TITLE_CAT, lang, rid, 0, text)
    if not pack.changed:
        return data
    out, _, _, errors = pack.build()
    if errors:
        raise ValueError("cut-scenes text: " + "; ".join(errors))
    return out


def file_cut_scenes(f, img, dat):
    """[(target, data)] for --mod cut-scenes: the event table with the new
    records, and MES.PAC for target_cut_scenes."""
    return [(EVENT_FILE, cut_scene_table(read_file(f, img, EVENT_FILE)[1])),
            (MES_FILE, read_file(f, img, MES_FILE)[1])]


def plan_cut_scenes(f, img, adopted=()):
    """Jobs for --mod cut-scenes: the record count in SIMPRG.REL, the two
    slot hooks and CUT_CAVE (the table and text come whole, file_cut_scenes)."""
    lay = cut_layout(f, img)
    ws = [(NEGO_FILE, off, struct.pack("<I", old),
           struct.pack("<I", (old & ~0xFFFF) | CUT_COUNT),
           "%s 0x%x (the EVENT record count)" % (NEGO_FILE, off)) for off, old in CUT_LIMITS]
    ws += [(NEGO_FILE, CUT_MAP_HOOK, struct.pack("<I", CUT_MAP_OLD),
            struct.pack("<I", jal(CUT_CAVE)),
            "%s 0x%x (the slot map's EVENT slot)" % (NEGO_FILE, CUT_MAP_HOOK)),
           (NEGO_FILE, CUT_CHECK_HOOK, struct.pack("<I", CUT_CHECK_OLD),
            struct.pack("<I", jal(CUT_CAVE + 8)),
            "%s 0x%x (CheckCondition's EVENT slot)" % (NEGO_FILE, CUT_CHECK_HOOK))]
    ws += [(NEGO_FILE, off, words(*old), words(*new), "%s 0x%x (%s)" % (NEGO_FILE, off, what))
           for off, old, new, what in cut_injury_hook_words() + cut_nt_hook_words(lay)]
    off, old, what = CUT_KIND_HOOK
    ws.append((NEGO_FILE, off, words(*old), words(j(CUT_KIND), NOP),
               "%s 0x%x (%s)" % (NEGO_FILE, off, what)))
    at = CUT_FLAG_GROUPS + 4 * CUT_AGENT_FLAG
    ws.append((NEGO_FILE, at, struct.pack("<i", CUT_AGENT_GROUP[0]),
               struct.pack("<i", CUT_AGENT_GROUP[1]),
               "%s 0x%x (event flag %d's clearing timing)" % (NEGO_FILE, at, CUT_AGENT_FLAG)))
    if cave_load != CAVE_SIZE:
        raise ValueError("cut-scenes needs the whole code segment loaded (cave_load "
                         "%#x, not CAVE_SIZE %#x)" % (cave_load, CAVE_SIZE))
    regions = [(CUT_CAVE, words(*cut_cave_words()), "the cut scenes' slot routine")]
    regions += [(at, words(*ws_), "the injury notices' routine at %#x" % at)
                for at, ws_ in cut_injury_words(lay)]
    regions += [(at, words(*ws_), "the national team's routine at %#x" % at)
                for at, ws_ in cut_nt_words(lay) + cut_qual_words(lay)]
    regions += [(at, words(*ws_), "the scene kinds at %#x" % at)
                for at, ws_ in cut_kind_words(cut_kinds(f, img))]
    return word_jobs(f, img, "cut-scenes", list(code_segment_words(f, img)) + ws
                     + _region_jobs(f, img, regions))


# overseas-bases: dearer bases. A base costs table 0 of
# PLRESOURCESIM.PAC entry 1 to set up, that cost x the level's rate to
# raise a level (_GetUp1SituLevelCapital 0x232f70) and x a higher rate in
# upkeep (GetMaintenanceExpence 0x233648), so doubling the 13 costs
# doubles all three. The game reads the pack's PRELOAD/SIMLOCALMEM0-6.PAC
# copies too. What a level does (the popularity factor at 0x268e18) stays,
# so each pound spent on a base buys half as much (Nexxus's choice,
# 2026-10-26: like dearer-ads, not a stronger level).
SIM_FILE, SIM_ENTRY = "PARAM/PLRESOURCESIM.PAC", "plresourcesim.pac"
BRANCH_COST_X = 2
BRANCH_MARK = (6300000, 12600000)           # the cheapest base: retail, doubled
def target_overseas_bases(file, data):
    """A PLRESOURCESIM.PAC target (the editor's free agents) with the base
    costs doubled in its own bytes."""
    import plrsim
    if norm(file) != norm(SIM_FILE):
        return data
    costs = plrsim.branch_costs(data)
    if min(costs) != BRANCH_MARK[0]:
        return data
    return plrsim.encode_branch_costs(data, [c * BRANCH_COST_X for c in costs])


def plan_overseas_bases(f, img, adopted=()):
    """Jobs for --mod overseas-bases."""
    import plrsim
    jobs, notes = [], []
    if norm(SIM_FILE) in adopted:
        return jobs, notes + ["note: overseas-bases: doubled the costs in the target's %s"
                              % SIM_FILE]
    why = "overseas-bases: overseas bases cost twice as much"
    path, data = read_file(f, img, SIM_FILE)
    costs = plrsim.branch_costs(data)
    if min(costs) == BRANCH_MARK[1]:
        return jobs, notes + ["note: %s already has the doubled base costs" % SIM_FILE]
    if min(costs) != BRANCH_MARK[0]:
        raise ValueError("overseas-bases: %s's cheapest base costs %d, expected %d; not the "
                         "retail pack?" % (SIM_FILE, min(costs), BRANCH_MARK[0]))
    new = plrsim.encode_branch_costs(data, [c * BRANCH_COST_X for c in costs])
    jobs += diff_jobs(path, 0, data, new, why)
    for pack in LIST_PACKS:
        jobs += pack_copy_jobs(f, img, pack, SIM_ENTRY, SIM_FILE, data, new, why)
    return jobs, notes


# transfer-fees: every transfer fee twice as high, up to £250M. The base
# fee of a player move (0x247130, from pwkMoney_CalcMoveBase 0x247a00) is
# 1,350,000.0 x a rank and ability factor x three more (a float built by
# lui/ori at 0x247288; 2,700,000.0 differs only in the lui); what you pay
# another club (pwkMoney_CalcuPurchaceOtherTeamPlayerTransferMoney
# 0x248280) and what clubs offer for your players (CComOffer::CalcuOfferClub
# 0x225b20) start from it. Price kind 1's limits (the initializer at
# 0x24a140, in units of 100) cap it at 7,200,000, £120M, in all four
# currencies; 15,000,000 is £250M and a whole number of every currency's
# step.
TRANSFER_FEES = (
    sles_word(0x247288, 0x3c0149a4, 0x3c014a24, "transfer base fee 2,700,000"),
) + sum(((sles_word(lui, 0x3c06006d, 0x3c0600e4, "transfer fee cap 15,000,000"),
          sles_word(ori, 0x34c6dd00, 0x34c6e1c0, "transfer fee cap 15,000,000"))
         for lui, ori in ((0x24a1c8, 0x24a1d4), (0x24a1e0, 0x24a1ec),
                          (0x24a1f8, 0x24a204), (0x24a210, 0x24a21c))), ())


def plan_transfer_fees(f, img):
    """Jobs for --mod transfer-fees."""
    return word_jobs(f, img, "transfer-fees", TRANSFER_FEES)


# fee-tiers: transfer fees by player rank, on top of transfer-fees'
# doubling (Nexxus's choice, 2026-10-26; the lower ranks changed 2026-11-19, below).
# The base fee (0x247130) is
# 1,350,000.0 x A[player rank][club-rank band] x (B[affiliation] +
# C[growth row][age]) x D[contract] x E[business cycle]; A, 16 rows of 6
# floats at 0x398478 (bands by club rank up to 5, 11, 17, 23, 29, 31 at
# 0x3985f8), is the only table the player's rank enters, and nothing
# else reads it. Each row is multiplied by its tier: ranks 0-5 x0.5,
# ranks 6-11 x0.75, 12-14 x2, and rank 15, the "football icon", x3, so
# with transfer-fees' doubling the best player at a top club in a boom
# reaches about £246M, just under the £250M cap, and against the retail
# game the totals are x1 (ranks 0-5), x1.5 (6-11), x4 (12-14) and x6 (15).
# The first choice (2026-10-26) was x2, x1.5, x2 and x3, so x4, x3, x4 and
# x6 in total; after a German career on an LMASTER max build the lesser
# players were money cheats (an 18-year-old of rank 10 listed at €12.3M, a
# 33-year-old of rank 8 at €4.8M; Nexxus's report, 2026-11-19), and
# Nexxus chose x1 and x1.5 in total for the lower ranks.
FEE_TABLE, FEE_RANKS, FEE_BANDS = 0x398478, 16, 6
FEE_TIERS = (0.5,) * 6 + (0.75,) * 6 + (2.0,) * 3 + (3.0,)
FEE_RETAIL_TOP = 73.5


def plan_fee_tiers(f, img):
    """Jobs for fee-tiers, part of --mod transfer-fees. The new table is the retail one times the
    tiers, so the retail table is read from the disc; a table that is
    neither the retail one nor the tiered one is refused by word_jobs."""
    size = 4 * FEE_RANKS * FEE_BANDS
    held = read_at(f, img, SLES_FILE, FEE_TABLE - EXE_BASE, size)
    rows = [struct.unpack_from("<%df" % FEE_BANDS, held, 4 * FEE_BANDS * r)
            for r in range(FEE_RANKS)]
    # Rank 15 at the top band: 73.5 retail, 220.5 tiered.
    top = rows[-1][-1]
    if abs(top - FEE_RETAIL_TOP * FEE_TIERS[-1]) < 0.01:
        return [], ["note: fee-tiers is already applied"]
    if abs(top - FEE_RETAIL_TOP) >= 0.01:
        raise ValueError("fee-tiers: SLES 0x%x's top fee factor is %.2f, expected %.2f; not "
                         "the retail executable?" % (FEE_TABLE, top, FEE_RETAIL_TOP))
    new = b"".join(struct.pack("<%df" % FEE_BANDS, *(v * FEE_TIERS[r] for v in rows[r]))
                   for r in range(FEE_RANKS))
    words = [(SLES_FILE, FEE_TABLE - EXE_BASE, held, new,
              "%s 0x%x (transfer fee factor by player rank)" % (SLES_FILE, FEE_TABLE))]
    return word_jobs(f, img, "fee-tiers", words)


# slow-reputation: club status (the reputation behind the club rank, status >> 11) is slow to
# earn and quick to lose, so an off year can cascade (Nexxus's choices, 2026-10-26 and, for
# losses, the year end and the rival, 2026-12-11). All in SLES_541.51:
# - after each match (0x26ddd8): 4 x ((opponent's rank - yours) / 2 + 16, or - 16 for a
#   loss) x a competition factor x a result factor x a league factor. The result factors
#   (0x399668) are {win, draw, loss} against a stronger or equal club {2, 1, 0.5} and against
#   a weaker one {1, 0.5, 1}; a win or draw always adds, a loss always takes. Wins and draws
#   are halved; losses cost 1.0 against a stronger or equal club and 2.0 against a weaker one.
# - final places (pwkTeam_MatchGameCheck 0x26dfa8): the international competitions' points
#   ({compe, 5 places}, 9 records at 0x555188), the cups' (2 x 5 at 0x555260) and the
#   leagues' (2 x 6 at 0x555288), all gains, halved (every value is even).
# - each year end (pwkTeam_YearEndCheck 0x26e2a0): +500.0, the lui at 0x26e2c4, becomes
#   -1,536.0, three quarters of a club rank (a lui holds only a float's top half).
# Only this code reads those tables (every load of their addresses). A lower club rank means
# smaller crowds, fewer youth promotions and dearer transfers (pwkTeam_GetMyClubRank
# 0x259b60), so a bad season makes the next one harder.
# The rival's club rank is looked up from yours (0x26dd40: the byte at 0x555168 + your rank)
# and so fell with yours; here it keeps its highest (Nexxus, 2026-12-11: the rival can stay
# at the top when your club falls). The routine's three callers (0x26df74, 0x26e274,
# 0x26e2d4) ignore its return value, so `addiu $v0, $zero, 1` makes way, and your rank is
# already capped at 31 there (plMisc_OFcheck 0x215da0), so the second cap (0x26dda8, left in
# place, its value unused) and the branch over 0x26ddc4 make way too. The words that load
# the table's address (0x26dda0, 0x26ddac) are left as they are: the Japanese build keeps
# its own address.
STATUS_RESULT = 0x399668
STATUS_RESULT_OLD = (2.0, 1.0, 0.5, 1.0, 0.5, 1.0)
STATUS_RESULT_NEW = (1.0, 0.5, 1.0, 0.5, 0.25, 2.0)
STATUS_INTERNATIONAL = (0x555188, (
    (34, 4000, 2000, 1000, 500, 240), (35, 2000, 1000, 500, 240, 120),
    (36, 600, 300, 150, 0, 0), (38, 1000, 500, 240, 0, 0), (39, 200, 100, 50, 0, 0),
    (40, 600, 300, 150, 0, 0), (41, 400, 200, 100, 0, 0), (42, 600, 300, 150, 0, 0),
    (43, 400, 200, 100, 0, 0)), 1)      # the first word of a record is the competition
STATUS_CUP = (0x555260, ((400, 200, 100, 0, 0), (200, 100, 50, 0, 0)), 0)
STATUS_LEAGUE = (0x555288, ((3000, 0, 600, 1000, 600, 400), (600, 300, 0, 0, 60, 0)), 0)
STATUS_YEAR_END = 0x26E2C4          # lui $at, <float>: pwkTeam_YearEndCheck's status change
RIVAL_RANK_AT = 0x26DDA4            # in 0x26dd40, after `lui $a1, 0x55` at 0x26dda0
SLOW_REPUTATION_AT = (STATUS_RESULT, STATUS_YEAR_END, RIVAL_RANK_AT)   # for gamever.py check


def status_points_word(table):
    """A slow-reputation word for a points table: retail bytes, halved."""
    addr, rows, keep = table
    old = b"".join(struct.pack("<%di" % len(r), *r) for r in rows)
    new = b"".join(struct.pack("<%di" % len(r), *(r[:keep] + tuple(v // 2 for v in r[keep:])))
                   for r in rows)
    return (SLES_FILE, addr - EXE_BASE, old, new,
            "%s 0x%x (status points by final place)" % (SLES_FILE, addr))


def slow_reputation_words():
    words = [
        (SLES_FILE, STATUS_RESULT - EXE_BASE, struct.pack("<6f", *STATUS_RESULT_OLD),
         struct.pack("<6f", *STATUS_RESULT_NEW),
         "%s 0x%x (status after a match: wins and draws halved, losses dearer)"
         % (SLES_FILE, STATUS_RESULT)),
        status_points_word(STATUS_INTERNATIONAL),
        status_points_word(STATUS_CUP),
        status_points_word(STATUS_LEAGUE),
        sles_word(STATUS_YEAR_END, 0x3C0143FA, 0x3C01C4C0, "status each year end: -1536"),
    ]
    old = (0x24020001,)                             # addiu $v0, $zero, 1
    new = (lbu(T0, 0xA0, A3),)                      # the rival's rank now
    words.append(sles_words(RIVAL_RANK_AT, old, new, "the rival's rank now"))
    old = (0x00C3200B, 0x00852021, 0x90830000, 0x10000002, 0xA0E300A0)
    new = (addu(A0, A2, A1),                        # the table + your rank (0..31)
           lbu(V1, 0, A0),                          # the rank your rank gives the rival
           sltu(T1, V1, T0), movn(V1, T0, T1),      # but never below its rank now
           sb(V1, 0xA0, A3))
    words.append(sles_words(RIVAL_RANK_AT + 0xC, old, new,
                            "the rival keeps its highest club rank"))
    return words


def plan_slow_reputation(f, img):
    """Jobs for --mod slow-reputation."""
    return word_jobs(f, img, "slow-reputation", slow_reputation_words())


# start-bottom: a new club starts at the foot of the world ranking. The
# ranking is made once a year, at the year end: SIMPRG.REL 0x150680
# (ClubRank::UpdateYearEnd's club update) gives every club its points,
# then 0x1522c0 sorts the 441 entries (459 with third-tier) on its stack
# by points and writes each one's position at entry +6 (0x152358), before
# 0x152060 stores them in the clubs' records. Your club is entry 0. Its
# position until then is 0 (not yet ranked), which 0x1520a8(1) reads. The
# new code runs between the two loops: if your old position is 0, every
# entry placed after yours moves up one and yours becomes the last. From
# the next year end your club is placed by its points as before. 0x152370
# (blez $s1, its delay slot clears $s0) branches to an unreferenced method
# at 0x157ec8 (48 words, its one relocation site at 0x157f14 left alone)
# and back. Branches only: the read is a bal, PC-relative. The Japanese
# overlay moves the method 0x78 further than the ranking code, so the
# branches are encoded for the build's addresses.
START_BOTTOM_BRANCH, START_BOTTOM_BACK = 0x152370, 0x152378
START_BOTTOM_OLD_RANK = 0x1520A8          # (team) -> its position, 0 = not yet ranked
START_BOTTOM_CAVE = 0x157EC8
START_BOTTOM_BRANCH_OLD = 0x1A20000B      # blez $s1, 0x1523a0
START_BOTTOM_CAVE_OLD = (0x27BDFFC0, 0x2407FFFF, 0x7FB00030, 0x7FB10020, 0x0080802D,
                         0xFFBF0010, 0x26110008, 0x24040017, 0x8E030104, 0x00031900,
                         0x02031821, 0xA0650000, 0x8E020104, 0x00021100, 0x02221021,
                         0x14C40017, 0xAC470000)


def branch_word(op, at, to):
    """A branch at `at` to `to`: `op` holds the opcode and registers."""
    off = (to - at - 4) // 4
    if not -0x8000 <= off < 0x8000:
        raise ValueError("start-bottom: a branch from 0x%x can't reach 0x%x" % (at, to))
    return op | (off & 0xFFFF)


def start_bottom_cave(cave, old_rank, back):
    """The new words at `cave`, for a build with these addresses."""
    loop = cave + 0x1C
    return (
        branch_word(0x04110000, cave, old_rank),      # bal  0x1520a8: your old position
        0x24040001,                                   #  addiu $a0, $zero, 1 (team 1)
        branch_word(0x14400000, cave + 8, back),      # bnez $v0, back: ranked before
        0,                                            #  nop
        0x96480006,                                   # lhu  $t0, 6($s2): your new place
        0x0240482D,                                   # move $t1, $s2
        0x0220502D,                                   # move $t2, $s1: the clubs
        0x952B0006,                                   # loop: lhu $t3, 6($t1)
        0x010B602B,                                   # sltu $t4, $t0, $t3: after yours?
        0x016C5823,                                   # subu $t3, $t3, $t4: up one
        0xA52B0006,                                   # sh   $t3, 6($t1)
        0x254AFFFF,                                   # addiu $t2, $t2, -1
        branch_word(0x15400000, cave + 0x30, loop),   # bnez $t2, loop
        0x25290008,                                   #  addiu $t1, $t1, 8
        0xA6510006,                                   # sh   $s1, 6($s2): yours last
        branch_word(0x10000000, cave + 0x3C, back),   # b    back
        0)                                            #  nop


def plan_start_bottom(f, img):
    """Jobs for --mod start-bottom."""
    branch, back = START_BOTTOM_BRANCH, START_BOTTOM_BACK
    old_rank, cave = START_BOTTOM_OLD_RANK, START_BOTTOM_CAVE
    if img.port is not None:
        # where this build has them, as offsets into its SIMPRG.REL
        branch, back, old_rank, cave = (img.port.map(NEGO_FILE, a, 0x10)[1]
                                        for a in (branch, back, old_rank, cave))
    new_cave = start_bottom_cave(cave, old_rank, back)
    return word_jobs(f, img, "start-bottom", [
        (NEGO_FILE, START_BOTTOM_BRANCH, words(START_BOTTOM_BRANCH_OLD),
         words(branch_word(0x10000000, branch, cave)),
         "%s 0x%x (the world ranking: to the new code)" % (NEGO_FILE, START_BOTTOM_BRANCH)),
        (NEGO_FILE, START_BOTTOM_CAVE, words(*START_BOTTOM_CAVE_OLD), words(*new_cave),
         "%s 0x%x (the world ranking: a new club last)" % (NEGO_FILE, START_BOTTOM_CAVE))])


# third-tier, the game over: finishing in the second division's bottom ends the
# game after one season, not two running (Nexxus's third-tier idea,
# DOC/LMASTER_MOD.md). SIMPRG.REL 0x15d958 (from 2007, with your club in
# the second division) reads your final rank in the latest season ($s1)
# and the one before ($s0) and returns 1 when both are past the
# division's line (0x15d8f0). The new code skips the test that the
# earlier record exists and returns 1 on the latest season alone. The
# warning before it (0x15da60: this season's live rank and last season's)
# likewise warns on this season alone: the last-season record is neither
# required nor read. Branches only, since the overlay is relocated.
# Both also start from 2006, not 2007: the year end reads the season's own
# year (2006 for 2006-07), so retail spares your first real season; with a
# third tier to fall into, finishing last in it now ends the game too
# (Nexxus's report and choice, LMASTER Mod 0.9.0 max, 2026-12-15). The
# opening playoffs (2005) stay outside the check.
ONE_SEASON_END = (
    simprg_word(0x15d978, 0x2c6307d7, 0x2c6307d6, "game over: from 2006"),
    simprg_word(0x15da80, 0x2c6307d7, 0x2c6307d6, "warning: from 2006"),
    simprg_word(0x15da08, 0x5200000f, 0x00000000, "game over: no earlier season needed"),
    simprg_word(0x15da34, 0x92030004, 0x10000004, "game over: the latest season decides"),
    simprg_word(0x15da38, 0x0083182a, 0x24020001, "game over: the latest season decides"),
    simprg_word(0x15daf0, 0x5040000c, 0x00000000, "warning: no last season needed"),
    simprg_word(0x15dafc, 0x90510004, 0x00000000, "warning: last season not read"),
    simprg_word(0x15db18, 0x14600002, 0x10000002, "warning: this season decides"),
)


# --- LMASTER code segment and the bigger save (DOC/LMASTER_MOD.md) -----------

# A small MIPS encoder for the code the switches add, so it reads as
# instructions. Register numbers as the EE names them.
ZERO, AT, V0, V1, A0, A1, A2, A3, T0, T1, T2 = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
S0, S1, S2, S3, S5, SP, RA = 16, 17, 18, 19, 21, 29, 31
T3, T4, T5, T6, T7, T8, T9 = 11, 12, 13, 14, 15, 24, 25


def _i(op, rs, rt, imm):
    return op << 26 | rs << 21 | rt << 16 | imm & 0xFFFF


def _r(rs, rt, rd, funct):
    return rs << 21 | rt << 16 | rd << 11 | funct


def addiu(rt, rs, imm): return _i(0x09, rs, rt, imm)
def slti(rt, rs, imm): return _i(0x0A, rs, rt, imm)
def sltiu(rt, rs, imm): return _i(0x0B, rs, rt, imm)
def andi(rt, rs, imm): return _i(0x0C, rs, rt, imm)
def ori(rt, rs, imm): return _i(0x0D, rs, rt, imm)
def lui(rt, imm): return _i(0x0F, 0, rt, imm)
def lw(rt, off, rs): return _i(0x23, rs, rt, off)
def lbu(rt, off, rs): return _i(0x24, rs, rt, off)
def lh(rt, off, rs): return _i(0x21, rs, rt, off)
def lhu(rt, off, rs): return _i(0x25, rs, rt, off)
def sh(rt, off, rs): return _i(0x29, rs, rt, off)
def sb(rt, off, rs): return _i(0x28, rs, rt, off)
def sw(rt, off, rs): return _i(0x2B, rs, rt, off)
def ld(rt, off, rs): return _i(0x37, rs, rt, off)
def sd(rt, off, rs): return _i(0x3F, rs, rt, off)
def lq(rt, off, rs): return _i(0x1E, rs, rt, off)     # 128-bit, as the game saves s registers
def sq(rt, off, rs): return _i(0x1F, rs, rt, off)
def beqz(rs, off): return _i(0x04, rs, 0, off)       # off in words from the delay slot
def bnez(rs, off): return _i(0x05, rs, 0, off)
def addu(rd, rs, rt): return _r(rs, rt, rd, 0x21)
def subu(rd, rs, rt): return _r(rs, rt, rd, 0x23)
def sltu(rd, rs, rt): return _r(rs, rt, rd, 0x2B)
def sll(rd, rt, sa): return rt << 16 | rd << 11 | sa << 6
def srl(rd, rt, sa): return rt << 16 | rd << 11 | sa << 6 | 0x02
def move(rd, rs): return _r(rs, 0, rd, 0x2D)         # daddu rd, rs, $zero
def mult3(rd, rs, rt): return _r(rs, rt, rd, 0x18)   # the R5900's three-operand mult
def movn(rd, rs, rt): return _r(rs, rt, rd, 0x0B)
def jr(rs): return _r(rs, 0, 0, 0x08)
def j(target): return 0x08000000 | (target >> 2 & 0x3FFFFFF)
def jal(target): return 0x0C000000 | (target >> 2 & 0x3FFFFFF)
def divu(rs, rt): return _r(rs, rt, 0, 0x1B)
def mfhi(rd): return _r(0, 0, rd, 0x10)
def mflo(rd): return _r(0, 0, rd, 0x12)
def movn(rd, rs, rt): return _r(rs, rt, rd, 0x0B)      # if $rt != 0: $rd = $rs
def movz(rd, rs, rt): return _r(rs, rt, rd, 0x0A)      # if $rt == 0: $rd = $rs
def xor(rd, rs, rt): return _r(rs, rt, rd, 0x26)
def slt(rd, rs, rt): return _r(rs, rt, rd, 0x2A)
NOP = 0


def words(*ws):
    return struct.pack("<%dI" % len(ws), *ws)



# full-growth (LMASTER max, in balance; Nexxus's idea, 2026-12-11): a player can grow to
# his ability's cap, not only to its growth limit, and a growth spurt can take him past
# the cap. Each ability holds {exp, growth limit, cap} (PlPinfo +0xa + 6 x ability); the
# limit starts at 87% of the cap (plPinfo_InitAbil 0x21b470) and only a spurt raises it.
# Every gain goes through pwkGUtl_AddExp (0x246028): weekly training (SIMPRG.REL
# 0x15a844, 0x15aa54), match growth (pwkMatchGrow_Grow), the spurts, the item boosts
# (0x2102d0, the match's copy only) and the age decline (a negative gain). It clamped
# exp + gain to the limit, then to 0xffff and 0. Rewritten in its own 18 words, it
# clamps to max(limit, cap) instead; the 0xffff clamp goes, as both are u16. The spurt
# (pwkExplo_SetExploExp 0x243348) raised the limit by its gain but no higher than the
# cap (0x243448 lhu $v1, 0xe($s1)); it now stops at 0xffff, so a spurt past the cap
# lets training follow. The cap itself is left alone: the scouts' requirements
# (pwkTeam_UpdatePlayerCandidatesLotLast 0x260478) read it. A computer club's players
# are rebuilt from the database whenever the game needs them (plPinfo_InitDb), so this
# changes only players whose experience is saved: yours.
# The computer clubs keep up (Nexxus's choice, 2026-12-11). In a match a computer club's
# players are built by 0x24aca0: each ability's database level x F / 200, F = 2 x
# (R2[effective rank] + a regulations term) + an age term, the effective rank read from a
# grid by 31 - club rank and mDifficulty (DOC/PBDATA_FORMAT.md, "A computer club's
# players in a match"). Retail R2 (0x54f5e0, 32 bytes) tops out at 83, so a rank-31 club
# at full progress plays at about 83-88% of its database level, below the 100% of cap
# your players now reach. Effective ranks 25-31 now ramp to 95, so that club plays at
# about 100%; ranks 0-24 (a rank-31 club at mDifficulty 0-1 reads 24) keep retail's.
GROW_ADDEXP, GROW_SPURT = 0x246028, 0x243448
GROW_RANK_TERM = 0x54F5E0                     # R2: the rank term by effective rank 0-31
GROW_RANK_OLD = bytes((38, 45, 48, 50, 52, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64,
                       65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 79, 81, 83))
GROW_RANK_NEW = GROW_RANK_OLD[:25] + bytes((77, 80, 83, 86, 89, 92, 95))
FULL_GROWTH_AT = (GROW_ADDEXP, GROW_SPURT, GROW_RANK_TERM)    # for gamever.py check
GROW_ADDEXP_OLD = (addiu(V0, ZERO, 6), addiu(T0, A0, 0xA), mult3(A1, A1, V0),
                   ori(T1, ZERO, 0xFFFF), addiu(A3, ZERO, -1), addu(T0, T0, A1),
                   addu(A0, A0, A1), lhu(V0, 0, T0), lhu(A1, 0xC, A0), addu(V0, V0, A2),
                   slt(V1, A1, V0), movn(V0, A1, V1), slt(A0, T1, V0), movn(V0, T1, A0),
                   slt(A3, A3, V0), movz(V0, ZERO, A3), jr(RA), sh(V0, 0, T0))
GROW_ADDEXP_NEW = (addiu(V0, ZERO, 6), addiu(T0, A0, 0xA), mult3(A1, A1, V0),
                   addiu(A3, ZERO, -1), NOP,             # two words before the product, as before
                   addu(T0, T0, A1),                     # the ability's {exp, limit, cap}
                   lhu(V0, 0, T0), lhu(A1, 2, T0), lhu(A0, 4, T0),
                   addu(V0, V0, A2),                     # exp + gain
                   slt(V1, A1, A0), movn(A1, A0, V1),    # the ceiling: max(limit, cap)
                   slt(V1, A1, V0), movn(V0, A1, V1),    # no higher than the ceiling
                   slt(A3, A3, V0), movz(V0, ZERO, A3),  # and no lower than 0
                   jr(RA), sh(V0, 0, T0))


def full_growth_words():
    return [sles_words(GROW_ADDEXP, GROW_ADDEXP_OLD, GROW_ADDEXP_NEW,
                       "pwkGUtl_AddExp: growth up to the cap, or a spurt's limit past it"),
            sles_word(GROW_SPURT, lhu(V1, 0xE, S1), ori(V1, ZERO, 0xFFFF),
                      "a growth spurt can raise the growth limit past the cap"),
            sles_words(GROW_RANK_TERM, struct.unpack("<8I", GROW_RANK_OLD),
                       struct.unpack("<8I", GROW_RANK_NEW),
                       "the top clubs' match strength keeps up: rank term up to 95")]


def plan_full_growth(f, img):
    """Jobs for --mod full-growth."""
    return word_jobs(f, img, "full-growth", full_growth_words())


# The LMASTER code segment. SLES_541.51 has one loadable segment, which
# ends at file offset 0x46a2dc; the .DVP.overlay sections after it are
# never loaded. A second PT_LOAD program header (the gap after the first,
# at 0x54, is zero) loads cave_load bytes of them (CAVE_LOAD, or all CAVE_SIZE with
# a switch of FULL_LOAD_MODS) at CAVE, in EE RAM below
# the executable that the game leaves zero, above the BIOS's EELOAD
# (0x82000). Code there is reached from the executable and from every
# overlay with plain j/jal. The file keeps its size.
# CAVE_SIZE grew from 0x400 to 0x1400 for club-eras' tables, to 0x4200 for kit-eras' and to
# 0xc000 for kit-standards' (6-byte kit rows) and sponsor-tiers', to 0xc100 for the sponsor tiers' live-rank routine,
# to 0xc300 for the third tiers' records (third-tier, first as tier-menu),
# to 0xc400 for the coach's training plan's 8 rows (training-plan), to 0xc500 for the sponsors'
# ratings code (sponsor-eras), to 0xf400 for the Easter egg sponsors' records, logo tables
# and code (nexxus-sponsors), to 0xf800 for Team Stats' routines (team-stats), to 0xfc00
# for the injury variables of the restored scenes (cut-scenes), to 0x10000 for their
# national team's qualified line,
# and moved down from 0xf8000 to 0xe0000 for room (RAM from 0x94000 to
# 0x100000 is zero in every PCSX2 state read, 2026-11-19; the executable starts at 0x100000)
# (the file's bytes from the cave's start are zero for 0x57d58, to 0x4c20a8, on the PAL and
# the Japanese executable alike, and EE RAM below the executable is free to 0x100000).
# The program header loads CAVE_LOAD bytes, and all CAVE_SIZE only in a build with
# nexxus-sponsors (cave_load, set by cmd_patch), so every other build's executable keeps
# its bytes and its PCSX2 CRC.
CAVE, CAVE_FILE, CAVE_SIZE = 0xE0000, 0x46A350, 0x10000
CAVE_LOAD = 0xC500
cave_load = CAVE_LOAD
# The switches with code or data past CAVE_LOAD: a build with any of them loads the
# whole segment (cmd_patch), or their code would sit in RAM the program header leaves zero.
FULL_LOAD_MODS = ("nexxus-sponsors", "legend-accents", "team-stats", "cut-scenes",
                  "long-matches", "player-popularity")
assert CAVE + CAVE_SIZE <= 0x100000 and CAVE_FILE + CAVE_SIZE <= 0x4C20A8
assert SPONSOR_CAVE == CAVE + 0x300 and GATE_CAVE == CAVE + 0x3A0
assert TIER_RECORDS == CAVE + 0xC100 and TIER_RECORDS + 0x60 + 6 * 0x38 <= TRAIN_TABLE
assert TIER_RECORDS + 0x60 + 6 * 0x38 <= CAVE + 0xC2B0     # world-standing's RANK_STATUS follows
assert TRAIN_TABLE == CAVE + 0xC300 and TRAIN_TABLE + 8 * 7 * 4 <= CAVE + CAVE_LOAD
PHDR2 = 0x54
PAL_SEGMENT_END = 0x46A2DC      # the first segment's file end; the cave's file offset follows it by 0x74
PWORK_GETTER = 0x21D6E0         # plPwork_GetPwork: lui $v1, hi; jr $ra; lw $v0, lo($v1)


class CaveBuild:
    """The constants of the code segment's code that differ between the
    builds: PAL's, or the Japanese ones found from the PAL address of each
    (gamever, and the same functions' own bytes). `exe` is the executable's
    file name for the bytes written at a raw file offset (the ELF header,
    the cave), which aren't addresses to translate."""

    def __init__(self, f, img):
        if img.port is None:
            self.exe, self.cave_file = SLES_FILE, CAVE_FILE
            self.bit_read, self.bit_write = _BIT_READ, _BIT_WRITE
        else:
            self.exe = JP_EXE_FILE
            # The first segment's file offset and size (program header 0, at 0x34).
            offset, = struct.unpack("<I", read_raw(f, img, self.exe, 0x34 + 4, 4))
            size, = struct.unpack("<I", read_raw(f, img, self.exe, 0x34 + 16, 4))
            self.cave_file = offset + size + CAVE_FILE - PAL_SEGMENT_END
            import gamever
            path = img.port.copy(JP_EXE_FILE)
            self.bit_read, self.bit_write = (gamever.at(path, a) for a in (_BIT_READ, _BIT_WRITE))
        # The jump back from each block 5 serializer's dispatcher, and the
        # pwork getter's address parts, as this build's code holds them.
        # (the wrapper finds the serializer's third word from the return
        # address, so both offsets are this build's)
        def here(off):
            return img.port.map(SAVE_FILE, off, 4)[1] if img.port is not None else off
        self.back = {kind: here(back) for kind, _, _, back in BLOCK5_HOOKS}
        self.start = {kind: here(start) for kind, start, _, _ in BLOCK5_HOOKS}
        getter = struct.unpack("<3I", read_at(f, img, SLES_FILE, PWORK_GETTER - EXE_BASE, 12))
        if getter[0] >> 16 != 0x3C03 or getter[2] >> 16 != 0x8C62:     # lui $v1 / lw $v0, lo($v1)
            raise ValueError("%s 0x%x isn't plPwork_GetPwork's lui/jr/lw" % (SLES_FILE, PWORK_GETTER))
        self.pwork = (getter[0] & 0xFFFF, getter[2] & 0xFFFF)
        self._jp_exe = img.port.copy(JP_EXE_FILE) if img.port is not None else None

    def addr(self, pal):
        """This build's address for the executable's PAL address `pal`: a
        function, a code place or a table (gamever); PAL's own on PAL."""
        if self._jp_exe is None:
            return pal
        import gamever
        return gamever.at(self._jp_exe, pal)


_BIT_READ, _BIT_WRITE = 0x20C200, 0x20C1C0       # _plBits_BitRead(bits, n, signed), BitWrite(bits, v, n, signed)

# third-tier, the bigger save (machinery any feature may use). The blocks' sizes
# (getSize: table 0x533ac8, size + 8) decide the allocation, which
# PlPworkTask (0x21d6f0) sums, and the layout CRC.
# - Block 2 (the other clubs) gains 18 records of 0xa8, 440-457, for
#   clubs 442-459; its serializers' loops go to 458 (SAVEPRG.REL 0x29548
#   read, 0x1b844 write). pwkOteam_Team2Otindex (0x24b7e8) still sends
#   those clubs to record 1 (club 3's: it maps only 3-441, and
#   pwkOteam_GetPointer turns -1 into record 1); the third tier's phase 2
#   raises its bound.
# - Block 5 gains seven past records of 0x98 at its old end (0xb50d0) for
#   competitions 49-55, the third tiers 50-55 among them.
#   pwkRec_GetCompePastRecord (0x253590) is rewritten in its own 23 words
#   to take competitions up to 55 and send 49 on there (offset compe x
#   0x98 + 0x260 below 49, + 0xb33b8 from 49), with plPwork_GetPwork
#   (lui/lw of 0x3909a8) inlined to make room. Block 5's serializers (read
#   0x29838, write 0x1bad8) jump to a wrapper in the code segment, which
#   runs the two instructions it displaced, lets the serializer finish,
#   then reads or writes the new bytes, 8 bits each. The dispatchers call
#   them with jalr, so $ra is the overlay's base + 0x2b9fc (read) or
#   + 0x2ba34 (write), which locates the rest of the serializer.
# Saves of a disc with this switch don't load in the retail game, nor
# the other way round (the layout CRC differs); use it with mod-saves.
PWORK_SIZE_TABLE = 0x533AC8
BLOCK2_ADD, BLOCK5_ADD = 18 * 0xA8, 7 * 0x98
BLOCK5_OLD = 0xB50D0
SAVE_EXPAND_SIZES = ((2, 73928, 73928 + BLOCK2_ADD), (5, 741592, 741592 + BLOCK5_ADD))
PAST_RECORD = 0x253590
PAST_RECORD_OLD = bytes.fromhex(
    "e0ffbd271000b07f2d8080003100022a0d0040100000bfffb875080c000000002d2040004a76080c"
    "050005242d1840000500601098000224181002026002422402000010211062002d1000001000b07b"
    "0000bfdf0800e0032000bd27")
PAST_RECORD_NEW = words(
    addiu(SP, SP, -0x20), sd(RA, 0, SP), sq(S0, 0x10, SP),
    sltiu(V0, A0, 0x38),                      # competitions 0-55
    beqz(V0, 14), addiu(V1, ZERO, 0x98),      # else return 0 ($v0 is 0)
    mult3(S0, A0, V1),                        # compe x 0x98
    slti(V1, A0, 0x31),
    addiu(S0, S0, 0x260),
    lui(V0, 0xB), ori(V0, V0, 0x3158),        # 0xb33b8 - 0x260: from 49, past the old end
    movn(V0, ZERO, V1), addu(S0, S0, V0),
    lui(V1, 0x39), lw(A0, 0x9A8, V1),         # plPwork_GetPwork
    jal(0x21D928), addiu(A1, ZERO, 5),        # get(5)
    addu(V1, V0, S0), movn(V0, V1, V0),       # block 5 + offset, or 0 with no block
    ld(RA, 0, SP), lq(S0, 0x10, SP), jr(RA), addiu(SP, SP, 0x20))
SAVE_LOOPS = ((0x29548, 0x2AA301B8, 0x2AA301CA, "block 2 read: 458 records"),
              (0x1B844, 0x2AA201B8, 0x2AA201CA, "block 2 write: 458 records"))
# (serializer, its first two words, the base offset $ra holds, wrapper)
_VARS = CAVE + 0x200
SAVE_CAVE_SIZE = 0x280      # the save wrappers' part of the segment: code, then _VARS
BLOCK5_HOOKS = (("read", 0x29838, (0x27BDFF10, 0x7FB70070), 0x2B9FC),
                ("write", 0x1BAD8, (0x27BDFF00, 0x7FB70080), 0x2BA34))


def _block5_wrapper(at, hook, build):
    """The wrapper for one block 5 serializer, placed at CAVE address `at`."""
    kind, _, (first, second), _ = hook
    start, back = build.start[kind], build.back[kind]
    after = at + 4 * 12
    delta = start + 8 - back                         # the serializer's third word, from $ra
    head = [second,                                  # the displaced sq; the addiu ran in the delay slot
            lui(T0, (_VARS + 0x8000) >> 16), sw(A0, _VARS & 0xFFFF, T0), sw(A1, (_VARS + 4) & 0xFFFF, T0),
            sw(RA, (_VARS + 8) & 0xFFFF, T0),
            lui(T2, (delta + 0x8000) >> 16 & 0xFFFF), addiu(T2, T2, delta), addu(T1, RA, T2),
            lui(RA, after >> 16), ori(RA, RA, after & 0xFFFF),
            jr(T1), NOP]
    if kind == "read":
        body = [move(A0, S1), addiu(A1, ZERO, 8), jal(build.bit_read), move(A2, ZERO),
                sb(V0, 0, S0)]
    else:
        body = [move(A0, S1), lbu(A1, 0, S0), addiu(A2, ZERO, 8), jal(build.bit_write),
                move(A3, ZERO)]
    loop = len(body)
    tail = ([addiu(SP, SP, -0x30), sq(S0, 0, SP), sq(S1, 0x10, SP), sq(S2, 0x20, SP),
             lui(T0, (_VARS + 0x8000) >> 16), lw(S1, _VARS & 0xFFFF, T0), lw(S0, (_VARS + 4) & 0xFFFF, T0),
             lui(T2, BLOCK5_OLD >> 16), ori(T2, T2, BLOCK5_OLD & 0xFFFF), addu(S0, S0, T2),
             addiu(S2, ZERO, BLOCK5_ADD)]
            + body
            + [addiu(S2, S2, -1), bnez(S2, -(loop + 2)), addiu(S0, S0, 1),
               lq(S0, 0, SP), lq(S1, 0x10, SP), lq(S2, 0x20, SP), addiu(SP, SP, 0x30),
               lui(T0, (_VARS + 0x8000) >> 16), lw(RA, (_VARS + 8) & 0xFFFF, T0), jr(RA), NOP])
    return words(*(head + tail))


def save_expand_cave(build):
    """The code segment's bytes: the two block 5 wrappers, then the
    wrappers' variables at CAVE + 0x200, zero."""
    out, at = b"", {}
    for hook in BLOCK5_HOOKS:
        at[hook[0]] = CAVE + len(out)
        out += _block5_wrapper(CAVE + len(out), hook, build)
    if len(out) > _VARS - CAVE:
        raise ValueError("the wrappers outgrow their space")
    return out.ljust(CAVE_SIZE, b"\0"), at


def phdr2(build):
    """The second program header: PT_LOAD, the build's cave file offset at
    CAVE, RWX, cave_load bytes."""
    return struct.pack("<8I", 1, build.cave_file, CAVE, CAVE, cave_load, cave_load, 7, 0x10)


def code_segment_words(f, img):
    """Words that load the LMASTER code segment: e_phnum 2 and the second
    program header. Any switch that puts code there includes them (the
    segment's bytes are each switch's own)."""
    build = CaveBuild(f, img)
    e_phnum = read_raw(f, img, build.exe, 0x2C, 2)
    if e_phnum not in (b"\x01\x00", b"\x02\x00"):
        raise ValueError("%s has %d program headers" % (build.exe, e_phnum[0]))
    return [(build.exe, 0x2C, b"\x01\x00", b"\x02\x00", "%s e_phnum 2" % build.exe),
            (build.exe, PHDR2, bytes(32), phdr2(build),
             "%s program header 1: the LMASTER code segment at 0x%x" % (build.exe, CAVE))]


def save_grow_words(f, img):
    """Words that grow the save: the blocks' sizes (SAVE_EXPAND_SIZES),
    block 2's serializer loops (SAVE_LOOPS), and block 5's serializers
    jumping to the wrappers in the code segment's first SAVE_CAVE_SIZE
    bytes, which save and load BLOCK5_ADD bytes from BLOCK5_OLD. A
    feature that needs more room raises these; the third tier uses them
    for clubs 442-459 and competitions 49-55."""
    build = CaveBuild(f, img)
    cave, at = save_expand_cave(build)
    cave = cave[:SAVE_CAVE_SIZE]                # the rest is the third tier's own code
    held_cave = read_raw(f, img, build.exe, build.cave_file, SAVE_CAVE_SIZE)
    words_ = [(build.exe, build.cave_file, held_cave if held_cave != cave else bytes(SAVE_CAVE_SIZE), cave,
               "%s 0x%x (the code segment's bytes, unloaded .DVP data before)"
               % (build.exe, build.cave_file))]
    for block, old, new in SAVE_EXPAND_SIZES:
        words_.append(sles_word(PWORK_SIZE_TABLE + 4 * block, old, new,
                                "block %d size %d" % (block, new - 8)))
    for off, old, new, what in SAVE_LOOPS:
        words_.append((SAVE_FILE, off, struct.pack("<I", old), struct.pack("<I", new),
                       "%s 0x%x (%s)" % (SAVE_FILE, off, what)))
    for hook in BLOCK5_HOOKS:
        kind, start, (first, second), _ = hook
        words_.append((SAVE_FILE, start, words(first, second), words(j(at[kind]), first),
                       "%s 0x%x (block 5 %s: the wrapper at 0x%x)" % (SAVE_FILE, start, kind,
                                                                      at[kind])))
    return words_


def past_record_words(f, img):
    """pwkRec_GetCompePastRecord rewritten to send competitions 49-55 to
    block 5's added end. The rewrite inlines plPwork_GetPwork, so it holds
    that function's global's address parts, as the build's own code has
    them."""
    hi, lo = CaveBuild(f, img).pwork
    new = PAST_RECORD_NEW[:4 * 13] + words(lui(V1, hi), lw(A0, lo, V1)) + PAST_RECORD_NEW[4 * 15:]
    return [(SLES_FILE, PAST_RECORD - EXE_BASE, PAST_RECORD_OLD, new,
             "%s 0x%x (pwkRec_GetCompePastRecord: competitions 49-55 at block 5's end)"
             % (SLES_FILE, PAST_RECORD))]


# The save code of a third-tier disc, without the disc: save.py and the save
# editor read a career saved on LMASTER full or max (layout CRC 0x6ca1 on PAL)
# with the executable and SAVEPRG.REL as third-tier leaves them. The layout
# comes from the code segment and save_grow_words alone (block sizes, block 2's
# loops, block 5's wrappers); the switch's other words don't touch the
# serializers, so they are left out.
SAVE_CODE_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               ".cache", "save_code")


class LooseImage:
    """An extracted disc's executable and DLL/SAVEPRG.REL laid out in one
    file (`path`) as Image finds a disc image's files outside DATA.CVM, one
    after the other on sector boundaries, so the switches' word lists plan
    against them as they do against the disc (and through Port on the
    Japanese release)."""
    kind = "disc image"
    entry = Image.entry
    offset = Image.offset

    def __init__(self, iso_dir, path):
        import gamever
        self.path, self.files, out = path, {}, b""
        for name in (os.path.basename(gamever.exe_path(iso_dir)), "DLL/SAVEPRG.REL"):
            with open(os.path.join(iso_dir, name), "rb") as f:
                data = f.read()
            e = IsoEntry(DISC + name, len(out) // SECTOR, len(data), False, None)
            self.files[e.path.upper()] = e
            out += data.ljust(sectors(len(data)) * SECTOR, b"\0")
        with open(path, "wb") as f:
            f.write(out)
        self.port = Port(self) if norm(JP_EXE_FILE) in self.files else None


def save_code(iso_dir):
    """(SAVEPRG.REL path, executable path): copies of `iso_dir`'s two files
    (a retail disc's, PAL or Japanese) with the third tier's bigger save,
    for save.Game. Built once into .cache/save_code/, keyed by the retail
    files' bytes; raises ValueError if they aren't the retail ones."""
    import gamever
    import hashlib
    exe = gamever.exe_path(iso_dir)
    names = (os.path.basename(exe), "DLL/SAVEPRG.REL")
    h = hashlib.sha1()
    for name in names:
        with open(os.path.join(iso_dir, name), "rb") as f:
            h.update(f.read())
    out = os.path.join(SAVE_CODE_CACHE, h.hexdigest()[:16])
    paths = [os.path.join(out, name) for name in names]
    if not all(os.path.exists(p) for p in paths):
        os.makedirs(os.path.join(out, "DLL"), exist_ok=True)
        img = LooseImage(iso_dir, os.path.join(out, "loose.bin"))
        with open(img.path, "rb") as f:
            jobs, notes = word_jobs(f, img, "third-tier",
                                    code_segment_words(f, img) + save_grow_words(f, img))
            if notes:
                raise ValueError("%s already holds the bigger save; give a retail disc's files"
                                 % iso_dir)
            if img.port is not None:
                jobs = img.port.jobs(jobs)          # PAL offsets -> the Japanese files'
            files = {norm(e.path): bytearray(read_file(f, img, e.path)[1])
                     for e in img.files.values()}
        for job in jobs:
            data = files[norm(img.entry(job.file).path)]
            data[job.off:job.off + len(job.data)] = job.data
        for name, p in zip(names, paths):
            with open(p + ".new", "wb") as f:
                f.write(files[norm(DISC + name)])
            os.replace(p + ".new", p)
        os.remove(img.path)
    return paths[1], paths[0]


# Relaying a function's stack frame, for buffers that grow: the frame
# size in its prologue and epilogue (addiu $sp, $sp, -/+frame), every
# load or store based on $sp (lq/sq, the s registers' saves, included),
# and every addiu/ori rt, $sp, imm that takes a buffer's address move by
# `shifts`; offsets past the frame (the caller's) move with its size.
# Anything else that touches $sp is refused, since it can't be mapped.
_SP_MEM = {0x1A, 0x1B, 0x1E, 0x1F, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27,
           0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x31, 0x35, 0x37, 0x39, 0x3D, 0x3F}


def relay_frame(code, addr, frame, new_frame, shifts):
    """`code` (a function's bytes at address `addr`) with its stack frame
    grown from `frame` to `new_frame` bytes. `shifts` is [(offset, delta)]
    in rising order: an offset from there on moves by delta (until the
    next). Raises ValueError for a use of $sp it can't map."""
    def move(off):
        if off >= frame:
            return off + new_frame - frame
        delta = 0
        for lo, d in shifts:
            if off >= lo:
                delta = d
        return off + delta

    out = []
    for k, w in enumerate(struct.unpack("<%dI" % (len(code) // 4), code)):
        op, rs, rt = w >> 26, (w >> 21) & 31, (w >> 16) & 31
        imm = w & 0xFFFF
        simm = imm - 0x10000 if imm & 0x8000 else imm
        where = addr + 4 * k
        if op == 0x09 and rs == SP and rt == SP:
            if simm not in (-frame, frame):
                raise ValueError("0x%x: $sp moves by %d, not the frame" % (where, simm))
            w = addiu(SP, SP, -new_frame if simm < 0 else new_frame)
        elif op in _SP_MEM and rs == SP or op == 0x09 and rs == SP:
            new = move(simm)
            if not -0x8000 <= new < 0x8000:
                raise ValueError("0x%x: offset 0x%x moves out of range" % (where, new))
            w = w & ~0xFFFF | new & 0xFFFF
        elif op == 0x0D and rs == SP:
            w = addiu(rt, SP, move(imm))         # ori rt, $sp, imm is $sp + imm
        elif op == 0 and SP in (rs, rt) and w & 0x3F in (0x21, 0x2D) and (w >> 11) & 31 != SP:
            # A copy of $sp, or $sp plus an index: a buffer at offset 0,
            # which must stay put (the index is the caller's to check)
            if move(0) != 0:
                raise ValueError("0x%x: $sp taken as a base, but offset 0 moves" % where)
        elif SP in (rs, rt) and not (op == 0 and (w >> 11) & 31 == SP and w & 0x3F in (0x21, 0x2D)):
            raise ValueError("0x%x: %08x uses $sp in a way that can't be mapped" % (where, w))
        out.append(w)
    return words(*out)


# third-tier, clubs 442-459: the tutorial's third-tier opponents become
# full clubs like 3-441 (the LMASTER third tier, phase 2a; needs
# the bigger save's block 2 records). DOC/CLUB_LIMITS.md sorts every site.
# - pwkOteam_Team2Otindex (0x24b7e8) maps clubs 3-459 to records 1-457.
# - The checks for a resident club (club < 442, club - 2 < 440, club - 3
#   < 439) take 442-459 in, and the non-resident path (0x24d65c) leaves
#   them out.
# - Three special cases for 442-459 are off (club - 442 < 18 never
#   holds): purchase offers skip their players (0x2289ec), team data are
#   built as non-resident (0x24bb10), the detail screen's page type 4
#   (0x288460).
# - The loops over clubs whose bodies work one club at a time through
#   block 2 (no buffer sized for 441) run to 459: set-up (pwkOteam_Init
#   with OTEAMMEMBER.TBB's 18 new squads, Init2), core info, the database
#   make, friendship by branch, player and youth candidates, the offers'
#   squad fill, and the year start (YRSTPRG.REL).
# Loops that fill buffers sized for 441 clubs stay as they are, so they
# leave 442-459 out until phase 2b relays them.
TIER_EXE = (    # (address, old immediate, new immediate, what)
    (0x24B7FC, 0x1B7, 0x1C9, "pwkOteam_Team2Otindex: clubs 3-459"),
    (0x24B930, 0x1BA, 0x1CC, "pwkOteam_GetOpinfoPointer: resident to 459"),
    (0x24BEF8, 0x1BA, 0x1CC, "pwkOteam_GetRank: resident to 459"),
    (0x24BFA0, 0x1BA, 0x1CC, "pwkOteam_GetWorldClubRank: resident to 459"),
    (0x24BCD4, 0x1B8, 0x1CA, "pwkOteam_GetTeamData: resident to 459"),
    (0x24A788, 0x1B8, 0x1CA, "pwkOteam_Init squad: resident to 459"),
    (0x24A738, 0x1BA, 0x1CC, "pwkOteam_Init: squads to club 459"),
    (0x24A60C, 0x1BA, 0x1CC, "pwkOteam_Init2: to club 459"),
    (0x24671C, 0x1BA, 0x1CC, "pwkMatchGrow_Grow: resident to 459"),
    (0x24829C, 0x1B8, 0x1CA, "transfer money: resident to 459"),
    (0x228C9C, 0x1B8, 0x1CA, "plTeam_IsPurchaseOKFromCOM: resident to 459"),
    (0x2228B0, 0x1B9, 0x1CB, "CAcquirePlayer::PickupPlayer: to club 459"),
    (0x2551B8, 0x1BA, 0x1CC, "rental by friendship: resident to 459"),
    (0x255278, 0x1BA, 0x1CC, "rental by branch: resident to 459"),
    (0x25A8C4, 0x1B8, 0x1CA, "pwkTeam_AddReleaseList: resident to 459"),
    (0x284DCC, 0x1B8, 0x1CA, "CDetailManager::ConvertPlayer_Type: resident to 459"),
    (0x284E5C, 0x1B8, 0x1CA, "CDetailManager::ConvertPlayer_Type: resident to 459"),
    (0x24D65C, 0x1BA, 0x1CC, "non-resident from club 460"),
    (0x2289EC, 0x12, 0, "plTeam_CheckPurchaseOffer: no 442-459 exception"),
    (0x24BB10, 0x12, 0, "pwkOteam_GetTeamData: no 442-459 exception"),
    (0x288460, 0x12, 0, "CDetailManager::ConvertTeam: no page type 4"),
    (0x20D314, 0x1BA, 0x1CC, "updatePlCoreInfoSub: to club 459"),
    (0x2230E0, 0x1BA, 0x1CC, "CMakeDataBase::MakeDB: to club 459"),
    (0x24A8D4, 0x1BA, 0x1CC, "friendship, branch set up: to club 459"),
    (0x24A944, 0x1BA, 0x1CC, "friendship, branch removed: to club 459"),
    (0x2607D4, 0x1BA, 0x1CC, "player candidates: to club 459"),
    (0x260830, 0x1BA, 0x1CC, "player candidates: to club 459"),
    (0x2609D0, 0x1BA, 0x1CC, "player candidates: to club 459"),
    (0x260B58, 0x1BA, 0x1CC, "player candidates: to club 459"),
    (0x262C20, 0x1BA, 0x1CC, "youth candidates: to club 459"),
    (0x22628C, 0x1BA, 0x1CC, "CComOffer::CalcuOfferClub squad fill: to club 459"),
)
TIER_OVERLAYS = (    # (file, offset, old immediate, new immediate, what)
    (NEGO_FILE, 0x9263C, 0x1BA, 0x1CC, "CPlayerSearchWindow_Task::GetPlayerAcquireCost: resident to 459"),
    (NEGO_FILE, 0x69924, 0x1B8, 0x1CA, "CKeyboard_Task::RecoveryInit: resident to 459"),
    (NEGO_FILE, 0x15AFA4, 0x1B8, 0x1CA, "ZinziYouthTeam: resident to 459"),
    (NEGO_FILE, 0x15B488, 0x1B8, 0x1CA, "ZinziMyTeam::DiscardPlayer: resident to 459"),
    (NEGO_FILE, 0x15BC5C, 0x1B8, 0x1CA, "ZinziMyTeam::JoinAllTransfer: resident to 459"),
    # 0x15ad30, called from CPracticeExecute's code (0x158470): a club's
    # rank / 4, up to 7, for a resident club and 0 for any other.
    (NEGO_FILE, 0x15AD4C, 0x1BA, 0x1CC, "practice: the club's rank level, resident to 459"),
    (NEGO_FILE, 0x527C4, 0x1B7, 0x1C9, "loans: clubs 3-459 by the usual checks"),
    (DISC + "DLL/YRSTPRG.REL", 0x17014, 0x1BA, 0x1CC, "year start: to club 459"),
    (DISC + "DLL/YRSTPRG.REL", 0x172AC, 0x1BA, 0x1CC, "year start: to club 459"),
    (DISC + "DLL/YRSTPRG.REL", 0x1783C, 0x1BA, 0x1CC, "year start: to club 459"),
)
OTEAM_FILE = "PARAM/OTEAMMEMBER.TBB"


def _imm_word(f, img, file, off, old, new, what):
    """A word whose 16-bit immediate goes from `old` to `new`, from the
    word the retail file holds there."""
    if img.port is not None:
        img.port.expect(f, file, off, img.port.pal_bytes(file, off, 4))
    w = struct.unpack("<I", read_at(f, img, file, off, 4))[0]
    if w & 0xFFFF not in (old, new):
        raise ValueError("third-tier: %s 0x%x holds %#x, not an immediate %#x"
                         % (file, off, w, old))
    base = w & ~0xFFFF
    return (file, off, struct.pack("<I", base | old), struct.pack("<I", base | new),
            "%s 0x%x (%s)" % (file, off + (EXE_BASE if file == SLES_FILE else 0), what))


def tier_clubs_words(f, img):
    """third-tier's words for clubs 442-459 as full clubs (its
    OTEAMMEMBER.TBB comes from file_tier_clubs)."""
    words = [_imm_word(f, img, SLES_FILE, a - EXE_BASE, old, new, what)
             for a, old, new, what in TIER_EXE]
    words += [_imm_word(f, img, file, off, old, new, what)
              for file, off, old, new, what in TIER_OVERLAYS]
    return words


def file_tier_clubs(f, img, dat):
    """[(target, data)]: OTEAMMEMBER.TBB with squads for clubs 442-459,
    from the image's file and the player database in `dat` (or the
    image's own PBDATA_EU.PAC)."""
    import initteam
    import pbdata
    import tempfile
    _, data = read_file(f, img, OTEAM_FILE)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "OTEAMMEMBER.TBB")
        with open(path, "wb") as g:
            g.write(data)
        ot = initteam.OteamMembers(path)
        if ot.end_team != initteam.OTEAM_END:
            return []                                   # already has them
        pb = os.path.join(tmp, "PBDATA_EU.PAC")
        _, pdata = read_file(f, img, "PARAM/PBDATA_EU.PAC")
        with open(pb, "wb") as g:
            g.write(pdata)
        return [(OTEAM_FILE, initteam.add_tier_squads(ot, pbdata.PbData(pb)))]


# third-tier, the lists: those sized for 441 clubs grow to 459, so the third
# tier's clubs take part in what they feed (phase 2b).
# A list on the stack grows with its function's frame (relay_frame); the
# loops that fill or read it run to 459. DOC/CLUB_LIMITS.md has each one.
# - plTeam_GetClubrankList: 441 x 8 bytes on its stack, sorted.
# - CAcquirePlayer::Execute (the transfer AI): the club-rank list and the
#   clubs that buy this time, 441 words each on its stack, filled by
#   GetExecuteTeamList; CContractReform::GetExecuteTeamList's rank list.
# - GetOfferClub (offers for your players): a flag per club and four lists
#   of clubs (stride 0x6e8, an immediate), with SetLotClub's bound.
# - SIMPRG.REL ClubRank (the world ranking): 441 x 8 bytes on the stack
#   of its club update (0x150680), and the loops over clubs of its
#   helpers; the points live in block 2. The past-record points by nation
#   (0x1521e0) take 442-459's nation from the club like the others.
# - SIMPRG.REL CReport_month's club lists by nation and region (50 at
#   most, so they can't overflow).
# - SIMPRG.REL 0x8e0, a nation's clubs for Information > Club Info >
#   Other Club Info (0x1848) and the map window's counts (0x1ae8): clubs
#   2-441 of the nation, 50 at most, which its callers' lists hold. With
#   the tier a nation has 47 clubs at most, so none is cut off.
# Left as they are: ScheEuro_TeamEntryList's lists (clubs 3-440, at most
# 440, for the European places by rank: the third tier gets there by its
# league and cup records), the club editor's list (CEDITPRG.REL 0x2d84,
# capped by its caller) and Msg's 441-entry jump tables (message
# variables, not clubs).
TIER_LIST_RELAYS = (    # (file, start, end, frame, new frame, shifts, [(address, old, new)])
    (SLES_FILE, 0x22C098, 0x22C180, 0xE20, 0xEB0, [(0xDC8, 0x90)],
     [(0x22C09C, 0x1B8, 0x1CA), (0x22C0E8, 0x1B9, 0x1CB), (0x22C10C, 0x1BA, 0x1CC),
      (0x22C118, 0x1B9, 0x1CB), (0x22C138, 0x1B9, 0x1CB), (0x22C144, 0x1B8, 0x1CA)],
     "plTeam_GetClubrankList: 459 clubs"),
    (SLES_FILE, 0x221720, 0x2218B0, 0xE90, 0xF10, [(0x6F0, 0x40), (0xDE0, 0x80)], [],
     "CAcquirePlayer::Execute: two lists of 459"),
    (SLES_FILE, 0x223E10, 0x223EE0, 0x730, 0x770, [(0x6F0, 0x40)],
     [(0x223EB8, 0x1B9, 0x1CB)],
     "CContractReform::GetExecuteTeamList: 459 clubs"),
    (SLES_FILE, 0x2256F8, 0x225AA0, 0x2360, 0x24B0,
     [(0x700, 0x40), (0xDF0, 0x80), (0x14D8, 0xC8), (0x1BC0, 0x110), (0x22B0, 0x150)],
     [(0x225808, 0x1BA, 0x1CC), (0x225864, 0x1B9, 0x1CB), (0x2258E8, 0x1BA, 0x1CC),
      (0x225974, 0x1BA, 0x1CC), (0x2259D0, 0x6E8, 0x730)],
     "GetOfferClub: five lists of 460"),
    (NEGO_FILE, 0x150680, 0x150738, 0xDF0, 0xE80, [(0xDC8, 0x90)],
     [(0x150684, 0x1B8, 0x1CA), (0x1506D8, 0x1B9, 0x1CB), (0x15071C, 0x1B9, 0x1CB)],
     "ClubRank club update: 459 clubs"),
)
TIER_LIST_EXE = (
    (0x221D94, 0x1B9, 0x1CB, "CAcquirePlayer::GetExecuteTeamList: 459 clubs"),
    (0x221DBC, 0x1B9, 0x1CB, "CAcquirePlayer::GetExecuteTeamList: 459 clubs"),
    (0x2256C8, 0x1BA, 0x1CC, "SetLotClub: lists of 460"),
)
TIER_LIST_OVERLAYS = tuple(
    [(NEGO_FILE, off, 0x1B9, 0x1CB, "ClubRank: clubs 1-459")
     for off in (0x150D94, 0x1514F0, 0x151544, 0x151708, 0x1517F4, 0x151AB4, 0x151B20,
                 0x151B7C, 0x151BE8)]
    + [(NEGO_FILE, 0x1521E0, 0x1BA, 0x1CC, "ClubRank: past-record points by the club's nation"),
       (NEGO_FILE, 0xA1194, 0x1BA, 0x1CC, "CReport_month: clubs of a nation to 459"),
       (NEGO_FILE, 0xA1244, 0x1BA, 0x1CC, "CReport_month: clubs of a region to 459"),
       (NEGO_FILE, 0xA12F0, 0x1BA, 0x1CC, "CReport_month: clubs of a nation to 459"),
       (NEGO_FILE, 0xA1318, 0x1BA, 0x1CC, "CReport_month: clubs of a region to 459"),
       (NEGO_FILE, 0x918, 0x1BA, 0x1CC, "Other Club Info: clubs of a nation to 459"),
       (NEGO_FILE, 0x1CF850, 0x1B9, 0x1CB, "All Clubs Ranking: clubs 1-459")])
# The All Clubs Ranking screen (SIMPRG.REL 0x84df0, building the list at
# INFORMATION_MODULE + 0x4074, 0xe80 bytes) keeps a pointer per club at
# +8 and an index per club at +0x79c, each with room for 441, and fields
# between them. Each pointer is only the sorted data (+0x798) + 12 x i,
# and the indices are never read, so the builder stops writing both and
# the one reader (CNationRankList_Task 0x84b08) walks the data instead.
TIER_LIST_WORDS = (    # (offset, old word, new word, what)
    (0x85094, 0xAC640000, 0, "All Clubs Ranking: no pointer array"),
    (0x850A8, 0xAC520000, 0, "All Clubs Ranking: no index array"),
    (0x84BD4, 0x26B70008, 0x8EB70798, "All Clubs Ranking: lw $s7, 0x798($s5), the data"),
    (0x84BF8, 0x02E31821, 0, "All Clubs Ranking: nop"),
    (0x84C1C, 0x8C740000, 0x02E0A02D, "All Clubs Ranking: move $s4, $s7, entry i"),
    (0x84C24, 0x0080202D, 0x26F7000C, "All Clubs Ranking: addiu $s7, $s7, 12, the next"),
)


def _relay_word(f, img, file, start, end, frame, new_frame, shifts, imms, what):
    """(file, offset, old, new, label) for a function at `start`..`end`
    with its frame relaid and the immediates `imms` changed."""
    base = EXE_BASE if file == SLES_FILE else 0
    old = read_at(f, img, file, start - base, end - start)
    new = bytearray(relay_frame(old, start, frame, new_frame, shifts))
    for addr, was, now in imms:
        k = addr - start
        w = struct.unpack_from("<I", new, k)[0]
        if w & 0xFFFF != was:
            raise ValueError("third-tier: 0x%x holds %#x, not an immediate %#x" % (addr, w, was))
        struct.pack_into("<I", new, k, w & ~0xFFFF | now)
    return (file, start - base, old, bytes(new),
            "%s 0x%x-0x%x (%s)" % (file, start, end, what))


def tier_lists_words(f, img):
    """third-tier's words for the lists of 459 clubs."""
    words_ = [_relay_word(f, img, *r) for r in TIER_LIST_RELAYS]
    words_ += [_imm_word(f, img, SLES_FILE, a - EXE_BASE, old, new, what)
               for a, old, new, what in TIER_LIST_EXE]
    words_ += [_imm_word(f, img, file, off, old, new, what)
               for file, off, old, new, what in TIER_LIST_OVERLAYS]
    words_ += [(NEGO_FILE, off, struct.pack("<I", old), struct.pack("<I", new),
                "%s 0x%x (%s)" % (NEGO_FILE, off, what)) for off, old, new, what in TIER_LIST_WORDS]
    return words_


# third-tier, the tiers' seasons: competitions 50-55 (England to the
# Netherlands), as new schedule UIDs, and who goes up and down (phase 3;
# DOC/UID_LIMITS.md, DOC/LMASTER_MOD.md). UID 164 stays free: about 30
# calls pass it for the default rules (REGULATION.TBB row 164).
# - The leagues: each nation's tier as an other-nations version, 165-170
#   (its 3 clubs), and an own-nation version, 171-176 (5 clubs: two of
#   your second division's are sent down at the start), as the second
#   divisions have. Each gets a year row (loaded every season, on evenly
#   spaced game days of its second division's season), a savectrl byte
#   (type 0, the big leagues' pool, which has room), a league in
#   SCHEDULE_COMPETITION, its slots in SCHEDULE_TEAM_ENTRY and a
#   REGULATION row (its second division's, for its clubs, one place up).
#   Entry 164 of the two packs copies 163, so entry n stays UID n.
# - The movements: a second division takes its own ranks but the last,
#   and its tier's rank 1 (the winner); a tier takes its own ranks from 2,
#   and the second division's last. REGULATION's down count is 1.
# - Your nation: every own-nation version of a domestic UID (second
#   division, cup qualifying, cups) differs from its other-nations
#   version only by places for your club and the rival past the second
#   division's record, so it becomes a copy of it (UIDs it names moved to
#   the own versions): your second division has its real size.
# - Season 1: the seed table's rows 50-55 hold the tiers, and the seeding
#   loop (0x253200) reads rows to 55. A second division's seeded last
#   place holds a tier club and its tier's rank 1 that last club, so
#   everyone starts where the seeds put them. In your nation
#   ScheCallback_ProcPromotion (0x1131c8, rewritten in its own 76 words)
#   puts your club and the rival at ranks S - 2 and S - 1 and sends the
#   two seeded clubs there down to your 5-club tier.
# - Season end: calcCompetetionFinish (0x205fa8) writes the tables of
#   competitions to 55, of those whose year row's +7 is 1 (0x205f88). The
#   yearly honours exist for 0-48 only, so for 49 on, a detour skips
#   pwkRec_ShiftCompeConventionRecord (0x205fc0) and everything after the
#   table (0x20631c), in the LMASTER code segment at TIER_CAVE.
# No change to the ticket-price module's loop over UIDs (SIMPRG.REL
# 0x3cfcc, your home games): its "none found" test compares with a second
# 164 (0x3cfb8), and raising only its bound made the Set Up Ticket Price
# screen come back for no game (seen in PCSX2); you never play in a tier.
# The clubs (442-459), their past records and the one-season game over
# are the switch's other parts.
TIER_UID_FIRST, TIER_NATIONS = 165, 6
TIER_UID_OWN = TIER_UID_FIRST + TIER_NATIONS          # 171-176
TIER_UID_END = TIER_UID_OWN + TIER_NATIONS            # 177
TIER_UID_SECOND = (2, 12, 21, 30, 40, 49)   # each nation's second division, other-nations version
TIER_SECOND_COMPE = (1, 7, 12, 17, 23, 28)  # ... and its competition (0x51ad70)
TIER_CLUBS, TIER_OWN_CLUBS = 3, 5
TIER_DOMESTIC = 33                          # competitions 0-32 belong to one nation each
INITTEAM_FILE = "PARAM/PLRRSRC_INITTEAMDATA.TBB"
TIER_UID_FILES = ("PARAM/SCHEDULE_SYSTEM.PAC", "PARAM/SCHEDULE_COMPETITION.PAC",
                  "PARAM/SCHEDULE_TEAM_ENTRY.PAC", "PARAM/REGULATION.TBB", INITTEAM_FILE,
                  "PARAM/CLUBRESULT.TBB")
# The lower cups (the English League Cup, the other nations' Club Cups,
# England to the Netherlands) take every club of their tier's record
# (Nexxus's choice): a knockout grown by 3 clubs, 5 in your nation's
# version, its qualifying round as it was. The bracket is seeded with byes
# in the first round only (schedule.knockout_bracket_seeded; Nexxus's
# choice, 2026-10-27): the top slots go straight to the second round.
# Every lower cup starts on Dec w1 midweek (turn 40, Nexxus's choice), the
# cups' start turn and the main cup's first round, whose clubs (the
# qualifying winners and the first division) a lower cup doesn't have, as
# on the turns they already share.
# Its other rounds stay on the disc's midweeks for that many rounds (44,
# 50, 54, 76: the first of them moves to 40), and a 5th round (England's
# own version, 17 clubs) keeps 44. Never a European or national-team day
# (Nexxus's rule).
TIER_CUP_COMPE = (5, 10, 15, 21, 26, 32)
TIER_CUP_TURNS = {2: (40, 76), 3: (40, 54, 76), 4: (40, 50, 54, 76), 5: (40, 44, 50, 54, 76)}
TIER_CAVE = CAVE + 0x280                    # past the save wrappers and their variables
TIER_SEED_LOOP = (0x253200, 0x2A020031, 0x2A020038, "past records seeded to competition 55")
TIER_FINISH_BOUND = (0x205FA8, 0x2A820031, 0x2A820038, "season-end tables to competition 55")
TIER_SHIFT = (0x205FC0, 0x253C58)           # jal pwkRec_ShiftCompeConventionRecord
TIER_FINISH = (0x20631C, 0x206328, 0x20651C)  # honours from here, back after the first, clean-up
PROMOTION, PROMOTION_WORDS = 0x1131C8, 76


def _asm(base, items):
    """Words for `items` at `base`: ints, ("label", name), and branches
    ("beqz"/"bnez", reg, name) or ("b", name) to a label, delay slots
    written as the next item."""
    at, pos = {}, 0
    for it in items:
        if isinstance(it, tuple) and it[0] == "label":
            at[it[1]] = pos
        else:
            pos += 1
    out = []
    for it in items:
        if isinstance(it, tuple) and it[0] == "label":
            continue
        if isinstance(it, tuple):
            off = at[it[-1]] - (len(out) + 1)
            it = {"beqz": lambda: beqz(it[1], off), "bnez": lambda: bnez(it[1], off),
                  "b": lambda: beqz(ZERO, off)}[it[0]]()
        out.append(it & 0xFFFFFFFF)
    return out


# club-eras (LMASTER classic, full and max; Nexxus's idea and choices, 2026-11-19; cluberas.py,
# DOC/LMASTER_MOD.md#planned): every computer club changes manager every 3 seasons, a third
# of the clubs each year, the better clubs getting the better managers, each club one of its
# own. The game asks plOteam_GetManagerNoOffset (0x216668) for a club's manager: it calls
# plOteam_GetDb (0x2165d8, team in $a0, set in the delay slot) and reads the club record's
# +4. The `jal` at 0x2166d0 becomes a call to code in the LMASTER code segment that, for the
# clubs of teams 3-441 once their era is past 0, finds the manager from cluberas.py's tables
# and returns a pointer whose +4 holds it (the next instructions read `lh $v0, 4($v0)`); for
# every other team, and in era 0, it jumps on to plOteam_GetDb. A manager brings his own
# tactics and formations (his record). The code is at CAVE + 0x400, its result word at
# CAVE + 0x500, then the tables.
ERA_CAVE, ERA_VAR = CAVE + 0x400, CAVE + 0x500
ERA_TIERS, ERA_CLUBS, ERA_POOL = CAVE + 0x510, CAVE + 0x590, CAVE + 0x940
ERA_HOOK, ERA_GETDB = 0x2166D0, 0x2165D8
CLUB_ERAS_CODE = (ERA_HOOK, ERA_GETDB)      # the Japanese build's are found with gamever.py (`check` lists them)
ERA_FIRST, ERA_CLUB_COUNT, ERA_SEASONS, ERA_TIER_COUNT = 3, 439, 3, 16
ERA_CLUB_COUNT_TIER3 = 457          # with the third tier's eras: teams 442-459, the third tier's clubs, too
tier3_eras = False                  # set by main when third-tier, club-eras and club-kits are all on
third_tier = False                  # set by main with --mod third-tier: the world ranking holds 459 clubs


def era_club_count():
    """The number of clubs the eras change: teams 3-441, and 442-459 with tier3-eras."""
    return ERA_CLUB_COUNT_TIER3 if tier3_eras else ERA_CLUB_COUNT
# A test option, --eras-offset N (0 to 9): the routine adds N to the season, so N = 1 puts a
# third of the clubs (team id mod 3 equal to 2) in era 1 already in season 0, N = 2 two thirds.
# 0, the default, is the switch as released.
eras_offset = 0                                   # set by main from --eras-offset


def era_words(offset=None, clubs=None, build=None):
    """The routine at ERA_CAVE, as words (cluberas.cmd_selftest runs them); `offset`
    seasons added to the season (the build's --eras-offset by default), for the first
    `clubs` clubs from team 3 (era_club_count() by default). `build` is a Japanese
    disc's CaveBuild (pwkGen_Keika and plOteam_GetDb are elsewhere there)."""
    offset = eras_offset if offset is None else offset
    clubs = era_club_count() if clubs is None else clubs

    def at(reg, addr):
        return [lui(reg, addr >> 16), ori(reg, reg, addr & 0xFFFF)]
    items = [
        addiu(T0, A0, -ERA_FIRST), sltiu(T1, T0, clubs),
        ("beqz", T1, "fallback"), NOP,                       # not a club of teams 3-441 (-459)
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(A0, 8, SP), sd(T0, 16, SP),
        jal(_at(build, KEIKA)), NOP,                         # $v0: the season, from 0
        ld(A0, 8, SP), ld(T0, 16, SP),
        sll(T1, V0, 0), slti(T1, T1, 0),                     # 1 in the opening playoffs (season -1)
        movn(V0, ZERO, T1),                                  # the playoffs count as season 0 ...
        ] + ([addiu(V0, V0, offset)] if offset else []) + [  # ... and the test offset adds to every season, them too
        addiu(T2, ZERO, ERA_SEASONS), divu(A0, T2), mfhi(T3), addu(V0, V0, T3),
        divu(V0, T2), mflo(T4),                              # era = (season + team mod 3) div 3
        ("beqz", T4, "retail"), NOP,                         # era 0: the retail manager
        sll(T0, T0, 1)] + at(T1, ERA_CLUBS) + [addu(T1, T1, T0), lhu(T5, 0, T1),
        srl(T6, T5, 10), andi(T5, T5, 0x3FF), sll(T6, T6, 3)] + at(T1, ERA_TIERS) + [
        addu(T1, T1, T6), lhu(T7, 0, T1), lhu(T8, 2, T1), lhu(T9, 4, T1),
        mult3(T4, T4, T9), addu(T4, T4, T5), divu(T4, T8), mfhi(T4),  # (p + era * step) mod M
        addu(T4, T4, T7), sll(T4, T4, 1)] + at(T1, ERA_POOL) + [
        addu(T1, T1, T4), lhu(T4, 0, T1)] + at(T1, ERA_VAR) + [
        sw(T4, 0, T1), addiu(V0, T1, -4),                    # a pointer whose +4 is the manager
        ld(RA, 0, SP), addiu(SP, SP, 0x20), jr(RA), NOP,
        ("label", "retail"), ld(RA, 0, SP), ld(A0, 8, SP), addiu(SP, SP, 0x20),
        ("label", "fallback"), j(_at(build, ERA_GETDB)), NOP]
    out = _asm(ERA_CAVE, items)
    if 4 * len(out) > ERA_VAR - ERA_CAVE:
        raise ValueError("club-eras' code outgrows its space")
    return out


def plan_club_eras(f, img, adopted=()):
    """Jobs for --mod club-eras: the code segment, the routine and its tables in it, and the
    jal in plOteam_GetManagerNoOffset that calls the routine."""
    import cluberas
    import tempfile
    if (cluberas.TEAM_FIRST, cluberas.CLUBS, cluberas.CLUBS_TIER3, cluberas.ERA, cluberas.TIERS) != (
            ERA_FIRST, ERA_CLUB_COUNT, ERA_CLUB_COUNT_TIER3, ERA_SEASONS, ERA_TIER_COUNT):
        raise ValueError("club-eras: cluberas.py and patch_disc.py disagree on the sizes")
    last = cluberas.TEAM_LAST_TIER3 if tier3_eras else cluberas.TEAM_LAST
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "PARAM"))
        for name in ("PLRESOURCESIM.PAC", "PBDATA_EU.PAC", "TEAM_INIT_DATA.TBB"):
            _, data = read_file(f, img, "PARAM/" + name)
            with open(os.path.join(tmp, "PARAM", name), "wb") as g:
                g.write(data)
        plan = cluberas.build(tmp, last)
    bad = cluberas.problems(plan)
    if bad:
        raise ValueError("club-eras: " + "; ".join(bad))
    regions = [(ERA_CAVE, words(*era_words(build=CaveBuild(f, img))), "the managers' code"),
               (ERA_TIERS, cluberas.tier_bytes(plan), "the tiers"),
               (ERA_CLUBS, cluberas.club_bytes(plan), "the clubs' tiers and places"),
               (ERA_POOL, cluberas.pool_bytes(plan), "the managers' pool")]
    if ERA_CLUBS + len(regions[2][1]) > ERA_POOL or ERA_POOL + len(regions[-1][1]) > KIT_CAVE:
        raise ValueError("club-eras' tables outgrow their space in the code segment")
    jobs = list(code_segment_words(f, img)) + _region_jobs(f, img, regions)
    jobs.append(sles_word(ERA_HOOK, jal(ERA_GETDB), jal(ERA_CAVE),
                          "plOteam_GetManagerNoOffset: call the managers' code, not plOteam_GetDb"))
    return word_jobs(f, img, "club-eras", jobs)


# sponsor-eras (LMASTER classic, full and max, the eras group; Nexxus's idea and choices,
# 2026-12-05; sponsoreras.py, DOC/LMASTER_MOD.md#sponsor-eras): each sponsor's operation
# rating (record +0x38) changes with the eras, a third of the sponsors each season, one
# step up or down the goodness scale or none at each new era, from the LMASTER seed. The
# game reads the rating only from the copy plSponsor_GetDb (SIMPRG.REL 0x160dc0, buffer in
# $a0, id in $a1) makes of a record (the Sponsor screen at 0xc9ac0, 0xc9d38 and 0xc9fa0,
# the negotiation at 0x16aae0), so its `jr $ra` at 0x160e8c becomes a `j` to the code here,
# which runs with the copy done: $a2 is the buffer + 0x40, so the id is at -0x40($a2) and
# the rating at -8($a2), read and written a byte at a time (the buffer may be unaligned:
# the copy has an ldl/sdl path). The delay slot's `move $v0, $zero` still runs, and the code
# returns with $v0 0 as the function did. Only sponsors 1-200 change. The code is at
# CAVE + 0xc400, its 24-byte table (sponsoreras.map_bytes: each rating's place on the
# scale, the place kept within the scale, the rating at each place) at CAVE + 0xc4e0.
SPONSOR_ERA_CAVE, SPONSOR_ERA_MAP = CAVE + 0xC400, CAVE + 0xC4E0
SPONSOR_ERA_HOOK = 0x160E8C
SPONSOR_ERA_CODE = (SPONSOR_ERA_HOOK,)      # the Japanese build's is found with gamever.py
assert SPONSOR_ERA_MAP + 0x18 <= CAVE + CAVE_LOAD
assert TRAIN_TABLE + 8 * 7 * 4 <= CUT_CAVE and CUT_CAVE + 8 * 4 <= SPONSOR_ERA_CAVE
SPONSOR_DESC_CATEGORY = 950


def sponsor_era_words(offset=None, build=None):
    """The routine at SPONSOR_ERA_CAVE, as words (sponsoreras.cmd_selftest runs them);
    `offset` seasons added to the season (the build's --eras-offset by default). `build` is
    a Japanese disc's CaveBuild (its pwkGen_Keika is elsewhere)."""
    import sponsoreras
    offset = eras_offset if offset is None else offset
    a, b = sponsoreras.mults()
    clamp, scale = sponsoreras.MAP_CLAMP, sponsoreras.MAP_SCALE
    hi = (SPONSOR_ERA_MAP + 0x8000) >> 16                  # the table's address as %hi and %lo
    lo = SPONSOR_ERA_MAP - (hi << 16)
    items = [
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(A2, 8, SP),
        jal(_at(build, KEIKA)), NOP,                         # $v0: the season, from 0
        ld(A2, 8, SP),
        sll(T1, V0, 0), slti(T1, T1, 0), movn(V0, ZERO, T1),  # the opening playoffs count as season 0
        ] + ([addiu(V0, V0, offset)] if offset else []) + [  # the test offset adds to every season
        lbu(T0, -0x40, A2), addiu(T1, T0, -sponsoreras.FIRST),
        sltiu(T1, T1, sponsoreras.LAST - sponsoreras.FIRST + 1),
        ("beqz", T1, "done"), NOP,                           # not sponsor 1-200: as retail
        addiu(T2, ZERO, sponsoreras.ERA), divu(T0, T2), mfhi(T3), addu(V0, V0, T3),
        divu(V0, T2), mflo(T4),                              # era = (season + id mod 3) div 3
        ("beqz", T4, "done"), NOP,                           # era 0: the retail rating
        lbu(T5, -8, A2), sltiu(T1, T5, 7), ("beqz", T1, "done"), NOP,   # not a rating 0-6: left alone
        lui(T6, hi), addu(T1, T6, T5), lbu(T5, lo, T1),      # its place on the scale
        lui(T8, a >> 16), ori(T8, T8, a & 0xFFFF), mult3(T9, T0, T8),     # id * A
        lui(T8, b >> 16), ori(T8, T8, b & 0xFFFF), addu(T7, ZERO, ZERO),
        ("label", "step"),                                   # era k = 1, 2, ... up to the era
        addu(T7, T7, T8), addu(T1, T9, T7),                  # x = id * A + k * B
        mult3(T1, T1, T1), srl(T1, T1, 16),                  # x * x >> 16 (x alone repeats its steps)
        divu(T1, T2), mfhi(T1), addu(T5, T5, T1),            # the place moves by mod 3 - 1 ...
        addu(T1, T6, T5), lbu(T5, lo + clamp - 1, T1),       # ... and stays on the scale
        addiu(T4, T4, -1), ("bnez", T4, "step"), NOP,
        addu(T1, T6, T5), lbu(T5, lo + scale, T1), sb(T5, -8, A2),  # the rating at that place, into the copy
        ("label", "done"),
        ld(RA, 0, SP), addiu(SP, SP, 0x20), addu(V0, ZERO, ZERO),
        jr(RA), NOP]
    out = _asm(SPONSOR_ERA_CAVE, items)
    if 4 * len(out) > SPONSOR_ERA_MAP - SPONSOR_ERA_CAVE:
        raise ValueError("sponsor-eras' code outgrows its space")
    return out


def sponsor_desc_files(data):
    """{name: (offset, size)} of the sponsors' description files (950_<lang>.mbb) in a
    MES.PAC's header or whole archive."""
    return {name: at for name, at in mes_entries(data).items()
            if name.startswith("%d_" % SPONSOR_DESC_CATEGORY)}


def target_sponsor_eras(file, data):
    """A MES.PAC target with the sponsors' descriptions ending before their operation."""
    import sponsoreras
    if norm(file) != norm(MES_FILE):
        return data
    out = bytearray(data)
    for off, size in sponsor_desc_files(data).values():
        new, _ = sponsoreras.strip_file(data[off:off + size])
        if new is not None:
            out[off:off + size] = new
    return bytes(out)


def plan_sponsor_eras(f, img, adopted=()):
    """Jobs for --mod sponsor-eras: the code segment, the routine and its scale in it, the
    return of plSponsor_GetDb that reaches it, and the descriptions in MES.PAC (or in a
    MES.PAC target, `adopted`)."""
    import sponsoreras
    if len(sponsoreras.map_bytes()) != 0x18:
        raise ValueError("sponsor-eras: sponsoreras.py's table isn't 24 bytes")
    build = CaveBuild(f, img)
    regions = [(SPONSOR_ERA_CAVE, words(*sponsor_era_words(build=build)), "the sponsors' ratings code"),
               (SPONSOR_ERA_MAP, sponsoreras.map_bytes(), "the ratings' scale")]
    jobs, notes = word_jobs(f, img, "sponsor-eras", list(code_segment_words(f, img)) +
                            _region_jobs(f, img, regions) + [
        simprg_word(SPONSOR_ERA_HOOK, jr(RA), j(SPONSOR_ERA_CAVE),
                    "plSponsor_GetDb: return through the sponsors' ratings code")])
    if norm(MES_FILE) in adopted:
        return jobs, notes + ["note: sponsor-eras: the descriptions go in the target's %s" % MES_FILE]
    why = "sponsor-eras: the descriptions end before their operation"
    e = img.entry(MES_FILE)
    head = read_at(f, img, e.path, 0, struct.unpack("<I", read_at(f, img, e.path, 0, 4))[0])
    for name, (off, size) in sorted(sponsor_desc_files(head).items()):
        data = read_at(f, img, e.path, off, size)
        new, _ = sponsoreras.strip_file(data)
        if new is not None:
            jobs += diff_jobs(e.path, off, data, new, why)
    return jobs, notes


# sponsor-offers (LMASTER max, the balance group: Nexxus's choice, 2026-12-11, to put them in the balance group; Nexxus's plan "A + C" and
# choice that the sub-sponsors take the same band, 2026-12-11; sponsoroffers.py,
# DOC/LMASTER_MOD.md#sponsor-offers) and sponsor-shuffle (LMASTER classic and up, the
# sponsor-variety group: split from sponsor-offers on 2026-12-13, Nexxus's choice). Two
# changes to how the game draws the sponsors it offers you (pwkSponsor_UpdateStatus,
# SIMPRG.REL 0x16af40), the first sponsor-offers', the second sponsor-shuffle's:
# - The band. 0x168ea0 counts the status thresholds at 0x1dab78 below your status
#   (pwkTeam_Status) into $s1, clamps it to 8 at 0x168f18 and picks its row of the main
#   list's or the sub-sponsors' sizes with it, so both lists share the one band. The
#   `sltiu $v1, $s1, 9` at 0x168f18 becomes a jal to OFFER_BAND (its delay slot, `addiu $v0,
#   $zero, 8`, still runs), which does that word and, once your club has a world ranking
#   position (PlTeamData +0x41fc in block 1, 1 = best, 0 before the first ranking), sets the
#   band from it instead: 8 - (position - 1) * 8 / ranked, eight equal slices from 8 down to
#   1. The conditions on each sponsor still read your status.
# - The shuffle. 0x1689a8 (list $a0, element size $a1, count $a2) shuffles a list with 20
#   random swaps; its three callers in the offer draw pass 4-byte elements, and its one
#   other caller (0x16c4dc, a competition's broadcast sponsors) 2-byte ones. Its first two
#   words become `j OFFER_SHUFFLE; nop`: for 4-byte elements the routine there shuffles the
#   whole list (Fisher-Yates, through the game's own fcEuroRand_Get0toI and g_paramSeed);
#   for any other it does the two words it replaced and jumps back to 0x1689b0, found from
#   the return address of the broadcast call (the overlay's load address isn't fixed).
OFFER_SHUFFLE_HOOK, OFFER_BAND_HOOK = 0x1689A8, 0x168F18
OFFER_BROADCAST_RET = 0x16C4E4      # the return address of the shuffle's 2-byte call
SPONSOR_OFFERS_CODE = (OFFER_SHUFFLE_HOOK, OFFER_BAND_HOOK, OFFER_BROADCAST_RET)
OFFER_RAND, OFFER_SEED = 0x111730, 0x569DC0     # fcEuroRand_Get0toI(seed, n): 0 .. n - 1; g_paramSeed
SHUFFLE_HEAD = (0x27BDFF60, 0x7FB20070)        # addiu $sp, $sp, -0xa0; sq $s2, 0x70($sp)
PWORK_BLOCK1 = 0x2C                 # PlPworkTask::pwGet (0x21da50): block n is u32[P + 0x1c] + u32[P + 0x28 + 4n]
MY_WORLD_POS = 0x4B4 + 0x41FC       # pwkTeam_GetMyTeamData (0x259898) is block 1 + 0x4b4; pwkOteam_GetWorldClubRank reads +0x41fc
OFFER_BANDS = 8                     # the top band (0x168f18 clamps to 8)


def world_pos_words(pwork=None, ranked=441):
    """The leaf routine at WORLD_POS, as words: your club's world ranking position - 1 in $t1,
    and $t2 1 when your club is ranked (1..`ranked`), else 0. Only $t0-$t2 change, so a hook in
    the middle of the game's code may call it. `pwork` is CaveBuild.pwork. sponsor-offers and
    world-standing both write it, the same bytes."""
    import sponsortiers
    hi, lo = sponsortiers.PWORK_PAL if pwork is None else pwork
    out = _asm(WORLD_POS, [
        lui(T0, hi), lw(T0, lo, T0),                         # P, the pwork root
        ("beqz", T0, "out"), addiu(T1, ZERO, -1),
        lw(T2, PWORK_BLOCK1, T0),
        addiu(T1, T2, 1), ("beqz", T1, "out"),               # no block 1 (pwGet's -1)
        addiu(T1, ZERO, -1),
        lw(T0, 0x1C, T0), addu(T0, T0, T2),
        lhu(T1, MY_WORLD_POS, T0), addiu(T1, T1, -1),        # position - 1 (0, not ranked yet: -1)
        ("label", "out"), jr(RA), sltiu(T2, T1, ranked)])
    if WORLD_POS + 4 * len(out) > KIT_TABLE:
        raise ValueError("the world position routine outgrows its space")
    return out


def offer_band_words(pwork=None, ranked=441):
    """The routine at OFFER_BAND, as words (sponsoroffers.cmd_selftest runs them with
    world_pos_words after them): $s1 the band the game counted, $v1 out as `sltiu $v1, $s1, 9`;
    with your club ranked 1..`ranked`, $s1 from the position. `pwork` is CaveBuild.pwork."""
    out = _asm(OFFER_BAND, [
        addiu(SP, SP, -0x10), sd(RA, 0, SP),
        jal(WORLD_POS), sltiu(V1, S1, 9),                    # the word the jal replaced
        ld(RA, 0, SP),
        ("beqz", T2, "done"), addiu(SP, SP, 0x10),           # not ranked yet: the status band
        sll(T1, T1, 3), addiu(T0, ZERO, ranked), divu(T1, T0), mflo(T1),
        addiu(T0, ZERO, OFFER_BANDS), subu(S1, T0, T1),      # 8 - (position - 1) * 8 / ranked
        addiu(V1, ZERO, 1),
        ("label", "done"), jr(RA), NOP])
    if OFFER_BAND + 4 * len(out) > WORLD_POS:
        raise ValueError("sponsor-offers' band code outgrows its space")
    return out


def offer_shuffle_words(build=None, back=None):
    """The routine at OFFER_SHUFFLE, as words (sponsoroffers.cmd_selftest runs them). `back` is
    0x1689b0 less the broadcast call's return address, in the build's SIMPRG.REL; `build` a
    Japanese disc's CaveBuild (its random routine and seed are elsewhere)."""
    back = OFFER_SHUFFLE_HOOK + 8 - OFFER_BROADCAST_RET if back is None else back
    seed = _at(build, OFFER_SEED)
    hi = (seed + 0x8000) >> 16
    lo = seed - (hi << 16)
    out = _asm(OFFER_SHUFFLE, [
        addiu(T0, A1, -4), ("beqz", T0, "whole"), NOP,
        lui(T0, back >> 16 & 0xFFFF), ori(T0, T0, back & 0xFFFF), addu(T0, RA, T0),
        SHUFFLE_HEAD[0], SHUFFLE_HEAD[1], jr(T0), NOP,        # not 4 bytes: the retail shuffle
        ("label", "whole"),
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(S0, 8, SP), sd(S2, 0x10, SP),
        addu(S0, A0, ZERO), addu(S2, A2, ZERO),              # the list; i = the count
        ("label", "next"),
        sltiu(T0, S2, 2), ("bnez", T0, "done"), NOP,
        addu(A1, S2, ZERO), lui(A0, hi), addiu(A0, A0, lo),
        jal(_at(build, OFFER_RAND)), NOP,                    # $v0: 0 .. i - 1
        addiu(S2, S2, -1),
        sll(T0, S2, 2), addu(T0, S0, T0), sll(T1, V0, 2), addu(T1, S0, T1),
        addiu(T2, ZERO, 4),
        ("label", "byte"),                                   # swap entries i - 1 and $v0, a byte at a time
        lbu(T3, 0, T0), lbu(T4, 0, T1), sb(T4, 0, T0), sb(T3, 0, T1),
        addiu(T0, T0, 1), addiu(T1, T1, 1), addiu(T2, T2, -1),
        ("bnez", T2, "byte"), NOP,
        ("b", "next"), NOP,
        ("label", "done"),
        ld(RA, 0, SP), ld(S0, 8, SP), ld(S2, 0x10, SP), addiu(SP, SP, 0x20),
        jr(RA), NOP])
    if OFFER_SHUFFLE + 4 * len(out) > STD_CAVE:
        raise ValueError("sponsor-offers' shuffle outgrows its space")
    return out


def plan_sponsor_offers(f, img, adopted=()):
    """Jobs for --mod sponsor-offers: the code segment, the band routine and the world
    position routine in it, and the word of SIMPRG.REL that reaches them."""
    import sponsortiers
    build = CaveBuild(f, img)
    ranked = sponsortiers.RANKED_TIER3 if third_tier else sponsortiers.RANKED
    regions = [(OFFER_BAND, words(*offer_band_words(build.pwork, ranked)), "the offer band from your world rank"),
               (WORLD_POS, words(*world_pos_words(build.pwork, ranked)), "your world ranking position")]
    return word_jobs(f, img, "sponsor-offers", list(code_segment_words(f, img)) +
                     _region_jobs(f, img, regions) + [
        simprg_word(OFFER_BAND_HOOK, sltiu(V1, S1, 9), jal(OFFER_BAND),
                    "the offer band: from your world rank once ranked")])


def plan_sponsor_shuffle(f, img, adopted=()):
    """Jobs for --mod sponsor-shuffle: the code segment, the whole shuffle in it, and the two
    words of SIMPRG.REL that reach it."""
    build = CaveBuild(f, img)
    back = OFFER_SHUFFLE_HOOK + 8 - OFFER_BROADCAST_RET
    if img.port is not None:
        def here(off):
            return img.port.map(NEGO_FILE, off, 4)[1]
        back = here(OFFER_SHUFFLE_HOOK) + 8 - here(OFFER_BROADCAST_RET)
    regions = [(OFFER_SHUFFLE, words(*offer_shuffle_words(build, back)), "the offer list's shuffle")]
    return word_jobs(f, img, "sponsor-shuffle", list(code_segment_words(f, img)) +
                     _region_jobs(f, img, regions) + [
        simprg_word(OFFER_SHUFFLE_HOOK, SHUFFLE_HEAD[0], j(OFFER_SHUFFLE),
                    "the offer list's shuffle: go to the whole shuffle"),
        simprg_word(OFFER_SHUFFLE_HOOK + 4, SHUFFLE_HEAD[1], NOP, "its delay slot")])


# legend-accents (LMASTER classic and up, the players group; Nexxus's request, 2026-12-13;
# legendmatch.py, DOC/PLAYER_EDITOR.md#how-a-name-is-matched). The legend check
# (YRSTPRG.REL 0x1acd0) lower-cases the name typed with CSE_FONT_UTIL::ChangeSmallLetter
# (SLES 0x1224a0), which changes only A-Z, before it strcmps it with the legends' strings;
# so a legend whose string holds an accented letter matched only when that letter was typed
# small. After the call, `move $s3, $s0` at 0x1ad54 becomes a jal to LEGEND_FOLD (its delay
# slot, `move $s4, $zero`, still runs, and stays the target of the kana path's branch at
# 0x1ad24): the routine turns each accented capital of the keyboard in the lower-cased name
# ($s0) into its small letter, from a table of cp850 pairs, then does the `move` it replaced.
# Only $t0-$t3 change. The Japanese release matches names in kana (plMisc_HanZenKana), so the
# switch leaves it alone.
LEGEND_FOLD_FILE = DISC + "DLL/YRSTPRG.REL"
LEGEND_FOLD_HOOK = 0x1AD54          # move $s3, $s0, after ChangeSmallLetter
LEGEND_FOLD_HOOK_OLD = 0x0200982D
LEGEND_FOLD, LEGEND_FOLD_TABLE = CAVE + 0xF300, CAVE + 0xF380
LEGEND_ACCENTS = "ÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛÄÏÖÜÑÇ"   # the keyboard's capitals that have a small letter


def legend_fold_table():
    """The (capital, small) cp850 byte pairs LEGEND_FOLD reads, a 0 after them, padded to words."""
    out = bytearray()
    for ch in LEGEND_ACCENTS:
        out += ch.encode("cp850") + ch.lower().encode("cp850")
    out += bytes(4 - len(out) % 4)
    return bytes(out)


def legend_fold_words():
    """The routine at LEGEND_FOLD, as words (legendmatch.cmd_selftest runs them)."""
    hi = (LEGEND_FOLD_TABLE + 0x8000) >> 16
    lo = LEGEND_FOLD_TABLE - (hi << 16)
    out = _asm(LEGEND_FOLD, [
        addu(T0, S0, ZERO),                                  # the lower-cased name
        ("label", "next"),
        lbu(T1, 0, T0), ("beqz", T1, "done"),
        lui(T2, hi),
        addiu(T2, T2, lo),
        ("label", "pair"),
        lbu(T3, 0, T2), ("beqz", T3, "step"),                # the table's end: no accented capital
        subu(T3, T3, T1),
        ("bnez", T3, "pair"), addiu(T2, T2, 2),
        lbu(T3, -1, T2), sb(T3, 0, T0),                      # its small letter
        ("label", "step"),
        ("b", "next"), addiu(T0, T0, 1),
        ("label", "done"),
        jr(RA), addu(S3, S0, ZERO)])                         # the move the jal replaced (a 32-bit pointer)
    if LEGEND_FOLD + 4 * len(out) > LEGEND_FOLD_TABLE:
        raise ValueError("legend-accents' routine outgrows its space")
    if LEGEND_FOLD_TABLE + len(legend_fold_table()) > CAVE + CAVE_SIZE:
        raise ValueError("legend-accents' table outgrows the code segment")
    return out


def plan_legend_accents(f, img, adopted=()):
    """Jobs for --mod legend-accents: the code segment, the routine and its table in it, and
    the word of YRSTPRG.REL that reaches them."""
    if img.port is not None:
        return [], ["note: legend-accents: the Japanese release matches a legend's name in "
                    "kana, not through ChangeSmallLetter; nothing to change"]
    if cave_load != CAVE_SIZE:
        # The routine sits past CAVE_LOAD (FULL_LOAD_MODS).
        raise ValueError("legend-accents needs the whole code segment loaded (cave_load "
                         "%#x, not CAVE_SIZE %#x)" % (cave_load, CAVE_SIZE))
    regions = [(LEGEND_FOLD, words(*legend_fold_words()), "the legend check's accented capitals"),
               (LEGEND_FOLD_TABLE, legend_fold_table(), "their small letters")]
    return word_jobs(f, img, "legend-accents", list(code_segment_words(f, img)) +
                     _region_jobs(f, img, regions) + [
        (LEGEND_FOLD_FILE, LEGEND_FOLD_HOOK, struct.pack("<I", LEGEND_FOLD_HOOK_OLD),
         struct.pack("<I", jal(LEGEND_FOLD)),
         "%s 0x%x (the legend check: accented capitals to small letters)"
         % (LEGEND_FOLD_FILE, LEGEND_FOLD_HOOK))])


# team-stats (LMASTER classic, full and max; Nexxus's choices, 2026-12-13 and 14;
# DOC/INFORMATION_MENU.md#adding-a-page): a fifth top-level heading of the Information menu,
# Team Stats, shows your club status with its limit, your status rank, your club rank, your
# popularity rank with its limit, your world ranking points and the difficulty, each with
# what it means (the world ranking's position is on
# the All Clubs Ranking list and the club profile already, Nexxus's choice, 2026-12-15),
# in a copy of Match description's window
# (WP::CRegulationPlate_Task). The menu: code 1 (0x212f00) lists 5 items from label 61, a
# new run in category 1001 (61-64 copies of its four labels, 65 "Team Stats"), and the
# hidden page 20 entry for code 130 (0x213000) becomes code 14; the walker finds an entry
# by its code. Slot 20 of the page tables (0x1ccb4c open, 0x1ccb9c close) is 0 with no
# relocation, so it takes the address of code here: the open routine finds the overlay
# from its return address (the jalr at 0x3820, so $ra - 0x3828), builds the window as
# page 5's 0x14b0 does, and in place of 0x95e78 fills it with your main league (+0x3cc),
# 100 as its competition (+0x3c8) and no title (+0x3c4); the
# close routine jumps to page 5's (0x15d0, $ra - 0x3344 + 0x15d0). The body (0x96020)
# shows message 100 + +0x3c8 of category 30001, so 200 (SRC/teamstats.csv, added
# with MesPack.add). Its `lui $at, 0x4190; mtc1 $at, $f12` (0x960d8, the 18.0 for
# CalcEntry, no relocation from 0x960d0 to 0x960e8) becomes a jal to TS_HOOK, which sets
# $f12 and, for a window whose +0x3c8 is 100 or more, sets wildcards 70-77 on the
# window's category ($s3) and converts, after the body's own convert and before
# SetMessage. Nothing is stored, so a career's save stays retail both ways. The Japanese
# release (2026-12-19) has the same code but for call targets, data addresses and the
# window, which is 4 bytes smaller (0x3cc), so the three fields above sit 4 lower there;
# team_stats_layout reads each build's offsets and checks them on the disc. Its text is
# slot 0 of SRC/teamstats.csv (Claude's Japanese, unchecked), with the labels 61-64
# copied from that release's own 1001:0-3.
TS_OPEN = CAVE + 0xF400
TS_CLOSE = TS_OPEN + 0x180
TS_HOOK = TS_OPEN + 0x1A0
TS_END = TS_OPEN + 0x380              # player-popularity's data follows (POP_DATA)
TS_MENU_ROOT = 0x212F00 + 8            # code 1: u8 count, u8 kind, u16 first label
TS_MENU_ROOT_OLD, TS_MENU_ROOT_NEW = bytes.fromhex("04000000"), bytes.fromhex("05003d00")
TS_MENU_ITEM = 0x213000 + 4            # the hidden page 20 entry's code: 130 -> 14
TS_OPEN_SLOT, TS_CLOSE_SLOT = 0x1CCB00 + 19 * 4, 0x1CCB50 + 19 * 4
TS_BODY_HOOK = 0x960D8
TS_BODY_OLD = (0x3C014190, 0x44816000)     # lui $at, 0x4190; mtc1 $at, $f12
TS_OPEN_RA, TS_CLOSE_RA = 0x3828, 0x3344   # the overlay offsets the tables' jalrs return to
TS_ALLOC, TS_CTOR, TS_CALLBACK, TS_PAGE5_CLOSE = 0xFAE88, 0x95A70, 0x14A8, 0x15D0
TS_TABLES, TS_PAGE5_OPEN = 0x1CCB00, 0x14B0  # the page tables (20 open words, 20 close); page 5's open
TS_WIN_SIZE = 0x3D0                    # the window's memory on PAL (0x14b4: addiu $a0, $zero, 0x3d0)
TS_TITLE, TS_COMPE, TS_LEAGUE = 0x3C4, 0x3C8, 0x3CC   # its fields on PAL; 4 lower on the Japanese release
TS_BODY_LEAGUE = 0x96098               # lw $a0, 0x3cc($s2): the body reads the league
TS_MSG_FIRST = 100                   # the page's +0x3c8; the body shows 30001:(100 + it)
TS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teamstats.csv")
# the executable's functions the routines call
TS_MAIN_LEAGUE = 0x22BF00              # plTeam_GetTeamMainLeague(team)
TS_STATUS = 0x26E2F0                   # pwkTeam_Status(): u16 at block 1 + 0x1126a
TS_PWORK, TS_PWORK_GET = 0x21D6E0, 0x21D928    # plPwork_GetPwork, PlPworkTask::get(int)
TS_STATUS_RANK = 0x11264               # s32 in block 1, 0-8 (DOC/RAM_CAREER.md)
TS_STATUS_CAP = 0x555150               # u16 x 9: the status limit at each rank
TS_CLUB_RANK = 0x46AC                  # u8 in block 1, 0-31: status >> 11 (DOC/RAM_CAREER.md)
TS_POP_RANK = 0x11228                  # s32 in block 1, 0-5, a new club 5
TS_POP_CAP = 0x554DF0                  # u16 x 6: a region's popularity limit at each rank
TS_WORLD_POINTS = 0x46AE               # u16 in block 1: PlTeamData (block 1 + 0x4b4) + 0x41fa,
                                       # written by SIMPRG.REL 0x151f9c, capped at 1,023
TS_DIFFICULTY = 0x1344                 # u8 in block 0: mDifficulty, 0-16 (DOC/RAM_CAREER.md)
TS_WC_NEW, TS_WC_SET, TS_WC_CONVERT, TS_WC_DELETE = 0x201AA0, 0x201BA8, 0x201D00, 0x201B28
TS_WC_SIZE = 0x110                     # sizeof CMsgWildCard (0x96074 allocates it)


def _ts_far(rd, base, off):
    """$rd = $base + off, for an offset past 16 bits (lui, ori, addu through $at)."""
    return [lui(AT, off >> 16), ori(AT, AT, off & 0xFFFF), addu(rd, base, AT)]


def _ts_hi_lo(addr):
    """(hi, lo) for lui hi then a load at lo(reg): lo is signed, so hi rounds."""
    hi = (addr + 0x8000) >> 16
    return hi, addr - (hi << 16)


def team_stats_layout(f=None, img=None):
    """What Team Stats' routines take from the build, as a dict: the SIMPRG.REL offsets
    they reach from $ra (open_ra, close_ra, alloc, ctor, callback, page5_close), the
    window's size and how far its fields sit from PAL's (shift), and `addr`, the
    executable's address in this build (CaveBuild.addr). PAL's without an image. On the
    Japanese release each offset is found with gamever, and the window's size is read
    from page 5's own allocation and checked against the body's read of the league."""
    offs = {"open_ra": TS_OPEN_RA, "close_ra": TS_CLOSE_RA, "alloc": TS_ALLOC,
            "ctor": TS_CTOR, "callback": TS_CALLBACK, "page5_close": TS_PAGE5_CLOSE}
    if img is None or img.port is None:
        lay = dict(offs, size=TS_WIN_SIZE, addr=lambda a: a)
    else:
        def here(off):
            return img.port.map(NEGO_FILE, off, 4)[1]
        lay = {k: here(v) for k, v in offs.items()}
        lay["addr"] = CaveBuild(f, img).addr
        alloc, = struct.unpack("<I", read_at(f, img, NEGO_FILE, TS_PAGE5_OPEN + 4, 4))
        if alloc >> 16 != 0x2404:                     # addiu $a0, $zero, size
            raise ValueError("team-stats: %s 0x%x isn't page 5's allocation (%08x)"
                             % (NEGO_FILE, here(TS_PAGE5_OPEN) + 4, alloc))
        lay["size"] = alloc & 0xFFFF
    lay["shift"] = lay["size"] - TS_WIN_SIZE
    if img is not None and img.port is not None:
        held, = struct.unpack("<I", read_at(f, img, NEGO_FILE, TS_BODY_LEAGUE, 4))
        if held != lw(A0, TS_LEAGUE + lay["shift"], S2):
            raise ValueError("team-stats: a window of %#x bytes, but the body reads the "
                             "league with %08x" % (lay["size"], held))
    return lay


def _ts_port_tables(f, img):
    """On the Japanese release, place the page tables: slot 20 holds 0 in both builds, so
    gamever can't find it by its bytes. The close slot maps; the table starts as far
    before it as on PAL, and page 5's two entries there must name page 5's routines."""
    there, close = img.port.map(NEGO_FILE, TS_CLOSE_SLOT, 4)
    base = close - (TS_CLOSE_SLOT - TS_TABLES)
    f5 = struct.unpack("<I", read_raw(f, img, there, base + 4 * 4, 4))[0], \
        struct.unpack("<I", read_raw(f, img, there, base + 0x50 + 4 * 4, 4))[0]
    want = tuple(img.port.map(NEGO_FILE, a, 4)[1] for a in (TS_PAGE5_OPEN, TS_PAGE5_CLOSE))
    if f5 != want:
        raise ValueError("team-stats: %s 0x%x isn't the page tables (page 5 %#x, %#x, not "
                         "%#x, %#x)" % (there, base, f5[0], f5[1], want[0], want[1]))
    img.port.ranges.append((norm(NEGO_FILE), TS_TABLES, TS_TABLES + 0xA0, there, base))


def team_stats_words(lay=None):
    """(open, close, hook) routines' words, at TS_OPEN, TS_CLOSE and TS_HOOK, for the
    build of `lay` (team_stats_layout; PAL's by default)."""
    lay = lay or team_stats_layout()
    addr, sh = lay["addr"], lay["shift"]
    S4 = 20
    F12 = 12
    mtc1_f12 = 0x44800000 | AT << 16 | F12 << 11
    opener = _asm(TS_OPEN, [
        addiu(SP, SP, -0x50), sq(S0, 0x10, SP), sq(S1, 0x20, SP), sq(S2, 0x30, SP),
        sq(S4, 0x40, SP), sd(RA, 0, SP),
        addiu(S2, RA, -lay["open_ra"]),                 # the overlay's base
        move(S4, A1),                                   # the module
        *_ts_far(T9, S2, lay["alloc"]),
        jalr(T9), addiu(A0, ZERO, lay["size"]),         # the window's memory
        *_ts_far(T9, S2, lay["ctor"]),
        jalr(T9), move(A0, V0),                         # WP::CRegulationPlate_Task
        move(S1, V0),
        ("beqz", S1, "fail"), move(A1, ZERO),
        # as 0x14fc-0x1548: the window's place
        lw(V1, 0x14, S1), addiu(S0, S1, 0x18), lh(A0, 0x38, V1), lw(V0, 0x3C, V1),
        jalr(V0), addu(A0, S1, A0),
        lw(V1, 0x18, S1), lui(AT, 0x4260), mtc1_f12, lh(A0, 0x138, V1), lw(V0, 0x13C, V1),
        jalr(V0), addu(A0, S0, A0),
        lw(V1, 0x18, S1), lui(AT, 0x42D2), mtc1_f12, lh(A0, 0x140, V1), lw(V0, 0x144, V1),
        jalr(V0), addu(A0, S0, A0),
        # in place of 0x95e78: the league, the message, no title
        jal(addr(TS_MAIN_LEAGUE)), addiu(A0, ZERO, 1),
        sw(V0, TS_LEAGUE + sh, S1),
        addiu(V0, ZERO, TS_MSG_FIRST), sw(V0, TS_COMPE + sh, S1),
        sw(ZERO, TS_TITLE + sh, S1),
        # as 0x155c-0x15a4: its callback and start
        lw(V1, 0x18, S1), addiu(A2, S2, lay["callback"]), move(T2, S4), lh(A0, 0xF8, V1),
        move(A3, ZERO), lw(V0, 0xFC, V1), move(T0, ZERO), addu(A0, S0, A0), move(T1, ZERO),
        jalr(V0), move(A1, ZERO),
        lw(V1, 0x184, S1), addiu(A2, S1, 0x4C), addiu(A1, ZERO, 1), lh(A0, 0x10, V1),
        lw(V0, 0x14, V1), jalr(V0), addu(A0, A2, A0),
        ("b", "out"), move(V0, S0),
        ("label", "fail"),
        move(V0, ZERO),
        ("label", "out"),
        lq(S0, 0x10, SP), lq(S1, 0x20, SP), lq(S2, 0x30, SP), lq(S4, 0x40, SP), ld(RA, 0, SP),
        jr(RA), addiu(SP, SP, 0x50)])
    closer = [addiu(T9, RA, lay["page5_close"] - lay["close_ra"]), jr(T9), NOP]
    wc = 0x10                                           # the wildcard object on the stack
    frame = (wc + TS_WC_SIZE + 0xF) // 0x10 * 0x10 + 0x20
    status_hi, status_lo = _ts_hi_lo(addr(TS_STATUS_CAP))
    pop_hi, pop_lo = _ts_hi_lo(addr(TS_POP_CAP))
    hook = _asm(TS_HOOK, [
        lui(AT, 0x4190), lw(V0, TS_COMPE + sh, A0),
        slti(V0, V0, TS_MSG_FIRST),
        ("bnez", V0, "done"), mtc1_f12,                 # 18.0, as the two words did
        addiu(SP, SP, -frame), sd(RA, 0, SP), sq(S0, frame - 0x20, SP), sq(S1, frame - 0x10, SP),
        addiu(S0, SP, wc),
        move(A0, S0), move(A1, S3), jal(addr(TS_WC_NEW)), addiu(A2, ZERO, 12),   # room for 12; a value past it is dropped (0x201bf8)
        jal(addr(TS_STATUS)), NOP,
        move(A0, S0), addiu(A1, ZERO, 70), jal(addr(TS_WC_SET)), move(A2, V0),
        jal(addr(TS_PWORK)), NOP,
        move(A0, V0), jal(addr(TS_PWORK_GET)), addiu(A1, ZERO, 1),
        move(S1, V0),                                   # block 1
        # 71: the status limit at your status rank; 72: the rank, shown 1-8
        lui(AT, TS_STATUS_RANK >> 16), addu(V0, S1, AT), lw(V0, TS_STATUS_RANK & 0xFFFF, V0),
        sll(V0, V0, 1), lui(AT, status_hi), addu(V0, V0, AT),
        lhu(A2, status_lo, V0),
        move(A0, S0), jal(addr(TS_WC_SET)), addiu(A1, ZERO, 71),
        lui(AT, TS_STATUS_RANK >> 16), addu(V0, S1, AT), lw(A2, TS_STATUS_RANK & 0xFFFF, V0),
        move(A0, S0), addiu(A1, ZERO, 72), jal(addr(TS_WC_SET)), addiu(A2, A2, 1),
        # 73: the club rank, 0-31
        lbu(A2, TS_CLUB_RANK, S1),
        move(A0, S0), jal(addr(TS_WC_SET)), addiu(A1, ZERO, 73),
        # 74: the popularity rank, shown 1-6; 75: a region's limit at it
        lui(AT, TS_POP_RANK >> 16), addu(V0, S1, AT), lw(A2, TS_POP_RANK & 0xFFFF, V0),
        move(A0, S0), addiu(A1, ZERO, 74), jal(addr(TS_WC_SET)), addiu(A2, A2, 1),
        lui(AT, TS_POP_RANK >> 16), addu(V0, S1, AT), lw(V0, TS_POP_RANK & 0xFFFF, V0),
        sll(V0, V0, 1), lui(AT, pop_hi), addu(V0, V0, AT),
        lhu(A2, pop_lo, V0),
        move(A0, S0), jal(addr(TS_WC_SET)), addiu(A1, ZERO, 75),
        # 76: the world ranking points; 77: the difficulty (block 0)
        lhu(A2, TS_WORLD_POINTS, S1),
        move(A0, S0), jal(addr(TS_WC_SET)), addiu(A1, ZERO, 76),
        jal(addr(TS_PWORK)), NOP,
        move(A0, V0), jal(addr(TS_PWORK_GET)), addiu(A1, ZERO, 0),
        lbu(A2, TS_DIFFICULTY, V0),
        move(A0, S0), jal(addr(TS_WC_SET)), addiu(A1, ZERO, 77),
        jal(addr(TS_WC_CONVERT)), move(A0, S0),
        move(A0, S0), jal(addr(TS_WC_DELETE)), addiu(A1, ZERO, 2),     # its table, not itself
        lui(AT, 0x4190), mtc1_f12,
        ld(RA, 0, SP), lq(S0, frame - 0x20, SP), lq(S1, frame - 0x10, SP),
        jr(RA), addiu(SP, SP, frame),
        ("label", "done"),
        jr(RA), NOP])
    if TS_OPEN + 4 * len(opener) > TS_CLOSE or TS_CLOSE + 4 * len(closer) > TS_HOOK \
            or TS_HOOK + 4 * len(hook) > TS_END:
        raise ValueError("team-stats' routines outgrow their space")
    return opener, closer, hook


def plan_team_stats(f, img, adopted=()):
    """Jobs for --mod team-stats: the code segment, the three routines in it, and the
    words of SIMPRG.REL that reach them, on either release (team_stats_layout). The
    text is MES.PAC's (file_team_stats, target_team_stats)."""
    if cave_load != CAVE_SIZE:
        raise ValueError("team-stats needs the whole code segment loaded (cave_load "
                         "%#x, not CAVE_SIZE %#x)" % (cave_load, CAVE_SIZE))
    if img.port is not None:
        _ts_port_tables(f, img)
    opener, closer, hook = team_stats_words(team_stats_layout(f, img))
    regions = [(TS_OPEN, words(*opener), "Team Stats: the page's open routine"),
               (TS_CLOSE, words(*closer), "Team Stats: its close routine"),
               (TS_HOOK, words(*hook), "Team Stats: its numbers")]
    menu = [(NEGO_FILE, TS_MENU_ROOT, TS_MENU_ROOT_OLD, TS_MENU_ROOT_NEW,
             "%s 0x%x (Information menu: five headings, labels from 1001:61)"
             % (NEGO_FILE, TS_MENU_ROOT)),
            (NEGO_FILE, TS_MENU_ITEM, words(130), words(14),
             "%s 0x%x (Information menu: page 20 is heading 5, Team Stats)"
             % (NEGO_FILE, TS_MENU_ITEM)),
            (NEGO_FILE, TS_OPEN_SLOT, words(0), words(TS_OPEN),
             "%s 0x%x (page 20 opens Team Stats)" % (NEGO_FILE, TS_OPEN_SLOT)),
            (NEGO_FILE, TS_CLOSE_SLOT, words(0), words(TS_CLOSE),
             "%s 0x%x (page 20 closes it)" % (NEGO_FILE, TS_CLOSE_SLOT)),
            (NEGO_FILE, TS_BODY_HOOK, words(*TS_BODY_OLD), words(jal(TS_HOOK), move(A0, S2)),
             "%s 0x%x (Match description's body: Team Stats' numbers)"
             % (NEGO_FILE, TS_BODY_HOOK))]
    return word_jobs(f, img, "team-stats", list(code_segment_words(f, img))
                     + _region_jobs(f, img, regions) + menu)


def team_stats_rows(japanese=False):
    """[(category, id, language, text)] from SRC/teamstats.csv: the five European
    languages, or with `japanese` slot 0 (the Japanese release's only text)."""
    import csv
    import mbb
    # No newline="": cells hold line breaks, and a Windows checkout may have CRLF.
    with open(TS_CSV, encoding="utf-8") as g:
        rows = list(csv.reader(g))
    head, out = rows[0], []
    for row in rows[1:]:
        for lang in ((0,) if japanese else range(1, 6)):
            text = row[head.index(mbb.LANGS[lang])]
            if text:
                out.append((int(row[0]), int(row[1]), lang, text))
    return out


def target_team_stats(file, data, japanese=False):
    """A MES.PAC with the Team Stats messages added (mbb.MesPack.add), in the European
    languages or, on the Japanese release, in Japanese; one that has them already is
    returned as it is."""
    import mbb
    import tempfile
    if norm(file) != norm(MES_FILE):
        return data
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    errors = []
    for cat, rid, lang, text in team_stats_rows(japanese):
        try:
            pack.add(cat, lang, rid, text)
        except ValueError as e:
            errors.append(str(e))
    if not pack.changed and not errors:
        return data
    out, _, _, build_errors = pack.build()
    if errors or build_errors:
        raise ValueError("team-stats text: " + "; ".join(errors + build_errors))
    return out


def file_team_stats(f, img, dat):
    """[(target, data)] for --mod team-stats: MES.PAC as the disc has it, for
    target_team_stats to add the messages to."""
    return [(MES_FILE, read_file(f, img, MES_FILE)[1])]


# player-popularity (LMASTER classic, full and max; Nexxus's choice, 2026-12-15 and 24;
# DOC/INFORMATION_MENU.md#a-players-popularity): the second page of a player's details
# (WP::CDetailManager, SetupDetailPlayerPage2 0x28ab18) gains a fifth contract row, his home
# and overseas popularity (PlPinfo +0x238 and +0x23a), for the players in your squad. Two
# calls in the executable change. ConvertPlayer's to ConvertPlayer_Total (0x286c70, the
# manager in $a0 and the PlPinfo in $a1) goes through POP_TEXT, which writes "home /
# overseas" in text slot POP_SLOT of the manager's 128 (0x28 bytes each from +0x2abc;
# InitParam 0x284bd8 empties them for each player, and nothing else uses 102-127) when the
# player's type (+0x4f4c, ConvertPlayer_Type 0x284d88) is 0 or 1, your own or on loan to
# you. The last call of AddPlate_REMAIN_YEAR (0x28a280, its value) goes through POP_ROW,
# which makes it and then, with text in the slot, draws the row's label, colon and value
# from records like the page's own. DETAILFLAG.TBB lets only page 2 draw REMAIN_YEAR's row.
# Room for it: the four rows sit 21 apart from y 105 with the next heading at 197, so the
# page's three layout lists (0x39b760, 0x39b7d8, 0x39b850) go to 18 apart from 104, as page
# 1's rows are, and the two shaded bands behind them follow in WP_DETAIL_P.CSP (scene 3), which
# has copies in 14 PRELOAD packs. Nothing is stored, so a save stays retail both ways. The
# Japanese release has the same offsets, text (label 0, Claude's Japanese, unchecked) aside.
POP_DATA = TS_END                                  # in the end of Team Stats' room
POP_TEXT = CUT_NT_QUAL_END                         # after the cut scenes' last routine
POP_ROW, POP_LABELS, POP_END = POP_TEXT + 0x60, POP_TEXT + 0x110, CAVE + CAVE_SIZE
POP_TEXT_HOOK, POP_TOTAL = 0x286C70, 0x285F08      # ConvertPlayer_Total
POP_ROW_HOOK, POP_FONT = 0x28A280, 0x284820        # AddPlateCBFont(manager, text, layout, 0)
POP_SNPRINTF, POP_LANGUAGE = 0x31B720, 0x10E2A0
POP_CODE = (POP_TEXT_HOOK, POP_TOTAL, POP_ROW_HOOK, POP_FONT, POP_SNPRINTF, POP_LANGUAGE)
POP_TYPE, POP_SLOT = 0x4F4C, 0x2ABC + 110 * 0x28
POP_HOME, POP_OVERSEAS = 0x238, 0x23A
POP_LISTS = (                                      # (address, x, width, alignment, flags) per row
    (0x39B760, ((132, 158, 2, 0x1000),) * 4),      # the labels
    (0x39B7D8, ((295, 5, 0, 0),) * 4),             # the colons
    (0x39B850, ((309, 158, 0, 0x1000), (301, 88, 2, 0x1000), (301, 88, 2, 0x1000),
                (309, 158, 0, 0x1000))))           # the values
POP_ROWS_OLD, POP_ROWS_NEW = (105, 126, 147, 168), (104, 122, 140, 158, 176)
POP_NAMES = ("人気（国内／海外）", "Popularity home/abroad", "Popularité pays/étranger",
             "Beliebtheit In-/Ausland", "Popolarità patria/estero", "Popularidad país/exterior")
POP_LANGS = (0, 1, 2, 3, 4, 5, 1)                  # MES.PAC's language slots; 6 is English again
PAGE_FILE = "CSE/WP_DETAIL_P.CSP"
PAGE_EDITS = (                                     # (offset, struct, retail, new), scene 3
    (0x47F4, "<f", 36, 33), (0x439E, "<h", 21, 18),        # the band behind row 2: y, height
    (0x4834, "<f", 42, 36), (0x43C6, "<h", 21, 18),        # behind row 4 (y from row 2's)
    (0x4874, "<f", 113, 116), (0x48B4, "<f", 151, 154),    # row 2's other children stay
    (0x48F4, "<f", -36, -33))                              # where they were
assert CUT_NT_QUAL_END + 0x1C0 == CAVE + CAVE_SIZE


def _pop_record(x, y, w, align, flags):
    """A CSE_LAYOUT_DATA: x, y, width, height, alignment, 0, flags, colour 9."""
    return struct.pack("<2f2H4I", x, y, w, 18, align, 0, flags, 9)


def player_popularity_regions(addr=lambda a: a):
    """[(address, bytes, what)]: the switch's data and routines in the code segment, for
    the build whose executable addresses `addr` gives."""
    y = POP_ROWS_NEW[-1]
    data = b"".join(_pop_record(rows[-1][0], y, *rows[-1][1:]) for _, rows in POP_LISTS)
    label, colon, value = (POP_DATA + 0x1C * k for k in range(3))
    colon_text = POP_DATA + len(data)
    data += b":\0"
    fmt = POP_DATA + len(data)
    data += b"%d / %d\0"
    names, at = b"", []
    for k, name in enumerate(POP_NAMES):
        at.append(len(POP_LANGS) + len(names))
        names += name.encode("cp850" if k else "cp932") + b"\0"
    labels = bytes(at[k] for k in POP_LANGS) + names

    def point(reg, a):
        hi, lo = _hilo(a)
        return [lui(reg, hi), addiu(reg, reg, lo)]
    text = _asm(POP_TEXT, [
        lw(T0, POP_TYPE, A0), sltiu(T0, T0, 2), ("beqz", T0, "total"), NOP,
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(A0, 8, SP), sd(A1, 0x10, SP),
        lhu(A3, POP_HOME, A1), lhu(T0, POP_OVERSEAS, A1),
        *point(A2, fmt), addiu(A0, A0, POP_SLOT),
        jal(addr(POP_SNPRINTF)), addiu(A1, ZERO, 0x28),
        ld(RA, 0, SP), ld(A0, 8, SP), ld(A1, 0x10, SP), addiu(SP, SP, 0x20),
        ("label", "total"),
        j(addr(POP_TOTAL)), NOP])
    draw = jal(addr(POP_FONT))
    row = _asm(POP_ROW, [
        addiu(SP, SP, -0x10), sd(RA, 0, SP),
        draw, sd(A0, 8, SP),                       # the row's own value
        ld(A0, 8, SP), lbu(V0, POP_SLOT, A0), ("beqz", V0, "out"), NOP,
        jal(addr(POP_LANGUAGE)), NOP,
        *point(V1, POP_LABELS), addu(A1, V1, V0), lbu(A1, 0, A1), addu(A1, V1, A1),
        *point(A2, label), ld(A0, 8, SP), draw, move(A3, ZERO),
        *point(A1, colon_text), *point(A2, colon), ld(A0, 8, SP), draw, move(A3, ZERO),
        *point(A2, value), ld(A0, 8, SP), addiu(A1, A0, POP_SLOT), draw, move(A3, ZERO),
        ("label", "out"),
        ld(RA, 0, SP), jr(RA), addiu(SP, SP, 0x10)])
    if POP_DATA + len(data) > CUT_INJ or POP_TEXT + 4 * len(text) > POP_ROW \
            or POP_ROW + 4 * len(row) > POP_LABELS or POP_LABELS + len(labels) > POP_END:
        raise ValueError("player-popularity outgrows its space")
    return [(POP_DATA, data, "the popularity row's layout"),
            (POP_TEXT, words(*text), "the popularity text"),
            (POP_ROW, words(*row), "the popularity row"),
            (POP_LABELS, labels, "the popularity row's names")]


def plan_player_popularity(f, img, adopted=()):
    """Jobs for --mod player-popularity: the code segment, the switch's part of it, the two
    calls that reach it and the page's row positions (its bands are a whole file,
    file_player_popularity)."""
    if cave_load != CAVE_SIZE:
        raise ValueError("player-popularity needs the whole code segment loaded (cave_load "
                         "%#x, not CAVE_SIZE %#x)" % (cave_load, CAVE_SIZE))
    ws = [sles_word(POP_TEXT_HOOK, jal(POP_TOTAL), jal(POP_TEXT), "a player's details: his popularity"),
          sles_word(POP_ROW_HOOK, jal(POP_FONT), jal(POP_ROW), "page 2's rows: his popularity")]
    for at, rows in POP_LISTS:
        old, new = (b"".join(_pop_record(x, y, *rest) for (x, *rest), y in zip(rows, ys))
                    for ys in (POP_ROWS_OLD, POP_ROWS_NEW))
        ws.append((SLES_FILE, at - EXE_BASE, old, new,
                   "%s 0x%x (page 2's rows, 18 apart)" % (SLES_FILE, at)))
    build = CaveBuild(f, img)
    return word_jobs(f, img, "player-popularity", list(code_segment_words(f, img)) + ws
                     + _region_jobs(f, img, player_popularity_regions(build.addr)))


def target_player_popularity(file, data):
    """A WP_DETAIL_P.CSP with page 2's shaded bands moved to the closer rows; one that has
    them already is returned as it is."""
    out = bytearray(data)
    for off, fmt, old, new in PAGE_EDITS:
        held, = struct.unpack_from(fmt, data, off)
        if held not in (old, new):
            raise ValueError("player-popularity: %s 0x%x holds %g, not %g" % (file, off, held, old))
        struct.pack_into(fmt, out, off, new)
    return bytes(out)


def file_player_popularity(f, img, dat):
    """[(target, data)] for --mod player-popularity: the page's pack as the disc has it, for
    target_player_popularity to edit."""
    return [(PAGE_FILE, read_file(f, img, PAGE_FILE)[1])]


# top-flight-floor (LMASTER max, the balance group; Ohayoghurt's idea, Nexxus's choice,
# 2026-12-11): a club just promoted to a first division takes its bottom places, and table 3
# of CLUB_RANK_SYSTEM.TBB (the club rank by position at each year end, SIMPRG.REL 0x151938)
# gave an 18-club first division of nation slots 1-3 (a nation's slot is its UEFA rank,
# 0x151ce0) ranks 31 down to 11 with 27, 22 and 17
# skipped, below the 19 the best second-division club gets. Computer clubs' strength follows
# their club rank, so the club often went straight back down. The switch gives slots 1-3 the
# ranks 31-14 and slots 4-6 the ranks 30-13, one each for 18 clubs; a division of 20 gives
# two clubs each to the ladder's 10th and 15th ranks (22 and 17 in slots 1-3, where retail
# doubles them in its 20-club rows), and any other size (a League size edit's own rows) is
# stretched from the 18-club row as clubrank.add_rows makes them. Your club and the rival
# keep their own rank, as before.
TOP_FLIGHT_RANKS = {1: 31, 2: 31, 3: 31, 4: 30, 5: 30, 6: 30}   # nation slot -> top rank
TOP_FLIGHT_STEPS = 18                                             # ranks top down to top - 17
TOP_FLIGHT_DOUBLED = (9, 14)        # the 10th and 15th ranks take two clubs in a division of 20


def top_flight_positions(slot, size):
    """Table 3's 32 positions (rank 31 - i up to position [i]) for a first division of
    `size` clubs in nation slot `slot`."""
    import clubrank
    top = TOP_FLIGHT_RANKS[slot]
    counts = [1] * TOP_FLIGHT_STEPS
    if size == TOP_FLIGHT_STEPS + len(TOP_FLIGHT_DOUBLED):
        for k in TOP_FLIGHT_DOUBLED:
            counts[k] = 2
    out, done = [0] * (clubrank.RANK_MAX + 1), 0
    for k, n in enumerate(counts):
        done += n
        out[clubrank.RANK_MAX - (top - k)] = done
    if size in (TOP_FLIGHT_STEPS, TOP_FLIGHT_STEPS + len(TOP_FLIGHT_DOUBLED)):
        return out
    return clubrank.stretch(out[:], size) if size > 1 else out


def fix_top_flight(data):
    """CLUB_RANK_SYSTEM.TBB bytes with every first-division row of nation slots 1-6 given the
    switch's ranks; None when they have them already."""
    import clubrank
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, clubrank.FILE)
        with open(path, "wb") as g:
            g.write(data)
        buf, end, raw = clubrank.load(path)
    size_row = clubrank.SHAPES[clubrank.RANKS][1]
    changed = False
    for row in range(clubrank.rank_rows(raw)):
        slot, size, positions = clubrank.rank_row(raw, row)
        if slot not in TOP_FLIGHT_RANKS or size < 2:
            continue
        new = top_flight_positions(slot, size)
        if new != positions:
            struct.pack_into("<32b", raw[clubrank.RANKS].data,
                             row * size_row + clubrank.POSITIONS_AT, *new)
            changed = True
    return clubrank.encode_file(buf, end, raw) if changed else None


def target_top_flight(file, data):
    """A CLUB_RANK_SYSTEM.TBB target (third-tier's, or the editor's Club ranking tab) with the
    switch's first-division ranks."""
    if norm(file) != norm(RANK_FILE):
        return data
    return fix_top_flight(data) or data


def plan_top_flight(f, img, adopted=()):
    """Jobs for --mod top-flight-floor: the first divisions' club ranks in table 3; a file a
    target writes (`adopted`) takes them through target_top_flight."""
    if norm(RANK_FILE) in adopted:
        return [], ["note: top-flight-floor: set the first divisions' ranks in the target's %s"
                    % RANK_FILE]
    path, data = read_file(f, img, RANK_FILE)
    new = fix_top_flight(data)
    if new is None:
        return [], ["note: %s already has top-flight-floor's ranks" % RANK_FILE]
    return diff_jobs(path, 0, data, new, "top-flight-floor: a first division's bottom keeps "
                     "a higher club rank"), []


# world-standing (LMASTER max, the balance group; Nexxus's choice, 2026-12-11:
# "scouting and the lower bounds of the list should be gated by world rank too, as it's way
# more visible than standard status"; worldstanding.py, DOC/LMASTER_MOD.md#world-standing).
# Once your club has a world ranking position, every check that reads your club status reads
# the lower of your status and a status worked out from the position: 65,535 - (position - 1)
# * 65,536 / ranked, so the best club has 65,535 and the last about 148 (Nexxus's choice,
# 2026-12-19: "gate it by worldstanding AND status"; until then the position alone). Before
# the first ranking they read the status, as in the retail game. RANK_STATUS does that; these
# calls of pwkTeam_Status (0x26e2f0) in the executable, all 14 of them, call it instead:
# - 0x20df28, the PR events' bonus (0x20df20: status over 49,999 adds the event's byte 7).
# - The scouts' searches, which leave out a candidate who needs more status than yours:
#   players 0x260cf4 (PlPinfo +0x1cc), managers 0x26184c, coaches 0x261f7c, youth 0x263108
#   and 0x263490, and the automatic manager list 0x2636d0 and 0x263918.
# - The supporter complaints of kinds 2, 3 and 5 (0x2586f8, 0x2587d0, 0x258a60).
# - pwkTeam_GetMyClubRank (0x259b68), status / 2,047, and so its eight readers: the salary a
#   player asks, a renewal's raise, the crowd, a promoted youth player's years, and in
#   SIMPRG.REL the years a player signs for, the two visiting trainers and the release rate.
# - pwkUnkei_GetClubStatus (0x271bc0: the season-ticket rate, the rental office's rent) and
#   pwkUnkei_GetExpectSeat (0x272838: the season tickets' status factor).
# - The Transfer List's band (0x25c168): it read your club rank (+0x41f8, min(status >> 11,
#   31)) and halved it; the jal pwkTeam_GetMyTeamData at 0x25c17c calls RANK_STATUS and the
#   next two words take status >> 12, the same number from the live status.
# In SIMPRG.REL the calls of pwkTeam_Status are external relocations, so the words after them
# change (DOC/ECONOMY.md#who-reads-your-club-status):
# - 0x1671a0, whose compare (0x1671ec, 0x1671f0) becomes a call to RANK_REFUSE, which does it
#   with RANK_STATUS. 0x1671a0 returning 1 means the player refuses your scouts' approach, and
#   this test is one of its four (DOC/EVS_PROCEDURES.md#whether-the-player-refuses-you-confirmed).
# - The growth sponsors' tests 7 and 8 (0x1617b8, 0x161800): after the call, RANK_MIN lowers
#   $v0 and the test is made again in the same four words (GROW_HOOKS).
# - The sponsor conditions' status (0x161c28, kinds 1 and 24): the `ld $ra` after the call
#   (COND_HOOK) becomes a call to STATUS_PUT, which runs after the game's store (its delay
#   slot, a relocated word left alone), stores the lowered status over it and returns for the
#   function. The sponsor offer draw (0x168ebc) is sponsor-offers'.
PWK_STATUS = 0x26E2F0                         # pwkTeam_Status
STATUS_CALLS = (0x20DF28, 0x260CF4, 0x26184C, 0x261F7C, 0x263108, 0x263490, 0x2636D0, 0x263918,
                0x2586F8, 0x2587D0, 0x258A60, 0x259B68, 0x271BC0, 0x272838)
GROW_HOOKS = (0x1617E0, 0x161824)             # SIMPRG.REL: slt $v1, $v0, $s0; beqz; li 1; li 0
GROW_OLD = (0x0050182A, 0x10600002, 0x24020001, 0x0000102D)
COND_HOOK, COND_OLD = 0x161C3C, 0xDFBF0000    # SIMPRG.REL: ld $ra, 0($sp)
STATUS_HOOKS = GROW_HOOKS + (COND_HOOK,)
# On the Japanese release pwkUnkei_GetClubStatus doesn't call pwkTeam_Status: it reads
# pwkUnkei's work +0x16, which pwkUnkei_Init sets to 7,000 (SLPM 0x271ca8, 0x271d5c), so
# there is no status to gate and its call is PAL's alone.
PAL_ONLY_CALLS = (0x271BC0,)
TRANSFER_BAND = 0x25C17C                      # jal pwkTeam_GetMyTeamData; +8 lbu; +0xc srl
MY_TEAM_DATA = 0x259898
REFUSE_HOOK = 0x1671EC                        # SIMPRG.REL: lhu $v1, 0x1cc($s1); slt $v0, $v0, $v1
REFUSE_OLD = (0x962301CC, 0x0043102A)
WORLD_STANDING_CODE = (PWK_STATUS, TRANSFER_BAND) + STATUS_CALLS
STATUS_TOP = 0xFFFF


def rank_status_words(build=None, ranked=441):
    """The routine at RANK_STATUS, as words (worldstanding.cmd_selftest runs them): your status
    in $v0, lowered to the status your world ranking position gives once your club is ranked.
    RANK_MIN enters at +0x10 with $v0 the status to lower. Only $t0-$t2 and $v0 change, past
    what pwkTeam_Status changes."""
    out = _asm(RANK_STATUS, [
        addiu(SP, SP, -0x10), sd(RA, 0, SP),
        jal(_at(build, PWK_STATUS)), NOP,
        jal(WORLD_POS), NOP,                                 # +0x10, RANK_MIN's way in
        ld(RA, 0, SP), addiu(SP, SP, 0x10),
        ("beqz", T2, "done"), addiu(T0, ZERO, 0),            # not ranked: $t0 0 keeps $v0
        sll(T1, T1, 16), addiu(T0, ZERO, ranked), divu(T1, T0), mflo(T1),
        ori(T2, ZERO, STATUS_TOP), subu(T1, T2, T1),         # 65,535 - (position - 1) * 65,536 / ranked
        sltu(T0, T1, V0),
        ("label", "done"), jr(RA), movn(V0, T1, T0)])        # the lower of the two
    if RANK_STATUS + 4 * len(out) > TRAIN_TABLE:
        raise ValueError("world-standing's status code outgrows its space")
    return out


def rank_min_words():
    """The routine at RANK_MIN: $v0 lowered to the status your world ranking position gives,
    through RANK_STATUS's second half (it pops this frame)."""
    out = _asm(RANK_MIN, [addiu(SP, SP, -0x10), j(RANK_STATUS + 0x10), sd(RA, 0, SP)])
    if RANK_MIN + 4 * len(out) > SPONSOR_PICK:
        raise ValueError("world-standing's lowering entry outgrows its space")
    return out


def status_put_words():
    """The routine at STATUS_PUT, called from SIMPRG.REL 0x161c3c with the status in $v0 and
    the condition word's high half in $v1: lowers $v0 with RANK_MIN, stores it where the store
    in the call's delay slot did (its offset read from that word, relocated in memory), and
    returns for the function, popping its frame."""
    out = _asm(STATUS_PUT, [
        addu(T3, RA, ZERO),
        jal(RANK_MIN), lh(T4, -4, T3),                       # the store's offset
        addu(T4, T4, V1), sw(V0, 0, T4),
        ld(RA, 0, SP), jr(RA), addiu(SP, SP, 0x10)])
    if STATUS_PUT + 4 * len(out) > TIER_RECORDS:
        raise ValueError("world-standing's store outgrows its space")
    return out


def rank_refuse_words():
    """The routine at RANK_REFUSE: $v0 = RANK_STATUS < the candidate's +0x1cc ($s1), the
    compare SIMPRG.REL 0x1671ec-0x1671f0 made with pwkTeam_Status's answer."""
    out = _asm(RANK_REFUSE, [
        addiu(SP, SP, -0x10), sd(RA, 0, SP),
        jal(RANK_STATUS), NOP,
        lhu(V1, 0x1CC, S1), ld(RA, 0, SP), slt(V0, V0, V1),
        jr(RA), addiu(SP, SP, 0x10)])
    if RANK_REFUSE + 4 * len(out) > RANK_MIN:
        raise ValueError("world-standing's compare outgrows its space")
    return out


def grow_hook_words():
    """GROW_HOOKS' four words: $v0 lowered by RANK_MIN, then $v0 = status >= the test's
    argument ($s0), as the retail words made it with branches."""
    return (jal(RANK_MIN), NOP, slt(V1, V0, S0), sltiu(V0, V1, 1))


def plan_world_standing(f, img, adopted=()):
    """Jobs for --mod world-standing: the code segment, its five routines, the 14 calls of
    pwkTeam_Status, the Transfer List's band and SIMPRG.REL's four hooks."""
    import sponsortiers
    build = CaveBuild(f, img)
    ranked = sponsortiers.RANKED_TIER3 if third_tier else sponsortiers.RANKED
    regions = [(WORLD_POS, words(*world_pos_words(build.pwork, ranked)), "your world ranking position"),
               (RANK_STATUS, words(*rank_status_words(build, ranked)), "your status, gated by your world rank"),
               (RANK_REFUSE, words(*rank_refuse_words()), "a candidate's status against yours"),
               (RANK_MIN, words(*rank_min_words()), "a status lowered to your world rank's"),
               (STATUS_PUT, words(*status_put_words()), "the sponsor conditions' status")]
    hooks = [sles_word(at, jal(PWK_STATUS), jal(RANK_STATUS), "pwkTeam_Status: gated by your world rank")
             for at in STATUS_CALLS if img.port is None or at not in PAL_ONLY_CALLS]
    for at in GROW_HOOKS:
        hooks += [simprg_word(at + 4 * k, old, new, "a growth sponsor's status test")
                  for k, (old, new) in enumerate(zip(GROW_OLD, grow_hook_words()))]
    hooks.append(simprg_word(COND_HOOK, COND_OLD, jal(STATUS_PUT), "the sponsor conditions' status"))
    hooks += [
        sles_word(TRANSFER_BAND, jal(MY_TEAM_DATA), jal(RANK_STATUS),
                  "the Transfer List's band: your status from your world rank"),
        sles_word(TRANSFER_BAND + 8, lbu(V1, 0x41F8, V0), srl(V1, V0, 12), "its half club rank: status >> 12"),
        sles_word(TRANSFER_BAND + 0xC, srl(V1, V1, 1), NOP, "the halving, done above"),
        simprg_word(REFUSE_HOOK, REFUSE_OLD[0], jal(RANK_REFUSE), "a candidate's status against yours"),
        simprg_word(REFUSE_HOOK + 4, REFUSE_OLD[1], NOP, "its delay slot")]
    return word_jobs(f, img, "world-standing", list(code_segment_words(f, img)) +
                     _region_jobs(f, img, regions) + hooks)


# transfer-stars (LMASTER max, the balance group; Nexxus's choice, 2026-12-11:
# "remove the upper bound on sign list, because there can be huge players out of contract you
# can't see but they're in the news"; worldstanding.py). The Transfer List shows a free agent
# or an out-of-plan player only when his rank is in your club's band (0x25c168, its jump table
# at 0x553170): the band's top was 5 to 11, so ranks 12-15 never showed. The tops become 2, 3,
# 5, 8, 11, 13 and 15 (Nexxus's choice of the steep table, 2026-12-11: "lower clubs should be
# more restricted, even"; the lower three made stricter still, from 3, 5 and 7, and the fourth
# back to retail's 8, Nexxus's choice, 2026-12-18, after a small club's list looked as in
# retail): only the biggest clubs reach the stars. The bottoms (0 to 3) stay.
TRANSFER_TOPS = ((0x25C1B4, V0, 5, 2), (0x25C1C4, V0, 6, 3), (0x25C1D8, V1, 7, 5),
                 (0x25C1E4, V1, 8, 8), (0x25C1F0, V1, 9, 11), (0x25C1FC, V1, 10, 13),
                 (0x25C204, V1, 11, 15))      # (address, register, retail top, new top)
TRANSFER_STARS_CODE = tuple(at for at, _, _, _ in TRANSFER_TOPS)


def plan_transfer_stars(f, img, adopted=()):
    """Jobs for --mod transfer-stars: the tops of the Transfer List's bands (the fourth band's
    stays 8)."""
    return word_jobs(f, img, "transfer-stars", [
        sles_word(at, addiu(r, ZERO, top), addiu(r, ZERO, new),
                  "the Transfer List's band: top %d -> %d" % (top, new))
        for at, r, top, new in TRANSFER_TOPS if new != top])


# nexxus-sponsors (LMASTER full and max, the easter-eggs group; Nexxus's idea and choices,
# 2026-12-04/06; nexxussponsors.py, DOC/LMASTER_MOD.md#nexxus-sponsors): two main sponsors
# after every existing id, 233 Nexxus Drako Multimedia (size 1, 50% off an audio room as
# your main sponsor, 30% as a sub) and 234 Nexxus Drako Gaming (size 6, the same off a club
# base's set-up in Oceania), offered as the others are. The discounts are
# the records' own pairs (+0x32/+0x33, +0x34/+0x35), which pwkSponsor_GetDiscount
# (SIMPRG.REL 0x16c5e0) reads as it does every record's, so its code is left retail.
# Their records are in the code segment (CAVE + 0xc580), and the SIMPRG.REL accessors reach
# them through their failure paths: plSponsor_GetDb's `jr $ra` at 0x160dd0 (its delay slot's
# `addiu $v0, $zero, -1` still runs; $a1 the id, $a2 the caller's buffer, which may be
# unaligned) and the pointer accessor's at 0x160ebc (`move $v0, $zero` still runs; $a0 the
# id) jump to the code at CAVE + 0xc500, which serves ids 233 and 234 and returns as the
# function did for any other. The count leaf 0x160db8 returns 234, so the offer scan
# (0x169818) reaches them (213-232 fail GetDb and are skipped at 0x169880); the taken
# table (0x169448/0x169458) is sized from the word 0x23d9b8, 235 bytes so index 234 is in
# bounds, and 0x16c300's id loop, which calls the pointer accessor with no NULL check, keeps
# to 1-212. CAVE + 0xf200-0xf270 is left zero on PAL (an earlier discount hook's room); the
# Japanese release's board routine sits there (below). The three
# sponsor logo packs gain
# entries 232 and 233, so the executable's index tables (0x34d3d8[5..7]) move to the code
# segment with 234 rows (CAVE + 0xc620) and its counts (0x519918[5..7]) become 234;
# ADT_TEXCMN gains the boards 419 and 420, which GAMEPRG.REL 0x1d31b8 gives board values
# 233 and 234 (nexxussponsors.BOARD_WORDS). The boards show only at your own ground:
# InitStadium's `b 0x21373c` (SLES 0x213688, the end of the loop that gives your home
# ground's 12 boards your sub-sponsors' ids; `lw $v0, 0($s5)` in its delay slot) jumps to
# CAVE + 0xf270, which, when your main sponsor (slot 0, sp + 0xa0) is 233 or 234, makes the
# boards the cycle of your first min(subs, 11) sub-sponsors and the main sponsor. The test
# builds' starter (234 and 233 signed at a new career's start) is gone since both were seen
# in the game (Nexxus's report, 2026-12-11); CAVE + 0xf300 to the end is free again.
# With sponsor-eras in the build, the two descriptions lose their operation sentence by
# that switch's own rule (nexxussponsors.descriptions, through sponsoreras.strip).
# The Japanese release (nexxussponsors.Release, Nexxus's choice, 2026-12-10): the same ids,
# records and SIMPRG.REL words, placed by gamever. Its names go in category 10000 only (it
# has no 110000); its logo packs hold 233, 231 and 233 entries, so the tables keep rows
# 0-231 (the _M pack's row 231 a copy of row 0) and add the two new ones; its boards are
# ADT_TEXCMN 417 and 418, drawn through a routine at NEXXUS_JP_BOARD that GAMEPRG.REL
# 0x1d2508 calls (nexxussponsors.jp_board_words); your ground's boards are at $s5 + 0x78;
# the hook in InitStadium is its `b 0x213f2c` at 0x213e90, and the calls are this build's.
NEXXUS_DB, NEXXUS_RECORDS, NEXXUS_TABLES = CAVE + 0xC500, CAVE + 0xC580, CAVE + 0xC620
NEXXUS_HOMEBOARD = CAVE + 0xF270
NEXXUS_JP_BOARD = CAVE + 0xF200   # the Japanese release's board routine
assert SPONSOR_ERA_MAP + 0x18 <= NEXXUS_DB and NEXXUS_DB + 0x80 == NEXXUS_RECORDS
assert NEXXUS_RECORDS + 2 * 0x48 <= NEXXUS_TABLES and NEXXUS_TABLES + 3 * 234 * 0x10 <= NEXXUS_HOMEBOARD
NEXXUS_FIRST = 233
NEXXUS_COUNT_LEAF, NEXXUS_TAKEN_SIZE, NEXXUS_PIN = 0x160DBC, 0x23D9B8, 0x16C470    # SIMPRG.REL
NEXXUS_DB_FAIL, NEXXUS_PTR_FAIL = 0x160DD0, 0x160EBC
NEXXUS_HOMEBOARD_AT, NEXXUS_HOMEBOARD_BACK = 0x213688, 0x21373C                     # SLES_541.51
# The hook's retail word, `b` to the loop's end: PAL 0x2c words on, Japanese (0x213e90 to
# 0x213f2c) 0x26; gamever has no counterpart for 0x213688, so Port.expect finds the
# Japanese word in InitStadium, where it occurs once.
NEXXUS_HOMEBOARD_SKIP = {False: 0x2C, True: 0x26}
nexxus_release = None             # set by file_nexxus_sponsors: nexxussponsors.Release of the image
NEXXUS_FILES = ["0SYSTEM/SPONSOR_TEXTURE.PAC", "0SYSTEM/SPONSOR_TEXTURE_M.PAC",
                "0SYSTEM/SPONSOR_TEXTURE_S.PAC", "STADIUM/ADT_TEXCMN.PAC"]
nexxus_logos = None              # set by main from --logos
# Where the logos are looked for when --logos isn't given: a LMASTER-Mod clone beside this
# repository (as --font and --realism find theirs).
NEXXUS_LOGOS_SUGGESTED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                      "..", "LMASTER-Mod", "logos")
nexxus_fee_cut = False           # set by main: sponsor-fees cuts the two records' +0x14 and +0x18 too
nexxus_strip = False             # set by main: sponsor-eras is in the build, so the two descriptions
                                 # lose their operation sentence by its rule (Nexxus's choice, 2026-12-06)
nexxus_packs = {}                # norm(file) -> a logo pack as the target hook left it (the tables' rows)
nexxus_blobs = {}                # the logos made from the pictures, once per run


def nexxus_logos_found():
    """The logos folder for the switch: --logos, else the suggested one; None without the
    six pictures."""
    import nexxussponsors
    folder = nexxus_logos or NEXXUS_LOGOS_SUGGESTED
    return folder if nexxussponsors.logos_found(folder) else None


def _hilo(addr):
    hi = (addr + 0x8000) >> 16
    return hi, addr - (hi << 16)


def nexxus_db_words():
    """plSponsor_GetDb's failure path (`j` at 0x160dd0, $v0 already -1): ids 233 and 234
    copy their record a byte at a time into the buffer ($a2) and return 0; any other id
    returns -1. Writes only $v0, $v1, $a0, $a2, $a3 and $t0, as the function's copy does."""
    hi, lo = _hilo(NEXXUS_RECORDS)
    return _asm(NEXXUS_DB, [
        addiu(V1, A1, -NEXXUS_FIRST), sltiu(A3, V1, 2),
        ("beqz", A3, "fail"), NOP,
        lui(A0, hi),
        ("beqz", V1, "copy"), addiu(A0, A0, lo),            # record 233
        addiu(A0, A0, 0x48),                                # record 234
        ("label", "copy"),
        addiu(T0, ZERO, 0x48),
        ("label", "loop"),
        lbu(V1, 0, A0), addiu(T0, T0, -1), sb(V1, 0, A2), addiu(A0, A0, 1),
        ("bnez", T0, "loop"), addiu(A2, A2, 1),
        jr(RA), addu(V0, ZERO, ZERO),
        ("label", "fail"),
        jr(RA), NOP])


def nexxus_ptr_at():
    return NEXXUS_DB + 4 * len(nexxus_db_words())


def nexxus_ptr_words():
    """The pointer accessor's failure path (`j` at 0x160ebc, $v0 already 0): the record's
    address for ids 233 and 234, 0 for any other. Writes only $v0 and $v1."""
    hi, lo = _hilo(NEXXUS_RECORDS)
    return _asm(nexxus_ptr_at(), [
        addiu(V1, A0, -NEXXUS_FIRST), sltiu(V1, V1, 2),
        ("beqz", V1, "out"), addiu(V1, A0, -NEXXUS_FIRST),
        lui(V0, hi),
        ("beqz", V1, "out"), addiu(V0, V0, lo),
        addiu(V0, V0, 0x48),
        ("label", "out"),
        jr(RA), NOP])


def nexxus_homeboard_words(back=NEXXUS_HOMEBOARD_BACK, boards=0x79):
    """InitStadium from the `j` at 0x213688 (its delay slot's `lw $v0, 0($s5)` has run): when
    slot 0 (sp + 0xa0) holds 233 or 234, your ground's 12 boards ($s5 + `boards`, the
    Japanese 0x78) become the cycle of the first k = min($s3, 11) sub-sponsors and the main
    sponsor, rewritten in place (board[i] = board[i mod (k + 1)], or the main one at k);
    then back to `back` (0x21373c; this build's). Writes only $t0-$t9; $v0 as retail."""
    return _asm(NEXXUS_HOMEBOARD, [
        lw(T0, 0xA0, SP), addiu(T1, T0, -NEXXUS_FIRST), sltiu(T1, T1, 2),
        ("beqz", T1, "out"), slti(T2, S3, 12),
        addiu(T3, ZERO, 11), movn(T3, S3, T2),               # k = min($s3, 11): the main sponsor's place
        addiu(T4, S5, boards), move(T5, ZERO), move(T6, ZERO),  # the boards, i, j = i mod (k + 1)
        ("label", "loop"),
        addu(T7, T4, T6), lbu(T8, 0, T7),
        xor(T9, T6, T3), movz(T8, T0, T9),                   # j == k: the main sponsor
        addu(T7, T4, T5), sb(T8, 0, T7),
        addiu(T6, T6, 1), slt(T9, T3, T6), movn(T6, ZERO, T9),
        addiu(T5, T5, 1), slti(T9, T5, 12),
        ("bnez", T9, "loop"), NOP,
        ("label", "out"),
        j(back), lw(V0, 0, S5)])


def nexxus_simprg_changes():
    """[(SIMPRG.REL offset, old word, new word, why)]. pwkSponsor_GetDiscount (0x16c5e0) is
    not among them: it reads the two records' discount pairs as it reads every record's."""
    out = [(NEXXUS_COUNT_LEAF, addiu(V0, ZERO, 0xD4), addiu(V0, ZERO, 0xEA),
            "the sponsor count is 234: the offer scan reaches 233 and 234"),
           (NEXXUS_TAKEN_SIZE, 0xD4, 0xEB, "the taken table holds 235 ids"),
           (NEXXUS_PIN, move(S3, V0), addiu(S3, ZERO, 0xD4), "0x16c300's id loop keeps to 1-212"),
           (NEXXUS_DB_FAIL, jr(RA), j(NEXXUS_DB), "plSponsor_GetDb serves 233 and 234"),
           (NEXXUS_PTR_FAIL, jr(RA), j(nexxus_ptr_at()), "the record pointer serves 233 and 234")]
    return out


def nexxus_simprg_problems(rel_path, at=lambda o: o):
    """Problems with nexxus_simprg_changes() in the SIMPRG.REL at `rel_path`: an old word
    that differs, a word that is a relocation site or a delay slot. `at` gives this build's
    offset of each PAL one (nexxussponsors.Release.rel_at)."""
    import snr2
    m = snr2.Snr2(rel_path)
    sites = set(m.ext_by_site()) | {site for site, _ in m.local}
    bad = []
    for pal, old, new, why in nexxus_simprg_changes():
        off = at(pal)
        held = struct.unpack_from("<I", m.data, off)[0]
        if held != old:
            bad.append("%#x holds %08x, not %08x" % (off, held, old))
        if off in sites:
            bad.append("%#x is a relocation site" % off)
        prev = struct.unpack_from("<I", m.data, off - 4)[0]
        if pal not in (NEXXUS_COUNT_LEAF, NEXXUS_TAKEN_SIZE) and (
                prev >> 26 in (1, 2, 3, 4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17) or
                (prev >> 26 == 0 and prev & 0x3F in (8, 9))):
            bad.append("%#x is a delay slot" % off)
    return bad


def nexxus_homeboard_changes(japanese=False):
    """[(SLES address, old, new, why)]."""
    return [(NEXXUS_HOMEBOARD_AT, beqz(ZERO, NEXXUS_HOMEBOARD_SKIP[japanese]), j(NEXXUS_HOMEBOARD),
             "InitStadium: your ground's boards take your main sponsor when it is 233 or 234")]


def nexxus_code_regions(exe, rel, cut=None, release=None):
    """[(address, bytes, what)] in the code segment, but the logo tables (from the final
    packs): the accessors, the records (copies of the image's
    own SIMPRG.REL records with their own fees and discounts; `cut` sponsor-fees' rule for
    the fees it cuts) and the boards' code; on the Japanese release (`release`, a
    nexxussponsors.Release) also the board routine GAMEPRG.REL calls."""
    import nexxussponsors as ns
    release = release or ns.PAL
    if (ns.CAVE, ns.DB_CODE, ns.RECORDS, ns.HOMEBOARD_CODE,
            ns.CAVE_END, ns.TABLES[5]) != (CAVE, NEXXUS_DB, NEXXUS_RECORDS,
                                           NEXXUS_HOMEBOARD, CAVE + CAVE_SIZE,
                                           NEXXUS_TABLES):
        raise ValueError("nexxussponsors.py's code segment layout differs from patch_disc.py's")
    code = words(*nexxus_db_words(), *nexxus_ptr_words())
    if NEXXUS_DB + len(code) > NEXXUS_RECORDS:
        raise ValueError("nexxus-sponsors' accessors outgrow their space")
    if ns.JP_BOARD_CODE != NEXXUS_JP_BOARD:
        raise ValueError("nexxussponsors.py's board routine address differs from patch_disc.py's")
    out = [(NEXXUS_DB, code, "the accessors of records 233 and 234"),
           (NEXXUS_RECORDS, ns.records(rel, exe, cut, release), "records 233 and 234"),
           (NEXXUS_HOMEBOARD, words(*nexxus_homeboard_words(release.at(NEXXUS_HOMEBOARD_BACK),
                                                            release.board_offset)),
            "your ground's main-sponsor board")]
    if release.japanese:
        code = words(*ns.jp_board_code_words(release))
        if NEXXUS_JP_BOARD + len(code) > NEXXUS_HOMEBOARD:
            raise ValueError("nexxus-sponsors' board routine outgrows its space")
        out.append((NEXXUS_JP_BOARD, code, "the boards of 233 and 234 (GAMEPRG.REL's leaf calls it)"))
    return out


def target_nexxus_sponsors(file, data):
    """A MES.PAC target with the two sponsors' names and descriptions, a logo pack with
    their logos (kept for the plan's index tables), ADT_TEXCMN with their boards."""
    import nexxussponsors as ns
    file = norm(file)
    release = nexxus_release or ns.PAL
    if file == norm(MES_FILE):
        return ns.apply_text(data, nexxus_strip, release)[0]
    folder = nexxus_logos_found()
    if file in {norm(p) for p in NEXXUS_FILES} and folder is None:
        raise ValueError("--mod nexxus-sponsors needs --logos <LMASTER-Mod's logos folder>")
    if file == norm(ns.ADT_FILE):
        return ns.append_boards(data, folder, release)
    for p in ns.PACKS:
        if file == norm(p):
            if p not in nexxus_blobs:
                nexxus_blobs.update(ns.make_logos(folder, {p: data}))
            new = ns.append_pack(data, nexxus_blobs[p], release.logo_counts[ns.PACK_TYPE[p]])
            nexxus_packs[file] = new
            return new
    return data


def nexxus_release_of(img):
    """The nexxussponsors.Release of the image: PAL's, or the Japanese one."""
    import nexxussponsors as ns
    if img.port is None:
        return ns.PAL
    return ns.Release(img.port.copy(JP_EXE_FILE), img.port.copy(NEGO_FILE))


def file_nexxus_sponsors(f, img, dat):
    """[(target, data)] for --mod nexxus-sponsors: MES.PAC and the four texture packs as the
    disc has them, for target_nexxus_sponsors (which reads the image's release)."""
    global nexxus_release
    nexxus_release = nexxus_release_of(img)
    return [(t, read_file(f, img, t)[1]) for t in [MES_FILE] + NEXXUS_FILES]


def plan_nexxus_sponsors(f, img, adopted=()):
    """Jobs for --mod nexxus-sponsors: the code segment, the records, code and logo tables in
    it, and the words of SIMPRG.REL, the executable and GAMEPRG.REL that reach them. The
    text and the packs are whole files (file_nexxus_sponsors, target_nexxus_sponsors)."""
    import nexxussponsors as ns
    release = nexxus_release_of(img)
    if cave_load != CAVE_SIZE:
        # Its code and records sit past CAVE_LOAD: without the whole segment loaded, the
        # accessors would jump into RAM the program header leaves zero.
        raise ValueError("nexxus-sponsors needs the whole code segment loaded (cave_load "
                         "%#x, not CAVE_SIZE %#x)" % (cave_load, CAVE_SIZE))
    if [norm(p) for p in ns.PACKS] + [norm(ns.ADT_FILE)] != [norm(p) for p in NEXXUS_FILES]:
        raise ValueError("nexxussponsors.py's packs differ from patch_disc.py's NEXXUS_FILES")
    packs = {p: nexxus_packs.get(norm(p)) for p in ns.PACKS}
    if None in packs.values():
        raise ValueError("nexxus-sponsors: the logo packs weren't built (its target hook didn't run)")
    _, exe = read_file(f, img, SLES_FILE)
    _, rel = read_file(f, img, NEGO_FILE)
    tables, table_words = ns.table_changes(exe, packs, release)
    regions = nexxus_code_regions(exe, rel, income_cut if nexxus_fee_cut else None, release) + tables
    sles = table_words + nexxus_homeboard_changes(release.japanese)
    changes = list(code_segment_words(f, img)) + _region_jobs(f, img, regions)
    changes += [simprg_word(off, old, new, why) for off, old, new, why in nexxus_simprg_changes()]
    changes += [sles_word(addr, old, new, why) for addr, old, new, why in sles]
    if release.japanese:
        # Given at PAL's 0x1d31bc, which Port places at the Japanese 0x1d250c.
        old, new = ns.jp_board_words()
        changes.append((GAME_FILE, ns.BOARD_WORDS[0][0], struct.pack("<%dI" % len(old), *old),
                        struct.pack("<%dI" % len(new), *new),
                        "%s 0x%x (the board leaf calls the code segment's routine)"
                        % (GAME_FILE, ns.BOARD_WORDS[0][0])))
    else:
        changes += [(GAME_FILE, off, struct.pack("<I", old), struct.pack("<I", new),
                     "%s 0x%x (board %s)" % (GAME_FILE, off, why)) for off, old, new, why in ns.BOARD_WORDS]
    jobs, notes = word_jobs(f, img, "nexxus-sponsors", changes)
    notes += ["note: nexxus-sponsors: put the names and descriptions of 233 and 234 in %s, their "
              "logos in the three sponsor logo packs and their boards in %s" % (MES_FILE, ns.ADT_FILE)]
    if nexxus_fee_cut:
        notes.append("note: nexxus-sponsors: their fees cut as sponsor-fees cuts the others'")
    if nexxus_strip:
        notes.append("note: nexxus-sponsors: their descriptions end before their operation, "
                     "as sponsor-eras makes the others'")
    return jobs, notes


# kit-eras (LMASTER classic, full and max; Nexxus's idea, 2026-11-19; kiteras.py): the club-eras'
# computer clubs also change kits, every time their era changes, to a design of one of the
# kit suppliers, keeping the home shirt's colours, with new away colours that do not clash.
# It runs at the end of the sponsors' code (random-sponsors, which it needs: the sponsors'
# `jr` becomes a `j` here), once pwkTeam_GetUnif has filled the club's PlUnif ($s1: the
# team id, $s2: the PlUnif). For the clubs of teams 3-441 in era 1 or later it writes the
# supplier (+5), the home shirt (+0x1b) and shorts (+0x20) designs, the away shirt (+0x3f)
# and shorts (+0x44) designs, the away colours (+0x40-0x42 the shirt, +0x45-0x47 the shorts,
# +0x49 and +0x4a the socks) and the numbers' colour (+0x4b, +0x4c), from the table of
# kiteras.py: 4 bytes a club and variant, the variant (era - 1) mod 6.
KIT_CAVE, STD_CAVE = CAVE + 0x1400, CAVE + 0x1600        # the kit code, the standards' code
# sponsor-shuffle's routine and sponsor-offers' band use the ends of the kit code's and the
# standards' code's 0x200 bytes (2026-12-11), so those two may grow to 0x120 and 0x180 bytes.
OFFER_SHUFFLE, OFFER_BAND = CAVE + 0x1520, CAVE + 0x1780
# The world ranking position routine that sponsor-offers and world-standing share follows the
# band's 16 words; world-standing's other two routines use the room after the sponsor tiers'
# tables (692 bytes at most) and after the third tier's records (2026-12-11).
WORLD_POS = OFFER_BAND + 0x40
RANK_REFUSE, RANK_STATUS = CAVE + 0xBFD0, CAVE + 0xC2B0
# Its lowering entry fills the 3 words after RANK_REFUSE, and the sponsor conditions' store
# the 8 after the sponsor tiers' routine (2026-12-19).
RANK_MIN, STATUS_PUT = CAVE + 0xBFF4, CAVE + 0xC0E0
KIT_TABLE = CAVE + 0x1800                                # the kit table (16,452 bytes with tier3-eras)
STD_TABLE = CAVE + 0x5850                                 # the standards' table (25,592 bytes)
kit_eras = False                                          # set by main with --mod club-kits
# sponsor-tiers (Nexxus's idea, 2026-11-19; sponsortiers.py): the main sponsor of a club comes from its tier's
# slice of the 199 main sponsors sorted by fee, not from all of them. A leaf routine at SPONSOR_PICK, its
# tables at SPONSOR_TIERS, called from the sponsors' code where it hashes. The routine takes a club's tier
# from its live world ranking position once there is one (2026-12-01; it was at CAVE + 0xBC80, 27 words,
# before it grew to 53).
SPONSOR_TIERS, SPONSOR_PICK = CAVE + 0xBD00, CAVE + 0xC000
# modern-badges' detail-page routine (posbadges.badge_words, 28 words) sits between the standards'
# table (which ends at +0xBC48 today) and the sponsor tiers' tables; it has been there since
# 2026-12-06 (the sponsor tiers' routine left the place on 2026-12-01).
BADGE_CAVE = CAVE + 0xBC80
assert BADGE_CAVE + 0x70 <= SPONSOR_TIERS
sponsor_tiers = False                                     # set by main with --mod club-kits
kit_standards = False                                     # set by main with --mod club-kits


def kit_words(offset=None, clubs=None, build=None):
    """The routine at KIT_CAVE, as words (kiteras.cmd_selftest runs them); `offset` seasons
    are added to the season as in era_words (the build's --eras-offset by default), for the
    first `clubs` clubs from team 3 (era_club_count() by default)."""
    import kiteras
    offset = eras_offset if offset is None else offset
    clubs = era_club_count() if clubs is None else clubs

    def at(reg, addr):
        return [lui(reg, addr >> 16), ori(reg, reg, addr & 0xFFFF)]
    items = [
        addiu(T0, S1, -kiteras.TEAM_FIRST), sltiu(T1, T0, clubs),
        ("beqz", T1, "out"), NOP,                            # not a club of teams 3-441 (-459)
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(V1, 8, SP), sd(T0, 16, SP),
        jal(_at(build, KEIKA)), NOP,                         # $v0: the season, from 0
        ld(T0, 16, SP),
        sll(T1, V0, 0), slti(T1, T1, 0),                     # 1 in the opening playoffs (season -1)
        movn(V0, ZERO, T1),
        ] + ([addiu(V0, V0, offset)] if offset else []) + [
        addiu(T2, ZERO, ERA_SEASONS), divu(S1, T2), mfhi(T3), addu(V0, V0, T3),
        divu(V0, T2), mflo(T4),                              # era = (season + team mod 3) div 3
        ("beqz", T4, "done"), NOP,                           # era 0: the retail kit
        addiu(T4, T4, -1), addiu(T5, ZERO, kiteras.VARIANTS), divu(T4, T5), mfhi(T4),
        mult3(T0, T0, T5), addu(T0, T0, T4),
        sll(T1, T0, 1), sll(T0, T0, 2), addu(T0, T0, T1)] + at(T1, KIT_TABLE) + [   # x 6 bytes an entry
        addu(T0, T0, T1),
        lbu(T1, 0, T0), lbu(T2, 1, T0), lbu(T3, 2, T0), lbu(T4, 3, T0),
        sb(T1, 0x1B, S2), sb(T2, 0x3F, S2),                  # the home and away shirts
        srl(T5, T4, 5), addiu(T5, T5, kiteras.SUPPLIER_FIRST), sb(T5, 5, S2),   # the supplier
        andi(T4, T4, 31), addiu(T4, T4, kiteras.SHORTS_FIRST), sb(T4, 0x20, S2), sb(T4, 0x44, S2),
        srl(T5, T3, 7), andi(T3, T3, 0x7F),                  # black numbers' flag; the away colour 1
        addiu(T6, ZERO, 7), addiu(T7, ZERO, 95), movn(T6, T7, T5),   # white (A8) or black (L8)
        lbu(A0, 4, T0), lbu(A1, 5, T0),                      # the away colours 2 and 3
        sb(T3, 0x40, S2), sb(A0, 0x41, S2), sb(A1, 0x42, S2),   # the away shirt
        sb(T3, 0x45, S2), sb(A0, 0x46, S2), sb(A1, 0x47, S2),   # the away shorts
        sb(T3, 0x49, S2), sb(A0, 0x4A, S2),                  # the away socks
        sb(T6, 0x4B, S2), sb(T6, 0x4C, S2),                  # the numbers
        ("label", "done"), ld(RA, 0, SP), ld(V1, 8, SP), addiu(SP, SP, 0x20)
        ] + ([j(STD_CAVE), NOP] if kit_standards else []) + [   # kit-standards goes on, in every era
        ("label", "out"), jr(RA), NOP]
    out = _asm(KIT_CAVE, items)
    if 4 * len(out) > OFFER_SHUFFLE - KIT_CAVE:
        raise ValueError("kit-eras' code outgrows its space")
    return out


def std_words(offset=None, clubs=None, build=None):
    """The routine at STD_CAVE, as words (kiteras.cmd_selftest runs them): the kit standard for
    the clubs of teams 3-441 (-459), whatever their era, from kiteras.py's standards table (4
    bytes an entry, the entry 0 in era 0, else 1 + (era - 1) mod 6): per side the six side bytes
    (shirt emblem, shorts emblem, number design, front number 1, shorts position, 1), the
    collar, the two number colours and the captain's band."""
    import kiteras
    offset = eras_offset if offset is None else offset
    clubs = era_club_count() if clubs is None else clubs

    def at(reg, addr):
        return [lui(reg, addr >> 16), ori(reg, reg, addr & 0xFFFF)]

    def side(word, base, kit, snum, shnum):
        return [srl(T3, word, 7), andi(T3, T3, 1), sb(T3, base, S2),              # the shirt's emblem type
                srl(T3, word, 8), andi(T3, T3, 1), sb(T3, base + 1, S2),          # the shorts' emblem type
                srl(T3, word, 4), andi(T3, T3, 7), sb(T3, base + 2, S2),          # the number design
                addiu(T3, ZERO, 1), sb(T3, base + 3, S2), sb(T3, base + 5, S2),   # the front number on
                srl(T3, word, 9), andi(T3, T3, 1), sb(T3, base + 4, S2),          # the position on shorts
                andi(T3, word, 15), sb(T3, kit + 4, S2),                          # the collar
                srl(T3, word, 10), andi(T3, T3, 7), sb(T3, kit + 14, S2),         # the captain's band
                sb(snum, kit + 12, S2), sb(shnum, kit + 13, S2)]                  # the two number colours
    items = [
        addiu(T0, S1, -kiteras.TEAM_FIRST), sltiu(T1, T0, clubs),
        ("beqz", T1, "out"), NOP,                            # not a club of teams 3-441 (-459)
        addiu(SP, SP, -0x20), sd(RA, 0, SP), sd(V1, 8, SP), sd(T0, 16, SP),
        jal(_at(build, KEIKA)), NOP,
        ld(T0, 16, SP),
        sll(T1, V0, 0), slti(T1, T1, 0),
        movn(V0, ZERO, T1),
        ] + ([addiu(V0, V0, offset)] if offset else []) + [
        addiu(T2, ZERO, ERA_SEASONS), divu(S1, T2), mfhi(T3), addu(V0, V0, T3),
        divu(V0, T2), mflo(T4),                              # era = (season + team mod 3) div 3
        ("beqz", T4, "entry"), NOP,                          # era 0: the entry 0 ($t4 is 0)
        addiu(T4, T4, -1), addiu(T5, ZERO, kiteras.VARIANTS), divu(T4, T5), mfhi(T4), addiu(T4, T4, 1),
        ("label", "entry"),
        addiu(T5, ZERO, kiteras.STD_ENTRIES), mult3(T0, T0, T5), addu(T0, T0, T4), sll(T0, T0, 3)
        ] + at(T1, STD_TABLE) + [addu(T0, T0, T1), lhu(T1, 0, T0), lbu(T8, 2, T0), lbu(T9, 3, T0),
        lhu(T2, 4, T0), lbu(T6, 6, T0), lbu(T7, 7, T0)
        ] + side(T1, 6, 0x1B, T8, T9) + side(T2, 0x2A, 0x3F, T6, T7) + [
        srl(T3, T1, 13), addiu(T3, T3, kiteras.SUPPLIER_FIRST), sb(T3, 5, S2),   # the supplier, from the tier
        ld(RA, 0, SP), ld(V1, 8, SP), addiu(SP, SP, 0x20),
        ("label", "out"), jr(RA), NOP]
    out = _asm(STD_CAVE, items)
    if 4 * len(out) > OFFER_BAND - STD_CAVE:
        raise ValueError("kit-standards' code outgrows its space")
    return out


def _kit_plan(f, img, switch):
    """kiteras.py's plan for the disc's files (teams 3-441, or 3-459 with tier3-eras), checked."""
    import kiteras
    import tempfile
    if (kiteras.TEAM_FIRST, kiteras.CLUBS, kiteras.CLUBS_TIER3) != (
            ERA_FIRST, ERA_CLUB_COUNT, ERA_CLUB_COUNT_TIER3):
        raise ValueError("%s: kiteras.py and patch_disc.py disagree on the clubs" % switch)
    last = kiteras.TEAM_LAST_TIER3 if tier3_eras else kiteras.TEAM_LAST
    with tempfile.TemporaryDirectory() as tmp:
        for sub, names in (("PLAYER", ("UNIFORM_LIST.TBB", "COLOR_TBL.TBB", "EDIT_UNIFORM_CLUT.HED",
                                       "EDIT_UNIFORM_CLUT.PAC")),
                           ("PARAM", ("PLRESOURCESIM.PAC",))):
            os.makedirs(os.path.join(tmp, sub))
            for name in names:
                _, data = read_file(f, img, sub + "/" + name)
                with open(os.path.join(tmp, sub, name), "wb") as g:
                    g.write(data)
        _, rel = read_file(f, img, NEGO_FILE)
        rel_path = os.path.join(tmp, "SIMPRG.REL")
        with open(rel_path, "wb") as g:
            g.write(rel)
        # the Japanese overlay holds the supplier tables elsewhere: kiteras finds them through gamever
        plan = kiteras.build(tmp, kiteras.Rel(rel, rel_path if img.port is not None else None), last)
        bad = kiteras.problems(plan, tmp)
    if bad:
        raise ValueError("%s: " % switch + "; ".join(bad))
    return plan


def _region_jobs(f, img, regions):
    """Cave jobs for [(address, new bytes, what)], in the code segment of this disc's build."""
    build = CaveBuild(f, img)
    jobs = []
    for addr, new, what in regions:
        off = build.cave_file + addr - CAVE
        held = read_raw(f, img, build.exe, off, len(new))
        jobs.append((build.exe, off, held if held != new else bytes(len(new)), new,
                     "%s 0x%x (%s at 0x%x)" % (build.exe, off, what, addr)))
    return jobs


def plan_kit_eras(f, img, adopted=()):
    """Jobs for kit-eras, part of --mod club-kits: the code segment, the kit routine and its
    table in it. The sponsors' code already calls the routine (random-sponsors, built with it)."""
    import kiteras
    plan = _kit_plan(f, img, "kit-eras")
    table = kiteras.table_bytes(plan)
    if KIT_TABLE + len(table) > STD_TABLE:
        raise ValueError("kit-eras' table outgrows its space in the code segment")
    jobs = list(code_segment_words(f, img)) + _region_jobs(
        f, img, [(KIT_CAVE, words(*kit_words(build=CaveBuild(f, img))), "the kit code"),
                 (KIT_TABLE, table, "the kit table")])
    return word_jobs(f, img, "kit-eras", jobs)


CEDIT_FILE = DISC + "DLL/CEDITPRG.REL"


def plan_kit_standards(f, img, adopted=()):
    """Jobs for kit-standards, part of --mod club-kits: the standards' routine and table. The
    kit code (kit-eras, built with it) jumps on to the routine at its end."""
    import kiteras
    import clubpresets
    plan = _kit_plan(f, img, "kit-standards")
    table = kiteras.std_table_bytes(plan)
    if STD_TABLE + len(table) > BADGE_CAVE:      # modern-badges' routine follows it
        raise ValueError("kit-standards' table outgrows its space in the code segment")
    jobs = list(code_segment_words(f, img)) + _region_jobs(
        f, img, [(STD_CAVE, words(*std_words(build=CaveBuild(f, img))), "the standards' code"),
                 (STD_TABLE, table, "the standards' table")])
    # The 32 presets a new club's kits start from, in CEDITPRG.REL, get the standard too (the rival's
    # record is left alone: the rival is never touched).
    # On the Japanese disc the records lie 0x100 lower: the range is placed once (Port.map), the patches
    # are planned at their PAL offsets, and word_jobs moves each to the file's own.
    _, rel = read_file(f, img, CEDIT_FILE)
    shift = 0
    if img.port is not None:
        shift = img.port.map(CEDIT_FILE, clubpresets.PRESET_OFFSET,
                             clubpresets.CLUBPRESETS_END - clubpresets.PRESET_OFFSET)[1] - clubpresets.PRESET_OFFSET
    for off, old, new in clubpresets.standard_presets(rel, clubpresets.Plan(plan.swatches, plan.clash), shift=shift):
        off -= shift
        if off < clubpresets.RIVAL_OFFSET:
            jobs.append((CEDIT_FILE, off, old, new, "%s 0x%x (a club-creation preset's standard)" % (CEDIT_FILE, off)))
    return word_jobs(f, img, "kit-standards", jobs)


def plan_sponsor_tiers(f, img, adopted=()):
    """Jobs for sponsor-tiers, part of --mod club-kits: the routine and its tables. The sponsors'
    code (random-sponsors, built with it) calls the routine where it hashes the sponsor."""
    import sponsortiers
    import tempfile
    last = 459 if tier3_eras else 441
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "PARAM"))
        _, data = read_file(f, img, "PARAM/PLRESOURCESIM.PAC")
        with open(os.path.join(tmp, "PARAM", "PLRESOURCESIM.PAC"), "wb") as g:
            g.write(data)
        _, rel = read_file(f, img, NEGO_FILE)
        rel_path = os.path.join(tmp, "SIMPRG.REL")
        with open(rel_path, "wb") as g:
            g.write(rel)
        plan = sponsortiers.build(tmp, last, rel_path)
    bad = sponsortiers.problems(plan)
    if bad:
        raise ValueError("sponsor-tiers: " + "; ".join(bad))
    table = sponsortiers.table_bytes(plan)
    if SPONSOR_TIERS + len(table) > RANK_REFUSE:          # world-standing's compare follows
        raise ValueError("sponsor-tiers' tables outgrow their space in the code segment")
    # The routine reads the live world ranking through this build's pwork root; with the third tier
    # the ranking holds 459 clubs (clubs 442-459 have records and are ranked like the others).
    ranked = sponsortiers.RANKED_TIER3 if third_tier else sponsortiers.RANKED
    pick = sponsortiers.sponsor_tier_words(SPONSOR_TIERS, last, CaveBuild(f, img).pwork, ranked)
    if SPONSOR_PICK + 4 * len(pick) > STATUS_PUT:
        raise ValueError("the sponsor tiers' routine outgrows its space before world-standing's store")
    jobs = list(code_segment_words(f, img)) + _region_jobs(
        f, img, [(SPONSOR_PICK, words(*pick), "the sponsor tiers' routine"),
                 (SPONSOR_TIERS, table, "the sponsor tiers' tables")])
    return word_jobs(f, img, "sponsor-tiers", jobs)


def plan_club_kits(f, img, adopted=()):
    """Jobs for --mod club-kits: the sponsors and suppliers (random-sponsors' code, which
    takes the sponsor from the club's tier), the kit eras and the kit standard, planned one
    after another (they share the code segment, whose words word_jobs merges). main sets
    kit_eras, sponsor_tiers and kit_standards with the switch, and tier3_eras when the third
    tier, club-eras and club-kits are all on: then the eras take teams 442-459, the third
    tier's clubs, as well as 3-441."""
    jobs, notes = [], []
    for plan in (plan_random_sponsors, plan_kit_eras, plan_kit_standards, plan_sponsor_tiers):
        j_, n_ = plan(f, img, adopted)
        jobs += j_
        notes += n_
    return jobs, notes


def plan_transfer_fees_all(f, img):
    """Jobs for --mod transfer-fees: the fees twice as high, then the fees by player rank
    (fee-tiers: the retail table times the tiers; it is separate from the first table)."""
    jobs, notes = plan_transfer_fees(f, img)
    tier_jobs, tier_notes = plan_fee_tiers(f, img)
    return jobs + tier_jobs, notes + tier_notes


def tier_cave(build):
    """The tiers' code at TIER_CAVE: (words, {name: address}). The
    executable's addresses it jumps to are `build`'s."""
    shift_at = TIER_CAVE
    shift = [slti(V0, A0, 0x31), ("beqz", V0, "ret"), NOP,
             j(build.addr(TIER_SHIFT[1])), NOP,     # competitions 0-48: shift their honours
             ("label", "ret"), jr(RA), NOP]
    finish_at = shift_at + 4 * len(_asm(shift_at, shift))
    start, back, cleanup = TIER_FINISH
    finish = [slti(V0, 20, 0x31), ("beqz", V0, "skip"), NOP,       # $s4: the competition
              jal(build.addr(0x253AF8)), move(A1, 20),   # the displaced call, its $a0 0 set before
              j(build.addr(back)), NOP,
              ("label", "skip"), j(build.addr(cleanup)), NOP]
    return _asm(shift_at, shift) + _asm(finish_at, finish), {"shift": shift_at, "finish": finish_at}


def promotion_words(build):
    """ScheCallback_ProcPromotion rewritten, padded with nops. Your
    nation's second division's record d is seeded with S clubs (its last
    a tier club) and its tier's t with 3 (the first d's seeded last
    club). With S the first empty place: t[4] = t[0], t[3] = d[S-2],
    t[0] = d[S-3], then your club at d[S-3] and the rival at d[S-2]. So
    the second division (d's ranks to S - 1, and t's 1) has the clubs it
    was seeded with but the two at S - 1 and S, which play in the 5-club
    tier (t's ranks 2-5, and d's S). Done once: not if your club or the
    rival is in d already."""
    table = build.addr(0x51AD74)                    # the competition table's second column
    past = build.addr(PAST_RECORD)
    w = _asm(PROMOTION, [
        addiu(SP, SP, -0x30), sd(RA, 0, SP), sq(S0, 0x10, SP), sq(S1, 0x20, SP),
        jal(build.addr(0x2463B0)), NOP,             # pwkLg_GetMyNati: 1-6
        addiu(V0, V0, -1), sltiu(V1, V0, 6), ("beqz", V1, "ret"), NOP,
        (V0 << 16 | V1 << 11 | 3 << 6),             # sll $v1, $v0, 3
        lui(A0, (table + 0x8000) >> 16), addu(A0, A0, V1),
        lw(S0, table & 0xFFFF, A0),                 # 0x51ad74 + 8k: d
        addiu(S1, V0, 50),                          # t
        jal(past), move(A0, S1),
        ("beqz", V0, "ret"), move(S1, V0),
        jal(past), move(A0, S0),
        ("beqz", V0, "ret"), addiu(A0, V0, 8),      # d's teams
        move(T0, ZERO),
        ("label", "find"), lw(V1, 0, A0),
        addiu(V0, V1, -1), sltiu(V0, V0, 2), ("bnez", V0, "ret"), NOP,   # already there
        ("beqz", V1, "found"), NOP,
        addiu(T0, T0, 1), slti(V0, T0, 0x1F), ("bnez", V0, "find"), addiu(A0, A0, 4),
        ("b", "ret"), NOP,
        ("label", "found"), slti(V0, T0, 3), ("bnez", V0, "ret"), addiu(T1, S1, 8),
        lw(V0, 0, T1), sw(V0, 16, T1),              # t[4] = t[0]
        lw(V0, -8 & 0xFFFF, A0), sw(V0, 12, T1),    # t[3] = d[S-2]
        lw(V0, -12 & 0xFFFF, A0), sw(V0, 0, T1),    # t[0] = d[S-3]
        addiu(V0, ZERO, 1), sw(V0, -12 & 0xFFFF, A0),   # d[S-3] = your club
        addiu(V0, ZERO, 2), sw(V0, -8 & 0xFFFF, A0),    # d[S-2] = the rival
        ("label", "ret"), ld(RA, 0, SP), lq(S0, 0x10, SP), lq(S1, 0x20, SP),
        jr(RA), addiu(SP, SP, 0x30)])
    if len(w) > PROMOTION_WORDS:
        raise ValueError("ProcPromotion needs %d words, has %d" % (len(w), PROMOTION_WORDS))
    return w + [NOP] * (PROMOTION_WORDS - len(w))


def tier_uids_words(f, img):
    """third-tier's words for the tiers' seasons (the files come from
    file_tier_uids)."""
    build = CaveBuild(f, img)
    cave, at = tier_cave(build)
    words_ = [sles_word(a, old, new, what) for a, old, new, what in (TIER_SEED_LOOP, TIER_FINISH_BOUND)]
    site, target = TIER_SHIFT
    words_.append(sles_word(site, jal(target), jal(at["shift"]),
                            "calcCompetetionFinish: no honours to shift from competition 49"))
    start = TIER_FINISH[0]
    words_.append((SLES_FILE, start - EXE_BASE, words(move(A0, ZERO), jal(0x253AF8)),
                   words(j(at["finish"]), move(A0, ZERO)),
                   "%s 0x%x (calcCompetetionFinish: no honours from competition 49)"
                   % (SLES_FILE, start)))
    old = read_at(f, img, SLES_FILE, PROMOTION - EXE_BASE, 4 * PROMOTION_WORDS)
    new = words(*promotion_words(build))
    words_.append((SLES_FILE, PROMOTION - EXE_BASE, old if old != new else bytes(len(new)), new,
                   "%s 0x%x (ScheCallback_ProcPromotion: two clubs of your second "
                   "division down to its tier)" % (SLES_FILE, PROMOTION)))
    off = build.cave_file + TIER_CAVE - CAVE
    held = read_raw(f, img, build.exe, off, 4 * len(cave))
    new = words(*cave)
    words_.append((build.exe, off, held if held != new else bytes(len(new)), new,
                   "%s 0x%x (the third tier's code at 0x%x)" % (build.exe, off, TIER_CAVE)))
    return words_


def _tier_turns(turns, days):
    """`days` turns spread evenly over `turns`, first and last kept."""
    if days > len(turns):
        raise ValueError("%d game days on %d turns" % (days, len(turns)))
    return [turns[round(i * (len(turns) - 1) / (days - 1))] for i in range(days)]


def _entry_record(slot, rank, compe):
    """A LAST_RANK team-entry record: rank `rank` of `compe` last season."""
    return struct.pack("<BBBBh", slot, rank, 0, 0, compe)


def file_tier_uids(f, img, dat):
    """[(target, data)]: the five files with the third tiers, from the
    image's own; [] when they have them already."""
    import initteam
    import pac
    import regulation
    import schedule
    import tbb
    import tempfile
    import clubresult
    sys_file, compe_file, entry_file, reg_file, init_file, result_file = TIER_UID_FILES
    _, sys_data = read_file(f, img, sys_file)
    head, blobs = pac.binpac_blobs(sys_data)
    system = schedule.System([(e[2], b) for e, b in zip(head.entries, blobs)])
    rows = schedule.year_uids(system.year)
    if TIER_UID_FIRST in rows:
        return []
    if len(system.savectrl) != regulation.UIDS:
        raise ValueError("third-tier: savectrl has %d UIDs, not %d"
                         % (len(system.savectrl), regulation.UIDS))
    _, compe_data = read_file(f, img, compe_file)
    chead, compes = pac.binpac_blobs(compe_data)
    _, entry_data = read_file(f, img, entry_file)
    ehead, entries = pac.binpac_blobs(entry_data)
    _, reg_data = read_file(f, img, reg_file)
    rend, rtables = tbb.parse(reg_data)
    regs = [regulation.Regulation(i, rtables[0].data[o:o + regulation.ROW])
            for i, o in enumerate(range(0, len(rtables[0].data), regulation.ROW))]
    if not len(compes) == len(entries) == regulation.UIDS == len(regs) - 1:
        raise ValueError("third-tier: the files don't have 164 UIDs")
    _, init_data = read_file(f, img, init_file)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "PLRRSRC_INITTEAMDATA.TBB")
        with open(path, "wb") as g:
            g.write(init_data)
        init = initteam.InitTeamData(path)
        _, result_data = read_file(f, img, result_file)
        path = os.path.join(tmp, "CLUBRESULT.TBB")
        with open(path, "wb") as g:
            g.write(result_data)
        result_buf, result_end, result_raw, results = clubresult.load(path)
    savectrl = bytearray(system.savectrl)

    # Your nation's versions become copies of the other nations'.
    pairs = {}
    for uid, (r, _) in rows.items():
        if r.kind in (1, 2) and 0 <= r.compe < TIER_DOMESTIC:
            pairs.setdefault(r.compe, {})[r.kind] = uid
    own_of = {d[2]: d[1] for d in pairs.values() if 1 in d and 2 in d}
    for other, own in own_of.items():
        compes[own] = compes[other]
        e = schedule.TeamEntry(entries[other])
        for i, rec in enumerate(e.records["now_rank"]):
            target = struct.unpack_from("<h", rec, 4)[0]
            if target in own_of:
                e.records["now_rank"][i] = rec[:4] + struct.pack("<h", own_of[target])
        e.header = bytes([own & 0xFF]) + e.header[1:]
        entries[own] = e.encode()
        mine, theirs = rows[own][0], rows[other][0]
        if rows[own][1] or rows[other][1]:
            raise ValueError("third-tier: UID %d or %d runs over the year end" % (own, other))
        mine.start, mine.end, mine.turns = theirs.start, theirs.end, list(theirs.turns)
        regs[own] = regulation.Regulation(own, regs[other].encode())
        for name, _ in regulation.SLOTS:
            if regs[own][name + "_uid"] in own_of:
                regs[own][name + "_uid"] = own_of[regs[own][name + "_uid"]]
        savectrl[own] = savectrl[other]

    # The lower cups take their tier's clubs, in slots after the others.
    for k, cup in enumerate(TIER_CUP_COMPE):
        t = 50 + k
        for kind, add in ((2, TIER_CLUBS), (1, TIER_OWN_CLUBS)):
            uid = pairs[cup][kind]
            c = schedule.Competition(compes[uid])
            e = schedule.TeamEntry(entries[uid])
            n = c.entrants
            if (c.type != 1 or schedule.knockout_shape(c) != (1, 1, "final", False)
                    or e.slots != n or regs[uid]["clubs"] != n):
                raise ValueError("third-tier: UID %d isn't a %d-club cup of single games"
                                 % (uid, n))
            e.records["last_rank"][e.counts["last_rank"]:e.counts["last_rank"]] = [
                _entry_record(n + i, i + 1, t) for i in range(add)]
            e.counts["last_rank"] += add
            # The seeded bracket's slots run left to right across it, as the
            # bracket screen draws them, so each seed (the cup's own clubs,
            # then the tier's, in record order) moves to its slot there.
            # RandamSort (0x20a9e0) swaps the clubs of shuffled records
            # whatever their slots, so the cup's own clubs still mix.
            slot_of = schedule.knockout_seed_slots(n + add)
            for kind in e.KINDS:
                e.records[kind] = [bytes([slot_of[r[0]]]) + r[1:] if r[0] < n + add else r
                                   for r in e.records[kind]]
            e.header = bytes([uid & 0xFF]) + e.header[1:]
            entries[uid] = e.encode()
            days = schedule.set_knockout(c, n + add, layout="seeded")
            h = bytearray(c.header)
            struct.pack_into("<H", h, 0, uid)
            c.header = bytes(h)
            compes[uid] = c.encode()
            row = rows[uid][0]
            row.turns = list(TIER_CUP_TURNS[days])
            if row.start > row.turns[0]:
                raise ValueError("third-tier: UID %d starts on turn %d" % (uid, row.start))
            regs[uid]["clubs"] = n + add
            results[uid]["clubs"] = n + add

    compes.append(compes[-1])                       # entry 164: never loaded
    entries.append(entries[-1])
    tier_compes, tier_entries, tier_years, tier_regs = [], [], [], []
    for k, second in enumerate(TIER_UID_SECOND):
        d, t = TIER_SECOND_COMPE[k], 50 + k
        seeded = [c for c in init.past[d] if c]
        size = len(seeded)
        if regs[second]["clubs"] != size:
            raise ValueError("third-tier: UID %d has %d clubs, its record %d"
                             % (second, regs[second]["clubs"], size))
        tutorial = schedule.TeamEntry(entries[142 + k])
        real = [struct.unpack_from("<H", r, 4)[0] for r in tutorial.records["plteamid"]]
        real = [c for c in real if c != 1]
        if len(real) != TIER_CLUBS or any(init.past[t]):
            raise ValueError("third-tier: competition %d's clubs or record aren't as expected" % t)
        # Seeds: d's last place a tier club, t's rank 1 d's last club.
        init.past[d][size - 1] = real[0]
        init.past[t][:TIER_CLUBS] = [seeded[-1]] + real[1:]
        # The second divisions: the last place goes, the tier's winner comes.
        for uid in (second, own_of[second]):
            e = schedule.TeamEntry(entries[uid])
            last = [i for i, r in enumerate(e.records["last_rank"][:e.counts["last_rank"]])
                    if r[1] == size and struct.unpack_from("<h", r, 4)[0] == d]
            if len(last) != 1:
                raise ValueError("third-tier: UID %d doesn't take rank %d of competition %d"
                                 % (uid, size, d))
            i = last[0]
            e.records["last_rank"][i] = _entry_record(e.records["last_rank"][i][0], 1, t)
            e.header = bytes([uid & 0xFF]) + e.header[1:]
            entries[uid] = e.encode()
            if regs[uid]["down1_compe"] != t:
                raise ValueError("third-tier: UID %d sends its clubs to %d, not %d"
                                 % (uid, regs[uid]["down1_compe"], t))
            regs[uid]["down1_count"] = 1
        for uid, clubs in ((TIER_UID_FIRST + k, TIER_CLUBS), (TIER_UID_OWN + k, TIER_OWN_CLUBS)):
            c = schedule.Competition(compes[second])
            days = schedule.set_league(c, clubs)
            h = bytearray(c.header)
            struct.pack_into("<HH", h, 0, uid, t)
            c.header = bytes(h)
            tier_compes.append((uid, c.encode()))
            e = schedule.TeamEntry(entries[142 + k])
            e.records = {kind: [] for kind in schedule.TeamEntry.KINDS}
            e.records["last_rank"] = ([_entry_record(i, i + 2, t) for i in range(clubs - 1)]
                                      + [_entry_record(clubs - 1, size, d)])
            e.counts = {kind: 0 for kind in schedule.TeamEntry.KINDS}
            e.counts["last_rank"] = clubs
            e.header = bytes([uid & 0xFF]) + e.header[1:]
            tier_entries.append((uid, e.encode()))
            year = schedule.YearRow(rows[second][0].raw)
            # +7 is 1: calcCompetetionFinish keeps only such a competition's
            # result (0x205f88); with 0 the tiers' records stayed as seeded
            # and a relegated club came back as the winner (seen in PCSX2).
            year.uid, year.compe, year.cycle, year.flag = uid, t, 0xFF, 1
            year.kind = 2 if clubs == TIER_CLUBS else 1
            year.turns = _tier_turns(rows[second][0].turns, days)
            year.start, year.end = year.turns[0], year.turns[-1]
            tier_years.append((uid, year))
            r = regulation.Regulation(uid, regs[second].encode())
            r["clubs"] = clubs
            for name, _ in regulation.SLOTS:
                r[name + "_count"], r[name + "_compe"], r[name + "_uid"] = 0, -1, -1
            r["up1_count"], r["up1_compe"] = 1, d
            tier_regs.append((uid, r))
    for items, out in ((tier_compes, compes), (tier_entries, entries), (tier_regs, regs)):
        out.extend(b for _, b in sorted(items, key=lambda x: x[0]))
    system.year.extend(y for _, y in sorted(tier_years, key=lambda x: x[0]))

    sys_blobs = [b for _, b in system.encode()]
    end, t = tbb.parse(sys_blobs[4])
    trailer = tbb.trailer(sys_blobs[4], t)
    t[0].data = bytes(savectrl) + bytes(TIER_UID_END - len(savectrl))
    sys_blobs[4] = tbb.build(t, end, trailer)
    rtables[0].data = b"".join(r.encode() for r in regs)
    count = len(compes)
    return [(sys_file, pac.build_binpac(sys_data[:head.header_size], sys_blobs)),
            (compe_file, pac.build_binpac(pac.grow_binpac_header(
                compe_data[:chead.header_size], count), compes)),
            (entry_file, pac.build_binpac(pac.grow_binpac_header(
                entry_data[:ehead.header_size], count), entries)),
            (reg_file, tbb.build(rtables, rend, tbb.trailer(reg_data, rtables))),
            (init_file, init.encode()),
            (result_file, clubresult.encode_file(result_buf, result_end, result_raw, results))]


# third-tier, the text: the messages that state the rules the tier changes,
# in the five European languages (DOC/LMASTER_MOD.md#the-text). Your second
# division has its real size, two clubs fewer than retail's own version;
# its last club goes down to the tier; and finishing last ends the game
# after one season. Each nation's messages, England to the Netherlands:
# the advisor's intro to the division (487:1100-1105, the sizes the retail
# texts give in that order), Game Over conditions (487:1200-1205; the
# Italian ones name their nations, which shows 1204 is Spain and 1205 the
# Netherlands, where the other languages repeat Italy and Spain), the
# league rules screen (30001, by its promotion rules) and the season-start
# news (832, by the competition in the news record's date rule,
# EVSDATABIN_NEWS). With them the game over screen's conditions (30003:1),
# the advisor's warning (35680:0) and the game over message (487:902), and
# retail slips in the same messages: the Spanish intro's 216 clubs, a stray
# German word, an Italian 41 matches, the Spanish tier name "Cuarta"
# (fourth) and the Spanish point 3 cut off at "es menor". Edits are short
# replacements and our own sentences, so the retail text stays on the disc.
TT_LANGS = (1, 2, 3, 4, 5)                         # English, French, German, Italian, Spanish
TT_NATIONS = ("eng", "fra", "ger", "ita", "spa", "ned")
TT_SIZES = (26, 22, 20, 24, 24, 22)                 # retail own version; the tier's is 2 fewer
TT_RULES = (101, 107, 112, 117, 123, 128)           # 30001
TT_NEWS = (433, 436, 442, 438, 440, 445)            # 832, competitions 1, 7, 12, 17, 23, 28
TT_TIER = (                                          # MES 11:1142-1147, each language
    ("English League 1", "Ligue 1 anglaise", "Englische 1. Liga", "Prima divisione inglese",
     "Liga Inglesa 1"),
    ("French League Division 3", "Division 3 française", "Französische 3. Liga",
     "Terza divisione francese", "Liga Francesa 3ª División"),
    ("3rd German League", "Troisième division allemande", "Dritte Deutsche Liga",
     "Terza divisione tedesca", "Tercera Liga Alemana"),
    ("Italian League C", "Série C italienne", "Italienische Serie C", "Campionato italiano C",
     "Serie C Italia"),
    ("Spanish League Division 3", "Division 3 espagnole", "3. Spanische Liga",
     "Terza divisione spagnola", "Liga Española 3ª División"),
    ("3rd Dutch League", "Troisième division hollandaise", "Dritte Holländische Liga",
     "Terza divisione olandese", "Tercera Liga Holandesa"),
)
TT_COUNT = {1: ("teams", "clubs"), 2: ("équipes", "clubs"), 3: ("Teams", "Vereine"),
            4: ("squadre",), 5: ("equipos", "clubes")}
TT_MATCHES = {1: "matches", 2: "matches", 3: "Spiele", 4: "partite", 5: "encuentros"}
TT_BOTTOM = {1: "\nIf we finish bottom, it's game over.",
             2: "\nSi nous finissons derniers, la partie est finie.",
             3: "\nWenn wir Letzter werden, ist das Spiel vorbei.",
             4: "\nSe arriviamo ultimi, è la fine del gioco.",
             5: "\nSi terminamos últimos, será el fin del juego."}
# Game Over conditions, point 2: each nation's lines, in each language.
TT_POINT2 = (
    ("{lf}2. Finishing last (24th) in the Champions \n{lf}   Division at the end of a season. \n",
     "{lf}2. Finir dernier (24e) en division  \n{lf}   des champions en fin de saison.  \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Meisterliga Letzter (24.) geworden. \n",
     "{lf}2. ultimo posto (24a posizione) in \n{lf}   Divisione Campioni a fine stagione. \n",
     "{lf}2. Acabando último (puesto 24º) \n{lf}   en el Campeonato en una temporada. \n"),
    ("{lf}2. Finishing last (20th) in French League \n{lf}   Division 2 at the end of a season. \n",
     "{lf}2. Finir dernier (20e) en  \n{lf}   2ème div. en fin de saison.  \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Französischen Liga 2 Letzter (20.) \n"
     "{lf}   geworden. \n",
     "{lf}2. Ultimo posto (20a posizione) nella \n{lf}   seconda Divisione del campionato francese \n"
     "{lf}   a fine stagione. \n",
     "{lf}2. Acabando último (puesto 20º) \n{lf}   en la Liga Francesa en una temporada. \n"),
    ("{lf}2. Finishing last (18th) in the 2nd German \n{lf}   League at the end of a season. \n",
     "{lf}2. Finir dernier (18e) en 2è  \n{lf}   div. allemande en fin de saison.  \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Zweiten Deutschen Liga Letzter (18.) \n"
     "{lf}   geworden. \n",
     "{lf}2. Ultimo posto (18a posizione) nella \n{lf}   seconda Divisione del campionato tedesco \n"
     "{lf}   a fine stagione.  \n",
     "{lf}2. Acabando último (puesto 18º) \n{lf}   en la 2ª Liga Alemana en una temporada. \n"),
    ("{lf}2. Finishing last (22nd) in Italian \n{lf}   League B at the end of a season. \n",
     "{lf}2. Finir dernier (22e) en div. \n{lf}   B italienne en fin de saison.  \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Italienischen Liga B Letzter (22.) \n"
     "{lf}   geworden. \n",
     "{lf}2. Ultimo posto (22a posizione) nel  \n{lf}   campionato italiano B a fine stagione. \n",
     "{lf}2. Acabando último (puesto 22º) \n{lf}   en la Liga Italiana B en una temporada. \n"),
    ("{lf}2. Finishing last (22nd) in Spanish League \n{lf}   Division 2 at the end of a season. \n",
     "{lf}2. Finir dernier (22e) dans  \n{lf}   la div.2 esp. en fin de saison. \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Spanischen Liga 2 Letzter (22.) \n"
     "{lf}   geworden. \n",
     "{lf}2. Ultimo posto (22a posizione) nella \n{lf}    seconda Divisione del campionato spagnolo \n"
     "{lf}    a fine stagione. \n",
     "{lf}2. Acabando último (puesto 22º) \n{lf}   en la Liga Española en una temporada. \n"),
    ("{lf}2. Finishing last (20th) in the 2nd Dutch \n{lf}   League at the end of a season. \n",
     "{lf}2. Finir dernier (20e) dans la deuxième \n{lf}   division hollandaise en fin de saison. \n",
     "{lf}2. Der Verein ist am Saisonende in der \n{lf}   Zweiten Holländischen Liga Letzter (20.) \n"
     "{lf}   geworden. \n",
     "{lf}2. Ultimo posto (20a posizione) nella \n{lf}   seconda Divisione del campionato olandese \n"
     "{lf}   a fine stagione. \n",
     "{lf}2. Acabando último (puesto 20º) \n{lf}   en la 2ª Liga Holandesa en una temporada. \n"),
)
TT_SCREEN = {    # 30003:1, point 2
    1: "{lf} 2. Club team finishes last in \n{lf}    {var:1:2031} at the end \n{lf}    of a season. \n",
    2: "{lf} 2. {var:1:2031} : l'équipe du club \n{lf}    finit dernière en fin de saison. \n",
    3: "{lf} 2. Die Mannschaft ist am Saisonende \n{lf}    Letzter in der Rangliste \n"
       "{lf}    {var:1:2031}. \n",
    4: "{lf} 2. La squadra è arrivata ultima nella \n{lf}    classifica {var:1:2031} \n"
       "{lf}    a fine stagione. \n",
    5: "{lf} 2. {var:1:2031}: club en el último \n{lf}    puesto de la clasificación \n"
       "{lf}    al final de la temporada. \n"}
TT_WARNING = {   # 35680:0, from the sentence after "Careful, {name}!"
    1: ("Looking at", "Looking at our points total, we could well finish bottom of {var:1:2031}. "
        "If we finish last this season, it'll be game over."),
    2: ("Selon notre", "Selon notre total, nous pourrions bien finir derniers du groupe : "
        "{var:1:2031}. Si nous finissons derniers cette saison, tout sera terminé."),
    3: ("Bei unserer", "Bei unserer Punkteanzahl landen wir in Gruppe {var:1:2031} eventuell "
        "auf dem letzten Platz. Wenn wir diese Saison Letzter werden, ist das Spiel vorbei."),
    4: ("Di questo", "Di questo passo potremmo arrivare ultimi nel gruppo {var:1:2031}. "
        "Se arriviamo ultimi in questa stagione, siamo finiti."),
    5: ("Viendo nuestro", "Viendo nuestro total de puntos, bien podríamos acabar últimos en el "
        "grupo {var:1:2031}. Será el fin del juego si terminamos últimos esta temporada.")}
TT_OVER = {      # 487:902, its first sentence
    1: ("You've achieved nothing for the past two seasons.", "We finished bottom of the league."),
    2: ("Vous n'avez rien obtenu lors des deux dernières saisons.",
        "Nous avons fini derniers du championnat."),
    3: ("Während der letzten zwei Saisons haben Sie nichts erreicht.",
        "Wir sind Tabellenletzter geworden."),
    4: ("Non hai conquistato nulla nelle ultime due stagioni.",
        "Siamo arrivati ultimi in campionato."),
    5: ("No has logrado nada en las dos últimas temporadas.",
        "Hemos terminado últimos de la liga.")}
TT_RELEGATION = {
    1: "\n\n{color:4}Relegation{/color}\nThe club placed last is relegated to the %s.",
    2: "\n \n {color:4}Relégation{/color}\n Le club classé dernier est relégué en %s.",
    3: "\n \n {color:4}Abstieg{/color}\n Der Verein auf dem letzten Platz steigt in die %s ab.",
    4: "\n \n {color:4}Retrocessioni{/color}\n Il club classificato all'ultimo posto retrocede "
       "nel gruppo %s.",
    5: "\n \n {color:4}Descenso{/color}\n El club en el último puesto desciende a la %s."}
TT_DROP = {      # the news, at the end: the next sentence often refers back to promotion
    1: " The bottom club will be relegated to the %s.", 2: " Le dernier sera relégué en %s.",
    3: " Der Letzte steigt in die %s ab.", 4: " L'ultima classificata retrocederà nel gruppo %s.",
    5: " El último clasificado descenderá a la %s."}


# The tiers' Match description (30001:150-155): the page shows 30001:(100 +
# its competition) (SIMPRG.REL 0x149f90), and the tiers are competitions
# 50-55, which retail has no text for. Each is built from its second
# division's rules (30001:TT_RULES, the same language): the regulations
# section as it is (a tier copies its second division's regulation row),
# a structure line and a promotion section of our own. The club count is
# written out: the second divisions' {var:30001:70} reads REGULATION.TBB
# row (the page's value), a UID, with a competition (0x96098), which for
# 50-55 is another competition's row.
TT_TIER_RULES = 150
TT_SECOND_VAR = (3156, 4044, 4048, 4012, 4054, 3154)    # {var:1:N}: each second division's name (30001:100 ...)
TT_TIER_LEAGUE = {
    0: "%sチームリーグ（自国のリーグは%sチーム）",
    1: "%s team league (%s teams in your nation)", 2: "Ligue de %s équipes (%s dans votre pays)",
    3: "Liga mit %s Mannschaften (%s in Ihrem Land)", 4: "Campionato a %s squadre (%s nella tua nazione)",
    5: "Liga de %s equipos (%s en tu país)"}
TT_TIER_UP = {
    0: ("１位のクラブは%sに昇格", "%sの最下位のクラブが降格"),
    1: ("The club placed 1st will be promoted to the %s.",
        "The club placed last in the %s comes down in its place."),
    2: ("Le club classé 1er sera promu en %s.", "Le dernier de %s descend à sa place."),
    3: ("Der erstplatzierte Verein steigt auf in %s.", "Der Letzte von %s steigt dafür ab."),
    4: ("La squadra prima classificata è promossa nel gruppo %s.",
        "L'ultima classificata del gruppo %s retrocede al suo posto."),
    5: ("El club que acaba 1º asciende a la %s.", "El último de la %s desciende en su lugar.")}


def tier_rules_text(second, k, lang):
    """The tier k's Match description in `lang`, from its second division's
    rules text `second` (retail or with third-tier's Relegation added)."""
    parts = second.split("{color:4}")
    if len(parts) < 4:
        raise ValueError("30001:%d language %d: not structure, regulations, promotion"
                         % (TT_RULES[k], lang))
    num =(lambda n: "".join(chr(0xFF10 + int(c)) for c in str(n))) if lang == 0 else str
    name = "{var:1:%d}" % TT_SECOND_VAR[k]
    struct_head, struct_body = parts[1].split("{/color}", 1)
    lead = re.match(r"\n(?:\{lf\}| )?", struct_body).group()
    rest = struct_body[len(lead):]
    structure = (struct_head + "{/color}" + lead
                 + TT_TIER_LEAGUE[lang] % (num(TIER_CLUBS), num(TIER_OWN_CLUBS))
                 + rest[rest.find("\n"):])
    up_head, up_body = parts[3].split("{/color}", 1)
    lead = re.match(r"\n(?:\{lf\}| )?", up_body).group()
    promotion = (up_head + "{/color}"
                 + "".join(lead + line % name for line in TT_TIER_UP[lang]))
    return "{color:4}".join([parts[0], structure, parts[2], promotion])


def tier_text_edits():
    """[(category, id, language, edit)]: ("sub", old, new) replaces text
    found once, ("count", old, new) a club count before its word, ("block",
    start, end, new) the text from start up to end (None: the message's
    end), ("add", new) appends. The slips come before the edits they
    precede."""
    edits = [(487, 1100, 5, ("sub", "216 equipos", "26 equipos")),
             (487, 1103, 3, ("sub", "-Aufsteiger. Vereine Die", "-Aufsteiger. Die")),
             (487, 1105, 4, ("sub", "41 partite", "42 partite")),
             (11, 1147, 5, ("sub", "Cuarta Liga Holandesa", "Tercera Liga Holandesa")),
             (30003, 1, 5, ("block", "{lf}    es menor", None, "{lf}    es menor que 8. \n"))]
    for k, nation in enumerate(TT_NATIONS):
        old = TT_SIZES[k]
        for n, lang in enumerate(TT_LANGS):
            count = (("sub", "Son 22 los clubes", "Son 20 los clubes") if (nation, lang) == ("fra", 5)
                     else ("count", old, old - 2))
            edits += [(487, 1100 + k, lang, count),
                      (487, 1100 + k, lang, ("sub", "%d %s" % (2 * old - 2, TT_MATCHES[lang]),
                                             "%d %s" % (2 * old - 6, TT_MATCHES[lang]))),
                      (487, 1100 + k, lang, ("add", TT_BOTTOM[lang])),
                      (487, 1200 + k, lang, ("block", "{lf}2.", "{lf}3.", TT_POINT2[k][n])),
                      (30001, TT_RULES[k], lang, ("add", TT_RELEGATION[lang] % TT_TIER[k][n])),
                      (832, TT_NEWS[k], lang, ("add", TT_DROP[lang] % TT_TIER[k][n]))]
    for lang in TT_LANGS:
        edits += [(30003, 1, lang, ("block", "{lf} 2.", "{lf} 3.", TT_SCREEN[lang])),
                  (35680, 0, lang, ("block", TT_WARNING[lang][0], None, TT_WARNING[lang][1])),
                  (487, 902, lang, ("sub",) + TT_OVER[lang])]
    return edits


# third-tier, the text on the Japanese disc: the same messages in slot 0, in Japanese. Claude's draft
# (Nexxus's choice, 2026-11-19 and 2026-11-21), written from the Japanese retail wording of each message
# and in the game's style (full-width kana and kanji for sentences, half-width kana for division names), and
# UNCHECKED: nobody on the project reads Japanese, so the grammar, the tone and the fit with the
# neighbouring retail text are unchecked, and it ships as it is until someone reports a mistake
# (Nexxus's choice, 2026-12-03; TESTING.md, "The third tier's rules text in Japanese"). The
# division names in point 2 are the ones that message's retail text uses (487:1201 and 1204 spell the
# middle dot as a full-width one, the tier names in 11:1142-1147 as a half-width one); the tier's name in
# the sentences is 11:1142-1147's without ` ﾌﾟﾚｲｵﾌ`.
TT_JP_BOTTOM = "\n{lf}最下位になるとゲームオーバーです。"              # 487:1100-1105, a last line
TT_JP_DIVISION = ("ﾁｬﾝﾋﾟｵﾝｽﾞﾃﾞｨﾋﾞｼﾞｮﾝ", "ﾌﾗﾝｽﾘｰｸﾞ・ﾃﾞｨﾋﾞｼﾞｮﾝ2", "ﾄﾞｲﾂ2部ﾘｰｸﾞ", "ｲﾀﾘｱﾘｰｸﾞB",
                  "ｽﾍﾟｲﾝﾘｰｸﾞ・ﾃﾞｨﾋﾞｼﾞｮﾝ2", "ｵﾗﾝﾀﾞ2部ﾘｰｸﾞ")      # 487:1200-1205, as the retail point 2 has them
TT_JP_POINT2 = "{lf}\u3000２.\u3000シーズン終了時に%sで最下位{lf}\u3000\u3000\u3000 （%d位）の場合。"
TT_JP_RELEGATION = "\n{lf}\n{lf}{color:4}降格条件{/color}\n{lf}最下位のクラブは%sに降格"     # 30001, after the promotion
TT_JP_DROP = "最下位のクラブは%sに降格となる。"                                # 832, at the end
TT_JP_SCREEN = "{lf}\u3000２.\u3000シーズン終了時に{var:1:2031}で最下位{lf}\u3000\u3000\u3000 の場合。"   # 30003:1
TT_JP_WARNING = ("勝ち点から見て", "勝ち点から見て{var:1:2031}で最下位に\n{lf}なってしまう危険性がございます。今季\n"
                 "{lf}最下位だとゲームオーバーとなるのでご注意ください。")                       # 35680:0
TT_JP_OVER = ("2年連続で成績がふるいませませんでした…", "今季は最下位に終わってしまいました…")      # 487:902


def tier_text_edits_jp(tiers):
    """[(category, id, 0, edit)] for the Japanese slot 0, as tier_text_edits has them for the other
    languages; `tiers` are the six tiers' names (11:1142-1147 without the playoff word)."""
    edits = []
    for k in range(len(TT_NATIONS)):
        old = TT_SIZES[k]
        edits += [(487, 1100 + k, 0, ("sub", "全%dチーム" % old, "全%dチーム" % (old - 2))),
                  (487, 1100 + k, 0, ("sub", "年間%d試合" % (2 * old - 2), "年間%d試合" % (2 * old - 6))),
                  (487, 1100 + k, 0, ("add", TT_JP_BOTTOM)),
                  (487, 1200 + k, 0, ("block", "{lf}\u3000２.", "{lf}\u3000３.",
                                      TT_JP_POINT2 % (TT_JP_DIVISION[k], old - 2))),
                  (30001, TT_RULES[k], 0, ("add", TT_JP_RELEGATION % tiers[k])),
                  (832, TT_NEWS[k], 0, ("add", TT_JP_DROP % tiers[k]))]
    return edits + [(30003, 1, 0, ("block", "{lf}\u3000２.", "{lf}\u3000３.", TT_JP_SCREEN)),
                    (35680, 0, 0, ("block", TT_JP_WARNING[0], None, TT_JP_WARNING[1])),
                    (487, 902, 0, ("sub",) + TT_JP_OVER)]


def tier_text_edit(text, lang, edit):
    """`text` with one edit applied; unchanged when it is applied already
    (a MES.PAC target that has it). ValueError when it doesn't fit."""
    kind = edit[0]
    if kind in ("sub", "count"):
        olds = ([edit[1]] if kind == "sub" else
                ["%d %s" % (edit[1], w) for w in TT_COUNT[lang]])
        news = ([edit[2]] if kind == "sub" else
                ["%d %s" % (edit[2], w) for w in TT_COUNT[lang]])
        hits = [(o, n) for o, n in zip(olds, news) if text.count(o) == 1]
        if len(hits) == 1:
            return text.replace(*hits[0])
        if any(text.count(n) == 1 for n in news):
            return text
        raise ValueError("%r: not found once" % olds[0])
    if kind == "block":
        _, start, end, new = edit
        if new in text:
            return text
        i = text.find(start)
        j = len(text) if end is None else text.find(end, i + 1)
        if i < 0 or j < 0:
            raise ValueError("%r .. %r: not found" % (start, end))
        lines = text[i:j].split("\n")
        # Keep a blank {lf} line that ends the region: the spacing between points.
        tail = lines[-2] + "\n" if end and len(lines) > 2 and lines[-2].strip() == "{lf}" else ""
        return text[:i] + new + tail + text[j:]
    if kind == "add":
        return text if text.endswith(edit[1]) else text.rstrip(" \n") + edit[1]
    raise ValueError(kind)


def target_tier_text(file, data):
    """A MES.PAC (the disc's, or a target's) with the third tier's text. The
    edited files stay in their slots (mbb.MesPack); the 30001 files, with
    the tiers' Match descriptions added, take more sectors and move the
    later entries."""
    import mbb
    import tempfile
    if norm(file) != norm(MES_FILE):
        return data
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    import realnames
    jp = realnames.is_japanese(pack)
    # An image patched before already has the text (its edits build on one
    # another, so they can't be found a second time): the English intro's
    # added last line tells (the Japanese slot 0's, on the Japanese release).
    # The tiers' Match descriptions are added apart, so an image with the
    # older text gets them too.
    langs = (0,) if jp else TT_LANGS
    if jp:
        tiers = [pack.text(11, 0, 1142 + k).replace(" ﾌﾟﾚｲｵﾌ", "") for k in range(len(TT_NATIONS))]
        edits = ([] if pack.text(487, 0, 1100).endswith(TT_JP_BOTTOM)
                 else tier_text_edits_jp(tiers))
    else:
        edits = [] if pack.text(487, 1, 1100).endswith(TT_BOTTOM[1]) else tier_text_edits()
    errors = []
    for cat, rid, lang, edit in edits:
        try:
            pack.set(cat, lang, rid, 0, tier_text_edit(pack.text(cat, lang, rid), lang, edit))
        except ValueError as e:
            errors.append("%d:%d language %d: %s" % (cat, rid, lang, e))
    for k in range(len(TT_NATIONS)):
        for lang in langs:
            try:
                pack.add(30001, lang, TT_TIER_RULES + k,
                         tier_rules_text(pack.text(30001, lang, TT_RULES[k]), k, lang))
            except ValueError as e:
                errors.append("30001:%d language %d: %s" % (TT_TIER_RULES + k, lang, e))
    if not pack.changed:
        return data
    # The tiers' Match descriptions don't fit the 30001 files' slots (about
    # 2 KB of text in each language, 0.4-1.3 KB free), so those files take
    # more sectors and the later entries move: MES.PAC goes as a whole file,
    # which the build moves if it needs to and whose index in the executable
    # (EXE_INDEXED) it rewrites.
    out, _, _, build_errors = pack.build()
    if errors or build_errors:
        raise ValueError("third-tier text: " + "; ".join(errors + build_errors))
    return out


# retail-text: messages the retail game gets wrong, for LMASTER lite
# (DOC/LMASTER_MOD.md#retail-text-fixes). Point 2 of the Game Over conditions for
# Spain (487:1204) and the Netherlands (1205) names the wrong league in
# some languages, as the Italian texts show (Spain's 23rd, the
# Netherlands' 21st); the Spanish intro (487:1100) says 216 clubs for 26;
# and team 435's name is "AL-Hyde" for "Al-Hyde" (Nexxus's report; categories
# 3, 4 and 100003). Category 487 has no PRELOAD copy and may grow inside
# its slot; the name keeps its size, so its STATIONMES copies take the
# same bytes. The third tier rewrites point 2 again, and its "216 equipos"
# edit finds the fix in place.
RETAIL_POINT2 = {
    (1204, 1): "{lf}2. Placed lower than 23rd in Spanish League \n"
               "{lf}   Division 2 for two consecutive years. \n",
    (1204, 3): "{lf}2. Der Verein ist in zwei aufeinander \n{lf}   folgenden Jahren in der "
               "Spanischen Liga 2 \n{lf}   23. oder schlechter geworden. \n",
    (1205, 1): "{lf}2. Placed lower than 21st in the 2nd Dutch \n"
               "{lf}   League for two consecutive years. \n",
    (1205, 2): "{lf}2. Ils se classent en-dessous de la 21ème place \n{lf}   dans la deuxième "
               "division hollandaise pour 2  \n{lf}   années consécutives. \n",
    (1205, 3): "{lf}2. Der Verein ist in zwei aufeinander \n{lf}   folgenden Jahren in der "
               "Zweiten Holländischen \n{lf}   Liga 21. oder schlechter geworden. \n",
    (1205, 5): "{lf}2. Estando por debajo del puesto 21º \n"
               "{lf}   en la 2ª Liga Holandesa 2 años consec. \n",
}
RETAIL_NAMES = ((435, "AL-Hyde", "Al-Hyde"),)      # (team, retail, fixed)
# The youth academy's second comment on a candidate (700:8657-8663) rates his
# star quality (the Japanese スター性), not his potential; the European texts say
# "potential", so it can contradict the summary line (700:8500-8507). Only
# 8659 kept the meaning (English, Spanish; French and Italian left it in
# English, German repeats 8657). Each language: the retail texts, then the
# fixed ones, for messages 8657-8663. The fixed ones together are no longer
# than the retail ones: the file keeps its size, the slack goes after the
# last message as spaces, so the PRELOAD copies take the same bytes.
CHARISMA_IDS = range(8657, 8664)
CHARISMA = {
    1: (("He seems to have almost no potential.", "He seems to have little potential.",
         "He seems to have some charisma.", "He seems to have average potential.",
         "He seems to have good potential.", "He seems to have great potential.",
         "He seems to have superb potential."),
        ("He seems to have almost no charisma.", "He seems to have little charisma.",
         "He seems to have some charisma.", "He seems to have average charisma.",
         "He seems to have good charisma.", "He seems to have great charisma.",
         "He seems to have superb charisma.")),
    2: (("Il semble n'avoir aucun potentiel.", "Il semble avoir peu de potentiel.",
         "He seems to have some charisma.", "Il semble avoir un potentiel moyen.",
         "Il semble avoir un bon potentiel.", "Il semble avoir un très bon potentiel.",
         "Il semble avoir un excellent potentiel."),
        ("Il semble n'avoir aucun charisme.", "Il semble avoir peu de charisme.",
         "Il semble avoir un certain charisme.", "Il semble avoir un charisme moyen.",
         "Il semble avoir un bon charisme.", "Il semble avoir un très bon charisme.",
         "Il semble avoir un excellent charisme.")),
    3: (("Er scheint über fast kein Potenzial zu verfügen.", "Er scheint über wenig Potenzial zu verfügen.",
         "Er scheint über fast kein Potenzial zu verfügen.",
         "Er scheint über durchschnittliches Potenzial zu verfügen.",
         "Er scheint über gutes Potenzial zu verfügen.", "Er scheint über großartiges Potenzial zu verfügen.",
         "Er scheint über hervorragendes Potenzial zu verfügen."),
        ("Er scheint über fast kein Charisma zu verfügen.", "Er scheint über wenig Charisma zu verfügen.",
         "Er scheint über etwas Charisma zu verfügen.",
         "Er scheint über durchschnittliches Charisma zu verfügen.",
         "Er scheint über gutes Charisma zu verfügen.", "Er scheint über großartiges Charisma zu verfügen.",
         "Er scheint über hervorragendes Charisma zu verfügen.")),
    4: (("Sembra non avere alcun potenziale.", "Sembra avere poco potenziale.",
         "He seems to have some charisma.", "Sembra avere un discreto potenziale.",
         "Sembra avere un buon potenziale.", "Sembra avere un ottimo potenziale.",
         "Sembra avere un eccellente potenziale."),
        ("Sembra non avere alcun carisma.", "Sembra avere poco carisma.",
         "Sembra avere un certo carisma.", "Sembra avere un discreto carisma.",
         "Sembra avere un buon carisma.", "Sembra avere un ottimo carisma.",
         "Sembra avere un eccellente carisma.")),
    5: (("Aparentemente no tiene casi potencial.", "Aparentemente tiene poco potencial.",
         "Aparentemente tiene algo de charisma.", "Aparentemente tiene un potencial normal.",
         "Aparentemente tiene buen potencial.", "Aparentemente tiene gran potencial.",
         "Aparentemente tiene un potencial soberbio."),
        ("Aparentemente casi no tiene carisma.", "Aparentemente tiene poco carisma.",
         "Aparentemente tiene algo de carisma.", "Aparentemente tiene un carisma normal.",
         "Aparentemente tiene buen carisma.", "Aparentemente tiene gran carisma.",
         "Aparentemente tiene un carisma soberbio.")),
}
CHARISMA_COPIES = {lang: ["PRELOAD/TACTICSLARGE%d.PAC" % lang, "PRELOAD/TACTICSMATCHLARGE%d.PAC" % lang]
                   for lang in TT_LANGS}
NAME_LISTS = ((3, 2000), (4, 3000), (100003, 2000))
STATIONMES = ["PRELOAD/STATIONMES%d.PAC" % n for n in TT_LANGS]
# Every PRELOAD pack that holds a copy of a file retail-text changes (patch_disc.py copies
# DAT MESSAGE/MES.PAC#<file>): the name lists 3 and 4, the translations in 9 and 11,
# team 435's name in 100003 (SIMLOCALMEM1-5) and the charisma comments' 700.
RETAIL_COPY_PACKS = STATIONMES + ["PRELOAD/SIMLOCALMEM%d.PAC" % n for n in TT_LANGS] \
    + sum(CHARISMA_COPIES.values(), [])
# The player editor's legends (DOC/PLAYER_EDITOR.md#the-legends): YRSTPRG.REL
# 0x1acd0 lower-cases the name typed and strcmps it with 2000:9000-9299, so
# a misspelt name can only be matched by typing the slip. The same strings
# in all five European languages (category 2000 has no PRELOAD copy).
# (id, retail, fixed). The real players' misspellings are corrected; the
# Captain Tsubasa rows (78-99) keep their names (Nexxus's choice,
# 2026-12-03: they may make way for the LMAST community) but lose their
# stray spaces, which nothing trims (Nexxus's choice, 2026-12-03).
LEGEND_FIXES = (
    (9113, "juurgen kohler", "jurgen kohler"),
    (9117, "mathias sammer", "matthias sammer"),
    (9064, "kenpes", "kempes"), (9164, "mario kenpes", "mario kempes"),
    (9264, "kenpes", "kempes"),
) + tuple((rid, old, old.strip()) for rid, old in (
    (9089, " bruce arper"), (9095, "patrick everet "), (9097, "johnny mason "),
    (9197, "johnny mason "), (9278, "oliver hutton "), (9279, "benji price "),
    (9280, "ed warner "), (9281, "alan crocker "), (9283, "ralph peterson "),
    (9284, "julian ross "), (9285, "clifford yuma "), (9286, "bob denver "),
    (9287, "philip callaghan "), (9289, "bruce harper "), (9290, "danny mallow "),
    (9291, "tom becker "), (9292, "james derrick "), (9293, "jason derrick "),
    (9295, "patrick everett "), (9297, "johnny mason "), (9298, "mark lenders ")))


TEXT_FIXES_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "text_fixes.csv")


def retail_translations():
    """[(category, id, language, text)] from SRC/text_fixes.csv: messages
    PAL left in English in one of French, German, Italian or Spanish
    (a blank cell leaves that language alone)."""
    import csv
    out = []
    with open(TEXT_FIXES_CSV, encoding="utf-8", newline="") as g:
        for row in csv.DictReader(g):
            for lang, col in ((2, "fr"), (3, "de"), (4, "it"), (5, "es")):
                if row[col]:
                    out.append((int(row["category"]), int(row["id"]), lang, row[col]))
    return out


def retail_text_edits():
    """[(category, id, language, edit)] in tier_text_edit's terms."""
    edits = [(487, rid, lang, ("block", "{lf}2.", "{lf}3.", text))
             for (rid, lang), text in RETAIL_POINT2.items()]
    edits.append((487, 1100, 5, ("sub", "216 equipos", "26 equipos")))
    for team, old, new in RETAIL_NAMES:
        for cat, base in NAME_LISTS:
            for lang in TT_LANGS:
                edits.append((cat, base + team, lang, ("name", old, new)))
    edits += [(2000, rid, lang, ("sub", old, new))
              for rid, old, new in LEGEND_FIXES for lang in TT_LANGS]
    return edits


def fix_retail_text(data):
    """MES.PAC bytes with the retail text fixed. Each fix finds its old
    text or its new (a MES.PAC fixed before) and is refused otherwise; a
    name the real names replaced (real-names, after it) is left."""
    import mbb
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    errors = []
    for cat, rid, lang, edit in retail_text_edits():
        text = pack.text(cat, lang, rid)
        if edit[0] == "name":
            if text == edit[1]:
                pack.set(cat, lang, rid, 0, edit[2])
            continue
        try:
            pack.set(cat, lang, rid, 0, tier_text_edit(text, lang, edit))
        except ValueError as e:
            errors.append("%d:%d language %d: %s" % (cat, rid, lang, e))
    for cat, rid, lang, new in retail_translations():
        try:
            text = pack.text(cat, lang, rid)
        except ValueError:
            text = None
        if text == new:
            continue
        english = pack.text(cat, 1, rid)
        if text is None or text == english:
            if not pack.add(cat, lang, rid, new):
                pack.set(cat, lang, rid, 0, new)
        else:
            errors.append("%d:%d language %d is not the retail text" % (cat, rid, lang))
    for lang, (old, new) in CHARISMA.items():
        texts = [pack.text(700, lang, rid) for rid in CHARISMA_IDS]
        if [t.rstrip() for t in texts] == list(new):
            continue                                    # fixed before
        if [t.rstrip() for t in texts] != list(old):
            errors.append("700 language %d: messages 8657-8663 are not the retail text" % lang)
            continue
        slack = sum(len(t) for t in texts) - sum(len(t) for t in new)
        if slack < 0:
            errors.append("700 language %d: the fixed text is %d longer" % (lang, -slack))
            continue
        for rid, text in zip(CHARISMA_IDS, new):
            pack.set(700, lang, rid, 0, text + (" " * slack if rid == CHARISMA_IDS[-1] else ""))
    out, _, _, build_errors = pack.build()
    if errors or build_errors:
        raise ValueError("retail-text: " + "; ".join(errors + build_errors))
    if pack.moved:
        raise ValueError("retail-text: a message file outgrows its slot in %s" % MES_FILE)
    return out


def target_retail_text(file, data):
    """A MES.PAC target with the retail text fixed in its own bytes."""
    return fix_retail_text(data) if norm(file) == norm(MES_FILE) else data


# owner-pronouns (LMASTER lite, the text-fixes group; Nexxus's choice, 2026-12-13;
# DOC/LMASTER_MOD.md#owner-pronouns): the game speaks of you, the club owner, as
# they/them. SRC/owner_text.csv lists every change, one row per (category, id,
# language, old text, new text): English he/his become they/their, "Mr." goes, and
# French, German, Italian and Spanish lose the pronouns, titles (Cher, Lieber, Herr,
# Chef, Signor, Caro, Estimado) and masculine forms that stand for you, reworded
# without them. Each row's old text is replaced in every copy of its message;
# a row whose old text is in none and whose new text is in none either is refused.
# The Japanese text calls you さん or 氏, which suit anyone; its language-0 rows
# turn the rival's くん into さん (563:1076-1080; Nexxus's choice, 2026-12-13) and
# apply to the Japanese release only, as the PAL release never shows language 0.
# A file with a PRELOAD copy keeps its size, so the copy takes the same bytes; a
# new line is no longer than the longest retail line of its file, so it fits the
# same boxes.
OWNER_TEXT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "owner_text.csv")
OWNER_COPIES = {500: "TALK_NORMAL", 501: "TALK_NORMAL", 502: "TALK_NORMAL", 503: "TALK_NORMAL",
                504: "TALK_NORMAL", 522: "TALK_CONTRACT", 541: "TALK_WITHDRAW", 563: "MAIL",
                832: "NEWS"}
OWNER_JP_LANGS = (0,)                               # the Japanese release's text
OWNER_PACKS = sorted({"PRELOAD/%s%d.PAC" % (base, lang)
                      for base in OWNER_COPIES.values() for lang in TT_LANGS}
                     | {"PRELOAD/MAIL0.PAC"})       # 563_0.mbb's copy, on both releases


def owner_text_rows():
    """[(category, id, language, old, new)] from SRC/owner_text.csv."""
    import csv
    with open(OWNER_TEXT_CSV, encoding="utf-8", newline="") as g:
        return [(int(row["category"]), int(row["id"]), int(row["language"]), row["old"], row["new"])
                for row in csv.DictReader(g)]


def owner_langs(japanese):
    """The owner_text.csv languages a release takes."""
    return OWNER_JP_LANGS if japanese else TT_LANGS


def fix_owner_text(data, japanese=False):
    """MES.PAC bytes with the owner's they/them text (owner_text.csv), the
    rows of the release's own languages. A row already applied (its new text
    in place, its old gone) is left; any other row that finds no old text is
    refused, as is a line longer than its file's longest retail line or a
    copied file that grows."""
    import mbb
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    errors, rows = [], {}
    for cat, rid, lang, old, new in owner_text_rows():
        if lang in owner_langs(japanese):
            rows.setdefault((cat, rid, lang), []).append((old, new))
    widest = {}
    for (cat, rid, lang), edits in sorted(rows.items()):
        if (cat, lang) not in widest:
            m = pack.files[(cat, lang)][4]
            widest[(cat, lang)] = max(len(line) for _, raw in m.records
                                      for line in mbb.decode(raw, lang).split("\n"))
        copies = sum(1 for r, _ in pack.files[(cat, lang)][4].records if r == rid)
        found = [False] * len(edits)
        for copy in range(copies):
            text = pack.text(cat, lang, rid, copy)
            for k, (old, new) in enumerate(edits):
                if old in text:
                    text, found[k] = text.replace(old, new), True
                elif new in text:
                    found[k] = True                     # applied before
            for line in text.split("\n"):
                if len(line) > widest[(cat, lang)]:
                    errors.append("%d:%d language %d: a line of %d characters, the file's "
                                  "longest is %d" % (cat, rid, lang, len(line), widest[(cat, lang)]))
            pack.set(cat, lang, rid, copy, text)
        for (old, _), hit in zip(edits, found):
            if not hit:
                errors.append("%d:%d language %d: %r is not in the message" % (cat, rid, lang, old))
    out, _, _, build_errors = pack.build()
    for cat, lang in sorted(pack.changed):
        if cat in OWNER_COPIES:
            need, size, _ = pack.room(cat, lang)
            if need > size:
                errors.append("%d_%d.mbb grows by %d bytes, but its %s copy must keep its size"
                              % (cat, lang, need - size, OWNER_COPIES[cat]))
    if errors or build_errors:
        raise ValueError("owner-pronouns: " + "; ".join(errors + build_errors))
    if pack.moved:
        raise ValueError("owner-pronouns: a message file outgrows its slot in %s" % MES_FILE)
    return out


def target_owner_text(file, data, japanese=False):
    """A MES.PAC target with the owner's they/them text in its own bytes."""
    return fix_owner_text(data, japanese) if norm(file) == norm(MES_FILE) else data


# credits (every LMASTER edition, the title-screen group; Nexxus's idea and choices,
# 2026-12-08; credits.py, DOC/LMASTER_MOD.md#credits): the credits roll after an ending
# (MES.PAC category 493) gains the repository's own credits after the retail ones, where
# the retail END was: CONTRIBUTORS.md's people and SPONSORS.md's Ko-fi supporters. Text
# only, in the roll's spare lines, so the file keeps its slot. The Japanese release's roll
# is its slot 0; PAL's languages 1-6.
def credits_langs(japanese):
    import credits
    return credits.JP_LANGS if japanese else credits.PAL_LANGS


def add_credits(data, japanese=False):
    """MES.PAC bytes with the repository's credits in the roll; ValueError on a problem."""
    import credits
    lines, problems = credits.read_lines()
    if problems:
        raise ValueError("credits: " + "; ".join(problems))
    out, moved = credits.rewrite(data, lines, credits_langs(japanese))
    if moved:
        raise ValueError("credits: a message file outgrows its slot in %s" % MES_FILE)
    return out


def target_credits(file, data):
    """A MES.PAC target with the credits in its own bytes (the target's release is read
    from its credits roll: the Japanese one ends before id 300)."""
    if norm(file) != norm(MES_FILE):
        return data
    return add_credits(data, japanese=mes_is_japanese(data))


def mes_is_japanese(data):
    """Whether a MES.PAC is the Japanese release's: its slot 1 roll holds placeholders, not
    the European credits (JAPANESE_RELEASE.md: slots 1-6 hold `test`)."""
    import credits
    import mbb
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    try:
        rows = credits.roll(pack, 1)
    except ValueError:
        return True
    return not any(t.strip() == credits.END for _, t in rows)


def plan_credits(f, img, adopted=()):
    """Jobs for --mod credits: MES.PAC's changed bytes (or a MES.PAC target, `adopted`,
    that has them)."""
    if norm(MES_FILE) in adopted:
        return [], ["note: credits: added the credits to the target's %s" % MES_FILE]
    path, data = read_file(f, img, MES_FILE)
    new = add_credits(data, japanese=img.port is not None)
    if new == data:
        return [], ["note: %s already has the credits" % MES_FILE]
    return diff_jobs(path, 0, data, new, "credits: LMAST Reverse's contributors and Ko-fi "
                                         "supporters in the credits roll"), []


# intro (every LMASTER edition, the title-screen group; Nexxus's idea and choices,
# 2026-12-08; intro.py, DOC/LMASTER_MOD.md#intro-screens): the four screens before the title
# (the FC_EURO_LOGO scenes' textures in the ACROBATA pack) redrawn in the style of LMAST
# Realism's: SEGA with "LMASTER Mod by" and the NDM logo, the Acknowledgement of Country and
# queer by design with their flags, the adidas lines with the LMASTER disclaimer, and FIFPro
# with the LMASTER credits. Same-size textures, so the pack keeps its layout (the executable
# holds a copy of its header, EXE_INDEXED). Drawn with the --font face and the NDM logo of
# the --logos folder; an edition without either leaves the switch out with a note.
def intro_logos():
    """The logos folder with the NDM logo intro.py draws, or None."""
    import intro
    folder = nexxus_logos or NEXXUS_LOGOS_SUGGESTED
    return folder if os.path.isfile(os.path.join(folder, intro.LOGO)) else None


def add_intro(data):
    """ACROBATA pack bytes with the LMASTER intro screens; ValueError on a problem."""
    import credits
    import intro
    font, logos = font_found(), intro_logos()
    if not font or not logos:
        raise ValueError("--mod intro needs --font <%s> and --logos <LMASTER-Mod's logos folder>"
                         % FONT_FACE_NAME)
    with open(credits.CONTRIBUTORS_FILE, encoding="utf-8") as g:
        contributors = g.read()
    new = intro.build(data, font, logos, contributors)
    if len(new) != len(data):
        raise ValueError("intro: %s changed length (%d, was %d)" % (ACROBATA_FILE, len(new), len(data)))
    return new


def target_intro(file, data):
    """An ACROBATA pack target (realism's, say) with the intro screens in its own bytes."""
    return add_intro(data) if norm(file) == norm(ACROBATA_FILE) else data


def plan_intro(f, img, adopted=()):
    """Jobs for --mod intro: the ACROBATA pack's changed bytes (or a pack target, `adopted`,
    that has them)."""
    if norm(ACROBATA_FILE) in adopted:
        return [], ["note: intro: drew the intro screens into the target's %s" % ACROBATA_FILE]
    path, data = read_file(f, img, ACROBATA_FILE)
    new = add_intro(data)
    return diff_jobs(path, 0, data, new, "intro: the LMASTER intro screens"), []


def plan_retail_text(f, img, adopted=()):
    """Jobs for --mod retail-text: MES.PAC's changed bytes, and the
    STATIONMES copies of the name lists it changes (or a MES.PAC target,
    `adopted`, that has them)."""
    if img.port is not None:
        return [], ["note: retail-text: the fixes are to PAL's text; the Japanese release "
                    "is left alone"]
    if norm(MES_FILE) in adopted:
        return [], ["note: retail-text: fixed the text in the target's %s" % MES_FILE]
    if retail_with_owner:
        return [], ["note: retail-text: its fixes go into MES.PAC with owner-pronouns' text, in one "
                    "repack (both change 487_2, 487_3 and 487_5.mbb)"]
    why = "retail-text: messages the retail game gets wrong"
    path, data = read_file(f, img, MES_FILE)
    new = fix_retail_text(data)
    if new == data:
        return [], ["note: %s already has the retail text fixes" % MES_FILE]
    return diff_jobs(path, 0, data, new, why) + retail_copy_jobs(f, img, data, new, why), []


def retail_copy_jobs(f, img, data, new, why):
    """Writes for the PRELOAD copies of the files retail-text changes between two
    MES.PACs, in RETAIL_COPY_PACKS: the copies of the files that keep their size
    as Jobs, those that grow (the translations in 9 and 11) as PackEntry, so
    the pack is rebuilt. A copy already holding the new bytes is left."""
    import pac
    out = []
    old_entries, new_entries = mes_entries(data), mes_entries(new)
    changed = {}
    for name, (o, size) in old_entries.items():
        n, nsize = new_entries[name]
        if data[o:o + size] != new[n:n + nsize]:
            changed[name] = (data[o:o + size], new[n:n + nsize])
    for pack in RETAIL_COPY_PACKS:
        e = img.entry(pack)
        h, blobs = pac.binpac_blobs(read_at(f, img, e.path, 0, e.size))
        for i, (off, size, name, _) in enumerate(h.entries):
            if name.lower() not in changed:
                continue
            old, fixed = changed[name.lower()]
            label = "%s#%s" % (pack, name.lower())
            if blobs[i] == fixed:
                continue
            if blobs[i] != old:
                raise ValueError("%s isn't a copy of %s#%s" % (label, MES_FILE, name.lower()))
            if len(fixed) == len(old):
                out += diff_jobs(e.path, off, old, fixed, why)
            else:
                out.append(PackEntry(pack, i, fixed, old, label, why))
    return out


# Both text-fixes switches on, with no MES.PAC target to chain them (lite):
# owner-pronouns' plan writes both, retail-text's fixes first, as their target
# hooks run (set by main). Each repacks the message files it changes, and they
# share 487_2, 487_3 and 487_5.mbb, so two plans from the retail MES.PAC would
# write different bytes there. No message is changed by both.
retail_with_owner = False


def plan_owner_text(f, img, adopted=()):
    """Jobs for --mod owner-pronouns: MES.PAC's changed bytes and the PRELOAD
    copies of the files it changes (or a MES.PAC target, `adopted`, that has them).
    With retail-text on too (retail_with_owner, PAL), retail-text's fixes and copies
    as well: the owner's text goes onto the fixed MES.PAC."""
    japanese = img.port is not None
    if norm(MES_FILE) in adopted:
        return [], ["note: owner-pronouns: wrote the owner's text into the target's %s" % MES_FILE]
    why = ("owner-pronouns: the rival calls you さん" if japanese
           else "owner-pronouns: the game speaks of you as they/them")
    both = retail_with_owner and not japanese
    if both:
        why = "retail-text + " + why
    path, data = read_file(f, img, MES_FILE)
    new = fix_owner_text(fix_retail_text(data) if both else data, japanese)
    if new == data:
        return [], ["note: %s already has the owner's they/them text" % MES_FILE]
    jobs = diff_jobs(path, 0, data, new, why)
    if both:
        jobs += retail_copy_jobs(f, img, data, new, why)
    old_entries, new_entries = mes_entries(data), mes_entries(new)
    for cat, base in sorted(OWNER_COPIES.items()):
        for lang in owner_langs(japanese):
            name = "%d_%d.mbb" % (cat, lang)
            (o, size), (n, nsize) = old_entries[name], new_entries[name]
            if data[o:o + size] != new[n:n + nsize]:
                jobs += pack_copy_jobs(f, img, "PRELOAD/%s%d.PAC" % (base, lang), name,
                                       "%s#%s" % (MES_FILE, name), data[o:o + size],
                                       new[n:n + nsize], why)
    return jobs, []


# nexxus-commentator (the nexxus-streams group, only in the lmaster-max-nexxus
# edition, max for Nexxus's own streams; Nexxus's idea, 2026-12-13): the English
# match commentator's credit, MES.PAC 900:307 language 1, reads Nexxus Drako instead
# of Alan Green. Only that message:
# the other languages' commentators and the ending's credits roll (493:386) stay.
# 900_1.mbb has a copy in PRELOAD/GAMEFILE1.PAC that keeps its size (the name's two
# extra letters fit the file's padding), so the copy takes the same bytes.
STREAM_NAME = (900, 307, 1, "Alan Green", "Nexxus Drako")
STREAM_NAME_COPY = "PRELOAD/GAMEFILE1.PAC"


def fix_stream_name(data):
    """MES.PAC bytes with the English commentator's credit as STREAM_NAME's new name;
    ValueError if the message holds neither name or the file changes size."""
    import mbb
    import tempfile
    cat, rid, lang, old, new = STREAM_NAME
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    text = pack.text(cat, lang, rid, 0)
    if new in text:
        return data
    if old not in text:
        raise ValueError("nexxus-commentator: %d:%d language %d holds %r, not %r" % (cat, rid, lang, text, old))
    pack.set(cat, lang, rid, 0, text.replace(old, new))
    need, size, _ = pack.room(cat, lang)
    if need != size:
        raise ValueError("nexxus-commentator: %d_%d.mbb would change size (%d bytes, was %d), but its "
                         "copy in %s must keep it" % (cat, lang, need, size, STREAM_NAME_COPY))
    out, _, _, errors = pack.build()
    if errors or pack.moved:
        raise ValueError("nexxus-commentator: " + "; ".join(errors or ["the file moved in %s" % MES_FILE]))
    return out


def target_stream_name(file, data):
    """A MES.PAC target with the stream commentator's name in its own bytes."""
    return fix_stream_name(data) if norm(file) == norm(MES_FILE) else data


def plan_stream_name(f, img, adopted=()):
    """Jobs for --mod nexxus-commentator: MES.PAC's changed bytes and the GAMEFILE1.PAC copy."""
    if img.port is not None:
        return [], ["note: nexxus-commentator: the English commentator is PAL's; the Japanese "
                    "release is left alone"]
    if norm(MES_FILE) in adopted:
        return [], ["note: nexxus-commentator: wrote the name into the target's %s" % MES_FILE]
    why = "nexxus-commentator: the English commentator credited as %s" % STREAM_NAME[4]
    path, data = read_file(f, img, MES_FILE)
    new = fix_stream_name(data)
    if new == data:
        return [], ["note: %s already credits %s" % (MES_FILE, STREAM_NAME[4])]
    jobs = diff_jobs(path, 0, data, new, why)
    name = "%d_%d.mbb" % (STREAM_NAME[0], STREAM_NAME[2])
    (o, size), (n, nsize) = mes_entries(data)[name], mes_entries(new)[name]
    jobs += pack_copy_jobs(f, img, STREAM_NAME_COPY, name, "%s#%s" % (MES_FILE, name),
                           data[o:o + size], new[n:n + nsize], why)
    return jobs, []


# nexxus-rival (the nexxus-streams group; Nexxus's choice, 2026-12-13): the rival club
# and its owner are both called The FRC, PAL only.
# The club: VarBuf_MakeRivalTeamName (0x11e850) fills message slot 2 from the rival's
# name preset (one of category 441's 23 patterns, "{city} Utd" and so on, the same
# patterns your own club's name is picked from) with the rival's city. The switch
# rewrites its body to SetVariableBuffer(2, "The FRC", 0) (0x11e570, which copies the
# text), the text held in two of the freed words; the presets stay as they are.
# The owner: category 1 messages 760-783, the 24 owner names the rival's owner is
# picked from (4 per league), all The FRC in every PAL language; each file has a
# copy in its STATIONMES pack, which takes the same bytes (the files shrink).
RIVAL_NAME = "The FRC"
RIVAL_NAME_FUNC = 0x11E85C
RIVAL_NAME_OLD = (0x0C096C50, 0x00000000, 0x0C096C46, 0x0040802D, 0x0040282D, 0x2402FFFF,
                  0x50A20006, 0x7BB00010, 0x12000003, 0x0200302D, 0x0C0479B0, 0x24040002)
RIVAL_NAME_NEW = (0x3C050012,     # lui   $a1, 0x12
                  0x24A5E87C,     # addiu $a1, $a1, -0x1784   (0x11e87c, the text)
                  0x24040002,     # addiu $a0, $zero, 2       (slot 2, the rival club)
                  0x0C04795C,     # jal   SetVariableBuffer (0x11e570)
                  0x0000302D,     # move  $a2, $zero
                  0x10000006,     # b     0x11e88c            (the retail epilogue)
                  0x00000000, 0x00000000,
                  0x20656854,     # "The "
                  0x00435246,     # "FRC\0"
                  0x00000000, 0x00000000)
RIVAL_OWNERS = (1, range(760, 784))


def fix_rival_owners(data):
    """MES.PAC bytes with the 24 rival owner names as RIVAL_NAME in every PAL language;
    ValueError if a file grows."""
    import mbb
    import tempfile
    cat, ids = RIVAL_OWNERS
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    errors = []
    for lang in TT_LANGS:
        for rid in ids:
            if pack.text(cat, lang, rid, 0) != RIVAL_NAME:
                pack.set(cat, lang, rid, 0, RIVAL_NAME)
        if (cat, lang) in pack.changed:
            need, size, _ = pack.room(cat, lang)
            if need > size:
                errors.append("%d_%d.mbb grows by %d bytes, but its STATIONMES copy must keep "
                              "its size" % (cat, lang, need - size))
    if not pack.changed:
        return data
    out, _, _, build_errors = pack.build()
    if errors or build_errors:
        raise ValueError("nexxus-rival: " + "; ".join(errors + build_errors))
    if pack.moved:
        raise ValueError("nexxus-rival: a message file outgrows its slot in %s" % MES_FILE)
    return out


def target_rival_owners(file, data):
    """A MES.PAC target with the rival owners' names in its own bytes."""
    return fix_rival_owners(data) if norm(file) == norm(MES_FILE) else data


# nexxus-arena (the nexxus-streams group; Nexxus's choice, 2026-12-13): your stadium is
# Nexxus Drako Multimedia Arena, PAL only. VarBuf_MakeMyStadium (0x11eaf8) fills slot
# 9 with snprintf("%s %s", slot 3 or, with own-stadium, slot 0, "Stadium"); the switch
# rewrites its body after own-stadium's word (0x11eafc) to SetVariableBuffer(9, the
# name, 0), the 29-letter name in 8 of the freed words (slot 9 holds 32). own-stadium's
# words, and its jump here from SetOwnerName_Keyboard, stay as they are.
ARENA_NAME = "Nexxus Drako Multimedia Arena"
ARENA_FUNC = 0x11EB10
ARENA_OLD = (0x0C04798E, 0x2610B910, 0x0040882D, 0x24040028, 0x24050052, 0x0C0803AA,
             0x0000302D, 0x0220382D, 0x0200302D, 0x03A0202D, 0x0040402D, 0x0C0C6DC8,
             0x24050021, 0x24040009, 0x03A0282D, 0x0C04795C, 0x0000302D)
ARENA_TEXT = 0x11EB2C


def arena_words():
    """The new body of VarBuf_MakeMyStadium from ARENA_FUNC: the call, then the name."""
    text = ARENA_NAME.encode("ascii")
    assert len(text) < 0x20, "slot 9 takes 32 bytes with the terminator"
    data = struct.unpack("<8I", text.ljust(0x20, b"\0"))
    lo = ARENA_TEXT & 0xFFFF
    hi = (ARENA_TEXT + 0x8000) >> 16
    code = (0x3C050000 | hi,           # lui   $a1, hi(name)
            0x24A50000 | lo,           # addiu $a1, $a1, lo(name)
            0x24040009,                # addiu $a0, $zero, 9   (slot 9, your stadium)
            0x0C04795C,                # jal   SetVariableBuffer (0x11e570)
            0x0000302D,                # move  $a2, $zero
            0x1000000B,                # b     0x11eb54        (the retail epilogue)
            0x00000000)
    words = code + data + (0, 0)
    assert len(words) == len(ARENA_OLD) and ARENA_FUNC + 4 * len(code) == ARENA_TEXT
    return words


def plan_nexxus_arena(f, img):
    """Jobs for --mod nexxus-arena."""
    if img.port is not None:
        return [], ["note: nexxus-arena: built for Nexxus's PAL streams; the Japanese "
                    "release is left alone"]
    return word_jobs(f, img, "nexxus-arena", [
        sles_word_run(ARENA_FUNC, ARENA_OLD, arena_words(), "your stadium is %s" % ARENA_NAME)])


def plan_nexxus_rival(f, img, adopted=()):
    """Jobs for --mod nexxus-rival: the rival-name function in the executable, MES.PAC's
    owner names and their STATIONMES copies."""
    if img.port is not None:
        return [], ["note: nexxus-rival: built for Nexxus's PAL streams; the Japanese "
                    "release is left alone"]
    jobs, notes = word_jobs(f, img, "nexxus-rival", [
        sles_word_run(RIVAL_NAME_FUNC, RIVAL_NAME_OLD, RIVAL_NAME_NEW,
                      "the rival club is called %s" % RIVAL_NAME)])
    if norm(MES_FILE) in adopted:
        return jobs, notes + ["note: nexxus-rival: wrote the owners' names into the target's %s"
                              % MES_FILE]
    why = "nexxus-rival: the rival's owner is called %s" % RIVAL_NAME
    path, data = read_file(f, img, MES_FILE)
    new = fix_rival_owners(data)
    if new == data:
        return jobs, notes + ["note: %s already names the rival's owners %s" % (MES_FILE, RIVAL_NAME)]
    jobs += diff_jobs(path, 0, data, new, why)
    old_entries, new_entries = mes_entries(data), mes_entries(new)
    for lang, pack in zip(TT_LANGS, STATIONMES):
        name = "%d_%d.mbb" % (RIVAL_OWNERS[0], lang)
        (o, size), (n, nsize) = old_entries[name], new_entries[name]
        if data[o:o + size] != new[n:n + nsize]:
            jobs += pack_copy_jobs(f, img, pack, name, "%s#%s" % (MES_FILE, name),
                                   data[o:o + size], new[n:n + nsize], why)
    return jobs, notes


# real-names: every league, competition, club and national team under its
# real name of the era (LMASTER classic, full and max; DOC/LMASTER_MOD.md#real-names).
# realnames.py holds the names and writes them into MES.PAC's name lists
# and the English messages that mention a competition. The lists grow, so
# their STATIONMES copies grow too: the switch brings MES.PAC as a whole
# file and needs --copies, like the third tier, whose text it follows
# (the tier's added sentences name the tiers' leagues). It also gives the
# made-up names that stand for a real player their real one (Cahwan is
# Oliver Kahn) in the player database the game reads: PBDATA_EU.PAC, or
# PBDATA_JP.PAC on the Japanese release (Localize_GetLanguage 0,
# DOC/JAPANESE_RELEASE.md). No copy of the records is on the disc.
PB_EU_FILE, PB_JP_FILE = "PARAM/PBDATA_EU.PAC", "PARAM/PBDATA_JP.PAC"


def target_real_names(file, data):
    """A MES.PAC or player database target with the real names in its own
    bytes."""
    import realnames
    if norm(file) == norm(MES_FILE):
        return realnames.apply(data)[0]
    if norm(file) in (norm(PB_EU_FILE), norm(PB_JP_FILE)):
        return realnames.apply_players(file, data)[0]
    return data


def file_real_names(f, img, dat):
    """[(target, data)] for --mod real-names: MES.PAC as the disc has it,
    for target_real_names to write the names into."""
    return [(MES_FILE, read_file(f, img, MES_FILE)[1])]


def plan_real_names(f, img, adopted=()):
    """Jobs for --mod real-names: the players' names in the player database
    the release reads. Its MES.PAC is a whole file (file_real_names), which
    target_real_names edits, as it does a player database a target writes."""
    import realnames
    if img.port is not None:
        notes = ["note: real-names: put the real names in katakana in %s's Japanese text "
                 "(slot 0); they are Claude's and unchecked" % MES_FILE]
    else:
        notes = ["note: real-names: put the names in %s" % MES_FILE]
    pb = PB_JP_FILE if img.port is not None else PB_EU_FILE
    if norm(pb) in adopted:
        return [], notes + ["note: real-names: renamed the players in the target's %s" % pb]
    path, data = read_file(f, img, pb)
    new, report = realnames.apply_players(pb, data)
    notes += ["note: real-names: %s: %s" % (pb, line) for line in report]
    return diff_jobs(path, 0, data, new, "real-names: the players' real names"), notes


# real-levels (LMASTER max, in balance; Nexxus's idea and choices, 2026-12-24): the real
# players rise to the made-up greats' level, 80 stand in their real position, and 183 fade
# when they really did (SRC/reallevels.csv, reallevels.py, DOC/LMASTER_MOD.md#real-levels).
# The switch brings PBDATA_EU.PAC as a whole file, which its own hook and then real-names'
# edit, as both change the same records. A player's rank and main position come from his
# place in the pack's ranking and the group table in the executable (0x52fbf8), so the plan
# writes the table that belongs to the pack the hook made. PAL only: PBDATA_JP.PAC holds
# other players.
level_table = None                      # the group table for the pack target_real_levels made


def target_real_levels(file, data):
    """A PBDATA_EU.PAC target with the levels in its own bytes; a player it changed itself is
    left alone."""
    import reallevels
    global level_table
    if norm(file) != norm(PB_EU_FILE):
        return data
    data, level_table, skipped = reallevels.apply(data)
    if skipped:
        print("note: real-levels: left alone, as they aren't the retail record: %s"
              % ", ".join(skipped))
    return data


def file_real_levels(f, img, dat):
    """[(target, data)] for --mod real-levels: PBDATA_EU.PAC as the disc has it, for
    target_real_levels to edit."""
    return [] if img.port is not None else [(PB_EU_FILE, read_file(f, img, PB_EU_FILE)[1])]


def plan_real_levels(f, img, adopted=()):
    """Jobs for --mod real-levels: the executable's group table for the new ranking."""
    import pbdata
    import reallevels
    if img.port is not None:
        return [], ["note: real-levels: the levels are for the European release's players; the "
                    "Japanese release is left alone"]
    if img.kind != "disc image":
        raise ValueError("real-levels changes the executable's ranking table, so it needs the "
                         "whole disc image, not %s" % img.kind)
    held = read_at(f, img, SLES_FILE, pbdata.GROUP_TABLE - EXE_BASE, len(level_table))
    if held == level_table:
        return [], ["note: real-levels: the executable's ranking table is already in place"]
    if held != reallevels.group_table(reallevels.read_pack(read_file(f, img, PB_EU_FILE)[1])):
        raise ValueError("real-levels: the executable's ranking table doesn't belong to the "
                         "disc's %s; not the retail disc?" % PB_EU_FILE)
    return [Job(SLES_FILE, pbdata.GROUP_TABLE - EXE_BASE, level_table,
                "%s 0x%x (where each rank and position starts in the players' ranking)"
                % (SLES_FILE, pbdata.GROUP_TABLE), "real-levels")], []


# own-stadium: your club's stadium takes your name, "<name> Stadium", in
# place of the city's (LMASTER classic, full and max, Nexxus's choice, 2026-10-30).
# Msg::VarBuf_MakeMyStadium (SLES 0x11eaf8) builds the stadium name,
# variable slot 9, which category 10's message 11001 shows, as
# snprintf("%s %s", slot 3, the word "Stadium"); slot 3 is the city. Slot
# 0 is the name typed at the start (SetOwnerName_Keyboard). The slot is
# the argument of GetVariableBuffer at 0x11eafc. A new career builds the
# stadium name before the name is typed (slot 0 blank: "  Stadium", read
# over PINE, Nexxus's report 2026-10-31), so SetOwnerName_Keyboard (0x11ec58)
# ends by jumping to VarBuf_MakeMyStadium instead of returning: $ra is
# already restored and the delay slot pops the frame, so the stadium's
# own return goes back to the caller. A load rebuilds it from the saved
# slot 0 anyway (SAVEPRG.REL 0x32f24).
OWN_STADIUM_AT = 0x11eafc
OWN_STADIUM_OLD, OWN_STADIUM_NEW = 0x24040003, 0x24040000   # addiu $a0, $zero, 3 -> 0
OWN_NAME_RETURN = 0x11ec74                                  # jr $ra -> j VarBuf_MakeMyStadium
OWN_STADIUM_FUNC = 0x11eaf8


# realism: LMAST Realism's crests and match pictures on the disc, and a
# transparent edge on the licensed crests (LMASTER classic, full and max, Nexxus's
# choice, 2026-11-07; texmap.py apply, DOC/TEXMAP.md). The pack's files are
# not in the repo, so --realism <the pack's replacements folder> names
# them; an edition that holds the switch skips it without the folder.
REALISM_BORDER = 2
realism_pack = None                                 # set by main from --realism
# Where the pack is looked for when --realism isn't given: a clone beside
# this repository (Nexxus's suggestion, 2026-11-07).
REALISM_SUGGESTED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "..", "LMAST-Realism")


def realism_folder(path):
    """The pack's `replacements` folder for `path`: the folder itself, or
    the pack's repository or its textures folder; None if there is none."""
    if not path:
        return None
    if os.path.basename(os.path.normpath(path)).lower() == "replacements":
        return path if os.path.isdir(path) else None
    for sub in ("textures/SLES-54151/replacements", "SLES-54151/replacements", "replacements"):
        folder = os.path.join(path, sub)
        if os.path.isdir(folder):
            return folder
    return None
REALISM_FILES = ["0SYSTEM/EMBLEM_TEXTURE.PAC", "0SYSTEM/FLAG_TEXTURE.PAC",
                 "0SYSTEM/MATCH_TEXTURE.PAC", "0SYSTEM/MINIEMBLEM_TEXTURE.PAC",
                 "0SYSTEM/MINIMATCH_TEXTURE.PAC", "0SYSTEM/SPONSOR_TEXTURE_M.PAC",
                 "STADIUM/ADT_TEXCMN.PAC", "ACROBATA/ACROBATAPACKFILE.PAC"]


def file_realism(f, img, dat):
    """[(target, data)] for --mod realism: the texture packs with the pack's
    pictures in them (texmap.apply_pack)."""
    import tempfile
    import texmap
    if not realism_pack or not os.path.isdir(realism_pack):
        raise ValueError("--mod realism needs --realism <the pack's folder> (or a clone of "
                         "LMAST-Realism beside this repository)")
    if not dat:
        raise ValueError("--mod realism needs --dat: it matches the pack against DAT")
    if img.port is not None:
        # The pack's names are PCSX2 hashes of the textures, so it must be matched against the Japanese
        # files the pictures go into: a PAL DAT (the default) would match PAL's textures.
        for rel in REALISM_FILES:
            if not os.path.exists(os.path.join(dat, rel)) or \
                    os.path.getsize(os.path.join(dat, rel)) != img.entry(rel).size:
                raise ValueError("--mod realism on a Japanese disc needs --dat DAT_JP (the extracted Japanese "
                                 "release): %s differs from the disc's" % rel)
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        # named as on the disc: gamever finds the licence table in the Japanese executable by its name
        exe = os.path.join(tmp, (JP_EXE_FILE if img.port is not None else SLES_FILE)[len(DISC):])
        with open(exe, "wb") as g:
            g.write(read_file(f, img, SLES_FILE)[1])
        texmap.apply_pack(realism_pack, dat, REALISM_BORDER, exe,
                          lambda rel, data: out.append((rel.replace("\\", "/"), data)),
                          "realism: %s on %s" % (realism_pack, dat))
    return out


def plan_realism(f, img, adopted=()):
    """--mod realism writes no bytes of its own: its packs are whole files
    (file_realism)."""
    return [], ["note: realism: put the pack's pictures in the texture packs"]


# modern-font: the game's main text drawn in Roboto Condensed (LMASTER
# classic, full and max; fontmod.py, DOC/LMASTER_MOD.md#modern-font). The face is not in
# the repo (its file is the player's own), so --font <file.ttf> names it;
# an edition that holds the switch skips it without one. On PAL it redraws
# FONT_20_A and font 0's glyph records. The Japanese release draws language 0
# from fixed cells with no records (DOC/FONT_FORMAT.md), FONT_ASCII and
# FONT_KANJI, which it redraws whole: Latin in Roboto Condensed, the rest in
# Noto Sans JP (--font-jp; Nexxus's choice, 2026-12-10).
FONT_FILE = "0SYSTEM/FONT_20_A.SVR"
FONT_JP_FILES = ["0SYSTEM/FONT_ASCII.SVR", "0SYSTEM/FONT_KANJI.SVR"]
FONT_JP_NAME = "NotoSansJP[wght].ttf"
font_face_jp = None                      # set by main from --font-jp
font_named = False                       # set by main: modern-font named, not only in an edition
FONT_RECORDS = 0x563990                  # font 0's glyph records (fontmod.py, FONT_FORMAT.md)
# Bold text (face 1: the news headlines, layouts with flag 0x10) is the glyph
# drawn n + 1 times, from 2n units right of the pen back to it in steps of 2
# (sbFontPuts 0x312898 -> 0x3115d8), n = 1 from sbFontSetFaceDetailDefault.
# The retail strokes are wide enough to fill the 2-unit gap; the new face's
# are not, so thin glyphs ("!", ".") show twice. The switch draws n = 2
# copies 1 unit apart instead: the same span, x to x + 2, filled.
FONT_BOLD = ((0x311610, 0x46000000, 0x00000000, "bold starts n units right, not 2n"),
             (0x311674, 0x3C014000, 0x3C013F80, "bold steps 1 unit, not 2"),
             (0x312DF0, 0x24020001, 0x24020002, "bold draws n = 2 extra copies, not 1"))
FONT_FACE_NAME = "RobotoCondensed[wght].ttf"
font_face = None                         # set by main from --font
# Where the face is looked for when --font isn't given: a clone of the
# LMASTER Mod beside this repository, then the system's fonts.
FONT_SUGGESTED = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "..", "LMASTER-Mod", "fonts", FONT_FACE_NAME),
                  os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", FONT_FACE_NAME),
                  os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts",
                               FONT_FACE_NAME),
                  "/usr/share/fonts/truetype/roboto/" + FONT_FACE_NAME,
                  "/usr/share/fonts/truetype/google-fonts/" + FONT_FACE_NAME]
FONT_JP_SUGGESTED = [p.replace(FONT_FACE_NAME, FONT_JP_NAME) for p in FONT_SUGGESTED[:3]] + \
    ["/usr/share/fonts/opentype/noto/" + FONT_JP_NAME, "/usr/share/fonts/truetype/noto/" + FONT_JP_NAME]
font_built = {}                          # one build per run: the plan and the file share it


def font_found():
    """The face's file for the switch: --font, else the first suggested place."""
    if font_face:
        return font_face if os.path.isfile(font_face) else None
    return next((p for p in FONT_SUGGESTED if os.path.isfile(p)), None)


def font_jp_found():
    """The Japanese face's file: --font-jp, else the first suggested place."""
    if font_face_jp:
        return font_face_jp if os.path.isfile(font_face_jp) else None
    return next((p for p in FONT_JP_SUGGESTED if os.path.isfile(p)), None)


def font_build(f, img):
    """fontmod.build over the image's own executable and FONT_20_A; on the Japanese
    release fontmod.build_jp over its FONT_ASCII and FONT_KANJI (None without the
    Japanese face)."""
    import tempfile
    import fontmod
    path = font_found()
    if not path:
        raise ValueError("--mod modern-font needs --font <%s> (or a copy of it in a LMASTER-Mod "
                         "clone's fonts folder beside this repository)" % FONT_FACE_NAME)
    if img.port is not None:
        jp = font_jp_found()
        if not jp:
            return None
        key = (path, jp)
        if key not in font_built:
            with tempfile.TemporaryDirectory() as tmp:
                exe = os.path.join(tmp, "SLPM_663.16")
                with open(exe, "wb") as g:
                    g.write(read_file(f, img, SLES_FILE)[1])
                for name in FONT_JP_FILES:
                    with open(os.path.join(tmp, os.path.basename(name)), "wb") as g:
                        g.write(read_file(f, img, name)[1])
                font_built[key] = fontmod.build_jp(exe, tmp, path, jp)
        return font_built[key]
    if path not in font_built:
        with tempfile.TemporaryDirectory() as tmp:
            exe = os.path.join(tmp, "SLES_541.51")
            with open(exe, "wb") as g:
                g.write(read_file(f, img, SLES_FILE)[1])
            with open(os.path.join(tmp, "FONT_20_A.SVR"), "wb") as g:
                g.write(read_file(f, img, FONT_FILE)[1])
            font_built[path] = fontmod.build(exe, tmp, path)
    return font_built[path]


def file_modern_font(f, img, dat):
    """[(target, data)] for --mod modern-font: FONT_20_A with the new face; on the
    Japanese release FONT_ASCII and FONT_KANJI."""
    import fontmod
    result = font_build(f, img)
    if img.port is not None:
        if result is None:
            return []
        return [(name, fontmod.jp_svr_bytes(result[key]))
                for name, key in zip(FONT_JP_FILES, ("ascii", "kanji"))]
    return [(FONT_FILE, fontmod.svr_bytes(result))]


def plan_modern_font(f, img, adopted=()):
    """Jobs for --mod modern-font: font 0's glyph records rewritten to the
    new picture's rectangles and widths (the picture is written whole by
    file_modern_font), and bold text drawn as one filled span (FONT_BOLD)."""
    import fontmod
    result = font_build(f, img)
    bold = [sles_word_run(addr, (old,), (new,), what) for addr, old, new, what in FONT_BOLD]
    if img.port is not None:
        if result is None:
            if font_named:
                raise ValueError("--mod modern-font on the Japanese release needs --font-jp <%s> "
                                 "(the kana and kanji face)" % FONT_JP_NAME)
            return [], ["note: modern-font skipped on the Japanese release (give --font-jp <%s>)"
                        % FONT_JP_NAME]
        notes = ["note: modern-font: the kana and kanji in %s%s" % (os.path.normpath(font_jp_found()),
                 "" if font_face_jp else " (--font-jp picks another)"),
                 "note: modern-font: FONT_ASCII and FONT_KANJI redrawn (%s)" % result["lines"][0]]
        jobs, more = word_jobs(f, img, "modern-font", bold)
        return jobs, notes + more + ["note: modern-font: " + p for p in result["problems"]]
    new = fontmod.records_bytes(result)
    off = FONT_RECORDS - 0xff000
    words = [(SLES_FILE, off, read_at(f, img, SLES_FILE, off, len(new)), new,
              "%s 0x%x (the %d glyph records of font 0)" % (SLES_FILE, FONT_RECORDS,
                                                          len(result["records"])))]
    return word_jobs(f, img, "modern-font", words + bold)


# title-banner: a banner on the title screen that names the LMASTER Mod, its
# version and its edition (every edition; titlebanner.py,
# DOC/LMASTER_MOD.md#title-banner). It is drawn with the face of
# modern-font, so it needs the same file (--font) and an edition without
# one leaves it out. The version
# is --version, else the VERSION file of a LMASTER-Mod clone beside this
# repository. The Japanese release has one title pack, whose stadium photograph takes the banner
# (titlebanner.stamp_jp).
TITLE_PACKS = ["CSE/SC_TITLEBG%d.CSP" % n for n in range(1, 7)]
TITLE_PACKS_JP = ["CSE/SC_TITLEBG.CSP"]
banner_version = None                    # set by main from --version
banner_edition = "Custom"                # set by main from the switches chosen
banner_test = False                      # set by main from --test-build: "TEST BUILD", no version
run_string = None                        # set by main from --run: the randomizer's string, for the banner
LMASTER_VERSION_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                    "..", "LMASTER-Mod", "VERSION")


def banner_version_text():
    """The version for the banner: --version, else a LMASTER-Mod clone's VERSION; none
    for --test-build."""
    if banner_test or run_string:        # a run string names the version itself
        return ""
    if banner_version:
        return banner_version
    try:
        with open(LMASTER_VERSION_FILE, encoding="utf-8") as g:
            return g.read().strip()
    except OSError:
        return ""


def edition_title(mods):
    """"Max", "Full", "Classic" or "Lite" when `mods` holds that whole edition
    (the biggest one it holds), else "Custom"."""
    for name, title in (("lmaster-max", "Max"), ("lmaster-full", "Full"),
                        ("lmaster-classic", "Classic"), ("lmaster-lite", "Lite")):
        if set(SWITCH_GROUPS[name]) <= set(mods):
            return title
    return "Custom"


def file_title_banner(f, img, dat):
    """[(target, data)] for --mod title-banner: the six title packs with the
    banner drawn on their title picture (the Japanese release's one pack: on its stadium photograph)."""
    import titlebanner
    path = font_found()
    if not path:
        raise ValueError("--mod title-banner needs --font <%s>" % FONT_FACE_NAME)
    banner = titlebanner.draw(path, banner_version_text(), banner_edition)
    jp = img.port is not None
    return [(t, titlebanner.stamp_pack(read_file(f, img, t)[1], banner, jp=jp))
            for t in (TITLE_PACKS_JP if jp else TITLE_PACKS)]


def plan_title_banner(f, img, adopted=()):
    """--mod title-banner writes no bytes of its own: its packs are whole files
    (file_title_banner)."""
    if run_string:
        return [], ["note: title-banner: the banner names the run %s on the title screen" % run_string]
    return [], ["note: title-banner: the banner names %s %s on the title screen"
                % (banner_version_text() or "(no version)", banner_edition)]


# modern-badges (LMASTER classic, full and max, the graphics group; Nexxus's idea and choices,
# 2026-12-06; posbadges.py, DOC/LMASTER_MOD.md#modern-badges, DOC/ICON_SHEET.md): the
# position, staff, captain and set-piece badges of the icon sheet (CSE/GP_ICON<n>.CSP entry
# 1, with PRELOAD copies, so --copies) redrawn in modern-font's face (--font), and the
# player's detail page showing his database main
# position in detail: Detail_DrawPositionIconCB draws icon type 3 instead of 1, and
# CDetailManager::ConvertPlayer calls the routine at BADGE_CAVE instead of
# ConvertPositionType0. Both releases (the Japanese one through gamever).
BADGE_PACKS = ["CSE/GP_ICON%d.CSP" % n for n in range(7)]


def file_modern_badges(f, img, dat):
    """[(target, data)] for --mod modern-badges: the seven icon packs with their badges
    redrawn (on the PAL release slot 1, English, takes slot 6's redrawn sheet)."""
    import posbadges
    path = font_found()
    if not path:
        raise ValueError("--mod modern-badges needs --font <%s>" % FONT_FACE_NAME)
    jp = img.port is not None
    packs = [read_file(f, img, t)[1] for t in BADGE_PACKS]
    base = csp_entry(packs[posbadges.DUTCH], posbadges.TEXTURE_ENTRY)
    return [(t, posbadges.pack_bytes(p, n, path, jp, base)) for n, (t, p) in enumerate(zip(BADGE_PACKS, packs))]


def csp_entry(pack, n):
    import csp
    return csp.split_csp(pack)[0][n][0]


def plan_modern_badges(f, img, adopted=()):
    """Jobs for --mod modern-badges: the code segment, the detail page's routine in it, and
    the two words of the executable that use it (the packs are whole files,
    file_modern_badges)."""
    import posbadges
    if not font_found():
        raise ValueError("--mod modern-badges needs --font <%s>" % FONT_FACE_NAME)
    assert BADGE_CAVE == posbadges.ROUTINE
    if img.port is None:
        epos, side = posbadges.APOS2EPOS, posbadges.APOS2SIDE
    else:
        epos, side = posbadges.tables_of(img.port.copy(JP_EXE_FILE))
    code = posbadges.badge_words(epos, side)
    jobs = list(code_segment_words(f, img)) + _region_jobs(
        f, img, [(BADGE_CAVE, words(*code), "the detail page's position badge routine")])
    jobs += [sles_word(posbadges.DETAIL_TYPE, posbadges.OLD_TYPE, posbadges.NEW_TYPE,
                       "Detail_DrawPositionIconCB: icon type 3"),
             sles_word(posbadges.DETAIL_CALL, posbadges.OLD_CALL, posbadges.NEW_CALL,
                       "CDetailManager::ConvertPlayer: jal 0x%x, the badge routine" % BADGE_CAVE)]
    jobs, notes = word_jobs(f, img, "modern-badges", jobs)
    return jobs, notes + ["note: modern-badges: the badges in %s; the detail page shows the "
                          "main position in detail" % os.path.basename(font_found())]


def plan_own_stadium(f, img):
    """Jobs for --mod own-stadium."""
    func = OWN_STADIUM_FUNC
    if img.port is not None:            # the jump's target in the other build
        import gamever
        func = gamever.at(img.port.copy(JP_EXE_FILE), func)
    words = [(SLES_FILE, OWN_STADIUM_AT - 0xff000, struct.pack("<I", OWN_STADIUM_OLD),
              struct.pack("<I", OWN_STADIUM_NEW),
              "%s 0x%x (my stadium: my name, not my city)" % (SLES_FILE, OWN_STADIUM_AT)),
             (SLES_FILE, OWN_NAME_RETURN - 0xff000, struct.pack("<I", 0x03e00008),
              struct.pack("<I", 0x08000000 | (func >> 2)),
              "%s 0x%x (my stadium rebuilt once my name is typed)" % (SLES_FILE, OWN_NAME_RETURN))]
    return word_jobs(f, img, "own-stadium", words)


def plan_third_tier(f, img, adopted=()):
    """Jobs for --mod third-tier: the code segment, the bigger save and its
    past records, clubs 442-459, their lists, the tiers' seasons and the
    one-season game over and the tiers in the Information menu, as one
    switch (the files come from
    file_third_tier, and its text goes into MES.PAC through
    target_tier_text)."""
    jobs, notes = word_jobs(f, img, "third-tier",
                            code_segment_words(f, img) + save_grow_words(f, img)
                            + past_record_words(f, img) + tier_clubs_words(f, img)
                            + tier_lists_words(f, img) + tier_uids_words(f, img)
                            + list(ONE_SEASON_END) + tier_menu_words(f, img))
    if img.port is not None:
        notes = notes + ["note: third-tier: the Japanese rules text is Claude's and unchecked "
                         "(TESTING.md, The third tier's rules text in Japanese)"]
    return jobs, notes


def file_third_tier(f, img, dat):
    """[(target, data)] for --mod third-tier: OTEAMMEMBER.TBB with the 18
    squads, the five schedule files, and MES.PAC as the disc has it, for
    target_tier_text to write the text into (a MES.PAC target takes it
    there instead)."""
    return (file_tier_clubs(f, img, dat) + file_tier_uids(f, img, dat)
            + file_tier_menu(f, img, dat) + [(MES_FILE, read_file(f, img, MES_FILE)[1])])


# fanbase: a big fanbase counts for more. Merchandise sales start from a
# base by the sum of pwkTeam_Supporter over the 13 regions (SIMPRG.REL
# 0x165598): 17 {threshold, base} pairs at 0x1d9ec8, from 800 (under
# 10,001) to 10,000 (over 10,000,000). Each base is scaled from x0.5 at
# the bottom to x3 at the top, evenly on a log scale. Walk-up crowds
# (pwkUnkei_GetAllAudience 0x272128) and season-ticket demand
# (pwkUnkei_GetExpectSeat 0x2727c8) both start from home popularity / 10
# x 130 + (k + 1) x 3,000: 130 becomes 195 and 3,000 becomes 1,500. A TV
# offer (SIMPRG.REL 0x163a10) is x0.9, 0.95, 1.0, 1.05 or 1.15 by home
# popularity in fifths; it becomes x0.75, 0.875, 1.0, 1.125 or 1.25. Each
# factor is a double built in $s1 by 7 instructions; the new ones need 2
# (ori, then dsll32 by 14, as the 1.0 at 0x163a34 is built) and 5 nops.
MERCH_TABLE, MERCH_ROWS = 0x1d9ec8, 17
MERCH_TOP_X, MERCH_BOTTOM_X = 3.0, 0.5
# (top base, bottom base) of each build's retail table and of the new one.
# The Japanese table holds half the PAL bases, so its retail bottom equals
# the new PAL bottom: both ends tell them apart.
MERCH_RETAIL = ((10000, 800), (5000, 400))  # PAL, Japanese
TV_TAIL = {5: (0x00118cb8, 0x3631cccc, 0x00118c38, 0x3631cccc, 0x00118b38, 0x36310ccd),
           9: (0x00118c38, 0x36319999, 0x00118c38, 0x36319999, 0x00118bb8, 0x36312666)}
TV_POP = ((0x163a60, 0xffb3, 5, 0xffa0, "0.9 -> 0.75"), (0x163a90, 0xffb9, 9, 0xffb0, "0.95 -> 0.875"),
          (0x163ad8, 0xffc3, 5, 0xffc8, "1.05 -> 1.125"), (0x163b14, 0xffc9, 9, 0xffd0, "1.15 -> 1.25"))
FANBASE_CROWDS = (
    sles_word(0x2722d8, 0x24060082, 0x240600c3, "crowds: popularity / 10 x 195"),
    sles_word(0x2722f0, 0x24020bb8, 0x240205dc, "crowds: (k + 1) x 1,500"),
    sles_word(0x2728ec, 0x24060082, 0x240600c3, "season tickets: popularity / 10 x 195"),
    sles_word(0x2728f0, 0x24020bb8, 0x240205dc, "season tickets: (k + 1) x 1,500"),
)


def merch_table(old):
    """(old, new) bytes of the merchandise base table, from its bytes in
    SIMPRG.REL; ValueError when its bottom base is neither the retail nor
    the new one."""
    off = MERCH_TABLE
    pairs = [struct.unpack_from("<2I", old, 8 * i) for i in range(MERCH_ROWS)]
    ends = (pairs[0][1], pairs[-1][1])
    if ends in [(round(t * MERCH_TOP_X), round(b * MERCH_BOTTOM_X)) for t, b in MERCH_RETAIL]:
        return old, old
    if ends not in MERCH_RETAIL or pairs[-1][0] != 0:
        raise ValueError("fanbase: SIMPRG.REL 0x%x's bases run %d-%d, not a retail table's "
                         "(%s); not the retail overlay?" % (off, ends[0], ends[1], ", ".join(
                             "%d-%d" % e for e in MERCH_RETAIL)))
    step = (MERCH_BOTTOM_X / MERCH_TOP_X) ** (1 / (MERCH_ROWS - 1))
    new = b"".join(struct.pack("<2I", t, round(v * MERCH_TOP_X * step ** i))
                   for i, (t, v) in enumerate(pairs))
    return old, new


def plan_fanbase(f, img):
    """Jobs for --mod fanbase."""
    if img.kind != "disc image":
        raise ValueError("fanbase patches SLES_541.51 and DLL/SIMPRG.REL, so it needs the "
                         "whole disc image, not %s" % img.kind)
    old, new = merch_table(read_at(f, img, NEGO_FILE, MERCH_TABLE, 8 * MERCH_ROWS))
    words = list(FANBASE_CROWDS) + [
        (NEGO_FILE, MERCH_TABLE, old, new, "%s 0x%x (merchandise base by supporters)"
         % (NEGO_FILE, MERCH_TABLE))]
    for off, old_hi, tail, new_hi, what in TV_POP:
        words.append((NEGO_FILE, off,
                      struct.pack("<7I", 0x34110000 | old_hi, *TV_TAIL[tail]),
                      struct.pack("<7I", 0x34110000 | new_hi, 0x00118bbc, 0, 0, 0, 0, 0),
                      "%s 0x%x (TV offer popularity factor %s)" % (NEGO_FILE, off, what)))
    return word_jobs(f, img, "fanbase", words)


# merch-costs: dearer merchandise stock. The goods screen (SIMPRG.REL
# 0xbcca0) prices a unit at shop price x 30 / 100 (the addiu at 0xbcce4)
# and a lot at unit cost x lot x a discount / 100, the discounts 100, 95,
# 90, 85, 80, 75, 70, 60 for the 8 lots at 0x1d10d8 (u32 each). A unit
# costs half its price, and each discount is half the old one (rounded up),
# so the biggest lot gets 20% off (80) rather than 40%.
MERCH_DISCOUNTS = 0x1d10d8
MERCH_DISCOUNT_OLD = (100, 95, 90, 85, 80, 75, 70, 60)
MERCH_DISCOUNT_NEW = tuple(100 - (100 - d + 1) // 2 for d in MERCH_DISCOUNT_OLD)
MERCH_COSTS = (
    simprg_word(0xbcce4, 0x2404001e, 0x24040032, "goods: a unit costs price x 50 / 100"),
    (NEGO_FILE, MERCH_DISCOUNTS, struct.pack("<8I", *MERCH_DISCOUNT_OLD),
     struct.pack("<8I", *MERCH_DISCOUNT_NEW),
     "%s 0x%x (goods lot discounts down to 80%%)" % (NEGO_FILE, MERCH_DISCOUNTS)),
)


def plan_merch_costs(f, img):
    """Jobs for --mod merch-costs."""
    return word_jobs(f, img, "merch-costs", MERCH_COSTS)


# pr-costs: PR events twice as dear. plClubEvent_GetCost (SLES 0x20dee0) is
# the record's +0x14 x 300 (the addiu at 0x20deec), and the booking
# (SIMPRG.REL 0xa3958, paid at 0xa2a2c as payment 22) and both refunds
# (0x45bb4, 0x49690) ask it, so x 600 doubles all three.
PR_COSTS = (
    sles_word(0x20deec, 0x2405012c, 0x24050258, "PR event cost x 600"),
)


def plan_pr_costs(f, img):
    """Jobs for --mod pr-costs."""
    return word_jobs(f, img, "pr-costs", PR_COSTS)


# mobile-site: PR event 37, Renew Mobile Site, back in the list.
# plClubEvent_GetList (SLES 0x20e488) clears the event's flag after its
# checks (beql $s1, $a3 at 0x20e864, $a3 = 37, with sw $zero, 0xa4($sp),
# flag 37, in the delay slot), so the event is never offered although its
# records are complete (DOC/CLUBEVENT_FORMAT.md). A nop in the delay slot
# leaves it to the record's own rules, like Renew Home Page's.
MOBILE_SITE = (
    sles_word(0x20e868, 0xafa000a4, 0x00000000, "PR event 37 no longer cleared"),
)


def plan_mobile_site(f, img):
    """Jobs for --mod mobile-site."""
    return word_jobs(f, img, "mobile-site", MOBILE_SITE)


# overseas-pop: the overseas popularity factor by your best player's rank
# from the region (0x268e70 indexes 16 floats at 0x554ec8 by it) runs
# 1.02, 1.05, 10.8, 1.11, ... in steps of 0.03; the third is 1.08 with
# the decimal point one place off (DOC/ECONOMY.md#supporter-popularity).
OVERSEAS_POP = (
    sles_word(0x554ed0, 0x412ccccd, 0x3f8a3d71, "overseas popularity factor, rank 2: 10.8 -> 1.08"),
)


def plan_overseas_pop(f, img):
    """Jobs for --mod overseas-pop."""
    return word_jobs(f, img, "overseas-pop", OVERSEAS_POP)


# cup-last16: the title popularity (0x268858) gives its 4th points column
# to places 8-15 when the cup is 34 (European League) and to places 16-31
# when it is 35 (European Club Cup), so the Club Cup paid its last 32 and
# not its last 16 (DOC/ECONOMY.md#titles). Both branches end in a shared
# movz $s2, $a0 ($a0 = 4) on $v1 = cup ^ id. Now places 8-15 test
# cup < 36 (sltiu: 1 for 34 and 35; the table's cups are 34-43) and
# places 16-31 get 0, with movn in place of the movz.
CUP_LAST16 = (
    sles_word(0x26894c, 0x38630022, 0x2c630024, "title points, places 8-15: cup 34 or 35"),
    sles_word(0x26896c, 0x38630023, 0x0000182d, "title points, places 16-31: none"),
    sles_word(0x268970, 0x0083900a, 0x0083900b, "title points: movz -> movn"),
)


def plan_cup_last16(f, img):
    """Jobs for --mod cup-last16."""
    return word_jobs(f, img, "cup-last16", CUP_LAST16)


# camp-costs and tour-costs: the camp and tour screens (SIMPRG.REL 0xa3b00,
# 0xa3bf4) price a booking from u32 rates in SIMPRG.REL, x the squad's
# players x 300 (x 1/2 for a tour), the business cycle and the sponsor
# discount (0x4ded8, 0x4e080), and book it as payment 21. A camp's rate is
# by its level (0-7) and region, 8 rows of 14 at 0x1ce4e8; a tour's by its
# region + 1, 14 at 0x1ce6c0 (entry 0 is never used). Each switch scales
# its table.
RATE_TABLES = {"camp-costs": (0x1ce4e8, 8 * 14, 400, 2),
               "tour-costs": (0x1ce6c0, 14, 1000, 3)}


def plan_rates(f, img, switch):
    if img.kind != "disc image":
        raise ValueError("%s patches DLL/SIMPRG.REL, so it needs the whole disc image, not %s"
                         % (switch, img.kind))
    off, count, retail, x = RATE_TABLES[switch]
    old = read_at(f, img, NEGO_FILE, off, 4 * count)
    rates = struct.unpack("<%dI" % count, old)
    if rates[0] == retail * x:
        return [], ["note: %s is already applied" % switch]
    if rates[0] != retail:
        raise ValueError("%s: SIMPRG.REL 0x%x holds %d, expected %d; not the retail overlay?"
                         % (switch, off, rates[0], retail))
    new = struct.pack("<%dI" % count, *[r * x for r in rates])
    return [Job(NEGO_FILE, off, new, "%s 0x%x (%s rates x %d)" % (
        NEGO_FILE, off, switch.split("-")[0], x), switch)], []


def plan_camp_costs(f, img):
    """Jobs for --mod camp-costs."""
    return plan_rates(f, img, "camp-costs")


def plan_tour_costs(f, img):
    """Jobs for --mod tour-costs."""
    return plan_rates(f, img, "tour-costs")


# --- wide-money: 12 digits of money (DOC/LMASTER_MOD.md#wide-money) -----------

# wpMoney_GetStringMoney (SLES 0x29caa8) converts the money to the chosen
# currency (plMisc_MoneyRate) and clamps it before it is drawn: yen to
# +-999,999,999,999 (0x29cb08), euros and pounds to +-9,999,999,999
# (0x29cb5c), though their digits go into a 12-digit template,
# "000,000,000,000" (0x39f440). The yen clamp doesn't depend on the
# currency, so the euro and pound branch (bnez $v0 at 0x29caf8) is sent to
# it: 3 words on from its delay slot instead of 0x18. The Japanese build
# (0x29bbc8) has the same shape with its own distance, so the run
# slti $v0, $s0, 3; bnez $v0; addiu $v0, $zero, 3 is found in the
# executable where ori $v0, $zero, 0xe8d4 (the 12-digit bound) follows
# 3 words on, and its branch is checked to land on ori $v0, $zero, 0x9502
# (the 10-digit one). The header (WP::CTopBar::DrawMoney, SLES 0x2ad200) draws its
# grey zeros from "0,000,000,000" (0x559108): the PAL lui/addiu pair that
# loads it (0x2ad23c and 0x2ad25c, both lui $a1 on the way to 0x2ad260)
# loads the 12-digit template instead. The Japanese header already loads
# a 12-digit one (SLPM 0x555248).
MONEY_CLAMP_RUN = (0x2A020003, 0x24020003)      # slti $v0, $s0, 3 ... addiu $v0, $zero, 3
MONEY_BOUND_10 = 0x34029502                     # ori $v0, $zero, 0x9502
MONEY_BOUND_12 = 0x3402E8D4                     # ori $v0, $zero, 0xe8d4
MONEY_TO_12 = 3                                 # words from the delay slot to the yen clamp
MONEY_HEADER = ((0x2AD23C, 0x3C050056, 0x3C05003A),  # lui $a1, 0x56 -> 0x3a
                (0x2AD25C, 0x3C050056, 0x3C05003A),
                (0x2AD260, 0x24A59108, 0x24A5F440))  # addiu $a1, $a1, 0x9108 -> 0xf440
MONEY_TEMPLATE_10 = (0x559108, b"0,000,000,000\0")
MONEY_TEMPLATE_12 = (0x39F440, b"000,000,000,000\0")


def plan_wide_money(f, img):
    """Jobs for --mod wide-money: euros and pounds clamped at 12 digits,
    and (PAL) 12 grey zeros in the header."""
    if img.kind != "disc image":
        raise ValueError("wide-money patches the executable, so it needs the whole disc "
                         "image, not %s" % img.kind)
    exe = SLES_FILE if img.port is None else JP_EXE_FILE
    size = img.entry(exe).size
    data = read_raw(f, img, exe, 0, size)
    words = struct.unpack("<%dI" % (size // 4), data[:size // 4 * 4])
    # The run also occurs twice in __ieee754_atan2 and atan2f; only the
    # money clamp has the 12-digit bound 3 words on from the delay slot.
    hits = [i + 1 for i in range(len(words) - 5)
            if words[i] == MONEY_CLAMP_RUN[0] and words[i + 2] == MONEY_CLAMP_RUN[1]
            and words[i + 1] >> 16 == 0x1440 and words[i + 2 + MONEY_TO_12] == MONEY_BOUND_12]
    if len(hits) != 1:
        raise ValueError("wide-money: %d places hold the money clamp's branch in %s, not 1; "
                         "not the retail executable?" % (len(hits), exe))
    at = hits[0]                                # the bnez, as a word index
    held = words[at] & 0xFFFF
    new = bnez(V0, MONEY_TO_12)
    jobs, notes = [], []
    if held == MONEY_TO_12:
        notes.append("note: wide-money: the clamp is already 12 digits")
    elif words[at + 1 + held] != MONEY_BOUND_10:
        raise ValueError("wide-money: %s 0x%x doesn't branch to the 10-digit clamp; "
                         "not the retail executable?" % (exe, at * 4 + EXE_BASE))
    else:
        jobs.append(Job(exe, at * 4, struct.pack("<I", new),
                        "%s 0x%x (euros and pounds clamped at 12 digits)" % (exe, at * 4 + EXE_BASE),
                        "wide-money"))
    if img.port is not None:
        notes.append("note: wide-money: the Japanese header already draws 12 grey zeros")
        return jobs, notes
    for addr, text in (MONEY_TEMPLATE_10, MONEY_TEMPLATE_12):
        if data[addr - EXE_BASE:addr - EXE_BASE + len(text)] != text:
            raise ValueError("wide-money: %s 0x%x doesn't hold %r; not the retail executable?"
                             % (exe, addr, text[:-1].decode()))
    for addr, old, to in MONEY_HEADER:
        h = words[(addr - EXE_BASE) // 4]
        if h == to:
            continue
        if h != old:
            raise ValueError("wide-money: %s 0x%x doesn't hold the expected code; "
                             "not the retail executable?" % (exe, addr))
        jobs.append(Job(exe, addr - EXE_BASE, struct.pack("<I", to),
                        "%s 0x%x (the header's 12 grey zeros)" % (exe, addr), "wide-money"))
    if not jobs:
        return [], ["note: wide-money is already applied"]
    return jobs, notes


# --- the switch table ----------------------------------------------------------

# (name, plan, files it edits, description), in the order they run. A
# target may not write a file a chosen switch edits. editor.py draws one
# box per row.
SWITCHES = (
    ("skip-tutorial", plan_skip_tutorial, [p for p, _ in SKIP_SCRIPTS],
     "Skip the tutorial (for testing)"),
    ("sponsor-negotiation", plan_sponsor_negotiation, [NEGO_FILE],
     "Sponsor negotiation: negotiate with the main sponsor, as in the Japanese release"),
    ("sponsor-rounding", plan_sponsor_rounding, [NEGO_FILE],
     "Sponsor fees: every sponsor's and kit supplier's fee is rounded to the nearest £20,000 (€30,000), "
     "a step the negotiation's money input can reach"),
    ("rival-manager", plan_rival_manager, [SLES_FILE],
     "Rival's manager: the rival gets the manager of its own style"),
    ("press-tendency", plan_press_tendency, [GAME_FILE],
     "Pressing: every level of a player's press tendency counts in matches "
     "(levels 2-4 all acted as 1)"),
    ("match-policy", plan_match_policy, [GAME_FILE],
     "Match: the manager's match policy decides the tactics changes and the computer's "
     "substitutions (they read the selection policy)"),
    ("strong-tactics", plan_strong_tactics, [SLES_FILE],
     "Match: a much stronger club gets the strong clubs' tactics, not the weakest clubs'"),
    ("through-balls", plan_through_balls, [GAME_FILE],
     "Match: the side in slot 1 (one club in each half) plays balls in behind the "
     "defence, as the other side does"),
    ("pattern-repeats", plan_pattern_repeats, [GAME_FILE],
     "Match: a computer club no longer holds the same attack pattern twice, and a "
     "club with too few patterns can't hang match setup"),
    ("pattern-variants", plan_pattern_variants, [GAME_FILE],
     "Match: a computer club plays each attack pattern as the base move "
     "or its alternative, which the retail game never loads"),
    ("basic-combinations", plan_basic_combinations, [GAME_FILE, COMBI_FILE],
     "Match: 11 basic combinations no team draws join their sets, eight of them repaired"),
    ("more-patterns", plan_more_patterns, [GAME_FILE],
     "Balance: clubs try their attack patterns twice as often"),
    ("long-matches", plan_long_matches, [GAME_FILE, NEGO_FILE, SLES_FILE],
     "Balance: 3D matches last 6 real minutes (3-minute halves), and a simulated match "
     "plays two attacks in each long stretch of normal time, 14 in all"),
    ("sim-ratings", plan_sim_ratings, [NEGO_FILE],
     "Balance: a simulated match rates its players as a 3D match does, from 4.0 to 9.0 "
     "in half points, and from a base 0.6 lower"),
    ("goal-limit", plan_goal_limit, [SLES_FILE],
     "Match: the result counts every goal of a side that scores more than nine, where the "
     "retail game records 10-9 as 9-9"),
    ("force-patterns", plan_force_patterns, [GAME_FILE],
     "Match: attack patterns are tried ten times as often, anywhere on the pitch, with no roll "
     "(for testing)"),
    ("dribble-touchline", plan_dribble_touchline, [GAME_FILE],
     "Match: a dribble stays 3 m inside the lines, so a throw-in's "
     "receiver no longer pushes the ball straight out"),
    ("backward-runs", plan_backward_runs, [GAME_FILE],
     "Match: a player with the ball no longer dribbles back from the attacking third, and one "
     "with no room past his man shields the ball, not running at his own goal"),
    ("reach-ball", plan_reach_ball, [GAME_FILE],
     "Match: a player with the ball goes to it when it lies still out of his reach, "
     "not standing, shielding or circling beside it"),
    ("marker-recover", plan_marker_recover, [GAME_FILE],
     "Match: a defender who loses the man he marks finds him again after about 3 seconds, "
     "not only when the ball reaches the man"),
    ("helper-steps-up", plan_helper_steps_up, [GAME_FILE],
     "Match: when the defender closing down the ball carrier is beaten, one already "
     "helping beside him can take over"),
    ("onside-runs", plan_onside_runs, [GAME_FILE],
     "Match: a forward who strays offside waits level with the last defender, not half a "
     "metre past him"),
    ("chase-nearest", plan_chase_nearest, [GAME_FILE],
     "Match: a pass that runs past its receiver is chased by the "
     "team-mate who reaches it first (0.3 s sooner), not the receiver across the pitch"),
    ("computer-subs", plan_computer_subs, [GAME_FILE],
     "Substitutions: a computer side takes off its tired players, stamina "
     "counting as its weights intend, and a lightly injured player first"),
    ("national-cups", plan_national_cups, [SCHEDULE_FILE, STATION_FILE, LIST_FILE] + LIST_PACKS,
     "National cups a turn earlier, so the World National Cup's results can be viewed"),
    ("league-balance", plan_league_balance, [COMPE_FILE],
     "League schedules: no club plays more than two games running at home or away"),
    ("camp-types", plan_camp_types, [CAMP_LIST_FILE],
     "Training camps: each camp trains and checks its themes as its own type"),
    ("camp-cities", plan_camp_cities, [CAMP_LIST_FILE, CAMP_EXPLANE_FILE],
     "Training camps: Liverpool, Manchester and five more English camps in their own towns"),
    ("camp-santiago", plan_camp_santiago, [CAMP_EXPLANE_FILE],
     "Training camps: Santiago's camp gets its description"),
    ("camp-clubs", plan_camp_clubs, [NEGO_FILE],
     "Training camps: Canberra's last two clubs appear in its list"),
    ("drill-names", plan_drill_names, [MES_FILE] + DRILL_PACKS,
     "Training: drills 75-86 show their own names (PAL's were one early, with a jackknife)"),
    ("match-aptitudes", plan_match_aptitudes, [TRAINING_FILE] + TRAINING_PACKS,
     "Matches: full backs, centre backs, side and attacking midfielders learn their "
     "position from matches too (the growth table had their aptitudes swapped)"),
    ("rapid-improvements", plan_rapid_improvements, [SLES_FILE],
     "Growth: a rapid improvement raises full backs, centre backs, side and attacking "
     "midfielders in their own position's abilities (the table had them swapped)"),
    ("injury-value", plan_injury_value, [SLES_FILE],
     "Injuries: an 18-month injury can't come out as short as a light one "
     "(kind 6's value 1600 -> 16001)"),
    ("injury-row", plan_injury_row, [SLES_FILE],
     "Injuries: a player of 35 or more at full fatigue reads the last row of the "
     "injury tables, not the bytes after them"),
    ("vpf-styles", plan_vpf_styles, [SAVE_FILE],
     "Virtua Pro Football import: an edit player's best play styles come in "
     "(the import's sort never sorted)"),
    ("vpf-positions", plan_vpf_positions, [SAVE_FILE],
     "Virtua Pro Football import: an edit player no longer comes in able to "
     "keep goal (two empty positions were stored as GK)"),
    ("player-editor", plan_player_editor,
     [SAVE_FILE, PLAYER_EDITOR_NO_FILE, MES_FILE, CALLNAMES_CODE_FILE, CALLNAMES_SOUND_FILE],
     "Player editor: whatever VPF Import is set to, the year start offers to make an "
     "edit player in the game's own editor, and No to loading a VPF player builds one "
     "from scratch, as in the Japanese release; the commentary calls him by a "
     "name chosen from the 2,077 it speaks; needs --copies"),
    ("import-legends", plan_import_legends, [IMPORT_LEGENDS_FILE],
     "Player editor: a Virtua Pro Football player whose name, nation and position "
     "match a legend's becomes that legend, as a player built from scratch does"),
    ("team-stats", plan_team_stats, [NEGO_FILE, SLES_FILE, MES_FILE],
     "Information menu: a Team Stats heading shows your club status and its limit, your "
     "status rank, your club rank, your popularity rank and its limit, your world ranking "
     "points and the difficulty, each with what it means (needs --copies)"),
    ("player-popularity", plan_player_popularity, [SLES_FILE, PAGE_FILE],
     "Player details: the second page shows the home and overseas popularity of the players "
     "in your squad (needs --copies)"),
    ("legend-accents", plan_legend_accents, [LEGEND_FOLD_FILE, SLES_FILE],
     "Player editor: a legend's name matches whatever case its accented letters are typed in "
     "(Luís, LUÍS), not only small (PAL release)"),
    ("season-status", plan_season_status, [SLES_FILE],
     "Season tickets: bigger clubs sell more of them, as the status bands intend "
     "(every club over 10,000 status was stuck at the second band)"),
    ("pr-cycle", plan_pr_cycle, [SLES_FILE],
     "PR events: the business cycle changes their chance as its table intends "
     "(an average economy took 10% off every event)"),
    ("preseason-repeats", plan_preseason_repeats, [SLES_FILE],
     "Pre-season matches: the list of clubs to play has no club twice "
     "(a slot with no new club was filled with the list's first club again)"),
    ("rested-clubs", plan_rested_clubs, [SLES_FILE],
     "Fatigue: computer clubs' players tire no more than a squad on auto-rest "
     "(at most 500, as auto-rest level 3; it grew all season, to about 870 by June)"),
    ("mobile-site", plan_mobile_site, [SLES_FILE],
     "PR events: the cut Renew Mobile Site can be booked again (from 2010-11, like "
     "Renew Home Page)"),
    ("overseas-pop", plan_overseas_pop, [SLES_FILE],
     "Popularity: a rank-2 player from a region no longer makes your popularity there "
     "grow ten times as fast (10.8 -> 1.08)"),
    ("cup-last16", plan_cup_last16, [SLES_FILE],
     "Popularity: reaching the European Club Cup's last 16 earns points, its last 32 "
     "no longer does"),
    ("facility-tiers", plan_facility_tiers, [COMMON_FILE, STATION_FILE],
     "Harder economy: bigger stadiums, club houses and grounds cost much more to build "
     "and keep up; other facilities twice as much"),
    ("wider-tickets", plan_wider_tickets, [NEGO_FILE, SLES_FILE],
     "Harder economy: ticket prices up to £80, with crowds falling off above £50"),
    ("dearer-ads", plan_dearer_ads, [NEGO_FILE, SLES_FILE],
     "Harder economy: advertising buys half as much per pound, up to £10M a season"),
    ("sponsor-fees", plan_sponsor_fees, [NEGO_FILE],
     "Harder economy: sponsor fees over £2M keep only half of the rest"),
    ("tv-fees", plan_tv_fees, [NEGO_FILE],
     "Harder economy: TV offers over £2M keep only half of the rest"),
    ("season-demand", plan_season_demand, [SLES_FILE],
     "Harder economy: half as many fans buy season tickets"),
    ("injury-odds", plan_injury_odds, [SLES_FILE],
     "Balance: injuries of six months or longer about twice as common, rested players too"),
    ("fresh-clubs", plan_fresh_clubs, [],
     "Balance: computer clubs' players stay fresh all season (fatigue at most 100, as "
     "auto-rest level 1; turns on rested-clubs)"),
    ("injury-lines", plan_injury_lines,
     [SLES_FILE, MES_FILE] + sum(INJURY_TEXT_PACKS.values(), []),
     "Injuries: the cut \"two months\" and \"nine months\" condition lines come back"),
    ("salesman-items", plan_salesman_items, [SLES_FILE],
     "Salesman: the spikes and the headphones do what they say"),
    ("salesman-coach", plan_salesman_coach, [NEGO_FILE, EVENT_FILE] + EVENT_PACKS,
     "Salesman: the special coach teaches the attack patterns for 8 turns (its saved flag "
     "would stay set on the retail disc, so full and max only)"),
    ("cut-scenes", plan_cut_scenes, [NEGO_FILE, SLES_FILE, EVENT_FILE, MES_FILE],
     "Events: scenes cut before release play again, with new records after the retail "
     "382: the secretary's notice that June ends the season, her tour of the Facilities Dept., "
     "one notice for two or three players hurt at once, an agent who remembers you, and a player "
     "back from losing a final or from qualifiers his nation came through (needs --copies)"),
    ("training-plan", plan_training_plan, [NEGO_FILE, SLES_FILE],
     "Training: the coach's plan has a row for each training policy (man-marking, physical, "
     "formation, condition and match practice got the next name's row)"),
    ("overseas-bases", plan_overseas_bases, [SIM_FILE] + LIST_PACKS,
     "Balance: overseas bases, their investment and upkeep cost twice as much"),
    ("transfer-fees", plan_transfer_fees_all, [SLES_FILE],
     "Balance: transfer fees twice as high, up to £250M, and dearer by player rank: the lowest "
     "ranks at the retail price, the next at 1.5x, then up to the best at 6x"),
    ("slow-reputation", plan_slow_reputation, [SLES_FILE],
     "Balance: club status (reputation) is slow to earn and quick to lose: gains halved, "
     "losses dearer, each year end takes some, and the rival keeps its highest club rank"),
    ("full-growth", plan_full_growth, [SLES_FILE],
     "Balance: your players can grow to their full ability cap (not 87% of it), a growth "
     "spurt can take them past it, and the top clubs play up to their full strength late on"),
    ("real-levels", plan_real_levels, [PB_EU_FILE, SLES_FILE],
     "Balance: the real players are as good as the made-up greats, the best rising most and "
     "nobody falling, and 80 play in their real position (PAL)"),
    ("top-flight-floor", plan_top_flight, [RANK_FILE],
     "Even balance: a first division's bottom clubs keep a higher club rank (31-14 in the UEFA ranking's "
     "top three leagues, 30-13 in the next three), so a promoted club is less likely to go straight back "
     "down (LMASTER full and max)"),
    ("start-bottom", plan_start_bottom, [NEGO_FILE],
     "Even balance: a new club starts at the foot of the world ranking (441st, 459th with "
     "the third tier), then climbs by its points (LMASTER full and max)"),
    ("third-tier", plan_third_tier,
     [SLES_FILE, SAVE_FILE, NEGO_FILE, DISC + "DLL/YRSTPRG.REL", OTEAM_FILE, MES_FILE, RANK_FILE]
     + list(TIER_UID_FILES),
     "LMASTER full: a third tier under each second division, shown in the Information menu; "
     "last place down, the tier's winner up, the game over after one season last; new saves; "
     "needs --copies"),
    ("fanbase", plan_fanbase, [SLES_FILE, NEGO_FILE],
     "Balance: a bigger fanbase sells more merchandise and draws more fans and TV money"),
    ("merch-costs", plan_merch_costs, [NEGO_FILE],
     "Balance: merchandise stock costs half its price to make, with bulk discounts of 20% at most"),
    ("pr-costs", plan_pr_costs, [SLES_FILE],
     "Balance: PR events cost twice as much"),
    ("camp-costs", plan_camp_costs, [NEGO_FILE],
     "Balance: training camps cost twice as much"),
    ("tour-costs", plan_tour_costs, [NEGO_FILE],
     "Balance: tours cost three times as much"),
    ("retail-text", plan_retail_text, [MES_FILE] + RETAIL_COPY_PACKS,
     "Text: the Game Over conditions for Spain and the Netherlands name their own leagues, "
     "the Spanish intro's 216 clubs are 26, AL-Hyde is Al-Hyde, and a youth candidate's "
     "second comment rates charisma, not potential"),
    ("owner-pronouns", plan_owner_text, [MES_FILE] + OWNER_PACKS,
     "Text: the game speaks of you, the club owner, as they/them in all five languages "
     "(no he or his, no Mr., Herr, Signor or Cher, no masculine forms for you)"),
    ("nexxus-rival", plan_nexxus_rival, [SLES_FILE, MES_FILE] + STATIONMES,
     "Rival: the rival club and its owner are both called The FRC "
     "(lmaster-max-nexxus, for Nexxus's streams; PAL)"),
    ("nexxus-arena", plan_nexxus_arena, [SLES_FILE],
     "Arena: your stadium is Nexxus Drako Multimedia Arena "
     "(lmaster-max-nexxus, for Nexxus's streams; PAL)"),
    ("nexxus-commentator", plan_stream_name, [MES_FILE, STREAM_NAME_COPY],
     "Commentator: the English match commentator is credited as Nexxus Drako, "
     "not Alan Green (lmaster-max-nexxus, for Nexxus's streams)"),
    ("real-names", plan_real_names, [MES_FILE, PB_EU_FILE, PB_JP_FILE],
     "Names: every league, competition, club, stadium and national team under its "
     "real name of the era, in five languages, and Bayern's keeper as Oliver Kahn; "
     "needs --copies"),
    ("own-stadium", plan_own_stadium, [SLES_FILE],
     "Names: your club's stadium is named after you (\"<your name> Stadium\"), not your city"),
    ("special-stadium", plan_special_stadium,
     [COMMON_FILE, STATION_FILE, STADIUM_DATA_FILE] + STADIUM_DATA_PACKS,
     "Stadiums: the Special stadium holds 100,000, not 110,000"),
    ("real-grounds", plan_real_grounds,
     [SIM_FILE, STADIUM_DATA_FILE, BUILD_STADIUM_FILE] + LIST_PACKS + STADIUM_DATA_PACKS,
     "Stadiums: every club plays at a ground of its real 2005-06 size (to 5,000), with a "
     "look to fit (the biggest bowl only for 80,000 and up), clubs of one size varied"),
    ("sponsor-boards", plan_sponsor_boards, [BUILD_STADIUM_FILE],
     "Stadiums: every ground's advert boards drawn afresh from the 200 sponsors, so "
     "they vary, the bigger grounds showing the bigger sponsors"),
    ("moving-boards", plan_moving_boards, [BUILD_STADIUM_FILE],
     "Club: the moving advert board bought at an earlier ground shows at the last ground "
     "too (its boards are the plain ones, as at the level before, not the LCD set)"),
    ("crest-layers", plan_crest_layers, [EMBLEM_TBB_FILE],
     "Crest editor: layer keys 4-11 of three crest samples' second layer are found again "
     "(a byte slip in their tables hid them)"),
    ("club-kits", plan_club_kits, [SLES_FILE, UNIFORM_FILE, CEDIT_FILE] + UNIFORM_PACKS,
     "Clubs: every club's kit shows a main sponsor and a kit supplier, drawn again every "
     "season (a club's sponsor from its tier's slice of the 199 main sponsors sorted by fee, so "
     "the stronger clubs carry the bigger ones); the Italian, Spanish and Dutch clubs lose "
     "their licensed kits for generated ones; every computer club changes kits whenever its "
     "era changes, to one of the seven kit suppliers (the better clubs the better ones); and "
     "the kits follow a standard in every era: front and shorts numbers, emblems, collars and "
     "number designs varied, number colours and the captain's band that show, real keeper "
     "kits, and the club-creation presets starting with numbers and emblems on (with the "
     "third tier and club-eras, the third tier's clubs too; LMASTER classic, full and max)"),
    ("club-eras", plan_club_eras, [SLES_FILE],
     "Clubs: every computer club changes manager every 3 seasons, a third of the clubs each "
     "year, the better clubs getting the better managers and every club one of its own; the "
     "manager's tactics and formations come with him (with the third tier and club-kits, the "
     "third tier's clubs too; LMASTER classic, full and max)"),
    ("sponsor-eras", plan_sponsor_eras, [NEGO_FILE, SLES_FILE, MES_FILE],
     "Sponsors: each sponsor's operation rating changes every 3 seasons, a third of the "
     "sponsors each year, one step better or worse or the same; the descriptions drop their "
     "sentences on the operation (LMASTER classic, full and max)"),
    ("sponsor-offers", plan_sponsor_offers, [NEGO_FILE, SLES_FILE],
     "Balance: once your club has a world ranking position, the sponsors offered to you "
     "(main and sub alike) come from the band of that position, eight equal slices, not from "
     "your status (LMASTER max)"),
    ("sponsor-shuffle", plan_sponsor_shuffle, [NEGO_FILE, SLES_FILE],
     "Sponsors: the list the sponsors offered to you are drawn from is shuffled whole, not by "
     "20 swaps, so the same sponsors don't come up again and again (LMASTER classic, full and max)"),
    ("world-standing", plan_world_standing, [NEGO_FILE, SLES_FILE],
     "Balance: once your club has a world ranking position, it stands in for your status in "
     "the scouts' searches, the Transfer List's band, the players who will join "
     "you and the PR events' bonus for a top club (LMASTER max)"),
    ("transfer-stars", plan_transfer_stars, [SLES_FILE],
     "Balance: on the Transfer List the biggest clubs can see free agents and out-of-plan players up to "
     "the best (ranks 12-15 never showed), and smaller clubs see fewer good ones: the bands' "
     "tops become 3, 5, 7, 9, 11, 13 and 15, not 5 to 11 "
     "(LMASTER max)"),
    ("nexxus-sponsors", plan_nexxus_sponsors, [NEGO_FILE, SLES_FILE, GAME_FILE],
     "Easter egg: two new main sponsors, Nexxus Drako Multimedia (233) and Nexxus Drako "
     "Gaming (234), with their logos, boards at your own ground and a discount (50% as your "
     "main sponsor, 30% as a sub) on an audio room (233) or a club base's set-up in Oceania (234) "
     "(PAL and Japanese release; needs --logos <LMASTER-Mod's logos folder>, --copies and --dat)"),
    ("realism", plan_realism, REALISM_FILES,
     "Graphics: LMAST Realism's crests and match pictures in the texture packs, and a "
     "2 px transparent edge on the licensed crests; needs --realism <pack folder>, "
     "--copies and --dat"),
    ("modern-font", plan_modern_font, [SLES_FILE, FONT_FILE] + FONT_JP_FILES,
     "Graphics: the game's main text in Roboto Condensed, and on the Japanese release the "
     "kana and kanji in Noto Sans JP (needs --font <file>; the Japanese release also "
     "--font-jp <file>)"),
    ("modern-badges", plan_modern_badges, [SLES_FILE] + BADGE_PACKS,
     "Graphics: the position, staff, captain and set-piece badges in Roboto Condensed, "
     "and the player's detail page showing his database main position "
     "in detail (LSB, RWB ...; FB, WB, SM or WG when he plays both sides) "
     "(PAL and Japanese release; needs --font <file>, --copies and --dat)"),
    ("wide-money", plan_wide_money, [SLES_FILE],
     "Graphics: money shows up to 12 digits in euros and pounds (999,999,999,999, "
     "not 9,999,999,999), with 12 grey zeros in the header"),
    ("title-banner", plan_title_banner, TITLE_PACKS,
     "Title screen: a banner names the LMASTER Mod, its version and its edition (PAL and "
     "Japanese release; needs --font <file>)"),
    ("credits", plan_credits, [MES_FILE],
     "Credits: the roll after an ending names LMAST Reverse's contributors (CONTRIBUTORS.md) "
     "and Ko-fi supporters (SPONSORS.md) after the retail credits (PAL and Japanese release)"),
    ("intro", plan_intro, [ACROBATA_FILE],
     "Intro: the screens before the title name the LMASTER Mod, carry the Acknowledgement of "
     "Country, queer by design, the disclaimer and the credits (PAL and Japanese release; "
     "needs --font <file> and the NDM logo of --logos)"),
    ("launcher", plan_launcher, [LAUNCHER[0], LAUNCHER_YRST[0], TESTPRG_FILE, DISC + "DLL/CEDITPRG.REL"],
     "Debug menu: boot into the developers' launcher of test modules and viewers; its CSE TEST "
     "shows the credits roll and no longer waits for the French Club Cup, PLAYER CONTRACT "
     "and PLAYER EDIT get their overlay, and GAME and BC TEST play a VS mode match"),
    ("mod-saves", plan_mod_saves, [SLES_FILE],
     "Separate saves: careers to BESLES-54151-F (M with a difficulty switch), VS data to "
     "-V, which the original game "
     "never opens"),
)
SWITCH_NAMES = [s[0] for s in SWITCHES]

# Switches that also edit a target's own bytes, so that a file both write
# (a league build's SCHEDULE_SYSTEM.PAC) takes the switch's change: name ->
# (hook(file, data) -> data, the files it applies to, other files the switch
# then leaves to the target's --copies). The plan is called with the files
# targets wrote, and those others, as `adopted`.
TARGET_HOOKS = {"national-cups": (target_national_cups, [SCHEDULE_FILE, LIST_FILE],
                                  [STATION_FILE] + LIST_PACKS),
                "league-balance": (target_league_balance, [COMPE_FILE], []),
                "camp-types": (target_camp_types, [CAMP_LIST_FILE], []),
                "camp-cities": (target_camp_cities, [CAMP_LIST_FILE, CAMP_EXPLANE_FILE], []),
                "camp-santiago": (target_camp_santiago, [CAMP_EXPLANE_FILE], []),
                "crest-layers": (target_crest_layers, [EMBLEM_TBB_FILE], []),
                "drill-names": (target_drill_names, [MES_FILE], DRILL_PACKS),
                "match-aptitudes": (target_match_aptitudes, [TRAINING_FILE], TRAINING_PACKS),
                "injury-lines": (target_injury_lines, [MES_FILE],
                                 sum(INJURY_TEXT_PACKS.values(), [])),
                "overseas-bases": (target_overseas_bases, [SIM_FILE], LIST_PACKS),
                # The retail fixes before the tier's text, which finds them in
                # place; the real names last, over the tier's sentences too.
                "credits": (target_credits, [MES_FILE], []),
                "top-flight-floor": (target_top_flight, [RANK_FILE], []),
                "intro": (target_intro, [ACROBATA_FILE], []),
                "retail-text": (target_retail_text, [MES_FILE],
                                RETAIL_COPY_PACKS),
                "third-tier": (target_tier_text, [MES_FILE], []),
                "real-levels": (target_real_levels, [PB_EU_FILE], []),
                "real-names": (target_real_names, [MES_FILE, PB_EU_FILE, PB_JP_FILE], []),
                "player-editor": (target_player_editor, [MES_FILE], []),
                "team-stats": (target_team_stats, [MES_FILE], []),
                "player-popularity": (target_player_popularity, [PAGE_FILE], []),
                "cut-scenes": (target_cut_scenes, [MES_FILE], []),
                # The coach's follow-up, when cut-scenes writes the event table whole.
                "salesman-coach": (target_salesman_coach, [EVENT_FILE], EVENT_PACKS),
                # After real-names and the tier's text: its rows hold no names.
                "owner-pronouns": (target_owner_text, [MES_FILE], OWNER_PACKS),
                "nexxus-commentator": (target_stream_name, [MES_FILE], [STREAM_NAME_COPY]),
                "nexxus-rival": (target_rival_owners, [MES_FILE], STATIONMES),
                "special-stadium": (target_special_stadium, [COMMON_FILE, STADIUM_DATA_FILE],
                                    [STATION_FILE] + STADIUM_DATA_PACKS),
                "real-grounds": (target_real_grounds,
                                 [SIM_FILE, STADIUM_DATA_FILE, BUILD_STADIUM_FILE],
                                 LIST_PACKS + STADIUM_DATA_PACKS),
                "sponsor-boards": (target_sponsor_boards, [BUILD_STADIUM_FILE], []),
                "moving-boards": (target_moving_boards, [BUILD_STADIUM_FILE], []),
                "club-kits": (target_random_sponsors, [UNIFORM_FILE], UNIFORM_PACKS),
                # After real-names: it drops the descriptions' last sentences, whatever
                # the names before them.
                "sponsor-eras": (target_sponsor_eras, [MES_FILE], []),
                # Last: its names and descriptions are new entries, and its logos go on
                # LMAST Realism's packs (realism writes them first).
                "nexxus-sponsors": (target_nexxus_sponsors, [MES_FILE] + NEXXUS_FILES, [])}
# Hooks of switches whose plan leaves the Japanese release alone: the edit is to PAL's messages, which a
# Japanese MES.PAC doesn't have (487:1204), so the hook must not run on it either.
PAL_ONLY_HOOKS = ("retail-text", "player-editor", "nexxus-commentator", "nexxus-rival",
                  "real-levels")
# Hooks that edit each release's own text, so they take whether the image is Japanese.
HOOKS_WITH_PORT = ("owner-pronouns", "team-stats", "cut-scenes")
# Hooks that also take the file as DAT holds it (or the image, without
# --dat), to keep the target's own edits row by row.
HOOKS_WITH_OLD = ("real-grounds", "sponsor-boards", "moving-boards", "club-kits")

# One switch per feature: parts that need each other are one switch
# (DOC/LMASTER_MOD.md#the-switch-levels). The tables below list the
# switches that need another switch (none now), that write whole files
# (file_<switch>(f, img, dat) -> [(target, data)]), whose files have
# PRELOAD copies the game loads instead (--copies), that turn on others
# (a bigger save needs saves of its own), and old names.
SWITCH_NEEDS = {}
SWITCH_FILES = {"third-tier": file_third_tier, "real-names": file_real_names,
                "real-levels": file_real_levels,
                "realism": file_realism, "modern-font": file_modern_font,
                "title-banner": file_title_banner, "player-editor": file_player_editor,
                "nexxus-sponsors": file_nexxus_sponsors, "modern-badges": file_modern_badges,
                "launcher": file_launcher, "team-stats": file_team_stats,
                "player-popularity": file_player_popularity,
                "cut-scenes": file_cut_scenes}
SWITCH_COPIES = ("third-tier", "real-names", "realism", "player-editor", "nexxus-sponsors",
                 "modern-badges", "team-stats", "player-popularity", "cut-scenes")
# Switches whose plan writes no bytes (their files are all whole files above).
WHOLE_FILES_ONLY = ("realism",)
REROLL_NEEDS = {"fixtures": "league-balance", "sponsors": "club-kits", "kits": "club-kits",
                "managers": "club-eras"}         # --reroll's names: the switch that draws them
SWITCH_IMPLIES = {"third-tier": ("mod-saves",), "fresh-clubs": ("rested-clubs",)}
SWITCH_ALIASES = {name: "third-tier" for name in ("save-expand", "tier-clubs", "tier-lists",
                                                  "tier-uids", "one-season-end", "tier-menu")}
# Merged on 2026-11-19: switches that needed each other are one switch (the
# alias builds the whole merged switch, so an old build line that named only
# part of it now gets all of it). tier3-eras is no switch: the eras take the
# third tier's clubs when third-tier, club-eras and club-kits are all on, so
# its old name stands for club-eras, which every build that held it also held.
SWITCH_ALIASES.update({name: "club-kits" for name in ("random-sponsors", "kit-eras", "kit-standards",
                                                       "sponsor-tiers")})
SWITCH_ALIASES.update({"fee-tiers": "transfer-fees", "tier3-eras": "club-eras"})
# The switch levels: editions are made of groups, groups of switches, and
# --mod takes a name of any level. A group holds features that each work
# alone; every switch is in exactly one group. The test tools are a group
# of their own, in no edition; nexxus-streams is only in lmaster-max-nexxus.
# editor.py's Build tab draws this tree.
GROUPS = (       # (name, title, switches)
    ("training-fixes", "Training fixes",
     ("camp-types", "camp-cities", "camp-santiago", "camp-clubs", "drill-names",
      "match-aptitudes", "rapid-improvements",
      "salesman-items", "training-plan")),
    ("injury-fixes", "Injury fixes", ("injury-value", "injury-row")),
    ("club-fixes", "Club fixes",
     ("season-status", "pr-cycle", "overseas-pop", "cup-last16", "moving-boards",
      "rested-clubs", "crest-layers", "sponsor-rounding", "preseason-repeats")),
    ("match-fixes", "Match and import fixes",
     ("rival-manager", "press-tendency", "computer-subs", "match-policy", "strong-tactics",
      "through-balls", "dribble-touchline", "chase-nearest", "pattern-repeats",
      "pattern-variants", "basic-combinations", "vpf-styles", "vpf-positions",
      "goal-limit")),
    ("text-fixes", "Text fixes", ("retail-text", "owner-pronouns")),
    ("harder-economy", "Harder economy",
     ("facility-tiers", "wider-tickets", "dearer-ads", "sponsor-fees", "tv-fees",
      "season-demand")),
    ("balance", "Balance",
     ("injury-odds", "overseas-bases", "transfer-fees", "slow-reputation",
      "fanbase", "merch-costs", "pr-costs", "camp-costs", "tour-costs", "fresh-clubs",
      "sponsor-offers", "world-standing", "transfer-stars", "full-growth", "more-patterns",
      "long-matches", "sim-ratings", "real-levels", "backward-runs", "reach-ball",
      "marker-recover", "helper-steps-up", "onside-runs")),
    ("even-balance", "Even balance", ("start-bottom", "top-flight-floor")),
    ("leagues", "Leagues", ("league-balance", "national-cups", "third-tier")),
    ("restorations", "Restored content", ("injury-lines", "sponsor-negotiation", "mobile-site")),
    ("names", "Real names", ("real-names", "own-stadium")),
    ("stadiums", "Stadiums", ("real-grounds", "sponsor-boards")),
    ("stadium-capacity", "Stadium capacity", ("special-stadium",)),
    ("graphics", "Graphics", ("realism", "modern-font", "modern-badges", "wide-money")),
    ("eras", "Club and sponsor eras", ("club-eras", "club-kits", "sponsor-eras")),
    ("players", "Edit players", ("player-editor", "import-legends", "legend-accents")),
    ("information", "Information menu", ("team-stats", "player-popularity")),
    ("full-fixes", "Fixes for separate saves", ("salesman-coach",)),
    ("cut-scenes", "Restored scenes", ("cut-scenes",)),
    ("title-screen", "Title screen", ("title-banner", "credits", "intro")),
    ("saves", "Separate saves", ("mod-saves",)),
    ("easter-eggs", "Easter eggs", ("nexxus-sponsors",)),
    ("sponsor-variety", "Sponsor variety", ("sponsor-shuffle",)),
    ("test-tools", "Test tools", ("skip-tutorial", "launcher", "force-patterns")),
    ("nexxus-streams", "Nexxus Drako streams", ("nexxus-commentator", "nexxus-rival", "nexxus-arena")),
)
# LMASTER lite is the bug fixes and the restorations of cut content (Nexxus's
# rule, 2026-11-21): nothing that changes the balance, the look or the schedules,
# and nothing that touches what a retail career in progress holds, so a career
# carries on under it as on the retail disc; and since 2026-12-05 the other way
# too: a career saved under lite loads and plays on the retail disc, so no lite
# switch stores what the retail game can't handle (a fix that does goes in
# full-fixes, as salesman-coach did). LMASTER classic adds to lite every
# group that keeps a career's save as the retail game has it, both ways:
# the real names, the stadiums, the graphics, the club eras and the edit
# players (DOC/SAVE_SAFE_EDITION_PLAN.md, Nexxus's plan, 2026-12-05). A
# later switch that is safe both ways goes in classic by default.
# LMASTER full adds the leagues
# (the third tier, which changes the schedules, and the national cups' turns),
# the Special stadium's capacity, the special coach's fix, its own saves and
# the even-balance group (the balance switches that only even out the retail
# game, Nexxus's choice, 2026-12-13);
# LMASTER max adds the difficulty groups to it (Nexxus's split, 2026-10-27).
# Full and max save careers under their own letters (SAVE_LETTERS), so neither
# mixes with the retail game's.
LITE_GROUPS = ("training-fixes", "injury-fixes", "restorations", "club-fixes", "match-fixes",
               "text-fixes", "title-screen")
CLASSIC_GROUPS = LITE_GROUPS + ("names", "stadiums", "graphics", "eras", "players",
                               "sponsor-variety", "information")
FULL_GROUPS = CLASSIC_GROUPS + ("leagues", "stadium-capacity", "full-fixes", "saves",
                                "easter-eggs", "even-balance", "cut-scenes")
DIFFICULTY_GROUPS = ("harder-economy", "balance")
EDITIONS = (     # (name, title, groups)
    ("lmaster-lite", "LMASTER lite (fixes and restorations)", LITE_GROUPS),
    ("lmaster-classic", "LMASTER classic (lite, names, stadiums, graphics, eras; retail saves)",
     CLASSIC_GROUPS),
    ("lmaster-full", "LMASTER full (lite, third tier, names, graphics, eras; F saves)",
     FULL_GROUPS),
    ("lmaster-max", "LMASTER max (full and the difficulty groups; M saves)",
     FULL_GROUPS + DIFFICULTY_GROUPS),
    ("lmaster-max-nexxus", "LMASTER max for Nexxus Drako streams (max and nexxus-streams; M saves)",
     FULL_GROUPS + DIFFICULTY_GROUPS + ("nexxus-streams",)),
)
GROUP_SWITCHES = {name: switches for name, _, switches in GROUPS}
EDITION_GROUPS = {name: groups for name, _, groups in EDITIONS}
# Every name --mod takes for several switches at once.
SWITCH_GROUPS = dict(GROUP_SWITCHES)
SWITCH_GROUPS.update((name, sum((GROUP_SWITCHES[g] for g in groups), ()))
                     for name, groups in EDITION_GROUPS.items())
SWITCH_GROUPS["lmaster"] = SWITCH_GROUPS["lmaster-lite"]     # the name before the split
assert sorted(sum(GROUP_SWITCHES.values(), ())) == sorted(SWITCH_NAMES), \
    "every switch belongs to exactly one group"
DIFFICULTY = set(sum((GROUP_SWITCHES[g] for g in DIFFICULTY_GROUPS), ()))


def edition_letter(mods):
    """The career save letter --mod-saves writes for the switches `mods`:
    max's with any difficulty switch, full's without; the randomizer's
    with --run."""
    if run_string:
        return SAVE_LETTERS["random"]
    return SAVE_LETTERS["max" if DIFFICULTY & set(mods) else "full"]


def implied(names):
    """`names` with the switches they turn on (SWITCH_IMPLIES)."""
    out = set(names)
    for name in list(out):
        out.update(SWITCH_IMPLIES.get(name, ()))
    return out


def parse_mods(values):
    """The switch names in --mod values ('a,b'; edition and group names allowed)."""
    out = set()
    for v in values:
        for name in filter(None, v.lower().split(",")):
            name = SWITCH_ALIASES.get(name, name)
            if name in SWITCH_GROUPS:
                out.update(SWITCH_GROUPS[name])
            elif name in SWITCH_NAMES:
                out.add(name)
            else:
                raise SystemExit("--mod %s: no such switch (%s)" % (
                    name, ", ".join(SWITCH_NAMES + sorted(SWITCH_GROUPS))))
    return implied(out)


def mod_names(switches):
    """The shortest --mod names for the set `switches` (with what they
    imply): the biggest edition it holds, then whole groups, then single
    switches, each in table order. parse_mods(mod_names(s)) == implied(s)."""
    left = implied(switches)
    out = []
    for name, _, groups in sorted(EDITIONS, key=lambda e: -len(e[2])):
        if set(SWITCH_GROUPS[name]) <= left:
            out.append(name)
            left -= set(SWITCH_GROUPS[name])
            break
    for name, _, members in GROUPS:
        if left and set(members) <= left:
            out.append(name)
            left -= set(members)
    return out + [name for name in SWITCH_NAMES if name in left]


def rebuild_entry_targets(img, index, image, pairs):
    """Entry targets of self-describing archives outside PRELOAD that change
    size become one whole-archive target per archive: the archive as the
    image holds it, rebuilt with pac.build_binpac around the new entries.
    Its header then reaches its .HED copies (--copies), the file moves if
    it needs more sectors, and an archive the executable indexes
    (EXE_INDEXED) gets that index rewritten."""
    import pac
    groups, out = {}, []
    for target, src, data in pairs:
        if "#" in target:
            u = index.resolve(target) if index is not None else None
            if u is not None and u.kind == "entry" and not repackable(u.file) and                     len(data) != u.size:
                groups.setdefault(norm(u.file), (u.file, []))[1].append((u, src, data))
                continue
        out.append((target, src, data))
    whole = {norm(resolve_target(img, index, t)[0]) for t, _, _ in out if "#" not in t}
    with open(image, "rb") as f:
        for key, (file, edits) in groups.items():
            if key in whole:
                raise SystemExit("%s: written whole and as single entries in the same run; "
                                 "patch one or the other" % file)
            cur = read_at(f, img, file, 0, img.entry(file).size)
            try:
                h, blobs = pac.binpac_blobs(cur)
            except (ValueError, struct.error):
                raise SystemExit("%s isn't a self-describing archive, so %s can't change "
                                 "size" % (file, edits[0][0].label))
            for u, src, data in edits:
                blobs[u.index] = data
            new = pac.build_binpac(cur[:h.header_size], blobs)
            out.append((file, "%s rebuilt around %s" % (file, ", ".join(
                "%s (%s)" % (u.label, src) for u, src, _ in edits)), new))
    return out


def resolve_target(img, index, target):
    """(file, offset in file, size, label) for 'PATH' or 'PATH#entry'."""
    if "#" in target:
        if index is None:
            raise SystemExit("%s: archive entries need the DAT index (--dat)" % target)
        u = index.resolve(target)
        return u.file, u.off, u.size, u.label
    e = img.entry(target)
    return e.path, 0, e.size, e.path


def read_at(f, img, file, off, size):
    """`size` bytes of `file` at `off`, an offset in the PAL file for the
    code (moved to the other build's file on the Japanese disc)."""
    if img.port is not None:
        file, off = img.port.map(file, off, size)
    return read_raw(f, img, file, off, size)


def read_raw(f, img, file, off, size):
    """`size` bytes of the image's `file` at `off`, as it is."""
    f.seek(img.offset(img.entry(file)) + off)
    return f.read(size)


def plan_copies(img, index, f, file, off, old, new, write_copies, packs):
    """Copy jobs (with write_copies) and notes for every unit of `file` that
    lies inside [off, off + len(new)) and differs between `old` (the DAT
    original) and `new`. Copies inside PRELOAD packs go to `packs` instead.

    Units are DAT's original entries, so an entry that the new file moved
    or resized (mbb.py grows message files into their slot) is compared
    over its old range only, and its new bytes are taken from the new
    header. A PRELOAD pack holding a copy is rebuilt around the new size;
    any other copy is a fixed-size slot, so it is reported instead."""
    import pac
    moved = {}
    if off == 0 and new[10:16] == b"BINPAC":
        try:
            moved = {i: (o, s) for i, (o, s, _, _) in enumerate(pac.BinPac(new).entries)}
        except (ValueError, struct.error):
            pass
    jobs, notes, seen = [], [], set()
    for u in index.units(file):
        lo, hi = u.off - off, u.off - off + u.size
        if lo < 0 or hi > len(old):
            continue
        if lo == 0 and hi == len(old):
            blob = new                  # the target itself, whatever its new size
        elif u.kind == "entry" and u.index in moved:
            o, s = moved[u.index]
            blob = new[o - off:o - off + s]
        else:
            blob = new[lo:hi]
        if blob == old[lo:hi]:
            continue
        resized = len(blob) != u.size
        named, other = index.copies(u)
        for c in named:
            if (c.file.upper(), c.off) in seen:
                continue
            seen.add((c.file.upper(), c.off))
            if not write_copies:
                notes.append("warning: %s changes, but %s holds a copy of it" % (u.label, c.label))
                continue
            if c.kind == "entry" and repackable(c.file):
                packs.add(c.file, c.index, blob, old[lo:hi], c.label, "copy of " + u.label)
                continue
            if resized:
                notes.append("warning: %s is now %d bytes (was %d); its copy %s is a "
                             "fixed-size slot, so it keeps the old data" % (
                                 u.label, len(blob), u.size, c.label))
                continue
            held = read_at(f, img, c.file, c.off, c.size)
            if held == blob:
                notes.append("note: %s already holds the new bytes" % c.label)
                continue
            if held != old[lo:hi]:
                notes.append("note: %s holds neither the original nor the new %s; left alone"
                             % (c.label, u.label))
                continue
            jobs.append(Job(c.file, c.off, blob, c.label, "copy of " + u.label))
        if other:
            notes.append("note: %s has the same bytes as %d unit%s with other names (%s%s); "
                         "not treated as copies" % (
                             u.label, len(other), "" if len(other) == 1 else "s",
                             ", ".join(x.label for x in other[:3]), ", ..." if len(other) > 3 else ""))
    if notes and not write_copies and any(n.startswith("warning") for n in notes):
        notes.append("hint: add --copies to write the new bytes into those copies too")
    return jobs, notes


# --- commands ----------------------------------------------------------------

def cmd_locate(image, paths):
    img = Image(image)
    print("%s: %s, %d files, ISO sector 0 at byte %#x" % (
        image, img.kind, len(img.files), img.iso_base))
    for p in paths:
        e = img.entry(p)
        print("  %-40s sector %7d  size %10d  bytes %#x-%#x" % (
            e.path, e.extent, e.size, img.offset(e), img.offset(e) + e.size))


def cmd_copies(dat, targets):
    index = Index(dat)
    for t in targets:
        base = index.resolve(t)
        units = [base] if "#" in t else sorted(index.units(base.file), key=lambda u: (u.off, -u.size))
        shown = 0
        for u in units:
            named, other = index.copies(u)
            if not named and not other:
                continue
            shown += 1
            print("%s" % u.label)
            for c in named:
                print("    copy       %s" % c.label)
            if other:
                print("    same bytes %s%s" % (", ".join(c.label for c in other[:4]),
                                              " (+%d more)" % (len(other) - 4) if len(other) > 4 else ""))
        if not shown:
            print("%s: no copies in %s" % (base.label, dat))


def copy_file(src, dst):
    total = os.path.getsize(src)
    done = shown = 0
    print("Copying %s to %s (%d MB)" % (src, dst, total >> 20), end="", flush=True)
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        while buf := fi.read(CHUNK):
            fo.write(buf)
            done += len(buf)
            while shown < 10 * done // total:
                shown += 1
                print(" %d%%" % (shown * 10), end="", flush=True)
    print()
    shutil.copystat(src, dst)
    os.chmod(dst, 0o644)


def cmd_patch(image, out, in_place, args, dat, write_copies, renames=(), mods=()):
    pairs = parse_pairs(args)
    if cso.is_compressed(image):
        # The output is the decompressed image, patched in place from here on.
        if in_place:
            raise SystemExit("%s is a CSO/ZSO/CHD image; give an output .iso to patch into" % image)
        if os.path.abspath(out) == os.path.abspath(image):
            raise SystemExit("output is the input")
        cso.cmd_extract(image, out)
        image, out, in_place = out, None, True
    img = Image(image)
    global save_letter, board_fees, cave_load, patterns_forced
    save_letter = edition_letter(mods)
    patterns_forced = "force-patterns" in mods
    # The whole code segment only with a switch that uses its top part (FULL_LOAD_MODS):
    # every other build's executable keeps the size it had before the segment grew.
    cave_load = CAVE_SIZE if any(m in mods for m in FULL_LOAD_MODS) else CAVE_LOAD
    if "sponsor-boards" in mods:
        with open(image, "rb") as g:
            board_fees = read_board_fees(g, img)     # the target hook has no image of its own
    adopted = {}
    # Switches that need other switches, and switches that bring whole
    # files of their own (a file that grows), which then go the way of a
    # target: moved when it needs more sectors, copied with --copies.
    for name, needs in SWITCH_NEEDS.items():
        missing = [n for n in needs if name in mods and n not in mods]
        if missing:
            raise SystemExit("--mod %s needs --mod %s too" % (name, ",".join(missing)))
    for name in SWITCH_COPIES:
        if name in mods and not write_copies:
            raise SystemExit("--mod %s needs --copies (and --dat): the game loads the "
                             "PRELOAD copies of its files" % name)
    for name, func in SWITCH_FILES.items():
        if name not in mods:
            continue
        given = {norm(img.entry(t).path) for t, _, _ in pairs if "#" not in t}
        with open(image, "rb") as g:
            extra = func(g, img, dat)
        for target, data in extra:
            if norm(target) in given:
                # A file the switch's target hook edits: the target takes the
                # change (below), and the switch's own copy isn't needed.
                if name in TARGET_HOOKS and norm(target) in {norm(p) for p in TARGET_HOOKS[name][1]}:
                    continue
                raise SystemExit("--mod %s writes %s; don't patch it as a target too"
                                 % (name, target))
            pairs.append((target, "--mod " + name, data))
            adopted.setdefault(name, set()).add(norm(target))
    def original(file):
        """`file` as DAT holds it, or as the image does without --dat."""
        if dat:
            with open(os.path.join(dat, file), "rb") as g:
                return g.read()
        with open(image, "rb") as g:
            return read_file(g, img, file)[1]

    # Switches that edit a target's bytes do so before anything is planned,
    # so its copies (--copies) carry the change too; after the switches'
    # own files, so one switch's change lands on another's file (the third
    # tier's SCHEDULE_SYSTEM.PAC takes national-cups').
    for name, (hook, files, also) in TARGET_HOOKS.items():
        if name not in mods:
            continue
        if img.port is not None and name in PAL_ONLY_HOOKS:
            continue                  # its plan leaves the Japanese release alone (a Japanese MES.PAC has other messages)
        for k, (target, src, data) in enumerate(pairs):
            if "#" in target:
                continue
            file = norm(img.entry(target).path)
            if file in {norm(p) for p in files}:
                if name in HOOKS_WITH_OLD:
                    new = hook(file, data, original(img.entry(target).path))
                elif name in HOOKS_WITH_PORT:
                    new = hook(file, data, img.port is not None)
                else:
                    new = hook(file, data)
                # The write names every switch that changed the file ("--mod third-tier,
                # real-names"; "<file> + --mod real-names" for a target), for the log and
                # the manifest's writes (manifest.py).
                if new != data and name not in src.split(" + --mod ")[-1].replace(
                        "--mod ", "").split(", "):
                    src = (src + ", " + name if src.startswith("--mod ")
                           else "%s + --mod %s" % (src, name))
                pairs[k] = (target, src, new)
                adopted.setdefault(name, set()).update({file} | {norm(p) for p in also})
    index = Index(dat) if dat else None
    if write_copies and index is None:
        raise SystemExit("--copies needs the DAT index (--dat)")
    pairs = rebuild_entry_targets(img, index, image, pairs)

    # Plan everything against the unmodified image before copying it.
    jobs, notes, packs = [], [], PackEdits()
    toc, moves = TocEdits(), Moves()
    # Files written whole: a copy that falls inside one (a schedule pack's
    # header, which repeats its .HED) is already in its new bytes.
    whole = {norm(resolve_target(img, index, t)[0]): d for t, _, d in pairs if "#" not in t}
    with open(image, "rb") as f:
        for target, src, data in pairs:
            file, off, size, label = resolve_target(img, index, target)
            if "#" in target and repackable(file):
                # Located by the pack's current header, and may change size.
                u = index.resolve(target)
                packs.add(file, u.index, data, None, label, src)
            elif len(data) == size:
                jobs.append(Job(file, off, data, label, src))
            elif "#" not in target and not file.startswith(DISC) and \
                    sectors(len(data)) == sectors(size):
                jobs.append(Job(file, 0, to_sector_end(data), label, src))
                toc.add(img, file, len(data))
            elif "#" in target:
                raise SystemExit("%s is %d bytes but %s is %d bytes" % (
                    src, len(data), label, size))
            elif not file.startswith(DISC):
                moves.add(file, data, label, src)   # needs more sectors
            else:
                raise SystemExit("%s is %d bytes but %s is %d bytes on the disc; files outside "
                                 "DATA.CVM keep their size" % (src, len(data), label, size))
            # Files outside DATA.CVM aren't in DAT, and nothing there copies them.
            if index is not None and not file.startswith(DISC):
                # Changes are judged against the unmodified data in DAT, so a
                # second run on an already patched image still finds them.
                with open(os.path.join(index.dat, file), "rb") as g:
                    if "#" in target:
                        u = index.resolve(target)
                        off = u.off
                        g.seek(off)
                        old = g.read(u.size)
                    else:
                        off, old = 0, g.read()
                cjobs, cnotes = plan_copies(img, index, f, file, off, old, data,
                                            write_copies, packs)
                for j in cjobs:
                    mine = whole.get(norm(j.file)) if j.file is not None else None
                    if mine is None or norm(j.file) == norm(file):
                        jobs.append(j)
                    elif mine[j.off:j.off + len(j.data)] != j.data:
                        raise SystemExit("%s: its copy in %s differs from that file's own "
                                         "new bytes" % (label, j.file))
                    else:
                        notes.append("%s: copy in %s already in that file's new bytes"
                                     % (label, j.file))
                notes += cnotes
        busy = {norm(j.file) for j in jobs if j.file is not None}
        clash = busy & set(packs.packs)
        if clash:
            raise SystemExit("%s: written whole and as single entries in the same run; "
                             "patch one or the other" % ", ".join(sorted(clash)))
        # The switches, before the PRELOAD packs are rebuilt: an edit inside a
        # pack this run rebuilds (its copies grew) becomes an entry edit of it.
        # The files the targets write, before the switches add theirs
        # (skip-tutorial and launcher both edit RootMainSeq.sqb).
        touched = {norm(j.file) for j in jobs if j.file is not None} | set(moves.files)
        owned = []                      # (switch, job) of every switch's own byte edits
        for name, plan, files, _ in SWITCHES:
            if name not in mods:
                continue
            mine = adopted.get(name, set())
            clash = touched & ({norm(img.entry(p).path) if img.port and norm(p) == norm(
                PAL_EXE_FILE) else norm(p) for p in files} - mine)
            if img.port is not None and name in PAL_ONLY_HOOKS:
                clash = set()             # it edits nothing on the Japanese release
            if img.port is None:
                # PAL's PBDATA_JP.PAC has no players, and real-names leaves it alone; what is
                # written there is --copies' copy of PBDATA_EU.PAC's ranking (real-levels).
                clash.discard(norm(PB_JP_FILE))
            if name in WHOLE_FILES_ONLY:
                # Its plan writes no bytes, so another switch's whole file (nexxus-sponsors'
                # logo packs, where LMAST Realism has no picture for them) is no clash.
                clash -= set().union(*(v for k, v in adopted.items() if k != name))
            if clash:
                raise SystemExit("--mod %s edits %s; don't patch it as a target too"
                                 % (name, ", ".join(sorted(clash))))
            sjobs, snotes = plan(f, img, mine) if name in TARGET_HOOKS else plan(f, img)
            if img.port is not None:
                sjobs = img.port.jobs(sjobs)
            for j in sjobs:
                if isinstance(j, PackEntry):
                    first = norm(j.file) not in packs.packs
                    packs.add(j.file, j.index, j.data, j.old, j.label, j.why)
                    if first:
                        # Writes already planned inside the pack go into its
                        # entries, so the rebuilt pack keeps them.
                        for k in [k for k in jobs if k.file is not None
                                  and norm(k.file) == norm(j.file)]:
                            jobs.remove(k)
                            packs.fold(f, img, k)
                    continue
                if j.file is not None and norm(j.file) in packs.packs:
                    packs.fold(f, img, j)
                else:
                    jobs.append(j)
                    owned.append((name, j))
            notes += snotes
        check_switch_overlaps(owned)
        pjobs, pnotes = packs.plan(f, img, toc, moves)
        jobs += pjobs
        notes += pnotes
        clash = set(moves.files) & {norm(j.file) for j in jobs if j.file is not None}
        if clash:
            raise SystemExit("%s: moved, but also written in place in the same run"
                             % ", ".join(sorted(clash)))
        mjobs, mnotes = moves.plan(f, img, toc)
        jobs += mjobs + toc.jobs(f, img)
        notes += mnotes
        for r in renames:
            target, _, new = r.partition("=")
            jobs += plan_rename(f, img, target, new)
        # After the switches, which may patch other bytes of the executable.
        for target, _, data in pairs:
            file = norm(resolve_target(img, index, target)[0])
            if "#" not in target and file in EXE_INDEXED:
                ijobs, inotes = plan_exe_index(f, img, file, data)
                jobs += ijobs
                notes += inotes
        crc_before = None
        if img.kind == "disc image":
            e = img.entry(SLES_FILE)
            f.seek(img.offset(e))
            crc_before = pcsx2_crc(f.read(e.size))
    if index is None:
        notes.append("note: no DAT index (--dat), so copies elsewhere on the disc weren't checked")

    if in_place:
        target_path = image
    else:
        if os.path.abspath(out) == os.path.abspath(image):
            raise SystemExit("output is the input; use --in-place to patch it directly")
        copy_file(image, out)
        target_path = out
    with open(target_path, "r+b") as f:
        for j in jobs:
            pos = j.pos(img)
            f.seek(pos)
            old = f.read(len(j.data))
            changed = sum(1 for a, b in zip(old, j.data) if a != b) + len(j.data) - len(old)
            f.seek(pos)
            f.write(j.data)
            f.flush()
            f.seek(pos)
            if f.read(len(j.data)) != j.data:
                raise SystemExit("%s: read-back after writing %s does not match" % (target_path, j.label))
            print("%s: %s <- %s, %d bytes differ from the original%s" % (
                target_path, j.label, j.why, changed, "" if changed else " (no change)"))
    for n in notes:
        print(n)
    changed = []
    resized = len(toc.edits) - len(moves.files)
    if resized:
        changed.append("%d directory record%s resized" % (resized, "" if resized == 1 else "s"))
    if moves.files:
        changed.append("%d file%s moved to the end of DATA.ISO" % (
            len(moves.files), "" if len(moves.files) == 1 else "s"))
    if renames:
        changed.append("outer directory records renamed")
    print("%s: %d write%s; %s" % (
        target_path, len(jobs), "" if len(jobs) == 1 else "s",
        ", ".join(changed) or "table of contents untouched"))
    if crc_before is not None:
        e = img.entry(SLES_FILE)
        with open(target_path, "rb") as f:
            f.seek(img.offset(e))
            crc = pcsx2_crc(f.read(e.size))
        print("%s: PCSX2 CRC of the executable %08X%s; %s" % (
            target_path, crc,
            "" if crc == crc_before else " (was %08X)" % crc_before,
            "the retail CRC" if crc == RETAIL_CRC else
            "PCSX2 keeps this disc's settings and savestates as %s_%08X" % (
                "SLPM-66316" if img.port is not None else "SLES-54151", crc)))


def cmd_verify(image, args):
    img = Image(image)
    ok = True
    with open(image, "rb") as f:
        for path, src, data in parse_pairs(args):
            e = img.entry(path)
            f.seek(img.offset(e))
            held = f.read(e.size)
            if held == data:
                print("%s: %s matches %s" % (image, e.path, src))
            else:
                ok = False
                why = ("sizes differ (%d on disc, %d in the file)" % (e.size, len(data))
                       if e.size != len(data) else
                       "%d bytes differ" % sum(1 for a, b in zip(held, data) if a != b))
                print("%s: %s does not match %s: %s" % (image, e.path, src, why))
    return 0 if ok else 1


def cmd_switches():
    """Print the switch levels: each edition's groups, then each group's
    switches with their descriptions."""
    text = {s[0]: s[3] for s in SWITCHES}
    for name, title, groups in EDITIONS:
        print("%s: %s" % (name, title))
        print("  groups: %s" % ", ".join(groups))
    in_edition = set(sum((g for _, _, g in EDITIONS), ()))
    for name, title, members in GROUPS:
        print("%s: %s%s" % (name, title, "" if name in in_edition else " (in no edition)"))
        for switch in members:
            print("  %-20s %s" % (switch, text[switch]))


def _opt(args, flag, default=None):
    if flag in args:
        i = args.index(flag)
        value = args[i + 1]
        del args[i:i + 2]
        return value
    return default


def main(argv):
    args = argv[2:]
    cmd = argv[1] if len(argv) > 1 else ""
    write_copies = "--copies" in args
    if write_copies:
        args.remove("--copies")
    global realism_pack
    realism_pack = _opt(args, "--realism", None)       # before the flags below take the name
    if realism_pack:
        found = realism_folder(realism_pack)
        if found is None:
            raise SystemExit("--realism %s: no replacements folder there (give the pack's "
                             "folder, its textures folder or the replacements folder)" % realism_pack)
        realism_pack = found
    # Each switch's own flag (--skip-tutorial, ...) still works, as --mod <name>.
    values = []
    for name in SWITCH_NAMES:
        if "--" + name in args:
            args.remove("--" + name)
            values.append(name)
    while "--mod" in args:
        values.append(_opt(args, "--mod"))
    if realism_pack:
        values.append("realism")
    named = any(n == "realism" for v in values for n in v.lower().split(","))
    global font_face
    font_face = _opt(args, "--font", None)
    if font_face:
        values.append("modern-font")
    global font_face_jp, font_named
    font_face_jp = _opt(args, "--font-jp", None)
    if font_face_jp and not os.path.isfile(font_face_jp):
        raise SystemExit("--font-jp %s: no such file" % font_face_jp)
    global nexxus_logos
    nexxus_logos = _opt(args, "--logos", None)
    if nexxus_logos:
        values.append("nexxus-sponsors")      # as --realism and --font add their switches
    global banner_version, banner_edition, banner_test
    banner_version = _opt(args, "--version", None)
    mods = parse_mods(values)
    banner_edition = edition_title(mods)
    if "--test-build" in args:
        args.remove("--test-build")
        banner_test, banner_edition = True, "Test Build"      # the banner reads TEST BUILD
    global run_string
    run_string = _opt(args, "--run", None)
    if run_string:
        # on two lines, or the letters are too small: LMR1-0.11.0 and SLAFPKME-1234ABCD
        head = run_string.split("-")
        banner_edition = "-".join(head[:2]) + "\n" + "-".join(head[2:])
    import lmseed
    try:
        rolls = lmseed.reroll(_opt(args, "--reroll", ""))
    except ValueError as e:
        raise SystemExit("--reroll: %s" % e)
    for name in sorted(rolls):
        if REROLL_NEEDS[name] not in mods:
            raise SystemExit("--reroll %s goes with --mod %s" % (name, REROLL_NEEDS[name]))
    font_named = any(n == "modern-font" for v in values for n in v.lower().split(","))
    for switch in ("modern-font", "title-banner", "modern-badges", "intro"):
        named_here = any(n == switch for v in values for n in v.lower().split(","))
        if switch in mods and not font_found():
            if named_here:
                raise SystemExit("--mod %s needs --font <%s>" % (switch, FONT_FACE_NAME)
                                 if not font_face else "--font %s: no such file" % font_face)
            mods.discard(switch)          # an edition or group without the face: left out
            print("note: %s skipped (give --font <%s>)" % (switch, FONT_FACE_NAME))
        elif switch in mods and not font_face:
            print("note: %s: using %s (--font picks another)"
                  % (switch, os.path.normpath(font_found())))
    if "realism" in mods and not realism_pack:
        realism_pack = realism_folder(REALISM_SUGGESTED)
        if realism_pack:
            print("note: realism: using %s (--realism picks another)" %
                  os.path.normpath(REALISM_SUGGESTED))
        elif not named:
            mods.discard("realism")   # an edition or group without the pack: no textures
            print("note: realism skipped (give --realism <the pack's folder>, or clone "
                  "LMAST-Realism beside this repository)")
    global retail_with_owner
    retail_with_owner = {"retail-text", "owner-pronouns"} <= mods
    global nexxus_fee_cut, nexxus_strip
    nexxus_fee_cut = "sponsor-fees" in mods
    nexxus_strip = "sponsor-eras" in mods
    if "nexxus-sponsors" in mods and not nexxus_logos_found():
        if any(n == "nexxus-sponsors" for v in values for n in v.lower().split(",")) or nexxus_logos:
            raise SystemExit("--mod nexxus-sponsors needs --logos <LMASTER-Mod's logos folder>"
                             if not nexxus_logos else "--logos %s: not the six logo pictures there"
                             % nexxus_logos)
        mods.discard("nexxus-sponsors")   # an edition or group without the logos: left out
        print("note: nexxus-sponsors skipped (give --logos <LMASTER-Mod's logos folder>, or "
              "clone LMASTER-Mod beside this repository)")
    elif "nexxus-sponsors" in mods and not nexxus_logos:
        print("note: nexxus-sponsors: using %s (--logos picks another)"
              % os.path.normpath(NEXXUS_LOGOS_SUGGESTED))
    if "intro" in mods and not intro_logos():
        if any(n == "intro" for v in values for n in v.lower().split(",")):
            raise SystemExit("--mod intro needs --logos <LMASTER-Mod's logos folder> (with the "
                             "NDM logo, nxd-banner-clear-red-text.png)")
        mods.discard("intro")             # an edition or group without the logo: left out
        print("note: intro skipped (give --logos <LMASTER-Mod's logos folder>, or clone "
              "LMASTER-Mod beside this repository)")
    dat =_opt(args, "--dat", "DAT" if os.path.isdir("DAT") else None)
    offset = _opt(args, "--eras-offset", None)
    if offset is not None:
        if not offset.isdigit() or int(offset) > 9:
            raise SystemExit("--eras-offset takes 0 to 9")
        if not {"club-eras", "club-kits", "sponsor-eras"} & set(mods):
            raise SystemExit("--eras-offset goes with --mod club-eras, club-kits or sponsor-eras")
        global eras_offset
        eras_offset = int(offset)
    if "skip-tutorial" in mods:
        print("note: skip-tutorial: on this disc the Edit Emblem screen can freeze after a kit edit in club "
              "creation (the heap is fragmented; see DOC/LMASTER_MOD.md#test-tools): not a switch's fault, "
              "test Edit Emblem on a disc built without it")
    global kit_eras, kit_standards, tier3_eras, sponsor_tiers, third_tier
    kit_eras = sponsor_tiers = kit_standards = "club-kits" in mods
    tier3_eras = {"club-eras", "club-kits", "third-tier"} <= mods
    third_tier = "third-tier" in mods
    global fatigue_cap
    fatigue_cap = FATIGUE_CAPS["fresh-clubs" if "fresh-clubs" in mods else "rested-clubs"]
    nation = _opt(args, "--skip-nation", None)
    if nation is not None:
        names = [n.lower() for n in SKIP_NATIONS]
        if nation.lower() not in names:
            raise SystemExit("--skip-nation takes %s" % ", ".join(SKIP_NATIONS))
        if "skip-tutorial" not in mods:
            raise SystemExit("--skip-nation goes with --skip-tutorial")
        global skip_nation
        skip_nation = names.index(nation.lower())
    renames = []
    while "--rename" in args:
        renames.append(_opt(args, "--rename"))
    try:
        if cmd == "locate" and len(args) >= 2:
            cmd_locate(args[0], args[1:])
            return 0
        if cmd == "copies" and len(args) >= 2:
            cmd_copies(args[0], args[1:])
            return 0
        if cmd == "patch" and (len(args) >= 3 or (renames or mods) and len(args) == 2):
            in_place = args[1] == "--in-place"
            cmd_patch(args[0], None if in_place else args[1], in_place, args[2:], dat,
                      write_copies, renames, mods)
            return 0
        if cmd == "verify" and len(args) >= 2:
            return cmd_verify(args[0], args[1:])
        if cmd == "switches" and not args:
            cmd_switches()
            return 0
    except (ValueError, OSError) as e:
        raise SystemExit(str(e))
    print(__doc__)
    return 1


if __name__ == "__main__":
    # The log names Japanese text (owner-pronouns' さん): on a console in cp1252 the
    # print failed partway through writing a Japanese build, so the log is always UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
